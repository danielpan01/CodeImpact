"""Straight-line dependency certificates. Unknown values stop expansion.

This grammar has no general operators, code loading, I/O or target execution.
An operation means entry into a specific edited statement, not completion.
"""

import ast
from dataclasses import dataclass

from scripts.argument_syntax import DECLINE, body, one
from scripts.lifecycle_fixtures import arguments, requests, visibility
from scripts.lifecycle_headers import declaration, ready
from scripts.lifecycle_ir import FUNCTION, LIMITS, NULL, Revision, Value, event, scalar
from scripts.scope_companion import Blocked, check
from scripts.semantic_core import SIDES


@dataclass(frozen=True)
class Frame:
    symbol: str
    fn: object
    env: dict
    receiver: Value | None = None

    @property
    def path(self):
        return self.symbol.partition("::")[0]


class Reached(Exception):
    pass


def operation(left, right):
    """Same signature, one substitution. No guesses about insertions or decorators."""
    a, b = body(left), body(right)
    check(
        type(left) is type(right)
        and ast.dump(left.args) == ast.dump(right.args)
        and len(a) == len(b),
        "Changed signature or unmatched operation",
    )
    pairs = [(x, y) for x, y in zip(a, b, strict=True) if ast.dump(x) != ast.dump(y)]
    check(
        len(pairs) == 1
        and all(
            isinstance(x, (ast.Return, ast.Assign, ast.Expr, ast.Raise))
            or isinstance(x, ast.AnnAssign)
            and x.value is not None
            for x in pairs[0]
        )
        and not (
            all(isinstance(x, ast.AnnAssign) for x in pairs[0])
            and len({ast.dump(x.value) for x in pairs[0]}) == 1
        ),
        "Unmatched executable change",
    )
    return pairs[0]


def bind(fn, pos, kw, env):
    args = fn.args
    check(not (args.vararg or args.kwarg or args.posonlyargs or fn.type_params), "Variadic call")
    names = [n.arg for n in args.args]
    keys = [n.arg for n in args.kwonlyargs]
    check(
        len(pos) <= len(names)
        and not set(names[: len(pos)]) & kw.keys()
        and kw.keys() <= set(names + keys),
        "Argument conflict",
    )
    assigned = dict(zip(names[: len(pos)], pos, strict=True)) | kw
    defaults = dict(zip(names[len(names) - len(args.defaults) :], args.defaults, strict=True))
    defaults.update(zip(keys, args.kw_defaults, strict=True))
    for name in names + keys:
        if name not in assigned:
            check(defaults.get(name) is not None, "Missing argument")
            assigned[name] = scalar(defaults[name])
    return env | assigned


class Trace:
    def __init__(self, rev, sid, target, op):
        self.rev = rev
        self.sid = sid
        self.target = target
        self.op = op
        self.steps = [event("test", sid, rev.definition(sid), "Discovered test")]
        self.frames = []
        self.objects = {}
        self.total = self.statements = 0
        self.providers = {}
        self.features = set()
        self.notes = []
        self.callsites = []

    def add(self, kind, symbol, node, detail):
        self.steps.append(event(kind, symbol, node, detail))
        check(len(self.steps) <= LIMITS["statements"], "Trace limit")

    def fresh(self, key):
        check(len(self.objects) < LIMITS["objects"], "Object limit")
        oid = len(self.objects)
        self.objects[oid] = {}
        return Value("instance", key, oid)

    def method(self, obj, attr, start=None):
        check(attr not in self.rev.writes, "Method replacement")
        sid = self.rev.method(obj.key, attr, start)
        check(sid, "Unknown receiver method")
        fn = self.rev.definition(sid)
        receiver = obj
        if fn.decorator_list:
            marker = self.rev.ref(sid.partition("::")[0], one(fn.decorator_list))
            check(
                marker.key in ("builtins.classmethod", "builtins.staticmethod"),
                "Unsupported descriptor",
            )
            receiver = Value("class", obj.key) if marker.key.endswith(".classmethod") else None
        else:
            check(obj.kind == "instance", "Unbound receiver")
        if not sid.startswith(obj.key + "."):
            self.features.add("inherited")
        return Value("method", sid, receiver)

    def attribute(self, obj, attr):
        if obj.kind == "module":
            return self.rev.resolve(obj.key, attr).value
        if obj.kind == "super":
            return self.method(obj.data, attr, obj.key)
        if obj.kind == "request":
            check(attr == "getfixturevalue", "Unknown request attribute")
            return Value("indirect")
        check(obj.kind in ("instance", "class"), "Unknown receiver")
        if obj.kind == "class" and "enum.Enum" in self.rev.lineage(obj.key):
            cls = self.rev.definition(obj.key)
            entry = one(
                s
                for s in cls.body
                if isinstance(s, ast.Assign)
                and len(s.targets) == 1
                and isinstance(s.targets[0], ast.Name)
                and s.targets[0].id == attr
            )
            scalar(entry.value)
            return Value("enum", obj.key, attr)
        if obj.kind == "instance" and attr in self.objects[obj.data]:
            return self.objects[obj.data][attr]
        if obj.kind == "instance" and (symbol := self.rev.method(obj.key, attr)):
            fn = self.rev.definition(symbol)
            if fn.decorator_list and self.rev.ref(
                symbol.partition("::")[0], one(fn.decorator_list)
            ) == Value("external", "builtins.property"):
                check(attr not in self.rev.writes, "Property mutation")
                return self.expand(Value("method", symbol, obj), [], {}, "method")
        return self.method(obj, attr)

    def value(self, f, n, *, awaited=False):
        if n is None:
            return NULL
        if isinstance(n, ast.Constant):
            return scalar(n)
        if isinstance(n, ast.Name):
            if n.id in f.env:
                return f.env[n.id]
            check(not self.rev.locals(f.fn).counts[n.id], "Unbound local")
            return self.rev.resolve(f.path, n.id).value
        if isinstance(n, ast.Attribute):
            return self.attribute(self.value(f, n.value), n.attr)
        if isinstance(n, ast.Await):
            check(
                isinstance(f.fn, ast.AsyncFunctionDef) and isinstance(n.value, ast.Call),
                "Unscheduled await",
            )
            return self.value(f, n.value, awaited=True)
        if isinstance(n, ast.Tuple):
            check(len(n.elts) <= 8, "Tuple limit")
            return Value("tuple", data=tuple(self.value(f, x) for x in n.elts))
        check(
            isinstance(n, ast.Call) and all(a.arg for a in n.keywords),
            "Unsupported value or expansion",
        )
        fn = self.value(f, n.func)
        check(not awaited or fn.kind not in ("external", "indirect"), "Unverified await")
        args = [self.value(f, a) for a in n.args]
        kwargs = {a.arg: self.value(f, a.value) for a in n.keywords}
        check(len(kwargs) == len(n.keywords), "Repeated keyword")
        if fn == Value("external", "builtins.super"):
            check(
                not args and not kwargs and f.receiver and "." in f.symbol.partition("::")[2],
                "Nonlexical delegation",
            )
            return Value("super", f.symbol.rpartition(".")[0], f.receiver)
        if fn == Value("external", "builtins.isinstance"):
            check(
                len(args) == 2
                and not kwargs
                and args[0].kind in ("enum", "instance")
                and args[1].kind == "class",
                "Unresolved class test",
            )
            return Value("literal", data=args[1].key in self.rev.lineage(args[0].key))
        if fn == Value("external", "functools.partial"):
            check(
                args and args[0].kind in ("function", "method", "closure") and not awaited,
                "Unresolved partial",
            )
            self.add("argument", f.symbol, n, "Store partial arguments")
            return Value("partial", args[0].key, (args[0], tuple(args[1:]), tuple(kwargs.items())))
        if fn.kind == "partial":
            fn, prior, defaults = fn.data
            args = [*prior, *args]
            kwargs = dict(defaults) | kwargs
        if fn.kind == "instance":
            fn = self.method(fn, "__call__")
        if fn.kind == "indirect":
            check(
                len(args) == 1
                and not kwargs
                and args[0].kind == "literal"
                and type(args[0].data) is str
                and args[0].data in self.visible,
                "Unresolved indirect request",
            )
            return self.request(args[0].data)
        self.add("invoke", f.symbol, n, "Explicit invocation with bound arguments")
        self.callsites.append([f.symbol, n.lineno, fn.key])
        if fn.kind == "class":
            check(
                not awaited
                and all("::" in x or x == "builtins.object" for x in self.rev.lineage(fn.key)),
                "External allocation",
            )
            self.features.add("constructor")
            obj = self.fresh(fn.key)
            if self.rev.method(fn.key, "__init__"):
                constructor = self.method(obj, "__init__")
                check(constructor.data == obj, "Custom constructor")
                result = self.expand(constructor, args, kwargs, "constructor")
                check(result == NULL, "Invalid constructor result")
            else:
                check(not args and not kwargs, "Missing constructor")
            return obj
        return self.expand(fn, args, kwargs, "method" if fn.kind == "method" else "invoke", awaited)

    def expand(self, fn, pos, kw, kind, awaited=False):
        check(fn.kind in ("method", "function", "closure"), "Unknown invocation")
        self.features.add("receiver" if fn.kind == "method" else "calls")
        env = {}
        if fn.kind == "closure":
            node, env = fn.data
            self.features.add("closures")
        else:
            node = self.rev.definition(fn.key)
        check(
            not node.decorator_list or fn.kind == "method" or kind == "fixture", "Wrapped callable"
        )
        check(isinstance(node, ast.AsyncFunctionDef) == awaited, "Unscheduled async function")
        if kind != "fixture":
            check(
                not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(node)),
                "Generator consumption missing",
            )
        receiver = fn.data if fn.kind == "method" else None
        env = bind(node, ([receiver] if receiver else []) + pos, kw, env)
        self.add(kind, fn.key, node, "Bound " + kind + " entry")
        return self.run(Frame(fn.key, node, env, receiver), kind)

    def truth(self, f, node):
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not self.truth(f, node.operand)
        if isinstance(node, ast.Compare):
            a = self.value(f, node.left)
            b = self.value(f, one(node.comparators))
            check(a.kind == b.kind == "literal", "Overloaded comparison")
            op = one(node.ops)
            check(isinstance(op, (ast.Eq, ast.NotEq)), "Unknown comparison")
            return (a.data == b.data) == isinstance(op, ast.Eq)
        v = self.value(f, node)
        check(v.kind == "literal", "Unknown branch value")
        return bool(v.data)

    def assign(self, f, t, val):
        if isinstance(t, ast.Name):
            check(t.id not in f.env and self.rev.locals(f.fn).counts[t.id] == 1, "Reassignment")
            f.env[t.id] = val
            return
        check(isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name), "Computed write")
        obj = self.value(f, t.value)
        check(obj == f.receiver and obj.kind == "instance", "Unknown field owner")
        fields = self.objects[obj.data]
        check(
            t.attr not in fields
            and len(fields) < LIMITS["fields"]
            and not self.rev.method(obj.key, t.attr),
            "Field replacement or descriptor",
        )
        fields[t.attr] = val
        self.add("field", f.symbol, t, "Stored " + val.kind + " on fresh instance")

    def run(self, f, kind):
        self.total += 1
        check(
            self.total <= LIMITS["calls"]
            and len(self.frames) < LIMITS["depth"]
            and f.fn not in self.frames,
            "Call depth, recursion or expansion limit",
        )
        self.frames.append(f.fn)
        try:
            return self.block(f, kind)
        finally:
            self.frames.pop()

    def block(self, f, kind):
        todo = list(body(f.fn))
        while todo:
            n = todo.pop(0)
            self.statements += 1
            check(self.statements <= LIMITS["statements"], "Statement limit")
            if n is self.op and f.symbol == self.target:
                self.add("operation", self.target, n, "Entry into edited statement")
                raise Reached
            if isinstance(n, ast.Pass):
                continue
            if isinstance(n, ast.Return):
                result = self.value(f, n.value)
                if kind == "fixture":
                    self.add("return", f.symbol, n, "Provides " + result.kind)
                return result
            if isinstance(n, ast.Expr):
                if isinstance(n.value, ast.Yield):
                    check(kind == "fixture" and not todo, "Unverified fixture finalizer")
                    result = self.value(f, n.value.value)
                    self.add("return", f.symbol, n, "Yields " + result.kind)
                    return result
                self.value(f, n.value)
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                target = one(n.targets) if isinstance(n, ast.Assign) else n.target
                check(n.value is not None, "Uninitialized field")
                self.assign(f, target, self.value(f, n.value))
            elif isinstance(n, ast.If):
                branch = self.truth(f, n.test)
                self.add("branch", f.symbol, n.test, "Guard is " + str(branch))
                todo = (n.body if branch else n.orelse) + todo
            elif isinstance(n, ast.FunctionDef):
                declaration(self.rev, f.path, n)
                check(
                    not n.decorator_list
                    and len(f.env) <= LIMITS["captures"]
                    and n.name not in f.env
                    and self.rev.locals(f.fn).counts[n.name] == 1,
                    "Closure rebinding or budget",
                )
                loaded = {
                    i.id
                    for i in ast.walk(n)
                    if isinstance(i, ast.Name) and isinstance(i.ctx, ast.Load)
                }
                check(
                    not (loaded & self.rev.locals(f.fn).counts.keys() - f.env.keys()),
                    "Late capture",
                )
                f.env[n.name] = Value("closure", f.symbol, (n, f.env.copy()))
            else:
                raise Blocked("Unsupported predecessor " + type(n).__name__)
        return NULL

    def pytest(self):
        p, local = self.sid.split("::")
        check(self.rev.names(p).counts[local] == 1, "Test rebinding")
        check(
            not any(
                isinstance(n, (ast.Yield, ast.YieldFrom))
                for n in ast.walk(self.rev.definition(self.sid))
            ),
            "Generator test",
        )
        plan = requests(self.rev, self.sid)
        check(plan, "No fixture entry")
        self.features.add("fixtures")
        self.visible = visibility(self.rev, p)
        self.pending = set()
        for key in plan:
            self.request(key)
        test = self.rev.definition(self.sid)
        self.run(Frame(self.sid, test, {n: self.providers[n] for n in arguments(test)}), "test")

    def request(self, key):
        if key not in self.providers:
            check(
                key not in self.pending
                and len(self.pending) + len(self.providers) < LIMITS["fixtures"],
                "Request cycle or depth",
            )
            self.pending.add(key)
            provider = self.visible[key]
            fn = self.rev.definition(provider.symbol)
            yields = [n for n in ast.walk(fn) if isinstance(n, (ast.Yield, ast.YieldFrom))]
            if yields:
                check(
                    len(yields) == 1
                    and isinstance(fn.body[-1], ast.Expr)
                    and fn.body[-1].value == yields[0]
                    and not any(isinstance(n, ast.Return) for n in fn.body),
                    "Unsupported generator fixture",
                )
            args = {
                name: (Value("request") if name == "request" else self.request(name))
                for name in arguments(fn)
            }
            self.providers[key] = self.expand(
                Value("function", provider.symbol), [], args, "fixture", provider.asynchronous
            )
            self.pending.remove(key)
        return self.providers[key]

    def unittest(self):
        check(
            not any(p.auto for p in visibility(self.rev, self.sid.partition("::")[0]).values()),
            "Competing pytest setup",
        )
        owner = self.sid.rpartition(".")[0]
        mro = self.rev.lineage(owner)
        async_case = "unittest.IsolatedAsyncioTestCase" in mro
        check(
            mro[-1] in ("unittest.IsolatedAsyncioTestCase", "unittest.TestCase")
            and all("::" in entry for entry in mro[:-1]),
            "Unverified unittest base",
        )
        check(not self.rev.method(owner, "__init__"), "Custom test initializer")
        test = self.rev.definition(self.sid)
        check(
            not test.decorator_list
            and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(test)),
            "Unverified test delivery",
        )
        for parent in mro:
            if "::" in parent:
                p, cls = parent.split("::")
                check(self.rev.names(p).counts[cls] == 1, "Test class replacement")
                for member in body(self.rev.definition(parent)):
                    check(
                        isinstance(member, ast.Pass)
                        or isinstance(member, FUNCTION)
                        and not member.name.startswith(("setup_", "teardown_"))
                        and (
                            not member.decorator_list
                            or member.name in {"setUpClass", "tearDownClass"}
                        )
                        and (
                            member.name.startswith("test")
                            or member.name
                            in {
                                "setUp",
                                "tearDown",
                                "setUpClass",
                                "tearDownClass",
                                "asyncSetUp",
                                "asyncTearDown",
                            }
                            or not member.name.startswith("_")
                            and member.name not in {"run", "doCleanups", "skipTest"}
                        ),
                        "Custom unittest driver",
                    )
        obj = self.fresh(owner)
        check(self.rev.method(owner, self.sid.rpartition(".")[2]) == self.sid, "Overridden test")
        self.features.add("setup")
        for name in (
            "setUpClass",
            "setUp",
            "asyncSetUp",
            self.sid.rpartition(".")[2],
            "asyncTearDown",
            "tearDown",
            "tearDownClass",
        ):
            if not self.rev.method(owner, name):
                continue
            method = self.method(obj, name)
            node = self.rev.definition(method.key)
            check(
                bool(method.data and method.data.kind == "class") == name.endswith("Class"),
                "Invalid lifecycle receiver",
            )
            asynchronous = isinstance(node, ast.AsyncFunctionDef)
            check(
                (not asynchronous or async_case)
                and (method.key == self.sid or asynchronous == name.startswith("async"))
                and (async_case or not name.startswith("async")),
                "Unverified async phase",
            )
            kind = "invoke" if method.key == self.sid else "teardown" if "ear" in name else "setup"
            self.expand(method, [], {}, kind, isinstance(node, ast.AsyncFunctionDef))

    def proof(self):
        self.rev.clean()
        ready(self.rev, self.sid.partition("::")[0])
        try:
            if "." in self.sid.partition("::")[2]:
                self.unittest()
            else:
                self.pytest()
        except Reached:
            # Consecutive expressions in one frame remain available in the full fact log.
            steps = []
            for step in self.steps:
                if (
                    steps
                    and step["symbol"] == steps[-1]["symbol"]
                    and step["kind"] == steps[-1]["kind"]
                ):
                    steps[-1] = step
                else:
                    steps.append(step)
            if len(steps) > LIMITS["steps"]:
                steps = [
                    s
                    for s in steps
                    if s["kind"] not in {"field", "invoke"} or s["symbol"] == self.sid
                ]
            check(3 <= len(steps) <= LIMITS["steps"], "Evidence transition budget")
            return dict(
                target=self.target, steps=steps, trace=self.steps, features=sorted(self.features)
            )
        raise Blocked("Path ended before edited statement")


def prove(pair, sid, target, *, revisions=None):
    try:
        revs = revisions or [Revision(pair.base), Revision(pair.head)]
        ops = operation(*(rev.definition(target) for rev in revs))
        facts = {
            side: Trace(rev, sid, target, op).proof()
            for (side, _), rev, op in zip(SIDES, revs, ops, strict=True)
        }
        features = sorted(set().union(*(set(item["features"]) for item in facts.values())))
        kind = next(
            (k for k in ("closures", "setup", "fixtures", "receiver") if k in features),
            "dependencies",
        )
        return dict(
            action="add",
            contract=None,
            kind=kind,
            reason="Verified lifecycle reaches the edited statement.",
            features=features,
            **facts,
        )
    except DECLINE as exc:
        return dict(
            action="retain",
            kind="dependencies",
            contract=None,
            reason=str(exc)[:180] or "Unverified prerequisite",
        )

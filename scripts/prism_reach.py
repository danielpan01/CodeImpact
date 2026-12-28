"""Positive, bounded statement-prefix evidence after an exported call.

Only the *start* of a changed statement is claimed. The walk stops before
executing the differing statements. All primitives model value shapes, with
no source evaluation, module execution, file IO, network IO or regular
expression compilation from project data. Unknown prerequisites stop a path.
"""

import ast
import re
from dataclasses import dataclass

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts.atlas_core import DECLINE, Context, body, event, name, only
from scripts.horizon_scope import block, bound_names
from scripts.lifecycle_ir import LIMITS
from scripts.prism_events import resolve


@dataclass(frozen=True)
class Value:
    kind: str
    key: str = ""
    items: tuple = ()


def need(condition):
    require(condition, "Unsupported call prefix")


def literal(n):
    if isinstance(n, ast.Tuple):
        need(len(n.elts) <= 32)
        return tuple(literal(v) for v in n.elts)
    need(
        isinstance(n, ast.Constant)
        and type(n.value) in (type(None), bool, int, str, float)
        and (not isinstance(n.value, str) or len(n.value) <= 512)
    )
    return n.value


def describe(x):
    if isinstance(x, Value):
        return x.kind + (" " + x.key if x.key else "")
    if type(x) in (int, bool, str, type(None)):
        return repr(x)
    return type(x).__name__


def bind(fn, args, kw):
    spec = fn.args
    need(not (spec.vararg or spec.kwarg or spec.posonlyargs or spec.kwonlyargs))
    names = [a.arg for a in spec.args]
    need(len(args) <= len(names) <= 12 and kw.keys() <= set(names[len(args) :]))
    env = dict(zip(names, args, strict=False)) | kw
    for k, n in zip(names[len(names) - len(spec.defaults) :], spec.defaults, strict=True):
        env.setdefault(k, literal(n))
    need(set(env) == set(names))
    return {k: env[k] for k in names}


def opcode(n):
    if isinstance(n, ast.If):
        return n.test
    if isinstance(n, (ast.Assign, ast.Return)) and n.value is not None:
        return n.value
    raise ValueError("Unknown entry operation")


def edits(ctx, old):
    """First unequal executable statement after a common prefix, in each definition."""
    stops = {"base": {}, "head": {}}
    for c in old.changes:
        s = c["symbol"]
        if (
            c["status"] != "modified"
            or c["path"] != s.partition("::")[0]
            or is_test_file(c["path"])
            or s.endswith("::<module>")
        ):
            continue
        try:
            fn = [rev.node(s) for rev in (ctx.base, ctx.head)]
            rows = [body(n) for n in fn]
            for before, after in zip(*rows, strict=False):
                if ast.dump(before) == ast.dump(after):
                    continue
                left, right = opcode(before), opcode(after)
                # Reject a downstream-only modification in the same expression form.
                need(
                    type(left) is not type(right)
                    or isinstance(left, ast.Constant)
                    and len(rows[0]) == len(rows[1])
                )
                need(ast.dump(left) != ast.dump(right))
                stops["base"][s] = before
                stops["head"][s] = after
                break
        except DECLINE:
            continue
    return stops


_EAGER_TYPES = frozenset(
    {
        "numpy.integer",
        "numpy.floating",
        "numpy.timedelta64",
        "numpy.float32",
        "numpy.float64",
        "numpy.ndarray",
        "pandas.DataFrame",
        "pandas.Timedelta",
        "intervaltree.IntervalTree",
        "datetime.datetime",
        "decimal.Decimal",
    }
)
_FACTORIES = frozenset(
    {
        "logging.getLogger",
        "numpy.finfo",
        "datetime.datetime",
        "pydantic.create_model",
        "hypothesis.given",
        "hypothesis.seed",
        "hypothesis.strategies.integers",
        "hypothesis.strategies.floats",
        "hypothesis.strategies.datetimes",
        "hypothesis.extra.numpy.arrays",
    }
)


def eager_classes(rev, scopes):
    """Index class publications separately from the names that re-export them."""
    classes = {}
    for filename, ns in scopes.items():
        for cls in rev.tree(filename).body:
            if not isinstance(cls, ast.ClassDef):
                continue
            bases = tuple(ns.get(name(b), b.id) for b in cls.bases)
            need(
                bases
                in (
                    (),
                    ("str",),
                    ("Exception",),
                    ("str", "external:enum.Enum"),
                    ("external:pydantic.BaseModel",),
                )
            )
            members = set()
            for item in body(cls):
                if isinstance(item, ast.Pass):
                    continue
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    key = item.name
                else:
                    need(isinstance(item, (ast.Assign, ast.AnnAssign)))
                    key = name(
                        item.target if isinstance(item, ast.AnnAssign) else only(item.targets)
                    )
                need(
                    key not in members
                    and key not in ns
                    and key
                    not in {
                        "__slots__",
                        "__annotations__",
                        "__classcell__",
                        "str",
                        "int",
                        "dict",
                        "float",
                        "tuple",
                        "bool",
                        "list",
                        "Exception",
                        "staticmethod",
                        "classmethod",
                    }
                )
                if bases and bases[-1] == "external:enum.Enum":
                    need(
                        isinstance(item, ast.Assign)
                        and not key.startswith("_")
                        and type(literal(item.value)) is str
                    )
                members.add(key)
            classes[filename + "::" + cls.name] = (bases[-1] if bases else "", members)
    return classes


def valid_moment(n):
    """Gregorian literal fields, no exception-based evaluation of the target call."""
    need(3 <= len(n.args) <= 7 and not n.keywords)
    args = [literal(v) for v in n.args]
    need(all(type(v) is int for v in args))
    y, m, d, h, minute, sec, micro = args + [0] * (7 - len(args))
    need(
        1 <= y <= 9999
        and 1 <= m <= 12
        and 0 <= h < 24
        and 0 <= minute < 60
        and 0 <= sec < 60
        and 0 <= micro < 1000000
    )
    leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    need(1 <= d <= (31, 28 + leap, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[m - 1])
    return y, m, d, h, minute, sec, micro


def eager_call(n, origin, classes):
    key = origin(n.func)
    need(key.startswith("external:"))
    key = key[9:]
    kw = {k.arg: k.value for k in n.keywords}
    need(None not in kw and len(kw) == len(n.keywords) <= 12)
    if key == "datetime.datetime":
        valid_moment(n)
    elif key == "logging.getLogger":
        need(not kw and (not n.args or type(literal(only(n.args))) is str))
    elif key == "numpy.finfo":
        need(
            not kw and origin(only(n.args)) in ("external:numpy.float32", "external:numpy.float64")
        )
    elif key == "pydantic.create_model":
        title = literal(only(n.args))
        need(type(title) is str and title.isidentifier() and set(kw) == {"__base__"})
        need(classes[origin(kw["__base__"])][0] == "external:pydantic.BaseModel")
    elif key == "hypothesis.seed":
        need(not kw and type(literal(only(n.args))) is int)
    elif key == "hypothesis.given":
        need(
            kw
            and not n.args
            and all(
                isinstance(v, ast.Call)
                and origin(v.func)
                in {
                    "external:hypothesis.strategies.integers",
                    "external:hypothesis.strategies.floats",
                    "external:hypothesis.strategies.datetimes",
                    "external:hypothesis.extra.numpy.arrays",
                }
                for v in kw.values()
            )
        )
    elif key == "hypothesis.strategies.integers":
        lo, hi = map(literal, n.args)
        need(not kw and type(lo) is type(hi) is int and lo <= hi)
    elif key == "hypothesis.strategies.datetimes":
        need(
            not n.args
            and set(kw) == {"min_value", "max_value", "allow_imaginary"}
            and type(literal(kw["allow_imaginary"])) is bool
        )
        a, b = kw["min_value"], kw["max_value"]
        need(
            origin(a.func) == origin(b.func) == "external:datetime.datetime"
            and valid_moment(a) <= valid_moment(b)
        )
    elif key == "hypothesis.strategies.floats":
        need(not n.args)
        if set(kw) == {"min_value", "max_value"}:
            lower = kw["min_value"]
            need(lower.attr == "resolution" and origin(lower.value.func) == "external:numpy.finfo")
            bound = literal(kw["max_value"])
            need(type(bound) is int and 0 < bound < 1000000)
        else:
            need(kw.keys() <= {"width", "allow_subnormal", "allow_nan", "allow_infinity"})
            for option, v in kw.items():
                value = literal(v)
                need(
                    (type(value) is int and value in {16, 32, 64})
                    if option == "width"
                    else type(value) is bool
                )
    elif key == "hypothesis.extra.numpy.arrays":
        need(origin(only(n.args)) in ("external:numpy.float32", "external:numpy.float64"))
        need(kw.keys() <= {"shape", "elements"})
        shape = kw["shape"]
        if isinstance(shape, ast.Call):
            need(
                origin(shape.func) == "external:hypothesis.strategies.integers"
                and literal(shape.args[0]) > 0
            )
        else:
            need(type(literal(shape)) is int and literal(shape) > 0)
        if "elements" in kw:
            need(origin(kw["elements"].func) == "external:hypothesis.strategies.floats")
    else:
        raise ValueError("Unsupported eager call")


def inactive_headers(tree, names, classes):
    """Veto import-time callbacks and mutations, including on sibling declarations."""

    def origin(node):
        if isinstance(node, ast.Name):
            return names.get(node.id, "")
        if isinstance(node, ast.Attribute):
            return origin(node.value) + "." + node.attr
        raise ValueError("Dynamic startup expression")

    def type_term(n):
        if isinstance(n, ast.Name) and n.id in {
            "int",
            "str",
            "float",
            "tuple",
            "bool",
            "dict",
            "list",
        }:
            return n.id not in names
        if isinstance(n, ast.Call):
            return origin(n.func) == "external:pydantic.create_model"
        if isinstance(n, ast.Subscript):
            return True  # The child is visited separately.
        return origin(n) in classes or origin(n).removeprefix("external:") in _EAGER_TYPES

    builtins = {
        "str",
        "dict",
        "bool",
        "list",
        "int",
        "float",
        "tuple",
        "Exception",
        "classmethod",
        "staticmethod",
    }
    available = {}
    statements = body(tree)
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and stmt.module == "__future__":
            need(
                stmt is statements[0] and ast.unparse(stmt) == "from __future__ import annotations"
            )
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            for item in stmt.names:
                k = item.asname or item.name.partition(".")[0]
                available[k] = stmt.end_lineno
        elif isinstance(stmt, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            available[stmt.name] = stmt.end_lineno
        elif isinstance(stmt, (ast.Assign, ast.AnnAssign)):
            k = name(stmt.target if isinstance(stmt, ast.AnnAssign) else only(stmt.targets))
            available[k] = stmt.end_lineno
    need(
        not names.keys()
        & {"pytestmark", "pytest_plugins", "__test__", "classmethod", "staticmethod"}
    )
    pending = list(tree.body)
    while pending:
        n = pending.pop()
        if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            need(n.name not in {"classmethod", "staticmethod", "__getattr__", "__getattribute__"})
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            if n.id in builtins:
                need(n.id not in names)
            else:
                need(n.id in names and available[n.id] < n.lineno)
        if isinstance(n, ast.Dict):
            need(all(type(k) is ast.Constant for k in n.keys))
        if isinstance(n, ast.Attribute):
            if isinstance(n.value, ast.Call):
                need(
                    origin(n.value.func) == "external:numpy.finfo"
                    and n.attr in {"eps", "resolution"}
                )
            elif origin(n.value) in classes:
                base, fields = classes[origin(n.value)]
                need(base == "external:enum.Enum" and n.attr in fields)
            else:
                token = origin(n)
                need(token.startswith("external:") and token[9:] in _EAGER_TYPES | _FACTORIES)
        if isinstance(n, ast.Subscript):
            spec = origin(n.value)
            if spec == "external:typing.Optional":
                need(not isinstance(n.slice, ast.Tuple) and type_term(n.slice))
            elif spec == "external:typing.Union":
                need(
                    isinstance(n.slice, ast.Tuple)
                    and 2 <= len(n.slice.elts) <= 12
                    and all(map(type_term, n.slice.elts))
                )
            else:
                need(spec == "external:typing.Callable" and isinstance(n.slice, ast.Tuple))
                params, result = n.slice.elts
                need(type_term(result))
                need(
                    (isinstance(params, ast.Constant) and params.value is Ellipsis)
                    or (
                        isinstance(params, ast.List)
                        and len(params.elts) <= 12
                        and all(map(type_term, params.elts))
                    )
                )
        if isinstance(n, ast.expr):
            need(
                isinstance(
                    n,
                    (
                        ast.Constant,
                        ast.Call,
                        ast.Name,
                        ast.Attribute,
                        ast.Subscript,
                        ast.List,
                        ast.Tuple,
                        ast.Dict,
                    ),
                )
            )
        if isinstance(n, ast.stmt):
            need(
                isinstance(
                    n,
                    (
                        ast.Import,
                        ast.ImportFrom,
                        ast.ClassDef,
                        ast.FunctionDef,
                        ast.AsyncFunctionDef,
                        ast.Assign,
                        ast.AnnAssign,
                        ast.Pass,
                    ),
                )
                or isinstance(n, ast.Expr)
                and isinstance(n.value, ast.Constant)
            )
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in n.decorator_list:
                if isinstance(dec, ast.Call):
                    if origin(dec.func) == "external:hypothesis.given":
                        need(
                            {x.arg for x in dec.keywords} == {x.arg for x in n.args.args}
                            and not n.args.defaults
                        )
                    need(
                        origin(dec.func)
                        in {"external:hypothesis.given", "external:hypothesis.seed"}
                    )
                else:
                    need(name(dec) in {"classmethod", "staticmethod"} and dec.id not in names)
            pending.extend(
                child for child in ast.iter_child_nodes(n) if not isinstance(child, ast.stmt)
            )
            continue
        if isinstance(n, ast.ClassDef):
            need(not (n.keywords or n.type_params or n.decorator_list))
        if isinstance(n, ast.Call):
            eager_call(n, origin, classes)
        if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
            need(n.id not in {"classmethod", "staticmethod"})
        if isinstance(n, (ast.Attribute, ast.Subscript)):
            need(isinstance(n.ctx, ast.Load))
        if isinstance(n, ast.alias):
            need((n.asname or n.name.split(".")[0]) not in {"classmethod", "staticmethod"})
        pending.extend(ast.iter_child_nodes(n))


class Reached(Exception):
    """Stop unwinding when argument evaluation itself reached an edit."""


class Prefix:
    def __init__(self, rev, side, stops):
        self.rev = rev
        self.side = side
        self.stops = stops
        self.entries = {}
        self.certified = set()

    def prepare(self, entry):
        # Replay the test import to completion *once*. A subsequent child
        # publication can invalidate an earlier package attribute.
        if entry not in self.entries:
            scopes = {}
            result = resolve(self.rev.files, entry, revision=self.side)
            for change in result.events:
                ns = scopes.setdefault(change.owner, {})
                if change.action == "delete":
                    del ns[change.key]
                else:
                    ns[change.key] = change.origin
            need(scopes.get(entry) == result.names)
            self.entries[entry] = scopes
        self.scopes = self.entries[entry]
        self.checked = set()

    def scope(self, path):
        if path not in self.checked:
            tree = self.rev.tree(path)
            block(tree)
            need(
                not any(
                    isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and n.name.startswith(("pytest_", "setup_", "setUp"))
                    for n in tree.body
                )
            )
            self.checked.add(path)
        return self.scopes[path]

    def trace(self, sid):
        self.steps = []
        self.contracts = set()
        self.stack = []
        self.calls = self.work = 0
        path, _, key = sid.partition("::")
        self.prepare(path)
        need("." not in key and self.scope(path).get(key) == sid)
        fn = self.rev.node(sid)
        need(isinstance(fn, ast.FunctionDef) and not fn.args.args)
        self.steps.append(event("test", sid, fn, "Enter a plain test function."))
        try:
            self.call(sid, [], {}, False)
        except Reached:
            if path not in self.certified:
                classes = eager_classes(self.rev, self.scopes)
                for owner, namespace in self.scopes.items():
                    inactive_headers(self.rev.tree(owner), namespace, classes)
                self.certified.add(path)
            need(2 < len(self.steps) <= 32)
            last = self.steps[-1]
            need(last["symbol"].partition("::")[0] != path)
            return dict(target=last["symbol"], steps=self.steps, expression=last["site"].copy())
        raise ValueError("No changed statement")

    def add(self, phase, n, detail):
        need(len(self.steps) < 32)
        self.steps.append(event(phase, self.stack[-1], n, detail))

    def call(self, sym, args, kw, awaited, site=None):
        self.calls += 1
        need(self.calls <= 12 and len(self.stack) < 9 and sym not in self.stack)
        self.scope(sym.partition("::")[0])
        fn = self.rev.node(sym)
        need(isinstance(fn, ast.FunctionDef | ast.AsyncFunctionDef))
        need(isinstance(fn, ast.AsyncFunctionDef) == awaited)
        need(
            not fn.type_params
            and not any(isinstance(n, ast.Yield | ast.YieldFrom) for n in ast.walk(fn))
        )
        if "." not in sym.partition("::")[2]:
            need(not fn.decorator_list)
        env = bind(fn, args, kw)
        if site is not None:
            facts = ", ".join(f"{k}={describe(v)}" for k, v in env.items())
            self.add("invocation", site, f"{sym}({facts})")
        self.stack.append(sym)
        local = bound_names(fn)
        outcome = self.walk(body(fn), env, local)
        self.stack.pop()
        return outcome[0] if outcome else None

    def walk(self, statements, env, local):
        for stmt in statements:
            self.charge()
            if stmt is self.stops.get(self.stack[-1]):
                self.add("operation", stmt, "Enter the first changed statement. Result unknown.")
                raise Reached
            if isinstance(stmt, ast.If):
                answer = self.expr(stmt.test, env, local)
                if answer == Value("match"):
                    answer = True
                elif answer is None:
                    answer = False
                need(type(answer) is bool)
                self.add("guard", stmt.test, f"Condition is {answer}.")
                out = self.walk(stmt.body if answer else stmt.orelse, env, local)
                if out:
                    return out
            elif isinstance(stmt, ast.Assign):
                val = self.expr(stmt.value, env, local)
                lhs = only(stmt.targets)
                if isinstance(lhs, ast.Tuple):
                    need(type(val) is tuple)
                    for k, v in zip(lhs.elts, val, strict=True):
                        env[name(k)] = v
                else:
                    env[name(lhs)] = val
            elif isinstance(stmt, ast.ImportFrom):
                # A local import can only copy an already initialized member.
                # Loading another child would require a new execution timeline.
                from codeimpact.analyzer import module_name

                need(stmt.level == 0 and stmt.module and "." not in stmt.module)
                source = only(p for p in self.scopes if module_name(p) == stmt.module)
                alias = only(stmt.names)
                key = alias.asname or alias.name
                need(alias.name != "*" and not key.startswith("__") and key in local)
                v = self.global_value(source, alias.name)
                need(isinstance(v, Value) and v.kind in ("class", "callable"))
                env[key] = v
                self.add("import", stmt, f"Local {key} binds {v.key}.")
            elif isinstance(stmt, ast.Return):
                return (None if stmt.value is None else self.expr(stmt.value, env, local),)
            elif isinstance(stmt, ast.Expr):
                self.expr(stmt.value, env, local)
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                item = only(stmt.items)
                token = self.expr(item.context_expr, env, local)
                need(
                    token
                    == Value(
                        "manager",
                        "aiohttp.ClientSession"
                        if isinstance(stmt, ast.AsyncWith)
                        else "requests.Session",
                    )
                )
                self.contracts.add("http-session-v1")
                self.add("constructor", item.context_expr, f"Assume normal entry of {token.key}.")
                env[name(item.optional_vars)] = Value("session", token.key)
                self.walk(stmt.body, env, local)
                raise ValueError("No evidence beyond session exit")
            else:
                raise ValueError("Unknown or aborting statement")
        return ()

    def charge(self):
        self.work += 1
        need(self.work <= 400)

    def global_value(self, path, key):
        names = self.scope(path)
        if key in {"classmethod", "staticmethod", "list", "tuple", "isinstance", "zip"}:
            need(key not in names)
            return Value("primitive", key)
        identity = names.get(key, "")
        if identity.startswith("external:"):
            return Value("primitive", identity.removeprefix("external:"))
        if "::" in identity and not identity.startswith("value:"):
            if identity.endswith("::<module>"):
                return Value("module", identity.split("::")[0])
            fn = self.rev.node(identity)
            if isinstance(fn, ast.ClassDef):
                return Value("class", identity)
            return Value("callable", identity)
        # A single literal collection may feed a bounded random choice.
        need(identity == f"value:{path}::{key}")
        rows = self.rev.tree(path).body
        need(all(isinstance(n, (ast.Assign, ast.ImportFrom, ast.FunctionDef)) for n in rows))
        need(all(a.name != "*" for n in rows if isinstance(n, ast.ImportFrom) for a in n.names))
        n = only(n for n in rows if isinstance(n, ast.Assign) and name(only(n.targets)) == key)
        need(isinstance(n.value, ast.List) and 0 < len(n.value.elts) <= 64)
        return [literal(v) for v in n.value.elts]

    def attr(self, obj, key):
        need(isinstance(obj, Value) or type(obj) is str)
        if type(obj) is str:
            need(key == "upper")
            return Value("upper", obj)
        if obj.kind == "module":
            return self.global_value(obj.key, key)
        if obj.kind == "class":
            cls = self.rev.node(obj.key)
            path = obj.key.partition("::")[0]
            need(not (cls.bases or cls.keywords or cls.decorator_list or cls.type_params))
            members = body(cls)
            need(all(isinstance(m, ast.FunctionDef | ast.AsyncFunctionDef) for m in members))
            need(len(set(m.name for m in members)) == len(members))
            fn = only(m for m in members if m.name == key)
            dec = name(only(fn.decorator_list))
            need(dec in {"staticmethod", "classmethod"} and dec not in self.scope(path))
            need(all(not n.startswith("__") or n.endswith("__") for n in bound_names(fn) | {key}))
            for ref in ast.walk(fn):
                if isinstance(ref, (ast.Name, ast.Attribute, ast.arg)):
                    spelling = getattr(ref, "id", None) or getattr(ref, "attr", None) or ref.arg
                    need(not spelling.startswith("__") or spelling.endswith("__"))
            return Value("callable", obj.key + "." + key, (obj,) if dec == "classmethod" else ())
        if obj.kind == "primitive":
            return Value("primitive", obj.key + "." + key)
        if obj.kind == "table" and key == "shape":
            return (Value("count"), len(obj.items))
        if obj.kind == "memory" and key == "values":
            return Value("vector", items=(Value("count"),) * (len(obj.items) + 1))
        need(
            (obj.kind, key)
            in {
                ("table", "memory_usage"),
                ("table", "sort_values"),
                ("table", "reset_index"),
                ("loop", "run_until_complete"),
                ("session", "get"),
            }
        )
        return Value("method", key, (obj,))

    def expr(self, n, env, local, awaited=False):
        self.charge()
        path = self.stack[-1].partition("::")[0]
        if isinstance(n, ast.Await):
            need(not awaited and isinstance(n.value, ast.Call))
            return self.expr(n.value, env, local, True)
        if isinstance(n, ast.Name):
            if n.id in env:
                return env[n.id]
            need(n.id not in local)
            return self.global_value(path, n.id)
        if isinstance(n, ast.Constant):
            return literal(n)
        if isinstance(n, ast.Lambda):
            need(not (n.args.defaults or n.args.kwonlyargs or n.args.vararg or n.args.kwarg))
            return Value("lambda")
        if isinstance(n, ast.Attribute):
            return self.attr(self.expr(n.value, env, local), n.attr)
        if isinstance(n, ast.Subscript):
            obj = self.expr(n.value, env, local)
            i = self.expr(n.slice, env, local)
            if isinstance(obj, Value) and obj.kind == "vector":
                obj = obj.items
            if type(obj) is tuple:
                need(type(i) is int and 0 <= i < len(obj))
                return obj[i]
            need(isinstance(obj, Value) and obj.kind == "table" and type(i) is list)
            need(only(i) in obj.items)
            self.add("argument", n, f"Project column {i[0]!r}.")
            return Value("table", items=tuple(i))
        if isinstance(n, (ast.List, ast.Tuple)):
            need(len(n.elts) <= 32)
            values = [self.expr(v, env, local) for v in n.elts]
            return tuple(values) if isinstance(n, ast.Tuple) else values
        if isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values, strict=True):
                need(type(literal(k)) is str)
                self.expr(v, env, local)
            return Value("mapping")
        if isinstance(n, ast.BoolOp):
            for item in n.values:
                x = self.expr(item, env, local)
                need(type(x) is bool)
                if x == isinstance(n.op, ast.Or):
                    break
            return x
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            v = self.expr(n.operand, env, local)
            need(type(v) is bool)
            return not v
        if isinstance(n, ast.Compare):
            op = only(n.ops)
            need(isinstance(op, ast.Is | ast.IsNot) and literal(only(n.comparators)) is None)
            return (self.expr(n.left, env, local) is None) == isinstance(op, ast.Is)
        if isinstance(n, ast.IfExp):
            value = self.expr(n.test, env, local)
            need(type(value) is bool)
            return self.expr(n.body if value else n.orelse, env, local)
        if isinstance(n, ast.BinOp):
            need(isinstance(n.op, ast.Add | ast.Mult))
            for operand in [n.left, n.right]:
                need(self.expr(operand, env, local) == Value("count"))
            return Value("count")
        if isinstance(n, ast.Call):
            fn = self.expr(n.func, env, local)
            need(isinstance(fn, Value))
            if fn.kind == "method" and fn.key == "run_until_complete":
                need(not n.keywords and isinstance(only(n.args), ast.Call) and not awaited)
                self.contracts.add("async-loop-v1")
                self.add("activation", n, "Drive one explicit coroutine on a new event loop.")
                return self.expr(n.args[0], env, local, True)
            args = [self.expr(a, env, local) for a in n.args]
            kw = {}
            for k in n.keywords:
                need(k.arg is not None and k.arg not in kw)
                kw[k.arg] = self.expr(k.value, env, local)
            if fn.kind == "callable":
                return self.call(fn.key, [*fn.items, *args], kw, awaited, n)
            need(not awaited)
            return self.primitive(fn, args, kw, n)
        raise ValueError("Unknown expression")

    def primitive(self, fn, args, kw, n):
        if fn.kind == "upper":
            need(not args and not kw and fn.key.isascii() and fn.key.isalnum())
            return fn.key.upper()
        if fn.kind == "method":
            tab = only(fn.items)
            need(tab.kind == "table")
            if fn.key == "memory_usage":
                need(
                    not args
                    and set(kw) == {"index", "deep"}
                    and all(v is True for v in kw.values())
                )
                self.add("prerequisite", n, "Measure one index and the selected columns.")
                return Value("memory", items=tab.items)
            if fn.key == "sort_values":
                need(
                    only(args) in tab.items
                    and set(kw) == {"ascending"}
                    and type(kw["ascending"]) is bool
                )
            else:
                need(
                    fn.key == "reset_index" and not args and kw.get("drop") is True and len(kw) == 1
                )
            return tab
        need(fn.kind == "primitive")
        k = fn.key
        if k in {"pandas.DataFrame", "pandas.DataFrame.from_records"}:
            rows = only(args)
            cols = kw["columns"]
            need(type(rows) is list and 0 < len(rows) <= 32 and type(cols) is list and cols)
            need(all(type(x) is str for x in cols) and len(set(cols)) == len(cols))
            need(kw.keys() <= {"columns", "index"})
            if "index" in kw:
                need(
                    type(kw["index"]) is list
                    and len(kw["index"]) == len(rows)
                    and all(type(x) is str for x in kw["index"])
                )
            need(len({type(row) is tuple for row in rows}) == 1)
            need(k == "pandas.DataFrame" or (type(rows[0]) is tuple and "index" not in kw))
            for row in rows:
                cells = row if type(row) is tuple else (row,)
                need(len(cells) == len(cols) and all(type(c) in {float, int, str} for c in cells))
            self.contracts.add("pandas-columns-v1")
            self.add("constructor", n, f"Construct {len(rows)} rows with columns {cols!r}.")
            return Value("table", items=tuple(cols))
        if k == "numpy.arange":
            need(
                len(args) == 3
                and all(type(x) is int and abs(x) < 1000 for x in args)
                and args[2] > 0
            )
            need(kw == {"dtype": "int"} and len(range(*args)) <= 32)
            self.contracts.add("numpy-range-v1")
            return Value("array", items=tuple(range(*args)))
        need(not kw)
        if k == "zip":
            parts = [v.items if isinstance(v, Value) and v.kind == "array" else v for v in args]
            need(len(parts) == 2 and all(type(v) in (tuple, list) for v in parts))
            return Value("zip", items=tuple(zip(*parts, strict=False)))
        if k == "list":
            v = only(args)
            if isinstance(v, Value) and v.kind == "zip":
                need(isinstance(only(n.args), ast.Call))
                return list(v.items)
            need(type(v) in (list, str) and len(v) <= 32)
            return list(v)
        if k == "isinstance":
            val, typ = args
            need(
                type(val) in (type(None), list, tuple, str)
                and typ in (Value("primitive", "list"), Value("primitive", "tuple"))
            )
            return type(val).__name__ == typ.key
        if k == "re.search":
            pattern, text = args
            match = re.fullmatch(r"\^\[A-Z([^\x00-\x7F]*)0-9\]\{([1-9]),([1-9])\}\$", pattern)
            need(
                match
                and type(text) is str
                and text.isascii()
                and text.isalnum()
                and text.upper() == text
            )
            a, b = map(int, match.group(2, 3))
            need(a <= b)
            self.add("guard", n, f"ASCII letters or digits with length {len(text)} in {a}..{b}.")
            return Value("match") if a <= len(text) <= b else None
        if k == "random.choice":
            data = only(args)
            need(type(data) is list and data and all(type(s) is str for s in data))
            self.add("prerequisite", n, f"Select from {len(data)} literal strings. Value unknown.")
            return Value("string")
        need(not args)
        if k == "asyncio.new_event_loop":
            self.contracts.add("async-loop-v1")
            return Value("loop")
        need(k in ("requests.Session", "aiohttp.ClientSession"))
        return Value("manager", k)


def infer(pair, old, tests, selected, *, extra, revisions, cold=False):
    """No framework installation is inferred. Paths start at explicit test body entry."""
    pending = sorted(set(tests) - set(selected) - set(old.veto))
    if (
        not pending
        or len(pending) > 64
        or len(old.changes) > 24
        or len(pending) * len(old.changes) > 512
    ):
        return {}
    for rev in (pair.base, pair.head):
        if (
            len(rev.files) > LIMITS["files"]
            or not any(p.endswith("/__init__.py") for p in rev.files)
            or any(p.endswith("conftest.py") for p in rev.files)
        ):
            return {}
    from scripts import prism_process

    out = prism_process.infer(pair, old, pending, extra, revisions)
    pending = [s for s in pending if s not in out]
    # Bound the syntax inventory per entry, independently of earlier tests.
    # Changed statement nodes and active scopes must share the same revision.
    previous_entry = None
    for sid in pending:
        try:
            entry = sid.partition("::")[0]
            if cold or entry != previous_entry:
                previous_entry = entry
                ctx = Context(pair)
                stops = edits(ctx, old)
                if not stops["base"]:
                    return out
                walks = {k: Prefix(getattr(ctx, k), k, stops[k]) for k in ("base", "head")}
            a, b = (walks[k].trace(sid) for k in ("base", "head"))
            need(a["target"] == b["target"] and walks["base"].contracts == walks["head"].contracts)
            assumptions = sorted(walks["head"].contracts)
            kind = (
                "table"
                if "pandas-columns-v1" in assumptions
                else "session"
                if "http-session-v1" in assumptions
                else "prefix"
            )
            out[sid] = dict(action="add", kind=kind, assumptions=assumptions, before=a, after=b)
        except DECLINE:
            continue
    return out

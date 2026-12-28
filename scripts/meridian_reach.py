"""Propose revision-local paths from ordinary scoped calls to changed operations.

No runtime loading. The walk only inspects a first iteration or enclosing
protected block when the changed operation is reached *inside* that prefix.
"""

import ast
import re
from dataclasses import dataclass

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import prism_effects
from scripts.atlas_core import DECLINE, Context, body, event, module, name, only
from scripts.horizon_scope import bound_names
from scripts.meridian_reach_contract import BUILTINS, FRAMEWORK, Reference, describe, display
from scripts.meridian_reach_scope import Public, header
from scripts.prism_reach import bind, literal


class Found(Exception):
    pass


@dataclass(frozen=True)
class Names:
    writes: frozenset[str]
    reads: frozenset[str]


@dataclass
class Frame:
    symbol: str
    env: dict
    local: frozenset
    # Nested functions freeze only immutable, already initialized outer cells.
    captured: dict

    @property
    def path(self):
        return self.symbol.partition("::")[0]


def candidates(ctx, old):
    """Compare homologous first guards/returns or first attempts in a single try."""
    out = dict(base={}, head={})
    for c in old.changes:
        sid = c["symbol"]
        path, _, symbol = sid.partition("::")
        if (
            c["status"] != "modified"
            or c["path"] != path
            or symbol == "<module>"
            or "." in symbol
            or is_test_file(path)
        ):
            continue
        try:
            before, after = [r.node(sid) for r in (ctx.base, ctx.head)]
            for f, part in ((before, "before"), (after, "after")):
                require(
                    isinstance(f, ast.FunctionDef)
                    and not f.decorator_list
                    and c[part] == dict(line=f.lineno, end_line=f.end_lineno),
                    "Unowned change",
                )
            left, right = body(before), body(after)
            first = next(
                ((p, q) for p, q in zip(left, right, strict=False) if ast.dump(p) != ast.dump(q)),
                None,
            )
            if first is None:
                continue
            a, b = first
            if isinstance(a, ast.If) and isinstance(b, ast.If):
                ops = [a.test, b.test]
            elif isinstance(a, ast.Return) and isinstance(b, ast.Return):
                ops = [a.value, b.value]
            else:
                ops = []
                for rows in [left, right]:
                    trial = only(n for n in rows if isinstance(n, ast.Try))
                    stmt = trial.body[0]
                    require(
                        isinstance(stmt, (ast.Expr, ast.Assign))
                        and isinstance(stmt.value, ast.Call),
                        "Unowned protected call",
                    )
                    ops.append(stmt.value)
            require(ast.dump(ops[0]) != ast.dump(ops[1]), "Unchanged operation")
            # Changing a skipped operand does not establish a changed operation.
            require(
                not any(
                    isinstance(child, (ast.BoolOp, ast.IfExp))
                    for op in ops
                    for child in ast.walk(op)
                ),
                "Conditionally evaluated edit",
            )
            for side, op in zip(("base", "head"), ops, strict=True):
                out[side][sid] = op
        except DECLINE:
            continue
    return out


class Walk:
    def __init__(self, scope, stops, names=None):
        self.names = names if names is not None else {}
        self.scope = scope
        self.stops = stops
        self.frames = []
        self.assumptions = set()
        self.steps = []
        self.fuel = 300
        self.calls = 0
        self.owner = None
        self.members = {}
        self.fields = {}
        self.closures = {}
        self.observed = set()

    def emit(self, phase, node, detail, owner=None):
        require(len(self.steps) < 32, "Scoped event limit")
        self.steps.append(event(phase, owner or self.frames[-1].symbol, node, detail))

    def trace(self, sid):
        path, _, key = sid.partition("::")
        fn = self.scope.rev.node(sid)
        require(isinstance(fn, ast.FunctionDef) and not fn.decorator_list, "Unsupported test")
        require(fn.name.startswith("test_") and is_test_file(path), "Test discovery")
        self.emit("test", fn, "Enter the unchanged test.", sid)
        args = []
        setup = None
        requested = None
        if "." in key:
            cls = sid.rsplit(".", 1)[0]
            require(self.scope.classes[cls] == "testcase", "Uncertain test receiver")
            self.owner = Reference("instance:" + cls)
            self.members = {
                m.name: cls + "." + m.name
                for m in self.scope.rev.node(cls).body
                if isinstance(m, ast.FunctionDef)
            }
            setup = self.members.get("setUp")
            args = [self.owner]
            self.emit(
                "receiver",
                self.scope.rev.node(cls),
                "Unshadowed unittest.TestCase. Bind "
                + only(fn.args.args).arg
                + "="
                + self.owner.key,
                cls,
            )
        elif fn.args.args:
            arg = only(fn.args.args)
            requested = path + "::" + arg.arg
            require(requested in self.scope.providers, "Unowned fixture")
            self.assumptions.add("pytest-provider-v1")
        require(
            len(fn.args.args) == len(args) + int(requested is not None)
            and not fn.args.defaults
            and not (fn.args.posonlyargs or fn.args.kwonlyargs or fn.args.kwarg or fn.args.vararg),
            "Unexpected fixture or setup",
        )
        if self.scope.used_native:
            self.assumptions.add("native-package-v1")
        try:
            if setup:
                self.emit(
                    "setup", self.scope.rev.node(setup), "Initialize " + self.owner.key, setup
                )
                self.enter(setup, args, {})
            if requested:
                self.emit("fixture", arg, "Request local provider " + requested, sid)
                args.append(self.enter(requested, [], {}, provider=True))
            self.enter(sid, args, {})
        except Found:
            require(len(self.assumptions) <= 1, "Mixed external assumptions")
            last = self.steps[-1]
            return {
                "target": last["symbol"],
                "expression": last["site"].copy(),
                "steps": self.steps,
            }
        raise ValueError("No changed operation in this call prefix")

    def enter(self, sid, args, kw, *, provider=False, captured=None):
        self.calls += 1
        require(
            self.calls <= 12 and len(self.frames) < 8 and all(f.symbol != sid for f in self.frames),
            "Cyclic or deep call",
        )
        fn = self.scope.rev.node(sid)
        require(
            isinstance(fn, ast.FunctionDef)
            and (
                not fn.decorator_list
                or provider
                and sid in self.scope.providers
                and not fn.args.args
            )
            and not fn.type_params,
            "Unsupported invocation",
        )
        env = bind(fn, args, kw)
        self.frames.append(Frame(sid, env, self.lexical(fn).writes, captured or {}))
        try:
            if not (self.owner and sid == self.steps[0]["symbol"]):
                self.emit("argument", fn.args.args[0] if env else fn, describe(env))
            for stmt in body(fn):
                if isinstance(stmt, ast.Return):
                    result = self.read(stmt.value)
                    self.emit("return", stmt, "Return " + display(result))
                    return result
                self.step(stmt)
        finally:
            self.frames.pop()

    def lexical(self, fn):
        """An AST belongs to one revision of one request. Cache syntax only."""
        if fn in self.names:
            return self.names[fn]
        reads = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                reads.add(n.id)
            require(
                not isinstance(
                    n,
                    (
                        ast.Global,
                        ast.Nonlocal,
                        ast.Yield,
                        ast.YieldFrom,
                        ast.Await,
                        ast.TypeAlias,
                    ),
                ),
                "Deferred or escaped frame",
            )
            if isinstance(n, (ast.Name, ast.Attribute, ast.arg)):
                text = getattr(n, "id", None) or getattr(n, "arg", None) or n.attr
                require(not text.startswith("__") or text.endswith("__"), "Private identifier")
        names = Names(frozenset(bound_names(fn)), frozenset(reads))
        if len(self.names) < 128:
            self.names[fn] = names
        return names

    def closures_for(self, frame):
        return any(key.startswith(frame.symbol + ".") for key in self.closures)

    def define(self, n, *, container=""):
        frame = self.frames[-1]
        identity = frame.symbol + "." + container + n.name
        require(
            n is self.scope.rev.node(identity)
            and n.name not in frame.env
            and not n.type_params
            and identity not in self.closures,
            "Local callable ownership",
        )
        require(
            len(self.closures) < 6
            and len(n.args.args) <= 12
            and not (n.args.vararg or n.args.kwarg or n.args.kwonlyargs or n.args.posonlyargs),
            "Callable parameter shape",
        )
        wrapper = self.read(only(n.decorator_list)) if n.decorator_list else None
        for default in n.args.defaults:
            literal(default)
        for expr in [n.returns, *(a.annotation for a in n.args.args)]:
            if expr is not None:
                require(
                    not any(
                        isinstance(x, ast.Name) and (x.id in frame.local or x.id in frame.captured)
                        for x in ast.walk(expr)
                    ),
                    "Local annotation shadow",
                )
                header(expr, self.scope.modules[frame.path])
        outer = frame.local | set(frame.captured)
        lexical = self.lexical(n)
        keys = sorted((lexical.reads & outer) - lexical.writes)
        require(len(keys) <= 8, "Capture budget")
        capture = {k: (frame.env if k in frame.local else frame.captured)[k] for k in keys}
        require(
            all(
                type(x) in (int, bool, str, type(None), float, Reference)
                and x not in (Reference("empty list"), Reference("mapping"))
                for x in capture.values()
            ),
            "Mutable capture",
        )
        self.closures[identity] = capture
        value = Reference("local:" + identity)
        self.emit("definition", n, f"Define {identity}. " + describe(capture))
        if n.decorator_list:
            require(
                isinstance(wrapper, Reference) and wrapper.key.startswith("local:"),
                "Unowned decorator",
            )
            self.emit("invocation", n.decorator_list[0], "Apply " + wrapper.key)
            method = wrapper.key[6:]
            self.enter(method, [value], {}, captured=self.closures[method])
            raise ValueError("Decorator result is unknown")
        frame.env[n.name] = value

    def signature(self, node):
        # No live introspection. Permit one explicitly skipped parameter before the witness.
        frame = self.frames[-1]
        key, slot = map(name, node.target.elts)
        call = node.iter
        require(
            isinstance(call, ast.Call)
            and not (call.args or call.keywords)
            and isinstance(call.func, ast.Attribute)
            and call.func.attr == "items",
            "Unknown argument iterator",
        )
        source = self.read(call.func.value).key
        require(
            source.startswith("parameters:")
            and key != slot
            and key not in frame.env
            and slot not in frame.env,
            "Ambiguous parameter slots",
        )
        fn = self.scope.rev.node(source[11:])
        for index, param in enumerate(fn.args.args[:2]):
            annotation = Reference("inspect._empty")
            if param.annotation is not None:
                require(
                    name(param.annotation) in BUILTINS - {"range", "hasattr"},
                    "Unknown type ownership",
                )
                annotation = Reference(param.annotation.id)
            frame.env[key] = param.arg
            frame.env[slot] = Reference(f"parameter:{index}:" + source[11:])
            self.emit(
                "iteration",
                node.iter,
                f"Parameter {index + 1}, {param.arg} of {source[11:]} "
                f"with annotation {display(annotation)}.",
            )
            first = node.body[0]
            if (
                isinstance(first, ast.If)
                and not first.orelse
                and len(first.body) == 1
                and isinstance(first.body[0], ast.Continue)
                and isinstance(first.test, ast.Compare)
                and name(first.test.left) == key
                and isinstance(only(first.test.ops), ast.Eq)
                and literal(only(first.test.comparators)) == param.arg
            ):
                self.emit("guard", first.test, "Skip " + param.arg + " by literal name.")
                continue
            self.nested(node.body)
        raise ValueError("No supported parameter reaches the operation")

    def step(self, n):
        self.fuel -= 1
        require(self.fuel > 0, "Statement budget")
        frame = self.frames[-1]
        if isinstance(n, ast.FunctionDef):
            self.define(n)
        elif isinstance(n, ast.ClassDef):
            child = only(n.body)
            require(
                not (n.bases or n.type_params or n.keywords or n.decorator_list)
                and isinstance(child, ast.FunctionDef)
                and child.decorator_list
                and not child.name.startswith("_"),
                "Unknown local class execution",
            )
            self.emit("definition", n, "Enter plain class body " + n.name)
            self.define(child, container=n.name + ".")
            raise ValueError("Unestablished class completion")
        elif isinstance(n, ast.Assert):
            self.emit("prerequisite", n.test, "Evaluate assertion before any failure.")
            require(self.read(n.test) is True, "Unknown or failed assertion")
        elif isinstance(n, ast.Assign) and isinstance(only(n.targets), ast.Attribute):
            dest = only(n.targets)
            require(
                frame.symbol == self.members.get("setUp")
                and not dest.attr.startswith(FRAMEWORK)
                and dest.attr not in self.fields
                and dest.attr not in self.members,
                "Competing instance owner",
            )
            value = self.read(n.value)
            require(
                self.owner is not None and self.read(dest.value) == self.owner,
                "Unknown setup receiver",
            )
            self.fields[dest.attr] = value
            self.emit("storage", n, f"Write {self.owner.key}.{dest.attr}={display(value)}")
        elif isinstance(n, ast.Assign) and isinstance(only(n.targets), ast.Subscript):
            # Python evaluates the RHS before resolving the storage destination.
            self.read(n.value)
            raise ValueError("Unbounded container write")
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            key = name(only(n.targets)) if isinstance(n, ast.Assign) else name(n.target)
            if key in frame.env:
                require(
                    not self.closures_for(frame)
                    and isinstance(n.value, ast.IfExp)
                    and name(n.value.body) == key,
                    "Replaced local",
                )
            value = self.read(n.value)
            frame.env[key] = value
            self.emit("binding", n, f"Write {key}={display(value)}")
        elif isinstance(n, ast.Expr):
            self.read(n.value)
        elif isinstance(n, ast.ImportFrom):
            require(n.names[0].name != "*", "Function wildcard")
            temp = {}
            self.scope.request(n, frame.path, temp, local=True)
            for key, v in temp.items():
                require(key not in frame.env, "Replaced local import")
                frame.env[key] = self.use(v, frame)
        elif isinstance(n, ast.For) and isinstance(n.target, ast.Tuple):
            self.signature(n)
        elif isinstance(n, ast.For):
            require(
                isinstance(n.iter, ast.Call)
                and self.read(n.iter.func) == Reference("range")
                and not n.iter.keywords,
                "Unknown iteration",
            )
            count = self.read(only(n.iter.args))
            key = name(n.target)
            require(
                type(count) is int and 0 < count <= 10000 and key not in frame.env,
                "Empty or unknown range",
            )
            frame.env[key] = 0
            self.emit("iteration", n.iter, f"First element of range({count}) sets {key}=0.")
            self.nested(n.body)
        elif isinstance(n, ast.If):
            if isinstance(n.test, ast.NamedExpr):
                slot = name(n.test.target)
                value = self.read(n.test.value)
                require(
                    slot not in frame.env and value.key.startswith("parameters:"),
                    "Unknown assignment guard",
                )
                frame.env[slot] = value
                flag = bool(self.scope.rev.node(value.key[11:]).args.args)
            else:
                flag = self.read(n.test)
                if flag is None:
                    flag = False
            require(type(flag) is bool, "Unknown branch")
            self.emit("guard", n.test, "Condition is " + str(flag))
            chosen = n.body if flag else n.orelse
            if chosen:
                self.nested(chosen)
        elif isinstance(n, ast.Try):
            self.emit("prerequisite", n, "Enter protected body before any handler.")
            self.nested(n.body)
        elif isinstance(n, ast.With):
            item = only(n.items)
            value = self.read(item.context_expr)
            require(
                not item.optional_vars and value == Reference("expected-exception"),
                "Unknown context entry",
            )
            self.emit("prerequisite", item.context_expr, "Enter an unshadowed exception assertion.")
            self.nested(n.body)
        else:
            raise ValueError("First unsupported statement: " + type(n).__name__)

    def nested(self, rows):
        for stmt in rows:
            if isinstance(stmt, ast.Return):
                self.read(stmt.value)
                break
            self.step(stmt)
        raise ValueError("Control exits before the witness")

    def use(self, entry, frame):
        for path, n, key in entry.sources:
            symbol = (
                frame.symbol
                if path == frame.path and n not in self.scope.rev.tree(path).body
                else module(path)
            )
            if (symbol, n, key) not in self.observed:
                self.emit("import", n, f"Resolve {key} to {display(entry.value)}", symbol)
                if symbol == module(path):
                    self.observed.add((symbol, n, key))
        return entry.value

    def read(self, n):
        self.fuel -= 1
        require(self.fuel > 0, "Expression budget")
        f = self.frames[-1]
        target = n is self.stops.get(f.symbol)
        if isinstance(n, ast.Name):
            if n.id in f.local:
                result = f.env[n.id]
            elif n.id in f.captured:
                result = f.captured[n.id]
            elif n.id in BUILTINS:
                result = Reference(n.id)
            else:
                result = self.use(self.scope.modules[f.path][n.id], f)
        elif isinstance(n, ast.Constant):
            result = literal(n)
        elif isinstance(n, ast.List) and not n.elts:
            result = Reference("empty list")
        elif isinstance(n, ast.Dict):
            require(len(n.keys) <= 8, "Mapping budget")
            for k, v in zip(n.keys, n.values, strict=True):
                require(type(literal(k)) is str, "Unknown key")
                self.read(v)
            result = Reference("mapping")
        elif isinstance(n, ast.IfExp):
            flag = self.read(n.test)
            require(type(flag) is bool, "Conditional value")
            result = self.read(n.body if flag else n.orelse)
        elif isinstance(n, ast.BoolOp):
            require(
                isinstance(n.op, ast.And) and self.read(n.values[0]) is False,
                "Unknown short circuit",
            )
            result = False
        elif isinstance(n, ast.Attribute):
            value = self.read(n.value)
            if value == self.owner and self.owner is not None:
                if n.attr in self.fields:
                    result = self.fields[n.attr]
                elif n.attr in self.members and not n.attr.startswith(FRAMEWORK):
                    result = Reference("bound:" + self.members[n.attr])
                else:
                    require(
                        n.attr in {"assertEqual", "assertRaisesRegex"},
                        "Unknown test instance field",
                    )
                    result = Reference("unittest." + n.attr)
                if n.attr not in ("assertEqual", "assertRaisesRegex"):
                    self.emit("receiver", n, f"Lookup {value.key}.{n.attr} as {display(result)}")
            elif value.key.startswith("local:") and n.attr == "__doc__":
                require(
                    ast.get_docstring(self.scope.rev.node(value.key[6:]), clean=False) is None,
                    "Callable has documentation",
                )
                result = None
            elif value.key.startswith("signature:") and n.attr == "parameters":
                result = Reference("parameters:" + value.key[10:])
            elif value.key.startswith("parameter:"):
                position, origin = value.key[10:].split(":", 1)
                sig = self.scope.rev.node(origin).args
                param = sig.args[int(position)]
                offset = int(position) - len(sig.args) + len(sig.defaults)
                if n.attr == "annotation":
                    result = (
                        Reference(name(param.annotation))
                        if param.annotation
                        else Reference("inspect._empty")
                    )
                else:
                    require(n.attr == "_default", "Parameter field")
                    result = (
                        literal(sig.defaults[offset])
                        if offset >= 0
                        else Reference("inspect._empty")
                    )
            elif self.scope.classes.get(value.key) == "record":
                record = self.scope.rev.node(value.key)
                prop = only(
                    m
                    for m in record.body
                    if isinstance(m, ast.AnnAssign) and name(m.target) == n.attr
                )
                result = literal(prop.value)
                require(type(result) is bool, "Unknown dataclass field")
            elif value.key.endswith("::<module>"):
                result = self.use(self.scope.modules[value.key.partition("::")[0]][n.attr], f)
            else:
                result = Reference(value.key + "." + n.attr)
                require(
                    result.key
                    in {
                        "inspect.signature",
                        "inspect._empty",
                        "socket.socket",
                        "socket.AF_INET",
                        "socket.SOCK_STREAM",
                        "socket.create_connection",
                        "stream.settimeout",
                        "stream.connect",
                        "time.monotonic",
                        "time.sleep",
                    },
                    "Unsupported member",
                )
        elif isinstance(n, ast.Tuple):
            require(len(n.elts) <= 8, "Tuple limit")
            result = tuple(self.read(x) for x in n.elts)
            require(all(type(x) in (int, str, float) for x in result), "Unsupported tuple")
        elif isinstance(n, ast.UnaryOp):
            result = self.read(n.operand)
            if isinstance(n.op, ast.Not) and type(result) in (bool, int, str, type(None)):
                result = not result
            else:
                require(isinstance(n.op, ast.USub) and type(result) is int, "Unsupported unary")
                result = -result
        elif isinstance(n, ast.Compare):
            a = self.read(n.left)
            b = self.read(only(n.comparators))
            op = only(n.ops)
            if isinstance(op, ast.Eq):
                require(
                    type(a) in (int, str, bool, type(None)) and type(b) is type(a),
                    "Nonliteral comparison",
                )
                result = a == b
            else:
                require(
                    isinstance(op, (ast.Is, ast.IsNot))
                    and (b is None or b in (Reference("str"), Reference("inspect._empty"))),
                    "Unknown identity",
                )
                result = (a is None if b is None else a == b) != isinstance(op, ast.IsNot)
        elif isinstance(n, ast.Call):
            fun = self.read(n.func)
            require(
                isinstance(fun, Reference)
                and len(n.args) + len(n.keywords) <= 12
                and all(k.arg for k in n.keywords),
                "Dynamic invocation",
            )
            args = [self.read(a) for a in n.args]
            kw = {a.arg: self.read(a.value) for a in n.keywords}
            if not target:
                self.emit("invocation", n, "Invoke " + fun.key)
            if fun.key == "inspect.signature":
                argument = only(args)
                require(
                    not kw
                    and argument.key.startswith("local:")
                    and argument.key[6:] in self.closures,
                    "Unknown inspected callable",
                )
                result = Reference("signature:" + argument.key[6:])
            elif fun.key.startswith("local:"):
                require(not target, "Unknown changed callable")
                result = self.enter(fun.key[6:], args, kw, captured=self.closures[fun.key[6:]])
            elif fun.key.startswith("bound:"):
                require(not target and self.owner is not None, "Unknown bound call result")
                result = self.enter(fun.key.removeprefix("bound:"), [self.owner, *args], kw)
            elif "::" in fun.key:
                require(not target, "Unknown changed callee outcome")
                result = self.enter(fun.key, args, kw)
            else:
                result = self.external(fun.key, args, kw, target)
        else:
            raise ValueError("First unsupported operand: " + type(n).__name__)
        if target:
            detail = "Reach the edited operation with its prerequisites bound."
            if isinstance(n, ast.Call):
                detail = f"Enter edited call {fun.key} with {display(tuple(args))} {kw!r}."
            self.emit("operation", n, detail)
            raise Found
        return result

    def external(self, key, args, kw, target):
        if key == "unittest.assertRaisesRegex":
            exc, pattern = args
            require(
                not kw
                and self.scope.classes[exc.key] == "exception"
                and type(pattern) is str
                and 0 < len(pattern) <= 100
                and re.fullmatch(
                    r"(?:[A-Za-z0-9_ .`:\-]|\[(?:a-z|A-Z|0-9|\\d|_){1,8}\]\*?)+", pattern
                ),
                "Unverified exception context",
            )
            return Reference("expected-exception")
        if key == "hasattr":
            v, field = args
            require(
                target
                and not kw
                and type(field) is str
                and (
                    type(v) in (int, type(None), str)
                    or isinstance(v, Reference)
                    and (v.key.startswith("typing.") or v.key in BUILTINS)
                ),
                "Unknown attribute behavior",
            )
            return
        if key == "int":
            require(not kw and type(only(args)) is int, "Unknown integer conversion")
            return args[0]
        self.assumptions.add("socket-setup-v1")
        if key == "socket.socket":
            require(
                not target
                and not kw
                and args == [Reference("socket.AF_INET"), Reference("socket.SOCK_STREAM")],
                "Socket family",
            )
            return Reference("stream")
        if key in {"stream.settimeout", "time.sleep"}:
            require(
                not target and not kw and type(only(args)) in (int, float) and 0 <= args[0] <= 60,
                "Invalid delay",
            )
        elif key == "time.monotonic":
            require(not target and not args and not kw, "Unknown clock")
            return Reference("clock")
        else:
            require(
                target and key in {"stream.connect", "socket.create_connection"},
                "Unsupported operation",
            )
            address = only(args)
            require(
                isinstance(address, tuple)
                and len(address) == 2
                and type(address[0]) is str
                and type(address[1]) is int
                and 0 <= address[1] <= 65535,
                "Unknown destination",
            )
            if key == "stream.connect":
                require(not kw, "Connection arguments")
            else:
                require(
                    set(kw) == {"timeout"}
                    and type(kw["timeout"]) in (int, float)
                    and 0 <= kw["timeout"] <= 60,
                    "Connection timeout",
                )


def infer(pair, old, tests, eligible, *, extra=None, revisions=None, cold=False, unsupported=None):
    queue = sorted(set(eligible).intersection(tests) - set(old.veto))
    if not queue or len(queue) > 64 or len(old.changes) > 24 or len(queue) * len(old.changes) > 512:
        return {}
    result = {}
    entry = None
    for sid in queue:
        try:
            path = sid.partition("::")[0]
            if cold or entry != path:
                entry = None
                ctx = Context(pair)
                targets = candidates(ctx, old)
                if not targets["base"]:
                    return result
                scopes = {
                    k: Public(getattr(ctx, k), path, (extra or {}).get(k)) for k in ("base", "head")
                }
                names = {"base": {}, "head": {}}
                entry = path
            require(ast.dump(ctx.base.node(sid)) == ast.dump(ctx.head.node(sid)), "Changed test")
            walks = [
                Walk(scopes[k], targets[k], None if cold else names[k]) for k in ("base", "head")
            ]
            before, after = [w.trace(sid) for w in walks]
            require(
                before["target"] == after["target"]
                and walks[0].assumptions == walks[1].assumptions,
                "Asymmetric path",
            )
            if extra is not None or revisions is not None or walks[0].assumptions:
                prism_effects.runner(pair, extra, revisions)
            result[sid] = dict(
                action="add",
                kind="scoped-call",
                assumptions=sorted(walks[0].assumptions),
                before=before,
                after=after,
            )
        except DECLINE as e:
            if unsupported is not None:
                unsupported[sid] = str(e)[:160] or "Unproven scoped call"
    return result

"""Authenticate and consume a proposed scoped call from original source.

Reparse on every check. A claim does not supply a binding, return value,
receiver or branch result. A missing or extra transition fails the check.
"""

import ast

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import canonical_hash, require
from scripts import prism_guard
from scripts.atlas_core import DECLINE
from scripts.meridian_reach_contract import BUILTINS, FRAMEWORK, Reference, describe, display
from scripts.meridian_reach_owners import Owners
from scripts.prism_reach_check import argmap, class_tags, coords, declarations, fixed, rows, valid


class Complete(Exception):
    pass


def changed_syntax(old, owners, claim):
    """Check the nominated operation against exact declaration bounds on both sides."""
    sid = claim["before"]["target"]
    valid(sid == claim["after"]["target"] and "." not in sid.split("::")[1])
    [edit] = [d for d in old.changes if d["symbol"] == sid]
    valid(
        edit["status"] == "modified"
        and edit["path"] == sid.split("::")[0]
        and not is_test_file(edit["path"])
    )
    blocks = []
    for owner, part in zip(owners, ("before", "after"), strict=True):
        n = owner.nodes[sid]
        valid(isinstance(n, ast.FunctionDef) and not n.decorator_list)
        valid(edit[part] == {"line": n.lineno, "end_line": n.end_lineno})
        blocks.append(rows(n))
    left, right = blocks
    i = 0
    while ast.dump(left[i]) == ast.dump(right[i]):
        i += 1
    match left[i], right[i]:
        case ast.If(test=x), ast.If(test=y):
            result = (x, y)
        case ast.Return(value=x), ast.Return(value=y):
            result = (x, y)
        case _:
            result = []
            for block in blocks:
                [trial] = [n for n in block if type(n) is ast.Try]
                stmt = trial.body[0]
                valid(type(stmt) in (ast.Assign, ast.Expr) and type(stmt.value) is ast.Call)
                result.append(stmt.value)
    valid(ast.dump(result[0]) != ast.dump(result[1]))
    for op in result:
        valid(all(type(node) not in {ast.BoolOp, ast.IfExp} for node in ast.walk(op)))
    return result


class Reader:
    def __init__(self, owner, record, goal):
        self.source = owner
        self.goal = goal
        self.seen = set()
        self.limit = 300
        self.entry = None
        self.cls = None
        self.instance = {}
        self.nested = {}
        self.imported = set()
        self.calls = 0
        self.hypotheses = set()
        valid(set(record) == {"steps", "expression", "target"} and 2 <= len(record["steps"]) <= 32)
        valid(canonical_hash(record["expression"]) == canonical_hash(coords(goal)))
        self.pending = iter(record["steps"])

    def take(self, symbol, phase, node, detail):
        valid(len(detail) <= 400)
        expected = {"phase": phase, "symbol": symbol, "site": coords(node), "detail": detail}
        require(
            canonical_hash(next(self.pending)) == canonical_hash(expected),
            "Detached scoped-call evidence",
        )

    def audit(self, sid):
        path, _, symbol = sid.partition("::")
        test = self.source.nodes[sid]
        valid(
            is_test_file(path)
            and type(test) is ast.FunctionDef
            and test.name.startswith("test_")
            and not test.decorator_list
        )
        self.take(sid, "test", test, "Enter the unchanged test.")
        supplied = []
        provider = None
        if "." in symbol:
            cls = sid.rpartition(".")[0]
            valid(self.source.classes[cls] == "test")
            self.take(
                cls,
                "receiver",
                self.source.nodes[cls],
                "Unshadowed unittest.TestCase. Bind " + test.args.args[0].arg + "=instance:" + cls,
            )
            self.entry = Reference("instance:" + cls)
            self.cls = cls
            supplied.append(self.entry)
        elif test.args.args:
            [arg] = test.args.args
            provider = self.source.fixtures[arg.arg]
            self.hypotheses.add("pytest-provider-v1")
        valid(
            len(test.args.args) == len(supplied) + bool(provider)
            and not (
                test.args.defaults
                or test.args.posonlyargs
                or test.args.kwonlyargs
                or test.args.vararg
                or test.args.kwarg
            )
        )
        if self.source.external:
            self.hypotheses.add("native-package-v1")
        try:
            if self.cls and self.cls + ".setUp" in self.source.nodes:
                init = self.cls + ".setUp"
                self.take(init, "setup", self.source.nodes[init], "Initialize " + self.entry.key)
                self.function(init, [self.entry], {})
            if provider:
                self.take(sid, "fixture", arg, "Request local provider " + provider)
                supplied.append(self.function(provider, [], {}, request=True))
            self.function(sid, supplied, {})
        except Complete:
            valid(not list(self.pending) and len(self.hypotheses) <= 1)
            return sorted(self.hypotheses)
        raise ValueError("Missing consumption")

    @staticmethod
    def locals(fn):
        # Conservatively include targets from enclosed frames.
        result = set()
        for part in ast.walk(fn):
            if isinstance(part, (ast.Nonlocal, ast.Global, ast.Yield, ast.YieldFrom)):
                raise ValueError("Escaped cell")
            if isinstance(part, ast.Name) and not isinstance(part.ctx, ast.Load):
                result.add(part.id)
            elif isinstance(part, ast.arg):
                result.add(part.arg)
            elif isinstance(part, ast.alias):
                result.add(part.asname or part.name.split(".")[0])
            elif isinstance(part, ast.MatchMapping):
                result.add(part.rest)
            elif hasattr(part, "name") and part is not fn:
                result.add(part.name)
        return result

    def function(self, sid, values, kwargs, *, request=False, outer=None):
        self.calls += 1
        valid(self.calls <= 12 and sid not in self.seen and len(self.seen) < 8)
        self.seen.add(sid)
        f = self.source.nodes[sid]
        valid(type(f) is ast.FunctionDef and not f.type_params)
        if request:
            valid(f.decorator_list and not f.args.args and sid in self.source.fixtures.values())
        else:
            valid(not f.decorator_list)
        class_tags(f)
        syntax = frozenset(ast.walk(f))
        valid(not any(isinstance(n, (ast.Await, ast.TypeAlias)) for n in syntax))
        bindings = argmap(f, values, kwargs)
        local = (
            declarations(f)
            if not any(isinstance(p, ast.NamedExpr) for p in syntax)
            else self.locals(f)
        )
        outer = outer or {}
        if not (self.entry and len(self.seen) == 1 and f.name.startswith("test_")):
            self.take(sid, "argument", f.args.args[0] if bindings else f, describe(bindings))
        path = sid.partition("::")[0]
        scope = self.source.bindings[path]

        def obtain(slot):
            v, imports = slot
            for location, stmt, alias in imports:
                owner = sid if location == path and stmt in syntax else location + "::<module>"
                stamp = owner, tuple(coords(stmt)), alias
                if stamp not in self.imported:
                    self.take(owner, "import", stmt, f"Resolve {alias} to {display(v)}")
                    if owner.endswith("::<module>"):
                        self.imported.add(stamp)
            return v

        def operand(node):
            self.limit -= 1
            valid(self.limit >= 0)
            terminal = node is self.goal
            match node:
                case ast.Constant():
                    value = fixed(node)
                case ast.Name(id=key) if key in local:
                    value = bindings[key]
                case ast.Name(id=key) if key in outer:
                    value = outer[key]
                case ast.Name(id=key) if key in scope:
                    value = obtain(scope[key])
                case ast.Name(id=key) if key in {
                    "str",
                    "float",
                    "int",
                    "type",
                    "list",
                    "bool",
                    "Exception",
                    "hasattr",
                    "range",
                }:
                    value = Reference(key)
                case ast.List(elts=[]):
                    value = Reference("empty list")
                case ast.Dict(keys=keys, values=children) if len(keys) <= 8:
                    for k, child in zip(keys, children, strict=True):
                        valid(type(fixed(k)) is str)
                        operand(child)
                    value = Reference("mapping")
                case ast.IfExp(test=check, body=a, orelse=b):
                    selected = operand(check)
                    valid(type(selected) is bool)
                    value = operand(a if selected else b)
                case ast.BoolOp(op=ast.And(), values=parts):
                    valid(operand(parts[0]) is False)
                    value = False
                case ast.Tuple(elts=items) if len(items) <= 8:
                    value = tuple(map(operand, items))
                    valid(all(type(x) in (str, int, float) for x in value))
                case ast.UnaryOp(op=ast.Not(), operand=item):
                    v = operand(item)
                    valid(type(v) in (str, int, bool, type(None)))
                    value = not v
                case ast.UnaryOp(op=ast.USub(), operand=item):
                    v = operand(item)
                    valid(type(v) is int)
                    value = -v
                case ast.Attribute(value=base, attr=key):
                    obj = operand(base)
                    valid(isinstance(obj, Reference))
                    if obj == self.entry:
                        if key in self.instance:
                            value = self.instance[key]
                        elif key in ("assertRaisesRegex", "assertEqual"):
                            value = Reference("unittest." + key)
                        else:
                            method = self.cls + "." + key
                            valid(
                                not key.startswith(FRAMEWORK)
                                and type(self.source.nodes[method]) is ast.FunctionDef
                            )
                            value = Reference("bound:" + method)
                        if key not in ("assertEqual", "assertRaisesRegex"):
                            self.take(
                                sid, "receiver", node, f"Lookup {obj.key}.{key} as {display(value)}"
                            )
                    elif obj.key.startswith("local:") and key == "__doc__":
                        valid(
                            ast.get_docstring(self.source.nodes[obj.key[6:]], clean=False) is None
                        )
                        value = None
                    elif obj.key.startswith("signature:") and key == "parameters":
                        value = Reference("parameters:" + obj.key.split(":", 1)[1])
                    elif obj.key.startswith("parameter:"):
                        _, position, subject = obj.key.split(":", 2)
                        signature = self.source.nodes[subject].args
                        position = int(position)
                        value = Reference("inspect._empty")
                        if key == "annotation":
                            syntax = signature.args[position].annotation
                            if syntax is not None:
                                valid(
                                    isinstance(syntax, ast.Name)
                                    and syntax.id in BUILTINS - {"range", "hasattr"}
                                )
                                value = Reference(syntax.id)
                        else:
                            valid(key == "_default")
                            if len(signature.defaults) >= len(signature.args) - position:
                                value = fixed(signature.defaults[position - len(signature.args)])
                    elif self.source.classes.get(obj.key) == "data":
                        [field] = [
                            m
                            for m in self.source.nodes[obj.key].body
                            if isinstance(m, ast.AnnAssign) and m.target.id == key
                        ]
                        value = fixed(field.value)
                        valid(type(value) is bool)
                    elif obj.key.endswith("::<module>"):
                        value = obtain(self.source.bindings[obj.key.split("::")[0]][key])
                    else:
                        valid(
                            key
                            in {
                                "inspect": {"signature", "_empty"},
                                "time": {"sleep", "monotonic"},
                                "socket": {"socket", "AF_INET", "SOCK_STREAM", "create_connection"},
                                "stream": {"connect", "settimeout"},
                            }[obj.key]
                        )
                        value = Reference(obj.key + "." + key)
                case ast.Compare(left=a, ops=[op], comparators=[b]):
                    x, y = operand(a), operand(b)
                    if type(op) in (ast.Is, ast.IsNot):
                        valid(y in (None, Reference("str"), Reference("inspect._empty")))
                        value = (x == y) if type(op) is ast.Is else (x != y)
                    else:
                        valid(
                            type(op) is ast.Eq
                            and type(x) is type(y)
                            and type(x) in (str, int, bool, type(None))
                        )
                        value = x == y
                case ast.Call(func=fn, args=args, keywords=opts):
                    target = operand(fn)
                    valid(
                        isinstance(target, Reference)
                        and len(args) + len(opts) <= 12
                        and all(o.arg for o in opts)
                    )
                    args = list(map(operand, args))
                    options = {o.arg: operand(o.value) for o in opts}
                    if not terminal:
                        self.take(sid, "invocation", node, "Invoke " + target.key)
                    if target.key == "inspect.signature":
                        [fun] = args
                        valid(
                            not options
                            and fun.key.startswith("local:")
                            and fun.key[6:] in self.nested
                        )
                        value = Reference("signature:" + fun.key[6:])
                    elif target.key.startswith("local:"):
                        valid(not terminal)
                        key = target.key.split(":", 1)[1]
                        value = self.function(key, args, options, outer=self.nested[key])
                    elif target.key.startswith("bound:"):
                        valid(self.entry and not terminal)
                        args.insert(0, self.entry)
                        value = self.function(target.key[6:], args, options)
                    elif target.key in self.source.nodes:
                        valid(not terminal)
                        value = self.function(target.key, args, options)
                    else:
                        value = self.library(target.key, args, options, terminal)
                case _:
                    raise ValueError("Unverified operand")
            if terminal:
                self.take(
                    sid,
                    "operation",
                    node,
                    f"Enter edited call {target.key} with {display(tuple(args))} {options!r}."
                    if isinstance(node, ast.Call)
                    else "Reach the edited operation with its prerequisites bound.",
                )
                raise Complete
            return value

        def define(child, owner=f):
            key = sid + ("." + owner.name if owner is not f else "") + "." + child.name
            valid(
                sum(
                    isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == child.name
                    for n in owner.body
                )
                == 1
                and child in owner.body
            )
            valid(
                child.name not in bindings
                and not child.type_params
                and key not in self.nested
                and len(self.nested) < 6
            )
            sig = child.args
            valid(
                len(sig.args) <= 12
                and not (sig.vararg or sig.kwarg or sig.posonlyargs or sig.kwonlyargs)
            )
            if child.decorator_list:
                [decorator] = child.decorator_list
                wrapper = operand(decorator)
            for default in sig.defaults:
                fixed(default)
            for annotation in [child.returns, *[x.annotation for x in sig.args]]:
                if annotation is None:
                    continue
                for part in ast.walk(annotation):
                    if isinstance(part, ast.Name):
                        valid(part.id not in local and part.id not in outer)
                self.source.type_of(annotation, scope)
            lexical = self.locals(child)
            captured = {}
            for term in ast.walk(child):
                if (
                    isinstance(term, ast.Name)
                    and isinstance(term.ctx, ast.Load)
                    and term.id not in lexical
                ):
                    if term.id in local:
                        captured[term.id] = bindings[term.id]
                    elif term.id in outer:
                        captured[term.id] = outer[term.id]
            valid(len(captured) <= 8)
            for x in captured.values():
                valid(
                    type(x) in (int, bool, float, type(None), str, Reference)
                    and x not in [Reference("empty list"), Reference("mapping")]
                )
            captured = dict(sorted(captured.items()))
            self.nested[key] = captured
            self.source.nodes[key] = child
            ref = Reference("local:" + key)
            self.take(sid, "definition", child, f"Define {key}. " + describe(captured))
            if child.decorator_list:
                valid(wrapper.key.startswith("local:"))
                self.take(sid, "invocation", decorator, "Apply " + wrapper.key)
                self.function(wrapper.key[6:], [ref], {}, outer=self.nested[wrapper.key[6:]])
                raise ValueError("Unknown decorated binding")
            bindings[child.name] = ref

        def replay(block, top=False):
            for item in block:
                self.limit -= 1
                valid(self.limit >= 0)
                match item:
                    case ast.Return(value=v):
                        returned = operand(v)
                        valid(top)
                        self.take(sid, "return", item, "Return " + display(returned))
                        return returned
                    case ast.FunctionDef():
                        define(item)
                    case ast.ClassDef(
                        name=key,
                        bases=[],
                        keywords=[],
                        decorator_list=[],
                        type_params=[],
                        body=[ast.FunctionDef() as method],
                    ):
                        valid(
                            item in f.body
                            and method.decorator_list
                            and not method.name.startswith("_")
                        )
                        valid(
                            sum(
                                isinstance(m, (ast.FunctionDef, ast.ClassDef)) and m.name == key
                                for m in f.body
                            )
                            == 1
                        )
                        self.take(sid, "definition", item, "Enter plain class body " + key)
                        define(method, item)
                        raise ValueError("Class creation not established")
                    case ast.Assert(test=condition):
                        self.take(
                            sid, "prerequisite", condition, "Evaluate assertion before any failure."
                        )
                        valid(operand(condition) is True)
                    case ast.Assign(targets=[ast.Attribute(value=obj, attr=field)], value=expr):
                        valid(
                            self.cls
                            and sid == self.cls + ".setUp"
                            and field not in self.instance
                            and not field.startswith(FRAMEWORK)
                        )
                        valid(self.cls + "." + field not in self.source.nodes)
                        content = operand(expr)
                        valid(operand(obj) == self.entry)
                        self.instance[field] = content
                        self.take(
                            sid,
                            "storage",
                            item,
                            f"Write {self.entry.key}.{field}={display(content)}",
                        )
                    case ast.Assign(targets=[ast.Subscript()], value=expr):
                        operand(expr)
                        raise ValueError("Unresolved mutation")
                    case (
                        ast.Assign(targets=[ast.Name(id=key)], value=expr)
                        | ast.AnnAssign(target=ast.Name(id=key), value=expr)
                    ):
                        if key in bindings:
                            valid(not any(s.startswith(sid + ".") for s in self.nested))
                            valid(
                                type(expr) is ast.IfExp
                                and type(expr.body) is ast.Name
                                and expr.body.id == key
                            )
                        bindings[key] = operand(expr)
                        self.take(sid, "binding", item, f"Write {key}={display(bindings[key])}")
                    case ast.Expr(value=expr):
                        operand(expr)
                    case ast.ImportFrom(names=aliases):
                        valid(all(a.name != "*" for a in aliases))
                        for key, slot in self.source.links(path, item, local=True):
                            valid(key not in bindings and not key.startswith("pytest_"))
                            bindings[key] = obtain(slot)
                    case ast.For(
                        target=ast.Tuple(elts=[ast.Name(id=left), ast.Name(id=right)]),
                        iter=ast.Call(
                            func=ast.Attribute(value=owner, attr="items"), args=[], keywords=[]
                        ),
                    ):
                        valid(left != right and left not in bindings and right not in bindings)
                        data = operand(owner)
                        valid(data.key.startswith("parameters:"))
                        origin = data.key.split(":", 1)[1]
                        signature = self.source.nodes[origin].args
                        for i, arg in enumerate(signature.args[:2]):
                            bindings[left] = arg.arg
                            bindings[right] = Reference(f"parameter:{i}:" + origin)
                            desc = "inspect._empty"
                            if arg.annotation is not None:
                                valid(
                                    type(arg.annotation) is ast.Name
                                    and arg.annotation.id in BUILTINS - {"range", "hasattr"}
                                )
                                desc = arg.annotation.id
                            self.take(
                                sid,
                                "iteration",
                                item.iter,
                                f"Parameter {i + 1}, {arg.arg} of {origin} with annotation {desc}.",
                            )
                            match item.body[0]:
                                case ast.If(
                                    test=ast.Compare(
                                        left=ast.Name(id=k),
                                        ops=[ast.Eq()],
                                        comparators=[ast.Constant(value=skip)],
                                    ),
                                    body=[ast.Continue()],
                                    orelse=[],
                                ) if k == left and arg.arg == skip:
                                    self.take(
                                        sid,
                                        "guard",
                                        item.body[0].test,
                                        "Skip " + arg.arg + " by literal name.",
                                    )
                                case _:
                                    replay(item.body)
                        raise ValueError("Unproved parameter")
                    case ast.For(
                        target=ast.Name(id=key), iter=ast.Call(func=fun, args=[arg], keywords=[])
                    ):
                        valid(operand(fun) == Reference("range"))
                        upper = operand(arg)
                        valid(type(upper) is int and 1 <= upper <= 10000 and key not in bindings)
                        bindings[key] = 0
                        self.take(
                            sid,
                            "iteration",
                            item.iter,
                            f"First element of range({upper}) sets {key}=0.",
                        )
                        replay(item.body)
                    case ast.If(test=condition):
                        if isinstance(condition, ast.NamedExpr):
                            key = condition.target.id
                            value = operand(condition.value)
                            valid(key not in bindings and value.key.startswith("parameters:"))
                            bindings[key] = value
                            decision = bool(self.source.nodes[value.key.split(":", 1)[1]].args.args)
                        else:
                            decision = operand(condition)
                            if decision is None:
                                decision = False
                        valid(type(decision) is bool)
                        self.take(sid, "guard", condition, "Condition is " + str(decision))
                        chosen = item.body if decision else item.orelse
                        if chosen:
                            replay(chosen)
                    case ast.Try():
                        self.take(
                            sid, "prerequisite", item, "Enter protected body before any handler."
                        )
                        replay(item.body)
                    case ast.With(items=[ast.withitem(context_expr=manager, optional_vars=None)]):
                        valid(operand(manager) == Reference("expected-exception"))
                        self.take(
                            sid, "prerequisite", manager, "Enter an unshadowed exception assertion."
                        )
                        replay(item.body)
                    case _:
                        raise ValueError("Missing prerequisite")
            valid(top)

        try:
            return replay(rows(f), True)
        finally:
            self.seen.remove(sid)

    def library(self, key, args, kwargs, terminal):
        if key == "hasattr":
            obj, attr = args
            valid(not kwargs and terminal and type(attr) is str)
            valid(
                type(obj) in (int, str, type(None))
                or isinstance(obj, Reference)
                and (obj.key.startswith("typing.") or obj.key in BUILTINS)
            )
            return
        if key == "int":
            [v] = args
            valid(not kwargs and type(v) is int)
            return v
        if key == "unittest.assertRaisesRegex":
            exc, pattern = args
            valid(
                not kwargs
                and self.source.classes[exc.key] == "exception"
                and type(pattern) is str
                and 1 <= len(pattern) <= 100
            )
            # Tokenize a small assertion syntax. Never compile the supplied pattern.
            while pattern:
                if pattern[0] != "[":
                    valid(pattern[0].isascii() and (pattern[0].isalnum() or pattern[0] in "_ .`:-"))
                    pattern = pattern[1:]
                    continue
                spec, close, pattern = pattern[1:].partition("]")
                valid(close and spec)
                width = 0
                while spec:
                    token = next(t for t in ("a-z", "A-Z", "0-9", r"\d", "_") if spec.startswith(t))
                    spec = spec[len(token) :]
                    width += 1
                valid(width <= 8)
                pattern = pattern.removeprefix("*")
            return Reference("expected-exception")
        self.hypotheses.add("socket-setup-v1")
        if terminal:
            [address] = args
            host, port = address
            valid(
                isinstance(address, tuple)
                and type(host) is str
                and type(port) is int
                and 0 <= port <= 65535
            )
            if key == "stream.connect":
                valid(not kwargs)
            else:
                valid(key == "socket.create_connection" and list(kwargs) == ["timeout"])
                valid(type(kwargs["timeout"]) in (int, float) and 0 <= kwargs["timeout"] <= 60)
            return
        valid(not kwargs)
        if key == "socket.socket":
            valid([x.key for x in args] == ["socket.AF_INET", "socket.SOCK_STREAM"])
            return Reference("stream")
        if key == "time.monotonic":
            valid(not args)
            return Reference("clock")
        [duration] = args
        valid(
            key in ("stream.settimeout", "time.sleep")
            and type(duration) in (int, float)
            and 0 <= duration <= 60
        )


def verify(pair, old, sid, row, *, extra=None, revisions=None):
    try:
        valid(
            set(row) == {"action", "kind", "assumptions", "before", "after"}
            and row["action"] == "add"
            and row["kind"] == "scoped-call"
        )
        valid(sid not in old.veto and len(old.changes) <= 24)
        owners = [
            Owners(getattr(pair, side).files, sid.split("::")[0], (extra or {}).get(side))
            for side in ("base", "head")
        ]
        valid(ast.dump(owners[0].nodes[sid]) == ast.dump(owners[1].nodes[sid]))
        goals = changed_syntax(old, owners, row)
        for owner, goal, side in zip(owners, goals, ("before", "after"), strict=True):
            valid(Reader(owner, row[side], goal).audit(sid) == row["assumptions"])
        if extra is not None or revisions is not None or row["assumptions"]:
            prism_guard.runner(pair, extra, revisions)
    except DECLINE as exc:
        raise ValueError(f"Invalid scoped call: {exc}") from exc

"""One bounded query per caller. Reuse the analyzer's exact expression and frame model."""

import ast
from http import HTTPStatus
from pathlib import PurePosixPath

from codeimpact.arguments import (
    NONE,
    Frame,
    Query,
    Value,
    literal,
)
from codeimpact.partial_bindings import dotted
from scripts import http_response_contracts as contract
from scripts.http_flow import CONTEXTS, DEPTH, ITEMS, Fact, Work, comparison, exact
from scripts.http_response_scope import BUILTINS, MEMBERS, external, scalar, where
from scripts.postponed_imports import Unsupported, plain, require
from scripts.retry_contracts import FUNCTIONS

MAX_STEPS = 3072
MAX_STATEMENTS = 160
METHODS = {
    "monkeypatch": {"setattr"},
    "headers": {"get"},
    "dict": {"get"},
    "client": {"get", "post", "put", "delete", "head", "options"},
    "generator": {"__anext__"},
    "literal": {"upper", "strip", "isdigit"},
}


def predicate(left, op, right):
    if isinstance(op, (ast.Is, ast.IsNot)) and right is NONE:
        require(left.kind != "opaque")
        return (left is NONE) == isinstance(op, ast.Is)
    if right.kind == "dict":
        require(isinstance(op, (ast.In, ast.NotIn)) and type(scalar(left)) is str)
        return (scalar(left) in right.fields) == isinstance(op, ast.In)
    if isinstance(op, (ast.In, ast.NotIn)):
        require(right.kind in {"tuple", "list", "frozenset"})
        other = Fact("tuple", tuple(map(scalar, right.items)))
    else:
        other = exact(scalar(right))
    return comparison(exact(scalar(left)), op, other)


def bind(fn, args, kwargs):
    spec = fn.args
    require(not (spec.posonlyargs or spec.kwarg or spec.vararg))
    params = [p.arg for p in spec.args + spec.kwonlyargs]
    require(len(args) <= len(spec.args) and len(set(params)) == len(params) <= ITEMS)
    env = dict(zip(params, args, strict=False))
    require(kwargs.keys() <= set(params) - env.keys())
    env.update(kwargs)
    defaults = [None] * (len(spec.args) - len(spec.defaults)) + spec.defaults + spec.kw_defaults
    for name, default in zip(params, defaults, strict=True):
        if name not in env:
            require(isinstance(default, ast.Constant))
            env[name] = literal(exact(default.value).value)
    return env


def shape(node):
    """Only evaluated expression nodes count towards the operation edit."""
    if isinstance(node, ast.Call):
        return ("call", len(node.args), tuple(k.arg for k in node.keywords))
    if isinstance(node, ast.Attribute):
        return ("read", node.attr)
    if isinstance(node, (ast.Name, ast.Constant)):
        return ast.dump(node)
    if isinstance(node, (ast.BoolOp, ast.UnaryOp, ast.BinOp)):
        return type(node.op).__name__
    return type(node).__name__


class Dispatch(Query):
    def __init__(self, scope, sid):
        self.scope = scope
        self.sid = sid
        self.work = Work(remaining=MAX_STEPS, statements=MAX_STATEMENTS)
        self.frames, self.hops, self.seen = [], [], []
        self.patches, self.closures, self.delivered = {}, {}, {}
        self.advanced = set()
        self.ops, self.setups = {}, {}
        self.responses = {}
        self.delay, self.decision, self.seconds, self.reply = None, None, None, None
        self.loop = None
        self.attempts = None
        self.limit = self.increment = None

    @property
    def frame(self):
        return self.frames[-1]

    def tick(self):
        self.work.use(len(self.frames))

    def mark(self, key, node, sid=None):
        self.ops[key] = where(sid or self.frame.sid, node)

    def witness(self, node, start):
        return {
            "path": [f.sid for f in self.frames],
            "hops": self.hops.copy(),
            "site": where(self.frame.sid, node),
            "syntax": ast.dump(node),
            "reached": [token for sid, token in self.seen[start:] if sid == self.frame.sid],
        }

    def received(self, value, node):
        require(self.loop is self.frame and not self.delay and self.reply is None)
        self.limit = None
        for key in ("status", "headers", "decision", "return", "exhaustion"):
            self.ops.pop(key, None)
        self.mark("send", node)
        self.ops["response"] = self.responses[value]
        self.reply = value

    def sleep(self, node, seconds):
        require(self.reply and self.decision and "status" in self.ops and "headers" in self.ops)
        require(type(seconds) in (int, float) and seconds >= 0 and not self.delay)
        self.mark("delay", node)
        self.delay = self.witness(node, self.start)
        require(("read", "headers") in self.delay["reached"])
        self.seconds = seconds

    def exhaustion(self, frame, node):
        """Remember a counter only when the loop actually tests it against a limit."""
        if not self.reply or self.decision or len(node.ops) != 1:
            return
        left, right = node.left, node.comparators[0]
        if not (
            isinstance(node.ops[0], ast.GtE)
            and isinstance(left, ast.Attribute)
            and isinstance(right, ast.Attribute)
            and left.attr != right.attr
            and isinstance(left.value, ast.Name)
            and dotted(left.value) == dotted(right.value)
        ):
            return
        owner = self.name(left.value.id, frame)
        if owner.kind == "instance":
            count, total = owner.fields[left.attr], owner.fields[right.attr]
            if type(scalar(count)) is type(scalar(total)) is int:
                self.limit = owner, left.attr, count, total
                self.mark("exhaustion", node)

    def updated(self, target, value, stmt):
        if not (self.increment and self.loop is self.frame and isinstance(target, ast.Name)):
            return
        owner, field, _, _ = self.limit
        if (
            self.frame.env.get(target.id) is owner
            and value.kind == "instance"
            and value.name == owner.name
            and value.fields.get(field) is self.increment
        ):
            self.attempts = scalar(self.increment)
            self.mark("increment", stmt)

    def truth(self, value):
        if value.kind in {"response", "instance", "transport"}:
            return True
        if value.kind == "frozenset":
            return bool(value.items)
        answer = super().truth(value)
        require(answer is not None)
        return answer

    def name(self, name, frame):
        if name in frame.env:
            return frame.env[name]
        require(name not in self.scope.locals[frame.sid])
        if name in self.closures.get(frame.sid, {}):
            return self.closures[frame.sid][name]
        if name in BUILTINS:
            return external(name)
        return self.scope.tables[frame.sid.split("::")[0]][name]

    def attr(self, obj, name, frame):
        if obj.kind == "instance":
            if name in obj.fields:
                return obj.fields[name]
            item = self.scope.classes[obj.name].fields[name]
            if item.kind == "ref":
                return Value("bound", name=item.name, receiver=obj)
            return item
        if obj.kind == "request":
            return obj.fields[name]
        if obj.kind == "response":
            require(obj is self.reply)
            return obj.fields[name]
        if obj.kind == "transport":
            return self.patches[obj.name + "." + name]
        if obj.kind == "external":
            if obj.name == "http.HTTPStatus":
                return literal(HTTPStatus[name].value)
            full = obj.name + "." + name
            require(full in MEMBERS or full == "unittest.mock")
            return external(full)
        if obj.kind == "enum":
            return obj.fields[name]
        require(name in METHODS.get(obj.kind, ()))
        if obj.kind == "literal":
            require(type(scalar(obj)) is str)
        return Value("builtin_method", name=name, receiver=obj)

    def expression_call(self, node, frame, awaited):
        start = len(self.seen) - 1
        fn = self.expr(node.func, frame)
        require(len(node.args) + len(node.keywords) <= ITEMS)
        args, kwargs = [], {}
        for arg in node.args:
            if isinstance(arg, ast.GeneratorExp):
                require(fn.kind == "external" and fn.name == "frozenset")
                (gen,) = arg.generators
                require(not gen.ifs and not gen.is_async and isinstance(gen.target, ast.Name))
                seq = self.expr(gen.iter, frame)
                require(seq.kind in {"tuple", "list", "frozenset"})
                # Frozen sets flow only into pure element-wise normalization.
                require(
                    all(
                        isinstance(n, (ast.Call, ast.Name, ast.Attribute, ast.Load))
                        for n in ast.walk(arg.elt)
                    )
                )
                for n in ast.walk(arg.elt):
                    if isinstance(n, ast.Call):
                        if isinstance(n.func, ast.Attribute):
                            require(
                                dotted(n.func.value) == gen.target.id and n.func.attr == "upper"
                            )
                        else:
                            require(isinstance(n.func, ast.Name) and n.func.id != gen.target.id)
                            transform = self.name(n.func.id, frame)
                            require(
                                transform.kind == "enum"
                                or transform.kind == "external"
                                and transform.name in {"int", "http.HTTPStatus"}
                            )
                items = []
                for value in seq.items:
                    inner = Frame(frame.sid, {**frame.env, gen.target.id: value})
                    items.append(self.expr(arg.elt, inner))
                args.append(Value("list", items=tuple(items)))
            else:
                args.append(self.expr(arg, frame))
        for kw in node.keywords:
            require(kw.arg is not None and kw.arg not in kwargs)
            kwargs[kw.arg] = self.expr(kw.value, frame)
        self.start = start
        return self.call(fn, args, kwargs, node, awaited)

    def expr(self, node, frame):
        self.tick()
        self.seen.append((frame.sid, shape(node)))
        if isinstance(node, ast.Await):
            require(isinstance(node.value, ast.Call))
            return self.expression_call(node.value, frame, True)
        if isinstance(node, ast.Call):
            return self.expression_call(node, frame, False)
        if isinstance(node, ast.Attribute):
            owner = self.expr(node.value, frame)
            if owner.kind == "response":
                require(owner is self.reply)
                self.mark({"status_code": "status", "headers": "headers"}[node.attr], node)
            if owner.kind == "request" and node.attr == "method":
                self.mark("method", node)
            if owner.kind == "transport":
                self.mark("bound", node)
            return self.attr(owner, node.attr, frame)
        if isinstance(node, ast.BinOp):
            require(isinstance(node.op, ast.Add))
            prior = self.expr(node.left, frame)
            left = scalar(prior)
            right = scalar(self.expr(node.right, frame))
            require(type(left) is type(right) is int)
            result = literal(exact(left + right).value)
            if self.delay and self.limit and prior is self.limit[2] and right == 1:
                self.increment = result
                self.mark("counter_update", node)
            return result
        if isinstance(node, ast.Compare):
            left = self.expr(node.left, frame)
            for op, operand in zip(node.ops, node.comparators, strict=True):
                self.seen.append((frame.sid, type(op).__name__))
                right = self.expr(operand, frame)
                self.exhaustion(frame, node)
                if isinstance(op, (ast.In, ast.NotIn)) and right.kind != "dict":
                    if self.reply and "status" in self.ops and self.decision is None:
                        self.mark("status_membership", node)
                    elif not self.reply and "method" in self.ops:
                        self.mark("method_membership", node)
                if not predicate(left, op, right):
                    return literal(False)
                left = right
            return literal(True)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            x = scalar(self.expr(node.operand, frame))
            require(type(x) in (int, float))
            return literal(-x)
        if isinstance(node, ast.Constant):
            exact(node.value)
        if isinstance(node, ast.Dict):
            require(len(node.keys) <= ITEMS and None not in node.keys)
        if isinstance(node, (ast.List, ast.Tuple)):
            require(len(node.elts) <= ITEMS)
        require(
            isinstance(
                node,
                (
                    ast.Constant,
                    ast.Name,
                    ast.List,
                    ast.Tuple,
                    ast.Dict,
                    ast.Subscript,
                    ast.IfExp,
                    ast.BoolOp,
                    ast.UnaryOp,
                ),
            )
        )
        item = super().expr(node, frame)
        require(item.kind not in {"unknown", "opaque", "choice"})
        return item

    def call(self, fn, args, kwargs, node, awaited):
        self.tick()
        if fn.kind == "partial":
            return self.call(fn.receiver, [*fn.items, *args], fn.fields | kwargs, node, awaited)
        if fn.kind == "bound":
            args = [fn.receiver, *args]
            fn = Value("ref", name=fn.name)
        if fn.kind == "ref":
            return self.invoke_source(fn.name, args, kwargs, node, awaited)
        if fn.kind == "class":
            require(not awaited)
            obj = Value("instance", name=fn.name)
            if "__init__" in fn.fields:
                init = fn.fields["__init__"]
                require(init.kind == "ref")
                require(self.invoke_source(init.name, [obj, *args], kwargs, node, False) is NONE)
            else:
                require(not args and not kwargs)
            return obj
        if fn.kind == "enum":
            (item,) = args
            require(not kwargs and not awaited and scalar(item) in fn.fields)
            return item
        return contract.builtin(self, fn, args, kwargs, node, awaited)

    def invoke_source(self, sid, args, kwargs, node, awaited, *, driver=False):
        self.work.enter()
        fn = self.scope.syntax[sid]
        require(driver or not fn.decorator_list)
        env = bind(fn, args, kwargs)
        if sid in self.scope.generators and not driver:
            require(not awaited)
            return Value("generator", name=sid, fields=env)
        require(awaited == isinstance(fn, ast.AsyncFunctionDef))
        require(len(self.frames) < DEPTH and all(f.sid != sid for f in self.frames))
        if self.frames:
            self.hops.append({"call": where(self.frame.sid, node), "target": where(sid, fn)})
        frame = Frame(sid, env)
        self.frames.append(frame)
        self.statements(fn.body)
        self.frames.pop()
        if self.frames:
            self.hops.pop()
        return frame.result

    def store(self, target, value, stmt, start):
        frame = self.frame
        if isinstance(target, ast.Attribute):
            obj = self.expr(target.value, frame)
            if obj.kind == "mock":
                require(
                    target.attr in {"side_effect", "return_value"} and target.attr not in obj.fields
                )
                obj.fields[target.attr] = value
                self.mark("configure", stmt)
                return
            require(
                obj.kind == "instance"
                and frame.sid == obj.name + ".__init__"
                and target.attr not in obj.fields
                and not target.attr.startswith("__")
                and target.attr not in self.scope.classes[obj.name].fields
            )
            if self.reply is None and frame.sid not in self.setups:
                self.setups[frame.sid] = []
            if self.reply is None:
                self.setups[frame.sid].append(self.witness(stmt, start))
            obj.fields[target.attr] = value
            return
        if isinstance(target, ast.Subscript):
            mapping = self.expr(target.value, frame)
            key = scalar(self.expr(target.slice, frame))
            require(mapping.kind == "dict" and type(key) is str and key not in mapping.fields)
            require(len(mapping.fields) < ITEMS)
            mapping.fields[key] = value
            self.mark("register", stmt)
            return
        if isinstance(target, ast.Tuple):
            require(
                all(isinstance(n, ast.Name) for n in target.elts)
                and value.kind in {"tuple", "list"}
                and len(value.items) == len(target.elts)
            )
        else:
            require(isinstance(target, ast.Name))
        super().assign(target, value, frame)

    def statements(self, body):
        frame = self.frame
        for stmt in body:
            if frame.flow != "live":
                break
            self.work.step()
            start = len(self.seen)
            if plain(stmt) or isinstance(stmt, ast.Pass):
                continue
            if isinstance(stmt, (ast.Assign, ast.AnnAssign)):
                (target,) = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
                require(stmt.value is not None)
                val = self.expr(stmt.value, frame)
                self.updated(target, val, stmt)
                self.store(target, val, stmt, start)
            elif isinstance(stmt, ast.If):
                guard = self.truth(self.expr(stmt.test, frame))
                if self.loop is frame and self.reply and self.decision is None:
                    require(
                        len(stmt.body) == 1
                        and isinstance(stmt.body[0], ast.Return)
                        and not stmt.orelse
                    )
                    self.mark("decision", stmt.test)
                    self.decision = self.witness(stmt.test, start)
                    if not guard:
                        require(("read", "status_code") in self.decision["reached"])
                self.statements(stmt.body if guard else stmt.orelse)
            elif isinstance(stmt, ast.While):
                require(self.loop is None and not stmt.orelse and not self.delay)
                self.loop, self.reply, self.decision = frame, None, None
                for iteration in ("loop", "reentry"):
                    require(self.truth(self.expr(stmt.test, frame)))
                    self.mark(iteration, stmt.test)
                    self.statements(stmt.body)
                    if frame.flow == "return":
                        break
                else:
                    raise Unsupported
                self.loop = None
            elif isinstance(stmt, ast.Return):
                frame.result = self.expr(stmt.value, frame) if stmt.value else NONE
                if self.loop is frame:
                    require(self.reply and self.decision and frame.result is self.reply)
                    self.mark("return", stmt)
                frame.flow = "return"
            elif isinstance(stmt, ast.Expr):
                if isinstance(stmt.value, ast.Yield):
                    require(frame.sid in self.scope.fixtures.values())
                    frame.result = self.expr(stmt.value.value, frame)
                    frame.flow = "yield"
                    self.mark("fixture", stmt)
                else:
                    self.expr(stmt.value, frame)
            elif isinstance(stmt, ast.Raise):
                require(not stmt.cause and self.expr(stmt.exc, frame).kind == "exception")
                self.mark("raise", stmt)
                raise contract.Raised
            elif isinstance(stmt, ast.Try):
                require(not stmt.finalbody and not stmt.orelse)
                try:
                    self.statements(stmt.body)
                except contract.Raised as err:
                    raise Unsupported from err
            elif isinstance(stmt, (ast.With, ast.AsyncWith)):
                (item,) = stmt.items
                ctx = self.expr(item.context_expr, frame)
                entered = contract.enter(
                    self, ctx, isinstance(stmt, ast.AsyncWith), item.context_expr
                )
                require(isinstance(item.optional_vars, ast.Name))
                frame.env[item.optional_vars.id] = entered
                self.statements(stmt.body)
                require(frame.flow == "yield")
            elif isinstance(stmt, FUNCTIONS):
                key = frame.sid + "." + stmt.name
                require(key in self.scope.syntax and key not in self.closures)
                self.closures[key] = dict(frame.env)
                frame.env[stmt.name] = Value("ref", name=key)
            else:
                raise Unsupported

    def fixture(self, name, path):
        if name == "monkeypatch":
            return Value("monkeypatch")
        require(name not in self.delivered and len(self.delivered) < 4)
        self.delivered[name] = True
        sid = self.scope.fixtures[name]
        owner = sid.split("::")[0]
        require(owner in {path, str(PurePosixPath(path).with_name("conftest.py"))})
        fn = self.scope.syntax[sid]
        (param,) = fn.args.args
        require(not fn.args.defaults)
        arg = self.fixture(param.arg, owner)
        return self.invoke_source(sid, [arg], {}, None, False, driver=True)

    def trace(self):
        fn = self.scope.syntax[self.sid]
        async_test = isinstance(fn, ast.AsyncFunctionDef)
        require(self.sid not in self.scope.generators and "." not in self.sid.split("::")[1])
        require(
            [dotted(d) for d in fn.decorator_list]
            == (["pytest.mark.asyncio"] if async_test else [])
        )
        require(not fn.args.defaults and len(fn.args.args) <= 1 and not fn.args.kwonlyargs)
        args = [self.fixture(a.arg, self.sid.split("::")[0]) for a in fn.args.args]
        outcome = None
        try:
            self.invoke_source(self.sid, args, {}, None, async_test, driver=True)
        except contract.Raised:
            outcome = "raise"
        except contract.Reached:
            pass
        if not outcome:
            if self.delay:
                outcome = "delay"
            else:
                require(self.reply and self.decision and "return" in self.ops)
                outcome = "bypass"
        fields = self.reply.fields if self.reply else {}
        return {
            "outcome": outcome,
            "operations": self.ops,
            "status": scalar(fields["status_code"]) if fields else None,
            "headers": {k: scalar(v) for k, v in fields["headers"].fields.items()}
            if fields
            else {},
            "attempts": self.attempts,
            "prior_attempts": scalar(self.limit[2]) if self.limit else None,
            "total": scalar(self.limit[3]) if self.limit else None,
            "seconds": self.seconds,
            "work": {
                "steps": MAX_STEPS - self.work.remaining,
                "contexts": CONTEXTS - self.work.contexts,
                "statements": MAX_STATEMENTS - self.work.statements,
            },
        }

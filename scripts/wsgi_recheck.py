"""Independent certificate reconstruction. No producer or parent decisions."""

import ast
from pathlib import PurePosixPath

from scripts.operation_record import digest
from scripts.relay_delivery_syntax import FAILURES, body
from scripts.relay_site import coordinates
from scripts.wsgi_contract import app_setup, changed_value, environment, update
from scripts.wsgi_sources import (
    Open,
    dotted,
    fixture,
    forms,
    function,
    lexical,
    method,
    ordinary,
    path_id,
    plain_assignment,
    prepare,
    require,
    safe_url,
    site,
    wire,
)


def terminal_pair(old, new):
    """A unique constructor write. Erasing its RHS must erase the entire delta."""
    require(old.trees.keys() == new.trees.keys(), "inventory")
    pair = None
    for file, tree in old.trees.items():
        after = new.trees[file]
        if ast.dump(tree) == ast.dump(after):
            continue
        require(pair is None, "second module")
        for i, cls in enumerate(tree.body):
            if not isinstance(cls, ast.ClassDef):
                continue
            for j, fn in enumerate(cls.body):
                if not isinstance(fn, ast.FunctionDef) or fn.name != "__init__":
                    continue
                for k, s in enumerate(fn.body):
                    if type(s) is not ast.Assign:
                        continue
                    peer = after.body[i].body[j].body[k]
                    if ast.dump(s) == ast.dump(peer):
                        continue
                    require(type(peer) is ast.Assign and pair is None, "other delta")
                    original = peer.value
                    try:
                        peer.value = s.value
                        require(ast.dump(tree) == ast.dump(after), "different prefix or owner")
                    finally:
                        peer.value = original
                    pair = ((file, cls, s), (file, after.body[i], peer))
        require(pair is not None, "constructor missing")
    require(pair, "no change")
    return pair


def scalar(node, values):
    if type(node) is ast.Constant and type(node.value) in {int, str}:
        return node.value
    if type(node) is ast.Name:
        value = values[node.id]
        require(type(value) in (int, str, dict, bytes), "not literal")
        return value
    if isinstance(node, ast.Dict) and len(node.keys) <= 16:
        data = {}
        for key, val in zip(node.keys, node.values, strict=True):
            name = scalar(key, values)
            require(name not in data, "repeated key")
            data[name] = scalar(val, values)
        return data
    if isinstance(node, ast.BinOp) and isinstance(node.left, ast.Constant):
        pattern = node.left.value
        rhs = scalar(node.right, values)
        if type(pattern) is str:
            if (
                type(node.op) is ast.Mult
                and type(rhs) is int
                and 1 <= rhs <= 32
                and len(pattern) <= 128
            ):
                return pattern * rhs
            if (
                type(node.op) is ast.Mod
                and type(rhs) is str
                and pattern.count("%") == 1
                and "%s" in pattern
            ):
                return pattern.replace("%s", rhs)
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "encode"
    ):
        text = node.func.value.value
        require(
            type(text) is str
            and text.isascii()
            and not node.keywords
            and len(node.args) == 1
            and node.args[0].value == "utf-8",
            "encoding",
        )
        return text.encode()
    raise Open("unknown argument")


def predicate(expr, this, fields, env, verb, url, scope):
    require(type(expr) is ast.Compare and len(expr.ops) == 1, "guard")
    value = expr.left
    if isinstance(value, ast.Attribute) and dotted(value.value) == this:
        actual = fields[value.attr]
    else:
        actual = environment(value, env, verb, url)
    require(type(actual) is str, "missing scalar")
    (rhs,) = expr.comparators
    if isinstance(rhs, ast.Name):
        assignment = scope[rhs.id]
        require(plain_assignment(assignment) == rhs.id, "membership constant")
        rhs = assignment.value
    (op,) = expr.ops
    if type(op) in (ast.Eq, ast.NotEq):
        require(type(rhs) is ast.Constant and type(rhs.value) is str, "string comparison")
        return (rhs.value != actual) if type(op) is ast.NotEq else (rhs.value == actual)
    require(type(op) in (ast.In, ast.NotIn) and type(rhs) in (ast.List, ast.Tuple), "membership")
    require(all(type(v) is ast.Constant and type(v.value) is str for v in rhs.elts), "members")
    found = any(actual == x.value for x in rhs.elts)
    return found if type(op) is ast.In else not found


class Replay:
    def __init__(self, index, sid):
        self.index = index
        self.sid = sid
        self.steps = []

    def mark(self, label, owner, node):
        require(len(self.steps) < 120, "certificate length")
        self.steps.append(site(self.index, label, owner, node))

    def origin(self, p, key, seen=()):
        require((p, key) not in seen and len(seen) < 12, "cyclic binding")
        stack = (*seen, (p, key))
        n = self.index.bindings[p][key]
        if type(n) is ast.ImportFrom:
            (a,) = [a for a in n.names if (a.asname or a.name) == key]
            self.mark("import", path_id(p, "<module>"), n)
            return self.origin(self.index.module(p, n), a.name, stack)
        if type(n) is ast.Assign and type(n.value) is ast.Name:
            self.mark("alias", path_id(p, "<module>"), n)
            return self.origin(p, n.value.id, stack)
        return p, key, n

    def app(self, p, x, owner, values):
        origin = None, None
        if type(x) is ast.Name:
            if x.id in values:
                a = values[x.id]
                require(type(a) is tuple and len(a) == 4, "missing client target")
                return a
            p, key, assignment = self.origin(p, x.id)
            require(plain_assignment(assignment) == key, "module object")
            x = assignment.value
            origin = p, key
            owner = path_id(p, "<module>")
        require(
            type(x) is ast.Call
            and type(x.func) is ast.Name
            and not x.args
            and not x.keywords
            and x.func.id not in values,
            "unverified allocation",
        )
        path, _, cls = self.origin(p, x.func.id)
        require(type(cls) is ast.ClassDef, "not a class")
        self.mark("application allocation", owner, x)
        self.mark("application class", path_id(path, cls.name), cls)
        self.steps.extend(app_setup(self.index, path, cls, origin))
        return path, cls, owner, x

    def bind(self, p, expr, owner, values):
        if isinstance(expr, ast.Name) and expr.id in values:
            return values[expr.id]
        if type(expr) is ast.Call and self.index.external(p, expr.func) == "webtest.TestApp":
            (target,) = expr.args
            require(not expr.keywords, "client options")
            instance = self.app(p, target, owner, values)
            first = dotted(expr.func).split(".")[0]
            self.mark("client import", path_id(p, "<module>"), self.index.bindings[p][first])
            self.mark("client allocation", owner, expr)
            return instance, owner, expr
        if type(expr) is ast.Name or (type(expr) is ast.Call and type(expr.func) is ast.Name):
            return self.app(p, expr, owner, values)
        return scalar(expr, values)

    def bindings(self, p, owner, lines, values):
        for s in lines:
            key = plain_assignment(s)
            require(
                key not in self.index.bindings[p] and key not in values and len(values) < 24,
                "ambiguous assignment",
            )
            values[key] = self.bind(p, s.value, owner, values)
            self.mark("local binding", owner, s)
        require(len(values) < 24, "alias limit")

    def sender(self):
        p, key = self.sid.split("::")
        test = self.index.bindings[p][key]
        require(key.startswith("test_") and not test.decorator_list, "test")
        params = function(test, len(test.args.args))
        lexical(test, self.index.bindings[p], True)
        self.mark("test", self.sid, test)
        values = {}
        if params:
            (param,) = params
            visible = [p] + [str(d / "conftest.py") for d in PurePosixPath(p).parents]
            ((q, f),) = [
                (q, self.index.bindings[q][param])
                for q in visible
                if param in self.index.bindings.get(q, {})
            ]
            function(f, 0)
            lexical(f, self.index.bindings[q])
            require(fixture(self.index, q, f), "fixture")
            label = path_id(q, param)
            self.mark("fixture", label, f)
            lines = body(f)
            stop = next(i for i, n in enumerate(lines) if type(n) is ast.Return)
            bindings = {}
            self.bindings(q, label, lines[:stop], bindings)
            values[param] = self.bind(q, lines[stop].value, label, bindings)
            require(isinstance(values[param], tuple) and len(values[param]) == 3, "fixture client")
            self.mark("fixture result", label, lines[stop])
        lines = body(test)
        stop = next(
            i
            for i, n in enumerate(lines)
            if type(n) in (ast.Assign, ast.Expr, ast.Return)
            and type(n.value) is ast.Call
            and type(n.value.func) is ast.Attribute
            and n.value.func.attr in {"get", "post"}
        )
        self.bindings(p, self.sid, lines[:stop], values)
        call = lines[stop].value
        require(type(call.func.value) is ast.Name, "client")
        client = values[call.func.value.id]
        require(type(client) is tuple and len(client) == 3, "client identity")
        url = safe_url(scalar(call.args[0], values))
        verb = call.func.attr.upper()
        params = list(call.args[1:])
        status = False
        for kw in call.keywords:
            if kw.arg == "params":
                params.append(kw.value)
            else:
                require(
                    not status
                    and kw.arg == "status"
                    and type(kw.value) is ast.Constant
                    and type(kw.value.value) is int
                    and 100 <= kw.value.value <= 599,
                    "unexpected option",
                )
                status = True
        require(len(params) == int(verb == "POST"), "payload")
        self.mark("form POST" if params else "GET", self.sid, call)
        return client, verb, url, forms(scalar(params[0], values)) if params else None

    def reconstruct(self, goal):
        file, cls, assignment = goal
        (app, client_owner, client), verb, url, form = self.sender()
        p, receiver, owner, allocation = app
        methods = ordinary(receiver)
        name = "__call__"
        for depth in range(4):
            fn, (this, env, *_) = method(methods, name, 2 if depth else 3)
            lexical(fn, self.index.bindings[p])
            label = path_id(p, receiver.name + "." + name)
            self.mark("bound method" if depth else "WSGI invocation", label, fn)
            for s in body(fn):
                if type(s) is ast.If:
                    require(
                        not predicate(s.test, this, {}, env, verb, url, self.index.bindings[p])
                        and not s.orelse,
                        "earlier branch",
                    )
                    self.mark("guard false", label, s.test)
                elif type(s) in (ast.Expr, ast.Assign, ast.Return) and type(s.value) is ast.Call:
                    call = s.value
                    break
                else:
                    require(
                        type(s) is ast.Assign
                        and type(s.value) is ast.Name
                        and s.value.id in [a.arg for a in fn.args.args[1:]],
                        "callback prefix",
                    )
                    (field,) = s.targets
                    require(
                        type(field) is ast.Attribute
                        and dotted(field.value) == this
                        and field.attr not in methods
                        and not field.attr.startswith("__"),
                        "field ownership",
                    )
                    self.mark("store request context", label, s)
            else:
                raise Open("no call")
            require(not call.keywords and [dotted(x) for x in call.args] == [env], "forwarding")
            if isinstance(call.func, ast.Name):
                self.mark("construct request", label, call)
                q, _, target = self.origin(p, call.func.id)
                require(q == file and cls is target, "constructor mismatch")
                break
            require(
                type(call.func) is ast.Attribute and dotted(call.func.value) == this,
                "unbound delegate",
            )
            self.mark("delegate", label, call)
            name = call.func.attr
        else:
            raise Open("depth")
        fn, (this, env) = method(ordinary(cls), "__init__", 2)
        lexical(fn, self.index.bindings[file])
        label = path_id(file, cls.name + ".__init__")
        self.mark("constructor", label, fn)
        fields = {}
        for n in body(fn):
            if n is assignment:
                break
            if type(n) is ast.If:
                taken = predicate(n.test, this, fields, env, verb, url, self.index.bindings[file])
                right = n.test.comparators[0]
                if type(right) is ast.Name:
                    self.mark(
                        "guard binding",
                        path_id(file, "<module>"),
                        self.index.bindings[file][right.id],
                    )
                self.mark("guard true" if taken else "guard false", label, n.test)
                prefix = n.body if taken else n.orelse
            else:
                prefix = [n]
            for line in prefix:
                self.mark("request field", label, line)
                self.steps.extend(update(self.index, file, cls, line, this, env, fields, verb, url))
        else:
            raise Open("unreachable edit")
        (field,) = assignment.targets
        require(
            type(field) is ast.Attribute
            and dotted(field.value) == this
            and field.attr not in fields
            and field.attr not in ordinary(cls)
            and not field.attr.startswith("__"),
            "edit ownership",
        )
        changed_value(self.index, file, assignment.value, env)
        if (
            isinstance(assignment.value, ast.Call)
            and self.index.external(file, assignment.value.func) == "wsgiref.headers.Headers"
        ):
            key = dotted(assignment.value.func).split(".")[0]
            self.mark(
                "field constructor import",
                path_id(file, "<module>"),
                self.index.bindings[file][key],
            )
        self.mark("changed assignment", label, assignment)
        return dict(
            application=[path_id(p, receiver.name), owner, list(coordinates(allocation))],
            client=[client_owner, list(coordinates(client))],
            method=verb,
            url=url,
            form=form,
            path=self.steps,
        )


def audit(base, head, settings, proposals):
    if not proposals or len(proposals) > 256:
        return {}
    try:
        trees, pins = prepare(base, head, settings)
        pair = terminal_pair(*trees)
    except FAILURES:
        return {}
    results = {}
    for sid, record in proposals.items():
        try:
            a, b = [
                Replay(src, sid).reconstruct(target)
                for src, target in zip(trees, pair, strict=True)
            ]
            results[sid] = digest(wire(sid, pins, a, b)) == digest(record)
        except (*FAILURES, StopIteration):
            results[sid] = False
    return results


def verify(base, head, settings, sid, record):
    return audit(base, head, settings, {sid: record}).get(sid) is True

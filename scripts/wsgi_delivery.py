"""Append-only WebTest -> exact instance -> pre-dispatch constructor evidence."""

import ast
from itertools import islice
from pathlib import PurePosixPath

from scripts import relay_decisions, wsgi_recheck
from scripts.relay_delivery_syntax import FAILURES, body
from scripts.relay_site import coordinates
from scripts.wsgi_contract import app_setup, changed_value, condition, update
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


def edit(left, right):
    changed = [p for p in left.trees if ast.dump(left.trees[p]) != ast.dump(right.trees[p])]
    require(len(changed) == 1, "multiple or missing changed modules")
    p = changed[0]

    def difference(a, b):
        require(len(a) == len(b), "added or deleted operation")
        rows = [(x, y) for x, y in zip(a, b, strict=True) if ast.dump(x) != ast.dump(y)]
        require(len(rows) == 1, "ambiguous operation")
        return rows[0]

    cls, other = difference(left.trees[p].body, right.trees[p].body)
    require(type(cls) is type(other) is ast.ClassDef and cls.name == other.name, "different class")
    init, new = difference(cls.body, other.body)
    require(
        type(init) is type(new) is ast.FunctionDef and init.name == new.name == "__init__",
        "constructor edit required",
    )
    a, b = difference(init.body, new.body)
    require(
        type(a) is type(b) is ast.Assign
        and len(a.targets) == len(b.targets) == 1
        and ast.dump(a.targets[0]) == ast.dump(b.targets[0])
        and ast.dump(a.value) != ast.dump(b.value),
        "field identity changed",
    )
    return [(p, cls, a), (p, other, b)]


class Trace:
    def __init__(self, src, sid):
        self.src = src
        self.sid = sid
        self.events = []
        self.used = set()

    def add(self, phase, owner, node):
        require(len(self.events) < 120, "proof depth")
        self.events.append(site(self.src, phase, owner, node))

    def resolve(self, p, key):
        for _ in range(12):
            n = self.src.bindings[p].get(key)
            if type(n) is ast.ImportFrom:
                self.add("import", path_id(p, "<module>"), n)
                alias = self.src.imports[p][key][0]
                p = self.src.module(p, n)
                key = alias.name
            elif isinstance(n, ast.Assign) and isinstance(n.value, ast.Name):
                self.add("alias", path_id(p, "<module>"), n)
                key = n.value.id
            else:
                require(n is not None, "unresolved module binding")
                return p, key, n
        raise Open("import or alias budget")

    def instance(self, p, expr, owner, namespace):
        if isinstance(expr, ast.Name):
            if expr.id in namespace:
                require(
                    namespace[expr.id][0] == "application", "client argument is not an application"
                )
                return namespace[expr.id]
            p, k, n = self.resolve(p, expr.id)
            require(
                type(n) is ast.Assign and plain_assignment(n) == k, "missing application instance"
            )
            expr = n.value
            owner = path_id(p, "<module>")
            origin = (p, k)
        else:
            origin = (None, None)
        require(
            type(expr) is ast.Call
            and not (expr.args or expr.keywords)
            and type(expr.func) is ast.Name
            and expr.func.id not in namespace,
            "unknown application factory",
        )
        cp, _, cls = self.resolve(p, expr.func.id)
        require(isinstance(cls, ast.ClassDef), "not a class construction")
        self.add("application allocation", owner, expr)
        self.add("application class", path_id(cp, cls.name), cls)
        self.events.extend(app_setup(self.src, cp, cls, origin))
        return ("application", cp, cls, owner, expr)

    def value(self, p, node, owner, local):
        if type(node) is ast.Name:
            if node.id in local:
                return local[node.id]
            return self.instance(p, node, owner, local)
        if type(node) is ast.Call:
            if self.src.external(p, node.func) == "webtest.TestApp":
                require(len(node.args) == 1 and not node.keywords, "client overrides")
                app = self.instance(p, node.args[0], owner, local)
                root = dotted(node.func).split(".")[0]
                self.add("client import", path_id(p, "<module>"), self.src.imports[p][root][1])
                self.add("client allocation", owner, node)
                return ("client", app, owner, node)
            if isinstance(node.func, ast.Attribute) and node.func.attr == "encode":
                require(
                    isinstance(node.func.value, ast.Constant)
                    and type(node.func.value.value) is str
                    and node.func.value.value.isascii()
                    and not node.keywords
                    and [ast.unparse(x) for x in node.args] == ["'utf-8'"],
                    "unknown encoding",
                )
                return ("literal", node.func.value.value.encode())
            return self.instance(p, node, owner, local)
        return ("literal", self.literal(node, local))

    def literal(self, node, local):
        if type(node) is ast.Name:
            val = local.get(node.id)
            require(val and val[0] == "literal", "unknown argument")
            return val[1]
        if type(node) is ast.Constant and type(node.value) in (str, int):
            return node.value
        if type(node) is ast.Dict and len(node.keys) <= 16:
            v = {
                self.literal(k, local): self.literal(x, local)
                for k, x in zip(node.keys, node.values, strict=True)
            }
            require(len(v) == len(node.keys), "duplicate form field")
            return v
        if (
            type(node) is ast.BinOp
            and isinstance(node.left, ast.Constant)
            and type(node.left.value) is str
        ):
            x = node.left.value
            y = self.literal(node.right, local)
            if type(node.op) is ast.Mult and type(y) is int and 0 < y <= 32 and len(x) <= 128:
                return x * y
            if type(node.op) is ast.Mod and type(y) is str and x.count("%") == 1 and "%s" in x:
                return x.replace("%s", y)
        raise Open("unsupported literal")

    def send(self, node, local):
        require(isinstance(node.func.value, ast.Name), "unknown client expression")
        client = local.get(node.func.value.id)
        require(client and client[0] == "client", "unrelated request receiver")
        verb = node.func.attr.upper()
        kw = {k.arg: k.value for k in node.keywords}
        require(
            len(kw) == len(node.keywords)
            and kw.keys() <= {"params", "status"}
            and 1 <= len(node.args) <= 2
            and not (len(node.args) == 2 and "params" in kw),
            "request arguments",
        )
        if "status" in kw:
            require(
                type(kw["status"]) is ast.Constant
                and type(kw["status"].value) is int
                and 100 <= kw["status"].value <= 599,
                "dynamic expectation",
            )
        url = safe_url(self.literal(node.args[0], local))
        data = node.args[1] if len(node.args) == 2 else kw.get("params")
        form = None
        if verb == "POST":
            require(data is not None, "empty POST parsing unestablished")
            form = forms(self.literal(data, local))
        else:
            require(data is None, "unresolved query parameters")
        self.add("form POST" if form else "GET", self.sid, node)
        return client, verb, url, form

    def prefix(self, p, fn, owner, local, provider=False):
        for n in body(fn):
            require(len(local) < 24, "local alias budget")
            if provider and type(n) is ast.Return:
                value = self.value(p, n.value, owner, local)
                require(value[0] == "client", "fixture result")
                self.add("fixture result", owner, n)
                return value
            expr = n.value if isinstance(n, (ast.Assign, ast.Expr, ast.Return)) else None
            if (
                not provider
                and isinstance(expr, ast.Call)
                and isinstance(expr.func, ast.Attribute)
                and expr.func.attr in ("get", "post")
            ):
                return self.send(expr, local)
            k = plain_assignment(n)
            require(k not in local and k not in self.src.bindings[p], "rebound local")
            local[k] = self.value(p, n.value, owner, local)
            self.add("local binding", owner, n)
        raise Open("no supported client invocation")

    def client(self):
        p, k = self.sid.split("::")
        fn = self.src.bindings[p][k]
        require(
            k.startswith("test_") and type(fn) is ast.FunctionDef and not fn.decorator_list,
            "test identity or decorator",
        )
        args = function(fn, len(fn.args.args))
        lexical(fn, self.src.bindings[p], True)
        require(len(args) <= 1, "ambiguous fixture inputs")
        self.add("test", self.sid, fn)
        local = {}
        if args:
            name = args[0]
            paths = [p, *[str(parent / "conftest.py") for parent in PurePosixPath(p).parents]]
            candidates = [q for q in paths if name in self.src.bindings.get(q, {})]
            require(len(candidates) == 1, "fixture missing or shadowed")
            q = candidates[0]
            f = self.src.bindings[q][name]
            require(type(f) is ast.FunctionDef and fixture(self.src, q, f), "unverified fixture")
            function(f, 0)
            lexical(f, self.src.bindings[q])
            self.add("fixture", path_id(q, f.name), f)
            local[name] = self.prefix(q, f, path_id(q, f.name), {}, True)
        return self.prefix(p, fn, self.sid, local)

    def callback(self, p, cls, verb, url, method_name="__call__", depth=0):
        require(depth <= 3 and method_name not in self.used, "callback depth or cycle")
        self.used.add(method_name)
        members = ordinary(cls)
        fn, (this, env, *_) = method(members, method_name, 2 if depth else 3)
        lexical(fn, self.src.bindings[p])
        owner = path_id(p, cls.name + "." + fn.name)
        self.add("bound method" if depth else "WSGI invocation", owner, fn)
        for s in body(fn):
            if type(s) is ast.If:
                taken = condition(s.test, this, {}, env, verb, url, self.src.bindings[p])
                require(not taken and not s.orelse, "earlier callback branch")
                self.add("guard false", owner, s.test)
                continue
            require(
                isinstance(s, (ast.Assign, ast.Expr, ast.Return)), "unsupported callback prefix"
            )
            call = s.value
            if type(call) is ast.Call:
                require(
                    len(call.args) == 1
                    and type(call.args[0]) is ast.Name
                    and call.args[0].id == env
                    and not call.keywords,
                    "application environment forwarding",
                )
                if type(call.func) is ast.Attribute and dotted(call.func.value) == this:
                    self.add("delegate", owner, call)
                    return self.callback(p, cls, verb, url, call.func.attr, depth + 1)
                require(type(call.func) is ast.Name, "unknown request factory")
                self.add("construct request", owner, call)
                q, _, request = self.resolve(p, call.func.id)
                return q, request, call
            require(
                type(s) is ast.Assign
                and len(s.targets) == 1
                and isinstance(s.targets[0], ast.Attribute)
                and dotted(s.targets[0].value) == this
                and s.targets[0].attr not in members
                and not s.targets[0].attr.startswith("__")
                and type(call) is ast.Name
                and call.id in {x.arg for x in fn.args.args[1:]},
                "callback return, mutation or routing",
            )
            self.add("store request context", owner, s)
        raise Open("no reachable constructor")

    def run(self, target):
        p, cls, edit_node = target
        client, verb, url, form = self.client()
        _, (_, cp, app, allocator, alloc), client_owner, creation = client
        q, req, call = self.callback(cp, app, verb, url)
        require(p == q and req is cls, "unrelated application or request")
        methods = ordinary(cls)
        init, (this, env) = method(methods, "__init__", 2)
        lexical(init, self.src.bindings[p])
        owner = path_id(p, cls.name + ".__init__")
        self.add("constructor", owner, init)
        fields = {}
        for s in body(init):
            if s is edit_node:
                attr = s.targets[0]
                require(
                    isinstance(attr, ast.Attribute)
                    and dotted(attr.value) == this
                    and attr.attr not in methods
                    and not attr.attr.startswith("__")
                    and attr.attr not in fields,
                    "repeated or detached field",
                )
                changed_value(self.src, p, s.value, env)
                if type(s.value) is ast.Call and dotted(s.value.func) != env + ".get":
                    root = dotted(s.value.func).split(".")[0]
                    self.add(
                        "field constructor import",
                        path_id(p, "<module>"),
                        self.src.imports[p][root][1],
                    )
                self.add("changed assignment", owner, s)
                return dict(
                    application=[path_id(cp, app.name), allocator, list(coordinates(alloc))],
                    client=[client_owner, list(coordinates(creation))],
                    method=verb,
                    url=url,
                    form=form,
                    path=self.events,
                )
            if type(s) is ast.If:
                chosen = condition(s.test, this, fields, env, verb, url, self.src.bindings[p])
                rhs = s.test.comparators[0]
                if type(rhs) is ast.Name:
                    self.add("guard binding", path_id(p, "<module>"), self.src.bindings[p][rhs.id])
                self.add("guard true" if chosen else "guard false", owner, s.test)
                steps = s.body if chosen else s.orelse
            else:
                steps = [s]
            for step in steps:
                additions = update(self.src, p, cls, step, this, env, fields, verb, url)
                self.add("request field", owner, step)
                self.events.extend(additions)
        raise Open("no target")


def study(base, head, tests, settings, failures=None):
    requested = list(islice(tests, 257))
    ids = sorted(set(requested))
    out = {}
    if not ids:
        return out

    def reject(sid, reason):
        if failures is not None:
            failures[sid] = reason

    try:
        require(len(requested) <= 256, "caller budget")
        require(
            max(len(base), len(head)) <= 128
            and sum(len(v) for f in (base, head) for v in f.values()) <= 1500000,
            "snapshot budget",
        )
        require(
            all(any("webtest" in text for text in files.values()) for files in (base, head)),
            "no WebTest import",
        )
        require(base.keys() == head.keys(), "different source inventory")
        worlds, pins = prepare(base, head, settings)
        goals = edit(*worlds)
    except FAILURES as e:
        for sid in ids:
            reject(sid, str(e) if isinstance(e, Open) else "unverified sources or runner")
        return out
    proposals = {}
    for sid in ids:
        try:
            rows = [Trace(src, sid).run(goal) for src, goal in zip(worlds, goals, strict=True)]
            proposals[sid] = wire(sid, pins, *rows)
        except FAILURES as e:
            reject(sid, str(e) if isinstance(e, Open) else "unresolved binding or control flow")
    if proposals:
        try:
            checked = wsgi_recheck.audit(base, head, settings, proposals)
            for sid, record in proposals.items():
                if type(checked) is dict and checked.get(sid) is True:
                    out[sid] = record
                else:
                    reject(sid, "independent reconstruction declined")
        except FAILURES:
            for sid in proposals:
                reject(sid, "independent checker failure")
    return out


def extend(base, head, inputs, relay, *, enabled=True):
    prior = relay["prior"]
    before = relay["orders"]["combined"]
    available = sorted(set(relay_decisions.eligible(prior, inputs)) - set(before))
    reasons = {}
    proofs = {}
    if enabled:
        if len(available) > 256:
            reasons = dict.fromkeys(available, "caller budget")
        else:
            proofs = study(base, head, available, inputs["settings"], reasons)
    return dict(order=list(before) + sorted(proofs), proofs=proofs, refusals=reasons)

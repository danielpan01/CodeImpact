"""Follow writes and calls from one fixture allocation to a changed dictionary operand."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import call_binding, dependency_lifecycle, fixture_activation, fixture_identity_check
from scripts import receiver_state_contract as rules
from scripts.argument_syntax import body, match, one
from scripts.atlas_core import DECLINE, name, span
from scripts.fixture_activation_contract import prepare, scalar
from scripts.fixture_identity_syntax import direct, identifier, literal


class Forward:
    def __init__(self, owners, row):
        self.row = row
        self.fields = {}
        self.methods = {}
        self.parents = {}
        self.active = []
        self.receiver = rules.instance(row["construct"])
        for owner, functions in owners:
            for fn in functions:
                if fn.name == "__init__":
                    self.parents[owner] = fn
                else:
                    self.methods.setdefault(fn.name, (owner + "." + fn.name, fn))

    def read(self, expr, env):
        if scalar(expr):
            return rules.literal(expr)
        if isinstance(expr, ast.Name):
            return env[expr.id]
        require(
            isinstance(expr, ast.Attribute) and env[name(expr.value)]["kind"] == "instance",
            "Unknown field owner",
        )
        key = identifier(expr.attr)
        if key not in self.fields:
            raise rules.Stop("missing-field", expr)
        index, value = self.fields[key]
        return dict(value, write=index)

    def write(self, caller, stmt, env, value):
        dst = one(stmt.targets)
        require(
            isinstance(dst, ast.Attribute)
            and env[name(dst.value)]["kind"] == "instance"
            and value is not None,
            "Open write",
        )
        key = identifier(dst.attr)
        index = rules.emit(self.row, "write", caller, stmt, field=key, value=value)
        self.fields[key] = (index, value)

    def parent(self, caller, call):
        key = self.row["owners"][1]
        fn = self.parents.get(key)
        rules.emit(
            self.row,
            "super",
            caller,
            call,
            callee=key + ".__init__" if fn else "object.__init__",
            definition=span(fn) if fn else None,
        )
        if fn:
            env = {fn.args.args[0].arg: self.receiver}
            protected = set(self.fields)
            for stmt in body(fn):
                if isinstance(stmt, ast.Pass):
                    continue
                require(isinstance(stmt, ast.Assign), "Open parent effect")
                if one(stmt.targets).attr in protected:
                    raise rules.Stop("parent-write", stmt)
                self.write(key + ".__init__", stmt, env, rules.literal(stmt.value))

    def run(self, caller, fn, env, *, boundary=None):
        for i, stmt in enumerate(body(fn)):
            if isinstance(stmt, ast.Pass):
                continue
            if fn.name == "__init__" and match([stmt], "super().__init__()"):
                require(span(stmt.value) == boundary, "Unexpected handoff")
                self.parent(caller, stmt.value)
                boundary = None
                continue
            require(isinstance(stmt, (ast.Assign, ast.Expr, ast.Return)), "Unsupported statement")
            expr = stmt.value
            if isinstance(expr, ast.Call):
                value = self.call(caller, fn, expr, env)
            else:
                require(not isinstance(stmt, ast.Expr), "Unused expression")
                value = self.read(expr, env)
            if isinstance(stmt, ast.Assign):
                self.write(caller, stmt, env, value)
            elif isinstance(stmt, ast.Return):
                require(fn.name != "__init__" and i == len(body(fn)) - 1, "Early return")
                rules.emit(self.row, "return", caller, stmt, value=value)
                return value
        require(boundary is None, "Missing handoff")
        return None

    def call(self, caller, fn, call, env, *, terminal=False):
        require(isinstance(call.func, ast.Attribute), "Unknown callable")
        target = identifier(call.func.attr)
        receiver = self.read(call.func.value, env)
        if receiver["kind"] != "instance":
            raise rules.Stop("different-receiver", call.func)
        if target in self.fields:
            raise rules.Stop("shadowed-method", call.func)
        if target not in self.methods:
            raise rules.Stop("unknown-method", call.func)
        key, method = self.methods[target]
        if key in self.active or len(self.active) >= 6:
            raise rules.Stop("call-limit", call)
        expanded = rules.explicit(call)
        args = [
            receiver,
            *(self.read(e, env) for e in call.args),
            *(self.read(kw.value, env) for kw in call.keywords),
        ]
        binding = call_binding.bind(method, expanded, fn)
        if binding["rejection"]:
            raise rules.Stop("rejected-arguments", call)
        defaults = {
            tuple(span(d)): d for d in [*method.args.defaults, *method.args.kw_defaults] if d
        }
        for token in binding["inputs"]:
            if token["kind"] == "default":
                args.append(rules.literal(defaults[tuple(token["origin"])]))
        values = {k: args[i] for k, i in binding["bindings"].items()}
        rules.emit(self.row, "call", caller, call, callee=key, binding=binding, arguments=values)
        if terminal:
            self.finish(key, method, values)
            return None
        self.active.append(key)
        result = self.run(key, method, values)
        self.active.pop()
        return result

    def finish(self, key, method, env):
        nested, end = body(method)
        require(
            isinstance(nested, ast.FunctionDef)
            and not (
                nested.decorator_list
                or nested.type_params
                or nested.returns
                or list(ast.iter_child_nodes(nested.args))
            )
            and identifier(nested.name) not in env
            and isinstance(end, ast.Return)
            and name(direct(end.value, 0)) == nested.name,
            "No activation",
        )
        result = one(body(nested))
        require(
            isinstance(result, ast.Return)
            and isinstance(result.value, ast.Dict)
            and 1 <= len(result.value.keys) <= 16,
            "Open operation",
        )
        target = key + "." + nested.name
        rules.emit(self.row, "activate", key, end.value, callee=target, definition=span(nested))
        entries = []
        for k, v in zip(result.value.keys, result.value.values, strict=True):
            label = literal(k)
            value = self.read(v, env)
            require(
                0 < len(label) <= 64
                and label not in [e["key"] for e in entries]
                and value["kind"] == "scalar",
                "Ambiguous operand",
            )
            entries.append(dict(key=label, site=span(v), expression=ast.dump(v), value=value))
        self.row.update(status="supported", target=target, entries=entries)

    def trace(self, entry, obj, calls, previous):
        owner = self.row["owners"][0]
        fn = self.parents[owner]
        self.run(
            owner + ".__init__",
            fn,
            {fn.args.args[0].arg: self.receiver},
            boundary=previous["boundary"]["site"] if len(self.row["owners"]) > 1 else None,
        )
        rules.emit(self.row, "constructed", owner + ".__init__", fn)
        for i, call in enumerate(calls):
            self.call(
                self.row["entry"], entry, call, {obj: self.receiver}, terminal=i == len(calls) - 1
            )


def _side(rev, path, sid, previous, source):
    try:
        file, cls, method, _, row = fixture_activation._dispatch(rev, path, sid)
        if cls.bases and previous.get("status") == "unbound":
            return rules.unknown(rev, cls, method, previous)
        owners, entry, obj, calls = rules.scope(rev, path, file, cls, row, previous, source)
        result = rules.record(row, owners, previous)
        Forward(owners, result).trace(entry, obj, calls, previous)
        return result
    except rules.Stop as exc:
        return dict(**result, status=exc.reason, stop=exc.site)
    except DECLINE:
        return dict(status="unsupported")


def _compare(sides):
    left, right = sides["base"], sides["head"]
    if any(s["status"] != "supported" for s in sides.values()):
        return dict(status="withheld", **sides)
    if left["target"] == right["target"] and [v["key"] for v in left["entries"]] == [
        v["key"] for v in right["entries"]
    ]:
        for a, b in zip(left["entries"], right["entries"], strict=True):
            if a["expression"] != b["expression"]:
                bound = any(len(s["owners"]) > 1 for s in sides.values())
                return dict(
                    status="conditional" if bound else "local",
                    **sides,
                    needs=rules.assumptions(bound),
                    operation=dict(target=left["target"], base=a, head=b),
                )
    return dict(status="unproved", **sides)


def propose(pair, *, runner, sources):
    try:
        parent = dependency_lifecycle.propose(pair, runner=runner, sources=sources)
        paths = fixture_identity_check.verify(pair, parent["parent"]["paths"])
        revs = prepare(pair, paths, runner["extra"])
        tests = {}
        for sid, old in parent["tests"].items():
            sides = {
                k: _side(rev, paths["revisions"][k], sid, old.get(k, {}), sources[k])
                for k, rev in revs.items()
            }
            tests[sid] = _compare(sides)
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        return dict(parent=parent, tests=tests, links=links)
    except DECLINE:
        return None

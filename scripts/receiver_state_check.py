"""Reconstruct the ordered lookups with fresh binders and last-write searches."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    call_binding_check,
    dependency_lifecycle_check,
    fixture_activation_check,
    fixture_identity_check,
)
from scripts import receiver_state_contract as rules
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, span
from scripts.external_activation_contract import equal
from scripts.fixture_activation_contract import prepare
from scripts.fixture_identity_syntax import identifier


class Rebuild:
    def __init__(self, owners, row):
        self.owners = owners
        self.row = row
        self.events = row["events"]

    def last(self, field):
        for i in reversed(range(len(self.events))):
            event = self.events[i]
            if event["kind"] == "write" and event["field"] == field:
                return i
        return None

    def operand(self, node, env):
        match node:
            case ast.Constant():
                return rules.literal(node)
            case ast.Name(id=k):
                return env[k]
            case ast.Attribute(value=ast.Name(id=obj), attr=field):
                require(env[obj]["kind"] == "instance", "Different owner")
                pos = self.last(identifier(field))
                if pos is None:
                    raise rules.Stop("missing-field", node)
                return dict(self.events[pos]["value"], write=pos)
            case _:
                raise ValueError("Unproved expression")

    def store(self, key, stmt, env, value):
        match stmt:
            case ast.Assign(targets=[ast.Attribute(value=ast.Name(id=obj), attr=field)]):
                require(env[obj]["kind"] == "instance" and value is not None, "Unknown receiver")
                rules.emit(self.row, "write", key, stmt, field=identifier(field), value=value)
            case _:
                raise ValueError("Unsupported target")

    def handoff(self, caller, node):
        parent, methods = self.owners[1]
        initial = [fn for fn in methods if fn.name == "__init__"]
        if not initial:
            rules.emit(self.row, "super", caller, node, callee="object.__init__", definition=None)
            return
        fn = one(initial)
        key = parent + ".__init__"
        rules.emit(self.row, "super", caller, node, callee=key, definition=span(fn))
        env = {fn.args.args[0].arg: rules.instance(self.row["construct"])}
        protected = {e["field"] for e in self.events if e["kind"] == "write"}
        for stmt in body(fn):
            if not isinstance(stmt, ast.Pass):
                require(isinstance(stmt, ast.Assign), "Open parent effect")
                if (
                    isinstance(one(stmt.targets), ast.Attribute)
                    and stmt.targets[0].attr in protected
                ):
                    raise rules.Stop("parent-write", stmt)
                self.store(key, stmt, env, rules.literal(stmt.value))

    def invoke(self, caller, fn, node, env, stack, *, terminal=False):
        match node.func:
            case ast.Attribute(value=source, attr=attr):
                identifier(attr)
                receiver = self.operand(source, env)
            case _:
                raise ValueError("Dynamic lookup")
        if receiver["kind"] != "instance":
            raise rules.Stop("different-receiver", node.func)
        if self.last(attr) is not None:
            raise rules.Stop("shadowed-method", node.func)
        matches = [
            (owner + "." + attr, m)
            for owner, methods in self.owners
            for m in methods
            if m.name == attr
        ]
        if not matches:
            raise rules.Stop("unknown-method", node.func)
        key, method = matches[0]
        if key in stack or len(stack) == 6:
            raise rules.Stop("call-limit", node)
        expanded = rules.explicit(node)
        # Keyword evaluation order may differ from parameter declaration order.
        supplied = {source: receiver}
        for expr in [*node.args, *(kw.value for kw in node.keywords)]:
            supplied[expr] = self.operand(expr, env)
        binding, args = call_binding_check.reconstruct(method, expanded, fn)
        if binding["rejection"] is not None:
            raise rules.Stop("rejected-arguments", node)
        values = {
            k: supplied[expr] if expr in supplied else rules.literal(expr)
            for k, expr in args.items()
        }
        rules.emit(self.row, "call", caller, node, callee=key, binding=binding, arguments=values)
        if terminal:
            self.activation(key, method, values)
            return None
        return self.suite(key, method, values, (*stack, key))

    def suite(self, key, fn, env, stack, *, boundary=None):
        pending = boundary
        for stmt in body(fn):
            match stmt:
                case ast.Pass():
                    continue
                case ast.Expr(value=ast.Call() as call):
                    if pending is not None and span(call) == pending:
                        # The earlier verifier already proved the exact super syntax at this site.
                        self.handoff(key, call)
                        pending = None
                    else:
                        self.invoke(key, fn, call, env, stack)
                case ast.Assign(value=expr) | ast.Return(value=expr):
                    if isinstance(expr, ast.Call):
                        value = self.invoke(key, fn, expr, env, stack)
                    else:
                        value = self.operand(expr, env)
                    if isinstance(stmt, ast.Assign):
                        self.store(key, stmt, env, value)
                    else:
                        require(fn.name != "__init__" and stmt is body(fn)[-1], "Invalid return")
                        rules.emit(self.row, "return", key, stmt, value=value)
                        return value
                case _:
                    raise ValueError("Unknown statement")
        require(pending is None, "Missing base call")
        return None

    def activation(self, key, fn, env):
        match body(fn):
            case [
                ast.FunctionDef() as nested,
                ast.Return(value=ast.Call(func=ast.Name(id=used), args=[], keywords=[]) as call),
            ]:
                require(
                    identifier(used) == nested.name
                    and used not in env
                    and not (nested.returns or nested.type_params or nested.decorator_list)
                    and not any(ast.iter_child_nodes(nested.args)),
                    "Open closure",
                )
            case _:
                raise ValueError("Missing activation")
        ret = one(body(nested))
        require(
            isinstance(ret, ast.Return)
            and isinstance(ret.value, ast.Dict)
            and 1 <= len(ret.value.values) <= 16,
            "Missing dictionary",
        )
        target = key + "." + used
        rules.emit(self.row, "activate", key, call, callee=target, definition=span(nested))
        fields = {}
        for label, expr in zip(ret.value.keys, ret.value.values, strict=True):
            require(isinstance(label, ast.Constant) and type(label.value) is str, "Unknown key")
            value = self.operand(expr, env)
            require(
                1 <= len(label.value) <= 64
                and label.value not in fields
                and value["kind"] == "scalar",
                "Unverified read",
            )
            fields[label.value] = dict(
                key=label.value, expression=ast.dump(expr), site=span(expr), value=value
            )
        self.row.update(status="supported", target=target, entries=list(fields.values()))

    def reconstruct(self, entry, obj, calls, previous):
        child, methods = self.owners[0]
        ctor = one(fn for fn in methods if fn.name == "__init__")
        receiver = rules.instance(self.row["construct"])
        pending = previous["boundary"]["site"] if len(self.owners) == 2 else None
        key = child + ".__init__"
        self.suite(key, ctor, {ctor.args.args[0].arg: receiver}, (), boundary=pending)
        rules.emit(self.row, "constructed", key, ctor)
        for call in calls:
            self.invoke(
                self.row["entry"], entry, call, {obj: receiver}, (), terminal=call is calls[-1]
            )


def _inspect(rev, path, sid, previous, source):
    try:
        file, cls, method, _, row = fixture_activation_check._receiver(rev, path, sid)
        if cls.bases and previous.get("status") == "unbound":
            return rules.unknown(rev, cls, method, previous)
        owners, entry, obj, calls = rules.scope(rev, path, file, cls, row, previous, source)
        result = rules.record(row, owners, previous)
        Rebuild(owners, result).reconstruct(entry, obj, calls, previous)
        return result
    except rules.Stop as exc:
        return dict(**result, status=exc.reason, stop=exc.site)
    except DECLINE:
        return dict(status="unsupported")


def _pair(sides):
    if {s["status"] for s in sides.values()} != {"supported"}:
        return dict(status="withheld", **sides)
    left, right = (sides[k] for k in rules.SIDES)
    a, b = ({entry["key"]: entry for entry in s["entries"]} for s in (left, right))
    if tuple(a) == tuple(b) and left["target"] == right["target"]:
        changed = [k for k in a if a[k]["expression"] != b[k]["expression"]]
        if changed:
            k = changed[0]
            bound = len(left["owners"]) + len(right["owners"]) > 2
            return dict(
                status="conditional" if bound else "local",
                **sides,
                needs=rules.assumptions(bound),
                operation=dict(target=right["target"], base=a[k], head=b[k]),
            )
    return dict(status="unproved", **sides)


def verify(pair, evidence, *, runner, pins, sources, bindings):
    try:
        require(evidence.keys() == {"parent", "tests", "links"}, "Unexpected receipt")
        parent = evidence["parent"]
        prior = dependency_lifecycle_check.verify(
            pair, parent, runner=runner, pins=pins, sources=sources, bindings=bindings
        )
        require(prior["status"] == "verified", "Unverified lifecycle")
        verified = fixture_identity_check.verify(pair, parent["parent"]["paths"])
        revs = prepare(pair, verified, runner["extra"])
        tests = {}
        for sid, old in prior["tests"].items():
            sides = {
                k: _inspect(revs[k], verified["revisions"][k], sid, old.get(k, {}), sources[k])
                for k in reversed(rules.SIDES)
            }
            tests[sid] = _pair(sides)
        require(equal(tests, evidence["tests"]), "Altered receiver state")
        expected = {k: canonical_hash([parent["links"][k], v]) for k, v in tests.items()}
        require(expected == evidence["links"], "Detached calls")
        return dict(status="verified", runner_sha256=prior["runner_sha256"], tests=tests)
    except DECLINE:
        return dict(status="unverified")

"""Follow mutable returned instances through locals, project fields and bound calls."""

import ast

from codeimpact.real_evaluate import canonical_hash
from scripts import external_constructor, fixture_activation, fixture_identity_check, receiver_state
from scripts import external_constructor_contract as constructors
from scripts import object_mutation_contract as rules
from scripts import receiver_state_contract as state
from scripts.argument_syntax import one
from scripts.atlas_core import DECLINE, span
from scripts.fixture_activation_contract import prepare
from scripts.fixture_identity_syntax import identifier


class Forward(external_constructor.Forward):
    def __init__(self, owners, record, tree, init, methods):
        super().__init__(owners, record, tree, init)
        self.product = {m.name: m for m in methods}

    def call(self, caller, fn, call, env, *, terminal=False):
        if isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Call):
            if self.depth >= 6:
                raise state.Stop("call-limit", call)
            self.depth += 1
            receiver = self.call(caller, fn, call.func.value, env)
            self.depth -= 1
            call, env = rules.chained(call, env, receiver)
        return super().call(caller, fn, call, env, terminal=terminal)

    def lookup(self, fn, func, env):
        if isinstance(func, ast.Attribute):
            obj = self.read(func.value, env)
            if obj["kind"] == "external-object":
                key = identifier(func.attr)
                if key in self.objects[obj["allocation"]]:
                    raise state.Stop("shadowed-object-method", func)
                if key not in self.product:
                    raise state.Stop("unknown-object-method", func)
                return obj["class_id"] + "." + key, self.product[key], obj
        if fn in self.product.values():
            raise state.Stop("open-effect", func)
        return super().lookup(fn, func, env)

    def write(self, caller, stmt, env, value):
        dst = one(stmt.targets)
        if isinstance(dst, ast.Name):
            return rules.alias(self.row, caller, stmt, env, value)
        if isinstance(dst, ast.Attribute):
            obj = self.read(dst.value, env)
            if obj["kind"] == "external-object":
                if value["kind"] != "scalar":
                    raise state.Stop("open-object-value", stmt.value)
                field = identifier(dst.attr)
                ref = obj["allocation"]
                fields = self.objects[ref]
                previous = fields[field][0] if field in fields else None
                index = state.emit(
                    self.row,
                    "object-mutation",
                    caller,
                    stmt,
                    allocation=ref,
                    receiver=obj,
                    field=field,
                    previous=previous,
                    value=value,
                )
                fields[field] = (index, value)
                return
        if caller.startswith(self.row["external"]["class_id"] + "."):
            raise state.Stop("open-effect", stmt)
        super().write(caller, stmt, env, value)

    def run(self, caller, fn, env, *, boundary=None):
        events = self.row["events"]
        start = len(events) - 1
        # The call evidence holds the entry bindings even if a local is rebound.
        result = super().run(caller, fn, env.copy(), boundary=boundary)
        if fn in self.product.values():
            writes = [
                i for i in range(start + 1, len(events)) if events[i]["kind"] == "object-mutation"
            ]
            if result is None:
                result = dict(kind="scalar", value=None, origin=span(fn))
            state.emit(
                self.row,
                "method-return",
                caller,
                fn,
                call=start,
                allocation=env[fn.args.args[0].arg]["allocation"],
                mutations=writes,
                result=result,
            )
        return result


def _side(rev, path, sid, old, previous, source):
    if old["status"] == "unbound-parent":
        return rules.diagnostic(rev, old, previous)
    if not previous.get("binding") or old["status"] == "supported":
        return old
    try:
        file, cls, _, _, row = fixture_activation._dispatch(rev, path, sid)
        owners, entry, obj, calls, init, record, methods = rules.scope(
            rev, path, file, cls, row, previous, source, external_constructor._publish
        )
        Forward(owners, record, rev.tree(file), init, methods).trace(entry, obj, calls, previous)
        return record if any(e["kind"] == "object-return" for e in record["events"]) else old
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return old


def propose(pair, *, runner, sources):
    try:
        parent = external_constructor.propose(pair, runner=runner, sources=sources)
        lifecycle = parent["parent"]["parent"]["parent"]["parent"]["parent"]
        paths = fixture_identity_check.verify(pair, lifecycle["parent"]["paths"])
        revs = prepare(pair, paths, runner["extra"])
        tests = {}
        for sid, old in parent["tests"].items():
            sides = {
                k: _side(
                    rev,
                    paths["revisions"][k],
                    sid,
                    old[k],
                    lifecycle["tests"][sid].get(k, {}),
                    sources[k],
                )
                for k, rev in revs.items()
            }
            tests[sid] = constructors.assumptions(receiver_state._compare(sides))
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        return dict(parent=parent, tests=tests, links=links)
    except DECLINE:
        return None

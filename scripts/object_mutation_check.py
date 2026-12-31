"""Reconstruct method selection and last writes using revision-local allocation events."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    external_constructor_check,
    fixture_activation_check,
    fixture_identity_check,
    receiver_state_check,
)
from scripts import external_constructor_contract as constructors
from scripts import object_mutation_contract as rules
from scripts import receiver_state_contract as state
from scripts.argument_syntax import one
from scripts.atlas_core import DECLINE, span
from scripts.external_activation_contract import equal
from scripts.fixture_activation_contract import prepare
from scripts.fixture_identity_syntax import identifier


class Replay(external_constructor_check.Replay):
    def __init__(self, owners, record, tree, init, methods):
        super().__init__(owners, record, tree, init)
        self.product = methods

    def source(self, obj, key):
        ref = obj["allocation"]
        end = obj["returned"]
        init = self.events[ref]
        result = self.events[end]
        require(
            ref < end
            and init["kind"] == "initialize"
            and init["callee"] == self.row["external"]["class_id"] + ".__init__"
            and result["kind"] == "object-return"
            and result["allocation"] == ref
            and all(obj[k] == v for k, v in result["result"].items()),
            "Detached receiver",
        )
        for i in range(len(self.events) - 1, ref, -1):
            e = self.events[i]
            if (
                e["kind"] in ("object-write", "object-mutation")
                and e["allocation"] == ref
                and e["field"] == key
            ):
                require((i < end) == (e["kind"] == "object-write"), "Wrong write phase")
                return i
        return None

    def operand(self, node, env):
        if isinstance(node, ast.Attribute):
            obj = super().operand(node.value, env)
            if obj["kind"] == "external-object":
                label = identifier(node.attr)
                index = self.source(obj, label)
                if index is None:
                    raise state.Stop("missing-object-field", node)
                return dict(
                    self.events[index]["value"], object=obj, field=label, object_write=index
                )
        return super().operand(node, env)

    def invoke(self, caller, fn, node, env, stack, *, terminal=False):
        match node.func:
            case ast.Attribute(value=ast.Call() as inner):
                if len(stack) >= 6:
                    raise state.Stop("call-limit", node)
                source = self.invoke(caller, fn, inner, env, (*stack, None))
                node, env = rules.chained(node, env, source)
        return super().invoke(caller, fn, node, env, stack, terminal=terminal)

    def resolve(self, fn, target, env):
        match target:
            case ast.Attribute(value=base, attr=key):
                obj = self.operand(base, env)
                if obj["kind"] == "external-object":
                    if self.source(obj, identifier(key)) is not None:
                        raise state.Stop("shadowed-object-method", target)
                    for candidate in self.product:
                        if candidate.name == key:
                            return self.row["external"]["class_id"] + "." + key, candidate, obj
                    raise state.Stop("unknown-object-method", target)
        if fn in self.product:
            raise state.Stop("open-effect", target)
        return super().resolve(fn, target, env)

    def store(self, key, stmt, env, value):
        match one(stmt.targets):
            case ast.Name(id=label):
                identifier(label)
                previous = env.get(label)
                if value["kind"] != "external-object" or (
                    previous is not None and previous["kind"] != "external-object"
                ):
                    raise state.Stop("open-alias", stmt)
                idx = state.emit(
                    self.row,
                    "alias",
                    key,
                    stmt,
                    local=label,
                    previous=previous,
                    value=value,
                    source=span(stmt.value),
                )
                env[label] = dict(self.events[idx]["value"], alias=idx)
                return
            case ast.Attribute(value=base, attr=field):
                receiver = self.operand(base, env)
                if receiver["kind"] == "external-object":
                    if value["kind"] != "scalar":
                        raise state.Stop("open-object-value", stmt.value)
                    pos = self.source(receiver, identifier(field))
                    state.emit(
                        self.row,
                        "object-mutation",
                        key,
                        stmt,
                        allocation=receiver["allocation"],
                        receiver=receiver,
                        field=field,
                        previous=pos,
                        value=value,
                    )
                    return
        if key.rpartition(".")[0] == self.row["external"]["class_id"]:
            raise state.Stop("open-effect", stmt)
        super().store(key, stmt, env, value)

    def suite(self, key, fn, env, stack, *, boundary=None):
        pos = len(self.events) - 1
        result = super().suite(key, fn, dict(env), stack, boundary=boundary)
        if fn in self.product:
            call = self.events[pos]
            bound = self.events[call["lookup"]]["receiver"]
            require(
                call["callee"] == key and bound == call["arguments"][fn.args.args[0].arg],
                "Changed receiver",
            )
            indices = [
                i
                for i in range(len(self.events) - 1, pos, -1)
                if self.events[i]["kind"] == "object-mutation"
            ]
            if result is None:
                result = dict(kind="scalar", value=None, origin=span(fn))
            state.emit(
                self.row,
                "method-return",
                key,
                fn,
                call=pos,
                allocation=bound["allocation"],
                mutations=indices[::-1],
                result=result,
            )
        return result


def _inspect(rev, path, sid, old, previous, source):
    if old["status"] == "unbound-parent":
        return rules.diagnostic(rev, old, previous)
    if not previous.get("binding") or old["status"] == "supported":
        return old
    try:
        file, cls, _, _, row = fixture_activation_check._receiver(rev, path, sid)
        owners, entry, obj, calls, init, record, methods = rules.scope(
            rev, path, file, cls, row, previous, source, external_constructor_check._resolve
        )
        Replay(owners, record, rev.tree(file), init, methods).reconstruct(
            entry, obj, calls, previous
        )
        return record if any(e["kind"] == "object-return" for e in record["events"]) else old
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return old


def verify(pair, evidence, *, runner, pins, sources, bindings):
    try:
        require(evidence.keys() == {"parent", "tests", "links"}, "Unexpected receipt")
        parent = evidence["parent"]
        prior = external_constructor_check.verify(
            pair, parent, runner=runner, pins=pins, sources=sources, bindings=bindings
        )
        require(prior["status"] == "verified", "Unverified constructor evidence")
        lifecycle = parent["parent"]["parent"]["parent"]["parent"]["parent"]
        paths = fixture_identity_check.verify(pair, lifecycle["parent"]["paths"])
        revs = prepare(pair, paths, runner["extra"])
        tests = {}
        for sid, old in prior["tests"].items():
            sides = {
                k: _inspect(
                    revs[k],
                    paths["revisions"][k],
                    sid,
                    old[k],
                    lifecycle["tests"][sid].get(k, {}),
                    sources[k],
                )
                for k in reversed(state.SIDES)
            }
            tests[sid] = constructors.assumptions(receiver_state_check._pair(sides))
        require(equal(tests, evidence["tests"]), "Altered alias or mutation history")
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        require(links == evidence["links"], "Detached mutation evidence")
        return dict(status="verified", runner_sha256=prior["runner_sha256"], tests=tests)
    except DECLINE:
        return dict(status="unverified")

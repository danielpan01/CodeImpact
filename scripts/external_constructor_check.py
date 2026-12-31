"""Resolve the pinned export backward and reconstruct each object's own write history."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import external_constructor_contract as rules
from scripts import (
    fixture_activation_check,
    fixture_identity_check,
    receiver_state_check,
    scalar_conversion_check,
)
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, span
from scripts.external_activation_contract import equal
from scripts.fixture_activation_contract import prepare
from scripts.fixture_identity_syntax import identifier


def _resolve(rows, export, base):
    if export:
        base_alias = one(item for item in export.names if (item.asname or item.name) == base)
        other = one(item for item in export.names if item is not base_alias)
        member = identifier(other.asname or other.name)
        product = one(n for n in rows if n.name == other.name)
        parent = one(n for n in rows if n.name == base_alias.name)
    else:
        parent = one(n for n in rows if n.name == base)
        product = one(n for n in rows if n is not parent)
        member = product.name
    return parent, product, member


def _masked(fn, label):
    a = fn.args
    if any(p.arg == label for p in [*a.args, *a.kwonlyargs]) or (a.kwarg and a.kwarg.arg == label):
        return True
    for item in fn.body:
        if isinstance(item, ast.FunctionDef) and item.name == label:
            return True
        if isinstance(item, ast.Assign) and any(
            isinstance(n, ast.Name) and n.id == label and isinstance(n.ctx, ast.Store)
            for target in item.targets
            for n in ast.walk(target)
        ):
            return True
    return False


def _import(tree, fn, label):
    require(not _masked(fn, label), "Masked alias")
    found = []
    for stmt in reversed(tree.body):
        if isinstance(stmt, (ast.ImportFrom, ast.Import)):
            for item in stmt.names:
                require(item.name != "*", "Open namespace")
                if (item.asname or item.name.split(".")[0]) == label:
                    require(isinstance(stmt, ast.ImportFrom), "Different import")
                    found.append((stmt, item))
        elif isinstance(stmt, ast.Assign):
            require(one(stmt.targets).id != label, "Overwritten alias")
        elif isinstance(stmt, (ast.FunctionDef, ast.ClassDef)):
            require(stmt.name != label, "Replaced alias")
    for node in ast.walk(tree):
        if isinstance(node, (ast.Attribute, ast.Subscript)) and isinstance(
            node.ctx, (ast.Store, ast.Del)
        ):
            while isinstance(node, (ast.Attribute, ast.Subscript)):
                node = node.value
            require(not isinstance(node, ast.Name) or node.id != label, "Mutated alias")
    return one(found)


class Replay(scalar_conversion_check.Replay):
    def __init__(self, owners, record, tree, init):
        super().__init__(owners, record, None, tree)
        self.init = init

    def operand(self, node, env):
        if isinstance(node, ast.Attribute):
            source = super().operand(node.value, env)
            if source["kind"] == "external-object":
                field = identifier(node.attr)
                ref = source["allocation"]
                require(
                    self.events[ref]["callee"] == source["class_id"] + ".__init__"
                    and self.events[source["returned"]]["allocation"] == ref,
                    "Detached result",
                )
                for i in range(source["returned"] - 1, ref, -1):
                    event = self.events[i]
                    if (
                        event["kind"] == "object-write"
                        and event["allocation"] == ref
                        and event["field"] == field
                    ):
                        return dict(event["value"], object=source, field=field, object_write=i)
                raise state.Stop("missing-object-field", node)
        return super().operand(node, env)

    def invoke(self, caller, fn, node, env, stack, *, terminal=False):
        info = self.row["external"]
        match node.func:
            case ast.Name(id=alias) if info["direct"]:
                member = info["member"]
            case ast.Attribute(value=ast.Name(id=alias), attr=member) if not info["direct"]:
                pass
            case _:
                return super().invoke(caller, fn, node, env, stack, terminal=terminal)
        if alias != info["alias"] or fn not in self.owners[0][1]:
            return super().invoke(caller, fn, node, env, stack, terminal=terminal)
        if _masked(fn, alias):
            raise state.Stop("shadowed-import", node.func)
        if member != info["member"]:
            raise state.Stop("unknown-external", node.func)
        if len(stack) >= 6:
            raise state.Stop("call-limit", node)
        key = info["class_id"]
        idx = state.emit(
            self.row,
            "constructor-lookup",
            caller,
            node.func,
            callee=key,
            public=info["public"],
            definition=info["definition"],
        )
        binding, values = self.arguments(
            caller, fn, rules.implicit(node), env, idx, self.init, {}, stack
        )
        receiver = self.init.args.args[0].arg
        require(binding["bindings"][receiver] == 0, "Missing implicit receiver")
        instance = dict(
            kind="external-object", class_id=key, origin=span(node), allocation=len(self.events)
        )
        values[receiver] = instance
        ref = state.emit(
            self.row,
            "initialize",
            caller,
            node,
            lookup=idx,
            callee=key + ".__init__",
            definition=span(self.init),
            implicit_receiver=receiver,
            binding=binding,
            arguments=values,
        )
        for item in body(self.init):
            if isinstance(item, ast.Assign):
                atom = self.operand(item.value, values)
                if atom["kind"] != "scalar":
                    raise state.Stop("open-object-value", item.value)
                state.emit(
                    self.row,
                    "object-write",
                    self.events[ref]["callee"],
                    item,
                    allocation=ref,
                    field=item.targets[0].attr,
                    value=atom,
                )
        stop = state.emit(self.row, "object-return", caller, node, allocation=ref, result=instance)
        return dict(instance, returned=stop)


def _inspect(rev, path, sid, old, previous, source):
    if old["status"] == "unbound-parent":
        return rules.diagnostic(rev, old, previous, _import)
    if old["status"] != "unsupported" or not previous.get("binding"):
        return old
    try:
        file, cls, _, _, row = fixture_activation_check._receiver(rev, path, sid)
        owners, entry, obj, calls, init, record = rules.scope(
            rev, path, file, cls, row, previous, source, _resolve
        )
        Replay(owners, record, rev.tree(file), init).reconstruct(entry, obj, calls, previous)
        return record if any(e["kind"] == "object-return" for e in record["events"]) else old
    except state.Stop as exc:
        return dict(**record, status=exc.reason, stop=exc.site)
    except DECLINE:
        return old


def verify(pair, evidence, *, runner, pins, sources, bindings):
    try:
        require(evidence.keys() == {"parent", "tests", "links"}, "Unexpected receipt")
        parent = evidence["parent"]
        prior = scalar_conversion_check.verify(
            pair, parent, runner=runner, pins=pins, sources=sources, bindings=bindings
        )
        require(prior["status"] == "verified", "Unverified scalar values")
        lifecycle = parent["parent"]["parent"]["parent"]["parent"]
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
            tests[sid] = rules.assumptions(receiver_state_check._pair(sides))
        require(equal(tests, evidence["tests"]), "Altered constructor evidence")
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        require(links == evidence["links"], "Detached object evidence")
        return dict(status="verified", runner_sha256=prior["runner_sha256"], tests=tests)
    except DECLINE:
        return dict(status="unverified")

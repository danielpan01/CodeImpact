"""Rebuild container accesses from source and search prior writes by location and identity."""

import ast

from codeimpact.real_evaluate import canonical_hash, require
from scripts import container_alias_contract as rules
from scripts import (
    external_constructor_check,
    fixture_activation_check,
    fixture_identity_check,
    object_mutation_check,
    receiver_state_check,
)
from scripts import external_constructor_contract as constructors
from scripts import object_mutation_contract as objects
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body
from scripts.atlas_core import DECLINE, span
from scripts.external_activation_contract import equal
from scripts.fixture_activation_contract import prepare


def _fields(events, ref, start):
    writes = {}
    for i in range(len(events) - 1, ref, -1):
        e = events[i]
        if e["kind"] in ("object-write", "object-mutation") and e["allocation"] == ref:
            writes.setdefault(e["field"], []).append(i)
    fields = {}
    changed = False
    reverted = False
    for key, indices in writes.items():
        first = next((i for i in indices if i < start), None)
        last = indices[0]

        def different(i, first=first):
            return first is None or not equal(
                events[first]["value"]["value"], events[i]["value"]["value"]
            )

        altered = next((i for i in reversed(indices) if i > start and different(i)), None)
        changed |= different(last)
        reverted |= altered is not None
        fields[key] = dict(initial=first, last=last, changed_at=altered)
    return fields, "changed" if changed else "restored" if reverted else "preserved"


def observations(events):
    """Group by location, then reconstruct its original object's state independently."""
    groups = {}
    for i, event in enumerate(events):
        match event:
            case {"kind": "container", "entries": entries}:
                for entry in entries:
                    groups[i, entry["key"]] = [(i, entry["value"]["allocation"])]
            case {"kind": "capture", "items": items}:
                for item in items:
                    if item["value"]["kind"] == "external-object":
                        groups[i, item["key"]] = [(i, item["value"]["allocation"])]
            case {"kind": "set-key", "capture": ref, "key": k, "value": value}:
                if value["kind"] == "external-object" or (ref, k) in groups:
                    groups.setdefault((ref, k), []).append((i, value.get("allocation")))
            case {"kind": "slot-write", "container": ref, "key": k, "value": value}:
                groups.setdefault((ref, k), []).append((i, value["allocation"]))
            case {"kind": "write", "field": field, "value": value}:
                if value["kind"] == "external-object" or (None, field) in groups:
                    groups.setdefault((None, field), []).append((i, value.get("allocation")))
    records = []
    for (ref, key), history in groups.items():
        first, obj = history[0]
        if history[-1][1] != obj:
            status = "replaced"
        elif any(other != obj for _, other in history):
            status = "restored"
        else:
            status = "retained"
        fields, result = _fields(events, obj, first)
        records.append(
            dict(
                location=dict(field=key) if ref is None else dict(container=ref, key=key),
                allocation=obj,
                history=[i for i, _ in history],
                reference=status,
                fields=fields,
                state=result,
            )
        )
    return records


class Replay(object_mutation_check.Replay):
    def __init__(self, owners, record, tree, init, methods):
        super().__init__(owners, record, tree, init, methods)
        self.frames = [record["entry"]]
        self.started = False

    def suite(self, key, fn, env, stack, *, boundary=None):
        self.frames.append(key)
        start = len(self.events)
        try:
            result = super().suite(key, fn, env, stack, boundary=boundary)
            if fn in self.product:
                writes = [
                    pos
                    for pos in range(len(self.events) - 2, start - 1, -1)
                    if self.events[pos]["kind"] == "slot-write"
                ]
                if writes:
                    self.events[-1]["slot_writes"] = writes[::-1]
            return result
        finally:
            self.frames.pop()

    def activation(self, key, fn, env):
        self.frames.append(key + "." + body(fn)[0].name)
        try:
            return super().activation(key, fn, env)
        finally:
            self.frames.pop()

    def resolve(self, fn, target, env):
        match target:
            case ast.Attribute(value=ast.List() | ast.Dict() | ast.Subscript() | ast.Attribute()):
                target, env = rules.field(target, self.operand(target.value, env))
        return super().resolve(fn, target, env)

    def slots(self, ref):
        initial = self.events[ref]
        require(initial["kind"] == "container", "Detached slot")
        entries = {}
        for i in range(len(self.events) - 1, ref, -1):
            e = self.events[i]
            if e["kind"] == "slot-write" and e["container"] == ref:
                entries.setdefault(e["key"], (i, e["value"]))
        for e in initial["entries"]:
            entries.setdefault(e["key"], (ref, e["value"]))
        return entries

    def operand(self, node, env):
        match node:
            case ast.List() | ast.Dict():
                self.started = True
                layout, items = rules.literal(node)
                entries = []
                for label, key_site, expr in items:
                    value = self.operand(expr, env)
                    if value["kind"] != "external-object":
                        raise state.Stop("open-element", expr)
                    entries.append(dict(site=span(expr), key_site=key_site, value=value, key=label))
                ref = state.emit(
                    self.row, "container", self.frames[-1], node, layout=layout, entries=entries
                )
                return dict(kind="container", origin=span(node), container=ref)
            case ast.Subscript(value=holder, slice=key):
                ref = rules.container(holder, env, self.operand)
                if ref is not None:
                    label = rules.index(key, self.events[ref]["layout"])
                    current = self.slots(ref)
                    if label not in current:
                        raise state.Stop("missing-slot", node)
                    source, value = current[label]
                    idx = state.emit(
                        self.row,
                        "slot-read",
                        self.frames[-1],
                        node,
                        container=ref,
                        key=label,
                        source=source,
                        allocation=value["allocation"],
                    )
                    return dict(value, slot_read=idx)
            case ast.Attribute(value=ast.Subscript() as sub):
                node, env = rules.field(node, self.operand(sub, env))
        return super().operand(node, env)

    def store(self, key, stmt, env, value):
        match stmt.targets:
            case [ast.Name()] if value["kind"] == "container" or (
                value["kind"] == "scalar" and "object_write" in value
            ):
                return rules.local(self.row, key, stmt, env, value)
            case [ast.Subscript(value=holder, slice=sub) as dest]:
                ref = rules.container(holder, env, self.operand)
                if ref is not None:
                    if value["kind"] != "external-object":
                        raise state.Stop("open-element", stmt.value)
                    layout = self.events[ref]["layout"]
                    label = rules.index(sub, layout)
                    current = self.slots(ref)
                    if layout == "list" and label not in current:
                        raise state.Stop("missing-slot", dest)
                    if len(current.keys() | {label}) > rules.LIMIT:
                        raise state.Stop("container-limit", dest)
                    state.emit(
                        self.row,
                        "slot-write",
                        key,
                        stmt,
                        container=ref,
                        key=label,
                        previous=current[label][0] if label in current else None,
                        value=value,
                    )
                    return
        super().store(key, stmt, env, value)


def _inspect(rev, path, sid, old, previous, source):
    if old["status"] == "unbound-parent":
        return rules.diagnostic(rev, old)
    if old["status"] == "supported":
        tracks = observations(old["events"])
        if any("container" in t["location"] for t in tracks):
            return dict(old, observations=tracks)
        return old
    if not previous.get("binding"):
        return old
    try:
        file, cls, _, _, row = fixture_activation_check._receiver(rev, path, sid)
        owners, entry, obj, calls, init, record, methods = objects.scope(
            rev, path, file, cls, row, previous, source, external_constructor_check._resolve
        )
        replay = Replay(owners, record, rev.tree(file), init, methods)
        try:
            replay.reconstruct(entry, obj, calls, previous)
        except state.Stop as exc:
            if not replay.started:
                return old
            return dict(**record, status=exc.reason, stop=exc.site)
        tracks = observations(replay.events)
        if any("container" in t["location"] for t in tracks):
            return dict(record, observations=tracks)
        return old
    except DECLINE:
        return old


def verify(pair, evidence, *, runner, pins, sources, bindings):
    try:
        require(evidence.keys() == {"parent", "tests", "links"}, "Unexpected receipt")
        parent = evidence["parent"]
        prior = object_mutation_check.verify(
            pair, parent, runner=runner, pins=pins, sources=sources, bindings=bindings
        )
        require(prior["status"] == "verified", "Unverified object history")
        lifecycle = rules.lifecycle(parent)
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
        require(equal(tests, evidence["tests"]), "Altered slot or restoration history")
        links = {sid: canonical_hash([parent["links"][sid], row]) for sid, row in tests.items()}
        require(links == evidence["links"], "Detached container evidence")
        return dict(status="verified", runner_sha256=prior["runner_sha256"], tests=tests)
    except DECLINE:
        return dict(status="unverified")

"""Track returned objects in literal dictionaries and lists, scoped to one fixture prefix."""

import ast

from codeimpact.real_evaluate import canonical_hash
from scripts import container_alias_contract as rules
from scripts import (
    external_constructor,
    fixture_activation,
    fixture_identity_check,
    object_mutation,
    receiver_state,
)
from scripts import external_constructor_contract as constructors
from scripts import object_mutation_contract as objects
from scripts import receiver_state_contract as state
from scripts.argument_syntax import body, one
from scripts.atlas_core import DECLINE, span
from scripts.fixture_activation_contract import prepare


def observations(events):
    """Start a comparison at the first returned object held at each location."""
    fields = {}
    seen = {}

    def bind(location, pos, value):
        obj = value.get("allocation")
        identity = tuple(location.items())
        if identity not in seen:
            if value["kind"] != "external-object":
                return
            initial = {
                k: dict(initial=i, last=i, changed_at=None) for k, i in fields.get(obj, {}).items()
            }
            seen[identity] = dict(
                location=location, allocation=obj, history=[], reference="retained", fields=initial
            )
        record = seen[identity]
        record["history"].append(pos)
        if obj != record["allocation"]:
            record["reference"] = "replaced"
        elif record["reference"] == "replaced":
            record["reference"] = "restored"

    for i, event in enumerate(events):
        kind = event["kind"]
        if kind in {"container", "capture"}:
            for entry in event["entries" if kind == "container" else "items"]:
                bind(dict(container=i, key=entry["key"]), i, entry["value"])
        elif kind in {"slot-write", "set-key"}:
            ref = event["container" if kind == "slot-write" else "capture"]
            bind(dict(container=ref, key=event["key"]), i, event["value"])
        elif kind == "write":
            bind(dict(field=event["field"]), i, event["value"])
        elif kind in {"object-write", "object-mutation"}:
            ref, field = event["allocation"], event["field"]
            fields.setdefault(ref, {})[field] = i
            for record in seen.values():
                if ref != record["allocation"]:
                    continue
                track = record["fields"].setdefault(field, dict(initial=None, changed_at=i))
                track["last"] = i
                initial = track["initial"]
                if track["changed_at"] is None and scalar(events, initial) != scalar(events, i):
                    track["changed_at"] = i
    for record in seen.values():
        record["state"] = "preserved"
        for track in record["fields"].values():
            if track["changed_at"] is None:
                continue
            if track["initial"] is None or scalar(events, track["last"]) != scalar(
                events, track["initial"]
            ):
                record["state"] = "changed"
                break
            record["state"] = "restored"
    return list(seen.values())


def scalar(events, i):
    atom = events[i]["value"]["value"]
    return type(atom), atom


class Forward(object_mutation.Forward):
    def __init__(self, owners, record, tree, init, methods):
        super().__init__(owners, record, tree, init, methods)
        self.cells = {}
        self.frame = record["entry"]
        self.started = False

    def run(self, caller, fn, env, *, boundary=None):
        outer, self.frame = self.frame, caller
        try:
            result = super().run(caller, fn, env, boundary=boundary)
            if fn in self.product.values():
                history = self.row["events"]
                end = history[-1]
                writes = [
                    i
                    for i in range(end["call"] + 1, len(history))
                    if history[i]["kind"] == "slot-write"
                ]
                if writes:
                    end["slot_writes"] = writes
            return result
        finally:
            self.frame = outer

    def finish(self, key, method, env):
        outer, self.frame = self.frame, key + "." + body(method)[0].name
        try:
            return super().finish(key, method, env)
        finally:
            self.frame = outer

    def lookup(self, fn, func, env):
        # The inherited fallback can consult its receiver twice. Consume a slot only once.
        if isinstance(func, ast.Attribute) and isinstance(
            func.value, (ast.List, ast.Dict, ast.Subscript, ast.Attribute)
        ):
            func, env = rules.field(func, self.read(func.value, env))
        return super().lookup(fn, func, env)

    def read(self, expr, env):
        if isinstance(expr, (ast.Dict, ast.List)):
            self.started = True
            kind, items = rules.literal(expr)
            entries = []
            for label, site, node in items:
                value = self.read(node, env)
                if value["kind"] != "external-object":
                    raise state.Stop("open-element", node)
                entries.append(dict(key=label, key_site=site, site=span(node), value=value))
            pos = state.emit(self.row, "container", self.frame, expr, layout=kind, entries=entries)
            self.cells[pos] = {e["key"]: (pos, e["value"]) for e in entries}
            return dict(kind="container", container=pos, origin=span(expr))
        if isinstance(expr, ast.Subscript):
            ref = rules.container(expr.value, env, self.read)
            if ref is not None:
                label = rules.index(expr.slice, self.row["events"][ref]["layout"])
                if label not in self.cells[ref]:
                    raise state.Stop("missing-slot", expr)
                source, obj = self.cells[ref][label]
                pos = state.emit(
                    self.row,
                    "slot-read",
                    self.frame,
                    expr,
                    container=ref,
                    key=label,
                    source=source,
                    allocation=obj["allocation"],
                )
                return dict(obj, slot_read=pos)
        if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Subscript):
            expr, env = rules.field(expr, self.read(expr.value, env))
        return super().read(expr, env)

    def write(self, caller, stmt, env, value):
        target = one(stmt.targets)
        if isinstance(target, ast.Name) and (
            value["kind"] == "container" or (value["kind"] == "scalar" and "object_write" in value)
        ):
            return rules.local(self.row, caller, stmt, env, value)
        if isinstance(target, ast.Subscript):
            ref = rules.container(target.value, env, self.read)
            if ref is not None:
                if value["kind"] != "external-object":
                    raise state.Stop("open-element", stmt.value)
                layout = self.row["events"][ref]["layout"]
                label = rules.index(target.slice, layout)
                cells = self.cells[ref]
                if label not in cells:
                    if layout == "list":
                        raise state.Stop("missing-slot", target)
                    if len(cells) >= rules.LIMIT:
                        raise state.Stop("container-limit", target)
                pos = state.emit(
                    self.row,
                    "slot-write",
                    caller,
                    stmt,
                    container=ref,
                    key=label,
                    previous=cells[label][0] if label in cells else None,
                    value=value,
                )
                cells[label] = (pos, value)
                return
        super().write(caller, stmt, env, value)


def _complete(record, fallback):
    tracks = observations(record["events"])
    if any("container" in track["location"] for track in tracks):
        return dict(record, observations=tracks)
    return fallback


def _side(rev, path, sid, old, previous, source):
    if old["status"] == "unbound-parent":
        return rules.diagnostic(rev, old)
    if old["status"] == "supported":
        return _complete(old, old)
    if not previous.get("binding"):
        return old
    try:
        file, cls, _, _, row = fixture_activation._dispatch(rev, path, sid)
        owners, entry, obj, calls, init, record, methods = objects.scope(
            rev, path, file, cls, row, previous, source, external_constructor._publish
        )
        engine = Forward(owners, record, rev.tree(file), init, methods)
        try:
            engine.trace(entry, obj, calls, previous)
        except state.Stop as exc:
            if not engine.started:
                return old
            return dict(**record, status=exc.reason, stop=exc.site)
        return _complete(record, old)
    except DECLINE:
        return old


def propose(pair, *, runner, sources):
    try:
        parent = object_mutation.propose(pair, runner=runner, sources=sources)
        lifecycle = rules.lifecycle(parent)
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

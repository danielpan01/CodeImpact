"""Offline bilateral evidence for a receiver or one driven helper."""

import ast
from itertools import pairwise

from codeimpact import analyzer
from codeimpact.models import SourceLocation, SourceRange
from scripts import retry_policy, transfer_bindings, transfer_calls
from scripts.guarded_typing import replacement
from scripts.initialization_impact import MODULE, hop
from scripts.policy_library import TARGET, provider
from scripts.postponed_imports import require, span
from scripts.retry_policy import DECLINE


def library(snapshot, root, proven):
    # A proof from this same frozen analysis certifies the complete provider
    # contract, including branches not taken. Read exact nodes in its perform
    # range. Independent index validation never uses this shortcut.
    lib = proven or provider(snapshot, root)
    lo, hi = lib["target"]
    text = snapshot.files[root + "/retry.py"].split("\n")
    (perform,) = ast.parse("\n" * (lo - 1) + "\n".join(text[lo - 1 : hi])).body
    info, decision, _, callback, _ = perform.body[1].body[0].handlers[0].body
    stmts = decision.body
    hook = callback.body[0].body[0].value.value.args[0]
    require(ast.unparse(hook) == "before_retry(info)")
    return dict(
        lib,
        hook=span(hook),
        info=span(info.body[0]),
        invoke=span(stmts[0].value),
        unpack=span(stmts[-1]),
        inspect=span(stmts[-1].value.test) if lib["modern"] else None,
        wait=span(stmts[-1].value.body) if lib["modern"] else None,
    )


def paths(snapshot, root, ids, slices, version, proven=None):
    try:
        lib = library(snapshot, root, proven)
    except DECLINE:
        return {}
    scopes, records = {}, {}
    for sid in sorted(ids):
        client = sid.split("::")[0]
        try:
            if client not in scopes:
                scopes[client] = None
                scopes[client] = transfer_bindings.scope(snapshot, client, root)
            if not scopes[client]:
                continue
            records[sid] = transfer_calls.trace(scopes[client], sid, lib, slices, version)
        except DECLINE:
            continue
    return records


def verify(edges, root, sid, side, row):
    used = []

    def link(source, target, sites, kind="call", target_span=None):
        edge = hop(edges, source, target, kind, side, sites)
        for evidence in getattr(edge, side):
            loc = evidence.target_location
            require(evidence.location.path == source.split("::")[0])
            require(loc.path == target.split("::")[0])
            if target_span:
                require([loc.line, loc.end_line] == target_span)
        used.append(edge.id)

    client = row["client"] + MODULE
    package = root + "/__init__.py" + MODULE
    library = row["provider"] + MODULE
    source = row["source_id"]
    wrapped, target = row["path"][-2:]
    link(client, package, [row["package_import"]], "import")
    link(package, library, [row["export"]], "import")
    if sid != source:
        link(sid, source, [row["outer"]], target_span=row["helper"])
    if "class_id" in row:
        link(source, row["class_id"], row["constructed"], target_span=row["class_range"])
    else:
        link(source, row["job"], [row["call"]])
    link(row["job"], library, [row["decorator"]])
    link(
        wrapped,
        row["provider"] + "::get_method",
        row["lookups"],
        target_span=row["lookup_definition"],
    )
    link(wrapped, target, [row["dispatch"]], target_span=row["target"])
    require((source, wrapped, "call") not in edges)
    return sorted(used)


def bilateral(request, report, slices, version, frozen=None):
    roots = [s.removesuffix(TARGET) for s in report.changed if s.endswith(TARGET)]
    if (
        len(roots) != 1
        or not slices
        or version != (3, 10)
        or report.removed
        or request.base.files.keys() != request.head.files.keys()
        or any(
            len(s.files) > 32 or sum(map(len, s.files.values())) > 150000
            for s in (request.base, request.head)
        )
    ):
        return {}, {}
    ids = [
        rec.symbol
        for rec in report.recommendations
        if rec.reason == "Conservative module/import dependency"
        and rec.path_revision == "both"
        and rec.symbol not in report.changed
        and "." not in rec.symbol.split("::")[1]
    ]
    if not 1 <= len(ids) <= 64:
        return {}, {}
    root = roots[0]
    previous = next(iter(frozen.proof.values()), {}) if frozen and frozen.request is request else {}
    left = paths(request.base, root, ids, slices, version, previous.get("before"))
    if not left:
        return {}, {}
    right = paths(request.head, root, left, slices, version, previous.get("after"))
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    proof, bypasses = {}, {}
    for sid, after in right.items():
        before = left[sid]
        try:
            require(before["modern"] != after["modern"])
            for key in ("path", "binding", "job", "policy_name", "outcome", "receiver"):
                require(before.get(key) == after.get(key))
            checked = verify(edges, root, sid, "before", before)
            require(checked == verify(edges, root, sid, "after", after))
            dest = proof if before["operations"] and after["operations"] else bypasses
            dest[sid] = dict(before=before, after=after, verified_edges=checked)
        except DECLINE:
            continue
    return proof, bypasses


def add(index, row):
    path = row["client"]
    line, end = row["call"]
    steps = ", ".join(f"{op} {lo}-{hi}" for op, (lo, hi) in row["operations"].items())
    text = f"{path}:{line} drives the wrapper. First failure reaches {row['provider']} {steps}."
    index.add_edge(
        row["source_id"],
        row["path"][-2],
        "call",
        text,
        SourceLocation(path=path, line=line, end_line=end),
    )


def upgrade(report, proof):
    nodes = {n.id: n for n in report.nodes}
    indexes = []
    for side in ("before", "after"):
        index = analyzer.Index(nodes=nodes)
        for record in proof.values():
            row = record[side]
            start, end = row["definition"]
            index.ranges[row["path"][-2]] = SourceRange(line=start, end_line=end)
            add(index, row)
        indexes.append(index)
    extra = analyzer.merge_edges(*indexes)
    report.edges = sorted(
        [*report.edges, *extra.values()], key=lambda e: (e.source, e.target, e.kind)
    )
    report.stats["edges"] = len(report.edges)
    rows = {rec.symbol: rec for rec in report.recommendations}
    calls = {(e.source, e.target): e for e in report.edges if e.kind == "call"}
    for sid, record in proof.items():
        path = [sid, *record["before"]["path"]]
        rec = replacement(report, rows[sid], [calls[p] for p in pairwise(path)], True)
        rec.reason = "Resolved call path"
        rows[sid] = rec
    report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))


class Experiment:
    def __init__(self, metadata=None, *, slices="ab", version=(3, 10)):
        self.parent = retry_policy.Experiment(metadata, version=version)
        self.slices, self.version = slices, version
        self.proof, self.bypasses = {}, {}

    def analyze(self, request, **settings):
        self.request = request
        report = self.parent.analyze(request, **settings)
        self.proof, self.bypasses = (
            bilateral(request, report, self.slices, self.version, self.parent)
            if settings.get("reexports", True)
            else ({}, {})
        )
        if self.proof:
            upgrade(report, self.proof)
        return report

    def build_index(self, snapshot, **settings):
        index = self.parent.build_index(snapshot, **settings)
        records = self.proof | self.bypasses
        if records:
            side = "before" if snapshot is self.request.base else "after"
            root = next(iter(records.values()))[side]["path"][-1].removesuffix(TARGET)
            actual = paths(snapshot, root, records, self.slices, self.version)
            require(actual.keys() == records.keys())
            for sid, row in actual.items():
                require(row == records[sid][side])
                if sid in self.proof:
                    add(index, row)
        return index

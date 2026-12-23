"""Offline proof of an instance dispatch reaching a change to wait_for."""

from itertools import pairwise

from codeimpact import analyzer
from codeimpact.models import SourceLocation, SourceRange
from scripts import dispatch_calls, retry_cells
from scripts.dispatch_library import TARGET, VERSIONS, library
from scripts.guarded_typing import replacement
from scripts.initialization_impact import MODULE, hop
from scripts.postponed_imports import Unsupported, require

DECLINE = retry_cells.DECLINE + (AttributeError,)


def paths(snapshot, root, ids, version):
    try:
        lib = library(snapshot, root, version)
    except DECLINE:
        return {}
    result = {}
    scopes = {}
    for sid in sorted(ids):
        path, name = sid.split("::")
        if path not in scopes:
            try:
                scopes[path] = dispatch_calls.scope(snapshot, root, path)
            except DECLINE:
                scopes[path] = None
        if scopes[path]:
            try:
                result[sid] = dispatch_calls.trace(snapshot, root, scopes[path], name, lib)
            except DECLINE:
                continue
    return result


def verify(edges, root, sid, side, row):
    visited = []

    def binding(start, end, site, kind="import"):
        visited.append(hop(edges, start, end, kind, side, [site]).id)

    init = root + "/__init__.py" + MODULE
    provider = row["provider"] + MODULE
    binding(row["client"] + MODULE, init, row["package_import"])
    binding(init, provider, row["export"])
    if row["mode"] == "decorated":
        retry = root + "/retry.py" + MODULE
        binding(init, retry, row["retry_export"])
        binding(sid, retry, row["construction"], "call")
    if "helper" in row:
        helper, inner, _ = row["path"]
        binding(helper.split("::")[0] + MODULE, init, row["helper_import"])
        binding(sid, helper, row["delegate"], "call")
        binding(helper, inner, row["driver"], "call")
    if row["guard"]:
        # The import itself is new. Require it on the guarded side only.
        edge = edges.get((provider, root + "/constants.py" + MODULE, "import"))
        require(edge)
        (item,) = getattr(edge, side)
        require([item.location.line, item.location.end_line] == row["guard_import"])
        visited.append(edge.id)
    return sorted(visited)


def bilateral(request, report, version):
    if (
        version not in VERSIONS
        or report.removed
        or request.base.files.keys() != request.head.files.keys()
    ):
        return {}, {}
    roots = [sid.removesuffix(TARGET) for sid in report.changed if sid.endswith(TARGET)]
    if len(roots) != 1 or any(
        len(s.files) > 64 or sum(map(len, s.files.values())) > 200000
        for s in (request.base, request.head)
    ):
        return {}, {}
    root = roots[0]
    ids = [
        r.symbol
        for r in report.recommendations
        if r.reason == "Conservative module/import dependency"
        and r.path_revision == "both"
        and r.symbol not in report.changed
        and "." not in r.symbol.split("::")[1]
    ]
    if not 1 <= len(ids) <= 100:
        return {}, {}
    left = paths(request.base, root, ids, version)
    if not left:
        return {}, {}
    right = paths(request.head, root, left, version)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    proof, bypasses = {}, {}
    for sid, b in right.items():
        a = left[sid]
        try:
            require(
                a["path"] == b["path"]
                and a["mode"] == b["mode"]
                and bool(a["guard"]) != bool(b["guard"])
            )
            require(
                a["path"][-1] == root + TARGET
                and not set(a["path"][:-1]).intersection(report.changed)
            )
            start = ([sid] + a["path"])[-2]
            require((start, root + TARGET, "call") not in edges)
            before = verify(edges, root, sid, "before", a)
            after = verify(edges, root, sid, "after", b)
            destination = proof if a["loop_keyword"] != b["loop_keyword"] else bypasses
            destination[sid] = dict(
                before=a,
                after=b,
                binding_edges=dict(before=before, after=after),
                verified_edges=sorted(set(before + after)),
            )
        except (Unsupported, ValueError):
            continue
    return proof, bypasses


def add(index, sid, row):
    source, target = ([sid] + row["path"])[-2:]
    loc = SourceLocation(path=source.split("::")[0], line=row["call"][0], end_line=row["call"][1])
    lo, hi = row["operation"]
    version = ".".join(map(str, row["version"]))
    index.add_edge(
        source,
        target,
        "call",
        f"Python {version} driven {row['mode']} call at {loc.path}:{loc.line} "
        f"reaches wait_for at {row['provider']}:{lo}-{hi} "
        f"(timeout={row['timeout']}, loop keyword={row['loop_keyword']}, {row['binding']})",
        loc,
    )


def resolved_warning(sid, row):
    source = ([sid] + row["path"])[-2].split("::")[0]
    spelling = row["receiver"] + ("" if row["mode"] == "decorated" else ".run")
    return f"Unresolved call {spelling}: {source}:{row['call'][0]}"


def upgrade(report, proof):
    nodes = {n.id: n for n in report.nodes}
    indexes = []
    for side in ("before", "after"):
        index = analyzer.Index(nodes=nodes)
        for sid, record in proof.items():
            row = record[side]
            start, end = row["definition"]
            index.ranges[row["path"][-1]] = SourceRange(line=start, end_line=end)
            add(index, sid, row)
        indexes.append(index)
    extra = analyzer.merge_edges(*indexes)
    report.edges = sorted(
        [*report.edges, *extra.values()], key=lambda e: (e.source, e.target, e.kind)
    )
    report.stats["edges"] = len(report.edges)
    edges = {(e.source, e.target): e for e in report.edges if e.kind == "call"}
    cleared = {
        resolved_warning(sid, r[side]) for sid, r in proof.items() for side in ("before", "after")
    }
    report.warnings = [w for w in report.warnings if w not in cleared]
    rows = {r.symbol: r for r in report.recommendations}
    for sid, record in proof.items():
        path = [sid, *record["before"]["path"]]
        hops = [edges[link] for link in pairwise(path)]
        r = replacement(report, rows[sid], hops, True)
        r.reason = "Resolved call path"
        rows[sid] = r
    report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))


class Experiment:
    def __init__(self, metadata=None, *, version=None):
        self.version = version
        self.parent = retry_cells.Experiment(metadata)
        self.proof = {}
        self.bypasses = {}

    def analyze(self, request, **settings):
        self.request = request
        report = self.parent.analyze(request, **settings)
        self.proof, self.bypasses = (
            bilateral(request, report, self.version)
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
            root = next(iter(records.values()))[side]["provider"].split("/")[0]
            actual = paths(snapshot, root, records, self.version)
            require(actual.keys() == records.keys())
            for sid, row in actual.items():
                require(row == records[sid][side])
                if sid in self.proof:
                    add(index, sid, row)
        return index

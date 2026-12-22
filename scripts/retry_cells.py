"""Offline retry cell histories. Only proven changes of storage get new edges."""

from codeimpact import analyzer
from codeimpact.models import SourceLocation, SourceRange
from scripts import cell_calls, retry_wrappers
from scripts.cell_library import library
from scripts.guarded_typing import replacement
from scripts.initialization_impact import MODULE, hop
from scripts.postponed_imports import Unsupported, require

DECLINE = retry_wrappers.DECLINE


def paths(snapshot, root, ids):
    try:
        contracts = library(snapshot, root)
    except DECLINE:
        return {}
    result = {}
    scopes = {}
    for sid in sorted(ids):
        path, name = sid.split("::")
        if path not in scopes:
            try:
                scopes[path] = cell_calls.scope(snapshot, path, root)
            except DECLINE:
                scopes[path] = None
        if scopes[path]:
            try:
                result[sid] = cell_calls.trace(scopes[path], name, contracts)
            except DECLINE:
                continue
    return result


def verify(edges, sid, side, row):
    root = row["root"]
    init = root + "/__init__.py"
    dec = root + "/_decorator.py"
    used = []

    def binding(a, b, site):
        used.append(hop(edges, a + MODULE, b + MODULE, "import", side, [site]).id)

    binding(sid.split("::")[0], init, row["binding"])
    binding(init, dec, row["export"])
    binding(init, root + "/_wait_gen.py", row["generator_export"])
    if not row["awaited"]:
        binding(dec, row["provider"], row["builder_import"])
    for key, instance in row["instances"].items():
        sites = [c["call"] for c in row["calls"] if c["instance"] == key]
        local = hop(edges, sid, sid + "." + key, "call", side, sites)
        for item in getattr(local, side):
            target = item.target_location
            require(
                [target.line, target.end_line] == [instance["factory"][0], instance["target"][1]]
            )
        used.append(local.id)
    helper = hop(
        edges, row["path"][0], root + "/_common.py::_maybe_call", "call", side, row["assignments"]
    )
    for item in getattr(helper, side):
        target = item.target_location
        require([target.line, target.end_line] == row["maybe_call"])
    return sorted([*used, helper.id])


def bilateral(request, report):
    if (
        report.removed
        or request.base.files.keys() != request.head.files.keys()
        or any(
            len(s.files) > 20 or sum(map(len, s.files.values())) > 120_000
            for s in (request.base, request.head)
        )
    ):
        return {}, {}
    roots = [
        i.split("/")[0] for i in report.changed if i.endswith("/_sync.py::retry_exception.retry")
    ]
    if len(roots) != 1:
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
    if not ids or len(ids) > 80:
        return {}, {}
    left = paths(request.base, root, ids)
    if not left:
        return {}, {}
    right = paths(request.head, root, left)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    proof, bypasses = {}, {}
    for sid in sorted(right):
        a, b = left[sid], right[sid]
        try:
            require(
                a["path"] == b["path"]
                and a["awaited"] == b["awaited"]
                and [c["instance"] for c in a["calls"]] == [c["instance"] for c in b["calls"]]
            )
            target = a["path"][0]
            if a["awaited"]:
                require(target not in report.changed and a["storage"] == b["storage"] == "local")
                dest = bypasses
            else:
                require(
                    {a["storage"], b["storage"]} == {"cell", "local"}
                    and target in report.changed
                    and (sid, target, "call") not in edges
                )
                dest = proof
            checked = verify(edges, sid, "before", a)
            require(checked == verify(edges, sid, "after", b))
            dest[sid] = dict(before=a, after=b, verified_edges=checked)
        except Unsupported:
            continue
    return proof, bypasses


def sites(index, sid, row):
    path = sid.split("::")[0]
    for event in row["calls"]:
        line, end = event["call"]
        name = event["instance"]
        bound = row["instances"][name]["bound"]
        assignment = row["assignments"][int(bound == "max_time")][0]
        index.add_edge(
            sid,
            row["path"][0],
            "call",
            f"{path}:{line} calls {name}. {bound}={event['effective']} via {row['storage']} "
            f"at {row['provider']}:{assignment} before {event['attempts']} attempts",
            SourceLocation(path=path, line=line, end_line=end),
        )


def upgrade(report, proof):
    nodes = {n.id: n for n in report.nodes}
    indexes = []
    for side in ("before", "after"):
        index = analyzer.Index(nodes=nodes)
        for sid, item in proof.items():
            row = item[side]
            start, end = row["definition"]
            index.ranges[row["path"][0]] = SourceRange(line=start, end_line=end)
            sites(index, sid, row)
        indexes.append(index)
    extra = analyzer.merge_edges(*indexes)
    report.edges = sorted(
        [*report.edges, *extra.values()], key=lambda e: (e.source, e.target, e.kind)
    )
    report.stats["edges"] = len(report.edges)
    rows = {r.symbol: r for r in report.recommendations}
    for edge in extra.values():
        row = replacement(report, rows[edge.source], [edge], True)
        row.reason = "Resolved call path"
        rows[row.symbol] = row
    report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))


class Experiment:
    def __init__(self, metadata=None):
        self.parent = retry_wrappers.Experiment(metadata)
        self.proof = {}
        self.bypasses = {}

    def analyze(self, request, **settings):
        self.request = request
        report = self.parent.analyze(request, **settings)
        self.proof, self.bypasses = (
            bilateral(request, report) if settings.get("reexports", True) else ({}, {})
        )
        if self.proof:
            upgrade(report, self.proof)
        return report

    def build_index(self, snapshot, **settings):
        """Rebuild each event sequence independently during validation only."""
        index = self.parent.build_index(snapshot, **settings)
        records = self.proof | self.bypasses
        if records:
            side = "before" if snapshot is self.request.base else "after"
            root = next(iter(records.values()))[side]["root"]
            actual = paths(snapshot, root, records)
            require(actual.keys() == records.keys())
            for sid, row in actual.items():
                require(row == records[sid][side])
                if sid in self.proof:
                    sites(index, sid, row)
        return index

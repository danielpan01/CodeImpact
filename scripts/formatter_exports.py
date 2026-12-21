"""Offline augmentation of selected fallbacks with bilateral public call evidence."""

import ast
from collections import defaultdict

from codeimpact import analyzer
from codeimpact.models import SourceLocation, SourceRange
from scripts import formatter_bindings as bindings
from scripts import initialization_impact as previous
from scripts.formatter_operations import route
from scripts.guarded_typing import replacement
from scripts.initialization_impact import MODULE, hop
from scripts.postponed_imports import Unsupported, require

DECLINE = (Unsupported, SyntaxError, ValueError, RecursionError)


def paths(snapshot, metadata, ids):
    by_file = defaultdict(list)
    for sid in sorted(ids):
        p, name = sid.split("::")
        if "." not in name:
            by_file[p].append(name)
    try:
        context = bindings.package(snapshot, metadata)
    except DECLINE:
        return {}
    result = {}
    for p, group in by_file.items():
        try:
            tree = ast.parse(snapshot.files[p])
            if not any(
                isinstance(f, ast.FunctionDef)
                and f.name in group
                and not f.decorator_list
                and not f.args.args
                for f in tree.body
            ):
                continue
            aliases, tests = bindings.client(tree, context["root"])
        except DECLINE:
            continue
        for name in group:
            if name not in tests:
                continue
            try:
                path, fn, proof = bindings.entry(tests[name], aliases, context)
                proof["operation"] = route(context, path, fn, proof)
                result[p + "::" + name] = proof
            except DECLINE:
                continue
    return result


def verify(edges, sid, side, proof):
    """Require existing import evidence and any forwarded call in *this* revision."""
    src = sid.split("::")[0]
    package = proof["initializer"]
    first, *tail = proof["path"]
    module = first.split("::")[0]
    used = []

    def binding(a, b, key):
        used.append(hop(edges, a + MODULE, b + MODULE, "import", side, [proof[key]]).id)

    binding(src, package, "binding")
    binding(package, module, "export")
    if tail:
        binding(module, tail[0].split("::")[0], "sibling")
        edge = hop(edges, first, tail[0], "call", side, [proof["forward"]])
        target = getattr(edge, side)[0].target_location
        require([target.line, target.end_line] == proof["helper"])
        used.append(edge.id)
    return used


def bilateral(request, report, metadata):
    if (
        report.removed
        or request.base.files.keys() != request.head.files.keys()
        or any(
            len(v.files) > 16 or sum(map(len, v.files.values())) > 110_000
            for v in (request.base, request.head)
        )
        or not any(p.endswith("/__init__.py") for p in request.base.files)
    ):
        return {}
    ids = [
        r.symbol
        for r in report.recommendations
        if r.path_revision == "both"
        and r.reason == "Conservative module/import dependency"
        and request.base.files[r.symbol.split("::")[0]]
        == request.head.files[r.symbol.split("::")[0]]
    ]
    if not ids or len(ids) > 80 or not any(not sid.endswith(MODULE) for sid in report.changed):
        return {}
    left = paths(request.base, metadata.get("base", {}), ids)
    if not left:
        return {}
    right = paths(request.head, metadata.get("head", {}), left)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    result = {}
    for sid in sorted(left.keys() & right.keys()):
        a, b = left[sid], right[sid]
        try:
            require(a["path"] == b["path"] and a["path"][-1] in report.changed)
            require((sid, a["path"][0], "call") not in edges)
            x, y = a["operation"], b["operation"]
            require(
                x["kind"] == y["kind"]
                and (x["scope"], x["expression"]) != (y["scope"], y["expression"])
            )
            before = verify(edges, sid, "before", a)
            after = verify(edges, sid, "after", b)
            require(before == after)
            result[sid] = dict(before=a, after=b, verified_edges=before)
        except Unsupported:
            continue
    return result


def add(index, sid, site):
    path = sid.split("::")[0]
    start, end = site["call"]
    target = site["path"][0]
    index.add_edge(
        sid,
        target,
        "call",
        f"{path}:{start} calls {site['spelling']} via explicit re-export in {site['initializer']}",
        SourceLocation(path=path, line=start, end_line=end),
    )


def upgrade(report, proof):
    nodes = {n.id: n for n in report.nodes}
    overlays = []
    resolved = set()
    for side in ("before", "after"):
        index = analyzer.Index(nodes=nodes)
        for sid, record in proof.items():
            site = record[side]
            start, end = site["definition"]
            index.ranges[site["path"][0]] = SourceRange(line=start, end_line=end)
            add(index, sid, site)
            path = sid.split("::")[0]
            resolved.add(f"Unresolved call {site['spelling']}: {path}:{site['call'][0]}")
        overlays.append(index)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    edges.update(analyzer.merge_edges(*overlays))
    report.edges = [edges[k] for k in sorted(edges)]
    report.stats["edges"] = len(edges)
    report.warnings = [w for w in report.warnings if w not in resolved]
    rows = {r.symbol: r for r in report.recommendations}
    for sid, record in proof.items():
        path = [sid, *record["after"]["path"]]
        route_edges = [edges[a, b, "call"] for a, b in zip(path, path[1:], strict=False)]
        rec = replacement(report, rows[sid], route_edges, True)
        rec.reason = "Resolved call path"
        rows[sid] = rec
    report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))


class Experiment:
    """One report and its validation indexer. No shared or cross-request state."""

    def __init__(self, metadata=None):
        self.metadata = metadata or {}
        self.proof = {}

    def analyze(self, request, **settings):
        report = previous.analyze(request, **settings)
        self.request = request
        self.proof = (
            bilateral(request, report, self.metadata) if settings.get("reexports", True) else {}
        )
        if self.proof:
            upgrade(report, self.proof)
        return report

    def build_index(self, snapshot, **settings):
        """Validation only. Rebuild the sites and target ranges from the individual source."""
        index = analyzer.build_index(snapshot, **settings)
        if self.proof:
            side = "base" if snapshot is self.request.base else "head"
            records = paths(snapshot, self.metadata.get(side, {}), self.proof)
            require(records.keys() == self.proof.keys())
            for sid, site in records.items():
                require(site == self.proof[sid]["before" if side == "base" else "after"])
                add(index, sid, site)
        return index


def analyze(request, **settings):
    return Experiment().analyze(request, **settings)

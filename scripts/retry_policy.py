"""Offline policy evidence at the first failed async attempt."""

from codeimpact import analyzer
from codeimpact.models import SourceLocation, SourceRange
from scripts import async_dispatch, policy_calls
from scripts.guarded_typing import replacement
from scripts.initialization_impact import MODULE, hop
from scripts.policy_library import TARGET, provider
from scripts.postponed_imports import require

DECLINE = async_dispatch.DECLINE


def paths(snapshot, root, ids):
    try:
        lib = provider(snapshot, root)
    except DECLINE:
        return {}
    found = {}
    scopes = {}
    for sid in sorted(ids):
        path, name = sid.split("::")
        if path not in scopes:
            try:
                scopes[path] = policy_calls.scope(snapshot, path, root)
            except DECLINE:
                scopes[path] = None
        if scopes[path]:
            try:
                found[sid] = policy_calls.trace(scopes[path], name, lib)
            except DECLINE:
                continue
    return found


def verify(edges, root, sid, side, row):
    client = sid.split("::")[0]
    wrapped, perform = row["path"]
    target = sid + "." + row["name"]
    init = root + "/__init__.py" + MODULE
    provider = root + "/retry.py" + MODULE
    checked = []

    def use(a, b, site, kind="call"):
        edge = hop(edges, a, b, kind, side, [site])
        checked.append(edge.id)
        return getattr(edge, side)[0].target_location

    use(client + MODULE, init, row["package_import"], "import")
    use(init, provider, row["export"], "import")
    use(target, provider, row["decorator"])
    use(sid, target, row["call"])
    lookup = hop(edges, wrapped, root + "/retry.py::get_method", "call", side, row["lookups"])
    checked.append(lookup.id)
    for item in getattr(lookup, side):
        loc = item.target_location
        require([loc.line, loc.end_line] == row["lookup_definition"])
    if "dispatch" in row:
        loc = use(wrapped, perform, row["dispatch"])
        require([loc.line, loc.end_line] == row["target"])
    return sorted(checked)


def bilateral(request, report):
    roots = [s.removesuffix(TARGET) for s in report.changed if s.endswith(TARGET)]
    if (
        len(roots) != 1
        or report.removed
        or request.base.files.keys() != request.head.files.keys()
        or any(
            len(s.files) > 32 or sum(map(len, s.files.values())) > 150000
            for s in (request.base, request.head)
        )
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
    if not 1 <= len(ids) <= 64:
        return {}, {}
    left = paths(request.base, root, ids)
    if not left:
        return {}, {}
    right = paths(request.head, root, left)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    proof, bypasses = {}, {}
    for sid, b in right.items():
        a = left[sid]
        try:
            require(
                a["modern"] != b["modern"]
                and a["path"] == b["path"]
                and a["outcome"] == b["outcome"]
                and a.get("binding") == b.get("binding")
                and (sid, a["path"][0], "call") not in edges
            )
            used = verify(edges, root, sid, "before", a)
            require(used == verify(edges, root, sid, "after", b))
            dest = proof if a["operations"] and b["operations"] else bypasses
            dest[sid] = dict(before=a, after=b, verified_edges=used)
        except DECLINE:
            continue
    return proof, bypasses


def add(index, sid, row):
    path = sid.split("::")[0]
    line, end = row["call"]
    source = row["path"][-1].split("::")[0]
    steps = ", ".join(f"{op} at {source}:{lo}-{hi}" for op, (lo, hi) in row["operations"].items())
    outcome = {
        "arity": "Policy argument binding failed",
        "raises": "Policy raised",
        "tuple": "Policy returned a tuple",
        "custom": "Policy returned a custom awaitable",
        "coroutine": "Policy returned a coroutine",
    }[row["outcome"]]
    if "unpack" in row["operations"] and not row["unpacked"]:
        outcome += " and unpacking failed"
    index.add_edge(
        sid,
        row["path"][0],
        "call",
        f"{path}:{line} awaits {row['name']}. {outcome} after the first failure. {steps}",
        SourceLocation(path=path, line=line, end_line=end),
    )


def upgrade(report, proof):
    nodes = {n.id: n for n in report.nodes}
    indexes = []
    for side in ("before", "after"):
        index = analyzer.Index(nodes=nodes)
        for sid, record in proof.items():
            row = record[side]
            start, end = row["definition"]
            index.ranges[row["path"][0]] = SourceRange(line=start, end_line=end)
            add(index, sid, row)
        indexes.append(index)
    extra = analyzer.merge_edges(*indexes)
    report.edges = sorted(
        [*report.edges, *extra.values()], key=lambda e: (e.source, e.target, e.kind)
    )
    report.stats["edges"] = len(report.edges)
    rows = {r.symbol: r for r in report.recommendations}
    calls = {(e.source, e.target): e for e in report.edges if e.kind == "call"}
    for edge in extra.values():
        path = proof[edge.source]["before"]["path"]
        rec = replacement(report, rows[edge.source], [edge, calls[tuple(path)]], True)
        rec.reason = "Resolved call path"
        rows[rec.symbol] = rec
    report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))


class Experiment:
    def __init__(self, metadata=None, *, version=(3, 10)):
        self.version = version
        self.parent = async_dispatch.Experiment(metadata, version=version)
        self.proof = {}
        self.bypasses = {}

    def analyze(self, request, **settings):
        self.request = request
        report = self.parent.analyze(request, **settings)
        self.proof, self.bypasses = (
            bilateral(request, report)
            if self.version == (3, 10) and settings.get("reexports", True)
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
            actual = paths(snapshot, root, records)
            require(actual.keys() == records.keys())
            for sid, row in actual.items():
                require(row == records[sid][side])
                if sid in self.proof:
                    add(index, sid, row)
        return index

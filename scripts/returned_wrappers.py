"""Offline evidence for an edited operation inside a returned memoizing wrapper."""

from collections import defaultdict

from codeimpact import analyzer
from codeimpact.models import SourceLocation, SourceRange
from scripts import formatter_exports as previous
from scripts import wrapper_calls as calls
from scripts.guarded_typing import replacement
from scripts.initialization_impact import MODULE, hop
from scripts.postponed_imports import Unsupported, require, span
from scripts.wrapper_bindings import package


def paths(snapshot, source, ids):
    try:
        root, init, exports, modules = package(snapshot, source)
    except previous.DECLINE:
        return {}
    by_file = defaultdict(list)
    for sid in sorted(ids):
        path, name = sid.split("::")
        by_file[path].append(name)
    traces = {}
    for public, (path, fn, stmt) in sorted(exports.items()):
        if path != source or public.startswith("_"):
            continue
        try:
            info = calls.factory(modules, path, fn)
        except previous.DECLINE:
            continue
        for client, tests in by_file.items():
            try:
                scope = calls.client(snapshot, client, root, public, modules)
            except previous.DECLINE:
                continue
            for test in tests:
                try:
                    proof = calls.trace(scope, test, exports, modules)
                except previous.DECLINE:
                    continue
                traces[client + "::" + test] = dict(
                    **proof,
                    **info,
                    initializer=init,
                    export=span(stmt),
                    path=[path + "::" + fn.name],
                )
    return traces


def verify(edges, sid, side, record):
    ids = previous.verify(edges, sid, side, record)
    lock = hop(edges, sid, sid + "." + record["lock_name"], "call", side, [record["lock_call"]])
    loc = getattr(lock, side)[0].target_location
    require(record["lock"] == [loc.line, loc.end_line])
    ids.append(lock.id)

    def binding(a, b, site):
        ids.append(hop(edges, a + MODULE, b + MODULE, "import", side, [site]).id)

    source = record["path"][0].split("::")[0]
    if record["key_module"] != source:
        binding(source, record["key_module"], record["key_binding"])
    for receiver in record["receivers"]:
        if "cache_module" in receiver:
            binding(record["initializer"], receiver["cache_module"], receiver["cache_export"])
    return sorted(set(ids))


def bilateral(request, report):
    if (
        report.removed
        or request.base.files.keys() != request.head.files.keys()
        or any(
            len(s.files) > 28 or sum(map(len, s.files.values())) > 150_000
            for s in (request.base, request.head)
        )
    ):
        return {}
    files = {s.split("::")[0] for s in report.changed if "." in s.split("::")[1]}
    exported = {
        e.target
        for e in report.edges
        if e.kind == "import"
        and e.revision == "both"
        and e.source.endswith("/__init__.py" + MODULE)
    }
    sources = [
        p
        for p in files
        if "/" in p
        and p + MODULE in exported
        and any(".setdefault(" in snap.files[p] for snap in (request.base, request.head))
    ]
    if len(sources) != 1:
        return {}
    source = sources[0]
    init = source.rsplit("/", 1)[0] + "/__init__.py"
    ids = [
        r.symbol
        for r in report.recommendations
        if r.reason == "Conservative module/import dependency"
        and r.path_revision == "both"
        and init + MODULE in r.evidence_path
        and r.symbol not in report.changed
    ]
    if not ids or len(ids) > 80:
        return {}
    left = paths(request.base, source, ids)
    if not left:
        return {}
    right = paths(request.head, source, left)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    result = {}
    for sid in sorted(left.keys() & right.keys()):
        a, b = left[sid], right[sid]
        try:
            target = a["path"][0]
            require(
                a["path"] == b["path"]
                and target in report.changed
                and (sid, target, "call") not in edges
            )
            require(
                {a["operation"]["kind"], b["operation"]["kind"]} == {"assignment", "setdefault"}
            )
            require(a["spelling"] == b["spelling"] and a["bound"] == b["bound"])
            require(
                [(v["class"], v["capacity"]) for v in a["receivers"]]
                == [(v["class"], v["capacity"]) for v in b["receivers"]]
            )
            before = verify(edges, sid, "before", a)
            require(before == verify(edges, sid, "after", b))
            result[sid] = dict(before=a, after=b, verified_edges=before)
        except Unsupported:
            continue
    return result


def sites(index, sid, record):
    # The nested branches share a lexical name and have no independent symbol.
    # Attach continuation evidence to the real factory call. A hit skips the edit.
    previous.add(index, sid, record)
    src = sid.split("::")[0]
    target = record["path"][0]
    for event in record["receivers"][0]["events"]:
        if event["outcome"] == "miss":
            start, end = event["call"]
            index.add_edge(
                sid,
                target,
                "call",
                f"{src}:{start} invokes {record['bound']} returned via {record['spelling']} "
                f"at line {record['application'][0]}. Locked miss for key {event['key']} "
                f"reaches {record['operation']['kind']} at {target.split('::')[0]}:"
                f"{record['operation']['site'][0]}",
                SourceLocation(path=src, line=start, end_line=end),
            )


def upgrade(report, proof):
    nodes = {n.id: n for n in report.nodes}
    indexes = []
    resolved = set()
    for side in ("before", "after"):
        index = analyzer.Index(nodes=nodes)
        for sid, item in proof.items():
            record = item[side]
            start, end = record["definition"]
            index.ranges[record["path"][0]] = SourceRange(line=start, end_line=end)
            sites(index, sid, record)
            path = sid.split("::")[0]
            resolved.add(f"Dynamic call: {path}:{record['application'][0]}")
            resolved.add(f"Unresolved call {record['spelling']}: {path}:{record['call'][0]}")
            for event in record["receivers"][0]["events"]:
                resolved.add(f"Unresolved call {record['bound']}: {path}:{event['call'][0]}")
        indexes.append(index)
    extra = analyzer.merge_edges(*indexes)
    report.edges = sorted(
        [*report.edges, *extra.values()], key=lambda e: (e.source, e.target, e.kind)
    )
    report.stats["edges"] = len(report.edges)
    report.warnings = [w for w in report.warnings if w not in resolved]
    rows = {r.symbol: r for r in report.recommendations}
    for edge in extra.values():
        row = replacement(report, rows[edge.source], [edge], True)
        row.reason = "Resolved call path"
        rows[row.symbol] = row
    report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))


class Experiment:
    def __init__(self, metadata=None):
        self.parent = previous.Experiment(metadata)
        self.proof = {}

    def analyze(self, request, **settings):
        report = self.parent.analyze(request, **settings)
        self.proof = bilateral(request, report) if settings.get("reexports", True) else {}
        if self.proof:
            upgrade(report, self.proof)
        return report

    def build_index(self, snapshot, **settings):
        """Validation only. Reconstruct the closure, receiver states and evidence per side."""
        index = self.parent.build_index(snapshot, **settings)
        if self.proof:
            side = "before" if snapshot is self.parent.request.base else "after"
            source = next(iter(self.proof.values()))[side]["path"][0].split("::")[0]
            rows = paths(snapshot, source, self.proof)
            require(rows.keys() == self.proof.keys())
            for sid, record in rows.items():
                require(record == self.proof[sid][side])
                sites(index, sid, record)
        return index


def analyze(request, **settings):
    return Experiment().analyze(request, **settings)

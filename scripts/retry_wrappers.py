"""Offline distinction between changed decorator setup and later retry decisions."""

from codeimpact import analyzer
from codeimpact.models import Recommendation, SourceLocation, SourceRange
from scripts import returned_wrappers as previous
from scripts.initialization_impact import MODULE, hop
from scripts.postponed_imports import Unsupported, require
from scripts.retry_bindings import client, provider
from scripts.retry_steps import trace

# Missing bindings or truncated statement sequences cannot complete a contract.
DECLINE = (Unsupported, SyntaxError, ValueError, RecursionError, KeyError, IndexError)


def paths(snapshot, root, ids):
    try:
        contracts = provider(snapshot, root)
    except DECLINE:
        return {}
    scopes = {}
    traces = {}
    for sid in sorted(ids):
        path, name = sid.split("::")
        if path not in scopes:
            try:
                scopes[path] = client(snapshot, path, root)
            except DECLINE:
                scopes[path] = None
        if scopes[path]:
            try:
                traces[sid] = trace(scopes[path], name, contracts)
            except DECLINE:
                continue
    return traces


def verify(edges, sid, side, row):
    used = []

    def binding(src, dst, site):
        used.append(hop(edges, src + MODULE, dst + MODULE, "import", side, [site]).id)

    binding(sid.split("::")[0], row["initializer"], row["binding"])
    binding(row["initializer"], row["library"], row["export"])
    binding(row["initializer"], row["root"] + "/_wait_gen.py", row["wait_binding"])
    binding(row["library"], row["provider"], row["builder_binding"])
    if row["invocation"]:
        local = hop(edges, sid, sid + "." + row["bound"], "call", side, [row["invocation"]])
        loc = getattr(local, side)[0].target_location
        require([loc.line, loc.end_line] == [row["factory"][0], row["target"][1]])
        used.append(local.id)
        wrapper = row["provider"] + "::retry_exception.retry"
        for helper in ("_maybe_call", "_init_wait_gen", "_next_wait"):
            dependency = row["root"] + "/_common.py::" + helper
            edge = hop(edges, wrapper, dependency, "call", side, row["helper_sites"][helper])
            require(
                all(
                    [e.target_location.line, e.target_location.end_line] == row["common"][helper]
                    for e in getattr(edge, side)
                )
            )
            used.append(edge.id)
    return sorted(used)


def witness(row, stage):
    if stage == "decision":
        return dict(
            **row,
            stage=stage,
            path=[row["provider"] + "::retry_exception.retry"],
            call=row["invocation"],
            operation=row["decision"],
            executed=([row["predicate"]] if row["conditional"] else [])
            + [row["reraised"] if row["result"] == "raise" else row["suppressed"]],
            definition=row["wrapper"],
        )
    return dict(
        **row,
        stage=stage,
        path=[row["library"] + "::on_exception"],
        call=row["factory"],
        operation=row["setup"],
        executed=[row["setup"]],
        definition=row["factory_definition"],
    )


def bilateral(request, report):
    if (
        report.removed
        or request.base.files.keys() != request.head.files.keys()
        or any(
            len(s.files) > 20 or sum(map(len, s.files.values())) > 120_000
            for s in (request.base, request.head)
        )
    ):
        return {}
    roots = {
        sid.split("/")[0]
        for sid in report.changed
        if sid.endswith(
            (
                "/_decorator.py::on_exception",
                "/_async.py::retry_exception.retry",
                "/_sync.py::retry_exception.retry",
            )
        )
    }
    if len(roots) != 1:
        return {}
    root = roots.pop()
    protected = {
        r.symbol
        for r in report.recommendations
        if r.reason != "Conservative module/import dependency" or r.path_revision != "both"
    }
    ids = [
        n.id
        for n in report.nodes
        if n.kind == "test"
        and n.id not in protected
        and n.id not in report.changed
        and "." not in n.name
        and ".on_exception" in request.head.files[n.path]
    ]
    if not ids or len(ids) > 80:
        return {}
    left = paths(request.base, root, ids)
    if not left:
        return {}
    right = paths(request.head, root, left)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    result = {}
    for sid in sorted(right):
        a, b = left[sid], right[sid]
        try:
            require(
                all(
                    a[k] == b[k]
                    for k in (
                        "provider",
                        "bound",
                        "spelling",
                        "steps",
                        "awaited",
                        "threshold",
                        "wait",
                        "max_tries",
                        "intervals",
                        "jitter",
                    )
                )
            )
            reached = a["steps"] and a["steps"][-1]["action"] == "giveup"
            if reached and a["conditional"] != b["conditional"]:
                stage = "decision"
            else:
                require(a["option"] != b["option"])
                stage = "setup"
            before, after = witness(a, stage), witness(b, stage)
            target = before["path"][0]
            require(target in report.changed and (sid, target, "call") not in edges)
            checked = verify(edges, sid, "before", before)
            require(checked == verify(edges, sid, "after", after))
            result[sid] = dict(before=before, after=after, verified_edges=checked)
        except Unsupported:
            continue
    return result


def add(index, sid, row):
    path = sid.split("::")[0]
    start, end = row["call"]
    target = row["path"][0]
    lo, hi = row["operation"]
    if row["stage"] == "decision":
        verb = "awaits" if row["awaited"] else "calls"
        detail = f"{verb} {row['bound']} via {len(row['steps'])} attempts, {row['result']}"
    else:
        detail = f"applies {row['spelling']} to {row['bound']}"
    index.add_edge(
        sid,
        target,
        "call",
        f"{path}:{start} {detail}. Retry {row['stage']} at {target.split('::')[0]}:{lo}-{hi}",
        SourceLocation(path=path, line=start, end_line=end),
    )


def upgrade(report, proof):
    nodes = {n.id: n for n in report.nodes}
    indexes = []
    resolved = set()
    for side in ("before", "after"):
        index = analyzer.Index(nodes=nodes)
        for sid, item in proof.items():
            row = item[side]
            start, end = row["definition"]
            index.ranges[row["path"][0]] = SourceRange(line=start, end_line=end)
            add(index, sid, row)
            resolved.add(
                f"Unresolved call {row['spelling']}: {nodes[sid].path}:{row['factory'][0]}"
            )
        indexes.append(index)
    extra = analyzer.merge_edges(*indexes)
    report.edges = sorted(
        [*report.edges, *extra.values()], key=lambda e: (e.source, e.target, e.kind)
    )
    report.warnings = [w for w in report.warnings if w not in resolved]
    rows = {r.symbol: r for r in report.recommendations}
    for edge in extra.values():
        incoming = {e.source for e in report.edges if e.target == edge.target}
        rows[edge.source] = Recommendation(
            symbol=edge.source,
            score=80 + min(10, len(incoming)),
            distance=1,
            reason="Resolved call path",
            evidence_path=[edge.source, edge.target],
            evidence_edges=[edge.id],
            path_revision="both",
        )
    report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))
    report.impacted = sorted(set(report.impacted) | proof.keys())
    report.stats.update(
        edges=len(report.edges), impacted=len(report.impacted), recommended_tests=len(rows)
    )


class Experiment:
    def __init__(self, metadata=None):
        self.parent = previous.Experiment(metadata)
        self.proof = {}

    def analyze(self, request, **settings):
        self.request = request
        report = self.parent.analyze(request, **settings)
        self.proof = bilateral(request, report) if settings.get("reexports", True) else {}
        if self.proof:
            upgrade(report, self.proof)
        return report

    def build_index(self, snapshot, **settings):
        """Recheck source and graph evidence independently in validation only."""
        index = self.parent.build_index(snapshot, **settings)
        if self.proof:
            side = "before" if snapshot is self.request.base else "after"
            root = next(iter(self.proof.values()))[side]["root"]
            traces = paths(snapshot, root, self.proof)
            require(traces.keys() == self.proof.keys())
            for sid, trace in traces.items():
                expected = self.proof[sid][side]
                row = witness(trace, expected["stage"])
                require(row == expected)
                add(index, sid, row)
        return index

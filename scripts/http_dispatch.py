"""Offline successor. Produce a normal report and a separate experimental order."""

import ast
from itertools import pairwise

from codeimpact import analyzer
from codeimpact.models import Recommendation, SourceLocation, SourceRange
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts import http_exits, http_response, http_setup, impact_metrics, policy_transfer
from scripts.postponed_imports import span
from scripts.transfer_validation import definition


def validate_setup(pair, report, metadata, proof):
    require(proof == http_setup.prove(pair, report, metadata), "Constructor evidence drift")
    if not proof:
        return
    nodes = {n.id for n in report.nodes}
    for key, snapshot in (("before", pair.base), ("after", pair.head)):
        trees = {p: ast.parse(src) for p, src in snapshot.files.items()}
        for sid, item in proof.items():
            row = item[key]
            path = row["path"]
            require(
                path[0] == sid
                and path[-1] in report.changed
                and set(path) <= nodes
                and len(path) == len(set(path)),
                "Invalid constructor path",
            )
            for (src, dst), hop in zip(pairwise(path), row["hops"], strict=True):
                caller = src.split("::")[0]
                provider = dst.split("::")[0]
                source = definition(trees[caller], src)
                target = definition(trees[provider], dst)
                require(
                    hop["target"] == [provider, *span(target)]
                    and any(
                        isinstance(n, ast.Call) and hop["call"] == [caller, *span(n)]
                        for n in ast.walk(source)
                    ),
                    "Unverified constructor call",
                )
            if row["syntax"] is not None:
                (stmt,) = target.body
                field = stmt.targets[0] if isinstance(stmt, ast.Assign) else stmt.target
                require(
                    field.attr == row["field"]
                    and row["operations"]["assign"] == [provider, *span(stmt)]
                    and ast.dump(stmt.value) == row["syntax"],
                    "Invalid attribute assignment",
                )
                continue
            op = "normalize" if key == "after" else "assign"
            require(
                any(
                    isinstance(n, ast.AnnAssign)
                    and n.target.attr == row["field"]
                    and row["operations"][op] == [provider, *span(n)]
                    and isinstance(n.value, ast.SetComp if key == "after" else ast.Name)
                    for n in target.body
                    if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Attribute)
                ),
                "Invalid normalization",
            )


def extend(index, proof, side):
    """Only the exact call sites. A shared helper alone cannot promote another test."""
    for _, rec in sorted(proof.items()):
        row = rec[side]
        for (src, dst), hop in zip(pairwise(row["path"]), row["hops"], strict=True):
            path, lo, hi = hop["call"]
            _, start, end = hop["target"]
            index.ranges[dst] = SourceRange(line=start, end_line=end)
            action = "calls"
            if row.get("operations", {}).get("request") == hop["call"]:
                action = "dispatches through HTTPX 0.28.1 to"
            index.add_edge(
                src,
                dst,
                "call",
                f"{path}:{lo} {action} {dst} during {row['outcome']}",
                SourceLocation(path=path, line=lo, end_line=hi),
            )


def overlays(prior, proof):
    indexes = []
    for key in ("before", "after"):
        index = analyzer.Index(nodes={n.id: n for n in prior.nodes})
        extend(index, proof, key)
        indexes.append(index)
    extra = analyzer.merge_edges(*indexes)
    for edge in prior.edges:
        key = edge.source, edge.target, edge.kind
        if key not in extra:
            extra[key] = edge
            continue
        for side in ("before", "after"):
            items = getattr(extra[key], side)
            items.extend(getattr(edge, side))
            items.sort(key=lambda e: (e.location.line, e.location.end_line, e.text))
    return extra


def changes(prior, setup, response, ledger):
    recs = {r.symbol: r for r in prior.recommendations}
    withheld = {s for s, v in ledger.items() if v["withheld"]}
    require(not withheld & (setup.keys() | response.keys()), "Contradictory exit and operation")
    proof = {
        s: r
        for s, r in (setup | response).items()
        if s not in recs or recs[s].reason == "Conservative module/import dependency"
    }
    if not proof and not withheld:
        return prior, {}
    edges = overlays(prior, proof)
    impacted = set(prior.impacted) - withheld
    for sid in withheld:
        del recs[sid]
    for sid, item in proof.items():
        path = item["after"]["path"]
        require(
            path == item["before"]["path"]
            and path[-1] in prior.changed
            and sid not in prior.changed,
            "Revision mismatch or direct test replacement",
        )
        ids = [edges[a, b, "call"].id for a, b in pairwise(path)]
        fan = {e.source for e in edges.values() if e.target == path[-1]}
        recs[sid] = Recommendation(
            symbol=sid,
            reason="Resolved call path",
            path_revision="both",
            score=max(1, 90 - 10 * len(ids) + min(10, len(fan))),
            distance=len(ids),
            evidence_path=path,
            evidence_edges=ids,
        )
        impacted.update(path[:-1])
    # A new incoming edge changes the fan-in for inherited call witnesses too.
    previous = {(e.source, e.target) for e in prior.edges}
    extended = {b for a, b, _ in edges if (a, b) not in previous}
    for sid, r in recs.items():
        dest = r.evidence_path[-1]
        if dest in extended and r.reason == "Resolved call path":
            fan = {e.source for e in edges.values() if e.target == dest}
            recs[sid] = r.model_copy(
                update={"score": max(1, 90 - 10 * r.distance + min(10, len(fan)))}
            )
    impacted -= set(prior.changed)
    updates = dict(
        impacted=sorted(impacted),
        edges=[edges[k] for k in sorted(edges)],
        recommendations=sorted(recs.values(), key=lambda r: (-r.score, r.symbol)),
        stats=prior.stats
        | dict(impacted=len(impacted), recommended_tests=len(recs), edges=len(edges)),
    )
    return prior.model_copy(update=updates), proof


def witnesses(report):
    edges = {e.id: e for e in report.edges}
    return {
        r.symbol: dict(kind=budget.witness_kind(r, edges), **r.model_dump(mode="json"))
        for r in report.recommendations
    }


class Experiment:
    def __init__(self, metadata):
        self.metadata = metadata or {}

    def analyze(self, request, **settings):
        self.pair = request
        self.parent = policy_transfer.Experiment(self.metadata)
        old = self.previous = self.parent.analyze(request, **settings)
        self.unsupported = {}
        self.enabled = all(
            settings.get(k, True)
            for k in (
                "reexports",
                "fixtures",
                "variadic",
                "parameter_rows",
                "runtime_imports",
                "pytest_registration",
            )
        )
        if not self.enabled:
            self.setup, self.response, self.ledger, self.added = {}, {}, {}, {}
            self.report = old
            self.order = [r.symbol for r in old.recommendations]
            return old
        self.setup = http_setup.prove(request, old, self.metadata, self.unsupported)
        self.response = http_response.prove(request, old, self.metadata)
        notes = http_exits.diagnose(request, old)
        self.ledger = http_exits.decide(request, old, notes, self.metadata)
        self.report, self.added = changes(old, self.setup, self.response, self.ledger)
        self.order = impact_metrics.order(
            witnesses(self.report), self.parent.proof | self.setup, self.response
        )
        return self.report

    def build_index(self, snapshot, **settings):
        index = self.parent.build_index(snapshot, **settings)
        extend(index, self.added, "before" if snapshot is self.pair.base else "after")
        return index

    def validate(self):
        if not self.enabled:
            require(self.report == self.previous, "Disabled inference changed report")
            budget.validate_report(self.pair, self.report, indexer=self.build_index)
            return
        validate_setup(self.pair, self.previous, self.metadata, self.setup)
        http_response.validate(self.pair, self.previous, self.metadata, self.response)
        http_exits.validate(self.pair, self.previous, self.ledger, self.metadata)
        budget.validate_report(self.pair, self.report, indexer=self.build_index)
        expected, _ = changes(self.previous, self.setup, self.response, self.ledger)
        require(expected == self.report, "Unexpected graph or recommendation change")

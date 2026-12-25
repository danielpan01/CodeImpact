"""Source-verified comparison. Keep the fresh result separate from development."""

import hashlib
import json

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    benchmark_scope,
    compare_impact,
    http_dispatch,
    impact_metrics,
    impact_protocol,
    impact_replay,
    scope_engine,
    scope_metrics,
)
from scripts import (
    evaluate_http_dispatch as predecessor,
)
from scripts.impact_audit import ROOT, budget, transfer, transfer_corpus
from scripts.transfer_reference import checked, serialize
from scripts.transfer_replay import run_case
from scripts.transfer_scores import LIMITS, POOLS

DATA = ROOT / "datasets/module-scope-v1"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest():
    impact_protocol.frozen(predecessor.FREEZE)
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    sources = [
        ROOT / "scripts" / f
        for f in (
            "scope_body.py",
            "scope_closure.py",
            "scope_companion.py",
            "scope_engine.py",
            "scope_metrics.py",
            "scope_study.py",
            "benchmark_scope.py",
            "evaluate_http_dispatch.py",
            "compare_impact.py",
            "transfer_replay.py",
            "transfer_reference.py",
            "transfer_scores.py",
        )
    ]
    return dict(
        version=1,
        revision="349c2e7e1c8756c44fe0d5026544d511b19c37f3",
        files={str(p.relative_to(ROOT)): digest(p) for p in [*sources, DATA / "RELEASE.md"]},
        parent_freeze=predecessor.FREEZE,
        parent_first=predecessor.FIRST,
        settings=opts,
        identity=identity,
        arms=list(scope_metrics.ARMS),
        limits=benchmark_scope.LIMITS,
        pools=list(POOLS),
        budgets=list(LIMITS),
    )


def check_freeze(pin):
    require(checked(DATA, "freeze.json", pin) == serialize(manifest()), "Candidate freeze drift")


def source_pin():
    # Keep this separate from the candidate manifest. Do not open the
    # reserved source for analysis until BOTH seals have been checked.
    paths = sorted(p for p in (DATA / "screen").rglob("*") if p.is_file())
    require(paths and not any(p.is_symlink() for p in paths), "Bad screen inventory")
    return {str(p.relative_to(ROOT)): digest(p) for p in [*paths, ROOT / "scripts/scope_screen.py"]}


def reference(item, opts, identity, repo, cold, previous):
    cid = item[0]
    if previous is None or cold:
        baseline = run_case(item, opts, identity, repo, arms=("successor",))
        if previous:
            for name in impact_metrics.REFERENCES:
                require(
                    impact_replay.arm(baseline, name)
                    == impact_replay.arm(previous["baseline"], name),
                    "Cold baseline drift " + cid,
                )
        return baseline
    return previous["baseline"]


def ranges(edges):
    def sites(edge, side):
        return [
            [
                r.location.line,
                r.location.end_line,
                r.target_location.line,
                r.target_location.end_line,
            ]
            for r in getattr(edge, side)
        ]

    return {
        e.id: [e.source, e.kind, e.target, sites(e, "before"), sites(e, "after")] for e in edges
    }


def evaluate(item, repo, population, previous, opts, identity, *, reverse=False, cold=False):
    cid, _, pair, records, meta = item
    if reverse:
        for snapshot in (pair.base, pair.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    run = scope_engine.Experiment(meta, cold=cold)
    report = run.analyze(pair, **opts)
    run.validate()
    parent = run.parent
    baseline = reference(item, opts, identity, repo, cold, previous)
    labels = {s: r["label"] or "unclassified" for s, r in records.items()}
    direct = sorted(s for s, r in records.items() if r["direct_edit"])
    inputs = canonical_hash(pair.model_dump(mode="json"))
    require(
        baseline["inputs_sha256"] == inputs
        and labels == baseline["labels"]
        and baseline["direct"] == direct
        and repo == baseline["repository"],
        "Input drift " + cid,
    )
    witnesses = http_dispatch.witnesses(parent.report)
    refs = {n: impact_replay.arm(baseline, n) for n in impact_metrics.REFERENCES}
    orders = {n: v["pools"]["whole_head"]["all"]["picks"] for n, v in refs.items()} | run.orders
    if previous:
        expected = refs["transfer"]["witnesses"].copy()
        overlay = previous["updates"].get("combined", {})
        expected.update(overlay.get("changed", {}))
        for sid in overlay.get("removed", []):
            expected.pop(sid)
        require(
            orders["http"] == previous["orders"]["combined"]
            and expected == witnesses
            and budget.stable_digest(parent.report) == previous["report_sha256"]["combined"]
            and parent.setup == previous["setup"]
            and parent.response == previous["response"]
            and parent.ledger == previous["ledger"],
            "Frozen HTTP drift " + cid,
        )
    current = http_dispatch.witnesses(report)
    weaker = []
    inherited = []
    for ref, old in ({n: r["witnesses"] for n, r in refs.items()} | {"http": witnesses}).items():
        for sid, w in old.items():
            if w["kind"] in {"direct", "resolved"} and current.get(sid, {}).get("kind") not in {
                "direct",
                "resolved",
            }:
                if sid not in witnesses:
                    inherited.append([ref, sid])
                else:
                    weaker.append([ref, sid])
    repairs = {sid: current[sid] for sid in run.repairs}
    row = dict(
        population=population,
        repository=repo,
        labels=labels,
        direct=direct,
        inputs_sha256=inputs,
        orders=orders,
        weaker=sorted(weaker),
        prior_exclusions=sorted(inherited),
        ledger=run.ledger,
        repairs=repairs,
        changes=[c.model_dump(mode="json") for c in report.changes],
        edges=ranges(report.edges),
        witnesses=witnesses,
        reference_digests={n: r["report_sha256"] for n, r in refs.items()},
        http_digest=budget.stable_digest(parent.report),
        combined=benchmark_scope.signature(run),
    )
    if previous is None:
        row["shipped"] = refs["shipped"]["witnesses"]
        row["shipped_edges"] = baseline["edges"]
    if repairs and previous:
        order = impact_metrics.order(current, parent.parent.proof | parent.setup, parent.response)
        row["repair_diagnostic"] = dict(resorted=order)
    row["exchanges"] = scope_metrics.exchanges(row)
    return row


def history(*, reverse=False, cold=False):
    previous = compare_impact.load()
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    rows = {}
    for group in ("history", "controls", "a", "b"):
        for item, repo, population, _ in impact_replay.sources(group, opts):
            cid = item[0]
            require(
                cid in previous and cid not in rows and previous[cid]["population"] == population,
                "Unexpected historical case " + cid,
            )
            rows[cid] = evaluate(
                item, repo, population, previous[cid], opts, identity, reverse=reverse, cold=cold
            )
    require(rows.keys() == previous.keys(), "Missing historical case")
    return rows


def fresh(freeze, source, *, reverse=False, cold=False):
    check_freeze(freeze)
    require(
        checked(DATA, "sources.json", source) == serialize(source_pin()), "Reserved inputs changed"
    )
    from scripts import scope_screen

    summary = scope_screen.verify()
    opts, identity = transfer_corpus.frozen(transfer.FREEZE)
    cases = {}
    for cid, pair, labels in scope_screen.load():
        annotation = scope_screen.annotations(cid)
        require(
            cid not in cases
            and cid.startswith("scope_")
            and labels == {s: r["label"] for s, r in annotation["labels"].items()},
            "Label drift",
        )
        item = (cid, "fresh", pair, annotation["labels"], {})
        row = evaluate(item, cid, "fresh", None, opts, identity, reverse=reverse, cold=cold)
        cases[cid] = row | dict(operation=annotation["operation"], kind=annotation["kind"])
    return dict(
        version=1, review="draft", freeze=freeze, source=source, screen=summary, cases=cases
    )


def resources(pin, rows):
    trial = json.loads(checked(DATA, "resources.json", pin))
    assessment = benchmark_scope.assess(trial["cases"])
    require(trial["seed"] == 11 and assessment == trial["results"], "Resource decision drift")
    for cid, pair, opts, metadata in benchmark_scope.workloads():
        hashes = trial["cases"][cid]["hashes"]
        if cid == "traitlets":
            run = scope_engine.Experiment(metadata)
            run.analyze(pair, **opts)
            run.validate()
            target = benchmark_scope.signature(run)
            reference_hash = predecessor.audit.check_inputs()[cid]
            expected = {n: dict(report=reference_hash) for n in impact_metrics.REFERENCES}
            http_hash = reference_hash
        else:
            row = rows[cid]
            target = row["combined"]
            expected = {n: dict(report=v) for n, v in row["reference_digests"].items()}
            http_hash = row["http_digest"]
        expected.update(http=dict(report=http_hash, http=target["http"]), combined=target)
        require(hashes == expected, "Benchmark output drift " + cid)
    return assessment


def assemble(development, blind, resource_pin):
    require(not development.keys() & blind["cases"].keys(), "Repeated study case")
    cases = development | blind["cases"]
    results = resources(resource_pin, cases)
    return dict(
        version=1,
        review="draft",
        freeze=blind["freeze"],
        source=blind["source"],
        parent=predecessor.FIRST,
        resources_sha256=resource_pin,
        resources=results,
        blind_sha256=hashlib.sha256(serialize(blind)).hexdigest(),
        cases=cases,
        totals=impact_metrics.aggregate(cases),
        decision=scope_metrics.decision(cases, all(v["passed"] for v in results.values())),
    )

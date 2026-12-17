"""Compare the frozen ULID mock audit with direct calls on fixture instances."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import fixture_instances_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_export_equality as equality
from scripts import evaluate_export_list as exports
from scripts import evaluate_fixed_budget as budget
from scripts import evaluate_package_method as package
from scripts import evaluate_real_bound_alias as ulid
from scripts import evaluate_ulid_mock_api as audit
from scripts.evaluate_data_read_ties import pinned
from scripts.frozen_v8 import fixture_instances_analyzer as analyzer

DATA = budget.ROOT / "datasets/fixture-instances-v1"
TRANSITION = budget.ROOT / "benchmarks/fixture-instances-v1-preservation.json"
ENGINE = "fa6a59dcb70a45aef6612c727836598357d5fe51e18eaf2fc8dd70b17037de0a"
FIRST = "7b340bb4d2922812912126fbca479d40dbea897144300ba7ef5372cfac2d928d"


def capture(engine, request, settings):
    report = engine.analyze(request, **settings)
    budget.validate_report(request, report, indexer=engine.build_index)
    edges = {e.id: e for e in report.edges}
    return report, {
        "report_sha256": budget.stable_digest(report),
        "witnesses": {
            r.symbol: {"kind": budget.witness_kind(r, edges), **r.model_dump(mode="json")}
            for r in report.recommendations
        },
        "evidence_edges": {k: e.model_dump(mode="json") for k, e in edges.items()},
    }


def verify_graph(prior, current, full):
    old = {e.id: e for e in prior.edges}
    edges = {e.id: e for e in current.edges}
    added = [edges[k] for k in sorted(edges.keys() - old.keys())]
    sites = {audit.PREFIX + "timestamp": 62, audit.PREFIX + "randomness": 71}
    if full:
        sites[audit.NEW] = 64
    omitted = {"edges", "recommendations", "warnings", "stats"}
    require(
        prior.model_dump(exclude=omitted) == current.model_dump(exclude=omitted)
        and all(edges.get(k) == e for k, e in old.items())
        and sorted(e.source for e in added) == sorted(sites),
        "Unexpected symbol, edge or impact change",
    )
    for edge in added:
        line = sites[edge.source]
        revision = ("after" if edge.source == audit.NEW else "before") if full else "both"
        require(
            (edge.target, edge.kind, edge.revision) == (ulid.METHOD, "call", revision),
            "Wrong fixture instance call",
        )
        for side, end in (("before", 63), ("after", 62)):
            evidence = getattr(edge, side)
            if revision not in (side, "both"):
                require(not evidence, "Unexpected revision evidence")
                continue
            require(len(evidence) == 1, "Expected one invocation")
            site = evidence[0]
            loc, dst = site.location, site.target_location
            require(
                (loc.path, loc.line, loc.end_line) == (audit.CLIENT, line, line)
                and (dst.path, dst.line, dst.end_line) == (audit.OWNER, 51, end)
                and "mock_api.new" in site.text,
                "Invocation or target drift",
            )
    cleared = {f"Unresolved call mock_api.new: {audit.CLIENT}:{n}" for n in sites.values()}
    require(
        set(prior.warnings) == set(current.warnings) | cleared
        and not cleared.intersection(current.warnings),
        "Unrelated diagnostic change",
    )
    return {
        "retained_edges": len(old),
        "added_edges": {e.id: e.model_dump(mode="json") for e in added},
        "cleared_warnings": sorted(cleared),
    }


def compare(scope, pair, settings, records, reference):
    full = scope == "full"
    prior, old = capture(audit.analyzer, pair, settings)
    current, new = capture(analyzer, pair, settings)
    graph = verify_graph(prior, current, full)
    before, after = old["witnesses"], new["witnesses"]
    # The existing fresh receiver score counts the union of incoming test IDs.
    existing = set(exports.CALLERS)
    promoted = set() if full else set(audit.OLD)
    require(
        old["report_sha256"] == reference["stable_report_sha256"]
        and before.keys() == after.keys()
        and {s for s in before if before[s] != after[s]} == existing | promoted
        and all(
            before[s]["score"] == 84 and after[s] == before[s] | {"score": 87 if full else 86}
            for s in existing
        ),
        "Unrelated selection, score or evidence drift",
    )
    if full:
        require(
            after[audit.NEW]["kind"] == "direct"
            and after[audit.NEW]["score"] == 90
            and not after[audit.NEW]["evidence_edges"]
            and set(audit.OLD) <= set(current.removed),
            "Lost direct edit or removal",
        )
    for sid in promoted:
        row = after[sid]
        require(
            before[sid]["kind"] == "conservative"
            and before[sid]["score"] == 40
            and row["kind"] == "resolved"
            and row["score"] == 86
            and row["evidence_path"] == [sid, ulid.METHOD]
            and row["path_revision"] == "both"
            and row["evidence_edges"][0] in graph["added_edges"],
            "Missing fixture instance recommendation",
        )

    # Retain witnesses for every classified miss, uncertain test, changed rank and pick.
    observed = {sid for sid in after if records[sid]["label"] != "unaffected"}
    slots = max(budget.BUDGETS)
    for report in (prior, current):
        ordered = [r.symbol for r in report.recommendations]
        observed.update(ordered[:slots])
        observed.update([s for s in ordered if not records[s]["direct_edit"]][:slots])
    observed.update(
        a.symbol
        for a, b in zip(prior.recommendations, current.recommendations, strict=True)
        if a.symbol != b.symbol
    )
    result = package.delta(scope, records, old, new, sorted(observed), graph)
    whole = result["whole_head"]
    require(
        reference["uncapped"] == whole["uncapped"]
        and reference["budgets"] == {k: b["before"] for k, b in whole["budgets"].items()}
        and all(b["before"] == b["after"] for b in result["unchanged"]["budgets"].values()),
        "Frozen budget or common population drift",
    )
    return result


def measure(*, reverse=False):
    pins = pinned(TRANSITION.parent, TRANSITION.name, ENGINE)
    require(pins["previous_receipt_sha256"] == equality.ENGINE, "Equality transition drift")
    require(
        budget.file_hash(Path(analyzer.__file__))
        == pins["current_sources_sha256"]["src/codeimpact/analyzer.py"],
        "Archived fixture instance entry drift",
    )
    for path, sha in pins["current_sources_sha256"].items():
        actual = budget.file_hash(budget.safe_file(budget.ROOT, path))
        require(
            fixture_instances_source_hash(budget.ROOT, path, actual) == sha, f"Engine drift: {path}"
        )
    equality.check_engine()
    previous = pinned(audit.DATA, "audit.json", audit.FIRST)
    settings, records, pairs = ulid.inputs(ulid.DATA, reverse)
    return {
        "engine_receipt_sha256": ENGINE,
        "previous_result_sha256": audit.FIRST,
        "freeze_sha256": ulid.FREEZE,
        "review": previous["review"],
        "runtime": previous["runtime"],
        "projections": {
            scope: compare(scope, pair, settings, records, previous["whole_head"][scope])
            for scope, pair in pairs.items()
        },
    }


def replay(*, reverse=False):
    expected = pinned(DATA, "successor.json", FIRST)
    result = measure(reverse=reverse)
    require(result == expected, "Fixture instance replay drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/fixture-instances-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope, case in result["projections"].items():
        for sid in [*audit.OLD, audit.NEW]:
            if sid in case["witnesses"]:
                row = case["witnesses"][sid]
                print(
                    scope,
                    sid,
                    "ranks",
                    case["whole_head"]["ranks"][sid],
                    "scores",
                    row["before"]["score"],
                    row["after"]["score"],
                )
        for k, delta in case["whole_head"]["budgets"].items():
            print(
                f"K={k}",
                delta["after"]["picks"],
                "missed",
                delta["after"]["missed_affected"],
                "displaced",
                delta["displaced"],
            )
    print(output)

"""Compare fresh local receiver evidence with the frozen shortuuid benchmark."""

import argparse
import json

from codeimpact import analyzer
from codeimpact.real_evaluate import require
from scripts import evaluate_heldout_ranking as original

budget = original.budget
DATA = budget.ROOT / "datasets/local-receiver-v1"
TRANSITION = budget.ROOT / "benchmarks/local-receiver-v1-preservation.json"
ENGINE = "541d9aaf8719f20e08b092efbfbba8670b39860fc75b24d972a39fd93d29b981"
TEST = "shortuuid/test_shortuuid.py"
LOCAL = TEST + "::ClassShortUUIDTest.test_random"
METHOD = original.PRODUCTION + "::ShortUUID.random"


def check_graph(request, settings, trees, prior, current):
    old, new = (
        engine.analyze(request, **settings, vendor_trees=trees)
        for engine in (original.analyzer, analyzer)
    )
    edges = {e.id: e for e in old.edges}
    graph = {e.id: e for e in new.edges}
    require(
        budget.stable_digest(old) == prior["report_sha256"]
        and budget.stable_digest(new) == current["report_sha256"]
        and old.nodes == new.nodes
        and old.changed == new.changed
        and old.impacted == new.impacted
        and old.removed == new.removed
        and old.schema_version == new.schema_version
        and all(graph.get(k) == edge for k, edge in edges.items())
        and len(graph) == len(edges) + 1,
        "Local receiver graph drift",
    )
    (eid,) = graph.keys() - edges.keys()
    edge = graph[eid]
    require(
        (edge.source, edge.target, edge.kind, edge.revision) == (LOCAL, METHOD, "call", "both")
        and current["witnesses"][LOCAL]["evidence_edges"] == [eid]
        and current["witnesses"][LOCAL]["kind"] == "resolved",
        "Unexpected receiver evidence",
    )
    for items, end in ((edge.before, 108), (edge.after, 107)):
        require(
            [(e.location.line, e.location.end_line) for e in items] == [(90, 90), (93, 93)]
            and all(
                (e.target_location.line, e.target_location.end_line) == (102, end) for e in items
            ),
            "Receiver source range drift",
        )
    cleared = {f"Unresolved call su.random: {TEST}:{line}" for line in (90, 93)}
    require(
        set(old.warnings) - set(new.warnings) == cleared
        and not set(new.warnings) - set(old.warnings),
        "Unexpected warning change",
    )
    return {"retained_edges": len(edges), "added_edge": eid, "cleared_warnings": sorted(cleared)}


def compare(prior, current):
    old, new = prior["witnesses"], current["witnesses"]
    require(
        old.keys() == new.keys()
        and {sid for sid in old if old[sid] != new[sid]} == {LOCAL}
        and not prior["missed_affected"]
        and not current["missed_affected"],
        "Unrelated recommendation drift",
    )
    budgets = {}
    for k in map(str, budget.BUDGETS):
        before = prior["budgets"][k]["combined"]
        after = current["budgets"][k]["combined"]
        budgets[k] = {
            "before": before,
            "after": after,
            "entered": sorted(set(after["picks"]) - set(before["picks"])),
            "displaced": sorted(set(before["picks"]) - set(after["picks"])),
        }
    return {
        "before_sha256": prior["report_sha256"],
        "after_sha256": current["report_sha256"],
        "budgets": budgets,
    }


def measure(*, reverse=False):
    require(budget.file_hash(TRANSITION) == ENGINE, "Local receiver preservation drift")
    for path, sha in json.loads(TRANSITION.read_bytes())["current_sources_sha256"].items():
        require(
            budget.file_hash(budget.safe_file(budget.ROOT, path)) == sha, f"Engine drift: {path}"
        )
    # The original gate runs both frozen engines on both scopes and requires
    # the production projection to reproduce the full result for each engine.
    baseline = original.replay(reverse=reverse)
    prior = baseline["engines"]["merged"]["full"]
    freeze, request, trees, labels = original.verified_inputs(original.DATA, reverse=reverse)
    isolated = request.model_copy(deep=True)
    isolated.head.files = request.base.files | {
        original.PRODUCTION: request.head.files[original.PRODUCTION]
    }
    settings = freeze["settings"]
    full = original.ranked(request, analyzer, settings, trees, labels)
    production = original.ranked(isolated, analyzer, settings, trees, labels)
    require(full == production, "Projection evidence drift")
    return {
        "freeze_sha256": original.FREEZE,
        "first_result_sha256": original.FIRST,
        "engine_receipt_sha256": ENGINE,
        "draft_labels": labels,
        "unreviewed": baseline["unreviewed"],
        "graph": check_graph(request, settings, trees, prior, full),
        "projections": {
            "full": compare(prior, full),
            "production_only": compare(prior, production),
        },
        # Index the common edge evidence once, including the old constructor
        # witness. Every other retained recommendation is identical.
        "previous_local_witness": prior["witnesses"][LOCAL],
        "witnesses": full["witnesses"],
        "evidence_edges": prior["evidence_edges"] | full["evidence_edges"],
    }


FIRST = "5a0f83805328737fff4d6924c98cd6bdac1083bd6224c1932d4e059193c53f0f"


def replay(*, reverse=False):
    receipt = budget.safe_file(DATA, "successor.json")
    require(budget.file_hash(receipt) == FIRST, "Local receiver result drift")
    result = measure(reverse=reverse)
    require(result == budget.read(DATA, receipt.name), "Local receiver ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/local-receiver-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope, data in result["projections"].items():
        for k, delta in data["budgets"].items():
            after = delta["after"]
            print(scope, f"K={k}", "picks", after["picks"], "missed", after["missed_affected"])
    print(output)

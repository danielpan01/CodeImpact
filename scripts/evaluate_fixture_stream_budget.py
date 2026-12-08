"""Replay authored fixture-stream picks separately from the real branch benchmark."""

import argparse
import json

from codeimpact.fresh_evaluate import fixture_stream_source_hash
from scripts import evaluate_branch_ranking as branch
from scripts import evaluate_fixed_budget as budget
from scripts.frozen_v8 import fixture_stream_analyzer as analyzer
from scripts.frozen_v8 import settings_budget_analyzer

DIRECTORY = budget.ROOT / "datasets/fixture-stream-budget-v1"
FREEZE = "200c46594d447f0b95ae0be56a9df6cae1a59ca000be997af8ed3fd1b35fe0b1"


def measure(engine, *, reverse=False):
    budget.require(budget.file_hash(DIRECTORY / "freeze.json") == FREEZE, "Stream freeze drift")
    for name, digest in budget.read(DIRECTORY, "freeze.json")["inputs"].items():
        budget.require(budget.file_hash(DIRECTORY / name) == digest, f"Stream input drift: {name}")
    request = budget.AnalysisRequest.model_validate(budget.read(DIRECTORY, "snapshot.json"))
    labels = {sid: row["label"] for sid, row in budget.read(DIRECTORY, "labels.json").items()}
    for side in (request.base, request.head):
        inventory = budget.source_inventory(side, policy=budget.CURRENT_POLICY)
        budget.require(
            set(inventory["discovered_ids"]) == labels.keys(), "Incomplete stream labels"
        )
        if reverse:
            side.files = dict(reversed(side.files.items()))
    report = engine.analyze(request)
    budget.validate_report(request, report, indexer=engine.build_index)
    edges = {edge.id: edge for edge in report.edges}
    rows = {
        rec.symbol: {"kind": budget.witness_kind(rec, edges), **rec.model_dump(mode="json")}
        for rec in report.recommendations
    }
    return {
        "report_sha256": budget.stable_digest(report),
        "witnesses": rows,
        "edges": [edge.model_dump(mode="json") for edge in report.edges],
        "budgets": budget.rank_case(labels, rows),
    }


def replay(*, reverse=False):
    receipt = budget.ROOT / "benchmarks/fixture-stream-budget-v1-preservation.json"
    budget.require(
        budget.file_hash(receipt)
        == "93179fee45a511219a82b5962785ddbd92f56225012cd63fda7730c7d1625ed4",
        "Stream engine receipt drift",
    )
    for path, expected in json.loads(receipt.read_bytes())["current_sources_sha256"].items():
        budget.require(
            fixture_stream_source_hash(
                budget.ROOT, path, budget.file_hash(budget.safe_file(budget.ROOT, path))
            )
            == expected,
            f"Stream engine drift: {path}",
        )
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/fixture_stream_analyzer.py")
        == json.loads(receipt.read_bytes())["current_sources_sha256"]["src/codeimpact/analyzer.py"],
        "Archived successor drift",
    )
    predecessor = budget.read(DIRECTORY, "freeze.json")["engine_sha256"]
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/settings_budget_analyzer.py")
        == predecessor,
        "Archived stream engine drift",
    )
    # Recheck the complete real pair and both isolated edits, including scores and graph digests.
    historical = branch.replay(reverse=reverse)["engines"]["merged"]
    candidate = branch.measure(reverse=reverse, merged_engine=analyzer.analyze)["engines"]["merged"]
    budget.require(candidate == historical, "Real branch benchmark drift")
    output = {}
    for filename, engine, digest in (
        (
            "first-result.json",
            settings_budget_analyzer,
            "7807a4200efdf37a6812d1ff2c4423c4b22417c87074e25148b0e9324426120d",
        ),
        (
            "successor.json",
            analyzer,
            "a4a6958b6f29c619f5740241135af5d07e1487a0357e09c26e057d1752079f0a",
        ),
    ):
        budget.require(
            budget.file_hash(DIRECTORY / filename) == digest, f"Receipt drift: {filename}"
        )
        result = measure(engine, reverse=reverse)
        budget.require(result == budget.read(DIRECTORY, filename), f"Ranking drift: {filename}")
        output[filename.removesuffix(".json")] = result
    return {"authored": output, "real_report_sha256": candidate["report_sha256"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    path = budget.ROOT / "reports/fixture-stream-budget-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for profile, data in result["authored"].items():
        for k in budget.BUDGETS:
            row = data["budgets"][str(k)]["combined"]
            print(profile, f"K={k}", "picks", row["picks"], "missed", row["missed_affected"])
    print("Real pair and both projections reproduced", result["real_report_sha256"])


if __name__ == "__main__":
    main()

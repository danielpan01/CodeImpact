"""Offline authored immediate-receiver ranking and real parser regression control."""

import argparse
import json

from codeimpact.fresh_evaluate import fresh_method_source_hash
from scripts import evaluate_fixed_budget as budget
from scripts.frozen_v8 import fixture_stream_analyzer
from scripts.frozen_v8 import fresh_method_analyzer as analyzer

DATA = budget.ROOT / "datasets/fresh-method-budget-v1"
FREEZE = "7cfa9ee36dcd7aef51c1f9245f0d936e1510741f635cd04ff4473ec34d2b2be7"


def measure(engine, *, reverse=False):
    budget.require(budget.file_hash(DATA / "freeze.json") == FREEZE, "Authored freeze drift")
    freeze = budget.read(DATA, "freeze.json")
    for name, digest in freeze["inputs"].items():
        budget.require(budget.file_hash(DATA / name) == digest, f"Input drift: {name}")
    budget.require(
        budget.file_hash(budget.ROOT / "scripts/frozen_v8/fixture_stream_analyzer.py")
        == freeze["engine_sha256"],
        "Archived engine drift",
    )
    cases = budget.read(DATA, "pairs.json")
    records = budget.read(DATA, "labels.json")
    budget.require(cases.keys() == records.keys(), "Incomplete control labels")
    results = {}
    for name, pair in cases.items():
        request = budget.AnalysisRequest.model_validate(pair | {"label": name})
        labels = {sid: row["label"] for sid, row in records[name].items()}
        for side in (request.base, request.head):
            ids = budget.source_inventory(side, policy=budget.CURRENT_POLICY)["discovered_ids"]
            budget.require(set(ids) == labels.keys(), "Incomplete test inventory")
            if reverse:
                side.files = dict(reversed(side.files.items()))
        report = engine.analyze(request)
        budget.validate_report(request, report, indexer=engine.build_index)
        edges = {edge.id: edge for edge in report.edges}
        rows = {
            rec.symbol: rec.model_dump(mode="json") | {"kind": budget.witness_kind(rec, edges)}
            for rec in report.recommendations
        }
        results[name] = {
            "report_sha256": budget.stable_digest(report),
            "witnesses": rows,
            "edges": [edge.model_dump(mode="json") for edge in report.edges],
            "budgets": budget.rank_case(labels, rows),
        }
    return results


def replay(*, reverse=False):
    """Require both authored measurements and every real parser projection to reproduce."""
    from scripts import evaluate_literal_parser_ranking as literal

    receipt = budget.ROOT / "benchmarks/fresh-method-budget-v1-preservation.json"
    budget.require(
        budget.file_hash(receipt)
        == "fb5a24c8c51eea401de2c32f1b6c430eb52860a9e2148ba2b977e7ef3d5f2f46",
        "Engine receipt drift",
    )
    for name, digest in json.loads(receipt.read_bytes())["current_sources_sha256"].items():
        budget.require(
            fresh_method_source_hash(
                budget.ROOT, name, budget.file_hash(budget.safe_file(budget.ROOT, name))
            )
            == digest,
            f"Engine drift: {name}",
        )
    results = {}
    for name, engine, digest in (
        (
            "first-result",
            fixture_stream_analyzer,
            "b3244e4f5855d2136f62b6e96590c35d234e09acc5973c97a25bc0d533573adc",
        ),
        ("successor", analyzer, "dc854385a83f7c4cd0e4e11e57b440d9903e20f1c961107344c634fcfc28b2e4"),
    ):
        filename = name + ".json"
        budget.require(budget.file_hash(DATA / filename) == digest, f"Receipt drift: {filename}")
        actual = measure(engine, reverse=reverse)
        budget.require(actual == budget.read(DATA, filename), f"Ranking drift: {name}")
        results[name] = actual
    budget.require(
        budget.file_hash(literal.DATA / "first-result.json") == literal.FIRST,
        "Historical literal parser receipt drift",
    )
    real = literal.measure(reverse=reverse, engine=analyzer.analyze)
    budget.require(
        real == budget.read(literal.DATA, "first-result.json"),
        "Real parser ranking or evidence drift",
    )
    return {"authored": results, "literal_parser_sha256": literal.FIRST}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/fresh-method-budget-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for case, data in result["authored"]["successor"].items():
        for k in budget.BUDGETS:
            row = data["budgets"][str(k)]["combined"]
            print(case, f"K={k}", "picks", row["picks"], "missed", row["missed_affected"])
    print(output)

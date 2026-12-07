"""Compare per-test budgets on a source-controlled in-memory settings store."""

import argparse
import json

from codeimpact.analyzer import analyze
from scripts import evaluate_fixed_budget as budget

DIRECTORY = budget.ROOT / "datasets/fixed-budget-settings-v1"
FREEZE = "e326974c3d2cddb7a4f69f8393fdb9b58f5bd967461ab1b6c2cc121f3c81e36e"

RECEIPTS = {
    "first-result": "38ea12eeebe51c8990daf5fbd7007664aab56363a2397b1ae19e7fa480d02e2b",
    "successor": "0336f459d085f1410780e637fd211cb66b349dee213596c0a1d15f3c35e9c192",
}


def measure(engine, *, reverse=False):
    budget.require(budget.file_hash(DIRECTORY / "freeze.json") == FREEZE, "Freeze drift")
    for name, digest in budget.read(DIRECTORY, "freeze.json")["inputs"].items():
        budget.require(budget.file_hash(DIRECTORY / name) == digest, "Authored input drift")
    request = budget.AnalysisRequest.model_validate(budget.read(DIRECTORY, "snapshot.json"))
    labels = {sid: row["label"] for sid, row in budget.read(DIRECTORY, "labels.json").items()}
    for snapshot in (request.base, request.head):
        inventory = budget.source_inventory(snapshot, policy=budget.CURRENT_POLICY)
        budget.require(set(inventory["discovered_ids"]) == labels.keys(), "Incomplete labels")
        if reverse:
            snapshot.files = dict(reversed(snapshot.files.items()))
    report = engine(request)
    budget.validate_report(request, report)
    edges = {edge.id: edge for edge in report.edges}
    rows = {
        rec.symbol: {"kind": budget.witness_kind(rec, edges), **rec.model_dump(mode="json")}
        for rec in report.recommendations
    }
    return {
        "report_sha256": budget.stable_digest(report),
        "witnesses": rows,
        "budgets": budget.rank_case(labels, rows),
        "edges": [edge.model_dump(mode="json") for edge in report.edges],
    }


def replay(*, reverse=False):
    real = budget.measure(reverse=reverse, engine=analyze)
    budget.require(
        budget.file_hash(budget.DIRECTORY / "first-result.json") == budget.FIRST
        and real == budget.read(budget.DIRECTORY, "first-result.json"),
        "Candidate changed real benchmark evidence or rankings",
    )
    results = {}
    for name, engine in (("first-result", budget.analyze), ("successor", analyze)):
        path = DIRECTORY / f"{name}.json"
        budget.require(budget.file_hash(path) == RECEIPTS[name], "Authored receipt drift")
        result = measure(engine, reverse=reverse)
        budget.require(result == budget.read(DIRECTORY, path.name), "Authored measurement drift")
        results[name] = result
    budget.require(results["first-result"]["edges"] == results["successor"]["edges"], "Graph drift")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    results = replay(reverse=parser.parse_args().reverse)
    for name, result in results.items():
        for k in budget.BUDGETS:
            row = result["budgets"][str(k)]["combined"]
            print(f"{name} K={k} picks={row['picks']} missed={row['missed_affected']}")
    path = budget.ROOT / "reports/fixed-budget-settings-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()

"""Offline, frozen comparison of branch-sensitive ranking on python-decouple."""

import argparse
import ast
import json

from codeimpact import analyzer
from codeimpact.mapping_write import branches
from scripts import evaluate_fixed_budget as budget
from scripts.frozen_v8 import (
    fixture_receivers_analyzer,
    fixture_stream_analyzer,
    fresh_method_analyzer,
    settings_budget_analyzer,
)
from scripts.frozen_v8.settings_budget_analyzer import analyze

DIRECTORY = budget.ROOT / "datasets/branch-ranking-v1"
FREEZE = "498555b13d3f9c513acab6a1f548e6998a1065bd66591e4fd5a42b5f380b0a2b"
FIRST = "09722c5534bf8f207fb2c7fe84c0ce011341c7e94cd64b29bf5cbb77dd39ae03"


def inputs(directory):
    freeze = budget.read(directory, "freeze.json")
    budget.require(budget.file_hash(directory / "freeze.json") == FREEZE, "Input freeze drift")
    for root, hashes in (
        (directory, freeze["inputs_sha256"]),
        (budget.ROOT, freeze["engine_sha256"]),
    ):
        for name, digest in hashes.items():
            if root == budget.ROOT and name == "src/codeimpact/analyzer.py":
                name = "scripts/frozen_v8/settings_budget_analyzer.py"
            budget.require(
                budget.file_hash(budget.safe_file(root, name)) == digest, f"Drift: {name}"
            )
    case = budget.read(directory, "case.json")
    labels = budget.read(directory, "labels.json")["records"]
    request, trees = budget.validate_inputs(case, labels, freeze["settings"])
    return request, trees, labels, freeze["settings"]


def evidence(request, engine, settings, trees, *, indexer=None):
    report = engine(request, **settings, vendor_trees=trees)
    indexer = indexer or {
        analyze: settings_budget_analyzer.build_index,
        fresh_method_analyzer.analyze: fresh_method_analyzer.build_index,
        fixture_stream_analyzer.analyze: fixture_stream_analyzer.build_index,
        budget.analyze: fixture_receivers_analyzer.build_index,
    }.get(engine, analyzer.build_index)
    budget.validate_report(request, report, indexer=indexer)
    edges = {edge.id: edge for edge in report.edges}
    rows = {
        rec.symbol: {"kind": budget.witness_kind(rec, edges), **rec.model_dump(mode="json")}
        for rec in report.recommendations
    }
    used = {eid for row in rows.values() for eid in row["evidence_edges"]}
    return {
        "report_sha256": budget.stable_digest(report),
        "witnesses": rows,
        "evidence_edges": {eid: edges[eid].model_dump(mode="json") for eid in sorted(used)},
    }


def measure(directory=DIRECTORY, *, reverse=False, merged_engine=analyze):
    request, trees, records, settings = inputs(directory)
    if reverse:
        for snapshot in (request.base, request.head):
            snapshot.files = dict(reversed(snapshot.files.items()))
    changed = {p for p in request.head.files if request.base.files[p] != request.head.files[p]}
    budget.require(changed == {"decouple.py", "tests/test_env.py"}, "Unexpected edit scope")
    # Check the first structural prerequisite of the merged rule in each revision.
    shapes = {}
    for side in ("base", "head"):
        module = ast.parse(getattr(request, side).files["decouple.py"])
        cls = next(
            n for n in module.body if isinstance(n, ast.ClassDef) and n.name == "RepositoryEnv"
        )
        init = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "__init__")
        shapes[side] = branches(init) is not None
    labels = {sid: r["label"] for sid, r in records.items() if not r["direct_edit"]}
    results = {"freeze_sha256": FREEZE, "mapping_write_shape": shapes, "engines": {}}
    for name, engine in (("predecessor", budget.analyze), ("merged", merged_engine)):
        full = evidence(request, engine, settings, trees)
        ranked = {sid: row for sid, row in full["witnesses"].items() if sid in labels}
        full["budgets"] = budget.rank_case(labels, ranked)
        full["direct_edits"] = sorted(records.keys() - labels.keys())
        full["unchanged_labels"] = labels
        # Hold the other Python edit at base to expose independent recommendation paths.
        isolated = {}
        for scope, path in (("production_only", "decouple.py"), ("test_only", "tests/test_env.py")):
            projection = request.model_copy(deep=True)
            projection.head.files = dict(projection.base.files)
            projection.head.files[path] = request.head.files[path]
            isolated[scope] = evidence(projection, engine, settings, trees)
        results["engines"][name] = full | {"isolated_edits": isolated}
    return results


def replay(directory=DIRECTORY, *, reverse=False):
    budget.require(budget.file_hash(directory / "first-result.json") == FIRST, "First result drift")
    result = measure(directory, reverse=reverse)
    budget.require(result == budget.read(directory, "first-result.json"), "Branch ranking drift")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    path = budget.ROOT / "reports/branch-ranking-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    for name, data in result["engines"].items():
        for k, methods in data["budgets"].items():
            row = methods["combined"]
            print(name, f"K={k}", "picks", row["picks"], "missed", row["missed_affected"])


if __name__ == "__main__":
    main()

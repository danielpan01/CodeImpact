"""Replay the first real immediate-receiver measurement at fixed test budgets."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import fresh_method_source_hash
from scripts import evaluate_branch_ranking as branch
from scripts import evaluate_fixed_budget as budget
from scripts.frozen_v8 import fixture_stream_analyzer, fresh_method_analyzer

DATA = budget.ROOT / "datasets/real-fresh-method-v1"
FREEZE = "1fb8bbc96d86f4977e1fe1277405d13ec5dcad0d73114d85f05024da1ccc5896"
ENGINES = {"predecessor": fixture_stream_analyzer, "merged": fresh_method_analyzer}


def verified_inputs(directory, *, reverse=False):
    budget.require(budget.file_hash(directory / "freeze.json") == FREEZE, "Source freeze drift")
    freeze = budget.read(directory, "freeze.json")
    for root, hashes in ((directory, freeze["inputs"]), (budget.ROOT, freeze["runtime_sha256"])):
        for name, expected in hashes.items():
            actual = budget.file_hash(budget.safe_file(root, name))
            if root == budget.ROOT:
                actual = fresh_method_source_hash(root, name, actual)
            budget.require(actual == expected, f"Drift: {name}")
    records = budget.read(directory, "labels.json")
    case = budget.read(directory, "case.json")
    request, trees = budget.validate_inputs(case, records, freeze["settings"])
    labels = {sid: row["label"] for sid, row in records.items()}
    budget.require(all(not r["direct_edit"] for r in records.values()), "Unexpected edited test")
    budget.require(
        request.base.files.keys() == request.head.files.keys()
        and [p for p in request.base.files if request.base.files[p] != request.head.files[p]]
        == ["bracex/__init__.py"],
        "Expected one production edit",
    )
    if reverse:
        for revision in (request.base, request.head):
            revision.files = dict(reversed(revision.files.items()))
    return freeze, request, trees, labels


def ranked(request, engine, settings, trees, labels):
    graph = branch.evidence(request, engine.analyze, settings, trees, indexer=engine.build_index)
    witnesses = graph["witnesses"]
    return graph | {
        "selected": sorted(witnesses),
        "missed_affected": sorted(
            sid for sid, label in labels.items() if label == "affected" and sid not in witnesses
        ),
        "budgets": budget.rank_case(labels, witnesses),
    }


def measure(directory=DATA, *, reverse=False):
    freeze, request, trees, labels = verified_inputs(directory, reverse=reverse)
    output = {"freeze_sha256": FREEZE, "engines": {}}
    for name, engine in ENGINES.items():
        pin = freeze["engines"][name]
        budget.require(
            budget.file_hash(Path(engine.__file__)) == pin["sha256"], f"Engine drift: {name}"
        )
        output["engines"][name] = ranked(request, engine, freeze["settings"], trees, labels)
    return output


FIRST = "d009b2d85f5798734892a6a56187fbae30a4d9dd6b0acd7b7c46033ab1273b2a"


def replay(directory=DATA, *, reverse=False):
    budget.require(budget.file_hash(directory / "first-result.json") == FIRST, "First result drift")
    result = measure(directory, reverse=reverse)
    budget.require(
        result == budget.read(directory, "first-result.json"), "Real receiver ranking drift"
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    path = budget.ROOT / "reports/real-fresh-method-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for name, data in result["engines"].items():
        for k in budget.BUDGETS:
            row = data["budgets"][str(k)]["combined"]
            print(name, f"K={k}", "picks", row["picks"], "missed", row["missed_affected"])
    print(path)


if __name__ == "__main__":
    main()

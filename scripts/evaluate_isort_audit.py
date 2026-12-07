"""Replay the frozen rankings and isolate the three seed-isort evidence sources."""

import argparse
import json

from scripts import evaluate_fixed_budget as benchmark

DIRECTORY = benchmark.ROOT / "datasets/fixed-budget-isort-audit-v1"
RECEIPT = "7900487223901513b84a30b9997d8f4c5b6bf936850310a62fb9f3aeb289c032"
CASE = "isort_indentation"
MODULE = "seed_isort_config.py"
TESTS = "tests/seed_isort_config_test.py"
CANDIDATES = [f"{TESTS}::{name}" for name in ("test_exclude", "test_integration_isort_cfg")]


def isolated_witnesses(*, reverse=False):
    data = benchmark.read(benchmark.DIRECTORY, f"{CASE}.json")
    labels = benchmark.read(benchmark.DIRECTORY, "labels.json")["cases"][CASE]
    settings = benchmark.read(benchmark.DIRECTORY, "freeze.json")["settings"]
    original, trees = benchmark.validate_inputs(data, labels, settings)
    before = original.base.files[MODULE].splitlines(keepends=True)
    after = original.head.files[MODULE].splitlines(keepends=True)
    differences = {i for i, (a, b) in enumerate(zip(before, after, strict=True), 1) if a != b}
    benchmark.require(differences == {21, 24, 134}, "Production diff differs from audited spans")
    result = {}
    for component, lines in (("regex_initializers", (21, 24)), ("rewrite", (134,)), ("tests", ())):
        request = original.model_copy(deep=True)
        request.head.files = request.base.files.copy()
        if lines:
            isolated = before.copy()
            for i in lines:
                isolated[i - 1] = after[i - 1]
            request.head.files[MODULE] = "".join(isolated)
        else:
            request.head.files[TESTS] = original.head.files[TESTS]
        if reverse:
            for snapshot in (request.base, request.head):
                snapshot.files = dict(reversed(snapshot.files.items()))
        report = benchmark.analyze(request, **settings, vendor_trees=trees)
        benchmark.validate_report(request, report)
        records = {r.symbol: r for r in report.recommendations}
        result[component] = {sid: records[sid].model_dump(mode="json") for sid in CANDIDATES}
    return result


def replay(*, reverse=False):
    frozen = benchmark.replay(reverse=reverse)
    benchmark.require(
        benchmark.file_hash(DIRECTORY / "receipt.json") == RECEIPT, "Audit receipt drift"
    )
    receipt = benchmark.read(DIRECTORY, "receipt.json")
    benchmark.require(
        receipt["benchmark_sha256"] == benchmark.FIRST
        and isolated_witnesses(reverse=reverse) == receipt["isolated_witnesses"],
        "Source audit receipt drift",
    )
    return {
        "benchmark_sha256": benchmark.FIRST,
        "isolated_witnesses": receipt["isolated_witnesses"],
        "cases": {cid: case["budgets"] for cid, case in frozen["cases"].items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    path = benchmark.ROOT / "reports/fixed-budget-isort-audit-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for cid, budgets in sorted(result["cases"].items()):
        print(cid, "K=1", *budgets["1"]["combined"]["picks"])
    print(path)


if __name__ == "__main__":
    main()

"""Replay ULID with both local fixture rows and the archived package-method engine."""

import argparse
import json
from pathlib import Path

from codeimpact.fresh_evaluate import module_fixture_source_hash
from codeimpact.real_evaluate import require
from scripts import evaluate_package_method as previous
from scripts.frozen_v8 import module_fixture_analyzer as analyzer

budget = previous.budget
original = previous.original
DATA = budget.ROOT / "datasets/module-fixture-v1"
TRANSITION = budget.ROOT / "benchmarks/module-fixture-v1-preservation.json"
ENGINE = "f7b128928b9e7f3859b25edbcc24f57cf88061019a3b71f992e2c0f82401ac93"
FIRST = "c7669dcdfbadc07cf4035068a9aa214a29c8aa448d1f0b16a3637537abfb7634"
CLIENT = "tests/test_api_package.py"
CALLERS = {original.FOCAL: 131, CLIENT + "::test_parse_returns_given_ulid_instance": 139}
CONTROLS = (
    original.BYPASS,
    previous.BYPASS,
    "tests/test_providers_package.py::test_package_has_dunder_all",
)


def compare(scope, req, settings, records, baseline):
    engines = (previous.analyzer, analyzer)
    old, new = [
        original.evidence(req, engine.analyze, settings, (None, None), indexer=engine.build_index)
        for engine in engines
    ]
    prior, rows = old["witnesses"], new["witnesses"]
    require(
        baseline["report_sha256"] == old["report_sha256"]
        and prior.keys() == rows.keys()
        and {s for s in rows if rows[s] != prior[s]} == CALLERS.keys() | previous.CALLERS.keys()
        and all(prior[s]["kind"] == "conservative" and rows[s]["score"] == 84 for s in CALLERS)
        and all(rows[s] == prior[s] | {"score": 84} for s in previous.CALLERS)
        and all(rows[s]["kind"] == "conservative" for s in CONTROLS),
        "Unrelated selection, score or evidence change",
    )
    graph = previous.verify_graph(
        req, settings, old, new, engines=engines, callers=CALLERS, client=CLIENT
    )
    observed = [*CALLERS, *previous.CALLERS, *CONTROLS]
    return previous.delta(scope, records, old, new, observed, graph)


def measure(*, reverse=False):
    require(budget.file_hash(TRANSITION) == ENGINE, "Module fixture preservation drift")
    pins = budget.read(TRANSITION.parent, TRANSITION.name)
    require(pins["previous_receipt_sha256"] == previous.ENGINE, "Broken package method transition")
    sources = pins["current_sources_sha256"]
    require(
        budget.file_hash(Path(analyzer.__file__)) == sources["src/codeimpact/analyzer.py"],
        "Archived module fixture entry drift",
    )
    for path, sha in sources.items():
        current = budget.file_hash(budget.safe_file(budget.ROOT, path))
        require(
            module_fixture_source_hash(budget.ROOT, path, current) == sha, f"Engine drift: {path}"
        )
    baseline = previous.replay(reverse=reverse)
    settings, records, requests = original.inputs(original.DATA, reverse)
    return {
        "engine_receipt_sha256": ENGINE,
        "previous_result_sha256": previous.FIRST,
        "freeze_sha256": original.FREEZE,
        "unreviewed": baseline["unreviewed"],
        "projections": {
            scope: compare(scope, req, settings, records, baseline["projections"][scope])
            for scope, req in requests.items()
        },
    }


def replay(*, reverse=False):
    path = budget.safe_file(DATA, "successor.json")
    require(budget.file_hash(path) == FIRST, "Module fixture result drift")
    result = measure(reverse=reverse)
    require(result == budget.read(DATA, path.name), "Module fixture ranking drift")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    output = budget.ROOT / "reports/module-fixture-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for scope, data in result["projections"].items():
        print(scope, data["unchanged"]["ranks"])
        for k, delta in data["unchanged"]["budgets"].items():
            row = delta["after"]
            print(f"K={k}", row["picks"], "missed", row["missed_affected"])
    print(output)

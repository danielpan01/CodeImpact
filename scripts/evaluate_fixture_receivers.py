"""Compare fixture-supplied receiver evidence with the archived fixture-mark engine."""

import argparse
import json

from codeimpact.evaluate import validate_report
from codeimpact.fresh_evaluate import (
    FIXTURE_RECEIVERS_TRANSITION,
    file_hash,
    settings_budget_source_hash,
)
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import evaluate_fixture_getters as frozen
from scripts import evaluate_fixture_marks as marks
from scripts.evaluate_real_v8 import ROOT, safe_file
from scripts.evaluate_schema_validation import stable_digest
from scripts.frozen_v8 import fixture_marks_analyzer, fixture_receivers_analyzer

RECEIPT = ROOT / "datasets/fixture-getter-successors/fixture-receivers-v1.json"
OUTPUT = ROOT / "reports/fixture-receivers-v1-evaluation.json"
CONTROL = ROOT / "tests/fixtures/fixture-receivers.json"
MARKS_SHA256 = "3835c228af6d24830c7900b860ce5608868808070c04ccdfb3d32fa0dd265c40"


def delta(previous, current, key):
    old = {getattr(row, key): row for row in previous}
    new = {getattr(row, key): row for row in current}
    return {
        "added": [new[i].model_dump(mode="json") for i in sorted(new.keys() - old.keys())],
        "removed": [old[i].model_dump(mode="json") for i in sorted(old.keys() - new.keys())],
        "changed": [
            {"before": old[i].model_dump(mode="json"), "after": new[i].model_dump(mode="json")}
            for i in sorted(old.keys() & new.keys())
            if old[i] != new[i]
        ],
    }


def compare(request, *, reverse, settings, trees=None):
    if reverse:
        for side in (request.base, request.head):
            side.files = dict(reversed(list(side.files.items())))
    reports = []
    for engine in (fixture_marks_analyzer, fixture_receivers_analyzer):
        report = engine.analyze(request, **settings, vendor_trees=trees)
        validate_report(request, report, indexer=engine.build_index)
        reports.append(report)
    previous, candidate = reports
    return candidate, {
        "previous_report_sha256": stable_digest(previous),
        "candidate_report_sha256": stable_digest(candidate),
        "edge_delta": delta(previous.edges, candidate.edges, "id"),
        "recommendation_delta": delta(
            previous.recommendations, candidate.recommendations, "symbol"
        ),
    }


def measure(*, reverse=False):
    require(file_hash(marks.RECEIPT) == MARKS_SHA256, "Fixture marks receipt drift")
    require(file_hash(frozen.DIRECTORY / "first-result.json") == frozen.FIRST, "PDM result drift")
    prior = json.loads(marks.RECEIPT.read_bytes())
    require(
        file_hash(marks.verify_engine()) == prior["preservation_sha256"],
        "Fixture marks engine drift",
    )
    transition = ROOT / FIXTURE_RECEIVERS_TRANSITION
    for path, expected in json.loads(transition.read_bytes())["current_sources_sha256"].items():
        actual = (
            file_hash(ROOT / "scripts/frozen_v8/fixture_receivers_analyzer.py")
            if path == "src/codeimpact/analyzer.py"
            else settings_budget_source_hash(ROOT, path, file_hash(safe_file(ROOT, path)))
        )
        require(actual == expected, f"Fixture receiver source drift: {path}")
    request, _, labels, freeze, trees = frozen.frozen_inputs(frozen.DIRECTORY)
    report, pdm = compare(request, reverse=reverse, settings=freeze["settings"], trees=trees)
    require(
        pdm["previous_report_sha256"] == prior["candidate_report_sha256"],
        "Predecessor report drift",
    )
    rows = {r.symbol: r for r in report.recommendations}
    pdm["outcomes"] = frozen.summarize(labels, rows.keys())
    pdm["slice_witnesses"] = [
        rows[s].model_dump(mode="json") for s in sorted(rows.keys() & labels.keys())
    ]
    # The frozen source review attributes some tests to both the getter and CLI edits.
    # Only count an actual complete getter witness. Keep other endpoints visible.
    getter = "src/pdm/project/core.py::Project.project_config"
    pdm["marked_setup"] = {
        sid: {
            "getter_witness": bool(
                sid in rows
                and rows[sid].evidence_path[-1] == getter
                and rows[sid].path_revision != "mixed"
            ),
            "other_endpoint": rows[sid].evidence_path[-1]
            if sid in rows and rows[sid].evidence_path[-1] != getter
            else None,
        }
        for sid, label in sorted(labels.items())
        if label["group"] == "marked_setup"
    }
    _, synthetic = compare(
        AnalysisRequest.model_validate_json(CONTROL.read_bytes()), reverse=reverse, settings={}
    )
    return {
        "name": "fixture-receivers-v1",
        "preservation_sha256": file_hash(transition),
        "fixture_marks_sha256": MARKS_SHA256,
        "original_pdm_sha256": frozen.FIRST,
        "synthetic_input_sha256": file_hash(CONTROL),
        "pdm": pdm,
        "synthetic": synthetic,
    }


def replay(*, reverse=False):
    result = measure(reverse=reverse)
    require(
        result == json.loads(RECEIPT.read_bytes()), "Fixture receiver evidence or outcome drift"
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    result = replay(reverse=parser.parse_args().reverse)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    for group in ("pdm", "synthetic"):
        print(
            group,
            {
                k: {action: len(rows) for action, rows in result[group][k].items()}
                for k in ("edge_delta", "recommendation_delta")
            },
        )
    print("PDM slice:", result["pdm"]["outcomes"]["slice"]["counts"])

"""Integrity and replay regressions for the fresh cached-descriptor sample."""

import json
import shutil
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def v9(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_real_v9")


def test_returned_report_rechecks_all_three_methods(v9):
    result = v9.replay()
    assert set(result["summary"]["overall"]) == set(v9.METHODS)
    for row in result["cases"].values():
        for method in ("previous", "merged"):
            evidence = row["evidence"][method]
            assert {r["symbol"] for r in evidence["recommendations"]} == set(
                row["methods"][method]["selected_ids"]
            )


@pytest.mark.parametrize(
    "target", ["selection.json", "discovery.json", "REVIEW.md", "first-result.json"]
)
def test_changed_v9_input_or_measurement_is_rejected(tmp_path, target, v9):
    shutil.copytree(v9.DIRECTORY, tmp_path, dirs_exist_ok=True)
    path = tmp_path / target
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="changed"):
        v9.replay(tmp_path)


def test_recomputed_discrepancy_drift_is_rejected(monkeypatch, v9):
    first = json.loads((v9.DIRECTORY / "first-result.json").read_bytes())
    first["summary"]["overall"]["merged"]["counts"]["fn"] += 1
    monkeypatch.setattr(v9, "measure", lambda *args, **kwargs: first)
    with pytest.raises(ValueError, match="outcome or evidence drift"):
        v9.replay()


def test_missing_direct_read_label_fails(v9):
    raw = v9.read(v9.DIRECTORY, "cases/pybotb_registration.json")
    raw["expected_affected"].clear()
    with pytest.raises(ValueError, match="Every head test needs an explicit label"):
        v9.CorpusCase.model_validate(raw)


def test_wrong_recommendation_revision_fails(v9):
    from codeimpact.analyzer import analyze

    case = v9.CorpusCase.model_validate(v9.read(v9.DIRECTORY, "cases/pybotb_registration.json"))
    report = analyze(case.request)
    item = next(r for r in report.recommendations if r.path_revision == "both" and r.distance)
    item.path_revision = "after"
    with pytest.raises(ValueError, match="path revision"):
        v9.evidence(case, report)


def test_registration_candidate_rejects_a_changed_retained_path(v9, tmp_path, monkeypatch):
    successor = import_module("scripts.evaluate_cached_registration")
    receipt = json.loads(successor.RECEIPT.read_bytes())
    rows = receipt["cases"]["pybotb_registration"]["evidence"]["recommendations"]
    next(r for r in rows if r["symbol"].endswith("::test_botb_api_misc"))["path_revision"] = "after"
    altered = tmp_path / "receipt.json"
    altered.write_text(json.dumps(receipt))
    monkeypatch.setattr(successor, "RECEIPT", altered)
    with pytest.raises(ValueError, match="successor receipt drift"):
        successor.replay()

"""The v8 gate must reject damaged inputs, invalid edges and unexpected outcomes."""

import json
import shutil
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.corpus import CorpusCase


@pytest.fixture
def v8(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_real_v8")


def test_original_measurement_and_scope_totals(v8):
    report = v8.replay()
    old, new, simple = (report["groups"]["overall"][k] for k in v8.METHODS)
    assert old == new
    assert new["counts"] == dict(
        tp=63, fp=59, fn=0, tn=4, uncertain_selected=3, uncertain_unselected=0
    )
    assert simple["counts"]["fp"] == 56
    assert sum(v["merged"]["discovered"] for v in report["cases"].values()) == 129
    assert set(new["selected_ids"]) == {
        f"{cid}/{sid}"
        for cid, methods in report["cases"].items()
        for sid in methods["merged"]["selected_ids"]
    }


@pytest.mark.parametrize(
    "target",
    [
        "cases/ini_path_protocol.json",
        "provenance/identify_env_shebang.json",
        "REVIEW.md",
        "first-result.json",
    ],
)
def test_tampering_rejected_before_replay(tmp_path, target, v8):
    directory = tmp_path / "v8"
    shutil.copytree(v8.DIRECTORY, directory)
    with (directory / target).open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError, match="changed"):
        v8.replay(directory)


def test_missing_label_fails_discovery_reconciliation(v8):
    raw = v8.read(v8.DIRECTORY, "cases/ini_path_protocol.json")
    raw["expected_affected"].popitem()
    with pytest.raises(ValueError, match="Every head test needs an explicit label"):
        CorpusCase.model_validate(raw)


def test_wrong_revision_on_retained_evidence_is_rejected(v8):
    case = CorpusCase.model_validate(v8.read(v8.DIRECTORY, "cases/classify_cached_key.json"))
    report = analyze(case.request)
    item = next(r for r in report.recommendations if r.path_revision == "both" and r.distance > 0)
    item.path_revision = "after"
    with pytest.raises(ValueError, match="path revision"):
        v8.evidence(case, report)


def test_recomputed_selection_drift_fails(monkeypatch, v8):
    changed = json.loads((v8.DIRECTORY / "first-result.json").read_bytes())
    changed["cases"]["ini_path_protocol"]["merged"]["selected_ids"].pop()
    monkeypatch.setattr(v8, "collect", lambda *args, **kwargs: changed)
    with pytest.raises(ValueError, match="V8 replay drift"):
        v8.replay()


def test_evidence_path_mutation_is_rejected(v8):
    case = CorpusCase.model_validate(v8.read(v8.DIRECTORY, "cases/identify_env_shebang.json"))
    report = analyze(case.request, **v8.read(v8.DIRECTORY, "engines.json")["merged"]["settings"])
    item = next(r for r in report.recommendations if len(r.evidence_path) > 2)
    item.evidence_path[1] = "missing.py::unknown"
    with pytest.raises(ValueError, match="path direction"):
        v8.evidence(case, report)


def test_reverse_case_and_snapshot_order_reproduces_frozen_result(v8):
    assert v8.collect(reverse=True) == v8.replay()


@pytest.mark.parametrize("source", ["scripts/frozen_v8/analyzer.py", "src/codeimpact/selection.py"])
def test_frozen_engine_hashes_checked_before_historical_execution(
    v8, tmp_path, monkeypatch, source
):
    damaged = tmp_path / "changed.py"
    damaged.write_text("# different engine")
    original = v8.safe_file
    monkeypatch.setattr(
        v8, "safe_file", lambda root, path: damaged if path == source else original(root, path)
    )
    with pytest.raises(ValueError, match="Frozen engine drift"):
        v8.collect()


def test_separate_filename_dispatch_receipt_rejects_drift(v8, tmp_path, monkeypatch):
    successor = import_module("scripts.evaluate_filename_dispatch")
    record = successor.replay()
    assert record["overall"]["counts"] == dict(
        tp=63, fp=57, fn=0, tn=6, uncertain_selected=3, uncertain_unselected=0
    )
    record["cases"]["identify_env_shebang"]["removed"][0]["score"] += 1
    changed = tmp_path / "changed.json"
    changed.write_text(json.dumps(record))
    monkeypatch.setattr(successor, "RECEIPT", changed)
    with pytest.raises(ValueError, match="receipt drift"):
        successor.replay()


def test_descriptor_audit_rejects_changed_predecessor(v8, tmp_path, monkeypatch):
    audit = import_module("scripts.evaluate_descriptor_fixtures")

    baseline = json.loads(audit.previous.RECEIPT.read_bytes())
    baseline["cases"]["classify_cached_key"]["after_sha256"] = "0" * 64
    damaged = tmp_path / "predecessor.json"
    damaged.write_text(json.dumps(baseline))
    monkeypatch.setattr(audit.previous, "RECEIPT", damaged)
    with pytest.raises(ValueError, match="changed a frozen v8 outcome"):
        audit.measure()

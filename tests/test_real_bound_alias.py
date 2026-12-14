"""Regression checks for the unmeasured isolation screen and measured ULID pair."""

import shutil
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_real_bound_alias")


def test_two_frozen_engines_and_paired_competitions(gate):
    result = gate.replay(reverse=True)
    assert result["isolated_comparison"] == "unmeasured"
    old, new = (result["engines"][k] for k in ("predecessor", "merged"))
    assert old["revision"] != new["revision"]
    assert old["reports"] == new["reports"] and len(result["reports"]) == 2
    for scope, digest in new["reports"].items():
        report = result["reports"][digest]
        rows = report["witnesses"]
        assert report["incoming_api_new"] == {"before": [], "after": []}
        for test in (gate.FOCAL, gate.BYPASS):
            assert rows[test]["score"] == 40
            assert rows[test]["kind"] == "conservative"
            assert rows[test]["path_revision"] == "both"
            hops = [report["evidence_edges"][k] for k in rows[test]["evidence_edges"]]
            assert [e["kind"] for e in hops] == ["module", "import"]
            assert all(e["before"] and e["after"] for e in hops)
        common = report["unchanged"]
        assert common["ranked_ids"][52] == gate.FOCAL
        assert common["ranked_ids"][54] == gate.BYPASS
        assert common["first"]["kind"] == "conservative"
        assert common["uncapped"]["counts"] == {
            "tp": 5,
            "fp": 184,
            "tn": 0,
            "fn": 0,
            "uncertain_selected": 3,
            "uncertain_unselected": 0,
        }
        for k in gate.budget.BUDGETS:
            row = common["budgets"][str(k)]
            assert row["picks"] == common["ranked_ids"][:k]
            assert sorted(row["missed_affected"]) == common["uncapped"]["ids"]["tp"]
            assert row["recall"]["value"] == 0
            assert row["precision"]["value"] == (None if k == 1 else 0)
        whole = report["whole_head"]
        if scope == "full":
            assert len(report["direct_tests"]) == 19
            assert whole["first"]["kind"] == "direct"
            assert whole["first"]["path_revision"] == "after"
            assert whole["uncapped"]["discovered"] == 211
            assert len(whole["budgets"]["10"]["affected_picks"]) == 8
        else:
            assert not report["direct_tests"]
            assert whole["first"] == common["first"]
            assert whole["uncapped"]["discovered"] == 199
            assert len(whole["budgets"]["10"]["affected_picks"]) == 2


@pytest.mark.parametrize(
    "name",
    [
        "PROTOCOL.md",
        "MULTI_FILE.md",
        "search.json",
        "labels.json",
        "case.json",
        "LICENSE",
        "freeze.json",
        "first-result.json",
    ],
)
def test_protected_files(gate, tmp_path, name):
    copy = shutil.copytree(gate.DATA, tmp_path / "dataset")
    with (copy / name).open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="drift"):
        gate.replay(copy)


def test_search_requires_contiguous_history_and_order(gate):
    data = gate.budget.read(gate.DATA, "search.json")
    data["searches"].reverse()
    with pytest.raises(ValueError, match="order"):
        gate.check_search(data)
    data["searches"].reverse()
    data["searches"][1]["pairs"][1]["base"] = "a" * 40
    with pytest.raises(ValueError, match="chain"):
        gate.check_search(data)


def test_no_missing_projection_labels_or_invalid_ranges(gate):
    read = gate.budget.read
    case, review = read(gate.DATA, "case.json"), read(gate.DATA, "labels.json")
    pair = gate.check_search(read(gate.DATA, "search.json"))
    license_text = (gate.DATA / "LICENSE").read_text()
    prior_only = "tests/test_api_api.py::test_api_new_calls_provider_timestamp"
    old = review["records"].pop(prior_only)
    with pytest.raises(ValueError, match="Incomplete labels"):
        gate.check_capture(case, review, pair, license_text)
    review["records"][prior_only] = old
    review["ranges"]["new"]["head"] = [51, 9999]
    with pytest.raises(ValueError, match="Invalid range"):
        gate.check_capture(case, review, pair, license_text)


def test_complete_production_projection_and_frozen_runtime(gate):
    _, records, requests = gate.inputs(gate.DATA, False)
    full, prod = requests["full"], requests["production_only"]
    assert len(records) == 213
    assert prod.base == full.base
    assert {k: v for k, v in prod.head.files.items() if k.startswith("tests/")} == {
        k: v for k, v in full.base.files.items() if k.startswith("tests/")
    }
    assert {k: v for k, v in prod.head.files.items() if k.startswith("ulid/")} == {
        k: v for k, v in full.head.files.items() if k.startswith("ulid/")
    }
    pin = gate.budget.read(gate.DATA, "freeze.json")
    pin["engines"]["predecessor"]["sources"]["src/codeimpact/local_receivers.py"]["sha256"] = (
        "0" * 64
    )
    with pytest.raises(ValueError, match="Original source drift"):
        gate.check_engines(pin)


def test_missing_revision_evidence_rejected(gate, monkeypatch):
    engine = gate.ENGINES["predecessor"][1]
    analyze = engine.analyze

    def damaged(*args, **kwargs):
        report = analyze(*args, **kwargs)
        row = next(r for r in report.recommendations if r.symbol == gate.FOCAL)
        edge = next(e for e in report.edges if e.id == row.evidence_edges[0])
        edge.before.clear()
        return report

    monkeypatch.setattr(engine, "analyze", damaged)
    with pytest.raises(ValueError, match="revision evidence"):
        gate.measure()


def test_valid_receipt_rejects_ranking_drift(gate, monkeypatch):
    saved = gate.budget.read(gate.DATA, "first-result.json")
    report = next(iter(saved["reports"].values()))
    report["unchanged"]["budgets"]["1"]["picks"] = [gate.BYPASS]
    monkeypatch.setattr(gate, "measure", lambda *args, **kwargs: saved)
    with pytest.raises(ValueError, match="Ranking drift"):
        gate.replay()

"""Budget ranking uses one unchanged universe and revision-consistent witnesses."""

import json
import shutil
from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_fixed_budget")


def test_ranking_ties_uncertainty_displacement_and_unfilled_slots(gate):
    labels = {"b": "affected", "a": "uncertain", "c": "unaffected", "missing": "affected"}
    rows = {
        "c": {"score": 70, "kind": "resolved"},
        "b": {"score": 70, "kind": "resolved"},
        "a": {"score": 70, "kind": "conservative"},
    }
    result = gate.rank_case(labels, rows)
    top = result["1"]
    assert top["combined"]["picks"] == top["combined"]["uncertain_picks"] == ["a"]
    assert top["combined"]["precision"] == gate.ratio(0, 0)
    assert top["resolved"]["picks"] == ["b"]
    assert gate.differences(top, {s: r["kind"] for s, r in rows.items()}) == {
        "fallback_added": ["a"],
        "mixed_added": [],
        "resolved_displaced": ["b"],
    }
    full = result["10"]["combined"]
    assert full["picks"] == ["a", "b", "c"] and full["unused_slots"] == 7
    assert full["missed_affected"] == ["missing"]
    assert full["precision"] == full["recall"] == gate.ratio(1, 2)
    assert gate.rank_case(labels, dict(reversed(rows.items()))) == result


@pytest.mark.parametrize("first", ["call", "fixture"])
def test_each_edge_needs_same_revision_to_count_as_resolved(gate, first):
    rec = SimpleNamespace(
        evidence_edges=["a", "b"], reason="Resolved call path", path_revision="mixed"
    )
    edges = {
        "a": SimpleNamespace(kind=first, before=[1], after=[]),
        "b": SimpleNamespace(kind="call", before=[], after=[1]),
    }
    assert gate.witness_kind(rec, edges) == "mixed"
    rec.path_revision = "both"
    with pytest.raises(ValueError, match="Witness revision"):
        gate.witness_kind(rec, edges)
    edges["a"].after = [1]
    rec.path_revision = "after"
    assert gate.witness_kind(rec, edges) == "resolved"


def test_mixed_is_only_in_combined_and_empty_recall_is_undefined(gate):
    row = {"s": {"kind": "mixed", "score": 40}}
    result = gate.rank_case({"s": "unaffected"}, row)["3"]
    assert result["combined"]["picks"] == ["s"]
    assert result["combined"]["recall"] == gate.ratio(0, 0)
    for method in ("resolved", "conservative"):
        assert result[method]["unused_slots"] == 3 and result[method]["picks"] == []


def test_pooled_budget_is_per_change_even_when_ids_collide(gate):
    cases = {}
    for cid, label in [("second", "affected"), ("first", "unaffected")]:
        labels = {"a": label, "b": "affected"}
        rows = {"a": {"kind": "resolved", "score": 70}, "b": {"kind": "conservative", "score": 40}}
        cases[cid] = {
            "unchanged_labels": labels,
            "witnesses": rows,
            "budgets": gate.rank_case(labels, rows),
        }
    result = gate.aggregate(cases)["1"]["combined"]
    assert result["picks"] == ["first/a", "second/a"]
    assert result["missed_affected"] == ["first/b", "second/b"]
    assert result["recall"] == gate.ratio(1, 3)


@pytest.mark.parametrize("damaged", ["labels.json", "first-result.json"])
def test_offline_gate_rejects_modified_receipts(gate, tmp_path, damaged):
    shutil.copytree(gate.DIRECTORY, tmp_path, dirs_exist_ok=True)
    (tmp_path / damaged).write_text("{}\n")
    with pytest.raises(ValueError, match="drift"):
        gate.replay(tmp_path)


def test_missing_label_and_direct_edit_misclassification(gate):
    data = gate.read(gate.DIRECTORY, "cli_binary_input.json")
    labels = gate.read(gate.DIRECTORY, "labels.json")["cases"][data["id"]]
    settings = gate.read(gate.DIRECTORY, "freeze.json")["settings"]
    direct = "tests/test_strip_tags.py::test_not_ut8_encoding"
    labels[direct]["direct_edit"] = False
    with pytest.raises(ValueError, match="edit status"):
        gate.validate_inputs(data, labels, settings)
    del labels[direct]
    with pytest.raises(ValueError, match="Incomplete head labels"):
        gate.validate_inputs(data, labels, settings)


def test_replay_rejects_unexpected_ranking_drift(gate, monkeypatch):
    original = gate.rank_case

    def changed(labels, rows):
        results = original(labels, rows)
        results["1"]["combined"]["unused_slots"] += 1
        return results

    monkeypatch.setattr(gate, "rank_case", changed)
    with pytest.raises(ValueError, match="result drift"):
        gate.replay()


def test_whole_replay_preserves_first_measurement_in_reverse_order(gate):
    result = gate.replay(reverse=True)
    first = json.loads((gate.DIRECTORY / "first-result.json").read_bytes())
    assert result == first
    for case in result["cases"].values():
        assert case["direct_edits"].keys().isdisjoint(case["unchanged_labels"])
        for methods in case["budgets"].values():
            for method in gate.METHODS:
                assert set(methods[method]["picks"]) <= case["unchanged_labels"].keys()

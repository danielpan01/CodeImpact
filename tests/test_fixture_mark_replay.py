"""Pin the PDM distinction between a setup request and a recommended test."""

import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_fixture_marks")


def test_pdm_marks_have_exact_revision_ranges_and_no_invented_recovery(gate):
    measured = gate.replay()
    labels = json.loads((gate.frozen.DIRECTORY / "labels.json").read_bytes())["definitions"]
    target = "src/pdm/pytest.py::venv_backends"
    edges = {e["source"]: e for e in measured["new_fixture_edges"] if e["target"] == target}
    assert edges.keys() == {s for s, label in labels.items() if label["group"] == "marked_setup"}
    for sid, edge in edges.items():
        assert edge["revision"] == "both"
        for revision, side in (("before", "base"), ("after", "head")):
            (item,) = edge[revision]
            assert item["location"]["path"] == sid.split("::")[0]
            assert item["location"]["line"] == labels[sid]["spans"][side][0] - (
                2
                if sid.endswith(("test_create_venv_in_project", "test_venv_purge_interactive"))
                else 1
            )
            assert item["target_location"] == {
                "path": "src/pdm/pytest.py",
                "line": 631,
                "end_line": 637,
            }
            assert "tests/conftest.py:20" in item["text"]
    assert measured["recommendation_delta"]["recovered_draft_affected"] == []
    assert set(edges).isdisjoint(measured["outcomes"]["whole_snapshot_selected_ids"])


def test_rejects_changed_fixture_evidence_even_when_selection_is_unchanged(gate, monkeypatch):
    measured = json.loads(gate.RECEIPT.read_bytes())
    measured["new_fixture_edges"][0]["before"][0]["location"]["line"] += 1
    monkeypatch.setattr(gate, "measure", lambda **kwargs: measured)
    with pytest.raises(ValueError, match="evidence or outcome drift"):
        gate.replay()

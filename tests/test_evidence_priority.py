"""Evidence choice is a frozen offline comparison, including null results."""

from importlib import import_module
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_evidence_priority")


def test_frozen_reader_and_independent_fallback(gate):
    expected = gate.pinned(gate.DATA, "first-result.json", gate.FIRST)
    req, opts, records, trace = gate.inputs(reverse=True)
    reader = trace["reader"]
    actual = gate.measure_case(req, opts, records, [reader], trace=trace)
    assert actual == expected["webcolors"]
    a = actual["paths"][reader]["specific"]
    b = actual["paths"][reader]["fallback"]
    assert (a["score"], b["score"]) == (85, 40)
    assert a["path_revision"] == b["path_revision"] == "both"
    assert [actual["edges"][e]["kind"] for e in b["evidence_edges"]] == ["module", "import"]
    assert actual["witnesses"][reader]["evidence_edges"] == a["evidence_edges"]
    assert actual["unchanged"] == actual["whole_head"]
    view = actual["unchanged"]
    assert view["ranks"][reader] == [2, 30]
    assert view["first_changed_cutoff"] == 2
    assert view["affected_lost_to_unaffected"] == []
    assert view["score_floor_matches"] == "published"
    assert view["changes"]["4"]["entered"] == {trace["bypass"]: "unaffected"}
    assert len(view["budgets"]["10"]["published"]["affected_picks"]) == 7
    assert len(view["budgets"]["10"]["diagnostic"]["affected_picks"]) == 6
    for key, first in [("anytree", 41), ("traitlets", None)]:
        control = expected[key]["unchanged"]
        assert control["first_changed_cutoff"] == first
        assert not control["affected_lost_to_unaffected"]


def test_labelled_loss_tie_and_uncertainty(gate):
    labels = {"a": "unaffected", "b": "affected", "c": "uncertain", "d": "affected"}
    scores = {"a": 50, "b": 49, "c": 48}
    # An equal score still puts a first by stable ID. Only a higher score restores b.
    tied = gate.compare(labels, scores, {"b": 50}, set())
    assert tied["changes"] == {}
    changed = gate.compare(labels, scores, {"b": 51}, set())
    assert changed["affected_lost_to_unaffected"] == [1]
    assert changed["changes"]["1"]["displaced"] == {"a": "unaffected"}
    assert scores["b"] == 49 and changed["published"] == list("abc")
    ten = changed["budgets"]["10"]["diagnostic"]
    assert ten["precision"] == ten["recall"] == dict(numerator=1, denominator=2, value=0.5)
    assert ten["missed_affected"] == ["d"] and ten["uncertain_picks"] == ["c"]
    assert ten["unused_slots"] == 7
    with pytest.raises(ValueError, match="focal"):
        gate.compare(labels, scores, {"d": 70}, set())


@pytest.mark.parametrize("other", ["uncertain", "affected"])
def test_other_exchanges_are_not_false_positives(gate, other):
    result = gate.compare({"a": other, "b": "affected"}, {"a": 50, "b": 41}, {"b": 51}, {"a"})
    assert result["changes"]["1"]["direct_edits"] == ["a"]
    assert not result["affected_lost_to_unaffected"]


def test_require_complete_revision_and_distinct_fan_in(gate):
    edge = SimpleNamespace(
        id="a", source="reader", target="file", kind="module", before=[1], after=[]
    )
    tail = SimpleNamespace(id="b", source="file", target="lib", kind="import", before=[], after=[1])
    with pytest.raises(ValueError, match="revision"):
        gate.score_path([edge, tail], {"file"}, resolved=False, revision="both")
    tail.before = [1]
    row = gate.score_path([edge, tail], ["file", "file"], resolved=False, revision="before")
    assert row["score"] == 31
    with pytest.raises(ValueError, match="kind"):
        gate.score_path([edge, tail], {"file"}, resolved=True, revision="before")
    with pytest.raises(ValueError, match="Disconnected"):
        gate.score_path([tail, edge], {"file"}, resolved=False, revision="before")


def test_source_and_history_drift(gate):
    req, _, _, trace = gate.inputs()
    path = trace["reader"].split("::")[0]
    req.base.files[path] = req.base.files[path].replace("webcolors.IntegerRGB", "tuple")
    with pytest.raises(ValueError, match="Independent read drift"):
        gate.verify_trace(req, trace)
    ledger = gate.budget.read(gate.DATA, "search.json")
    ledger["screened"]["pairs"].pop(1)
    with pytest.raises(ValueError, match="Search order"):
        gate.check_search(ledger, gate.budget.read(gate.DATA, "case.json"), None)


def test_report_drift(gate, monkeypatch):
    monkeypatch.setattr(gate, "measure", lambda **kwargs: {"webcolors": {}})
    with pytest.raises(ValueError, match="priority drift"):
        gate.replay()

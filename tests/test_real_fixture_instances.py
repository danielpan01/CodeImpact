"""The Cacheout comparison must not credit a module path as method resolution."""

import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_real_fixture_instances")


def test_reversed_replay_identifies_the_fallback_and_bypass(gate):
    result = gate.replay(reverse=True)
    assert not result["direct_edits"]
    old, new = (result["engines"][key] for key in ("predecessor", "merged"))
    assert old == new
    assert new["ranks"] == {gate.POSITIVE: 3, gate.SIBLING: None}
    assert new["first"]["symbol"] == "tests/test_cache.py::test_cache_clear"
    assert gate.SIBLING not in new["witnesses"]
    row = new["witnesses"][gate.POSITIVE]
    assert (row["score"], row["kind"], row["path_revision"]) == (30, "conservative", "both")
    path = [new["evidence_edges"][eid] for eid in row["evidence_edges"]]
    assert [e["kind"] for e in path] == ["module", "import", "import"]
    for side in ("before", "after"):
        assert [e[side][0]["location"]["line"] for e in path] == [256, 7, 5]
        assert new["method_entry"][side] == {
            "source_line": 290,
            "target_range": [317, 326],
            "call_evidence": [],
        }
    for k in gate.budget.BUDGETS:
        view = new["budgets"][str(k)]
        assert view["picks"] == new["ranked_ids"][:k]
        assert view["precision"] == gate.budget.ratio(k, k)
        assert view["recall"] == gate.budget.ratio(k, 11)
        assert result["changes"][str(k)] == {"entered": [], "displaced": []}
    assert new["budgets"]["10"]["missed_affected"] == [
        "tests/test_fifo.py::test_fifo_does_not_override_cache_class"
    ]


@pytest.mark.parametrize("filename", ["case.json", "labels.json", "search.json", "LICENSE.rst"])
def test_pinned_input_tampering(gate, tmp_path, monkeypatch, filename):
    freeze = gate.budget.read(gate.DATA, "freeze.json")
    for name in ("freeze.json", *freeze["inputs"]):
        (tmp_path / name).write_bytes((gate.DATA / name).read_bytes())
    (tmp_path / filename).write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Input drift"):
        gate.inputs()


def test_missing_label_and_invalid_edit_flag(gate):
    case = gate.budget.read(gate.DATA, "case.json")
    records = gate.budget.read(gate.DATA, "labels.json")["records"]
    settings = gate.budget.read(gate.DATA, "freeze.json")["settings"]
    records[gate.POSITIVE]["direct_edit"] = True
    with pytest.raises(ValueError, match="Invalid source label"):
        gate.budget.validate_inputs(case, records, settings)
    del records[gate.POSITIVE]
    with pytest.raises(ValueError, match="Incomplete head labels"):
        gate.budget.validate_inputs(case, records, settings)


def test_search_cannot_skip_or_continue_past_a_candidate(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    ledger["pairs"][23]["reason"] = "Selected. Earlier candidate"
    with pytest.raises(ValueError, match="stopping rule"):
        gate.check_search(ledger)
    ledger["pairs"][23]["reason"] = "No bypass"
    ledger["pairs"][2]["head"] = ledger["start"]
    with pytest.raises(ValueError, match="Search order"):
        gate.check_search(ledger)


def test_wrong_engine_identity(gate):
    pins = gate.budget.read(gate.DATA, "freeze.json")
    pins["engines"]["merged"]["entry"] = pins["engines"]["predecessor"]["entry"]
    with pytest.raises(ValueError, match="Engine identity drift"):
        gate.check_engines(pins)


def test_one_sided_module_evidence_is_rejected(gate, monkeypatch):
    request, settings, _ = gate.inputs()
    engine = gate.ENGINES["merged"][1]
    report = engine.analyze(request, **settings)
    edge = next(e for e in report.edges if e.source == gate.POSITIVE and e.kind == "module")
    edge.before.clear()
    monkeypatch.setattr(engine, "analyze", lambda *args, **kwargs: report)
    with pytest.raises(ValueError, match="revision evidence differs"):
        gate.ulid.capture(engine, request, settings)


def test_call_ranges_and_sibling_cannot_borrow_evidence(gate):
    request, _, _ = gate.inputs()
    edge = dict(
        source=gate.POSITIVE,
        target=gate.METHOD,
        kind="call",
        before=[],
        after=[
            dict(
                location=dict(path=gate.CLIENT, line=292, end_line=292),
                target_location=dict(path=gate.OWNER, line=317, end_line=326),
            )
        ],
    )
    with pytest.raises(ValueError, match="Method entry evidence"):
        gate.method_entry(request, {"call": edge})
    edge["source"] = gate.SIBLING
    with pytest.raises(ValueError, match="Unexpected sibling"):
        gate.method_entry(request, {"call": edge})


def test_drift_in_actual_ranking(gate, monkeypatch):
    capture = gate.ulid.capture

    def corrupt(*args):
        report, graph = capture(*args)
        graph["witnesses"][gate.POSITIVE]["score"] += 1
        return report, graph

    monkeypatch.setattr(gate.ulid, "capture", corrupt)
    with pytest.raises(ValueError, match="measurement drift"):
        gate.replay()


def test_replaced_result_pin(gate, monkeypatch, tmp_path):
    (tmp_path / "first-result.json").write_text(json.dumps({}))
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()

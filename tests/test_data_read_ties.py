"""The diagnostic explains the existing order without changing it."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_data_read_ties")


def test_frozen_cross_case_audit(gate):
    result = gate.replay(reverse=True)
    cases = result["cases"]
    assert list(cases) == [
        "trendspyg",
        "multidict",
        "ulid_full",
        "ulid_production_only",
        "sqlparse",
        "pyproject_hooks",
    ]
    assert result["primary_import_tie_losses"] == {
        "trendspyg": {k: [gate.trend.READER] for k in ("1", "3", "5")}
    }
    assert not result["recurs"]
    trend = cases["trendspyg"]
    reader = trend["views"]["unchanged"]["affected"][gate.trend.READER]
    assert reader["rank"] == 9 and reader["rank_without_incidental"] == 1
    assert len(reader["incidental"]) == 16 and len(reader["incidental_ahead"]) == 8
    assert reader["incidental_ahead"][0] == gate.trend.BYPASS
    for name, rank in (
        ("trendspyg", 9),
        ("multidict", 1),
        ("ulid_full", 5),
        ("ulid_production_only", 5),
    ):
        case = cases[name]
        (sid,) = case["read_edges"]
        assert case["views"]["unchanged"]["affected"][sid]["rank"] == rank
        assert case["evidence_edges"][case["read_edges"][sid]]["revision"] == "both"
    full = cases["ulid_full"]["views"]["whole_head"]
    assert full["affected"][gate.providers.READER]["higher"] == 23
    assert len(cases["ulid_full"]["direct_spans"]) == 19
    sql = cases["sqlparse"]
    assert len(sql["read_edges"]) == 14
    assert all(
        sql["evidence_edges"][eid]["revision"] == "after" for eid in sql["read_edges"].values()
    )
    assert len(sql["views"]["unchanged"]["budgets"]["10"]["fallback_only_misses"]) == 5
    hooks = cases["pyproject_hooks"]["views"]["unchanged"]
    assert sum(r["evidence"] == "absent" for r in hooks["affected"].values()) == 8
    assert hooks["budgets"]["10"]["recall"]["denominator"] == 21


def test_only_verified_same_target_imports_can_cost_a_slot(gate):
    rows = {}
    edges = {}
    labels = {}
    for sid, kind, score, target, label in (
        ("z", "module", 50, "pkg", "affected"),
        ("a", "import", 50, "pkg", "unaffected"),
        ("b", "import", 50, "other", "unaffected"),
        ("c", "import", 50, "pkg", "uncertain"),
        ("d", "module", 50, "pkg", "unreviewed"),
        ("e", "call", 84, "fn", "affected"),
    ):
        rows[sid] = {
            "kind": "resolved" if kind == "call" else "conservative",
            "score": score,
            "evidence_edges": [sid],
        }
        edges[sid] = {"kind": kind, "target": target}
        labels[sid] = label
    graph = {"witnesses": rows, "evidence_edges": edges}
    view = gate.ranking(labels, graph, {"z": "z"}, {"a", "b"})
    assert view["ranked_ids"] == list("eabcdz")
    detail = view["affected"]["z"]
    assert detail["incidental_ahead"] == ["a"] and detail["rank_without_incidental"] == 5
    assert detail["equal_import_targets"] == {"a": "pkg", "b": "other", "c": "pkg"}
    assert view["budgets"]["1"]["miss_causes"] == {"z": "higher_scores"}
    assert view["budgets"]["3"]["miss_causes"] == {"z": "other_equal_scores"}
    k = view["budgets"]["5"]
    assert k["miss_causes"] == {"z": "incidental_import_tie"}
    assert k["precision"]["denominator"] == 3 and k["recall"]["denominator"] == 2
    assert k["uncertain_picks"] == ["c"] and k["unreviewed_picks"] == ["d"]
    assert view["budgets"]["10"]["unused_slots"] == 4
    with pytest.raises(ValueError, match="bypass label"):
        gate.ranking(labels, graph, {"z": "z"}, {"c"})


def test_unselected_and_fallback_only_are_distinct(gate):
    graph = {
        "witnesses": {
            "a": {"kind": "conservative", "score": 50},
            "b": {"kind": "conservative", "score": 50},
        }
    }
    view = gate.ranking({"a": "uncertain", "b": "affected", "c": "affected"}, graph, {}, set())
    first = view["budgets"]["1"]
    assert first["miss_causes"] == {"b": "other_equal_scores", "c": "no_recommendation"}
    assert first["fallback_only_misses"] == ["b"]
    assert first["precision"]["value"] is None
    assert first["recall"]["denominator"] == 2
    empty = gate.ranking({"a": "uncertain"}, graph, {}, set())
    assert empty["budgets"]["1"]["recall"]["value"] is None


@pytest.mark.parametrize("fault", ["before", "after", "direction", "revision", "digest"])
def test_report_drift_and_corrupt_typed_sites_fail(gate, monkeypatch, fault):
    tests = "def test_name():\n    from pkg import value\n    assert value\n"
    req = AnalysisRequest(
        base={"files": {"pkg.py": "value=1", "test_a.py": tests}},
        head={"files": {"pkg.py": "value=2", "test_a.py": tests}},
    )
    report = gate.analyzer.analyze(req)
    (rec,) = report.recommendations
    case = gate.Case(
        "synthetic",
        req,
        gate.budget.read(gate.budget.DIRECTORY, "freeze.json")["settings"],
        {rec.symbol: "unaffected"},
        gate.budget.stable_digest(report),
    )
    edge = next(e for e in report.edges if e.id == rec.evidence_edges[0])
    if fault in ("before", "after"):
        getattr(edge, fault)[0].location.line += 1
    elif fault == "direction":
        rec.evidence_path.reverse()
    elif fault == "revision":
        rec.path_revision = "after"
    else:
        case.digest = "0" * 64
    monkeypatch.setattr(gate.analyzer, "analyze", lambda *args, **kwargs: report)
    with pytest.raises(
        ValueError,
        match="Historical report drift" if fault == "digest" else "Invalid analyzer report",
    ):
        gate.audit(case)


def test_receipt_tampering_fails_before_measurement(gate, tmp_path, monkeypatch):
    (tmp_path / "first-result.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()


def test_same_counts_different_picks_fail(gate, monkeypatch, tmp_path):
    picks = ["a", "b", "c"]
    view = {"budgets": {"3": {"picks": picks}}}
    case = {"report_sha256": "0" * 64, "views": {"unchanged": view}}
    report = {"cases": {"example": case}}
    path = tmp_path / "first-result.json"
    path.write_bytes(gate.serialize(gate.receipt(report)))
    monkeypatch.setattr(gate, "DATA", tmp_path)
    monkeypatch.setattr(gate, "FIRST", gate.budget.file_hash(path))
    monkeypatch.setattr(gate, "measure", lambda **kwargs: report)
    assert gate.replay() == report
    picks.reverse()
    with pytest.raises(ValueError, match="audit drift"):
        gate.replay()

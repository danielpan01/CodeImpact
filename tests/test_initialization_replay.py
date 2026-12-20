"""Preserve both baselines, all draft positives and the unsuccessful validation search."""

import ast
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_initialization_impact")


def test_successor_against_both_references(gate):
    result = gate.replay(reverse=True)
    assert len(result["cases"]) == 134
    assert result["decision"]["new_fresh_removals"] == {}
    assert result["decision"]["promotion_supported"] is False
    for comparison in result["decision"]["comparisons"].values():
        assert not comparison["preservation_failures"] and not comparison["resource_failures"]
    cases = result["cases"]
    full = cases["humanize_private"]
    scopes = full["vs_previous"]
    assert len(scopes["retained"]) == 43 and not scopes["removed"]
    assert [scopes["retained"].index(sid) + 1 for sid in sorted(scopes["replacements"])] == [38, 39]
    assert len(full["vs_shipped"]["replacements"]) == 3
    for key in ("vs_shipped", "vs_previous"):
        row = full[key]
        for engine, expected in (("baseline", [0, 0, 1, 2]), ("candidate", [0, 1, 2, 3])):
            table = row["whole_head"][engine]["budgets"]
            assert [len(table[str(k)]["affected_picks"]) for k in gate.budget.BUDGETS] == expected
        assert row["whole_head"]["candidate"]["uncapped"]["tp"] == 12
        assert all(not case[key]["lost_protected"] for case in cases.values())
    assert len(cases["init_guard"]["vs_previous"]["removed"]) == 4
    assert len(cases["init_companions"]["vs_previous"]["retained"]) == 43
    assert not cases["init_companions"]["vs_previous"]["replacements"]
    for sid, info in full["proof"].items():
        assert info["before"]["line"] == 7 and info["after"]["line"] == 8
        for side in ("before", "after"):
            for item in ("imports", "verified_edges", "postponed_dependencies"):
                assert all(full["evidence_edges"][e][side] for e in info[side][item])
        assert full["witnesses"][sid]["kind"] == "conservative"


def test_no_credit_for_a_prior_removal_or_lost_slot(gate):
    q, labels = gate.examples()["inert"]
    group = gate.compare(
        q, gate.validation.settings(), "fresh", gate.audit.source_records(q, labels), None
    )
    assert gate.release({"example": group}, {})["promotion_supported"]
    group["vs_previous"]["removed"] = []
    assert not gate.release({"example": group}, {})["promotion_supported"]
    group["vs_previous"]["removed"] = list(labels)
    group["vs_shipped"]["whole_head"]["lost_affected_slots"] = [1]
    assert not gate.release({"example": group}, {})["promotion_supported"]


def test_screen_and_search_integrity(gate):
    for name, kind in [("inert", "guard"), ("reverse", "guard"), ("state_only", "state")]:
        q, _ = gate.examples()[name]
        path = "labels.py"
        item = gate.validation.search.delta(
            path, ast.parse(q.base.files[path]), ast.parse(q.head.files[path])
        )
        assert item["kind"] == kind and item["functions"] == ["read"]
    ledger = gate.budget.read(gate.DATA, "search.json")
    ledger["repositories"][0]["pairs"][0]["screen"] = {"kind": "guard"}
    with pytest.raises(ValueError, match="Unreviewed lead"):
        gate.validation.verify(ledger)


def test_cost_and_one_analysis(gate, monkeypatch):
    trials = gate.budget.read(gate.DATA, "resources.json")["cases"]
    for row in trials["humanize_private"]["samples"]["candidate"]:
        row["ns"] *= 2
    trials["traitlets"]["samples"]["candidate"][0]["peak"] += 40 * 2**20
    assert all(not group["passed"] for group in gate.assess(trials).values())
    original = gate.analyzer.analyze
    calls = []

    def count(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(gate.analyzer, "analyze", count)
    pair, _ = gate.examples()["inert"]
    assert not gate.candidate.analyze(pair).recommendations
    for snapshot in (pair.base, pair.head):
        snapshot.files.update({f"extra{i}.py": "" for i in range(17)})
    monkeypatch.setattr(gate.candidate, "examine", lambda *args: pytest.fail("missed size bound"))
    assert gate.candidate.analyze(pair).recommendations
    assert len(calls) == 2

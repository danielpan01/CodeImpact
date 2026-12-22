"""Audit the offline transfer decision and every displaced budget slot."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_returned_wrappers")


def test_source_search_stop(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    assert gate.validation.verify(ledger)["id"] == "backoff_giveup"
    assert len(ledger["reviewed"]) == 4 and ledger["unreviewed_leads"] == 12
    ledger["reviewed"][0]["decision"] = "eligible"
    with pytest.raises(ValueError, match="stop drift"):
        gate.validation.verify(ledger)


def test_wrapper_caps(gate):
    groups = gate.budget.read(gate.DATA, "resources.json")["cases"]
    groups["cachetools_locked"]["samples"]["candidate"][0]["peak"] += 13 * 2**20
    for name in ("traitlets", "humanize_private"):
        for row in groups[name]["samples"]["candidate"]:
            row["ns"] *= 2
    assert not any(r["passed"] for r in gate.assess(groups).values())


def test_returned_wrapper_replay(gate):
    result = gate.replay(reverse=True)
    cases, decision = result["cases"], result["decision"]
    assert len(cases) == 192
    assert not decision["promotion_supported"]
    assert decision["fresh_gains"] == {"backoff_giveup": {"added": [], "budgets": []}}
    for checks in decision["comparisons"].values():
        assert not any(checks.values())
    assert (
        cases["humanize_private"]["report_sha256"]["candidate"]
        == (cases["humanize_private"]["report_sha256"]["previous"])
    )
    fresh = cases["backoff_giveup"]
    assert not fresh["proof"] and len(set(fresh["report_sha256"].values())) == 1
    assert len(fresh["direct"]) == 2
    locked = cases["cachetools_locked"]
    assert locked["population"] == "regression"
    wrappers = "tests/test_wrapper.py::"
    winners = [
        wrappers + "CacheWrapperTest.test_zero_size_cache_decorator_lock",
        wrappers + "DecoratorTestMixin.test_decorator_lock",
    ]
    assert set(locked["proof"]) == set(winners)
    func = "tests/test_func.py::DecoratorTestMixin.test_decorator"
    method = "tests/test_method.py::CachedMethodTest.test_locked_"
    exits = {
        "1": [func],
        "3": [func + "_clear", func + "_nocache"],
        "5": [func + "_typed", func + "_unbound"],
        "10": [method + "nocache", method + "nospace"],
    }
    for ref in ("vs_previous", "vs_shipped"):
        assert not any(c[ref]["lost_protected"] for c in cases.values())
        assert locked[ref]["removed"] == locked[ref]["added"] == []
        for pool in gate.audit.POOLS:
            scope = locked[ref][pool]
            assert scope["candidate"]["ranked_ids"][:2] == winners
            assert [scope["baseline"]["ranked_ids"].index(s) + 1 for s in winners] == [18, 20]
            for k, displaced in exits.items():
                assert scope["displacements"][k] == {
                    "entered": winners[: int(k)],
                    "exited": displaced,
                }
            for key, expected in (("baseline", [1, 3, 5, 8]), ("candidate", [1, 3, 5, 9])):
                group = scope[key]
                assert group["uncapped"]["tp"] == 10
                assert [len(group["budgets"][k]["affected_picks"]) for k in exits] == expected
            holdout = fresh[ref][pool]["both"]
            assert holdout["uncapped"]["tp"] == (32 if pool == "whole_head" else 30)
            assert all(len(holdout["budgets"][k]["affected_picks"]) == int(k) for k in exits)

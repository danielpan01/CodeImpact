"""Replay the frozen source review, timing gates and two comparisons."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_retry_wrappers")


def test_search_stops_on_first_eligible(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    assert gate.validation.verify(ledger)["id"] == "backoff_limits"
    assert ledger["unreviewed_leads"] == 8
    ledger["reviewed"][1]["head"] = "0" * 40
    with pytest.raises(ValueError, match="stop drift"):
        gate.validation.verify(ledger)


def test_resource_limits(gate):
    data = gate.budget.read(gate.DATA, "resources.json")["cases"]
    data["traitlets"]["samples"]["candidate"][0]["peak"] += 25 * 2**20
    for name in ("backoff_giveup", "cachetools_locked"):
        for row in data[name]["samples"]["candidate"]:
            row["ns"] *= 2
    assert not any(row["passed"] for row in gate.assess(data).values())


def test_retry_receipt(gate):
    report = gate.replay(reverse=True)
    cases = report["cases"]
    assert len(cases) == 218
    decision = report["decision"]
    assert not decision["promotion_supported"]
    assert decision["fresh_gains"] == {"backoff_limits": {"added": [], "budgets": []}}
    for checks in decision["comparisons"].values():
        assert not any(checks.values())
    for key in ("cachetools_locked", "humanize_private"):
        hashes = cases[key]["report_sha256"]
        assert hashes["previous"] == hashes["candidate"] != hashes["shipped"]
    full = cases["backoff_giveup"]
    fresh = cases["backoff_limits"]
    assert len(set(fresh["report_sha256"].values())) == 1
    assert full["population"] == "regression" and fresh["population"] == "fresh"
    assert len(full["proof"]) == 6 and len(full["witnesses"]) == 50
    for suffix, write in [("", 118), ("_async", 162)]:
        sid = f"tests/test_backoff{suffix}.py::test_on_exception_max_tries"
        proof = full["proof"][sid]
        assert proof["before"]["executed"] == [[write, write]]
        assert proof["after"]["executed"] == [[write, write], [write + 1, write + 1]]
    for ref in ("vs_shipped", "vs_previous"):
        assert cases["retry-setup"][ref]["added"] == ["test_attempt.py::test_attempt"]
        assert not any(c[ref]["lost_protected"] for c in cases.values())
        assert set(full[ref]["replacements"]) == set(full["proof"])
        for pool in gate.audit.POOLS:
            x = full[ref][pool]
            offset = 0 if pool == "whole_head" else 2
            for arm, ranks in (("baseline", [14, 36]), ("candidate", [7, 8])):
                ranked = x[arm]["ranked_ids"]
                assert [
                    i + 1
                    for i, s in enumerate(ranked)
                    if s.endswith("::test_on_exception_max_tries")
                ] == [i - offset for i in ranks]
                assert x[arm]["uncapped"]["tp"] == 32 - offset
                assert all(len(v["affected_picks"]) == int(k) for k, v in x[arm]["budgets"].items())
            assert fresh[ref][pool]["both"]["uncapped"]["tp"] == 50
            for moves in x["displacements"].values():
                assert all(
                    full[ref]["labels"][s] == "affected" for s in moves["exited"] + moves["entered"]
                )

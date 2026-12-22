"""Replay the frozen source review, timing gates and two comparisons."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_retry_cells")


def test_search_stops_on_first_eligible(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    assert gate.validation.verify(ledger)["id"] == "riprova_timeout"
    assert ledger["unreviewed_leads"] == 51
    ledger["reviewed"][0]["head"] = "0" * 40
    with pytest.raises(ValueError, match="stop drift"):
        gate.validation.verify(ledger)


def test_resource_limits(gate):
    data = gate.budget.read(gate.DATA, "resources.json")["cases"]
    data["traitlets"]["samples"]["candidate"][0]["peak"] += 25 * 2**20
    for name in ("backoff_limits", "backoff_giveup"):
        for row in data[name]["samples"]["candidate"]:
            row["ns"] *= 2
    assert not any(row["passed"] for row in gate.assess(data).values())


def test_cell_receipt(gate):
    report = gate.replay(reverse=True)
    cases = report["cases"]
    assert len(cases) == 242
    decision = report["decision"]
    assert not decision["promotion_supported"]
    assert decision["fresh_gains"] == {"riprova_timeout": {"added": [], "budgets": []}}
    for checks in decision["comparisons"].values():
        assert not any(checks.values())
    for key in ("cachetools_locked", "humanize_private", "backoff_giveup"):
        hashes = cases[key]["report_sha256"]
        assert hashes["previous"] == hashes["candidate"] != hashes["shipped"]
    full = cases["backoff_limits"]
    fresh = cases["riprova_timeout"]
    assert full["population"] == "regression" and fresh["population"] == "fresh"
    assert len(set(fresh["report_sha256"].values())) == 1
    assert len(full["proof"]) == len(full["bypasses"]) == 2
    for ref in ("vs_shipped", "vs_previous"):
        assert all(not case[ref]["lost_protected"] for case in cases.values())
        assert set(full[ref]["replacements"]) == set(full["proof"])
        for pool in gate.audit.POOLS:
            x = full[ref][pool]
            for arm, positions in (("baseline", [27, 36]), ("candidate", [1, 2])):
                ranked = x[arm]["ranked_ids"]
                assert [i + 1 for i, s in enumerate(ranked) if s in full["proof"]] == positions
                assert x[arm]["uncapped"]["tp"] == 50
                for k, row in x[arm]["budgets"].items():
                    assert len(row["affected_picks"]) == int(k)
                    assert len(row["missed_affected"]) == 50 - int(k)
            scores = fresh[ref][pool]["both"]["budgets"]
            assert [len(scores[str(k)]["affected_picks"]) for k in (1, 3, 5, 10)] == [0, 2, 2, 6]
            for k, move in x["displacements"].items():
                assert set(move["entered"]) <= full["proof"].keys()
                assert len(move["exited"]) == min(2, int(k))
                assert all(full[ref]["labels"][sid] == "affected" for sid in move["exited"])

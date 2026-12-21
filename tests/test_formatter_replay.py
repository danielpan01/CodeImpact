"""Release, audit and integrity requirements for the offline successor."""

from copy import deepcopy
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_formatter_exports")


def test_declare_and_verify_first_lead(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    result = gate.validation.verify(ledger)
    assert result["id"] == "cachetools_locked" and ledger["unreviewed_leads"] == 44
    ledger["reviewed"][0]["head"] = "0" * 40
    with pytest.raises(ValueError, match="stop drift"):
        gate.validation.verify(ledger)


def test_both_references_and_no_losses(gate):
    labels = {"hit": "affected", "miss": "unaffected", "unknown": "uncertain"}
    before = {"miss": {}, "hit": {}, "unknown": {}}
    after = {"hit": {}, "miss": {}, "unknown": {}}

    def compare(old):
        return gate.previous.comparison(old, after, labels, set(), "fresh")

    ref = compare(before)
    item = {"population": "fresh", "vs_previous": deepcopy(ref), "vs_shipped": ref}
    data = {"case": item}
    assert gate.release(data, {})["promotion_supported"]
    assert not gate.release(data, {"trial": {"passed": False}})["promotion_supported"]
    item["vs_previous"] = compare(after)
    assert not gate.release(data, {})["promotion_supported"]
    item["vs_previous"] = deepcopy(ref)
    item["vs_previous"]["lost_protected"] = ["unknown"]
    assert not gate.release(data, {})["promotion_supported"]
    item["vs_previous"] = deepcopy(ref)
    ref["whole_head"]["lost_affected_slots"] = [5]
    assert not gate.release(data, {})["promotion_supported"]
    item["population"] = "regression"
    ref["whole_head"]["lost_affected_slots"] = []
    assert not gate.release(data, {})["promotion_supported"]


def test_timing_and_peak_caps(gate):
    data = gate.budget.read(gate.DATA, "resources.json")["cases"]
    for row in data["humanize_private"]["samples"]["candidate"]:
        row["ns"] *= 2
    data["traitlets"]["samples"]["candidate"][0]["peak"] += 40 * 2**20
    assert all(not r["passed"] for r in gate.assess(data).values())


def test_frozen_successor(gate):
    report = gate.replay(reverse=True)
    cases = report["cases"]
    assert len(cases) == 157
    assert not report["decision"]["promotion_supported"]
    assert report["decision"]["fresh_gains"] == {"cachetools_locked": {"added": [], "budgets": []}}
    for checks in report["decision"]["comparisons"].values():
        assert not any(checks.values())
    full = cases["humanize_private"]
    assert len(full["proof"]) == 2
    for row in full["proof"].values():
        assert row["before"]["operation"]["binding"] == [6, 6]
        assert row["after"]["operation"]["binding"] == [168, 168]
        assert row["before"]["operation"]["site"] == [169, 169]
        assert row["after"]["operation"]["site"] == [171, 171]
    fresh = cases["cachetools_locked"]
    assert len(set(fresh["report_sha256"].values())) == 1 and not fresh["proof"]
    for key, expected in [("vs_shipped", [0, 0, 1, 2]), ("vs_previous", [0, 1, 2, 3])]:
        for pool in gate.audit.POOLS:
            for arm, counts in (("baseline", expected), ("candidate", [1, 2, 2, 3])):
                group = full[key][pool][arm]
                assert [
                    len(group["budgets"][str(k)]["affected_picks"]) for k in gate.budget.BUDGETS
                ] == counts
                assert group["uncapped"]["tp"] == 12
            row = fresh[key][pool]["both"]
            assert [len(row["budgets"][str(k)]["affected_picks"]) for k in gate.budget.BUDGETS] == [
                1,
                3,
                5,
                8,
            ]
            assert row["uncapped"]["tp"] == 10 and len(row["ranked_ids"]) == 22
        assert not any(c[key]["lost_protected"] for c in cases.values())
    assert not cases["init_guard"]["proof"] and not cases["humanize_annotation"]["proof"]

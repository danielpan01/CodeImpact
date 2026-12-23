"""The offline gate retains the null search and compares both references."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_retry_policy")


def test_exclusions(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    assert gate.validation.verify(ledger) == dict(projects=16, pairs=142, reviewed=5, eligible=0)
    ledger["reviewed"][0]["head"] = "0" * 40
    with pytest.raises(ValueError, match="Exclusion"):
        gate.validation.verify(ledger)


def test_resource_gates(gate):
    costs = gate.budget.read(gate.DATA, "resources.json")["cases"]
    costs["traitlets"]["samples"]["candidate"][0]["peak"] += 30 * 2**20
    for key in ("aioretry_policy", "riprova_timeout"):
        for sample in costs[key]["samples"]["candidate"]:
            sample["ns"] *= 2
    assert not any(row["passed"] for row in gate.assess(costs).values())


def test_wrong_operation(gate):
    c = import_module("scripts.policy_controls")
    pair, _ = c.examples()["tuple"]
    engine = gate.Experiment()
    engine.analyze(pair)
    row = engine.proof[c.TEST]["after"]
    gate.operations(pair.head, row)
    row["operations"]["inspect"] = [125, 125]
    with pytest.raises(ValueError):
        gate.operations(pair.head, row)


def test_policy_receipt(gate):
    report = gate.replay(reverse=True)
    cases = report["cases"]
    assert len(cases) == 281
    assert report["search"]["eligible"] == 0
    assert not report["decision"]["promotion_supported"]
    assert not report["decision"]["fresh_gains"]
    assert not any(case["population"] == "fresh" for case in cases.values())
    for checks in report["decision"]["comparisons"].values():
        assert not any(checks.values())
    for key in ("riprova_timeout", "humanize_private", "cachetools_locked", "backoff_limits"):
        hashes = cases[key]["report_sha256"]
        assert hashes["candidate"] == hashes["previous"] != hashes["shipped"]
    case = cases["aioretry_policy"]
    prefix = "test/test_aioretry.py::test_"
    assert set(case["proof"]) == {prefix + "abandon", prefix + "retry_policy_raises"}
    assert set(case["bypasses"]) == {prefix + "success", prefix + "error_usage"}
    for ref in ("vs_shipped", "vs_previous"):
        assert all(not c[ref]["lost_protected"] for c in cases.values())
        diff = case[ref]
        assert not diff["added"] and not diff["removed"]
        assert set(diff["replacements"]) == set(case["proof"])
        for pool in ("whole_head", "unchanged"):
            d = diff[pool]
            for arm, expected in [
                ("baseline", [1, 3, 5, 8] if pool == "whole_head" else [1, 3, 4, 7]),
                ("candidate", [1, 3, 5, 8] if pool == "whole_head" else [1, 3, 5, 7]),
            ]:
                assert [
                    len(d[arm]["budgets"][str(k)]["affected_picks"]) for k in (1, 3, 5, 10)
                ] == expected
        assert diff["whole_head"]["candidate"]["ranked_ids"][0] == prefix + "simple"
        pool = diff["unchanged"]
        assert pool["baseline"]["ranked_ids"][4] == prefix + "error_usage"
        assert pool["candidate"]["ranked_ids"][1] == prefix + "retry_policy_raises"
        assert pool["candidate"]["ranked_ids"][4] == prefix + "error_normal_before_retry"
        assert pool["displacements"]["5"] == dict(
            entered=[prefix + "retry_policy_raises"], exited=[prefix + "error_usage"]
        )

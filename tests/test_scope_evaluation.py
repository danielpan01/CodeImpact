import copy
from pathlib import Path

import pytest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import benchmark_scope, scope_metrics

    return scope_metrics, benchmark_scope


def fixture(metrics):
    return dict(
        population="fresh",
        labels=dict(a="affected", b="unaffected", c="uncertain", d="unclassified", e="affected"),
        direct=["e"],
        orders={k: list("ebacd") for k in metrics.ARMS},
        weaker=[],
    )


def test_gain_requires_same_pool_and_all_references(api):
    metrics, _ = api
    row = fixture(metrics)
    row["orders"]["combined"] = list("eacd")
    result = metrics.decision({"x": row}, True)
    assert result["eligible"] and result["precision_wins"]
    assert len(result["fresh_gains"]) == 1
    assert result["fresh_gains"][0][:3] == ["x", "unchanged", "1"]
    row["orders"]["shipped"] = list("eabcd")
    result = metrics.decision({"x": row}, True)
    assert not result["eligible"] and result["precision_wins"]
    assert metrics.compare(row, "http", "combined", "unchanged", "1")["entered"] == ["a"]


@pytest.mark.parametrize("loss", ["a", "c", "d"])
def test_protected_removals_block_promotion(api, loss):
    metrics, _ = api
    row = fixture(metrics)
    row["orders"]["combined"].remove(loss)
    result = metrics.decision({"x": row}, False)
    assert result["protected_losses"] and not result["eligible"]
    assert not result["precision_wins"]


def test_resources_use_all_trials_and_each_reference(api):
    _, bench = api
    cases = {
        cid: {"samples": {arm: [{"ns": 100, "peak": 100} for _ in range(12)] for arm in bench.ARMS}}
        for cid in bench.LIMITS
    }
    assert all(v["passed"] for v in bench.assess(cases).values())
    for cid, limit in bench.LIMITS.items():
        trial = copy.deepcopy(cases)
        records = trial[cid]["samples"]["combined"]
        for row in records:
            row.update(ns=100 + limit, peak=100 + 12 * 2**20)
        assert bench.assess(trial)[cid]["passed"]
        records[0]["peak"] += 1
        assert not bench.assess(trial)[cid]["passed"]
        records.pop()
        with pytest.raises(ValueError):
            bench.assess(trial)

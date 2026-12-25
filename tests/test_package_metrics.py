"""Count the same case and cutoff, preserve uncertain and unclassified picks."""

from pathlib import Path

import pytest


@pytest.fixture
def metrics(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import package_metrics

    return package_metrics


def example(m):
    return dict(
        orders={a: ["u", "n"] for a in m.ARMS} | {"combined": ["u", "n", "a"]},
        labels=dict(u="uncertain", n="unaffected", a="affected", x="unclassified"),
        population="fresh",
        weaker=[],
        direct=[],
    )


def test_common_gain_and_losses(metrics):
    case = example(metrics)
    assert metrics.decision({"c": case}, True)["eligible"]
    assert not metrics.decision({"c": case}, False)["eligible"]
    case["orders"]["scope"] = ["u", "n", "a"]
    assert not metrics.decision({"c": case}, True)["eligible"]
    case["orders"]["scope"] = ["x"]
    assert metrics.decision({"c": case}, True)["protected_losses"] == [["c", "scope", ["x"]]]
    case["population"] = "development"
    assert not metrics.decision({"c": case}, True)["fresh_gains"]


def test_inspect_budget(metrics):
    case = example(metrics)
    case["orders"]["combined"] = ["a", "u"]
    view = metrics.table(case, "whole_head", "1")
    change = view["comparisons"]["scope-combined"]
    assert change["displaced"] == ["u"] and change["removed"] == []
    assert change["entered"] == ["a"]
    assert view["scores"]["combined"]["saturated"]
    case["direct"] = ["a"]
    assert not metrics.table(case, "unchanged", "all")["scores"]["combined"]["affected_picks"]


def test_resource_assessment(monkeypatch, metrics):
    from scripts import benchmark_package as cost

    def series():
        return [{"ns": 100, "peak": 5000} for _ in range(14)]

    data = {cid: {"samples": {name: series() for name in cost.ARMS}} for cid in cost.LIMITS}
    assert all(r["passed"] for r in cost.assess(data).values())
    samples = data["traitlets"]["samples"]
    for row in samples["scope"]:
        row["ns"] = 90
    assert not cost.assess(data)["traitlets"]["passed"]
    samples["scope"] = series()
    samples["combined"][0]["peak"] += 12 * 2**20 + 1
    assert not cost.assess(data)["traitlets"]["passed"]
    samples["combined"].pop()
    with pytest.raises(ValueError):
        cost.assess(data)

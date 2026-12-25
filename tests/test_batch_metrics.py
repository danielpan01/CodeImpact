"""The package reference and the preserved earlier orders are separate baselines."""

from pathlib import Path

import pytest


@pytest.fixture
def metrics(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import batch_metrics

    return batch_metrics


def test_package_is_a_required_reference(metrics):
    case = dict(
        population="fresh",
        labels={"x": "affected", "y": "uncertain", "z": "unclassified"},
        direct=[],
        weaker=[],
        orders={a: [] for a in metrics.ARMS},
    )
    case["orders"]["combined"] = ["x"]
    assert metrics.decision({"f": case}, True)["eligible"]
    case["orders"]["package"] = ["x"]
    assert not metrics.decision({"f": case}, True)["fresh_gains"]
    case["orders"]["package"] = ["y", "z"]
    assert metrics.decision({"f": case}, True)["protected_losses"] == [["f", "package", ["y", "z"]]]
    scores = metrics.table(case, "unchanged", "1")
    assert scores["scores"]["package"]["uncertain_picks"] == ["y"]
    assert scores["comparisons"]["package-combined"]["entered"] == ["x"]
    case["orders"]["package"] = []
    case["population"] = "package-sample"
    assert not metrics.decision({"f": case}, True)["eligible"]


def test_resource_reconstruction(metrics):
    from scripts import benchmark_batch as b

    assert b.ARMS == (*metrics.REFERENCES, "combined")
    data = {
        cid: dict(samples={arm: [dict(ns=100, peak=20) for _ in range(16)] for arm in b.ARMS})
        for cid in b.LIMITS
    }
    assert all(r["passed"] for r in b.assess(data).values())
    sample = data["traitlets"]["samples"]
    for s in sample["package"]:
        s["ns"] = 90
    assert not b.assess(data)["traitlets"]["passed"]
    for s in sample["package"]:
        s["ns"] = 100
    sample["combined"][1]["peak"] += 12 * 2**20 + 1
    assert not b.assess(data)["traitlets"]["passed"]
    sample["combined"].pop()
    with pytest.raises(ValueError):
        b.assess(data)

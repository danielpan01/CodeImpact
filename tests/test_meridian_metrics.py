"""Per-budget populations include unknowns and never erase protected selections."""

from pathlib import Path

import pytest


@pytest.fixture
def metrics(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import meridian_metrics as m

    return m


def sample(m):
    case = dict(
        labels=dict(d="affected", a="affected", b="unaffected", u="uncertain", x="unclassified"),
        direct=["d"],
        repository="example/math",
        population="meridian-enriched",
        decisions={},
        reference=dict(
            reference=dict(reference=dict(reference=dict(weaker=[], prior_exclusions=[])))
        ),
    )
    case["orders"] = {a: ["d", "u", "x", "b"] for a in m.ARMS}
    case["orders"]["combined"] = ["d", "u", "x", "a"]
    case["categories"] = {
        a: {s: "direct" if s == "d" else "conservative" for s in o}
        for a, o in case["orders"].items()
    }
    return case


def test_classification(metrics):
    c = sample(metrics)
    cell = metrics.matrix(c)
    early = metrics.view(cell, "combined", "unchanged", "1")
    assert early["picks"] == ["u"] and early["precision"] == dict(
        value=None, numerator=0, denominator=0
    )
    assert early["unclassified_omitted"] == 1
    assert metrics.view(cell, "combined", "whole_head", "1")["picks"] == ["d"]
    row = metrics.view(cell, "combined")
    assert row["picks"] == ["u", "x", "a"]
    assert tuple(row[m]["value"] for m in ("precision", "recall", "accuracy")) == (1, 1, 1)
    assert [v["value"] for v in row["sensitivity"]["precision"]] == [1 / 3, 1]
    assert metrics.view(cell, "prism")["first_affected_rank"] is None
    assert "prism/combined" in cell["differences"]["unchanged"]["all"]


def test_all_frozen_arms_are_protected(metrics):
    c = sample(metrics)

    def gate():
        return metrics.gate({"i": c}, {"i": metrics.matrix(c)}, {"i"}, "combined")

    assert gate()["strict_fresh_gains"]
    assert gate()["fresh_precision_projects"] == ["example/math"]
    c["orders"]["prism_cuts"] = ["d", "a", "b"]
    c["categories"]["prism_cuts"] = {"d": "direct", "a": "resolved", "b": "conservative"}
    assert not gate()["strict_fresh_gains"]
    assert gate()["affected_count_regressions"]
    assert gate()["precise_regressions"]
    c["orders"]["combined"].remove("x")
    del c["categories"]["combined"]["x"]
    assert gate()["protected_losses"]

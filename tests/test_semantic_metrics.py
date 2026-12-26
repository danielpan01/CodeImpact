from pathlib import Path

import pytest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import semantic_metrics

    return semantic_metrics


def sample():
    return dict(
        labels=dict(
            a="affected",
            b="unaffected",
            c="uncertain",
            d="affected",
            e="unclassified",
            f="affected",
            g="unaffected",
        ),
        direct=["d"],
        orders=dict(combined=list("dceaf"), receivers=list("dbafe")),
        witnesses={},
        receiver_witnesses={},
        semantic={},
    )


def test_draft_arithmetic(api):
    row = sample()
    a = api.score(row, "combined", "unchanged", "3")
    assert (a["tp"], a["fp"], a["tn"], a["fn"]) == (1, 0, 2, 1)
    assert a["precision"]["value"] == 1
    assert a["recall"]["value"] == 0.5
    assert a["f1"] == pytest.approx(2 / 3)
    assert a["average_precision"] is None
    assert a["first_affected_rank"] == 3
    assert a["reciprocal_rank"] == 1 / 3
    assert a["uncertain_picks"] == ["c"] and a["unclassified_picks"] == ["e"]
    assert not a["saturated"]
    b = api.score(row, "combined", "unchanged", "1")
    assert b["precision"]["value"] is b["f1"] is None
    assert b["recall"]["value"] == 0
    assert api.score(row, "combined", "whole_head", "1")["saturated"]


def test_membership_vs_rank(api):
    row = sample()
    x = api.compare(row, "receivers", "combined", "unchanged", "3")
    assert x["removed"] == ["b"]
    assert x["displaced"] == ["f"]
    assert x["affected_lost"] == ["f"]
    assert x["entered"] == ["c", "e"]
    assert not x["precision_win"]
    assert api.compare(row, "receivers", "combined", "unchanged", "all")["precision_win"]


def test_denominators(api):
    row = sample()
    row["labels"] = {"a": "affected", "b": "unaffected", "f": "affected"}
    row["direct"] = []
    row["orders"]["combined"] = list("baf")
    assert api.score(row, "combined", "whole_head", "all")["average_precision"] == pytest.approx(
        7 / 12
    )
    row["orders"]["combined"] = []
    assert api.score(row, "combined", "unchanged", "all")["precision"]["value"] is None
    row["labels"] = {}
    assert api.score(row, "combined", "unchanged", "all")["recall"]["value"] is None


@pytest.mark.parametrize("invalid", [["a", "a"], ["h"]])
def test_drift(api, invalid):
    case = sample()
    case["orders"]["combined"] = invalid
    with pytest.raises(ValueError):
        api.score(case, "combined", "whole_head", "1")

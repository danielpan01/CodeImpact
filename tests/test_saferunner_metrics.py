"""Policy probes independent of candidate inference and source screens."""

from pathlib import Path

import pytest


@pytest.fixture
def m(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import saferunner_metrics

    return saferunner_metrics


def sample(m):
    order = ["edit", "maybe", "other", "hit"]
    return dict(
        labels=dict(
            edit="affected",
            maybe="uncertain",
            other="unclassified",
            hit="affected",
            extra="affected",
        ),
        direct=["edit"],
        orders={k: list(order) for k in m.ARMS},
        categories={k: dict.fromkeys([*order, "extra"], "resolved") for k in m.ARMS},
        decisions={},
        prior_exclusions=[],
        weaker=[],
    )


def test_pool_before_budget_and_undefined_precision(m):
    row = m.score(sample(m), "combined", "unchanged", "1")
    assert row["picks"] == ["maybe"]
    assert row["uncertain_selected"] == 1 and row["unclassified_omitted"] == 1
    assert row["precision"]["value"] is None and row["fn"] == 2
    assert row["missed_affected"] == ["extra", "hit"]


def test_shifted_retained_is_not_a_removal(m):
    case = sample(m)
    case["orders"]["combined"].insert(1, "extra")
    delta = m.delta(case, "lifecycle", "combined", "whole_head", "3")
    assert delta["displaced"] == ["other"] and not delta["removed"]
    assert delta["moved"] == {"maybe": [2, 3]}
    assert delta["recovered"] == ["extra"]


def test_strict_common_cell_and_no_history_credit(m):
    a, b = sample(m), sample(m)
    a["orders"]["combined"].append("extra")
    b["orders"]["combined"].append("extra")
    assert not m.decision({"a": a, "b": b}, set(), True)["strict_fresh_gains"]
    a["orders"]["lifecycle"].append("extra")
    b["orders"]["shipped"].append("extra")
    assert not m.decision({"a": a, "b": b}, {"a", "b"}, True)["strict_fresh_gains"]
    a["orders"]["lifecycle"].pop()
    assert m.decision({"a": a, "b": b}, {"a", "b"}, True)["eligible_for_review"]
    assert not m.decision({"a": a}, {"a"}, False)["eligible_for_review"]
    a["orders"]["combined"].remove("other")
    d = m.decision({"a": a}, {"a"}, True)
    assert d["protected_losses"] and not d["eligible_for_review"]


@pytest.mark.parametrize("key", ["hit", "maybe", "other"])
def test_protect_every_class(m, key):
    c = sample(m)
    c["orders"]["combined"].remove(key)
    assert m.decision({"a": c}, {"a"}, True)["protected_losses"]

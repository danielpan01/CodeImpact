from pathlib import Path

import pytest


@pytest.fixture
def scoring(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import impact_metrics

    return impact_metrics


def test_views_and_coverage(scoring):
    labels = dict(a="unaffected", b="affected", c="uncertain", d="unclassified", e="affected")
    view = scoring.view(labels, ["e"], ["e", "c", "d", "b", "a"], "unchanged", "3")
    assert view["picks"] == ["c", "d", "b"]
    assert view["first_affected_rank"] == 3 and view["recall"]["value"] == 1
    assert view["average_precision"] is None and view["precision"]["denominator"] == 1
    assert not view["saturated"]
    with pytest.raises(ValueError):
        scoring.view(labels, [], ["b", "b"], "unchanged", "all")
    rows = scoring.view(
        {"x": "affected", "y": "unaffected", "z": "affected"},
        [],
        ["x", "y", "z"],
        "unchanged",
        "all",
    )
    assert rows["average_precision"] == pytest.approx((1 + 2 / 3) / 2)


def test_priority_has_no_label_input(scoring):
    def witness(kind, score):
        return dict(kind=kind, score=score)

    rows = {
        "a": witness("conservative", 50),
        "b": witness("resolved", 80),
        "c": witness("conservative", 50),
        "d": witness("direct", 90),
    }
    response = {s: {"after": dict(outcome=o)} for s, o in (("a", "bypass"), ("c", "delay"))}
    assert scoring.order(rows, {}, response) == ["d", "c", "a", "b"]
    assert scoring.order(dict(reversed(rows.items())), {}, response) == ["d", "c", "a", "b"]
    assert scoring.order(rows, {}, response, rank=False) == ["d", "b", "a", "c"]


def test_gate_needs_same_budget_gain(scoring):
    def sample(before, after, population="stage-b"):
        return dict(
            population=population,
            labels={"t": "affected", "u": "uncertain", "v": "unaffected", "s": "affected"},
            direct=[],
            orders={**dict.fromkeys(scoring.REFERENCES, before), "combined": after},
        )

    resources = {"tiny": {"passed": True}}
    for before, after in ((["t", "s"], ["s", "t"]), (["t", "v"], ["t"]), (["u", "v"], ["t"])):
        assert not scoring.decision({"example": sample(before, after)}, resources)["eligible"]
    assert scoring.decision({"example": sample(["v"], ["t"])}, resources)["eligible"]
    assert not scoring.decision({"example": sample(["v"], ["t"], "stage-a")}, resources)["eligible"]
    case = sample(["v"], ["t"])
    case["orders"]["transfer"] = ["t"]
    assert not scoring.decision({"example": case}, resources)["eligible"]


def test_operation_bypass_needs_a_matching_site(scoring):
    from scripts.impact_replay import operations

    side = dict(outcome="bypass", operations={"decision": ["t.py", 8, 8], "return": ["t.py", 9, 9]})
    case = dict(
        response={"t": {"before": side, "after": side}},
        setup={},
        ledger={},
        labels={"t": "affected"},
        orders={},
    )
    op = dict(operation="other", base=["p.py", 1, 1], head=["p.py", 2, 2], reach=[], bypass=["t"])
    assert operations(case, [op])[0]["proof"] == "unknown"

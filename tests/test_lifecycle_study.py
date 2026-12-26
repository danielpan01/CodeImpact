from pathlib import Path

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import lifecycle_metrics as metrics

    return metrics


def test_classified_denominators_and_unfilled_budget(modules):
    m = modules
    labels = dict(a="affected", d="affected", q="uncertain", r="unclassified")
    case = dict(
        labels=labels,
        direct=["d"],
        orders={"combined": list("dqra")},
        witnesses={s: dict(kind="resolved") for s in labels},
        lifecycle={},
        edges={},
        prior={"witnesses": {}, "edges": {}},
    )
    row = m.score(case, "combined", "unchanged", 1)
    assert row["picks"] == ["q"] and row["precision"]["value"] is None
    row = m.score(case, "combined", "unchanged", 3)
    assert row["precision"]["denominator"] == row["tp"] == 1
    assert row["uncertain_selected"] == row["unclassified_selected"] == 1


def test_rotation_count_and_all_references(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.benchmark_lifecycle_flow import ARMS, schedule

    assert len(ARMS) == 13 and "semantic" in ARMS
    assert len(schedule()) == 27
    for position in zip(*schedule()[1:], strict=True):
        assert all(position.count(arm) == 2 for arm in ARMS)


def test_successor_view_cannot_impersonate_missing_archive(modules):
    m = modules
    case = dict(
        lifecycle={},
        prior=dict(witnesses={"x": {"kind": "resolved"}}, edges={}),
        orders={"shipped": ["x"]},
    )
    with pytest.raises(ValueError, match="successor"):
        m.view(case, "shipped", "x")


def test_first_record_hook_runs_without_waiting_for_panel(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from inspect import signature

    from scripts import lifecycle_inputs

    assert "progress" in signature(lifecycle_inputs.fresh).parameters

from pathlib import Path

import pytest


@pytest.fixture
def m(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import atlas_metrics

    return atlas_metrics


def sample(m, omit=False):
    labels = dict(a="affected", b="uncertain", c="unclassified", d="unaffected", e="affected")
    orders = {arm: list("abcd") for arm in m.ARMS}
    orders["combined"] = list("aebc" if not omit else "ae")
    orders["conditional"] = orders["combined"]
    return dict(
        labels=labels,
        direct=["a"],
        orders=orders,
        repository="repo",
        population="atlas-enriched",
        reference={"weaker": [], "prior_exclusions": []},
        invalid={},
        categories={
            a: {
                s: "direct" if s == "a" else "expression" if s == "e" else "conservative"
                for s in order
            }
            for a, order in orders.items()
        },
    )


def test_filter_cut_and_unknown(m):
    c = sample(m)
    r = m.cells(c)
    v = m.view(r, "safe_runner", "unchanged", "1")
    assert v["picks"] == ["b"] and v["precision"]["value"] is None and v["accuracy"]["value"] == 0.5
    assert v["first_operation"] is None
    assert m.view(r, "combined", "unchanged", "1")["first_operation"] == 1
    delta = r["differences"]["unchanged"]["all"]["safe_runner/combined"]
    assert delta["recovered"] == ["e"] and delta["removed_unaffected"] == ["d"]


@pytest.mark.parametrize("drop", [True, False])
def test_gates(m, drop):
    cases = {"x": sample(m, drop)}
    result = m.gate(cases, {k: m.cells(c) for k, c in cases.items()}, {"x"}, "combined", True)
    assert result["strict_fresh_gains"] and bool(result["protected_losses"]) == drop
    assert not result["eligible_for_review"]  # single project


def test_clustered_reproducibility(m):
    cases = {"x": sample(m), "y": sample(m)}
    data = {k: m.cells(c) for k, c in cases.items()}
    r = m.paired(cases, data, "safe_runner", "combined", draws=32)
    assert r["clusters"] == 1 and r["difference"]["recall"]["low"] == 1
    cases["x"]["repository"] = "another"
    assert m.paired(cases, data, "safe_runner", "combined", draws=32)["clusters"] == 2
    assert (
        m.paired(cases, data, "combined", "combined", draws=32)["difference"]["precision"]["high"]
        == 0
    )


def test_any_reference_tie_vetoes_gain(m):
    c = sample(m)
    c["orders"]["shipped"] = c["orders"]["combined"]
    c["categories"]["shipped"] = c["categories"]["combined"]
    assert not m.gate({"x": c}, {"x": m.cells(c)}, {"x"}, "combined", True)["strict_fresh_gains"]


@pytest.mark.parametrize("cohort", ["general", "enriched"])
def test_frozen_cohort_names(m, cohort):
    from scripts import atlas_inputs

    assert atlas_inputs.reference_cohort("atlas-" + cohort) == cohort
    with pytest.raises(ValueError):
        atlas_inputs.reference_cohort(cohort)

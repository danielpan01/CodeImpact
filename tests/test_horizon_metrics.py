from pathlib import Path

import pytest


@pytest.fixture
def m(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import horizon_metrics

    return horizon_metrics


def sample(m):
    labels = {
        "x": "affected",
        "a": "affected",
        "q": "uncertain",
        "u": "unclassified",
        "b": "unaffected",
    }
    orders = {arm: list("xquba") for arm in m.ARMS}
    orders["source"] = list("xqua")
    orders["combined"] = list("xaq")
    return dict(
        labels=labels,
        direct=["x"],
        population="horizon-general",
        mechanisms=["ordinary"],
        repository="a/b",
        orders=orders,
        categories={a: dict.fromkeys(order, "conservative") for a, order in orders.items()},
        decisions={},
        reference=dict(decisions={}, reference=dict(prior_exclusions=[], weaker=[])),
    )


def test_pool_and_unknowns(m):
    c = sample(m)
    matrix = m.matrix(c)
    row = m.view(matrix, "atlas", "unchanged", "1")
    assert row["picks"] == ["q"] and row["precision"]["value"] is None
    assert row["omissions"]["unclassified"] == ["u"]
    assert row["unclassified_selected"] == 0 and row["uncertain_selected"] == 1
    diff = matrix["differences"]["unchanged"]["3"]["atlas/source"]
    assert diff["recovered"] == ["a"]
    assert diff["removed_unaffected"] == ["b"] and not diff["displaced"]
    assert m.view(matrix, "source")["tn"] == 1


def test_release_vetoes(m):
    c = sample(m)
    summary = m.gate({"z": c}, {"z": m.matrix(c)}, {"z"}, "combined", True)
    assert summary["protected_losses"] and not summary["eligible_for_review"]
    assert summary["strict_fresh_gains"]
    assert m.gaps(43, 47, 74) == dict(additional_affected=17, remove_unaffected=37)
    assert m.gaps(0, 0, 0) == dict(additional_affected=None, remove_unaffected=None)


def test_historical_proof_rank_and_distinct_coverage(m):
    case = sample(m)
    case["categories"]["atlas"]["q"] = "prior operation"
    row = m.view(m.matrix(case), "atlas")
    assert row["first_operation"] == 1
    assert row["distinct_operation_certificates"] == 0


def test_protection_includes_replacing_a_direct_path(m):
    c = sample(m)
    c["categories"]["atlas"]["x"] = "direct"
    c["categories"]["combined"]["x"] = "resolved"
    status = m.gate({"z": c}, {"z": m.matrix(c)}, {"z"}, "combined", True)
    assert ["z", "atlas", "x"] in status["precise_regressions"]
    assert "fresh_without/a/b" in m.strata({"z": c}, {"z"}, {"z": m.matrix(c)})

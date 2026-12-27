from pathlib import Path

import pytest


@pytest.fixture
def receipt(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import saferunner_receipt

    return saferunner_receipt


def test_inventory_and_reference_anchors(receipt):
    manifest = receipt.manifest()
    assert manifest["baseline"] == "849aef146bb73c9217dfca6099f2a693cc16e8dc"
    assert len(manifest["references"]) == 13
    assert manifest["previous"]["report"].startswith("5ed3a3fef3b4")
    assert manifest["previous"]["matrix"].startswith("04116daa4fc5")
    assert manifest["previous"]["fresh"].startswith("4bb10a093b75")
    for path in [
        "safeconfig_policy",
        "safeproof_flow",
        "safeperf_engine",
        "saferunner_engine",
        "saferunner_study",
    ]:
        assert "scripts/" + path + ".py" in manifest["implementation"]


def test_comparison_separates_rank_and_evidence(receipt):
    m = receipt.m
    names = ["edit", "hit", "fallback"]
    labels = dict(edit="affected", hit="affected", fallback="uncertain", gain="affected")
    case = dict(
        labels=labels,
        direct=["edit"],
        orders={a: names for a in m.ARMS},
        categories={a: dict.fromkeys(names, "resolved") for a in m.ARMS},
    )
    case["orders"]["combined"] = ["edit", "gain", "hit", "fallback"]
    case["categories"]["combined"].update(gain="expression", hit="expression")
    result = receipt.cells(case)
    view = result["lookup"]["unchanged"]["1"]
    assert result["views"][view["combined"]]["picks"] == ["gain"]
    d = result["differences"]["unchanged"]["1"]["lifecycle/combined"]
    assert d["displaced"] == ["hit"] and not d["evidence"]
    full = result["differences"]["unchanged"]["all"]["lifecycle/combined"]
    assert full["moved"] == {"hit": [1, 2], "fallback": [2, 3]}
    assert full["evidence"] == {"hit": ["resolved", "expression"]}


def test_matching_histograms_do_not_hide_swapped_paths(receipt):
    m = receipt.m
    names = ["left", "right"]
    case = dict(
        direct=[],
        labels=dict.fromkeys(names, "affected"),
        orders={a: names for a in m.ARMS},
        categories={a: dict(left="resolved", right="conservative") for a in m.ARMS},
    )
    case["categories"]["combined"] = dict(right="resolved", left="conservative")
    row = receipt.cells(case)
    assert set(row["differences"]["whole_head"]["all"]["lifecycle/combined"]["evidence"]) == set(
        names
    )


def test_authored_and_derived_not_independent_projects(receipt):
    m = receipt.m
    cases = {
        p: dict(
            repository="authored",
            population=p,
            direct=[],
            labels={},
            orders=dict.fromkeys(m.ARMS, []),
            categories=dict.fromkeys(m.ARMS, {}),
        )
        for p in ("authored", "derived", "control", "response-control")
    }
    s = receipt.summarize(cases, set(), {k: receipt.cells(c) for k, c in cases.items()})
    assert not s["repositories"] and len(s["panels"]["development"]["cases"]) == 4


def test_inspector_distinguishes_a_later_stop_from_disabled_runner(receipt):
    from scripts.compare_safe_runner import explanation

    sid = "test_example.py::test_read"
    source = dict(
        repository="authored",
        orders=dict(lifecycle=[], combined=[sid]),
        labels={sid: "affected"},
        direct=[],
        decisions={sid: dict(action="retain", reason="Unknown caller")},
        witnesses={sid: {"kind": "conservative"}},
        policies={"test_example.py": {"allowed": True}},
    )
    result = explanation(source, sid, dict(witnesses={}, lifecycle={}), "unchanged", "1")
    assert result["runner"]["allowed"] and result["decision"]["reason"] == "Unknown caller"
    assert result["reference"]["rank"] is None and result["candidate"]["rank"] == 1
    assert result["candidate"]["selected"]
    source["direct"] = [sid]
    hidden = explanation(source, sid, dict(witnesses={}, lifecycle={}), "unchanged", "1")
    assert hidden["candidate"]["rank"] is None and not hidden["candidate"]["selected"]

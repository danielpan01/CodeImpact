"""Decision and accounting guards, independent of any evaluation archive."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import compass_decisions as decisions  # noqa: E402
from scripts import compass_metrics as metrics


def test_only_exchange_fallback_slots():
    ranked = decisions.prefer(
        ["edit", "old", "pin", "third", "last"],
        ["edit"],
        {"pin": "resolved", "old": "conservative", "third": "conservative", "last": "conservative"},
        {"last": "confirmed", "third": "conditional"},
    )
    assert ranked == ["edit", "last", "pin", "third", "old"]


def test_binding_and_rejection():
    claim = dict(base={"deferred": [["tests/test_x.py", 3, "field"]]}, head={"deferred": []})
    answer = dict(
        check="confirmed",
        isolated=True,
        record={
            "base": dict(neighbors=[dict(path="tests/test_x.py", effect="unrelated")]),
            "head": dict(neighbors=[]),
        },
    )
    original = dict(isolated=True, answers={"one": answer})
    approved = dict(accepted=True, record=claim, reason="")
    assert decisions.permits(approved, original)
    for bad in [
        None,
        False,
        True,
        {},
        dict(accepted=1),
        approved | {"record": None},
        approved | {"accepted": 1},
    ]:
        assert not decisions.permits(bad, original)
    assert not decisions.permits(approved, dict(isolated=True, answers={}))
    answer["record"]["base"]["neighbors"][0]["effect"] = "changed"
    assert not decisions.permits(approved, original)


def test_filter_first():
    frame = dict(
        labels={
            "a": "affected",
            "b": "uncertain",
            "c": "unaffected",
            "d": "affected",
            "e": "unclassified",
        },
        direct=["a"],
        kinds={"c": "conservative"},
        reach={},
        proofs={},
    )
    row = metrics.count(frame, ["a", "b", "c", "d", "e"], "unchanged", 2)
    assert row["tp"] == 0 and row["fp"] == row["fn"] == row["uncertain"] == 1
    assert row["tests"] == 4 and row["selected"] == 2 and row["fallback"] == 1
    assert metrics.rates(row)["f1"] == 0
    assert metrics.rates(metrics.count(frame, [], "unchanged", 1))["f1"] is None
    with pytest.raises(ValueError):
        metrics.count(frame, ["c", "c"], "whole", 1)
    with pytest.raises(ValueError):
        metrics.count(frame, ["lost"], "whole", 1)


def test_equal_orders_do_not_share_proof():
    row = dict(
        labels={"caller": "affected"},
        direct=[],
        kinds={"caller": "conservative"},
        shipped_kinds={"caller": "conservative"},
        reach={"caller": "confirmed"},
        proofs={},
        family="x",
        orders={"shipped": ["caller"], "combined": ["caller"]},
    )
    table = metrics.tables({"one": row})["whole"]["all"]
    assert table["shipped"]["counts"]["certified"] == 0
    assert table["combined"]["counts"]["certified"] == 1

"""Gate the first guarded typing result, its controls and the empty validation sample."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_guarded_typing")


def test_successor_and_first_pick(gate):
    result = gate.replay(reverse=True)
    assert result["transfer"] == "unmeasured"
    assert result["decision"] == dict(
        fresh_false_positives_removed={},
        preservation_failures={},
        resource_failures=[],
        promotion_supported=False,
    )
    cases = result["cases"]
    assert len(cases) == 108
    assert [cid for cid in sorted(cases) if cases[cid]["removed"]] == [
        "guard-direct",
        "guard-ordinary",
        "guard-readers",
        "guard-standard",
    ]
    assert sorted(cid for cid, c in cases.items() if c["replacements"]) == [
        "guard-mixed",
        "humanize_private",
    ]
    first = result["first_pick"]
    assert (first["baseline_rank"], first["candidate_rank"]) == (1, 18)
    row = cases["humanize_private"]
    assert row["retained"] == cases["humanize_companions"]["retained"]
    assert not cases["humanize_annotation"]["replacements"]
    assert len(cases["humanize_annotation"]["retained"]) == 15
    proof = row["proof"][first["symbol"]]
    assert proof["before"]["guard_line"] is None and proof["after"]["guard_line"] == 18
    assert len(proof["companion_edges"]) == 2
    for side in ("before", "after"):
        assert proof[side]["caller"]["calls"] == [[70, 70], [73, 73]]
        assert all(row["evidence_edges"][e][side] for e in proof["companion_edges"])
    for version in ("baseline", "candidate"):
        budgets = row["whole_head"][version]["budgets"]
        assert [len(budgets[str(k)]["affected_picks"]) for k in gate.budget.BUDGETS] == [0, 0, 1, 2]
    assert len(cases["tomli_load"]["retained"]) == 13
    assert len(cases["termcolor_rgb"]["whole_head"]["both"]["uncertain_selected"]) == 5
    assert all(not c["lost_protected"] for c in cases.values())


def test_no_transfer_credit_or_search_extension(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    ledger["selected"].append("guard-ordinary")
    with pytest.raises(ValueError, match="Search scope drift"):
        gate.validation.verify(ledger)
    ledger["selected"].clear()
    ledger["repositories"][0]["pairs"][0]["screen"] = [{"target": "clock.py::_step"}]
    with pytest.raises(ValueError, match="Unreviewed lead"):
        gate.validation.verify(ledger)


def test_screen_finds_private_functions_with_or_without_header_changes(gate, monkeypatch):
    search = gate.validation.search
    pair, _ = gate.parent.search.boundary(gate.validation.settings())
    path = "src/humanize/time.py"
    texts = {k: s.files[path].encode() for k, s in [("old", pair.base), ("new", pair.head)]}
    monkeypatch.setattr(search, "objects", lambda _, ids: [(key, texts[key]) for key in ids])
    leads = search.screen("in-memory", {path: ("old", 20)}, {path: ("new", 21)})
    assert {x["target"]: x["changed_header"] for x in leads} == {
        path + "::_date_and_delta": True,
        path + "::_convert_aware_datetime": False,
    }


def test_resource_limits_and_single_analysis(gate, monkeypatch):
    samples = gate.budget.read(gate.DATA, "resources.json")["cases"]
    samples["humanize_private"]["samples"]["candidate"][0]["peak"] += 30 * 2**20
    for row in samples["traitlets"]["samples"]["candidate"]:
        row["ns"] *= 2
    assert not any(v["passed"] for v in gate.assess(samples).values())
    engine = gate.candidate
    baseline = gate.analyzer.analyze
    calls = []

    def count(*args, **kwargs):
        calls.append(1)
        return baseline(*args, **kwargs)

    monkeypatch.setattr(gate.analyzer, "analyze", count)
    pair, _ = gate.examples()["ordinary"]
    assert not engine.analyze(pair).recommendations
    for snapshot in (pair.base, pair.head):
        snapshot.files.update({f"other{i}.py": "" for i in range(20)})
    monkeypatch.setattr(engine, "prove", lambda *args: pytest.fail("missed early return"))
    assert engine.analyze(pair).recommendations
    assert len(calls) == 2

"""The previous exported-helper release is the ninth protected reference."""

from pathlib import Path

import pytest


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import argument_study

    return argument_study


def test_score_protection(study):
    m = study.argument_metrics
    assert m.REFERENCES == (
        "shipped",
        "async",
        "policy",
        "transfer",
        "http",
        "scope",
        "package",
        "batch",
        "exported",
    )
    assert m.SLICES == ("parser", "readsql", "poyo", "combined")
    row = dict(
        population="fresh",
        direct=["new"],
        orders={a: ["u", "m"] for a in m.ARMS},
        labels={"new": "affected", "x": "affected", "u": "uncertain", "m": "unaffected"},
        weaker=[],
    )
    row["orders"]["combined"] = ["x", "u"]
    assert m.decision({"a": row}, True)["eligible"]
    assert not m.decision({"a": row}, False)["eligible"]
    row["orders"]["exported"] = ["x", "u", "m"]
    assert not m.decision({"a": row}, True)["eligible"]
    assert m.table(row, "unchanged", "all")["comparisons"]["exported-combined"]["precision_win"]
    row["orders"]["combined"] = ["x"]
    assert m.decision({"a": row}, True)["protected_losses"]


def test_resource_gate(study):
    b = study.benchmark_arguments
    assert len(b.ARMS) == 10 and set(b.ARMS[:-1]) == set(study.argument_metrics.REFERENCES)
    trial = {
        cid: dict(samples={a: [dict(ns=100, peak=100) for _ in range(20)] for a in b.ARMS})
        for cid in b.LIMITS
    }
    assert all(v["passed"] for v in b.assess(trial).values())
    for row in trial["riprova_timeout"]["samples"]["exported"]:
        row["ns"] = 83
    assert not b.assess(trial)["riprova_timeout"]["passed"]
    trial["traitlets"]["samples"]["combined"].pop()
    with pytest.raises(ValueError):
        b.assess(trial)


def test_seal_integrity(study, tmp_path, monkeypatch):
    monkeypatch.setattr(study, "DATA", tmp_path)
    monkeypatch.setattr(study, "manifest", lambda: {"code": "new"})
    monkeypatch.setattr(study, "source_pin", lambda: {"labels": "draft"})
    for f, fn in (("freeze.json", study.manifest), ("sources.json", study.source_pin)):
        (tmp_path / f).write_bytes(study.serialize(fn()))
    args = [study.digest(tmp_path / f) for f in ("freeze.json", "sources.json")]
    study.seals(*args)
    monkeypatch.setattr(study, "source_pin", lambda: {"labels": "changed"})
    with pytest.raises(ValueError):
        study.seals(*args)


def test_search_protocol(study):
    from scripts import argument_screen as screen

    assert len(screen.projects()) == 32
    assert screen.CAP == {"fixture": 2, "literal": 2}
    with pytest.raises(ValueError):
        screen.check_search({"repositories": [], "selected": []})


def test_verified_capture(study):
    from scripts import argument_screen as screen

    summary = screen.verify()
    assert summary["eligible"] == 4
    assert summary["labels"] == {"affected": 13, "unaffected": 48, "uncertain": 9}
    ledger = screen.budget.read(screen.DATA, "search.json")
    cid = ledger["selected"][0]
    pin, row = screen.check_search(ledger)[0][cid]
    case = screen.budget.read(screen.DATA, cid + ".json")
    note = screen.annotations(cid)
    case["review_data"]["base"][row["review"]["fixtures"][0]] += " "
    with pytest.raises(ValueError, match="Fixture git mismatch"):
        screen.check_case(cid, pin, row, case, note)
    row["review"]["decision"] = "skipped"
    with pytest.raises(ValueError):
        screen.check_search(ledger)


def test_withheld_evidence_and_isolation(study):
    from scripts.compare_arguments import inspect_case

    witness = dict(evidence_edges=["e"], evidence_path=["x", "y"])
    row = dict.fromkeys(
        (
            "public",
            "registry",
            "batch_ledger",
            "formatter",
            "ledger",
            "factory",
            "prior_added",
            "added",
            "witnesses",
        ),
        {},
    )
    row.update(
        labels={"x": "unaffected"},
        direct=[],
        changes=[],
        edges={"e": "site"},
        orders={k: [] if k in {"poyo", "combined"} else ["x"] for k in study.argument_metrics.ARMS},
        arguments={
            "x": {
                "slice": "poyo",
                "reason": "marker absent",
                "before": {"headers": []},
                "after": {"headers": []},
            }
        },
        withheld={"x": witness},
    )

    def detail(arm):
        return inspect_case(row, "exported", arm, "unchanged", "1", "x")["test"]

    assert detail("combined")["withheld"] == witness
    assert detail("combined")["witness"] is None
    assert detail("combined")["edges"] == ["site"]
    assert detail("readsql")["witness"] == witness
    assert detail("readsql")["withheld"] is None
    assert detail("combined")["arguments"]["after"] == {"headers": []}


def test_parse_count_never_reuses_target_trees(study):
    import ast
    import sys

    from scripts.argument_parse_counts import count

    hook = sys.getprofile()
    values, counts = count(lambda: [ast.parse(source) for source in ("x", b"x", "y")])
    assert values[0] is not values[1]
    assert counts["calls"] == 3 and counts["repeated_texts"] == 1
    with pytest.raises(SyntaxError):
        count(lambda: ast.parse("("))
    assert sys.getprofile() is hook

"""Protect the new comparison against omitted arms, timing drift and stale inputs."""

import hashlib
from pathlib import Path

import pytest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import helper_study

    return helper_study


def test_require_common_improvement(api):
    m = api.helper_metrics
    assert m.REFERENCES == (
        "shipped",
        "async",
        "policy",
        "transfer",
        "http",
        "scope",
        "package",
        "batch",
    )
    assert m.SLICES == ("helper", "factory", "combined")
    data = dict(
        population="fresh",
        direct=["z"],
        labels={
            "a": "affected",
            "b": "unaffected",
            "c": "uncertain",
            "d": "unclassified",
            "z": "affected",
        },
        orders={a: [] for a in m.ARMS},
        weaker=[],
    )
    data["orders"]["combined"] = ["a"]
    assert not m.decision({"x": data}, False)["eligible"]
    assert m.decision({"x": data}, True)["eligible"]
    data["orders"]["batch"] = ["a", "b", "c", "d"]
    verdict = m.decision({"x": data}, True)
    assert not verdict["eligible"] and not verdict["fresh_gains"]
    assert verdict["protected_losses"] == [["x", "batch", ["c", "d"]]]
    assert m.table(data, "whole_head", "all")["comparisons"]["batch-combined"]["precision_win"]
    data["orders"]["batch"] = []
    data["population"] = "batch-sample"
    assert not m.decision({"x": data}, True)["eligible"]


@pytest.mark.parametrize(
    "name", ["freeze.json", "sources.json", "screen/input.json", "scripts/helper_screen.py"]
)
def test_freeze_precedes_replay(api, monkeypatch, tmp_path, name):
    monkeypatch.setattr(api, "DATA", tmp_path)
    monkeypatch.setattr(api, "ROOT", tmp_path)
    monkeypatch.setattr(api, "manifest", lambda: dict(version=1))
    for path in ["screen/input.json", "scripts/helper_screen.py"]:
        f = tmp_path / path
        f.parent.mkdir()
        f.write_text("{}")

    def seal(path, obj):
        raw = api.serialize(obj)
        (tmp_path / path).write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    pins = seal("freeze.json", api.manifest()), seal("sources.json", api.source_pin())
    api.seals(*pins)
    (tmp_path / name).write_text("changed")
    with pytest.raises(ValueError):
        api.seals(*pins)


def test_resource_limits_include_batch(api):
    b = api.benchmark_helper
    assert b.ARMS == (*api.helper_metrics.REFERENCES, "combined")
    assert b.LIMITS == {"aioretry_policy": 25, "riprova_timeout": 20, "traitlets": 10}
    data = {
        cid: dict(samples={a: [dict(ns=100, peak=1) for i in range(18)] for a in b.ARMS})
        for cid in b.LIMITS
    }
    assert all(r["passed"] for r in b.assess(data).values())
    rows = data["riprova_timeout"]["samples"]
    for row in rows["combined"]:
        row["ns"] = 120
    assert b.assess(data)["riprova_timeout"]["passed"]
    for row in rows["batch"]:
        row["ns"] = 99
    assert not b.assess(data)["riprova_timeout"]["passed"]
    for row in rows["batch"]:
        row["ns"] = 100
    rows["combined"][0]["peak"] += 12 * 2**20 + 1
    assert not b.assess(data)["riprova_timeout"]["passed"]
    rows["package"].pop()
    with pytest.raises(ValueError):
        b.assess(data)


def test_inspector_distinguishes_diagnostic_from_selection(api):
    from scripts import compare_helper

    row = dict(
        labels={"x": "affected", "y": "unaffected"},
        direct=[],
        orders={a: ["y"] for a in api.helper_metrics.ARMS},
        added={"x": {"after": {"outcome": "comparison"}}},
        prior_added={},
        ledger={"x": dict(reason="both", reach=True)},
        factory={"y": dict(reason="other path open")},
        batch_ledger={},
        witnesses={},
        edges={},
        changes=[],
        formatter={},
        registry={},
        public={},
    )
    row["orders"]["combined"] = ["y", "x"]
    d = compare_helper.inspect_case(row, "batch", "factory", "whole_head", "all", "x")
    assert not d["test"]["proof"] and not d["change"]["entered"]
    d = compare_helper.inspect_case(row, "batch", "combined", "whole_head", "1", "x")
    assert d["test"]["proof"] and d["test"]["selected"] == [False, False]
    d = compare_helper.inspect_case(row, "batch", "combined", "whole_head", "all", "y")
    assert d["test"]["factory"]["reason"] == "other path open"
    assert not d["test"]["proof"] and d["test"]["selected"] == [True, True]


def test_active_trial_is_separate(api):
    b = api.benchmark_helper
    active = dict(samples={a: [dict(ns=100, peak=1) for i in range(8)] for a in b.ACTIVE})
    assert b.active_result(active)["batch"]["median_ns"] == 100
    active["samples"]["uncaptured"].pop()
    with pytest.raises(ValueError):
        b.active_result(active)

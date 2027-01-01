"""Checks for withdrawal barriers, missing records and paired evaluation."""

import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import recount_relay
from scripts import relay_decisions as relay
from scripts import relay_metrics as metrics


def fixture():
    source = dict(
        discovered=["d", "b", "a", "c", "e"],
        direct=["d"],
        reach={},
        proofs={},
        vetos={"e": {"accepted": True}},
        orders={"shipped": ["d", "b"], "isolated": ["d", "b"], "combined": ["d", "b"]},
        kinds={},
        shipped_kinds={},
    )
    inputs = dict(tests=source["discovered"], direct=["d"], parent=["d", "b", "e"], withdrawn=["c"])
    return source, inputs


def test_ineligible_even_with_reach():
    case, inputs = fixture()
    assert relay.eligible(case, inputs) == ["a"]
    for s in ["b", "c", "d", "e"]:
        with pytest.raises(ValueError):
            relay.orders(case, inputs, {s: {"adapter": "django", "test": s}})


def test_mutant_recount():
    case, inputs = fixture()
    evidence = {"a": {"test": "a", "adapter": "pyramid", "conditions": ["assumption"]}}
    comparison = relay.orders(case, inputs, evidence)
    row = {"orders": comparison, "delivery": evidence, "prior": case, "withdrawn": ["c"]}
    assert comparison["combined"] == ["d", "b", "a"]
    assert comparison["without_delivery"] == ["d", "b"]
    assert recount_relay.check_orders(row)
    for field in ("combined", "without_django", "receiver", "optimized", "shared"):
        mutant = deepcopy(row)
        mutant["orders"][field].reverse()
        assert not recount_relay.check_orders(mutant)
    for alternate in (
        {},
        {"a": None},
        {"a": {"adapter": "django", "test": "b"}},
        {"b": evidence["a"]},
    ):
        assert not recount_relay.check_orders(row | {"delivery": alternate})


def test_undefined_and_uncertainty():
    case, inputs = fixture()
    row = {
        "orders": relay.orders(case, inputs, {}),
        "delivery": {},
        "prior": case,
        "identities": {},
    }
    info = dict(
        family="group",
        labels={
            "first": dict(
                d="affected", a="affected", c="uncertain", e="unclassified", b="uncertain"
            )
        },
    )
    s = metrics.compare({"one": row}, {"one": info})
    k = s["tables"]["unchanged"]["1"]["combined"]
    assert k["counts"]["uncertain"] == 1 and k["counts"]["unknown"] == 1
    assert k["micro"]["recall"] == 0 and k["micro"]["precision"] is k["micro"]["f1"] is None


def test_missing_group_or_mutated_counter():
    case, inputs = fixture()
    row = {
        "orders": relay.orders(case, inputs, {}),
        "delivery": {},
        "prior": case,
        "identities": {},
    }
    info = dict(family="group", labels={"first": dict.fromkeys(case["discovered"], "affected")})
    data = metrics.compare({"one": row}, {"one": info})
    assert recount_relay.recount({"one": row}, {"one": info}, data) == 285
    data["tables"]["whole"].pop("5")
    with pytest.raises(ValueError):
        recount_relay.recount({"one": row}, {"one": info}, data)


def test_fresh_failures_not_empty_queues():
    from scripts.relay_prospective import score

    f = {
        "one": dict(
            family="example",
            mechanism="class",
            stratum="general",
            labels={"first": {}, "second": {}},
        )
    }
    result = score(f, {"one": dict(error="worker timeout")})
    assert result["completed"] == 0 and result["failures"] == {"one": "worker timeout"}
    assert "first" not in result["groups"]["pooled"]


def test_identity_join_needs_operator_and_revision_pair():
    from scripts.relay_prospective import relation

    target = {
        k: dict(path="p.py", owner="f", kind="Name", coordinates=[3, 7, 3, 8], syntax=k)
        for k in ("base", "head")
    }
    sites = {
        k: dict(owner="p.py::f", node="Name", span=t["coordinates"], syntax=k)
        for k, t in target.items()
    }
    assert relation(target, sites) == "exact"
    sites["base"]["span"] = [3, 0, 3, 8]
    assert relation(target, sites) == "related"
    sites["base"]["owner"] = "p.py::other"
    assert relation(target, sites) == "different"


@pytest.mark.parametrize("out", [b"42", b"{}", b"null", b'{"answer": {}, "timing": {}}', b"x"])
def test_invalid_response_retained_as_failure(monkeypatch, out):
    from types import SimpleNamespace

    from scripts import relay_prospective as study

    monkeypatch.setattr(
        study.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout=out)
    )
    assert study.trial({})["error"] == "invalid worker response"


def test_failed_attempt_still_has_source_denominator_and_dissent():
    from scripts.relay_prospective import score

    frame = dict(
        family="example",
        mechanism="class",
        stratum="relay-general",
        direct=["b"],
        labels={
            "first": dict(a="uncertain", b="affected"),
            "second": dict(a="unaffected", b="affected"),
        },
    )
    result = score({"one": frame}, {"one": dict(error="interrupted after reservation")})
    assert result["disagreements"] == {"one": ["a"]}
    group = result["groups"]["pooled"]
    assert group["inventory"]["first"]["unchanged"] == {"uncertain": 1}
    assert group["inventory"]["first"]["edited"] == {"affected": 1}
    assert group["completed"] == []
    assert result["groups"]["stratum/relay-object"]["members"] == []


def test_nested_timing_is_not_additive():
    from scripts.relay_prospective import timings

    sample = dict(
        total=dict(ns=12, cpu_ns=10, peak_bytes=40),
        ordinary=dict(ns=4, cpu_ns=3, peak_bytes=32),
    )
    result = timings([{"timing": sample}, {}, {"timing": sample}])
    assert result["total"] == dict(ns=24, cpu_ns=20, peak_bytes=40, samples=2)


def test_source_recheck_of_first_observation():
    from scripts import relay_live, relay_prospective, vantage_run

    files = vantage_run.example()
    obs = relay_live.predict(files, False)
    relay_prospective.independent(files, obs)
    obs["answer"]["relay"]["sources"].reverse()
    with pytest.raises(ValueError):
        relay_prospective.independent(files, obs)


def test_unknown_timing_is_a_journal_failure(monkeypatch):
    from types import SimpleNamespace

    from scripts import relay_prospective as study
    from scripts.scope_study import serialize

    counters = dict(ns=1, cpu_ns=1, peak_bytes=1)
    for invalid in ({"arbitrary": counters}, {"relay": {}}, {"ordinary": counters | {"ns": True}}):
        raw = serialize(dict(error="incomplete", timing=dict(total=counters) | invalid))
        monkeypatch.setattr(
            study.subprocess,
            "run",
            lambda *a, raw=raw, **k: SimpleNamespace(returncode=0, stdout=raw),
        )
        assert study.trial({})["error"] == "invalid worker response"

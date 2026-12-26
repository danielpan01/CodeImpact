"""End-to-end study checks independent of candidate prediction."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def api():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import audit_semantic_flow

        yield audit_semantic_flow


@pytest.fixture(scope="module")
def report(api):
    return api.reader.load()


def test_frozen_receipts_and_protected_selections(api, report):
    cases = report["cases"]
    decision = report["decision"]
    assert len(cases) == 426
    assert decision["eligible_for_review"] is False
    for key in (
        "strict_fresh_gains",
        "protected_losses",
        "affected_count_regressions",
        "precise_regressions",
        "restored",
    ):
        assert not decision[key]
    before = after = gained = removed = pending = 0
    for case in cases.values():
        old, new = (set(case["orders"][arm]) for arm in ("receivers", "combined"))
        labels = case["labels"]
        assert all(labels[s] == "unaffected" for s in old - new)
        assert all(labels[s] == "affected" for s in new - old)
        if case["population"] in api.m.FRESH:
            assert all(order == case["orders"]["shipped"] for order in case["orders"].values())
            pending += sum(labels[s] == "uncertain" for s in new)
            continue
        before += sum(labels[s] == "unaffected" for s in old)
        after += sum(labels[s] == "unaffected" for s in new)
        gained += len(new - old)
        removed += len(old - new)
    assert (before, after, gained, removed, pending) == (573, 462, 2, 111, 6)


@pytest.mark.parametrize("fault", ["node", "order", "side", "withheld", "edge", "reverse", "span"])
def test_detached_proof(api, report, fault):
    c = deepcopy(report["cases"]["recv_number"])
    (sid,) = c["withheld"]
    key = c["withheld"][sid]["evidence_edges"][0]
    if fault == "node":
        c["orders"]["ranking"].append("not_discovered")
    if fault == "order":
        c["orders"]["ranking"].append(sid)
    if fault == "side":
        c["semantic"][sid]["after"]["sites"] = []
    if fault == "withheld":
        del c["withheld"][sid]
    if fault == "edge":
        del c["receiver_edges"][key]
    if fault == "reverse":
        edge = c["receiver_edges"][key]
        edge[0], edge[2] = edge[2], edge[0]
    if fault == "span":
        c["receiver_edges"][key][3:5] = [[], []]
    with pytest.raises(ValueError):
        api.reader.receipt.validate_case(c)


@pytest.mark.parametrize("name", ["first-result.json", "fresh-first.json", "resources.json"])
def test_pin_mismatch(api, name):
    with pytest.raises(ValueError, match="Pin drift"):
        api.reader.checked(api.reader.DATA, name, "0" * 64)


def test_drift_inherited_implementation(api, monkeypatch):
    study = api.reader.study
    monkeypatch.setattr(study.previous, "FIRST", "1" * 64)
    with pytest.raises(ValueError, match="Implementation drift"):
        study.seals(api.reader.FREEZE, api.reader.SOURCE)


def test_measurement_gates_and_schedule(api, monkeypatch):
    bench = api.reader.receipt.benchmark_semantic_flow
    raw = json.loads((api.reader.DATA / "resources.json").read_bytes())
    cases = raw["cases"]
    assert bench.assess(cases) == raw["results"]
    name = "riprova_timeout"
    arm = cases[name]["samples"]["combined"]
    for row in arm:
        row.update(peak=10**12, ns=10**12)
    decision = bench.assess(cases)[name]
    assert not decision["passed"]
    assert all(not v for check in decision["checks"].values() for v in check.values())
    arm[0]["pid"] = arm[1]["pid"]
    with pytest.raises(ValueError, match="rotation"):
        bench.assess(cases)
    # Shared limits are checked first by the sealed parent manifest.
    monkeypatch.setitem(bench.LIMITS, name, 21)
    with pytest.raises(ValueError, match="Candidate freeze drift"):
        api.reader.study.seals(api.reader.FREEZE, api.reader.SOURCE)


def test_paired_accounting_and_removals(api, report):
    sample = {cid: c for cid, c in report["cases"].items() if c["population"] in api.m.FRESH}
    example = {"recv_number": report["cases"]["recv_number"]}
    changes = api.differences(example)["recv_number"]["receivers/combined"]
    assert changes["unchanged"]["all"]["removed"] == ["tests/json5kit_test.py::test_json5_to_json"]
    assert api.inventory(example)["endpoints"]["development/combined"] == {}
    row = api.paired(sample)["receivers"]["unchanged"]["all"]
    assert len(row["paired"]) == len(row["omit"]) == 18
    assert row["signs"]["fp"] == dict(plus=0, minus=0, tied=18, p=None)
    assert api.signs([1, 2, 0, 1, 2])["p"] == 0.125


def test_eager_typing_guard(api):
    api.forward_references("def f(x: List['Type']): pass")
    with pytest.raises(ValueError, match="forward reference"):
        api.forward_references("def f(x: List['class']): pass")


def test_group_historical_aliases_by_verified_source(api, report):
    cases = report["cases"]
    archived = cases["recv_document"]
    assert archived["repository"] == "recv_document"
    row = api.projects({"recv_document": archived})["recv_document"]
    assert row["repository"] == "chireiden/python-ass"
    assert row["orders"] == archived["orders"]
    with pytest.raises(ValueError, match="Repository join"):
        api.projects({"recv_document": archived | dict(inputs_sha256="0" * 64)})

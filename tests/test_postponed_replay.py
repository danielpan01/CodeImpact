"""Guard the original labels, bilateral proof and separate release gates."""

from copy import deepcopy
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_postponed_imports")


def test_full_receipt_and_failed_transfer(study):
    report = study.replay(reverse=True)
    cases = report["cases"]
    io = cases["tomli_io"]
    direct = "tests/test_write_file.py::test_dump"
    assert len(io["removed"]) == 22 and io["whole_head"]["baseline"]["ranked_ids"][-1] == direct
    assert io["proof"][direct]["both_sites"] == [
        dict(call=[8, 8], client_import=[1, 1], export=[4, 4], function="dump")
    ]
    assert sum(len(row["both_sites"]) for key, row in io["proof"].items() if key != direct) == 24
    for key, row in io["proof"].items():
        assert row["before"]["typing_names"] == ["BinaryIO"]
        assert row["after"]["typing_names"] == ["IO"]
        assert all(
            c["function"] == ("dump" if key == direct else "dumps") for c in row["both_sites"]
        )
    assert len(cases["termcolor_rgb"]["whole_head"]["both"]["uncertain_selected"]) == 5
    assert cases["control-independent_reader"]["retained"] == ["test_api.py::test_call"]
    assert cases["control-companion"]["retained"] == ["test_api.py::test_call"]
    holdout = cases["tomli_load"]
    assert len(holdout["retained"]) == 13 and not holdout["removed"]
    assert all(
        w["distance"] == 4 and w["path_revision"] == "both" for w in holdout["witnesses"].values()
    )
    assert report["decision"] == dict(
        preservation_failures={},
        resource_failures=[],
        fresh_false_positives_removed={"tomli_load": []},
        promotion_supported=False,
    )


def test_promotion_requires_every_gate(study):
    report = study.budget.read(study.DATA, "first-result.json")
    cases = report["cases"]
    resources = report["resource_results"]
    fresh = cases["tomli_load"]
    fresh["removed"].append(fresh["retained"].pop())
    assert study.decision(cases, resources)["promotion_supported"]
    for field in [
        cases["control-independent_reader"]["lost_protected"],
        cases["termcolor_rgb"]["lost_protected"],
        cases["tomli_mapping"]["whole_head"]["lost_affected_slots"],
        cases["tomli_future"]["unchanged"]["lost_affected_slots"],
    ]:
        field.append(1)
        assert not study.decision(cases, resources)["promotion_supported"]
        field.clear()
    resources["traitlets"]["passed"] = False
    assert not study.decision(cases, resources)["promotion_supported"]


def test_search_and_source_drift(study):
    ledger = study.budget.read(study.DATA, "search.json")
    ledger["repositories"][0]["pairs"][2]["base"] = "0" * 40
    with pytest.raises(ValueError, match="History drift"):
        study.holdout.selection(ledger)
    labels = study.budget.read(study.DATA, "labels.json")
    case = study.budget.read(study.DATA, "tomli_load.json")
    labels["records"][labels["caller"]]["spans"]["base"][0] += 1
    with pytest.raises(ValueError, match="Invalid source label"):
        study.budget.validate_inputs(case, labels["records"], study.holdout.settings())


def test_resource_budget_uses_raw_samples(study):
    receipt = study.budget.read(study.DATA, "resources.json")
    for key in ("ns", "peak"):
        samples = deepcopy(receipt["cases"])
        for row in samples["tomli_io"]["samples"]["candidate"]:
            row[key] *= 2
        assert not study.assess(samples)["tomli_io"]["passed"]


def test_single_pass_and_large_early_exit(study, monkeypatch):
    analyze = study.analyzer.analyze
    calls = []

    def counted(*args, **kwargs):
        calls.append(1)
        return analyze(*args, **kwargs)

    monkeypatch.setattr(study.analyzer, "analyze", counted)
    cases = study.examples()
    assert not study.candidate.analyze(cases["ordinary"][0]).recommendations
    monkeypatch.setattr(
        study.candidate, "delta", lambda *args: pytest.fail("Unexpected provider scan")
    )
    assert study.candidate.analyze(cases["bound"][0]).recommendations
    assert len(calls) == 2

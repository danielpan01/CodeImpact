"""Source freeze, two revision witnesses and first-pick comparison for shortuuid."""

import shutil
from importlib import import_module
from pathlib import Path

import pytest

PREFIX = "shortuuid/test_shortuuid.py::"
INSTANCE = PREFIX + "ClassShortUUIDTest.test_random"
ALIAS = PREFIX + "LegacyShortUUIDTest.test_random"


@pytest.fixture
def bench(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_heldout_ranking")


def test_whole_head_ties_unchanged_universe_and_projection(bench):
    result = bench.replay(reverse=True)
    assert result == bench.replay()
    assert result["uncertain"] == result["unreviewed"] == []
    old, new = (result["engines"][k] for k in ("predecessor", "merged"))
    assert old["revision"] != new["revision"]
    assert old["full"] == new["full"]
    assert (
        old["production_only_sha256"]
        == new["production_only_sha256"]
        == new["full"]["report_sha256"]
    )
    full = new["full"]
    assert len(full["selected"]) == 19
    assert full["selected"] == result["unchanged_and_whole_head"]
    assert not full["missed_affected"]
    assert full["selected"][0] == PREFIX + "ClassShortUUIDTest.test_alphabet"
    assert full["selected"][5] == INSTANCE and full["selected"][15] == ALIAS
    for k in bench.budget.BUDGETS:
        row = full["budgets"][str(k)]["combined"]
        assert row["picks"] == sorted(full["selected"])[:k]
        assert row["affected_picks"] == ([INSTANCE] if k == 10 else [])
        assert row["missed_affected"] == ([ALIAS] if k == 10 else [INSTANCE, ALIAS])
        assert row["uncertain_picks"] == []


def test_constructor_call_does_not_count_as_method_evidence(bench):
    full = bench.replay()["engines"]["merged"]["full"]
    for row in full["witnesses"].values():
        assert (row["score"], row["kind"], row["path_revision"]) == (40, "conservative", "both")
        assert row["evidence_path"][-1] == "shortuuid/main.py::<module>"
    for sid, bypass, kinds in (
        (INSTANCE, "ClassShortUUIDTest.test_alphabet", ["call", "module"]),
        (ALIAS, "LegacyShortUUIDTest.test_generation", ["module", "import"]),
    ):
        for test in (sid, PREFIX + bypass):
            row = full["witnesses"][test]
            edges = [full["evidence_edges"][eid] for eid in row["evidence_edges"]]
            assert [e["kind"] for e in edges] == kinds
            assert all(e["before"] and e["after"] for e in edges)


@pytest.mark.parametrize(
    "filename", ["case.json", "labels.json", "freeze.json", "first-result.json"]
)
def test_frozen_bytes_are_mandatory(bench, tmp_path, filename):
    directory = shutil.copytree(bench.DATA, tmp_path / "copy")
    with (directory / filename).open("ab") as out:
        out.write(b" ")
    with pytest.raises(ValueError, match="(?i)drift"):
        bench.replay(directory)


def test_incomplete_review_or_companion_data(bench):
    case = bench.budget.read(bench.DATA, "case.json")
    review = bench.budget.read(bench.DATA, "labels.json")
    ledger = bench.budget.read(bench.DATA, "search.json")
    license_text = (bench.DATA / "COPYING").read_text()
    settings = bench.budget.read(bench.DATA, "freeze.json")["settings"]
    with pytest.raises(ValueError, match="Incomplete head labels"):
        bench.budget.validate_inputs(case, {}, settings)
    review["ranges"]["random"]["base"] = [102, 10000]
    with pytest.raises(ValueError, match="Invalid range"):
        bench.check_capture(case, review, ledger, license_text)
    review["ranges"]["random"]["base"] = [102, 108]
    del case["review_data"]["head"]["README.md"]
    with pytest.raises(ValueError, match="Incomplete capture"):
        bench.check_capture(case, review, ledger, license_text)


def test_unsubstantiated_revision_rejected_before_comparison(bench, monkeypatch):
    analyze = bench.analyzer.analyze

    def damage(*args, **kwargs):
        report = analyze(*args, **kwargs)
        report.edges[0].before.clear()
        return report

    monkeypatch.setattr(bench.analyzer, "analyze", damage)
    with pytest.raises(ValueError, match="revision evidence"):
        bench.replay()


def test_fresh_ranking_drift_fails_even_with_valid_receipt(bench, monkeypatch):
    rank = bench.ranked

    def altered(*args, **kwargs):
        result = rank(*args, **kwargs)
        result["budgets"]["1"]["combined"]["picks"] = [INSTANCE]
        return result

    monkeypatch.setattr(bench, "ranked", altered)
    with pytest.raises(ValueError, match="Held-out ranking drift"):
        bench.replay()

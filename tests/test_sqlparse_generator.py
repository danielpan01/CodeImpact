"""Source integrity, projection isolation and partial-label accounting."""

import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def bench(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_sqlparse_generator")


def audit(bench):
    return next(
        r["source_audit"]
        for r in json.loads(bench.SEARCH.read_bytes())["repositories"]
        if r["repository"] == "andialbrecht/sqlparse"
    )


def test_commit_and_complete_sources(bench):
    case = bench.budget.read(bench.DATA, "case.json")
    head = case["inputs"]["head"]["files"]
    del head["tests/conftest.py"]
    with pytest.raises(ValueError, match="complete supported"):
        bench.verify_capture(case, audit(bench))
    case = bench.budget.read(bench.DATA, "case.json")
    case["revisions"]["base"]["raw_commit_base64"] = case["revisions"]["head"]["raw_commit_base64"]
    with pytest.raises(ValueError, match="commit provenance"):
        bench.verify_capture(case, audit(bench))


def test_projections_keep_every_other_source_at_base(bench):
    case = bench.budget.read(bench.DATA, "case.json")
    upstream = bench.verify_capture(case, audit(bench))
    for name, pair in bench.projections(upstream):
        if name != "upstream_full":
            path = bench.PARTS[name]
            assert pair.head.files == upstream.base.files | {path: upstream.head.files[path]}
    upstream.head.files["other.py"] = ""
    with pytest.raises(ValueError, match="inventory drift"):
        list(bench.projections(upstream))


def test_unreviewed_picks_spend_budget_without_becoming_negative(bench):
    picks = bench.budget_picks(
        {"a": {"score": 10}, "b": {"score": 10}, "d": {"score": 1}},
        {"b": "affected", "c": "unaffected", "d": "uncertain"},
    )
    one, three = picks["1"], picks["3"]
    assert one["picks"] == one["unreviewed_picks"] == ["a"]
    assert one["precision"]["value"] is None and one["recall"]["value"] == 0
    assert one["missed_affected"] == ["b"] and one["unused_slots"] == 0
    assert three["uncertain_picks"] == ["d"] and three["precision"]["value"] == 1
    assert picks["10"]["unused_slots"] == 7


def test_first_result_source_trace_and_authored_close(bench):
    result = bench.replay()
    isolated = result["upstream_and_projections"]["splitter_only"]
    first, second, third = isolated["source_trace"]
    (eid,) = first["edges"]
    witness = isolated["typed_edges"][eid]
    assert witness["kind"] == "call" and witness["before"] and witness["after"]
    assert not second["edges"] and not third["edges"]
    assert isolated["witnesses"][bench.STREAM]["kind"] == "conservative"
    assert len(isolated["unreviewed_ids"]) == 267
    assert result["authored"]["all_head_budgets"]["1"]["unnecessary_picks"] == [
        "tests/test_reader.py::test_close"
    ]


def test_receipt_drift(bench, tmp_path):
    (tmp_path / "first-result.json").write_text("{}")
    with pytest.raises(ValueError, match="First measurement drift"):
        bench.replay(tmp_path)

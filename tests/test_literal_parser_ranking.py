"""Check the source freeze, independent edits, controls and first budget receipt."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def bench(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_literal_parser_ranking")


def test_operation_controls_and_collected_rows(bench):
    ops = bench.budget.read(bench.DATA, "operations.json")
    bib = bench.labels_for(
        bench.budget.read(bench.DATA, "bibtexparser-labels.json"), ops["bibtexparser"]
    )
    base = "tests/splitter_tests/"
    assert bib["block_start"][base + "test_splitter_basic.py::test_entry"] == "affected"
    string_only = base + "test_splitter_string.py::test_parse_empty_string"
    assert bib["block_start"][string_only] == "affected"
    assert bib["raw_entry"][string_only] == "unaffected"
    assert set(bib["companion"].values()) == {"unaffected"}
    ini = bench.labels_for(bench.budget.read(bench.DATA, "iniconfig-labels.json"), ops["iniconfig"])
    assert ini["delimiter"]["test_iniconfig.py::test_parse_empty"] == "unaffected"
    assert ini["companion"]["test_iniconfig.py::test_tokenize"] == "affected"


def test_reconstructs_both_production_edits_and_separates_companion(bench):
    case = bench.budget.read(bench.DATA, "bibtexparser.json")
    req = bench.budget.AnalysisRequest.model_validate(case["inputs"])
    spec = bench.budget.read(bench.DATA, "operations.json")["bibtexparser"]
    scopes = dict(bench.projections(req, spec))
    prod, test = spec["production"], spec["companion"]
    for name, line in (("block_start", 257), ("raw_entry", 398)):
        items = scopes[name].head.files
        assert items[test] == req.base.files[test]
        assert [
            i
            for i, (a, b) in enumerate(
                zip(items[prod].splitlines(), req.base.files[prod].splitlines(), strict=True), 1
            )
            if a != b
        ] == [line]
    assert scopes["companion"].head.files[prod] == req.base.files[prod]
    del spec["operations"]["raw_entry"]
    with pytest.raises(ValueError, match="reconstruct"):
        dict(bench.projections(req, spec))


def test_receipt_exact_paths_and_undefined_companion_recall(bench):
    cases = bench.replay()["cases"]
    profile = cases["bibtexparser"]["raw_entry"]
    path = "tests/splitter_tests/test_splitter_basic.py"
    row = profile["witnesses"][path + "::test_entry"]
    assert row["evidence_path"] == [
        path + "::test_entry",
        path + "::<module>",
        "bibtexparser/splitter.py::<module>",
    ]
    assert row["path_revision"] == "both" and row["kind"] == "conservative"
    assert cases["bibtexparser"]["companion"]["budgets"]["1"]["combined"]["recall"]["value"] is None
    assert cases["iniconfig"]["companion"]["budgets"]["10"]["combined"]["missed_affected"] == [
        "test_iniconfig.py::test_tokenize"
    ]


def test_tampered_freeze_and_first_result_fail_before_analysis(bench, tmp_path):
    (tmp_path / "freeze.json").write_text("{}")
    (tmp_path / "first-result.json").write_text("{}")
    with pytest.raises(ValueError, match="freeze drift"):
        bench.measure(tmp_path)
    with pytest.raises(ValueError, match="measurement drift"):
        bench.replay(tmp_path)


def test_source_exclusions_require_both_control_labels(bench):
    spec = {"operations": {"parser": {}}}
    records = {
        "case.py::test_one": {
            "label": "affected",
            "direct_edit": False,
            "operations": {"parser": "affected", "companion": "unaffected"},
            "companion_rationale": "No changed row.",
        }
    }
    with pytest.raises(ValueError, match="positive/bypass"):
        bench.labels_for(records, spec)

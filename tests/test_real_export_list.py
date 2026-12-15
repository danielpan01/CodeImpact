"""Frozen Multidict rankings, source integrity and failure modes."""

import shutil
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_real_export_list")


def test_frozen_export_ranking_and_revision_paths(gate):
    result = gate.replay(reverse=True)
    assert result["unchanged_equals_whole_head"] and not result["unreviewed"]
    assert set(result["engines"]) == {"predecessor", "merged"}
    (digest,) = result["reports"]
    for name, engine in result["engines"].items():
        assert engine["revision"] == gate.ENGINES[name][0]
        assert engine["reports"] == {"full": digest, "production_only": digest}
    report = result["reports"][digest]
    rows = report["witnesses"]
    assert len(rows) == 332
    assert {(r["score"], r["kind"], r["path_revision"]) for r in rows.values()} == {
        (40, "conservative", "both")
    }
    ranking = report["ranking"]
    assert ranking["ranked_ids"] == sorted(rows)
    assert report["ranks"] == {gate.READER: 126, gate.BYPASS: 1}
    assert ranking["ranked_ids"][125] == gate.READER
    assert ranking["first"]["symbol"] == gate.BYPASS
    assert ranking["uncapped"]["counts"] == {
        "tp": 1,
        "fp": 327,
        "fn": 0,
        "tn": 21,
        "uncertain_selected": 4,
        "uncertain_unselected": 1,
    }
    for k, classified in ((1, 1), (3, 3), (5, 4), (10, 8)):
        budget = ranking["budgets"][str(k)]
        assert budget["picks"] == sorted(rows)[:k]
        assert budget["missed_affected"] == [gate.READER]
        assert len(budget["uncertain_picks"]) == k - classified
        assert budget["precision"] == {"numerator": 0, "denominator": classified, "value": 0}
        assert budget["recall"] == {"numerator": 0, "denominator": 1, "value": 0}
        assert result["budget_changes"][str(k)] == {"added": [], "displaced": []}
    for sid, definition, imports in ((gate.READER, 69, [15, 16]), (gate.BYPASS, 11, [3])):
        path = sid.split("::")[0]
        assert rows[sid]["evidence_path"] == [sid, path + "::<module>", gate.PACKAGE + "::<module>"]
        local, package = (report["evidence_edges"][e] for e in rows[sid]["evidence_edges"])
        assert (local["kind"], package["kind"]) == ("module", "import")
        for rev, end in (("before", 59), ("after", 60)):
            assert local[rev][0]["location"]["line"] == definition
            assert [s["location"]["line"] for s in package[rev]] == imports
            assert all(s["target_location"]["end_line"] == end for s in package[rev])


@pytest.mark.parametrize(
    "file",
    [
        "PROTOCOL.md",
        "search.json",
        "case.json",
        "labels.json",
        "freeze.json",
        "LICENSE",
        "Apache-2.0.txt",
        "first-result.json",
    ],
)
def test_protected_inputs_and_result(gate, tmp_path, file):
    directory = shutil.copytree(gate.DATA, tmp_path / "copy")
    with (directory / file).open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError, match="drift"):
        gate.replay(directory)


@pytest.mark.parametrize("change", ["order", "chain", "stop"])
def test_protocol_and_stop(gate, change):
    ledger = gate.read(gate.DATA, "search.json")
    if change == "order":
        ledger["searches"].reverse()
    elif change == "chain":
        ledger["searches"][0]["pairs"][1]["base"] = "0" * 40
    else:
        ledger["searches"][-1]["pairs"].pop()
    with pytest.raises(ValueError, match="order|chain"):
        gate.check_search(ledger, (gate.DATA / "PROTOCOL.md").read_text())


@pytest.mark.parametrize("change", ["label", "range", "review", "companion", "export"])
def test_review_coverage_and_projection(gate, change):
    case = gate.read(gate.DATA, "case.json")
    review = gate.read(gate.DATA, "labels.json")
    pair = gate.read(gate.DATA, "search.json")["searches"][-1]["pairs"][-1]
    if change == "label":
        review["records"].pop(gate.READER)
    elif change == "range":
        review["ranges"]["reader_rows"]["base"] = [79, 900]
    elif change == "review":
        review["independent_review"] = "complete"
    elif change == "companion":
        pair["production"].append("tests/test_abc.py")
    else:
        files = case["inputs"]["head"]["files"]
        files[gate.PACKAGE] = files[gate.PACKAGE].replace('"CIMultiDict",', '"another",', 1)
    with pytest.raises(ValueError, match="review|range|Review|projection"):
        gate.check_case(case, review, pair, (gate.DATA / "LICENSE").read_text())


@pytest.mark.parametrize("engine", ["predecessor", "merged"])
def test_engine_hash_enforced(gate, engine):
    freeze = gate.read(gate.DATA, "freeze.json")
    freeze["engines"][engine]["sources"]["src/codeimpact/analyzer.py"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="source drift"):
        gate.check_engines(freeze)


@pytest.mark.parametrize("field", ["witness", "budget"])
def test_replay_checks_more_than_report_digest(gate, monkeypatch, field):
    result = gate.read(gate.DATA, "first-result.json")
    report = next(iter(result["reports"].values()))
    if field == "witness":
        eid = report["witnesses"][gate.READER]["evidence_edges"][0]
        report["evidence_edges"][eid]["after"] = []
    else:
        report["ranking"]["budgets"]["1"]["picks"] = [gate.READER]
    monkeypatch.setattr(gate, "measure", lambda *a, **kwargs: result)
    with pytest.raises(ValueError, match="Ranking or evidence drift"):
        gate.replay()

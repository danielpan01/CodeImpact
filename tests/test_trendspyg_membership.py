"""Protect the controlled export edit, conditional assertions and first measurement."""

import ast
import shutil
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_trendspyg_membership")


def test_head_derived_pair_and_literal_reader(gate):
    original = gate.budget.read(gate.DATA, "case.json")
    request, _, labels = gate.inputs()
    assert "tests/test_monitor.py" not in original["inputs"]["base"]["files"]
    assert request.head.files == original["inputs"]["head"]["files"]
    assert len(request.head.files) == len(request.base.files) == 37
    assert len(labels) == 359
    assert [sid for sid, label in labels.items() if label == "affected"] == [gate.READER]
    assert labels[gate.BYPASS] == "unaffected"
    review = gate.budget.read(gate.DATA, "labels.json")
    assert review["runtime_outcomes"] is None and review["independent_review"] == "pending"
    for side in ("base", "head"):
        files = getattr(request, side).files
        reader = ast.parse(files["tests/test_monitor.py"])
        assert any(n.lineno == 12 and ast.unparse(n) == "import trendspyg" for n in reader.body)
        (loop,) = [n for n in ast.walk(reader) if isinstance(n, ast.For) and n.lineno == 224]
        assert isinstance(loop.iter, ast.Tuple) and loop.target.id == "name"
        assert tuple(v.value for v in loop.iter.elts) == gate.NAMES
        assert [(s.lineno, ast.unparse(s)) for s in loop.body] == [
            (225, "assert hasattr(trendspyg, name)"),
            (226, "assert name in trendspyg.__all__"),
        ]
        trace = review["trace"][side]["loop"]
        assert all(row["hasattr_if_reached"] for row in trace)
        assert [row["assertion_if_reached"] for row in trace] == [side == "head"] * 4
        assert [row["reached_on_normal_assertion_path"] for row in trace] == [
            True,
            *([side == "head"] * 3),
        ]
        bypass = ast.parse(files["tests/test_async_mocked.py"])
        (fn,) = [n for n in ast.walk(bypass) if isinstance(n, ast.FunctionDef) and n.lineno == 16]
        assert [(s.lineno, ast.unparse(s)) for s in fn.body[1:]] == [
            (18, "from trendspyg import download_google_trends_rss_async"),
            (20, "assert callable(download_google_trends_rss_async)"),
        ]


@pytest.mark.parametrize("side", ["base", "head"])
def test_original_source_tampering_even_outside_the_projection(gate, side):
    case = gate.budget.read(gate.DATA, "case.json")
    case["inputs"][side]["files"][gate.INIT] += "\n"
    policy = gate.budget.read(gate.DATA, "freeze.json")["settings"]["policy"]
    with pytest.raises(ValueError, match="Source blob hash"):
        gate.upstream_head(case, (gate.DATA / "LICENSE").read_text(), policy)


def test_reject_edits_beyond_the_four_entries(gate):
    request, _, _ = gate.inputs()
    base, head = request.base.files, request.head.files
    init = base[gate.INIT]
    for change in (
        {gate.INIT: init.replace("from .monitor", "from .other")},
        {gate.INIT: init.replace('    "__version__",\n', "")},
        {gate.INIT: head[gate.INIT]},
        {"tests/test_monitor.py": ""},
        {"trendspyg/monitor.py": ""},
        {"added.py": ""},
    ):
        with pytest.raises(ValueError, match="outside four export entries"):
            gate.check_pair(base | change, head)


@pytest.mark.parametrize(
    "filename",
    [
        "case.json",
        "projection.json",
        "labels.json",
        "freeze.json",
        "LICENSE",
        "PROTOCOL.md",
        "first-result.json",
    ],
)
def test_reject_modified_receipts(gate, tmp_path, filename):
    root = shutil.copytree(gate.DATA, tmp_path / "case")
    path = root / filename
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="drift"):
        gate.replay(root)


@pytest.mark.parametrize("change", ["order", "site"])
def test_reject_measured_drift_with_unchanged_counts(gate, monkeypatch, change):
    result = gate.budget.read(gate.DATA, "first-result.json")
    report = result["reports"][result["engines"]["merged"]["report"]]
    if change == "order":
        report["ranking"]["budgets"]["3"]["picks"].reverse()
    else:
        edge = report["witnesses"][gate.READER]["evidence_edges"][1]
        report["evidence_edges"][edge]["after"][0]["location"]["line"] += 1
    monkeypatch.setattr(gate, "measure", lambda directory, *, reverse: result)
    with pytest.raises(ValueError, match="Ranking or evidence drift"):
        gate.replay()


def test_replay_both_engines_with_reordered_files(gate):
    result = gate.replay(reverse=True)
    assert result["engines"]["predecessor"]["report"] == result["engines"]["merged"]["report"]
    (report,) = result["reports"].values()
    assert report["ranks"] == {gate.READER: 55, gate.BYPASS: 1}
    for sid, score, sites in (
        (gate.READER, 40, [("module", 223), ("import", 12)]),
        (gate.BYPASS, 50, [("import", 18)]),
    ):
        row = report["witnesses"][sid]
        assert (row["score"], row["kind"], row["path_revision"]) == (score, "conservative", "both")
        edges = [report["evidence_edges"][eid] for eid in row["evidence_edges"]]
        for side, end in (("before", 105), ("after", 109)):
            assert [(e["kind"], e[side][0]["location"]["line"]) for e in edges] == sites
            assert edges[-1][side][0]["target_location"] == {
                "path": gate.INIT,
                "line": 1,
                "end_line": end,
            }
    ranking = report["ranking"]
    assert ranking["uncapped"]["counts"] == {
        "tp": 1,
        "fp": 159,
        "fn": 0,
        "tn": 199,
        "uncertain_selected": 0,
        "uncertain_unselected": 0,
    }
    for k in ("1", "3", "5", "10"):
        row = ranking["budgets"][k]
        assert row["missed_affected"] == [gate.READER]
        assert row["picks"] == row["unnecessary_picks"] == ranking["ranked_ids"][: int(k)]
        assert row["uncertain_picks"] == []
        assert row["precision"]["value"] == row["recall"]["value"] == 0
        assert result["budget_changes"][k] == {"entered": [], "displaced": []}

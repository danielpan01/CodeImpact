"""Generator creation and body execution require different evidence."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

DATA = Path(__file__).resolve().parents[1] / "datasets"
ENTRY = "flow/__init__.py::read"
METHOD = "flow/engine/steps.py::Layers.rows"
OWNER = "flow/engine/steps.py"
CONSUMER = "test_rows.py::test_consume"
CLOSE = "test_rows.py::test_close"


def request(dataset):
    case = json.loads((DATA / dataset).read_bytes())
    return AnalysisRequest(label="outer", **case["inputs"])


def link(report, source=ENTRY, target=METHOD):
    return next(
        (e for e in report.edges if (e.source, e.target, e.kind) == (source, target, "call")), None
    )


def test_archived_sqlparse_outer_return_site_in_each_revision(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(DATA.parent))
    frozen = import_module("scripts.frozen_v8.outer_generator_analyzer")
    req = request("sqlparse-generator-v1/case.json")
    report = frozen.analyze(req)
    validate_report(req, report, indexer=frozen.build_index)
    run = "sqlparse/engine/filter_stack.py::FilterStack.run"
    edge = link(report, "sqlparse/__init__.py::parsestream", run)
    assert edge is not None
    for side in (edge.before, edge.after):
        assert [(v.location.path, v.location.line, v.location.end_line) for v in side] == [
            ("sqlparse/__init__.py", 42, 42)
        ]
    assert not link(report, run, "sqlparse/engine/statement_splitter.py::StatementSplitter.process")


def test_only_the_advancing_caller_gets_method_execution_evidence():
    req = request("outer-generator-v1/authored.json")
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[CONSUMER].evidence_path == [CONSUMER, ENTRY, METHOD]
    assert rows[CONSUMER].path_revision == "both"
    assert METHOD not in rows[CLOSE].evidence_path and rows[CLOSE].score < rows[CONSUMER].score


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        ("flow/engine/__init__.py", "import Layers", "import Layers\nLayers = replacement"),
        (
            "flow/__init__.py",
            "from flow import engine",
            "from flow import engine\nimport unknown_setup",
        ),
        ("flow/__init__.py", "stack.enable()", "stack.enable()\n    stack = other()"),
        (OWNER, "self.enabled = True", "self.rows = replacement"),
        (
            OWNER,
            "class Layers:",
            "class Layers:\n    def __new__(cls):\n        return replacement()",
        ),
        ("test_rows.py", "assert list(rows) == [1]", "rows.close()"),
        ("test_rows.py", "import flow", "import flow\nlist = replacement"),
    ],
)
def test_incomplete_proof_declines(path, old, new):
    req = request("outer-generator-v1/authored.json")
    for side in (req.base, req.head):
        side.files[path] = side.files[path].replace(old, new)
    assert link(analyze(req)) is None


def test_execution_witness_only_uses_the_revision_with_the_bound_export():
    req = request("outer-generator-v1/authored.json")
    req.base.files["flow/engine/__init__.py"] += "Layers = other\n"
    report = analyze(req)
    validate_report(req, report)
    edge = link(report)
    assert edge and not edge.before and edge.after
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[CONSUMER].evidence_path == [CONSUMER, ENTRY, METHOD]
    assert rows[CONSUMER].path_revision == "after"
    assert METHOD not in rows[CLOSE].evidence_path


def test_opposite_revision_cannot_borrow_another_consumers_edge():
    req = request("outer-generator-v1/authored.json")
    # One other caller advances the generator in both revisions. Its edge is
    # available in the graph, but it cannot establish execution for test_consume.
    for side in (req.base, req.head):
        side.files["test_rows.py"] += (
            '\ndef test_peer():\n    rows = flow.read("x")\n    assert list(rows) == [1]\n'
        )
    req.base.files["test_rows.py"] = req.base.files["test_rows.py"].replace(
        "assert list(rows) == [1]", "rows.close()", 1
    )
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert METHOD not in rows[CONSUMER].evidence_path
    assert rows["test_rows.py::test_peer"].evidence_path[-1] == METHOD
    assert rows[CONSUMER].reason == "Test itself changed"


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (
            "sqlparse/engine/__init__.py",
            "import FilterStack",
            "import FilterStack\nFilterStack = replacement",
        ),
        ("sqlparse/engine/filter_stack.py", "self._grouping = True", "self.run = another"),
        ("sqlparse/__init__.py", "stack.enable_grouping()", "stack = other()"),
        (
            "sqlparse/engine/__init__.py",
            "from sqlparse.engine import grouping",
            "import opaque\nfrom sqlparse.engine import grouping",
        ),
    ],
)
def test_sqlparse_binding_failures_in_both_captured_revisions(path, old, new):
    req = request("sqlparse-generator-v1/case.json")
    for side in (req.base, req.head):
        assert old in side.files[path]
        side.files[path] = side.files[path].replace(old, new)
    assert not link(
        analyze(req),
        "sqlparse/__init__.py::parsestream",
        "sqlparse/engine/filter_stack.py::FilterStack.run",
    )


def test_successor_preserves_ranked_real_witnesses(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(DATA.parent))
    gate = import_module("scripts.evaluate_outer_generator")
    result = gate.replay()
    for row in result["upstream_and_projections"].values():
        assert not (row["added"] or row["removed"] or row["changed_witnesses"])
        assert len(row["edge_delta"]) == 1 and not row["source_trace"][-1]["edges"]
        for callers in row["consumers"].values():
            assert len(callers) == 3
            assert (
                callers[gate.baseline.STREAM]["call_line"],
                callers[gate.baseline.STREAM]["advance_line"],
            ) == (124, 126)
    assert result["authored_outer"]["all_head_budgets"]["1"]["picks"] == [CONSUMER]

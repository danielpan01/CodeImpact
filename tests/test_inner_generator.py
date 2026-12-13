"""An advancing outer iterator must deliver a real token to the edited inner decision."""

import ast
import json
from pathlib import Path

import pytest
from test_eager_sql import CURRENT_EAGER

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = "sqlparse/__init__.py"
STACK = "sqlparse/engine/filter_stack.py"
SPLITTER = "sqlparse/engine/statement_splitter.py"
TESTS = "tests/test_split.py"
ENTRY = PUBLIC + "::parsestream"
RUN = STACK + "::FilterStack.run"
PROCESS = SPLITTER + "::StatementSplitter.process"
STREAM = TESTS + "::test_split_stream"
CONSUMERS = {
    STREAM,
    TESTS + "::test_split_encoding_parsestream",
    TESTS + "::test_split_unicode_parsestream",
}


def request():
    data = json.loads((ROOT / "datasets/sqlparse-generator-v1/case.json").read_bytes())
    return AnalysisRequest(label="inner", **data["inputs"])


def edge(report):
    return next(
        (e for e in report.edges if (e.source, e.target, e.kind) == (RUN, PROCESS, "call")), None
    )


def test_both_revisions_advance_the_splitter_for_each_reviewed_stream():
    req = request()
    report = analyze(req)
    validate_report(req, report)
    link = edge(report)
    assert link is not None
    for side, end in ((link.before, 107), (link.after, 112)):
        assert [
            (
                item.location.path,
                item.location.line,
                item.location.end_line,
                item.target_location.path,
                item.target_location.line,
                item.target_location.end_line,
            )
            for item in side
        ] == [(STACK, 34, 34, SPLITTER, 79, end)]
    rows = {r.symbol: r for r in report.recommendations if r.evidence_path[-1] == PROCESS}
    assert set(rows) == CONSUMERS | CURRENT_EAGER.keys()
    for sid in CONSUMERS:
        row = rows[sid]
        assert row.evidence_path == [sid, ENTRY, RUN, PROCESS]
        assert row.reason == "Resolved call path" and row.path_revision == "both"


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (STACK, "for stmt in stream:", "for stmt in ():"),
        (
            STACK,
            "from sqlparse.engine.statement_splitter import StatementSplitter",
            "from sqlparse.engine.statement_splitter import StatementSplitter\n"
            "StatementSplitter = other",
        ),
        (STACK, "StatementSplitter().process(stream)", "StatementSplitter().process(())"),
        (STACK, "for stmt in stream:", "stream = []\n        for stmt in stream:"),
        (SPLITTER, "self._reset()", "self.process = substitute\n        self._reset()"),
    ],
)
def test_unproved_advancement_cannot_supply_execution(path, old, new):
    req = request()
    for snapshot in (req.base, req.head):
        assert old in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(old, new, 1)
        ast.parse(snapshot.files[path])
    row = next(r for r in analyze(req).recommendations if r.symbol == STREAM)
    assert PROCESS not in row.evidence_path


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("assert len(list(stmts)) == 2", "stmts.close()"),
        ('StringIO("SELECT 1; SELECT 2;")', 'StringIO("")'),
    ],
)
def test_a_caller_cannot_borrow_execution_from_its_advancing_neighbors(old, new):
    req = request()
    for snapshot in (req.base, req.head):
        assert old in snapshot.files[TESTS]
        snapshot.files[TESTS] = snapshot.files[TESTS].replace(old, new, 1)
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[STREAM].reason == "Conservative module/import dependency"
    assert PROCESS not in rows[STREAM].evidence_path
    for sid in CONSUMERS - {STREAM}:
        assert rows[sid].evidence_path == [sid, ENTRY, RUN, PROCESS]
        assert rows[sid].path_revision == "both"


def test_caller_that_stops_advancing_keeps_direct_edit_precedence():
    req = request()
    req.head.files[TESTS] = req.head.files[TESTS].replace(
        "assert len(list(stmts)) == 2", "stmts.close()", 1
    )
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[STREAM].reason == "Test itself changed"
    assert rows[STREAM].evidence_path == [STREAM]
    for sid in CONSUMERS - {STREAM}:
        assert rows[sid].evidence_path == [sid, ENTRY, RUN, PROCESS]
        assert rows[sid].path_revision == "both"


@pytest.mark.parametrize("broken", ["base", "head"])
def test_inner_execution_can_be_proved_in_one_revision(broken):
    req = request()
    unsupported = getattr(req, broken)
    unsupported.files[STACK] = unsupported.files[STACK].replace(
        "for stmt in stream:", "for stmt in ():"
    )
    report = analyze(req)
    validate_report(req, report)
    row = next(r for r in report.recommendations if r.symbol == STREAM)
    assert row.evidence_path == [STREAM, ENTRY, RUN, PROCESS]
    assert row.path_revision == ("after" if broken == "base" else "before")


def test_live_creation_edge_does_not_prove_an_unrelated_edit():
    req = request()
    req.head.files[SPLITTER] = req.head.files[SPLITTER].replace(
        "yield sql.Statement(self.tokens)", "yield replacement(self.tokens)", 1
    )
    report = analyze(req)
    assert edge(report).before
    row = next(r for r in report.recommendations if r.symbol == STREAM)
    assert PROCESS not in row.evidence_path


def test_short_circuited_punctuation_edit_cannot_borrow_the_first_tokens_witness():
    req = request()
    req.head.files[SPLITTER] = req.base.files[SPLITTER].replace("value == ';'", "value == '!'")
    report = analyze(req)
    assert edge(report).before
    row = next(r for r in report.recommendations if r.symbol == STREAM)
    assert PROCESS not in row.evidence_path


def test_receipt_pins_the_whole_head_and_reviewed_budgets(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_inner_generator")
    result = gate.replay()
    for name, scope in result["upstream_and_projections"].items():
        reaches_edit = name in {"upstream_full", "splitter_only"}
        assert not (scope["added"] or scope["removed"])
        assert set(scope["changed_witnesses"]) == (CONSUMERS if reaches_edit else set())
        for side in ("base", "head"):
            assert set(scope["advance_witnesses"][side]) == CONSUMERS
            w = scope["advance_witnesses"][side][STREAM]
            assert (w["lex"], w["create"], w["advance"]) == (29, 34, 37)
            assert w["condition"] == ([106, 107] if reaches_edit and side == "head" else [102, 102])
        for k in ("1", "3", "5", "10"):
            assert len(scope["all_head_budgets"][k]["picks"]) == int(k)
            assert not scope["reviewed_unchanged_budgets"][k]["unreviewed_picks"]


def test_receipt_tampering_fails_before_measurement(monkeypatch, tmp_path):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_inner_generator")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    (tmp_path / "successor.json").write_text("{}")
    with pytest.raises(ValueError, match="Inner first result drift"):
        gate.replay()

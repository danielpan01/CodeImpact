"""Advancement must belong to this eager caller, input and source revision."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/sqlparse-generator-v1"
TESTS = "tests/test_split.py"
PUBLIC = "sqlparse/__init__.py"
STACK = "sqlparse/engine/filter_stack.py"
SPLITTER = "sqlparse/engine/statement_splitter.py"
RULES = "sqlparse/keywords.py"
TABLE = RULES + "::<module>"
RUN = STACK + "::FilterStack.run"
PROCESS = SPLITTER + "::StatementSplitter.process"
PARSE = PUBLIC + "::parse"
SPLIT = PUBLIC + "::split"
ENTRY = PUBLIC + "::parsestream"
TEST = TESTS + "::test_split_"
GO = TEST + "go"
PARSED = {"backslash": 21, "comment_end_of_line": 86, "comment_with_umlaut": 78}
SPLIT_TEXT = {
    "casewhen": 96,
    "simple": 142,
    "ignores_empty_newlines": 149,
    "quotes_with_new_line": 156,
}
EAGER = {TEST + name: line for name, line in (PARSED | SPLIT_TEXT).items()}
UNREVIEWED = {
    "tests/test_parse.py::test_parse_tokenize": 13,
    "tests/test_regressions.py::test_issue13": 22,
}
ORIGINAL_EAGER = EAGER | UNREVIEWED
CURRENT_EAGER = ORIGINAL_EAGER | {TEST + "semicolon": 14}


def pair(only=None):
    req = AnalysisRequest(**json.loads((DATA / "case.json").read_bytes())["inputs"])
    if only:
        req.head.files = req.base.files | {only: req.head.files[only]}
    return req


def replace(req, path, old, new):
    for snap in (req.base, req.head):
        assert old in snap.files[path]
        snap.files[path] = snap.files[path].replace(old, new, 1)
        ast.parse(snap.files[path])


def test_known_text_eagerly_reaches_splitter_and_attempts_head_rule():
    req = pair()
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    edges = {e.id: e for e in report.edges}
    for sid, line in CURRENT_EAGER.items():
        row = rows[sid]
        wrappers = [PARSE, ENTRY] if sid.removeprefix(TEST) not in SPLIT_TEXT else [SPLIT]
        assert row.evidence_path == [sid, *wrappers, RUN, PROCESS]
        assert row.reason == "Resolved call path" and row.path_revision == "both"
        assert row.score == (51 if len(wrappers) == 2 else 61)
        hops = [edges[key] for key in row.evidence_edges]
        assert all(e.kind == "call" and e.revision == "both" for e in hops)
        for side in ("before", "after"):
            expected = [line, 30, 42, 34] if len(wrappers) == 2 else [line, 72, 34]
            assert [getattr(e, side)[0].location.line for e in hops] == expected
        rule = next(e for e in edges.values() if e.source == sid and e.target == TABLE)
        assert rule.kind == "module" and rule.revision == "after"
        assert rule.after[0].location.line == line
        assert "rejected" in rule.after[0].text and "keywords.py:81" in rule.after[0].text
    assert rows[GO].evidence_path == [GO]
    reviewed = json.loads((ROOT / "datasets/split-registration-v1/review.json").read_bytes())[
        "records"
    ]
    uncertain = {sid for sid, r in reviewed.items() if r["upstream_full"] == "uncertain"}
    assert len(uncertain) == 7
    for sid in uncertain:
        assert rows[sid].reason == "Conservative module/import dependency"
        assert rows[sid].score == 17 and rows[sid].path_revision == "both"
        assert not any(e.source == sid and e.target == TABLE for e in report.edges)


@pytest.mark.parametrize("only", [SPLITTER, RULES, TESTS])
def test_production_and_registration_projections(only):
    req = pair(only)
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    if only == TESTS:
        assert set(rows) == {GO} and rows[GO].evidence_path == [GO]
    elif only == RULES:
        for sid in CURRENT_EAGER:
            assert rows[sid].evidence_path == [sid, TABLE]
            assert rows[sid].path_revision == "after"
    else:
        for sid in CURRENT_EAGER:
            assert rows[sid].evidence_path[-1] == PROCESS
            assert rows[sid].path_revision == "both"
        assert not any(e.target == TABLE and e.source in EAGER for e in report.edges)


@pytest.mark.parametrize(
    ("file", "old", "new", "suffix"),
    [
        (PUBLIC, "def parse(", "tuple = other\ndef parse(", "backslash"),
        (
            PUBLIC,
            "return tuple(parsestream(sql, encoding))",
            "return parsestream(sql, encoding)",
            "backslash",
        ),
        (
            PUBLIC,
            "return tuple(parsestream(sql, encoding))",
            "return tuple(())",
            "comment_end_of_line",
        ),
        (PUBLIC, "for stmt in stack.run(sql, encoding)]", "for stmt in ()]", "casewhen"),
        (
            PUBLIC,
            "for stmt in stack.run(sql, encoding)]",
            "for stmt in stack.run('', encoding)]",
            "casewhen",
        ),
        (
            PUBLIC,
            "return [str(stmt).strip() for stmt in stack.run(sql, encoding)]",
            "return (str(stmt).strip() for stmt in stack.run(sql, encoding))",
            "casewhen",
        ),
        (
            PUBLIC,
            "stack = engine.FilterStack(strip_semicolon=strip_semicolon)",
            "stack = other()",
            "casewhen",
        ),
        (TESTS, "import sqlparse", "import sqlparse\nsqlparse = other", "backslash"),
        (TESTS, "sqlparse.split(sql)", "sqlparse.split(dynamic())", "casewhen"),
        (TESTS, "sqlparse.split(sql)", "sqlparse.split('')", "casewhen"),
        (TESTS, "sqlparse.split(sql)", "sqlparse.split(';')", "casewhen"),
        (TESTS, "sqlparse.split(sql)", "sqlparse.split('select .x')", "casewhen"),
        (TESTS, "sqlparse.split(sql)", "sqlparse.split('select (x)') if False else []", "casewhen"),
        (STACK, "for stmt in stream:", "for stmt in ():", "casewhen"),
        (SPLITTER, "self._reset()", "self.process = other\n        self._reset()", "backslash"),
    ],
)
def test_no_execution_from_another_caller_or_unsupported_input(file, old, new, suffix):
    req = pair()
    replace(req, file, old, new)
    report = analyze(req)
    sid = TEST + suffix
    row = next(r for r in report.recommendations if r.symbol == sid)
    assert row.reason == "Conservative module/import dependency"
    assert PROCESS not in row.evidence_path
    assert not any(e.source == sid and e.target == TABLE for e in report.edges)


def test_reversed_lexer_change_has_only_before_evidence():
    req = pair(RULES)
    req.base, req.head = req.head, req.base
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    for sid in CURRENT_EAGER:
        assert rows[sid].evidence_path == [sid, TABLE]
        assert rows[sid].path_revision == "before"


def test_other_statement_edit_does_not_use_first_decision():
    req = pair(SPLITTER)
    req.head.files[SPLITTER] = req.base.files[SPLITTER].replace("value == ';'", "value == '!'")
    report = analyze(req)
    assert all(PROCESS not in r.evidence_path for r in report.recommendations if r.symbol in EAGER)


@pytest.mark.parametrize(("side", "revision"), [("head", "before"), ("base", "after")])
def test_eager_witness_requires_same_revision_advancement(side, revision):
    req = pair(SPLITTER)
    snap = getattr(req, side)
    snap.files[STACK] = snap.files[STACK].replace("for stmt in stream:", "for stmt in ():")
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    for sid in CURRENT_EAGER:
        assert rows[sid].evidence_path[-1] == PROCESS
        assert rows[sid].path_revision == revision


def test_eager_call_with_edited_input_keeps_direct_precedence():
    req = pair()
    req.head.files[TESTS] = req.head.files[TESTS].replace("SELECT case when", "SELECT CASE WHEN")
    row = next(r for r in analyze(req).recommendations if r.symbol == TEST + "casewhen")
    assert row.evidence_path == [row.symbol] and row.reason == "Test itself changed"


def test_successor_preserves_frozen_scope_and_exact_eager_reads(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_eager_sql")
    scopes = gate.replay()["upstream_and_projections"]
    for scope, row in scopes.items():
        assert not row["removed"] and not row["added"]
        assert len(row["unreviewed_ids"]) == 247
        assert set(UNREVIEWED) <= set(row["unreviewed_ids"])
        assert not set(row["changed_witnesses"]) & {
            sid for sid, label in row["labels"].items() if label == "uncertain"
        }
        for side, proofs in row["eager_reads"].items():
            assert set(proofs) == ORIGINAL_EAGER.keys()
            for sid, read in proofs.items():
                assert read["call"] == ORIGINAL_EAGER[sid]
                assert read["consumer"] == (30 if read["path"][1] == PARSE else 72)
                head_rule = side == "head" and scope in {"upstream_full", "lexer_only"}
                assert (read["word_rule"], read["lookup"]) == (
                    (90, 676) if head_rule else (89, 675)
                )
    full = scopes["upstream_full"]
    assert full["before"]["all_head_budgets"]["10"]["recall"]["numerator"] == 5
    assert full["all_head_budgets"]["10"]["recall"]["numerator"] == 8
    assert full["all_head_budgets"]["10"]["recall"]["denominator"] == 18
    assert full["all_head_budgets"]["10"]["unreviewed_picks"] == sorted(UNREVIEWED)
    assert full["reviewed_ranks"]["after"][TEST + "casewhen"] == 2
    assert full["reviewed_ranks"]["after"][TEST + "backslash"] == 11
    assert full["reviewed_ranks"]["after"][TEST + "comment_end_of_line"] == 12
    assert not scopes["companion_only"]["changed_witnesses"]


def test_eager_gate_detects_receipt_drift(monkeypatch, tmp_path):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_eager_sql")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    (tmp_path / "successor.json").write_text("{}")
    with pytest.raises(ValueError, match="Eager SQL result drift"):
        gate.replay()

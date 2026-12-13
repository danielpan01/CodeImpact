"""An attempted rule is a module-data dependency even if the match fails."""

import json
from pathlib import Path

import pytest
from test_eager_sql import CURRENT_EAGER

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TESTS = "tests/test_tokenize.py"
LEXER = "sqlparse/lexer.py"
KEYWORDS = "sqlparse/keywords.py"
TABLE = KEYWORDS + "::<module>"
DIRECT = TESTS + "::test_tokenize_simple"
STREAMS = {
    "tests/test_split.py::test_split_stream",
    "tests/test_split.py::test_split_encoding_parsestream",
    "tests/test_split.py::test_split_unicode_parsestream",
}


def request(*, full=False):
    pair = json.loads((ROOT / "datasets/sqlparse-generator-v1/case.json").read_bytes())["inputs"]
    if not full:
        pair["head"]["files"] = pair["base"]["files"] | {KEYWORDS: pair["head"]["files"][KEYWORDS]}
    return AnalysisRequest(**pair)


def replace(pair, path, old, new):
    for snapshot in (pair.base, pair.head):
        assert old in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(old, new, 1)


def attempts(report):
    return {e.source: e for e in report.edges if e.target == TABLE and e.kind == "module"}


def test_first_advance_attempts_the_new_rule_for_stream_and_eager_consumers():
    pair = request()
    report = analyze(pair)
    validate_report(pair, report)
    edges = attempts(report)
    assert set(edges) == STREAMS | {DIRECT} | CURRENT_EAGER.keys()
    assert [r.symbol for r in report.recommendations[:14]] == sorted(edges)
    for rec in report.recommendations[:14]:
        assert rec.score == 50
        edge = edges[rec.symbol]
        assert edge.revision == rec.path_revision == "after"
        assert rec.evidence_path == [rec.symbol, TABLE]
        assert rec.reason == "Conservative module/import dependency"
        assert rec.evidence_edges == [edge.id]
        assert not edge.before and len(edge.after) == 1
        assert "rejected" in edge.after[0].text
        assert "keywords.py:81" in edge.after[0].text
    proof = edges[DIRECT].after[0]
    assert proof.location.line == 15
    assert "tokenize" in proof.text and "Lexer.get_tokens" in proof.text
    assert "lexer.py:134" in proof.text
    assert any(
        e.source == DIRECT
        and e.target == LEXER + "::tokenize"
        and e.kind == "call"
        and e.revision == "both"
        for e in report.edges
    )


@pytest.mark.parametrize(("text", "outcome"), [("GO 2", "matched"), ("GO", "rejected")])
def test_literal_rule_attempt_outcome(text, outcome):
    pair = request()
    replace(pair, TESTS, "'select * from foo;'", repr(text))
    report = analyze(pair)
    validate_report(pair, report)
    assert outcome in attempts(report)[DIRECT].after[0].text


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (TESTS, "'select * from foo;'", "'*'"),
        (TESTS, "'select * from foo;'", "'CREATE'"),
        (TESTS, "'select * from foo;'", "unknown()"),
        (TESTS, "tokens = list(stream)", "stream.close()"),
        (TESTS, "tokens = list(stream)", "tokens = list(other)"),
        (TESTS, "import types", "import types\nlist = other"),
        (TESTS, "from sqlparse import lexer", "from sqlparse import lexer\nlexer = other"),
        (LEXER, "for rexmatch, action in self._SQL_REGEX:", "for rexmatch, action in other:"),
        (
            LEXER,
            "return Lexer.get_default_instance().get_tokens(sql, encoding)",
            "return other(sql)",
        ),
        (KEYWORDS, "SQL_REGEX = [", "SQL_REGEX = [(r'select', tokens.Name),"),
    ],
)
def test_no_rule_edge_for_an_earlier_match_unstarted_or_ambiguous_scan(path, old, new):
    pair = request()
    replace(pair, path, old, new)
    report = analyze(pair)
    assert DIRECT not in attempts(report)
    assert next(r for r in report.recommendations if r.symbol == DIRECT).distance > 1


def test_removing_rule_has_before_only_evidence():
    pair = request()
    pair.base, pair.head = pair.head, pair.base
    report = analyze(pair)
    validate_report(pair, report)
    assert attempts(report)[DIRECT].revision == "before"
    assert next(r for r in report.recommendations if r.symbol == DIRECT).path_revision == "before"


def test_full_change_keeps_changed_test_and_splitter_precedence():
    pair = request(full=True)
    report = analyze(pair)
    validate_report(pair, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[DIRECT].path_revision == "after"
    assert report.recommendations[0].symbol == "tests/test_split.py::test_split_go"
    assert report.recommendations[0].reason == "Test itself changed"
    for sid in STREAMS:
        assert rows[sid].path_revision == "both"
        assert rows[sid].score == 61
        assert rows[sid].evidence_path[-1].endswith("::StatementSplitter.process")


def test_unknown_prefix_does_not_imply_earlier_match_or_rejection():
    from codeimpact.lexer_rule import first_scan

    assert first_scan("*") == first_scan("CREATE") == "earlier"
    assert first_scan("select * from foo;") == first_scan("GO") == "rejected"
    assert first_scan("GO 2") == "matched"
    for text in ("", "select .x", "GO 2a", "GO " + "2" * 126):
        assert first_scan(text) is None


def test_closed_stream_cannot_use_sibling_rule_evidence():
    pair = request()
    replace(pair, "tests/test_split.py", "assert len(list(stmts)) == 2", "stmts.close()")
    report = analyze(pair)
    validate_report(pair, report)
    closed = "tests/test_split.py::test_split_stream"
    assert set(attempts(report)) == (STREAMS - {closed}) | {DIRECT} | CURRENT_EAGER.keys()
    assert next(r for r in report.recommendations if r.symbol == closed).path_revision == "both"


def test_changed_rule_and_unproved_advance_must_not_borrow_from_base():
    pair = request()
    pair.head.files[LEXER] = pair.head.files[LEXER].replace(
        "for pos, char in iterable:", "for pos, char in ():"
    )
    report = analyze(pair)
    validate_report(pair, report)
    assert not attempts(report)
    assert next(r for r in report.recommendations if r.symbol == DIRECT).distance > 1


def test_successor_freezes_exact_deltas_and_whole_head_budgets(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_lexer_rule")
    scopes = gate.replay()["upstream_and_projections"]
    consumers = STREAMS | {DIRECT}
    for scope, row in scopes.items():
        assert not row["added"] and not row["removed"]
        if scope in {"splitter_only", "companion_only"}:
            assert not row["changed_witnesses"] and not row["rule_attempts"]
            continue
        assert set(row["rule_attempts"]) == consumers
        expected = consumers if scope == "lexer_only" else {DIRECT}
        assert set(row["changed_witnesses"]) == expected
        for sid in expected:
            change = row["changed_witnesses"][sid]
            assert change["after"]["path_revision"] == "after"
            assert change["after"]["kind"] == "conservative"
            assert change["after"]["score"] == 46
        assert row["reviewed_ranks"]["after"][DIRECT] == (4 if scope == "lexer_only" else 25)
    for k, unreviewed in ((1, 0), (3, 0), (5, 1), (10, 6)):
        budget = scopes["lexer_only"]["all_head_budgets"][str(k)]
        assert budget["picks"][:4] == sorted(consumers)[:k]
        assert set(budget["missed_affected"]) == consumers - set(budget["picks"])
        assert len(budget["unreviewed_picks"]) == unreviewed


def test_tampered_successor_is_rejected_before_replay(monkeypatch, tmp_path):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_lexer_rule")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    (tmp_path / "successor.json").write_text("{}")
    with pytest.raises(ValueError, match="Lexer first result drift"):
        gate.replay()

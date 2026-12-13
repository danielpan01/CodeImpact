"""The first SELECT is supplied by two fresh locals in a literal list."""

import ast

import pytest
from test_eager_sql import (
    ENTRY,
    GO,
    PARSE,
    PROCESS,
    PUBLIC,
    RULES,
    RUN,
    SPLITTER,
    TABLE,
    TEST,
    TESTS,
    pair,
    replace,
)

from codeimpact.analyzer import analyze
from codeimpact.eager_sql import _literal
from codeimpact.evaluate import validate_report

SEMICOLON = TEST + "semicolon"
JOIN = "''.join([sql1, sql2])"
TEXT = "select * from foo;select * from foo where bar = 'foo;bar';"


@pytest.mark.parametrize("only", [None, SPLITTER, RULES, TESTS])
def test_semicolon_reaches_decision_and_only_the_inserted_lexer_rule(only):
    req = pair(only)
    report = analyze(req)
    validate_report(req, report)
    rows = {r.symbol: r for r in report.recommendations}
    if only == TESTS:
        assert set(rows) == {GO}
        assert rows[GO].evidence_path == [GO] and rows[GO].score == 90
        return
    row = rows[SEMICOLON]
    if only == RULES:
        assert row.evidence_path == [SEMICOLON, TABLE]
        assert row.path_revision == "after" and row.score == 50
    else:
        assert row.evidence_path == [SEMICOLON, PARSE, ENTRY, RUN, PROCESS]
        assert row.reason == "Resolved call path"
        assert row.path_revision == "both" and row.score == 51
        edges = {e.id: e for e in report.edges}
        chain = [edges[k] for k in row.evidence_edges]
        assert all(e.kind == "call" and e.revision == "both" for e in chain)
        for side in ("before", "after"):
            assert [getattr(e, side)[0].location.line for e in chain] == [14, 30, 42, 34]
    reads = [e for e in report.edges if e.source == SEMICOLON and e.target == TABLE]
    if only == SPLITTER:
        assert not reads
    else:
        (edge,) = reads
        assert edge.kind == "module" and edge.revision == "after"
        assert edge.after[0].location.line == 14
        assert "keywords.py:81" in edge.after[0].text and "rejected SELECT" in edge.after[0].text


def argument(prefix, expression):
    # Exercise the value proof independently of the surrounding import audit.
    fn = ast.parse(f"def check():\n    {prefix}\n    result = api.parse({expression})").body[0]
    return _literal(fn, fn.body[-1].value)


PREFIX = "left = 'select * '; right = 'from x'"
EXPR = "''.join([left, right])"


def test_two_distinct_local_literals_in_source_order():
    assert argument(PREFIX, EXPR) == "select * from x"
    assert argument("a = 'select '; b = 'case'", '"".join([a, b])') == "select case"


@pytest.mark.parametrize(
    ("prefix", "expression"),
    [
        (PREFIX + "; left = 'select b'", EXPR),
        ("left = 'select * '; left = 'from x'", EXPR),
        ("left = unknown(); right = 'from x'", EXPR),
        ("left = 'select * '; right = read()", EXPR),
        ("left = 'select * '; right = b'from x'", EXPR),
        ("left = 'select * '; right = 'a' * 500", EXPR),
        ("left = 'select * '; right = '" + "x" * 121 + "'", EXPR),
        (PREFIX, "''.join([left, other])"),
        (PREFIX, "''.join([left, left])"),
        (PREFIX, "''.join([right, left])"),
        (PREFIX, "''.join([left, *right])"),
        (PREFIX, "''.join([left, right], extra)"),
        (PREFIX, "sep.join([left, right])"),
        (PREFIX, "' '.join([left, right])"),
        (PREFIX, "''.join((left, right))"),
        ("left = 'selec'; right = 't .a'", EXPR),
    ],
)
def test_unproved_joins_do_not_supply_input(prefix, expression):
    assert argument(prefix, expression) is None


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (
            TESTS,
            "    stmts = sqlparse.parse(" + JOIN,
            "    sql1 = sql2\n    stmts = sqlparse.parse(" + JOIN,
        ),
        (TESTS, JOIN, "''.join([sql1, other()])"),
        (TESTS, JOIN, "separator.join([sql1, sql2])"),
        (TESTS, "import sqlparse", "import sqlparse\nsqlparse = other"),
        (PUBLIC, "return tuple(parsestream(sql, encoding))", "return parsestream(sql, encoding)"),
    ],
)
def test_unproved_join_or_binding_keeps_conservative_evidence(path, old, new):
    req = pair()
    replace(req, path, old, new)
    report = analyze(req)
    validate_report(req, report)
    row = next(r for r in report.recommendations if r.symbol == SEMICOLON)
    assert row.reason == "Conservative module/import dependency"
    assert PROCESS not in row.evidence_path
    assert not any(e.source == SEMICOLON and e.target == TABLE for e in report.edges)


def test_lexer_removal_has_only_base_evidence():
    req = pair(RULES)
    req.base, req.head = req.head, req.base
    report = analyze(req)
    validate_report(req, report)
    row = next(r for r in report.recommendations if r.symbol == SEMICOLON)
    assert row.evidence_path == [SEMICOLON, TABLE] and row.path_revision == "before"


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module
    from pathlib import Path

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_joined_sql")


def test_replay_separates_new_evidence_from_review_coverage(gate):
    scopes = gate.replay()["upstream_and_projections"]
    extra = set(gate.review())
    expected_ranks = {
        "upstream_full": (268, 14),
        "splitter_only": (239, 13),
        "lexer_only": (269, 10),
    }
    for scope, row in scopes.items():
        assert not row["added"] and not row["removed"]
        for side in ("base", "head"):
            read = row["traces"][side][SEMICOLON]
            assert read["call"] == 14 and read["text"] == TEXT
            assert read["path"] == [SEMICOLON, PARSE, ENTRY, RUN, PROCESS]
            assert read["attempted_rule"] == (
                81 if side == "head" and scope in ("upstream_full", "lexer_only") else None
            )
        original, expanded = row["original"], row["expanded"]
        assert len(original["unreviewed_ids"]) == 247
        assert len(expanded["unreviewed_ids"]) == 245
        assert set(original["unreviewed_ids"]) - set(expanded["unreviewed_ids"]) == extra
        label = "unaffected" if scope == "companion_only" else "affected"
        assert expanded["labels"] == original["labels"] | {sid: label for sid in extra}
        for engine in ("before", "after"):
            for k, top in original[engine]["all_head_budgets"].items():
                reviewed = expanded[engine]["all_head_budgets"][k]
                assert top["picks"] == reviewed["picks"]
                assert not reviewed["unreviewed_picks"] and not reviewed["uncertain_picks"]
                assert reviewed["affected_picks"] == reviewed["picks"]
        if scope == "companion_only":
            assert row["before_sha256"] == row["after_sha256"]
            assert not row["changed_witnesses"] and not row["new_edges"]
        else:
            assert set(row["changed_witnesses"]) == {SEMICOLON}
            assert (
                tuple(expanded[x]["ranks"][SEMICOLON] for x in ("before", "after"))
                == expected_ranks[scope]
            )
        for view in (original, expanded):
            for k, top in view["before"]["all_head_budgets"].items():
                now = view["after"]["all_head_budgets"][k]
                if scope == "lexer_only" and k == "10":
                    assert top["picks"][:-1] == now["picks"][:-1]
                    assert top["picks"][-1] == TEST + "simple"
                    assert now["picks"][-1] == SEMICOLON
                    assert now["recall"] == top["recall"]
                else:
                    assert now == top


@pytest.mark.parametrize("file", ["freeze.json", "review.json", "successor.json"])
def test_pinned_joined_inputs_and_output(gate, tmp_path, monkeypatch, file):
    (tmp_path / "freeze.json").write_bytes((gate.DATA / "freeze.json").read_bytes())
    (tmp_path / file).write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Joined SQL .* drift"):
        (gate.replay if file == "successor.json" else gate.review)()

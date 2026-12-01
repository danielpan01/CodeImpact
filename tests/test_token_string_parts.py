"""Exercise the closed string-part search against snapshot text."""

import ast

import pytest
from test_middle_tokens import LIBRARY, TARGET, TEST_FILE, request_for
from test_token_pipelines import output, recommendation

PARENTHESIZED = "test_rfind_string_parts_parenthesized"
CALL_BOUNDARY = "test_rfind_string_parts_end_of_call_looks_like_string"
CASES = ("tstrings", "unicode_escapes")
ROWS = (
    (PARENTHESIZED, ('("foo")', 2, 1)),
    (PARENTHESIZED, ('((("foo")))', 6, 3)),
    (PARENTHESIZED, ('a + ("foo")', 6, 5)),
    (PARENTHESIZED, ('a or ("foo")', 6, 5)),
    (CALL_BOUNDARY, ('x(1, "foo")', 6)),
    (CALL_BOUNDARY, ('x ("foo")', 4)),
    (CALL_BOUNDARY, ('x[0]("foo")', 6)),
    (CALL_BOUNDARY, ('x(0)("foo")', 6)),
)


def modify_test(payload, name, transform, revisions=("base", "head")):
    for side in revisions:
        files = payload[side]["files"]
        source = files[TEST_FILE]
        fn = next(node for node in ast.parse(source).body if getattr(node, "name", None) == name)
        lines = source.splitlines(keepends=True)
        start = min([fn.lineno, *(mark.lineno for mark in fn.decorator_list)]) - 1
        candidate = "".join(lines[start : fn.end_lineno])
        files[TEST_FILE] = (
            "".join(lines[:start]) + transform(candidate) + "".join(lines[fn.end_lineno :])
        )


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("name", (PARENTHESIZED, CALL_BOUNDARY))
def test_both_revisions_prove_the_closed_string_search(case, name):
    report = output(request_for(case))
    sid = f"{TEST_FILE}::{name}"
    assert sid not in {rec.symbol for rec in report.recommendations}
    assert {TARGET, f"{LIBRARY}::rfind_string_parts"} <= {
        edge.target
        for edge in report.edges
        if edge.source == sid and edge.kind == "call" and edge.before and edge.after
    }


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("name, row", ROWS)
def test_each_literal_row_proves_its_own_result(case, name, row):
    payload = request_for(case)

    def singleton(candidate):
        table = ast.parse(candidate).body[0].decorator_list[0].args[1]
        return candidate.replace(ast.get_source_segment(candidate, table), repr((row,)), 1)

    modify_test(payload, name, singleton)
    sid = f"{TEST_FILE}::{name}"
    assert sid not in {rec.symbol for rec in output(payload).recommendations}


@pytest.mark.parametrize(
    "old, new",
    [
        ("('a or (\"foo\")', 6, 5)", "('a or (\"foo\")', 7, 5)"),
        ("('a or (\"foo\")', 6, 5)", "('a or (\"foo\")', 4, 5)"),
        ("('a or (\"foo\")', 6, 5)", "('a or (\"foo\")', -1, 5)"),
        ("('a or (\"foo\")', 6, 5)", "('a or (\"foo\")', False, 5)"),
        ("('a or (\"foo\")', 6, 5)", "('a or (\"foo\")', 6, 4)"),
        ("('a or (\"foo\")', 6, 5)", "(source(), 6, 5)"),
        ("('a or (\"foo\")', 6, 5)", "('(f\"foo{x}\")', 6, 5)"),
        ("('a or (\"foo\")', 6, 5)", "('(t\"foo{x}\")', 6, 5)"),
        ("('a or (\"foo\")', 6, 5)", "('a or (\"foo\")', 6, *values)"),
        ("tokens = src_to_tokens(src)", "tokens = src_to_tokens(src)\n    tokens.pop()"),
        ("tokens = src_to_tokens(src)", "tokens = src_to_tokens(src)\n    escape(tokens)"),
        ("tokens = src_to_tokens(src)", "tokens = src_to_tokens(src)\n    src_to_tokens(other)"),
        ("    assert rfind", "    rfind_string_parts = other\n    assert rfind"),
        ("rfind_string_parts(tokens, n)", "rfind_string_parts(tokens[:], n)"),
    ],
)
def test_any_unproved_row_or_consumer_keeps_the_converter_path(old, new):
    payload = request_for("tstrings")

    def substitute(candidate):
        assert old in candidate
        return candidate.replace(old, new, 1)

    modify_test(payload, PARENTHESIZED, substitute)
    item = recommendation(output(payload), PARENTHESIZED)
    assert item.evidence_path == [item.symbol, TARGET]
    assert item.path_revision == "both"


@pytest.mark.parametrize(
    "path, extra",
    [
        (LIBRARY, "keyword = replacement"),
        (LIBRARY, "keyword.kwlist = []"),
        (LIBRARY, "rfind_string_parts = replacement"),
        (LIBRARY, "reversed = replacement"),
        ("keyword.py", "kwlist = []"),
        ("tests/conftest.py", "def pytest_configure(config): pass"),
    ],
)
def test_one_sided_binding_or_setup_keeps_the_converter_path(path, extra):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + f"\n{extra}\n"
    report = output(payload)
    for name in (PARENTHESIZED, CALL_BOUNDARY):
        item = recommendation(report, name)
        assert item.evidence_path == [item.symbol, TARGET]


def test_direct_edit_retains_precedence():
    payload = request_for("tstrings")
    modify_test(
        payload, PARENTHESIZED, lambda test: test.replace("== (expected_i,)", "!= ()"), ("head",)
    )
    item = recommendation(output(payload), PARENTHESIZED)
    assert item.evidence_path == [item.symbol]


def test_independent_initialization_stays_selected():
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += "\n\ndef independent():\n    return 1\n"
    report = output(payload)
    for name in (PARENTHESIZED, CALL_BOUNDARY):
        item = recommendation(report, name)
        assert item.evidence_path == [item.symbol, f"{TEST_FILE}::<module>", f"{LIBRARY}::<module>"]


@pytest.mark.parametrize("case", CASES)
def test_only_the_two_recommendations_change_and_graph_matches(case):
    payload = request_for(case)
    baseline = output(
        payload,
        token_string_parts=False,
        token_adjacent_strings=False,
        token_versioned_fstrings=False,
    )
    report = output(payload, token_adjacent_strings=False, token_versioned_fstrings=False)
    assert report.nodes == baseline.nodes
    assert report.edges == baseline.edges
    assert report.changed == baseline.changed
    removed = {f"{TEST_FILE}::{name}" for name in (PARENTHESIZED, CALL_BOUNDARY)}
    assert report.recommendations == [
        rec for rec in baseline.recommendations if rec.symbol not in removed
    ]

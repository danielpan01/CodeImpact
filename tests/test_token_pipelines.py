"""Check fresh tokenizer outputs against unchanged helpers using source only."""

import ast

import pytest
from test_middle_tokens import LIBRARY, TARGET, TEST_FILE, request_for

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CANDIDATES = (
    "test_reversed_enumerate",
    "test_rfind_string_parts_not_a_string",
    "test_rfind_string_parts_only_literal",
)
IDS = {f"{TEST_FILE}::{name}" for name in CANDIDATES}


def output(payload, **options):
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, **options)
    validate_report(request, report)
    return report


def recommendation(report, name):
    return next(rec for rec in report.recommendations if rec.symbol == f"{TEST_FILE}::{name}")


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
@pytest.mark.parametrize("name", CANDIDATES)
def test_fresh_tokens_reach_only_the_unchanged_helper(case, name):
    report = output(request_for(case))
    sid = f"{TEST_FILE}::{name}"
    assert sid not in {rec.symbol for rec in report.recommendations}
    helper = "reversed_enumerate" if name == "test_reversed_enumerate" else "rfind_string_parts"
    assert {TARGET, f"{LIBRARY}::{helper}"} <= {
        edge.target for edge in report.edges if edge.source == sid and edge.before and edge.after
    }


@pytest.mark.parametrize("source", ['""', "b''", "r'''.'''"])
def test_each_audited_literal_row_reaches_the_search_alone(source):
    payload = request_for("unicode_escapes")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        files[TEST_FILE] = files[TEST_FILE].replace(
            "@pytest.mark.parametrize('src', ('\"\"', \"b''\", \"r'''.'''\"))",
            f"@pytest.mark.parametrize('src', ({source!r},))",
        )
    sid = f"{TEST_FILE}::{CANDIDATES[2]}"
    assert sid not in {item.symbol for item in output(payload).recommendations}


@pytest.mark.parametrize(
    "old, replacement, name",
    [
        ("ret = reversed_enumerate(tokens)", "ret = reversed_enumerate(tokens[:])", CANDIDATES[0]),
        (
            "ret = reversed_enumerate(tokens)",
            "tokens.append(Token('NAME', 'y'))\n    ret = reversed_enumerate(tokens)",
            CANDIDATES[0],
        ),
        (
            "ret = reversed_enumerate(tokens)",
            "escape(tokens)\n    ret = reversed_enumerate(tokens)",
            CANDIDATES[0],
        ),
        ("rest = list(ret)", "rest = list(ret)\n    Token = custom", CANDIDATES[0]),
        ("rest = list(ret)", "rest = list(ret)\n    next = custom", CANDIDATES[0]),
        ("rest = list(ret)", "rest = list(ret)\n    list = custom", CANDIDATES[0]),
        ("src_to_tokens('print')", "src_to_tokens(source)", CANDIDATES[1]),
        ("src_to_tokens('print')", "src_to_tokens('f\"{x} literal\"')", CANDIDATES[1]),
        ("src_to_tokens('print')", "src_to_tokens('t\"{x} literal\"')", CANDIDATES[1]),
        (
            "rfind_string_parts(tokens, 0) == ()",
            "rfind_string_parts(tokens, 1) == ()",
            CANDIDATES[1],
        ),
        (
            "rfind_string_parts(tokens, 0) == ()",
            "rfind_string_parts(tokens, False) == ()",
            CANDIDATES[1],
        ),
        (
            "rfind_string_parts(tokens, 0) == ()",
            "rfind_string_parts(tokens, -1) == ()",
            CANDIDATES[1],
        ),
        (
            "rfind_string_parts(tokens, 0) == ()",
            "rfind_string_parts(tokens, 0) == ()\n    src_to_tokens(other)",
            CANDIDATES[1],
        ),
        (
            "rfind_string_parts(tokens, 0) == ()",
            "rfind_string_parts(tokens, 0) == ()\n    rfind_string_parts = custom",
            CANDIDATES[1],
        ),
        ("\"b''\"", "compute_source()", CANDIDATES[2]),
        ("\"b''\"", "b''", CANDIDATES[2]),
        ("\"b''\"", "'f\"\"'", CANDIDATES[2]),
        ("\"b''\"", "'t\"\"'", CANDIDATES[2]),
        (
            "rfind_string_parts(tokens, 0) == (0,)",
            "rfind_string_parts(tokens, 0) == (1,)",
            CANDIDATES[2],
        ),
    ],
)
def test_unproved_input_or_consumer_preserves_the_middle_token_path(old, replacement, name):
    payload = request_for("tstrings")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        source = files[TEST_FILE]
        fn = next(node for node in ast.parse(source).body if getattr(node, "name", None) == name)
        lines = source.splitlines(keepends=True)
        start = min([fn.lineno, *(mark.lineno for mark in fn.decorator_list)]) - 1
        candidate = "".join(lines[start : fn.end_lineno])
        assert old in candidate
        files[TEST_FILE] = (
            "".join(lines[:start])
            + candidate.replace(old, replacement, 1)
            + "".join(lines[fn.end_lineno :])
        )
    item = recommendation(output(payload), name)
    assert item.evidence_path == [item.symbol, TARGET]
    assert item.path_revision == "both"


@pytest.mark.parametrize(
    "path, addition, name",
    [
        (LIBRARY, "reversed = custom", CANDIDATES[0]),
        (LIBRARY, "range = custom", CANDIDATES[0]),
        (LIBRARY, "reversed_enumerate = custom", CANDIDATES[0]),
        (LIBRARY, "rfind_string_parts = custom", CANDIDATES[1]),
        (TEST_FILE, "list = custom", CANDIDATES[0]),
        (TEST_FILE, "pytest_plugins = ['custom']", CANDIDATES[2]),
        ("tests/conftest.py", "def pytest_configure(config): pass", CANDIDATES[2]),
        ("token.py", "def transform(token): pass", CANDIDATES[2]),
        ("re.py", "def compile(pattern): pass", CANDIDATES[0]),
    ],
)
def test_one_sided_helper_or_setup_proof_is_insufficient(path, addition, name):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + f"\n{addition}\n"
    item = recommendation(output(payload), name)
    assert item.evidence_path == [item.symbol, TARGET]


def test_independent_production_initialization_keeps_the_recommendation():
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += "\n\ndef independent():\n    return 1\n"
    report = output(payload)
    for name in CANDIDATES:
        item = recommendation(report, name)
        assert item.evidence_path == [item.symbol, f"{TEST_FILE}::<module>", f"{LIBRARY}::<module>"]


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_only_the_three_candidates_change_and_the_graph_matches(case):
    payload = request_for(case)
    previous = output(payload, token_pipelines=False)
    current = output(
        payload,
        token_string_parts=False,
        token_adjacent_strings=False,
        token_versioned_fstrings=False,
    )
    assert current.nodes == previous.nodes
    assert current.edges == previous.edges
    assert current.changed == previous.changed
    assert current.recommendations == [
        item for item in previous.recommendations if item.symbol not in IDS
    ]


def test_missing_registration_proof_keeps_the_test_module_path():
    report = output(request_for("tstrings"), pytest_registration=False)
    for name in CANDIDATES:
        item = recommendation(report, name)
        assert item.evidence_path == [item.symbol, f"{TEST_FILE}::<module>"]


def test_direct_test_edit_takes_precedence():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[TEST_FILE] = files[TEST_FILE].replace("src_to_tokens('print')", "src_to_tokens('break')")
    item = recommendation(output(payload), CANDIDATES[1])
    assert item.evidence_path == [item.symbol]

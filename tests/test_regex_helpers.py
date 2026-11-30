"""Source-only regressions for the frozen tokenizer regex helpers."""

import pytest
from test_middle_tokens import LIBRARY, TEST_FILE, request_for

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CANDIDATES = ("test_re_partition_match", "test_re_partition_no_match", "test_parse_string_literal")
IDS = {f"{TEST_FILE}::{name}" for name in CANDIDATES}


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
@pytest.mark.parametrize("name", CANDIDATES)
def test_closed_regex_helper_no_longer_selects_the_unchanged_test(case, name):
    request = AnalysisRequest.model_validate(request_for(case))
    report = analyze(request)
    validate_report(request, report)
    assert f"{TEST_FILE}::{name}" not in {rec.symbol for rec in report.recommendations}


def output(payload, *, enabled=True):
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=enabled)
    validate_report(request, report)
    return report


def retained(payload, name):
    sid = f"{TEST_FILE}::{name}"
    actual = next(rec for rec in output(payload).recommendations if rec.symbol == sid)
    previous = next(
        rec for rec in output(payload, enabled=False).recommendations if rec.symbol == sid
    )
    assert actual == previous


@pytest.mark.parametrize(
    "path, extra",
    [
        (TEST_FILE, "re = replacement"),
        (TEST_FILE, "_re_partition = replacement"),
        (TEST_FILE, "parse_string_literal = replacement"),
        (LIBRARY, "_string_re = replacement"),
        (LIBRARY, "re.compile = replacement"),
        (LIBRARY, "prepare()"),
        ("tests/conftest.py", "def pytest_configure(config):\n    prepare()"),
        ("tests/__init__.py", "prepare()"),
        ("re.py", "def compile(pattern): return pattern"),
        ("sre_parse.py", "def parse(pattern): return pattern"),
    ],
)
def test_one_sided_bindings_and_setup_retain_the_prior_paths(path, extra):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + "\n" + extra + "\n"
    actual = output(payload)
    previous = output(payload, enabled=False)
    assert actual.recommendations == previous.recommendations
    assert IDS <= {item.symbol for item in actual.recommendations}


@pytest.mark.parametrize(
    "before, after",
    [
        ("re.compile('b')", "re.compile(pattern)"),
        ("re.compile('b')", "re.compile('bb')"),
        ("re.compile('b')", "re.compile('b', flags=0)"),
        ("re.compile('b')", "CustomPattern()"),
        ("re.compile('b'), 'abc'", "re.compile('b'), text"),
        ("assert ret == ('a', 'b', 'c')", "assert ret == ('abc', '', '')"),
        ("assert ret == ('a', 'b', 'c')", "assert ret == ('a', 'b', 'c')\n    assert re._cache"),
    ],
)
def test_unproved_partition_arguments_expectation_or_cache_read_keeps_fallback(before, after):
    payload = request_for("tstrings")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        assert before in files[TEST_FILE]
        files[TEST_FILE] = files[TEST_FILE].replace(before, after)
    retained(payload, "test_re_partition_match")


@pytest.mark.parametrize(
    "before, after",
    [
        ("""('u"foo"', ('u', '"foo"'))""", """(make_source(), ('u', '"foo"'))"""),
        ("""('u"foo"', ('u', '"foo"'))""", """('u"foo"', make_expected())"""),
        ("""('u"foo"', ('u', '"foo"'))""", """('u"foo"', ('u', 'foo'))"""),
        ("""('u"foo"', ('u', '"foo"'))""", """('no quote', ('no quote', ''))"""),
        ("('s', 'expected'),", "('s', 'wrong'),"),
        (
            "assert parse_string_literal(s) == expected",
            "assert parse_string_literal(s) == re._cache",
        ),
    ],
)
def test_every_parameter_row_and_assertion_must_be_proved(before, after):
    payload = request_for("tstrings")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        assert before in files[TEST_FILE]
        files[TEST_FILE] = files[TEST_FILE].replace(before, after)
    retained(payload, "test_parse_string_literal")


@pytest.mark.parametrize(
    "before, after, candidate",
    [
        ("match = regex.search(s)", "match = regex.match(s)", "test_re_partition_match"),
        (
            "match = _string_re.match(src)",
            "match = _string_re.search(src)",
            "test_parse_string_literal",
        ),
        ("re.DOTALL", "re.IGNORECASE", "test_parse_string_literal"),
    ],
)
def test_a_different_source_helper_or_pattern_does_not_qualify(before, after, candidate):
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    assert before in files[LIBRARY]
    files[LIBRARY] = files[LIBRARY].replace(before, after)
    retained(payload, candidate)


def test_additional_production_edit_keeps_the_independent_initialization_path():
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += "\n\ndef new_helper():\n    return 1\n"
    report = output(payload)
    records = {rec.symbol: rec for rec in report.recommendations}
    for sid in IDS:
        assert records[sid].evidence_path == [sid, f"{TEST_FILE}::<module>", f"{LIBRARY}::<module>"]
        assert records[sid].path_revision == "both"


def test_an_independent_call_to_the_new_helper_keeps_after_only_evidence():
    payload = request_for("unicode_escapes")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        start = "def test_re_partition_match():\n"
        files[TEST_FILE] = files[TEST_FILE].replace(start, start + "    curly_escape('{q}')\n")
    sid = f"{TEST_FILE}::test_re_partition_match"
    rec = next(item for item in output(payload).recommendations if item.symbol == sid)
    assert rec.evidence_path == [sid, f"{LIBRARY}::curly_escape"]
    assert rec.path_revision == "after"


def test_direct_test_change_retains_precedence():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[TEST_FILE] = files[TEST_FILE].replace("assert ret == ('a', 'b', 'c')", "assert ret")
    sid = f"{TEST_FILE}::test_re_partition_match"
    assert next(
        rec for rec in output(payload).recommendations if rec.symbol == sid
    ).evidence_path == [sid]


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_only_the_three_candidates_change_and_the_graph_matches(case):
    payload = request_for(case)
    previous = output(payload, enabled=False)
    current = output(payload)
    assert current.nodes == previous.nodes
    assert current.edges == previous.edges
    assert current.changed == previous.changed
    assert current.recommendations == [
        rec for rec in previous.recommendations if rec.symbol not in IDS
    ]


@pytest.mark.parametrize("source, expected", [("s", "s"), ("request", "expected")])
def test_invalid_parameter_names_retain_fallback(source, expected):
    payload = request_for("tstrings")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        files[TEST_FILE] = (
            files[TEST_FILE]
            .replace("('s', 'expected'),", f"({source!r}, {expected!r}),")
            .replace(
                "def test_parse_string_literal(s, expected):",
                f"def test_parse_string_literal({source}, {expected}):",
            )
            .replace(
                "assert parse_string_literal(s) == expected",
                f"assert parse_string_literal({source}) == {expected}",
            )
        )
    retained(payload, "test_parse_string_literal")

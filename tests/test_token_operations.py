"""Source-only coverage for unchanged Token and Offset operations."""

import pytest
from test_middle_tokens import LIBRARY, TEST_FILE, request_for

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CANDIDATES = ("test_offset_default_values", "test_token_offset", "test_token_matches")
IDS = {f"{TEST_FILE}::{name}" for name in CANDIDATES}


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
@pytest.mark.parametrize("test_name", CANDIDATES)
def test_closed_namedtuple_operation_loses_its_fallback(case, test_name):
    request = AnalysisRequest.model_validate(request_for(case))
    report = analyze(request, regex_helpers=False)
    validate_report(request, report)
    sid = f"{TEST_FILE}::{test_name}"
    assert sid not in {rec.symbol for rec in report.recommendations}


def output(payload, **options):
    request = AnalysisRequest.model_validate(payload)
    result = analyze(request, regex_helpers=False, **options)
    validate_report(request, result)
    return result


def retains_prior(payload):
    result = output(payload)
    previous = output(payload, token_operations=False)
    assert result.recommendations == previous.recommendations
    assert IDS <= {item.symbol for item in result.recommendations}


@pytest.mark.parametrize(
    "path, extra",
    [
        (TEST_FILE, "Token = replacement"),
        (TEST_FILE, "from opaque import Token"),
        (TEST_FILE, "Offset = replacement"),
        (LIBRARY, "Token = replacement"),
        (LIBRARY, "Offset = replacement"),
        (LIBRARY, "Token.offset = custom_descriptor"),
        (LIBRARY, "class CustomToken(Token):\n    pass"),
        (LIBRARY, "prepare()"),
        ("tests/conftest.py", "def pytest_configure(config):\n    pass"),
        ("tests/__init__.py", "prepare()"),
        ("typing.py", "NamedTuple = replacement"),
    ],
)
def test_shadowed_types_rebinding_or_setup_keeps_all_candidates(path, extra):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + "\n" + extra + "\n"
    retains_prior(payload)


@pytest.mark.parametrize(
    "statement",
    [
        "token = Token(unknown, 'x')",
        "token = Token('NAME', 'x', line=True)",
        "token = Token(*('NAME', 'x'))",
        "token = Token('NAME', 'x', **options)",
        "token = Token('NAME', 'x', line=1, unknown=2)",
        "token = Token('NAME', 'x', name='NAME')",
        "token = DerivedToken('NAME', 'x')",
        "Token = local_factory\n    token = Token('NAME', 'x')",
        "token = Token('NAME', 'x')\n    token = replace(token)",
    ],
)
def test_a_test_with_unproved_values_keeps_its_evidence(statement):
    payload = request_for("tstrings")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        files[TEST_FILE] = files[TEST_FILE].replace(
            "def test_token_offset():\n    token = Token('NAME', 'x', line=1, utf8_byte_offset=2)",
            f"def test_token_offset():\n    {statement}",
        )
    sid = f"{TEST_FILE}::test_token_offset"
    current = output(payload)
    previous = output(payload, token_operations=False)
    assert next(r for r in current.recommendations if r.symbol == sid) == next(
        r for r in previous.recommendations if r.symbol == sid
    )


@pytest.mark.parametrize(
    "old, new",
    [
        ("@property\n    def offset(", "@custom\n    def offset("),
        ("class Token(NamedTuple):", "class Token(Alternate, NamedTuple):"),
        ("def offset(self) -> Offset:", "def offset(self) -> Offset:\n        prepare()"),
        ("return self.name == name and self.src == src", "return hidden()"),
        ("from typing import NamedTuple", "from opaque import NamedTuple"),
    ],
)
def test_one_sided_type_or_descriptor_proof_is_insufficient(old, new):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    assert old in files[LIBRARY]
    files[LIBRARY] = files[LIBRARY].replace(old, new)
    retains_prior(payload)


def test_unknown_production_diff_keeps_its_independent_initialization_path():
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += "\n\ndef new_helper():\n    return 1\n"
    actual = output(payload)
    records = {rec.symbol: rec for rec in actual.recommendations}
    for sid in IDS:
        assert records[sid].evidence_path == [
            sid,
            f"{TEST_FILE}::<module>",
            f"{LIBRARY}::<module>",
        ]
        assert records[sid].path_revision == "both"


def test_an_additional_call_retains_its_independent_helper_evidence():
    payload = request_for("unicode_escapes")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        start = "def test_offset_default_values():\n"
        files[TEST_FILE] = files[TEST_FILE].replace(start, start + """    curly_escape('{q}')\n""")
    sid = f"{TEST_FILE}::test_offset_default_values"
    actual = output(payload)
    rec = next(item for item in actual.recommendations if item.symbol == sid)
    assert rec.evidence_path == [sid, f"{LIBRARY}::curly_escape"]
    assert rec.path_revision == "after"


def test_a_direct_test_edit_retains_its_original_precedence():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[TEST_FILE] = files[TEST_FILE].replace(
        "assert Offset() == Offset(line=None, utf8_byte_offset=None)",
        "assert Offset(line=1) == Offset(line=1, utf8_byte_offset=None)",
    )
    sid = f"{TEST_FILE}::test_offset_default_values"
    actual = output(payload)
    assert next(rec for rec in actual.recommendations if rec.symbol == sid).evidence_path == [sid]


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_the_exact_six_recommendation_changes_preserve_the_graph(case):
    payload = request_for(case)
    before = output(payload, token_operations=False)
    after = output(payload)
    assert after.nodes == before.nodes
    assert after.edges == before.edges
    assert after.changed == before.changed
    assert after.recommendations == [rec for rec in before.recommendations if rec.symbol not in IDS]

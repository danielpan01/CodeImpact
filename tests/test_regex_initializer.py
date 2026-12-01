"""Check the exact regex initializer route using captured source as data."""

import pytest
from test_middle_tokens import LIBRARY, TARGET, TEST_FILE, request_for
from test_pytest_registration import NUMERIC_TESTS

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest


def test_named_escape_initializer_does_not_reach_the_six_numeric_tests():
    request = AnalysisRequest.model_validate(request_for("unicode_escapes"))
    report = analyze(request, regex_helpers=False, token_operations=False)
    validate_report(request, report)
    recommendations = {rec.symbol for rec in report.recommendations}
    for name in NUMERIC_TESTS:
        sid = f"{TEST_FILE}::{name}"
        assert sid not in recommendations
        assert any(
            edge.source == sid
            and edge.target == TARGET
            and edge.kind == "call"
            and edge.before
            and edge.after
            for edge in report.edges
        )
    assert f"{LIBRARY}::<module>" in report.changed


def output(payload, *, enabled=True):
    request = AnalysisRequest.model_validate(payload)
    result = analyze(
        request,
        regex_helpers=False,
        regex_initializer=enabled,
        token_operations=False,
        token_pipelines=False,
        token_cli=False,
    )
    validate_report(request, result)
    return result


def assert_fallback_retained(payload):
    baseline = output(payload, enabled=False)
    actual = output(payload)
    assert actual.recommendations == baseline.recommendations
    assert {f"{TEST_FILE}::{name}" for name in NUMERIC_TESTS} <= {
        rec.symbol for rec in actual.recommendations
    }


@pytest.mark.parametrize(
    "initializer",
    [
        "NAMED_UNICODE_RE = re.compile(make_pattern())",
        "NAMED_UNICODE_RE = re.compile('another literal')",
        "NAMED_UNICODE_RE = re.compile('another literal', re.DEBUG)",
    ],
)
def test_compilation_proof_requires_the_audited_literal(initializer):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[LIBRARY] = "\n".join(
        initializer if line.startswith("NAMED_UNICODE_RE = ") else line
        for line in files[LIBRARY].split("\n")
    )
    assert_fallback_retained(payload)


@pytest.mark.parametrize(
    "statement",
    [
        "re = hidden_compiler",
        "re.compile = hidden_compiler",
        "NAMED_UNICODE_RE = replacement",
        "curly_escape = replacement",
        "initialize()",
        "def another_edit():\n    return 1",
    ],
)
def test_uncertain_production_setup_or_additional_diff_retains_fallback(statement):
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += f"\n\n{statement}\n"
    assert_fallback_retained(payload)


@pytest.mark.parametrize("revision", ["base", "head"])
@pytest.mark.parametrize("path", ["re.py", "sre_parse.py", "enum.py"])
def test_source_owned_module_shadows_the_standard_compiler_in_one_revision(revision, path):
    payload = request_for("unicode_escapes")
    payload[revision]["files"][path] = "def compile(pattern): return pattern\n"
    assert_fallback_retained(payload)


@pytest.mark.parametrize(
    "expression",
    [
        "NAMED_UNICODE_RE",
        "globals().get('NAMED_UNICODE_RE')",
        "getattr(sys.modules[__name__], 'curly_' + 'escape', None)",
        "re._cache",
    ],
)
def test_an_existing_reader_or_dynamic_access_blocks_production_proof(expression):
    payload = request_for("unicode_escapes")
    for revision in ("base", "head"):
        payload[revision]["files"][LIBRARY] += f"\n\ndef observer():\n    return {expression}\n"
    assert_fallback_retained(payload)


def test_compiler_must_be_bound_before_the_initializer():
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[LIBRARY] = files[LIBRARY].replace("import re\n", "", 1) + "\nimport re\n"
    assert_fallback_retained(payload)


def test_an_independent_helper_call_keeps_revision_specific_evidence():
    payload = request_for("unicode_escapes")
    for revision in ("base", "head"):
        payload[revision]["files"][TEST_FILE] += (
            "\n\ndef test_independent():\n    src_to_tokens('1')\n    curly_escape('{q}')\n"
        )
    actual = output(payload)
    rec = next(
        item for item in actual.recommendations if item.symbol.endswith("::test_independent")
    )
    assert rec.evidence_path == [rec.symbol, f"{LIBRARY}::curly_escape"]
    assert rec.path_revision == "after"


@pytest.mark.parametrize("case", ["unicode_escapes", "tstrings"])
def test_graph_changed_tests_and_nontarget_recommendations_match_predecessor(case):
    payload = request_for(case)
    prior = output(payload, enabled=False)
    after = output(payload)
    ignored = (
        {f"{TEST_FILE}::{name}" for name in NUMERIC_TESTS} if case == "unicode_escapes" else set()
    )
    assert after.nodes == prior.nodes
    assert after.edges == prior.edges
    assert after.changed == prior.changed
    assert after.recommendations == [
        rec for rec in prior.recommendations if rec.symbol not in ignored
    ]

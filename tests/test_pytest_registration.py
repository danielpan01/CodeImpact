"""Source-only controls for additive pytest test registration."""

import pytest
from test_middle_tokens import CANDIDATES, LIBRARY, TARGET, TEST_FILE, request_for

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

NUMERIC_TESTS = (*CANDIDATES, "test_src_to_tokens_escaped_nl_no_left_ws")
TEST_MODULE = f"{TEST_FILE}::<module>"
LIBRARY_MODULE = f"{LIBRARY}::<module>"


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_additive_registration_reconsiders_only_the_numeric_callers(case):
    request = AnalysisRequest.model_validate(request_for(case))
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    recommendations = {rec.symbol: rec for rec in report.recommendations}
    for name in NUMERIC_TESTS:
        sid = f"{TEST_FILE}::{name}"
        if case == "tstrings":
            assert sid not in recommendations
        else:
            assert recommendations[sid].evidence_path == [sid, TEST_MODULE, LIBRARY_MODULE]
            assert recommendations[sid].path_revision == "both"
        assert any(
            edge.source == sid
            and edge.target == TARGET
            and edge.kind == "call"
            and edge.before
            and edge.after
            for edge in report.edges
        )


@pytest.mark.parametrize(
    "extra",
    [
        "pytest = other_pytest",
        "src_to_tokens = replacement",
        "pytestmark = pytest.mark.skip",
        "pytest_plugins = ('custom',)",
        "def setup_module():\n    configure()",
        "def pytest_generate_tests(metafunc):\n    configure()",
        "@pytest.fixture(autouse=True)\ndef globally_used():\n    configure()",
        "@opaque()\ndef test_custom():\n    pass",
        "@pytest.mark.skipif(condition(), reason='dynamic')\ndef test_custom():\n    pass",
        "@pytest.mark.parametrize('value', values())\ndef test_custom(value):\n    pass",
        "@pytest.mark.parametrize('value', [computed()])\ndef test_custom(value):\n    pass",
        "@pytest.mark.parametrize('value', [1], indirect=True)\ndef test_custom(value):\n    pass",
        "@pytest.mark.parametrize(('x', 'y'), [(1,)])\ndef test_custom(x, y):\n    pass",
        "@pytest.mark.parametrize(('x', 'x'), [(1, 2)])\ndef test_custom(x, y):\n    pass",
        "@pytest.mark.parametrize('x', [1])\ndef test_custom(x, extra_fixture):\n    pass",
        "def test_custom(extra_fixture):\n    pass",
        "def test_custom(x=effect()):\n    pass",
        "from opaque import external",
        "from tokenize_rt import unknown_export",
    ],
)
def test_unknown_registration_preserves_each_numeric_recommendation(extra):
    payload = request_for("tstrings")
    payload["head"]["files"][TEST_FILE] += f"\n\n{extra}\n"
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    baseline = analyze(request, regex_helpers=False, pytest_registration=False)
    assert report.recommendations == baseline.recommendations


@pytest.mark.parametrize("revision", ["base", "head"])
@pytest.mark.parametrize(
    "path, content",
    [
        ("conftest.py", "import pytest\n@pytest.fixture(autouse=True)\ndef fixture(): pass\n"),
        ("tests/conftest.py", "def pytest_collection_modifyitems(items): items.reverse()\n"),
        ("tests/__init__.py", "initialize_collection()\n"),
        ("pytest.py", "mark = opaque\n"),
    ],
)
def test_one_sided_collection_or_binding_proof_preserves_evidence(revision, path, content):
    payload = request_for("tstrings")
    payload[revision]["files"][path] = content
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    baseline = analyze(request, regex_helpers=False, pytest_registration=False)
    assert report.recommendations == baseline.recommendations


@pytest.mark.parametrize(
    "extra", ["from tokenize_rt import setUpModule", "from tokenize_rt import load_tests"]
)
def test_added_import_cannot_supply_collection_hook(extra):
    payload = request_for("tstrings")
    member = extra.split()[-1]
    payload["head"]["files"][LIBRARY] += f"\n\ndef {member}():\n    pass\n"
    payload["head"]["files"][TEST_FILE] += f"\n{extra}\n"
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    assert (
        report.recommendations
        == analyze(request, regex_helpers=False, pytest_registration=False).recommendations
    )


def test_import_must_reuse_an_already_loaded_library():
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[TEST_FILE] = files[TEST_FILE].replace(
        "from tokenize_rt import _re_partition\nfrom tokenize_rt import curly_escape\n",
        "from tokenize_rt import curly_escape\nfrom tokenize_rt import _re_partition\n",
    )
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    assert (
        report.recommendations
        == analyze(request, regex_helpers=False, pytest_registration=False).recommendations
    )


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_unrelated_recommendations_and_changed_tests_keep_exact_evidence(case):
    request = AnalysisRequest.model_validate(request_for(case))
    before = analyze(
        request,
        regex_helpers=False,
        pytest_registration=False,
        token_pipelines=False,
        token_cli=False,
    )
    after = analyze(
        request,
        regex_helpers=False,
        regex_initializer=False,
        token_operations=False,
        token_pipelines=False,
        token_cli=False,
        token_curly_escape=False,
    )
    validate_report(request, after)
    numeric = {f"{TEST_FILE}::{name}" for name in NUMERIC_TESTS}
    assert before.nodes == after.nodes
    assert before.edges == after.edges
    assert [rec for rec in before.recommendations if rec.symbol not in numeric] == [
        rec for rec in after.recommendations if rec.symbol not in numeric
    ]


def test_an_independent_call_to_the_added_helper_remains_selected():
    payload = request_for("unicode_escapes")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        files[TEST_FILE] += (
            "\n\ndef test_helper_control():\n    src_to_tokens('1')\n    curly_escape('{name}')\n"
        )
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    allowed = next(
        rec for rec in report.recommendations if rec.symbol.endswith("::test_helper_control")
    )
    assert allowed.evidence_path == [allowed.symbol, f"{LIBRARY}::curly_escape"]
    assert allowed.path_revision == "after"


def test_duplicate_test_binding_disqualifies_module_proof():
    payload = request_for("tstrings")
    payload["head"]["files"][TEST_FILE] += "\n\ndef test_src_to_tokens_simple():\n    pass\n"
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    assert (
        report.recommendations
        == analyze(request, regex_helpers=False, pytest_registration=False).recommendations
    )


def test_another_production_edit_retains_the_aggregate_path():
    payload = request_for("tstrings")
    for value, revision in enumerate(("base", "head")):
        files = payload[revision]["files"]
        files[LIBRARY] += f"\n\ndef another_function():\n    return {value}\n"
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    recommendations = {rec.symbol: rec for rec in report.recommendations}
    sid = f"{TEST_FILE}::{NUMERIC_TESTS[0]}"
    assert recommendations[sid].evidence_path == [sid, TEST_MODULE, LIBRARY_MODULE]


def test_new_scalar_parameter_rows_are_local_to_the_added_test():
    payload = request_for("tstrings")
    payload["head"]["files"][TEST_FILE] += (
        "\n\n@pytest.mark.parametrize('value', (0, 1))\ndef test_local_table(value):\n"
        "    assert value >= 0\n"
    )
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, regex_helpers=False, regex_initializer=False, token_operations=False)
    validate_report(request, report)
    recommendations = {rec.symbol: rec for rec in report.recommendations}
    assert all(f"{TEST_FILE}::{name}" not in recommendations for name in NUMERIC_TESTS)
    sid = f"{TEST_FILE}::test_local_table"
    assert recommendations[sid].evidence_path == [sid]

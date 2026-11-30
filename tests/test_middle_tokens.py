"""Check recommendation paths without running any captured Python."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CASES = Path(__file__).resolve().parents[1] / "datasets/real-v6/cases"
LIBRARY = "tokenize_rt.py"
TEST_FILE = "tests/tokenize_rt_test.py"
TARGET = f"{LIBRARY}::src_to_tokens"
CANDIDATES = (
    "test_src_to_tokens_simple",
    "test_src_to_tokens_no_eol_eof",
    "test_src_to_tokens_escaped_nl",
    "test_src_to_tokens_escaped_nl_windows",
    "test_src_to_tokens_implicit_continue",
)


def request_for(case):
    return json.loads((CASES / f"tokenize_rt_{case}.json").read_text())["request"]


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_ordinary_literals_keep_the_independent_test_module_fallback(case):
    request = AnalysisRequest.model_validate(request_for(case))
    report = analyze(request, pytest_registration=False)
    validate_report(request, report)
    recommendations = {item.symbol: item for item in report.recommendations}
    for name in CANDIDATES:
        test_id = f"{TEST_FILE}::{name}"
        assert recommendations[test_id].evidence_path == [test_id, f"{TEST_FILE}::<module>"]
        assert any(
            edge.source == test_id
            and edge.target == TARGET
            and edge.kind == "call"
            and edge.before
            and edge.after
            for edge in report.edges
        )


@pytest.mark.parametrize(
    "extra",
    [
        """src_to_tokens('f" a {{ {b} }} c"')""",
        """src_to_tokens('t" a {{ {b} }} c"')""",
        """src_to_tokens(r'f" \\N{SNOWMAN} "')""",
        "src_to_tokens(unknown)",
        "src_to_tokens(*('1',))",
        "another = src_to_tokens",
    ],
)
def test_unproved_second_use_keeps_the_direct_call_evidence(extra):
    payload = request_for("tstrings")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        files[TEST_FILE] += f"\n\ndef test_probe():\n    src_to_tokens('1')\n    {extra}\n"
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, pytest_registration=False)
    validate_report(request, report)
    probe = next(r for r in report.recommendations if r.symbol == f"{TEST_FILE}::test_probe")
    assert probe.evidence_path == [probe.symbol, TARGET]
    assert probe.path_revision == "both"


@pytest.mark.parametrize(
    "path, extra",
    [
        (LIBRARY, "tokenize = get_tokenizer()"),
        (LIBRARY, "tokenize.generate_tokens = custom_tokenizer"),
        (LIBRARY, "initialize()"),
        (LIBRARY, "_escaped_nl_re = custom_regex"),
        (TEST_FILE, "pytest_plugins = ['custom']"),
        ("tests/conftest.py", "def pytest_configure(config):\n    pass"),
    ],
)
def test_unproved_binding_or_initialization_in_head_keeps_original_evidence(path, extra):
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + f"\n{extra}\n"
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, pytest_registration=False)
    validate_report(request, report)
    candidate = next(
        r for r in report.recommendations if r.symbol == f"{TEST_FILE}::{CANDIDATES[0]}"
    )
    assert candidate.evidence_path == [candidate.symbol, TARGET]
    assert candidate.path_revision == "both"


def test_an_independent_use_of_the_changed_helper_keeps_a_resolved_path():
    payload = request_for("unicode_escapes")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        files[TEST_FILE] += (
            "\n\ndef test_probe():\n    src_to_tokens('1')\n    curly_escape('{q}')\n"
        )
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, pytest_registration=False)
    validate_report(request, report)
    probe = next(r for r in report.recommendations if r.symbol == f"{TEST_FILE}::test_probe")
    assert probe.evidence_path == [probe.symbol, f"{LIBRARY}::curly_escape"]
    assert probe.path_revision == "after"
    assert any(
        edge.source == probe.symbol
        and edge.target == f"{LIBRARY}::curly_escape"
        and not edge.before
        and edge.after
        for edge in report.edges
    )


def test_multiple_proved_calls_remove_only_the_direct_contribution():
    payload = request_for("tstrings")
    for revision in ("base", "head"):
        files = payload[revision]["files"]
        files[TEST_FILE] += (
            "\n\ndef test_probe():\n    src_to_tokens('1')\n    src_to_tokens('2')\n"
        )
    request = AnalysisRequest.model_validate(payload)
    report = analyze(request, pytest_registration=False)
    validate_report(request, report)
    probe = next(r for r in report.recommendations if r.symbol == f"{TEST_FILE}::test_probe")
    assert probe.evidence_path == [probe.symbol, f"{TEST_FILE}::<module>"]


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_changed_test_keeps_direct_precedence(case):
    request = AnalysisRequest.model_validate(request_for(case))
    report = analyze(request, pytest_registration=False)
    validate_report(request, report)
    legacy = analyze(request, middle_tokens=False)
    assert report.edges == legacy.edges
    old = {rec.symbol: rec for rec in legacy.recommendations}
    direct = [rec for rec in report.recommendations if rec.evidence_path == [rec.symbol]]
    assert direct
    assert all(rec == old[rec.symbol] for rec in direct)


def test_unsupported_tied_routes_keep_the_original_ranking():
    payload = request_for("tstrings")
    for value, revision in enumerate(("base", "head")):
        files = payload[revision]["files"]
        files[LIBRARY] += (
            f"\n\ndef zz_edited():\n    return {value}\n"
            "\n\ndef aaa_via_other_edit():\n    return zz_edited()\n"
            "\n\ndef zzz_via_converter():\n    return src_to_tokens('x = 5')\n"
        )
        files[TEST_FILE] += (
            "\nfrom tokenize_rt import aaa_via_other_edit\n"
            "from tokenize_rt import zzz_via_converter\n"
            "\n\ndef test_probe():\n    aaa_via_other_edit()\n    zzz_via_converter()\n"
        )
    request = AnalysisRequest.model_validate(payload)
    sid = f"{TEST_FILE}::test_probe"
    previous = next(
        rec for rec in analyze(request, middle_tokens=False).recommendations if rec.symbol == sid
    )
    report = analyze(request, pytest_registration=False)
    validate_report(request, report)
    assert next(rec for rec in report.recommendations if rec.symbol == sid) == previous

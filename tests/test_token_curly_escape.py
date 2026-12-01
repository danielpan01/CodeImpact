"""Source-only regressions for the unchanged named-escape helper test."""

import pytest
from test_middle_tokens import LIBRARY, TEST_FILE, request_for
from test_token_pipelines import output, recommendation
from test_token_string_parts import modify_test

NAME = "test_curly_escape"
SID = f"{TEST_FILE}::{NAME}"
HELPER = f"{LIBRARY}::curly_escape"
MODULE = f"{TEST_FILE}::<module>"
ROUNDTRIP = "test_roundtrip_tokenize"


def test_only_the_unchanged_escape_test_loses_its_module_fallback():
    payload = request_for("tstrings")
    before = output(payload, token_curly_escape=False)
    previous = recommendation(before, NAME)
    assert previous.evidence_path == [SID, MODULE]
    assert previous.path_revision == "both"
    report = output(payload)
    assert SID not in {item.symbol for item in report.recommendations}
    assert report.recommendations == [item for item in before.recommendations if item != previous]
    assert report.edges == before.edges
    assert any(
        edge.source == SID and edge.target == HELPER and edge.before and edge.after
        for edge in report.edges
    )


@pytest.mark.parametrize(
    "old, new",
    [
        ("('{foo}', '{{foo}}')", "(make_text(), '{{foo}}')"),
        ("('{foo}', '{{foo}}')", "('{quux}', '{{quux}}')"),
        ("('{foo}', '{{foo}}')", "('{foo}', '{foo}')"),
        ("    ),\n)", "    ),\n    indirect=True,\n)"),
        ("def test_curly_escape(s, expected):", "def test_curly_escape(s, expected, fixture):"),
        (
            "    assert curly_escape(s)",
            "    curly_escape = replacement\n    assert curly_escape(s)",
        ),
        ("    assert curly_escape(s)", "    src_to_tokens(computed)\n    assert curly_escape(s)"),
        ("    assert curly_escape(s)", "    inspect_re_cache()\n    assert curly_escape(s)"),
    ],
)
def test_unproved_rows_calls_or_setup_preserve_the_previous_recommendation(old, new):
    payload = request_for("tstrings")
    modify_test(payload, NAME, lambda source: source.replace(old, new, 1))
    item = recommendation(output(payload), NAME)
    assert SID == item.symbol and item.path_revision == "both"


@pytest.mark.parametrize(
    "path, extra",
    [
        (TEST_FILE, "curly_escape = other"),
        (TEST_FILE, "pytest = other"),
        ("tests/conftest.py", "def pytest_configure(config): configure(config)"),
        ("tests/test_other.py", "pytest_plugins = ['plugin']"),
        ("pytest.py", ""),
        ("re.py", "def compile(pattern): return pattern"),
        (LIBRARY, "re.compile = other"),
        (LIBRARY, "enumerate = other"),
        (LIBRARY, "NAMED_UNICODE_RE = unknown"),
    ],
)
def test_bindings_and_collection_must_hold_in_both_revisions(path, extra):
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + f"\n{extra}\n"
    assert recommendation(output(payload), NAME).symbol == SID


def test_independent_changed_helper_keeps_the_resolved_call():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[LIBRARY] = files[LIBRARY].replace("if i % 2 == 0", "if i % 2 == 1")
    item = recommendation(output(payload), NAME)
    assert item.evidence_path == [SID, HELPER]
    assert item.path_revision == "both"


def test_changed_regex_retains_the_module_path():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[LIBRARY] = files[LIBRARY].replace("[^}]+", "[^}]*", 1)
    assert recommendation(output(payload), NAME).evidence_path == [SID, MODULE]


def test_removal_of_another_imported_member_leaves_collection_unproved():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    # Removing another member imported by the test module still affects its load.
    files[LIBRARY] = files[LIBRARY].replace("def main(", "def renamed_main(", 1)
    previous = recommendation(output(payload, token_curly_escape=False), NAME)
    assert previous.evidence_path == [SID, MODULE]
    assert recommendation(output(payload), NAME) == previous


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_direct_changes_and_both_roundtrip_recommendations_remain(case):
    report = output(request_for(case))
    direct = "test_src_to_tokens_tstring_with_escapes" if case == "tstrings" else NAME
    record = recommendation(report, direct)
    assert record.evidence_path == [record.symbol]
    assert record.path_revision == "after"
    roundtrip = recommendation(report, ROUNDTRIP)
    assert roundtrip.evidence_path == [roundtrip.symbol, f"{LIBRARY}::src_to_tokens"]
    assert roundtrip.path_revision == "both"

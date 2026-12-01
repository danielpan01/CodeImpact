"""Source-only regressions for the closed version-gated f-string forms."""

import pytest
from test_middle_tokens import LIBRARY, TARGET, TEST_FILE, request_for
from test_token_pipelines import output, recommendation
from test_token_string_parts import modify_test

EMPTY = "test_rfind_string_parts_py312_plus"
ESCAPES = "test_src_to_tokens_fstring_with_escapes"
NAMED = "test_src_to_tokens_fstring_with_named_escapes"
TEMPLATE = "test_src_to_tokens_tstring_with_escapes"
TARGETS = (
    ("tstrings", EMPTY),
    ("unicode_escapes", EMPTY),
    ("tstrings", ESCAPES),
    ("tstrings", NAMED),
)


@pytest.mark.parametrize("case, name", TARGETS)
def test_proved_fstring_has_no_changed_path(case, name):
    report = output(request_for(case))
    sid = f"{TEST_FILE}::{name}"
    assert sid not in {item.symbol for item in report.recommendations}
    targets = {
        edge.target
        for edge in report.edges
        if edge.source == sid and edge.kind == "call" and edge.before and edge.after
    }
    assert TARGET in targets
    if name == EMPTY:
        assert f"{LIBRARY}::rfind_string_parts" in targets


@pytest.mark.parametrize(
    "name, old, new",
    [
        (EMPTY, ">= (3, 12)", ">= (3, 13)"),
        (EMPTY, ">= (3, 12)", "> (3, 12)"),
        (EMPTY, "sys.version_info", "get_version()"),
        (EMPTY, "src_to_tokens(\"f''\")", "src_to_tokens(\"f'{x}'\")"),
        (EMPTY, "src_to_tokens(\"f''\")", "src_to_tokens(\"t''\")"),
        (EMPTY, "src_to_tokens(\"f''\")", "src_to_tokens(source())"),
        (EMPTY, "rfind_string_parts(tokens, 0)", "rfind_string_parts(tokens, 1)"),
        (EMPTY, "rfind_string_parts(tokens, 0)", "rfind_string_parts(tokens, False)"),
        (EMPTY, "== (0,)", "== (True,)"),
        (EMPTY, "== (0,)", "== ()"),
        (EMPTY, "== ()", "== (0,)"),
        (EMPTY, "    if sys", "    escape(tokens)\n    if sys"),
        (EMPTY, "    if sys", "    tokens.pop()\n    if sys"),
        (EMPTY, "    if sys", "    sys = other\n    if sys"),
        (ESCAPES, ">= (3, 12)", ">= (3, 13)"),
        (ESCAPES, "src=' a {{'", "src=' a {'"),
        (ESCAPES, "src=' c', line=1, utf8_byte_offset=14", "src=' c', line=1, utf8_byte_offset=13"),
        (ESCAPES, "    if sys", "    src_to_tokens(other)\n    if sys"),
        (ESCAPES, "    if sys", "    Token = other\n    if sys"),
        (NAMED, "SNOWMAN", "GREEK SMALL LETTER ALPHA"),
        (NAMED, "src=' ', line=1, utf8_byte_offset=14", "src=' ', line=1, utf8_byte_offset=15"),
    ],
)
def test_unproved_version_input_or_observation_keeps_the_converter(name, old, new):
    payload = request_for("tstrings")

    def replace(candidate):
        assert old in candidate
        return candidate.replace(old, new, 1)

    modify_test(payload, name, replace)
    item = recommendation(output(payload), name)
    assert item.evidence_path == [item.symbol, TARGET]
    assert item.path_revision == "both"


@pytest.mark.parametrize(
    "path, extra, name",
    [
        (TEST_FILE, "sys = other", EMPTY),
        (TEST_FILE, "sys.version_info = (3, 12)", EMPTY),
        (TEST_FILE, "rfind_string_parts = other", EMPTY),
        ("sys.py", "version_info = (3, 9)", EMPTY),
        ("token.py", "def local_token(): pass", EMPTY),
        (LIBRARY, "curly_escape = replacement", ESCAPES),
        (LIBRARY, "NAMED_UNICODE_RE = replacement", NAMED),
        (LIBRARY, "enumerate = replacement", ESCAPES),
        (LIBRARY, "re.compile = replacement", NAMED),
        ("re.py", "def compile(pattern): pass", ESCAPES),
        ("tests/conftest.py", "def pytest_configure(config): pass", EMPTY),
    ],
)
def test_one_unproved_binding_or_setup_keeps_the_converter(path, extra, name):
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + f"\n{extra}\n"
    item = recommendation(output(payload), name)
    assert item.evidence_path == [item.symbol, TARGET]


def test_changed_escape_helper_keeps_both_escape_recommendations():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[LIBRARY] = files[LIBRARY].replace("parts = NAMED_UNICODE_RE.split(s)", "parts = ['x', s]")
    report = output(payload)
    for name in (ESCAPES, NAMED):
        assert recommendation(report, name).evidence_path[-1] == TARGET


def test_unproved_converter_body_keeps_both_escape_recommendations():
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    files[LIBRARY] = files[LIBRARY].replace(
        "ecol += len(new_tok_text)", "ecol += 1 + len(new_tok_text)"
    )
    report = output(payload)
    for name in (ESCAPES, NAMED):
        assert recommendation(report, name).evidence_path[-1] == TARGET


def test_independent_initialization_remains_eligible():
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += "\n\ndef independent():\n    return 1\n"
    item = recommendation(output(payload), EMPTY)
    assert item.evidence_path == [item.symbol, f"{TEST_FILE}::<module>", f"{LIBRARY}::<module>"]


@pytest.mark.parametrize("case", ["tstrings", "unicode_escapes"])
def test_only_the_proved_recommendations_change_and_graph_matches(case):
    payload = request_for(case)
    baseline = output(payload, token_versioned_fstrings=False)
    report = output(payload)
    assert report.nodes == baseline.nodes
    assert report.edges == baseline.edges
    assert report.changed == baseline.changed
    removed = {f"{TEST_FILE}::{name}" for target_case, name in TARGETS if target_case == case}
    assert report.recommendations == [
        item for item in baseline.recommendations if item.symbol not in removed
    ]
    if case == "tstrings":
        added = recommendation(report, TEMPLATE)
        assert added.evidence_path == [added.symbol]
    else:
        added = recommendation(report, NAMED)
        assert added.evidence_path == [added.symbol]
        assert recommendation(report, ESCAPES).evidence_path[-1] == TARGET

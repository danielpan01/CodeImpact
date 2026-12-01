"""Check ordinary adjacent and multiline strings as captured source text."""

import ast

import pytest
from test_middle_tokens import LIBRARY, TARGET, TEST_FILE, request_for
from test_token_pipelines import output, recommendation
from test_token_string_parts import CASES, modify_test

ADJACENT = "test_rfind_string_parts_multiple_tokens"
MULTILINE = "test_src_to_tokens_multiline_string"
ROWS = (
    ('"foo" "bar"', 2, (0, 2)),
    ('"""foo""" "bar"', 2, (0, 2)),
    ('(\n    "foo"\n    "bar"\n)', 8, (3, 6)),
    ('print(\n    "foo"\n    "bar"\n)', 7, (4, 7)),
)


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("name", (ADJACENT, MULTILINE))
def test_both_revisions_bypass_the_edited_branch(case, name):
    report = output(request_for(case))
    sid = f"{TEST_FILE}::{name}"
    assert sid not in {rec.symbol for rec in report.recommendations}
    targets = {
        edge.target
        for edge in report.edges
        if edge.source == sid and edge.kind == "call" and edge.before and edge.after
    }
    assert TARGET in targets
    if name == ADJACENT:
        assert f"{LIBRARY}::rfind_string_parts" in targets


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("row", ROWS)
def test_each_adjacent_row_is_proved_in_isolation(case, row):
    payload = request_for(case)

    def singleton(candidate):
        table = ast.parse(candidate).body[0].decorator_list[0].args[1]
        return candidate.replace(ast.get_source_segment(candidate, table), repr((row,)), 1)

    modify_test(payload, ADJACENT, singleton)
    assert f"{TEST_FILE}::{ADJACENT}" not in {rec.symbol for rec in output(payload).recommendations}


@pytest.mark.parametrize(
    "name, old, new",
    [
        (ADJACENT, "2, (0, 2)", "3, (0, 2)"),
        (ADJACENT, "2, (0, 2)", "-1, (0, 2)"),
        (ADJACENT, "2, (0, 2)", "False, (0, 2)"),
        (ADJACENT, "2, (0, 2)", "2, (2, 0)"),
        (ADJACENT, "2, (0, 2)", "2, (0, True)"),
        (ADJACENT, "7,\n            (4, 7)", "9,\n            ()"),
        (ADJACENT, repr('"foo" "bar"'), "build_source()"),
        (ADJACENT, repr('"foo" "bar"'), repr('f"foo{x}" "bar"')),
        (ADJACENT, repr('"foo" "bar"'), repr('t"foo{x}" "bar"')),
        (ADJACENT, repr('"foo" "bar"'), repr('"foo" \\\n"bar"')),
        (ADJACENT, repr('"foo" "bar"'), repr(r'f"\N{SNOWMAN}" "bar"')),
        (ADJACENT, "    assert rfind", "    tokens.pop()\n    assert rfind"),
        (ADJACENT, "    assert rfind", "    escape(tokens)\n    assert rfind"),
        (ADJACENT, "    assert rfind", "    rfind_string_parts = other\n    assert rfind"),
        (MULTILINE, "src='.', line=3, utf8_byte_offset=3", "src='.', line=3, utf8_byte_offset=4"),
        (MULTILINE, "src='.', line=3, utf8_byte_offset=3", "src='.', line=4, utf8_byte_offset=3"),
        (MULTILINE, "src='.', line=3, utf8_byte_offset=3", "src='=', line=3, utf8_byte_offset=3"),
        (
            MULTILINE,
            "src='x', line=1, utf8_byte_offset=0",
            "src='x', line=1, utf8_byte_offset=False",
        ),
        (MULTILINE, "    assert ret", "    ret.pop()\n    assert ret"),
        (MULTILINE, "    assert ret", "    escape(ret)\n    assert ret"),
        (MULTILINE, "    assert ret", "    src_to_tokens(other)\n    assert ret"),
        (MULTILINE, "    assert ret", "    Token = other\n    assert ret"),
        (MULTILINE, "    ret = src_to_tokens(src)", "    ret = src_to_tokens(build_source())"),
        (MULTILINE, 'x = """', 'x = f"""'),
        (MULTILINE, 'x = """', 'x = t"""'),
        (MULTILINE, "  y", "  é"),
    ],
)
def test_unproved_inputs_or_assertions_keep_the_converter_path(name, old, new):
    payload = request_for("tstrings")

    def replace(candidate):
        assert old in candidate
        return candidate.replace(old, new, 1)

    modify_test(payload, name, replace)
    item = recommendation(output(payload), name)
    assert item.evidence_path == [item.symbol, TARGET]
    assert item.path_revision == "both"


@pytest.mark.parametrize(
    "path, addition, name",
    [
        (LIBRARY, "rfind_string_parts = replaced", ADJACENT),
        (LIBRARY, "Token = replaced", MULTILINE),
        (TEST_FILE, "Token = replaced", MULTILINE),
        (LIBRARY, "tokenize.generate_tokens = replaced", MULTILINE),
        ("token.py", "def local_token(): pass", MULTILINE),
        ("tests/conftest.py", "def pytest_configure(config): pass", ADJACENT),
    ],
)
def test_one_sided_setup_or_binding_keeps_the_converter_path(path, addition, name):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + f"\n{addition}\n"
    item = recommendation(output(payload), name)
    assert item.evidence_path == [item.symbol, TARGET]


def test_direct_edit_keeps_precedence():
    payload = request_for("tstrings")
    modify_test(
        payload,
        MULTILINE,
        lambda test: test.replace("assert ret", "assert not ret"),
        ("head",),
    )
    item = recommendation(output(payload), MULTILINE)
    assert item.evidence_path == [item.symbol]


def test_independent_initialization_stays_selected():
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += "\n\ndef independent():\n    return 1\n"
    report = output(payload)
    for name in (ADJACENT, MULTILINE):
        item = recommendation(report, name)
        assert item.evidence_path == [item.symbol, f"{TEST_FILE}::<module>", f"{LIBRARY}::<module>"]


@pytest.mark.parametrize("case", CASES)
def test_only_the_two_recommendations_change_and_graph_matches(case):
    payload = request_for(case)
    baseline = output(payload, token_adjacent_strings=False, token_versioned_fstrings=False)
    report = output(payload, token_versioned_fstrings=False)
    assert report.nodes == baseline.nodes
    assert report.edges == baseline.edges
    assert report.changed == baseline.changed
    removed = {f"{TEST_FILE}::{name}" for name in (ADJACENT, MULTILINE)}
    assert report.recommendations == [
        rec for rec in baseline.recommendations if rec.symbol not in removed
    ]

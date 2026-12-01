"""Check the tokenizer CLI path through symbolic pytest fixtures."""

import pytest
from test_middle_tokens import LIBRARY, TARGET, TEST_FILE, request_for
from test_token_pipelines import output, recommendation
from test_token_string_parts import CASES, modify_test

NAME = "test_main"
SID = f"{TEST_FILE}::{NAME}"
MAIN = f"{LIBRARY}::main"


@pytest.mark.parametrize("case", CASES)
def test_verified_cli_keeps_edges_but_drops_the_recommendation(case):
    report = output(request_for(case))
    assert SID not in {item.symbol for item in report.recommendations}
    assert {(SID, MAIN), (MAIN, TARGET)} <= {
        (edge.source, edge.target)
        for edge in report.edges
        if edge.kind == "call" and edge.before and edge.after
    }


@pytest.mark.parametrize(
    "old, new",
    [
        ("joinpath('simple.py')", "joinpath(name)"),
        ("joinpath('simple.py')", "joinpath('../simple.py')"),
        ("write_text('x = 5\\n')", "write_text(contents)"),
        ("write_text('x = 5\\n')", "write_text('x = 7\\n')"),
        ("write_text('x = 5\\n')", "write_text('t\"hello {x}\"')"),
        ("write_text('x = 5\\n')", "write_text('x = 5\\n', encoding=codec)"),
        ("    main((str(f),))", "    main()"),
        ("main((str(f),))", "main((str(f), 'extra'))"),
        ("main((str(f),))", "main((str(other),))"),
        ("main((str(f),))", "f.unlink()\n    main((str(f),))"),
        ("main((str(f),))", "f.write_text(other)\n    main((str(f),))"),
        ("main((str(f),))", "expose(f)\n    main((str(f),))"),
        ("main((str(f),))", "str = replacement\n    main((str(f),))"),
        ("capsys.readouterr()", "capture.readouterr()"),
        ("out, _ = capsys", "_, out = capsys"),
        ("1:5 NEWLINE", "1:6 NEWLINE"),
        ("2:0 ENDMARKER", "1:0 ENDMARKER"),
        ("(capsys, tmp_path)", "(capsys, tmp_path=default)"),
    ],
)
def test_unproved_fixture_usage_path_or_output_keeps_the_converter(old, new):
    payload = request_for("tstrings")

    def replace(candidate):
        assert old in candidate
        return candidate.replace(old, new, 1)

    modify_test(payload, NAME, replace)
    item = recommendation(output(payload), NAME)
    assert item.evidence_path == [SID, MAIN, TARGET]
    assert item.path_revision == "both"


@pytest.mark.parametrize(
    "path, extra",
    [
        ("conftest.py", "import pytest\n@pytest.fixture\ndef capsys(): return object()"),
        ("tests/conftest.py", "import pytest\n@pytest.fixture\ndef tmp_path(): return object()"),
        (TEST_FILE, "import pytest\n@pytest.fixture\ndef tmp_path(): return object()"),
        (TEST_FILE, "pytest_plugins = ['plugin']"),
        (TEST_FILE, "str = other"),
        (TEST_FILE, "main = other"),
        ("tests/test_other.py", "pytest_plugins = ['plugin']"),
        ("argparse.py", "def ArgumentParser(): pass"),
        ("pathlib.py", "class Path: pass"),
        ("pytest.py", "def fixture(fn): return fn"),
        ("_pytest/__init__.py", ""),
        (LIBRARY, "argparse.ArgumentParser = other"),
        (LIBRARY, "open = other"),
        (LIBRARY, "print = other"),
        (LIBRARY, "str = other"),
    ],
)
def test_unproved_checkout_binding_preserves_previous_evidence(path, extra):
    payload = request_for("unicode_escapes")
    files = payload["head"]["files"]
    files[path] = files.get(path, "") + f"\n{extra}\n"
    prior = recommendation(output(payload, token_cli=False), NAME)
    assert recommendation(output(payload), NAME) == prior


@pytest.mark.parametrize(
    "old, new",
    [
        ("parser.add_argument('filename')", "parser.add_argument('filename', type=hook)"),
        ("parse_args(argv)", "parse_args()"),
        ("open(args.filename)", "open('other.py')"),
        ("f.read()", "f.read(2)"),
        ("for token in tokens", "for token in reversed(tokens)"),
    ],
)
def test_changed_cli_keeps_its_own_evidence(old, new):
    payload = request_for("tstrings")
    files = payload["head"]["files"]
    assert old in files[LIBRARY]
    files[LIBRARY] = files[LIBRARY].replace(old, new, 1)
    item = recommendation(output(payload), NAME)
    assert item.evidence_path == [SID, MAIN]


def test_directly_edited_cli_test_keeps_precedence():
    payload = request_for("tstrings")
    modify_test(
        payload, NAME, lambda test: test.replace("assert out ==", "assert out !="), ("head",)
    )
    assert recommendation(output(payload), NAME).evidence_path == [SID]


def test_independent_initialization_remains_eligible():
    payload = request_for("unicode_escapes")
    payload["head"]["files"][LIBRARY] += "\n\ndef unrelated_initializer():\n    return 1\n"
    item = recommendation(output(payload), NAME)
    assert item.evidence_path == [SID, f"{TEST_FILE}::<module>", f"{LIBRARY}::<module>"]


def test_other_caller_keeps_the_whole_cli_path():
    payload = request_for("tstrings")
    for side in ("base", "head"):
        payload[side]["files"][TEST_FILE] += "\n\ndef test_other_cli():\n    main(('other.py',))\n"
    report = output(payload)
    item = recommendation(report, "test_other_cli")
    assert item.evidence_path == [item.symbol, MAIN, TARGET]
    assert SID not in {rec.symbol for rec in report.recommendations}


@pytest.mark.parametrize("case", CASES)
def test_only_the_verified_cli_recommendation_changes(case):
    payload = request_for(case)
    baseline = output(payload, token_cli=False)
    report = output(payload)
    assert report.nodes == baseline.nodes
    assert report.edges == baseline.edges
    assert report.changed == baseline.changed
    assert report.recommendations == [
        item for item in baseline.recommendations if item.symbol != SID
    ]

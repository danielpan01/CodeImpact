"""A new parameterized function can register independently of its neighbors."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/split-registration-v1"
TEST = "tests/test_split.py"
GO = TEST + "::test_split_go"
SIMPLE = "tests/test_tokenize.py::test_tokenize_simple"
NEIGHBORS = set(json.loads((DATA / "review.json").read_bytes())["records"])
MODULE = TEST + "::<module>"


def request(*, full=False):
    pair = json.loads((ROOT / "datasets/sqlparse-generator-v1/case.json").read_bytes())["inputs"]
    if not full:
        pair["head"]["files"] = pair["base"]["files"] | {TEST: pair["head"]["files"][TEST]}
    return AnalysisRequest(**pair)


def test_companion_registers_only_the_new_test():
    pair = request()
    report = analyze(pair)
    validate_report(pair, report)
    assert [r.symbol for r in report.recommendations] == [GO]
    assert report.recommendations[0].reason == "Test itself changed"
    assert report.recommendations[0].path_revision == "after"
    assert {e.source for e in report.edges if e.target == MODULE} >= NEIGHBORS


def test_full_preserves_independent_production_paths_for_all_neighbors():
    pair = request(full=True)
    report = analyze(pair)
    validate_report(pair, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[GO].evidence_path == [GO]
    for sid in NEIGHBORS:
        assert rows[sid].evidence_path[-1].startswith("sqlparse/")
        assert rows[sid].path_revision == "both"
    # The nine additional rule readers saturate the existing fan-in cap.
    assert rows[SIMPLE].score == 50
    assert rows[SIMPLE].path_revision == "after"
    assert report.recommendations[13] == rows[SIMPLE]


def test_different_fresh_name_and_rows_still_register_locally():
    pair = request()
    pair.head.files[TEST] = (
        pair.head.files[TEST]
        .replace("test_split_go", "test_extra_cases")
        .replace("('SELECT * FROM foo;\\nGO', 2)", "('query', 1)")
    )
    assert [r.symbol for r in analyze(pair).recommendations] == [TEST + "::test_extra_cases"]


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("'sql, num'", "columns"),
        ("'sql, num'", "'sql, sql'"),
        ("'sql, num'", "'sql'"),
        ("('SELECT * FROM foo;\\nGO', 2)", "('query', count())"),
        ("('SELECT * FROM foo;\\nGO', 2)", "('query',)"),
        ("@pytest.mark.parametrize('sql, num'", "@unproved('sql, num'"),
        ("@pytest.mark.parametrize('sql, num'", "@other\n@pytest.mark.parametrize('sql, num'"),
        ("])\ndef test_split_go", "], indirect=True)\ndef test_split_go"),
        ("def test_split_go(sql, num)", "def test_split_go(sql, num, load_file)"),
        ("def test_split_go(sql, num)", "def test_split_go(sql, num, sql)"),
        ("def test_split_go(sql, num)", "def test_split_go(sql, num=init())"),
        ("def test_split_go(sql, num)", "def test_split_go(sql: make(), num)"),
        ("def test_split_go(sql, num)", "def test_split_go(sql, num) -> make()"),
        ("def test_split_go", "def test_split_simple"),
        (
            "stmts = sqlparse.split(sql)\n    assert len(stmts) == num",
            "__debug__ = sqlparse.split(sql)\n    assert len(__debug__) == num",
        ),
    ],
)
def test_ambiguous_registration_keeps_neighbors(old, new):
    pair = request()
    assert old in pair.head.files[TEST]
    pair.head.files[TEST] = pair.head.files[TEST].replace(old, new, 1)
    ast.parse(pair.head.files[TEST])
    rows = {r.symbol: r for r in analyze(pair).recommendations}
    assert rows[TEST + "::test_split_backslash"].evidence_path[-1] == MODULE


@pytest.mark.parametrize(
    ("file", "extra"),
    [
        (TEST, "pytest = replacement"),
        (TEST, "pytest.mark.parametrize = replacement"),
        (TEST, "pytestmark = pytest.mark.usefixtures('setup')"),
        (TEST, "def setup_module(): pass"),
        ("tests/conftest.py", "def pytest_collection_modifyitems(items): pass"),
        ("tests/conftest.py", "def pytest_generate_tests(metafunc): pass"),
        ("tests/conftest.py", "@pytest.fixture(autouse=True)\ndef extra(): pass"),
        ("tests/conftest.py", "@pytest.fixture()\ndef sql(): pass"),
        ("pytest.py", "mark = custom"),
    ],
)
def test_shared_or_rebound_setup_declines_even_when_unchanged(file, extra):
    pair = request()
    for snapshot in (pair.base, pair.head):
        if file == TEST:
            snapshot.files[file] = snapshot.files[file].replace(
                "import sqlparse", "import sqlparse\n" + extra
            )
        else:
            snapshot.files[file] = snapshot.files.get(file, "") + "\n" + extra + "\n"
        ast.parse(snapshot.files[file])
    rows = {r.symbol: r for r in analyze(pair).recommendations}
    assert rows[TEST + "::test_split_backslash"].evidence_path[-1] == MODULE


@pytest.mark.parametrize("side", ["base", "head"])
def test_registration_must_be_proved_in_both_revisions(side):
    pair = request()
    getattr(pair, side).files["tests/conftest.py"] += (
        "\ndef pytest_collection_modifyitems(items): pass\n"
    )
    rows = {r.symbol: r for r in analyze(pair).recommendations}
    assert rows[TEST + "::test_split_backslash"].evidence_path[-1] == MODULE


@pytest.mark.parametrize(
    "suffix",
    [
        "    pytest.mark.parametrize = other\n",
        "    global pytest\n    pytest = other\n",
        "    setattr(pytest, 'mark', other)\n",
    ],
)
def test_opaque_or_mutating_added_body_is_outside_scope(suffix):
    pair = request()
    pair.head.files[TEST] += suffix
    ast.parse(pair.head.files[TEST])
    rows = {r.symbol: r for r in analyze(pair).recommendations}
    assert rows[TEST + "::test_split_backslash"].evidence_path[-1] == MODULE


def test_expanded_review_preserves_production_and_budget_tradeoff(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_split_registration")
    scopes = gate.replay()["upstream_and_projections"]
    full = scopes["upstream_full"]
    assert set(full["changed_witnesses"]) == NEIGHBORS
    assert not full["added"] and not full["removed"]
    assert full["reviewed_ranks"]["before"][SIMPLE] == 25
    assert full["reviewed_ranks"]["after"][SIMPLE] == 5
    assert len(full["unreviewed_ids"]) == 247
    for sid, change in full["changed_witnesses"].items():
        assert change["before"]["evidence_path"] == [sid, MODULE]
        assert (change["before"]["score"], change["after"]["score"]) == (50, 17)
        assert change["before"]["path_revision"] == change["after"]["path_revision"] == "both"
    for key in ("lexer_only", "splitter_only"):
        assert not scopes[key]["changed_witnesses"]
        assert scopes[key]["all_head_budgets"] == scopes[key]["before"]["all_head_budgets"]
    companion = scopes["companion_only"]
    assert set(companion["removed"]) >= NEIGHBORS
    assert companion["all_head_budgets"]["10"]["picks"] == [GO]
    assert companion["all_head_budgets"]["10"]["unused_slots"] == 9
    for k, hits, unreviewed in (("1", 1, 0), ("3", 3, 0), ("5", 5, 0), ("10", 5, 5)):
        old = full["before"]["all_head_budgets"][k]
        new = full["all_head_budgets"][k]
        assert len(new["missed_affected"]) == 18 - hits
        assert len(new["unreviewed_picks"]) == unreviewed
        assert (SIMPLE in new["picks"]) == (int(k) >= 5)
        if k == "10":
            assert len(old["affected_picks"]) == 7
            assert len(old["uncertain_picks"]) == 3
            assert set(old["picks"]) - set(new["picks"]) == set(old["picks"][4:])


@pytest.mark.parametrize("artifact", ["review.json", "successor.json"])
def test_registration_gate_rejects_drift(artifact, monkeypatch, tmp_path):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    gate = import_module("scripts.evaluate_split_registration")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    (tmp_path / "freeze.json").write_bytes((DATA / "freeze.json").read_bytes())
    (tmp_path / artifact).write_text("{}")
    with pytest.raises(ValueError, match="Registration (input|result) drift"):
        if artifact == "review.json":
            gate.review()
        else:
            gate.replay()

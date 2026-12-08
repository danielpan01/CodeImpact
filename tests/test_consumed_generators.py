"""Distinguish reaching a generator body from merely constructing its iterator."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CASE = Path(__file__).resolve().parents[1] / "datasets/real-fresh-method-v1/case.json"
PACKAGE = "bracex/__init__.py"
TEST_FILE = "tests/test_brace.py"
METHOD = PACKAGE + "::ExpandBrace.expand"
HELPER = PACKAGE + "::iexpand"
TARGET = TEST_FILE + "::TestExpansionLimit.test_expansion_no_limit_iexpand"
CALL = "bracex.iexpand('{1..11}', limit=0)"
ASSERTION = "self.assertEqual(len(list(" + CALL + ")), 11)"


def pair():
    return AnalysisRequest.model_validate(json.loads(CASE.read_bytes())["inputs"])


def edit(side, path, old, new):
    assert side.files[path].count(old) == 1
    side.files[path] = side.files[path].replace(old, new)


def witness(request):
    report = analyze(request)
    validate_report(request, report)
    return next(r for r in report.recommendations if r.symbol == TARGET)


def test_consumption_resolves_the_nonempty_branch_in_each_revision():
    request = pair()
    for snapshot, end in ((request.base, 412), (request.head, 414)):
        index = build_index(snapshot)
        for target in (PACKAGE + "::ExpandBrace", METHOD):
            (e,) = index.edges[HELPER, target, "call"].evidence
            assert e.location.line == e.location.end_line == 56
            if target == METHOD:
                assert (e.target_location.line, e.target_location.end_line) == (390, end)
                assert "enumerate" in e.text
    rec = witness(request)
    assert rec.evidence_path == [TARGET, HELPER, METHOD]
    assert rec.reason == "Resolved call path" and rec.path_revision == "both"


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (TEST_FILE, ASSERTION, CALL),
        (TEST_FILE, ASSERTION, ASSERTION.replace("'{1..11}'", "''")),
        (TEST_FILE, ASSERTION, ASSERTION.replace("'{1..11}'", "self.input_text")),
        (TEST_FILE, ASSERTION, ASSERTION + "\n        list = tuple"),
        (TEST_FILE, "import unittest", "from helpers import len\nimport unittest"),
        (
            TEST_FILE,
            "class TestExpansionLimit(unittest.TestCase):",
            "class TestExpansionLimit(unittest.TestCase):\n    def setUp(self): mutate()",
        ),
        (
            PACKAGE,
            "class ExpandBrace(object):",
            "class ExpandBrace(object):\n    def __new__(cls, *args): return Other()",
        ),
        (
            PACKAGE,
            "self.keep_escapes = keep_escapes",
            "self.keep_escapes = keep_escapes\n        self.expand = other",
        ),
        (PACKAGE, "import itertools", "import opaque_init\nimport itertools"),
        (PACKAGE, "import itertools", "from custom import enumerate\nimport itertools"),
        (PACKAGE, "i = iter(StringIter(string))", "i = iter(other_stream(string))"),
        (
            "bracex/__meta__.py",
            "from collections import namedtuple",
            "import opaque_init\nfrom collections import namedtuple",
        ),
    ],
)
def test_unsupported_consumption_or_binding_retains_fallback(path, old, new):
    request = pair()
    for side in (request.base, request.head):
        edit(side, path, old, new)
    rec = witness(request)
    assert rec.reason == "Conservative module/import dependency"
    assert METHOD not in rec.evidence_path


def test_peer_consumption_cannot_lend_its_path_to_an_empty_input():
    request = pair()
    for side in (request.base, request.head):
        edit(
            side,
            TEST_FILE,
            ASSERTION,
            ASSERTION.replace("'{1..11}'", "''")
            + "\n\n    def test_other_consumer(self):\n        "
            + ASSERTION,
        )
    report = analyze(request)
    validate_report(request, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[TARGET].reason == "Conservative module/import dependency"
    other = TARGET.rsplit(".", 1)[0] + ".test_other_consumer"
    assert rows[other].evidence_path == [other, HELPER, METHOD]


def test_one_sided_constructor_binding_preserves_an_independent_constructor_path():
    request = pair()
    edit(
        request.head,
        PACKAGE,
        "self.keep_escapes = keep_escapes",
        "self.keep_escapes = keep_escapes\n        self.expand = other",
    )
    report = analyze(request)
    validate_report(request, report)
    edge = next(e for e in report.edges if (e.source, e.target) == (HELPER, METHOD))
    assert edge.revision == "before"
    rec = next(r for r in report.recommendations if r.symbol == TARGET)
    assert rec.evidence_path == [TARGET, HELPER, PACKAGE + "::ExpandBrace"]


@pytest.mark.parametrize(("side", "revision"), [("base", "after"), ("head", "before")])
def test_one_sided_environment_yields_only_its_proved_revision(side, revision):
    request = pair()
    snapshot = getattr(request, side)
    snapshot.files["bracex/__meta__.py"] += "\nimport opaque_init\n"
    rec = witness(request)
    assert rec.evidence_path == [TARGET, HELPER, METHOD] and rec.path_revision == revision


def test_unrelated_method_edit_does_not_inherit_the_range_witness():
    request = pair()
    old = request.base.files[PACKAGE]
    request.head.files[PACKAGE] = old.replace(
        "if not found_literal:", "if not found_literal and not string:"
    )
    rec = witness(request)
    assert rec.reason == "Conservative module/import dependency"


def test_direct_edit_keeps_precedence_with_a_shared_method_edge():
    request = pair()
    # Another test enables the shared method edge in both revisions. The
    # target's own literal is empty in the head, so that stronger path is invalid.
    for side in (request.base, request.head):
        edit(
            side,
            TEST_FILE,
            ASSERTION,
            ASSERTION + "\n\n    def test_other_consumer(self):\n        " + ASSERTION,
        )
    request.head.files[TEST_FILE] = request.head.files[TEST_FILE].replace(
        ASSERTION, ASSERTION.replace("'{1..11}'", "''"), 1
    )
    report = analyze(request)
    validate_report(request, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[TARGET].reason == "Test itself changed"
    other = TARGET.rsplit(".", 1)[0] + ".test_other_consumer"
    assert rows[other].evidence_path == [other, HELPER, METHOD]


def test_source_shadow_of_standard_library_declines():
    request = pair()
    for side in (request.base, request.head):
        side.files["re/__init__.py"] = '"""A different module."""'
    assert witness(request).reason == "Conservative module/import dependency"


def test_consumer_is_identified_by_source_and_bindings():
    request = pair()
    sid = "test_other.py::TestRanges.test_items"
    for side in (request.base, request.head):
        del side.files[TEST_FILE]
        side.files["test_other.py"] = (
            "import unittest\nimport bracex\nclass TestRanges(unittest.TestCase):\n"
            "    def test_items(this):\n"
            "        this.assertEqual(len(list(bracex.iexpand('{1..4}', limit=0))), 4)\n"
        )
        del side.files["tests/test_versions.py"]
        del side.files["tests/__init__.py"]
    report = analyze(request)
    validate_report(request, report)
    assert next(r for r in report.recommendations if r.symbol == sid).evidence_path == [
        sid,
        HELPER,
        METHOD,
    ]


def test_successor_changes_one_witness_and_a_single_edge(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(CASE.parents[2]))
    gate = import_module("scripts.evaluate_consumed_generator")
    result = gate.measure(reverse=True)
    assert result == json.loads((gate.DATA / "successor.json").read_bytes())
    assert list(result["changes"]) == [TARGET]
    change = result["changes"][TARGET]
    assert (change["before_rank"], change["after_rank"]) == (13, 1)
    assert (change["before"]["score"], change["after"]["score"]) == (40, 71)
    (edge,) = result["edges_added"]
    assert (edge["source"], edge["target"], edge["kind"], edge["revision"]) == (
        HELPER,
        METHOD,
        "call",
        "both",
    )
    assert result["edges_removed"] == result["edges_changed"] == []
    assert all(
        row["added"] == [TARGET] and len(row["displaced"]) == 1
        for row in result["combined_budget_delta"].values()
    )
    labels = json.loads((CASE.parent / "labels.json").read_bytes())
    assert {sid for sid, r in labels.items() if r["label"] == "affected"} == set(
        result["result"]["selected"]
    )

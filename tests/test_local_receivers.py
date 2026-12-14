"""Only calls proved on the same fresh object in one revision get a method edge."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TEST = "shortuuid/test_shortuuid.py"
OWNER = "shortuuid/main.py"
INSTANCE = TEST + "::ClassShortUUIDTest.test_random"
METHOD = OWNER + "::ShortUUID.random"
BYPASSES = (
    TEST + "::ClassShortUUIDTest.test_alphabet",
    TEST + "::LegacyShortUUIDTest.test_generation",
)
ALIAS = TEST + "::LegacyShortUUIDTest.test_random"


def pinned():
    pair = json.loads((ROOT / "datasets/heldout-ranking-v1/case.json").read_bytes())
    return AnalysisRequest(label=pair["id"], **pair["inputs"])


def checked(pair):
    report = analyze(pair)
    validate_report(pair, report)
    return report


def test_each_loop_adds_a_call_site_and_keeps_independent_edges(gate):
    pair = pinned()
    report = gate.analyzer.analyze(pair)
    validate_report(pair, report, indexer=gate.analyzer.build_index)
    rows = {r.symbol: r for r in report.recommendations}
    assert report.recommendations[0].symbol == INSTANCE
    assert rows[INSTANCE].evidence_path == [INSTANCE, METHOD]
    assert rows[INSTANCE].score == 81
    assert rows[INSTANCE].reason == "Resolved call path"
    assert rows[INSTANCE].path_revision == "both"
    edges = {e.id: e for e in report.edges}
    (eid,) = rows[INSTANCE].evidence_edges
    call = edges[eid]
    assert (call.source, call.target, call.kind) == (INSTANCE, METHOD, "call")
    for evidence, end in ((call.before, 108), (call.after, 107)):
        assert [(x.location.line, x.location.end_line) for x in evidence] == [(90, 90), (93, 93)]
        assert {(x.target_location.line, x.target_location.end_line) for x in evidence} == {
            (102, end)
        }
    assert not any("Unresolved call su.random:" in w for w in report.warnings)
    assert any("Unresolved call random:" in w for w in report.warnings)
    assert {e.target for e in edges.values() if e.source == INSTANCE} == {
        TEST + "::<module>",
        OWNER + "::ShortUUID",
        METHOD,
    }
    for sid in (*BYPASSES, ALIAS):
        assert rows[sid].score == 40
        assert rows[sid].reason == "Conservative module/import dependency"
        assert not any(e.source == sid and e.target == METHOD for e in edges.values())


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (
            TEST,
            "su = ShortUUID()\n        for i",
            "su = ShortUUID()\n        su = other()\n        for i",
        ),
        (TEST, "for i in range(1000):", "alias = su\n        for i in range(1000):"),
        (TEST, "for i in range(1000):", "escape(su)\n        for i in range(1000):"),
        (TEST, "for i in range(1000):", "su.random = other\n        for i in range(1000):"),
        (TEST, "for i in range(1000):", "for su in range(1000):"),
        (
            TEST,
            "for i in range(1, 100):\n            self.assertEqual(len(su.random(i))",
            "for i in range(1, 100):\n            if i: su = other()\n"
            "            self.assertEqual(len(su.random(i))",
        ),
        (
            TEST,
            "range(1000):\n            self.assertEqual(len(su.random())",
            "range(0):\n            self.assertEqual(len(su.random())",
        ),
        (TEST, "import os", "import os\nrange = external"),
        (TEST, "import os", "import os\nlen = external"),
        (
            TEST,
            "from shortuuid.main import ShortUUID",
            "from shortuuid.main import ShortUUID\nfrom other import ShortUUID",
        ),
        (
            TEST,
            "class ClassShortUUIDTest(unittest.TestCase):",
            "class ClassShortUUIDTest(unittest.TestCase):\n"
            "    def setUp(self): ShortUUID.random = other",
        ),
        (
            OWNER,
            "class ShortUUID(object):",
            "class ShortUUID(object):\n    def __getattribute__(self, name): return other",
        ),
        (
            OWNER,
            "class ShortUUID(object):",
            "class ShortUUID(object):\n    def __new__(cls): return other",
        ),
        (
            OWNER,
            "self.set_alphabet(alphabet)",
            "self.set_alphabet(alphabet)\n        self.random = other",
        ),
        (
            OWNER,
            "self._alphabet = new_alphabet",
            "self.random = other\n            self._alphabet = new_alphabet",
        ),
        (
            OWNER,
            "self._alphabet = new_alphabet",
            "leak(self)\n            self._alphabet = new_alphabet",
        ),
        (OWNER, "def random(self,", "@staticmethod\n    def random(self,"),
        (OWNER, "if length is None:", "self.random = other\n        if length is None:"),
        (OWNER, "# For backwards compatibility", "ShortUUID.random = other"),
        ("shortuuid/__init__.py", "__version__ =", "ShortUUID.random = other\n__version__ ="),
    ],
)
def test_uncertain_call_keeps_module_evidence(path, old, new):
    pair = pinned()
    for snapshot in (pair.base, pair.head):
        assert old in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(old, new)
    report = checked(pair)
    assert not any(e.target == METHOD and e.source == INSTANCE for e in report.edges)
    row = next(r for r in report.recommendations if r.symbol == INSTANCE)
    assert row.reason == "Conservative module/import dependency"


LIBRARY = """class Spinner:
    def __init__(self):
        self.configure('abc')

    def configure(self, symbols):
        self.symbols = symbols

    def draw(self, count=None):
        return 'x'
"""
CALLER = """import unittest
from wheelhouse import Spinner

class TestSpin(unittest.TestCase):
    def test_draw(self):
        fresh = Spinner()
        for step in range(4):
            self.assertEqual(len(fresh.draw()), 1)
        for size in range(1, 2):
            self.assertEqual(len(fresh.draw(size)), size)
"""
SOURCE = "test_draw.py::TestSpin.test_draw"
TARGET = "wheelhouse.py::Spinner.draw"


def synthetic():
    before = {"wheelhouse.py": LIBRARY, "test_draw.py": CALLER}
    after = before | {"wheelhouse.py": LIBRARY.replace("return 'x'", "return 'y'")}
    return AnalysisRequest(base={"files": before}, head={"files": after})


@pytest.mark.parametrize("revision", ["before", "after", "both"])
def test_renamed_receiver_and_revision_local_setter_proof(revision):
    pair = synthetic()
    if revision != "both":
        broken = pair.head if revision == "before" else pair.base
        broken.files["wheelhouse.py"] = broken.files["wheelhouse.py"].replace(
            "self.symbols =", "self.draw ="
        )
    report = checked(pair)
    (row,) = report.recommendations
    assert row.evidence_path == [SOURCE, TARGET]
    assert row.path_revision == revision
    (edge,) = [e for e in report.edges if e.id in row.evidence_edges]
    assert [v.location.line for v in edge.before] == ([] if revision == "after" else [8, 10])
    assert [v.location.line for v in edge.after] == ([] if revision == "before" else [8, 10])


def test_direct_test_edit_keeps_priority():
    pair = synthetic()
    pair.head.files["test_draw.py"] = CALLER.replace("range(4)", "range(3)")
    report = checked(pair)
    (row,) = report.recommendations
    assert row.reason == "Test itself changed" and row.evidence_path == [SOURCE]
    assert any(
        e.source == SOURCE and e.target == TARGET and e.revision == "both" for e in report.edges
    )


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (OWNER, "self._alpha_len = len", "self.unused = len"),
        (OWNER, "self._alphabet = new_alphabet", "self.unused = new_alphabet"),
        (OWNER, "new_alphabet", "len"),
        (OWNER, "sorted(set(alphabet))", "custom(set(alphabet))"),
        (OWNER, "len(new_alphabet) > 1", "len(new_alphabet) > 1000"),
        (TEST, "len(su.random()), 22", "len(su.random()), 23"),
        (
            TEST,
            "range(1, 100):\n            self.assertEqual(len(su.random(i))",
            "range(1, limit):\n            self.assertEqual(len(su.random(i))",
        ),
    ],
)
def test_unproved_state_or_first_assertion_blocks_the_trace(path, old, new):
    pair = pinned()
    for snapshot in (pair.base, pair.head):
        assert old in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(old, new)
    report = checked(pair)
    assert not any(e.source == INSTANCE and e.target == METHOD for e in report.edges)


@pytest.mark.parametrize("side", ["base", "head"])
def test_pinned_one_sided_lookup_proof(side):
    pair = pinned()
    snapshot = getattr(pair, side)
    snapshot.files[OWNER] += "\nShortUUID.random = other\n"
    report = checked(pair)
    row = next(r for r in report.recommendations if r.symbol == INSTANCE)
    assert row.path_revision == ("before" if side == "head" else "after")
    assert row.evidence_path == [INSTANCE, METHOD]
    assert any("Unresolved call su.random:" in w for w in report.warnings)


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        ("test_draw.py", "import unittest", "import unittest, external"),
        ("test_draw.py", "TestSpin", "len"),
        ("test_draw.py", "for size in", "for fresh in"),
        ("test_draw.py", "fresh = Spinner()", "fresh = Spinner()\n        publish(fresh)"),
        ("wheelhouse.py", "return '", "self.draw = other\n        return '"),
        ("wheelhouse.py", "class Spinner:", "class Spinner(Base):"),
        ("wheelhouse.py", "self.symbols = symbols", "self.draw = symbols"),
    ],
)
def test_renamed_unsafe_cases(path, old, new):
    pair = synthetic()
    for snapshot in (pair.base, pair.head):
        assert old in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(old, new)
    report = checked(pair)
    assert not any(e.source == SOURCE and e.target == TARGET for e in report.edges)


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_local_receiver")


def test_ranking_changes_and_both_projection_witnesses(gate):
    result = gate.replay(reverse=True)
    assert result == gate.replay()
    assert result["projections"]["full"] == result["projections"]["production_only"]
    previous = gate.original.replay()["engines"]["merged"]["full"]
    assert result["graph"]["retained_edges"] == 67
    assert result["previous_local_witness"] == previous["witnesses"][INSTANCE]
    witnesses = result["witnesses"]
    assert witnesses[INSTANCE]["score"] == 81
    assert witnesses[INSTANCE]["kind"] == "resolved"
    assert witnesses[ALIAS]["kind"] == "conservative"
    assert {k for k, v in witnesses.items() if v != previous["witnesses"][k]} == {INSTANCE}
    assert set(witnesses) == set(previous["selected"]) == set(result["draft_labels"])
    ranked = sorted(witnesses, key=lambda k: (-witnesses[k]["score"], k))
    assert ranked[0] == INSTANCE and ranked[15] == ALIAS
    for scope in result["projections"].values():
        for k, row in scope["budgets"].items():
            assert row["before"] == previous["budgets"][k]["combined"]
            assert row["after"]["picks"] == ranked[: int(k)]
            assert row["after"]["affected_picks"] == [INSTANCE]
            assert row["after"]["missed_affected"] == [ALIAS]
            assert row["after"]["uncertain_picks"] == []
            assert row["entered"] == ([] if k == "10" else [INSTANCE])
            assert row["displaced"] == ([] if k == "10" else row["before"]["picks"][-1:])


def test_successor_receipt_is_immutable(gate, tmp_path, monkeypatch):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Local receiver result drift"):
        gate.replay()


def test_archive_is_exact_and_required(gate, monkeypatch):
    pin = gate.budget.read(gate.original.DATA, "freeze.json")["engines"]["merged"]
    archive = Path(gate.original.analyzer.__file__)
    assert gate.budget.file_hash(archive) == pin["sha256"]
    digest = gate.budget.file_hash
    monkeypatch.setattr(gate.budget, "file_hash", lambda p: "bad" if p == archive else digest(p))
    with pytest.raises(ValueError, match="Engine drift: merged"):
        gate.original.replay()

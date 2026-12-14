"""Resolve the callable captured at module initialization, at its actual call sites."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TEST = "shortuuid/test_shortuuid.py"
OWNER = "shortuuid/main.py"
ALIAS = TEST + "::LegacyShortUUIDTest.test_random"
LOCAL = TEST + "::ClassShortUUIDTest.test_random"
METHOD = OWNER + "::ShortUUID.random"


def pinned():
    pair = json.loads((ROOT / "datasets/heldout-ranking-v1/case.json").read_bytes())
    return AnalysisRequest(label=pair["id"], **pair["inputs"])


def checked(pair):
    report = analyze(pair)
    validate_report(pair, report)
    return report


def test_bound_alias_and_local_calls_have_independent_sites_and_retain_imports():
    report = checked(pinned())
    assert [r.symbol for r in report.recommendations[:2]] == [LOCAL, ALIAS]
    rows = {r.symbol: r for r in report.recommendations}
    for caller, lines in ((ALIAS, [64, 66]), (LOCAL, [90, 93])):
        row = rows[caller]
        assert (row.score, row.path_revision, row.reason) == (82, "both", "Resolved call path")
        assert row.evidence_path == [caller, METHOD]
        (edge,) = [e for e in report.edges if e.id in row.evidence_edges]
        assert (edge.source, edge.target, edge.kind) == (caller, METHOD, "call")
        for sites, end in ((edge.before, 108), (edge.after, 107)):
            assert [(s.location.path, s.location.line, s.location.end_line) for s in sites] == [
                (TEST, line, line) for line in lines
            ]
            assert {
                (s.target_location.path, s.target_location.line, s.target_location.end_line)
                for s in sites
            } == {(OWNER, 102, end)}
    assert not any("Unresolved call random:" in w for w in report.warnings)
    edges = {(e.source, e.kind, e.target) for e in report.edges if e.revision == "both"}
    assert (ALIAS, "module", TEST + "::<module>") in edges
    assert (TEST + "::<module>", "import", OWNER + "::<module>") in edges
    for name in ("LegacyShortUUIDTest.test_generation", "ClassShortUUIDTest.test_alphabet"):
        sid = TEST + "::" + name
        assert rows[sid].score == 40 and rows[sid].reason.startswith("Conservative")
        assert not any(e.target == METHOD and e.source == sid for e in report.edges)


LIBRARY = """class Wheel:
    def __init__(self):
        self.select('abc')
    def select(self, value):
        self.symbols = value
    def spin(self, size=None):
        return 'x'

wheel = Wheel()
pick = wheel.spin
"""
CALLER = """import unittest
from wheels import pick

class TestUse(unittest.TestCase):
    def test_use(self):
        self.assertEqual(len(pick()), 1)
        for count in range(1, 2):
            self.assertEqual(len(pick(count)), count)
"""
CLIENT = "test_use.py"
MODULE = "wheels.py"
SOURCE = CLIENT + "::TestUse.test_use"
TARGET = MODULE + "::Wheel.spin"


def synthetic():
    before = {MODULE: LIBRARY, CLIENT: CALLER}
    after = before | {MODULE: LIBRARY.replace("return 'x'", "return 'y'")}
    return AnalysisRequest(base={"files": before}, head={"files": after})


def replace(pair, path, old, new):
    for snap in pair.base, pair.head:
        assert old in snap.files[path]
        snap.files[path] = snap.files[path].replace(old, new)


@pytest.mark.parametrize("owner", ["Wheel", "wheel"])
@pytest.mark.parametrize("timing", ["before", "after"])
def test_lookup_occurs_once_at_capture(owner, timing):
    pair = synthetic()
    store = f"{owner}.spin = None"
    assignment = "pick = wheel.spin"
    replace(
        pair,
        MODULE,
        assignment,
        "\n".join([store, assignment] if timing == "before" else [assignment, store]),
    )
    if timing == "before":
        pair.head.files[MODULE] += "independent = None\n"
    report = checked(pair)
    (row,) = report.recommendations
    if timing == "after":
        assert row.evidence_path == [SOURCE, TARGET]
        assert row.path_revision == "both"
    else:
        assert row.reason.startswith("Conservative")
        assert not any(e.source == SOURCE and e.target == TARGET for e in report.edges)


@pytest.mark.parametrize("revision", ["both", "before", "after"])
def test_renamed_capture_is_revision_local(revision):
    pair = synthetic()
    if revision != "both":
        snap = pair.head if revision == "before" else pair.base
        snap.files[MODULE] += "pick = unknown\n"
    report = checked(pair)
    (row,) = report.recommendations
    assert row.evidence_path == [SOURCE, TARGET] and row.path_revision == revision
    (edge,) = [e for e in report.edges if e.id in row.evidence_edges]
    assert [s.location.line for s in edge.before] == ([] if revision == "after" else [6, 8])
    assert [s.location.line for s in edge.after] == ([] if revision == "before" else [6, 8])


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (MODULE, "wheel = Wheel()", "wheel = choose()"),
        (MODULE, "wheel = Wheel()", "activate()\nwheel = Wheel()"),
        (MODULE, "wheel = Wheel()", "wheel = Wheel()\nwheel = other"),
        (MODULE, "wheel = Wheel()", "wheel = Wheel()\nleak(wheel)"),
        (MODULE, "pick = wheel.spin", "pick = wheel.spin\npublish(wheel)"),
        (MODULE, "pick = wheel.spin", "pick = wheel.spin\npick = other"),
        (MODULE, "pick = wheel.spin", "pick = wheel.spin\nWheel.spin = effect()"),
        (MODULE, "self.symbols = value", "self.spin = value"),
        (MODULE, "self.symbols = value", "leak(self)"),
        (MODULE, "class Wheel:", "class Wheel:\n    def __new__(cls): return other"),
        (MODULE, "class Wheel:", "class Wheel:\n    def __getattribute__(self, key): return other"),
        (MODULE, "def spin", "@property\n    def spin"),
        (CLIENT, "import pick", "import pick\nfrom other import pick"),
        (CLIENT, "import pick", "import pick\npick = other"),
        (CLIENT, "for count in", "for pick in"),
        (CLIENT, "for count in", "pick = other\n        for count in"),
        (CLIENT, "def test_use", "def setUp(self): patch()\n    def test_use"),
        (CLIENT, "len(pick()), 1", "len(pick()), 2"),
    ],
)
def test_ambiguous_binding_preserves_fallback(path, old, new):
    pair = synthetic()
    replace(pair, path, old, new)
    # A separate module change supplies a valid fallback even on a body-only edit.
    pair.head.files[MODULE] += "independent = None\n"
    report = checked(pair)
    (row,) = report.recommendations
    assert row.reason.startswith("Conservative")
    assert not any(e.source == SOURCE and e.target == TARGET for e in report.edges)


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (
            OWNER,
            "random = _global_instance.random",
            "_global_instance.random = None\nrandom = _global_instance.random",
        ),
        (
            OWNER,
            "random = _global_instance.random",
            "random = _global_instance.random\nrandom = uuid",
        ),
        (OWNER, "self.set_alphabet(alphabet)", "self.set_alphabet(alphabet)\n        retain(self)"),
        (
            TEST,
            "from shortuuid.main import random",
            "from shortuuid.main import random\nrandom = other",
        ),
        (TEST, "len(random()), 22", "len(random()), 23"),
        (TEST, "len(random(i)), i", "len(random(i)), i + 1"),
        ("shortuuid/__init__.py", "__version__ =", "activate()\n__version__ ="),
    ],
)
def test_pinned_incomplete_import_or_invocation(path, old, new):
    pair = pinned()
    replace(pair, path, old, new)
    report = checked(pair)
    row = next(r for r in report.recommendations if r.symbol == ALIAS)
    assert row.reason.startswith("Conservative")
    assert not any(e.target == METHOD and e.source == ALIAS for e in report.edges)


def test_changed_test_precedes_alias():
    pair = synthetic()
    pair.head.files[CLIENT] = CALLER.replace("count", "step")
    report = checked(pair)
    (row,) = report.recommendations
    assert row.reason == "Test itself changed" and row.evidence_path == [SOURCE]
    assert any(
        e.source == SOURCE and e.target == TARGET and e.revision == "both" for e in report.edges
    )


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize("before", [True, False])
def test_replacing_the_class_method_separates_late_lookup_from_saved_alias(side, before):
    pair = pinned()
    snap = getattr(pair, side)
    assignment = "random = _global_instance.random"
    write = "ShortUUID.random = ShortUUID.uuid"
    snap.files[OWNER] = snap.files[OWNER].replace(
        assignment, "\n".join([write, assignment] if before else [assignment, write])
    )
    report = checked(pair)
    rows = {r.symbol: r for r in report.recommendations}
    unchanged = "after" if side == "base" else "before"
    assert rows[LOCAL].path_revision == unchanged
    assert rows[ALIAS].evidence_path == [ALIAS, METHOD]
    assert rows[ALIAS].path_revision == (unchanged if before else "both")


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_bound_alias")


def test_both_projections_pin_the_exact_displacements(gate):
    result = gate.replay(reverse=True)
    assert result == gate.replay()
    prior = gate.previous.replay()
    assert result["graph"]["retained_edges"] == 68
    assert result["draft_labels"] == prior["draft_labels"]
    assert result["projections"]["full"] == result["projections"]["production_only"]
    assert result["previous_witnesses"] == {sid: prior["witnesses"][sid] for sid in (LOCAL, ALIAS)}
    assert result["witnesses"][LOCAL] == prior["witnesses"][LOCAL] | {"score": 82}
    for sid, row in prior["witnesses"].items():
        if sid not in (LOCAL, ALIAS):
            assert result["witnesses"][sid] == row
    for scope, projection in result["projections"].items():
        for k, delta in projection["budgets"].items():
            old = prior["projections"][scope]["budgets"][k]["after"]
            assert delta["before"] == old
            new = delta["after"]
            assert new["picks"] == ([LOCAL, ALIAS] + old["picks"][1:])[: int(k)]
            assert new["affected_picks"] == [LOCAL, ALIAS][: int(k)]
            assert new["missed_affected"] == ([ALIAS] if k == "1" else [])
            assert new["uncertain_picks"] == []
            assert delta["entered"] == ([] if k == "1" else [ALIAS])
            assert delta["displaced"] == ([] if k == "1" else old["picks"][-1:])


def test_tampered_successor_rejected(gate, tmp_path, monkeypatch):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Bound alias result drift"):
        gate.replay()


def test_historical_receiver_source_hash_is_required(gate, monkeypatch):
    archived = Path(gate.previous.local_receivers.__file__)
    digest = gate.budget.file_hash
    monkeypatch.setattr(gate.budget, "file_hash", lambda p: "bad" if p == archived else digest(p))
    with pytest.raises(ValueError, match="Archived local receiver engine drift"):
        gate.previous.replay()
    with pytest.raises(ValueError, match="Engine drift: scripts/frozen_v8/local_receivers"):
        gate.replay()

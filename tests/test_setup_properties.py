"""Read sites, setup progress and independent evidence for inherited properties."""

import json
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/inherited-read-ties-v1"
CLIENT = "tests/test_special_methods_access.py"
LIBRARY = "src/anytree/node/nodemixin.py"
PLAIN = """import unittest

class Parent:
    @property
    def title(self):
        return 'old'

class Leaf(Parent):
    pass

class Check(unittest.TestCase):
    def setUp(self):
        self.item = Leaf()

    def test_reader(self):
        _ = self.item.title
"""
EDIT = PLAIN.replace("'old'", "'new'")
TEST = "test_model.py::Check.test_reader"
GETTER = "test_model.py::Parent.title"


def real():
    return AnalysisRequest.model_validate(json.loads((DATA / "case.json").read_bytes())["inputs"])


def pair(base=PLAIN, head=EDIT):
    return AnalysisRequest(
        base={"files": {"test_model.py": base}}, head={"files": {"test_model.py": head}}
    )


def checked(request):
    report = analyze(request)
    validate_report(request, report)
    return report


@pytest.fixture(scope="module")
def anytree():
    return checked(real())


@pytest.mark.parametrize(
    ("attr", "before", "after", "line"),
    [("ancestors", 237, 236, 347), ("siblings", 246, 245, 424)],
)
def test_inherited_root_getter(anytree, attr, before, after, line):
    source = f"{CLIENT}::TestConsistency.test_{attr}__root1"
    target = f"{LIBRARY}::NodeMixin.{attr}"
    rec = next(r for r in anytree.recommendations if r.symbol == source)
    assert rec.evidence_path == [source, target]
    assert rec.path_revision == "both"
    edge = next(e for e in anytree.edges if e.id == rec.evidence_edges[0])
    assert (edge.kind, edge.revision) == ("module", "both")
    for items, expected in [(edge.before, before), (edge.after, after)]:
        (item,) = items
        assert item.location.line == item.location.end_line == expected
        assert item.location.path == CLIENT
        assert f"self.root1.{attr}" in item.text and str(line) in item.text
        assert item.target_location.path == LIBRARY
        assert item.target_location.line <= line <= item.target_location.end_line
    assert any(e.source == source and e.target == CLIENT + "::<module>" for e in anytree.edges)
    assert not any(e.target == target and "child2b" in e.source for e in anytree.edges)


@pytest.mark.parametrize("module", ["test_node", "test_lightnode"])
def test_parent_only_stays_conservative(anytree, module):
    path = "tests/" + module + ".py"
    sid = path + "::test_parent"
    rec = next(r for r in anytree.recommendations if r.symbol == sid)
    assert rec.evidence_path == [sid, path + "::<module>"] and rec.score == 50
    assert not any(e.source == sid and e.target.startswith(LIBRARY) for e in anytree.edges)


def test_renamed_plain_receiver():
    result = checked(pair())
    rec = next(r for r in result.recommendations if r.symbol == TEST)
    assert rec.evidence_path == [TEST, GETTER]
    assert rec.reason == "Conservative module/import dependency"
    assert rec.path_revision == "both"


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("self.item = Leaf()", "self.item = Leaf()\n        self.item = Parent()"),
        ("self.item = Leaf()", "raise RuntimeError()\n        self.item = Leaf()"),
        ("self.item = Leaf()", "self.item = Leaf()\n        unknown()"),
        ("self.item = Leaf()", "self.item = Leaf() if flag else Parent()"),
        ("_ = self.item.title", "self.item = Parent()\n        _ = self.item.title"),
        ("pass", "title = None"),
        ("def setUp(self):", "def setUp(self): pass\n    def setUp(self):"),
        ("Leaf", "self"),
        ("pass", "@property\n    def title(self): return 1"),
        ("pass", "def __getattribute__(self, key): return 0"),
        ("pass", "def __new__(cls): return Parent()"),
        ("class Leaf(Parent)", "class Leaf(Parent, Extra)"),
        ("class Leaf(Parent)", "class Leaf(Parent, metaclass=Other)"),
        ("class Check", "Leaf = unknown\nclass Check"),
        ("class Check", "Parent.title = unknown\nclass Check"),
        ("class Parent", "property = custom\nclass Parent"),
        ("class Check", "unittest = other\nclass Check"),
        ("def setUp(self):", "@decorator\n    def setUp(self):"),
    ],
)
def test_unproved_receiver_keeps_fallback(old, new):
    request = pair(PLAIN.replace(old, new), EDIT.replace(old, new))
    result = checked(request)
    assert not any(e.source == TEST and e.target == GETTER for e in result.edges)
    module = "test_model.py::<module>"
    assert any(e.source == TEST and e.target == module for e in result.edges)
    if new.startswith("@property"):
        # The existing descriptor exclusion already proves a distinct getter.
        assert all(r.symbol != TEST for r in result.recommendations)
    else:
        assert next(r for r in result.recommendations if r.symbol == TEST).evidence_path == [
            TEST,
            module,
        ]


@pytest.mark.parametrize("broken", ["base", "head"])
def test_each_revision_must_prove_setup(broken):
    request = pair()
    files = getattr(request, broken).files
    files["test_model.py"] = files["test_model.py"].replace(
        "self.item =", "stop()\n        self.item ="
    )
    result = checked(request)
    rec = next(r for r in result.recommendations if r.symbol == TEST)
    assert rec.evidence_path == [TEST, GETTER]
    assert rec.path_revision == ("after" if broken == "base" else "before")


def test_direct_edit_has_precedence():
    report = checked(pair(head=EDIT.replace("_ =", "actual =")))
    assert any(e.source == TEST and e.target == GETTER for e in report.edges)
    assert next(r for r in report.recommendations if r.symbol == TEST).evidence_path == [TEST]


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (CLIENT, '"__eq__",', '"__getattribute__",'),
        (CLIENT, 'self.root1 = MyNode("root1")', 'self.root1 = MyNode("root1", parent=self.other)'),
        (CLIENT, "self.other = MyNode", "self.root1 = MyNode"),
        (CLIENT, "super().setUp()", "raise RuntimeError()"),
        (CLIENT, "return super(NodeMixin, cls).__new__(cls)", "return object()"),
        (CLIENT, "from anytree import NodeMixin", "from unknown import NodeMixin"),
        (CLIENT, "self.other = MyNode", "raise RuntimeError()\n        self.other = MyNode"),
        (CLIENT, "super().__init__()", "self.parent = self"),
        (CLIENT, "class MyNode(NodeMixin):", "class MyNode(NodeMixin):\n    ancestors = None"),
        (LIBRARY, "parentchildren.append(self)", "if self: parentchildren.append(self)"),
        (LIBRARY, "if self.parent is None:", "if self.parent == None:"),
    ],
)
def test_real_dispatch_and_progress_are_required(path, old, new):
    snap = real().head
    assert old in snap.files[path]
    snap.files[path] = snap.files[path].replace(old, new)
    index = build_index(snap)
    source = CLIENT + "::TestConsistency.test_ancestors__root1"
    assert (source, LIBRARY + "::NodeMixin.ancestors", "module") not in index.edges
    assert (source, CLIENT + "::<module>", "module") in index.edges


def test_shadowed_super_cannot_deliver_setup():
    files = PLAIN.replace("Parent", "super").replace(
        "self.item =", "super().setUp()\n        self.item ="
    )
    report = checked(pair(files, files.replace("'old'", "'new'")))
    assert not any(e.source == TEST and e.target.endswith("::super.title") for e in report.edges)


def test_nonroot_receiver_cannot_borrow_a_sibling_witness():
    snap = real().head
    snap.files[CLIENT] = snap.files[CLIENT].replace("self.root1.ancestors", "self.child1.ancestors")
    index = build_index(snap)
    assert (
        CLIENT + "::TestConsistency.test_ancestors__root1",
        LIBRARY + "::NodeMixin.ancestors",
        "module",
    ) not in index.edges
    assert (
        CLIENT + "::TestConsistency.test_siblings__root1",
        LIBRARY + "::NodeMixin.siblings",
        "module",
    ) in index.edges


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_setup_properties")


def test_replay_preserves_graph_and_tracks_later_displacements(gate):
    report = gate.replay(reverse=True)
    assert report["previous_edges_preserved"] == 725
    assert len(report["added_edges"]) == len(report["changed_witnesses"]) == 2
    assert report["added_tests"] == report["removed_tests"] == []
    for scope, offset in (("unchanged", 0), ("whole_head", 25)):
        view = report[scope]
        assert view["successor_first_evidence_loss"] is None
        assert view["successor_first_source_loss"] is None
        assert set(view["budgets"]) == {
            str(k) for k in [1, 3, 5, 10, 39 + offset, 40 + offset, 59 + offset, 60 + offset]
        }
        for k, row in view["budgets"].items():
            if int(k) in (59 + offset, 60 + offset):
                # The first reader has fallen past the second reader's old
                # decisive tie. The incoming picks are also draft positives.
                assert row["prior"]["picks"] != row["successor"]["picks"]
                assert row["prior"]["recall"] == row["successor"]["recall"]
            else:
                assert "both" in row
        for name, before, after in [("ancestors", 41, 63), ("siblings", 61, 64)]:
            sid = f"{CLIENT}::TestConsistency.test_{name}__root1"
            assert view["ranks"][sid] == [before + offset, after + offset]
            assert [r["score"] for r in report["changed_witnesses"][sid]] == [50, 41]
            assert view["readers"][sid]["cause"] == "data_read"
        assert set(map(int, view["changed_cutoffs"])) == set(range(41 + offset, 64 + offset))
        assert (
            set(view["changed_cutoffs"][str(61 + offset)]["displaced"])
            == report["changed_witnesses"].keys()
        )


@pytest.mark.parametrize("drift", ["location", "branch", "target", "kind", "revision"])
def test_successor_rejects_invalid_read_evidence(gate, drift):
    extra = gate.budget.read(gate.DATA, "successor.json")["added_edges"]
    edge = next(iter(extra.values()))
    if drift == "location":
        edge["before"][0]["location"]["line"] += 1
    elif drift == "branch":
        edge["after"][0]["text"] = "self.root1.siblings"
    elif drift == "revision":
        edge["after"] = []
    elif drift == "target":
        edge["target"] = CLIENT + "::<module>"
    else:
        edge["kind"] = "call"
    with pytest.raises(ValueError):
        gate.check_sites(extra, gate.budget.read(DATA, "trace.json"))


def test_reject_frozen_analyzer_drift(gate, monkeypatch):
    archived = Path(gate.prior.analyzer.__file__)
    digest = gate.budget.file_hash
    monkeypatch.setattr(
        gate.budget, "file_hash", lambda path: "bad" if path == archived else digest(path)
    )
    with pytest.raises(ValueError, match="Drift"):
        gate.prior.inputs()


def test_reject_changed_successor(gate, monkeypatch, tmp_path):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()

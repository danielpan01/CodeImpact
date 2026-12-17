"""An inherited allocation can observe methods without calling them."""

import json
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "test_widgets.py"
BASE = """class Allocator:
    def __new__(cls):
        obj = object.__new__(cls)
        obj.initialize()
        return obj

    def initialize(self):
        owner = type(self)
        for key in dir(owner):
            item = getattr(owner, key)

class Group(Allocator):
    pass

class Widget(Group):
    pass

class Other(Allocator):
    pass
"""
HEAD = BASE.replace("    pass", "    def added(self): return 3", 1)
TEST = """from widgets import Widget, Other

def test_create():
    value = Widget()

def test_sibling():
    value = Other()
"""
READER = CLIENT + "::test_create"
SIBLING = CLIENT + "::test_sibling"
NEW = "widgets.py::Allocator.__new__"
WALK = "widgets.py::Allocator.initialize"
MEMBER = "widgets.py::Group.added"


def checked(base=BASE, head=HEAD, client=TEST):
    request = AnalysisRequest(
        base={"files": {"widgets.py": base, CLIENT: client}},
        head={"files": {"widgets.py": head, CLIENT: client}},
    )
    report = analyze(request)
    validate_report(request, report)
    return report


def edge_for(report, source, target, kind):
    matches = [e for e in report.edges if (e.source, e.target, e.kind) == (source, target, kind)]
    assert len(matches) == 1, (source, target, kind)
    return matches[0]


@pytest.mark.parametrize("remove", [False, True])
def test_fresh_setup_is_scoped_to_reader_and_revision(remove):
    report = checked(HEAD, BASE) if remove else checked()
    side = "before" if remove else "after"
    for src, dst, line in [(READER, NEW, 4), (NEW, WALK, 4)]:
        e = edge_for(report, src, dst, "call")
        assert e.revision == "both"
        assert e.before[0].location.line == e.after[0].location.line == line
    read = edge_for(report, WALK, MEMBER, "module")
    assert read.revision == side
    assert getattr(read, side)[0].location.line == 10
    witness = edge_for(report, READER, MEMBER, "module")
    assert witness.revision == side
    assert getattr(witness, side)[0].location.line == 4
    assert "widgets.py:10" in getattr(witness, side)[0].text
    assert not any(
        e.target == MEMBER and (e.source == SIBLING or e.kind == "call") for e in report.edges
    )
    rec = next(r for r in report.recommendations if r.symbol == READER)
    assert rec.evidence_edges == [witness.id] and rec.path_revision == side
    assert rec.reason == "Conservative module/import dependency"
    assert (MEMBER in report.removed) is remove


@pytest.mark.parametrize(
    "head",
    [
        HEAD.replace("obj = object.__new__(cls)", "obj = factory()"),
        HEAD.replace("obj.initialize()", "obj = Other()\n        obj.initialize()"),
        HEAD.replace("obj.initialize()", "pass"),
        HEAD.replace(
            "class Widget(Group):", "class Widget(Group):\n    def initialize(self): pass"
        ),
        HEAD.replace(
            "class Widget(Group):", "class Widget(Group):\n    def __new__(cls): return None"
        ),
        HEAD.replace("class Widget(Group):", "class Widget(Group, metaclass=Custom):"),
        HEAD.replace(
            "class Widget(Group):", "class Widget(Group):\n    def __dir__(self): return []"
        ),
        HEAD.replace("class Widget(Group):", "class Widget(Group):\n    def added(self): return 1"),
        HEAD.replace("item = getattr", "break\n            item = getattr"),
        HEAD.replace("item = getattr", "check(key)\n            item = getattr"),
        HEAD.replace("def added", "@property\n    def added"),
        HEAD + "Widget.initialize = other\n",
        "getattr = custom\n" + HEAD,
        "type = custom\n" + HEAD,
        "dir = custom\n" + HEAD,
        "object = custom\n" + HEAD,
        """class Stop:
    def __get__(self, obj, cls):
        raise RuntimeError
"""
        + HEAD.replace("class Group(Allocator):", "class Group(Allocator):\n    a = Stop()"),
    ],
)
def test_unproved_allocation_lookup_or_progress_keeps_fallback(head, monkeypatch):
    report = checked(head=head)
    assert not any(e.target == MEMBER and e.kind == "module" for e in report.edges)
    # Existing passive class edits need not have an import recommendation.
    # A rejected proof must leave whatever prior evidence exists intact.
    monkeypatch.syspath_prepend(str(ROOT))
    prior = import_module("scripts.frozen_v8.inherited_members_analyzer")
    pair = AnalysisRequest(
        base={"files": {"widgets.py": BASE, CLIENT: TEST}},
        head={"files": {"widgets.py": head, CLIENT: TEST}},
    )
    assert report.recommendations == prior.analyze(pair).recommendations


@pytest.mark.parametrize(
    "client",
    [
        TEST + "Widget = Other\n",
        TEST + "Widget.added = other\n",
        TEST.replace("value = Widget()", "value = Widget()\n    Widget = Other"),
        TEST.replace("value = Widget()", "if ready: value = Widget()"),
        TEST.replace("def test_create():", "def test_create(Widget):"),
        TEST.replace("value = Widget()", "value = Widget(unknown)"),
        TEST.replace("value = Widget()", "value = Widget"),
    ],
)
def test_ambiguous_receiver_cannot_borrow_setup(client):
    report = checked(client=client)
    assert not any(e.source == READER and e.target == MEMBER for e in report.edges)


def test_traitlets_member_read_is_instance_setup_not_class_creation():
    case = json.loads((ROOT / "datasets/real-inherited-members-v1/case.json").read_bytes())
    request = AnalysisRequest(**case["inputs"])
    report = analyze(request)
    validate_report(request, report)
    reader = "traitlets/config/tests/test_application.py::TestApplication.test_aliases"
    sibling = "traitlets/config/tests/test_configurable.py::TestConfigContainers.test_append_extend"
    root = "traitlets/traitlets.py::HasDescriptors."
    allocate = root + "__new__"
    prelude = "traitlets/traitlets.py::HasTraits.setup_instance"
    walk = root + "setup_instance"
    target = "traitlets/config/configurable.py::LoggingConfigurable._get_log_handler"
    for src, dst, line in [
        (reader, allocate, 341),
        (allocate, prelude, 1030),
        (prelude, walk, 1066),
    ]:
        e = edge_for(report, src, dst, "call")
        assert e.revision == "both"
        assert [i.location.line for i in e.before] == [line]
        assert [i.location.line for i in e.after] == [line]
    site = edge_for(report, walk, target, "module")
    assert site.revision == "after" and not site.before
    assert [e.location.line for e in site.after] == [1048]
    assert site.after[0].target_location.line == 458
    witness = edge_for(report, reader, target, "module")
    assert witness.revision == "after" and witness.after[0].location.line == 341
    assert "traitlets/traitlets.py:1048" in witness.after[0].text
    assert not any(e.source == sibling and e.target == target for e in report.edges)
    assert not any(e.target == target and e.kind == "call" for e in report.edges)
    assert next(r for r in report.recommendations if r.symbol == reader).evidence_edges == [
        witness.id
    ]


def test_another_receiver_cannot_lend_its_member_to_a_sibling():
    # Both tests use the same two setup functions. Only one lineage has the method.
    report = checked()
    edge_for(report, SIBLING, NEW, "call")
    assert not any(e.source == SIBLING and e.target == MEMBER for e in report.edges)
    assert not any(
        r.symbol == SIBLING and r.evidence_path[-1] == MEMBER for r in report.recommendations
    )


def test_test_class_setup_and_late_local_shadow_are_unproved():
    cls = """from widgets import Widget
class TestOwner:
    def setup_method(self): Widget.initialize = other
    def test_create(self): item = Widget()
"""
    report = checked(client=cls)
    assert not any(e.target == MEMBER for e in report.edges)
    local = TEST.replace("value = Widget()", "Widget = Widget()")
    assert not any(e.target == MEMBER for e in checked(client=local).edges)


def test_late_constructor_change_retains_direct_edit_and_independent_edges():
    pair = AnalysisRequest(
        base={"files": {"widgets.py": BASE, CLIENT: TEST}},
        head={
            "files": {
                "widgets.py": HEAD,
                CLIENT: TEST.replace("value = Widget()", "new_value = Widget()"),
            }
        },
    )
    report = analyze(pair)
    validate_report(pair, report)
    edge_for(report, READER, MEMBER, "module")
    edge_for(report, READER, "widgets.py::Widget", "call")
    edge_for(report, READER, CLIENT + "::<module>", "module")
    rec = next(r for r in report.recommendations if r.symbol == READER)
    assert rec.evidence_path == [READER] and rec.reason == "Test itself changed"


def test_unproved_observer_cannot_borrow_the_base_walk():
    from codeimpact.analyzer import build_index

    case = json.loads((ROOT / "datasets/real-inherited-members-v1/case.json").read_bytes())
    request = AnalysisRequest(**case["inputs"])
    path = "traitlets/traitlets.py"
    text = request.head.files[path]
    # Replace the action before the new name in the walk.
    changed = text.replace(
        "inst.observe(self, self.trait_names, type=self.type)", "raise RuntimeError"
    )
    assert changed != text
    request.head.files[path] = changed
    target = "traitlets/config/configurable.py::LoggingConfigurable._get_log_handler"
    assert not any(dst == target for _, dst, _ in build_index(request.head).edges)
    report = analyze(request)
    validate_report(request, report)
    reader = "traitlets/config/tests/test_application.py::TestApplication.test_aliases"
    assert any(r.symbol == reader and r.evidence_path[-1] != target for r in report.recommendations)


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_construction_members")


def test_reversed_construction_replay(gate):
    result = gate.replay(reverse=True)
    assert result["previous_edges_preserved"] == 1809
    assert len(result["added_edges"]) == 203
    assert result["added_tests"] == result["removed_tests"] == []
    assert len(result["changed_witnesses"]) == 20
    for scope, offset, total in (("unchanged", 0, 40), ("whole_head", 1, 41)):
        view = result[scope]
        assert view["ranks"][gate.original.READER] == [35 + offset, 1 + offset]
        assert view["ranks"][gate.original.SIBLING] == [1 + offset, 21 + offset]
        for k in gate.budget.BUDGETS:
            delta = view["budgets"][str(k)]
            assert len(delta["entered"]) == len(delta["displaced"]) == k - offset
            assert delta["after"]["recall"] == gate.budget.ratio(k, total)
            assert delta["after"]["precision"] == gate.budget.ratio(k, k)
    assert result["whole_head"]["ranks"][gate.original.ADDED] == [1, 1]


def test_shared_walk_cannot_replace_test_specific_proof(gate):
    first = gate.budget.read(gate.DATA, "successor.json")
    edges = first["added_edges"]
    readers = set(first["changed_witnesses"])
    dispatch = next(e for e in edges.values() if e["source"] == gate.NEW)
    dispatch["before"] = []
    with pytest.raises(ValueError, match="Incomplete receiver dispatch"):
        gate.check_edges({}, edges, readers)


def test_eager_class_read_cannot_replace_instance_lookup(gate):
    first = gate.budget.read(gate.DATA, "successor.json")
    edges = first["added_edges"]
    lookup = next(
        e
        for e in edges.values()
        if e["source"] == gate.WALK and e["target"] == gate.original.MEMBER
    )
    lookup["after"][0]["location"]["line"] = 229
    with pytest.raises(ValueError, match="Wrong instance lookup"):
        gate.check_edges({}, edges, set(first["changed_witnesses"]))


def test_reject_mutated_successor(gate, tmp_path, monkeypatch):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()


def test_historical_replays_detect_archived_engine_drift(gate, monkeypatch):
    archive = Path(gate.original.analyzer.__file__)
    file_hash = gate.budget.file_hash
    monkeypatch.setattr(
        gate.budget, "file_hash", lambda path: "tampered" if path == archive else file_hash(path)
    )
    with pytest.raises(ValueError, match="Engine drift"):
        gate.original.inputs()
    with pytest.raises(ValueError, match="Archived member engine drift"):
        gate.cacheout.replay()

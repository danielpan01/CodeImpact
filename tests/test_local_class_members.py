"""Class construction inside a test can eagerly inspect an inherited member."""

import json
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
MODEL = """def inventory(owner):
    entries = []
    for name in dir(owner):
        item = getattr(owner, name)
        entries.append((name, item))
    return entries

class Registry(type):
    def __init__(cls, label, bases, namespace):
        super().__init__(label, bases, namespace)
        inventory(cls)

class Root(metaclass=Registry):
    pass

class Branch(Root):
    pass

class Sibling(Root):
    pass

class Shared(Branch):
    pass
"""
CHANGED = MODEL.replace(
    "class Branch(Root):\n    pass", "class Branch(Root):\n    def extra(self): return 7"
)
TESTS = """from model import Branch, Shared, Sibling

def test_local():
    class Local(Branch):
        pass

def test_outside():
    class Local(Sibling):
        pass

def test_import():
    assert Shared
"""
READER = "test_model.py::test_local"
HELPER = "model.py::inventory"
EXTRA = "model.py::Branch.extra"
CONFIG = "traitlets/config/tests/test_configurable.py"
LOOKUP = "traitlets/traitlets.py::getmembers"
MEMBER = "traitlets/config/configurable.py::LoggingConfigurable._get_log_handler"
CONTAINERS = CONFIG + "::TestConfigContainers."


def pair(base=MODEL, head=CHANGED, tests=TESTS):
    return AnalysisRequest(
        base={"files": {"model.py": base, "test_model.py": tests}},
        head={"files": {"model.py": head, "test_model.py": tests}},
    )


def checked(request):
    report = analyze(request)
    validate_report(request, report)
    return report


def data_edge(report, src, dst, side, line):
    edges = [e for e in report.edges if (e.source, e.target) == (src, dst)]
    assert len(edges) == 1
    e = edges[0]
    assert (e.kind, e.revision) == ("module", side)
    assert not getattr(e, "before" if side == "after" else "after")
    assert [w.location.line for w in getattr(e, side)] == [line]
    return e


@pytest.mark.parametrize("remove", [False, True])
def test_eager_lookup_belongs_to_local_class_statement_only(remove):
    report = checked(pair(CHANGED, MODEL) if remove else pair())
    side = "before" if remove else "after"
    site = data_edge(report, HELPER, EXTRA, side, 4)
    witness = data_edge(report, READER, EXTRA, side, 4)
    assert "model.py:4" in getattr(witness, side)[0].text
    assert getattr(site, side)[0].target_location.line == 17
    assert {e.source for e in report.edges if e.target == EXTRA} == {HELPER, READER}
    rec = next(r for r in report.recommendations if r.symbol == READER)
    assert rec.evidence_edges == [witness.id] and rec.path_revision == side
    assert rec.reason == "Conservative module/import dependency"
    assert not any(
        r.symbol != READER and r.evidence_path[-1] == EXTRA for r in report.recommendations
    )


def test_import_time_subclass_is_not_a_local_class():
    request = pair(
        tests=TESTS.replace("    class Local(Branch):\n        pass", "    assert Shared")
    )
    assert not any(e.target == EXTRA for e in checked(request).edges)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("        inventory(cls)", "        pass"),
        ("inventory(cls)", "inventory(bases[0])"),
        (
            "class Registry(type):",
            "class Registry(type):\n    def __getattribute__(self, name): raise RuntimeError",
        ),
        ("class Registry(type):", "class Registry(type):\n    def __dir__(self): return []"),
        ("class Branch(Root):", "class Branch(Root, metaclass=Foreign):"),
        (
            "class Branch(Root):",
            "class Branch(Root):\n    def __init_subclass__(cls): raise RuntimeError",
        ),
        ("item = getattr", "break\n        item = getattr"),
        ("item = getattr", "stop(name)\n        item = getattr"),
        ("return entries", "yield entries"),
        ("def inventory(owner):", "dir = other\ndef inventory(owner):"),
        ("def inventory(owner):", "getattr = other\ndef inventory(owner):"),
        ("class Root(", "inventory = other\nclass Root("),
        (
            "class Branch(Root):",
            "class Stop:\n    def __get__(self, obj, cls): raise RuntimeError\n\n"
            "class Branch(Root):\n    earlier = Stop()",
        ),
    ],
)
def test_uncertain_dispatch_and_earlier_interrupt_keep_existing_paths(old, new, monkeypatch):
    assert old in CHANGED
    request = pair(head=CHANGED.replace(old, new))
    report = checked(request)
    assert not any(e.target == EXTRA for e in report.edges)
    monkeypatch.syspath_prepend(str(ROOT))
    frozen = import_module("scripts.frozen_v8.construction_members_analyzer")
    assert report.recommendations == frozen.analyze(request).recommendations


@pytest.mark.parametrize(
    "client",
    [
        TESTS + "Branch = Sibling\n",
        TESTS + "Branch.extra = other\n",
        TESTS.replace("def test_local():", "def test_local(Branch):"),
        TESTS.replace("    class Local(Branch)", "    @decorator\n    class Local(Branch)"),
        TESTS.replace("Local(Branch)", "Local(choose())"),
        TESTS.replace("Local(Branch)", "Local(Branch, metaclass=Unknown)"),
        TESTS.replace("Local(Branch):\n        pass", "Local(Branch):\n        extra = None"),
        TESTS.replace("    class Local(Branch)", "    early()\n    class Local(Branch)"),
        TESTS.replace("        pass", "        pass\n    Branch = Sibling", 1),
        TESTS.replace(
            "    class Local(Branch):\n        pass",
            "    if ready:\n        class Local(Branch): pass",
        ),
    ],
)
def test_shadowed_or_conditional_local_class_gets_no_credit(client):
    report = checked(pair(tests=client))
    assert not any(e.source == READER and e.target == EXTRA for e in report.edges)


def traitlets():
    source = ROOT / "datasets/real-inherited-members-v1/case.json"
    return AnalysisRequest(**json.loads(source.read_bytes())["inputs"])


def test_eager_traitlets_lookup_precedes_subclass_hooks_and_instance_setup():
    report = checked(traitlets())
    site = data_edge(report, LOOKUP, MEMBER, "after", 229)
    assert site.after[0].target_location.line == 458
    for name, line in [("test_config_default", 560), ("test_config_default_deprecated", 584)]:
        sid = CONTAINERS + name
        e = data_edge(report, sid, MEMBER, "after", line)
        assert "traitlets/traitlets.py:229" in e.after[0].text
        rec = next(r for r in report.recommendations if r.symbol == sid)
        assert rec.evidence_edges == [e.id] and rec.score == 50
    bypass = CONTAINERS + "test_append_extend"
    assert not any(e.source == bypass and e.target == MEMBER for e in report.edges)
    control = next(r for r in report.recommendations if r.symbol == bypass)
    assert control.evidence_path == [bypass, CONFIG + "::<module>"]


def test_earlier_event_descriptor_cannot_borrow_the_other_revision():
    request = traitlets()
    path = "traitlets/traitlets.py"
    src = request.head.files[path]
    request.head.files[path] = src.replace(
        "return self\n        return types.MethodType(self.func, inst)",
        "raise RuntimeError\n        return types.MethodType(self.func, inst)",
    )
    assert src != request.head.files[path]
    report = checked(request)
    assert not any(e.target == MEMBER for e in report.edges)
    assert any(r.symbol == CONTAINERS + "test_config_default" for r in report.recommendations)


def test_read_does_not_call_the_function_or_depend_on_a_body_edit():
    request = pair(CHANGED, CHANGED.replace("return 7", "return 9"))
    report = checked(request)
    e = next(e for e in report.edges if e.source == READER and e.target == EXTRA)
    assert (e.revision, e.kind) == ("both", "module")
    assert not any(r.evidence_path[-1] == EXTRA for r in report.recommendations)


def test_direct_local_class_edit_retains_precedence():
    request = pair()
    request.head.files["test_model.py"] = TESTS.replace("Local(Branch)", "Different(Branch)")
    report = checked(request)
    data_edge(report, READER, EXTRA, "after", 4)
    r = next(r for r in report.recommendations if r.symbol == READER)
    assert r.evidence_path == [READER] and r.reason == "Test itself changed"


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_local_class_members")


def test_reversed_local_class_replay_preserves_all_picks(gate):
    result = gate.replay(reverse=True)
    assert result["previous_edges_preserved"] == 2012
    assert len(result["added_edges"]) == 44
    assert len(result["changed_witnesses"]) == 5
    for scope, offset in (("unchanged", 0), ("whole_head", 1)):
        view = result[scope]
        for name, rank in [
            ("test_config_default", 22),
            ("test_config_default_deprecated", 23),
            ("test_append_extend", 21),
        ]:
            assert view["ranks"][CONTAINERS + name] == [rank + offset] * 2
        for k in gate.budget.BUDGETS:
            row = view["budgets"][str(k)]
            assert row["entered"] == row["displaced"] == []
            assert row["both"]["recall"] == gate.budget.ratio(k, 40 + offset)
            assert row["both"]["precision"] == gate.budget.ratio(k, k)


@pytest.mark.parametrize("mutation", ["missing_base", "instance_site", "wrong_revision", "sibling"])
def test_audit_rejects_borrowed_or_incomplete_evidence(gate, mutation):
    edges = gate.budget.read(gate.DATA, "successor.json")["added_edges"]

    def find(src, target):
        return next(e for e in edges.values() if e["source"] == src and e["target"] == target)

    sid = CONTAINERS + "test_config_default"
    if mutation == "missing_base":
        find(sid, gate.EARLY)["before"] = []
    elif mutation == "instance_site":
        find(LOOKUP, MEMBER)["after"][0]["location"]["line"] = 1048
    elif mutation == "wrong_revision":
        find(sid, MEMBER)["revision"] = "both"
    else:
        find(sid, MEMBER)["source"] = CONTAINERS + "test_append_extend"
    with pytest.raises(ValueError):
        gate.check_sites(edges)


def test_reject_local_class_receipt_drift(gate, tmp_path, monkeypatch):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()


def test_archived_constructor_must_match_pinned_engine(gate, monkeypatch):
    archive = Path(gate.prior.analyzer.__file__)
    file_hash = gate.budget.file_hash
    monkeypatch.setattr(
        gate.budget, "file_hash", lambda path: "changed" if path == archive else file_hash(path)
    )
    with pytest.raises(ValueError, match="Archived construction engine drift"):
        gate.prior.check_engine()

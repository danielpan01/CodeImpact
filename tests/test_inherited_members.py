"""Inherited member enumeration is a data read, independent of method execution."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
FIFO = "tests/test_fifo.py::test_fifo_does_not_override_cache_class"
CACHE = "src/cacheout/cache.py::Cache."
FILE = "test_shapes.py"
READER = FILE + "::test_inherited"
TARGET = "shapes.py::Figure._area"
BASE = """class Figure:
    pass

class Circle(Figure):
    pass
"""
HEAD = BASE.replace("    pass", "    def _area(self): return 1", 1)
TEST = """import inspect
from shapes import Figure, Circle

def test_inherited():
    for key, item in inspect.getmembers(Circle):
        if key in ('__dict__', '__doc__', '__module__', '__init_subclass__', '__subclasshook__',
                   '__annotations__', '__firstlineno__', '__static_attributes__', '__annotate__'):
            continue
        assert item is getattr(Figure, key)
"""


def request(base=BASE, head=HEAD, test=TEST):
    return AnalysisRequest(
        base={"files": {"shapes.py": base, FILE: test}},
        head={"files": {"shapes.py": head, FILE: test}},
    )


def checked(pair):
    report = analyze(pair)
    validate_report(pair, report)
    return report


def test_pinned_enumeration_precedes_possible_annotations_failure():
    case = json.loads((ROOT / "datasets/real-fixture-instances-v1/case.json").read_bytes())
    report = checked(AnalysisRequest(**case["inputs"]))
    for name, start, end in (("_delete_many", 382, 389), ("_set_many", 328, 330)):
        edges = [e for e in report.edges if e.source == FIFO and e.target == CACHE + name]
        assert len(edges) == 1
        edge = edges[0]
        assert (edge.kind, edge.revision, edge.before) == ("module", "after", [])
        assert [s.location.line for s in edge.after] == [8]
        assert "inspect.getmembers" in edge.after[0].text
        loc = edge.after[0].target_location
        assert (loc.path, loc.line, loc.end_line) == ("src/cacheout/cache.py", start, end)
    rec = next(r for r in report.recommendations if r.symbol == FIFO)
    assert rec.evidence_path == [FIFO, CACHE + "_delete_many"]
    assert rec.path_revision == "after"
    assert rec.reason == "Conservative module/import dependency"


@pytest.mark.parametrize("reverse", [False, True])
def test_plain_member_read_addition_and_removal(reverse):
    pair = request(HEAD, BASE) if reverse else request()
    report = checked(pair)
    matches = [e for e in report.edges if e.source == READER and e.target == TARGET]
    assert len(matches) == 1
    edge = matches[0]
    side = "before" if reverse else "after"
    assert (edge.kind, edge.revision) == ("module", side)
    assert [s.location.line for s in getattr(edge, side)] == [5, 9]
    rec = next(r for r in report.recommendations if r.symbol == READER)
    assert rec.evidence_edges == [edge.id] and rec.path_revision == side
    assert rec.reason == "Conservative module/import dependency"
    assert (TARGET in report.removed) is reverse


@pytest.mark.parametrize(
    "bad",
    [
        HEAD.replace("class Figure:", "class Figure(metaclass=Meta):"),
        HEAD.replace("Circle(Figure)", "Circle(Figure, metaclass=Meta)"),
        HEAD.replace("    pass", "    def __getattr__(self, name): return None"),
        HEAD.replace("    pass", "    def _area(self): return 2"),
        HEAD.replace("    def _area", "    @property\n    def _area"),
        HEAD.replace("    def _area", "    attr = Descriptor()\n    def _area"),
        HEAD.replace(
            "    def _area", "    def __getattribute__(self, name): return None\n    def _area"
        ),
        HEAD + "Circle._area = other\n",
        HEAD + "install(Figure)\n",
    ],
)
def test_unknown_lookup_does_not_claim_read(bad):
    report = checked(request(head=bad))
    assert not any(e.source == READER and e.target == TARGET for e in report.edges)


@pytest.mark.parametrize(
    "bad",
    [
        TEST.replace("import inspect", "import helpers as inspect"),
        TEST.replace("from shapes", "inspect = proxy\nfrom shapes"),
        TEST.replace("def test_", "getattr = fake\ndef test_"),
        TEST.replace("def test_", "Circle = replacement\ndef test_"),
        TEST.replace("def test_", "inspect.getmembers = fake\ndef test_"),
        TEST.replace("'__doc__'", "computed"),
        TEST.replace("if key in", "if dynamic(key) or key in"),
        TEST.replace("getmembers(Circle)", "getmembers(Circle, predicate)"),
        TEST.replace("getattr(Figure, key)", "getattr(Circle, key)"),
        TEST.replace("key, item", "getattr, item").replace(" key", " getattr"),
        TEST + "    inspect = replacement\n",
    ],
)
def test_ambiguous_loop_or_shadowed_import(bad):
    report = checked(request(test=bad))
    assert not any(e.source == READER and e.target == TARGET for e in report.edges)


def test_ambiguous_setup_still_keeps_module_import_fallback():
    report = checked(request(head=HEAD + "install(Figure)\n"))
    rec = next(r for r in report.recommendations if r.symbol == READER)
    assert rec.evidence_path == [READER, FILE + "::<module>", "shapes.py::<module>"]


def test_one_sided_proof_is_not_borrowed_or_used_for_body_only_edit():
    report = checked(request(HEAD, HEAD.replace("return 1", "return 2") + "Circle._area = other\n"))
    reads = [e for e in report.edges if e.source == READER and e.target == TARGET]
    assert len(reads) == 1 and reads[0].revision == "before" and not reads[0].after
    assert not any(r.evidence_path == [READER, TARGET] for r in report.recommendations)


def test_direct_edit_keeps_precedence():
    pair = request()
    pair.head.files[FILE] = TEST.replace(
        "def test_inherited():", "def test_inherited():\n    'changed'"
    )
    rec = next(r for r in checked(pair).recommendations if r.symbol == READER)
    assert rec.evidence_path == [READER] and not rec.evidence_edges


def test_explicit_package_bindings_and_nonforwarding_initialization():
    def files(source):
        parent, child = source.split("class Circle")
        return {
            "src/shapes/__init__.py": "from .core import Figure\nfrom .round import Circle\n",
            "src/shapes/core.py": parent,
            "src/shapes/round.py": "from .core import Figure\nclass Circle" + child,
            FILE: TEST,
        }

    pair = AnalysisRequest(base={"files": files(BASE)}, head={"files": files(HEAD)})
    target = "src/shapes/core.py::Figure._area"
    assert any(e.source == READER and e.target == target for e in checked(pair).edges)
    pair.head.files["src/shapes/__init__.py"] += "initialize(Circle)\n"
    assert not any(e.source == READER and e.target == target for e in checked(pair).edges)


def test_enumeration_does_not_require_getattr_to_run():
    pair = request(test=TEST.replace("'__firstlineno__',", ""))
    edge = next(e for e in checked(pair).edges if e.source == READER and e.target == TARGET)
    assert [s.location.line for s in edge.after] == [5]


def test_skipped_name_is_outside_the_comparison_proof():
    pair = request(test=TEST.replace("'__doc__'", "'_area'"))
    assert not any(e.source == READER and e.target == TARGET for e in checked(pair).edges)


def test_imported_side_effect_and_local_inspect_module():
    pair = request(test=TEST + "from hooks import Figure as extra\n")
    assert not any(e.source == READER and e.target == TARGET for e in checked(pair).edges)
    pair = request()
    pair.head.files["inspect.py"] = "pass\n"
    assert not any(e.source == READER and e.target == TARGET for e in checked(pair).edges)


def test_existing_members_do_not_supply_calls_for_body_edits():
    report = checked(request(HEAD, HEAD.replace("return 1", "return 2")))
    edge = next(e for e in report.edges if e.source == READER and e.target == TARGET)
    assert edge.kind == "module" and edge.revision == "both"
    assert not any(r.evidence_path == [READER, TARGET] for r in report.recommendations)


def test_getmembers_finishes_even_when_identity_would_stop_early():
    # Authored Python objects only. Query the standard library independently
    # of the analyzer and of the captured source.
    import inspect

    class Parent:
        marker: int

        def _operation(self):
            raise AssertionError("The function should never execute")

    class Child(Parent):
        pass

    members = inspect.getmembers(Child)
    names = [name for name, _ in members]
    assert names.index("__annotations__") < names.index("_operation")
    assert dict(members)["__annotations__"] is not Parent.__annotations__
    assert dict(members)["_operation"] is Parent._operation


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_inherited_members")


def test_cacheout_successor_and_displaced_picks(gate):
    result = gate.replay(reverse=True)
    assert result["ranks"][FIFO] == [None, 1]
    assert result["witnesses"][FIFO]["score"] == 41
    assert result["added"] == [FIFO] and result["removed"] == []
    assert result["uncapped"]["before"]["recall"] == gate.budget.ratio(10, 11)
    assert result["uncapped"]["after"]["recall"] == gate.budget.ratio(11, 11)
    assert result["graph"]["preserved_edges"] == 271
    assert len(result["graph"]["new_edges"]) == 36
    for k, name in (
        ("1", "clear"),
        ("3", "delete_many"),
        ("5", "get_many__ttl_expires_during_call"),
        ("10", "values"),
    ):
        delta = result["budgets"][k]
        sid = "tests/test_cache.py::test_cache_" + name
        assert delta["displaced"] == [sid] and delta["entered"] == [FIFO]
        assert delta["after"]["picks"] == [FIFO, *delta["before"]["picks"][:-1]]
        assert set(delta["after"]["missed_affected"]) == set(delta["before"]["missed_affected"]) - {
            FIFO
        } | {sid}
        assert (
            delta["after"]["recall"] == delta["before"]["recall"] == gate.budget.ratio(int(k), 11)
        )


def test_drift_in_successor(gate, monkeypatch, tmp_path):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()


def test_archive_must_match_both_original_gates(gate, monkeypatch):
    archived = Path(gate.original.ulid.analyzer.__file__)
    digest = gate.budget.file_hash
    monkeypatch.setattr(
        gate.budget, "file_hash", lambda p: "damaged" if p == archived else digest(p)
    )
    with pytest.raises(ValueError, match="Archived fixture instance entry drift"):
        gate.original.ulid.replay()
    with pytest.raises(ValueError, match="Engine drift"):
        gate.original.replay()

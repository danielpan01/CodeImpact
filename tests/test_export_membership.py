"""Package tuple reads are data dependencies even for order-invariant membership."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_multidict.py"
SETUP = "tests/conftest.py"
PACKAGE = "multidict/__init__.py"
MODULE = PACKAGE + "::<module>"
READER = CLIENT + "::test_exposed_names"
BYPASS = "tests/test_abc.py::test_abc_inheritance"


def pinned():
    case = json.loads((ROOT / "datasets/real-export-list-v1/case.json").read_bytes())
    return AnalysisRequest(**case["inputs"])


def checked(pair, *, fixtures=True):
    report = analyze(pair, fixtures=fixtures)
    validate_report(pair, report, fixtures=fixtures)
    return report, {r.symbol: r for r in report.recommendations}


def test_membership_reader_reaches_reordered_tuple_in_both_revisions():
    report, rows = checked(pinned())
    reader = rows[READER]
    assert reader.evidence_path == [READER, MODULE]
    assert reader.reason == "Conservative module/import dependency"
    assert (reader.score, reader.distance, reader.path_revision) == (50, 1, "both")
    (edge,) = [e for e in report.edges if e.id in reader.evidence_edges]
    assert (edge.kind, edge.revision) == ("module", "both")
    for sites, line, end in ((edge.before, 13, 59), (edge.after, 14, 60)):
        (site,) = sites
        assert (site.location.path, site.location.line, site.location.end_line) == (CLIENT, 70, 70)
        assert (
            site.target_location.path,
            site.target_location.line,
            site.target_location.end_line,
        ) == (PACKAGE, 1, end)
        assert "multidict.__all__" in site.text and f"{PACKAGE}:{line}" in site.text
        assert "membership" in site.text
    assert rows[BYPASS].evidence_path == [BYPASS, "tests/test_abc.py::<module>", MODULE]
    assert rows[BYPASS].score == 40
    assert not any(e.source == BYPASS and e.target == MODULE for e in report.edges)
    assert any(e.source == READER and e.target == CLIENT + "::<module>" for e in report.edges)


TEST = "tests/test_shapes.py"
LIB = "shapes/__init__.py"
TEST_ID = TEST + "::test_visible"
TARGET = LIB + "::<module>"
FILES = {
    TEST: """import shapes

def test_visible(item):
    assert item in shapes.__all__

def test_square():
    assert shapes.Square == 2
""",
    SETUP: """import pytest

@pytest.fixture(scope="session", params=("Circle", "Square"), ids=("round", "box"))
def item(request):
    return request.param
""",
    LIB: """Circle = 1
Square = 2
__all__ = ("Circle", "Square")
""",
}


def example(new='("Square", "Circle")'):
    head = FILES | {LIB: FILES[LIB].replace('("Circle", "Square")', new)}
    return AnalysisRequest(base={"files": FILES}, head={"files": head})


def test_reordering_preserves_membership_and_still_reads_both_tuples():
    report, rows = checked(example())
    assert rows[TEST_ID].evidence_path == [TEST_ID, TARGET]
    assert rows[TEST + "::test_square"].distance == 2
    (edge,) = [e for e in report.edges if e.source == TEST_ID and e.target == TARGET]
    assert edge.kind == "module" and edge.revision == "both"
    assert edge.before[0].location.line == edge.after[0].location.line == 4
    assert not any(e.source == TEST_ID and e.kind == "call" for e in report.edges)


def test_removing_member_changes_one_row_and_still_reads_both_tuples():
    _, rows = checked(example('("Circle",)'))
    assert rows[TEST_ID].evidence_path == [TEST_ID, TARGET]
    assert rows[TEST_ID].path_revision == "both"


def test_order_sensitive_indexing_is_outside_membership_proof():
    pair = example()
    for side in (pair.base, pair.head):
        side.files[TEST] = side.files[TEST].replace(
            "item in shapes.__all__", "shapes.__all__[0] == item"
        )
    result, rows = checked(pair)
    assert rows[TEST_ID].distance == 2
    assert not any(e.source == TEST_ID and e.target == TARGET for e in result.edges)


@pytest.mark.parametrize(
    "path,old,new",
    [
        (LIB, "__all__ =", "__all__ = ()\n__all__ ="),
        (LIB, "Circle = 1", "Circle = opaque()"),
        (LIB, "Circle = 1", "from foreign import *"),
        (LIB, '("Circle", "Square")', '("Square", dynamic)'),
        (LIB, '("Circle", "Square")', '["Circle", "Square"]'),
        (TEST, "import shapes", "import shapes\nshapes = other"),
        (TEST, "import shapes", "import shapes\nshapes.__all__ = other"),
        (TEST, "import shapes", "import shapes as alias"),
        (TEST, "import shapes", "import shapes\nfrom foreign import *"),
        (TEST, "def test_visible", "def item(): return 1\ndef test_visible"),
        (TEST, "assert item", "item = 'Square'\n    assert item"),
        (TEST, "assert item", "assert other"),
        (TEST, "def test_visible", "@unknown\ndef test_visible"),
        (TEST, "test_visible(item)", "test_visible(item=None)"),
        (TEST, "assert shapes.Square == 2", "mutate(shapes)"),
        (SETUP, "import pytest", "import pytest\npytest = other"),
        (SETUP, "return request.param", "return request.other"),
        (SETUP, "return request.param", "configure()\n    return request.param"),
        (SETUP, "def item(request)", "def item(request, other)"),
        (SETUP, 'params=("Circle", "Square")', 'params=("Circle", unknown)'),
        (SETUP, 'params=("Circle", "Square")', 'params=("Circle", 1)'),
        (SETUP, 'params=("Circle", "Square")', 'params=("Circle", *more)'),
        (SETUP, 'params=("Circle", "Square")', "params=values"),
        (SETUP, 'ids=("round", "box")', "ids=opaque"),
        (SETUP, 'ids=("round", "box")', "autouse=True"),
        (SETUP, "import pytest", "import pytest\ndef pytest_generate_tests(m): change(m)"),
    ],
)
def test_unsupported_binding_or_row_retains_fallback(path, old, new):
    pair = example()
    for side in (pair.base, pair.head):
        side.files[path] = side.files[path].replace(old, new)
    assert (TEST_ID, TARGET, "module") not in build_index(pair.base).edges
    _, rows = checked(pair)
    assert rows[TEST_ID].distance == 2


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "path,extra",
    [
        (PACKAGE, "__all__ = tuple(other)"),
        (PACKAGE, "unknown()"),
        ("multidict/_abc.py", "patch()"),
        ("multidict/_compat.py", "USE_EXTENSIONS = opaque()"),
        ("multidict/_multidict_py.py", "mutate()"),
        ("multidict/_multidict.py", "replace()"),
        (SETUP, "pytest_plugins = plugins()"),
        (CLIENT, "multidict = other"),
    ],
)
def test_unproved_revision_does_not_shorten_a_witness(side, path, extra):
    pair = pinned()
    files = getattr(pair, side).files
    files[path] = files.get(path, "") + "\n" + extra + "\n"
    result, rows = checked(pair)
    (edge,) = [e for e in result.edges if e.source == READER and e.target == MODULE]
    assert edge.revision == ("before" if side == "head" else "after")
    assert edge.id not in rows[READER].evidence_edges
    assert rows[READER].evidence_path[1] == CLIENT + "::<module>"


def test_disabled_fixtures_unchanged_tuple_and_direct_edit_precedence():
    report, rows = checked(example(), fixtures=False)
    assert rows[TEST_ID].distance == 2
    assert not any(e.source == TEST_ID and e.target == TARGET for e in report.edges)
    pair = example()
    pair.head.files[LIB] = pair.base.files[LIB].replace("Circle = 1", "Circle = 3")
    assert checked(pair)[1][TEST_ID].distance == 2
    pair = example()
    pair.head.files[TEST] = pair.head.files[TEST].replace(
        "assert item", '"new docstring"\n    assert item'
    )
    assert checked(pair)[1][TEST_ID].evidence_path == [TEST_ID]


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_export_membership")


def test_membership_ranking_keeps_uncapped_outcomes(gate):
    result = gate.replay(reverse=True)
    assert not result["unreviewed"] and result["unchanged_equals_whole_head"]
    full = result["projections"]["full"]
    assert full == result["projections"]["production_only"]
    assert full["graph"]["retained_edges"] == 811
    assert len(full["graph"]["added_edges"]) == 1
    assert full["ranks"] == {READER: [126, 1], BYPASS: [1, 2]}
    assert full["witnesses"][BYPASS]["before"] == full["witnesses"][BYPASS]["after"]
    assert full["uncapped"] == dict(
        tp=1, fp=327, fn=0, tn=21, uncertain_selected=4, uncertain_unselected=1
    )
    for k, lost in {
        "1": BYPASS,
        "3": "tests/test_abc.py::test_multidict_inheritance",
        "5": "tests/test_circular_imports.py::test_c_extension_preferred_by_default",
        "10": "tests/test_copy.py::test_copy_std_copy",
    }.items():
        delta = full["budgets"][k]
        a, b = delta["before"], delta["after"]
        assert delta["entered"] == [READER] and delta["displaced"] == [lost]
        assert b["picks"] == [READER, *a["picks"][:-1]]
        assert a["missed_affected"] == [READER] and not b["missed_affected"]
        assert b["precision"]["value"] == 1 / (8 if k == "10" else int(k))
        assert b["recall"]["value"] == 1


def test_frozen_membership_engine_preserves_complete_ulid_reports(gate):
    original = gate.ulid.original
    old = original.budget.read(gate.ulid.DATA, "successor.json")
    settings, _, requests = original.inputs(original.DATA, False)
    for scope, request in requests.items():
        report = gate.analyzer.analyze(request, **settings)
        validate_report(request, report, indexer=gate.analyzer.build_index)
        assert gate.stable_digest(report) == old["projections"][scope]["report_sha256"]


def test_successor_receipt_tampering(gate, monkeypatch, tmp_path):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="receipt drift"):
        gate.replay()


def test_archived_analyzer_is_checked_in_both_historical_gates(gate, monkeypatch):
    prior = gate.previous
    entry = Path(prior.export_list_analyzer.__file__)
    assert entry == Path(gate.ulid.analyzer.__file__) != Path(gate.analyzer.__file__)
    digest = prior.file_hash

    def changed(p):
        return "changed" if p == entry else digest(p)

    monkeypatch.setattr(prior, "file_hash", changed)
    with pytest.raises(ValueError, match="Engine source drift"):
        prior.replay()
    monkeypatch.setattr(gate.ulid.budget, "file_hash", changed)
    with pytest.raises(ValueError, match="Archived export list entry drift"):
        gate.ulid.replay()


@pytest.mark.parametrize(
    "path, original, replacement",
    [
        (
            PACKAGE,
            "    from ._multidict_py import",
            "    __all__ = other\n    from ._multidict_py import",
        ),
        (PACKAGE, "    MultiMapping.register", "    configure()\n    MultiMapping.register"),
        (SETUP, 'params=("MultiDict", "CIMultiDict")', 'params=("MultiDict", value)'),
        (SETUP, "return request.param  # type: ignore[no-any-return]", "return factory()"),
        (CLIENT, "import multidict\n", "import multidict\nmultidict.__all__ = other\n"),
    ],
)
def test_both_initialization_branches_and_pytest_setup_must_be_supported(
    path, original, replacement
):
    pair = pinned()
    for snapshot in pair.base, pair.head:
        assert original in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(original, replacement)
        assert (READER, MODULE, "module") not in build_index(snapshot).edges
    _, rows = checked(pair)
    assert rows[READER].evidence_path == [READER, CLIENT + "::<module>", MODULE]

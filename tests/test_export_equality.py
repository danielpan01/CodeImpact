"""Ordered export equality is module data, separate from a direct test edit."""

import json
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_providers_package.py"
TEST = CLIENT + "::test_package_exposes_expected_interface"
PACKAGE = "ulid/providers/__init__.py"
TARGET = PACKAGE + "::<module>"
PARENT = "studio/__init__.py"
CHILD = "studio/colors/__init__.py"
MODULE = CHILD + "::<module>"
FILE = "test_palette.py"
READER = FILE + "::test_interface"
BYPASS = FILE + "::test_constant"


def pinned(full=False):
    capture = json.loads((ROOT / "datasets/real-bound-alias-v1/case.json").read_bytes())
    pair = AnalysisRequest(**capture["inputs"])
    if not full:
        pair.head.files = pair.base.files | {
            p: t for p, t in pair.head.files.items() if p.startswith("ulid/")
        }
    return pair


def small():
    files = {
        PARENT: "from . import colors\n",
        CHILD: "BLUE = 1\nRED = 2\n__all__ = ['BLUE', 'RED']\n",
        FILE: """from studio import colors

def test_interface():
    assert colors.__all__ == ["BLUE", "RED"]

def test_constant():
    assert colors.BLUE == 1
""",
    }
    return AnalysisRequest(
        base={"files": files},
        head={"files": files | {CHILD: files[CHILD].replace("'BLUE', 'RED'", "'RED', 'BLUE'")}},
    )


def check(pair):
    report = analyze(pair)
    validate_report(pair, report)
    return report, {r.symbol: r for r in report.recommendations}


@pytest.mark.parametrize("full", [False, True])
def test_ulid_equality_read(full):
    report, rows = check(pinned(full))
    rec = rows[TEST]
    if full:
        assert (rec.evidence_path, rec.evidence_edges, rec.score) == ([TEST], [], 90)
        assert rec.reason == "Test itself changed"
    else:
        assert rec.evidence_path == [TEST, TARGET]
        assert (rec.score, rec.path_revision) == (50, "both")
        assert rec.reason == "Conservative module/import dependency"
    (edge,) = [e for e in report.edges if e.source == TEST and e.target == TARGET]
    assert (edge.kind, edge.revision) == ("module", "both")
    assert full or rec.evidence_edges == [edge.id]
    for sites, end, result in ((edge.before, 14, True), (edge.after, 15, full)):
        (site,) = sites
        assert (site.location.path, site.location.line, site.location.end_line) == (CLIENT, 23, 23)
        loc = site.target_location
        assert (loc.path, loc.line, loc.end_line) == (PACKAGE, 1, end)
        assert f"{PACKAGE}:{end}" in site.text and f"ordered list equality is {result}" in site.text
    assert any(e.source == TEST and e.target == CLIENT + "::<module>" for e in report.edges)
    assert not any(e.kind == "call" and e.source == TEST for e in report.edges)


def test_reordering_changes_equality_and_leaves_named_import_bypass_alone():
    report, rows = check(small())
    assert rows[READER].evidence_path == [READER, MODULE]
    (edge,) = [e for e in report.edges if e.id in rows[READER].evidence_edges]
    assert edge.kind == "module" and edge.revision == "both"
    assert "equality is True" in edge.before[0].text
    assert "equality is False" in edge.after[0].text
    assert rows[BYPASS].distance == 2
    assert not any(e.source == BYPASS and e.target == MODULE for e in report.edges)


@pytest.mark.parametrize("side,revision", [("base", "after"), ("head", "before")])
@pytest.mark.parametrize("extra", ["__all__.reverse()", "escaped = __all__", "configure()"])
def test_one_sided_proof_keeps_two_hop_path(side, revision, extra):
    pair = small()
    getattr(pair, side).files[CHILD] += extra + "\n"
    report, rows = check(pair)
    (edge,) = [e for e in report.edges if e.source == READER and e.target == MODULE]
    assert edge.revision == revision
    assert rows[READER].distance == 2 and edge.id not in rows[READER].evidence_edges


@pytest.mark.parametrize(
    "path,old,new",
    [
        (FILE, "import colors", "import colors as other"),
        (FILE, "import colors", "import colors\ncolors = substitute"),
        (FILE, "test_interface()", "test_interface(colors)"),
        (FILE, "def test_interface", "@wrapper\ndef test_interface"),
        (FILE, "assert colors.__all__", "colors = source()\n    assert colors.__all__"),
        (FILE, "assert colors.BLUE == 1", "colors.__all__.clear()"),
        (FILE, "assert colors.__all__", "assert getattr(colors, '__all__')"),
        (FILE, '["BLUE", "RED"]', '["BLUE", expected]'),
        (FILE, '["BLUE", "RED"]', '["BLUE", 1]'),
        (FILE, '["BLUE", "RED"]', '["BLUE", *items]'),
        (FILE, '["BLUE", "RED"]', '["BLUE"] * 2'),
        (FILE, '["BLUE", "RED"]', '("BLUE", "RED")'),
        (FILE, '["BLUE", "RED"]', '["BLUE"] == other'),
        (FILE, '["BLUE", "RED"]', "make_list()"),
        (FILE, '["BLUE", "RED"]', '["BLUE"]\n    colors = other'),
        (FILE, '["BLUE", "RED"]', "[" + "'x'," * 257 + "]"),
        (PARENT, "import colors", "import colors\ncolors.__all__[0] = 'RED'"),
        (PARENT, "import colors", "import colors\ncolors = replacement"),
        (CHILD, "BLUE = 1", "BLUE = initialize()"),
        (CHILD, "__all__ =", "__all__ = []\n__all__ ="),
        (CHILD, "__all__ =", "__all__ = dynamic or"),
        (CHILD, "__all__ =", "__all__ = [computed()] +"),
    ],
)
def test_ambiguous_inputs_or_mutations_keep_fallback(path, old, new):
    pair = small()
    for side in pair.base, pair.head:
        assert old in side.files[path]
        side.files[path] = side.files[path].replace(old, new, 1)
        assert (READER, MODULE, "module") not in build_index(side).edges


@pytest.mark.parametrize(
    "path,extra",
    [
        (CLIENT, "providers = other"),
        (PACKAGE, "__all__.append('OTHER')"),
        ("ulid/__init__.py", "providers = other"),
        ("ulid/providers/microsecond.py", "configure()"),
        ("tests/conftest.py", "def pytest_configure(): patch()"),
    ],
)
def test_pinned_incomplete_head_proof_keeps_original_witness(path, extra):
    pair = pinned()
    pair.head.files[path] += "\n" + extra + "\n"
    report, rows = check(pair)
    (edge,) = [e for e in report.edges if e.source == TEST and e.target == TARGET]
    assert edge.revision == "before" and edge.id not in rows[TEST].evidence_edges
    assert rows[TEST].evidence_path[1] == CLIENT + "::<module>"


def test_unchanged_list_retains_independent_fallback():
    pair = small()
    pair.head.files[CHILD] = pair.base.files[CHILD].replace("RED = 2", "RED = 3")
    report, rows = check(pair)
    assert rows[READER].distance == 2
    assert any(e.source == READER and e.target == MODULE for e in report.edges)


def test_named_import_of_exported_value_does_not_observe_the_list():
    pair = small()
    for side in pair.base, pair.head:
        side.files[FILE] = (
            "from studio.colors import BLUE\n\ndef test_constant():\n    assert BLUE==1\n"
        )
    report, rows = check(pair)
    assert rows[BYPASS].evidence_path == [BYPASS, FILE + "::<module>", MODULE]
    assert not any(e.source == BYPASS and e.target == MODULE for e in report.edges)


def test_ordered_equality_uses_every_string_and_its_multiplicity():
    pair = small()
    for side in pair.base, pair.head:
        side.files[FILE] = side.files[FILE].replace('["BLUE", "RED"]', '["BLUE", "RED", "RED"]')
    report, rows = check(pair)
    (edge,) = [e for e in report.edges if e.source == READER and e.target == MODULE]
    assert all("equality is False" in site.text for site in edge.before + edge.after)
    assert rows[READER].evidence_path == [READER, MODULE]


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_export_equality")


def test_equality_replay_compares_direct_and_projected_test(gate):
    result = gate.replay(reverse=True)
    for scope, case in result["projections"].items():
        full = scope == "full"
        assert case["graph"]["retained_edges"] == (681 if full else 650)
        assert case["graph"]["added_edge"]["source"] == TEST
        assert TEST not in case["unchanged"]["ranks"]
        assert case["whole_head"]["ranks"][TEST] == ([15, 15] if full else [153, 5])
        assert case["whole_head"]["ranks"][gate.provider.READER] == ([24, 24] if full else [5, 6])
        for sid, pair in case["witnesses"].items():
            if sid != TEST or full:
                assert pair["before"] == pair["after"]
            else:
                assert pair["before"]["evidence_path"] == [
                    TEST,
                    CLIENT + "::<module>",
                    "ulid/__init__.py::<module>",
                ]
                assert (pair["before"]["score"], pair["after"]["score"]) == (40, 50)
        for k, row in case["unchanged"]["budgets"].items():
            assert row["before"] == row["after"]
            delta = case["whole_head"]["budgets"][k]
            if full or int(k) < 5:
                assert delta["before"] == delta["after"]
            else:
                assert delta["entered"] == [TEST]
                assert delta["displaced"] == [
                    gate.provider.READER
                    if k == "5"
                    else "tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp"
                ]
                assert delta["after"]["recall"]["value"] == (5 / 8 if k == "5" else 6 / 8)
                assert delta["after"]["precision"]["value"] == (1 if k == "5" else 6 / 9)


def test_equality_receipt_drift(gate, tmp_path, monkeypatch):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()


def test_loop_archive_must_match_the_prior_engine(gate, monkeypatch):
    archive = Path(gate.audit.analyzer.__file__)
    assert gate.audit.analyzer is gate.audit.loop.analyzer
    assert archive != Path(gate.analyzer.__file__)
    digest = gate.audit.loop.file_hash
    monkeypatch.setattr(
        gate.audit.loop, "file_hash", lambda p: "changed" if p == archive else digest(p)
    )
    with pytest.raises(ValueError, match="Archived loop entry drift"):
        gate.audit.replay()
    with pytest.raises(ValueError, match="Archived loop entry drift"):
        gate.check_engine()

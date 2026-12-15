"""Literal loops read a list only after the attribute check for each reached row."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_api.py"
INIT = "colors/__init__.py"
MODULE = INIT + "::<module>"
READER = CLIENT + "::TestPublic.test_names"
BYPASS = CLIENT + "::TestPublic.test_named"
FILES = {
    INIT: """from .palette import red, green, blue
__all__ = ["red"]
""",
    "colors/palette.py": """def red(): pass
def green(): pass
def blue(): pass
""",
    CLIENT: """import colors

class TestPublic:
    def test_names(self):
        for item in ("red", "green", "blue"):
            assert hasattr(colors, item)
            assert item in colors.__all__

    def test_named(self):
        from colors import green
        assert callable(green)
""",
}


def pair():
    head = FILES | {INIT: FILES[INIT].replace('["red"]', '["red", "green", "blue"]')}
    return AnalysisRequest(base={"files": FILES}, head={"files": head})


def checked(request):
    report = analyze(request)
    validate_report(request, report)
    return report, {row.symbol: row for row in report.recommendations}


@pytest.fixture
def original(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_trendspyg_membership")


def test_monitor_loop_read_and_named_import(original):
    request, _, _ = original.inputs()
    result, rows = checked(request)
    reader = rows[original.READER]
    module = original.INIT + "::<module>"
    assert reader.evidence_path == [original.READER, module]
    assert (reader.path_revision, reader.score, reader.distance) == ("both", 50, 1)
    assert reader.reason == "Conservative module/import dependency"
    (edge,) = [e for e in result.edges if e.id in reader.evidence_edges]
    assert (edge.kind, edge.revision) == ("module", "both")
    for (site,), end, count in ((edge.before, 105, 1), (edge.after, 109, 4)):
        assert (site.location.path, site.location.line, site.location.end_line) == (
            "tests/test_monitor.py",
            226,
            226,
        )
        assert (
            site.target_location.path,
            site.target_location.line,
            site.target_location.end_line,
        ) == (original.INIT, 1, end)
        assert "trendspyg.__all__" in site.text and f"{original.INIT}:73" in site.text
        assert f"{count} of 4" in site.text
    assert any(
        e.source == original.READER and e.target == "tests/test_monitor.py::<module>"
        for e in result.edges
    )
    (bypass,) = [e for e in result.edges if e.id in rows[original.BYPASS].evidence_edges]
    assert (bypass.kind, bypass.before[0].location.line) == ("import", 18)


def test_renamed_loop_guard_and_early_exit():
    result, rows = checked(pair())
    assert rows[READER].evidence_path == [READER, MODULE]
    assert rows[BYPASS].evidence_path == [BYPASS, MODULE]
    (edge,) = [e for e in result.edges if e.source == READER and e.target == MODULE]
    assert edge.kind == "module" and edge.revision == "both"
    assert edge.before[0].location.line == edge.after[0].location.line == 7
    assert "2 of 3" in edge.before[0].text and "3 of 3" in edge.after[0].text
    assert not any(
        e.source == BYPASS and e.kind == "module" and e.target == MODULE for e in result.edges
    )


@pytest.mark.parametrize("exports", ['["red", "blue"]', '["red", "other"]'])
def test_later_unreached_or_unrelated_export_does_not_promote(exports):
    request = pair()
    for side in request.base, request.head:
        side.files[INIT] = "other = 1\n" + FILES[INIT]
    request.head.files[INIT] = request.head.files[INIT].replace('["red"]', exports)
    result, rows = checked(request)
    assert rows[READER].evidence_path == [READER, CLIENT + "::<module>", MODULE]
    (edge,) = [e for e in result.edges if e.source == READER and e.target == MODULE]
    assert edge.id not in rows[READER].evidence_edges
    assert all("2 of 3" in site.text for site in edge.before + edge.after)


def test_empty_list_and_plain_bindings():
    request = pair()
    for side, exports in ((request.base, "[]"), (request.head, '["red"]')):
        del side.files["colors/palette.py"]
        side.files[INIT] = f"red = 1\ngreen = 2\nblue = 3\n__all__ = {exports}\n"
    _, rows = checked(request)
    assert rows[READER].evidence_path == [READER, MODULE]


@pytest.mark.parametrize("side", ["base", "head"])
def test_one_sided_read_keeps_module_import_path(side):
    request = pair()
    files = getattr(request, side).files
    files[INIT] += "configure()\n"
    report, rows = checked(request)
    (edge,) = [e for e in report.edges if e.source == READER and e.target == MODULE]
    assert edge.revision == ("before" if side == "head" else "after")
    assert edge.id not in rows[READER].evidence_edges
    assert rows[READER].evidence_path == [READER, CLIENT + "::<module>", MODULE]


def test_direct_test_edit_keeps_precedence():
    request = pair()
    request.head.files[CLIENT] = FILES[CLIENT].replace('("red", "green", "blue")', '("green",)')
    _, rows = checked(request)
    assert rows[READER].evidence_path == [READER]


@pytest.mark.parametrize(
    "path,old,new",
    [
        (CLIENT, "import colors", "import colors\ncolors = other"),
        (CLIENT, "import colors", "import colors\nhasattr = other"),
        (CLIENT, "import colors", "import colors\nfrom foreign import *"),
        (CLIENT, "import colors", "import colors\ncolors.__all__.clear()"),
        (CLIENT, "import colors", "import colors\nchange(colors)"),
        (CLIENT, "class TestPublic:", "class TestPublic(Base):"),
        (CLIENT, "def test_names", "def setup_method(self): change()\n    def test_names"),
        (CLIENT, "def test_names", "@opaque\n    def test_names"),
        (CLIENT, "test_names(self)", "test_names(hasattr)"),
        (CLIENT, "test_names(self)", "test_names(colors)"),
        (CLIENT, "for item", "for colors"),
        (CLIENT, '"green", "blue"', 'dynamic(), "blue"'),
        (CLIENT, '"green", "blue"', "*names"),
        (CLIENT, '"green", "blue"', "42"),
        (CLIENT, '"red", "green", "blue"', '"red", ' * 40),
        (CLIENT, "hasattr(colors, item)", 'hasattr(colors, "red")'),
        (CLIENT, "in colors.__all__", "in colors.__all__\n        hasattr = other"),
        (CLIENT, "assert callable(green)", "colors.__all__.clear()"),
        (INIT, "from .palette import red, ", "from .palette import "),
        (INIT, "__all__ =", "red = other\n__all__ ="),
        (INIT, "__all__ =", "configure()\n__all__ ="),
        (INIT, "__all__ =", "__all__ = []\n__all__ ="),
        (INIT, "__all__ =", "from external import something\n__all__ ="),
        ("colors/palette.py", "def red", "mutate()\ndef red"),
    ],
)
def test_incomplete_proof_retains_import_evidence(path, old, new):
    request = pair()
    for side in request.base, request.head:
        assert old in side.files[path]
        side.files[path] = side.files[path].replace(old, new)
    assert (READER, MODULE, "module") not in build_index(request.base).edges
    result, rows = checked(request)
    assert rows[READER].evidence_path == [READER, CLIENT + "::<module>", MODULE]
    assert not any(e.source == READER and e.target == MODULE for e in result.edges)


@pytest.mark.parametrize(
    "path,extra",
    [
        ("tests/test_monitor.py", "hasattr = replacement"),
        ("tests/conftest.py", "def pytest_configure(): change()"),
        ("trendspyg/__init__.py", "__all__.append('extra')"),
        ("trendspyg/monitor.py", "change_exports()"),
    ],
)
def test_changed_initialization_or_setup_blocks_promotion(original, path, extra):
    request, _, _ = original.inputs()
    request.base.files[path] += "\n" + extra + "\n"
    result, rows = checked(request)
    target = original.INIT + "::<module>"
    (edge,) = [e for e in result.edges if e.source == original.READER and e.target == target]
    assert edge.revision == "after"
    assert edge.id not in rows[original.READER].evidence_edges


def test_missing_guard_after_a_miss_is_only_relevant_in_the_other_revision():
    request = pair()
    for side in request.base, request.head:
        side.files[CLIENT] = side.files[CLIENT].replace('"blue"', '"missing"')
    result, rows = checked(request)
    (edge,) = [e for e in result.edges if e.source == READER and e.target == MODULE]
    assert edge.revision == "before"
    assert "2 of 3" in edge.before[0].text
    assert rows[READER].evidence_path == [READER, CLIENT + "::<module>", MODULE]


def test_audited_setup_does_not_supply_the_method_name_or_inputs(original):
    request, _, _ = original.inputs()
    path = "tests/test_monitor.py"
    for side in request.base, request.head:
        source = side.files[path].splitlines(keepends=True)
        source[222] = "    def test_visible(self):\n"
        source[223] = '        for name in ("diff_trends", "filter_changes"):\n'
        side.files[path] = "".join(source)
    result, rows = checked(request)
    sid = path + "::TestExports.test_visible"
    assert rows[sid].evidence_path == [sid, original.INIT + "::<module>"]
    (edge,) = [e for e in result.edges if e.id in rows[sid].evidence_edges]
    assert "1 of 2" in edge.before[0].text and "2 of 2" in edge.after[0].text


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_export_loop")


def test_loop_successor_preserves_all_other_paths(gate):
    result = gate.replay(reverse=True)
    assert result["ranks"] == {gate.READER: [55, 9], gate.BYPASS: [1, 1]}
    assert result["graph"]["retained_edges"] == 1071
    assert len(result["graph"]["added_edges"]) == 1
    assert result["uncapped"] == {
        "tp": 1,
        "fp": 159,
        "fn": 0,
        "tn": 199,
        "uncertain_selected": 0,
        "uncertain_unselected": 0,
    }
    for k in ("1", "3", "5", "10"):
        delta = result["budgets"][k]
        a, b = delta["before"], delta["after"]
        assert a["missed_affected"] == [gate.READER]
        assert b["picks"][0] == gate.BYPASS
        if k == "10":
            assert delta["entered"] == [gate.READER]
            assert delta["displaced"] == [
                "tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_rss_caching"
            ]
            assert b["picks"] == [*a["picks"][:8], gate.READER, a["picks"][8]]
            assert b["missed_affected"] == []
            assert b["precision"]["value"] == 0.1 and b["recall"]["value"] == 1
        else:
            assert a == b
            assert delta["entered"] == delta["displaced"] == []


def test_modified_loop_receipt_is_rejected(gate, tmp_path, monkeypatch):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Loop receipt drift"):
        gate.replay()


def test_archived_membership_entry_is_pinned_in_both_gates(gate, monkeypatch):
    previous = gate.original
    path = Path(previous.export_membership_analyzer.__file__)
    assert path == Path(gate.membership.analyzer.__file__) != Path(gate.analyzer.__file__)
    digest = previous.budget.file_hash

    def changed(p):
        return "changed" if p == path else digest(p)

    monkeypatch.setattr(previous.budget, "file_hash", changed)
    with pytest.raises(ValueError, match="Engine source drift"):
        previous.replay()
    monkeypatch.setattr(gate.membership, "file_hash", changed)
    with pytest.raises(ValueError, match="Archived membership entry drift"):
        gate.membership.replay()


def test_active_engine_keeps_multidict_report(gate):
    old = gate.membership
    frozen = old.read(old.DATA, "successor.json")
    requests, trees, settings, _ = old.previous.inputs(old.previous.DATA)
    for scope, request in requests.items():
        result = analyze(request, **settings, vendor_trees=trees)
        validate_report(request, result)
        assert gate.stable_digest(result) == frozen["projections"][scope]["report_sha256"]

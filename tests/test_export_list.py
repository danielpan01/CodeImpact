"""Only a proved read of the edited child package list earns the shorter path."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_providers_package.py"
PACKAGE = "ulid/providers/__init__.py"
TARGET = PACKAGE + "::<module>"
READ = CLIENT + "::test_package_has_dunder_all"
DIRECT = CLIENT + "::test_package_exposes_expected_interface"
BYPASS = (
    "tests/test_api_package.py::test_package_has_dunder_all",
    CLIENT + "::test_package_has_default_provider",
    CLIENT + "::test_package_has_monotonic_provider",
)
CALLERS = {
    "tests/test_api_package.py::test_new_returns_ulid_instance": 131,
    "tests/test_api_package.py::test_parse_returns_given_ulid_instance": 139,
    "tests/test_bugs.py::test_github_issue_452": 49,
    "tests/test_bugs.py::test_github_issue_463": 60,
}


def pinned():
    data = json.loads((ROOT / "datasets/real-bound-alias-v1/case.json").read_bytes())
    return AnalysisRequest(**data["inputs"])


def checked(pair):
    result = analyze(pair)
    validate_report(pair, result)
    return result, {r.symbol: r for r in result.recommendations}


@pytest.mark.parametrize("production_only", [False, True])
def test_read_is_module_data_in_each_revision(production_only):
    pair = pinned()
    if production_only:
        pair.head.files = pair.base.files | {
            p: t for p, t in pair.head.files.items() if p.startswith("ulid/")
        }
    result, rows = checked(pair)
    rec = rows[READ]
    assert rec.evidence_path == [READ, TARGET]
    assert rec.reason == "Conservative module/import dependency"
    assert (rec.score, rec.distance, rec.path_revision) == (50, 1, "both")
    (edge,) = [e for e in result.edges if e.id in rec.evidence_edges]
    assert (edge.source, edge.kind, edge.target, edge.revision) == (READ, "module", TARGET, "both")
    for sites, line in ((edge.before, 14), (edge.after, 15)):
        (site,) = sites
        assert (site.location.path, site.location.line, site.location.end_line) == (CLIENT, 16, 16)
        assert (
            site.target_location.path,
            site.target_location.line,
            site.target_location.end_line,
        ) == (PACKAGE, 1, line)
        assert "providers.__all__" in site.text and f"{PACKAGE}:{line}" in site.text
    assert any(e.source == READ and e.target == CLIENT + "::<module>" for e in result.edges)
    assert not any(e.source == READ and e.kind == "call" for e in result.edges)
    assert not any(e.source in BYPASS and e.target == TARGET for e in result.edges)
    for sid in BYPASS:
        assert rows[sid].score == 40 and rows[sid].evidence_path[-1] == "ulid/__init__.py::<module>"
    for sid, line in CALLERS.items():
        assert rows[sid].evidence_path == [sid, "ulid/api/api.py::Api.new"]
        # Fan-in includes the replacement and both removed callers on the full pair.
        assert rows[sid].score == (86 if production_only else 87)
        (call,) = [e for e in result.edges if e.id in rows[sid].evidence_edges]
        assert (
            call.kind == "call"
            and call.before[0].location.line == call.after[0].location.line == line
        )
    if not production_only:
        assert rows[DIRECT].evidence_path == [DIRECT]
    else:
        assert rows[DIRECT].evidence_path == [DIRECT, TARGET]


TEST = "test_palette.py"
CHILD = "studio/colors/__init__.py"
READER = TEST + "::test_public"
MODULE = CHILD + "::<module>"
FILES = {
    TEST: """from studio import colors

def test_public():
    assert hasattr(colors, '__all__')
    assert isinstance(colors.__all__, list)

def test_other():
    assert colors.RED == 1
""",
    "studio/__init__.py": "from . import colors\n",
    CHILD: "RED = 1\nBLUE = 2\n__all__ = ['RED']\n",
}


def small():
    return AnalysisRequest(
        base={"files": FILES},
        head={"files": FILES | {CHILD: FILES[CHILD].replace("['RED']", "['RED', 'BLUE']")}},
    )


def test_renamed_read_and_unrelated_attribute():
    result, rows = checked(small())
    assert rows[READER].evidence_path == [READER, MODULE]
    assert rows[TEST + "::test_other"].distance == 2
    assert not any(e.target == MODULE and e.source == TEST + "::test_other" for e in result.edges)


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (TEST, "from studio import colors", "from studio import colors as other"),
        (TEST, "from studio import colors", "from studio import colors\ncolors = other"),
        (TEST, "from studio import colors", "from studio import colors\nfrom elsewhere import *"),
        (TEST, "test_public()", "test_public(colors)"),
        (TEST, "def test_public", "@decorate\ndef test_public"),
        (TEST, "assert hasattr", "colors = other\n    assert hasattr"),
        (TEST, "assert hasattr", "assert hasattr_other"),
        (TEST, "colors.__all__", "getattr(colors, '__all__')"),
        (TEST, "colors.__all__", "colors.names"),
        (TEST, "list)", "list)\n    list = tuple"),
        (TEST, "from studio import colors", "from studio import colors\nisinstance = wrapper"),
        (TEST, "from studio import colors", "from studio import colors\nhasattr = other"),
        (TEST, "assert hasattr", "colors.__all__.append(dynamic)\n    assert hasattr"),
        (TEST, "assert colors.RED == 1", "mutate(colors.__all__)"),
        ("studio/__init__.py", "from . import colors", "colors = other"),
        (
            "studio/__init__.py",
            "from . import colors",
            "from . import colors\ncolors.__all__.clear()",
        ),
        (CHILD, "__all__ =", "__all__ = []\n__all__ ="),
        (CHILD, "__all__ =", "__all__ = build() or"),
        (CHILD, "'RED'", "name"),
        (CHILD, "'RED'", "*other"),
        (CHILD, "'RED'", "True"),
        (CHILD, "RED = 1", "RED = configure()"),
    ],
)
def test_ambiguous_or_nonliteral_has_no_module_read(path, old, new):
    pair = small()
    for side in pair.base, pair.head:
        assert old in side.files[path]
        side.files[path] = side.files[path].replace(old, new, 1)
        assert (READER, MODULE, "module") not in build_index(side).edges


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "mutation",
    [
        "__all__.extend(other)",
        "__all__[0] = name",
        "escape(__all__)",
        "__all__ += xs",
        "__all__ = other",
    ],
)
def test_one_sided_data_is_not_enough_to_replace_fallback(side, mutation):
    pair = small()
    getattr(pair, side).files[CHILD] += mutation + "\n"
    result, rows = checked(pair)
    (edge,) = [e for e in result.edges if e.source == READER and e.target == MODULE]
    assert edge.revision == ("after" if side == "base" else "before")
    assert rows[READER].distance == 2 and edge.id not in rows[READER].evidence_edges


def test_same_list_with_other_module_edit_retains_fallback():
    pair = small()
    pair.head.files[CHILD] = pair.base.files[CHILD].replace("RED = 1", "RED = 0")
    _, rows = checked(pair)
    assert rows[READER].distance == 2


@pytest.mark.parametrize(
    "path,extra",
    [
        ("ulid/__init__.py", "providers = other"),
        (PACKAGE, "__all__.append(value)"),
        (PACKAGE, "alias = __all__\nmutate(alias)"),
        ("ulid/providers/monotonic.py", "initialize()"),
        (CLIENT, "providers.__all__ = different"),
        ("tests/conftest.py", "def pytest_configure(): patch()"),
    ],
)
def test_unsupported_pinned_setup_preserves_old_witness(path, extra):
    pair = pinned()
    pair.head.files[path] += "\n" + extra + "\n"
    result, rows = checked(pair)
    prior = [READ, CLIENT + "::<module>"]
    if path != CLIENT:
        prior.append("ulid/__init__.py::<module>")
    assert rows[READ].evidence_path == prior
    (edge,) = [e for e in result.edges if e.source == READ and e.target == TARGET]
    assert edge.revision == "before"


def test_reader_edit_still_takes_precedence():
    pair = small()
    pair.head.files[TEST] = pair.head.files[TEST].replace(
        "def test_public():", "def test_public():\n    'Edited reader'"
    )
    report, rows = checked(pair)
    assert rows[READER].evidence_path == [READER]
    assert rows[READER].reason == "Test itself changed"
    assert any(
        e.source == READER and e.target == MODULE and e.revision == "both" for e in report.edges
    )


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_export_list")


def test_replay_protects_prior_evidence_and_both_populations(gate):
    data = gate.replay(reverse=True)
    assert data["unreviewed"] == []
    for scope, proj in data["projections"].items():
        full = scope == "full"
        assert proj["graph"]["retained_edges"] == (680 if full else 649)
        assert len(proj["graph"]["added_edges"]) == 1
        assert proj["graph"]["cleared_warnings"] == []
        for sid in (*BYPASS, *CALLERS):
            assert proj["witnesses"][sid]["before"] == proj["witnesses"][sid]["after"]
        assert proj["unchanged"]["ranks"][READ] == [151, 5]
        assert proj["whole_head"]["ranks"][READ] == ([170, 24] if full else [154, 5])
        assert proj["unchanged"]["uncapped"] == dict(
            tp=5, fp=184, fn=0, tn=0, uncertain_selected=3, uncertain_unselected=0
        )
        for k, delta in proj["unchanged"]["budgets"].items():
            n = int(k)
            old, new = delta["before"], delta["after"]
            complete = proj["whole_head"]["budgets"][k]
            if n < 5:
                assert old == new
            else:
                assert new["picks"] == old["picks"][:4] + [READ] + old["picks"][4:-1]
                assert delta["entered"] == [READ]
                assert delta["displaced"] == [
                    "tests/benchmarks/test_creation.py::test_ulid_new"
                    if n == 5
                    else "tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness"
                ]
                assert not new["missed_affected"]
            assert new["recall"]["value"] == min(5, n) / 5
            assert new["precision"]["value"] == (5 / 8 if n == 10 else 1)
            if full:
                assert complete["before"] == complete["after"]
            else:
                assert complete["after"]["picks"] == new["picks"]
                assert complete["after"]["recall"]["value"] == min(5, n) / 8


def test_drift_in_archived_entry_is_rejected(gate, monkeypatch):
    entry = Path(gate.previous.analyzer.__file__)
    assert entry != Path(gate.analyzer.__file__)
    digest = gate.budget.file_hash
    monkeypatch.setattr(gate.budget, "file_hash", lambda p: "bad" if p == entry else digest(p))
    with pytest.raises(ValueError, match="Archived module fixture entry drift"):
        gate.previous.replay()
    with pytest.raises(ValueError, match="Engine drift: scripts/frozen_v8/module_fixture_analyzer"):
        gate.replay()


def test_drift_in_successor_is_rejected(gate, monkeypatch, tmp_path):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Export list result drift"):
        gate.replay()

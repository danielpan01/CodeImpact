"""Resolve actual calls on both literal module rows of a local pytest fixture."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_api_package.py"
FIRST = CLIENT + "::test_new_returns_ulid_instance"
SECOND = CLIENT + "::test_parse_returns_given_ulid_instance"
BYPASS = CLIENT + "::test_package_has_dunder_all"
EXPORT = "tests/test_providers_package.py::test_package_has_dunder_all"
TARGET = "ulid/api/api.py::Api.new"
DIRECT = "tests/test_bugs.py::test_github_issue_"


def pinned():
    data = json.loads((ROOT / "datasets/real-bound-alias-v1/case.json").read_bytes())
    return AnalysisRequest(**data["inputs"])


def checked(pair):
    report = analyze(pair)
    validate_report(pair, report)
    return report, {r.symbol: r for r in report.recommendations}


def test_each_caller_has_one_invocation_site_per_revision():
    report, rows = checked(pinned())
    for sid, line in [(FIRST, 131), (SECOND, 139), (DIRECT + "452", 49), (DIRECT + "463", 60)]:
        row = rows[sid]
        assert row.evidence_path == [sid, TARGET]
        assert (row.reason, row.path_revision, row.score) == ("Resolved call path", "both", 87)
        (edge,) = [e for e in report.edges if e.id in row.evidence_edges]
        assert (edge.source, edge.kind, edge.target) == (sid, "call", TARGET)
        for sites, end in [(edge.before, 63), (edge.after, 62)]:
            (site,) = sites
            assert (site.location.path, site.location.line, site.location.end_line) == (
                sid.split("::")[0],
                line,
                line,
            )
            loc = site.target_location
            assert (loc.path, loc.line, loc.end_line) == ("ulid/api/api.py", 51, end)
        assert any(e.source == sid and e.kind == "module" for e in report.edges)
    for sid in (BYPASS, EXPORT):
        assert rows[sid].reason.startswith("Conservative")
        assert not any(e.source == sid and e.target == TARGET for e in report.edges)
    assert not any(e.source == CLIENT + "::api" and e.target == TARGET for e in report.edges)
    assert not any("Unresolved call api.new:" in w for w in report.warnings)
    assert any(f"Unresolved call api.parse: {CLIENT}:140" in w for w in report.warnings)


def edit(snapshot, path, old, new):
    assert old in snapshot.files[path]
    snapshot.files[path] = snapshot.files[path].replace(old, new, 1)


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (CLIENT, "import pytest", "import pytest\npytest = other"),
        (CLIENT, "default,\n    monotonic", "default,\n    default"),
        (CLIENT, "    monotonic\n]", "    choose()\n]"),
        (CLIENT, "    monotonic\n]", "    *others\n]"),
        (CLIENT, "scope='module'", "scope='function'"),
        (CLIENT, "scope='module'", "scope='module', autouse=True"),
        (CLIENT, "@pytest.fixture", "@other\n@pytest.fixture"),
        (CLIENT, "return request.param", "return default"),
        (CLIENT, "return request.param", "request = other\n    return request.param"),
        (CLIENT, "def api(request)", "def api(request, other)"),
        (CLIENT, "def api(request)", "def api(request=None)"),
        (
            CLIENT,
            "from ulid.api.api import ALL",
            "from ulid.api.api import ALL\nmonotonic = default",
        ),
        (
            CLIENT,
            "from ulid.api.api import ALL",
            "from ulid.api.api import ALL\ndef setup_function(): mutate()",
        ),
        (
            CLIENT,
            "from ulid.api.api import ALL",
            "from ulid.api.api import ALL\nmonotonic.new = other",
        ),
        (CLIENT, "def test_package_has_dunder_all", "api = other\ndef test_package_has_dunder_all"),
        (
            "tests/conftest.py",
            "import calendar",
            "import calendar\ndef pytest_generate_tests(m): configure(m)",
        ),
        (
            "ulid/api/__init__.py",
            "from . import default",
            "from . import default\nmonotonic = default",
        ),
        ("ulid/api/default.py", "new = API.new", "new = API.parse"),
        ("ulid/api/monotonic.py", "new = API.new", "new = API.new\nnew = other"),
        ("ulid/api/monotonic.py", "providers.MONOTONIC", "providers.DEFAULT"),
        ("ulid/providers/__init__.py", "monotonic.Provider(DEFAULT)", "monotonic.Provider(other)"),
        ("ulid/providers/monotonic.py", "self.default = default", "self.default = choose(default)"),
        ("ulid/api/api.py", "self.provider = provider", "self.new = provider"),
    ],
)
def test_either_unproved_row_or_setup_keeps_conservative_evidence(path, old, new):
    pair = pinned()
    for snap in pair.base, pair.head:
        edit(snap, path, old, new)
    report, rows = checked(pair)
    for sid in FIRST, SECOND:
        assert rows[sid].reason.startswith("Conservative")
        assert not any(e.source == sid and e.target == TARGET for e in report.edges)


@pytest.mark.parametrize("side", ["base", "head"])
def test_method_replacement_is_revision_local(side):
    pair = pinned()
    edit(getattr(pair, side), "ulid/api/monotonic.py", "new = API.new", "new = unknown")
    report, rows = checked(pair)
    for sid, line in ((FIRST, 131), (SECOND, 139)):
        row = rows[sid]
        assert row.evidence_path == [sid, TARGET]
        assert row.path_revision == ("after" if side == "base" else "before")
        (edge,) = [e for e in report.edges if e.id in row.evidence_edges]
        assert [s.location.line for s in edge.before] == ([] if side == "base" else [line])
        assert [s.location.line for s in edge.after] == ([] if side == "head" else [line])


def test_rows_cannot_be_combined_across_revisions():
    pair = pinned()
    edit(pair.base, "ulid/api/default.py", "new = API.new", "new = other")
    edit(pair.head, "ulid/api/monotonic.py", "new = API.new", "new = other")
    report, rows = checked(pair)
    for sid in (FIRST, SECOND):
        assert rows[sid].reason.startswith("Conservative")
        assert not any(e.source == sid and e.target == TARGET for e in report.edges)


@pytest.mark.parametrize(
    "replacement",
    [
        "api = other\n    value = api.new()",
        "value = api.new()\n    api = other",
        "value = api.new(unknown)",
        "value = getattr(api, 'new')()",
        "if ready:\n        value = api.new()",
        "value = api.new()\n    yield value",
    ],
)
def test_one_unproved_test_cannot_borrow_the_other_call(replacement):
    pair = pinned()
    for snap in pair.base, pair.head:
        edit(snap, CLIENT, "value = api.new()", replacement)
    report, rows = checked(pair)
    assert rows[FIRST].evidence_path == [FIRST, TARGET]
    assert rows[SECOND].reason.startswith("Conservative")
    assert not any(e.source == SECOND and e.target == TARGET for e in report.edges)


def test_changed_test_still_wins_and_fixture_switch_is_honored():
    pair = pinned()
    edit(pair.head, CLIENT, "assert instance == value", "assert instance is value")
    report, rows = checked(pair)
    assert rows[SECOND].evidence_path == [SECOND]
    assert any(e.source == SECOND and e.target == TARGET for e in report.edges)
    assert (FIRST, TARGET, "call") not in build_index(pair.base, fixtures=False).edges
    disabled = analyze(pair, fixtures=False)
    assert not any(e.source in (FIRST, SECOND) and e.target == TARGET for e in disabled.edges)
    assert any(e.source == DIRECT + "452" and e.target == TARGET for e in disabled.edges)


CLIENT_COPY = "test_pour.py"
CAPTURE = """from .. import taps
from . import core
station = core.Counter(taps.SOURCE)
serve = station.pour
"""
SMALL = {
    CLIENT_COPY: """import pytest
from kit.front import plain, chilled

@pytest.fixture(scope='module', params=[plain, chilled])
def service(request):
    return request.param

def test_drink(service):
    assert isinstance(service.serve(), str)

def test_name(service):
    assert service.__name__
""",
    "kit/__init__.py": "from .front import plain, chilled\n",
    "kit/front/__init__.py": "from . import plain\nserve = plain.serve\n",
    "kit/front/plain.py": CAPTURE.replace("SOURCE", "MAIN"),
    "kit/front/chilled.py": CAPTURE.replace("SOURCE", "COOL"),
    "kit/front/core.py": """class Counter:
    def __init__(self, tap):
        self.tap = tap
    def pour(self):
        return 'cold'
""",
    "kit/taps/__init__.py": """from . import sink, ice
MAIN = sink.Source()
COOL = ice.Chiller(MAIN)
""",
    "kit/taps/sink.py": "class Source:\n    pass\n",
    "kit/taps/ice.py": """class Chiller:
    def __init__(self, tap):
        self.base = tap
""",
}


def synthetic():
    owner = "kit/front/core.py"
    return AnalysisRequest(
        base={"files": SMALL},
        head={"files": SMALL | {owner: SMALL[owner].replace("'cold'", "'cool'")}},
    )


def test_renamed_module_fixture_and_provider_chain():
    report, rows = checked(synthetic())
    row = rows[CLIENT_COPY + "::test_drink"]
    assert row.evidence_path == [row.symbol, "kit/front/core.py::Counter.pour"]
    assert row.path_revision == "both"
    assert not any(
        e.source == CLIENT_COPY + "::test_name" and e.kind == "call" for e in report.edges
    )


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        ("kit/taps/ice.py", "self.base = tap", "self.base = other"),
        ("kit/front/chilled.py", "station.pour", "station.other"),
        ("kit/front/chilled.py", "serve = station.pour", "leak(station)\nserve = station.pour"),
        ("kit/front/core.py", "class Counter:", "class Counter:\n    __getattribute__ = other"),
        ("kit/front/__init__.py", "serve = plain.serve", "chilled = plain"),
        (CLIENT_COPY, "@pytest.fixture", "def setup_function(): run()\n@pytest.fixture"),
        (CLIENT_COPY, "def test_drink", "@pytest.mark.usefixtures('other')\ndef test_drink"),
        (CLIENT_COPY, "params=[plain, chilled]", "params=[plain, other]"),
        (CLIENT_COPY, "import pytest", "import pytest as different"),
        (CLIENT_COPY, "def test_drink(service)", "def test_drink(service=None)"),
    ],
)
def test_renamed_ambiguous_bindings_have_no_call(path, old, new):
    pair = synthetic()
    for snap in pair.base, pair.head:
        edit(snap, path, old, new)
        assert (
            CLIENT_COPY + "::test_drink",
            "kit/front/core.py::Counter.pour",
            "call",
        ) not in build_index(snap).edges


@pytest.mark.parametrize("path", ["conftest.py", "pytest.py"])
def test_competing_setup_or_module_has_no_witness(path):
    pair = synthetic()
    pair.head.files[path] = "def register(): pass\n"
    row = checked(pair)[1][CLIENT_COPY + "::test_drink"]
    assert row.path_revision == "before"


def test_conflicting_same_name_package_is_rejected_before_resolution():
    pair = synthetic()
    pair.head.files["kit/front/chilled/__init__.py"] = "def register(): pass\n"
    with pytest.raises(ValueError, match="Ambiguous module layout"):
        analyze(pair)


def test_swapping_the_two_rows_preserves_the_resolved_call():
    pair = synthetic()
    edit(pair.head, CLIENT_COPY, "params=[plain, chilled]", "params=[chilled, plain]")
    index = build_index(pair.head)
    assert (CLIENT_COPY + "::test_drink", "kit/front/core.py::Counter.pour", "call") in index.edges


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_module_fixture")


def test_both_projections_preserve_edges_and_rank_every_unchanged_caller(gate):
    result = gate.replay(reverse=True)
    assert result["unreviewed"] == []
    for scope, p in result["projections"].items():
        full = scope == "full"
        assert p["graph"]["retained_edges"] == (678 if full else 647)
        assert len(p["graph"]["added_edges"]) == 2
        for sid in BYPASS, EXPORT, DIRECT + "58":
            proof = p["witnesses"][sid]
            assert proof["before"] == proof["after"]
        for sid in DIRECT + "452", DIRECT + "463":
            proof = p["witnesses"][sid]
            assert proof["before"]["score"] == 82
            assert proof["before"] | {"score": 84} == proof["after"]
        common = p["unchanged"]
        assert common["ranks"][FIRST] == [55, 1]
        assert common["ranks"][SECOND] == [65, 2]
        assert common["uncapped"] == dict(
            tp=5, fp=184, fn=0, tn=0, uncertain_selected=3, uncertain_unselected=0
        )
        for k, delta in common["budgets"].items():
            n = int(k)
            before, after = delta["before"], delta["after"]
            assert after["picks"] == ([FIRST, SECOND] + before["picks"])[:n]
            assert after["affected_picks"] == [FIRST, SECOND, DIRECT + "452", DIRECT + "463"][:n]
            assert after["precision"]["value"] == {1: 1, 3: 1, 5: 1, 10: 4 / 7}[n]
            assert after["recall"]["value"] == min(4, n) / 5
            assert set(after["missed_affected"]) == {
                FIRST,
                SECOND,
                DIRECT + "452",
                DIRECT + "463",
                EXPORT,
            } - set(after["picks"])
            assert len(after["uncertain_picks"]) == {1: 0, 3: 0, 5: 1, 10: 3}[n]
            whole = p["whole_head"]["budgets"][k]
            if full:
                assert whole["before"] == whole["after"]
            else:
                assert whole["after"]["picks"] == ([FIRST, SECOND] + whole["before"]["picks"])[:n]


def test_archive_and_successor_reject_engine_drift(gate, monkeypatch):
    old = gate.previous
    assert old.analyzer.index_package_methods is not gate.analyzer.index_package_methods
    archive = Path(old.package_methods.__file__)
    real = gate.budget.file_hash
    monkeypatch.setattr(gate.budget, "file_hash", lambda p: "bad" if p == archive else real(p))
    with pytest.raises(ValueError, match="Archived package method drift"):
        old.replay()
    with pytest.raises(ValueError, match="Engine drift: scripts/frozen_v8/package_methods"):
        gate.replay()


def test_bad_module_fixture_result_rejected(gate, monkeypatch, tmp_path):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Module fixture result drift"):
        gate.replay()

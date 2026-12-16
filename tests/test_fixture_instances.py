"""Direct calls on objects returned by function-scoped local fixtures."""

import json
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_api_api.py"
OWNER = "ulid/api/api.py"
METHOD = OWNER + "::Api.new"
PREFIX = CLIENT + "::test_api_new_calls_provider_"
OLD = {PREFIX + "timestamp": 62, PREFIX + "randomness": 71}
NEW = PREFIX + "new"


def pinned(full=False):
    pair = AnalysisRequest(
        **json.loads((ROOT / "datasets/real-bound-alias-v1/case.json").read_bytes())["inputs"]
    )
    if not full:
        pair.head.files = pair.base.files | {
            p: text for p, text in pair.head.files.items() if p.startswith("ulid/")
        }
    return pair


@pytest.mark.parametrize("full", [False, True])
def test_real_method_entry_is_separate_from_mock_behavior(full):
    pair = pinned(full)
    report = analyze(pair)
    validate_report(pair, report)
    rows = {r.symbol: r for r in report.recommendations}
    sites = OLD | ({NEW: 64} if full else {})
    for sid, line in sites.items():
        calls = [e for e in report.edges if e.source == sid and e.kind == "call"]
        assert [e.target for e in calls] == [METHOD]
        (edge,) = calls
        assert edge.revision == ("both" if not full else "after" if sid == NEW else "before")
        for which, end in (("before", 63), ("after", 62)):
            evidence = getattr(edge, which)
            if edge.revision not in ("both", which):
                assert not evidence
                continue
            (item,) = evidence
            loc, dst = item.location, item.target_location
            assert (loc.path, loc.line, loc.end_line) == (CLIENT, line, line)
            assert (dst.path, dst.line, dst.end_line) == (OWNER, 51, end)
            assert "mock_api.new" in item.text
        assert any(e.source == sid and e.kind == "module" for e in report.edges)
        if not full:
            assert rows[sid].evidence_edges == [edge.id]
            assert rows[sid].evidence_path == [sid, METHOD]
            assert rows[sid].reason == "Resolved call path"
        elif sid == NEW:
            assert rows[sid].evidence_path == [sid] and rows[sid].score == 90
        else:
            assert sid in report.removed and sid not in rows
    assert any(
        e.source == CLIENT + "::mock_api"
        and e.target == OWNER + "::Api"
        and e.kind == "call"
        and e.revision == "both"
        for e in report.edges
    )
    assert not any("Unresolved call mock_api.new:" in w for w in report.warnings)
    for name in (
        "from_randomness_calls_provider_timestamp",
        "from_timestamp_calls_provider_randomness",
    ):
        sid = CLIENT + "::test_api_" + name
        assert rows[sid].reason == "Conservative module/import dependency"
        assert not any(e.source == sid and e.target == METHOD for e in report.edges)


FILE = "test_meter.py"
SOURCE = "meter.py"
SID = FILE + "::test_read"
TARGET = SOURCE + "::Meter.read"
TESTS = """import pytest
from meter import Meter

@pytest.fixture
def supply():
    return "cell"

@pytest.fixture(scope="function")
def instrument(supply):
    return Meter(supply)

def test_read(instrument):
    instrument.read()

def test_bypass(instrument):
    instrument.source
"""
CLASS = """class Meter:
    def __init__(self, source):
        self.source = source
    def read(self):
        return 1
"""


def small(tests=TESTS, owner=CLASS):
    return AnalysisRequest(
        base={"files": {FILE: tests, SOURCE: owner}},
        head={"files": {FILE: tests, SOURCE: owner.replace("return 1", "return 2")}},
    )


@pytest.mark.parametrize("no_arg", [False, True])
def test_ordinary_renamed_fixture(no_arg):
    pair = small()
    if no_arg:
        pair = small(
            TESTS.replace(
                TESTS[TESTS.index("@pytest.fixture\n") : TESTS.index("def test_read")],
                "@pytest.fixture\ndef instrument():\n    return Meter()\n\n",
            ),
            "class Meter:\n    def read(self):\n        return 1\n",
        )
    report = analyze(pair)
    validate_report(pair, report)
    rows = {r.symbol: r for r in report.recommendations}
    assert rows[SID].evidence_path == [SID, TARGET]
    assert FILE + "::test_bypass" not in rows
    assert (SID, TARGET, "call") in build_index(pair.head).edges
    assert (SID, TARGET, "call") not in build_index(pair.head, fixtures=False).edges
    assert (SID, TARGET, "call") not in build_index(pair.head, fresh_methods=False).edges
    assert not any(e.target == TARGET for e in analyze(pair, fixtures=False).edges)


@pytest.mark.parametrize(
    ("file", "old", "new"),
    [
        (FILE, "import pytest", "import pytest\npytest = other"),
        (FILE, "from meter import Meter", "from meter import Meter\nMeter = replacement"),
        (FILE, "def supply", "def supply(other): return other\n@pytest.fixture\ndef supply"),
        (FILE, 'return "cell"', "return external()"),
        (FILE, "@pytest.fixture\n", "@pytest.fixture(autouse=True)\n"),
        (FILE, "def test_read", "@pytest.mark.parametrize('instrument', [other])\ndef test_read"),
        (FILE, "def test_read", "def setup_function(): patch()\ndef test_read"),
        (
            FILE,
            "def test_read",
            "@pytest.fixture(name='instrument')\ndef other(): pass\ndef test_read",
        ),
        (FILE, "def test_read", "instrument = replacement\ndef test_read"),
        (FILE, "def test_read", "Meter.read = other\ndef test_read"),
        (FILE, 'scope="function"', "scope='session'"),
        (FILE, "return Meter(supply)", "yield Meter(supply)"),
        (FILE, "return Meter(supply)", "patch()\n    return Meter(supply)"),
        (FILE, "test_read(instrument)", "test_read(instrument, extra)"),
        (FILE, "instrument.read()", "instrument = other\n    instrument.read()"),
        (FILE, "instrument.read()", "instrument.read = other\n    instrument.read()"),
        (FILE, "instrument.read()", "instrument.read()\n    instrument = other"),
        (FILE, "instrument.read()", "configure(instrument)\n    instrument.read()"),
        (FILE, "instrument.read()", "if ready: instrument.read()"),
        (FILE, "instrument.read()", "instrument.read()\n    yield"),
        (SOURCE, "self.source = source", "self.read = source"),
        (SOURCE, "self.source = source", "self.source = setup(source)"),
        (SOURCE, "class Meter:", "class Meter(Parent):"),
        (SOURCE, "class Meter:", "class Meter:\n    def __getattribute__(self,k): return other"),
        (SOURCE, "class Meter:", "class Meter:\n    def __new__(cls,*a): return other"),
        (SOURCE, "def read", "@property\n    def read"),
        (SOURCE, "def read", "async def read"),
        (SOURCE, "return ", "yield "),
        (SOURCE, "class Meter:", "initialize()\nclass Meter:"),
    ],
)
def test_incomplete_proof_keeps_module_path(file, old, new):
    pair = small()
    for snap in (pair.base, pair.head):
        assert old in snap.files[file]
        snap.files[file] = snap.files[file].replace(old, new, 1)
    report = analyze(pair)
    assert not any(e.source == SID and e.target == TARGET for e in report.edges)
    row = next(r for r in report.recommendations if r.symbol == SID)
    assert row.reason.startswith("Conservative")


@pytest.mark.parametrize("bad,expected", [("base", "after"), ("head", "before")])
def test_proof_is_local_to_one_revision(bad, expected):
    pair = pinned()
    snap = getattr(pair, bad)
    snap.files["tests/conftest.py"] += "\ndef pytest_generate_tests(meta): replace(meta)\n"
    report = analyze(pair)
    validate_report(pair, report)
    for sid, line in OLD.items():
        r = next(r for r in report.recommendations if r.symbol == sid)
        assert r.evidence_path == [sid, METHOD] and r.path_revision == expected
        (edge,) = [e for e in report.edges if e.id in r.evidence_edges]
        assert [s.location.line for s in edge.before] == ([line] if expected == "before" else [])
        assert [s.location.line for s in edge.after] == ([line] if expected == "after" else [])


@pytest.mark.parametrize(
    "path,extra",
    [
        (CLIENT, "\n@pytest.fixture(name='mock_api')\ndef second(): pass\n"),
        (CLIENT, "\n@pytest.fixture\ndef mock_provider(): pass\n"),
        ("tests/conftest.py", "\n@pytest.fixture\ndef mocker(): pass\n"),
        (OWNER, "\nApi.new = other\n"),
        ("ulid/__init__.py", "\npatch()\n"),
    ],
)
def test_opaque_provider_setup_stays_conservative(path, extra):
    pair = pinned()
    for snap in (pair.base, pair.head):
        snap.files[path] += extra
    report = analyze(pair)
    assert not any(e.source in OLD and e.target == METHOD for e in report.edges)
    assert {r.symbol: r.score for r in report.recommendations if r.symbol in OLD} == dict.fromkeys(
        OLD, 40
    )


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_fixture_instances")


def test_replay_and_budget_changes(gate):
    data = gate.replay(reverse=True)
    assert data["runtime"] == "unmeasured"
    full = data["projections"]["full"]
    assert full["whole_head"]["ranks"][NEW] == [1, 1]
    assert full["witnesses"][NEW]["after"]["score"] == 90
    assert all(d["before"] == d["after"] for d in full["whole_head"]["budgets"].values())
    projection = data["projections"]["production_only"]
    first, second = sorted(OLD)
    view = projection["whole_head"]
    assert view["ranks"][first] == [13, 1] and view["ranks"][second] == [14, 2]
    for sid in OLD:
        row = projection["witnesses"][sid]
        assert (row["before"]["score"], row["after"]["score"]) == (40, 86)
        assert row["before"]["kind"] == "conservative" and row["after"]["kind"] == "resolved"
    for k, delta in view["budgets"].items():
        assert delta["after"]["picks"] == ([first, second] + delta["before"]["picks"])[: int(k)]
        assert delta["displaced"] == delta["before"]["picks"][-2:]
    ten = view["budgets"]["10"]
    assert ten["before"]["missed_affected"] == [first, second]
    assert ten["after"]["missed_affected"] == []
    assert ten["after"]["precision"]["value"] == 8 / 9
    assert ten["after"]["uncertain_picks"] == ["tests/benchmarks/test_creation.py::test_ulid_new"]
    assert ten["displaced"] == [
        "tests/benchmarks/test_creation.py::test_uuid_v4_new",
        CLIENT + "::test_all_defined_expected_methods",
    ]
    for case, count, score in ((full, 3, 87), (projection, 2, 86)):
        assert len(case["graph"]["added_edges"]) == count
        for sid in gate.exports.CALLERS:
            row = case["witnesses"][sid]
            assert row["after"] == row["before"] | {"score": score}
        assert all(row["before"] == row["after"] for row in case["unchanged"]["budgets"].values())


def test_receiver_receipt_drift(gate, tmp_path, monkeypatch):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Receipt drift"):
        gate.replay()


def test_historical_gates_use_original_entry(gate, monkeypatch):
    archive = Path(gate.audit.analyzer.__file__)
    assert gate.audit.analyzer is gate.equality.analyzer
    assert archive != Path(gate.analyzer.__file__)
    digest = gate.equality.file_hash
    monkeypatch.setattr(
        gate.equality, "file_hash", lambda path: "corrupt" if path == archive else digest(path)
    )
    with pytest.raises(ValueError, match="Archived equality entry drift"):
        gate.audit.replay()
    with pytest.raises(ValueError, match="Archived equality entry drift"):
        gate.replay()

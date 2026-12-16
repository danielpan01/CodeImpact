"""A package exposes a method saved from one initialized, ordinary instance."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
BUGS = "tests/test_bugs.py"
PREFIX = BUGS + "::test_github_issue_"
TARGET = "ulid/api/api.py::Api.new"
BASE = "ulid/api/"


def pinned():
    data = json.loads((ROOT / "datasets/real-bound-alias-v1/case.json").read_bytes())
    return AnalysisRequest(**data["inputs"])


def checked(request):
    report = analyze(request)
    validate_report(request, report)
    return report, {row.symbol: row for row in report.recommendations}


def test_deepcopy_argument_and_direct_call_are_independent_witnesses():
    report, rows = checked(pinned())
    for issue, line in (("452", 49), ("463", 60)):
        sid = PREFIX + issue
        row = rows[sid]
        assert row.evidence_path == [sid, TARGET]
        assert (row.reason, row.path_revision, row.score) == ("Resolved call path", "both", 87)
        (edge,) = [e for e in report.edges if e.id in row.evidence_edges]
        assert (edge.source, edge.kind, edge.target) == (sid, "call", TARGET)
        for sites, end in ((edge.before, 63), (edge.after, 62)):
            (site,) = sites
            assert (site.location.path, site.location.line, site.location.end_line) == (
                BUGS,
                line,
                line,
            )
            target = site.target_location
            assert (target.path, target.line, target.end_line) == ("ulid/api/api.py", 51, end)
        assert any(e.source == sid and e.kind == "module" for e in report.edges)
    assert any("Unresolved call copy.deepcopy:" in w for w in report.warnings)
    assert not any("Unresolved call api.new: tests/test_bugs.py:" in w for w in report.warnings)
    for sid, score in (
        (PREFIX + "58", 40),
        (PREFIX + "61", 40),
        ("tests/test_api_package.py::test_package_has_dunder_all", 40),
        ("tests/test_providers_package.py::test_package_has_dunder_all", 50),
    ):
        assert rows[sid].score == score and rows[sid].reason.startswith("Conservative")
        assert not any(e.source == sid and e.target == TARGET for e in report.edges)
    assert rows[PREFIX + "58"].evidence_path == [
        PREFIX + "58",
        BUGS + "::<module>",
        "ulid/__init__.py::<module>",
    ]


@pytest.mark.parametrize(
    ("path", "before", "after"),
    [
        (BUGS, "from ulid import api", "from ulid import api\napi = other"),
        (BUGS, "import copy", "import copy\ncopy = other"),
        (BUGS, "result = copy", "api = other\n    result = copy"),
        (BUGS, "assert result is not None", "assert result is not None\n    api = other"),
        (BUGS, "def test_github_issue_452():", "def test_github_issue_452(api):"),
        (BUGS, "def test_github_issue_452():", "@decorate\ndef test_github_issue_452():"),
        ("ulid/__init__.py", "create = default.create", "api = other"),
        (BASE + "__init__.py", "new = default.new", "new = default.new\nnew = other"),
        (BASE + "__init__.py", "new = default.new", "new = getattr(default, 'new')"),
        (BASE + "default.py", "new = API.new", "API.new = other\nnew = API.new"),
        (BASE + "default.py", "new = API.new", "new = API.new\nleak(API)"),
        (BASE + "default.py", "api.Api(providers.DEFAULT)", "api.Api(choose())"),
        (BASE + "api.py", "self.provider = provider", "self.new = provider"),
        (BASE + "api.py", "self.provider = provider", "self.different = provider"),
        (BASE + "api.py", "class Api:", "class Api:\n    __getattribute__ = hook"),
        (BASE + "api.py", "def new(self)", "@staticmethod\n    def new(self)"),
        ("ulid/providers/__init__.py", "DEFAULT = default.Provider()", "DEFAULT = choose()"),
        (
            "ulid/providers/default.py",
            "class Provider(base.Provider):",
            "class Provider(base.Provider):\n    __new__ = replace",
        ),
        ("ulid/providers/time/__init__.py", "import sys", "import sys\nactivate()"),
        ("tests/conftest.py", "import calendar", "import calendar\nactivate()"),
    ],
)
def test_incomplete_real_binding_keeps_fallback(path, before, after):
    pair = pinned()
    for snapshot in pair.base, pair.head:
        assert before in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(before, after)
    report, rows = checked(pair)
    assert rows[PREFIX + "452"].reason.startswith("Conservative")
    assert not any(e.source == PREFIX + "452" and e.target == TARGET for e in report.edges)


CLIENT = "test_drink.py"
SOURCE = CLIENT + "::test_drink"
DEST = "kit/front/core.py::Press.pour"
MODULES = {
    CLIENT: """from kit import front

def test_drink():
    value = front.serve()
    assert value is not None

def test_read():
    value = front.decode('water')
    assert value
""",
    "kit/__init__.py": "from .front import counter\n",
    "kit/front/__init__.py": """from . import counter
serve = counter.brew
decode = counter.decode
""",
    "kit/front/counter.py": """from .. import ingredients
from . import core
machine = core.Press(ingredients.WATER)
brew = machine.pour
decode = machine.decode
""",
    "kit/front/core.py": """class Press:
    def __init__(self, input):
        self.input = input
    def pour(self):
        return 'old'
    def decode(self, text):
        return text
""",
    "kit/ingredients/__init__.py": "from . import plain\nWATER = plain.Tap()\n",
    "kit/ingredients/plain.py": "class Tap:\n    pass\n",
}


def synthetic():
    owner = "kit/front/core.py"
    head = MODULES | {owner: MODULES[owner].replace("'old'", "'new'")}
    return AnalysisRequest(base={"files": MODULES}, head={"files": head})


@pytest.mark.parametrize("revision", ["before", "after", "both"])
def test_renamed_package_captures_method_in_each_revision(revision):
    pair = synthetic()
    if revision != "both":
        other = pair.base if revision == "after" else pair.head
        other.files["kit/front/__init__.py"] += "serve = unknown\n"
    report, rows = checked(pair)
    assert rows[SOURCE].evidence_path == [SOURCE, DEST]
    assert rows[SOURCE].path_revision == revision
    (edge,) = [e for e in report.edges if e.id in rows[SOURCE].evidence_edges]
    assert [s.location.line for s in edge.before] == ([] if revision == "after" else [4])
    assert [s.location.line for s in edge.after] == ([] if revision == "before" else [4])
    assert not any(e.source == CLIENT + "::test_read" and e.target == DEST for e in report.edges)


@pytest.mark.parametrize(
    ("path", "extra"),
    [
        ("kit/__init__.py", "front = counter"),
        ("kit/front/__init__.py", "from .other import serve"),
        ("kit/front/counter.py", "brew = machine.decode"),
        ("kit/front/counter.py", "publish(machine)"),
        ("kit/front/core.py", "Press.pour = replacement"),
        ("kit/ingredients/__init__.py", "WATER = other"),
        ("kit/ingredients/plain.py", "initialize()"),
        ("conftest.py", "def pytest_configure(): mutate()"),
        ("copy.py", "activate()"),
        (CLIENT, "front.serve = other"),
    ],
)
def test_unproved_setup_preserves_independent_module_evidence(path, extra):
    pair = synthetic()
    for snap in pair.base, pair.head:
        snap.files[path] = snap.files.get(path, "") + extra + "\n"
    pair.head.files["kit/__init__.py"] += "version = 2\n"
    report, rows = checked(pair)
    assert rows[SOURCE].reason.startswith("Conservative")
    assert not any(e.source == SOURCE and e.target == DEST for e in report.edges)


def test_direct_change_keeps_precedence():
    pair = synthetic()
    pair.head.files[CLIENT] = pair.head.files[CLIENT].replace("is not None", "!= 0")
    report, rows = checked(pair)
    assert rows[SOURCE].evidence_path == [SOURCE]
    assert any(e.source == SOURCE and e.target == DEST for e in report.edges)


def test_root_cannot_replace_child_with_same_named_module():
    pair = synthetic()
    for snapshot in pair.base, pair.head:
        for path in ("kit/__init__.py", "kit/front/__init__.py"):
            snapshot.files[path] = snapshot.files[path].replace("counter", "front")
        snapshot.files["kit/front/front.py"] = snapshot.files.pop("kit/front/counter.py")
    report, _ = checked(pair)
    assert not any(e.source == SOURCE and e.target == DEST for e in report.edges)


def test_replacing_the_export_only_in_head_does_not_erase_the_original_witness():
    pair = pinned()
    pair.head.files[BASE + "__init__.py"] += "\nnew = other\n"
    report, rows = checked(pair)
    for issue in ("452", "463"):
        row = rows[PREFIX + issue]
        assert row.path_revision == "before" and row.evidence_path[-1] == TARGET
        (edge,) = [e for e in report.edges if e.id in row.evidence_edges]
        assert edge.before and not edge.after


@pytest.fixture
def gate(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.evaluate_package_method")


def test_candidate_pins_both_views_and_retains_all_old_graph_edges(gate):
    data = gate.replay(reverse=True)
    for scope, result in data["projections"].items():
        full = scope == "full"
        assert result["graph"]["retained_edges"] == (676 if full else 645)
        assert len(result["graph"]["added_edges"]) == 2
        common = result["unchanged"]
        assert common["ranks"] == {
            PREFIX + "452": [107, 1],
            PREFIX + "463": [108, 2],
            PREFIX + "58": [109, 109],
        }
        assert common["uncapped"] == dict(
            tp=5, fp=184, tn=0, fn=0, uncertain_selected=3, uncertain_unselected=0
        )
        for k, delta in common["budgets"].items():
            n = int(k)
            before, after = delta["before"], delta["after"]
            callers = [PREFIX + "452", PREFIX + "463"][:n]
            assert after["picks"] == (callers + before["picks"])[:n]
            assert after["affected_picks"] == callers
            assert after["recall"]["value"] == len(callers) / 5
            assert after["precision"]["value"] == {1: 1, 3: 1, 5: 0.5, 10: 2 / 7}[n]
            assert set(after["missed_affected"]) == set(before["missed_affected"]) - set(callers)
            whole = result["whole_head"]["budgets"][k]
            if full:
                assert whole["before"] == whole["after"]
            else:
                assert whole["after"]["picks"] == (callers + whole["before"]["picks"])[:n]
        old = result["witnesses"][gate.BYPASS]
        assert old["before"] == old["after"]


def test_reject_archived_entry_drift(gate, monkeypatch):
    path = Path(gate.original.analyzer.__file__)
    assert path != gate.budget.ROOT / "src/codeimpact/analyzer.py"
    digest = gate.budget.file_hash
    monkeypatch.setattr(gate.budget, "file_hash", lambda p: "bad" if p == path else digest(p))
    with pytest.raises(ValueError, match="Engine drift: scripts/frozen_v8/bound_alias_analyzer"):
        gate.original.replay()
    with pytest.raises(ValueError, match="Engine drift: scripts/frozen_v8/bound_alias_analyzer"):
        gate.replay()


def test_reject_successor_drift(gate, monkeypatch, tmp_path):
    (tmp_path / "successor.json").write_text("{}")
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Package method result drift"):
        gate.replay()

"""Positive and falsifying controls for the conditional, nested pytest driver."""

import json
from collections import Counter
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

DATA = Path(__file__).resolve().parents[1] / "datasets" / "semantic-flow-v1"
SETTINGS = """[testenv]
deps =
    pytest
    pytest-xdist
    flaky
commands =
    pytest -v
"""
SETUP = """from setuptools import setup
setup(name="maps", packages=["maps"], install_requires=["pytest", "pytest-metadata"],
      entry_points={"pytest11": ["mapping = maps.tracker"]})
"""
TRACKER = """class Worker:
    pass

class Capture:
    def __init__(self, config):
        self.source = config
        self.sample = 1

def pytest_addoption(parser):
    group = parser.getgroup('roads')
    group.addoption('--count-roads', default=False, action='store_true')

def pytest_configure(config):
    if not config.option.count_roads:
        return
    if hasattr(config, 'workerinput'):
        Agent = Worker
    else:
        Agent = Capture
    meter = Agent(config)
    config.pluginmanager.register(meter)
"""
CONF = """import pytest
pytest_plugins = 'pytester'

@pytest.fixture(params=[0, 2])
def lanes(request):
    return request.param

@pytest.fixture
def map_it(lanes, testdir):
    def record(flags=['--count-roads', '-n=%d' % lanes]):
        testdir.runpytest(*flags)
    return record

@pytest.fixture
def warmed(map_it):
    return map_it()
"""
TEST = """import pytest
def test_route(map_it, lanes):
    if lanes < 1:
        pytest.skip('needs traffic')
    map_it()
"""
SID = "qa/test_cities.py::test_route"
FILES = {
    "setup.py": SETUP,
    "maps/__init__.py": "",
    "maps/tracker.py": TRACKER,
    "qa/test_cities.py": TEST,
    "qa/conftest.py": CONF,
}


@pytest.fixture(autouse=True)
def repository(monkeypatch):
    monkeypatch.syspath_prepend(str(DATA.parents[1]))


def result(*, files=None, base=None, settings=SETTINGS, scenario="pytest-json-v1"):
    from scripts import lifecycle_driver as driver

    old = {**FILES, **(files or {})}
    new = {**old, "maps/tracker.py": old["maps/tracker.py"].replace("sample = 1", "sample = 2")}
    pair = AnalysisRequest(base={"files": {**old, **(base or {})}}, head={"files": new})
    return driver.inspect(
        pair,
        analyze(pair),
        {side: {"tox.ini": settings} for side in ("base", "head")},
        scenario=scenario,
    )


def test_controller_and_rows():
    row = result()[SID]
    assert row["action"] == "add"
    assert row["contract"] == "pytest-json-v1"
    for name in ("before", "after"):
        proof = row[name]
        assert proof["target"] == "maps/tracker.py::Capture.__init__"
        assert proof["route"] == "closure"
        assert proof["rows"][0]["status"] == "skipped"
        assert proof["rows"][1]["argv"] == ["--count-roads", "-n=2"]
        assert proof["steps"][0]["symbol"] == SID
        assert proof["steps"][-1]["symbol"] == proof["target"]
        assert proof["steps"][-1]["site"] == ["maps/tracker.py", 7, 7]
        assert all(s["detail"] for s in proof["steps"])


def test_source_only_keeps_request_separate_from_delivery():
    row = result(scenario=None)[SID]
    assert row["action"] == "retain"
    assert row["requests"]["base"][1]["argv"] == ["--count-roads", "-n=2"]
    assert "scenario" in row["reason"]
    assert "after" not in row


def test_setup_invocation_and_direct_testdir():
    tests = """def test_nested(warmed):
    pass

def test_direct(testdir):
    testdir.runpytest('--count-roads')

def test_idle(map_it):
    pass

def test_override(map_it):
    map_it(flags=[])
"""
    rows = result(files={"qa/test_cities.py": tests})
    groups = {
        s.split("::")[1]: r["after"]["route"] for s, r in rows.items() if r["action"] == "add"
    }
    assert groups == {"test_nested": "setup", "test_direct": "direct"}
    assert "disabled" in rows["qa/test_cities.py::test_override"]["reason"]


def test_renamed_and_moved_inputs():
    from scripts import lifecycle_driver as driver

    files = {
        k.replace("qa/", "deep/qa/"): v.replace("Capture", "RoadCounter")
        .replace("map_it", "count")
        .replace("record", "store")
        for k, v in FILES.items()
    }
    files["maps/tracker.py"] = "# new comment\n" + files["maps/tracker.py"]
    pair = AnalysisRequest(
        base={"files": files},
        head={
            "files": dict(
                reversed([(k, v.replace("sample = 1", "sample = 2")) for k, v in files.items()])
            )
        },
    )
    row = driver.inspect(pair, analyze(pair), {s: {"tox.ini": SETTINGS} for s in ("base", "head")})[
        "deep/" + SID
    ]
    assert row["action"] == "add"
    assert row["before"]["target"].endswith("::RoadCounter.__init__")


@pytest.mark.parametrize(
    ("path", "old", "replacement"),
    [
        ("qa/test_cities.py", "map_it()", "pass"),
        ("qa/test_cities.py", "map_it()", "return\n    map_it()"),
        ("qa/test_cities.py", "map_it()", "map_it = other\n    map_it()"),
        ("qa/test_cities.py", "map_it()", "map_it(flags=unknown)"),
        ("qa/test_cities.py", "map_it()", "map_it(['--count-roads', '-p', 'no:mapping'])"),
        ("qa/test_cities.py", "map_it()", "raise RuntimeError\n    map_it()"),
        ("qa/test_cities.py", "map_it()", "if flag:\n        map_it()"),
        ("qa/test_cities.py", "map_it()", "map_it()\n    yield"),
        ("qa/test_cities.py", "def test", "@pytest.mark.skip\ndef test"),
        ("qa/test_cities.py", "def test", "def testdir(): pass\ndef test"),
        ("qa/conftest.py", "return record", "return other"),
        ("qa/conftest.py", "return record", "record = broken\n    return record"),
        ("qa/conftest.py", "return record", "testdir.runpytest = broken\n    return record"),
        ("qa/conftest.py", "return record", "raise Exception()\n    return record"),
        ("qa/conftest.py", "'pytester'", "'another'"),
        ("qa/conftest.py", "0, 2", "0"),
        ("qa/conftest.py", "return request.param", "return False"),
        ("qa/conftest.py", "def map_it(lanes, testdir)", "def map_it(lanes, testdir, map_it)"),
        ("qa/conftest.py", "def warmed(map_it)", "def testdir(map_it)"),
        ("qa/conftest.py", "def warmed(map_it)", "def map_it(map_it)"),
        ("qa/conftest.py", "testdir.runpytest", "raise Exception()\n        testdir.runpytest"),
        ("qa/conftest.py", "testdir.runpytest", "yield testdir.runpytest"),
        ("qa/conftest.py", "testdir.runpytest", "testdir.runpytest_subprocess"),
        ("maps/tracker.py", "if not config", "if config"),
        ("maps/tracker.py", "workerinput", "other"),
        ("maps/tracker.py", "class Capture:", "class Capture(dynamic):"),
        ("maps/tracker.py", "self.source", "raise Exception()\n        self.source"),
        ("maps/tracker.py", "self.source", "self.__dict__"),
        (
            "maps/tracker.py",
            "def __init__",
            "def __setattr__(self, key, value): pass\n    def __init__",
        ),
        ("maps/tracker.py", "self.source = config", "self.source = risky()"),
        ("maps/tracker.py", "Agent = Capture", "Agent = Worker"),
        ("maps/tracker.py", "meter = Agent", "Agent = Worker\n    meter = Agent"),
        ("maps/tracker.py", "meter = Agent", "return\n    meter = Agent"),
        ("maps/tracker.py", "def pytest_addoption", "Capture = Worker\ndef pytest_addoption"),
        ("maps/tracker.py", "store_true", "store_false"),
        ("maps/tracker.py", "--count-roads", "--another"),
        (
            "maps/tracker.py",
            "def pytest_configure",
            "def pytest_cmdline_main(config): return 0\ndef pytest_configure",
        ),
        ("setup.py", "maps.tracker", "maps.another"),
        ("setup.py", "pytest11", "not_registered"),
        ("setup.py", "pytest-metadata", "pytest<7"),
    ],
)
def test_one_sided_failure_never_crosses_driver(path, old, replacement):
    assert old in FILES[path]
    rows = result(base={path: FILES[path].replace(old, replacement)})
    assert all(r["action"] != "add" for r in rows.values())


def test_driver_limits_and_environment():
    for settings in (
        "",
        SETTINGS + "    -p no:mapping\n",
        SETTINGS.replace("pytest-xdist", "other"),
    ):
        assert all(r["action"] != "add" for r in result(settings=settings).values())
    assert all(r["action"] != "add" for r in result(scenario="newer").values())
    files = {"qa/conftest.py": CONF.replace("[0, 2]", repr(list(range(100))))}
    assert all(r["action"] != "add" for r in result(files=files).values())


def test_tampered_or_unavailable_driver(tmp_path, monkeypatch):
    from scripts import lifecycle_driver as driver

    pins = tmp_path / "pins.json"
    monkeypatch.setattr(driver, "RECORD", pins)
    for payload in (None, b"{}", b"x" * 80000):
        if payload:
            pins.write_bytes(payload)
        row = result()[SID]
        assert row["action"] == "retain"
        assert "contract" in row["reason"]


def test_sem_collection_first_controller_assignment():
    from scripts import lifecycle_driver as driver

    source = json.loads((DATA / "screen/sem_collection.json").read_text())
    old = json.loads((DATA / "fresh-first.json").read_text())["cases"]["sem_collection"]
    request = AnalysisRequest.model_validate(source["inputs"])
    rows = driver.inspect(request, analyze(request), source["review_data"])
    ledger = json.loads((driver.RECORD.parent / "requests.json").read_text())
    assert set(rows) == set(ledger)
    recovered = {sid: r for sid, r in rows.items() if r["action"] == "add"}
    for sid, r in rows.items():
        if sid not in recovered:
            assert ledger[sid] == r
            continue
        for side, revision in (("before", "base"), ("after", "head")):
            assert ledger[sid][revision]["rows"] == r[side]["rows"]
            assert ledger[sid][revision]["request"] == [
                p["site"] for p in r[side]["steps"] if p["kind"] == "invoke"
            ]
    assert set(recovered) == {
        sid for sid, label in old["labels"].items() if label == "affected"
    } - set(old["orders"]["combined"])
    assert Counter(r["before"]["route"] for r in recovered.values()) == {
        "closure": 25,
        "direct": 8,
        "setup": 5,
    }
    for r in recovered.values():
        assert r["before"]["edit"] == "boundary"
        assert r["after"]["edit"] == "inserted"
        for side in ("before", "after"):
            assert r[side]["steps"][-1]["site"] == ["pytest_jsonreport/plugin.py", 123, 123]
            assert r[side]["steps"][-1]["kind"] == "operation"
            assert r[side]["target"].endswith("::JSONReport.__init__")
    for sid, label in old["labels"].items():
        if label == "unaffected":
            assert rows[sid]["action"] == "retain"
            assert "disabled" in rows[sid]["reason"]
    test_path = "tests/test_jsonreport.py::"
    rows75 = rows[test_path + "test_bug_75"]["after"]["rows"]
    assert [r["status"] for r in rows75] == ["skipped", "enabled", "enabled"]
    assert [r["argv"][-1] for r in rows75[1:]] == ["-n=1", "-n=4"]
    assert rows[test_path + "test_create_no_report"]["after"]["rows"][0]["file_disabled"]


@pytest.mark.parametrize(
    ("key", "source"),
    [
        ("qa/test_cities.py", TEST + "    pytest = object()\n"),
        (
            "qa/test_cities.py",
            "def test_route(testdir):\n"
            "    testdir.makeconftest('def pytest_configure(config): pass')\n"
            "    testdir.runpytest('--count-roads')\n",
        ),
        ("qa/test_cities.py", TEST.replace("map_it()", "map_it()\n    yield")),
        ("qa/conftest.py", CONF.replace("record(flags=", "record(testdir=None, flags=")),
        (
            "qa/conftest.py",
            CONF.replace("testdir.runpytest", "testdir = None\n        testdir.runpytest"),
        ),
        (
            "qa/conftest.py",
            CONF.replace("testdir.runpytest", "flags.clear()\n        testdir.runpytest"),
        ),
        ("qa/conftest.py", CONF.replace("map_it(lanes", "map_it(lanes, lanes")),
        ("maps/tracker.py", TRACKER.replace("self, config", "self, self")),
        (
            "maps/tracker.py",
            TRACKER.replace(
                "def pytest_configure", "pytest_plugins = 'unregistered'\ndef pytest_configure"
            ),
        ),
        (
            "maps/tracker.py",
            TRACKER.replace(
                "def pytest_configure",
                "def pytest_load_initial_conftests(): pass\ndef pytest_configure",
            ),
        ),
    ],
)
def test_uncertain_startup_or_binding(key, source):
    assert source != FILES[key]
    assert all(r["action"] != "add" for r in result(files={key: source}).values())


@pytest.mark.parametrize(
    ("constraint", "active"),
    [
        ("pytest>=6.1", True),
        ("pytest>=7.4.4", True),
        ("pytest>=7.4.5", False),
        ("pytest==7.4.4", True),
        ("pytest==7.4.3", False),
        ("pytest<7", False),
        ("pytest>=5; python_version>'3.9'", False),
    ],
)
def test_pinned_runner_satisfies_only_supported_requirements(constraint, active):
    declaration = SETUP.replace('"pytest"', f'"{constraint}"')
    records = result(files={"setup.py": declaration})
    assert (records[SID]["action"] == "add") == active


@pytest.mark.parametrize(
    "prefix",
    [
        "raise RuntimeError()\n",
        "setup = lambda **kw: None\n",
        "import os\nos.environ['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'\n",
    ],
)
def test_installation_declarations_cannot_bypass_an_earlier_failure(prefix):
    assert result(files={"setup.py": prefix + SETUP})[SID]["action"] == "retain"


def test_runtime_environment_override_is_unverified():
    config = SETTINGS + "\n[testenv:py310]\nsetenv = PYTEST_DISABLE_PLUGIN_AUTOLOAD=1\n"
    assert result(settings=config)[SID]["action"] == "retain"

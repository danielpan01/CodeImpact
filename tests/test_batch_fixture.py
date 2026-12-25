"""A fixture and a stored receiver are distinct from a call on that receiver."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest, Snapshot

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_task.py"
SID = CLIENT + "::TestJobs.test_run"
SOURCE = {
    CLIENT: """import pytest
from work import Worker as Runner
from work import Options, Consumer

class TestJobs:
    @pytest.fixture
    def job(instance):
        opts = Options(debug=True)
        item = Runner()
        return Consumer(opts, item)

    def test_run(instance, job):
        job.run()
""",
    "work.py": """class Worker:
    def __init__(this, mode=None):
        this.mode = mode

class Options:
    def __init__(this, debug=False):
        this.log = debug

class Consumer:
    def __init__(this, choices, worker):
        this.options = choices
        this.service = worker
        this.output = choices.log
    def run(this):
        this.service.do()
""",
}


@pytest.fixture
def resolve(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import batch_fixture

    return batch_fixture.resolve


def test_construction_sites_both_snapshots(resolve):
    capture = ROOT / "datasets/package-dispatch-v1/screen/pkg_cucco.json"
    pair = AnalysisRequest.model_validate(json.loads(capture.read_bytes())["inputs"])
    prefix = "tests/test_batch.py::TestConfig."
    for snapshot in (pair.base, pair.head):
        route = resolve(snapshot, prefix + "test_process_file")
        assert route["fixture"] == prefix + "batch"
        assert route["parameter"] == "batch"
        assert route["fixture_site"] == ["tests/test_batch.py", 62, 67]
        assert route["batch"] == "cucco/batch.py::Batch"
        assert route["receiver"] == "cucco/cucco.py::Cucco"
        assert route["config"] == "cucco/config.py::Config"
        assert route["attribute"] == "_cucco"
        assert route["config_attribute"] == "_config"
        assert route["logger_attribute"] == "_logger"
        assert route["logger_source"] == "logger"
        assert route["receiver_construction"] == ["tests/test_batch.py", 65, 65]
        assert route["batch_construction"] == ["tests/test_batch.py", 67, 67]
        assert route["storage"] == ["cucco/batch.py", 71, 71]
        assert route["bindings"]["receiver"]["import"] == ["tests/test_batch.py", 23, 23]
        assert route["bindings"]["receiver"]["formal"] == "cucco"
        assert json.loads(json.dumps(route)) == route
        for test in (
            "files_generator",
            "lines_generator",
            "process_files",
            "watch",
            "watch_recursive",
        ):
            assert resolve(snapshot, prefix + "test_" + test)["fixture"] == route["fixture"]


def test_renamed_binding_and_reordered_sources(resolve):
    route = resolve(Snapshot(files=SOURCE), SID)
    assert route["fixture"] == CLIENT + "::TestJobs.job"
    assert route["parameter"] == "job"
    assert route["batch"] == "work.py::Consumer"
    assert route["receiver"] == "work.py::Worker"
    assert route["attribute"] == "service"
    assert route["config_attribute"] == "options"
    assert route["logger_attribute"] == "output"
    assert route["logger_source"] == "log"
    assert route["bindings"]["receiver"]["formal"] == "worker"
    assert route == resolve(Snapshot(files=dict(reversed(SOURCE.items()))), SID)


@pytest.mark.parametrize(
    "old,new",
    [
        ("import pytest", "import pytest as p"),
        ("import pytest", "import pytest\npytest = fake"),
        ("import pytest", "import pytest\npytest.fixture = other"),
        ("import pytest", "import pytest\npytest_plugins = ['other']"),
        ("class TestJobs:", "class TestJobs(Base):"),
        ("class TestJobs:", "@wrap\nclass TestJobs:"),
        ("@pytest.fixture", "@pytest.fixture(name='other')"),
        ("@pytest.fixture", "pytest = something\n    @pytest.fixture"),
        ("@pytest.fixture", "def job(instance): pass\n    @pytest.fixture"),
        ("def job(instance):", "def job(instance, extra):"),
        ("opts = Options", "Runner = Other\n        opts = Options"),
        ("opts = Options", "Runner = Options"),
        ("debug=True", "unexpected=True"),
        ("item = Runner()", "item = Runner(opts)"),
        ("item = Runner()", "item = Runner()\n        item = Other()"),
        ("Consumer(opts, item)", "Consumer(item, opts)"),
        ("Consumer(opts, item)", "Consumer(opts, item, 1)"),
        ("Consumer(opts, item)", "Consumer(opts, choose(item))"),
        ("instance, job", "instance, other"),
        ("    def test_run", "    @pytest.mark.parametrize('job', [fake])\n    def test_run"),
        ("job.run()", "job = fake\n        job.run()"),
        ("job.run()", "job.service = fake"),
        ("job.run()", "setattr(job, 'service', fake)"),
        ("job.run()", "job.__dict__.update(service=fake)"),
        ("job.run()", "job.run()\n\nRunner = Other"),
        ("job.run()", "job.run()\n\nTestJobs.job = alternate"),
        ("job.run()", "job.run()\n\nConsumer.run = patched"),
        ("job.run()", "job.__init__(opts, another)"),
        ("job.run()", "job.run()\n\nimport work\nwork.Worker = Other"),
        ("job.run()", "job.run()\n\n@pytest.fixture(autouse=True)\ndef other(): pass"),
        ("job.run()", "job.run()\n\n@pytest.fixture(name='job')\ndef other(): pass"),
        ("job.run()", "job.run()\n\nother = pytest\nother.fixture = spoofed"),
        ("class Worker:", "class Worker(metaclass=Proxy):"),
        ("class Worker:", "object = Other\nclass Worker(object):"),
        ("mode=None", "mode"),
        ("class Consumer:", "class Consumer(object):\n    def __new__(cls): pass"),
        ("this, choices, worker", "this, choices"),
        ("this.service = worker", "this.service = choices"),
        ("this.service = worker", "worker = Other()\n        this.service = worker"),
        ("this.service = worker", "this.service = worker\n        this.service = other"),
        ("this.service.do()", "this.service = other"),
        ("this.service.do()", "self = this\n        self.service = other"),
        ("this.service.do()", "this.service.do()\n\ndef replace(self): self.service = other"),
        ("this.service.do()", "this.service.do()\n\nimport work\nwork.Consumer = Other"),
        ("this.log = debug", "this.log = debug\n        del this.log"),
        ("this.service.do()", "del this.service"),
        ("this.service.do()", "setattr(this, 'service', other)"),
        ("this.service.do()", "this.service.do()\n    def __getattribute__(this, name): pass"),
        ("this.service.do()", "this.service.do()\n    @property\n    def service(this): pass"),
        ("this.service.do()", "this.service.do()\n\nWorker = fake"),
    ],
)
def test_incomplete_bindings_are_not_evidence(resolve, old, new):
    assert sum(source.count(old) for source in SOURCE.values()) == 1
    files = {path: source.replace(old, new) for path, source in SOURCE.items()}
    assert resolve(Snapshot(files=files), SID) == {}


@pytest.mark.parametrize(
    "path", ["tests/conftest.py", "pytest.py", "pytest/__init__.py", "work/__init__.py"]
)
def test_competing_namespace_or_fixture(resolve, path):
    assert resolve(Snapshot(files={**SOURCE, path: ""}), SID) == {}


def test_alternate_module_write_and_work_limits(resolve):
    for peer in (
        "import work\nwork.Consumer.run = other",
        "import work\nwork.Worker = other",
        "def overwrite(self): self.service = other",
        "invalid(",
        "x = 0\n" * 5500,
        "#" * 150_000,
    ):
        assert resolve(Snapshot(files={**SOURCE, "tests/test_peer.py": peer}), SID) == {}


def test_independent_formatter_fixture_has_no_stored_worker_route(resolve):
    root = ROOT / "datasets/module-scope-v1"
    pair = AnalysisRequest.model_validate(
        json.loads((root / "screen/scope_color.json").read_bytes())["inputs"]
    )
    inherited = json.loads((root / "fresh-first.json").read_bytes())["cases"]["scope_color"]
    controls = [
        sid for sid in inherited["orders"]["combined"] if inherited["labels"][sid] == "unaffected"
    ]
    assert len(controls) == 13
    for snapshot in (pair.base, pair.head):
        for sid in controls + [
            "colorlog/tests/test_colorlog.py::TestLevelFormatter.test_level_formatter"
        ]:
            assert resolve(snapshot, sid) == {}

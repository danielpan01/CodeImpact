"""Cross the fixture, two lazy streams and the edited loop in each revision."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
CLIENT = "tests/test_batch.py::TestConfig."
DIRECT = CLIENT + "test_process_file"
MANY = DIRECT + "s"
TARGET = "cucco/cucco.py::Cucco.normalize"

pytestmark = pytest.mark.filterwarnings("ignore:invalid escape sequence:SyntaxWarning")


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import batch_engine

    return batch_engine


@pytest.fixture
def record():
    return json.loads((ROOT / "datasets/package-dispatch-v1/screen/pkg_cucco.json").read_bytes())


def run(api, record, **options):
    pair = AnalysisRequest.model_validate(record["inputs"])
    engine = api.Experiment(capture=record)
    engine.analyze(pair, **options)
    return engine


def test_end_to_end(api, record):
    engine = run(api, record)
    engine.validate()
    assert list(engine.added) == [DIRECT, MANY]
    assert engine.orders["combined"] == engine.parent.orders["combined"] + [DIRECT, MANY]
    assert engine.orders["batch"] == engine.parent.parent.orders["combined"] + [DIRECT, MANY]
    for sid in (DIRECT, MANY):
        rec = next(r for r in engine.report.recommendations if r.symbol == sid)
        assert rec.path_revision == "both" and rec.evidence_path[-1] == TARGET
        assert rec.distance == (2 if sid == DIRECT else 3)
        for side, span in [("before", [131, 131]), ("after", [131, 134])]:
            row = engine.ledger[sid][side]
            assert row["loop"]["operation"][1:] == span
            assert row["loop"]["first_rule"] == "replace_punctuation"
            assert row["fixture"]["fixture"] == CLIENT + "batch"
            assert row["pipeline"]["file"]["line"] == 1
    for name in ["test_watch", "test_watch_recursive"]:
        assert "callback" in engine.ledger[CLIENT + name]["reason"]
        assert CLIENT + name not in engine.orders["combined"]
    for name in ["test_files_generator", "test_lines_generator"]:
        assert CLIENT + name not in engine.orders["combined"]
    engine.ledger[MANY]["after"]["pipeline"]["file"]["line"] = 2
    with pytest.raises(ValueError):
        engine.validate()


def test_missing_side_and_disabled(api, record):
    record["review_data"]["base"] = {}
    assert not run(api, record).added
    assert not run(api, record, fixtures=False).added
    plain = api.Experiment()
    plain.analyze(AnalysisRequest.model_validate(record["inputs"]))
    assert not plain.added


@pytest.mark.parametrize("name,count", [("persian", 5), ("image", 3), ("color", 0)])
def test_preserve_package(api, name, count):
    case = json.loads((ROOT / f"datasets/module-scope-v1/screen/scope_{name}.json").read_bytes())
    engine = api.Experiment(signatures=case.get("fixture_signatures"))
    engine.analyze(AnalysisRequest.model_validate(case["inputs"]))
    engine.validate()
    assert not engine.added
    assert len(engine.parent.added) == count
    assert engine.orders["combined"] == engine.parent.orders["combined"]
    assert engine.orders["batch"] == engine.parent.parent.orders["combined"]
    if name == "color":
        assert len(engine.parent.formatter) == 14 and len(engine.orders["combined"]) == 16
    if name == "image":
        ledger = engine.parent.registry
        assert "skipped" in ledger["tests/test_types.py::TestFileType.test_guess_jxl"]["reason"]
        assert (
            "earlier" in ledger["tests/test_filetype.py::TestFileType.test_guess_buffer"]["reason"]
        )


def test_batch_is_isolated_and_exclusions_cannot_be_reintroduced(api):
    prior = {"scope": ["z"], "package": ["z", "a"]}
    result = api.order(prior, {"a", "b"}, {"b", "x"})
    assert result == {"batch": ["z", "a"], "combined": ["z", "a"]}
    assert prior["scope"] == ["z"]


@pytest.mark.parametrize(
    "path,old,new",
    [
        (
            "tests/test_batch.py",
            "class TestConfig",
            "def truncate(x=open(BATCH_PATH+'/batch_one_line','w')): pass\nclass TestConfig",
        ),
        ("tests/test_batch.py", "test_process_file(self,", "test_process_file(BATCH_PATH,"),
        (
            "tests/test_batch.py",
            "Config(debug=True, verbose=True)",
            "Config(debug=True, verbose=True, logger='bad')",
        ),
        ("cucco/batch.py", "self._logger = config.logger", "self._logger = config.debug"),
        ("cucco/config.py", "self.verbose =", "self.quiet ="),
        (
            "cucco/__init__.py",
            "__version__ =",
            "open('tests/files/batch/batch_one_line','w')\n__version__ =",
        ),
        (
            "tests/test_batch.py",
            "class TestConfig",
            "from pytest import fixture as fx\n@fx(autouse=True)\n"
            "def empty(): open(BATCH_PATH+'/batch_one_line','w')\nclass TestConfig",
        ),
        (
            "cucco/batch.py",
            "class Batch(",
            "class Extra:\n    stream=open('tests/files/batch/batch_one_line','w')\nclass Batch(",
        ),
    ],
)
def test_input_or_invocation_cannot_be_assumed(api, record, path, old, new):
    from codeimpact.analyzer import analyze
    from scripts import batch_paths

    pair = AnalysisRequest.model_validate(record["inputs"])
    inputs = batch_paths.authenticate(pair, record)
    for snapshot in (pair.base, pair.head):
        assert old in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(old, new)
    _, proof = api.decide(pair, analyze(pair), inputs)
    assert DIRECT not in proof


def test_pipeline_tracks_bindings_across_identifier_changes(api, record):
    """Reuse the same authenticated data in a renamed, synthetic source pair."""
    from codeimpact.analyzer import analyze
    from scripts import batch_paths

    pair = AnalysisRequest.model_validate(record["inputs"])
    inputs = batch_paths.authenticate(pair, record)
    replacements = [
        ("TestConfig", "TestWorker"),
        ("Batch", "Processor"),
        ("Cucco", "Cleaner"),
        ("_cucco", "_service"),
        ("normalize(", "transform("),
        ("lines_generator", "read_rows"),
        ("files_generator", "list_inputs"),
        ("._process_file(", ".handle("),
        ("def _process_file(", "def handle("),
        (".process_files(", ".scan("),
        ("def process_files(", "def scan("),
    ]
    for snapshot in (pair.base, pair.head):
        for path, text in snapshot.files.items():
            for old, new in replacements:
                text = text.replace(old, new)
            snapshot.files[path] = text
    ledger, proof = api.decide(pair, analyze(pair), inputs)
    assert set(proof) == {sid.replace("TestConfig", "TestWorker") for sid in (DIRECT, MANY)}
    for sid in proof:
        for side in ("before", "after"):
            calls = ledger[sid][side]["pipeline"]["calls"]
            assert calls[-2]["target"] == "cucco/batch.py::Processor.handle"
            assert calls[-1]["target"] == "cucco/cucco.py::Cleaner.transform"

"""Group A teaches a separate setup path through a policy-options constructor."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return [
        import_module("scripts." + name)
        for name in (
            "transfer_setup_controls",
            "policy_transfer",
            "transfer_sources",
        )
    ]


def test_direct_options(study):
    examples, candidate, _ = study
    pair, _ = examples.examples()["simple"]
    engine = candidate.Experiment()
    report = engine.analyze(pair)
    validate_report(pair, report, indexer=engine.build_index)
    assert report.recommendations[0].evidence_path == [
        examples.TEST,
        "kit/config.py::Fast.__init__",
        "kit/config.py::Options.__init__",
    ]


def test_group_a_first_assignment(study):
    _, candidate, sources = study
    _, _, pair, _, _ = next(sources.inputs("a", {"policy": "test-files-v3"}))
    from scripts import transfer_replay as replay

    metadata = replay.driver_metadata(
        sources.budget.read(sources.DATA / "group-a", "aiohttp_methods.json")
    )
    for side in ("base", "head"):
        incomplete = candidate.Experiment(metadata | {side: {}})
        incomplete.analyze(pair)
        assert len(incomplete.setup) == 2
    engine = candidate.Experiment(metadata)
    report = engine.analyze(pair)
    validate_report(pair, report, indexer=engine.build_index)
    assert "tests/test_retry_options.py::test_exponential_retry" in {
        r.symbol for r in report.recommendations
    }
    assert len(engine.setup) == 6
    assert all(r.score == 72 for r in report.recommendations if r.symbol in engine.setup)


def test_setup_requires_all_bindings_on_both_sides(study):
    examples, candidate, _ = study
    for key, (pair, _) in examples.examples().items():
        for slices in ("a", "b"):
            engine = candidate.Experiment(slices=slices)
            engine.analyze(pair)
            assert bool(engine.setup) is (slices == "a" and key == "simple"), key


def test_unknown_driver_and_opaque_initialization(study):
    examples, candidate, _ = study
    for extra in ("async ", "def setup_function(): raise ValueError()\n", "@opaque\n"):
        pair, _ = examples.examples()["simple"]
        path = examples.TEST.split("::")[0]
        pair.head.files[path] = pair.head.files[path].replace(
            "def test_policy", extra + "def test_policy"
        )
        engine = candidate.Experiment()
        engine.analyze(pair)
        assert not engine.setup

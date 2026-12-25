"""Regression and fail-closed checks for the offline projection."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import package_engine

    return package_engine


def load(name):
    d = json.loads((ROOT / f"datasets/module-scope-v1/screen/scope_{name}.json").read_bytes())
    return AnalysisRequest.model_validate(d["inputs"]), d.get("fixture_signatures", {})


@pytest.mark.parametrize(
    "name,arm,expected",
    [
        ("persian", "exports", 5),
        ("image", "registry", 3),
        ("color", "formatter", 0),
    ],
)
def test_projection_and_independent_validation(api, name, arm, expected):
    pair, signatures = load(name)
    run = api.Experiment(signatures=signatures)
    report = run.analyze(pair, policy="test-files-v3")
    run.validate()
    assert run.orders[arm] == run.orders["combined"]
    prior = run.parent.orders["combined"]
    assert prior == run.orders[arm][: len(prior)]
    assert len(run.added) == expected
    assert all(run.orders[a] == prior for a in {"exports", "registry", "formatter"} - {arm})
    if expected:
        for sid in run.added:
            rec = next(r for r in report.recommendations if r.symbol == sid)
            assert rec.path_revision == "both" and rec.evidence_path[-1] in report.changed
            assert rec.distance >= (3 if name == "image" else 1)
        next(iter(run.added.values()))["after"]["hops"][0]["call"][1] += 1
        with pytest.raises(ValueError):
            run.validate()
    else:
        assert len(run.formatter) == 14


def test_disabled_and_deletion(api):
    pair, _ = load("persian")
    run = api.Experiment()
    run.analyze(pair, reexports=False)
    assert not run.added
    run.validate()
    pair.head.files["persian/persian.py"] = ""
    run.analyze(pair)
    run.validate()
    assert not run.added

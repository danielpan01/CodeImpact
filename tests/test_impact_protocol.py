from copy import deepcopy
from pathlib import Path

import pytest


@pytest.fixture
def protocol(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import evaluate_http_dispatch as evaluator

    return evaluator


def test_candidate_manifest_invalidation(protocol, monkeypatch):
    frozen = protocol.impact_protocol
    frozen.frozen(protocol.FREEZE)
    old = frozen.manifest()
    monkeypatch.setattr(
        frozen, "manifest", lambda: old | {"settings": old["settings"] | {"fixtures": False}}
    )
    with pytest.raises(ValueError, match="freeze drift"):
        frozen.frozen(protocol.FREEZE)


def test_raw_resource_decision(protocol):
    costs = protocol.costs

    def sample():
        return [dict(ns=100, peak=1) for _ in range(10)]

    data = {k: dict(samples={a: sample() for a in costs.ARMS}) for k in costs.LIMITS}
    for name, cap in costs.LIMITS.items():
        trial = deepcopy(data)
        combined = trial[name]["samples"]["combined"]
        for row in combined:
            row.update(ns=100 + cap, peak=1 + 12 * 2**20)
        assert costs.assess(trial)[name]["passed"]
        combined[0]["peak"] += 1
        assert not costs.assess(trial)[name]["passed"]
        for row in combined:
            row.update(ns=101 + cap, peak=1)
        assert not costs.assess(trial)[name]["passed"]
        combined.pop()
        with pytest.raises(ValueError, match="trial"):
            costs.assess(trial)

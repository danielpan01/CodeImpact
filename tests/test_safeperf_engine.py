"""Equivalence and independent validation for request-local proof preparation."""

from itertools import islice
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def implementation(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import safeperf_engine

    return safeperf_engine


@pytest.mark.parametrize("cold", [True, False])
@pytest.mark.parametrize("index", [0, 1])
def test_engine_equals_frozen_signature(implementation, cold, index):
    from scripts import lifecycle_engine
    from scripts.benchmark_scope import workloads
    from scripts.lifecycle_inputs import signature

    _, pair, settings, metadata = next(islice(workloads(), index, index + 1))
    original = lifecycle_engine.Experiment(metadata, cold=cold)
    original.analyze(pair, **settings)
    experiment = implementation.Experiment(metadata, cold=cold)
    experiment.analyze(pair, **settings)
    assert signature(experiment) == signature(original)
    experiment.validate()
    dispatch = implementation.scope(experiment.parent).parent.parent.parent
    assert dispatch.optimized is True
    dispatch.proof.clear()
    dispatch.parent.parent.proof.clear()
    with pytest.raises(ValueError):
        experiment.validate()


@pytest.mark.parametrize(
    "text,eligible",
    [
        ("from library import AsyncRetrier\nimport asyncio", True),
        ("import functools\nfrom library import retry", True),
        ("# K\npass", True),
        ("# unrelated module\npass", False),
    ],
)
def test_only_impossible_ascii_clients_filtered(implementation, text, eligible):
    assert implementation.possible_client(text) is eligible


def test_independent_eligibility_rechecks_source_and_caps(implementation):
    from scripts import async_dispatch
    from scripts.benchmark_scope import workloads

    _, pair, opts, meta = next(islice(workloads(), 1, 2))
    reference = async_dispatch.Experiment(meta, version=(3, 10))
    report = reference.parent.analyze(pair, **opts)
    filtered = implementation.clients(pair, report)
    assert 0 < len(filtered.recommendations) < len(report.recommendations)
    assert async_dispatch.bilateral(pair, report, reference.version) == async_dispatch.bilateral(
        pair, filtered, reference.version
    )
    too_many = report.model_copy(update={"recommendations": report.recommendations * 101})
    assert implementation.clients(pair, too_many) is too_many
    files = pair.head.files.copy()
    for path in files:
        files[path] = "pass\n"
    changed = AnalysisRequest.model_validate({"base": pair.base, "head": {"files": files}})
    assert not implementation.clients(changed, report).recommendations


@pytest.mark.parametrize("extra", ["import sys", "from functools import partial", "len = 0"])
def test_specialized_clients_use_frozen_scope_checks(implementation, extra):
    from scripts import lifecycle_engine
    from scripts.benchmark_scope import workloads
    from scripts.lifecycle_inputs import signature

    _, pair, opts, metadata = next(workloads())
    path = "test/test_aioretry.py"
    fast = implementation.Experiment(metadata)
    fast.analyze(pair, **opts)
    pair.head.files[path] += "\n" + extra + "\n"
    fast.analyze(pair, **opts)
    slow = lifecycle_engine.Experiment(metadata)
    slow.analyze(pair, **opts)
    assert signature(fast) == signature(slow)
    assert not implementation.scope(fast.parent).parent.parent.parent.optimized

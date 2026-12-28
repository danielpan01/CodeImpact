"""Fresh workers, cache invalidation and comparisons against the complete ancestry."""

from pathlib import Path

import pytest


@pytest.fixture
def runtime(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import meridian_runtime

    return meridian_runtime


def test_nonidentical_client_sources(runtime):
    from codeimpact.models import AnalysisRequest

    files = {
        "tests/test_runner.py": "a=1",
        "pkg/async_retrier.py": "a=2",
        "pkg/constants.py": "c=1",
    }

    def admissible(changes):
        return runtime.common(
            AnalysisRequest(base={"files": files}, head={"files": files | changes}), "pkg"
        )

    assert admissible({"pkg/constants.py": "c=2"})
    assert not admissible({"tests/test_runner.py": "a=2"})
    assert not admissible({"tests/conftest.py": ""})
    assert not admissible({"pkg/other.py": "run()"})


def test_balanced_schedule(runtime):
    from scripts import benchmark_meridian as bench
    from scripts import benchmark_prism

    warmup, *rows = bench.schedule()
    assert bench.REFERENCES == (*benchmark_prism.REFERENCES, "prism")
    assert len(warmup) == 18
    assert len(rows) == 36
    assert rows[18:] == [r[::-1] for r in rows[:18]]
    for position in zip(*rows, strict=True):
        assert {position.count(k) for k in warmup} == {2}
    assert bench.time_pass(120, 100, 20)
    assert not bench.time_pass(120000001, 100000000, 20)


def test_optimized_and_frozen_calls_are_identical(runtime):
    from codeimpact import analyzer
    from scripts import async_dispatch, benchmark_scope, cell_validation

    opts, _ = benchmark_scope.settings()
    _, _, pair, _, _ = next(cell_validation.fresh(opts))
    report = analyzer.analyze(pair, **opts)
    for version in ((3, 9), (3, 10)):
        result = runtime.paths(pair, report, version)
        assert result is not None and result == async_dispatch.bilateral(pair, report, version)
        assert any(result)
        pair.base.files["tests/conftest.py"] += "\n# changed\n"
        assert runtime.paths(pair, report, version) is None
        pair.base.files["tests/conftest.py"] = pair.head.files["tests/conftest.py"]

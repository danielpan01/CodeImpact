from pathlib import Path

import pytest


@pytest.fixture
def bench(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import benchmark_safe_runner

    return benchmark_safe_runner


def example(b):
    counter = iter(range(1, 2000))

    def new(arm, i, row):
        return dict(ns=1000000, peak=1024, rotation=i, position=row.index(arm), pid=next(counter))

    warm, *timed = enumerate(b.schedule())
    return {
        name: dict(
            warmup={a: new(a, *warm) for a in b.ARMS},
            hashes=dict.fromkeys(b.ARMS),
            samples={a: [new(a, i, r) for i, r in timed] for a in b.ARMS},
        )
        for name in b.LIMITS
    }


def test_balanced_inclusive_limits_and_each_reference(bench):
    assert len(bench.ARMS) == 14
    assert len(bench.schedule()) == 29
    for a in bench.ARMS:
        assert sorted(r.index(a) for r in bench.schedule()[1:]) == sorted([*range(14)] * 2)
    data = example(bench)
    for key, limit in bench.LIMITS.items():
        for r in data[key]["samples"]["combined"]:
            r.update(ns=10000 * (100 + limit), peak=1024 + 12 * 2**20)
    assert all(r["passed"] for r in bench.assess(data).values())
    for case in data.values():
        for r in case["samples"]["lifecycle"]:
            r["ns"] -= 1
    assert not any(r["passed"] for r in bench.assess(data).values())


def test_incomplete_or_duplicate_trial(bench):
    data = example(bench)
    c = next(iter(data.values()))
    c["samples"]["combined"][0]["pid"] = c["warmup"]["combined"]["pid"]
    with pytest.raises(ValueError):
        bench.assess(data)

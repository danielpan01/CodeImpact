"""Incomplete or non-equivalent trials never pass."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import benchmark_compass as bench  # noqa: E402


def test_gates_remain_inclusive():
    row = {"ns": 100, "peak": 200}
    assert bench.gate(row, {"ns": 120, "peak": 200 + 12 * 2**20}, 20) == dict(
        time=True, memory=True, percent=20.0, extra_mib=12
    )
    assert not bench.gate(row, {"ns": 121, "peak": 200}, 20)["time"]
    assert not bench.gate(row, {"ns": 119, "peak": 201 + 12 * 2**20}, 20)["memory"]


def test_cold_equivalence():
    rows = [{"pid": i, "hash": "a", "ns": 4, "peak": 3, "cpu_ns": 2} for i in range(3)]
    bench.stats(rows)
    for bad in [rows[:1], rows + [rows[0]], rows[:-1] + [rows[-1] | dict(hash="b")]]:
        with pytest.raises(ValueError):
            bench.stats(bad)


def test_bad_measurements():
    with pytest.raises(ValueError):
        bench.stats([dict(pid=i, ns=0, peak=-1, hash="a") for i in range(1, 4)])

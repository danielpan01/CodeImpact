"""Diagnostic measurements cannot authorize release or hide a failed cold or warm pass."""

import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import benchmark_relay as bench  # noqa: E402


def sample():
    times = dict.fromkeys(bench.PHASES, 10)
    return dict(
        cpu=times.copy(),
        wall=times.copy(),
        peak=100,
        verified_peak=110,
        bytes=250,
        signature="a" * 64,
        verdicts={},
        counters={},
    )


def ledger():
    for i, (cid, arm) in enumerate(bench.schedule(), 1):
        yield dict(
            case=cid,
            arm=arm,
            pid=i,
            inputs=bench.PINS[cid],
            load=[0.1, 1.0],
            processors=8,
            program=bench.program(),
            cold=sample(),
            warm=sample(),
        )


def test_diagnostic_only():
    summary = bench.analyze(list(ledger()))
    assert summary["diagnostic"] is True and summary["passed"] is False
    assert set(summary["workloads"]) == set(bench.PINS)
    assert len(bench.PINS) == 5


@pytest.mark.parametrize(
    "mutation",
    [
        {"signature": "b" * 64},
        {"verified_peak": 99},
        {"cpu": {}},
        {"peak": False},
        {"wall": {"study": 1}},
        {"bytes": 0},
        {"verdicts": {"refused": 1}},
    ],
)
def test_corrupt_observation(mutation):
    rows = list(ledger())
    rows[1]["warm"].update(mutation)
    with pytest.raises(ValueError):
        bench.analyze(rows)


def test_incomplete_or_reordered():
    rows = list(ledger())
    for corrupted in (rows[:-1], rows[::-1], rows + [rows[1]]):
        with pytest.raises(ValueError):
            bench.analyze(corrupted)
    for mutation in (
        {"pid": 2},
        {"inputs": "bad"},
        {"program": "bad"},
        {"load": [float("nan"), 0.0]},
    ):
        with pytest.raises(ValueError):
            bench.analyze([rows[0] | mutation, *rows[1:]])


def test_exercise_both_paths():
    files = {"test_b.py": "def test_x(): assert value()\ndef value(): return 1\n"}
    given = dict(
        tests=["test_b.py::test_x"],
        direct=[],
        parent=[],
        evidence={},
        protected=[],
        withdrawn=[],
        settings={"base": None, "head": None},
    )
    data = [files, {"test_b.py": files["test_b.py"].replace("1", "2")}, given]
    prior = deepcopy(data)
    a = bench.trial(data, "ordinary")
    b = bench.trial(data, "relay")
    assert data == prior and a["signature"] == b["signature"]
    assert a["bytes"] == b["bytes"] > 0
    assert b["verified_peak"] >= b["peak"] > 0

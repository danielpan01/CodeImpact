"""Post-study performance audit. Never replace a phase or a timing sample."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import benchmark_relay_rotation as rotation


def test_refuse_crowded_host_before_reservation(monkeypatch, tmp_path):
    monkeypatch.setattr(rotation.os, "getloadavg", lambda: (9, 9, 9))
    monkeypatch.setattr(rotation.os, "cpu_count", lambda: 16)
    with pytest.raises(ValueError, match="Busy host"):
        rotation.run(tmp_path)
    assert not list(tmp_path.iterdir())


@pytest.fixture
def rotation_references(monkeypatch):
    """Keep the timing reader runnable before the ignored milestone 94 report is built."""
    bench = rotation.bench
    history = json.loads(bench.checked(bench.ROOT, bench.HISTORY, bench.PINS[bench.HISTORY]))[
        "cases"
    ]
    # Only these queue hashes come from the generated study. Check them against
    # the full pinned report when available. Traitlets was outside that study.
    queues = {
        "aioretry_policy": "87ce2033c76d697a79e800af562ba975d5e9dca130d8d2b4bdb7e733ed8cf0df",
        "riprova_timeout": "fc0b6aec696fea26aa9338205d3f408d22f5857291009183225c2fdaf82cc139",
        "traitlets": None,
    }
    references = {
        cid: dict(
            input_sha256=history[cid]["input_sha256"],
            shipped=history[cid]["hashes"]["shipped"],
            meridian=history[cid]["hashes"]["combined"],
            queue=queues[cid],
        )
        for cid in bench.LIMITS
    }
    if (bench.ROOT / bench.STUDY).exists():
        assert bench.expected() == references
    monkeypatch.setattr(bench, "expected", lambda: references)


def test_verified_schedule_cannot_hide_crowding(rotation_references):
    # Use the old short schedule solely to exercise the timing reader.
    records = [
        json.loads(row)
        for row in (rotation.bench.ROOT / "datasets/compass-v1/diagnostic.jsonl")
        .read_bytes()
        .splitlines()
    ]
    assert not rotation.assess(records, diagnostic=True)["qualified"]
    with pytest.raises(ValueError):
        rotation.assess(records, diagnostic=False)
    with pytest.raises(ValueError):
        rotation.assess(records[:-1], diagnostic=True)
    records[0]["hash"] = "0" * 64
    with pytest.raises(ValueError):
        rotation.assess(records, diagnostic=True)


def test_full_schedule_rejects_one_crowded_sample(rotation_references):
    path = rotation.bench.ROOT / "datasets/relay-v1/rotation/attempt-1.jsonl"
    rows = [r for line in path.read_bytes().splitlines() for r in json.loads(line)["payload"]]
    # Vary only load in memory to distinguish eligibility from speed and RSS.
    quiet = [r | {"load": [0, 0]} for r in rows]
    assert rotation.assess(quiet)["qualified"]
    quiet[-1]["load"][1] = quiet[-1]["processors"]
    result = rotation.assess(quiet)
    assert not result["qualified"]
    assert not result["passed"]


def test_rotation_binds_implementation_and_schedule():
    contract = rotation.policy()
    assert contract["operation"] == "scripts.relay_runtime.study"
    assert len(contract["schedule"]) == 37
    assert contract["schedule"][0] == list(rotation.compass.ARMS)
    assert contract["schedule"][-1] == list(reversed(contract["schedule"][18]))

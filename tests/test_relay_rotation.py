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


def test_verified_schedule_cannot_hide_crowding():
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


def test_rotation_binds_implementation_and_schedule():
    contract = rotation.policy()
    assert contract["operation"] == "scripts.relay_runtime.study"
    assert len(contract["schedule"]) == 37
    assert contract["schedule"][0] == list(rotation.compass.ARMS)
    assert contract["schedule"][-1] == list(reversed(contract["schedule"][18]))

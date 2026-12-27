"""The development diagnostic must include verification and retain no analyzed source."""

import json
from pathlib import Path

import pytest


@pytest.fixture
def profile(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import profile_atlas

    return profile_atlas


def example():
    files = {
        "store.py": "def find(): return 40\n",
        "test_store.py": "from store import find\ndef test_client(): find()\n# secret-cookie\n",
    }
    return dict(
        request=dict(
            base=dict(files=files), head=dict(files=files | {"store.py": "def find(): return 42\n"})
        ),
        opts={},
        metadata=None,
        extra={},
    )


def test_complete_profile_is_source_free_and_validated(profile, monkeypatch):
    calls = []
    verify = profile.atlas_engine.verify

    def observed(*args, **kwargs):
        calls.append(True)
        return verify(*args, **kwargs)

    monkeypatch.setattr(profile.atlas_engine, "verify", observed)
    rec = profile.worker(example(), cold=True)
    assert len(calls) == 2
    assert "secret-cookie" not in json.dumps(rec)
    assert rec["stamp"]["parent"]["report"]
    assert rec["stamp"]["atlas"]
    assert rec["bytes"] > 0
    plain = rec["plain"]
    assert set(plain["wall_ns"]) == {"legacy", "projection", "verification", "serialization"}
    assert all(v > 0 for v in plain["wall_ns"].values())
    assert plain["peak_bytes"]["verification"] >= plain["peak_bytes"]["projection"]
    stats = rec["profiled"]["costs"]
    assert stats["parse_and_build_ast"]["calls"] > 0
    assert stats["graph"]["calls"] > 0
    assert stats["verification"]["calls"] > 0


def test_drift_during_profiling_is_not_silently_accepted(profile, monkeypatch):
    serial = iter(["a", "b"])
    monkeypatch.setattr(profile.bench, "signature", lambda _: next(serial))
    with pytest.raises(ValueError, match="Instrumented"):
        profile.worker(example(), cold=False)


def test_comparison_rejects_historical_and_prepared_drift(profile):
    row = {"stamp": {"atlas": "new", "parent": {"report": "original"}}}
    profile.compare(row, row, row["stamp"]["parent"])
    with pytest.raises(ValueError, match="Historical"):
        profile.compare(row, row, {"report": "other"})
    with pytest.raises(ValueError, match="Prepared"):
        profile.compare(row, dict(row, stamp={}), row["stamp"]["parent"])


def test_scope_is_development_only(profile):
    assert set(profile.ACTIVE) == {"safe_register", "safe_encode", "life_feed", "life_fields"}
    assert set(profile.WORKLOADS) == {"riprova_timeout", "aioretry_policy"}

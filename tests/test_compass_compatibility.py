"""The PR 188 compatibility replay leaves the original experiment intact."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import compass_fresh as fresh  # noqa: E402
from scripts import evaluate_proof_obligations as proof  # noqa: E402


def test_only_proof_method_changed():
    raw = (proof.DATA / "pre-31216-receipt.json").read_bytes()
    assert fresh.sha(raw) == "193136992b0bd74ac9cb6e63c5f87b1080a28196099383f3e97a9e6fdb63ec98"
    original = json.loads(raw)
    original["program"]["method"] = proof.program()["method"]
    assert original == json.loads((proof.DATA / "receipt.json").read_bytes())


def test_original_freeze_preserved_and_replay_fails_closed():
    frozen = (fresh.DATA / "freeze.json").read_bytes()
    observed = (fresh.DATA / "receipt.json").read_bytes()
    assert fresh.sha(frozen) == "18b3d7f3a8755cc9ded4731b579b196148d1fb1e6ab1f4eccf5154ed79b0c87e"
    assert fresh.sha(observed) == "74a42a2374354674fa516d36eae8ff3d9d57757a9e6186aaff613fbd302bbdbd"
    state = json.loads(frozen)
    edits = json.loads((fresh.DATA / "replay-31216.json").read_bytes())
    assert set(edits) == {
        "scripts/compass_fresh.py",
        "scripts/metaclass_avoid_check_machine.py",
        "datasets/proof-obligations-v1/receipt.json",
    }
    assert edits == fresh.pin(fresh.ROOT, edits)
    state["files"].update(edits)
    fresh.check_replay(frozen, state)
    for altered in (
        state | {"seed": 73},
        state | {"files": state["files"] | {"scripts/compass_live.py": "0" * 64}},
        json.loads(frozen),
    ):
        with pytest.raises(ValueError):
            fresh.check_replay(frozen, altered)
    with pytest.raises(ValueError):
        fresh.check_replay(frozen + b" ", state)

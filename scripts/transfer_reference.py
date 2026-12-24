"""Read-only reference captures shared within one offline case."""

import hashlib
import json

from codeimpact import analyzer
from codeimpact.real_evaluate import canonical_hash, require
from scripts import async_dispatch, policy_validation, retry_policy
from scripts import evaluate_fixed_budget as budget
from scripts.evaluate_fixture_instances import capture

ROOT = budget.ROOT
DATA = ROOT / "datasets/policy-transfer-v1"
REFERENCES = ("shipped", "async", "policy")
VERSION = (3, 10)
PINS = {
    "references.json": "8d4b042f5747ce17637e1df7a95b4cec56a288f135cf1d9a5279806a6ea3133e",
    "PROTOCOL.md": "4a41d2741b1a5f921ea2961de6b691884df9adaff9712f79d21554e31621f198",
    "RELEASE.md": "ddb5348587833a9f7f4f48221070288b970085cb1972daa87fb52d70a08c1461",
}


def serialize(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def checked(root, name, digest):
    path = budget.safe_file(root, name)
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"Pin drift {name}")
    return data


def settings():
    for name, sha in PINS.items():
        checked(DATA, name, sha)
    lock = budget.read(DATA, "references.json")
    for name, sha in lock["sources"].items():
        checked(ROOT, name, sha)
    for key, row in lock["receipts"].items():
        path = DATA.parent / (key + "-v1")
        checked(path, "first-result.json", row["sha256"])
        checked(path, "freeze.json", row["freeze_sha256"])
    require(
        lock["settings"] == policy_validation.settings()
        and list(VERSION) == lock["model"]
        and canonical_hash(lock["sources"]) == lock["digest"],
        "Baseline settings or implementation changed",
    )
    return lock["settings"], lock["digest"]


def reference(arm, metadata):
    if arm == "shipped":
        return analyzer
    module = {"async": async_dispatch, "policy": retry_policy}[arm]
    return module.Experiment(metadata, version=VERSION)


def stable_bytes(report):
    data = report.model_dump(mode="json")
    del data["stats"]["elapsed_ms"]
    return serialize(data)


class References:
    """A single comparison owns its references. Never cache a successor or skip validation."""

    def __init__(self, *, reuse=True):
        self.rows = {}
        self.reuse = reuse

    def get(self, arm, pair, opts, metadata, implementation):
        key = canonical_hash(
            [arm, implementation, pair.model_dump(mode="json"), opts, metadata, VERSION]
        )
        if key not in self.rows:
            engine = reference(arm, metadata)
            result = engine, *capture(engine, pair, opts)
            if not self.reuse:
                return result
            self.rows[key] = result
        return self.rows[key]

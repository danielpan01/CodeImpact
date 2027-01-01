"""Read the original materializations through the recorded compatibility contract."""

import json
import sys
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts import compass_fresh as old
from scripts import evaluate_compass as compass
from scripts import evaluate_proof_obligations as obligations
from scripts.scope_study import checked

ROOT = Path(__file__).resolve().parents[1]
COMPASS_RECEIPT = "74a42a2374354674fa516d36eae8ff3d9d57757a9e6186aaff613fbd302bbdbd"


def observations(frozen, order):
    original = json.loads(checked(old.DATA, "receipt.json", COMPASS_RECEIPT))
    names = {cid + ".json" for cid in order}
    require(original["freeze"] == old.sha(frozen), "Detached Compass receipt")
    require(
        len(names) == len(order) == 12
        and set(original["first"]) == names == {p.name for p in old.FIRST.iterdir()},
        "Incomplete first observations",
    )
    for name, sha in original["first"].items():
        checked(old.FIRST, name, sha)
    checked(compass.OUT, "fresh.json", original["scores"])


def verify():
    state = old.manifest()
    frozen = (old.DATA / "freeze.json").read_bytes()
    old.check_replay(frozen, state)
    observations(frozen, state["order"])
    results = {}
    for name in (
        "constructor-flow",
        "logging-delivery",
        "fixture-runner",
        "operation-reach",
        "path-closure",
        "metaclass-flow",
        "protection-resolution",
        "cross-file-state",
        "proof-obligations",
        "compass",
    ):
        receipt = json.loads((ROOT / "datasets" / (name + "-v1") / "receipt.json").read_bytes())
        path = (
            name
            + ("-v1" if name in ("constructor-flow", "logging-delivery", "fixture-runner") else "")
            + ".json"
        )
        if name == "compass":
            path = "compass/report.json"
            require(receipt["code"] == compass.code(), "Compass code drift")
        report = checked(ROOT / "reports", path, receipt["sha256"])
        if name == "proof-obligations":
            require(
                receipt == obligations.receipt(json.loads(report), obligations.program()),
                "Incorrect compatibility digest",
            )
        results[path] = receipt["sha256"]
    print(
        "CPython",
        sys.version.split()[0],
        len(state["files"]),
        "Compass pins including three repairs",
    )
    print(len(results), "development reports, 12 first observations, prospective tables verified")


if __name__ == "__main__":
    verify()

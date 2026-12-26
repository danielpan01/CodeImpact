"""Verify the first semantic-flow study or reconstruct all predictions offline."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import warnings
from concurrent.futures import ThreadPoolExecutor
from itertools import product

from codeimpact.real_evaluate import require
from scripts import semantic_receipt as receipt
from scripts import semantic_study as study
from scripts.scope_study import ROOT, checked, serialize
from scripts.semantic_inputs import DATA

FREEZE = "0d7893250f89ec951b00fee18db56cfa93cdae0b899ff6e00c680f1621c41a83"
SOURCE = "5f339baaf37a01f5bc1ad0b47f06478a4b2fc7a4d2a755fb6c8e88a4520432c0"
FRESH = "200f6d17b058e7ea3249de9952d46d7c747500c9569feac64bf7ee51ab210364"
RESOURCES = "b7945b68003aac2ffded25fa056648c3cae2e6b1f065db0eeabcd7e2417f81cf"
FIRST = "3fc8056d96424bdc26e84cf0cce1e3aab1d37600e73113c3eead1621f25be22e"
REPORT = "cf3ddc685f696a7d470baddf2c2e47798ed054961f5339068822e00e70d9b885"
MATRIX = "18ddf078f243a3c66d95d624fefc8df5dcf7a10b120e3efa804c03dcd2d9a5b5"


def decode(data):
    return json.loads(data)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def load():
    """Pin-check the data without performing inference for a single export."""
    study.seals(FREEZE, SOURCE)
    frozen = study.previous.load()["cases"]
    sealed = decode(checked(DATA, "first-result.json", FIRST))
    blind = decode(checked(DATA, "fresh-first.json", FRESH))
    require(
        sealed["development"].keys() == frozen.keys()
        and blind["freeze"] == FREEZE
        and blind["source"] == SOURCE
        and blind["review"] == "draft"
        and blind["independent_review"] == "pending"
        and sealed["materialized_sha256"] == REPORT,
        "Invalid provenance or status",
    )
    history = {cid: receipt.restore(sealed["development"][cid], old) for cid, old in frozen.items()}
    result = receipt.assemble(history, blind, RESOURCES, verify_large=False)
    require(digest(serialize(result)) == REPORT, "Report identity drift")
    for case in result["cases"].values():
        receipt.validate_case(case)
    return result


def replay(*, reverse, cold):
    study.seals(FREEZE, SOURCE)
    blind = study.fresh(FREEZE, SOURCE, reverse=reverse, cold=cold)
    require(serialize(blind) == checked(DATA, "fresh-first.json", FRESH), "First fresh drift")
    history = study.development(reverse=reverse, cold=cold)
    result = receipt.assemble(history, blind, RESOURCES)
    frozen = study.previous.load()["cases"]
    for case in result["cases"].values():
        receipt.validate_case(case)
    require(
        serialize(receipt.pack(result, frozen)) == checked(DATA, "first-result.json", FIRST),
        "Decision drift",
    )
    return result


def verify_mode(mode):
    seed, reverse, cold = mode
    flags = (["--reverse"] if reverse else []) + (["--cold"] if cold else [])
    command = [sys.executable, "-m", "scripts.evaluate_semantic_flow", *flags]
    # A single writer. Every other process reconstructs both artifacts in memory.
    if seed != "11" or flags:
        command.append("--verify-only")
    result = subprocess.run(
        command,
        env=dict(os.environ, PYTHONHASHSEED=seed),
        check=True,
        stdout=subprocess.PIPE,
        text=True,
    )
    return result.stdout


def deterministic():
    modes = product(("11", "73"), (False, True), (False, True))
    with ThreadPoolExecutor(max_workers=3) as pool:
        for output in pool.map(verify_mode, modes):
            print(output, end="", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("reverse", "cold", "verify-only", "determinism"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    if args.determinism:
        return deterministic()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        result = replay(reverse=args.reverse, cold=args.cold)
    report = serialize(result)
    views = serialize(dict(version=1, source=REPORT, cases=dict(receipt.matrix(result["cases"]))))
    require(
        digest(report) == REPORT and digest(views) == MATRIX, "Materialized report or matrix drift"
    )
    if not args.verify_only:
        folder = ROOT / "reports"
        folder.mkdir(exist_ok=True)
        (folder / "semantic-flow-v1.json").write_bytes(report)
        (folder / "semantic-flow-picks-v1.json").write_bytes(views)
    print(len(result["cases"]), "cases", REPORT)
    print("Budget matrix", MATRIX)
    print("First fresh", FRESH)
    print("Seed", os.getenv("PYTHONHASHSEED"), "reverse", args.reverse, "cold", args.cold)
    print("Eligible for review", result["decision"]["eligible_for_review"])


if __name__ == "__main__":
    main()

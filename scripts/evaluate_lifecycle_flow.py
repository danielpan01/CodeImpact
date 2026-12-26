"""Rebuild offline predictions, or restore verified receipts for inspection."""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product

from codeimpact.real_evaluate import require
from scripts import lifecycle_receipt as r
from scripts.lifecycle_inputs import DATA, development, parent
from scripts.scope_study import ROOT, checked, serialize

PIN = "bb6c440730b3b3519c96521b7ddca6017d2b850527e39b08949736793a3329cd"


def pins():
    return json.loads(checked(DATA, "pins.json", PIN))


def load():
    hashes = pins()
    r.seals(hashes["freeze"], hashes["source"])
    old = parent.load()["cases"]
    first = json.loads(checked(DATA, "first-result.json", hashes["first"]))
    fresh = json.loads(checked(DATA, "fresh-first.json", hashes["fresh"]))
    require(
        first["development"].keys() == old.keys()
        and first["report"] == hashes["report"]
        and fresh["source"] == hashes["source"]
        and fresh["freeze"] == hashes["freeze"],
        "Invalid predecessor, source or decision",
    )
    history = {k: r.restore(first["development"][k], v) for k, v in old.items()}
    report = r.assemble(history, fresh, hashes["resources"])
    require(
        r.sha(serialize(report)) == hashes["report"] and r.pack(report) == first,
        "Lifecycle report drift",
    )
    return report


def replay(reverse, cold):
    hashes = pins()
    r.seals(hashes["freeze"], hashes["source"])
    history = development(reverse=reverse, cold=cold)
    fresh = r.observation(hashes["freeze"], hashes["source"], cold=cold, reverse=reverse)
    require(
        serialize(fresh) == checked(DATA, "fresh-first.json", hashes["fresh"]),
        "Fresh observation drift",
    )
    report = r.assemble(history, fresh, hashes["resources"], large=True)
    require(
        serialize(r.pack(report)) == checked(DATA, "first-result.json", hashes["first"]),
        "Decision drift",
    )
    return report


def run(mode):
    seed, reverse, cold = mode
    flags = (["--cold"] if cold else []) + (["--reverse"] if reverse else [])
    cmd = [sys.executable, "-m", "scripts.evaluate_lifecycle_flow", "--verify-only", *flags]
    return subprocess.check_output(
        cmd, env=dict(os.environ, PYTHONHASHSEED=seed), text=True, timeout=3600
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("determinism", "reverse", "cold", "verify-only"):
        parser.add_argument("--" + flag, action="store_true")
    parser.add_argument("--workers", type=int, choices=range(1, 4), default=2)
    args = parser.parse_args()
    if args.determinism:
        modes = product(("11", "73"), (False, True), (False, True))
        with ThreadPoolExecutor(max_workers=args.workers) as jobs:
            for output in jobs.map(run, modes):
                print(output, end="", flush=True)
        return
    report = replay(args.reverse, args.cold)
    values = {"report": serialize(report), "matrix": serialize(r.matrix(report))}
    for name, blob in values.items():
        require(r.sha(blob) == pins()[name], "Materialized " + name + " drift")
        print(name, r.sha(blob))
    if not args.verify_only:
        out = ROOT / "reports"
        out.mkdir(exist_ok=True)
        (out / "lifecycle-flow-v1.json").write_bytes(values["report"])
        (out / "lifecycle-flow-picks-v1.json").write_bytes(values["matrix"])
    print(len(report["cases"]), "cases. First observation", report["fresh_sha256"])
    print("Seed", os.getenv("PYTHONHASHSEED"), "reverse", args.reverse, "cold", args.cold)
    print("Eligible for review", report["decision"]["eligible_for_review"])


if __name__ == "__main__":
    main()

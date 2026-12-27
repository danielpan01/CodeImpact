"""Rebuild the safe runner experiment, including verified historic decisions."""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product

from codeimpact.real_evaluate import require
from scripts import saferunner_receipt as r
from scripts import saferunner_study as study
from scripts.saferunner_study import DATA
from scripts.scope_study import ROOT, checked, digest, serialize

OUTPUT = {
    "report": "safe-runner-v1",
    "summary": "safe-runner-summary-v1",
    "matrix": "safe-runner-picks-v1",
    "audit": "safe-runner-audit-v1",
}


def pins():
    from scripts.verify_safe_runner import PIN

    return json.loads(checked(DATA, "pins.json", PIN))


def run(mode):
    seed, reverse, cold = mode
    cmd = [sys.executable, "-m", "scripts.evaluate_safe_runner", "--verify-only"]
    if reverse:
        cmd.append("--reverse")
    if cold:
        cmd.append("--cold")
    output = subprocess.check_output(
        cmd, env=dict(os.environ, PYTHONHASHSEED=seed), text=True, timeout=7200
    )
    return mode, json.loads(output)


def replay(*, reverse, cold, seal=False):
    anchor = {
        k: digest(DATA / v)
        for k, v in (
            ("freeze", "freeze.json"),
            ("fresh", "fresh-first.json"),
            ("resources", "resources.json"),
        )
    }
    frozen = {} if seal else pins()
    require(seal or all(frozen[k] == v for k, v in anchor.items()), "Receipt hash mismatch")
    r.seals(anchor["freeze"])
    development = study.development(reverse=reverse, cold=cold)
    first = r.observe(anchor["freeze"], reverse=reverse, cold=cold)
    require(
        serialize(first) == checked(DATA, "fresh-first.json", anchor["fresh"]), "First result drift"
    )
    result = r.assemble(development, first, anchor["resources"], large=True)
    raw = {k: serialize(v) for k, v in result.items()}
    hashes = anchor | {k: r.sha(data) for k, data in raw.items()}
    if seal:
        print("pins", study.exclusive(DATA / "pins.json", hashes))
    else:
        require(hashes == frozen, "Stable artifact drift")
    return hashes, raw, result["report"]["decision"]


def audit():
    expected = pins()
    r.seals(expected["freeze"])
    for key, name in OUTPUT.items():
        checked(ROOT / "reports", name + ".json", expected[key])
    report = json.loads(checked(ROOT / "reports", OUTPUT["report"] + ".json", expected["report"]))
    first = json.loads(checked(DATA, "fresh-first.json", expected["fresh"]))
    cases = report["cases"]
    previous = study.previous.load()["cases"]
    require(cases.keys() == previous.keys() | first["cases"].keys(), "Missing cases")
    for cid, c in cases.items():
        old = previous[cid] if cid in previous else first["cases"][cid]["reference"]
        study.validate_case(c, old)
    result = r.assemble({k: cases[k] for k in previous}, first, expected["resources"], large=False)
    for k, v in result.items():
        require(r.sha(serialize(v)) == expected[k], "Audit drift " + k)
    print(
        json.dumps(
            report["decision"] | {"precision_wins": len(report["decision"]["precision_wins"])},
            sort_keys=True,
        )
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    actions = p.add_mutually_exclusive_group()
    for flag in ("freeze", "first", "seal", "verify-only", "determinism", "audit"):
        actions.add_argument("--" + flag, action="store_true")
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=2)
    p.add_argument("--reverse", action="store_true")
    p.add_argument("--cold", action="store_true")
    a = p.parse_args()
    if a.freeze:
        print(study.exclusive(DATA / "freeze.json", r.manifest()))
    elif a.first:
        print(r.first())
    elif a.audit:
        audit()
    elif a.determinism:
        expected = pins()
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            for mode, observed in pool.map(
                run, product(("11", "73"), (False, True), (False, True))
            ):
                require(expected == observed, "Determinism failure")
                print(mode, observed["report"], observed["matrix"], flush=True)
    else:
        values, raw, decision = replay(reverse=a.reverse, cold=a.cold, seal=a.seal)
        print(json.dumps(values, sort_keys=True))
        if not a.verify_only:
            output = ROOT / "reports"
            output.mkdir(exist_ok=True)
            for key, blob in raw.items():
                (output / (OUTPUT[key] + ".json")).write_bytes(blob)
            print("Eligible for review", decision["eligible_for_review"])


if __name__ == "__main__":
    main()

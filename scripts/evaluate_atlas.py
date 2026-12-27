"""Reconstruct Atlas from frozen snapshots. Only exclusive creation can record first results."""

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product

from codeimpact.real_evaluate import require
from scripts import atlas_receipt as r
from scripts.atlas_inputs import DATA
from scripts.lifecycle_receipt import exclusive
from scripts.scope_study import ROOT, checked, digest, serialize

OUTPUT = {
    k: "atlas-" + (k + "-" if k != "report" else "") + "v1.json"
    for k in ("report", "matrix", "summary", "audit", "inventory")
}


def pins():
    from scripts.verify_atlas import PIN

    return json.loads(checked(DATA, "pins.json", PIN))


def load():
    index = pins()
    r.seals(index["freeze"])
    return json.loads(checked(ROOT / "reports", OUTPUT["report"], index["report"]))


def replay(cold=False, reverse=False, seal=False, write=False):
    tag = dict(freeze=digest(DATA / "freeze.json"), first=digest(DATA / "fresh-first.json"))
    previous = {} if seal else pins()
    require(seal or all(previous[k] == v for k, v in tag.items()), "First observation changed")
    first = r.observe(tag["freeze"], cold=cold, reverse=reverse)
    require(
        serialize(first) == checked(DATA, "fresh-first.json", tag["first"]),
        "Fresh reconstruction differs",
    )
    dev = r.study.development(cold=cold, reverse=reverse)
    values = r.assemble(dev, first)
    blobs = {k: serialize(data) for k, data in values.items()}
    hashes = tag | {k: r.sha(v) for k, v in blobs.items()}
    if seal:
        exclusive(DATA / "pins.json", hashes)
    else:
        require(previous == hashes, "Reconstruction differs " + str(hashes))
    if write:
        folder = ROOT / "reports"
        folder.mkdir(exist_ok=True)
        for key, data in blobs.items():
            (folder / OUTPUT[key]).write_bytes(data)
    return hashes


def mode(options):
    seed, reverse, cold = options
    flags = [flag for flag, active in (("--cold", cold), ("--reverse", reverse)) if active]
    raw = subprocess.check_output(
        [sys.executable, "-m", "scripts.evaluate_atlas", "--verify-only", *flags],
        env=dict(os.environ, PYTHONHASHSEED=seed),
        cwd=ROOT,
        timeout=7200,
    )
    return options, json.loads(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group()
    for flag in ("freeze", "first", "seal", "fresh", "verify-only", "determinism", "development"):
        g.add_argument("--" + flag, action="store_true")
    p.add_argument("--reverse", action="store_true")
    p.add_argument("--cold", action="store_true")
    p.add_argument("--workers", type=int, choices=(1, 2, 3), default=2)
    a = p.parse_args()
    if a.freeze:
        r.atlas_screen.checked()
        print(exclusive(DATA / "freeze.json", r.manifest()))
    elif a.first:
        print(r.first())
    elif a.fresh:
        h = pins()
        first = r.observe(h["freeze"], cold=a.cold, reverse=a.reverse)
        require(
            serialize(first) == checked(DATA, "fresh-first.json", h["first"]),
            "First observation differs",
        )
        print(h["first"])
    elif a.development:
        cases = r.study.development(cold=a.cold, reverse=a.reverse)
        out = ROOT / "reports/atlas-development.json"
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(serialize(dict(cases=cases)))
        print(out, digest(out))
    elif a.determinism:
        expected = pins()
        with ThreadPoolExecutor(max_workers=a.workers) as executor:
            for options, result in executor.map(
                mode, product(("11", "73"), (False, True), (False, True))
            ):
                require(result == expected, "Stable output drift")
                print(options, result["report"], result["matrix"], flush=True)
    else:
        print(json.dumps(replay(a.cold, a.reverse, a.seal, not a.verify_only), sort_keys=True))


if __name__ == "__main__":
    main()

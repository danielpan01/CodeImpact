"""Generate original source pairs with known evaluation order. No fixtures run."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from itertools import product
from pathlib import Path
from textwrap import indent

from scripts import operation_arms as arms
from scripts import phase_manifest
from scripts import relay_identity_check as audit
from scripts.operation_record import digest
from scripts.relay_identity import Catalog
from scripts.scope_study import serialize

DATA = Path(__file__).resolve().parents[1] / "datasets/relay-v1"
TEST = "test_unit.py::test_unit"
INPUTS = dict(
    tests=[TEST],
    direct=[],
    parent=[],
    protected=[],
    withdrawn=[],
    evidence={},
    settings=dict.fromkeys(("base", "head")),
)


def program(caller, region, edit, extras, after):
    value = "2" if after and edit < 2 else "1"
    if extras & 2:
        value = f"int({value})"
    body = [
        f"return {value}",
        f"if True:\n    return {value}",
        f"try: raise ValueError()\nexcept ValueError: return {value}",
        f"try: pass\nfinally: return {value}",
        f"return [{value} for i in (1,)]",
        f"def inner(): return {value}\nreturn inner()",
        f"return abs(int({value}))",
        f"return ({value},{value})",
    ][region]
    if edit == 1:
        body += "\nreturn " + ("4" if after else "3")
    if edit >= 2 and (edit == 3) == after:
        body = "marker=5\n" + body
    if extras & 4:
        body += "\nraise RuntimeError()"
    entry = [
        "def test_unit(): work()",
        "def test_unit():\n fn=work\n fn()",
        "def test_unit():\n def fn(): return work()\n fn()",
        "def factory(): return work\ndef test_unit(): factory()()",
        "def use(fn): return fn()\ndef test_unit(): use(work)",
        "class Box:\n def go(self): return work()\ndef test_unit(): Box().go()",
        "import pytest\n@pytest.fixture\ndef fx(): return work()\ndef test_unit(fx): pass",
        "def wrap(fn): return fn\n@wrap\ndef test_unit(): work()",
    ][caller]
    prefix = "sentinel=(3,4)\n" if extras & 1 else ""
    return {"test_unit.py": prefix + "def work():\n" + indent(body, "    ") + "\n" + entry + "\n"}


def programs(holdout):
    for axes in product(range(8), range(8), range(4), range(8)):
        if sum(axes) % 2 == holdout:
            yield axes, (program(*axes, False), program(*axes, True))


def evaluate(holdout):
    stats = Counter()
    hashes = set()
    diagnostics = []
    for axes, files in programs(holdout):
        hashes.add(digest(files))
        claim = arms.study(*files, INPUTS)[TEST]
        rec = claim["record"]
        if not rec or "refused" in claim:
            stats["no_confirmed_reach"] += 1
            diagnostics.append([axes, claim.get("refused") or claim["open"]])
            continue
        cat = Catalog(*files)
        # The first executed edit is lexically first, before any unreachable
        # tail and before the second literal in a same-line tuple.
        if not cat.pairs:
            stats["ambiguous"] += 1
            diagnostics.append([axes, "missing pair"])
            continue
        target = min(cat.pairs, key=lambda x: (x[0][2], x[1][2]))
        result = cat.describe(rec, target)
        ok = audit.verify(*files, rec, target, result)
        if not ok or result["finding"] != "exact":
            stats["unverified"] += 1
            diagnostics.append([axes, result["finding"]])
            continue
        stats["verified"] += 1
        corruption = deepcopy(result)
        first = corruption["arrivals"][0]
        match axes[1]:
            case 0:
                first["head"]["span"][1] += 1
            case 1:
                first["head"]["owner"] = TEST
            case 2:
                first["base"]["syntax"] = "0" * 64
            case 3:
                first["head"]["phase"] = "module initialization"
            case 4:
                first["base"]["route"].pop()
            case 5:
                first["head"]["scope"] = []
            case 6:
                first["chains"][0] = []
            case 7:
                corruption["arrivals"].clear()
        if audit.verify(*files, rec, target, corruption):
            stats["invalid_accepted"] += 1
            diagnostics.append([axes, "invalid accepted"])
        else:
            stats["invalid_rejected"] += 1
    if len(hashes) != 1024:
        raise ValueError("duplicate program")
    return dict(
        holdout=holdout,
        version=1,
        sources=digest(sorted(hashes)),
        counts=dict(stats),
        unresolved=diagnostics,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--holdout", action="store_true")
    args = parser.parse_args()
    pins, packages = phase_manifest.closure(DATA.parents[1], ["scripts.relay_campaign"])
    sealed = serialize(
        dict(
            pins=pins,
            packages=packages,
            plan=digest((DATA / "PLAN.md").read_text()),
            development=digest(json.loads((DATA / "identity-dev.json").read_bytes())),
        )
    )
    if (DATA / "identity-freeze.json").read_bytes() != sealed:
        raise ValueError("Identity program drift")
    report = evaluate(args.holdout)
    dest = DATA / ("identity-holdout.json" if args.holdout else "identity-dev.json")
    print(report["counts"], report["sources"])
    if dest.exists():
        if json.loads(dest.read_bytes()) != json.loads(serialize(report)):
            raise ValueError("campaign drift")
    else:
        raise ValueError("Missing campaign receipt")
    if report["counts"].get("invalid_accepted"):
        raise ValueError("corrupted proof accepted")


if __name__ == "__main__":
    main()

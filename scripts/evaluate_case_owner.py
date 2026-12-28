"""Recheck Meridian's conditional launchers and report exact order deltas offline."""

import argparse
import hashlib
import json
import os
from collections import Counter

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    case_owner,
    case_owner_check,
    case_owner_contract,
    evaluate_meridian,
    export_meridian_comparison,
    review_meridian,
    verify_meridian,
)
from scripts.scope_study import ROOT, serialize

VERSION = case_owner_contract.VERSION
PIN = ROOT / "datasets" / VERSION / "receipt.json"
OUTPUT = ROOT / "reports" / (VERSION + ".json")


def compare(pair, order, kinds, claims):
    result = case_owner.project(pair, order, kinds, claims)
    case_owner_check.verify(pair, order, kinds, claims, result)
    return dict(
        retained=[s for s in result["order"] if s in kinds],
        withdrawn=[s for s in order if s not in result["categories"]],
        added=[s for s in result["order"] if s not in kinds],
        checks=result["checks"],
    )


def probes(reverse):
    # The sealed probe checks the real parent engines, including source-only
    # absence. Its expected verdict is kept outside both new proof passes.
    out = {}
    for name in ("light", *review_meridian.SHADOWED):
        row = review_meridian.probe(name, reverse)
        pair = AnalysisRequest(
            base=review_meridian.example(name, False, reverse),
            head=review_meridian.example(name, True, reverse),
        )
        sid = row["test"]
        out[name] = compare(pair, [sid], {sid: "script"}, {sid: row["inherited"]})
        require(
            out[name]["withdrawn"] == ([sid] if row["rejection_required"] else []),
            "Unexpected review result",
        )
    return out


def source(cid, case, reverse):
    [(item, kwargs)] = [
        (item, kw) for item, _, kw in export_meridian_comparison.sources(cid) if item[0] == cid
    ]
    pair = atlas_inputs.source_identity(item, case, reverse)
    # Includes Prism's runner receipts, Meridian's independent ownership
    # audit, original vetoes and the full selection relative to the parent.
    verify_meridian.validate(pair, case, kwargs)
    return pair


def replay(reverse):
    parent = evaluate_meridian.load()
    cases = {}
    totals = {}
    for cid, case in parent["cases"].items():
        kinds = case["categories"]["combined"]
        order = case["orders"]["combined"]
        # Only a surviving script addition can change. Everything else is
        # identity-projected from the digest-checked full Meridian report.
        pair = source(cid, case, reverse) if "script" in kinds.values() else None
        result = compare(pair, order, kinds, case["reference"]["decisions"])
        cases[cid] = result
        group = "previous_panel" if cid in parent["fresh"] else "earlier"
        counts = totals.setdefault(group, Counter())
        counts["cases"] += 1
        for key in ("added", "retained", "withdrawn", "checks"):
            counts[key] += len(result[key])
        counts["unchanged_retained"] += sum(s not in case["direct"] for s in result["retained"])
        require(result["retained"] == order and not result["added"], "Historical order drift")
    return dict(
        version=VERSION,
        meridian=evaluate_meridian.pins()["report"],
        framework=case_owner_contract.FRAMEWORK,
        totals=totals,
        unavailable=sorted(parent["unavailable"]),
        cases=cases,
        authored=probes(reverse),
    )


def receipt(report):
    return dict(
        version=VERSION,
        meridian=report["meridian"],
        framework=report["framework"],
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        totals=report["totals"],
        unavailable=report["unavailable"],
        checked={cid: list(row["checks"]) for cid, row in report["cases"].items() if row["checks"]},
        authored={
            k: {"retained": v["retained"], "withdrawn": v["withdrawn"]}
            for k, v in report["authored"].items()
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true", help="Reverse both input file orders")
    parser.add_argument("--verify", action="store_true", help="Check without writing a report")
    args = parser.parse_args()
    report = replay(args.reverse)
    actual = receipt(report)
    require(actual == json.loads(PIN.read_bytes()), "Ownership replay drift")
    if args.verify:
        print(
            VERSION,
            "seed",
            os.environ.get("PYTHONHASHSEED", "random"),
            "reverse" if args.reverse else "forward",
            actual["sha256"],
        )
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_bytes(serialize(report))
        print(json.dumps(actual, indent=2))


if __name__ == "__main__":
    main()

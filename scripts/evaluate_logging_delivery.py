"""Measure append-only logging witnesses against the authenticated constructor replay."""

import argparse
import hashlib
import json
import os
from itertools import chain

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    evaluate_meridian,
    logging_check,
    logging_delivery,
    meridian_inputs,
    meridian_screen,
    semantic_inputs,
)
from scripts import (
    evaluate_constructor_flow as parent,
)
from scripts.logging_syntax import VERSION
from scripts.saferunner_metrics import score
from scripts.scope_study import ROOT, checked, serialize
from scripts.semantic_metrics import aggregate
from scripts.transfer_scores import LIMITS, POOLS

DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports" / (VERSION + ".json")
PARENT_PIN = "88e89ba906d08b0c30be6991313e8670d6e543c1ef985933c68fe1c842aecad4"
ARMS = ("before", "after")


def baseline():
    pin = json.loads(checked(parent.DATA, "receipt.json", PARENT_PIN))
    data = json.loads(checked(parent.OUTPUT.parent, parent.OUTPUT.name, pin["sha256"]))
    require(
        parent.receipt(data) == pin and data["meridian"] == evaluate_meridian.pins()["report"],
        "Wrong parent",
    )
    return data, pin["sha256"]


def propose(pair, case, prior, kwargs):
    old, tests, atlas, args = meridian_inputs.inputs(case["reference"], kwargs)
    order = prior["retained"] + sorted(prior["claims"])
    require(
        prior["retained"] == case["orders"]["combined"] and not prior["withdrawn"],
        "Detached parent order",
    )
    eligible = sorted(
        set(parent.candidates(old, tests, atlas, args, case)) - set(order) - set(case["direct"])
    )
    claims = {}
    unsupported = {}
    for change in old.changes:
        symbol = change["symbol"]
        if (
            change["status"] != "modified"
            or is_test_file(change["path"])
            or symbol.partition("::")[2].count(".") != 1
            or symbol.endswith(".__init__")
        ):
            continue
        if not eligible:
            continue
        if len(old.changes) > 24 or len(tests) > 128 or len(eligible) * len(old.changes) > 512:
            unsupported[symbol] = "case limit"
            continue
        runner = dict(extra=args["extra"], revisions=args["revisions"])
        proof = logging_delivery.infer(pair, change, eligible, **runner)
        logging_check.verify(pair, change, eligible, proof, **runner)
        if proof["unsupported"]:
            unsupported[symbol] = logging_check.stops(pair, change, proof["unsupported"], **runner)
        for sid, witness in proof["claims"].items():
            require(sid in eligible and sid not in claims, "Conflicting operation")
            claims[sid] = witness
    return order, claims, unsupported


def measure(case, order, claims, diagnostics):
    labels = case["labels"]
    new = order + sorted(claims)
    require(len(new) == len(set(new)) and set(new) <= labels.keys(), "Unowned pick")
    before = dict.fromkeys(order, parent.VERSION) | case["categories"]["combined"]
    data = dict(
        labels=labels,
        direct=case["direct"],
        orders=dict(before=order, after=new),
        categories=dict(before=before, after=before | dict.fromkeys(claims, VERSION)),
    )
    matrix = {}
    for pool in POOLS:
        matrix[pool] = {}
        for cut in LIMITS:
            values = {arm: score(data, arm, pool, cut) for arm in ARMS}
            prior = values["before"]["picks"]
            require(values["after"]["picks"][: len(prior)] == prior, "Lost prior pick")
            matrix[pool][cut] = values
    remaining = {p: matrix[p]["all"]["after"]["missed_affected"] for p in POOLS}
    return dict(
        retained=order,
        added={s: labels[s] for s in sorted(claims)},
        withdrawn=[],
        claims=claims,
        remaining=remaining,
        unsupported=diagnostics,
    ), matrix


def replay(reverse):
    prior, digest = baseline()
    frozen = evaluate_meridian.load()
    cases = {}
    unavailable = []
    matrix = {}
    for item, note, kwargs in chain(
        meridian_inputs.historical(), semantic_inputs.screened(meridian_screen)
    ):
        cid = item[0]
        require(cid not in cases and cid not in unavailable, "Duplicate source")
        if meridian_inputs.prism_inputs.unavailable(item, note):
            unavailable.append(cid)
            continue
        case = frozen["cases"][cid]
        pair = atlas_inputs.source_identity(item, case, reverse)
        cases[cid], matrix[cid] = measure(case, *propose(pair, case, prior["cases"][cid], kwargs))
    require(
        cases.keys() == prior["cases"].keys() == frozen["cases"].keys()
        and sorted(unavailable) == prior["unavailable"] == sorted(frozen["unavailable"]),
        "Source drift",
    )
    groups = {"history": sorted(cases), "previous_panel": sorted(frozen["fresh"])}
    for cid in sorted(frozen["fresh"]):
        groups.setdefault(frozen["cases"][cid]["repository"], []).append(cid)
    totals = {
        key: {
            pool: {
                cut: {arm: aggregate([matrix[c][pool][cut][arm] for c in ids]) for arm in ARMS}
                for cut in LIMITS
            }
            for pool in POOLS
        }
        for key, ids in groups.items()
    }
    for key in ("history", "previous_panel"):
        for pool in POOLS:
            for cut in LIMITS:
                require(
                    prior["totals"][key][pool][cut]["after"] == totals[key][pool][cut]["before"],
                    "Prior scores drifted",
                )
    return dict(
        version=VERSION, parent=digest, cases=cases, unavailable=sorted(unavailable), totals=totals
    )


def receipt(report):
    return dict(
        version=VERSION,
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        parent=report["parent"],
        cases=len(report["cases"]),
        unavailable=report["unavailable"],
        changes={k: v["added"] for k, v in report["cases"].items() if v["added"]},
        totals={
            name: {
                p: {
                    a: {
                        k: row[k]
                        for k in (
                            "tp",
                            "fp",
                            "fn",
                            "tn",
                            "selected",
                            "uncertain_selected",
                            "unclassified_selected",
                            "precision",
                            "recall",
                            "f1",
                        )
                    }
                    for a, row in cuts["all"].items()
                }
                for p, cuts in report["totals"][name].items()
            }
            for name in ("history", "previous_panel")
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    report = replay(args.reverse)
    record = receipt(report)
    require(
        record == json.loads((DATA / "receipt.json").read_bytes()), "Logging delivery result drift"
    )
    if not args.verify:
        OUTPUT.write_bytes(serialize(report))
        print(json.dumps(record["changes"], indent=2))
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED", "random"),
        "reverse" if args.reverse else "forward",
        record["sha256"],
    )


if __name__ == "__main__":
    main()

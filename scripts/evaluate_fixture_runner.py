"""Append verified runner evidence to the authenticated logging-delivery orders."""

import argparse
import json
import os
from itertools import chain

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    evaluate_meridian,
    fixture_runner_check,
    fixture_runner_flow,
    meridian_inputs,
    meridian_screen,
    semantic_inputs,
)
from scripts import evaluate_constructor_flow as constructor
from scripts import evaluate_logging_delivery as parent
from scripts.fixture_runner_syntax import VERSION
from scripts.saferunner_metrics import score
from scripts.scope_study import ROOT, checked, serialize
from scripts.semantic_metrics import aggregate
from scripts.transfer_scores import LIMITS, POOLS

DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports" / (VERSION + ".json")
PARENT_PIN = "d116619a180df6604d1c6509a81ad8f1224697481b0bed044700f3755765a34e"


def baseline():
    pin = json.loads(checked(parent.DATA, "receipt.json", PARENT_PIN))
    prior = json.loads(checked(parent.OUTPUT.parent, parent.OUTPUT.name, pin["sha256"]))
    older, digest = parent.baseline()
    require(parent.receipt(prior) == pin and prior["parent"] == digest, "Parent receipt drift")
    return prior, older, pin["sha256"]


def additions(pair, case, order, kwargs):
    old, tests, atlas, args = meridian_inputs.inputs(case["reference"], kwargs)
    eligible = sorted(
        set(constructor.candidates(old, tests, atlas, args, case))
        - set(order)
        - set(case["direct"])
    )
    witnesses = {}
    stops = {}
    for change in old.changes:
        symbol = change["symbol"]
        if (
            not eligible
            or change["status"] != "modified"
            or is_test_file(change["path"])
            or (symbol.partition("::")[2].count(".") != 1 or symbol.endswith(".__init__"))
        ):
            continue
        if (
            len(old.changes) > 24
            or len(tests) > 128
            or len(eligible) > 64
            or (len(eligible) * len(old.changes) > 512)
        ):
            stops[symbol] = "case limit"
            continue
        auth = dict(extra=args["extra"], revisions=args["revisions"])
        proof = fixture_runner_flow.infer(pair, change, eligible, **auth)
        reasons = fixture_runner_check.verify(pair, change, eligible, proof, **auth)
        if reasons:
            stops[symbol] = reasons
        require(
            not witnesses.keys() & proof["claims"].keys()
            and proof["claims"].keys() <= set(eligible),
            "Competing or ineligible witness",
        )
        witnesses.update(proof["claims"])
    return witnesses, stops


def measure(case, older, prior, pair, kwargs):
    original = case["orders"]["combined"]
    require(
        older["retained"] == original
        and prior["retained"] == original + sorted(older["claims"])
        and not older["withdrawn"]
        and not prior["withdrawn"],
        "Detached parent order",
    )
    order = prior["retained"] + sorted(prior["claims"])
    claims, unsupported = additions(pair, case, order, kwargs)
    labels = case["labels"]
    before = (
        case["categories"]["combined"]
        | dict.fromkeys(older["claims"], constructor.VERSION)
        | dict.fromkeys(prior["claims"], parent.VERSION)
    )
    data = dict(
        labels=labels,
        direct=case["direct"],
        orders=dict(before=order, after=order + sorted(claims)),
        categories=dict(before=before, after=before | dict.fromkeys(claims, VERSION)),
    )
    matrix = {}
    for pool in POOLS:
        matrix[pool] = {}
        for cut in LIMITS:
            entries = {arm: score(data, arm, pool, cut) for arm in parent.ARMS}
            prefix = entries["before"]["picks"]
            require(entries["after"]["picks"][: len(prefix)] == prefix, "Prior pick displaced")
            matrix[pool][cut] = entries
    return dict(
        repository=case["repository"],
        retained=order,
        withdrawn=[],
        added={sid: labels[sid] for sid in sorted(claims)},
        claims=claims,
        remaining={p: matrix[p]["all"]["after"]["missed_affected"] for p in POOLS},
        unsupported=unsupported,
    ), matrix


def replay(reverse):
    prior, older, digest = baseline()
    frozen = evaluate_meridian.load()
    cases = {}
    matrix = {}
    unavailable = []
    groups = {"history": [], "previous_panel": sorted(frozen["fresh"])}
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
        cases[cid], matrix[cid] = measure(
            case, older["cases"][cid], prior["cases"][cid], pair, kwargs
        )
        groups["history"].append(cid)
        groups.setdefault("project/" + case["repository"], []).append(cid)
    require(
        cases.keys() == prior["cases"].keys() == frozen["cases"].keys()
        and sorted(unavailable) == prior["unavailable"] == sorted(frozen["unavailable"]),
        "Source drift",
    )
    totals = {
        key: {
            pool: {
                cut: {
                    arm: aggregate([matrix[c][pool][cut][arm] for c in sorted(ids)])
                    for arm in parent.ARMS
                }
                for cut in LIMITS
            }
            for pool in POOLS
        }
        for key, ids in groups.items()
    }
    for key, previous in prior["totals"].items():
        current = totals[key if key in ("history", "previous_panel") else "project/" + key]
        for pool in POOLS:
            for cut in LIMITS:
                require(
                    previous[pool][cut]["after"] == current[pool][cut]["before"],
                    "Prior budget or evidence drift",
                )
    return dict(
        version=VERSION, parent=digest, cases=cases, unavailable=sorted(unavailable), totals=totals
    )


def receipt(report):
    return parent.receipt(report) | dict(version=VERSION)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    report = replay(args.reverse)
    record = receipt(report)
    require(record == json.loads((DATA / "receipt.json").read_bytes()), "Fixture runner drift")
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

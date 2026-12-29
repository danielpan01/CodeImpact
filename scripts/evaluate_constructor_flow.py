"""Replay authenticated historical inputs. Labels enter only after selection."""

import argparse
import hashlib
import json
import os
from itertools import chain

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import (
    atlas_core,
    atlas_inputs,
    constructor_check,
    constructor_contract,
    constructor_flow,
    evaluate_case_owner,
    evaluate_meridian,
    meridian_inputs,
    meridian_reach,
    meridian_screen,
    semantic_inputs,
    verify_meridian,
)
from scripts.saferunner_metrics import score
from scripts.scope_study import ROOT, serialize
from scripts.semantic_metrics import aggregate
from scripts.transfer_scores import LIMITS, POOLS

VERSION = constructor_contract.VERSION
DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports" / (VERSION + ".json")
FOCUS = ("meridian_026", "meridian_232", "meridian_300", "meridian_346", "meridian_351")


def candidates(old, tests, atlas, args, case):
    """An ancestor veto or independent selection always takes precedence."""
    h, p = args["previous"], args["prism"]
    blocked = set(old.veto) | set(old.order) | set(atlas["invalid"]) | set(atlas["decisions"])
    for arm, keys in (
        (h, ("audits", "decisions")),
        (p, ("vetoes", "decisions")),
        (case, ("vetoes", "decisions", "safety")),
    ):
        for key in keys:
            blocked.update(arm[key])
    blocked.update(case["orders"]["combined"])
    blocked.update(c["symbol"] for c in old.changes)
    return sorted(set(tests) - blocked)


def apply(pair, case, kwargs):
    old, tests, atlas, args = meridian_inputs.inputs(case["reference"], kwargs)
    changes = [
        c
        for c in old.changes
        if c["status"] == "modified"
        and not is_test_file(c["path"])
        and "." in c["symbol"].partition("::")[2]
    ]
    rows = {}
    certificates = {}
    if changes:
        eligible = candidates(old, tests, atlas, args, case)
        runner = dict(extra=args["extra"], revisions=args["revisions"])
        for change in changes:
            symbol = change["symbol"]
            if not symbol.endswith(".__init__"):
                rows[symbol] = "non-constructor"
                continue
            if len(old.changes) > 24 or len(tests) > 128 or len(changes) * len(eligible) > 512:
                rows[symbol] = "case limit"
                continue
            proposal = constructor_flow.infer(pair, change, eligible, **runner)
            constructor_check.verify(pair, change, eligible, proposal, **runner)
            if proposal["admission"]:
                rows[symbol] = "admitted"
                require(not certificates.keys() & proposal["claims"].keys(), "Multiple targets")
                certificates.update(proposal["claims"])
            else:
                rows[symbol] = "unsupported constructor"
    return rows, certificates


def evaluate_case(case, rows, claims):
    order = case["orders"]["combined"]
    after = order + sorted(claims)
    require(len(set(after)) == len(after) and after[: len(order)] == order, "Altered parent")
    kinds = case["categories"]["combined"]
    data = dict(
        labels=case["labels"],
        direct=case["direct"],
        orders=dict(before=order, after=after),
        categories=dict(before=kinds, after=kinds | dict.fromkeys(claims, VERSION)),
    )
    results = {}
    for pool in POOLS:
        results[pool] = {}
        for k in LIMITS:
            a, b = (score(data, arm, pool, k) for arm in ("before", "after"))
            require(b["picks"][: len(a["picks"])] == a["picks"], "Displaced selection")
            results[pool][k] = dict(before=a, after=b)
    changes = {
        label: sorted(s for s in claims if case["labels"][s] == label)
        for label in ("affected", "unaffected", "uncertain", "unclassified")
    }
    return dict(
        methods=rows,
        claims=claims,
        added=changes,
        retained=order,
        withdrawn=[],
        remaining={
            pool: result["all"]["after"]["missed_affected"] for pool, result in results.items()
        },
    ), results


def replay(reverse):
    previous = evaluate_case_owner.replay(reverse)
    pin = json.loads(evaluate_case_owner.PIN.read_bytes())
    require(evaluate_case_owner.receipt(previous) == pin, "Case owner drift")
    frozen = evaluate_meridian.load()
    cases = {}
    matrix = {}
    focus = {}
    unavailable = {}
    for item, note, kwargs in chain(
        meridian_inputs.historical(), semantic_inputs.screened(meridian_screen)
    ):
        cid = item[0]
        require(cid not in cases and cid not in unavailable, "Duplicate source")
        if issue := meridian_inputs.prism_inputs.unavailable(item, note):
            unavailable[cid] = issue
            continue
        case = frozen["cases"][cid]
        pair = atlas_inputs.source_identity(item, case, reverse)
        require(previous["cases"][cid]["retained"] == case["orders"]["combined"], "Prior order")
        methods, claims = apply(pair, case, kwargs)
        if claims or cid in FOCUS:
            verify_meridian.validate(pair, case, kwargs)
        cases[cid], matrix[cid] = evaluate_case(case, methods, claims)
        if cid in FOCUS:
            old = meridian_inputs.inputs(case["reference"], kwargs)[0]
            orig = meridian_reach.candidates(atlas_core.Context(pair), old)
            focus[cid] = dict(
                before=sorted(orig["base"].keys() & orig["head"].keys()),
                after=sorted(s for s, v in methods.items() if v == "admitted"),
                misses=matrix[cid]["unchanged"]["all"]["before"]["missed_affected"],
            )
    require(
        cases.keys() == frozen["cases"].keys()
        and unavailable == frozen["unavailable"]
        and focus.keys() == set(FOCUS),
        "Incomplete replay",
    )
    groups = {
        "history": sorted(cases),
        "previous_panel": sorted(frozen["fresh"]),
        "earlier": sorted(cases.keys() - set(frozen["fresh"])),
        "method_projects": FOCUS,
        "light_cache": ["meridian_346"],
    }
    totals = {
        name: {
            pool: {
                k: {
                    arm: aggregate([matrix[c][pool][k][arm] for c in ids])
                    for arm in ("before", "after")
                }
                for k in LIMITS
            }
            for pool in POOLS
        }
        for name, ids in groups.items()
    }
    return dict(
        version=VERSION,
        parent=pin["sha256"],
        meridian=pin["meridian"],
        cases=cases,
        unavailable=sorted(unavailable),
        focus=focus,
        totals=totals,
    )


def receipt(report):
    return dict(
        version=VERSION,
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        parent=report["parent"],
        cases=len(report["cases"]),
        focus=report["focus"],
        changes={k: c["added"] for k, c in report["cases"].items() if c["claims"]},
        unchanged={
            k: {
                arm: {
                    key: r[key]
                    for key in (
                        "tp",
                        "fn",
                        "fp",
                        "tn",
                        "uncertain_selected",
                        "unclassified_selected",
                        "precision",
                        "recall",
                    )
                }
                for arm, r in t["unchanged"]["all"].items()
            }
            for k, t in report["totals"].items()
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    result = replay(args.reverse)
    actual = receipt(result)
    require(actual == json.loads((DATA / "receipt.json").read_bytes()), "Constructor result drift")
    if not args.verify:
        OUTPUT.parent.mkdir(exist_ok=True, parents=True)
        OUTPUT.write_bytes(serialize(result))
        print(json.dumps(actual["changes"], indent=2))
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED", "random"),
        "reverse" if args.reverse else "forward",
        actual["sha256"],
    )


if __name__ == "__main__":
    main()

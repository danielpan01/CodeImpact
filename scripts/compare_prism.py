"""Inspect an offline case, including source bindings, prior routes, vetoes and abstentions."""

import argparse
import json
import os
import sys
import warnings
from dataclasses import asdict

from codeimpact.real_evaluate import require
from scripts import atlas_inputs, compare_horizon, evaluate_prism, prism_events, prism_inputs
from scripts.atlas_core import DECLINE
from scripts.scope_study import checked
from scripts.transfer_scores import LIMITS, POOLS


def examine(case, left, right, pool, budget, only=None):
    ref = case["reference"] | {k: case[k] for k in ("orders", "categories")}
    view = compare_horizon.examine(ref, left, right, pool, budget, only=only)
    view["prior_coverage"] = view.pop("coverage")
    view["prior_assistance"] = view.pop("review_assistance")
    view.update(
        reference=left,
        candidate=right,
        budget=budget,
        pool=pool,
        review="draft",
        limit=case["limit"],
    )
    for sid, row in view["rows"].items():
        row.update(
            proposal=case["decisions"].get(sid),
            veto=case["vetoes"].get(sid),
            safety=case["safety"].get(sid),
            abstention=case["unsupported"].get(sid),
            closed_graph=case["graphs"].get(sid),
        )
    return view


def bindings(cid, case, path):
    from scripts.export_prism_comparison import sources

    item = next(i for i, _, _ in sources(cid) if i[0] == cid)
    pair = atlas_inputs.source_identity(item, case, False)
    require(path in pair.base.files or path in pair.head.files, "Path outside captured snapshots")
    out = {}
    for key in ("base", "head"):
        files = getattr(pair, key).files
        if path not in files:
            out[key] = dict(unavailable="Path absent")
            continue
        try:
            ns = prism_events.resolve(files, path, revision=key)
            out[key] = dict(
                names=dict(ns.names),
                events=[asdict(e) | {"index": i} for i, e in enumerate(ns.events)],
            )
        except DECLINE as e:
            out[key] = dict(unavailable=str(e)[:200] or "Unsupported binding")
    return out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--inventory", action="store_true")
    for key, v in dict(
        case="horizon_007",
        reference="horizon",
        candidate="combined",
        budget="all",
        pool="unchanged",
        test="",
        bindings="",
    ).items():
        cli.add_argument("--" + key, default=os.environ.get(key.upper()) or v)
    args = cli.parse_args()
    study = evaluate_prism
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        report = study.load()
        if args.inventory:
            raw = checked(study.REPORTS, study.OUTPUT["inventory"], study.pins()["inventory"])
            sys.stdout.buffer.write(raw)
            return
        if args.case in report["unavailable"]:
            print(
                json.dumps(
                    {"unavailable": report["unavailable"][args.case]}, sort_keys=True, indent=2
                )
            )
            return
        require(
            args.pool in POOLS
            and args.budget in LIMITS
            and args.case in report["cases"]
            and {args.reference, args.candidate} <= set(prism_inputs.ARMS),
            "Unknown case, arm or budget",
        )
        case = report["cases"][args.case]
        view = examine(
            case, args.reference, args.candidate, args.pool, args.budget, args.test or None
        )
        if args.bindings:
            view["binding_timeline"] = bindings(args.case, case, args.bindings)
        print(json.dumps(view, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, StopIteration) as exc:
        raise SystemExit(str(exc) or "Unavailable case") from exc

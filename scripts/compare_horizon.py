"""Local read-only decision inventory with exact ranks, graph routes and both source proofs."""

import argparse
import json
import os

from codeimpact.real_evaluate import require
from scripts import atlas_inputs, evaluate_horizon, horizon_screen
from scripts import horizon_metrics as metrics
from scripts.lifecycle_inventory import alternatives
from scripts.saferunner_metrics import difference, score


def status(before, after, eligible):
    if not eligible:
        return "outside pool"
    if not before["full_rank"] and after["full_rank"]:
        return "added"
    if before["full_rank"] and not after["full_rank"]:
        return "withheld"
    if before["budget_rank"] and not after["budget_rank"]:
        return "displaced"
    if not before["budget_rank"] and after["budget_rank"]:
        return "promoted"
    if after["budget_rank"]:
        return "retained"
    return "outside budget" if after["full_rank"] else "unselected"


def examine(case, left, right, pool, budget, *, only=None, withdrawals=False):
    parent = case["reference"]
    old = parent["reference"]
    direct = set(case["direct"])
    ids = set(case["labels"])
    require(only is None or only in ids, "Unknown test ID")
    before, after = [score(case, a, pool, budget) for a in (left, right)]
    views = []
    for arm, cut in [(left, before), (right, after)]:
        ranks = {s: i for i, s in enumerate(case["orders"][arm], 1)}
        selected = {s: i for i, s in enumerate(cut["picks"], 1)}
        views.append(
            {
                s: dict(
                    full_rank=ranks.get(s),
                    budget_rank=selected.get(s),
                    evidence=case["categories"][arm].get(s),
                )
                for s in ids
            }
        )
    if only:
        ids.intersection_update([only])
    if withdrawals:
        ids.intersection_update(set(case["orders"][left]) - set(case["orders"][right]))
    routes = alternatives(old, sorted(ids))
    rows = {}
    for sid in sorted(ids):
        earlier, later = [v[sid] for v in views]
        row = case["decisions"].get(sid)
        rows[sid] = dict(
            label=case["labels"][sid],
            textual_edit=sid in direct,
            status=status(earlier, later, pool == "whole_head" or sid not in direct),
            before=earlier,
            after=later,
            safe_runner_witness=old["witnesses"].get(sid),
            safe_runner_decision=old["decisions"].get(sid),
            atlas_decision=parent["decisions"].get(sid),
            atlas_veto=parent["invalid"].get(sid),
            horizon_decision=row,
            checker_obligations=case["audits"].get(sid),
            diagnostic=case["diagnostics"].get(sid),
            graph=routes[sid],
        )
    graph_keys = {k for sides in routes.values() for side in sides.values() for k in side["edges"]}
    return dict(
        repository=case["repository"],
        population=case["population"],
        input_identity=case.get("inputs_sha256"),
        coverage=case["coverage"],
        edits=case["changes"],
        review_assistance=case["assistance"],
        rows=rows,
        graph_edges={k: old["edges"][k] for k in sorted(graph_keys)},
        comparison=difference(case, left, right, before, after, budget),
        previous=before,
        current=after,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default, options in (
        ("case", "atlas_inject", None),
        ("test", "", None),
        ("reference", "atlas", metrics.ARMS),
        ("candidate", "combined", metrics.ARMS),
        ("pool", "unchanged", metrics.prev.POOLS),
        ("budget", "all", metrics.prev.LIMITS),
    ):
        parser.add_argument(
            "--" + key, default=os.environ.get(key.upper()) or default, choices=options
        )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inventory", action="store_true", help="Include all tests in every case")
    mode.add_argument("--withdrawals", action="store_true", help="Every uncapped withdrawal")
    args = parser.parse_args()
    try:
        report = evaluate_horizon.load()
        cases = report["cases"]
        require(
            args.pool in metrics.prev.POOLS
            and args.budget in metrics.prev.LIMITS
            and {args.reference, args.candidate} <= set(metrics.ARMS),
            "Unsupported comparison",
        )
        bulk = args.inventory or args.withdrawals
        require(bulk or args.case not in report["unavailable"], "Unsupported module layout")
        require(not bulk or not args.test, "Use --test with one case")
        require(bulk or args.case in cases, "Unknown case")
        draft = json.loads((horizon_screen.DATA / "annotations.json").read_bytes())["cases"]
        notes = atlas_inputs.notes()
        out = dict(
            version="horizon-inventory-v1",
            review="draft",
            human_review="pending",
            reference=args.reference,
            candidate=args.candidate,
            pool=args.pool,
            budget=args.budget,
            cases={},
            unavailable=report["unavailable"] if args.inventory else {},
        )
        for cid in sorted(cases) if bulk else [args.case]:
            row = examine(
                cases[cid],
                args.reference,
                args.candidate,
                args.pool,
                args.budget,
                only=args.test or None,
                withdrawals=args.withdrawals,
            )
            if args.withdrawals and not row["rows"]:
                continue
            for sid, test in row["rows"].items():
                test["source_rationale"] = (
                    draft[cid]["labels"][sid].get("rationale")
                    if cid in draft
                    else notes.get(cid, {}).get(sid)
                )
            out["cases"][cid] = row
        print(json.dumps(out, sort_keys=True, indent=None if bulk else 2))
    except (KeyError, ValueError, OSError) as exc:
        parser.error(f"{exc}. Use an exact case and test ID. Rebuild with make evaluate-horizon.")


if __name__ == "__main__":
    main()

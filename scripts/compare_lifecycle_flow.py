"""Inspect exact review movements or explain one stable ID in a verified study."""

import argparse
import json
import os

from scripts import lifecycle_metrics as m
from scripts.review_lifecycle_flow import reference_view, review_view


def main(argv=None):
    from scripts import export_lifecycle_comparison as exporter

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--materialized",
        action="store_true",
        default=os.getenv("MATERIALIZED") == "1",
        help="Use the pinned local report from make evaluate-lifecycle-flow",
    )
    parser.add_argument("--case", default=os.getenv("CASE", "sem_head"))
    parser.add_argument("--test", default=os.getenv("TEST"))
    parser.add_argument("--reference", choices=m.ARMS, default=os.getenv("REFERENCE", "semantic"))
    parser.add_argument("--candidate", choices=m.ARMS, default=os.getenv("CANDIDATE", "combined"))
    parser.add_argument("--budget", choices=m.LIMITS, default=os.getenv("BUDGET", "all"))
    parser.add_argument("--pool", choices=m.POOLS, default=os.getenv("POOL", "unchanged"))
    args = parser.parse_args(argv)
    if args.reference not in m.ARMS or args.candidate not in m.ARMS:
        parser.error("Unknown engine")
    if args.budget not in m.LIMITS or args.pool not in m.POOLS:
        parser.error("Unknown budget or pool")
    try:
        case = exporter.load_case(args.case, args.materialized)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    sid = args.test
    result = dict(
        repository=case["repository"],
        revisions=case["revisions"],
        review="draft",
        operation=case.get("operation"),
        changes=case["changes"],
    )
    if not sid:
        result["difference"] = m.compare(
            case, args.reference, args.candidate, args.pool, args.budget
        )
    elif sid not in case["labels"]:
        parser.error("Unknown head test")
    else:
        result.update(test=sid, classification=case["labels"][sid], direct=sid in case["direct"])
    for name, arm in (("reference", args.reference), ("candidate", args.candidate)):
        row = m.score(case, arm, args.pool, args.budget)
        value = dict(engine=arm, view=row)
        if sid:
            if arm in m.REFERENCES:
                active, withheld, note, edges = reference_view(args.case, case, arm, sid)
                value.update(category=m.category(case, arm, sid))
            else:
                active, withheld, note, edges = review_view(case, arm, sid)
            witness = active or withheld
            value.update(
                witness=active,
                withheld=withheld,
                decision=note,
                evidence_available=witness is not None,
                edges={k: edges[k] for k in witness["evidence_edges"]} if witness else {},
            )
            full = m.score(case, arm, args.pool, "all")["picks"]
            value.update(
                rank=full.index(sid) + 1 if sid in full else None, at_budget=sid in row["picks"]
            )
            value.pop("view")
        result[name] = value
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()

"""Show the exact picks and source evidence in one pinned policy comparison."""

import argparse
import json
import os

from scripts.transfer_replay import result
from scripts.transfer_scores import LIMITS, POOLS

ORDER = ("lookup", "lookup_failure", "attempt", "invoke", "inspect", "await", "unpack", "hook")


def ranges(case, sid, arm):
    """Keep ranges of reached operations distinct from conservative graph endpoints."""
    proof = next((arm[k][sid] for k in ("exits", "proof", "bypasses") if sid in arm[k]), {})
    output = {}
    for revision, side in (("before", "base"), ("after", "head")):
        row = proof.get(revision, {})
        provider = row.get("provider")
        if not provider and row.get("path"):
            provider = row["path"][-1].split("::")[0]
        operations = dict(row.get("operations", {}))
        if row.get("operation"):
            operations["wait_for"] = row["operation"]
        if row.get("lookup_failure"):
            operations["lookup_failure"] = row["lookup_failure"]
        locations = {op: [provider, *span] for op, span in operations.items() if provider and span}
        for op in ("success", "close"):
            if row.get(op):
                locations[op] = [sid.split("::")[0], *row[op]]
        edit = case["changes"].get(sid)
        if edit and edit.get(revision) and sid in case["direct"]:
            loc = edit[revision]
            locations["direct_edit"] = [edit["path"], loc["line"], loc["end_line"]]
        output[side] = locations
    return output


def detail(case, sid, arm, rank):
    witness = arm["witnesses"].get(sid)
    decision = arm["exits"].get(sid)
    return dict(
        rank=rank.get(sid),
        witness=witness,
        operations=ranges(case, sid, arm),
        exit_reason=decision["reason"] if decision else None,
    )


def compare(cases, *, case, budget, pool, reference, candidate):
    if case not in cases:
        raise ValueError(f"Unknown pinned case {case!r}")
    data = cases[case]
    if pool not in POOLS or budget not in LIMITS:
        raise ValueError(f"Use a pool in {POOLS} and a budget in {LIMITS}")
    for key in (reference, candidate):
        if key not in data["arms"]:
            choices = ", ".join(sorted(data["arms"]))
            raise ValueError(f"Unknown engine {key!r} for {case}. Choose from {choices}")
    before, after = (result(data, key) for key in (reference, candidate))
    old, new = (arm["pools"][pool][budget] for arm in (before, after))
    ranks = [
        {sid: i for i, sid in enumerate(arm["pools"][pool]["all"]["picks"], 1)}
        for arm in (before, after)
    ]
    rows = []
    for sid in dict.fromkeys(new["picks"] + old["picks"]):
        status = "remains"
        if sid not in new["picks"]:
            status = "exits"
        elif sid not in old["picks"]:
            status = "enters"
        rows.append(
            dict(
                test=sid,
                status=status,
                label=data["labels"].get(sid) or "unclassified",
                reference=detail(data, sid, before, ranks[0]),
                candidate=detail(data, sid, after, ranks[1]),
            )
        )
    return dict(
        case=case,
        repository=data["repository"],
        pool=pool,
        budget=budget,
        reference=reference,
        candidate=candidate,
        rows=rows,
        reference_scores=old,
        candidate_scores=new,
        source_review=data.get("trace", {}),
    )


def format_span(location):
    if not location:
        return "unknown"
    path, start, end = location
    return f"{path}:{start}" + (f"-{end}" if start != end else "")


def describe(item):
    witness = item["witness"]
    if witness:
        path = " -> ".join(witness["evidence_path"][1:])
        text = f"{witness['reason']} ({witness['score']}, {witness['path_revision']})"
        yield text + (" -> " + path if path else "")
    else:
        yield "No recommendation"
    if item["exit_reason"]:
        yield item["exit_reason"]
    a, b = item["operations"]["base"], item["operations"]["head"]
    if not a and not b:
        yield "Operation range unknown"
    keys = a.keys() | b.keys()
    for name in [k for k in ORDER if k in keys] + sorted(keys.difference(ORDER)):
        yield f"{name}  base {format_span(a.get(name))}  head {format_span(b.get(name))}"


def render(view):
    left, right = view["reference"], view["candidate"]
    a, b = view["reference_scores"], view["candidate_scores"]
    yield f"{view['case']}  {view['pool']}  K={view['budget']}  {left} -> {right}"
    for name, score in ((left, a), (right, b)):
        yield (
            f"{name}  {len(score['affected_picks'])}/{len(score['picks'])} draft affected"
            f"  {len(score['missed_affected'])} missed"
        )
    yield "Ranks include picks outside the budget. A dash means no recommendation."
    for row in view["rows"]:
        old, new = row["reference"], row["candidate"]
        rank = f"{old['rank'] or '-'} -> {new['rank'] or '-'}"
        yield f"\n{row['status']}  {rank}  {row['test']}  [{row['label']}]"
        summaries = [list(describe(x)) for x in (old, new)]
        items = (
            [("both", summaries[0])]
            if summaries[0] == summaries[1]
            else zip((left, right), summaries, strict=True)
        )
        for engine, lines in items:
            yield f"  {engine}  " + ("\n    ".join(lines))
    if not view["rows"]:
        yield "No recommendations in this pool for either engine."
    if view["source_review"]:
        yield "\nSeparate source review"
        for role, trace in sorted(view["source_review"].items()):
            yield f"  {role}  {trace['test']}  {trace['rationale']}"
            yield f"    base {format_span(trace['base'])}  head {format_span(trace['head'])}"


def main(argv=None, *, cases=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in dict(
        case="aioretry_policy",
        budget="5",
        pool="unchanged",
        reference="policy",
        candidate="successor",
        format="text",
    ).items():
        choices = {"budget": LIMITS, "pool": POOLS, "format": ("text", "json")}.get(key)
        parser.add_argument(
            "--" + key,
            default=os.getenv(key.upper()) or default,
            choices=choices,
            help=f"Default {default}. Can also set {key.upper()}.",
        )
    args = vars(parser.parse_args(argv))
    fmt = args.pop("format")
    if fmt not in ("text", "json"):
        parser.error("Use text or json for FORMAT")
    if cases is None:
        from scripts.evaluate_policy_transfer import first

        cases = first()["cases"]
    try:
        view = compare(cases, **args)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(view, indent=2, sort_keys=True) if fmt == "json" else "\n".join(render(view)))


if __name__ == "__main__":
    main()

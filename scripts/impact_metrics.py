"""Label-free experimental ordering. Only score after all orders are fixed."""

from collections import Counter, defaultdict

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.transfer_scores import LIMITS, POOLS

REFERENCES = ("shipped", "async", "policy", "transfer")
SLICES = ("constructor", "response", "exits", "dependency", "ranking")
ENGINES = (*REFERENCES, *SLICES, "combined")


def priority(sid, witnesses, proof, responses):
    """One best witness per definition. Never award additive points for overlap."""
    w = witnesses[sid]
    outcome = responses.get(sid, {}).get("after", {}).get("outcome")
    if w["kind"] == "direct":
        return 0
    if outcome in {"delay", "decision"}:
        return 1
    if outcome in {"setup", "bypass"} or sid in proof:
        return 2
    return 3 if w["kind"] == "resolved" else 4


def order(witnesses, proof, responses, *, rank=True):
    return sorted(
        witnesses,
        key=lambda s: (
            priority(s, witnesses, proof, responses) if rank else 0,
            -witnesses[s]["score"],
            s,
        ),
    )


def view(labels, direct, ids, pool, k):
    require(
        pool in POOLS and k in LIMITS and len(ids) == len(set(ids)) and set(ids) <= labels.keys(),
        "Bad order, pool or budget",
    )
    eligible = {s: v for s, v in labels.items() if pool == "whole_head" or s not in direct}
    order = [s for s in ids if s in eligible]
    cap = len(order) if k == "all" else int(k)
    picks = order[:cap]
    result = budget.score_picks(eligible, picks, cap)
    unknown = [s for s in picks if eligible[s] == "unclassified"]
    ranks = [i for i, s in enumerate(picks, 1) if eligible[s] == "affected"]
    total = result["recall"]["denominator"]
    ap = None
    if total and set(eligible.values()) <= {"affected", "unaffected"}:
        ap = sum(hit / rank for hit, rank in enumerate(ranks, 1)) / total
    return dict(
        **result,
        unclassified_picks=unknown,
        first_affected_rank=ranks[0] if ranks else None,
        reciprocal_rank=(1 / ranks[0] if ranks else 0.0) if total else None,
        average_precision=ap,
        saturated=k != "all" and len(ranks) == cap,
    )


def score(case, name, pool, k):
    return view(case["labels"], case["direct"], case["orders"][name], pool, k)


def decision(cases, resources):
    losses, dropped, gains, weaker = [], [], [], []
    for cid, c in sorted(cases.items()):
        for ref in REFERENCES:
            lost = sorted(
                s
                for s in set(c["orders"][ref]) - set(c["orders"]["combined"])
                if c["labels"][s] != "unaffected"
            )
            if lost:
                dropped.append([cid, ref, lost])
        weaker.extend([cid, *entry] for entry in c.get("weaker", []))
        for pool in POOLS:
            for k in LIMITS:
                count = len(score(c, "combined", pool, k)["affected_picks"])
                changes = {
                    r: count - len(score(c, r, pool, k)["affected_picks"]) for r in REFERENCES
                }
                if min(changes.values()) < 0:
                    losses.append([cid, pool, k, changes])
                if min(changes.values()) > 0 and c["population"] == "stage-b":
                    gains.append([cid, pool, k, changes])
    blockers = []
    if not gains:
        blockers.append("No common Stage B gain")
    if dropped or weaker or losses:
        blockers.append("Regression in protected selections, witnesses or budget hits")
    if not resources or not all(r["passed"] for r in resources.values()):
        blockers.append("Resource gate")
    return dict(
        eligible=not blockers,
        blockers=blockers,
        protected_losses=dropped,
        weaker=weaker,
        budget_losses=losses,
        fresh_gains=gains,
    )


def aggregate(cases):
    """Micro counts within populations. Macro ranking metrics include eligible zero-hit cases."""
    summary = defaultdict(Counter)
    for _, c in sorted(cases.items()):
        for pool in POOLS:
            for k in LIMITS:
                reference = score(c, "transfer", pool, k)
                for name in sorted(c["orders"]):
                    row = score(c, name, pool, k)
                    delta = len(row["affected_picks"]) - len(reference["affected_picks"])
                    counts = Counter({key: len(v) for key, v in row.items() if isinstance(v, list)})
                    counts.update(
                        cases=1, saturated=int(row["saturated"]), unused_slots=row["unused_slots"]
                    )
                    counts["improved" if delta > 0 else "regressed" if delta < 0 else "tied"] += 1
                    for metric in ("reciprocal_rank", "average_precision"):
                        if row[metric] is not None:
                            counts[metric] += row[metric]
                            counts[metric + "_cases"] += 1
                    for group in {c["population"], c["repository"]}:
                        summary[group, name, pool, k].update(counts)
    totals = {}
    for (group, name, pool, k), counts in sorted(summary.items()):
        tp = counts["affected_picks"]
        row = dict(counts)
        for metric in ("reciprocal_rank", "average_precision"):
            n = counts[metric + "_cases"]
            row["mean_" + metric] = counts[metric] / n if n else None
            row.pop(metric, None)
        row.update(
            precision=budget.ratio(tp, tp + counts["unnecessary_picks"]),
            recall=budget.ratio(tp, tp + counts["missed_affected"]),
        )
        totals.setdefault(group, {}).setdefault(name, {}).setdefault(pool, {})[k] = row
    return totals

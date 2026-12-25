"""Projection arithmetic only. The engines never receive review data."""

from scripts import impact_metrics
from scripts.transfer_scores import LIMITS, POOLS, delta

REFERENCES = (*impact_metrics.REFERENCES, "http")
ARMS = (*REFERENCES, "body", "companion", "combined")


def compare(case, reference, candidate, pool, k):
    a, b = (impact_metrics.score(case, name, pool, k) for name in (reference, candidate))
    return dict(
        reference=a,
        candidate=b,
        **delta(a, b),
        removed=[s for s in a["picks"] if s not in case["orders"][candidate]],
        precision_win=(
            set(a["affected_picks"]) <= set(b["affected_picks"])
            and len(b["unnecessary_picks"]) < len(a["unnecessary_picks"])
        ),
    )


def exchanges(case):
    """Empty deltas are implicit. Both complete orders and every label are retained."""
    changes = []
    for arm in ("body", "companion", "combined"):
        for ref in ("shipped", "http"):
            if case["orders"][ref] == case["orders"][arm]:
                continue
            for pool in POOLS:
                for k in LIMITS:
                    diff = compare(case, ref, arm, pool, k)
                    if diff["entered"] or diff["displaced"]:
                        changes.append([ref, arm, pool, k, diff["entered"], diff["displaced"]])
    return changes


def decision(cases, resources_pass):
    dropped, losses, weaker, gains, wins = [], [], [], [], []
    for cid, row in sorted(cases.items()):
        orders = row["orders"]
        for ref in REFERENCES:
            lost = sorted(
                s
                for s in set(orders[ref]) - set(orders["combined"])
                if row["labels"][s] != "unaffected"
            )
            if lost:
                dropped.append([cid, ref, lost])
        weaker.extend([cid, *entry] for entry in row["weaker"])
        for pool in POOLS:
            for k in LIMITS:
                counts = {
                    kref: len(impact_metrics.score(row, kref, pool, k)["affected_picks"])
                    for kref in (*REFERENCES, "combined")
                }
                change = {key: counts["combined"] - counts[key] for key in REFERENCES}
                if min(change.values()) < 0:
                    losses.append([cid, pool, k, change])
                if row["population"] == "fresh":
                    if min(change.values()) > 0:
                        gains.append([cid, pool, k, change])
                    if k == "all":
                        for ref in ("shipped", "http"):
                            if compare(row, ref, "combined", pool, k)["precision_win"]:
                                wins.append([cid, pool, ref])
    reasons = []
    if not gains:
        reasons.append("No strict affected-count gain over every reference on a fresh case")
    if dropped or losses or weaker:
        reasons.append("Regression in protected picks, witness quality or budget coverage")
    if not resources_pass:
        reasons.append("Resource gate")
    return dict(
        eligible=not reasons,
        blockers=reasons,
        protected_losses=dropped,
        budget_losses=losses,
        weaker=weaker,
        fresh_gains=gains,
        precision_wins=wins,
    )

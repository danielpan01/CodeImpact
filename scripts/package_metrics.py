"""Projection arithmetic only. The engines never receive review data."""

from scripts import impact_metrics
from scripts.transfer_scores import LIMITS, POOLS, delta

REFERENCES = (*impact_metrics.REFERENCES, "http", "scope")


SLICES = ("exports", "registry", "formatter", "combined")


ARMS = (*REFERENCES, *SLICES)


def table(case, pool, k):
    scores = {arm: impact_metrics.score(case, arm, pool, k) for arm in ARMS}
    comparisons = {}
    for ref in REFERENCES:
        a = scores[ref]
        for arm in SLICES:
            b = scores[arm]
            comparisons[ref + "-" + arm] = dict(
                **delta(a, b),
                removed=[s for s in a["picks"] if s not in case["orders"][arm]],
                affected_lost=[s for s in a["affected_picks"] if s not in b["picks"]],
                precision_win=precision(a, b),
            )
    return dict(scores=scores, comparisons=comparisons)


def precision(a, b):
    return set(a["affected_picks"]) <= set(b["affected_picks"]) and len(
        b["unnecessary_picks"]
    ) < len(a["unnecessary_picks"])


def views(report, source):
    return dict(
        version=1,
        review=report["review"],
        source=source,
        cases={
            cid: {pool: {k: table(row, pool, k) for k in LIMITS} for pool in POOLS}
            for cid, row in report["cases"].items()
        },
    )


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
                        for ref in REFERENCES:
                            if precision(
                                impact_metrics.score(row, ref, pool, k),
                                impact_metrics.score(row, "combined", pool, k),
                            ):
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

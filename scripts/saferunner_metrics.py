"""Scoring after prediction. Preserve lifecycle v1 denominators and protections."""

from collections import Counter
from itertools import product

from scripts import lifecycle_metrics as parent
from scripts import semantic_metrics as stats
from scripts.transfer_scores import LIMITS, POOLS

REFERENCES = (*parent.REFERENCES, "lifecycle")
CANDIDATES = ("safety", "configuration", "combined")
ARMS = (*REFERENCES, *CANDIDATES)


def score(case, arm, pool, k):
    v = stats.score(
        dict(labels=case["labels"], direct=case["direct"], orders={"shipped": case["orders"][arm]}),
        "shipped",
        pool,
        k,
        verify=True,
    )
    v["evidence"] = dict(Counter(case["categories"][arm][s] for s in v["picks"]))
    for name in ("uncertain", "unclassified"):
        v[name + "_omitted"] = v[name] - v[name + "_selected"]
    return v


def difference(case, ref, arm, a, b, k):
    previous = {s: i for i, s in enumerate(a["picks"], 1)}
    current = {s: i for i, s in enumerate(b["picks"], 1)}
    old, new = case["categories"][ref], case["categories"][arm]
    lost = sorted(set(a["affected_picks"]) - set(b["affected_picks"]))
    full = set(case["orders"][arm])
    return dict(
        entered=[s for s in current if s not in previous],
        recovered=sorted(set(b["affected_picks"]) - set(a["affected_picks"])),
        affected_lost=lost,
        removed=[s for s in previous if s not in full],
        displaced=[s for s in previous if s in full and s not in current],
        moved={
            s: [previous[s], i] for s, i in current.items() if s in previous and i != previous[s]
        },
        evidence={s: [old[s], new[s]] for s in current if s in previous and old[s] != new[s]},
        protected=[s for s in previous if s not in current and case["labels"][s] != "unaffected"],
        precision_win=k == "all" and a["fp"] > b["fp"] and not lost,
        affected_delta=b["tp"] - a["tp"],
    )


def delta(case, ref, arm, pool, k):
    return difference(case, ref, arm, score(case, ref, pool, k), score(case, arm, pool, k), k)


def decision(cases, fresh, resources):
    gains, losses, weaker, drops, restored, wins = [], [], [], [], [], []
    for cid, c in sorted(cases.items()):
        final = set(c["orders"]["combined"])
        weaker.extend([cid, *record] for record in c["weaker"])
        restored.extend([cid, s] for _, s in c["prior_exclusions"] if s in final)
        for ref in REFERENCES:
            before = set(c["orders"][ref])
            lost = sorted(s for s in before - final if c["labels"][s] != "unaffected")
            if lost:
                losses.append([cid, ref, lost])
            for s in sorted(before & final):
                if c["categories"][ref][s] in {
                    "resolved",
                    "direct",
                    "prior operation",
                    "lifecycle",
                    "conditional",
                } and c["categories"]["combined"][s] in {"unavailable", "mixed", "conservative"}:
                    weaker.append([cid, ref, s])
        for pool, k in product(POOLS, LIMITS):
            b = score(c, "combined", pool, k)
            diffs = {}
            for ref in REFERENCES:
                a = score(c, ref, pool, k)
                diffs[ref] = b["tp"] - a["tp"]
                if (
                    k == "all"
                    and b["fp"] < a["fp"]
                    and set(a["affected_picks"]) <= set(b["affected_picks"])
                ):
                    wins.append([cid, pool, ref, a["fp"] - b["fp"]])
            if min(diffs.values()) < 0:
                drops.append([cid, pool, k, diffs])
            if cid in fresh and min(diffs.values()) > 0:
                gains.append([cid, pool, k, diffs])
    return dict(
        strict_fresh_gains=gains,
        protected_losses=losses,
        affected_count_regressions=drops,
        precise_regressions=weaker,
        restored=restored,
        resources_pass=resources,
        precision_wins=wins,
        eligible_for_review=bool(
            gains and resources and not (losses or weaker or drops or restored)
        ),
    )

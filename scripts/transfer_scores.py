"""Exact picks before aggregation. Lists preserve analyzer order, including ties."""

from collections import Counter

from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget

POOLS = ("whole_head", "unchanged")
LIMITS = (*map(str, budget.BUDGETS), "all")


def scores(labels, direct, witnesses):
    order = sorted(witnesses, key=lambda sid: (-witnesses[sid]["score"], sid))
    require(order == list(witnesses) and set(order) <= labels.keys(), "Unknown or unordered pick")
    result = {}
    for pool in POOLS:
        draft = {s: v for s, v in labels.items() if pool == "whole_head" or s not in direct}
        ids = [s for s in order if s in draft]
        result[pool] = {}
        for k in LIMITS:
            size = len(ids) if k == "all" else int(k)
            picks = ids[:size]
            result[pool][k] = budget.score_picks(draft, picks, size) | {
                "unclassified_picks": [s for s in picks if draft[s] == "unclassified"],
                "explanations": dict(Counter(witnesses[s]["kind"] for s in picks)),
            }
    return result


def delta(old, new):
    before, after = old["picks"], new["picks"]
    return {
        "entered": [s for s in after if s not in before],
        "displaced": [s for s in before if s not in after],
        "affected_delta": len(new["affected_picks"]) - len(old["affected_picks"]),
    }


def compare(baseline, candidate):
    result = {}
    for pool in POOLS:
        result[pool] = {}
        for k in LIMITS:
            a, b = (r["pools"][pool][k] for r in (baseline, candidate))
            if a["picks"] != b["picks"]:
                result[pool][k] = delta(a, b)
    a, b = (r["witnesses"] for r in (baseline, candidate))
    result["changed_witnesses"] = sorted(s for s in a.keys() & b.keys() if a[s] != b[s])
    return result


def totals(cases, arm):
    """Pool micro counts without moving unused budget across case boundaries."""
    arms = [case["results"][case["arms"][arm]] for case in cases if arm in case["arms"]]
    pools = {}
    for pool in POOLS:
        views = pools[pool] = {}
        for k in LIMITS:
            rows = [a["pools"][pool][k] for a in arms]
            counts = Counter()
            kinds = Counter()
            for row in rows:
                counts.update({key: len(val) for key, val in row.items() if isinstance(val, list)})
                counts["unused_slots"] += row["unused_slots"]
                kinds.update(row["explanations"])
            hits = counts["affected_picks"]
            views[k] = dict(
                **counts,
                explanations=dict(kinds),
                precision=budget.ratio(hits, hits + counts["unnecessary_picks"]),
                recall=budget.ratio(hits, hits + counts["missed_affected"]),
            )
    return dict(cases=len(arms), pools=pools)


def aggregate(cases):
    groups = {}
    for cid, case in cases.items():
        for key in {"all", case["population"], case["repository"]}:
            groups.setdefault(key, []).append(cid)
    result = {}
    for key, ids in groups.items():
        group = [cases[c] for c in ids]
        names = sorted({a for case in group for a in case["arms"]})
        result[key] = dict(ids=sorted(ids), arms={n: totals(group, n) for n in names})
    return result

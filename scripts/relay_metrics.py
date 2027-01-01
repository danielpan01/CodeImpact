"""Evaluation only. Join draft judgments after the last arm has been ordered."""

import random
from collections import Counter, defaultdict
from statistics import quantiles

from scripts import compass_metrics as cm

REFERENCES = ("shipped", "isolated", "compass")
INDEXED = {
    "identity",
    "combined",
    "without_delivery",
    "without_django",
    "without_pyramid",
    "without_receiver",
    "without_optimization",
}


def delivery_sets(proofs):
    by_adapter = {"django": set(), "pyramid": set()}
    for sid, proof in proofs.items():
        by_adapter[proof["adapter"]].add(sid)
    enabled = dict.fromkeys(
        ("delivery", "combined", "without_identity", "without_receiver", "without_optimization"),
        frozenset(proofs),
    )
    for adapter, omitted in (("django", "pyramid"), ("pyramid", "django")):
        enabled[adapter] = enabled["without_" + omitted] = frozenset(by_adapter[adapter])
    return enabled


def frame(row, info, draft):
    prior = row["prior"]
    labels = info["labels"][draft]
    if set(labels) != set(prior["discovered"]) or not set(prior["direct"]) <= labels.keys():
        raise ValueError("Missing test classification")
    orders = row["orders"] | dict(all=sorted(labels), edited=sorted(prior["direct"]))
    return prior | dict(
        labels=labels,
        family=info["family"],
        orders=orders,
        deliveries=delivery_sets(row["delivery"]),
        strict={sid for sid, entry in row["identities"].items() if entry["verified"]},
    )


def profile(case, arm):
    layer = arm if arm in ("shipped", "all", "edited", "isolated") else "combined"
    return layer, arm in INDEXED, case["deliveries"].get(arm, frozenset())


def count(case, arm, pool, limit):
    order = case["orders"][arm]
    layer, indexed, requests = profile(case, arm)
    # Union before computing certified, conditional and fallback sets. A test
    # may have several independent reasons, but consumes exactly one slot.
    evidence = case | dict(proofs=set(case["proofs"]) | requests) if requests else case
    k = cm.count(evidence, order, pool, limit, layer)
    eligible = cm.pool(case, pool)
    picks = set([s for s in order if s in eligible][:limit])
    k["request"] = len(requests & picks)
    k["indexed"] = len(case["strict"] & picks) if indexed else 0
    return k


def protected_losses(cid, case, pool, limit):
    """Group losing arms by ID. An equally affected replacement never cancels a loss."""
    valid = cm.pool(case, pool)
    selected = {
        arm: set([s for s in order if s in valid][:limit]) for arm, order in case["orders"].items()
    }
    candidates = sorted(selected.keys() - set(REFERENCES) - {"all", "edited"})
    for ref in REFERENCES:
        for sid in sorted(selected[ref]):
            label = case["labels"][sid]
            if label == "unaffected":
                continue
            losing = [a for a in candidates if sid not in selected[a]]
            if losing:
                yield dict(
                    case=cid,
                    project=case["family"],
                    pool=pool,
                    cut=str(limit or "all"),
                    reference=ref,
                    test=sid,
                    label=label,
                    arms=losing,
                )


def subtract(left, right):
    return {k: None if v is None or right[k] is None else v - right[k] for k, v in left.items()}


def sensitivity(groups):
    references = ("shipped", "isolated", "compass")
    projects = sorted(groups["combined"])
    result = {}
    for name in references:
        before, after = groups[name], groups["combined"]
        x, y = Counter(), Counter()
        for p in projects:
            x.update(before[p])
            y.update(after[p])
        paired = {}
        for p in projects:
            a, b = x.copy(), y.copy()
            a.subtract(before[p])
            b.subtract(after[p])
            paired[p] = subtract(cm.rates(b), cm.rates(a))
        result[name] = dict(delta=subtract(cm.rates(y), cm.rates(x)), leave_one_out=paired)
    return result


def bootstrap(groups, draws=2000):
    """Paired, descriptive interval. Sample whole projects with replacement."""
    projects = sorted(groups["combined"])
    if len(projects) < 5:
        return None
    rng = random.Random(105)
    distributions = defaultdict(list)
    keys = ("precision", "recall", "f1", "reduction")
    for _ in range(draws):
        sample = rng.choices(projects, k=len(projects))
        ratios = {}
        for name in ("shipped", "isolated", "compass", "combined"):
            counts = Counter()
            for project in sample:
                counts.update(groups[name][project])
            ratios[name] = cm.rates(counts)
        for name in ratios:
            values = (
                ratios[name] if name == "combined" else subtract(ratios["combined"], ratios[name])
            )
            for key in keys:
                if (value := values[key]) is not None:
                    distributions[name + "." + key].append(value)
    intervals = {}
    for key, values in distributions.items():
        bounds = quantiles(values, n=40, method="inclusive") if len(values) >= 2 else [None]
        intervals[key] = [bounds[0], bounds[-1], len(values)]
    return dict(draws=draws, seed=105, projects=len(projects), intervals=intervals)


def compare(cases, frames, draft="first", *, intervals=False):
    joined = {k: frame(r, frames[k], draft) for k, r in sorted(cases.items())}
    summary = dict(tables={}, changes={}, protected_losses=[])
    for pool in cm.POOLS:
        cuts = summary["tables"][pool] = {}
        for limit in cm.CUTS:
            groups = defaultdict(lambda: defaultdict(Counter))
            for cid, case in joined.items():
                summary["protected_losses"].extend(protected_losses(cid, case, pool, limit))
                cache = {}
                for arm, order in case["orders"].items():
                    # Only identical queues with identical evidence can share counts.
                    key = profile(case, arm), tuple(order)
                    if key not in cache:
                        cache[key] = count(case, arm, pool, limit)
                    groups[arm][case["family"]].update(cache[key])
            cuts[str(limit or "all")] = {a: cm.summary(g) for a, g in sorted(groups.items())}
            if pool == "unchanged" and limit is None:
                summary.update(
                    projects=dict(groups),
                    sensitivity=sensitivity(groups),
                    bootstrap=bootstrap(groups) if intervals else None,
                )
    for arm in ("combined", "django", "pyramid", "shared", "receiver", "identity"):
        summary["changes"][arm] = cm.paired(joined, arm, "compass")
    return summary

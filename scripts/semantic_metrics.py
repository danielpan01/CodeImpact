"""Independent arithmetic over completed orders. Labels never reach inference."""

from collections import Counter, defaultdict
from itertools import product
from statistics import mean

from codeimpact.real_evaluate import require
from scripts import impact_metrics
from scripts.semantic_engine import ARMS as SUCCESSORS
from scripts.semantic_study import REFERENCES
from scripts.transfer_scores import LIMITS, POOLS

ARMS = (*REFERENCES, *SUCCESSORS)
PRIMARY = ("shipped", "receivers", "combined")
FRESH = {"general", "enriched"}
LABELS = ("affected", "unaffected", "uncertain", "unclassified")
COUNTS = (
    "eligible",
    "direct",
    "selected",
    "tp",
    "fp",
    "tn",
    "fn",
    "affected",
    "unaffected",
    "uncertain",
    "unclassified",
    "uncertain_selected",
    "unclassified_selected",
    "saturated",
)


def ratio(n, d):
    return dict(numerator=n, denominator=d, value=n / d if d else None)


def measures(row):
    hit, miss, error = row["tp"], row["fn"], row["fp"]
    return dict(
        precision=ratio(hit, hit + error),
        recall=ratio(hit, hit + miss),
        f1=(2 * hit / (2 * hit + error + miss)) if hit + error and hit + miss else None,
    )


def witness(case, arm, sid):
    if sid not in case["orders"][arm]:
        return None
    if arm == "receivers":
        return case["receiver_witnesses"].get(sid)
    if arm not in SUCCESSORS:
        return None
    record = case["semantic"].get(sid)
    if arm in ("combined", "dependencies") or record and record["kind"] == arm:
        return case["witnesses"].get(sid)
    return case["receiver_witnesses"].get(sid)


def category(case, arm, sid):
    if arm in REFERENCES[:-1]:
        return case.get("categories", {}).get(arm, {}).get(sid, "unavailable")
    item = witness(case, arm, sid)
    if not item:
        return "unavailable"
    if item["kind"] == "resolved" and item["path_revision"] == "both":
        if sid in case.get("inherited_operations", []):
            return "prior operation"
        row = case["semantic"].get(sid)
        if (
            row
            and row["action"] in ("upgrade", "add")
            and arm in (row["kind"], "combined", "dependencies")
        ):
            return row["kind"]
    return item["kind"]


def score(case, arm, pool, k, *, verify=False):
    labels = case["labels"]
    direct = set(case["direct"])
    order = case["orders"][arm]
    require(
        pool in POOLS
        and k in LIMITS
        and set(labels.values()) <= set(LABELS)
        and direct <= labels.keys()
        and len(direct) == len(case["direct"])
        and len(set(order)) == len(order)
        and set(order) <= labels.keys(),
        "Invalid pool or order",
    )
    eligible = labels.keys() - (direct if pool == "unchanged" else set())
    counts = Counter(labels[s] for s in eligible)
    picks = [s for s in order if s in eligible]
    cap = len(picks) if k == "all" else int(k)
    picks = picks[:cap]
    groups = {label: [s for s in picks if labels[s] == label] for label in LABELS}
    ranks = [i for i, s in enumerate(picks, 1) if labels[s] == "affected"]
    hits = len(ranks)
    total = counts["affected"]
    fp = len(groups["unaffected"])
    unknown = counts["uncertain"] + counts["unclassified"]
    prec_sum = sum(i / r for i, r in enumerate(ranks, 1))
    evidence = Counter(category(case, arm, s) for s in picks)
    row = dict(
        discovered=len(labels),
        direct=len(direct),
        unchanged=len(labels) - len(direct),
        eligible=len(eligible),
        selected=len(picks),
        **{k: counts[k] for k in LABELS},
        tp=hits,
        fp=fp,
        fn=total - hits,
        tn=counts["unaffected"] - fp,
        uncertain_selected=len(groups["uncertain"]),
        unclassified_selected=len(groups["unclassified"]),
        picks=picks,
        affected_picks=groups["affected"],
        unnecessary_picks=groups["unaffected"],
        missed_affected=sorted(s for s in eligible - set(picks) if labels[s] == "affected"),
        uncertain_picks=groups["uncertain"],
        unclassified_picks=groups["unclassified"],
        unused_slots=cap - len(picks),
        saturated=k != "all" and hits == cap,
        first_affected_rank=ranks[0] if ranks else None,
        reciprocal_rank=(1 / ranks[0] if ranks else 0.0) if total else None,
        average_precision=prec_sum / total if total and not unknown else None,
        evidence=dict(evidence),
    )
    row.update(measures(row))
    if verify:
        prior = impact_metrics.score(case, arm, pool, k)
        require(prior == {n: row[n] for n in prior}, "Independent budget accounting drift")
    return row


def difference(case, ref, arm, a, b, k):
    old, new = a["picks"], b["picks"]
    retained = set(old) & set(new)
    missing = set(a["affected_picks"]) - set(b["affected_picks"])
    gain = set(b["affected_picks"]) - set(a["affected_picks"])
    full = set(case["orders"][arm])
    changed = {
        s: [category(case, ref, s), category(case, arm, s)]
        for s in sorted(retained)
        if category(case, ref, s) != category(case, arm, s)
    }
    return dict(
        entered=[s for s in new if s not in retained],
        removed=[s for s in old if s not in full],
        displaced=[s for s in old if s in full and s not in retained],
        affected_delta=len(gain) - len(missing),
        affected_lost=sorted(missing),
        recovered=sorted(gain),
        retained=[s for s in new if s in retained],
        evidence_changes=changed,
        moved={
            s: [old.index(s) + 1, i]
            for i, s in enumerate(new, 1)
            if s in retained and old.index(s) + 1 != i
        },
        precision_win=k == "all" and not missing and a["fp"] > b["fp"],
        affected_exchange=bool(gain) and len(missing) == len(gain),
    )


def compare(case, ref, arm, pool, k):
    return difference(case, ref, arm, score(case, ref, pool, k), score(case, arm, pool, k), k)


def aggregate(rows):
    totals = {x: sum(r[x] for r in rows) for x in COUNTS}
    evidence = Counter()
    for r in rows:
        evidence.update(r["evidence"])
    macro = {}
    for name in ("precision", "recall", "f1", "average_precision", "reciprocal_rank"):
        data = [r[name]["value"] if name in {"precision", "recall"} else r[name] for r in rows]
        valid = [v for v in data if v is not None]
        macro[name] = dict(value=mean(valid) if valid else None, defined=len(valid))
    return dict(cases=len(rows), **totals, **measures(totals), macro=macro, evidence=dict(evidence))


def mechanisms(c):
    source = c.get("mechanisms") or [c.get("kind") or "other"]
    if isinstance(source, str):
        source = [source]
    return sorted(set(source))


def groups(cases):
    groups = defaultdict(list)
    for cid, c in sorted(cases.items()):
        pop = c["population"]
        group = "fresh" if pop in FRESH else "development"
        for name in (
            group,
            "population/" + pop,
            group + "/repository/" + c["repository"],
            *(group + "/mechanism/" + v for v in mechanisms(c)),
        ):
            groups[name].append(cid)
    return groups


def summaries(cases, arms=PRIMARY):
    buckets = groups(cases)
    result = {}
    for pool, k, arm in product(POOLS, LIMITS, arms):
        views = {cid: score(c, arm, pool, k) for cid, c in cases.items()}
        for name, ids in buckets.items():
            result.setdefault(name, {}).setdefault(pool, {}).setdefault(k, {})[arm] = aggregate(
                [views[cid] for cid in ids]
            )
    return result


def decision(cases, resource_pass):
    losses, dropped, gains, wins, weaker, restored = [], [], [], [], [], []
    for cid, c in sorted(cases.items()):
        selected = set(c["orders"]["combined"])
        weaker.extend([cid, *item] for item in c.get("weaker", []))
        restored.extend([cid, s] for _, s in c.get("prior_exclusions", []) if s in selected)
        for ref in REFERENCES:
            bad = sorted(
                s for s in set(c["orders"][ref]) - selected if c["labels"][s] != "unaffected"
            )
            if bad:
                dropped.append([cid, ref, bad])
            for s in sorted(selected.intersection(c["orders"][ref])):
                if category(c, ref, s) in {"direct", "resolved", "prior operation"} and category(
                    c, "combined", s
                ) in {"mixed", "conservative", "unavailable"}:
                    weaker.append([cid, ref, s])
        for pool, k in product(POOLS, LIMITS):
            b = score(c, "combined", pool, k)
            counts = {}
            for ref in REFERENCES:
                a = score(c, ref, pool, k)
                counts[ref] = b["tp"] - a["tp"]
                if (
                    k == "all"
                    and b["fp"] < a["fp"]
                    and set(a["affected_picks"]) <= set(b["affected_picks"])
                ):
                    wins.append([cid, pool, ref, a["fp"] - b["fp"]])
            if min(counts.values()) < 0:
                losses.append([cid, pool, k, counts])
            if c["population"] in FRESH and min(counts.values()) > 0:
                gains.append([cid, pool, k, counts])
    return dict(
        strict_fresh_gains=gains,
        precision_wins=wins,
        protected_losses=dropped,
        affected_count_regressions=losses,
        precise_regressions=weaker,
        restored=restored,
        resources_pass=resource_pass,
        eligible_for_review=bool(
            gains and resource_pass and not (losses or dropped or weaker or restored)
        ),
    )


def sensitivity(cases, ref, pool, k):
    """Pair projects, never tests. Retain raw differences and all leave-one-out totals."""
    repos = defaultdict(Counter)
    for c in cases.values():
        if c["population"] not in FRESH:
            continue
        a, b = (score(c, arm, pool, k) for arm in (ref, "combined"))
        repos[c["repository"]].update(
            {
                key: b[key] - a[key]
                for key in ("tp", "fp", "uncertain_selected", "unclassified_selected")
            }
        )
    totals = Counter()
    for row in repos.values():
        totals.update(row)
    return dict(
        paired=dict(repos),
        omit={name: {k: totals[k] - r[k] for k in totals} for name, r in repos.items()},
    )

"""Draft-only micro, project macro, paired and leave-one-project-out measurements."""

from collections import Counter, defaultdict
from statistics import fmean

from codeimpact.real_evaluate import require

CUTS = (1, 3, 5, 10, None)
POOLS = ("whole", "unchanged", "edited")
LABELS = {"affected", "unaffected", "uncertain", "unclassified"}


def pool(frame, name):
    direct = set(frame["direct"])
    return {s for s in frame["labels"] if name == "whole" or (s in direct) == (name == "edited")}


def profile(arm):
    if arm in ("all", "edited", "shipped"):
        return arm
    if arm in ("fixture", "factory", "entry", "combined", "ranked"):
        return "entry"
    return "prior"


def count(frame, order, name, cut, arm="combined"):
    labels = frame["labels"]
    require(len(set(order)) == len(order) and set(order) <= labels.keys(), "Bad order")
    tests = pool(frame, name)
    picks = [s for s in order if s in tests][:cut]
    picked = Counter(labels[s] for s in picks)
    all_ = Counter(labels[s] for s in tests)
    require(set(all_) <= LABELS, "Unknown judgment")
    layer = profile(arm)
    kinds = (
        frame["shipped_kinds"]
        if layer == "shipped"
        else {}
        if layer in ("all", "edited")
        else frame["kinds"]
    )
    inherited = frame["reach"] if layer in ("entry", "prior") else {}
    additions = set(frame["proofs"]) if layer == "entry" else set()
    precise = (set(frame["direct"]) if layer != "all" else set()) | inherited.keys() | additions
    conditional = {s for s, t in inherited.items() if t == "conditional"} | additions
    return Counter(
        cases=1,
        tests=len(tests),
        selected=len(picks),
        capacity=min(len(tests), cut or len(tests)),
        tp=picked["affected"],
        fp=picked["unaffected"],
        fn=all_["affected"] - picked["affected"],
        tn=all_["unaffected"] - picked["unaffected"],
        uncertain=picked["uncertain"],
        unclassified=picked["unclassified"],
        unknown=all_["unclassified"],
        disputed=all_["uncertain"],
        fallback=sum(s not in precise and kinds.get(s) == "conservative" for s in picks),
        certified=len(precise.intersection(picks)),
        conditional=len(conditional.intersection(picks)),
    )


def ratio(n, d):
    return n / d if d else None


def rates(row):
    t, f, n, b = [row[k] for k in ("tp", "fp", "fn", "tn")]
    s = row["selected"]
    return dict(
        precision=ratio(t, t + f),
        recall=ratio(t, t + n),
        f1=ratio(2 * t, 2 * t + f + n) if t + f and t + n else None,
        specificity=ratio(b, b + f),
        fpr=ratio(f, b + f),
        fnr=ratio(n, t + n),
        selection=ratio(s, row["tests"]),
        reduction=ratio(row["tests"] - s, row["tests"]),
        utilization=ratio(s, row["capacity"]),
        coverage=ratio(row["certified"], s),
        fallback_rate=ratio(row["fallback"], s),
    )


def summary(rows):
    total = Counter()
    for row in rows.values():
        total.update(row)
    micro = rates(total)
    by_project = [rates(r) for r in rows.values()]
    macro = {}
    for key in micro:
        values = [r[key] for r in by_project if r[key] is not None]
        macro[key] = dict(mean=fmean(values) if values else None, n=len(values))
    return dict(counts=dict(total), micro=micro, macro=macro)


def join(predictions, frames, draft):
    joined = {}
    for cid, p in predictions.items():
        info = frames[cid]
        labels = info["labels"][draft]
        require(
            set(p["discovered"]) == labels.keys(), "Judgments must cover the discovery population"
        )
        require(set(p["direct"]) <= labels.keys(), "Unexpected edit")
        orders = p["orders"] | dict(all=sorted(labels), edited=sorted(p["direct"]))
        joined[cid] = p | dict(family=info["family"], labels=labels, orders=orders)
    return joined


def tables(joined):
    out = {}
    for name in POOLS:
        groups = out[name] = {}
        # Equal orders use one count per case/cut, across arms with exactly the same evidence.
        for limit in CUTS:
            by_arm = defaultdict(lambda: defaultdict(Counter))
            for case in joined.values():
                results = {}
                for arm, order in case["orders"].items():
                    key = (profile(arm), tuple(order))
                    if key not in results:
                        results[key] = count(case, order, name, limit, arm)
                    by_arm[arm][case["family"]].update(results[key])
            totals = {arm: summary(rows) for arm, rows in sorted(by_arm.items())}
            groups[str(limit or "all")] = totals
    return out


def paired(joined, arm="combined", before="isolated"):
    """Classified movement at each change, before aggregation. Includes budget displacement."""
    changed = []
    for cid, case in sorted(joined.items()):
        earlier, after = case["orders"][before], case["orders"][arm]
        if earlier == after:
            continue
        labels = case["labels"]
        for name in POOLS:
            valid = pool(case, name)
            left, right = ([s for s in x if s in valid] for x in (earlier, after))
            for cut in CUTS:
                old, new = left[:cut], right[:cut]
                if old == new:
                    continue
                plus = [s for s in new if s not in old]
                minus = [s for s in old if s not in new]
                delta = Counter(labels[s] for s in plus)
                delta.subtract(labels[s] for s in minus)
                changed.append(
                    dict(
                        case=cid,
                        project=case["family"],
                        pool=name,
                        cut=cut or "all",
                        moved={
                            sid: [old.index(sid) + 1, new.index(sid) + 1]
                            for sid in old
                            if sid in new and old.index(sid) != new.index(sid)
                        },
                        gained=plus,
                        lost=minus,
                        displaced=[s for s in minus if s in right],
                        delta=dict(delta),
                        protected=[s for s in minus if labels[s] != "unaffected"],
                    )
                )
    return changed


def clusters(joined):
    """Paired project contributions and exact leave-one-cluster-out ranges."""
    projects = defaultdict(lambda: defaultdict(Counter))
    totals = defaultdict(Counter)
    for row in joined.values():
        for name in ("shipped", "metaclass", "isolated", "combined"):
            counts = count(row, row["orders"][name], "unchanged", None, name)
            projects[row["family"]][name].update(counts)
            totals[name].update(counts)
    without = []
    for project, data in sorted(projects.items()):
        stats = {}
        for arm in ("isolated", "combined"):
            counts = totals[arm].copy()
            counts.subtract(data[arm])
            stats[arm] = rates(counts)
        without.append(
            [
                project,
                {
                    k: stats["combined"][k] - v
                    if v is not None and stats["combined"][k] is not None
                    else None
                    for k, v in stats["isolated"].items()
                },
            ]
        )
    return dict(projects=dict(projects), leave_one_out=without)

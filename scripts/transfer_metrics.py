"""Paired, per-project scoring of the frozen Milestone 6 observations."""

from collections import Counter
from statistics import fmean

from codeimpact.real_evaluate import require

ARMS = ("shipped", "compass", "relay", "literal", "conditional", "review")
CUTS = (1, 3, 5, 10, None)
POOLS = ("whole", "unchanged", "edited")


def picks(order, labels, direct, pool, cut):
    require(len(set(order)) == len(order) and set(order) <= labels.keys(), "Invalid order")
    require(pool in POOLS and direct <= labels.keys(), "Invalid pool")
    included = {s for s in labels if pool == "whole" or (s in direct) == (pool == "edited")}
    return included, [s for s in order if s in included][:cut]


def count(labels, included, selected):
    population = Counter(labels[s] for s in included)
    require(population.keys() <= {"affected", "unaffected", "uncertain"}, "Unknown judgment")
    chosen = Counter(labels[s] for s in selected)
    return Counter(
        tp=chosen["affected"],
        fp=chosen["unaffected"],
        fn=population["affected"] - chosen["affected"],
        tn=population["unaffected"] - chosen["unaffected"],
        uncertain=chosen["uncertain"],
        unselected_uncertain=population["uncertain"] - chosen["uncertain"],
    )


def rates(row):
    tp, fp, fn = (row[key] for key in ("tp", "fp", "fn"))
    return {
        k: n / d if d else None
        for k, n, d in (
            ("precision", tp, tp + fp),
            ("recall", tp, tp + fn),
            ("f1", 2 * tp, 2 * tp + fp + fn),
        )
    }


def paired(rows, labels, pool, cut):
    """Compare identities within each project before adding counts across projects."""
    totals = {arm: Counter() for arm in ARMS}
    projects = {}
    for cid, observation in rows.items():
        truth = labels[cid]
        direct = set(observation["direct"])
        selected = {}
        counts = {}
        for arm in ARMS:
            universe, order = picks(observation["orders"][arm], truth, direct, pool, cut)
            selected[arm] = order
            counts[arm] = count(truth, universe, order)
            totals[arm].update(counts[arm])
        protected = {s for s in selected["relay"] if truth[s] != "unaffected"}
        protected.update(set(observation["protected"]) & set(selected["relay"]))
        for arm in ("literal", "conditional", "review"):
            require(protected.issubset(selected[arm]), f"Protected loss at {cid}/{pool}/{cut}")
        projects[cid] = counts

    summaries = {}
    for arm in ARMS:
        means = {}
        for key in ("precision", "recall", "f1"):
            values = [rates(scores[arm])[key] for scores in projects.values()]
            defined = [v for v in values if v is not None]
            means[key] = dict(defined=len(defined), mean=fmean(defined) if defined else None)
        summaries[arm] = dict(counts=totals[arm], micro=rates(totals[arm]), macro=means)
    return summaries, projects


def summarize(records, notes):
    require(records.keys() == notes.keys(), "Incomplete journal")
    groups = {}
    for name in ("pooled", "general", "enriched"):
        ids = [k for k in sorted(notes) if name == "pooled" or notes[k]["population"] == name]
        failures = {k: records[k]["error"] for k in ids if "error" in records[k]}
        rows = {k: records[k] for k in ids if k not in failures}
        truth = {k: {t: v["label"] for t, v in notes[k]["labels"].items()} for k in ids}
        table = {}
        for pool in POOLS:
            table[pool] = {}
            for cut in CUTS:
                totals, by_case = paired(rows, truth, pool, cut)
                table[pool][str(cut or "all")] = totals
                if pool == "unchanged" and cut is None:
                    per_project = by_case
        whole = table["unchanged"]["all"]
        without = {}
        for cid, project in per_project.items():
            without[cid] = {}
            for arm in ("shipped", "compass", "relay", "review"):
                counts = Counter(whole[arm]["counts"])
                counts.subtract(project[arm])
                without[cid][arm] = dict(counts=counts, rates=rates(counts))
        groups[name] = dict(
            admitted=len(ids),
            completed=len(rows),
            failures=failures,
            definitions=sum(len(truth[k]) for k in ids),
            scored_definitions=sum(len(truth[k]) for k in rows),
            scores=table,
            projects=per_project,
            leave_one_out=without,
            changed_orders=[
                k for k, r in rows.items() if r["orders"]["relay"] != r["orders"]["review"]
            ],
            recall_wins=[k for k, v in per_project.items() if v["review"]["tp"] > v["relay"]["tp"]],
            precision_wins=[
                k for k, v in per_project.items() if v["review"]["fp"] < v["relay"]["fp"]
            ],
        )
    return groups

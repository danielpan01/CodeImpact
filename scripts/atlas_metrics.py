"""Exact, label-side projections and clustered comparisons of completed engine orders."""

import random
from collections import Counter, defaultdict
from itertools import product
from statistics import fmean

from codeimpact.real_evaluate import require
from scripts import saferunner_metrics as parent
from scripts.atlas_engine import ARMS as OPTIONS
from scripts.atlas_engine import STRONG
from scripts.atlas_study import ARMS, REFERENCES, SKIP
from scripts.semantic_metrics import COUNTS, measures, ratio
from scripts.transfer_scores import LIMITS, POOLS

CONTROL = "safe_runner"
DECISIONS = ("positive", "exclusion", "ranking", "combined", "conditional")
PAIRS = tuple(
    dict.fromkeys(
        [
            *((CONTROL, k) for k in OPTIONS),
            *((r, "combined") for r in REFERENCES),
            ("combined", "ranking"),
            ("combined", "conditional"),
            ("positive", "combined"),
        ]
    )
)
POINTS = tuple(product(POOLS, LIMITS))
CORE = ("shipped", "receivers", "semantic", "lifecycle", CONTROL, *DECISIONS)
DRAWS = 2000
SEED = 438


def derived(v):
    total = sum(v[k] for k in ("tp", "fp", "tn", "fn"))
    v["accuracy"] = ratio(v["tp"] + v["tn"], total)
    v["fraction"] = ratio(v["selected"], v["eligible"])
    v["reduction"] = ratio(v["eligible"] - v["selected"], v["eligible"])
    for label in ("uncertain", "unclassified"):
        v[label + "_omitted"] = v[label] - v[label + "_selected"]
    return v


def cells(c):
    # Only identical order + evidence category vectors can share a view.
    distinct = {}
    equiv = {}
    for arm in ARMS:
        o = c["orders"][arm]
        categories = c["categories"][arm]
        require(set(o) == categories.keys(), "Missing evidence category")
        key = tuple((s, categories[s]) for s in o)
        equiv[arm] = distinct.setdefault(key, arm)
    result = dict(views=[], lookup={}, differences={})
    views = result["views"]
    for pool, k in POINTS:
        ids = result["lookup"].setdefault(pool, {}).setdefault(k, {})
        for arm in distinct.values():
            v = derived(parent.score(c, arm, pool, k))
            v["first_operation"] = next(
                (
                    i
                    for i, s in enumerate(v["picks"], 1)
                    if c["categories"][arm][s]
                    in STRONG | {"plugin", "factory", "registration", "framework"}
                ),
                None,
            )
            v["direct_picks"] = [s for s in v["picks"] if s in c["direct"]]
            ids[arm] = len(views)
            views.append(v)
        ids.update({a: ids[x] for a, x in equiv.items()})
        deltas = result["differences"].setdefault(pool, {}).setdefault(k, {})
        for ref, arm in PAIRS:
            if ids[ref] == ids[arm]:
                continue
            a, b = views[ids[ref]], views[ids[arm]]
            d = parent.difference(c, ref, arm, a, b, k)
            if not any(d[n] for n in ("entered", "removed", "displaced", "moved", "evidence")):
                continue
            d["removed_unaffected"] = [s for s in d["removed"] if c["labels"][s] == "unaffected"]
            d["new_unaffected"] = [s for s in d["entered"] if c["labels"][s] == "unaffected"]
            d["displaced_labels"] = {s: c["labels"][s] for s in d["displaced"]}
            deltas[ref + "/" + arm] = d
    return result


def view(cell, arm, pool="unchanged", k="all"):
    return cell["views"][cell["lookup"][pool][k][arm]]


def gate(cases, matrix, fresh, arm, resources):
    gain = []
    weaker = []
    losses = []
    drops = []
    precision = []
    restored = []
    dev_benefit = set()
    for cid, c in sorted(cases.items()):
        chosen = set(c["orders"][arm])
        prior = c["reference"]
        cell = matrix[cid]
        weaker.extend([cid, *v] for v in prior["weaker"])
        restored.extend([cid, s] for _, s in prior["prior_exclusions"] if s in chosen)
        for ref in REFERENCES:
            before = set(c["orders"][ref])
            missing = sorted(s for s in before - chosen if c["labels"][s] != "unaffected")
            if missing:
                losses.append([cid, ref, missing])
            low = {"unavailable", "mixed", "conservative"}
            for s in sorted(before & chosen):
                if c["categories"][ref][s] not in low and c["categories"][arm][s] in low:
                    weaker.append([cid, ref, s])
        for pool, k in POINTS:
            current = view(cell, arm, pool, k)
            margins = {ref: current["tp"] - view(cell, ref, pool, k)["tp"] for ref in REFERENCES}
            for ref, n in margins.items():
                if n < 0:
                    drops.append([cid, ref, pool, k, n])
            if cid in fresh and min(margins.values()) > 0:
                gain.append([cid, pool, k, margins])
            compare = view(cell, CONTROL, pool, k)
            win = current["fp"] < compare["fp"] and set(compare["affected_picks"]) <= set(
                current["affected_picks"]
            )
            if k == "all" and win:
                precision.append([cid, pool, compare["fp"] - current["fp"]])
            if (win or margins[CONTROL] > 0) and cid not in fresh and c["population"] not in SKIP:
                dev_benefit.add(c["repository"])
    breadth = {cases[cid]["repository"] for cid, *_ in gain}
    breadth.update(cases[cid]["repository"] for cid, *_ in precision if cid in fresh)
    blockers = [
        message
        for message, ok in (
            ("No strict common fresh gain", gain),
            ("No demonstrated development benefit", dev_benefit),
            ("Fresh benefit in fewer than two projects", len(breadth) > 1),
            ("Protected uncapped loss", not losses),
            ("Affected count drop", not drops),
            ("Weaker retained evidence", not weaker),
            ("Restored exclusion", not restored),
            ("Resource thresholds not passed", resources),
            ("Explicit external scenario only", arm != "conditional"),
        )
        if not ok
    ]
    return dict(
        strict_fresh_gains=gain,
        protected_losses=losses,
        affected_count_regressions=drops,
        precise_regressions=weaker,
        restored=restored,
        precision_wins=precision,
        resources_pass=resources,
        development_benefits=sorted(dev_benefit),
        fresh_benefits=sorted(breadth),
        blockers=blockers,
        eligible_for_review=not blockers,
    )


def rate(x):
    return x["value"] if isinstance(x, dict) else x


def bounds(v):
    # Unknowns may all be positives outside the selected set, or inside it.
    taken = v["uncertain_selected"] + v["unclassified_selected"]
    omitted = v["uncertain_omitted"] + v["unclassified_omitted"]
    hits, total = v["tp"], v["affected"]
    return dict(
        precision=[ratio(hits, v["selected"]), ratio(hits + taken, v["selected"])],
        recall=[ratio(hits, total + omitted), ratio(hits + taken, total + taken)],
    )


def aggregate(rows):
    sums = {key: sum(r[key] for r in rows) for key in COUNTS}
    row = derived(sums | measures(sums))
    evidence = Counter()
    for v in rows:
        evidence.update(v["evidence"])
    valid = [r["reciprocal_rank"] for r in rows if r["reciprocal_rank"] is not None]
    return dict(
        row,
        cases=len(rows),
        evidence=dict(evidence),
        sensitivity=bounds(row),
        mrr=fmean(valid) if valid else None,
        mrr_defined=len(valid),
        direct_selected=sum(len(v["direct_picks"]) for v in rows),
    )


def comparisons(summaries):
    records = {}
    for metric in ("precision", "recall", "f1", "accuracy", "fraction", "mrr"):
        defined = [rate(v[metric]) for v in summaries if rate(v[metric]) is not None]
        records[metric] = dict(value=fmean(defined) if defined else None, defined=len(defined))
    return records


def repositories(cases):
    groups = defaultdict(list)
    for cid, c in sorted(cases.items()):
        if c["population"] not in SKIP:
            groups[c["repository"]].append(cid)
    return groups


def score_totals(counts):
    hit, noise, miss = counts
    return [
        hit / (hit + noise) if hit + noise else None,
        hit / (hit + miss) if hit + miss else None,
        2 * hit / (2 * hit + noise + miss) if hit + miss and hit + noise else None,
    ]


def paired(cases, matrix, ref, arm, draws=DRAWS):
    groups = repositories(cases)
    clusters = [
        [sum(view(matrix[i], a)[k] for i in ids) for a in (ref, arm) for k in ("tp", "fp", "fn")]
        for _, ids in sorted(groups.items())
    ]
    if not clusters:
        return dict(clusters=0, difference={})
    rng = random.Random(SEED)
    values = [[], [], []]
    for _ in range(draws):
        sums = list(map(sum, zip(*(rng.choice(clusters) for _ in clusters), strict=True)))
        for v, a, b in zip(values, score_totals(sums[:3]), score_totals(sums[3:]), strict=True):
            if a is not None and b is not None:
                v.append(b - a)

    def interval(x):
        x.sort()
        return dict(
            low=x[int(len(x) * 0.025)] if x else None,
            high=x[int(len(x) * 0.975)] if x else None,
            defined=len(x),
        )

    return dict(
        seed=SEED,
        draws=draws,
        clusters=len(clusters),
        difference={
            k: interval(x) for k, x in zip(("precision", "recall", "f1"), values, strict=True)
        },
    )


def summary(cases, fresh, matrix):
    groups = defaultdict(list)
    for cid, c in sorted(cases.items()):
        if cid in fresh:
            groups["fresh"].append(cid)
            groups[c["population"]].append(cid)
            for mech in sorted(set(c["mechanisms"])):
                groups["mechanism/" + mech].append(cid)
        else:
            groups["development"].append(cid)
            if cid != "sem_collection":
                groups["without_nested"].append(cid)
            if cid != "safe_encode":
                groups["without_explicit"].append(cid)
            if cid not in {"safe_encode", "sem_collection"}:
                groups["without_plugins"].append(cid)
            if cid.startswith("safe_"):
                groups["previous_six"].append(cid)
            else:
                groups["previous_454"].append(cid)
    result = dict(panels={}, paired={}, leave_one_out={}, repositories={})
    for key in ("development", "fresh", "atlas-general", "atlas-enriched"):
        subset = {i: cases[i] for i in groups[key]}
        if key != "development":
            result["paired"][key] = {
                ref + "/" + arm: paired(subset, matrix, ref, arm)
                for ref, arm in (
                    (CONTROL, "combined"),
                    (CONTROL, "conditional"),
                    ("shipped", "combined"),
                    (CONTROL, "ranking"),
                )
            }
        by_repo = repositories(subset)
        sensitivity = result["leave_one_out"][key] = {}
        for arm in CORE:
            total = Counter()
            grouped = {}
            for repo, ids in sorted(by_repo.items()):
                counts = Counter(
                    {k: sum(view(matrix[i], arm)[k] for i in ids) for k in ("tp", "fp", "fn")}
                )
                grouped[repo] = counts
                total.update(counts)
            sensitivity[arm] = {
                repo: measures({k: total[k] - v[k] for k in total}) for repo, v in grouped.items()
            }
        if key not in ("fresh", "development"):
            continue
        for repo, ids in sorted(by_repo.items()):
            result["repositories"][key + "/" + repo] = dict(
                cases=ids,
                budgets={
                    pool: {
                        k: {a: aggregate([view(matrix[i], a, pool, k) for i in ids]) for a in CORE}
                        for k in LIMITS
                    }
                    for pool in POOLS
                },
            )
        for arm in ("combined", "conditional"):
            changes = {
                repo: sum(
                    abs(view(matrix[i], arm)[k] - view(matrix[i], CONTROL)[k])
                    for i in ids
                    for k in ("tp", "fp")
                )
                for repo, ids in sorted(by_repo.items())
            }
            if max(changes.values(), default=0):
                skip = max(changes, key=changes.get)
                groups[key + "_without_largest_" + arm] = [
                    i for i in groups[key] if cases[i]["repository"] != skip
                ]
    for group, ids in sorted(groups.items()):
        panel = result["panels"][group] = dict(cases=ids, budgets={})
        full = group in {"development", "fresh", "atlas-general", "atlas-enriched"}
        by_repo = repositories({i: cases[i] for i in ids}) if full else {}
        for pool, k, arm in product(POOLS, LIMITS, ARMS if full else CORE):
            views = [view(matrix[i], arm, pool, k) for i in ids]
            row = aggregate(views)
            if full:
                repos = [
                    aggregate([view(matrix[i], arm, pool, k) for i in group_ids])
                    for group_ids in by_repo.values()
                ]
                row["repository_macro"] = comparisons(repos)
                if arm != CONTROL:
                    deltas = [
                        sum(
                            view(matrix[i], arm, pool, k)["tp"]
                            - view(matrix[i], CONTROL, pool, k)["tp"]
                            for i in members
                        )
                        for members in by_repo.values()
                    ]
                    row["affected_projects"] = dict(
                        better=sum(v > 0 for v in deltas),
                        worse=sum(v < 0 for v in deltas),
                        tied=deltas.count(0),
                    )
            panel["budgets"].setdefault(pool, {}).setdefault(k, {})[arm] = row
    return result

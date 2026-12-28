"""Label-side analyses only. Each eligible population is filtered before cutting."""

from collections import Counter, defaultdict

from codeimpact.real_evaluate import require
from scripts import atlas_metrics as stats
from scripts.atlas_metrics import POINTS, view
from scripts.horizon_metrics import combined
from scripts.meridian_contract import KINDS, OPTIONS
from scripts.meridian_inputs import ARMS, FROZEN
from scripts.prism_engine import KINDS as ANCESTORS
from scripts.saferunner_metrics import difference, score

FOCUS = ("shipped", "horizon", "prism_source", "prism", *OPTIONS)
PAIRS = tuple(
    dict.fromkeys(
        [
            *(("prism", a) for a in OPTIONS),
            ("combined", "ranking"),
            *((r, a) for r in FROZEN for a in ("source", "combined")),
            ("source", "combined"),
        ]
    )
)


def matrix(case):
    unique = {}
    family = {}
    for a in ARMS:
        order = case["orders"][a]
        evidence = case["categories"][a]
        require(set(order) == evidence.keys() and len(order) == len(evidence), "Selection identity")
        family[a] = unique.setdefault(tuple((s, evidence[s]) for s in order), a)
    cell = dict(lookup={}, views=[], differences={})
    for pool, k in POINTS:
        byarm = cell["lookup"].setdefault(pool, {}).setdefault(k, {})
        eligible = set(case["labels"]) - (set(case["direct"]) if pool == "unchanged" else set())
        for a in unique.values():
            row = stats.derived(score(case, a, pool, k))
            row["sensitivity"] = stats.bounds(row)
            row["direct_picks"] = [s for s in row["picks"] if s in case["direct"]]
            omitted = eligible - set(row["picks"])
            row["omissions"] = {
                label: sorted(s for s in omitted if case["labels"][s] == label)
                for label in ("affected", "unaffected", "uncertain", "unclassified")
            }
            seen = set()
            row["first_operation"] = None
            row["new_scenarios"] = {}
            for rank, sid in enumerate(row["picks"], 1):
                kind = case["categories"][a][sid]
                if (
                    kind in stats.STRONG
                    or kind in (*KINDS, *ANCESTORS)
                    or kind
                    in {
                        "plugin",
                        "factory",
                        "registration",
                        "framework",
                        "callable",
                        "driver",
                        "lookup",
                    }
                ):
                    row["first_operation"] = row["first_operation"] or rank
                ancestor = case
                for _ in range(4):
                    proof = ancestor.get("decisions", {}).get(sid)
                    if (
                        proof
                        and proof.get("action") in {"add", "upgrade"}
                        and "after" in proof
                        and kind == proof["kind"]
                    ):
                        seen.add((proof["after"]["target"], tuple(proof["after"]["expression"])))
                        if ancestor is case and proof.get("assumptions"):
                            row["new_scenarios"][sid] = proof["assumptions"]
                        break
                    ancestor = ancestor.get("reference", {})
            row["distinct_operation_certificates"] = len(seen)
            byarm[a] = len(cell["views"])
            cell["views"].append(row)
        byarm.update({a: byarm[v] for a, v in family.items()})
        diff = cell["differences"].setdefault(pool, {}).setdefault(k, {})
        for r, a in PAIRS:
            if byarm[r] == byarm[a]:
                continue
            old, new = (cell["views"][byarm[i]] for i in (r, a))
            delta = difference(case, r, a, old, new, k)
            if any(delta[f] for f in ("entered", "removed", "displaced", "moved", "evidence")):
                delta["retained"] = [s for s in old["picks"] if s in new["picks"]]
                for f in ("entered", "removed", "displaced"):
                    delta[f + "_labels"] = {s: case["labels"][s] for s in delta[f]}
                diff[r + "/" + a] = delta
    return cell


def gate(cases, cells, fresh, arm):
    """Check each protected point against *all* references. No averaging of failures."""
    gains = []
    protected = []
    drops = []
    weaker = []
    restored = []
    precision = []
    benefits = set()
    transfers = set()
    breadth = set()
    low = {"conservative", "mixed", "unavailable"}
    for cid, c in sorted(cases.items()):
        kept = set(c["orders"][arm])
        old = c["reference"]["reference"]["reference"]["reference"]
        weaker.extend([cid, *r] for r in old["weaker"])
        restored.extend([cid, s] for _, s in old["prior_exclusions"] if s in kept)
        for ref in FROZEN:
            before = set(c["orders"][ref])
            lost = sorted(s for s in before - kept if c["labels"][s] != "unaffected")
            if lost:
                protected.append([cid, ref, lost])
            for s in sorted(before & kept):
                src, dst = c["categories"][ref][s], c["categories"][arm][s]
                if (src not in low and dst in low) or (src == "direct" and dst != "direct"):
                    weaker.append([cid, ref, s])
        cell = cells[cid]
        for pool, k in POINTS:
            at = view(cell, arm, pool, k)
            margin = {r: at["tp"] - view(cell, r, pool, k)["tp"] for r in FROZEN}
            drops.extend([cid, r, pool, k, d] for r, d in margin.items() if d < 0)
            if cid in fresh and min(margin.values()) > 0:
                gains.append([cid, pool, k, margin])
            if k != "all":
                continue
            base = view(cell, "prism", pool, k)
            win = at["fp"] < base["fp"] and set(base["affected_picks"]) <= set(at["affected_picks"])
            if win:
                precision.append([cid, pool, base["fp"] - at["fp"]])
                if cid in fresh:
                    breadth.add(c["repository"])
            if win or margin["prism"] > 0:
                if cid in fresh:
                    transfers.add(c["repository"])
                elif c["population"] not in stats.SKIP:
                    benefits.add(c["repository"])
    blockers = [
        text
        for text, ok in [
            (
                "Insufficient prospective coverage",
                len({cases[i]["repository"].casefold() for i in fresh}) >= 24
                and {cases[i]["population"] for i in fresh}
                == {"meridian-general", "meridian-enriched"},
            ),
            ("No common strict fresh gain", gains),
            ("No development benefit", benefits),
            ("Fewer than two independent prospective improvements", len(transfers) > 1),
            ("Lost protected selection", not protected),
            ("Affected count drop", not drops),
            ("Evidence regression", not weaker),
            ("Prior veto restored", not restored),
            ("Inherits conditional scenarios", arm == "source"),
        ]
        if not ok
    ]
    return dict(
        strict_fresh_gains=gains,
        protected_losses=protected,
        affected_count_regressions=drops,
        precise_regressions=weaker,
        restored=restored,
        precision_wins=precision,
        development_benefits=sorted(benefits),
        fresh_benefits=sorted(transfers),
        fresh_precision_projects=sorted(breadth),
        blockers=blockers,
        resource_status="pending",
    )


def totals(cases, cells):
    result = {}
    groups = stats.repositories(cases)
    for pool, k in POINTS:
        rows = result.setdefault(pool, {}).setdefault(k, {})
        for arm in ARMS:
            picked = {i: view(cells[i], arm, pool, k) for i in sorted(cases)}
            micro = combined(list(picked.values()))
            projects = [combined([picked[i] for i in ids]) for ids in groups.values()]
            rows[arm] = dict(micro=micro, macro=stats.comparisons(projects))
    return result


def project_effects(cases, cells):
    groups = stats.repositories(cases)
    by_project = {}
    change = {}
    for name, ids in sorted(groups.items()):
        arms = {a: combined([view(cells[i], a) for i in ids]) for a in FOCUS}
        by_project[name] = dict(ids=ids, arms=arms)
        change[name] = sum(
            abs(view(cells[i], "combined")[k] - view(cells[i], "prism")[k])
            for i in ids
            for k in ("tp", "fp")
        )
    largest = min(change, key=lambda name: (-change[name], name)) if change else None
    without = {}
    for name in sorted(groups):
        without[name] = {
            a: combined(
                [
                    view(cells[i], a)
                    for project, ids in groups.items()
                    if project != name
                    for i in ids
                ]
            )
            for a in ("prism", "source", "combined")
        }
    bootstrap = {
        r + "/" + a: stats.paired(cases, cells, r, a)
        for r, a in (
            ("shipped", "combined"),
            ("horizon", "combined"),
            ("prism_source", "source"),
            ("prism", "combined"),
            ("atlas", "source"),
        )
    }
    return dict(
        projects=by_project,
        leave_one_out=without,
        largest=largest,
        absolute_shift=change,
        paired=bootstrap,
    )


def summarize(cases, cells, fresh):
    groups = defaultdict(list)
    support = defaultdict(set)
    for i, c in sorted(cases.items()):
        if i in fresh:
            groups["prospective"].append(i)
            groups[c["population"]].append(i)
            for tag in sorted(set(c["mechanisms"])):
                groups["mechanism/" + tag].append(i)
        else:
            groups["development"].append(i)
            # Same concentrated-cluster sensitivity as Horizon, evaluation only.
            if i not in {
                "life_hashing",
                "safe_encode",
                "safe_register",
                "life_fields",
                "life_feed",
                "sem_collection",
                "atlas_loaders",
                "atlas_freezer",
                "atlas_template",
            }:
                groups["without_concentrated"].append(i)
            if i.startswith("prism_"):
                groups["previous_panel"].append(i)
            if c["population"] not in stats.SKIP:
                for row in c["decisions"].values():
                    support[row["kind"]].add(c["repository"])
        if c["vetoes"]:
            groups["safety_changes"].append(i)
    out = {}
    for name, ids in groups.items():
        part = {i: cases[i] for i in ids}
        out[name] = dict(ids=ids, points=totals(part, cells), **project_effects(part, cells))
    return dict(
        repositories=repository_points(cases, cells),
        groups=out,
        real_project_support={k: sorted(v) for k, v in support.items()},
        gates={a: gate(cases, cells, fresh, a) for a in OPTIONS},
    )


def inventory(cases, cells):
    result = {}
    counts = Counter()
    unsupported = Counter()
    limits = []
    for cid, c in sorted(cases.items()):
        if c["limit"]:
            limits.append(cid)
        unsupported.update(c["unsupported"].values())
        ranks = {a: {s: i for i, s in enumerate(order, 1)} for a, order in c["orders"].items()}
        rows = {}
        before = c["reference"]
        for sid, label in sorted(c["labels"].items()):
            f = c["decisions"].get(sid)
            veto = c["vetoes"].get(sid)
            counts[
                "new_" + f["action"] if f else "veto_" + veto["action"] if veto else "unchanged"
            ] += 1
            rows[sid] = dict(
                label=label,
                direct=sid in c["direct"],
                ranks={a: look.get(sid) for a, look in ranks.items()},
                categories={a: by.get(sid) for a, by in c["categories"].items()},
                proof=f,
                unsupported=c["unsupported"].get(sid, c["limit"]),
                veto=veto,
                legacy=before["decisions"].get(sid),
                prior=before["reference"]["reference"]["reference"]["witnesses"].get(sid),
                graph=c["graphs"].get(sid),
                diagnostic=before["unsupported"].get(sid) if not f else None,
            )
        result[cid] = dict(
            repository=c["repository"],
            rows=rows,
            counts={
                a: {
                    k: r[k]
                    for k in (
                        "tp",
                        "fp",
                        "fn",
                        "tn",
                        "uncertain_selected",
                        "unclassified_selected",
                        "first_affected_rank",
                    )
                }
                for a in FOCUS
                if (r := view(cells[cid], a))
            },
        )
    return dict(tests=result, counts=dict(counts), limits=limits, unsupported=dict(unsupported))


def repository_points(cases, cells):
    """All cutoffs. One index per distinct series of case-level views."""
    projects = {}
    for name, ids in sorted(stats.repositories(cases).items()):
        rows = []
        lookup = {}
        for pool, budget in POINTS:
            indices = lookup.setdefault(pool, {}).setdefault(budget, {})
            series = {}
            for arm in ARMS:
                signature = tuple(cells[i]["lookup"][pool][budget][arm] for i in ids)
                if signature not in series:
                    series[signature] = len(rows)
                    rows.append(combined([view(cells[i], arm, pool, budget) for i in ids]))
                indices[arm] = series[signature]
        projects[name] = dict(ids=ids, lookup=lookup, views=rows)
    return projects

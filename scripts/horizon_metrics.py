"""Budget views, displacements, release checks and paired project sensitivity.

Views may alias within a case only for equal order and evidence categories.
The underlying certificates and categories remain separate from draft labels.
"""

from collections import Counter, defaultdict

from codeimpact.real_evaluate import require
from scripts import atlas_metrics as prev
from scripts.atlas_metrics import POINTS, view
from scripts.horizon_engine import OPTIONS
from scripts.horizon_inputs import ARMS, REFERENCES
from scripts.saferunner_metrics import difference, score

CANDIDATES = ("safety", "positive", "exclusion", "source", "combined", "ranking", "driver")
FROZEN = (*REFERENCES, "atlas_conditional")
PAIRS = tuple(
    dict.fromkeys(
        [
            *(("atlas", a) for a in OPTIONS),
            *((r, a) for r in FROZEN for a in ("source", "combined")),
            ("source", "combined"),
            ("combined", "ranking"),
        ]
    )
)


def gaps(tp, fp, total):
    return dict(
        additional_affected=max(0, (4 * total + 4) // 5 - tp) if total else None,
        remove_unaffected=max(0, fp - tp // 4) if tp else None,
    )


def operations(case, row, arm):
    seen = set()
    first = None
    for rank, sid in enumerate(row["picks"], 1):
        kind = case["categories"][arm][sid]
        if kind not in prev.STRONG | {
            "plugin",
            "factory",
            "registration",
            "framework",
            "callable",
            "driver",
            "lookup",
        }:
            continue
        first = first or rank
        proof = case["decisions"].get(sid) or case["reference"]["decisions"].get(sid)
        if (
            proof
            and proof.get("action") in {"add", "upgrade"}
            and "after" in proof
            and proof["kind"] == kind
        ):
            seen.add((proof["after"]["target"], tuple(proof["after"]["expression"])))
    row["first_operation"] = first
    row["distinct_operation_certificates"] = len(seen)


def matrix(case):
    equivalent = {}
    distinct = {}
    for arm in ARMS:
        ranks = case["orders"][arm]
        keys = case["categories"][arm]
        require(set(ranks) == keys.keys() and len(keys) == len(ranks), "Order/category drift")
        equivalent[arm] = distinct.setdefault(tuple((s, keys[s]) for s in ranks), arm)
    cell = dict(views=[], lookup={}, differences={})
    for pool, k in POINTS:
        indexes = cell["lookup"].setdefault(pool, {}).setdefault(k, {})
        eligible = set(case["labels"]) - (set(case["direct"]) if pool == "unchanged" else set())
        for arm in distinct.values():
            row = prev.derived(score(case, arm, pool, k))
            row["direct_picks"] = [s for s in row["picks"] if s in case["direct"]]
            omitted = eligible - set(row["picks"])
            row["omissions"] = {
                label: sorted(s for s in omitted if case["labels"][s] == label)
                for label in ("unaffected", "uncertain", "unclassified")
            }
            operations(case, row, arm)
            indexes[arm] = len(cell["views"])
            cell["views"].append(row)
        indexes.update({a: indexes[v] for a, v in equivalent.items()})
        changes = cell["differences"].setdefault(pool, {}).setdefault(k, {})
        for a, b in PAIRS:
            if indexes[a] == indexes[b]:
                continue
            before, after = (cell["views"][indexes[x]] for x in (a, b))
            delta = difference(case, a, b, before, after, k)
            if not any(delta[n] for n in ("entered", "removed", "displaced", "moved", "evidence")):
                continue
            for field in ("removed", "entered", "displaced"):
                delta[field + "_labels"] = {s: case["labels"][s] for s in delta[field]}
            delta["removed_unaffected"] = [
                s for s, v in delta["removed_labels"].items() if v == "unaffected"
            ]
            delta["retained"] = sorted(set(before["picks"]) & set(after["picks"]))
            changes[a + "/" + b] = delta
    return cell


def gate(cases, cells, fresh, arm, resources):
    gain = []
    protected = []
    weaker = []
    restored = []
    drops = []
    wins = []
    benefits = set()
    useful = set()
    low = {"unavailable", "mixed", "conservative"}
    for cid, c in sorted(cases.items()):
        old = c["reference"]["reference"]
        selected = set(c["orders"][arm])
        weaker.extend([cid, *r] for r in old["weaker"])
        restored.extend([cid, s] for _, s in old["prior_exclusions"] if s in selected)
        for ref in FROZEN:
            prior = set(c["orders"][ref])
            lost = sorted(s for s in prior - selected if c["labels"][s] != "unaffected")
            if lost:
                protected.append([cid, ref, lost])
            for s in sorted(prior & selected):
                prior_kind = c["categories"][ref][s]
                current_kind = c["categories"][arm][s]
                if (
                    prior_kind not in low
                    and current_kind in low
                    or prior_kind == "direct"
                    and current_kind != "direct"
                ):
                    weaker.append([cid, ref, s])
        for pool, k in POINTS:
            current = view(cells[cid], arm, pool, k)
            earlier = view(cells[cid], "atlas", pool, k)
            margins = {r: current["tp"] - view(cells[cid], r, pool, k)["tp"] for r in FROZEN}
            for r, d in margins.items():
                if d < 0:
                    drops.append([cid, r, pool, k, d])
            if cid in fresh and min(margins.values()) > 0:
                gain.append([cid, pool, k, margins])
            win = earlier["fp"] > current["fp"] and set(earlier["affected_picks"]) <= set(
                current["affected_picks"]
            )
            if win and k == "all":
                wins.append([cid, pool, earlier["fp"] - current["fp"]])
            if win or margins["atlas"] > 0:
                if cid in fresh:
                    if k == "all":
                        useful.add(c["repository"])
                elif c["population"] not in prev.SKIP:
                    benefits.add(c["repository"])
    blockers = [
        msg
        for msg, success in [
            ("No common strict fresh gain", gain),
            ("No development benefit", benefits),
            ("Fewer than two fresh projects improve uncapped", len(useful) > 1),
            ("Protected uncapped loss", not protected),
            ("Affected count drop", not drops),
            ("Precise evidence regression", not weaker),
            ("Restored historical veto", not restored),
            ("Resource gate pending or failed", resources),
            (
                "External scenarios cannot qualify for default selection",
                arm not in {"combined", "driver", "ranking"},
            ),
        ]
        if not success
    ]
    return dict(
        strict_fresh_gains=gain,
        protected_losses=protected,
        affected_count_regressions=drops,
        precise_regressions=weaker,
        restored=restored,
        precision_wins=wins,
        development_benefits=sorted(benefits),
        fresh_benefits=sorted(useful),
        resources_pass=resources,
        blockers=blockers,
        eligible_for_review=not blockers,
    )


def combined(rows):
    v = prev.aggregate(rows)
    v["empty"] = sum(not x["selected"] for x in rows)
    v["gaps"] = gaps(v["tp"], v["fp"], v["affected"])
    v["operations"] = sum(r["distinct_operation_certificates"] for r in rows)
    return v


def strata(cases, fresh, cells):
    groups = defaultdict(list)
    move = Counter()
    prospective = Counter()
    for cid, c in sorted(cases.items()):
        if cid in fresh:
            groups["fresh"].append(cid)
            cur, old = (view(cells[cid], a) for a in ("combined", "atlas"))
            prospective[c["repository"]] += abs(cur["tp"] - old["tp"]) + abs(cur["fp"] - old["fp"])
            groups[c["population"]].append(cid)
            for m in sorted(set(c["mechanisms"])):
                groups["mechanism/" + m].append(cid)
        else:
            groups["development"].append(cid)
            groups["population/" + c["population"]].append(cid)
            if cid.startswith("atlas_"):
                groups["previous_panel"].append(cid)
            if cid not in {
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
                groups["without_concentrated"].append(cid)
            if c["population"] not in prev.SKIP:
                cur, old = (view(cells[cid], a) for a in ("combined", "atlas"))
                move[c["repository"]] += abs(cur["tp"] - old["tp"]) + abs(cur["fp"] - old["fp"])
    if prospective:
        largest = min(prospective, key=lambda repo: (-prospective[repo], repo))
        groups["fresh_without/" + largest] = [
            cid for cid in groups["fresh"] if cases[cid]["repository"] != largest
        ]
    if move:
        largest = min(move, key=lambda repo: (-move[repo], repo))
        groups["without/" + largest] = [
            cid for cid in groups["development"] if cases[cid]["repository"] != largest
        ]
    return groups


def sensitivity(cases, cells):
    groups = prev.repositories(cases)
    result = {}
    for arm in ("shipped", "atlas", "source", "combined", "ranking"):
        by_repo = {}
        totals = Counter()
        for repo, ids in sorted(groups.items()):
            counts = {k: sum(view(cells[i], arm)[k] for i in ids) for k in ("tp", "fp", "fn")}
            by_repo[repo] = counts
            totals.update(counts)
        result[arm] = {
            repo: prev.measures({k: totals[k] - n for k, n in counts.items()})
            for repo, counts in by_repo.items()
        }
    return result


def summary(cases, fresh, cells):
    out = {}
    for label, ids in strata(cases, fresh, cells).items():
        selected = {i: cases[i] for i in ids}
        projects = prev.repositories(selected)
        large = label in (
            "fresh",
            "development",
            "previous_panel",
            "horizon-general",
            "horizon-enriched",
        )
        rows = {}
        for pool, k in POINTS if large else (("unchanged", "all"),):
            by_arm = rows.setdefault(pool, {}).setdefault(k, {})
            for arm in ARMS:
                values = {i: view(cells[i], arm, pool, k) for i in ids}
                micro = combined(list(values.values()))
                macro = prev.comparisons(
                    [combined([values[i] for i in keys]) for keys in projects.values()]
                )
                by_arm[arm] = dict(micro=micro, macro=macro)
        out[label] = dict(cases=ids, projects=len(projects), metrics=rows)
        if large:
            out[label].update(
                leave_one_out=sensitivity(selected, cells),
                intervals={
                    a + "/" + b: prev.paired(selected, cells, a, b)
                    for a, b in [
                        ("atlas", "source"),
                        ("atlas", "combined"),
                        ("atlas_conditional", "combined"),
                        ("shipped", "combined"),
                    ]
                },
            )
    return out


def audit(cases, cells):
    out = {}
    for cid, c in sorted(cases.items()):
        before = view(cells[cid], "atlas")
        after = view(cells[cid], "combined")
        source = view(cells[cid], "source")
        out[cid] = dict(
            repository=c["repository"],
            population=c["population"],
            coverage=c["coverage"],
            review_burden=len(c["assistance"]),
            textual_only=sorted(
                s for s in c["direct"] if c["categories"]["shipped"].get(s) != "direct"
            ),
            unchanged_coverage_restored=not before["affected_picks"]
            and bool(after["affected_picks"]),
            retained_unclassified=after["unclassified_picks"],
            restored=sorted(s for s, r in c["decisions"].items() if r["action"] == "restore"),
            unchanged_misses=after["missed_affected"],
            false_positives=after["unnecessary_picks"],
            uncertain=after["uncertain_picks"],
            direct={
                s: dict(label=c["labels"][s], selected=s in c["orders"]["combined"])
                for s in c["direct"]
            },
            conditional_only=sorted(set(after["picks"]) - set(source["picks"])),
            empty_before=not before["picks"],
            empty_after=not after["picks"],
            decisions={
                s: dict(
                    label=c["labels"][s],
                    kind=d["kind"],
                    action=d["action"],
                    assumptions=d["assumptions"],
                    reason=d["reason"],
                )
                for s, d in c["decisions"].items()
            },
            retained_packages=sorted(s for s, r in c["audits"].items() if "bindings" in r),
        )
    return out

"""Recount the metaclass flow study from saved ids, saved proofs and the immutable labels.

python -m scripts.recount_metaclass_flow [--draft | --write]

Nothing here comes from the study, from its scorers or from its shared arm builder. The recounted
numbers fill the tables of the documents, and a stale table fails. A draft reaches no document.
"""

import argparse
import json
import random
from collections import Counter, defaultdict
from itertools import product
from math import isclose

from codeimpact.real_evaluate import require
from scripts.recount_path_closure import fill, grid, inert, lineage, parents
from scripts.scope_study import ROOT, checked

DATA = ROOT / "datasets/metaclass-flow-v1"
REPORTS = ROOT / "reports"
CLOSURE = ROOT / "datasets/path-closure-v1/receipt.json"
VANTAGE = ROOT / "datasets/vantage-v1"
PARENT = "fixture-runner-v1"
POOLS = ("unchanged", "whole_head")
CUTS = ("1", "3", "5", "10", "all")
ARMS = (
    *("additions", "cuts", "combined", "ranking"),
    *("combined-ranking", "unconditional"),
)
PANEL = ("meridian-general", "meridian-enriched")
WEAK = ("conservative", "mixed", "unavailable")
CONFLICT = ["paths", "a reach proof and an avoidance proof both hold"]
AMOUNTS = ("selected", "tp", "fp", "fn", "tn", "uncertain", "unclassified")
RATES = ("precision", "recall", "f1")
DRAWS, SEED = 2000, 438
DOCUMENTS = ("README.md", "DETAILS.md")
TITLES = dict(vantage="Vantage, development", panel="Meridian panel", history="All 560 changes")
WIDE = ("Selected", "TP", "FP", "FN", "TN", "U", "X", "Precision", "Recall", "F1")


# Saved state


def historical(seal):
    """The milestone 94 order, the sealed proofs and the labels of every historical change."""
    frozen, steps, _ = parents()
    facts = json.loads(checked(REPORTS, "operation_facts.json", seal["facts"]))["cases"]
    report = json.loads(checked(REPORTS, "path-closure.json", seal["sha256"]))["cases"]
    found = {}
    for cid, original in frozen["cases"].items():
        rows = {name: step["cases"][cid] for name, step in steps.items()}
        kinds, _, held, gone = lineage(original, rows)
        found[cid] = dict(
            population="history",
            family=original["repository"],
            stratum=original["population"],
            labels=dict(first=original["labels"]),
            direct=set(original["direct"]),
            kinds=kinds,
            held=set(held),
            gone=set(gone),
            facts=facts[cid],
            orders=report[cid]["orders"],
        )
    return found


def recent():
    """The same for the 24 changes of the sealed journal."""
    pin = json.loads((VANTAGE / "receipt.json").read_bytes())
    raw = checked(VANTAGE / "first", "attempt-1.jsonl", pin["first"]["attempt-1.jsonl"])
    first, second = (
        json.loads(checked(VANTAGE / "screen", name, pin["screen"][name]))["cases"]
        for name in ("annotations.json", "second.json")
    )
    found = {}
    for line in raw.splitlines():
        entry = json.loads(line)
        cid, case = entry["case"], entry["payload"]
        step, notes = case["trail"]["operation-reach-v1"], first[cid]
        capture = json.loads(checked(VANTAGE / "screen", f"{cid}.json", captured(cid)))
        found[cid] = dict(
            population="vantage",
            family=capture["repository"],
            stratum=notes["population"],
            labels=dict(
                first={sid: row["label"] for sid, row in notes["labels"].items()},
                second={sid: row["label"] for sid, row in second[cid].items()},
            ),
            direct=set(case["direct"]),
            kinds={sid: case["evidence"][PARENT][sid] for sid in case["orders"][PARENT]},
            held=set(case["protected"]),
            gone=set(step["withdrawn"]),
            facts=step["facts"],
            orders={arm: case["orders"][arm] for arm in ARMS},
        )
    return found


def captured(cid):
    """The digest of one capture in the sealed manifest of the panel."""
    pin = json.loads((VANTAGE / "receipt.json").read_bytes())["screen"]["freeze.json"]
    return json.loads(checked(VANTAGE / "screen", "freeze.json", pin))["files"][f"{cid}.json"]


# Orders


def build(change, reach, avoid, configured):
    """All seven arms from the parent order and the tiers of the proofs that may act."""
    order, direct = list(change["kinds"]), change["direct"]
    safe = change["held"] | direct | reach.keys()

    def without(tiers):
        gone = {s for s, tier in avoid.items() if tier in tiers} if configured else set()
        return [s for s in order if s not in gone or s in safe]

    def new(tiers):
        return sorted(s for s, t in reach.items() if t in tiers and s not in {*order, *direct})

    def ranked(picks):
        groups = [[], [], [], [], []]
        for sid in picks:
            place = {"confirmed": 1, "conditional": 2}.get(reach.get(sid))
            weak = change["kinds"].get(sid) in WEAK
            groups[0 if sid in direct else place or (4 if weak else 3)].append(sid)
        return [sid for group in groups for sid in group]

    every, both = ("closed", "dependency", "isolated"), ("confirmed", "conditional")
    arms = dict(parent=order, additions=order + new(both), cuts=without(every))
    arms["combined"] = arms["cuts"] + new(both)
    arms["ranking"] = ranked(order)
    arms["combined-ranking"] = ranked(arms["combined"])
    arms["unconditional"] = without(("closed",)) + new(("confirmed",))
    return arms


def acting(change, case):
    """The tiers after the study. Only an accepted record of an open test can add one."""
    after = {kind: dict(change["facts"][kind]) for kind in ("reach", "avoid")}
    for sid, claim in case.get("claims", {}).items():
        record, now = claim["record"], case["outcomes"][sid]["now"]
        kind = record["claim"]
        require(record["test"] == sid and "refused" not in claim, "A record of another test")
        require(sid not in after["reach"] and sid not in after["avoid"], "A proof was replaced")
        require(sid not in change["direct"], "A proof about an edited test")
        require(CONFLICT not in case["outcomes"][sid]["sealed"].get("open", []), "A used conflict")
        held = [name for name, _ in now.get("holds", [])]
        if sid in change["gone"]:
            require(now["outcome"] == "withdrawn", "An earlier study withdrew this test")
            continue
        if kind == "reach":
            require(now["outcome"] == "reached", "Unfounded outcome of an arrival")
            after["reach"][sid] = record["tier"]
            continue
        require(sid in change["kinds"], "A test that nobody selected cannot leave")
        require((sid in change["held"]) == ("protected" in held), "Unfounded protection")
        if "settings" not in held:
            require(now["outcome"] == ("protected" if held else "avoided"), "Unfounded outcome")
            after["avoid"][sid] = record["tier"]
    for sid, row in case.get("outcomes", {}).items():
        if row["now"].get("open") == [CONFLICT]:  # Then neither of the two proofs is used.
            after = {
                kind: {s: t for s, t in rows.items() if s != sid} for kind, rows in after.items()
            }
    return after


def rebuild(report, known):
    """Both sets of orders of every change. The first difference stops the recount."""
    for cid, case in report["cases"].items():
        change = known[cid]
        require(case["order"] == list(change["kinds"]), f"{cid}: another parent order")
        require(case["kinds"] == change["kinds"], f"{cid}: another evidence category")
        require(set(case["direct"]) == change["direct"], f"{cid}: other edited tests")
        held = set(case["protected"]) & change["kinds"].keys()
        require(held == change["held"] & change["kinds"].keys(), f"{cid}: other protected tests")
        tiers = {kind: change["facts"][kind] for kind in ("reach", "avoid")}
        old = build(change, **tiers, configured=case["configured"])
        require(case["sealed"] == dict(tiers, orders=old), f"{cid}: another sealed state")
        for arm, order in change["orders"].items():
            require(old.get(arm, order) == order, f"{cid}: the sealed {arm} order differs")
        after = acting(change, case)
        if not case["metaclasses"]:
            require("claims" not in case, f"{cid}: a claim without a project metaclass")
        new = build(change, **after, configured=case["configured"])
        require({kind: case[kind] for kind in after} == after, f"{cid}: other proofs act")
        require(case["orders"] == new, f"{cid}: the orders do not follow from the claims")
        for order in new.values():
            lost = change["held"] & (change["kinds"].keys() - set(order))
            require(not lost, f"{cid}: a protected test is gone")
        change["arms"] = {"parent": old["parent"]}
        change["arms"] |= {"sealed " + arm: old[arm] for arm in ARMS}
        change["arms"] |= {arm: new[arm] for arm in ARMS}


# Counts


def ratio(top, bottom):
    return dict(numerator=top, denominator=bottom, value=top / bottom if bottom else None)


def rated(tp, fp, fn):
    whole = tp + fp > 0 and tp + fn > 0
    return dict(
        precision=ratio(tp, tp + fp),
        recall=ratio(tp, tp + fn),
        f1=ratio(2 * tp, 2 * tp + fp + fn) if whole else ratio(0, 0),
    )


def picked(change, arm, pool, cut):
    order = change["arms"][arm]
    require(len(order) == len(set(order)), "Repeated pick")
    shown = [s for s in order if pool == "whole_head" or s not in change["direct"]]
    return shown if cut == "all" else shown[: int(cut)]


def one(change, arm, pool, cut, draft):
    labels = change["labels"][draft]
    picks = set(picked(change, arm, pool, cut))
    seen = Counter(labels.get(s, "unclassified") for s in picks)
    left = Counter(
        label
        for s, label in labels.items()
        if s not in picks and (pool == "whole_head" or s not in change["direct"])
    )
    values = (
        *(len(picks), seen["affected"], seen["unaffected"], left["affected"]),
        *(left["unaffected"], seen["uncertain"], seen["unclassified"]),
    )
    return Counter(dict(zip(AMOUNTS, values, strict=True)))


def total(changes, arm, pool, cut, draft="first"):
    summed = Counter()
    for change in changes:
        summed.update(one(change, arm, pool, cut, draft))
    found = {name: summed[name] for name in AMOUNTS}
    return dict(cases=len(changes), **found, **rated(found["tp"], found["fp"], found["fn"]))


def moved(changes, arm, pool, cut, draft):
    """What enters and leaves the first K per change, and the projects behind it."""
    cases, helped, harmed, amounts = {}, set(), set(), Counter()
    for cid, change in changes.items():
        labels = change["labels"][draft]
        old, new = (picked(change, name, pool, cut) for name in ("sealed " + arm, arm))
        kept = set(picked(change, arm, pool, "all"))
        row = defaultdict(list)
        for sid in sorted(set(old) ^ set(new)):
            label = labels.get(sid, "unclassified")
            enters = sid in set(new)
            names = dict(affected="gained", unaffected="added") if enters else {}
            names = names or dict(affected="lost", unaffected="dropped")
            row[names.get(label, "unknown_in" if enters else "unknown_out")].append(sid)
            if not enters:
                row["displaced" if sid in kept else "withdrawn"].append(sid)
        if row:
            cases[cid] = dict(row)
            amounts.update({name: len(ids) for name, ids in row.items()})
            if row.keys() & {"gained", "dropped"}:
                helped.add(change["family"])
            if row.keys() & {"lost", "added"}:
                harmed.add(change["family"])
    return cases, sorted(helped), sorted(harmed), amounts


def compare_moves(saved, found):
    cases, helped, harmed, amounts = found
    kept = {
        cid: {name: ids for name, ids in row.items() if name != "family" and ids}
        for cid, row in saved["cases"].items()
    }
    require(kept == cases, "Other moved tests")
    require((saved["helped"], saved["harmed"]) == (helped, harmed), "Other projects")
    require({k: n for k, n in saved["totals"].items() if n} == dict(amounts), "Other amounts")


# Draws


def gap(sums):
    """Right minus left. One undefined side leaves the difference undefined."""
    left, right = rated(*sums[:3]), rated(*sums[3:])
    pairs = {name: (left[name]["value"], right[name]["value"]) for name in RATES}
    return {name: None if None in pair else pair[1] - pair[0] for name, pair in pairs.items()}


def draw(changes, left, right, pool):
    """The paired interval and the extremes without one project."""
    urn = defaultdict(lambda: [0] * 6)
    for change in changes:
        rows = [one(change, arm, pool, "all", "first") for arm in (left, right)]
        values = [row[name] for row in rows for name in ("tp", "fp", "fn")]
        urn[change["family"]] = [a + b for a, b in zip(urn[change["family"]], values, strict=True)]
    rows = [urn[name] for name in sorted(urn)]
    whole, choice = [sum(column) for column in zip(*rows, strict=True)], random.Random(SEED).choice
    gaps = []
    for _ in range(DRAWS):
        sample = [choice(rows) for _ in rows]
        gaps.append(gap([sum(column) for column in zip(*sample, strict=True)]))
    apart = [gap([a - b for a, b in zip(whole, row, strict=True)]) for row in rows]
    found = {}
    for name in RATES:
        values = sorted(row[name] for row in gaps if row[name] is not None)
        others = [row[name] for row in apart if row[name] is not None]
        found[name] = dict(
            observed=gap(whole)[name],
            low=values[len(values) * 25 // 1000] if values else None,
            high=values[len(values) * 975 // 1000] if values else None,
            least=min(others, default=None),
            most=max(others, default=None),
        )
    return found


def close(left, right):
    if None in (left, right):
        return left is right
    return isclose(left, right, rel_tol=1e-12, abs_tol=1e-15)


# The study


def audit(report, known):
    """Rebuild and compare everything that the study counted."""
    rebuild(report, known)
    present = {cid: known[cid] for cid in report["cases"]}
    groups = dict(
        panel={c: row for c, row in present.items() if row["stratum"] in PANEL},
        history={c: row for c, row in present.items() if row["population"] == "history"},
        vantage={c: row for c, row in present.items() if row["population"] == "vantage"},
    )
    groups = {name: rows for name, rows in groups.items() if rows}
    require(report["populations"].keys() == groups.keys(), "Other populations")
    parts = [(name, rows, report["populations"][name], "first") for name, rows in groups.items()]
    if "vantage" in groups:
        parts.append(("second", groups["vantage"], report["second"], "second"))
    rows = 0
    for name, changes, saved, draft in parts:
        require(saved["cases"] == len(changes), f"{name}: other changes")
        for pool, cut in product(POOLS, CUTS):
            arms = saved["totals"][pool][cut]
            require(set(arms) == {"parent", *ARMS, *("sealed " + a for a in ARMS)}, "Other arms")
            for arm, amounts in arms.items():
                again = total(changes.values(), arm, pool, cut, draft)
                require(amounts == again, f"{name} {pool} {cut} {arm}: another total")
                rows += 1
            for arm in ARMS:
                compare_moves(saved["moves"][arm][pool][cut], moved(changes, arm, pool, cut, draft))
    draws = 0
    for arm, pool, left in product(ARMS, POOLS, ("sealed", "parent")):
        if "vantage" not in groups:
            break
        name = "parent" if left == "parent" else "sealed " + arm
        saved = report["differences"][arm][pool][left]
        for rate, row in draw(groups["vantage"].values(), name, arm, pool).items():
            interval, apart = (
                saved["bootstrap"]["difference"][rate],
                saved["leave_one_out"][rate],
            )
            pairs = (
                (row["observed"], saved["bootstrap"]["observed"][rate]),
                (row["low"], interval["low"]),
                (row["high"], interval["high"]),
                (row["least"], apart["low"]),
                (row["most"], apart["high"]),
            )
            require(all(close(*pair) for pair in pairs), f"{arm} {pool} {rate}: another interval")
            draws += 1
    proofs(report, known)
    return dict(changes=len(present), totals=rows, intervals=draws, proofs=len(report["proofs"]))


def proofs(report, known):
    """The list of new proofs has to repeat the claims, and each label the review behind it."""
    claims = {
        (cid, sid): claim["record"]
        for cid, case in report["cases"].items()
        for sid, claim in case.get("claims", {}).items()
    }
    listed = {(row["case"], row["id"]): row for row in report["proofs"]}
    require(listed.keys() == claims.keys(), "Other new proofs")
    for (cid, sid), row in listed.items():
        record, arms = claims[cid, sid], known[cid]["arms"]
        same = all(row[key] == record[key] for key in ("claim", "tier", "assumptions"))
        labels = {draft: found[sid] for draft, found in known[cid]["labels"].items()}
        old, new = (sid in arms[name] for name in ("sealed combined", "combined"))
        effect = "added" if new > old else "withdrawn" if old > new else ""
        require(same and row["labels"] == labels and row["effect"] == effect, "Another proof row")
    wrong = {
        (cid, sid)
        for cid, case in report["cases"].items()
        for sid, label in known[cid]["labels"]["first"].items()
        if case["metaclasses"]
        and sid not in known[cid]["direct"]
        and label == ("unaffected" if sid in known[cid]["arms"]["combined"] else "affected")
    }
    require({(row["case"], row["id"]) for row in report["remaining"]} == wrong, "Other mistakes")


# Documents


def percent(row):
    return "—" if row["value"] is None else f"{100 * row['value']:.2f}%"


def points(value):
    return "—" if value is None else f"{100 * value:+.2f}"


def cells(row):
    return [*(f"{row[name]:,}" for name in AMOUNTS), *(percent(row[name]) for name in RATES)]


def shown(arm):
    return f"`{arm.removeprefix('sealed ')}`" + (", milestone 96" if "sealed" in arm else "")


def trio(row):
    return f"{row['tp']} / {row['fp']} / {row['uncertain'] + row['unclassified']}"


def tables(report, known, seal):
    found = {}
    every = ("parent", *(name for arm in ARMS for name in ("sealed " + arm, arm)))
    parts = report["populations"] | dict(second=report["second"])
    for name, part in parts.items():
        for pool in POOLS:
            totals = part["totals"][pool]
            key = f"{name}-{pool.replace('_', '-')}"
            arms = ("parent", "sealed combined", "additions", "cuts", "combined", "unconditional")
            rows = [(shown(arm), *cells(totals["all"][arm])) for arm in arms]
            found[key] = grid(("Order", *WIDE), rows)
            rows = [(shown(a), *(trio(totals[cut][a]) for cut in CUTS)) for a in every]
            found[key + "-budgets"] = grid(("Order", *CUTS[:-1], "No budget"), rows)
            rows = [(shown(a), cut, *cells(totals[cut][a])) for a in every for cut in CUTS]
            found[key + "-full"] = grid(("Order", "K", *WIDE), rows, left=2)
    scope = []
    for cid, case in report["cases"].items():
        if case["metaclasses"]:
            names = ", ".join(f"`{inert(name)}`" for name in case["metaclasses"])
            scope.append((f"`{cid}`", inert(known[cid]["family"]), case["population"], names))
    found["scope"] = grid(("Change", "Project", "Population", "Classes"), scope, left=4)
    lists = dict(moved=[], quiet=Counter())
    for row in report["proofs"]:
        labels = " / ".join(dict.fromkeys(row["labels"].values()))
        leans = ", ".join(inert(": ".join(pair)) for pair in row["assumptions"]) or "none"
        if row["effect"]:
            names = f"`{row['case']}`", f"`{inert(row['id'])}`"
            lists["moved"].append((*names, row["effect"], labels, row["tier"], leans))
        else:
            lists["quiet"][row["case"], row["claim"], row["outcome"], labels] += 1
    names = ("Change", "Test", "Effect", "Label", "Tier", "Assumptions")
    found["moved"] = grid(names, lists["moved"], left=6)
    rows = [(f"`{c}`", *rest, n) for (c, *rest), n in sorted(lists["quiet"].items())]
    found["quiet"] = grid(("Change", "Proof", "Outcome", "Label", "Tests"), rows, left=4)
    rows = []
    for name, part in report["populations"].items():
        for arm in ("additions", "cuts", "combined"):
            move = part["moves"][arm]["unchanged"]["all"]
            sides = [", ".join(map(inert, move[key])) or "none" for key in ("helped", "harmed")]
            rows.append((TITLES[name], f"`{arm}`", *sides))
    found["projects"] = grid(("Population", "Order", "Helped", "Harmed"), rows, left=4)
    stops = Counter(
        (row["case"], "selected" if row["selected"] else "missed", row["label"], *row["why"][0])
        for row in report["remaining"]
    )
    rows = [(f"`{c}`", *rest, inert(why), n) for (c, *rest, why), n in sorted(stops.items())]
    names = ("Change", "Now", "Label", "Obligation", "First reason", "Tests")
    found["remaining"] = grid(names, rows, left=5)
    rows = [
        (f"`{row['case']}`", f"`{inert(row['id'])}`", row["label"])
        + (("yes" if row["metaclass"] else "no"), "; ".join(inert(why) for _, why in row["why"]))
        for row in report["remaining"]
    ]
    names = ("Change", "Test", "Label", "Names a metaclass", "All reasons")
    found["remaining-ids"] = grid(names, rows, left=5)
    rows = [
        (f"`{c}`", kind, f"`{inert(s)}`", inert(w)) for c, kind, s, w in report["checks"]["refused"]
    ]
    found["refused"] = grid(("Change", "Proof", "Test", "Answer of the checker"), rows, left=4)
    rows = []
    for arm, (left, title) in product(
        ("additions", "cuts", "combined"),
        (("sealed", "milestone 96"), ("parent", "milestone 94")),
    ):
        row = draw([c for c in known.values() if c["population"] == "vantage"], *ends(arm, left))
        for rate in RATES[:2]:
            r = row[rate]
            rows.append(
                (f"`{arm}`", title, rate, points(r["observed"]))
                + (f"{points(r['low'])} to {points(r['high'])}",)
                + (f"{points(r['least'])} to {points(r['most'])}",)
            )
    names = ("Order", "Against", "Rate", "Points", "95% of draws", "One project left out")
    found["draws"] = grid(names, rows, left=3)
    same = seal["regression"]
    counts = Counter((row["what"], row["claim"], row["label"]) for row in same["rows"])
    gone = sum(row["what"] in ("lost", "opposite") for row in same["rows"])
    crashed = sum("internal " in row["reason"] for row in same["rows"] if row["what"] == "lost")
    rows = [
        ("changes asked", same["changes"]),
        ("changes that define or name a metaclass", same["metaclass"]),
        ("tests asked", f"{same['tests']:,}"),
        ("sealed proofs compared", f"{same['proofs']:,}"),
        ("sealed proofs that the extended method repeats", f"{same['proofs'] - gone:,}"),
        ("sealed proofs that it does not repeat", gone),
        ("of these, after an internal stop", crashed),
        ("unproved tests with another open obligation", same["reasons"]),
    ]
    rows += [
        (f"{WHAT[what]}, {PROOF[kind]}, {label}", n)
        for (what, kind, label), n in sorted(counts.items())
    ]
    found["regression"] = grid(("What", "Number"), rows)
    names = ("Change", "Test", "Proof", "Departure", "Label", "Reason")
    rows = [
        (row["what"], f"`{row['case']}`", f"`{inert(row['id'])}`", PROOF[row["claim"]])
        + (WHAT[row["what"]], row["label"], inert(row["reason"]))
        for row in same["rows"]
    ]
    found["departures"] = grid(names, [row[1:] for row in rows if row[0] != "added"], left=6)
    found["departures-added"] = grid(names, [row[1:] for row in rows if row[0] == "added"], left=6)
    now, old = (report["populations"]["vantage"]["totals"]["unchanged"]["all"][n] for n in HEAD)
    found["headline"] = [
        "Vantage, unchanged tests, no budget. The combined order selects "
        f"{now['tp']} of {now['tp'] + now['fn']} draft affected tests, before {old['tp']}, and "
        f"{now['fp']} unaffected ones, before {old['fp']}."
    ]
    return found


HEAD = ("combined", "sealed combined")
PROOF = dict(reach="arrival", avoid="avoidance")
WHAT = dict(
    added="new proof",
    lost="no proof any more",
    opposite="a proof of the opposite",
    record="another record of the same proof",
)


def ends(arm, left):
    return ("parent" if left == "parent" else "sealed " + arm), arm, "unchanged"


def publish(found, write):
    """Compare the tables of all documents, or write them. Nothing is written on an error."""
    pages = {name: (DATA / name).read_text() for name in DOCUMENTS}
    done = {name: fill(page, found) for name, page in pages.items()}
    stale = [name for name in DOCUMENTS if done[name] != pages[name]]
    require(write or not stale, f"Stale tables in {', '.join(stale)}. Run with --write")
    for name in stale:
        (DATA / name).write_text(done[name])
    print("Filled" if write else "Checked", "the tables of", ", ".join(DOCUMENTS))


def compared(seal, known):
    """Every row of the comparison names a known test with its label. A new proof is new."""
    for row in seal["regression"]["rows"]:
        change, sid = known[row["case"]], row["id"]
        require(row["what"] in WHAT and row["claim"] in PROOF, "Unknown departure")
        require(change["labels"]["first"][sid] == row["label"], "A departure with another label")
        old = change["facts"]["reach"].keys() | change["facts"]["avoid"].keys()
        require(row["what"] != "added" or sid not in old, "A new proof that is not new")


def sealed(seal, report):
    """The receipt repeats the report and names files that still have the same bytes."""
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    totals = {
        name: {
            pool: {
                arm: {key: row[key] for key in (*AMOUNTS, *RATES)}
                for arm, row in cuts["all"].items()
            }
            for pool, cuts in part["totals"].items()
        }
        for name, part in groups.items()
    }
    require(seal["totals"] == totals, "The receipt has other totals")
    require(seal["parents"] == report["parents"], "The receipt names other parents")
    require(seal["predictions"] == report["predictions"], "The receipt has other predictions")
    for name, value in seal["program"]["files"].items():
        checked(ROOT, name, value)


def main():
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft", action="store_true", help="a complete draft without a receipt")
    mode.add_argument("--write", action="store_true", help="fill the tables of the documents")
    args = parser.parse_args()
    if args.draft:
        report = json.loads((REPORTS / "metaclass-flow-draft.json").read_bytes())
    else:
        seal = json.loads((DATA / "receipt.json").read_bytes())
        report = json.loads(checked(REPORTS, "metaclass-flow.json", seal["sha256"]))
        sealed(seal, report)
    raw = CLOSURE.read_bytes()
    closure = json.loads(raw)
    require(report["parents"]["closure"] == closure["sha256"], "Detached parent")
    require(report["parents"]["facts"] == closure["facts"], "Detached facts")
    known = historical(closure) | recent()
    print("Recounted", json.dumps(audit(report, known)))
    if not args.draft:
        compared(seal, known)
        publish(tables(report, known, seal), args.write)


if __name__ == "__main__":
    main()

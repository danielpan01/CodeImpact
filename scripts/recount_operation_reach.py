"""Recount the operation reach report from saved ids, saved records and the immutable labels.

python -m scripts.recount_operation_reach [--draft | --write]

Shares no code with the evaluator, the older scorers, the producer or the checker. It reads no
analyzed source, so it only compares the source digests of each record with those of its change. The
tables of the study documents are rendered here from the recounted report. A plain run fails on a
stale table. A draft has no receipt and never reaches a document.
"""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
VERSION = "operation-reach-v1"
DATA = ROOT / "datasets" / VERSION
REPORTS = ROOT / "reports"
OUTPUT = REPORTS / "operation-reach.json"
DRAFT = REPORTS / "operation-reach-draft.json"
PARENT = ROOT / "datasets/fixture-runner-v1/receipt.json"
PARENT_PIN = "845a31d1ee48857e41d730eaeca2700225db922589bdb447eddfe9dc1ce225f4"
LIFECYCLE = ROOT / "datasets/lifecycle-flow-v1"
LIFECYCLE_PIN = "bb6c440730b3b3519c96521b7ddca6017d2b850527e39b08949736793a3329cd"
DOCUMENTS = ("README.md", "BUDGETS.md", "MISSES.md")

POOLS = ("unchanged", "whole_head")
CUTS = ("1", "3", "5", "10", "all")
ARMS = ("before", "after")
LABELS = ("affected", "unaffected", "uncertain", "unclassified")
TIERS = ("confirmed", "conditional")
MECHANISMS = ("entry", "application")
ARRIVALS = ("operation", "gap", "binding", "absent", "default")
USES = ("proposed", *TIERS, "refused", "projects", "authored")
STATES = ("rejected", "unsupported", "exhausted", "unavailable")
DEFECTS = ("internal ", "undecided: the checker stopped with ")
OVERRUN = DEFECTS[1] + "Slow"
POPULATIONS = ("history", "previous_panel", "authored")
AUTHORED = ("authored", "control", "derived", "response-control")
COLUMNS = ["selected", "tp", "fp", "fn", "tn", "uncertain_selected", "unclassified_selected"]
COUNTS = ("eligible", "direct", *COLUMNS, *LABELS, "saturated")
RATES = ("precision", "recall", "f1", "average_precision", "reciprocal_rank")
JUDGED = {"judged", "repository", "population"}
RUNNER = ["", [0, 0, 0, 0]]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


# Ancestry


def read(path, digest):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == digest, f"{path.name} differs from its recorded digest")
    return json.loads(raw)


def lineage():
    """The Meridian report, the three additions after it, and the digest of the last one."""
    pin = last = read(PARENT, PARENT_PIN)["sha256"]
    steps = {}
    for name, link in (
        ("fixture-runner-v1", "parent"),
        ("logging-delivery-v1", "parent"),
        ("constructor-flow-v1", "meridian"),
    ):
        steps[name] = read(REPORTS / (name + ".json"), pin)
        pin = steps[name][link]
    report = read(REPORTS / "meridian-v1/report.json", pin)
    pins, oldest = read(LIFECYCLE / "pins.json", LIFECYCLE_PIN), {}
    for name, key, part in (
        ("first-result", "first", "development"),
        ("fresh-first", "fresh", "cases"),
    ):
        oldest |= read(LIFECYCLE / (name + ".json"), pins[key])[part]
    for cid, record in report["cases"].items():
        while record.get("reference"):
            record = record["reference"]
        if "lifecycle" not in record:  # The report names these decisions for later changes only.
            record["lifecycle"] = oldest[cid]["lifecycle"]
    return report, dict(reversed(steps.items())), last


def barred(case):
    """Tests that an earlier study vetoed, decided or selected, from the raw nested records."""
    prism = case["reference"]
    horizon = prism["reference"]
    atlas = horizon["reference"]
    safe = atlas["reference"]
    found = {s for _, s in safe["prior_exclusions"]} | set(safe["orders"]["combined"])
    found |= {change["symbol"] for change in safe["changes"]}
    for record, keys in (
        (atlas, ("invalid", "decisions")),
        (horizon, ("audits", "decisions")),
        (prism, ("vetoes", "decisions")),
        (case, ("vetoes", "decisions", "safety")),
    ):
        for key in keys:
            found.update(record[key])
    return found


def withdrawn(case):
    """Tests that a study removed on purpose, at any depth."""
    found, record = set(), case
    while record:
        found |= {s for _, s in record.get("prior_exclusions", ())}
        for decisions in (record.get("decisions", {}), record.get("lifecycle", {})):
            found |= {s for s, d in decisions.items() if d["action"] in ("remove", "exclude")}
        record = record.get("reference")
    return found


# Arithmetic


def view(case, order, kinds, pool, cut):
    """Every number of one arm, pool and budget, counted from the ids."""
    labels, direct = case["labels"], set(case["direct"])
    population = labels.keys() - (direct if pool == "unchanged" else set())
    queue = [sid for sid in order if sid in population]
    picks = queue if cut == "all" else queue[: int(cut)]
    shown = Counter(labels[sid] for sid in picks)
    everything = Counter(labels[sid] for sid in population)
    ranks = [i for i, sid in enumerate(picks, 1) if labels[sid] == "affected"]
    tp, fp, fn = len(ranks), shown["unaffected"], everything["affected"] - len(ranks)
    unknown = everything["uncertain"] + everything["unclassified"]
    known, positive = tp + fp, tp + fn
    return dict(
        counts=dict(
            eligible=len(population),
            direct=len(direct),
            selected=len(picks),
            tp=tp,
            fp=fp,
            fn=fn,
            tn=everything["unaffected"] - fp,
            **{label: everything[label] for label in LABELS},
            uncertain_selected=shown["uncertain"],
            unclassified_selected=shown["unclassified"],
            saturated=int(cut != "all" and tp == int(cut)),
        ),
        first=ranks[0] if ranks else None,
        rates=dict(
            precision=tp / known if known else None,
            recall=tp / positive if positive else None,
            f1=2 * tp / (2 * tp + fp + fn) if known and positive else None,
            average_precision=sum(n / rank for n, rank in enumerate(ranks, 1)) / positive
            if positive and not unknown
            else None,
            reciprocal_rank=(1 / ranks[0] if ranks else 0.0) if positive else None,
        ),
        evidence=Counter(kinds[sid] for sid in picks),
        missed=sorted(s for s in population - set(picks) if labels[s] == "affected"),
    )


def merge(views):
    """One saved total from the views of its changes."""
    counts, evidence = Counter(), Counter()
    for v in views:
        counts.update(v["counts"])
        evidence.update(v["evidence"])
    tp, known, positive = counts["tp"], counts["tp"] + counts["fp"], counts["tp"] + counts["fn"]
    macro = {}
    for name in RATES:
        defined = [v["rates"][name] for v in views if v["rates"][name] is not None]
        macro[name] = dict(value=mean(defined) if defined else None, defined=len(defined))
    return dict(
        cases=len(views),
        **{name: counts[name] for name in COUNTS},
        precision=dict(numerator=tp, denominator=known, value=tp / known if known else None),
        recall=dict(numerator=tp, denominator=positive, value=tp / positive if positive else None),
        f1=2 * tp / (known + positive) if known and positive else None,
        macro=macro,
        evidence=dict(evidence),
    )


# Audit


def ordered(case, rows):
    """The parent order with one evidence category per test."""
    order, kinds = list(case["orders"]["combined"]), dict(case["categories"]["combined"])
    for name, row in rows.items():
        need(row["retained"] == order and row["withdrawn"] == [], f"{name} has another order")
        order += sorted(row["claims"])
        kinds.update(dict.fromkeys(row["claims"], name))
    return order, kinds


def records(cid, row):
    """Each saved record names its own test, sources and assumptions, and has its own digest."""
    found = row["claims"] | row["rejected"]
    need(row["digests"].keys() == found.keys(), f"{cid}: records and digests differ")
    for sid, record in found.items():
        where = f"{cid} {sid}"
        need(sha(text(record)) == row["digests"][sid], f"{where}: forged record")
        head = (record["version"], record["claim"], record["test"])
        need(head == (VERSION, "reach", sid), f"{where}: record of another claim")
        aside = sum(record[side]["aside"] for side in ("base", "head"))
        loose = any(kind == "baseline" for kind, _ in record["assumptions"])
        need(bool(aside) == loose, f"{where}: scripts set aside without their assumption")
        need(record["tier"] == TIERS[loose], f"{where}: wrong tier")
        for side in ("base", "head"):
            part = record[side]
            need(part["source"] == row["sources"][side], f"{where}: other sources")
            need(part["arrivals"] and part["scripts"] > part["aside"], f"{where}: no arrival")
            # The runner itself can read a changed name. Then no project function is active.
            first = [a["chain"][0] for a in part["arrivals"] if a["chain"]]
            need(all(call[:2] == RUNNER for call in first), f"{where}: chain without a runner")
    return len(found)


def accounted(cid, case, row, order):
    """Every known test has exactly one place in the record."""
    labels, direct, picked = case["labels"], set(case["direct"]), set(order)
    need(len(picked) == len(order) and picked <= labels.keys(), f"{cid}: invalid parent order")
    need(row["retained"] == order and row["withdrawn"] == [], f"{cid}: changed parent order")
    rest = labels.keys() - direct - picked
    candidates = rest - barred(case) - withdrawn(case)
    need(row["ineligible"] == sorted(rest - candidates), f"{cid}: other tests are excluded")
    claims, outcomes = row["claims"], row["outcomes"]
    need(not claims.keys() & outcomes.keys(), f"{cid}: a test has two outcomes")
    asked = claims.keys() | outcomes.keys()
    need(asked == candidates | (picked - direct), f"{cid}: a test is missing or was never asked")
    need(row["added"] == sorted(claims.keys() & candidates), f"{cid}: additions differ from claims")
    need(row["mechanism"].keys() == claims.keys(), f"{cid}: claims without a mechanism")
    need(set(row["proposed"].values()) <= set(MECHANISMS), f"{cid}: unknown mechanism")
    accepted = {s: how for s, how in row["proposed"].items() if s in claims}
    need(row["mechanism"] == accepted, f"{cid}: a claim has two mechanisms")
    need(row["proposed"].keys() == claims.keys() | row["rejected"].keys(), f"{cid}: lost proposal")
    for sid, record in (claims | row["rejected"]).items():
        called = [link[2] for a in record["head"]["arrivals"] for link in a["chain"][1:]]
        names = [symbol.rpartition("::")[2] for symbol in called]
        if row["proposed"][sid] == "entry":
            fits = not any(name.endswith("__call__") for name in names)
        else:
            fits = any("." in name for name in names)  # A nested function or a method.
        need(fits, f"{cid} {sid}: the chain shows another mechanism")
    refused = {s for s, o in outcomes.items() if o["state"] == "rejected"}
    need(refused == row["rejected"].keys(), f"{cid}: rejected records differ")
    known = all(o.keys() == {"state", "reason"} and o["state"] in STATES for o in outcomes.values())
    need(known and all(o["reason"] for o in outcomes.values()), f"{cid}: untyped outcome")
    late = any(o["reason"] == OVERRUN for o in outcomes.values())
    need(not late, f"{cid}: an overrun counted as an answer")


def explained(case, row, missed):
    """State and reason of each affected test that is still missing."""
    found = {}
    for sid in missed:
        if sid in case["direct"]:
            found[sid] = "edited"
        else:
            found[sid] = row["outcomes"].get(sid, dict(state="ineligible"))["state"]
    return found


def audit(report, meridian, steps):
    """Recompute everything the report adds up. Returns how much was compared."""
    cases = report["cases"]
    columns = [*COLUMNS, "first_affected_rank"]
    need(report["version"] == VERSION and report["columns"] == columns, "Another report format")
    need(cases.keys() == meridian["cases"].keys(), "A change disappeared")
    for step in steps.values():
        need(step["cases"].keys() == cases.keys(), "The parents cover other changes")
        need(step["unavailable"] == report["unavailable"], "Unavailable changes differ")
    need(report["unavailable"] == sorted(meridian["unavailable"]), "Unavailable changes differ")
    free = {c: {k: v for k, v in row.items() if k not in JUDGED} for c, row in cases.items()}
    need(report["predictions"] == sha(text(free) + "\n"), "Decisions differ from their digest")

    checked = Counter()
    cells = defaultdict(list)
    changes = {name: {} for name in ("recovered", "unwanted", "missed", "disputed")}
    asked = {name: {role: Counter() for role in ("eligible", "selected")} for name in POPULATIONS}
    for cid, case in sorted(meridian["cases"].items()):
        row, labels = cases[cid], case["labels"]
        judged = row["judged"]
        need(row["repository"] == case["repository"], f"{cid}: another repository")
        need(row["population"] == case["population"], f"{cid}: another population")
        order, kinds = ordered(case, {name: step["cases"][cid] for name, step in steps.items()})
        accounted(cid, case, row, order)
        checked["records"] += records(cid, row)
        groups = ["history", "project/" + case["repository"]]
        groups += ["previous_panel"] if cid in meridian["fresh"] else []
        groups += ["authored"] if case["population"] in AUTHORED else []

        orders = dict(before=order, after=order + row["added"])
        evidence = dict(before=kinds, after=kinds | dict.fromkeys(row["added"], VERSION))
        for pool, cut, arm in product(POOLS, CUTS, ARMS):
            seen = view(case, orders[arm], evidence[arm], pool, cut)
            compact = [seen["counts"][name] for name in COLUMNS] + [seen["first"]]
            need(judged["scores"][pool][cut][arm] == compact, f"{cid} {pool} {cut} {arm}: count")
            checked["cases"] += 1
            if (cut, arm) == ("all", "after"):
                need(judged["remaining"][pool] == seen["missed"], f"{cid} {pool}: other misses")
            for group in groups:
                cells[group, pool, cut, arm].append(seen)

        missed = judged["remaining"]["whole_head"]
        states = {sid: why["state"] for sid, why in judged["missed"].items()}
        need(states == explained(case, row, missed), f"{cid}: unexplained miss")
        for sid, why in judged["missed"].items():
            need(row["outcomes"].get(sid, why) == why, f"{cid} {sid}: another reason")
        need(judged["added"] == {s: labels[s] for s in row["added"]}, f"{cid}: changed label")
        tiers = {s: r["tier"] for s, r in row["claims"].items()}
        disputed = {s: tier for s, tier in tiers.items() if labels[s] == "unaffected"}
        need(judged["disputed"] == disputed, f"{cid}: disputed claims differ")
        for name, value in (
            ("recovered", [s for s in row["added"] if labels[s] == "affected"]),
            ("unwanted", {s: labels[s] for s in row["added"] if labels[s] != "affected"}),
            ("missed", judged["missed"]),
            ("disputed", disputed),
        ):
            if value:
                changes[name][cid] = value
        ends = tiers | {s: o["state"] for s, o in row["outcomes"].items()}
        for sid, end in ends.items():
            for group in set(groups) & set(POPULATIONS):
                asked[group]["selected" if sid in order else "eligible"][end] += 1
    need(report["changes"] == changes, "Lists of changes differ")
    need(report["forms"] == used(cases), "Counts of forms differ")
    ends = (*TIERS, *STATES)
    recounted = {n: {r: {e: c[e] for e in ends} for r, c in by.items()} for n, by in asked.items()}
    need(report["asked"] == recounted, "Outcome counts differ")

    names = {*POPULATIONS, *(group for group, *_ in cells)}
    need(report["totals"].keys() == names, "Groups differ")
    for name, pool, cut, arm in product(sorted(names), POOLS, CUTS, ARMS):
        total = merge(cells[name, pool, cut, arm])
        need(report["totals"][name][pool][cut][arm] == total, f"{name} {pool} {cut} {arm}: total")
        checked["totals"] += 1
        if arm == "before" and name in (last := steps["fixture-runner-v1"]["totals"]):
            need(last[name][pool][cut]["after"] == total, f"{name} {pool} {cut}: parent total")
    return dict(checked)


def used(cases):
    """The table of forms, from the saved records alone."""
    rows = []
    for cid, case in cases.items():
        spot = ("authored", cid)
        if case["population"] not in AUTHORED:
            spot = ("projects", case["repository"])
        for sid, how in case["proposed"].items():
            record = case["claims"].get(sid) or case["rejected"][sid]
            ends = {a["kind"] for side in ("base", "head") for a in record[side]["arrivals"]}
            need(ends <= set(ARRIVALS), f"{cid} {sid}: unknown arrival")
            state = record["tier"] if sid in case["claims"] else "refused"
            rows += [(form, state, spot) for form in {how, *ends}]
    table = {}
    for form in (*MECHANISMS, *ARRIVALS):
        mine = [(state, spot) for name, state, spot in rows if name == form]
        states = Counter(state for state, _ in mine)
        spots = Counter(kind for kind, _ in {spot for state, spot in mine if state in TIERS})
        table[form] = dict(proposed=len(mine)) | {s: states[s] for s in (*TIERS, "refused")}
        table[form] |= {kind: spots[kind] for kind in ("projects", "authored")}
    return table


def sealed(receipt, report):
    """The receipt repeats a part of the report and says nothing else."""
    kept = (*COLUMNS, *RATES[:3])
    expected = dict(
        version=VERSION,
        sha256=receipt["sha256"],
        parent=report["parent"],
        predictions=report["predictions"],
        cases=len(report["cases"]),
        unavailable=report["unavailable"],
        changes={c: row["judged"]["added"] for c, row in report["cases"].items() if row["added"]},
        asked=report["asked"],
        forms=report["forms"],
        totals={
            name: {
                pool: {
                    arm: {key: row[key] for key in kept}
                    for arm, row in report["totals"][name][pool]["all"].items()
                }
                for pool in POOLS
            }
            for name in POPULATIONS
        },
    )
    wrong = sorted(k for k in expected.keys() | receipt.keys() if expected.get(k) != receipt.get(k))
    need(not wrong, f"The receipt differs in {', '.join(wrong)}")


# Documents


def both(old, new, write=str):
    left, right = write(old), write(new)
    return left if left == right else f"{left} → {right}"


def percent(value):
    return "—" if value is None else f"{100 * value:.2f}%"


def line(*cells):
    return "| " + " | ".join(map(str, cells)) + " |"


def grid(names, rows, left=1):
    """A table. The first `left` columns are text and the others are numbers."""
    marks = ["---"] * left + ["---:"] * (len(names) - left)
    return [line(*names), line(*marks), *(line(*row) for row in rows)] if rows else ["None."]


def measured(arms, extra=True):
    """The cells of one comparison."""
    old, new = arms["before"], arms["after"]
    keys = ["tp", "fp", "fn", "tn"] + (
        ["uncertain_selected", "unclassified_selected"] if extra else []
    )
    cells = [both(old[k], new[k]) for k in keys]
    cells += [both(old[k]["value"], new[k]["value"], percent) for k in ("precision", "recall")]
    return [*cells, both(old["f1"], new["f1"], percent)]


COUNTED = ("TP", "FP", "FN", "TN")
RATED = ("Precision", "Recall", "F1")
WIDE = (*COUNTED, "U", "X", *RATED)
TITLES = dict(history="All 560", previous_panel="Meridian 24", authored="Authored examples")
WORDS = dict(unchanged="unchanged", whole_head="whole head")


def tables(report, meridian):
    """Every generated table by name."""
    totals, cases, changes = report["totals"], report["cases"], report["changes"]
    fresh = set(meridian["fresh"])
    out = {
        "totals": grid(
            ("Uncapped population", *COUNTED, *RATED),
            [
                (f"{TITLES[name]}, {WORDS[pool]}", *measured(totals[name][pool]["all"], False))
                for name in ("previous_panel", "history", "authored")
                for pool in POOLS
            ],
        )
    }
    ends = (*TIERS, *STATES)
    out["asked"] = grid(
        ("Tests asked", *(end.capitalize() for end in ends), "All"),
        [
            (f"{TITLES[name]}, {word}", *(found[end] for end in ends), sum(found.values()))
            for name in ("previous_panel", "history", "authored")
            for role, word in (
                ("eligible", "not in the parent order"),
                ("selected", "already selected"),
            )
            for found in [report["asked"][name][role]]
        ],
    )
    out["forms"] = grid(
        (
            "Form",
            "Proposed",
            *(end.capitalize() for end in TIERS),
            "Refused",
            "Projects",
            "Authored",
        ),
        [
            (f"{word} `{form}`", *(report["forms"][form][name] for name in USES))
            for word, some in (("Mechanism", MECHANISMS), ("Arrival", ARRIVALS))
            for form in some
        ],
    )
    upgrades = Counter()
    for cid, row in cases.items():
        labels = meridian["cases"][cid]["labels"]
        upgrades.update(
            (labels[s], c["tier"]) for s, c in row["claims"].items() if s not in row["added"]
        )
    out["upgrades"] = grid(
        ("Draft label of the selected test", "Confirmed", "Conditional"),
        [(label, *(upgrades[label, tier] for tier in TIERS)) for label in LABELS[:3]],
    )
    new = [(c, s, v) for c in sorted(cases) for s, v in cases[c]["judged"]["added"].items()]
    count = Counter(label for *_, label in new)
    examples = {c for c in cases if cases[c]["population"] in AUTHORED}
    out["headline"] = [
        f"Added tests: {len(new)} in {len({c for c, *_ in new})} changes. Draft labels: "
        + ", ".join(f"{count[label]} {label}" for label in LABELS)
        + ".",
        f"Meridian panel: {sum(c in fresh for c, *_ in new)}. "
        f"Authored examples: {sum(c in examples for c, *_ in new)}.",
    ]

    def rank(cid, sid):
        """Position among unchanged tests and in the whole head, before any budget cut."""
        row, direct = cases[cid], set(meridian["cases"][cid]["direct"])
        order = row["retained"] + row["added"]
        return f"{[s for s in order if s not in direct].index(sid) + 1} / {order.index(sid) + 1}"

    out["added"] = grid(
        ("Case", "Stable test ID", "Draft label", "Tier", "Mechanism", "Rank"),
        [
            (
                *(f"`{cid}`", f"`{sid}`", label),
                *(cases[cid]["claims"][sid]["tier"], cases[cid]["mechanism"][sid]),
                rank(cid, sid),
            )
            for cid, sid, label in new
        ],
        left=5,
    )
    leans = {role: Counter() for role in ("eligible", "selected")}
    for row in cases.values():
        for sid, record in row["claims"].items():
            kinds = {kind for kind, _ in record["assumptions"]} or {"none"}
            leans["eligible" if sid in row["added"] else "selected"].update(kinds)
    out["assumptions"] = grid(
        ("Assumption", "Added tests", "Already selected"),
        [
            (kind, *(count[kind] for count in leans.values()))
            for kind in sorted(leans["eligible"] | leans["selected"])
        ],
    )
    stops = {role: Counter() for role in ("eligible", "selected")}
    for row in cases.values():
        for sid, outcome in row["outcomes"].items():
            why = (
                outcome["reason"].partition(": ")[0]
                if outcome["state"] == "rejected"
                else outcome["reason"]
            )
            stops["selected" if sid in row["retained"] else "eligible"][outcome["state"], why] += 1
    every = stops["eligible"] + stops["selected"]
    top = sorted(every, key=lambda key: (-every[key], key))[:15]
    out["reasons"] = grid(
        ("Outcome", "First open transition", "Not selected before", "Already selected"),
        [(state, inert(why), *(c[state, why] for c in stops.values())) for state, why in top],
        left=2,
    )
    for name, pool in product(("previous_panel", "history", "authored"), POOLS):
        short = dict(previous_panel="panel").get(name, name)
        out[f"{short}-{pool.replace('_', '-')}"] = grid(
            ("Budget", *WIDE), [(cut, *measured(totals[name][pool][cut])) for cut in CUTS]
        )
    grown = sorted({cases[cid]["repository"] for cid in cases if cases[cid]["added"]})
    out["changed-projects"] = grid(
        ("Project", "Budget", *WIDE),
        [
            (name, cut, *measured(totals["project/" + name]["unchanged"][cut]))
            for name in grown
            for cut in CUTS
        ],
        left=2,
    )
    panel = sorted(cases[cid]["repository"] for cid in fresh)
    out["panel-projects"] = grid(
        ("Project", *WIDE),
        [(name, *measured(totals["project/" + name]["unchanged"]["all"])) for name in panel],
    )
    missed = [
        (cid, sid, why)
        for cid, found in sorted(changes["missed"].items())
        for sid, why in sorted(found.items())
    ]
    for name, chosen in (
        ("missed-panel", [m for m in missed if m[0] in fresh and m[2]["state"] != "edited"]),
        ("missed-earlier", [m for m in missed if m[0] not in fresh and m[2]["state"] != "edited"]),
        ("missed-edited", [m for m in missed if m[2]["state"] == "edited"]),
    ):
        out[name] = grid(
            ("Case", "Stable test ID", "Outcome", "First open transition"),
            [(f"`{c}`", f"`{s}`", why["state"], inert(why["reason"])) for c, s, why in chosen],
            left=4,
        )
    out["defects"] = grid(
        ("Case", "Stable test ID", "Outcome", "Error"),
        [
            (f"`{cid}`", f"`{sid}`", outcome["state"], inert(outcome["reason"]))
            for cid, row in sorted(cases.items())
            for sid, outcome in sorted(row["outcomes"].items())
            if outcome["reason"].startswith(DEFECTS)
        ],
        left=4,
    )
    for name, word in (("unwanted", "Draft label"), ("disputed", "Tier")):
        out[name] = grid(
            ("Case", "Stable test ID", word, "Arrives in the head at"),
            [
                (f"`{cid}`", f"`{sid}`", value, places(cases[cid]["claims"][sid]))
                for cid, found in sorted(changes[name].items())
                for sid, value in sorted(found.items())
            ],
            left=4,
        )
    return out


def places(record):
    """The changed definitions where a claim ends."""
    symbols = dict.fromkeys(arrival["symbol"] for arrival in record["head"]["arrivals"])
    return ", ".join(f"`{symbol}`" for symbol in symbols)


def inert(reason):
    """A reason can quote analyzed source. Keep it on one line and inside its cell."""
    flat = " ".join(reason.split()).replace("|", "\\|")
    return flat if len(flat) <= 120 else flat[:117] + "..."


def fill(page, found):
    """Replace the text between `<!-- table NAME -->` and `<!-- end NAME -->`."""
    out, name = [], None
    for row in page.splitlines():
        if name is None:
            out.append(row)
            if row.startswith("<!-- table ") and row.endswith(" -->"):
                name = row[11:-4]
                need(name in found, f"Unknown table {name}")
                out += ["", *found[name], ""]
        elif row == f"<!-- end {name} -->":
            out.append(row)
            name = None
    need(name is None, f"Table {name} has no end")
    return "\n".join(out) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--draft", action="store_true", help="recount the draft and stop")
    mode.add_argument("--write", action="store_true", help="fill the tables of the documents")
    args = parser.parse_args(argv)
    meridian, steps, digest = lineage()
    if args.draft:
        report = json.loads(DRAFT.read_bytes())
    else:
        receipt = json.loads((DATA / "receipt.json").read_bytes())
        report = read(OUTPUT, receipt["sha256"])
        sealed(receipt, report)
    need(report["parent"] == digest, "The report has another parent")
    checked = audit(report, meridian, steps)
    print(
        f"Recounted {checked['totals']} totals, {checked['cases']} case rows and "
        f"{checked['records']} record digests for {len(report['cases'])} changes"
    )
    if args.draft:
        return
    found, stale = tables(report, meridian), []
    for name in DOCUMENTS:
        page = (DATA / name).read_text()
        done = fill(page, found)
        if done != page:
            stale.append(name)
            if args.write:
                (DATA / name).write_text(done)
    need(args.write or not stale, f"Stale tables in {', '.join(stale)}. Run with --write")
    print("Filled" if args.write else "Checked", "the tables of", ", ".join(DOCUMENTS))


if __name__ == "__main__":
    main()

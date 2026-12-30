"""Recount study results from saved orders and labels. Shares no code with the other scorers.

python -m scripts.review_metrics TABLE.json [--left A --right B] [--draws N --seed S] [--markdown]
"""

import argparse
import hashlib
import json
import random
from collections import Counter
from collections.abc import Iterable, Sequence
from itertools import product
from math import fsum
from pathlib import Path
from typing import Any, TypedDict, cast

POOLS = ("unchanged", "whole_head")
CUTS = ("1", "3", "5", "10", "all")
LABELS = ("affected", "unaffected", "uncertain")
UNKNOWN = ("uncertain", "unclassified")
COUNTS = ("selected", "tp", "fp", "fn", "tn", "uncertain", "unclassified")
RATES = ("precision", "recall", "f1")
EFFECTS = ("gained", "lost", "dropped", "added")
# The lifecycle study saved its decisions under its own name. The parent record contains them for
# its later changes only. The other ones are in the two sealed results of that study.
DECISIONS = ("decisions", "lifecycle")
LIFECYCLE_PIN = "bb6c440730b3b3519c96521b7ddca6017d2b850527e39b08949736793a3329cd"
LIFECYCLE = dict(first=("first-result.json", "development"), fresh=("fresh-first.json", "cases"))
ANCESTORS = ("logging-delivery-v1.json", "constructor-flow-v1.json", "meridian-v1/report.json")
DRAWS = 2000
SEED = 438

# Unit and empty-queue rule of every order metric. A change is one case of the table.
NOTES = {
    "first_hit": (
        "share of changes with an affected pick in the first K",
        "An empty queue is a miss. A change without an affected label is omitted.",
    ),
    "first_affected_rank": (
        "changes per one-based slot",
        "An empty or hitless queue is missed. A change without an affected label is omitted.",
    ),
    "mean_reciprocal_rank": (
        "mean of 1/rank per change",
        "An empty or hitless queue adds 0. A change without an affected label is omitted.",
    ),
    "average_precision": (
        "mean per change over its affected labels",
        "An empty queue adds 0. A change is omitted without an affected label, or with an "
        "uncertain label or an unknown pick.",
    ),
    "hitless_queues": ("changes with picks but no affected pick", "An empty queue is omitted."),
    "inspections_before_hit": (
        "unaffected picks before the first affected pick, per change",
        "An empty or hitless queue is omitted. Unknown picks are not counted.",
    ),
    "review_slots": ("picks in the first K", "An empty queue adds 0."),
    "uncertain_first": ("changes whose first pick is uncertain", "An empty queue is omitted."),
    "unknown_exposure": (
        "uncertain and unclassified share of the first K picks",
        "An empty queue is omitted.",
    ),
}


class Case(TypedDict):
    family: str
    stratum: str
    labels: dict[str, str]
    direct: list[str]
    orders: dict[str, list[str]]
    protected: list[str]


class Table(TypedDict):
    version: int
    arms: list[str]
    cases: dict[str, Case]


Cut = int | str
Row = dict[str, Any]


def need(condition: object, message: str) -> None:
    if not condition:
        raise ValueError(message)


# Input


def exact(value: Any, names: Iterable[str], where: str) -> None:
    need(isinstance(value, dict), f"{where}: expected an object")
    missing, unknown = set(names) - value.keys(), value.keys() - set(names)
    need(not missing, f"{where}: missing {sorted(missing)}")
    need(not unknown, f"{where}: unknown {sorted(map(str, unknown))}")


def distinct(value: Any, where: str) -> None:
    listed = isinstance(value, list) and all(isinstance(s, str) and s for s in value)
    need(listed, f"{where}: expected a list of ids")
    twice = sorted(s for s, n in Counter(value).items() if n > 1)
    need(not twice, f"{where}: duplicate {twice}")


def validate(table: Any, whole_head: Iterable[str] = ()) -> Table:
    """Refuse a malformed table. Arms in whole_head claim to recommend every direct edit."""
    exact(table, Table.__annotations__, "Table")
    need(type(table["version"]) is int and table["version"] == 1, "Table: unknown version")
    distinct(table["arms"], "Arms")
    claims = set(whole_head)
    need(table["arms"] and claims <= set(table["arms"]), "Arms: missing arm")
    need(isinstance(table["cases"], dict) and table["cases"], "Table: no cases")
    for cid, case in table["cases"].items():
        need(isinstance(cid, str) and cid, "Table: blank case id")
        exact(case, Case.__annotations__, cid)
        for key in ("family", "stratum"):
            need(isinstance(case[key], str) and case[key], f"{cid}: blank {key}")
        need(isinstance(case["labels"], dict), f"{cid}: expected a label for each id")
        distinct(list(case["labels"]), f"{cid} labels")
        odd = sorted({str(v) for v in case["labels"].values() if v not in LABELS})
        need(not odd, f"{cid}: unknown labels {odd}")
        for key in ("direct", "protected"):
            distinct(case[key], f"{cid} {key}")
        exact(case["orders"], table["arms"], f"{cid} orders")
        for arm, order in case["orders"].items():
            distinct(order, f"{cid} {arm}")
            absent = sorted(set(case["direct"]) - set(order)) if arm in claims else []
            need(not absent, f"{cid} {arm}: the whole head lacks direct edits {absent}")
    return cast(Table, table)


def unrepeated(pairs: list[tuple[str, Any]]) -> Row:
    distinct([key for key, _ in pairs], "JSON keys")
    return dict(pairs)


def load(path: Path) -> Table:
    """Read a saved table. Plain JSON parsing would keep the last of two equal keys."""
    return validate(json.loads(path.read_bytes(), object_pairs_hook=unrepeated))


def decided(case: Row, *actions: str) -> set[str]:
    """Ids with one of these decisions at any level."""
    found: set[str] = set()
    level: Row | None = case
    while level:
        rows = [row for key in DECISIONS for row in level.get(key, {}).items()]
        found.update(s for s, v in rows if v["action"] in actions)
        level = level.get("reference")
    return found


def retained(case: Row) -> list[str]:
    """Ids that a study decided to keep, at any level. Horizon calls a refused exclusion restore."""
    return sorted(decided(case, "retain", "restore"))


def lifecycle(folder: Path) -> dict[str, Row]:
    """The sealed lifecycle decisions of every change that this study knew."""
    raw = (folder / "pins.json").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == LIFECYCLE_PIN, "Another lifecycle study")
    pins, found = json.loads(raw), {}
    for key, (name, part) in LIFECYCLE.items():
        raw = (folder / name).read_bytes()
        need(hashlib.sha256(raw).hexdigest() == pins[key], f"{name}: not the recorded bytes")
        rows = json.loads(raw)[part]
        need(found.keys().isdisjoint(rows), f"{name}: repeated changes")
        found |= {cid: row["lifecycle"] for cid, row in rows.items()}
    return found


def entire(cases: dict[str, Row], folder: Path) -> dict[str, Row]:
    """Complete the oldest level of each change with the lifecycle decisions that it lacks."""
    lacking = {}
    for cid, case in cases.items():
        while case.get("reference"):
            case = case["reference"]
        if "lifecycle" not in case:
            lacking[cid] = case
    if lacking:
        known = lifecycle(folder)
        for cid, case in lacking.items():
            need(cid in known, f"{cid}: no lifecycle decisions")
            case["lifecycle"] = known[cid]
    return cases


def from_report(path: Path) -> Table:
    """Rebuild every order behind the fixture runner report without reading a saved total.

    The tracked receipt pins the report and each report pins its parent. Changes that the
    report lists as unavailable have no order and stay out.
    """
    path = path.resolve()
    receipt = path.parents[1] / "datasets" / path.stem / "receipt.json"
    pin = json.loads(receipt.read_bytes())["sha256"]
    chain: list[Row] = []
    for file in (path, *(path.parent / name for name in ANCESTORS)):
        raw = file.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == pin, f"{file.name}: not the recorded bytes")
        report = json.loads(raw)
        chain.insert(0, report)
        # The constructor report extends Meridian. Its parent field names a side receipt.
        pin = report.get("meridian", report.get("parent"))
    base, *steps = chain
    for step in steps:
        need(step["cases"].keys() == base["cases"].keys(), f"{step['version']}: other cases")
    cases = {}
    for cid, source in entire(base["cases"], receipt.parents[1] / "lifecycle-flow-v1").items():
        order = source["orders"]["combined"]
        orders = {base["version"]: order}
        for step in steps:
            row = step["cases"][cid]
            intact = row["retained"] == order and not row["withdrawn"]
            need(intact, f"{cid}: {step['version']} does not extend its parent")
            order = order + sorted(row["claims"])
            orders[step["version"]] = order
        cases[cid] = {
            "family": source["repository"],
            "stratum": source["population"],
            "labels": {s: v for s, v in source["labels"].items() if v != "unclassified"},
            "direct": source["direct"],
            "orders": orders,
            "protected": retained(source),
        }
    return validate({"version": 1, "arms": [r["version"] for r in chain], "cases": cases})


def subset(table: Table, strata: Iterable[str]) -> Table:
    wanted = set(strata)
    unknown = wanted - {case["stratum"] for case in table["cases"].values()}
    need(wanted and not unknown, f"Unknown strata {sorted(unknown)}")
    cases = {cid: case for cid, case in table["cases"].items() if case["stratum"] in wanted}
    return {"version": 1, "arms": table["arms"], "cases": cases}


# One change


def limit(cut: Cut) -> int | None:
    need(str(cut) in CUTS, f"Unknown cut {cut!r}")
    return None if cut == "all" else int(cut)


def hidden(case: Case, pool: str) -> set[str]:
    need(pool in POOLS, f"Unknown pool {pool!r}")
    return set(case["direct"]) if pool == "unchanged" else set()


def queue(case: Case, arm: str, pool: str) -> list[str]:
    """Uncapped order inside a pool. Direct edits leave the unchanged pool before any cut."""
    need(arm in case["orders"], f"Missing arm {arm!r}")
    order, out = case["orders"][arm], hidden(case, pool)
    need(len(order) == len(set(order)), f"Duplicate id in {arm!r}")
    return [s for s in order if s not in out]


def labelled(case: Case, pool: str) -> dict[str, str]:
    out = hidden(case, pool)
    need(set(case["labels"].values()) <= set(LABELS), "Unknown label")
    return {s: v for s, v in case["labels"].items() if s not in out}


def tally(case: Case, arm: str, pool: str, cut: Cut) -> tuple[Counter[str], Counter[str]]:
    """Labels of the first K picks, then of the labelled definitions left out."""
    labels = labelled(case, pool)
    picks = set(queue(case, arm, pool)[: limit(cut)])
    return (
        Counter(labels.get(s, "unclassified") for s in picks),
        Counter(v for s, v in labels.items() if s not in picks),
    )


def counts(case: Case, arm: str, pool: str, cut: Cut) -> dict[str, int]:
    """Unknown picks use slots and stay outside tp, fp, fn and tn."""
    picked, left = tally(case, arm, pool, cut)
    return {
        "selected": picked.total(),
        "tp": picked["affected"],
        "fp": picked["unaffected"],
        "fn": left["affected"],
        "tn": left["unaffected"],
        "uncertain": picked["uncertain"],
        "unclassified": picked["unclassified"],
    }


def headroom(case: Case, arm: str, cut: Cut, pool: str = "unchanged") -> dict[str, int]:
    """Split the misses at a cut. These use labels, so they are bounds and never a promise.

    The fixed parts leave each direct edit in the slot it already holds and refill the rest.
    """
    order, size = queue(case, arm, pool), limit(cut)
    affected = {s for s, v in labelled(case, pool).items() if v == "affected"}
    reachable = affected & set(order)
    slots = len(order) + len(affected) if size is None else size  # Uncapped never binds.
    first = set(order[:slots])
    direct = set(case["direct"]) & set(order)
    held, free = len(affected & direct & first), slots - len(direct & first)
    best = {
        "": (min(slots, len(reachable)), min(slots, len(affected))),
        "_fixed": (
            held + min(free, len(reachable - direct)),
            held + min(free, len(affected - direct)),
        ),
    }
    parts = {}
    for name, (reach, room) in best.items():
        parts["ordering" + name] = reach - len(affected & first)
        parts["membership" + name] = room - reach
        parts["unavoidable" + name] = len(affected) - room
    return parts


def moves(case: Case, left: str, right: str, pool: str, cut: Cut) -> dict[str, list[str]]:
    """Ids that entered or left the first K. A displaced id is still recommended below it."""
    before, after = (set(queue(case, arm, pool)[: limit(cut)]) for arm in (left, right))
    out, into, kept = before - after, after - before, set(queue(case, right, pool))
    labels = labelled(case, pool)

    def among(ids: set[str], *wanted: str) -> list[str]:
        return sorted(s for s in ids if labels.get(s, "unclassified") in wanted)

    return {
        "gained": among(into, "affected"),
        "lost": among(out, "affected"),
        "dropped": among(out, "unaffected"),
        "added": among(into, "unaffected"),
        "unknown_in": among(into, *UNKNOWN),
        "unknown_out": among(out, *UNKNOWN),
        "displaced": sorted(out & kept),
        "withdrawn": sorted(out - kept),
        "protected_withdrawn": sorted((out - kept) & set(case["protected"])),
    }


# Many changes


def ratio(top: int, bottom: int) -> Row:
    return {"numerator": top, "denominator": bottom, "value": top / bottom if bottom else None}


def rates(tp: int, fp: int, fn: int) -> dict[str, Row]:
    """F1 needs both of its parts, so one undefined part leaves 0/0."""
    both = tp + fp > 0 and tp + fn > 0
    return {
        "precision": ratio(tp, tp + fp),
        "recall": ratio(tp, tp + fn),
        "f1": ratio(2 * tp, 2 * tp + fp + fn) if both else ratio(0, 0),
    }


def totals(table: Table, arm: str, pool: str, cut: Cut) -> Row:
    """Cut every change on its own, then add. An unused slot never helps another change."""
    rows = [counts(case, arm, pool, cut) for case in table["cases"].values()]
    summed = {name: sum(row[name] for row in rows) for name in COUNTS}
    return {"cases": len(rows), **summed, **rates(summed["tp"], summed["fp"], summed["fn"])}


def headroom_totals(table: Table, arm: str, pool: str, cut: Cut) -> dict[str, int]:
    rows = [headroom(case, arm, cut, pool) for case in table["cases"].values()]
    return {name: sum(row[name] for row in rows) for name in rows[0]}


def direct_edits(table: Table, arm: str) -> Row:
    """Direct edits absent from the order, and changes where another pick precedes one."""
    missing, behind = [], []
    for cid, case in sorted(table["cases"].items()):
        order, direct = queue(case, arm, "whole_head"), set(case["direct"])
        missing += [[cid, s] for s in sorted(direct - set(order))]
        lead = [s in direct for s in order]
        if lead != sorted(lead, reverse=True):
            behind.append(cid)
    total = sum(len(case["direct"]) for case in table["cases"].values())
    return {"total": total, "missing": missing, "behind": behind}


def extremes(table: Table, arm: str, pool: str, cut: Cut) -> Row:
    """Read unknown picks and omitted uncertain labels against the arm, then for it.

    An omitted id without a label stays out, because a table cannot list them all. Each arm
    gets its own reading, so never subtract these between arms.
    """
    now = totals(table, arm, pool, cut)
    tp, fp, fn, tn = (now[name] for name in ("tp", "fp", "fn", "tn"))
    picked = now["uncertain"] + now["unclassified"]
    omitted = sum(tally(case, arm, pool, cut)[1]["uncertain"] for case in table["cases"].values())

    def read(tp: int, fp: int, fn: int, tn: int) -> Row:
        return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, **rates(tp, fp, fn)}

    return {
        "pessimistic": read(tp, fp + picked, fn + omitted, tn),
        "optimistic": read(tp + picked, fp, fn, tn + omitted),
    }


def mean(values: Sequence[float]) -> float | None:
    return fsum(values) / len(values) if values else None


def average_precision(seen: Sequence[str], affected: int) -> float:
    slots = [slot for slot, label in enumerate(seen, 1) if label == "affected"]
    return fsum(n / slot for n, slot in enumerate(slots, 1)) / affected


def ranking(table: Table, arm: str, pool: str) -> dict[str, Row]:
    """Order metrics with their unit, their empty-queue rule and the changes they cover."""
    rows = []
    for case in table["cases"].values():
        labels = labelled(case, pool)
        seen = [labels.get(s, "unclassified") for s in queue(case, arm, pool)]
        rows.append((seen, Counter(labels.values())))
    filled = [seen for seen, _ in rows if seen]
    hit = [seen for seen in filled if "affected" in seen]
    wanted = sum(known["affected"] > 0 for _, known in rows)
    slots = [seen.index("affected") + 1 for seen in hit]
    missed = wanted - len(hit)
    precise = [
        average_precision(seen, known["affected"])
        for seen, known in rows
        if known["affected"] and not known["uncertain"] and not set(seen) & set(UNKNOWN)
    ]
    hits, picks, unknown = {}, {}, {}
    for cut in CUTS:
        first = [seen[: limit(cut)] for seen in filled]
        picks[cut] = sum(map(len, first))
        hits[cut] = ratio(sum("affected" in seen for seen in first), wanted)
        unknown[cut] = ratio(sum(v in UNKNOWN for seen in first for v in seen), picks[cut])
    spent = sum(seen[: seen.index("affected")].count("unaffected") for seen in hit)
    ranks = {"ranks": [[slot, n] for slot, n in sorted(Counter(slots).items())], "missed": missed}
    covered: dict[str, tuple[Any, int]] = {
        "first_hit": (hits, wanted),
        "first_affected_rank": (ranks, wanted),
        "mean_reciprocal_rank": (mean([1 / slot for slot in slots] + [0.0] * missed), wanted),
        "average_precision": (mean(precise), len(precise)),
        "hitless_queues": (len(filled) - len(hit), len(filled)),
        "inspections_before_hit": (ratio(spent, len(hit)), len(hit)),
        "review_slots": (picks, len(rows)),
        "uncertain_first": (sum(seen[0] == "uncertain" for seen in filled), len(filled)),
        "unknown_exposure": (unknown, len(filled)),
    }
    result = {}
    for name, (value, eligible) in covered.items():
        unit, empty = NOTES[name]
        result[name] = {"value": value, "unit": unit, "empty_queue": empty}
        result[name] |= {"eligible": eligible, "omitted": len(rows) - eligible}
    return result


# Two arms


def compare(table: Table, left: str, right: str, pool: str, cut: Cut) -> Row:
    """Exact ids that moved, per change and family. Harm is a lost affected pick."""
    rows: dict[str, Row] = {}
    families: dict[str, Row] = {}
    summed: Counter[str] = Counter()
    for cid, case in sorted(table["cases"].items()):
        row = moves(case, left, right, pool, cut)
        summed.update({name: len(ids) for name, ids in row.items()})
        if any(row.values()):
            rows[cid] = {"family": case["family"], **row}
            home = families.setdefault(case["family"], {name: [] for name in row})
            for name, ids in row.items():
                home[name] += [[cid, s] for s in ids]

    def first(name: str) -> Row | None:
        return next(({"case": cid, **row} for cid, row in rows.items() if row[name]), None)

    return {
        "totals": dict(summed),
        "same_picks": len(table["cases"]) - len(rows),
        "first_harmful": first("lost"),
        "first_extra": first("added"),
        "families": dict(sorted(families.items())),
        "cases": rows,
    }


def concentration(table: Table, left: str, right: str, pool: str, cut: Cut) -> list[Row]:
    """Each family's share of the gains and losses, most moved picks first, then by name."""
    result = compare(table, left, right, pool, cut)
    sizes = {name: [len(row[key]) for key in EFFECTS] for name, row in result["families"].items()}
    whole = [result["totals"][key] for key in EFFECTS]
    ranked = sorted((-sum(size), name) for name, size in sizes.items() if sum(size))
    return [
        {"family": name}
        | {key: ratio(n, m) for key, n, m in zip(EFFECTS, sizes[name], whole, strict=True)}
        for _, name in ranked
    ]


def add(rows: Iterable[Sequence[int]]) -> list[int]:
    return [sum(column) for column in zip(*rows, strict=True)]


def vectors(table: Table, left: str, right: str, pool: str, cut: Cut) -> dict[str, list[int]]:
    """TP, FP and FN of the left arm, then of the right arm, for each family in name order."""
    found: dict[str, list[int]] = {}
    for case in table["cases"].values():
        both = [counts(case, arm, pool, cut) for arm in (left, right)]
        row = [amounts[name] for amounts in both for name in ("tp", "fp", "fn")]
        found[case["family"]] = add([found.get(case["family"], [0] * 6), row])
    return dict(sorted(found.items()))


def gaps(sums: Sequence[int]) -> dict[str, float | None]:
    """Right minus left. One undefined side leaves the difference undefined."""
    before, after = rates(*sums[:3]), rates(*sums[3:])
    pairs = {name: (before[name]["value"], after[name]["value"]) for name in RATES}
    return {name: None if None in pair else pair[1] - pair[0] for name, pair in pairs.items()}


def divided(table: Table) -> list[str]:
    """Families with changes in more than one stratum."""
    homes = {(case["family"], case["stratum"]) for case in table["cases"].values()}
    return sorted(name for name, n in Counter(name for name, _ in homes).items() if n > 1)


def interval(values: Sequence[float], draws: int) -> Row:
    """The draws with 2.5% and 97.5% of the defined draws below them."""
    ordered, n = sorted(values), len(values)
    low, high = (ordered[n * share // 1000] if n else None for share in (25, 975))
    return {
        "low": low,
        "high": high,
        "undefined": draws - n,
        "below_zero": sum(v < 0 for v in ordered),
        "above_zero": sum(v > 0 for v in ordered),
    }


def bootstrap(
    table: Table,
    left: str,
    right: str,
    pool: str,
    cut: Cut,
    draws: int = DRAWS,
    seed: int = SEED,
    stratified: bool = False,
) -> Row:
    """Draw whole families with replacement and give both arms the same draw."""
    need(draws > 0, "No draws")
    need(not stratified or not divided(table), "A family has changes in two strata")
    rows = vectors(table, left, right, pool, cut)
    homes = {case["family"]: case["stratum"] for case in table["cases"].values()}
    groups: dict[str, list[list[int]]] = {}
    for name, row in rows.items():
        groups.setdefault(homes[name] if stratified else "all", []).append(row)
    urns = [group for _, group in sorted(groups.items())]
    choice = random.Random(seed).choice
    found: dict[str, list[float]] = {name: [] for name in RATES}
    for _ in range(draws):
        drawn = [choice(urn) for urn in urns for _ in urn]
        for name, gap in gaps(add(drawn)).items():
            if gap is not None:
                found[name].append(gap)
    return {
        "draws": draws,
        "seed": seed,
        "cases": len(table["cases"]),
        "families": len(rows),
        "strata": {name: len(group) for name, group in sorted(groups.items())},
        "observed": gaps(add(rows.values())),
        "difference": {name: interval(found[name], draws) for name in RATES},
    }


def leave_one_out(table: Table, left: str, right: str, pool: str, cut: Cut) -> Row:
    """Range of the differences with one family removed. A tie names the first family."""
    rows = vectors(table, left, right, pool, cut)
    whole = add(rows.values())
    without = {
        name: gaps([a - b for a, b in zip(whole, row, strict=True)]) for name, row in rows.items()
    }
    result: Row = {}
    for rate in RATES:
        known = {name: gap for name, row in without.items() if (gap := row[rate]) is not None}
        low = min(known, key=known.__getitem__, default=None)
        high = max(known, key=known.__getitem__, default=None)
        result[rate] = {
            "low": None if low is None else known[low],
            "low_family": low,
            "high": None if high is None else known[high],
            "high_family": high,
            "undefined": len(rows) - len(known),
        }
    return result


# Output


def population(table: Table, left: str | None, right: str | None, draws: int, seed: int) -> Row:
    """Every result for one set of changes."""
    arms: Row = {}
    for arm in table["arms"]:
        cuts: Row = {pool: {} for pool in POOLS}
        for pool, cut in product(POOLS, CUTS):
            cuts[pool][cut] = totals(table, arm, pool, cut) | {
                "headroom": headroom_totals(table, arm, pool, cut),
                "extremes": extremes(table, arm, pool, cut),
            }
        arms[arm] = {
            "direct_edits": direct_edits(table, arm),
            "cuts": cuts,
            "ranking": {pool: ranking(table, arm, pool) for pool in POOLS},
        }
    families = {case["family"] for case in table["cases"].values()}
    result: Row = {"cases": len(table["cases"]), "families": len(families), "arms": arms}
    if left is None or right is None:
        return result
    strata = {case["stratum"] for case in table["cases"].values()}
    apart = len(strata) > 1 and not divided(table)
    comparison: Row = {pool: {} for pool in POOLS}
    for pool, cut in product(POOLS, CUTS):
        point = (table, left, right, pool, cut)
        comparison[pool][cut] = {
            "moves": compare(*point),
            "concentration": concentration(*point),
            "bootstrap": bootstrap(*point, draws, seed),
            "stratified": bootstrap(*point, draws, seed, stratified=True) if apart else None,
            "leave_one_out": leave_one_out(*point),
        }
    return result | {"comparison": comparison}


def evaluate(
    table: Table,
    left: str | None = None,
    right: str | None = None,
    draws: int = DRAWS,
    seed: int = SEED,
) -> Row:
    """The whole table, then each stratum alone. Key order never changes the output."""
    validate(table)
    need((left is None) == (right is None), "Name both arms or neither")
    need({left, right} <= {None, *table["arms"]}, "Unknown arm")
    strata = sorted({case["stratum"] for case in table["cases"].values()})
    parts = {"all": table}
    if len(strata) > 1:
        parts |= {f"stratum {name}": subset(table, [name]) for name in strata}
    return {
        "version": 1,
        "table": hashlib.sha256(json.dumps(table, sort_keys=True).encode()).hexdigest(),
        "left": left,
        "right": right,
        "populations": {
            name: population(part, left, right, draws, seed) for name, part in parts.items()
        },
    }


def grid(title: str, rows: Sequence[Row]) -> list[str]:
    """One column per key. Names come from other projects, so none may end a cell or a row."""
    if not rows:
        return [f"### {title}", "", "None.", ""]
    lines = [[name.replace("_", " ") for name in rows[0]], ["---"] * len(rows[0])]
    lines += [[" ".join(str(v).split()).replace("|", "\\|") for v in row.values()] for row in rows]
    return [f"### {title}", "", *(f"| {' | '.join(line)} |" for line in lines), ""]


def quoted(ids: Iterable[str]) -> str:
    return ", ".join("`" + s.replace("`", "'") + "`" for s in ids) or "—"


def percent(rate: Row) -> str:
    if rate["value"] is None:
        return "—"
    return f"{rate['value']:.2%} ({rate['numerator']}/{rate['denominator']})"


def points(*values: float | None) -> str:
    return " to ".join("—" if v is None else f"{100 * v:+.2f}" for v in values)


def shown(value: Any) -> str:
    """An order metric of any shape."""
    if isinstance(value, dict) and "denominator" in value:
        mark = "undefined" if value["value"] is None else f"{value['value']:.4f}"
        return f"{value['numerator']}/{value['denominator']} = {mark}"
    if isinstance(value, dict):
        return ", ".join(f"{key}: {shown(v)}" for key, v in value.items())
    if isinstance(value, list):
        return " ".join(f"{slot}×{n}" for slot, n in value) or "none"
    if isinstance(value, float):
        return f"{value:.4f}"
    return "—" if value is None else str(value)


def arm_tables(arms: Row) -> list[str]:
    counted, misses, unknown, ordered, direct = [], [], [], [], []
    for arm, row in arms.items():
        for pool, cut in product(POOLS, CUTS):
            v, at = row["cuts"][pool][cut], {"arm": arm, "pool": pool, "K": cut}
            low, high = v["extremes"]["pessimistic"], v["extremes"]["optimistic"]
            counted.append(at | {n: v[n] for n in COUNTS} | {n: percent(v[n]) for n in RATES})
            misses.append(at | {"fn": v["fn"]} | v["headroom"])
            unknown.append(at | {n: f"{percent(low[n])} to {percent(high[n])}" for n in RATES})
        for pool in POOLS:
            for name, v in row["ranking"][pool].items():
                metric = {"arm": arm, "pool": pool, "metric": name.replace("_", " ")}
                ordered.append(metric | v | {"value": shown(v["value"])})
        edits = row["direct_edits"]
        absent = quoted(": ".join(pair) for pair in edits["missing"])
        behind = quoted(edits["behind"])
        direct.append({"arm": arm, "total": edits["total"], "missing": absent, "behind": behind})
    return [
        *grid("Counts", counted),
        *grid("Misses by cause, then with direct edits fixed in their slots", misses),
        *grid("Unknown labels read against the arm, then for it", unknown),
        *grid("Order metrics on uncapped queues", ordered),
        *grid("Direct edits missing from the order or behind another pick", direct),
    ]


def comparison_tables(comparison: Row) -> list[str]:
    moved, rated = [], []
    for pool, cut in product(POOLS, CUTS):
        v, at = comparison[pool][cut], {"pool": pool, "K": cut}
        harm = v["moves"]["first_harmful"]
        first = f"{harm['case']}: {quoted(harm['lost'])}" if harm else "—"
        moved.append(at | v["moves"]["totals"] | {"first_harmful": first})
        for rate in RATES:
            pooled, out = v["bootstrap"]["difference"][rate], v["leave_one_out"][rate]
            apart = v["stratified"]["difference"][rate] if v["stratified"] else None
            rated.append(
                at
                | {
                    "rate": rate,
                    "difference": points(v["bootstrap"]["observed"][rate]),
                    "95%_interval": points(pooled["low"], pooled["high"]),
                    "undefined_draws": pooled["undefined"],
                    "strata_apart": points(apart["low"], apart["high"]) if apart else "—",
                    "one_family_out": points(out["low"], out["high"]),
                }
            )
    final = comparison["unchanged"]["all"]
    shares = [
        {"family": row["family"]} | {n: percent(row[n]) for n in EFFECTS}
        for row in final["concentration"]
    ]
    exact_ids = [
        {"change": cid, "family": row["family"]} | {n: quoted(row[n]) for n in EFFECTS}
        for cid, row in final["moves"]["cases"].items()
    ]
    size = final["bootstrap"]
    return [
        *grid("Moved picks", moved),
        *grid(f"Points, right minus left, {size['draws']} draws, seed {size['seed']}", rated),
        *grid("Share of each family, unchanged and uncapped", shares),
        *grid("Exact ids, unchanged and uncapped", exact_ids),
    ]


def render(result: Row) -> str:
    lines = ["# Review metrics", "", f"Score table `{result['table']}`"]
    if result["left"] is not None:
        lines[-1] += f" · left {result['left']} · right {result['right']}"
    for name, part in result["populations"].items():
        lines += ["", f"## {name} · {part['cases']} changes in {part['families']} families", ""]
        lines += arm_tables(part["arms"])
        lines += comparison_tables(part["comparison"]) if "comparison" in part else []
        lines.pop()
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path, metavar="TABLE.json")
    parser.add_argument("--report", action="store_true", help="read a fixture runner report")
    parser.add_argument("--stratum", action="append", help="keep this stratum, repeatable")
    parser.add_argument("--left")
    parser.add_argument("--right")
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args(argv)
    table = from_report(args.table) if args.report else load(args.table)
    if args.stratum:
        table = subset(table, args.stratum)
    result = evaluate(table, args.left, args.right, args.draws, args.seed)
    print(render(result) if args.markdown else json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

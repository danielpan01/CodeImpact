"""Compare fixed recommendation policies on the milestone 94 orders and a file of proved facts.

python -m scripts.policy_study --facts PATH [--smoke] [--processes N]
"""

import argparse
import hashlib
import json
from collections import Counter
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
from pathlib import Path
from typing import Any, Literal, NamedTuple, TypedDict

from scripts import review_metrics as m
from scripts.operation_contract import CONFLICT

VERSION = "policy-study-v1"
ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
SEALED = ROOT / "datasets/path-closure-v1/receipt.json"
STEPS = ("constructor-flow-v1", "logging-delivery-v1", "fixture-runner-v1")
STATUS = {"reach": ("confirmed", "conditional"), "avoid": ("closed", "dependency", "isolated")}
TIERS = ("edited", "confirmed reach", "conditional reach", "resolved", "conservative")
WEAK = frozenset(("conservative", "mixed", "unavailable"))
COMPONENTS = ("application", "entry", "bypass", "order")
AUTHORED = frozenset(("authored", "derived", "control", "response-control"))
PANEL = ("meridian-general", "meridian-enriched")
AMOUNTS = ("tp", "fp", "uncertain", "unclassified")
PARTS = {"added": "additions", "withdrawn": "cuts", "reordered": "ranking"}
POINTS = tuple(product(m.POOLS, m.CUTS))

# TP, FP, uncertain picks, FN, then the misses by ordering, membership and capacity. Unchanged
# tests, as published in the assignment.
STARTING = {
    ("panel", "1"): (16, 3, 0, 51, 3, 5, 43),
    ("panel", "3"): (33, 11, 0, 34, 3, 12, 19),
    ("panel", "5"): (44, 21, 0, 23, 4, 13, 6),
    ("panel", "10"): (51, 35, 2, 16, 3, 13, 0),
    ("panel", "all"): (54, 47, 2, 13, 0, 13, 0),
    ("history", "1"): (234, 64, 218, 1294, 36, 21, 1237),
    ("history", "3"): (447, 161, 359, 1081, 61, 45, 975),
    ("history", "5"): (607, 244, 371, 921, 75, 60, 786),
    ("history", "10"): (860, 383, 387, 668, 73, 76, 519),
    ("history", "all"): (1447, 770, 413, 81, 0, 81, 0),
}

CONDITIONS = {
    "losses": "No affected, uncertain or unclassified pick of any reference is missing uncapped.",
    "budgets": "No change has fewer affected picks than a reference in any pool at any K.",
    "evidence": "No retained pick has weaker evidence than in a reference.",
    "vetoes": "No test that an earlier release withdrew is selected again.",
    "protected": "No protected test is missing.",
    "consistent": "No test carries both a reach and an avoidance proof.",
    "benefit": "At least one real project gains uncapped.",
    "breadth": "At least two real projects gain uncapped.",
    "assumptions": "No scenario evidence. The parent already contains some, so no arm can pass.",
    "baseline": "The parent matches its receipts and the published starting table.",
}
UNAVAILABLE = {
    "new panel": "Every project here was known when the policies were fixed.",
    "strict gain": "Needs a prospective case.",
    "replication": "Needs two prospective projects.",
    "checked proofs": "The facts file carries no checker verdict.",
    "determinism": "The eight replays run elsewhere.",
    "resources": "The timing and memory trials run elsewhere.",
    "audits": "The regression, browser, comparison and source audits run elsewhere.",
}


class Source(TypedDict):
    """Everything an arm may read about one change."""

    tests: list[str]
    direct: list[str]
    order: list[str]
    kinds: dict[str, str]
    protected: list[str]
    configured: bool


class Frame(TypedDict):
    """What only the scoring step reads about the same change."""

    family: str
    stratum: str
    labels: dict[str, str]
    references: dict[str, dict[str, str]]
    excluded: list[str]


class Fact(TypedDict):
    reach: dict[str, str]
    avoid: dict[str, str]
    open: dict[str, list[str]]
    protected: list[str]
    mechanism: dict[str, list[str]]


class Rule(NamedTuple):
    """The changes that one arm makes to the parent. off names mechanisms it may not use."""

    add: bool = False
    cut: bool = False
    rank: bool = False
    firm: bool = False
    off: frozenset[str] = frozenset()


class Effort(NamedTuple):
    """Draws and seed of both resampling passes."""

    primary: tuple[int, int] = (2000, 438)
    wide: tuple[int, int] = (10_000, 95970)


POLICIES = {
    "parent": Rule(),
    "additions": Rule(add=True),
    "cuts": Rule(cut=True),
    "combined": Rule(add=True, cut=True),
    "ranking": Rule(rank=True),
    "combined-ranking": Rule(add=True, cut=True, rank=True),
    "unconditional": Rule(add=True, cut=True, firm=True),
}
CELLS = {
    "+".join(on) or "none": Rule(True, True, "order" in on, off=frozenset(COMPONENTS) - set(on))
    for size in range(len(COMPONENTS) + 1)
    for on in combinations(COMPONENTS, size)
}

Row = dict[str, Any]
Arms = dict[str, dict[str, list[str]]]
Kind = Literal["reach", "avoid"]
KINDS: tuple[Kind, ...] = ("reach", "avoid")


# Arms. Nothing in this part can see a label, a project or a case id.


def tags(kind: Kind, given: Iterable[str]) -> set[str]:
    """Mechanisms that a proof needs. A reach proof without a component counts as entry."""
    if kind == "avoid":
        return {*given, "bypass"}
    return {*given} if {"application", "entry"} & {*given} else {*given, "entry"}


def usable(fact: Fact, kind: Kind, rule: Rule) -> dict[str, str]:
    """Proofs of one kind that the rule may use."""
    return {
        s: status
        for s, status in fact[kind].items()
        if (status == STATUS[kind][0] or not rule.firm)
        and not rule.off & tags(kind, fact["mechanism"].get(s, ()))
    }


def guarded(source: Source, fact: Fact) -> set[str]:
    """Tests that no arm withdraws, whichever proofs it uses."""
    return {*source["direct"], *source["protected"], *fact["protected"], *fact["reach"]}


def contradictions(fact: Fact) -> list[str]:
    """Tests with proofs of both kinds. The operation method drops both and names the conflict."""
    dropped = {s for s, entry in fact["open"].items() if entry == ["paths", CONFLICT]}
    return sorted(dropped | (fact["reach"].keys() & fact["avoid"].keys()))


def evidence(source: Source, fact: Fact, rule: Rule) -> dict[str, str]:
    """Tier name of every selected or reached test."""
    found = {s: "conservative" if v in WEAK else "resolved" for s, v in source["kinds"].items()}
    found |= {s: f"{status} reach" for s, status in usable(fact, "reach", rule).items()}
    return found | dict.fromkeys(source["direct"], "edited")


def arrange(source: Source, fact: Fact, rule: Rule) -> list[str]:
    """The order of one arm for one change."""
    order, gone = source["order"], set()
    if rule.cut and source["configured"]:
        gone = usable(fact, "avoid", rule).keys() - guarded(source, fact)
    members = [s for s in order if s not in gone]
    if rule.add:
        known = {*order, *source["direct"]}
        members += sorted(usable(fact, "reach", rule).keys() - known)
    if rule.rank:
        tier = evidence(source, fact, rule)
        members.sort(key=lambda s: TIERS.index(tier[s]))
    return members


def build(
    sources: Mapping[str, Source], facts: Mapping[str, Fact], rules: Mapping[str, Rule]
) -> Arms:
    return {
        cid: {name: arrange(source, facts[cid], rule) for name, rule in rules.items()}
        for cid, source in sorted(sources.items())
    }


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def seal(value: Any) -> str:
    return digest(json.dumps(value, sort_keys=True).encode())


# Input


def levels(case: Row) -> Iterator[Row]:
    """The saved change, then every older report inside it."""
    level: Row | None = case
    while level:
        yield level
        level = level.get("reference")


def inherited(case: Row) -> list[str]:
    """Tests with a retain decision, a veto or a prior exclusion at any level."""
    found = set(m.retained(case))
    for level in levels(case):
        found |= {*level.get("vetoes", ()), *(s for _, s in level.get("prior_exclusions", ()))}
    return sorted(found)


def excluded(case: Row, order: Iterable[str]) -> list[str]:
    """Tests that an earlier release withdrew and that the parent still leaves out."""
    found = m.decided(case, "remove", "exclude")
    for level in levels(case):
        found |= {s for _, s in level.get("prior_exclusions", ())}
        found |= {*level.get("withdrawn", ())}  # Additions that Safe Runner took back.
    return sorted(found.difference(order))


def split(
    case: Row,
    steps: Iterable[tuple[str, Iterable[str]]],
    references: Iterable[str],
    configured: bool,
) -> tuple[Source, Frame]:
    """Separate one saved change into arm input and scoring input."""

    def picks(arm: str) -> dict[str, str]:
        return {s: case["categories"][arm][s] for s in case["orders"][arm]}

    kinds = picks("combined")
    older = {name: picks(name) for name in references} | {"meridian-v1": kinds}
    for name, claims in steps:
        kinds = kinds | dict.fromkeys(sorted(claims), name)
        older[name] = kinds
    source: Source = {
        "tests": sorted(case["labels"]),
        "direct": sorted(case["direct"]),
        "order": list(kinds),
        "kinds": kinds,
        "protected": inherited(case),
        "configured": configured,
    }
    frame: Frame = {
        "family": case["repository"],
        "stratum": case["population"],
        "labels": {s: v for s, v in case["labels"].items() if v != "unclassified"},
        "references": older,
        "excluded": excluded(case, kinds),
    }
    return source, frame


def complete(capture: Row) -> bool:
    """Whether every runner file at the root of both full tree listings has its text."""
    from scripts.runner_settings import RUNNER

    found = True
    for side in ("base", "head"):
        tree = capture["revisions"][side]["receipt"]["tree"]
        listed = {entry["path"] for entry in tree["tree"]}
        found &= not tree["truncated"]
        found &= listed.intersection(RUNNER) <= capture["review_data"][side].keys()
    return found


def settled() -> set[str]:
    """Changes whose sealed capture gives the loaders the runner files of both revisions.

    The first screen is left out because its loader reads fixture signatures only.
    """
    from scripts import (
        atlas_screen,
        evaluate_horizon,
        horizon_inputs,
        horizon_screen,
        lifecycle_screen,
        meridian_screen,
        prism_screen,
        safescreen_study,
        semantic_inputs,
        semantic_screen,
    )

    pin = evaluate_horizon.pins()["freeze"]
    frozen = json.loads(evaluate_horizon.checked(horizon_inputs.DATA, "freeze.json", pin))
    files = {ROOT / path: frozen["files"][path] for path in horizon_inputs.SUPPLEMENT}
    later = (lifecycle_screen, safescreen_study, atlas_screen, horizon_screen, prism_screen)
    for screen in (*semantic_inputs.SCREENS[1:], semantic_screen, *later, meridian_screen):
        manifest = (screen.DATA / "freeze.json").read_bytes()
        m.need(digest(manifest) == screen.FREEZE, f"{screen.__name__}: not the pinned manifest")
        names = json.loads(manifest)["files"]
        files |= {screen.DATA / name: value for name, value in names.items()}
    found = set()
    for path, value in files.items():
        raw = path.read_bytes()
        m.need(digest(raw) == value, f"{path.name}: not the sealed bytes")
        if path.suffix == ".json" and "revisions" in (capture := json.loads(raw)):
            found |= {capture["id"]} if complete(capture) else set()
    return found


def parents() -> tuple[dict[str, Source], dict[str, Frame], dict[str, str]]:
    """Authenticate the milestone 94 order and compare it with the independent recount."""
    from scripts import evaluate_fixture_runner as runner
    from scripts import evaluate_meridian
    from scripts.meridian_inputs import FROZEN

    logging, constructor, parent = runner.baseline()
    receipt = json.loads((runner.DATA / "receipt.json").read_bytes())
    last = json.loads(runner.checked(runner.OUTPUT.parent, runner.OUTPUT.name, receipt["sha256"]))
    m.need(last["parent"] == receipt["parent"] == parent, "Detached fixture runner report")
    frozen = m.entire(evaluate_meridian.load()["cases"], ROOT / "datasets/lifecycle-flow-v1")
    recount = m.from_report(runner.OUTPUT)
    m.need(recount["cases"].keys() == frozen.keys(), "The recount has other changes")
    steps = tuple(zip(STEPS, (constructor, logging, last), strict=True))
    known = settled()
    sources, frames = {}, {}
    for cid, case in sorted(frozen.items()):
        claims = [(name, report["cases"][cid]["claims"]) for name, report in steps]
        source, frame = split(case, claims, FROZEN, cid in known)
        again = {
            "family": frame["family"],
            "stratum": frame["stratum"],
            "labels": frame["labels"],
            "direct": source["direct"],
            "orders": {name: list(frame["references"][name]) for name in recount["arms"]},
            "protected": m.retained(case),
        }
        other = recount["cases"][cid]
        m.need(again == other | {"direct": sorted(other["direct"])}, f"{cid}: the readers differ")
        sources[cid], frames[cid] = source, frame
    pins = {"meridian-v1": evaluate_meridian.pins()["report"]}
    pins |= {name: report["parent"] for name, report in zip(STEPS, (logging, last), strict=False)}
    return sources, frames, pins | {STEPS[-1]: receipt["sha256"]}


def nothing(cases: Iterable[str]) -> dict[str, Fact]:
    """No proof for any change."""
    return {
        cid: {"reach": {}, "avoid": {}, "open": {}, "protected": [], "mechanism": {}}
        for cid in cases
    }


def read_facts(data: bytes, sources: Mapping[str, Source]) -> dict[str, Fact]:
    """Refuse an unknown key, test or status, because a typo would hide a proof."""
    raw = json.loads(data, object_pairs_hook=m.unrepeated)
    m.exact(raw, ("version", "cases"), "Facts")
    m.need(raw["version"] == 1, "Facts: unknown version")
    m.need(isinstance(raw["cases"], dict), "Facts cases: expected an object")
    strange = sorted(raw["cases"].keys() - sources.keys())
    m.need(not strange, f"Facts: unknown cases {strange}")
    facts = nothing(sorted(sources))
    for cid, row in sorted(raw["cases"].items()):
        fact, tests = facts[cid], set(sources[cid]["tests"])
        m.need(isinstance(row, dict), f"{cid}: expected an object")
        m.need(row.keys() <= fact.keys(), f"{cid}: unknown {sorted(row.keys() - fact.keys())}")
        for key in ("reach", "avoid", "open", "mechanism"):
            where, value = f"{cid} {key}", row.get(key, {})
            m.need(isinstance(value, dict), f"{where}: expected an object")
            m.need(value.keys() <= tests, f"{where}: unknown tests {sorted(value.keys() - tests)}")
        fact["reach"], fact["avoid"] = row.get("reach", {}), row.get("avoid", {})
        for kind in KINDS:
            odd = sorted({str(v) for v in fact[kind].values() if v not in STATUS[kind]})
            m.need(not odd, f"{cid} {kind}: unknown status {odd}")
        fact["protected"] = row.get("protected", [])
        m.distinct(fact["protected"], f"{cid} protected")
        beyond = sorted(set(fact["protected"]) - tests)
        m.need(not beyond, f"{cid} protected: unknown tests {beyond}")
        fact["open"] = row.get("open", {})
        paired = all(isinstance(v, list) and len(v) == 2 for v in fact["open"].values())
        m.need(paired, f"{cid} open: expected an obligation and a reason")
        for s, given in row.get("mechanism", {}).items():
            found = [given] if isinstance(given, str) else given
            m.need(any(s in fact[k] for k in KINDS), f"{cid} mechanism: no proof for ['{s}']")
            m.need(found and all(found), f"{cid} mechanism: blank tag for {s}")
            m.need("order" not in found, f"{cid} mechanism: order is not a proof")
            fact["mechanism"][s] = sorted(found)
    return facts


def join(sources: Mapping[str, Source], frames: Mapping[str, Frame], arms: Arms) -> m.Table:
    """Add the labels to finished orders."""
    cases = {}
    for cid, orders in arms.items():
        source, frame = sources[cid], frames[cid]
        cases[cid] = {
            "family": frame["family"],
            "stratum": frame["stratum"],
            "labels": dict(sorted(frame["labels"].items())),
            "direct": source["direct"],
            "orders": orders,
            "protected": source["protected"],
        }
    names = list(next(iter(arms.values())))
    return m.validate({"version": 1, "arms": names, "cases": cases})


def populations(table: m.Table) -> dict[str, m.Table]:
    """Named groups of changes. A group without a change is left out."""
    present = {case["stratum"] for case in table["cases"].values()}
    wanted = {
        "panel": {*PANEL},
        "panel general": {PANEL[0]},
        "panel enriched": {PANEL[1]},
        "history": present,
        "real history": present - AUTHORED,
    }
    return {
        name: m.subset(table, strata & present)
        for name, strata in wanted.items()
        if strata & present
    }


def starting_point(
    table: m.Table, expected: Mapping[tuple[str, str], Sequence[int]] | None = None
) -> list[Row]:
    """Recount the published headroom table from the parent arm, or stop."""
    parts, rows = populations(table), []
    for (name, cut), published in (STARTING if expected is None else expected).items():
        row = m.totals(parts[name], "parent", "unchanged", cut)
        room = m.headroom_totals(parts[name], "parent", "unchanged", cut)
        causes = ("ordering", "membership", "unavoidable")
        found = [row[k] for k in ("tp", "fp", "uncertain", "fn")] + [room[k] for k in causes]
        m.need(
            found == list(published) and sum(found[4:]) == row["fn"],
            f"{name} at {cut}: counted {found}, published {list(published)}",
        )
        fixed = [room[k + "_fixed"] for k in causes]
        rows.append({"population": name, "cut": cut, "counts": found, "fixed": fixed})
    return rows


def coverage(sources: Mapping[str, Source], facts: Mapping[str, Fact]) -> Row:
    """What was proved, and what kept each avoidance proof from acting. Uses no label."""
    reach = {status: Counter[str]() for status in STATUS["reach"]}
    avoid = {status: Counter[str]() for status in STATUS["avoid"]}
    used, still = Counter[str](), Counter[str]()
    both, unlisted = [], []
    for cid, fact in sorted(facts.items()):
        source = sources[cid]
        order, direct = set(source["order"]), set(source["direct"])
        listed, older = set(fact["protected"]), set(source["protected"])
        for s, status in sorted(fact["reach"].items()):
            reach[status]["edited" if s in direct else "selected" if s in order else "new"] += 1
            used.update(tags("reach", fact["mechanism"].get(s, ())))
        for s, status in sorted(fact["avoid"].items()):
            fates = (
                ("unselected", s not in order),
                ("edited", s in direct),
                ("reached", s in fact["reach"]),
                ("protected", s in listed | older),
                ("without configuration", not source["configured"]),
                ("withdrawn", True),
            )
            avoid[status][next(name for name, holds in fates if holds)] += 1
            used.update(tags("avoid", fact["mechanism"].get(s, ())))
            unlisted += [[cid, s]] if s in older - listed else []
        both += [[cid, s] for s in contradictions(fact)]
        still.update(obligation for obligation, _ in fact["open"].values())
    return {
        "reach": {status: dict(sorted(row.items())) for status, row in reach.items() if row},
        "avoid": {status: dict(sorted(row.items())) for status, row in avoid.items() if row},
        "mechanisms": dict(sorted(used.items())),
        "open": dict(sorted(still.items())),
        "both": both,
        "unlisted": unlisted,
    }


def unsettled(
    sources: Mapping[str, Source], frames: Mapping[str, Frame], facts: Mapping[str, Fact]
) -> list[Row]:
    """Selected tests whose avoidance proof lacks only the runner settings. No arm uses them.

    An evaluator that compares the settings itself reports such a proof as open.
    """
    rows = []
    for cid, source in sorted(sources.items()):
        fact, labels = facts[cid], frames[cid]["labels"]
        waiting = {s for s, (obligation, _) in fact["open"].items() if obligation == "settings"}
        waiting |= set() if source["configured"] else fact["avoid"].keys()
        why = "changed or unsupported" if source["configured"] else "not captured"
        rows += [
            {"case": cid, "id": s, "label": labels.get(s, "unclassified"), "settings": why}
            for s in source["order"]
            if s in waiting - guarded(source, fact)
        ]
    return rows


# Scores of one arm against the parent


def traffic(source: Source, fact: Fact, case: m.Case, arm: str, pool: str, cut: m.Cut) -> list[Row]:
    """Every id that enters or leaves the first K, with both ranks and one reason.

    crossed counts the evidence of the tests that changed sides with it. A withdrawn one is
    named by its avoidance proof.
    """
    old, new = (m.queue(case, name, pool) for name in ("parent", arm))
    before, after = ({s: i for i, s in enumerate(order, 1)} for order in (old, new))
    size, tier = m.limit(cut), evidence(source, fact, POLICIES[arm])
    basis = {s: tier[s] if s in after else fact["avoid"][s] for s in {*old, *new}}
    rows = []
    for s in [*new[:size], *old[:size]]:
        a, b = before.get(s), after.get(s)
        first = [rank is not None and (size is None or rank <= size) for rank in (a, b)]
        if all(first):
            continue
        crossed: list[str] = []
        if a is None:
            why = "added"
        elif b is None:
            why = "withdrawn"
        elif first[1]:
            crossed = [t for t in old[: a - 1] if after.get(t, len(new) + 1) > b]
            why = "promoted" if any(t in after for t in crossed) else "refilled"
        else:
            crossed = [t for t in new[: b - 1] if before.get(t, len(old) + 1) > a]
            why = "displaced"
        rows.append(
            {
                "id": s,
                "label": case["labels"].get(s, "unclassified"),
                "from": a,
                "to": b,
                "why": why,
                "evidence": basis[s],
                "crossed": dict(sorted(Counter(basis[t] for t in crossed).items())),
            }
        )
    return rows


def budgets(table: m.Table, arm: str, pool: str, cut: m.Cut) -> dict[str, int]:
    """Slots and moved picks when both arms may use the same K slots per change."""
    size = m.limit(cut)
    slots = [
        [len(m.queue(case, name, pool)[:size]) for name in ("parent", arm)]
        for case in table["cases"].values()
    ]
    moved = m.compare(table, "parent", arm, pool, cut)
    lost = [row["lost"] for row in moved["cases"].values()]
    gone = [set(row["withdrawn"]) for row in moved["cases"].values()]
    withdrawn = sum(s in out for ids, out in zip(lost, gone, strict=True) for s in ids)
    count = Counter(moved["totals"])
    return {
        "before": sum(a for a, _ in slots),
        "after": sum(b for _, b in slots),
        "saved": sum(max(0, a - b) for a, b in slots),
        "extra": sum(max(0, b - a) for a, b in slots),
        "withdrawn": count["withdrawn"],
        "displaced": count["displaced"],
        "affected_gained": count["gained"],
        "affected_withdrawn": withdrawn,
        "affected_displaced": count["lost"] - withdrawn,
        "extras_dropped": count["dropped"],
        "extras_added": count["added"],
        "unknown_gained": count["unknown_in"],
        "unknown_lost": count["unknown_out"],
    }


def parts(table: m.Table, pool: str, cut: m.Cut) -> dict[str, dict[str, int]]:
    """Split the whole effect into three separate changes and what they only do together."""
    now = {arm: m.totals(table, arm, pool, cut) for arm in table["arms"]}

    def change(arm: str) -> dict[str, int]:
        return {k: now[arm][k] - now["parent"][k] for k in m.COUNTS}

    rows = {name: change(arm) for name, arm in PARTS.items()}
    total = change("combined-ranking")
    joint = {k: total[k] - sum(row[k] for row in rows.values()) for k in m.COUNTS}
    return rows | {"joint": joint, "total": total}


def hits(case: m.Case, arm: str, pool: str) -> list[int]:
    """Slots of the affected picks in the uncapped queue."""
    labels = m.labelled(case, pool)
    return [i for i, s in enumerate(m.queue(case, arm, pool), 1) if labels.get(s) == "affected"]


def affected_ranks(table: m.Table, arm: str, pool: str) -> Row:
    """How many affected tests hold each slot, and how many have none."""
    slots, wanted = Counter[int](), 0
    for case in table["cases"].values():
        slots.update(hits(case, arm, pool))
        wanted += list(m.labelled(case, pool).values()).count("affected")
    ranked = [[slot, n] for slot, n in sorted(slots.items())]
    return {"slots": ranked, "missed": wanted - slots.total()}


def first_ranks(table: m.Table, pool: str) -> dict[str, dict[str, int | None]]:
    """Slot of the first affected pick, for changes that have an affected label."""
    return {
        cid: {arm: min(hits(case, arm, pool), default=None) for arm in table["arms"]}
        for cid, case in table["cases"].items()
        if "affected" in m.labelled(case, pool).values()
    }


def shifts(table: m.Table, arm: str, pool: str) -> dict[str, int]:
    """Changes whose first affected pick comes earlier or later than in the parent."""
    count = dict.fromkeys(("earlier", "same", "later", "found", "lost"), 0)
    for row in first_ranks(table, pool).values():
        a, b = row["parent"], row[arm]
        if a == b:
            count["same"] += 1
        elif a is None or b is None:
            count["found" if a is None else "lost"] += 1
        else:
            count["earlier" if b < a else "later"] += 1
    return count


def readings(table: m.Table, arm: str, pool: str, cut: m.Cut) -> Row:
    """Differences to the parent with every uncertain label read as one value for both arms."""
    result = {}
    for value in ("affected", "unaffected"):
        sums = [0] * 6
        for case in table["cases"].values():
            labels = {s: value if v == "uncertain" else v for s, v in case["labels"].items()}
            read: m.Case = {**case, "labels": labels}
            both = [m.counts(read, name, pool, cut) for name in ("parent", arm)]
            sums = m.add([sums, [row[k] for row in both for k in ("tp", "fp", "fn")]])
        result[value] = m.gaps(sums)
    return result


# Mechanisms


def amounts(table: m.Table) -> Row:
    """TP, FP and unknown picks of every arm on unchanged tests."""
    found: Row = {arm: {} for arm in table["arms"]}
    for arm, (name, part) in product(table["arms"], populations(table).items()):
        rows = {cut: m.totals(part, arm, "unchanged", cut) for cut in m.CUTS}
        found[arm][name] = {cut: {k: row[k] for k in AMOUNTS} for cut, row in rows.items()}
    return found


def factorial(
    sources: Mapping[str, Source], frames: Mapping[str, Frame], facts: Mapping[str, Fact]
) -> Row:
    """All 16 combinations, then the mean difference that each component and each pair makes."""
    cells = amounts(join(sources, frames, build(sources, facts, CELLS)))
    contrasts = [c for size in (1, 2) for c in combinations(COMPONENTS, size)]
    effects: Row = {}
    for name, cuts in cells["none"].items():
        effects[name] = {cut: {} for cut in cuts}
        for cut, chosen in product(cuts, contrasts):
            row = dict.fromkeys(AMOUNTS, 0.0)
            for cell, values in cells.items():
                absent = len(set(chosen) - set(cell.split("+")))
                for k in AMOUNTS:
                    row[k] += (-1) ** absent * values[name][cut][k] / 8
            effects[name][cut]["+".join(chosen)] = row
    return {"cells": cells, "effects": effects}


def leave_out(
    sources: Mapping[str, Source], frames: Mapping[str, Frame], facts: Mapping[str, Fact]
) -> Row:
    """Rebuild both complete arms without one mechanism. Differences are without minus with."""
    used = {
        tag
        for fact in facts.values()
        for kind in KINDS
        for s in fact[kind]
        for tag in tags(kind, fact["mechanism"].get(s, ()))
    }
    whole = {arm: POLICIES[arm] for arm in ("combined", "combined-ranking")}
    result: Row = {}
    for tag in sorted(used):
        less = {f"{arm} less": rule._replace(off=frozenset([tag])) for arm, rule in whole.items()}
        table = join(sources, frames, build(sources, facts, whole | less))
        found, row = amounts(table), result.setdefault(tag, {})
        for arm in whole:
            row[arm] = {
                name: {
                    cut: {k: found[f"{arm} less"][name][cut][k] - now[k] for k in AMOUNTS}
                    for cut, now in cuts.items()
                }
                for name, cuts in found[arm].items()
            }
        moved = m.compare(table, "combined", "combined less", "unchanged", "all")["cases"]
        real = [v for cid, v in moved.items() if frames[cid]["stratum"] not in AUTHORED]
        row["projects"] = {
            "affected": sorted({v["family"] for v in real if v["lost"]}),
            "extras": sorted({v["family"] for v in real if v["added"]}),
        }
    return result


# Release conditions


def gains(table: m.Table, arm: str) -> dict[str, list[str]]:
    """Real projects with more affected picks, and those with fewer extras and no affected loss."""
    found: dict[str, set[str]] = {"affected": set(), "precision": set()}
    for case, pool in product(table["cases"].values(), m.POOLS):
        if case["stratum"] in AUTHORED:
            continue
        old, new = (m.counts(case, name, pool, "all") for name in ("parent", arm))
        if new["tp"] > old["tp"]:
            found["affected"].add(case["family"])
        if new["fp"] < old["fp"] and not m.moves(case, "parent", arm, pool, "all")["lost"]:
            found["precision"].add(case["family"])
    return {kind: sorted(names) for kind, names in found.items()}


def conditions(
    sources: Mapping[str, Source],
    frames: Mapping[str, Frame],
    facts: Mapping[str, Fact],
    table: m.Table,
) -> Row:
    """Every inherited release condition as pass, fail or unavailable, with its counterexamples."""
    arms = [arm for arm in table["arms"] if arm != "parent"]
    found: dict[str, dict[str, list[Any]]] = {arm: {k: [] for k in CONDITIONS} for arm in arms}
    for cid, case in table["cases"].items():
        source, frame, fact = sources[cid], frames[cid], facts[cid]
        older = {"parent": source["kinds"]} | dict(sorted(frame["references"].items()))
        orders = {"parent": source["order"]}
        for name, kinds in sorted(frame["references"].items()):
            if (order := list(kinds)) not in orders.values():
                orders[name] = order
        rivals: m.Case = {**case, "orders": orders}
        best = {
            point: max(((m.counts(rivals, r, *point)["tp"], r) for r in orders), key=lambda v: v[0])
            for point in POINTS
        }
        seen = {s for order in orders.values() for s in order}
        both = [[cid, s] for s in contradictions(fact)]
        safe = {*source["protected"], *fact["protected"]} & set(source["order"])
        for arm in arms:
            picks, row = set(case["orders"][arm]), found[arm]
            row["losses"] += [
                [cid, s, label]
                for s in sorted(seen - picks)
                if (label := case["labels"].get(s, "unclassified")) != "unaffected"
            ]
            for point, (most, name) in best.items():
                if (now := m.counts(case, arm, *point)["tp"]) < most:
                    row["budgets"].append([cid, *point, name, most, now])
            tier = evidence(source, fact, POLICIES[arm])
            for s in sorted(seen & picks):
                before = [kinds[s] for kinds in older.values() if s in kinds]
                strong = next((k for k in before if k not in WEAK), None)
                if strong and tier[s] == "conservative":
                    row["evidence"].append([cid, s, strong, tier[s]])
                elif "direct" in before and tier[s] != "edited":
                    row["evidence"].append([cid, s, "direct", tier[s]])
            row["vetoes"] += [[cid, s] for s in sorted(picks & set(frame["excluded"]))]
            row["protected"] += [[cid, s] for s in sorted(safe - picks)]
            row["consistent"] += both
    result: Row = {}
    for arm in arms:
        won = gains(table, arm)
        projects = {*won["affected"], *won["precision"]}
        holds = {name: not rows for name, rows in found[arm].items()}
        holds |= {"benefit": bool(projects), "breadth": len(projects) > 1, "assumptions": False}
        detail: Row = found[arm] | {"benefit": won, "breadth": won}
        result[arm] = {
            name: {"status": "pass" if holds[name] else "fail", "why": why, "found": detail[name]}
            for name, why in CONDITIONS.items()
        } | {
            name: {"status": "unavailable", "why": why, "found": []}
            for name, why in UNAVAILABLE.items()
        }
    return result


# Sensitivity


def resample(job: tuple[m.Table, str, Effort]) -> Row:
    """Every pass for one arm. Equal projects and an equal seed give each arm the same draws."""
    table, arm, effort = job
    strata = {case["stratum"] for case in table["cases"].values()}
    apart = len(strata) > 1 and not m.divided(table)
    primary: Row = {pool: {} for pool in m.POOLS}
    for pool, cut in POINTS:
        primary[pool][cut] = m.bootstrap(table, "parent", arm, pool, cut, *effort.primary)
    point = (table, "parent", arm, "unchanged")
    wide = {cut: m.bootstrap(*point, cut, *effort.wide, apart) for cut in m.CUTS}
    return {"primary": primary, "exploratory": {"unchanged": wide}}


def sensitivity(table: m.Table, arm: str) -> Row:
    """One project left out, project shares and both label readings, on unchanged tests."""
    point = (table, "parent", arm, "unchanged")
    return {
        "leave_one_out": {cut: m.leave_one_out(*point, cut) for cut in m.CUTS},
        "concentration": {cut: m.concentration(*point, cut) for cut in m.CUTS},
        "readings": {cut: readings(table, arm, "unchanged", cut) for cut in m.CUTS},
    }


# The study


def basis(sources: Mapping[str, Source], facts: Mapping[str, Fact], orders: Arms) -> Row:
    """Evidence tiers of the recommended tests in each arm. Uses no label."""
    found = {arm: Counter[str]() for arm in POLICIES}
    for (cid, source), (arm, rule) in product(sources.items(), POLICIES.items()):
        tier = evidence(source, facts[cid], rule)
        found[arm].update(tier[s] for s in orders[cid][arm])
    return {arm: {name: count[name] for name in TIERS} for arm, count in found.items()}


def movements(
    sources: Mapping[str, Source], facts: Mapping[str, Fact], table: m.Table
) -> dict[str, Row]:
    """Everything that enters or leaves a budget in any change, for each arm."""
    found: dict[str, Row] = {}
    for arm in table["arms"][1:]:
        found[arm] = {pool: {} for pool in m.POOLS}
        for pool, cut in POINTS:
            found[arm][pool][cut] = [
                {"case": cid} | row
                for cid, case in table["cases"].items()
                for row in traffic(sources[cid], facts[cid], case, arm, pool, cut)
            ]
    return found


def first_harm(moves: Row) -> Row | None:
    """The first affected test that leaves a budget, small budgets first."""
    for pool, cut in POINTS:
        for row in moves[pool][cut]:
            if row["label"] == "affected" and row["why"] in ("withdrawn", "displaced"):
                return {"pool": pool, "cut": cut} | row
    return None


def against(table: m.Table, arm: str, pool: str) -> Row:
    """Slots, moved picks and rate differences to the parent at each K."""
    return {
        cut: {
            "budget": budgets(table, arm, pool, cut),
            "difference": m.gaps(m.add(m.vectors(table, "parent", arm, pool, cut).values())),
        }
        for cut in m.CUTS
    }


def study(
    sources: Mapping[str, Source],
    frames: Mapping[str, Frame],
    facts: Mapping[str, Fact],
    effort: Effort,
    run: Callable[..., Iterator[Row]] = map,
) -> Row:
    """Finish every arm first. The labels join afterwards. run may resample in other processes."""
    orders = build(sources, facts, POLICIES)
    sealed = {"names": list(POLICIES), "sha256": seal(orders)}
    table = join(sources, frames, orders)
    tables, others = populations(table), list(POLICIES)[1:]
    # An authored group is not a project, so the full history is never drawn.
    places = [(name, arm) for name, arm in product(tables, others) if name != "history"]
    drawn = run(resample, [(tables[name], arm, effort) for name, arm in places])
    groups: Row = {}
    for name, part in tables.items():
        groups[name] = m.population(part, None, None, 0, 0)
        groups[name]["parts"] = {
            pool: {cut: parts(part, pool, cut) for cut in m.CUTS} for pool in m.POOLS
        }
        for arm, pool in product(POLICIES, m.POOLS):
            row = groups[name]["arms"][arm]
            row["ranking"][pool]["affected_ranks"] = affected_ranks(part, arm, pool)
            row["ranking"][pool]["first_rank_shift"] = shifts(part, arm, pool)
            row.setdefault("against", {})[pool] = against(part, arm, pool)
    moves = movements(sources, facts, table)
    result = {
        "arms": sealed,
        "coverage": coverage(sources, facts),
        "unsettled": unsettled(sources, frames, facts),
        "evidence": basis(sources, facts, orders),
        "populations": groups,
        "first_ranks": {pool: first_ranks(table, pool) for pool in m.POOLS},
        "moves": moves,
        "first_harm": {arm: first_harm(moves[arm]) for arm in others},
        "conditions": conditions(sources, frames, facts, table),
        "factorial": factorial(sources, frames, facts),
        "leave_out": leave_out(sources, frames, facts),
        "sensitivity": {
            name: {arm: sensitivity(part, arm) for arm in others} for name, part in tables.items()
        },
        "table": table,
    }
    for (name, arm), row in zip(places, drawn, strict=True):
        result["sensitivity"][name][arm] |= row
    return result


# Output

SHOWN = ("panel", "history")


def trio(row: Mapping[str, float], sign: str = "") -> str:
    """TP, FP and unknown picks in one cell."""
    values = (row["tp"], row["fp"], row["uncertain"] + row["unclassified"])
    return " / ".join(f"{v:{sign}g}" for v in values)


def span(row: Row) -> str:
    return m.points(row["low"], row["high"])


def score_tables(groups: Row) -> list[str]:
    lines = []
    for name, pool in product([name for name in SHOWN if name in groups], m.POOLS):
        whole, budget = [], []
        for arm, row in groups[name]["arms"].items():
            cuts, final = row["cuts"][pool], row["cuts"][pool]["all"]
            rated = {k: m.percent(final[k]) for k in m.RATES}
            whole.append({"arm": arm} | {k: final[k] for k in m.COUNTS} | rated)
            budget.append({"arm": arm} | {f"K={cut}": trio(cuts[cut]) for cut in m.CUTS})
        title = f"{name}, {pool.replace('_', ' ')}".capitalize()
        lines += m.grid(f"{title}, uncapped", whole)
        lines += m.grid(f"{title}, TP / FP / unknown picks per budget", budget)
    return lines


def order_tables(groups: Row) -> list[str]:
    ordered, origin, slots = [], [], []
    for name in (name for name in SHOWN if name in groups):
        for arm, row in groups[name]["arms"].items():
            rank, at = row["ranking"]["unchanged"], {"population": name, "arm": arm}
            hit, precise = rank["first_hit"]["value"], rank["average_precision"]
            ordered.append(
                at
                | {f"hit at {cut}": m.percent(hit[cut]) for cut in m.CUTS[:4]}
                | {
                    "reciprocal rank": m.shown(rank["mean_reciprocal_rank"]["value"]),
                    "average precision": m.shown(precise["value"]),
                    "its changes": precise["eligible"],
                    "extras before the hit": m.shown(rank["inspections_before_hit"]["value"]),
                }
                | {f"hit {k}": v for k, v in rank["first_rank_shift"].items() if k != "same"}
            )
            used = {cut: v["budget"] for cut, v in row["against"]["unchanged"].items()}
            slots.append(
                at
                | {
                    f"K={cut}": f"{v['saved']} / {v['extra']} / "
                    f"{v['affected_withdrawn'] + v['affected_displaced']}"
                    for cut, v in used.items()
                }
            )
        for cut, row in groups[name]["parts"]["unchanged"].items():
            changes = {k: trio(v, "+") for k, v in row.items()}
            origin.append({"population": name, "K": cut} | changes)
    return [
        *m.grid("Order of the unchanged tests", ordered),
        *m.grid("Saved slots / extra slots / affected tests that lost their slot", slots),
        *m.grid("Origin of the combined-ranking change, TP / FP / unknown picks", origin),
    ]


def tallied(title: str, rows: Iterable[Sequence[str]], cases: Mapping[str, m.Case]) -> list[Row]:
    """Tests, changes and tests in real projects for each name and label."""
    groups: dict[tuple[str, str], list[str]] = {}
    for name, label, cid in rows:
        groups.setdefault((name, label), []).append(cid)
    return [
        {title: name, "label": label, "tests": len(ids), "changes": len(set(ids))}
        | {"in real projects": sum(cases[cid]["stratum"] not in AUTHORED for cid in ids)}
        for (name, label), ids in groups.items()
    ]


def verdict_tables(verdicts: Row, harm: Row, cases: Mapping[str, m.Case]) -> list[str]:
    def cell(row: Row) -> str:
        listed = isinstance(row["found"], list) and row["found"]
        return f"{row['status']} ({len(listed)})" if listed else row["status"]

    status = [
        {"condition": name} | {arm: cell(found[name]) for arm, found in verdicts.items()}
        for name in (*CONDITIONS, *UNAVAILABLE)
    ]
    lost, fewer = [], []
    for arm, found in verdicts.items():
        lost += [(arm, label, cid) for cid, _, label in found["losses"]["found"]]
        names = ("case", "pool", "K", "reference", "affected there", "affected here")
        rows = found["budgets"]["found"][:10]
        fewer += [{"arm": arm} | dict(zip(names, row, strict=True)) for row in rows]
    keys = ("pool", "cut", "case", "id", "from", "to", "why")
    first = [{"arm": arm} | {k: row[k] for k in keys} for arm, row in harm.items() if row]
    return [
        *m.grid("Release conditions, with the number of counterexamples", status),
        *m.grid("Uncapped losses", tallied("arm", lost, cases)),
        *m.grid("Changes with fewer affected picks than a reference, at most ten per arm", fewer),
        *m.grid("First affected test that leaves a budget", first),
    ]


def sensitivity_tables(result: Row) -> list[str]:
    drawn, read, shares = [], [], []
    for name in (name for name in ("panel", "real history") if name in result):
        for arm, row in result[name].items():
            at, left = {"population": name, "arm": arm}, row["leave_one_out"]["all"]
            first, wide = (row[k]["unchanged"]["all"] for k in ("primary", "exploratory"))
            for rate in (rate for rate in m.RATES if first["observed"][rate]):
                drawn.append(
                    at
                    | {
                        "rate": rate,
                        "difference": m.points(first["observed"][rate]),
                        f"{first['draws']} draws": span(first["difference"][rate]),
                        f"{wide['draws']} draws": span(wide["difference"][rate]),
                        "one project out": span(left[rate]),
                        "undefined draws": first["difference"][rate]["undefined"],
                    }
                )
            gaps = {
                f"{rate}, uncertain as {value}": m.points(gap[rate])
                for value, gap in row["readings"]["all"].items()
                for rate in ("precision", "recall")
            }
            read.append(at | gaps)
        for item in result[name]["combined"]["concentration"]["all"][:10]:
            share = {k: m.percent(item[k]) for k in m.EFFECTS}
            shares.append({"population": name, "project": item["family"]} | share)
    return [
        *m.grid("Uncapped differences to the parent in points, unchanged tests", drawn),
        *m.grid("The same differences with uncertain labels read one way", read),
        *m.grid("Ten largest project shares of the combined arm, uncapped", shares),
    ]


def mechanism_tables(effects: Row, removed: Row) -> list[str]:
    def cells(cuts: Row) -> Row:
        return {f"K={cut}": trio(row, "+") for cut, row in cuts.items()}

    names = [name for name in SHOWN if name in effects]
    mean = [
        {"population": name, "effect": key}
        | cells({cut: effects[name][cut][key] for cut in m.CUTS})
        for name in names
        for key in effects[name]["all"]
        if key in COMPONENTS or any(any(row[key].values()) for row in effects[name].values())
    ]
    without = [
        {"mechanism": tag, "arm": arm, "population": name}
        | cells(row[arm][name])
        | {f"projects, {kind}": len(found) for kind, found in row["projects"].items()}
        for tag, row in removed.items()
        for arm, name in product(("combined", "combined-ranking"), names)
    ]
    return [
        *m.grid("Mean effect of a component over the 16 combinations, TP / FP / unknown", mean),
        *m.grid("Change when one mechanism is left out, TP / FP / unknown", without),
    ]


def render(result: Row) -> str:
    """The compact tables. The JSON file has every number, population and moved id."""
    found, cases = result["coverage"], result["table"]["cases"]
    names = ("TP", "FP", "uncertain", "FN", "ordering", "membership", "unavoidable")
    start = [
        {"population": row["population"], "K": row["cut"]}
        | dict(zip(names, row["counts"], strict=True))
        for row in result.get("starting_point", ())
    ]
    proofs = [
        {"proof": kind, "status": status, "tests": sum(row.values())}
        | {"use": ", ".join(f"{n} {name}" for name, n in row.items())}
        for kind in KINDS
        for status, row in found[kind].items()
    ]
    moved = [
        {k: row[k] for k in ("case", "id", "label", "why", "evidence")}
        for row in result["moves"]["combined"]["unchanged"]["all"]
        if cases[row["case"]]["stratum"] in PANEL
    ]
    waiting = [(row["settings"], row["label"], row["case"]) for row in result["unsettled"]]
    apart = tallied("settings", sorted(waiting), cases)
    state = "sealed" if result.get("sealed") else "provisional"
    return "\n".join(
        [
            "# Policy study",
            "",
            f"Facts `{result.get('facts')}`, {state} · arms `{result['arms']['sha256']}`",
            "",
            "Draft source labels on development changes. The [policies]"
            "(../datasets/path-closure-v1/POLICIES.md) define every arm and metric.",
            "",
            *m.grid("Starting point, equal to the published table", start),
            *m.grid("Proofs", proofs),
            f"{len(found['both'])} tests have proofs of both kinds. The facts file has avoidance "
            f"proofs for {len(found['unlisted'])} inherited protected tests that it does not list.",
            "",
            *score_tables(result["populations"]),
            *order_tables(result["populations"]),
            *verdict_tables(result["conditions"], result["first_harm"], cases),
            *m.grid("Panel tests that the combined arm adds or withdraws", moved),
            *m.grid("Avoidance proofs that lack only the runner settings, used by no arm", apart),
            *sensitivity_tables(result["sensitivity"]),
            *mechanism_tables(result["factorial"]["effects"], result["leave_out"]),
        ]
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--facts", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true", help="fewer draws, separate output files")
    parser.add_argument("--processes", type=int, choices=(1, 2, 3), default=2)
    args = parser.parse_args(argv)
    sources, frames, pins = parents()
    alone = build(sources, nothing(sources), {"parent": POLICIES["parent"]})
    start = starting_point(join(sources, frames, alone))
    data = args.facts.read_bytes()
    facts = read_facts(data, sources)
    pin = json.loads(SEALED.read_bytes())["facts"] if SEALED.exists() else None
    effort = Effort((100, 438), (200, 95970)) if args.smoke else Effort()
    if args.processes == 1:
        found = study(sources, frames, facts, effort)
    else:
        with ProcessPoolExecutor(args.processes - 1) as helpers:
            found = study(sources, frames, facts, effort, helpers.map)
    result = {
        "version": VERSION,
        "smoke": args.smoke,
        "parents": pins,
        "facts": digest(data),
        "sealed": digest(data) == pin,
        "starting_point": start,
    } | found
    text = render(result)
    table = result.pop("table")
    REPORTS.mkdir(parents=True, exist_ok=True)
    name = "policy_study" + "-smoke" * args.smoke
    (REPORTS / f"{name}.json").write_text(json.dumps(result), encoding="utf-8")
    (REPORTS / f"{name}-table.json").write_text(json.dumps(table), encoding="utf-8")
    (REPORTS / f"{name}.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()

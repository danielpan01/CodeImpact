"""Ask the extended producer about changes with a project metaclass and score its new answers.

python -m scripts.evaluate_metaclass_flow [--verify | --receipt | --draft [ID ...]] [--all]
    [--seed 11|73] [--reverse] [--workers N]

The parents are the sealed results of milestones 96 and 97. A test that they proved keeps its
proof, and a change without a project metaclass keeps every answer. `--all` asks the extended
producer about every change and lists where it departs from these answers. That changes no order.
Labels are joined to finished orders. Both populations are development data.
"""

import argparse
import ast
import gc
import hashlib
import json
import os
import subprocess
import sys
import warnings
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from itertools import batched, product
from typing import Any, NamedTuple

from codeimpact.real_evaluate import require
from scripts import evaluate_meridian, operation_arms, phase_manifest, vantage_arms, vantage_run
from scripts import evaluate_operation_reach as reach
from scripts import evaluate_path_closure as closure
from scripts import policy_study as policy
from scripts import review_metrics as m
from scripts.operation_contract import CONFLICT
from scripts.scope_study import ROOT, checked, serialize

Row = dict[str, Any]
Files = dict[str, str]
Ask = Callable[[tuple[Files, Files, Row, tuple[str, ...]]], dict[str, Row]]

VERSION = "metaclass-flow-v1"
DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports/metaclass-flow.json"
DRAFT = ROOT / "reports/metaclass-flow-draft.json"
SIDES = operation_arms.SIDES
METHOD = ("metaclass_run", "metaclass_reach_check", "metaclass_avoid_check")
OWN = ("scripts/metaclass_", "scripts/evaluate_metaclass_flow.py")
NEW = vantage_run.NEW
SHARED = tuple(arm for arm in policy.POLICIES if arm in closure.ARMS)
HISTORY, VANTAGE = "history", "vantage"
POPULATIONS = ("panel", HISTORY, VANTAGE)
DRAFTS = ("first", "second")
PARALLEL = 25  # tests that one worker answers before it takes the next job
BOTH = [["paths", CONFLICT]]


def sealed(arm: str) -> str:
    """The name of an arm as milestones 96 and 97 left it. All methods share one parent."""
    return arm if arm == "parent" else "sealed " + arm


class Change(NamedTuple):
    """Everything that a decision about one change may read."""

    population: str
    base: Files
    head: Files
    inputs: Row
    source: policy.Source
    former: dict[str, Row]
    orders: dict[str, list[str]]


# The scope. A source feature decides which changes need the extended producer.


def metaclasses(files: Files) -> list[str]:
    """Classes of a snapshot that derive from `type` or `ABCMeta`, or that name a metaclass."""
    found = []
    for path, text in sorted(files.items()):
        if not path.endswith(".py"):
            continue
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                nodes = list(ast.walk(ast.parse(text)))
        except (RecursionError, SyntaxError, ValueError):
            continue  # The producer cannot read this file either.
        names = {"type", "ABCMeta"}
        for node in nodes:
            if isinstance(node, ast.ImportFrom) and node.module == "abc":
                names |= {a.asname for a in node.names if a.name == "ABCMeta" and a.asname}
        for node in nodes:
            if not isinstance(node, ast.ClassDef):
                continue
            bases = {
                base.id if isinstance(base, ast.Name) else getattr(base, "attr", "")
                for base in node.bases
            }
            if names & bases or any(k.arg == "metaclass" for k in node.keywords):
                found.append(f"{path}::{node.name}")
    return found


# Parents


def before(change: Row, row: Row, saved: Row) -> dict[str, Row]:
    """The claims of milestones 95 and 96 about one change, in the form that `study` returns."""
    found: dict[str, Row] = {}
    tests = {*change["order"], *change["asked"], *change["reach"]} - {*change["direct"]}
    for sid in sorted(tests):
        still = row["rows"].get(sid, {}).get("open", [])
        if ["paths", CONFLICT] in still:
            found[sid] = dict(record=None, open=BOTH)
        elif sid in change["reach"]:
            found[sid] = dict(record=change["reach"][sid], open=[])
            found[sid]["mechanism"] = change["mechanism"][sid]
        elif sid in row["records"]:
            found[sid] = dict(record=row["records"][sid], open=[])
            if "refused" in row["rows"][sid]:
                found[sid]["refused"] = row["rows"][sid]["refused"]
        elif sid in change["refused"]:
            found[sid] = dict(record=saved["rejected"][sid], open=[])
            found[sid] |= dict(mechanism=saved["proposed"][sid], refused=change["asked"][sid])
        else:
            found[sid] = dict(record=None, open=[*still, ["reach", change["asked"][sid]]])
            if saved["outcomes"][sid]["state"] == "unavailable":
                found[sid] = operation_arms.unasked(change["asked"][sid])
    return found


def history(wanted: set[str] | None, reverse: bool) -> tuple[dict[str, Change], Row, Row]:
    """All historical changes with the sealed milestone 96 state, their frames and the pins."""
    seal = json.loads((closure.DATA / "receipt.json").read_bytes())
    report = json.loads(checked(closure.OUTPUT.parent, closure.OUTPUT.name, seal["sha256"]))
    frozen = evaluate_meridian.load()
    known, parents, _ = closure.lineage(frozen)
    require(parents == seal["parents"] == report["parents"], "Path closure names other parents")
    require(known.keys() == report["cases"].keys(), "Path closure has other changes")
    saved, configured = closure.successor(parents["runner"])[0], policy.settled()
    gc.freeze()  # Scanning the saved reports again for every change would double the time.
    ids = None if wanted is None else wanted & known.keys()
    snapshots = closure.snapshots(frozen, known, ids, reverse)[0] if ids != set() else {}
    changes = {}
    for cid, ((base, head), change) in sorted(snapshots.items()):
        row, tests = report["cases"][cid], sorted(known[cid]["frame"]["labels"])
        former = before(change, row, saved[cid])
        source: policy.Source = dict(
            tests=tests,
            direct=sorted(change["direct"]),
            order=change["order"],
            kinds=change["kinds"],
            protected=policy.inherited(frozen["cases"][cid]),
            configured=cid in configured,
        )
        inputs = dict(
            tests=sorted({*former, *change["direct"]}),
            direct=change["direct"],
            parent=change["order"],
            evidence=change["kinds"],
            protected=sorted(change["held"]),
            withdrawn=sorted(former.keys() & set(change["gone"])),
            settings=change["settings"],
        )
        orders = {arm: row["orders"][arm] for arm in SHARED}
        changes[cid] = Change(HISTORY, base, head, inputs, source, former, orders)
    pins = parents | dict(closure=seal["sha256"], facts=seal["facts"])
    return changes, {cid: row["frame"] for cid, row in known.items()}, pins


def journal(step: Row) -> dict[str, Row]:
    """The claims of milestone 97 about one change. A refused record was not saved."""
    records = {row["test"]: row for row in step["records"]}
    refused = {sid: (claim, why) for claim, sid, why in step["refused"]}
    found: dict[str, Row] = {}
    for sid, row in step["outcomes"].items():
        if row["outcome"] == "edited":
            continue
        if sid in refused:
            claim, why = refused[sid]
            record = dict(claim=claim, test=sid, tier=row["tier"], assumptions=[])
            found[sid] = dict(record=record, open=[], refused=why)
        elif sid in records:
            found[sid] = dict(record=records[sid], open=[])
        else:
            found[sid] = dict(record=None, open=row["open"])
            if row["outcome"] == "unavailable":
                found[sid]["unavailable"] = True
        if sid in step["facts"]["reach"]:
            (found[sid]["mechanism"],) = step["facts"]["mechanism"][sid]
    return found


def vantage(wanted: set[str] | None, reverse: bool) -> tuple[dict[str, Change], Row, Row]:
    """The 24 changes of milestone 97 with their sealed first orders. Opens no label."""
    folder = ROOT / vantage_run.PHASE
    seen, manifest = phase_manifest.verify(folder, ROOT), phase_manifest.load(folder)[0]
    require(seen["first"], "The sealed prediction is not the first one")
    names, changes = manifest["settings"]["captures"], {}
    for cid in sorted(seen["cases"].keys() if wanted is None else seen["cases"].keys() & wanted):
        row = seen["cases"][cid]
        require(not row["unavailable"], f"{cid}: the first prediction lacks an arm")
        step = row["trail"][vantage_arms.OPERATION]
        given = vantage_arms.source(json.loads(phase_manifest.content(ROOT, names[cid])))
        base, head = (dict(sorted(given[side].items(), reverse=reverse)) for side in SIDES)
        source, capture = step["source"], given.get("capture")
        inputs = dict(
            tests=source["tests"],
            direct=source["direct"],
            parent=source["order"],
            evidence=source["kinds"],
            protected=source["protected"],
            withdrawn=step["withdrawn"],
            settings={s: operation_arms.captured(given[s], capture, s) for s in SIDES},
        )
        orders = {arm: row["orders"][arm] for arm in NEW}
        orders["parent"] = row["orders"][vantage_arms.PARENT]
        changes[cid] = Change(VANTAGE, base, head, inputs, source, journal(step), orders)
    pins = dict(manifest=seen["manifest"], first=seen["head"])
    return changes, manifest["settings"], pins


# Inference. Nothing in this part receives a label, a project or a case name.


def method() -> tuple[Callable[[], Any], Row]:
    """The extended producer and both blind checkers. Without all three nothing is claimed."""
    try:
        from scripts import metaclass_avoid_check, metaclass_reach_check, metaclass_run
    except ImportError as error:
        raise RuntimeError("A part of the method is missing, so no proof can be used") from error
    checks = dict(reach=metaclass_reach_check.check, avoid=metaclass_avoid_check.check)
    return metaclass_run.extended, checks


def ask(job: tuple[Files, Files, Row, tuple[str, ...]]) -> dict[str, Row]:
    """The checked claims of the extended method about some tests. May run in a worker."""
    base, head, inputs, tests = job
    extended, checks = method()
    with warnings.catch_warnings(), extended():
        warnings.simplefilter("ignore", SyntaxWarning)
        return operation_arms.study(base, head, inputs, tests, checks)


def proved(claim: Row) -> bool:
    return claim["record"] is not None and "refused" not in claim


def merge(former: Row, fresh: Row) -> Row:
    """One claim from both methods. A parent proof stays, and proofs of two kinds cancel out.

    That holds for a refused proof too, because one of the two is wrong whatever a checker says.
    """
    kinds = {claim["record"]["claim"] for claim in (former, fresh) if claim["record"]}
    if len(kinds) > 1 or former["open"] == BOTH:
        return dict(record=None, open=BOTH)
    return former if proved(former) else fresh


def departure(former: Row, fresh: Row) -> tuple[str, str, str] | None:
    """How the extended answer departs from the parent answer: what, which proof, and why.

    The extension also corrects errors of the parent, so this is a measurement and no failure.
    """
    old, new = former["record"], fresh["record"]
    answer = fresh.get("refused") or (fresh["open"] and ": ".join(fresh["open"][0])) or "accepted"
    if proved(former):
        if new is not None and new["claim"] != old["claim"]:
            return "opposite", old["claim"], f"{new['claim']} proof, {answer}"
        if not proved(fresh):
            return "lost", old["claim"], answer
        if old == new:
            return None
        parts = [k for k in sorted(old.keys() | new.keys()) if old.get(k) != new.get(k)]
        tiers = f"{old['tier']} to {new['tier']}, " * ("tier" in parts)
        return "record", old["claim"], f"{tiers}other {', '.join(parts)}"
    if proved(fresh):
        return "added", new["claim"], former.get("refused") or ": ".join(former["open"][0])
    # The journal of milestone 97 does not hold the text of a refused record.
    same = former["open"] == fresh["open"] and former.get("refused") == fresh.get("refused")
    return None if same else ("open", "", answer)


def arrange(change: Change, claims: dict[str, Row]) -> tuple[Row, policy.Fact, dict]:
    """Outcomes, facts and all arms. Where both inherited builders have an arm, they must agree."""
    found = operation_arms.settle(change.inputs, claims)
    raw = serialize(dict(version=1, cases=dict(change=found["facts"])))
    fact = policy.read_facts(raw, dict(change=change.source))["change"]
    orders = {a: policy.arrange(change.source, fact, rule) for a, rule in policy.POLICIES.items()}
    for arm in SHARED:
        if arm != "parent":
            require(found["orders"][arm] == orders[arm], f"Two orders for {arm}")
    return found, fact, orders


def conclude(change: Change, sites: list[str], answers: dict[str, Row] | None) -> Row:
    """The decision about one change with the sealed state beside it."""
    first, old, orders = arrange(change, change.former)
    for arm, order in change.orders.items():
        require(orders[arm] == order, f"The sealed {arm} order cannot be rebuilt")
    row: Row = dict(
        population=change.population,
        metaclasses=sites,
        direct=change.source["direct"],
        order=change.source["order"],
        kinds=change.source["kinds"],
        protected=change.source["protected"],
        configured=change.source["configured"],
        sealed=dict(reach=old["reach"], avoid=old["avoid"], orders=orders),
    )
    if not sites:
        return row | dict(reach=old["reach"], avoid=old["avoid"], orders=orders)
    require(answers is not None and answers.keys() == change.former.keys(), "A test has no answer")
    assert answers is not None
    claims = {sid: merge(claim, answers[sid]) for sid, claim in change.former.items()}
    second, new, orders = arrange(change, claims)
    fresh = {
        sid: claim
        for sid, claim in claims.items()
        if claim["record"] and not proved(change.former[sid])
    }
    return row | dict(
        reach=new["reach"],
        avoid=new["avoid"],
        orders=orders,
        claims={sid: claim for sid, claim in fresh.items() if "refused" not in claim},
        refused={sid: claim for sid, claim in fresh.items() if "refused" in claim},
        outcomes={
            sid: dict(sealed=first["outcomes"][sid], now=second["outcomes"][sid])
            for sid in claims
            if not proved(change.former[sid]) or not proved(claims[sid])
        },
    )


def predict(
    changes: Mapping[str, Change],
    ask: Ask = ask,
    *,
    spread: Callable[..., Iterable[Any]] = map,
    everything: bool = False,
    reverse: bool = False,
) -> tuple[dict[str, Row], Row]:
    """Every decision, and how the extended answers compare with the sealed ones.

    A change without a project metaclass is only asked for this comparison and keeps its sealed
    state. In the other changes a new proof is the purpose, so only sealed proofs are compared.
    """
    sites = {
        cid: sorted({*metaclasses(change.base), *metaclasses(change.head)})
        for cid, change in changes.items()
    }
    asked = [cid for cid in sorted(changes, reverse=reverse) if sites[cid] or everything]

    def jobs() -> Iterable[tuple[Any, ...]]:
        for cid in asked:
            change = changes[cid]
            inputs = change.inputs | dict(settings=dict.fromkeys(SIDES))  # `study` reads none.
            for tests in batched(sorted(change.former), PARALLEL):
                yield cid, change.base, change.head, inputs, tests

    answers = reach.share(spread, ask, jobs())
    rows, amounts = [], Counter(changes=len(asked), metaclass=sum(map(bool, sites.values())))
    for cid in sorted(asked):
        for sid, claim in sorted(changes[cid].former.items()):
            fresh = answers[cid][sid]
            amounts.update(tests=1, proofs=int(proved(claim)))
            found = departure(claim, fresh)
            if found is None or sites[cid] and not proved(claim):
                continue
            what, kind, why = found
            if what == "open":
                amounts["reasons"] += 1  # Neither method proves anything about this test.
                continue
            rows.append(dict(case=cid, id=sid, what=what, claim=kind, reason=why))
    cases = {
        cid: conclude(changes[cid], sites[cid], answers.get(cid, {})) for cid in sorted(changes)
    }
    names = ("changes", "metaclass", "tests", "proofs", "reasons")
    return cases, {name: amounts[name] for name in names} | dict(rows=rows)


# Judgment. Finished orders meet the labels.


def join(cases: Mapping[str, Row], known: Mapping[str, Row], draft: str) -> m.Table:
    """One table with every arm of this study beside its sealed form."""
    rows = {}
    for cid, case in cases.items():
        orders = {sealed(arm): order for arm, order in case["sealed"]["orders"].items()}
        labels = known[cid]["labels"][draft]
        rows[cid] = dict(
            family=known[cid]["family"],
            stratum=known[cid]["stratum"],
            labels={sid: v for sid, v in sorted(labels.items()) if v != "unclassified"},
            direct=case["direct"],
            orders=orders | case["orders"],
            protected=case["protected"],
        )
    names = [*policy.POLICIES, *map(sealed, NEW)]
    return m.validate(dict(version=1, arms=names, cases=rows))


def populations(name: str, table: m.Table) -> dict[str, m.Table]:
    """The panel is part of the history. Vantage stands alone, so nothing is added up."""
    if name == VANTAGE:
        return {VANTAGE: table}
    return {name: part for name, part in policy.populations(table).items() if name in POPULATIONS}


def scores(table: m.Table) -> Row:
    """All counts, and per arm what moved against its sealed form in each pool and budget."""
    moves: Row = {arm: {pool: {} for pool in m.POOLS} for arm in NEW}
    for arm, pool, cut in product(NEW, m.POOLS, m.CUTS):
        found = m.compare(table, sealed(arm), arm, pool, cut)
        moves[arm][pool][cut] = dict(
            totals=found["totals"],
            cases=found["cases"],
            helped=[f for f, row in found["families"].items() if row["gained"] or row["dropped"]],
            harmed=[f for f, row in found["families"].items() if row["lost"] or row["added"]],
        )
    return dict(
        cases=len(table["cases"]),
        totals={
            pool: {
                cut: {arm: m.totals(table, arm, pool, cut) for arm in table["arms"]}
                for cut in m.CUTS
            }
            for pool in m.POOLS
        },
        moves=moves,
    )


def drawn(table: m.Table) -> Row:
    """Paired draws of projects, and one project left out, against both references."""
    return {
        arm: {
            pool: {
                left: dict(
                    bootstrap=m.bootstrap(table, name, arm, pool, "all"),
                    leave_one_out=m.leave_one_out(table, name, arm, pool, "all"),
                )
                for left, name in (("sealed", sealed(arm)), ("parent", "parent"))
            }
            for pool in m.POOLS
        }
        for arm in NEW
    }


def additions(cases: Mapping[str, Row], known: Mapping[str, Row]) -> list[Row]:
    """Every new proof with its labels and what it changed in the combined order."""
    rows = []
    for cid, case in cases.items():
        now, past = (
            set(orders["combined"]) for orders in (case["orders"], case["sealed"]["orders"])
        )
        effects = dict.fromkeys(now - past, "added") | dict.fromkeys(past - now, "withdrawn")
        labels = {d: known[cid]["labels"][d] for d in DRAFTS if d in known[cid]["labels"]}
        for sid, claim in case.get("claims", {}).items():
            record = claim["record"]
            rows.append(
                dict(
                    case=cid,
                    id=sid,
                    labels={draft: found[sid] for draft, found in labels.items()},
                    claim=record["claim"],
                    tier=record["tier"],
                    assumptions=record["assumptions"],
                    outcome=case["outcomes"][sid]["now"]["outcome"],
                    effect=effects.get(sid, ""),
                )
            )
    return rows


def remaining(cases: Mapping[str, Row], known: Mapping[str, Row]) -> list[Row]:
    """What the combined order still gets wrong in a change with a project metaclass, and why."""
    rows = []
    for cid, case in cases.items():
        picks, direct = set(case["orders"]["combined"]), set(case["direct"])
        for sid, label in sorted(known[cid]["labels"]["first"].items()):
            wrong = label == ("unaffected" if sid in picks else "affected")
            if not case["metaclasses"] or sid in direct or not wrong:
                continue
            found = case["outcomes"].get(sid, {}).get("now", {})
            why = [list(row) for row in found.get("open") or found.get("holds", ())]
            if not why:
                kept = "a sealed proof" if sid in case["reach"] or sid in case["avoid"] else ""
                why = [["", found.get("reason") or kept or "an earlier study decided this test"]]
            rows.append(
                dict(
                    case=cid,
                    id=sid,
                    label=label,
                    selected=sid in picks,
                    metaclass=any("metaclass" in reason.lower() for _, reason in why),
                    why=why,
                )
            )
    return rows


def checks(cases: Mapping[str, Row]) -> Row:
    """Findings. Protected, lost and outside ones stop the run. The others are results."""
    found: Row = {name: [] for name in ("protected", "lost proofs", "conflicts", "outside")}
    refused, broken = [], []
    for cid, case in cases.items():
        past = case["sealed"]
        for arm, order in case["orders"].items():
            gone = set(case["order"]) - set(order)
            found["protected"] += [[cid, arm, s] for s in sorted(gone & set(case["protected"]))]
        for sid, row in case.get("outcomes", {}).items():
            old, new = (row[key].get("open", []) for key in ("sealed", "now"))
            found["conflicts"] += [[cid, sid]] if new == BOTH != old else []
        crossed = {sid for name, sid in found["conflicts"] if name == cid}
        for kind in policy.KINDS:
            kept = case[kind]
            lost = [s for s, t in past[kind].items() if kept.get(s) != t and s not in crossed]
            found["lost proofs"] += [[cid, kind, sid] for sid in lost]
        if not case["metaclasses"] and case["orders"] != past["orders"]:
            found["outside"].append([cid])
        for sid, claim in case.get("refused", {}).items():
            refused.append([cid, claim["record"]["claim"], sid, claim["refused"]])
        for sid, row in case.get("outcomes", {}).items():
            reasons = [why for _, why in row["now"].get("open", [])] + [row["now"]["reason"]]
            crash = [why for why in reasons if why.startswith(reach.DEFECTS)]
            broken += [[cid, sid, why] for why in dict.fromkeys(crash)]
    return found | dict(refused=refused, crashes=broken)


def frames(known: Mapping[str, Row]) -> dict[str, Row]:
    """The historical judgments in the shape of the Vantage reviews."""
    return {
        cid: dict(
            family=row["repository"],
            stratum=row["population"],
            labels=dict(first=dict(row["labels"])),
        )
        for cid, row in known.items()
    }


def assemble(cases: Mapping[str, Row], known: Mapping[str, Row], pins: Row) -> Row:
    """Join the labels with finished orders. No order can change from here on."""
    parts = {
        name: {cid: case for cid, case in cases.items() if case["population"] == name}
        for name in (HISTORY, VANTAGE)
    }
    found, second, draws = {}, {}, {}
    for name, part in parts.items():
        if part:
            table = join(part, known, "first")
            found |= {group: scores(rows) for group, rows in populations(name, table).items()}
            if name == VANTAGE:
                second, draws = scores(join(part, known, "second")), drawn(table)
    return dict(
        version=VERSION,
        parents=pins,
        predictions=hashlib.sha256(serialize(dict(cases))).hexdigest(),
        cases=dict(cases),
        checks=checks(cases),
        proofs=additions(cases, known),
        remaining=remaining(cases, known),
        populations=found,
        second=second,
        differences=draws,
    )


# Runs


def replay(
    wanted: set[str] | None = None,
    *,
    spread: Callable[..., Iterable[Any]] = map,
    everything: bool = False,
    reverse: bool = False,
) -> tuple[Row, Row]:
    past, historical, pins = history(wanted, reverse)
    recent, settings, more = vantage(wanted, reverse)
    require(past.keys().isdisjoint(recent), "Two changes have one name")
    missing = (wanted or set()) - past.keys() - recent.keys()
    require(not missing, f"Unknown changes {sorted(missing)}")
    cases, compared = predict(past | recent, spread=spread, everything=everything, reverse=reverse)
    if wanted is None:
        # The policy study sealed the seven arms, which the closure report does not all have.
        pin = settings["development"]["files"][vantage_run.DEVELOPMENT]
        study = json.loads(checked(ROOT, vantage_run.DEVELOPMENT, pin))
        orders = {cid: cases[cid]["sealed"]["orders"] for cid in sorted(past)}
        require(policy.seal(orders) == study["arms"]["sha256"], "The policy study has other arms")
    known = frames(historical) | (vantage_run.reviews(settings, ROOT) if recent else {})
    return assemble(cases, known, pins | more), labelled(compared, known)


def labelled(compared: Row, known: Mapping[str, Row]) -> Row:
    """The comparison with the first draft label of each test in it."""
    rows = [
        row | dict(label=known[row["case"]]["labels"]["first"][row["id"]])
        for row in compared["rows"]
    ]
    return compared | dict(rows=rows)


def program() -> Row:
    """Digests of the new files behind a decision, and one over everything that they can load."""
    entries = ["scripts.evaluate_metaclass_flow", *(f"scripts.{name}" for name in METHOD)]
    files = {n: row["sha256"] for n, row in phase_manifest.closure(ROOT, entries)[0].items()}
    own = {name: value for name, value in sorted(files.items()) if name.startswith(OWN)}
    contract = f"datasets/{VERSION}/CONTRACT.md"
    own[contract] = hashlib.sha256(phase_manifest.content(ROOT, contract)).hexdigest()
    return dict(files=own, closure=hashlib.sha256(serialize(files)).hexdigest())


def receipt(report: Row, code: Row) -> Row:
    """What stays in the repository, because `reports/` is ignored."""
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    kept = (*m.COUNTS, *m.RATES)
    return dict(
        version=VERSION,
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        predictions=report["predictions"],
        parents=report["parents"],
        program=code,
        cases=dict(Counter(case["population"] for case in report["cases"].values())),
        metaclasses={
            c: row["metaclasses"] for c, row in report["cases"].items() if row["metaclasses"]
        },
        checks={name: len(rows) for name, rows in report["checks"].items()},
        proofs=[
            {key: row[key] for key in ("case", "id", "labels", "claim", "tier", "effect")}
            for row in report["proofs"]
        ],
        totals={
            name: {
                pool: {arm: {key: row[key] for key in kept} for arm, row in cuts["all"].items()}
                for pool, cuts in part["totals"].items()
            }
            for name, part in groups.items()
        },
    )


def show(report: Row) -> None:
    for name, part in report["populations"].items():
        for arm in ("parent", sealed("combined"), "combined"):
            row = part["totals"]["unchanged"]["all"][arm]
            print(f"{name}, {arm}:", ", ".join(f"{key} {row[key]}" for key in m.COUNTS))
    for row in report["proofs"]:
        cells = [row["case"], row["claim"], row["tier"], row["effect"] or row["outcome"]]
        print("proof:", *cells, row["labels"]["first"], row["id"])
    for name, rows in report["checks"].items():
        print(f"{name}: {len(rows)}", *rows[:20], sep="\n  " if rows else "")
    stops = Counter(
        ("metaclass" if row["metaclass"] else "other", row["label"], *row["why"][0])
        for row in report["remaining"]
    )
    for stop, amount in stops.most_common():
        print("still wrong:", amount, *stop)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="compare and write nothing")
    mode.add_argument("--receipt", action="store_true", help="seal the first complete result")
    mode.add_argument("--draft", nargs="*", metavar="ID", help="all changes without an ID")
    parser.add_argument("--all", action="store_true", help="ask about every change and compare")
    parser.add_argument("--seed", choices=("11", "73"), help="hash seed of the run")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    if args.seed and os.environ.get("PYTHONHASHSEED") != args.seed:
        command = [sys.executable, "-m", "scripts.evaluate_metaclass_flow"]
        given = sys.argv[1:] if argv is None else argv
        env = os.environ | {"PYTHONHASHSEED": args.seed}
        raise SystemExit(subprocess.run([*command, *given], env=env, check=False).returncode)
    seal, draft = DATA / "receipt.json", args.draft is not None
    if not draft:
        fault = (
            "A receipt exists and is never replaced" if args.receipt else "No receipt to compare"
        )
        require(seal.exists() != args.receipt, fault)
    method()
    code, everything = program(), args.all or args.receipt
    with reach.helpers(args.workers) as pool:
        report, compared = replay(
            set(args.draft or ()) or None,
            spread=pool.map,
            everything=everything,
            reverse=args.reverse,
        )
    mixed = program() != code
    require(draft or not mixed, "The program changed while it ran")
    raw = serialize(report)
    if draft:
        DRAFT.write_bytes(raw)
    if draft or not args.verify:
        show(report)
    print("compared with the sealed answers:", json.dumps(compared, indent=2))
    kinds = Counter((row["what"], row["claim"], row["label"]) for row in compared["rows"])
    for kind, amount in sorted(kinds.items()):
        print("departs:", amount, *kind)
    broken = [name for name in ("protected", "lost proofs", "outside") if report["checks"][name]]
    require(not broken, f"Failed checks: {', '.join(broken)}")
    if not draft:
        record = receipt(report, code)
        if args.receipt:
            with seal.open("x") as file:
                sealed_now = record | dict(regression=compared)
                file.write(json.dumps(sealed_now, indent=2, sort_keys=True) + "\n")
        saved = json.loads(seal.read_bytes())
        regression = saved.pop("regression")
        require(not args.all or regression == compared, "Another comparison with the parents")
        changed = sorted(k for k in record.keys() | saved.keys() if record.get(k) != saved.get(k))
        require(not changed, f"Metaclass flow drift in {', '.join(changed)}")
        if not args.verify:
            OUTPUT.write_bytes(raw)
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED", "random"),
        "reverse" if args.reverse else "forward",
        ("draft of mixed code" if mixed else "draft") if draft else "sealed",
        hashlib.sha256(raw).hexdigest(),
    )


if __name__ == "__main__":
    main()

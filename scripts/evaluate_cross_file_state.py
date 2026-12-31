"""Ask whether other files of a run can disturb an avoidance proof, and score both consequences.

python -m scripts.evaluate_cross_file_state [--verify | --receipt | --draft [ID ...]]
    [--seed 11|73] [--reverse] [--workers N]

The parent is the sealed combined order of milestone 98. A test that an older study withdrew
returns to its old place unless its proof is isolated. A protected test leaves when only the
question about other test files kept it and both its proofs are isolated. Decisions are finished
before a label is read. Both populations are development data. Nothing here changes the shipped
analyzer.
"""

import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys
import time
import warnings
from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from concurrent.futures import Executor
from functools import partial
from itertools import product
from typing import Any

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    cross_file_check,
    cross_file_state,
    phase_manifest,
    protection_check,
    vantage_run,
)
from scripts import evaluate_metaclass_flow as metaclass
from scripts import evaluate_operation_reach as reach
from scripts import evaluate_protection_resolution as protection
from scripts import protection_resolution as resolution
from scripts import review_metrics as m
from scripts.scope_study import ROOT, checked, serialize

Row = dict[str, Any]

VERSION = "cross-file-state-v1"
DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports/cross-file-state.json"
DRAFT = ROOT / "reports/cross-file-state-draft.json"
SIDES = resolution.SIDES
PARTS = ("cross_file_state", "cross_file_check")
METHOD = ("protection_resolution", "protection_check", "metaclass_run", "metaclass_reach_check")
ARMS = ("shipped", "sealed", "metaclass", "resolved", "audited", "isolated")
PAIRS = (
    ("metaclass", "audited"),
    ("audited", "isolated"),
    ("metaclass", "isolated"),
    ("resolved", "isolated"),
    ("sealed", "isolated"),
    ("shipped", "isolated"),
)
CLAIMS = ("sealed", "extended")
ROLES = ("withdrawn", "protected", "selected", "unselected")
CLASSES = ("none", "unrelated", "restored", "changed", "unknown")
ANSWERS = ("refused: ", "undecided: ")
CRASHES = ("undecided: internal ", "undecided: the check stopped with ")
# The names of the session and those of the report.
COUNTS = dict(
    summaries="summaries",
    hits="hits",
    relevant="writes_relevant",
    unrelated="writes_unrelated",
    restorations="restorations",
    faults="faults",
    steps="steps",
    limits="limits",
)


# Inputs


def parents() -> tuple[Row, dict[str, list[str]], Row]:
    """The report of milestone 98, the orders of milestone 99, and all digests behind them."""
    before, pins = protection.parents()
    seal = json.loads((protection.DATA / "receipt.json").read_bytes())
    path = protection.OUTPUT
    report = json.loads(checked(path.parent, path.name, seal["sha256"]))
    require(report["parents"] == seal["parents"] == pins, "Milestone 99 names other parents")
    require(report["cases"].keys() == before["cases"].keys(), "Milestone 99 has other changes")
    orders = {cid: case["orders"] for cid, case in report["cases"].items()}
    for cid, case in before["cases"].items():
        same = orders[cid]["metaclass"] == case["orders"]["combined"]
        require(same, f"{cid}: milestone 99 starts from another order")
    resolved = {cid: row["resolved"] for cid, row in orders.items()}
    return before, resolved, pins | dict(protection=seal["sha256"])


def candidates(before: Row) -> set[str]:
    """Historical changes that can hold an avoidance proof. Loading the others takes a minute."""
    path = metaclass.closure.OUTPUT
    seal = json.loads((metaclass.closure.DATA / "receipt.json").read_bytes())
    report = json.loads(checked(path.parent, path.name, seal["sha256"]))
    records = {cid: [*row["records"].values()] for cid, row in report["cases"].items()}
    for cid, case in before["cases"].items():
        found = case.get("claims", {}).values()
        records.setdefault(cid, []).extend(claim["record"] for claim in found)
    return {cid for cid, rows in records.items() if any(r["claim"] == "avoid" for r in rows)}


def accepted(claim: Row | None) -> bool:
    """Whether a claim is an avoidance proof that its checker confirmed."""
    if claim is None or not metaclass.proved(claim) or claim["open"]:
        return False
    return bool(claim["record"]["claim"] == "avoid")


def known(case: Row, former: Mapping[str, Row]) -> dict[str, tuple[Row, Row | None]]:
    """Both claims of every test with an avoidance proof. The second one can still be missing.

    Milestone 98 saved a claim of the extended method only where the sealed method had none.
    """
    fresh = case.get("claims", {})
    tests = [sid for sid in sorted(former) if accepted(former[sid]) or accepted(fresh.get(sid))]
    return {sid: (former[sid], fresh.get(sid)) for sid in tests}


def roles(case: Row, tests: Iterable[str]) -> dict[str, str]:
    """What milestone 98 did with each test."""
    old, now = set(case["orders"]["parent"]), set(case["orders"]["combined"])
    held = set(protection.guarded(case))

    def role(sid: str) -> str:
        if sid in now:
            return "protected" if sid in held else "selected"
        return "withdrawn" if sid in old else "unselected"

    return {sid: role(sid) for sid in tests}


# Inference. Nothing in this part receives a label, a project or a case name.


def attempt(step: Callable[..., Any], *given: Any) -> tuple[Any, str]:
    """A result, or the name of the error. A defect of any part is counted and proves nothing."""
    try:
        return step(*given), ""
    except Exception as error:
        return None, f"internal {type(error).__name__}"


def copied(value: Any) -> Any:
    """The value as the report will hold it. No part can change what another part reads."""
    return json.loads(json.dumps(value))


def confirm(check: Callable[..., Any], *given: Any, **more: Any) -> str:
    """The word of a second implementation. Only the value None confirms."""
    answer, crash = attempt(partial(check, **more), *given)
    if crash:
        return f"undecided: {crash}"
    if answer is None:
        return "confirmed"
    typed = isinstance(answer, str) and answer.startswith(ANSWERS)
    return answer if typed else "undecided: the checker gave no usable answer"


def nothing(crash: str = "") -> Row:
    """What is known about a proof when nobody answered."""
    still = [["", "", "unknown", crash]] if crash else []
    return dict(record=None, effects={side: {} for side in SIDES}, open=still)


def counted(session: Any) -> dict[str, int]:
    found = session.counts()
    return {name: int(found[name]) for name in COUNTS}


def isolate(session: Any, proof: Row) -> Row:
    """The answer of the producer about one proof, when it has the agreed form."""
    found = copied(session.study(copied(proof)))
    record, effects, still = (found[key] for key in ("record", "effects", "open"))
    require(record is None or isinstance(record, dict), "The record is no mapping")
    require(effects.keys() <= set(SIDES), "An effect belongs to no revision")
    effects = {side: effects.get(side, {}) for side in SIDES}
    words = {word for row in effects.values() for word in row.values()}
    require(words <= set(CLASSES), "An effect has an unknown class")
    require(all(len(row) == 4 for row in still), "An open obligation has another form")
    # A record beside an open obligation would contradict itself.
    return dict(record=None if still else record, effects=effects, open=still)


def ask(job: tuple[Any, ...]) -> dict[str, Row]:
    """The answers about all proofs of one change. May run in a worker."""
    base, head, inputs, both, role, saved = job
    capture = inputs["settings"]
    rest = inputs | dict(settings=dict.fromkeys(SIDES))  # The proof producers read none.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        todo = tuple(sid for sid in sorted(both) if both[sid][1] is None)
        fresh, lost = attempt(metaclass.ask, (base, head, rest, todo)) if todo else ({}, "")
        if lost:
            fresh = {sid: dict(record=None, open=[["paths", lost]]) for sid in todo}
        claims = {sid: dict(sealed=a, extended=b or fresh[sid]) for sid, (a, b) in both.items()}

        # Both methods often give the same proof, which is then studied once.
        keys: dict[str, dict[str, str]] = {}
        proofs: dict[str, Row] = {}
        for sid in sorted(claims):
            good = {name: claims[sid][name] for name in CLAIMS if accepted(claims[sid][name])}
            keys[sid] = {name: canonical_hash(claim["record"]) for name, claim in good.items()}
            proofs |= {keys[sid][name]: claim["record"] for name, claim in good.items()}
        session, stop = attempt(cross_file_state.Session, base, head, capture)
        modules, counts, found, broken = None, dict.fromkeys(COUNTS, 0), {}, {}
        if not stop:
            modules, stop = attempt(lambda: copied(session.modules()))
        if not stop:
            for key, proof in proofs.items():
                answer, broken[key] = attempt(isolate, session, proof)
                found[key] = answer or nothing(broken[key])
            counts, stop = attempt(counted, session)
        if stop:  # Without a sound session no answer of it counts.
            found = {key: nothing(stop) for key in proofs}
            broken, counts = dict.fromkeys(proofs, stop), dict.fromkeys(COUNTS, 0)
        for key, row in found.items():
            check = None
            if row["record"] is not None:
                given = (base, head, capture, copied(proofs[key]), copied(row["record"]))
                check = confirm(cross_file_check.check, *given)
                if check.startswith(CRASHES):
                    broken[key] = "internal stop of the checker"
            row |= dict(proof=key, check=check, isolated=check == "confirmed")

        screen = resolution.Screen(base, head, capture)
        rows: dict[str, Row] = {}
        for sid, pair in claims.items():
            answers = {}
            for name in CLAIMS:
                key = keys[sid].get(name)
                row = nothing() | dict(proof="", check=None, isolated=False)
                answers[name] = dict(claim=protection.told(pair[name])) | (
                    found[key] if key else row
                )
            crash = next((broken[key] for key in keys[sid].values() if broken[key]), "")
            if "internal" in (answers["sealed"]["claim"], answers["extended"]["claim"]):
                crash = lost or "internal stop of a proof producer"
            # The newer method corrects the older one, so its answer has to be a proof as well.
            alone = "extended" in keys[sid] and not crash
            alone &= all(answers[name]["isolated"] for name in keys[sid])
            rows[sid] = dict(
                role=role[sid],
                tier=next(pair[name]["record"]["tier"] for name in CLAIMS if name in keys[sid]),
                answers=answers,
                isolated=alone,
                obligations=[],
                late=[],
                trust=None,
                crash=crash,
            )
            if role[sid] == "protected":
                resolve(rows[sid], screen, (base, head, capture, saved, sid, pair))
            leaves = role[sid] == "protected" and alone and not rows[sid]["late"]
            rows[sid] |= dict(
                withdrawn=leaves and rows[sid]["trust"] == "confirmed",
                restored=role[sid] == "withdrawn" and not alone,
            )
    status, reason = screen.status()
    settings = dict(status=status, reason=reason)
    return {"": dict(settings=settings, modules=modules, counts=counts), **rows}


def resolve(row: Row, screen: resolution.Screen, evidence: tuple[Any, ...]) -> None:
    """The obligations of milestone 99, and its checker without the rules about other files."""
    *_, saved, sid, claims = evidence
    found, crash = attempt(screen.decide, saved, sid, claims)
    row["obligations"] = [["producer", "open", crash]] if crash else found["obligations"]
    names = [name for name, state, _ in row["obligations"] if state != "settled"]
    row["late"] = [name for name in dict.fromkeys(names) if name not in resolution.STANDING]
    row["crash"] = row["crash"] or crash
    if row["isolated"] and not row["late"]:
        row["trust"] = confirm(protection_check.check, *evidence, quiet=True)
        if row["trust"].startswith(CRASHES):
            row["crash"] = "internal stop of the checker of milestone 99"


def sentence(row: Row) -> str:
    """Why the test moves or stays."""
    if row["late"]:
        rows = [r for r in row["obligations"] if r[1] != "settled"]
        name, _, detail = next(r for r in rows if r[0] == row["late"][0])
        return f"{name}: {detail}"
    if row["isolated"]:
        if row["trust"] not in (None, "confirmed"):
            return f"the checker of milestone 99 does not agree: {row['trust']}"
        return "the other files of the run leave everything alone that the proof reads"
    for found in row["answers"].values():
        if found["check"] not in (None, "confirmed"):
            return f"the checker does not agree: {found['check']}"
        if found["open"]:
            side, path, effect, why = found["open"][0]
            place = " ".join(filter(None, (side, path)))
            return f"{effect} in {place}: {why}" if place else str(why)
    if row["crash"]:
        return str(row["crash"])
    if not row["answers"]["extended"]["proof"]:
        return f"the extended method gives no proof: {row['answers']['extended']['claim']}"
    return "the producer gives neither a record nor a reason"


def returned(order: Iterable[str], parent: list[str], tests: Iterable[str]) -> list[str]:
    """The order with these tests back at their places in the parent order.

    Each one follows the nearest test before it in the parent order that is present.
    """
    found, back = list(order), set(tests)
    require(back <= set(parent), "A test returns that the parent order lacks")
    require(not back & set(found), "A test returns that is still selected")
    for place, sid in enumerate(parent):
        if sid in back:
            here = set(found)
            last = next((s for s in reversed(parent[:place]) if s in here), None)
            found.insert(0 if last is None else found.index(last) + 1, sid)
    return found


def arrange(case: Row, tests: Mapping[str, Row]) -> tuple[Row, list[str]]:
    """The two new orders of one change and the order before the older withdrawals."""
    old, now = case["orders"]["parent"], case["orders"]["combined"]
    absent = set(old) - set(now)
    require(absent == {s for s, r in tests.items() if r["role"] == "withdrawn"}, "Lost withdrawal")
    back = {sid for sid, row in tests.items() if row["restored"]}
    gone = {sid for sid, row in tests.items() if row["withdrawn"]}
    require(not (back | gone) & set(case["direct"]), "An edited test moved")
    require(back <= absent and gone <= set(now), "A test moved that has another role")
    audited = returned(now, old, back)
    isolated = [sid for sid in audited if sid not in gone]
    for order in (audited, isolated):
        require(len(order) == len(set(order)), "An order holds a test twice")
        kept = [sid for sid in order if sid not in back]
        lost = gone if order is isolated else set()
        require(kept == [sid for sid in now if sid not in lost], "Another test moved")
        require(set(order) - set(now) <= set(old), "A test was added")
    return dict(audited=audited, isolated=isolated), returned(now, old, absent)


def predict(
    parent: Mapping[str, Row],
    shipped: Mapping[str, list[str]],
    resolved: Mapping[str, list[str]],
    changes: Mapping[str, Any],
    saved: Mapping[str, Row],
    spread: Callable[..., Iterable[Any]] = map,
) -> tuple[dict[str, Row], dict[str, int]]:
    """Every order of this study. A change without an avoidance proof keeps its order."""
    asked = {cid: known(parent[cid], change.former) for cid, change in changes.items()}

    def jobs() -> Iterable[tuple[Any, ...]]:
        for cid, both in asked.items():
            if both:
                change, role = changes[cid], roles(parent[cid], both)
                yield cid, change.base, change.head, change.inputs, both, role, saved[cid]

    answers = reach.share(spread, ask, jobs())
    cases, counts = {}, Counter(dict.fromkeys(COUNTS, 0))
    for cid, case in sorted(parent.items()):
        rows = dict(answers.get(cid, {}))
        shared = rows.pop("", dict(settings=None, modules=None, counts={}))
        counts.update(shared["counts"])
        proved = case["avoid"].keys() | case["sealed"]["avoid"].keys()
        require(proved <= rows.keys(), f"{cid}: nobody asked about an older proof")
        orders, before = arrange(case, rows)
        rank = {sid: n for n, sid in enumerate(case["orders"]["combined"], 1)}
        place = {sid: n for n, sid in enumerate(before, 1)}
        cases[cid] = dict(
            population=case["population"],
            direct=case["direct"],
            settings=shared["settings"],
            modules=shared["modules"],
            orders=dict(
                shipped=shipped[cid],
                sealed=case["sealed"]["orders"]["combined"],
                metaclass=case["orders"]["combined"],
                resolved=resolved[cid],
                **orders,
            ),
            tests={
                sid: row
                | dict(
                    rank=rank.get(sid),
                    place=place.get(sid),
                    evidence=case["kinds"].get(sid, ""),
                    reason=sentence(row),
                )
                for sid, row in sorted(rows.items())
            },
        )
    return cases, dict(counts)


# Judgment. Finished orders meet the labels.


def join(cases: Mapping[str, Row], frames: Mapping[str, Row], draft: str) -> m.Table:
    rows = {}
    for cid, case in cases.items():
        labels = frames[cid]["labels"][draft]
        rows[cid] = dict(
            family=frames[cid]["family"],
            stratum=frames[cid]["stratum"],
            labels={sid: v for sid, v in sorted(labels.items()) if v != "unclassified"},
            direct=case["direct"],
            orders=case["orders"],
            protected=[sid for sid, row in case["tests"].items() if row["role"] == "protected"],
        )
    return m.validate(dict(version=1, arms=list(ARMS), cases=rows))


def scores(table: m.Table) -> Row:
    moves: Row = {}
    for left, right in PAIRS:
        for pool, cut in product(m.POOLS, m.CUTS):
            found = m.compare(table, left, right, pool, cut)
            row = dict(totals=found["totals"], cases=found["cases"])
            moves.setdefault(f"{left} to {right}", {}).setdefault(pool, {})[cut] = row
    return dict(
        cases=len(table["cases"]),
        totals={
            pool: {cut: {arm: m.totals(table, arm, pool, cut) for arm in ARMS} for cut in m.CUTS}
            for pool in m.POOLS
        },
        moves=moves,
    )


def several(case: Row) -> bool:
    """Whether a revision of the change has a second test module."""
    return any(row["tests"] > 1 for row in (case["modules"] or {}).values())


def effort(cases: Mapping[str, Row], counts: Mapping[str, int]) -> Row:
    """How often this study asked, and how it ended. Counts only, so it repeats exactly."""
    rows = [row for case in cases.values() for row in case["tests"].values()]
    # Two methods with the same proof are one question.
    proofs = {
        (cid, found["proof"]): found
        for cid, case in cases.items()
        for row in case["tests"].values()
        for found in row["answers"].values()
        if found["proof"]
    }
    words = Counter(
        word
        for found in proofs.values()
        for side in found["effects"].values()
        for word in side.values()
    )
    checks = [found["check"] for found in proofs.values() if found["check"] is not None]
    verdicts = [{a["isolated"] for a in row["answers"].values() if a["proof"]} for row in rows]
    return dict(
        changes=sum(bool(case["tests"]) for case in cases.values()),
        multi=sum(several(case) for case in cases.values()),
        tests=len(rows),
        roles={role: sum(row["role"] == role for row in rows) for role in ROLES},
        proofs=len(proofs),
        neighbors=words.total(),
        effects={word: words[word] for word in CLASSES},
        **{name: counts[key] for key, name in COUNTS.items()},
        records=sum(found["record"] is not None for found in proofs.values()),
        checks=len(checks),
        confirmed=checks.count("confirmed"),
        refused=sum(check.startswith("refused: ") for check in checks),
        undecided=sum(check.startswith("undecided: ") for check in checks),
        disagreements=sum(len(found) > 1 for found in verdicts),
        isolated=sum(row["isolated"] for row in rows),
        crashes=sum(bool(row["crash"]) for row in rows),
        withdrawn=sum(row["withdrawn"] for row in rows),
        restored=sum(row["restored"] for row in rows),
    )


def supported(row: Row) -> bool:
    """Whether the saved answers carry the absence of a test, read again from the evidence."""
    good = [found for found in row["answers"].values() if found["claim"] == "avoid"]
    alone = all(found["record"] and found["check"] == "confirmed" for found in good)
    if not alone or row["answers"]["extended"] not in good or row["crash"]:
        return False
    if row["role"] == "withdrawn":
        return True
    still = {name for name, state, _ in row["obligations"] if state != "settled"}
    settled = row["obligations"] and still <= set(resolution.STANDING)
    return bool(row["role"] == "protected" and settled and row["trust"] == "confirmed")


def faults(report: Row, frames: Mapping[str, Row]) -> dict[str, list[str]]:
    """What must be empty before the method can be recommended."""
    lost, unsupported = [], []
    for cid, case in report["cases"].items():
        for sid, row in case["tests"].items():
            if not (row["withdrawn"] or row["role"] == "withdrawn" and not row["restored"]):
                continue
            drafts = {labels.get(sid) for labels in frames[cid]["labels"].values()}
            if drafts != {"unaffected"}:
                lost.append(f"{cid} {sid}")
            if not supported(row):
                unsupported.append(f"{cid} {sid}")
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    budgets = [
        f"{name} {pool} {cut} {cid}"
        for name, part in groups.items()
        for pool, cuts in part.get("moves", {}).get("metaclass to isolated", {}).items()
        for cut, found in cuts.items()
        for cid, row in found["cases"].items()
        if len(row["lost"]) > len(row["gained"])
    ]
    return {"withdrawn, not unaffected": lost, "unsupported": unsupported, "budgets": budgets}


def assemble(cases: Row, counts: Row, frames: Mapping[str, Row], pins: Row) -> Row:
    """Join the labels with finished orders. No order can change from here on."""
    predictions = hashlib.sha256(serialize(cases)).hexdigest()
    found: Row = {}
    second: Row = {}
    multi: Row = {}
    for name in (metaclass.HISTORY, metaclass.VANTAGE):
        part = {cid: case for cid, case in cases.items() if case["population"] == name}
        if part:
            table = join(part, frames, "first")
            parts = metaclass.populations(name, table)
            found |= {group: scores(rows) for group, rows in parts.items()}
            for cid in filter(lambda c: several(cases[c]), part):
                one = join({cid: cases[cid]}, frames, "first")
                multi[cid] = {arm: m.totals(one, arm, "unchanged", "all") for arm in ARMS}
            if name == metaclass.VANTAGE:
                second = scores(join(part, frames, "second"))
    for cid, case in cases.items():
        case["discovered"] = sorted(frames[cid]["labels"]["first"])
    report = dict(
        version=VERSION,
        parents=pins,
        predictions=predictions,
        cases=cases,
        effort=effort(cases, counts),
        populations=found,
        second=second,
        multi=multi,
    )
    return report | dict(faults=faults(report, frames))


# Runs


def replay(
    wanted: set[str] | None = None, *, pool: Executor | None = None, reverse: bool = False
) -> Row:
    def later(step: Callable[..., Any], *given: Any) -> Callable[[], Any]:
        """Load two inputs at the same time when there is a worker."""
        return partial(step, *given) if pool is None else pool.submit(step, *given).result

    before, resolved, pins = parents()
    parent = {c: r for c, r in before["cases"].items() if wanted is None or c in wanted}
    require(not (wanted or set()) - parent.keys(), "Unknown change")
    asked = candidates(before) & parent.keys()
    recent = {cid for cid, case in parent.items() if case["population"] == metaclass.VANTAGE}
    studies = later(protection.older)
    newer = later(metaclass.vantage, recent, reverse)
    past, historical, first = metaclass.history(asked, reverse)
    (saved, shipped), (new, settings, more) = studies(), newer()
    require(saved.keys() == before["cases"].keys(), "The studies know other changes")
    require(first | more == before["parents"], "Milestone 98 has other parents")
    for cid, case in parent.items():
        same = protection.picked(case, saved[cid]) == protection.guarded(case)
        require(same, f"{cid}: another protection")
    changes = {cid: (past | new)[cid] for cid in sorted(past | new, reverse=reverse)}
    spread = map if pool is None else pool.map
    cases, counts = predict(parent, shipped, resolved, changes, saved, spread)
    frames = metaclass.frames(historical) | vantage_run.reviews(settings, ROOT)
    return assemble(cases, counts, frames, pins)


def program() -> Row:
    """Digests of the new files behind a decision and of everything that the method can load."""
    entries = [f"scripts.{name}" for name in (*PARTS, *METHOD)]
    # The evaluators of the older studies are no entry, because a pending release changes them.
    # What they give to this study is bound by the digests of their sealed reports instead.
    files = phase_manifest.closure(ROOT, entries)[0]
    names = sorted(name for name in files if name.startswith("scripts/cross_file_"))
    mixed = sorted(name for name in files if name.startswith("scripts/evaluate_"))
    require(not mixed, f"The method can load {', '.join(mixed)}")
    own = [*names, "scripts/evaluate_cross_file_state.py", f"datasets/{VERSION}/CONTRACT.md"]
    return dict(
        files={n: hashlib.sha256(phase_manifest.content(ROOT, n)).hexdigest() for n in own},
        method=hashlib.sha256(serialize({n: r["sha256"] for n, r in files.items()})).hexdigest(),
    )


def moved(report: Row, key: str) -> dict[str, list[str]]:
    return {
        cid: tests
        for cid, case in report["cases"].items()
        if (tests := [sid for sid, row in case["tests"].items() if row[key]])
    }


def receipt(report: Row, code: Row) -> Row:
    """What stays in the repository, because `reports/` is ignored."""
    kept = (*m.COUNTS, *m.RATES)
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    return dict(
        version=VERSION,
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        predictions=report["predictions"],
        parents=report["parents"],
        program=code,
        effort=report["effort"],
        faults=report["faults"],
        withdrawn=moved(report, "withdrawn"),
        restored=moved(report, "restored"),
        totals={
            name: {
                pool: {arm: {key: row[key] for key in kept} for arm, row in cuts["all"].items()}
                for pool, cuts in part["totals"].items()
            }
            for name, part in groups.items()
            if part
        },
    )


def show(report: Row) -> None:
    for name, part in report["populations"].items():
        for arm in ARMS:
            row = part["totals"]["unchanged"]["all"][arm]
            print(f"{name}, {arm}:", ", ".join(f"{key} {row[key]}" for key in m.COUNTS))
    for cid, case in report["cases"].items():
        for sid, row in case["tests"].items():
            if row["role"] == "withdrawn":
                print("audit:", cid, "returns" if row["restored"] else "stays out", sid, end=" ")
            elif row["role"] == "protected" and not row["late"]:
                print("proof:", cid, "leaves" if row["withdrawn"] else "stays", sid, end=" ")
            else:
                continue
            print(row["reason"])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="compare and write nothing")
    mode.add_argument("--receipt", action="store_true", help="seal the first complete result")
    mode.add_argument("--draft", nargs="*", metavar="ID", help="all changes without an ID")
    parser.add_argument("--seed", choices=("11", "73"), help="hash seed of the run")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    if args.seed and os.environ.get("PYTHONHASHSEED") != args.seed:
        command = [sys.executable, "-m", "scripts.evaluate_cross_file_state"]
        env = os.environ | {"PYTHONHASHSEED": args.seed}
        given = sys.argv[1:] if argv is None else argv
        raise SystemExit(subprocess.run([*command, *given], env=env, check=False).returncode)
    seal, draft, start = DATA / "receipt.json", args.draft is not None, time.perf_counter()
    if not draft:
        fault = (
            "A receipt exists and is never replaced" if args.receipt else "No receipt to compare"
        )
        require(seal.exists() != args.receipt, fault)
    code = program()
    with reach.helpers(args.workers) as pool:
        report = replay(set(args.draft or ()) or None, pool=pool, reverse=args.reverse)
    mixed = program() != code
    require(draft or not mixed, "The program changed while it ran")
    raw = serialize(report)
    if draft:
        DRAFT.write_bytes(raw)
    if not args.verify:
        show(report)
    print("effort:", json.dumps(report["effort"]))
    print("faults:", json.dumps(report["faults"], indent=2))
    require(not report["faults"]["unsupported"], "A withdrawal lacks its evidence")
    if not draft:
        record = receipt(report, code)
        if args.receipt:
            with seal.open("x") as file:
                file.write(json.dumps(record, indent=2, sort_keys=True) + "\n")
        kept = json.loads(seal.read_bytes())
        changed = sorted(k for k in record.keys() | kept.keys() if record.get(k) != kept.get(k))
        require(not changed, f"Cross-file state drift in {', '.join(changed)}")
        if not args.verify:
            OUTPUT.write_bytes(raw)
    peak = [
        resource.getrusage(who).ru_maxrss
        for who in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)
    ]
    unit = 2**20 if sys.platform == "darwin" else 2**10
    # Time and memory differ from run to run, so no report contains them.
    print(
        f"cost: {time.perf_counter() - start:.1f} s with {args.workers} workers,",
        f"peak {peak[0] / unit:.0f} MiB in the main process, {peak[1] / unit:.0f} MiB in a worker",
    )
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED", "random"),
        "reverse" if args.reverse else "forward",
        ("draft of mixed code" if mixed else "draft") if draft else "sealed",
        hashlib.sha256(raw).hexdigest(),
    )


if __name__ == "__main__":
    main()

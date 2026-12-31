"""Withdraw tests with a checked avoidance proof from the authenticated orders and score each arm.

python -m scripts.evaluate_path_closure [--verify | --receipt] [--reverse] [--workers N]
python -m scripts.evaluate_path_closure --cases [ID ...] [--reverse] [--workers N]

Claims, outcomes and orders of all changes are finished before a label joins them.
"""

import argparse
import gc
import hashlib
import json
import os
import warnings
from collections import Counter, defaultdict
from functools import partial
from itertools import chain, product

from codeimpact.discovery import is_test_file
from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    evaluate_meridian,
    operation_arms,
    operation_bypass,
    prism_inputs,
    review_metrics,
)
from scripts import evaluate_operation_reach as reach
from scripts.meridian_inputs import FROZEN
from scripts.operation_contract import CONFLICT
from scripts.operation_harness import worlds
from scripts.operation_record import avoid, digest
from scripts.operation_values import Stop
from scripts.saferunner_metrics import score
from scripts.scope_study import ROOT, checked, serialize
from scripts.semantic_metrics import aggregate
from scripts.transfer_scores import LIMITS, POOLS

VERSION = "path-closure-v1"
DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports/path-closure.json"
DRAFT = ROOT / "reports/path-closure-draft.json"
FACTS = ROOT / "reports/operation_facts.json"
LEVELS = ("meridian", "prism", "horizon", "atlas", "safe-runner", "lifecycle")

ARMS = ("parent", *operation_arms.ARMS)
LATE = ("additions", "combined", "ranking")  # They need the reach claims of milestone 95.
OUTCOMES = tuple(name for name in operation_arms.OUTCOMES if name != "withdrawn")
ROUTES = ("early-exit", "uncalled", "unloaded")
# What becomes of a complete proof, by the outcome of its test. Only a doubt leaves one unproved.
ENDS = dict(
    rejected="refused",
    unproved="cancelled",
    protected="kept",
    settings="kept",
    avoided="withdrawn",
)

CONDITIONS = {
    "losses": "No pick of an earlier order is missing uncapped, unless its label is unaffected.",
    "budgets": "No change has fewer affected picks than an earlier order in any pool at any K.",
    "evidence": "No kept pick has weaker evidence than in an earlier order.",
    "vetoes": "No test that an earlier study withdrew is selected again.",
    "protected": "No protected test is missing.",
    "obligations": "Every withdrawn test has supported and equal runner settings.",
    "checked": "Every withdrawn test has a record that the blind checker accepted.",
    "consistent": "No test has both a reach proof and an avoidance proof.",
    "benefit": "At least one real project gains uncapped.",
    "breadth": "At least two real projects gain uncapped.",
    "assumptions": "No scenario evidence. The parent already contains some, so no arm can pass.",
}
ELSEWHERE = {
    "strict gain": "Needs a prospective case. Every project here is development data.",
    "replication": "Needs two prospective projects.",
    "determinism": "The eight replays run apart from this report.",
    "resources": "The timing and memory trials run apart from this report.",
    "audits": "The regression, browser, comparison and source audits run apart from this report.",
}


# Parents


def earlier(case):
    """Every inherited reason to keep a test, and every test that an earlier study withdrew."""
    held, gone, level = defaultdict(list), set(), case
    for name in LEVELS:
        for study, key in ((name, "decisions"), ("lifecycle", "lifecycle")):
            for sid, row in level.get(key, {}).items():
                if row["action"] == "retain":
                    held[sid].append([study, row["kind"], row["reason"]])
                elif row["action"] in ("remove", "exclude"):
                    gone.add(sid)
        for sid in level.get("vetoes", ()):
            held[sid].append([name, "veto", "withdrawal refused"])
        for reference, sid in level.get("prior_exclusions", ()):
            held[sid].append([name, "prior exclusion", reference])
            gone.add(sid)
        level = level.get("reference") or {}
    require(not level, "Unknown study level")
    return held, gone


def successor(parent):
    """The milestone 95 changes through their receipt, or nothing while there is no receipt."""
    path = reach.DATA / "receipt.json"
    if not path.exists():
        return None, None
    pin = json.loads(path.read_bytes())
    require(pin["parent"] == parent, "The operation reach receipt names another parent")
    report = json.loads(checked(reach.OUTPUT.parent, reach.OUTPUT.name, pin["sha256"]))
    return report["cases"], pin["sha256"]


def attach(cid, change, tests, row):
    """The checked reach claims of one change. Every claim has to fit the inherited order."""
    claims, new, old = row["claims"], set(row["added"]), {*change["order"], *change["direct"]}
    require(row["retained"] == change["order"], f"{cid}: operation reach has another parent order")
    require(new <= tests, f"{cid}: operation reach adds an unknown test")
    require(not new & old, f"{cid}: operation reach adds a selected test")
    require(not new & set(change["gone"]), f"{cid}: an earlier study withdrew an added test")
    fits = all(
        (record["claim"], record["test"]) == ("reach", sid) and record["tier"] in reach.TIERS
        for sid, record in claims.items()
    )
    require(fits and claims.keys() - old == new, f"{cid}: a reach record does not fit its test")
    require(row["mechanism"].keys() == claims.keys(), f"{cid}: a reach claim lacks its mechanism")
    proposed = row["proposed"]
    known = claims.keys() | row["rejected"].keys()
    asked = {sid: found["reason"] for sid, found in row["outcomes"].items()}
    require(asked.keys() <= tests - claims.keys(), f"{cid}: a test has two reach outcomes")
    require(row["rejected"].keys() <= asked.keys(), f"{cid}: a refused reach record is unexplained")
    require(proposed.keys() == known, f"{cid}: a proposed reach record has no answer")
    same = row["mechanism"].items() <= proposed.items()
    require(same, f"{cid}: a reach claim has two mechanisms")
    return dict(
        reach=claims,
        mechanism=row["mechanism"],
        added=sorted(new),
        asked=asked,
        refused=sorted(row["rejected"]),
    )


def lineage(frozen):
    """Authenticate both bases, then split each change into inference input and scoring frame."""
    review_metrics.entire(frozen["cases"], ROOT / "datasets/lifecycle-flow-v1")
    steps, parent = reach.baseline()
    later, second = successor(parent)
    require(later is None or later.keys() == frozen["cases"].keys(), "Operation reach cases differ")
    known = {}
    for cid, case in sorted(frozen["cases"].items()):
        older = {
            name: {s: case["categories"][name][s] for s in case["orders"][name]}
            for name in (*FROZEN, "combined")
        }
        rows = {}
        for version, step in steps.items():
            rows[version] = step["cases"][cid]
            order, kinds = reach.inherited(case, rows)
            older[version] = {s: kinds[s] for s in order}
        held, gone = earlier(case)
        change = dict(
            order=order,
            kinds=older[version],
            direct=case["direct"],
            held={s: held[s] for s in order if s in held},
            gone=sorted(gone),
            changes=sorted({c["symbol"] for c in case["changes"]}),
            reach=None,
        )
        if later is not None:
            change |= attach(cid, change, case["labels"].keys(), later[cid])
        frame = dict(
            repository=case["repository"],
            population=case["population"],
            panel=cid in frozen["fresh"],
            labels=case["labels"],
            references=older,
        )
        known[cid] = dict(change=change, frame=frame)
    return known, dict(runner=parent, reach=second), steps[reach.parent.VERSION]["totals"]


def snapshots(frozen, known, wanted, reverse):
    """Authenticated sources and runner files of every change, or of the wanted ones."""
    found, unavailable = {}, []
    for item, note, extra in reach.captured(wanted):
        cid = item[0]
        require(cid not in found and cid not in unavailable, "Duplicate source")
        if prism_inputs.unavailable(item, note):
            unavailable.append(cid)
            continue
        pair = atlas_inputs.source_identity(item, frozen["cases"][cid], reverse)
        files = dict(base=dict(pair.base.files), head=dict(pair.head.files))
        change, sources = known[cid]["change"], {side: digest(files[side]) for side in files}
        for record, side in product((change["reach"] or {}).values(), files):
            require(record[side]["source"] == sources[side], f"{cid}: reach claims of other files")
        capture = extra.get("capture")
        settings = {side: operation_arms.captured(files[side], capture, side) for side in files}
        found[cid] = (files["base"], files["head"]), change | dict(settings=settings)
    if wanted is None:
        same = sorted(unavailable) == sorted(frozen["unavailable"])
        require(same and found.keys() == known.keys(), "Source drift")
    return found, unavailable


# Inference. Nothing in this part receives a label, a project or a case id.


def examine(job, clear, check):
    """One checked avoidance claim for each given test of a change. May run in a worker."""
    base, head, tests = job
    check, found = check or operation_arms.checkers()["avoid"], {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        try:
            pair = worlds(base, head)
        except Stop as stop:
            return {test: operation_arms.unasked(str(stop)) for test in tests}
    sources = digest(base), digest(head)
    for test in tests:
        path, _, name = test.partition("::")
        if path not in base or path not in head:
            found[test] = operation_arms.unasked("the test file is absent in one revision")
            continue
        claim = found[test] = dict(record=None, open=[])
        try:
            verdict = clear(pair, path, name)
        except operation_arms.DEFECTS as error:  # A defect of the producer is never evidence.
            claim["open"] = [["paths", f"internal {type(error).__name__}"]]
            continue
        claim["open"] = [list(row) for row in verdict.failed.items()]
        if not verdict.failed:
            claim["record"] = avoid(sources, test, verdict)
            answer = operation_arms.confirm(base, head, claim["record"], dict(avoid=check))
            if answer is not None:
                claim["refused"] = str(answer)
    return found


def route(record, changes):
    """How a test misses the change: beside it in an edited function, or without edited code."""
    sides = [record[side] for side in operation_arms.SIDES]
    if any(set(changes) & set(side["entered"]) for side in sides):
        return "early-exit"
    files = {symbol.partition("::")[0] for symbol in changes}
    files = {path for path in files if not is_test_file(path)}
    return "uncalled" if any(files & set(side["loaded"]) for side in sides) else "unloaded"


def conclude(change, answers):
    """Outcomes, facts and arms of one change from the claims of both studies."""
    direct, reached, claims = set(change["direct"]), change["reach"] or {}, {}
    for sid, reason in change.get("asked", {}).items():
        claims[sid] = dict(record=None, open=[["reach", reason]])
    claims |= answers
    for sid, record in reached.items():
        # As in operation_arms.attempt, a failed search cannot rule out a
        # contradictory proof. Keep the failure visible and the original rank.
        if any(why.startswith("internal ") for _, why in answers.get(sid, {}).get("open", ())):
            continue
        claims[sid] = dict(record=record, open=[], mechanism=change["mechanism"][sid])
    # One of two such proofs is wrong, whatever the checkers say. So neither one is used.
    for sid in (*reached, *change.get("refused", ())):
        if answers.get(sid, {}).get("record"):
            claims[sid] = dict(record=None, open=[["paths", CONFLICT]])
    # After a crash of the reach search nobody knows whether there are two.
    for sid, reason in change.get("asked", {}).items():
        if reason.startswith("internal ") and sid in answers:
            claims[sid] = dict(record=None, open=[["reach", reason], *answers[sid]["open"]])
    claims = {sid: claim for sid, claim in claims.items() if sid not in direct}
    inputs = dict(
        tests=sorted(claims.keys() | direct),
        direct=change["direct"],
        parent=change["order"],
        evidence=change["kinds"],
        protected=sorted(change["held"]),
        withdrawn=sorted(claims.keys() & set(change["gone"])),
        settings=change["settings"],
    )
    result = operation_arms.settle(inputs, claims)
    facts, orders, rows = result["facts"], result["orders"], {}
    records = {sid: a["record"] for sid, a in sorted(answers.items()) if a["record"]}
    proposed = {sid: route(record, change["changes"]) for sid, record in records.items()}
    for rank, sid in enumerate(change["order"], 1):
        found, claim = result["outcomes"][sid], claims.get(sid, {})
        row = rows[sid] = dict(
            rank=rank,
            category=change["kinds"][sid],
            outcome=found["outcome"],
            open=claim.get("open", []),
        )
        row |= {key: found[key] for key in ("tier", "holds") if key in found}
        if "refused" in claim:
            row["refused"] = claim["refused"]
        elif found.get("claim") == "avoid":
            row["route"] = proposed[sid]
    facts["mechanism"] |= {sid: rows[sid]["route"] for sid in facts["avoid"]}
    if change["reach"] is None:
        orders |= dict.fromkeys(LATE)
    else:
        require(orders["additions"] == change["order"] + change["added"], "Changed second base")
    return dict(
        direct=change["direct"],
        held=change["held"],
        gone=change["gone"],
        settings=result["settings"],
        rows=rows,
        records=records,
        proposed=proposed,
        orders=dict(parent=change["order"]) | orders,
        facts=facts,
    )


def predict(cases, *, clear=operation_bypass.clear, check=None, spread=map, reverse=False):
    """Everything that is settled before scoring. `spread` maps the changes over workers."""
    order, jobs = sorted(cases, reverse=reverse), []
    for cid in order:
        (base, head), change = cases[cid]
        tests = set(change["order"]) - set(change["direct"])
        jobs.append((base, head, sorted(tests)))  # as in operation_arms.study
    answers = dict(
        zip(order, spread(partial(examine, clear=clear, check=check), jobs), strict=True)
    )
    return {cid: conclude(cases[cid][1], answers[cid]) for cid in sorted(cases)}


# Scores. The labels meet finished orders.


def evidence(case, arm):
    """Category of every pick. Only an arm with reach claims shows them."""
    found = {sid: row["category"] for sid, row in case["rows"].items()}
    if arm in LATE:
        found |= {sid: f"{tier} reach" for sid, tier in case["facts"]["reach"].items()}
    return {sid: found[sid] for sid in case["orders"][arm]}


def populations(frames):
    """The same groups as in milestone 95, and the history without its authored examples."""
    apart = {cid for cid, frame in frames.items() if frame["population"] in reach.AUTHORED}
    groups = {
        "history": frames.keys(),
        "previous_panel": {cid for cid, frame in frames.items() if frame["panel"]},
        "real history": frames.keys() - apart,
        "authored": apart,
    }
    return {name: sorted(ids) for name, ids in groups.items()}


def traffic(case, arm, views):
    """Every id that an arm withdraws, adds or moves, and what enters or leaves each budget."""
    before, after = (
        {sid: rank for rank, sid in enumerate(case["orders"][name], 1)} for name in ("parent", arm)
    )
    slots = {pool: {} for pool in POOLS}
    for pool, cut in product(POOLS, LIMITS[:-1]):
        old, new = (views[pool][cut][name]["picks"] for name in ("parent", arm))
        slots[pool][cut] = dict(
            entered=[s for s in new if s not in old],
            displaced=[s for s in old if s not in new and s in after],
            removed=[s for s in old if s not in after],
        )
    rows, reached = case["rows"], case["facts"]["reach"]
    return dict(
        withdrawn={s: [i, rows[s]["tier"]] for s, i in before.items() if s not in after},
        added={s: [i, reached[s]] for s, i in after.items() if s not in before},
        moved={s: [before[s], i] for s, i in after.items() if before.get(s, i) != i},
        slots=slots,
    )


def blockers(case, sid):
    """Everything that is known to keep this test."""
    row = case["rows"][sid]
    found = ["checker"] if "refused" in row else sorted(name for name, _ in row["open"])
    if case["settings"]["status"] != "supported" or "settings" in dict(row.get("holds", ())):
        found.append("settings")
    if sid in case["held"]:
        found.append("protected")
    return " + ".join(found) or "none"


def account(cases, frames, ids):
    """Every selected test of a population by outcome, first open obligation and blockers."""
    table = dict(outcomes={name: Counter() for name in OUTCOMES}, open={}, blockers={})
    for cid in ids:
        case, labels = cases[cid], frames[cid]["labels"]
        for sid, row in case["rows"].items():
            table["outcomes"][row["outcome"]][labels[sid]] += 1
            if row["outcome"] in ("edited", "reached"):
                continue
            table["blockers"].setdefault(blockers(case, sid), Counter())[labels[sid]] += 1
            if row["open"]:
                table["open"].setdefault(row["open"][0][0], Counter())[labels[sid]] += 1
    return dict(selected=sum(len(cases[cid]["rows"]) for cid in ids)) | table


def hits(order, labels, hidden, cut):
    picks = [sid for sid in order if sid not in hidden]
    return sum(labels[s] == "affected" for s in (picks if cut == "all" else picks[: int(cut)]))


def gate(cases, frames, arm):
    """Every inherited release condition with its counterexamples."""
    found, gains = {name: [] for name in CONDITIONS}, dict(affected=set(), precision=set())
    for cid, case in cases.items():
        frame, order, now = frames[cid], case["orders"][arm], evidence(case, arm)
        labels, hidden = frame["labels"], dict(whole_head=set(), unchanged=set(case["direct"]))
        older = frame["references"] | dict(parent=evidence(case, "parent"))
        distinct = {tuple(picks): name for name, picks in older.items()}
        for sid in sorted(set(chain(*older.values())) - now.keys()):
            if labels[sid] != "unaffected":
                names = [name for name, picks in older.items() if sid in picks]
                found["losses"].append([cid, sid, labels[sid], names[-1]])
        for pool, cut in product(POOLS, LIMITS):
            most, name = max((hits(o, labels, hidden[pool], cut), n) for o, n in distinct.items())
            if (count := hits(order, labels, hidden[pool], cut)) < most:
                found["budgets"].append([cid, pool, cut, name, most, count])
        for (name, picks), sid in product(older.items(), sorted(now)):
            if (old := picks.get(sid)) is None:
                continue
            weak = now[sid] in operation_arms.WEAK and old not in operation_arms.WEAK
            if weak or old == "direct" != now[sid]:
                found["evidence"].append([cid, sid, name, old, now[sid]])
        cut = [sid for sid in case["orders"]["parent"] if sid not in now]
        out = {*case["gone"], *chain(*older.values())}.difference(case["orders"]["parent"])
        found["vetoes"] += [[cid, sid] for sid in sorted(out) if sid in now]
        found["protected"] += [[cid, sid] for sid in cut if sid in case["held"]]
        found["obligations"] += [[cid, sid] for sid in cut if "settings" in blockers(case, sid)]
        found["checked"] += [[cid, sid] for sid in cut if "route" not in case["rows"][sid]]
        found["consistent"] += [
            [cid, sid] for sid, row in case["rows"].items() if ["paths", CONFLICT] in row["open"]
        ]
        if frame["population"] in reach.AUTHORED:
            continue
        old, new = set(case["orders"]["parent"]), set(order)
        lost, won = (Counter(labels[sid] for sid in ids) for ids in (old - new, new - old))
        if won["affected"] > lost["affected"]:
            gains["affected"].add(frame["repository"])
        if lost["unaffected"] > won["unaffected"] and not lost["affected"]:
            gains["precision"].add(frame["repository"])
    projects = gains["affected"] | gains["precision"]
    holds = {name: not rows for name, rows in found.items()}
    holds |= dict(benefit=bool(projects), breadth=len(projects) > 1, assumptions=False)
    shown = {name: sorted(rows) for name, rows in gains.items()}
    found |= dict(benefit=shown, breadth=shown)
    return {
        name: dict(status="pass" if holds[name] else "fail", found=found[name])
        for name in CONDITIONS
    } | {name: dict(status="unavailable", found=[]) for name in ELSEWHERE}


def assemble(cases, frames, parents, unavailable=()):
    """Join the labels with finished orders. No order can change from here on."""
    arms = [arm for arm in ARMS if all(case["orders"][arm] is not None for case in cases.values())]
    matrix, moves, first, restored = {}, {}, {}, {}
    for cid, case in cases.items():
        refused = {sid: row for sid, row in case["rows"].items() if "refused" in row}
        if refused:
            fields = ("rank", "category", "refused")
            restored[cid] = {sid: [row[key] for key in fields] for sid, row in refused.items()}
        data = dict(
            labels=frames[cid]["labels"],
            direct=case["direct"],
            orders={arm: case["orders"][arm] for arm in arms},
            categories={arm: evidence(case, arm) for arm in arms},
        )
        views = matrix[cid] = {
            pool: {cut: {arm: score(data, arm, pool, cut) for arm in arms} for cut in LIMITS}
            for pool in POOLS
        }
        first[cid] = {
            pool: {arm: views[pool]["all"][arm]["first_affected_rank"] for arm in arms}
            for pool in POOLS
        }
        changed = [arm for arm in arms if case["orders"][arm] != case["orders"]["parent"]]
        if changed:
            moves[cid] = {arm: traffic(case, arm, views) for arm in changed}
    groups = populations(frames)
    return dict(
        version=VERSION,
        parents=parents,
        unavailable=sorted(unavailable),
        cases=cases,
        totals={
            name: {
                pool: {
                    cut: {arm: aggregate([matrix[c][pool][cut][arm] for c in ids]) for arm in arms}
                    for cut in LIMITS
                }
                for pool in POOLS
            }
            for name, ids in groups.items()
        },
        accounting={name: account(cases, frames, ids) for name, ids in groups.items()},
        rules=rules(cases, frames),
        moves=moves,
        restored=restored,
        first=first,
        gate={arm: gate(cases, frames, arm) if arm in arms else None for arm in ARMS[1:]},
    )


def rules(cases, frames):
    """How often each route was proved, confirmed and used, and where a confirmed proof stands."""
    count = {name: Counter() for name in ROUTES}
    places = {name: dict(projects=set(), authored=set()) for name in ROUTES}
    for cid, case in cases.items():
        real = frames[cid]["population"] not in reach.AUTHORED
        kind, place = ("projects", frames[cid]["repository"]) if real else ("authored", cid)
        for sid, name in case["proposed"].items():
            end = ENDS[case["rows"][sid]["outcome"]]
            count[name].update(("proposed", end))
            if end in ("kept", "withdrawn"):
                count[name]["accepted"] += 1
                places[name][kind].add(place)
    columns = ("proposed", "accepted", "refused", "cancelled", "kept", "withdrawn")
    return {
        name: {key: row[key] for key in columns}
        | {kind: len(found) for kind, found in places[name].items()}
        for name, row in count.items()
    }


# Files


def facts(report):
    """The shared facts file. Nothing in it depends on a label."""
    return dict(version=1, cases={cid: case["facts"] for cid, case in report["cases"].items()})


def receipt(report):
    require(report["parents"]["reach"], "A receipt needs the milestone 95 order")
    kept = (*reach.COLUMNS[:-1], *reach.RATES)
    return dict(
        version=VERSION,
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        facts=hashlib.sha256(serialize(facts(report))).hexdigest(),
        parents=report["parents"],
        cases=len(report["cases"]),
        unavailable=report["unavailable"],
        withdrawn={
            cid: sorted(arms["cuts"]["withdrawn"])
            for cid, arms in report["moves"].items()
            if "cuts" in arms
        },
        accounting={name: rows["outcomes"] for name, rows in report["accounting"].items()},
        rules=report["rules"],
        gate={
            arm: {name: row["status"] for name, row in rows.items()}
            for arm, rows in report["gate"].items()
        },
        totals={
            name: {
                pool: {arm: {key: row[key] for key in kept} for arm, row in cuts["all"].items()}
                for pool, cuts in pools.items()
            }
            for name, pools in report["totals"].items()
        },
    )


def replay(wanted=None, *, spread=map, reverse=False):
    frozen = evaluate_meridian.load()
    known, parents, published = lineage(frozen)
    gc.freeze()  # Scanning the saved reports again for every change would double the time.
    cases, unavailable = snapshots(frozen, known, wanted, reverse)
    found = predict(cases, spread=spread, reverse=reverse)
    report = assemble(found, {cid: known[cid]["frame"] for cid in found}, parents, unavailable)
    if wanted is None:
        for name, pool, cut in product(("history", "previous_panel"), POOLS, LIMITS):
            same = (
                report["totals"][name][pool][cut]["parent"] == published[name][pool][cut]["after"]
            )
            require(same, f"Parent totals differ at {name} {pool} {cut}")
    return report


def program():
    """Digest of all code that a decision of this study runs."""
    files = [f"scripts/evaluate_{name}.py" for name in ("operation_reach", "path_closure")]
    return reach.code("scripts.operation_arms", files=files)


def show(report):
    """A short account of the run. An internal stop is a defect of the producer or the checker."""
    for name, table in report["accounting"].items():
        print(f"{name}: {table['selected']} selected", json.dumps(table["outcomes"]))
        for arm, row in report["totals"][name]["unchanged"]["all"].items():
            print("  " + arm, {key: row[key] for key in reach.COLUMNS[:-1]})
    for arm, rows in report["gate"].items():
        failed = [name for name, row in (rows or {}).items() if row["status"] == "fail"]
        print(f"gate {arm}:", "unavailable" if rows is None else f"fails {failed}")
    broken = Counter(
        reason
        for case in report["cases"].values()
        for row in case["rows"].values()
        for reason in (*(why for _, why in row["open"]), row.get("refused", ""))
        if reason.startswith(reach.DEFECTS)
    )
    print("internal stops:", json.dumps(broken, sort_keys=True))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="compare and write nothing")
    mode.add_argument("--receipt", action="store_true", help="seal the first complete result")
    mode.add_argument("--cases", nargs="*", metavar="ID", help="draft, for all changes without ID")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args(argv)
    seal, draft = DATA / "receipt.json", args.cases is not None
    if not draft:
        fault = (
            "A receipt exists and is never replaced" if args.receipt else "No receipt to compare"
        )
        require(seal.exists() != args.receipt, fault)
    operation_arms.checkers()
    before = program()
    with reach.helpers(args.workers) as pool:
        report = replay(args.cases or None, spread=pool.map, reverse=args.reverse)
    mixed = program() != before
    require(draft or not mixed, "The program changed while it ran")
    raw = serialize(report)
    if draft:
        DRAFT.write_bytes(raw)
    else:
        record = receipt(report)
        if args.receipt:
            with seal.open("x") as file:
                file.write(json.dumps(record, indent=2, sort_keys=True) + "\n")
        saved = json.loads(seal.read_bytes())
        changed = sorted(k for k in record.keys() | saved.keys() if record.get(k) != saved.get(k))
        require(not changed, f"Path closure drift in {', '.join(changed)}")
        if not args.verify:
            OUTPUT.write_bytes(raw)
            FACTS.write_bytes(serialize(facts(report)))
    if not args.verify:
        show(report)
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED", "random"),
        "reverse" if args.reverse else "forward",
        ("draft of mixed code" if mixed else "draft") if draft else "sealed",
        hashlib.sha256(raw).hexdigest(),
    )


if __name__ == "__main__":
    main()

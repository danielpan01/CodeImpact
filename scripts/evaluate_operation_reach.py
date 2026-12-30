"""Append operation proofs to the milestone 94 orders where producer and checker agree.

python -m scripts.evaluate_operation_reach [--verify | --receipt | --cases [ID ...]] [--proofs]
python -m scripts.evaluate_operation_reach --prove

The proofs, their checks and the new order come from `operation_arms`. A worker sees two snapshots
and test names. Labels are joined to finished orders. `--prove` saves the records of the producer
and `--proofs` checks the saved ones, so a changed checker does not need a new search.
"""

import argparse
import gc
import hashlib
import json
import os
import platform
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import batched
from multiprocessing import get_context
from typing import NamedTuple

from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    atlas_inputs,
    evaluate_meridian,
    horizon_inputs,
    horizon_screen,
    meridian_inputs,
    meridian_screen,
    operation_arms,
    operation_record,
    phase_manifest,
    prism_inputs,
    prism_screen,
    review_metrics,
    semantic_inputs,
)
from scripts import evaluate_constructor_flow as constructor
from scripts import evaluate_fixture_runner as parent
from scripts.operation_contract import KINDS, VERSION
from scripts.saferunner_metrics import score
from scripts.scope_study import ROOT, checked, serialize
from scripts.semantic_metrics import aggregate
from scripts.transfer_scores import LIMITS, POOLS

DATA = ROOT / "datasets" / VERSION
OUTPUT = ROOT / "reports/operation-reach.json"
DRAFT = ROOT / "reports/operation-reach-draft.json"
PROOFS = ROOT / "reports/operation-reach-proofs.json"
PARENT_PIN = "845a31d1ee48857e41d730eaeca2700225db922589bdb447eddfe9dc1ce225f4"
ARMS = ("before", "after")
SIDES = ("base", "head")
TIERS = ("confirmed", "conditional")
FORMS = ("entry", "application", *KINDS)  # Two mechanisms, then the kinds of arrival.
STATES = ("rejected", "unsupported", "exhausted", "unavailable")
ENDS = {state: state for state in STATES} | dict(unproved="unsupported")
ANSWERS = ("malformed:", "disagrees:", "undecided:")
DEFECTS = ("internal ", "undecided: the checker stopped with ")
POPULATIONS = ("history", "previous_panel", "authored")
AUTHORED = {"authored", "derived", "control", "response-control"}
COLUMNS = (
    *("selected", "tp", "fp", "fn", "tn"),
    *("uncertain_selected", "unclassified_selected", "first_affected_rank"),
)
RATES = ("precision", "recall", "f1")
PART = 25  # tests that one worker answers before it takes the next job

# In the order of the parent study. A draft starts at the end, where the short ones are.
STREAMS = (
    horizon_inputs.history,
    *(
        partial(semantic_inputs.screened, s)
        for s in (horizon_screen, prism_screen, meridian_screen)
    ),
)


# Inherited state


def baseline():
    """The pinned parent report after the two reports it extends, and its digest."""
    pin = json.loads(checked(parent.DATA, "receipt.json", PARENT_PIN))
    report = json.loads(checked(parent.OUTPUT.parent, parent.OUTPUT.name, pin["sha256"]))
    logging, older, digest = parent.baseline()
    require(parent.receipt(report) == pin and report["parent"] == digest, "Parent receipt drift")
    steps = {step["version"]: step for step in (older, logging, report)}
    require(len(steps) == 3, "Parent studies repeat")
    return steps, pin["sha256"]


def inherited(case, rows):
    """Order and evidence category of everything the parent study selects."""
    order, kinds = case["orders"]["combined"], case["categories"]["combined"]
    for version, row in rows.items():
        require(row["retained"] == order and not row["withdrawn"], "Detached parent order")
        order = order + sorted(row["claims"])
        kinds = kinds | dict.fromkeys(row["claims"], version)
    return order, kinds


def blind(case):
    """The saved record with every test identifier and no judgment."""
    seen = case | dict(labels=dict.fromkeys(case["labels"])) if "labels" in case else dict(case)
    if "reference" in case:
        seen["reference"] = blind(case["reference"])
    return seen


def withdrawn(case):
    """Tests that a study of any age took out of the order with a saved decision."""
    found = review_metrics.decided(case, "remove", "exclude")
    while case:
        found |= {sid for _, sid in case.get("prior_exclusions", ())}
        case = case.get("reference")
    return found


def captured(wanted):
    """Every captured change, or the wanted ones. Each study authenticates its own."""
    left = None if wanted is None else set(wanted)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for stream in STREAMS if left is None else reversed(STREAMS):
            for entry in stream():
                if left is None:
                    yield entry
                elif entry[0][0] in left:
                    left.remove(entry[0][0])
                    yield entry
                    if not left:
                        return
    require(not left, f"Unknown changes {sorted(left or ())}")


# Inference. Nothing below may know a label, a project or a case name


class Question(NamedTuple):
    base: dict[str, str]
    head: dict[str, str]
    retained: list[str]
    direct: list[str]
    eligible: list[str]
    ineligible: list[str]

    @property
    def tests(self):
        return sorted({*self.retained, *self.eligible} - set(self.direct))

    @property
    def sources(self):
        return {side: operation_record.digest(getattr(self, side)) for side in SIDES}


def prepare(item, case, order, kwargs, reverse):
    """Authenticate one change. Its judgments are compared here and go no further."""
    pair, seen = atlas_inputs.source_identity(item, case, reverse), blind(case)
    old, tests, atlas, args = meridian_inputs.inputs(seen["reference"], kwargs)
    known = set(order) | set(case["direct"])
    eligible = set(constructor.candidates(old, tests, atlas, args, seen)) - known - withdrawn(seen)
    return Question(
        base=dict(pair.base.files),
        head=dict(pair.head.files),
        retained=order,
        direct=case["direct"],
        eligible=sorted(eligible),
        ineligible=sorted(set(tests) - known - eligible),
    )


def unchecked(base, head, record):
    """In place of the checker while proofs are only collected."""
    return None


def search(job):
    """The producer's claim about each test of one job.

    The adapter hears that nothing is selected. Then it tries a reach proof and nothing else, and a
    selected test gets the same question as a new one.
    """
    base, head, tests = job
    unknown = dict(direct=[], parent=[], evidence={}, protected=[], withdrawn=[])
    inputs = dict(tests=tests, settings=dict.fromkeys(SIDES), **unknown)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        return operation_arms.study(base, head, inputs, checks=dict(reach=unchecked))


def review(job, checks):
    """The checker's answer about each record of one job. None accepts."""
    base, head, records = job
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        return {s: operation_arms.confirm(base, head, r, checks) for s, r in records.items()}


def share(spread, work, jobs):
    """Join the answers of all jobs by change. `spread` maps the jobs over workers."""
    owners, found = [], {}

    def unnamed():
        for cid, *job in jobs:
            owners.append(cid)
            yield tuple(job)

    parts = list(spread(work, unnamed()))
    for cid, part in zip(owners, parts, strict=True):
        known = found.setdefault(cid, {})
        require(not known.keys() & part.keys(), "A test has two answers")
        known |= part
    return found


def settle(question, kinds, claims):
    """The decision record of one change. Every asked test has exactly one outcome."""
    fresh = set(question.eligible)
    known = {*question.retained, *question.direct, *question.ineligible}
    require(
        len(fresh) == len(question.eligible) and not fresh & known,
        "A candidate is repeated, selected, edited or excluded",
    )
    require(claims.keys() == set(question.tests), "A test has no answer or was never asked")
    records = {s: claim["record"] for s, claim in sorted(claims.items()) if claim["record"]}
    sources = question.sources
    for sid, record in records.items():
        require(
            (record["version"], record["claim"], record["test"]) == (VERSION, "reach", sid)
            and record["tier"] in TIERS
            and all(record[side]["source"] == sources[side] for side in SIDES),
            "Foreign record for " + sid,
        )
        if "refused" in claims[sid]:
            answer = claims[sid]["refused"]
            typed = isinstance(answer, str) and answer.startswith(ANSWERS)
            require(typed, f"Unknown answer {answer!r} about {sid}")

    order = question.retained
    inputs = dict(
        tests=sorted({*question.tests, *question.direct}),
        direct=question.direct,
        parent=order,
        evidence={sid: kinds[sid] for sid in order},
        protected=[],
        withdrawn=[],
        settings=dict.fromkeys(SIDES),
    )
    found = operation_arms.settle(inputs, claims)
    final, reached = found["orders"]["additions"], found["facts"]["reach"]
    require(final[: len(order)] == order, "Changed parent order")
    return dict(
        retained=order,
        withdrawn=[],
        added=final[len(order) :],
        ineligible=question.ineligible,
        claims={s: r for s, r in records.items() if s in reached},
        mechanism=found["facts"]["mechanism"],
        proposed={s: claims[s]["mechanism"] for s in records},
        rejected={s: r for s, r in records.items() if s not in reached},
        outcomes={
            sid: dict(state=ENDS[row["outcome"]], reason=row["reason"])
            for sid, row in found["outcomes"].items()
            if row["outcome"] not in ("edited", "reached")
        },
        digests={s: canonical_hash(r) for s, r in records.items()},
        sources=sources,
    )


# Judgment. Finished orders meet the labels


def judge(case, order, kinds, row):
    """Score both arms of one change and explain what is still missing."""
    labels, direct, new = case["labels"], set(case["direct"]), row["added"]
    require(
        row["retained"] == order
        and new == sorted(set(new) - set(order) - direct)
        and set(new) <= row["claims"].keys(),
        "Changed parent order",
    )
    data = dict(
        labels=labels,
        direct=case["direct"],
        orders=dict(before=order, after=order + new),
        categories=dict(before=kinds, after=kinds | dict.fromkeys(new, VERSION)),
    )
    matrix = {
        pool: {cut: {arm: score(data, arm, pool, cut) for arm in ARMS} for cut in LIMITS}
        for pool in POOLS
    }
    for cuts in matrix.values():
        for arms in cuts.values():
            prefix = arms["before"]["picks"]
            require(arms["after"]["picks"][: len(prefix)] == prefix, "Prior pick displaced")

    def why(sid):
        if sid in direct:
            return dict(state="edited", reason="A direct edit is not a candidate")
        other = dict(state="ineligible", reason="An earlier study decided this test")
        return row["outcomes"].get(sid, other)

    remaining = {pool: matrix[pool]["all"]["after"]["missed_affected"] for pool in POOLS}
    return dict(
        added={sid: labels[sid] for sid in new},
        disputed={
            s: record["tier"] for s, record in row["claims"].items() if labels[s] == "unaffected"
        },
        remaining=remaining,
        missed={sid: why(sid) for sid in remaining["whole_head"]},
        scores={
            pool: {
                cut: {arm: [view[c] for c in COLUMNS] for arm, view in arms.items()}
                for cut, arms in cuts.items()
            }
            for pool, cuts in matrix.items()
        },
    ), matrix


def groups(cases, fresh):
    """History, the panel, the authored examples and every project."""
    found = dict(
        history=sorted(cases),
        previous_panel=sorted(cases.keys() & set(fresh)),
        authored=sorted(c for c, case in cases.items() if case["population"] in AUTHORED),
    )
    for cid in sorted(cases):
        found.setdefault("project/" + cases[cid]["repository"], []).append(cid)
    return found


def tally(rows):
    """How many candidates and selected tests ended in each state."""
    count = dict(eligible=Counter(), selected=Counter())
    for row in rows:
        picked = set(row["retained"])
        for sid, record in row["claims"].items():
            count["selected" if sid in picked else "eligible"][record["tier"]] += 1
        for sid, outcome in row["outcomes"].items():
            count["selected" if sid in picked else "eligible"][outcome["state"]] += 1
    return {role: {s: n[s] for s in (*TIERS, *STATES)} for role, n in count.items()}


def forms(cases):
    """How often each form of a proof was proposed, accepted and refused, and where it holds."""
    count = {form: Counter() for form in FORMS}
    places = {form: dict(projects=set(), authored=set()) for form in FORMS}
    for cid, case in cases.items():
        real = case["population"] not in AUTHORED
        place = ("projects", case["repository"]) if real else ("authored", cid)
        for sid, record in (case["claims"] | case["rejected"]).items():
            used = {a["kind"] for side in SIDES for a in record[side]["arrivals"]}
            used.add(case["proposed"][sid])
            require(used <= count.keys(), f"{cid} {sid}: unknown form")
            accepted = sid in case["claims"]
            for form in used:
                count[form].update(("proposed", record["tier"] if accepted else "refused"))
                if accepted:
                    places[form][place[0]].add(place[1])
    return {
        form: {name: row[name] for name in ("proposed", *TIERS, "refused")}
        | {name: len(found) for name, found in places[form].items()}
        for form, row in count.items()
    }


def compare(saved, totals):
    """The parent arm has to reproduce every budget and evidence count of the parent study."""
    for name, pools in saved.items():
        for pool in POOLS:
            for cut in LIMITS:
                require(
                    pools[pool][cut]["after"] == totals[name][pool][cut]["before"],
                    f"Parent totals differ at {name} {pool} {cut}",
                )


def code(*modules, files=()):
    """Digest of the interpreter, of all repository files that the modules can load, and of more."""
    found, _ = phase_manifest.closure(ROOT, modules)
    found |= {name: phase_manifest.pin(phase_manifest.content(ROOT, name)) for name in files}
    return canonical_hash(dict(files=found, python=platform.python_version()))


def engine():
    """Everything in this repository that a claim of the producer can depend on."""
    producer = ("scripts.operation_harness", "scripts.operation_record")
    return code(*producer, files=["scripts/operation_arms.py"])


def program():
    """The same for a whole decision, with both checkers."""
    return code("scripts.operation_arms", files=["scripts/evaluate_operation_reach.py"])


class Study:
    """The pinned parents, and what this run has read of the captured changes."""

    def __init__(self):
        self.steps, self.digest = baseline()
        self.frozen = evaluate_meridian.load()
        review_metrics.entire(self.frozen["cases"], ROOT / "datasets/lifecycle-flow-v1")
        gc.freeze()  # Scanning the saved reports again for every change would double the time.
        self.past, self.questions, self.unavailable = {}, {}, []

    def changes(self, wanted, reverse):
        """One question for each authenticated change."""
        for item, note, kwargs in captured(wanted):
            cid = item[0]
            known = cid in self.questions or cid in self.unavailable
            require(not known, "Duplicate source")
            if prism_inputs.unavailable(item, note):
                self.unavailable.append(cid)
                continue
            case = self.frozen["cases"][cid]
            rows = {version: step["cases"][cid] for version, step in self.steps.items()}
            self.past[cid] = inherited(case, rows)
            self.questions[cid] = prepare(item, case, self.past[cid][0], kwargs, reverse)
            yield cid, self.questions[cid]
        if wanted is None:
            prior = self.steps[parent.VERSION]
            missing = sorted(self.unavailable)
            require(
                self.questions.keys() == prior["cases"].keys() == self.frozen["cases"].keys()
                and missing == prior["unavailable"] == sorted(self.frozen["unavailable"]),
                "Source drift",
            )

    def prove(self, wanted, reverse, spread):
        """Every claim of the producer. The search starts while later changes are still read."""
        jobs = (
            (cid, question.base, question.head, list(tests))
            for cid, question in self.changes(wanted, reverse)
            for tests in batched(question.tests, PART)
        )
        return share(spread, search, jobs)

    def reuse(self, saved, wanted, reverse):
        """Saved claims of the same engine, parent and snapshots. `settle` compares the tests."""
        bound = (saved["version"], saved["engine"], saved["parent"])
        require(bound == (VERSION, engine(), self.digest), "Proofs of another engine or parent")
        require(canonical_hash(saved["claims"]) == saved["sha256"], "Altered proofs")
        for cid, question in self.changes(wanted, reverse):
            require(saved["sources"].get(cid) == question.sources, f"{cid}: proofs of other files")
        return {cid: saved["claims"].get(cid, {}) for cid in self.questions}


def prove(*, reverse=False, spread=map):
    """The producer's claims about every change, not checked, with all that they depend on."""
    study, version = Study(), engine()
    claims = study.prove(None, reverse, spread)
    require(engine() == version, "The engine changed while it ran")
    return dict(
        version=VERSION,
        engine=version,
        parent=study.digest,
        sources={cid: question.sources for cid, question in study.questions.items()},
        claims=claims,
        sha256=canonical_hash(claims),
    )


def replay(checks, *, reverse=False, wanted=None, spread=map, saved=None):
    """Ask producer and checker about every change, then join the labels."""
    study, checks = Study(), checks or operation_arms.checkers()
    if saved is None:
        claims = study.prove(wanted, reverse, spread)
    else:
        claims = study.reuse(saved, wanted, reverse)
    questions, frozen, past = study.questions, study.frozen, study.past
    jobs = (
        (cid, questions[cid].base, questions[cid].head, dict(records))
        for cid, found in claims.items()
        for records in batched(((s, c["record"]) for s, c in found.items() if c["record"]), PART)
    )
    for cid, answers in share(spread, partial(review, checks=checks), jobs).items():
        for sid, answer in answers.items():
            if answer is not None:
                claims[cid][sid]["refused"] = answer
    rows = {
        cid: settle(question, past[cid][1], claims.get(cid, {}))
        for cid, question in questions.items()
    }
    predictions = hashlib.sha256(serialize(rows)).hexdigest()

    cases, matrix = {}, {}
    for cid, row in rows.items():
        case = frozen["cases"][cid]
        judged, matrix[cid] = judge(case, *past[cid], row)
        named = dict(repository=case["repository"], population=case["population"])
        cases[cid] = row | named | dict(judged=judged)
    members = groups(cases, frozen["fresh"])
    totals = {
        name: {
            pool: {
                cut: {arm: aggregate([matrix[c][pool][cut][arm] for c in ids]) for arm in ARMS}
                for cut in LIMITS
            }
            for pool in POOLS
        }
        for name, ids in members.items()
    }
    if wanted is None:
        compare(study.steps[parent.VERSION]["totals"], totals)
    found = {cid: case["judged"] for cid, case in cases.items()}
    changes = dict(
        recovered={
            c: [s for s, v in j["added"].items() if v == "affected"] for c, j in found.items()
        },
        unwanted={
            c: {s: v for s, v in j["added"].items() if v != "affected"} for c, j in found.items()
        },
        missed={c: j["missed"] for c, j in found.items()},
        disputed={c: j["disputed"] for c, j in found.items()},
    )
    return dict(
        version=VERSION,
        parent=study.digest,
        predictions=predictions,
        columns=list(COLUMNS),
        cases=cases,
        unavailable=sorted(study.unavailable),
        asked={name: tally([rows[c] for c in members[name]]) for name in POPULATIONS},
        forms=forms(cases),
        changes={name: {c: v for c, v in by.items() if v} for name, by in changes.items()},
        totals=totals,
    )


def receipt(report):
    kept = (*COLUMNS[:-1], *RATES)
    return dict(
        version=VERSION,
        sha256=hashlib.sha256(serialize(report)).hexdigest(),
        parent=report["parent"],
        predictions=report["predictions"],
        cases=len(report["cases"]),
        unavailable=report["unavailable"],
        changes={
            cid: case["judged"]["added"] for cid, case in report["cases"].items() if case["added"]
        },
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


def helpers(workers):
    return ProcessPoolExecutor(workers, mp_context=get_context("spawn"))


def show(report, record):
    """A short account of the run. An internal stop is a defect of the producer or the checker."""
    print(json.dumps(record["changes"], indent=2))
    for name in POPULATIONS:
        for pool in POOLS:
            row = record["totals"][name][pool]
            cells = [f"{key} {row['before'][key]} -> {row['after'][key]}" for key in COLUMNS[:6]]
            print(f"{name} {pool}:", ", ".join(cells))
        print(f"{name} asked:", json.dumps(record["asked"][name]))
    stops = [
        f"{cid} {sid}: {outcome['reason']}"
        for cid, case in report["cases"].items()
        for sid, outcome in case["outcomes"].items()
        if outcome["reason"].startswith(DEFECTS)
    ]
    print("internal stops:", json.dumps(stops, indent=2))
    print("accepted against a draft label:", json.dumps(report["changes"]["disputed"], indent=2))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--verify", action="store_true", help="compare and write nothing")
    mode.add_argument("--receipt", action="store_true", help="seal the first complete result")
    mode.add_argument("--cases", nargs="*", metavar="ID", help="draft, for all changes without ID")
    mode.add_argument("--prove", action="store_true", help="save the producer's records and stop")
    parser.add_argument("--proofs", action="store_true", help="check the saved records")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    if args.proofs and (args.verify or args.prove):
        parser.error("a verification searches for the proofs again")
    if args.prove:
        with helpers(args.workers) as pool:
            raw = serialize(prove(reverse=args.reverse, spread=pool.map))
        PROOFS.write_bytes(raw)
        print(VERSION, "proofs", hashlib.sha256(raw).hexdigest())
        return
    seal, draft = DATA / "receipt.json", args.cases is not None
    if not draft:
        fault = (
            "A receipt exists and is never replaced" if args.receipt else "No receipt to compare"
        )
        require(seal.exists() != args.receipt, fault)
    proofs = json.loads(PROOFS.read_bytes()) if args.proofs else None
    checks, before = operation_arms.checkers(), program()
    with helpers(args.workers) as pool:
        report = replay(
            checks,
            reverse=args.reverse,
            wanted=args.cases or None,
            spread=pool.map,
            saved=proofs,
        )
    mixed = program() != before
    require(draft or not mixed, "The program changed while it ran")
    raw, record = serialize(report), receipt(report)
    if draft:
        DRAFT.write_bytes(raw)
    elif args.receipt:
        OUTPUT.write_bytes(raw)
        with seal.open("x") as file:
            file.write(json.dumps(record, indent=2, sort_keys=True) + "\n")
    else:
        pin = json.loads(seal.read_bytes())
        changed = sorted(k for k in record.keys() | pin.keys() if record.get(k) != pin.get(k))
        require(not changed, f"Operation reach drift in {', '.join(changed)}")
        if not args.verify:
            OUTPUT.write_bytes(raw)
    if not args.verify:
        show(report, record)
    print(
        VERSION,
        os.environ.get("PYTHONHASHSEED", "random"),
        "reverse" if args.reverse else "forward",
        ("draft of mixed code" if mixed else "draft") if draft else "sealed",
        record["sha256"],
    )


if __name__ == "__main__":
    main()

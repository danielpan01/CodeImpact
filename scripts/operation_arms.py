"""Apply the operation method to one pair of snapshots and build the order of every arm.

`study` proposes one proof per test and asks a blind checker about each record. `settle` turns the
answers into typed outcomes and orders. `decide` does both. A label, a case name or a count cannot
be passed in, because an unknown input is refused.
"""

import json
from typing import Any

from scripts.operation_bypass import clear, outcome
from scripts.operation_contract import CONFLICT
from scripts.operation_harness import prove, worlds
from scripts.operation_record import avoid, digest, mechanism, reach
from scripts.operation_values import Stop
from scripts.runner_settings import compare, inventory

VERSION = "operation-arms-v1"
SIDES = ("base", "head")

INPUTS = dict(
    tests="Every test definition to decide about, edited and selected ones included.",
    direct="Tests whose own definition was edited.",
    parent="The inherited order.",
    evidence="The inherited evidence category of each test in that order.",
    protected="Tests that an earlier method decided to keep, whatever a later proof says.",
    withdrawn="Tests that an earlier method took out of the order.",
    settings="For base and head, None or the capture: `texts` by path and the complete `tree`.",
)

OUTCOMES = dict(
    edited="The test itself was edited. Nothing is proved about it.",
    reached="A reach proof holds. The tier is confirmed or conditional.",
    withdrawn="A reach proof holds, but an earlier method took the test out.",
    avoided="An avoidance proof holds and the runner settings are supported and equal.",
    protected="An avoidance proof holds, but an earlier method decided to keep the test.",
    settings="An avoidance proof holds, but the runner settings do not support it.",
    rejected="The blind checker did not confirm the proof.",
    unavailable="A snapshot does not parse or lacks the test file, so nothing was asked.",
    exhausted="A limit ended the first open obligation.",
    unproved="The first open obligation has no proof.",
)

# Each diagnostic arm drops one condition of a guarded cut. Neither one is a candidate.
ARMS = {
    "additions": "The inherited order, then new tests with a reach proof by stable id.",
    "cuts": "The inherited order without tests that are avoided.",
    "combined": "Both changes.",
    "closed-cuts": "As cuts, from proofs that lean on nothing outside the snapshot.",
    "ranking": "The inherited tests by evidence tier, then by inherited position.",
    "uncaptured-cuts": "Diagnostic. As cuts, also where no runner settings were captured.",
    "protected-cuts": "Diagnostic. As cuts, also for protected tests.",
}
TIERS = ("edited", "confirmed reach", "conditional reach", "resolved", "conservative")
WEAK = frozenset(("conservative", "mixed", "unavailable"))
DEFECTS = (ArithmeticError, AssertionError, AttributeError, LookupError, RuntimeError)
DEFECTS = (*DEFECTS, TypeError, ValueError)

Record = dict[str, Any]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def accept(inputs):
    """Refuse anything that is not one of the inference-time facts."""
    need(inputs.keys() == INPUTS.keys(), f"Inputs differ: {sorted(inputs.keys() ^ INPUTS.keys())}")
    for name in ("tests", "direct", "parent", "protected", "withdrawn"):
        ids = inputs[name]
        need(len(ids) == len(set(ids)) and set(ids) <= set(inputs["tests"]), f"Bad {name}")
    parent = set(inputs["parent"])
    need(inputs["evidence"].keys() == parent, "Evidence and inherited order differ")
    need(parent.isdisjoint(inputs["withdrawn"]), "A withdrawn test is in the inherited order")
    settings = inputs["settings"]
    need(settings.keys() == set(SIDES), "Settings need both revisions")
    for given in settings.values():
        need(given is None or given.keys() == {"texts", "tree"}, "Settings need texts and tree")


def captured(files, capture, side):
    """The settings input of one revision. `capture` holds `review_data` and `revisions`, or None.

    A capture keeps every Python file with the sources, so those of the root folder join the texts.
    """
    texts = ((capture or {}).get("review_data") or {}).get(side)
    revision = ((capture or {}).get("revisions") or {}).get(side)
    if texts is None or revision is None:
        return None
    own = {path: text for path, text in files.items() if "/" not in path and path[-3:] == ".py"}
    return dict(texts=dict(sorted({**own, **texts}.items())), tree=revision["receipt"]["tree"])


# Proofs


def checkers():
    """The second implementations. Without both of them no proof may be used."""
    try:
        from scripts import avoid_check, reach_check
    except ImportError as error:
        raise RuntimeError("A blind checker is missing, so no proof can be used") from error
    return dict(reach=reach_check.check, avoid=avoid_check.check)


def confirm(base, head, record, checks):
    """The first disagreement of the checker, or None. It only sees the plain record.

    A crash is a refusal. An error class of the checker itself, such as an exhausted clock, says
    something about the machine and nothing about the record, so it ends the run.
    """
    try:
        return checks[record["claim"]](base, head, json.loads(json.dumps(record)))
    except DEFECTS as error:
        if type(error).__module__.startswith("scripts."):
            raise
        return f"undecided: the checker stopped with {type(error).__name__}"


def attempt(pair, sources, test, selected):
    """Return (record, mechanism, open obligations) of one test from the producer alone.

    Only a selected test can be withdrawn, so no other one gets an avoidance attempt. Two proofs
    contradict each other. Then neither one is used. After a crash of either search nobody knows
    whether there are two, so the other proof is not used.
    """
    path, _, name = test.partition("::")
    still = []

    def ask(obligation, step, *args):
        """One answer. A defect of the producer is an open obligation and never evidence."""
        try:
            return step(*args)
        except DEFECTS as error:
            still.append([obligation, f"internal {type(error).__name__}"])

    proof, why = ask("reach", prove, pair, path, name) or (None, None)
    verdict = ask("paths", clear, pair, path, name) if selected else None
    clean = verdict is not None and not verdict.failed
    if proof is not None and clean:
        still.append(["paths", CONFLICT])
    elif proof is not None and not still:
        if record := ask("reach", reach, sources, test, proof):
            return record, mechanism(proof), []
    elif clean and not still:
        if record := ask("paths", avoid, sources, test, verdict):
            return record, None, []
    else:
        still += map(list, verdict.failed.items() if verdict is not None else ())
        still += [["reach", why]] if why else []
    return None, None, still or [["reach", "no arrival"]]


def unasked(why):
    return dict(record=None, open=[["reach", why]], unavailable=True)


def study(base, head, inputs, tests=None, checks=None):
    """The checked claim of every test that was not edited, or of the given ones.

    The answers are plain JSON and do not depend on each other. A caller may split the tests
    over processes and join the results.
    """
    accept(inputs)
    checks = checks or checkers()
    todo = sorted(set(inputs["tests"]) - set(inputs["direct"]))
    if tests is not None:
        need(set(tests) <= set(todo), "A test to study is edited or unknown")
        todo = sorted(set(tests))
    try:
        pair = worlds(base, head)
    except Stop as stop:
        return {s: unasked(str(stop)) for s in todo}
    sources, selected, found = (digest(base), digest(head)), set(inputs["parent"]), {}
    for test in todo:
        path = test.partition("::")[0]
        if absent := [n for n, files in (("base", base), ("head", head)) if path not in files]:
            found[test] = unasked(f"the test file is not in {' and '.join(absent)}")
            continue
        record, tag, still = attempt(pair, sources, test, test in selected)
        claim = found[test] = dict(record=record, open=still)
        if tag is not None:
            claim["mechanism"] = tag
        if record is not None and (problem := confirm(base, head, record, checks)) is not None:
            claim["refused"] = problem
    return found


# Decisions


def configuration(inputs):
    """Typed runner settings of both revisions, rebuilt from plain data.

    Only the complete tree separates a file that does not exist from one that nobody read.
    """
    given = [inputs["settings"][side] for side in SIDES]
    return compare(*(g and inventory(g["texts"], g["tree"]) for g in given))


def holds(inputs, settings, record):
    """Every reason, apart from the proof itself, that keeps a confirmed claim from acting."""
    test, out = record["test"], []
    if test in inputs["withdrawn"]:
        out.append(["withdrawn", "an earlier method took the test out"])
    if record["claim"] == "reach":
        return out
    if test in inputs["protected"]:
        out.append(["protected", "an earlier method decided to keep the test"])
    if settings.status != "supported":
        out.append(["settings", f"{settings.status}: {settings.reason}"])
    outside = {detail.partition(".")[0] for kind, detail in record["assumptions"]}
    if own := sorted(outside & settings.names):
        out.append(["settings", f"the project may provide {own[0]} itself"])
    return out


def judge(inputs, settings, claim):
    """Typed outcome of one test that was not edited."""
    record = claim["record"]
    if record is None:
        name, reason = claim["open"][0]
        kind = "exhausted" if outcome(reason) == "exhausted" else "unproved"
        kind = "unavailable" if claim.get("unavailable") else kind
        return dict(outcome=kind, obligation=name, reason=reason, open=claim["open"])
    row = dict(claim=record["claim"], tier=record["tier"])
    if "refused" in claim:
        return dict(outcome="rejected", reason=claim["refused"], **row)
    held = holds(inputs, settings, record)
    if held:
        return dict(outcome=held[0][0], reason=held[0][1], holds=held, **row)
    done = "reached" if record["claim"] == "reach" else "avoided"
    return dict(outcome=done, reason=OUTCOMES[done], **row)


def tiers(inputs, reached):
    """Evidence tier of every test that an order can hold."""
    found = {s: TIERS[4] if v in WEAK else TIERS[3] for s, v in inputs["evidence"].items()}
    found |= {s: f"{tier} reach" for s, tier in reached.items()}
    return found | dict.fromkeys(set(inputs["direct"]) & set(inputs["parent"]), TIERS[0])


def names(row):
    """Every condition that keeps this proof from acting, by name."""
    return [name for name, _ in row.get("holds", ())]


def orders(inputs, rows, tier):
    """Every arm. Additions never move an inherited test and ranking never drops one."""
    parent, held = inputs["parent"], {s: names(row) for s, row in rows.items()}
    new = [s for s in sorted(rows) if rows[s]["outcome"] == "reached" and s not in set(parent)]
    cut = {s for s, row in rows.items() if row["outcome"] == "avoided"}
    closed = {s for s in cut if rows[s]["tier"] == "closed"}
    bare = {s for s in rows if held[s] == ["settings"] and rows[s]["reason"].startswith("missing:")}
    kept = {s for s in rows if held[s] == ["protected"]}

    def without(gone):
        return [s for s in parent if s not in gone]

    return {
        "additions": [*parent, *new],
        "cuts": without(cut),
        "combined": [*without(cut), *new],
        "closed-cuts": without(closed),
        "ranking": sorted(parent, key=lambda s: TIERS.index(tier[s])),
        "uncaptured-cuts": without(cut | bare),
        "protected-cuts": without(cut | kept),
    }


def waiting(row):
    """The open obligation that the facts file shows for a claim which cannot act."""
    if "obligation" in row:
        return [row["obligation"], row["reason"]]
    if row["claim"] == "reach":
        return ["reach", row["reason"]]
    if row["outcome"] == "rejected":
        return ["paths", row["reason"]]
    return next(hold for hold in row["holds"] if hold[0] == "settings")


def settle(inputs, claims):
    """Outcomes, usable records and orders from the claims of `study`."""
    accept(inputs)
    direct = set(inputs["direct"])
    need(claims.keys() == set(inputs["tests"]) - direct, "Claims and tests differ")
    claims = dict(sorted(claims.items()))
    settings = configuration(inputs)
    rows = {s: judge(inputs, settings, claim) for s, claim in claims.items()}
    reached = {s: row["tier"] for s, row in rows.items() if row["outcome"] == "reached"}
    # Protection is a list of its own in the facts. It never hides a proof that is complete.
    avoided = {
        s: row["tier"]
        for s, row in rows.items()
        if row["outcome"] == "avoided" or names(row) == ["protected"]
    }
    tier = tiers(inputs, reached)
    edited = dict(outcome="edited", reason=OUTCOMES["edited"])
    return dict(
        version=VERSION,
        settings=dict(status=settings.status, reason=settings.reason),
        outcomes=dict(sorted((rows | {s: edited for s in direct}).items())),
        records=[c["record"] for c in claims.values() if c["record"] and "refused" not in c],
        refused=[
            [c["record"]["claim"], s, c["refused"]] for s, c in claims.items() if "refused" in c
        ],
        facts=dict(
            reach=reached,
            avoid=avoided,
            open={s: waiting(rows[s]) for s in rows if s not in reached and s not in avoided},
            protected=sorted(inputs["protected"]),
            mechanism={s: claims[s]["mechanism"] for s in reached},
        ),
        tiers=tier,
        orders=orders(inputs, rows, tier),
    )


def decide(base, head, inputs, checks=None):
    """Everything the method says about one change. The answer is plain JSON."""
    return settle(inputs, study(base, head, inputs, checks=checks))

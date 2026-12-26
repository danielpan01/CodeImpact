"""Offline fixture-to-controller scenario, deliberately separate from source-only flow."""

import hashlib
from pathlib import Path

from scripts.argument_syntax import DECLINE
from scripts.lifecycle_driver_contract import operation, resolve, step
from scripts.lifecycle_driver_requests import Trace, startup
from scripts.lifecycle_ir import LIMITS, Revision
from scripts.scope_companion import Blocked, check

CONTRACT = "pytest-json-v1"
RECORD = Path(__file__).resolve().parents[1] / "datasets/lifecycle-flow-v1/driver/contract-v1.json"
SHA256 = "d0732d042a1c24ef311aaebccbbbf67a0565d521b5262b95fc758c229601548b"


def authenticated(scenario):
    """Trusted implementation pin, never a digest supplied by the analyzed source."""
    if scenario != CONTRACT:
        return "No authenticated driver scenario. Stop at the nested request."
    try:
        with RECORD.open("rb") as f:
            if hashlib.sha256(f.read(16384)).hexdigest() == SHA256:
                return None
    except OSError:
        pass
    return "Driver contract pin missing or changed. Stop at the nested request."


def reason(exc):
    return str(exc) if isinstance(exc, Blocked) else "Unsupported or incomplete driver syntax"


def retained(message, **fields):
    return dict(action="retain", kind="driver", reason=message, **fields)


def trace(source, sid, controller):
    test, params = source.target(sid)
    attempts = []
    for value in params:
        t = Trace(source, sid, test, value, controller)
        t.run(test)
        attempts.append(t)
    witness = next((t for t in attempts if t.row["status"] == "enabled"), None)
    return witness, [t.row for t in attempts]


def proof(controller, witness, rows, index, edit):
    assignment = controller.assignments[index]
    detail = (
        "Before insertion, reach the next unchanged assignment"
        if edit == "boundary"
        else f"Reach {edit} assignment to {assignment.targets[0].attr}"
    )
    terminal = step("operation", controller.target, assignment, detail)
    steps = [*witness.steps, *controller.prefix, terminal]
    check(
        len(steps) <= LIMITS["steps"] and all(len(s["detail"]) <= 240 for s in steps),
        "Driver certificate limit",
    )
    marker = witness.source.marker
    return dict(
        target=controller.target,
        steps=steps,
        role="controller",
        phase="configure",
        route=witness.route,
        rows=rows,
        edit=edit,
        pytester=[witness.source.conf, marker.lineno, marker.end_lineno],
        **witness.facts,
    )


def inspect(pair, report, supplemental, *, scenario=CONTRACT):
    """Propose additions only when both new controllers reach the same edited definition."""
    if not all("pytest11" in snap.files.get("setup.py", "") for snap in (pair.base, pair.head)):
        return {}
    picked = {r.symbol for r in report.recommendations}
    tests = sorted(
        n.id
        for n in report.nodes
        if n.kind == "test"
        and n.id not in picked
        and n.id not in report.changed
        and n.id not in report.removed
    )
    if not tests or len(tests) > LIMITS["paths"]:
        return {}
    block = authenticated(scenario)
    try:
        revisions = [Revision(pair.base), Revision(pair.head)]
        sides = ["base", "head"]
        controllers = [
            resolve(rev, supplemental[side]) for rev, side in zip(revisions, sides, strict=True)
        ]
        index, edits = operation(*controllers)
        target = controllers[0].target
        check(
            target in report.changed
            and any(c.symbol == target and c.status == "modified" for c in report.changes),
            "No edited controller constructor",
        )
        sources = [startup(rev, c.path) for rev, c in zip(revisions, controllers, strict=True)]
    except DECLINE as exc:
        return {sid: retained(reason(exc)) for sid in tests}
    results = {}
    for sid in tests:
        try:
            outcomes = [trace(s, sid, c) for s, c in zip(sources, controllers, strict=True)]
            requests = {s: v[1] for s, v in zip(sides, outcomes, strict=True)}
            if any(not witness for witness, _ in outcomes):
                results[sid] = retained(
                    "Reporter disabled or all observed requests skipped.", requests=requests
                )
            elif block:
                results[sid] = retained(block, requests=requests)
            else:
                before, after = (
                    proof(c, t, rows, index, e)
                    for c, (t, rows), e in zip(controllers, outcomes, edits, strict=True)
                )
                results[sid] = dict(
                    action="add",
                    kind="driver",
                    contract=CONTRACT,
                    reason="Conditional pytest controller reaches the edited constructor.",
                    before=before,
                    after=after,
                )
        except DECLINE as exc:
            results[sid] = retained(reason(exc))
    return results

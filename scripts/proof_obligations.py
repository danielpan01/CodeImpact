"""Source reconstruction of two earlier lifecycle holds. No case identity or labels."""

import json
import warnings

from codeimpact.analyzer import analyze
from codeimpact.discovery import is_test_file
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash, require
from scripts import (
    lifecycle_flow,
    operation_arms,
    operation_targets,
    proof_obligations_check,
    protection_resolution,
)
from scripts.lifecycle_ir import Revision

VERSION = "proof-obligations-v1"
UNMATCHED = "Unmatched executable change"
EXHAUSTED = "Target limit reached."
SIDES = ("base", "head")


def origin(levels, test):
    """A second hold forbids replacement, even if its text looks similar."""
    rows = protection_resolution.protections(levels, test)
    require(len(rows) == 1, "No unique lifecycle decision")
    study, kind, reason, *_ = rows[0]
    require(
        (study, kind) == ("lifecycle", "dependencies") and reason in (UNMATCHED, EXHAUSTED),
        "An independent protection remains",
    )
    return reason


def sites(marks):
    """Pairs of source-backed operation marks. Ancestor scopes are accounted for below."""
    found = set()
    for group in (marks.nodes, marks.after, marks.gaps):
        for mark in group.values():
            if isinstance(mark, operation_targets.Mark) and mark.kind in ("operation", "gap"):
                found.add((mark.symbol, mark.kind, mark.span))
    return [[symbol, kind, list(span)] for symbol, kind, span in sorted(found)]


def location(node):
    return [node.lineno, node.col_offset, node.end_lineno, node.end_col_offset]


def recover(base, head, test, reason):
    pair = AnalysisRequest(base=dict(files=base), head=dict(files=head))
    report = analyze(pair)
    (caller,) = [x for x in report.recommendations if x.symbol == test]
    require(
        caller.reason == "Conservative module/import dependency"
        and caller.path_revision == "both"
        and test not in report.changed
        and not report.removed,
        "No bilateral fallback",
    )
    changes = [c for c in report.changes if c.status == "modified" and not is_test_file(c.path)]
    functions = {node.id for node in report.nodes if node.kind == "function"}
    targets = sorted(c.symbol for c in changes if c.symbol in functions)
    require(targets and len(changes) <= 16, "Missing production target or competing limit")
    if reason == UNMATCHED:
        first, *rest = (lifecycle_flow.prove(pair, test, target) for target in targets)
        require(
            first["reason"] == reason and all(r["action"] == "retain" for r in [first, *rest]),
            "Different lifecycle stop",
        )
    require((len(targets) > 4) == (reason == EXHAUSTED), "Wrong stopping point")
    record = dict(
        reason=reason,
        targets=targets,
        first=None if reason == EXHAUSTED else targets[0],
        path=caller.evidence_path,
        edges=caller.evidence_edges,
    )
    for side, marks in zip(SIDES, operation_targets.align(base, head), strict=True):
        revision = Revision(getattr(pair, side))
        record[side] = dict(
            test=location(revision.definition(test)),
            definitions={t: location(revision.definition(t)) for t in targets},
            operations=sites(marks),
        )
    return record


def propose(base, head, inputs, test, levels, claims, isolation):
    operation_arms.accept(inputs)
    require(
        test in inputs["protected"]
        and test in inputs["parent"]
        and test not in inputs["direct"]
        and inputs["evidence"][test] == "conservative",
        "Protected conservative pick required",
    )
    require(
        isolation["role"] == "protected"
        and isolation["isolated"] is True
        and not isolation["withdrawn"]
        and not isolation["restored"]
        and not isolation["crash"],
        "Missing cross-file isolation",
    )
    reason = origin(levels, test)
    settings = inputs["settings"]
    screen = protection_resolution.Screen(base, head, settings)
    facts = screen.decide(levels, test, claims)
    require(
        not any(
            name not in ("protection reasons", "provenance", "other test modules")
            and state != "settled"
            for name, state, _ in facts["obligations"]
        ),
        "Independent runner or proof obligation",
    )
    require(claims["sealed"] == claims["extended"], "Conflicting proofs")
    proof = claims["sealed"]["record"]
    require(proof["test"] == test and proof["claim"] == "avoid", "No avoidance")
    require(
        not screen.twins([proof]) and not screen.unproved(test, [proof]),
        "Uncovered startup or competing module",
    )
    loaded = {p for side in SIDES for p in proof[side]["loaded"]}
    require(
        not any(x.rule == "binding" and x.path in loaded for x in screen.found(test)),
        "Unverified loaded binding",
    )
    restored = recover(base, head, test, reason)
    return dict(
        version=VERSION,
        test=test,
        source=canonical_hash([base, head, settings]),
        protections=canonical_hash(levels),
        proof=canonical_hash(proof),
        isolation=canonical_hash(isolation),
        origin=restored,
        runner=screen.origin(test),
    )


def resolve(base, head, inputs, test, levels, claims, isolation):
    """One fail-closed transaction. No producer or checker failure can authorize a cut."""
    args = base, head, inputs, test, levels, claims, isolation
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            evidence = propose(*args)
            given = json.loads(json.dumps(evidence))
            answer = proof_obligations_check.verify(*args, given)
            require(
                type(answer) is str and answer == canonical_hash(evidence), "Missing confirmation"
            )
        return dict(withdrawn=True, reason="reconstructed", record=evidence, confirmation=answer)
    except Exception as error:
        reason = (
            str(error)[:160]
            if type(error)
            in (ValueError, proof_obligations_check.guard.Open, proof_obligations_check.guard.Wrong)
            else type(error).__name__
        )
        return dict(withdrawn=False, reason=reason)

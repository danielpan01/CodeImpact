"""Only checked delivery adds membership. All other new evidence is descriptive."""

import warnings

from scripts import (
    operation_arms,
    relay_delivery,
    relay_delivery_check,
    relay_identity_check,
    relay_receiver,
    relay_receiver_check,
)
from scripts.operation_record import digest
from scripts.relay_identity import Catalog


def eligible(case, inputs):
    incumbent = set(case["orders"]["combined"])
    forbidden = set(inputs["withdrawn"]) | set(case["vetos"]) | set(inputs["direct"])
    # An absent parent pick may be an earlier subtraction, even without
    # a more recent isolation row.
    forbidden.update(inputs["parent"])
    return sorted(set(inputs["tests"]).intersection(case["discovered"]) - forbidden - incumbent)


def orders(case, inputs, proofs):
    before = case["orders"]["combined"]
    allowed = eligible(case, inputs)
    extra = sorted(proofs)
    if not all(
        s in allowed and proofs[s]["test"] == s and proofs[s]["adapter"] in ("django", "pyramid")
        for s in extra
    ):
        raise ValueError("Invalid request evidence")
    django = before + [s for s in extra if proofs[s]["adapter"] == "django"]
    pyramid = before + [s for s in extra if proofs[s]["adapter"] == "pyramid"]
    return dict(
        shipped=case["orders"]["shipped"],
        isolated=case["orders"]["isolated"],
        compass=before,
        identity=before,
        shared=before,
        django=django,
        pyramid=pyramid,
        delivery=before + extra,
        receiver=before,
        optimized=before,
        combined=before + extra,
        without_identity=before + extra,
        without_delivery=before,
        without_django=pyramid,
        without_pyramid=django,
        without_receiver=before + extra,
        without_optimization=before + extra,
    )


def evidence(base, head, case, claims, targets=None):
    """Strict attribution is an overlay. A failed audit retains all inherited reasons."""
    sites = {}
    tests = {s.partition("::")[0] for s in case["discovered"]}
    options = dict(test_files=tests, direct=case["direct"])
    catalog = None
    for sid in sorted(case["reach"]):
        claim = claims.get(sid, {})
        record = claim.get("record")
        status = "insufficient"
        if (
            record
            and record.get("claim") == "reach"
            and record.get("test") == sid
            and not claim.get("open")
            and "refused" not in claim
        ):
            if catalog is None:
                catalog = Catalog(base, head, **options)
            result = catalog.describe(record, targets)
            if relay_identity_check.verify(base, head, record, targets, result, **options):
                sites[sid] = dict(verified=True, record=result)
                continue
            status = "ambiguous"
        sites[sid] = dict(verified=False, record=dict(finding=status, proof=digest(record)))
    return sites


def infer(base, head, inputs, case, claims, *, target=None):
    """Apply to authenticated decisions without a project identifier or a judgment."""
    missing = eligible(case, inputs)
    failures = {}
    settings = inputs["settings"]
    proofs = relay_delivery.study(base, head, missing, settings=settings, failures=failures)
    if any(not relay_delivery_check.verify(base, head, settings, p) for p in proofs.values()):
        raise ValueError("Request verification disagreement")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        diagnostics = relay_receiver.study(base, head, case["discovered"])
        if not relay_receiver_check.verify(base, head, case["discovered"], diagnostics):
            raise ValueError("Receiver verification disagreement")
        identities = evidence(base, head, case, claims, target)
    # Avoidance is inherited exclusively from authenticated, guarded decisions.
    avoided = {}
    for sid, veto in case["vetos"].items():
        if veto["accepted"] is True:
            entry = claims.get(sid, {})
            rec = entry.get("record")
            if (
                veto["record"]
                and not veto["reason"]
                and sid not in case["orders"]["combined"]
                and sid not in case["reach"]
                and rec
                and rec.get("claim") == "avoid"
                and rec.get("test") == sid
                and "refused" not in entry
                and not entry["open"]
                and operation_arms.confirm(base, head, rec, operation_arms.checkers()) is None
            ):
                avoided[sid] = dict(
                    finding="verified avoidance", proof=digest(rec), guard=digest(veto["record"])
                )
    return dict(
        prior=case,
        orders=orders(case, inputs, proofs),
        delivery=proofs,
        refusals=failures,
        receiver=diagnostics,
        identities=identities,
        avoidance=avoided,
        withdrawn=sorted(inputs["withdrawn"]),
        sources=[digest(base), digest(head)],
    )

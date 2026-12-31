"""Compose signed parent decisions with explicit vetoes and append-only entry proofs."""

from codeimpact.real_evaluate import canonical_hash, require
from scripts import compass_entry, isolation_guard, isolation_guard_check


def prefer(order, direct, kinds, reach):
    """Diagnostic only. No direct edit or resolved position can be displaced."""

    def movable(sid):
        return sid not in direct and kinds.get(sid) == "conservative"

    available = [sid for sid in order if movable(sid)]
    it = iter(
        sorted(available, key=lambda s: {"confirmed": 0, "conditional": 1}.get(reach.get(s), 2))
    )
    return [next(it) if movable(s) else s for s in order]


def permits(result, original):
    """Require an affirmative independent guard and corroborate any deferred store."""
    try:
        if (
            set(result) != {"record", "reason", "accepted"}
            or result["accepted"] is not True
            or result["reason"] != ""
        ):
            return False
        reports = original["answers"]
        if original["isolated"] is not True or not reports:
            return False
        for side in ("base", "head"):
            deferred = result["record"][side]["deferred"]
            for answer in reports.values():
                if answer["isolated"] is not True or answer["check"] != "confirmed":
                    return False
                neighbors = answer["record"][side]["neighbors"]
                for path, _line, _attr in deferred:
                    matches = [n for n in neighbors if n["path"] == path]
                    if len(matches) != 1 or matches[0]["effect"] not in {"unrelated", "restored"}:
                        return False
        return True
    except (LookupError, ValueError, TypeError):
        return False


def compose(change, prior, parent, proposal):
    """No judgment, change identity, repository name or expected selection is an input."""
    inputs = change.inputs
    before = parent["orders"]["isolated"]
    entire = prior["orders"]["additions"]
    require([s for s in entire if s in set(before)] == before, "Detached parent")
    require([s for s in before if s in set(proposal)] == proposal, "Detached proposal")
    gone = set(entire) - set(proposal)
    require(
        not gone.intersection(inputs["direct"]) and not gone.intersection(prior["reach"]),
        "Protected path",
    )
    decisions = {}
    for sid in sorted(gone):
        try:
            result = isolation_guard.review(change.base, change.head, inputs["settings"], sid)
            accept = permits(result, parent["tests"][sid])
            if accept:
                proof = result["record"]
                expected = canonical_hash(proof)
                key = isolation_guard_check.confirm(
                    change.base, change.head, inputs["settings"], sid, proof
                )
                accept = type(key) is str and key == expected == canonical_hash(proof)
            decisions[sid] = dict(
                accepted=accept,
                record=result["record"] if accept else None,
                reason="" if accept else result.get("reason") or "unproved sibling effects",
            )
        except Exception as exc:
            decisions[sid] = dict(accepted=False, record=None, reason=type(exc).__name__)
    stops = {}
    additions = compass_entry.study(change.base, change.head, inputs, failures=stops)
    proofs = {
        s: p
        for s, p in additions.items()
        if s not in entire and s not in inputs["withdrawn"] and s not in inputs["direct"]
    }
    approved = {s for s, r in decisions.items() if r["accepted"]}
    safe = [s for s in entire if s not in approved]
    guard = [s for s in entire if s in before or s not in approved]
    added = sorted(proofs)
    direct = sorted(inputs["direct"])
    verified = prior["reach"]
    kinds = prior["kinds"]
    orders = dict(
        shipped=parent["orders"]["shipped"],
        metaclass=prior["orders"]["combined"],
        isolated=before,
        obligations=proposal,
        guard=guard,
        source=safe,
        fixture=before + [s for s in added if proofs[s]["route"] == "fixture"],
        factory=before + [s for s in added if proofs[s]["route"] == "factory"],
        entry=before + added,
        combined=safe + added,
        priority=prefer(before, direct, kinds, verified),
        ranked=prefer(
            safe + added,
            direct,
            kinds | dict.fromkeys(added, "conservative"),
            verified | dict.fromkeys(added, "conditional"),
        ),
    )
    return dict(
        orders=orders,
        direct=direct,
        kinds=kinds,
        reach=verified,
        proofs=proofs,
        vetos=decisions,
        stops=stops,
    )

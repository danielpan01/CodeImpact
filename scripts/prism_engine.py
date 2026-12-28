"""Label-free candidate layered over a frozen, separately authenticated projection."""

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_engine, prism_cut, prism_effects, prism_events, prism_reach
from scripts.atlas_core import DECLINE

KINDS = ("prefix", "session", "table", "script", "console", "closed-call")
OPTIONS = ("safe", *KINDS, "reach", "cuts", "source", "combined")
CONDITIONAL = frozenset({"session", "table", "script", "console"})


def ancestry(pair, old, tests, atlas, extra, revisions, cold):
    # A malformed envelope may fail even in a frozen Context constructor.
    try:
        return horizon_engine.infer(
            pair, old, tests, atlas, extra=extra, revisions=revisions, cold=cold
        )
    except DECLINE:
        if revisions is None and extra is None:
            raise
        return horizon_engine.infer(pair, old, tests, atlas, cold=cold)


def _admissible(pair, sid, row, captured):
    proof = prism_effects.premise(pair, sid, row)
    if row["action"] == "remove" or row["kind"] == "driver":
        require(captured(), "Absent runner")
    return proof


def infer(pair, old, tests, atlas, *, extra=None, revisions=None, cold=False, previous=None):
    """No access to judgments. Historical order is an input, never a proof of a new edge."""
    require(not prism_events.layout(pair), "Unavailable module layout")
    h = previous or ancestry(pair, old, tests, atlas, extra, revisions, cold)
    checked = None

    def captured():
        nonlocal checked
        if cold or checked is None:
            checked = prism_effects.runner(pair, extra, revisions)
        return checked

    vetoes = {}
    safety = {}
    proposals = {}
    unsupported = {}
    limit = None
    graphs = {}
    for sid, row in sorted(h["decisions"].items()):
        if row["action"] == "restore":
            continue
        try:
            safety[sid] = _admissible(pair, sid, row, captured)
        except DECLINE as exc:
            vetoes[sid] = dict(
                action="restore" if row["action"] == "remove" else "decline",
                reason=str(exc)[:200] or "Unknown premise",
            )
    for sid in sorted(h["audits"].keys() - h["decisions"].keys()):
        try:
            captured()
        except DECLINE:
            vetoes[sid] = dict(
                action="restore", reason="Unverified runner for prior package exclusion"
            )
    blocked = (
        set(old.veto)
        | set(atlas["invalid"])
        | set(h["decisions"])
        | set(h["audits"])
        | set(atlas["decisions"])
    )
    selected = set(h["orders"]["combined"])
    if len(tests) <= 128 and len(pair.head.files) <= 32 and 0 < len(old.changes) <= 24:
        args = dict(extra=extra, revisions=revisions, cold=cold)
        candidates = prism_reach.infer(pair, old, tests, selected | blocked, **args)
        eligible = {
            sid
            for sid in selected - blocked
            if sid in old.order
            and sid not in old.proof
            and old.evidence.get(sid) in {"resolved", "conservative"}
            and old.witnesses[sid]["path_revision"] == "both"
        }
        candidates.update(
            prism_cut.infer(pair, old, tests, eligible, unsupported=unsupported, **args)
        )
        pending = set(tests) - blocked - selected
        if pending:
            if len(pending) > 64 or len(pending) * len(old.changes) > 512:
                why = "Prefix search exceeds the test or cross product limit"
            elif any(
                len(v.files) > 32
                or not any(p.endswith("/__init__.py") for p in v.files)
                or any(p.endswith("conftest.py") for p in v.files)
                for v in (pair.base, pair.head)
            ):
                why = "Requires bounded packages without unmodeled conftest setup"
            else:
                why = "No bilateral statement prefix or supported process launch"
            for sid in sorted(pending - candidates.keys()):
                unsupported.setdefault(sid, why)
        for sid in sorted(eligible - candidates.keys()):
            unsupported.setdefault(
                sid,
                "No runner inventory"
                if not (extra and revisions)
                else "Outside the verified provider and companion edit grammar",
            )
        for sid, row in sorted(candidates.items()):
            try:
                if row["kind"] in {"script", "console", "closed-call"}:
                    captured()
                if row["action"] == "remove":
                    graphs[sid] = horizon_engine.closure(old, sid)
                proposals[sid] = row
            except DECLINE as exc:
                vetoes[sid] = dict(
                    action="retain", reason=str(exc)[:200] or "Insufficient evidence"
                )
    elif old.changes:
        limit = "Successor bound exceeded (128 tests, 32 files, 24 changed symbols)"
    orders = {}
    categories = {}
    for arm in OPTIONS:
        src = "source" if arm == "source" else "combined"
        order = list(h["orders"][src])
        kinds = h["categories"][src].copy()
        for sid, veto in sorted(vetoes.items()):
            if veto["action"] == "decline" and sid in kinds:
                del kinds[sid]
                order.remove(sid)
            if veto["action"] == "restore" and sid not in kinds:
                starts = set(old.order[: old.order.index(sid)])
                order.insert(sum(s in starts for s in order), sid)
                kinds[sid] = old.evidence[sid]
        for sid, row in proposals.items():
            if not (
                arm == "combined"
                or arm == "source"
                and not row["assumptions"]
                or arm == row["kind"]
                or arm == ("cuts" if row["action"] == "remove" else "reach")
            ):
                continue
            if row["action"] == "remove":
                order.remove(sid)
                del kinds[sid]
            else:
                order.append(sid)
                kinds[sid] = row["kind"]
        orders[arm] = order
        categories[arm] = kinds
    return dict(
        orders=orders,
        categories=categories,
        decisions=proposals,
        unsupported=unsupported,
        limit=limit,
        vetoes=vetoes,
        safety=safety,
        graphs=graphs,
        identities=horizon_engine.identities(
            pair,
            extra if isinstance(extra, dict) else None,
            revisions if isinstance(revisions, dict) else None,
        )
        if safety or proposals or graphs or h["audits"]
        else {},
    )


def verify(
    pair, old, tests, atlas, result, *, extra=None, revisions=None, cold=False, previous=None
):
    """Verification must pass before any result is measured or exported."""
    from scripts.prism_verify import examine

    try:
        h = previous or ancestry(pair, old, tests, atlas, extra, revisions, True)
        examine(pair, old, tests, atlas, h, result, extra=extra, revisions=revisions, cold=cold)
        # Completeness and diagnostics only. The checker above establishes the claims.
        fresh = infer(
            pair, old, tests, atlas, extra=extra, revisions=revisions, cold=True, previous=h
        )
        require(
            canonical_hash(result) == canonical_hash(fresh), "Changed or missing candidate record"
        )
    except DECLINE as exc:
        raise ValueError(f"Prism evidence: {exc}") from exc

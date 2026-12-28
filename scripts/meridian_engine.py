"""Bounded offline overlays. This boundary handles only dependency facts, never labels."""

from codeimpact.real_evaluate import canonical_hash, require
from scripts import horizon_engine, meridian_cut, meridian_ownership, meridian_reach, prism_engine
from scripts.atlas_core import DECLINE
from scripts.meridian_contract import OPTIONS


def ancestors(pair, old, tests, atlas, previous, prism, extra, revisions, cold):
    h = previous or prism_engine.ancestry(pair, old, tests, atlas, extra, revisions, cold)
    p = prism or prism_engine.infer(
        pair, old, tests, atlas, previous=h, extra=extra, revisions=revisions, cold=cold
    )
    return h, p


def project(p, old, vetoes, rows):
    orders = {}
    categories = {}
    for arm in OPTIONS:
        base = "source" if arm == "source" else "combined"
        order = list(p["orders"][base])
        kinds = p["categories"][base].copy()
        for sid, record in sorted(vetoes.items()):
            if record["action"] == "restore" and sid not in kinds:
                earlier = set(old.order[: old.order.index(sid)])
                order.insert(sum(s in earlier for s in order), sid)
                kinds[sid] = old.evidence[sid]
            elif record["action"] == "decline" and sid in kinds:
                order.remove(sid)
                del kinds[sid]
        for sid, claim in sorted(rows.items()):
            cut = claim["action"] == "remove"
            if not (
                arm in ("combined", "ranking")
                or arm == "source"
                and not claim["assumptions"]
                or arm == "cuts"
                and cut
                or arm == "assumptions"
                and not cut
                or arm == "ordinary"
                and not cut
                and not claim["assumptions"]
            ):
                continue
            if cut and sid in kinds:
                order.remove(sid)
                del kinds[sid]
            elif not cut:
                order.append(sid)
                kinds[sid] = claim["kind"]
        if arm == "ranking":
            # Counterfactual only. Never change existing relative ranks in combined.
            order.sort(key=lambda s: 0 if kinds[s] == "direct" else 1 if s in rows else 2)
        orders[arm] = order
        categories[arm] = kinds
    return dict(orders=orders, categories=categories)


def infer(
    pair, old, tests, atlas, *, extra=None, revisions=None, cold=False, previous=None, prism=None
):
    h, p = ancestors(pair, old, tests, atlas, previous, prism, extra, revisions, cold)
    safety, vetoes = meridian_ownership.audit(pair, old, atlas, h, p, cold, revisions)
    blocked = (
        set(old.veto)
        | set(atlas["invalid"])
        | atlas["decisions"].keys()
        | h["decisions"].keys()
        | h["audits"].keys()
        | p["vetoes"].keys()
        | p["decisions"].keys()
    )
    selected = set(p["orders"]["combined"])
    rows = {}
    graphs = {}
    stops = {}
    limit = None
    if (
        len(tests) > 128
        or max(len(pair.base.files), len(pair.head.files)) > 32
        or len(old.changes) > 24
    ):
        limit = "Outside bounded search (128 tests, 32 files, 24 changes)"
    elif old.changes:
        todo = set(tests) - blocked - selected - set(old.order) - {c["symbol"] for c in old.changes}
        removable = {
            s
            for s in selected - blocked
            if s in old.order
            and s not in old.proof
            and old.evidence[s] in {"resolved", "conservative"}
            and old.witnesses[s]["path_revision"] == "both"
        }
        args = dict(extra=extra, revisions=revisions, cold=cold, unsupported=stops)
        if todo and len(todo) <= 64 and len(todo) * len(old.changes) <= 512:
            rows.update(meridian_reach.infer(pair, old, tests, todo, **args))
        for sid in sorted(todo - rows.keys()):
            stops.setdefault(
                sid,
                "No supported bilateral operation prefix"
                if len(todo) <= 64 and len(todo) * len(old.changes) <= 512
                else "Call expansion limit",
            )
        for sid, row in meridian_cut.infer(pair, old, tests, removable, **args).items():
            try:
                graphs[sid] = horizon_engine.closure(old, sid)
                rows[sid] = row
            except DECLINE:
                stops[sid] = "Incomplete or one-sided graph"
        for sid in sorted(removable - rows.keys()):
            stops.setdefault(sid, "No closed two-sided guard and runner proof")
    return dict(
        **project(p, old, vetoes, rows),
        safety=safety,
        vetoes=vetoes,
        decisions=rows,
        graphs=graphs,
        unsupported=stops,
        limit=limit,
        identities=horizon_engine.identities(pair, extra, revisions) if safety or rows else {},
    )


def verify(
    pair,
    old,
    tests,
    atlas,
    result,
    *,
    extra=None,
    revisions=None,
    cold=False,
    previous=None,
    prism=None,
):
    from scripts import meridian_verify

    try:
        h, p = ancestors(pair, old, tests, atlas, previous, prism, extra, revisions, True)
        meridian_verify.examine(
            pair, old, tests, atlas, p, result, previous=h, extra=extra, revisions=revisions
        )
        # Completeness check after independent consumption, never evidence.
        replay = infer(
            pair,
            old,
            tests,
            atlas,
            previous=h,
            prism=p,
            extra=extra,
            revisions=revisions,
            cold=True,
        )
        require(canonical_hash(result) == canonical_hash(replay), "Missing decision or diagnostic")
    except DECLINE as exc:
        raise ValueError(f"Meridian evidence: {exc}") from exc

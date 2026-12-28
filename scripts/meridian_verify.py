"""Rebuild each claimed edge and decision from its revision, without producer state."""

from codeimpact.real_evaluate import canonical_hash, require
from scripts import meridian_recheck, prism_verify
from scripts.atlas_core import DECLINE, Context, check_sites
from scripts.lifecycle_inventory import alternatives
from scripts.meridian_contract import OPTIONS


def _row(pair, old, sid, entry, extra, revisions):
    ctx = Context(pair)
    ctx.begin()
    prism_verify._terminal(ctx, old, entry)
    check_sites(ctx, sid, entry | {"action": "exclude"} if entry["action"] == "remove" else entry)
    if entry["action"] == "add":
        from scripts import meridian_reach_check

        require(entry["kind"] == "scoped-call" and sid not in old.order, "Unsupported addition")
        meridian_reach_check.verify(pair, old, sid, entry, extra=extra, revisions=revisions)
        return
    from scripts import meridian_cut_check

    require(
        entry["action"] == "remove"
        and entry["kind"] == "guard-dominance"
        and not entry["assumptions"]
        and sid in old.order
        and sid not in old.proof
        and old.evidence[sid] in {"resolved", "conservative"}
        and old.witnesses[sid]["path_revision"] == "both",
        "Protected path",
    )
    meridian_cut_check.verify(pair, old, sid, entry, extra=extra, revisions=revisions)


def _projections(tests, old, p, result, restore, decline):
    claims = result["decisions"]
    cuts = {s for s in claims if claims[s]["action"] == "remove"}
    additions = claims.keys() - cuts
    direct = {s for s in additions if not claims[s]["assumptions"]}
    changes = {
        "safe": (set(), set()),
        "source": (direct, cuts),
        "ordinary": (direct, set()),
        "assumptions": (additions, set()),
        "combined": (additions, cuts),
        "ranking": (additions, cuts),
        "cuts": (set(), cuts),
    }
    require(
        changes.keys() == set(OPTIONS) == result["orders"].keys() == result["categories"].keys(),
        "Invalid projections",
    )
    for arm, (add, remove) in changes.items():
        parent = "source" if arm == "source" else "combined"
        initial = p["orders"][parent]
        expected = [s for s in initial if s not in decline]
        old_rank = {s: i for i, s in enumerate(old.order)}
        for s in sorted(restore - set(initial)):
            position = sum(1 for a in expected if old_rank.get(a, len(old.order)) < old_rank[s])
            expected.insert(position, s)
        expected = [s for s in expected if s not in remove] + sorted(add)
        categories = {
            s: claims[s]["kind"]
            if s in add
            else old.evidence[s]
            if s in restore
            else p["categories"][parent][s]
            for s in expected
        }
        if arm == "ranking":
            first = [s for s in expected if categories[s] == "direct"]
            expected = (
                first + sorted(add) + [s for s in expected if s not in add and s not in first]
            )
        require(
            result["orders"][arm] == expected
            and result["categories"][arm] == categories
            and len(expected) == len(categories)
            and set(expected) <= set(tests),
            "Unsupported membership, order or evidence",
        )


def examine(pair, old, tests, atlas, prism, result, *, previous, extra=None, revisions=None):
    try:
        require(
            set(result)
            == {
                "orders",
                "categories",
                "decisions",
                "graphs",
                "identities",
                "limit",
                "safety",
                "vetoes",
                "unsupported",
            },
            "Unexpected output",
        )
        prism_verify.examine(
            pair, old, tests, atlas, previous, prism, extra=extra, revisions=revisions, cold=True
        )
        # Verify Atlas' dormant-provider claim before relying on binding sites
        # to delimit reachable file operations. Keep revisions and indexes private.
        from scripts.atlas_verifier import validate

        for sid in sorted(
            previous["audits"].keys() - previous["decisions"].keys() - prism["vetoes"].keys()
        ):
            ctx = Context(pair, extra, revisions)
            ctx.begin()
            claim = atlas["decisions"][sid]
            check_sites(ctx, sid, claim)
            validate(ctx, sid, claim, old)
        veto = meridian_recheck.validate(pair, old, atlas, previous, prism, result, revisions)
        rows = result["decisions"]
        receipt = {}
        if rows or result["safety"]:
            for k in ("base", "head"):
                receipt[k] = canonical_hash(
                    [k, getattr(pair, k).files, (extra or {}).get(k), (revisions or {}).get(k)]
                )
        require(receipt == result["identities"], "Mismatched source receipt")
        forbidden = (
            set(old.veto)
            | set(atlas["invalid"])
            | set(atlas["decisions"])
            | set(previous["decisions"])
            | set(previous["audits"])
            | set(prism["decisions"])
            | set(prism["vetoes"])
        )
        require(
            set(rows) <= set(tests) - forbidden
            and not rows.keys() & {c["symbol"] for c in old.changes},
            "Overwritten protection",
        )
        graphs = {}
        for sid, row in sorted(rows.items()):
            require(
                (sid in prism["orders"]["combined"]) == (row["action"] == "remove"),
                "Not an independent decision",
            )
            _row(pair, old, sid, row, extra, revisions)
            if row["action"] == "remove":
                graph = alternatives(dict(edges=old.edges, changes=old.changes), [sid])[sid]
                require(
                    all(not side.pop("incomplete") for side in graph.values()),
                    "Incomplete traversal",
                )
                graphs[sid] = graph
        require(result["graphs"] == graphs, "Competing dependency mismatch")
        require(
            set(result["unsupported"]) <= set(tests) - rows.keys()
            and all(
                type(reason) is str and 0 < len(reason) <= 256
                for reason in result["unsupported"].values()
            ),
            "Invalid stop",
        )
        restore = {s for s, v in veto.items() if v["action"] == "restore"}
        _projections(tests, old, prism, result, restore, veto.keys() - restore)
    except DECLINE as exc:
        raise ValueError(f"Independent check failed: {exc}") from exc

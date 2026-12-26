"""Read-only evidence projections over independently checked offline receipts."""

from scripts import lifecycle_metrics as m


def review_view(case, arm, sid):
    """Expose the pre-slice header veto without rewriting frozen metrics.

    A prior suppression can fail the successor's eager annotation check.
    In that case even an isolated arm includes the original fallback, and
    its actual successor witness must agree with both historical records.
    """
    row = case["lifecycle"].get(sid)
    prior = case["prior"]
    if (
        arm in m.SUCCESSORS
        and sid in case["orders"][arm]
        and sid not in prior["witnesses"]
        and (not row or row["action"] != "add")
    ):
        proof = case["witnesses"].get(sid)
        if (
            not row
            or row["action"] != "retain"
            or row["kind"] != "fields"
            or sid in case["direct"]
            or not proof
            or proof["symbol"] != sid
            or proof["kind"] != "conservative"
            or proof["path_revision"] != "both"
            or proof != prior["withheld"].get(sid)
            or proof != prior["receiver_witnesses"].get(sid)
            or not proof["evidence_edges"]
            or any(
                key not in case["edges"] or case["edges"][key] != prior["receiver_edges"].get(key)
                for key in proof["evidence_edges"]
            )
        ):
            raise ValueError("Unverified fallback restoration")
        return proof, None, row, case["edges"]
    return m.view(case, arm, sid)


def reference_view(cid, case, arm, sid):
    """Show archived paths only when this reference actually recorded one."""
    from scripts import export_semantic_comparison as archive

    old = case["prior"]
    if arm == "semantic":
        active = old["witnesses"].get(sid)
        withheld = old["withheld"].get(sid) or old["receiver_withheld"].get(sid)
        note = old["semantic"].get(sid) or old["receivers"].get(sid)
        return active, withheld, note, old["receiver_edges"] if withheld else old["edges"]
    if arm == "receivers":
        return (
            old["receiver_witnesses"].get(sid),
            old["receiver_withheld"].get(sid),
            old["receivers"].get(sid),
            old["receiver_edges"],
        )
    _, data = archive.historical(cid, old, arm)
    if data is None:
        return None, None, None, {}
    return (
        data["witnesses"].get(sid),
        data.get("withheld", {}).get(sid),
        archive.decision(data, sid, None),
        data["edges"],
    )

"""Offline operation witnesses for a source-bound response and a changed retry action."""

from codeimpact.arguments import Uncertain
from codeimpact.real_evaluate import canonical_hash
from codeimpact.real_evaluate import require as check
from scripts.http_response_flow import Dispatch
from scripts.http_response_scope import Scope, driver
from scripts.http_response_validation import check_paths
from scripts.postponed_imports import Unsupported, require

DECLINE = (
    Unsupported,
    Uncertain,
    SyntaxError,
    ValueError,
    TypeError,
    AttributeError,
    LookupError,
    ArithmeticError,
    RecursionError,
    StopIteration,
)


def _queries(snapshot, ids, metadata, *, verified=None):
    if not ids or len(ids) > 64 or not isinstance(metadata, dict):
        return {}
    try:
        # Identical bytes from the other side of this pair were checked just
        # above. Only a successful, nonempty first query can supply them.
        if verified is None or metadata.get("uv.lock") != verified:
            driver(metadata)
        scope = Scope(snapshot.files)
    except DECLINE:
        return {}
    results = {}
    for sid in sorted(ids):
        try:
            query = Dispatch(scope, sid)
            results[sid] = query.trace(), query
        except DECLINE:
            continue
    return results


def traces(snapshot, ids, metadata):
    """Diagnostic outcomes can exist even if the reached operation never changed."""
    return {sid: row for sid, (row, _) in _queries(snapshot, ids, metadata).items()}


def changed(a, b, edits):
    return (
        a
        and b
        and a["path"] == b["path"]
        and a["path"][-1] in edits
        and a["syntax"] != b["syntax"]
        and a["reached"] != b["reached"]
    )


def witness(site):
    return {k: site[k] for k in ("path", "hops")}


def bilateral(left, right, edits):
    (before, a), (after, b) = left, right
    require("raise" not in {before["outcome"], after["outcome"]})
    setup = None
    for target in sorted(edits & a.setups.keys() & b.setups.keys()):
        first, second = a.setups[target], b.setups[target]
        if first[-1]["path"][0] == a.sid and changed(first[-1], second[-1], edits):
            setup = first[-1], second[-1]
            break
    if changed(a.delay, b.delay, edits):
        name, evidence = "delay", (a.delay, b.delay)
    elif changed(a.decision, b.decision, edits):
        name, evidence = "decision", (a.decision, b.decision)
    else:
        require(setup and before["outcome"] == after["outcome"])
        name, evidence = ("bypass" if before["outcome"] == "bypass" else "setup"), setup
    for i, row in enumerate((before, after)):
        require(evidence[i]["path"][0] == a.sid and len(evidence[i]["path"]) > 1)
        if setup:
            row["operations"]["setup"] = setup[i]["site"]
            row["setup"] = witness(setup[i])
        row["outcome"] = name
        row.update(witness(evidence[i]))
    return dict(before=before, after=after)


def prove(pair, report, metadata):
    if not isinstance(metadata, dict) or not metadata.get("base") or not metadata.get("head"):
        return {}
    edits = set(report.changed)
    ids = [n.id for n in report.nodes if n.kind == "test" and n.id not in edits]
    first = _queries(pair.base, ids, metadata["base"])
    if not first:
        return {}
    second = _queries(pair.head, first, metadata["head"], verified=metadata["base"]["uv.lock"])
    proofs = {}
    for sid, candidate in second.items():
        try:
            proofs[sid] = bilateral(first[sid], candidate, edits)
        except Unsupported:
            continue
    return proofs


def validate(pair, report, metadata, proofs):
    replay = prove(pair, report, metadata)
    check(canonical_hash(replay) == canonical_hash(proofs), "Response evidence drift")
    check_paths(pair, report, proofs)

"""Check a bilateral runner record against the verified parent's original identities."""

import base64
import re

from codeimpact.real_evaluate import blob_hash, canonical_hash, require
from scripts import prism_guard
from scripts.atlas_core import DECLINE
from scripts.evaluate_fixed_budget import SampleRevision


def _headers(raw, tree, parents, message):
    """Reconstruct byte ranges from the expected prefix and the exact message suffix."""
    prefix = [("tree", tree), *(("parent", p) for p in parents)]
    require(len(set(parents)) == len(parents) <= 16, "Invalid parent list")
    events = []
    start = 0
    for name, oid in prefix:
        field = f"{name} {oid}\n".encode()
        require(raw.startswith(field, start), "Unverified tree or parent prefix")
        end = start + len(field)
        events.append([name, start, end - 1])
        start = end
    suffix = b"\n\n" + message.encode()
    require(raw.endswith(suffix) and b"\0" not in raw, "Unsupported message")
    end = len(raw) - len(suffix)
    header = raw[start:end]
    require(b"\r" not in header, "Invalid header separator")
    meta = re.fullmatch(
        rb"(author [^<>\n]+ <[^<>\n]*> [0-9]+ [+-][0-9]{4})\n"
        rb"(committer [^<>\n]+ <[^<>\n]*> [0-9]+ [+-][0-9]{4})"
        rb"(?:\n(gpgsig [^\n]+(?:\n [^\n]*)*))?",
        header,
    )
    require(meta is not None, "Unsupported commit header sequence")
    for i, name in enumerate(("author", "committer", "gpgsig"), 1):
        if meta[i] is not None:
            events.append([name, start + meta.start(i), start + meta.end(i)])
    return events + [["message", end + 2, len(raw)]]


def _inputs(files, extra, entries):
    """Start from required source and supplemental bytes, then account for every config."""
    remaining = set(files) | set(extra)
    inputs = []
    for entry in entries:
        path = entry["path"]
        name = path.rsplit("/", 1)[-1]
        require(name not in {".pytest.toml", "pytest.toml"}, "Unsupported runner configuration")
        if name in {"pytest.ini", ".pytest.ini", "setup.cfg", "tox.ini", "pyproject.toml"}:
            role = "config"
        elif name.endswith(".py"):
            role = "hook" if name == "conftest.py" else "python"
        elif path in extra:
            role = "supplement"
        else:
            continue
        remaining.remove(path)
        data = files if role in {"hook", "python"} else extra
        raw = data[path].encode()
        inputs.append([path, role, blob_hash(raw), len(raw)])
    require(not remaining, "Detached runner inputs")
    return sorted(inputs)


def _rebuild(pair, pins, extra, revisions):
    require(isinstance(pins, dict) and pins.keys() == {"base", "head"}, "Missing parent pins")
    require(
        isinstance(extra, dict)
        and isinstance(revisions, dict)
        and all(isinstance(extra.get(side), dict) for side in pins),
        "Missing runner inventory",
    )
    # Verify the actual object graph even when a matching digest came from a frozen decision.
    prism_guard.runner(pair, extra, revisions)
    expected = {}
    for side in ("base", "head"):
        record = revisions[side]
        files = getattr(pair, side).files
        data = extra[side]
        identity = canonical_hash([side, files, data, record])
        require(identity == pins[side], side + " identity mismatch")
        receipt = record["receipt"]
        parsed = SampleRevision.model_validate(receipt)
        require(
            canonical_hash(parsed.model_dump(exclude_unset=True)) == canonical_hash(receipt),
            "Unexpected receipt field",
        )
        raw = base64.b64decode(record["raw_commit_base64"], validate=True)
        require(base64.b64encode(raw).decode() == record["raw_commit_base64"], "Invalid encoding")
        parents = [p["sha"] for p in receipt["commit"]["parents"]]
        tree = receipt["tree"]["sha"]
        expected[side] = dict(
            identity=identity,
            commit=blob_hash(raw, "commit"),
            tree=tree,
            parents=parents,
            headers=_headers(raw, tree, parents, receipt["commit"]["message"]),
            inputs=_inputs(files, data, receipt["tree"]["tree"]),
        )
    require(expected["head"]["parents"][0] == expected["base"]["commit"], "Wrong first parent")
    return expected


def _links(pair, pins, evidence, extra, revisions):
    expected = _rebuild(pair, pins, extra, revisions)
    digest = canonical_hash(expected)
    require(
        isinstance(evidence, dict)
        and evidence.keys() == {"sides", "links"}
        and isinstance(evidence["links"], dict)
        and canonical_hash(evidence["sides"]) == digest,
        "Missing or altered runner evidence",
    )
    return digest, evidence["links"]


def project(pair, old, prior, claims, pins, evidence, *, extra, revisions):
    """Restrict a verified projection. Derive obligations from orders, never from proposed links."""
    order = list(prior["order"])
    kinds = prior["categories"].copy()
    inherited = set(old.order)
    changed = inherited ^ set(order)
    require(
        len(order) == len(kinds)
        and set(order) == kinds.keys()
        and set(old.order) == old.evidence.keys()
        and len(inherited) == len(old.order)
        and [s for s in order if s in inherited] == [s for s in old.order if s in kinds]
        and all(kinds[s] == old.evidence[s] for s in inherited & kinds.keys())
        and claims.keys() <= changed,
        "Unrelated claim or unverified parent order",
    )
    checks = {}
    try:
        digest, links = _links(pair, pins, evidence, extra, revisions)
        require(links.keys() <= changed, "Unrelated runner link")
        failure = None
    except DECLINE as exc:
        failure = str(exc) or "Unsupported runner inputs"
    for sid in sorted(changed):
        cut = sid in inherited
        reason = failure
        if not reason:
            try:
                row = claims[sid]
                require(
                    (
                        row["action"] in {"exclude", "remove"}
                        if cut
                        else row["action"] == "add" and row["kind"] == kinds[sid]
                    )
                    and links.get(sid) == canonical_hash([sid, row, digest]),
                    "Missing or detached claim link",
                )
            except DECLINE:
                reason = "Missing or detached claim link"
        action = "keep"
        if reason and cut:
            action = "restore"
            earlier = set(old.order[: old.order.index(sid)])
            order.insert(max((i + 1 for i, s in enumerate(order) if s in earlier), default=0), sid)
            kinds[sid] = old.evidence[sid]
        elif reason:
            action = "withhold"
            order.remove(sid)
            del kinds[sid]
        checks[sid] = dict(action=action, reason=reason or "verified")
    return dict(order=order, categories=kinds, checks=checks)

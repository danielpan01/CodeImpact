"""Build local runner evidence from a source pair without access to the parent pins."""

import base64
import re
from pathlib import PurePosixPath

from codeimpact.real_evaluate import canonical_hash, require
from scripts import prism_effects
from scripts.atlas_core import DECLINE, SIDES
from scripts.evaluate_fixed_budget import SampleRevision
from scripts.safeconfig_policy import ORDER


def _headers(raw, commit):
    """Consume the supported Git headers in order, keeping byte offsets, never author text."""
    header, message = raw.split(b"\n\n", 1)
    require(b"\r" not in header and b"\0" not in raw, "Unsupported commit text")
    lines = iter(header.split(b"\n"))
    events = []
    offset = 0

    def record(key, line):
        nonlocal offset
        events.append([key, offset, offset + len(line)])
        offset += len(line) + 1

    line = next(lines)
    require(line == b"tree " + commit.tree.sha.encode(), "Tree header")
    record("tree", line)
    parents = []
    line = next(lines)
    while line.startswith(b"parent "):
        parents.append(line[7:].decode())
        record("parent", line)
        line = next(lines)
    require(
        parents == [p.sha for p in commit.parents] and len(set(parents)) == len(parents) <= 16,
        "Parent sequence",
    )
    for key in ("author", "committer"):
        if key == "committer":
            line = next(lines)
        require(
            line.startswith(key.encode() + b" ")
            and re.fullmatch(rb"[^<>\n]+ <[^<>]*> [0-9]+ [+-][0-9]{4}", line.partition(b" ")[2]),
            "Commit metadata",
        )
        record(key, line)
    tail = list(lines)
    if tail:
        require(
            tail[0].startswith(b"gpgsig ")
            and len(tail[0]) > 7
            and all(t.startswith(b" ") for t in tail[1:]),
            "Unknown commit header",
        )
        record("gpgsig", b"\n".join(tail))
    require(message.decode() == commit.message, "Unbound message")
    events.append(["message", offset + 1, len(raw)])
    return events


def _side(side, files, data, record):
    capture = SampleRevision.model_validate(record["receipt"])
    require(capture.model_dump(exclude_unset=True) == record["receipt"], "Unknown fields")
    encoded = record["raw_commit_base64"]
    raw = base64.b64decode(encoded, validate=True)
    require(base64.b64encode(raw).decode() == encoded, "Noncanonical capture")
    commit = capture.commit
    inputs = []
    for entry in capture.tree.tree:
        path = entry.path
        name = PurePosixPath(path).name
        require(name not in {"pytest.toml", ".pytest.toml"}, "Unsupported configuration")
        if path in files:
            role = "hook" if name == "conftest.py" else "python"
        elif path in data:
            role = "config" if name in ORDER else "supplement"
        else:
            continue
        inputs.append([path, role, entry.sha, entry.size])
    return dict(
        identity=canonical_hash([side, files, data, record]),
        commit=commit.sha,
        tree=capture.tree.sha,
        parents=[p.sha for p in commit.parents],
        headers=_headers(raw, commit),
        inputs=sorted(inputs),
    )


def propose(pair, claims, *, extra, revisions):
    """The same pair supports every claim. Bind each test separately to both sides."""
    try:
        prism_effects.runner(pair, extra, revisions)
        sides = {
            side: _side(side, getattr(pair, side).files, extra[side], revisions[side])
            for side, _ in SIDES
        }
        identity = canonical_hash(sides)
        links = {sid: canonical_hash([sid, claims[sid], identity]) for sid in sorted(claims)}
        return dict(sides=sides, links=links)
    except DECLINE:
        return None

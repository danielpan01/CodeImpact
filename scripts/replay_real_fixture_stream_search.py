"""Reproduce the fixture-stream exclusion ledger from local bare Git mirrors."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from scripts.replay_subprocess_search import file_entries
from scripts.search_fixture_receivers import git, objects

DATA = Path(__file__).resolve().parents[1] / "datasets/real-fixture-stream-v1"
PIN = "ef310f41c93a2a29e0aa54dde11ecf93b5022d4b5627b0ad441d1a46dbd3dd19"
# Leads for manual review, including custom file-like objects and historical Python 2 sources.
STREAM = re.compile(
    rb"\b(?:StringIO|BytesIO|TextIO\w*|BinaryIO|BufferedReader|memoryview|"
    rb"SpooledTemporaryFile|TemporaryFile|NamedTemporaryFile|MockFile|FakeFile|mock_open|"
    rb"def\s+(?:read|readline|__iter__|\w*(?:stream|buffer)\w*)\s*\()",
    re.I,
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def support(path):
    return any(term in path.lower() for term in ("test", "fixture", "helper"))


def history(repo, tip, reverse=False):
    commits = git(repo, "rev-list", "--first-parent", "--max-count=81", tip).decode().split()
    blobs = {}
    rows = []
    for head, base in zip(commits, commits[1:], strict=False):
        entries = file_entries(repo, head, reverse)
        setup = [(path, oid) for path, oid in entries if support(path)]
        missing = sorted({oid for _, oid in setup} - blobs.keys(), reverse=reverse)
        for expected, (oid, raw) in zip(missing, objects(repo, missing), strict=True):
            if oid != expected or raw is None:
                raise ValueError(f"Missing test support blob {expected}")
            blobs[oid] = [i for i, line in enumerate(raw.splitlines(), 1) if STREAM.search(line)]
        paths = (
            git(repo, "diff", "--name-only", "--no-renames", "-z", base, head).decode().split("\0")
        )
        outside = sorted(p for p in paths if p.endswith(".py") and not support(p))
        rows.append(
            {
                "base": base,
                "head": head,
                "python_edits_outside_test_support": outside,
                "supported_tree_sha256": sha(json.dumps(sorted(entries)).encode()),
            }
        )
    return {
        "pairs": rows,
        "support_blobs": len(blobs),
        "stream_leads": {oid: lines for oid, lines in sorted(blobs.items()) if lines},
    }


def validate(mirrors=None, reverse=False):
    raw = (DATA / "search.json").read_bytes()
    if sha(raw) != PIN:
        raise ValueError("Fixture-stream exclusion ledger drift")
    ledger = json.loads(raw)
    if sha((DATA / "PROTOCOL.md").read_bytes()) != ledger["protocol_sha256"]:
        raise ValueError("Fixture-stream search protocol drift")
    for item in ledger["repositories"]:
        if mirrors is None:
            continue
        repo = mirrors / (item["mirror"] + ".git")
        if history(repo, item["tip"], reverse) != item["history"]:
            raise ValueError(f"History or support inventory drift in {item['repository']}")
        for span in item["sources"]:
            ref = span["revision"] + ":" + span["path"]
            ((oid, raw),) = objects(repo, [ref])
            if raw is None or oid != span["blob"] or sha(raw) != span["sha256"]:
                raise ValueError(f"Source identity drift at {ref}")
            first, last = span["lines"]
            lines = raw.splitlines(keepends=True)
            if (
                not 1 <= first <= last <= len(lines)
                or sha(b"".join(lines[first - 1 : last])) != span["range_sha256"]
            ):
                raise ValueError(f"Source range drift at {ref}")
    return ledger


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, help="Reinspect the pinned bare Git objects")
    parser.add_argument("--reverse", action="store_true", help="Reverse path and blob input order")
    args = parser.parse_args()
    for item in validate(args.mirrors, args.reverse)["repositories"]:
        print(f"{item['repository']}: {len(item['history']['pairs'])} pairs. {item['exclusion']}")

"""Verify the source-only subprocess search against local bare mirrors."""

import argparse
import fnmatch
import hashlib
import json
from pathlib import Path, PurePosixPath

from pydantic import ValidationError

from codeimpact.corpus import discover_tests
from codeimpact.github import EXCLUDED_DIRS
from codeimpact.models import Snapshot
from scripts.search_fixture_receivers import git, objects

DATA = Path(__file__).resolve().parents[1] / "datasets/subprocess-validation"
REVIEW_LIMIT = 150
LEDGER_SHA256 = "3894857ec1e5bc1e338fce0f32c62c4eb31fbe4cedd170e877992314ffa59603"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def review_status(files):
    try:
        snapshot = Snapshot(files=files)
    except ValidationError as exc:
        return {"reason": "snapshot limit", "errors": sorted({e["type"] for e in exc.errors()})}
    try:
        count = len(discover_tests(snapshot))
    except ValueError as exc:
        return {"reason": str(exc)}
    return {
        "discovered": count,
        "reason": "review budget exceeded" if count > REVIEW_LIMIT else "requires source review",
    }


def file_entries(repo, revision, reverse):
    entries = []
    for record in git(repo, "ls-tree", "-rz", revision).split(b"\0"):
        if record:
            meta, raw_path = record.split(b"\t", 1)
            mode, _, oid = meta.decode().split()
            path = raw_path.decode()
            if (
                mode in {"100644", "100755"}
                and path.endswith(".py")
                and not EXCLUDED_DIRS.intersection(PurePosixPath(path).parts[:-1])
            ):
                entries.append((path, oid))
    return sorted(entries, reverse=reverse)


def history(repo, tip, scopes, reverse=False):
    commits = git(repo, "rev-list", "--first-parent", "--max-count=120", tip).decode().split()
    rows = []
    cache = {}
    for commit in commits:
        parents = git(repo, "rev-list", "--parents", "-1", commit).decode().split()[1:]
        if not parents:
            rows.append({"head": commit, "reason": "root commit"})
            continue
        base = parents[0]
        row = {"base": base, "head": commit}
        paths = git(repo, "diff", "--no-renames", "--name-only", "-z", base, commit)
        changed = sorted(
            p
            for p in paths.decode().split("\0")
            if p and any(fnmatch.fnmatchcase(p, s) for s in scopes)
        )
        if not changed:
            row["reason"] = "no edit in traced files"
        else:
            entries = file_entries(repo, commit, reverse)
            missing = sorted({oid for _, oid in entries} - cache.keys(), reverse=reverse)
            for expected, (oid, raw) in zip(missing, objects(repo, missing), strict=True):
                if oid != expected or raw is None:
                    raise ValueError(f"Missing supported source blob: {expected}")
                cache[oid] = raw
            try:
                files = {p: cache[oid].decode() for p, oid in entries}
            except UnicodeDecodeError:
                status = {"reason": "unsupported source encoding"}
            else:
                status = review_status(files)
            row.update(status, paths=changed)
        rows.append(row)
    return rows


def verify(mirrors, reverse=False):
    raw_ledger = (DATA / "search.json").read_bytes()
    if digest(raw_ledger) != LEDGER_SHA256:
        raise ValueError("Subprocess search ledger drift")
    ledger = json.loads(raw_ledger)
    for filename, expected in ledger["protocol_sha256"].items():
        if digest((DATA / filename).read_bytes()) != expected:
            raise ValueError(f"Search protocol drift: {filename}")
    for item in ledger["repositories"]:
        name = item["repository"]
        repo = mirrors / (name.split("/")[1] + ".git")
        if git(repo, "rev-parse", item["tip"] + "^{tree}").decode().strip() != item["tree"]:
            raise ValueError(f"Tree mismatch: {name}")
        for span in item["spans"]:
            ref = f"{span['revision']}:{span['path']}"
            ((oid, raw),) = objects(repo, [ref])
            if raw is None:
                raise ValueError(f"Missing source: {name} {ref}")
            lines = raw.splitlines(keepends=True)
            start, end = span["lines"]
            if not (
                oid == span["blob"]
                and 1 <= start <= end <= len(lines)
                and digest(b"".join(lines[start - 1 : end])) == span["span_sha256"]
            ):
                raise ValueError(f"Source evidence drift: {name} {ref}")
        if (
            item["history_scopes"]
            and history(repo, item["tip"], item["history_scopes"], reverse) != item["history"]
        ):
            raise ValueError(f"History or discovery drift: {name}")
        print(f"{name}: {len(item['spans'])} source spans, {len(item['history'])} revision pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mirrors", type=Path)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    verify(args.mirrors, args.reverse)

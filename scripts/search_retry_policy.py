"""Reconstruct the bounded screen from GitHub tree metadata and UTF-8 blob data."""

import argparse
import json
import re
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path, PurePosixPath

from codeimpact.github import EXCLUDED_DIRS, Tree
from codeimpact.real_evaluate import blob_hash, require
from scripts import evaluate_fixed_budget as budget
from scripts.search_async_dispatch import screen

DATA = budget.ROOT / "datasets/retry-policy-v1"
LIMIT = 24
REVIEWS = 16


def repositories():
    return re.findall(r"^\d+\. ([\w.-]+/[\w.-]+)$", (DATA / "PROTOCOL.md").read_text(), re.M)


def snapshot(directory, commit):
    if "entries" not in commit:
        return "unavailable"
    tree = Tree(sha=commit["tree"], truncated=False, tree=commit["entries"])
    children = defaultdict(list)
    roots = {".": tree.sha}
    files = []
    for e in tree.tree:
        p = PurePosixPath(e.path)
        require(not p.is_absolute() and ".." not in p.parts and str(p) == e.path, "Tree path")
        children[str(p.parent)].append((p.name, e))
        if e.type == "tree":
            roots[e.path] = e.sha
        elif e.mode in ("100644", "100755") and e.path.endswith(".py"):
            files.append(e)
    require(children.keys() <= roots.keys(), "Tree parent")
    for path, digest in roots.items():
        rows = sorted(
            children[path], key=lambda t: (t[0] + ("/" if t[1].type == "tree" else "")).encode()
        )
        raw = b"".join(
            e.mode.lstrip("0").encode() + b" " + name.encode() + b"\0" + bytes.fromhex(e.sha)
            for name, e in rows
        )
        require(blob_hash(raw, "tree") == digest, "Tree drift")
    if len(files) > 60 or sum(e.size for e in files) > 300000:
        return "limits"
    result = {}
    for e in files:
        if EXCLUDED_DIRS.intersection(PurePosixPath(e.path).parts[:-1]):
            continue
        p = directory / (e.sha + ".json")
        if not p.is_file():
            return "unavailable"
        raw = json.loads(p.read_bytes()).encode()
        require(len(raw) == e.size and blob_hash(raw) == e.sha, "Source drift")
        result[e.path] = raw
    return result


def collect(directory):
    counts = Counter()
    history = []
    for i, name in enumerate(repositories()):
        record = json.loads((directory / f"{i}.json").read_bytes())
        commits = record["commits"]
        require(record["repo"] == name and len(commits) <= LIMIT + 1, "Search order")
        group = dict(
            repository=name,
            branch=record["branch"],
            unavailable=record["unavailable"],
            tip=commits[0]["sha"] if commits else None,
            pairs=[],
        )
        history.append(group)
        if not commits:
            continue
        head = snapshot(directory, commits[0])
        for newer, older in pairwise(commits):
            require(newer["parents"][0] == older["sha"], "First parent drift")
            base = snapshot(directory, older)
            if isinstance(head, str) or isinstance(base, str):
                reason = head if isinstance(head, str) else base
            else:
                reason = screen(base, head)
            counts["lead" if isinstance(reason, list) else reason] += 1
            group["pairs"].append(
                dict(
                    base=older["sha"],
                    head=newer["sha"],
                    base_tree=older["tree"],
                    head_tree=newer["tree"],
                    screen=reason,
                )
            )
            head = base
    return dict(limit=LIMIT, counts=dict(counts), repositories=history)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("objects", type=Path)
    print(json.dumps(collect(parser.parse_args().objects), indent=2, sort_keys=True))

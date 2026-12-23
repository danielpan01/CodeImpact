"""Source-only search over pinned ordinary Python blobs. Never load a target package."""

import ast
import re
from itertools import pairwise

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES, Snapshot
from scripts import evaluate_fixed_budget as budget
from scripts.search_fixture_receivers import body_key, git, inventory, objects, parse
from scripts.search_retry_cells import functions

DATA = budget.ROOT / "datasets/async-dispatch-v1"
LIMIT = 120
REVIEWS = 16
VOCABULARY = re.compile("retr(y|ies)|backoff|attempt|sleep|timeout", re.I)


def repositories():
    for line in (DATA / "PROTOCOL.md").read_text().splitlines():
        match = re.fullmatch(r"\d+\. ([\w.-]+/[\w.-]+)", line)
        if match:
            yield match[1]


def asynchronous(fn):
    nodes = [n for stmt in fn.body for n in ast.walk(stmt)]
    return any(isinstance(n, ast.Await) for n in nodes) and any(
        VOCABULARY.search(
            getattr(n, "id", None) or getattr(n, "attr", None) or getattr(n, "name", "") or ""
        )
        for n in [fn, *nodes]
        if isinstance(n, (ast.Name, ast.Attribute, ast.FunctionDef, ast.AsyncFunctionDef))
    )


def tests(files):
    trees = {path: parse(raw) for path, raw in files.items()}
    if not all(trees.values()):
        return "parse_error"
    texts = {path: raw.decode() for path, raw in files.items()}
    ids = budget.source_inventory(Snapshot(files=texts), policy=budget.CURRENT_POLICY)[
        "discovered_ids"
    ]
    if not 2 <= len(ids) <= 100:
        return "review_size"
    result = set()
    for sid in ids:
        path, name = sid.split("::")
        loc = budget.definition_lines(trees[path], name)
        if loc:
            a, b = loc
            result.add((sid, tuple(texts[path].splitlines()[a - 1 : b])))
    return result


def screen(a, b):
    paths = sorted(p for p in a.keys() & b.keys() if not is_test_file(p) and a[p] != b[p])
    if not paths:
        return "no_changed_source"
    for files in (a, b):
        sizes = [len(raw) for raw in files.values()]
        if len(files) > 300 or max(sizes) > MAX_FILE_BYTES or sum(sizes) > MAX_TOTAL_BYTES:
            return "limits"
    leads = []
    for path in paths:
        trees = [parse(files[path]) for files in (a, b)]
        if not all(trees):
            return "parse_error"
        old, new = map(functions, trees)
        for name in sorted(old.keys() & new.keys()):
            x, y = old[name], new[name]
            if body_key(x) != body_key(y) and (asynchronous(x) or asynchronous(y)):
                leads.append(path + "::" + name)
    if not leads:
        return "no_async_edit"
    before = tests(a)
    if isinstance(before, str):
        return before
    after = tests(b)
    if isinstance(after, str):
        return after
    if len(before & after) < 2:
        return "insufficient_unchanged"
    return leads


def pairs(directory, tip):
    """Optional independent rerun from bare objects."""
    commits = (
        git(directory, "rev-list", "--first-parent", f"--max-count={LIMIT + 1}", tip)
        .decode()
        .splitlines()
    )

    def snapshot(sha):
        files = inventory(directory, sha)[0]
        blobs = objects(directory, [oid for oid, _ in files.values()])
        return {p: raw for p, (_, raw) in zip(files, blobs, strict=True)}

    head = snapshot(tip)
    for newer, older in pairwise(commits):
        base = snapshot(older)
        yield dict(base=older, head=newer, screen=screen(base, head))
        head = base

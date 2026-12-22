"""Bounded source screen over pinned bare histories. No recommendation calls."""

import ast
import re
from itertools import pairwise

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES, Snapshot
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.search_fixture_receivers import FUNCTIONS, body_key, git, inventory, objects, parse

DATA = budget.ROOT / "datasets/retry-cells-v1"
LIMIT = 120
REVIEWS = 16
BOUND = re.compile(
    r"attempt|tries|timeout|max_?(time|delay|retry)|retry_?(limit|count)|stop_after", re.I
)


def repositories():
    for line in (DATA / "PROTOCOL.md").read_text().splitlines():
        if line.startswith("| ") and "/" in line:
            _, repo, branch, tip, _ = map(str.strip, line.split("|"))
            yield repo, branch, tip


def functions(tree):
    result = {}

    def visit(node, prefix):
        for n in ast.iter_child_nodes(node):
            if isinstance(n, FUNCTIONS + (ast.ClassDef,)):
                name = prefix + n.name
                if isinstance(n, FUNCTIONS):
                    result[name] = n
                visit(n, name + ".")
            else:
                visit(n, prefix)

    visit(tree, "")
    return result


def limit(fn):
    return any(
        BOUND.search(n.id if isinstance(n, ast.Name) else n.attr)
        for stmt in fn.body
        for n in ast.walk(stmt)
        if isinstance(n, (ast.Name, ast.Attribute))
    )


def tests(repo, files):
    blobs = objects(repo, [oid for oid, _ in files.values()])
    if not all(parse(blob) for _, blob in blobs):
        return "parse_error"
    snapshot = Snapshot(files={p: raw.decode() for p, (_, raw) in zip(files, blobs, strict=True)})
    ids = budget.source_inventory(snapshot, policy=budget.CURRENT_POLICY)["discovered_ids"]
    if not 2 <= len(ids) <= 100:
        return "review_size"
    result = set()
    for sid in ids:
        path, name = sid.split("::")
        text = snapshot.files[path]
        loc = budget.definition_lines(ast.parse(text), name)
        if loc:
            a, b = loc
            result.add((sid, tuple(text.splitlines()[a - 1 : b])))
    return result


def screen(repo, a, b):
    paths = sorted(p for p in a.keys() & b.keys() if not is_test_file(p) and a[p] != b[p])
    if not paths:
        return "no_changed_source"
    for files in (a, b):
        sizes = [size for _, size in files.values()]
        if len(files) > 300 or max(sizes) > MAX_FILE_BYTES or sum(sizes) > MAX_TOTAL_BYTES:
            return "limits"
    matches = []
    for path in paths:
        trees = [parse(blob) for _, blob in objects(repo, [a[path][0], b[path][0]])]
        if not all(trees):
            return "parse_error"
        old, new = map(functions, trees)
        for name in sorted(old.keys() & new.keys()):
            x, y = old[name], new[name]
            if (limit(x) or limit(y)) and body_key(x) != body_key(y):
                matches.append(path + "::" + name)
    if not matches:
        return "no_limit_edit"
    before = tests(repo, a)
    if isinstance(before, str):
        return before
    after = tests(repo, b)
    if isinstance(after, str):
        return after
    if len(before & after) < 2:
        return "insufficient_unchanged"
    return matches


def pairs(directory, tip):
    require(
        git(directory, "rev-parse", "--is-bare-repository").strip() == b"true",
        "Expected bare history",
    )
    commits = (
        git(directory, "rev-list", "--first-parent", f"--max-count={LIMIT + 1}", tip)
        .decode()
        .splitlines()
    )
    head = inventory(directory, tip)[0]
    for newer, older in pairwise(commits):
        base = inventory(directory, older)[0]
        yield dict(base=older, head=newer, screen=screen(directory, base, head))
        head = base

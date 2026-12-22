"""Find potential exported wrapper changes in bounded bare histories as data."""

import ast
from itertools import pairwise
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES, Snapshot
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.search_fixture_receivers import body_key, git, inventory, objects, parse
from scripts.search_formatter_exports import callers, exports

DATA = budget.ROOT / "datasets/returned-wrappers-v1"
LIMIT = 200


def repositories():
    for line in (DATA / "PROTOCOL.md").read_text().splitlines():
        if line.startswith("| ") and "/" in line:
            _, repo, branch, tip, _ = map(str.strip, line.split("|"))
            yield repo, branch, tip


def candidates(tree, init, root, stem):
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    names = (
        exports(init, root, stem)
        if stem != "__init__"
        else ((n, n) for n in functions if not n.startswith("_"))
    )
    for public, name in names:
        f = functions.get(name)
        if f is None or not any(isinstance(n, ast.FunctionDef) and n is not f for n in ast.walk(f)):
            continue
        helpers = {
            n.func.id
            for n in ast.walk(f)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in functions
        }
        yield (public, name), {k: body_key(functions[k]) for k in sorted(helpers | {name})}


def screen(directory, a, b):
    changed = sorted(
        p
        for p in a.keys() & b.keys()
        if a[p] != b[p]
        and not is_test_file(p)
        and len(p.removeprefix("src/").split("/")) == 2
        and p.rsplit("/", 1)[0] + "/__init__.py" in a.keys() & b.keys()
    )
    if not changed:
        return "no_edited_package_module"
    for files in (a, b):
        sizes = [v[1] for v in files.values()]
        if len(files) > 300 or sum(sizes) > MAX_TOTAL_BYTES or max(sizes) > MAX_FILE_BYTES:
            return "limits"
    leads = []
    for path in changed:
        p = PurePosixPath(path)
        root = p.parent.name
        init = str(p.parent / "__init__.py")
        trees = [
            parse(blob)
            for _, blob in objects(directory, [f[x][0] for f in (a, b) for x in (path, init)])
        ]
        if not all(trees):
            return "parse_error"
        old, new = [dict(candidates(trees[i], trees[i + 1], root, p.stem)) for i in (0, 2)]
        for public, name in sorted(old.keys() & new.keys()):
            if old[public, name] != new[public, name]:
                leads.append((path, root, public, name))
    if not leads:
        return "no_factory_edit"
    tests = sorted(p for p in a.keys() & b.keys() if is_test_file(p))
    modules = [
        [parse(blob) for _, blob in objects(directory, [f[p][0] for p in tests])] for f in (a, b)
    ]
    if not all(all(side) for side in modules):
        return "parse_error"
    matches = []
    for path, root, public, name in leads:
        for p, x, y in zip(tests, *modules, strict=True):
            for fn, _ in sorted(set(callers(x, root, public)) & set(callers(y, root, public))):
                matches.append(dict(target=path + "::" + name, public=public, test=p + "::" + fn))
    if not matches:
        return "no_unchanged_use"
    for f in (a, b):
        blobs = [blob for _, blob in objects(directory, [v[0] for v in f.values()])]
        if not all(parse(blob) for blob in blobs):
            return "parse_error"
        snap = Snapshot(files={p: blob.decode() for p, blob in zip(f, blobs, strict=True)})
        info = budget.source_inventory(snap, policy=budget.CURRENT_POLICY)
        if not 2 <= len(info["discovered_ids"]) <= 100:
            return "review_limit"
    return matches


def pairs(directory, tip):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Not bare")
    commits = (
        git(directory, "rev-list", "--first-parent", "--max-count=201", tip).decode().splitlines()
    )
    head = inventory(directory, tip)[0]
    for newer, older in pairwise(commits):
        base = inventory(directory, older)[0]
        yield dict(base=older, head=newer, screen=screen(directory, base, head))
        head = base

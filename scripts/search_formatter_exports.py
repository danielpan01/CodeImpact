"""Read a fixed first-parent window from bare mirrors, without running upstream code."""

import ast
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES, Snapshot
from codeimpact.partial_bindings import dotted
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.search_fixture_receivers import body_key, git, inventory, objects, parse

DATA = budget.ROOT / "datasets/formatter-exports-v1"


def exports(tree, root, stem):
    for n in tree.body:
        if isinstance(n, ast.ImportFrom) and (n.level, n.module) in {
            (0, root + "." + stem),
            (1, stem),
        }:
            for a in n.names:
                public = a.asname or a.name
                if not public.startswith("_") and public != "*":
                    yield public, a.name


def callers(tree, root, public):
    aliases = set()
    for n in tree.body:
        if isinstance(n, ast.Import):
            aliases.update((a.asname or root) + "." + public for a in n.names if a.name == root)
        if isinstance(n, ast.ImportFrom) and n.module == root and not n.level:
            aliases.update(a.asname or a.name for a in n.names if a.name == public)
    for n in ast.walk(tree):
        if (
            isinstance(n, ast.FunctionDef)
            and n.name.startswith("test_")
            and any(isinstance(c, ast.Call) and dotted(c.func) in aliases for c in ast.walk(n))
        ):
            yield n.name, ast.dump(n)


def screen(directory, a, b):
    paths = sorted(
        p
        for p in a.keys() & b.keys()
        if a[p] != b[p]
        and not is_test_file(p)
        and len(p.removeprefix("src/").split("/")) == 2
        and not p.endswith("/__init__.py")
        and p.rsplit("/", 1)[0] + "/__init__.py" in a.keys() & b.keys()
    )
    if not paths:
        return "no_edited_child"
    for files in a, b:
        sizes = [v[1] for v in files.values()]
        if len(files) > 300 or sum(sizes) > MAX_TOTAL_BYTES or max(sizes) > MAX_FILE_BYTES:
            return "limits"
    leads = []
    for path in paths:
        folder = PurePosixPath(path).parent
        init = str(folder / "__init__.py")
        root = folder.name
        trees = [
            parse(blob)
            for _, blob in objects(directory, [f[p][0] for f in (a, b) for p in (init, path)])
        ]
        if not all(trees):
            return "parse_error"
        left, x, right, y = trees
        names = [set(exports(t, root, PurePosixPath(path).stem)) for t in (left, right)]
        funcs = [
            {n.name: body_key(n) for n in t.body if isinstance(n, ast.FunctionDef)} for t in (x, y)
        ]
        for public, name in sorted(names[0] & names[1]):
            if name in funcs[0].keys() & funcs[1].keys() and funcs[0][name] != funcs[1][name]:
                leads.append((path, root, public, name))
    if not leads:
        return "no_export_body_edit"
    tests = sorted(p for p in a.keys() & b.keys() if is_test_file(p))
    trees = [
        dict(
            zip(
                tests,
                [parse(blob) for _, blob in objects(directory, [f[p][0] for p in tests])],
                strict=True,
            )
        )
        for f in (a, b)
    ]
    if not all(all(t.values()) for t in trees):
        return "parse_error"
    matches = []
    for path, root, public, name in leads:
        for t in tests:
            calls = [set(callers(side[t], root, public)) for side in trees]
            for fn, _ in sorted(calls[0] & calls[1]):
                matches.append(dict(target=path + "::" + name, public=public, test=t + "::" + fn))
    if not matches:
        return "no_unchanged_caller"
    for f in (a, b):
        blobs = [blob for _, blob in objects(directory, [v[0] for v in f.values()])]
        if not all(parse(blob) for blob in blobs):
            return "parse_error"
        snap = Snapshot(files={p: blob.decode() for p, blob in zip(f, blobs, strict=True)})
        count = len(budget.source_inventory(snap, policy=budget.CURRENT_POLICY)["discovered_ids"])
        if not 2 <= count <= 80:
            return "review_limit"
    return matches


def pairs(directory, original):
    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Not bare")
    head = inventory(directory, original[0]["head"])[0]
    for row in original:
        base = inventory(directory, row["base"])[0]
        yield dict(base=row["base"], head=row["head"], screen=screen(directory, base, head))
        head = base

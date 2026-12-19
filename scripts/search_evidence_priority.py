"""Screen bare Git objects, stopping for manual source review. No ranking."""

import ast
from functools import lru_cache
from itertools import pairwise

from codeimpact.discovery import is_test_file
from scripts.search_fixture_receivers import git, inventory, objects, parse

CUTOFF = "2025-12-31T23:59:59Z"
LIMIT = 300


@lru_cache(maxsize=1024)
def definitions(repo, oid):
    tree = parse(objects(repo, [oid])[0][1])
    bindings, functions = {}, {}
    if tree:
        for node in tree.body:
            if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value:
                for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                    for item in ast.walk(target):
                        if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Store):
                            bindings[item.id] = ast.dump(node)
            elif isinstance(node, ast.FunctionDef):
                if ast.get_docstring(node) is not None:
                    node.body = node.body[1:]
                functions[node.name] = ast.dump(node)
    return bindings, functions


def screen(repo, old, new):
    edited = sorted(p for p in old.keys() | new.keys() if old.get(p) != new.get(p))
    functions, assignments = {}, {}
    for path in edited:
        (a, f), (b, g) = [
            definitions(repo, side[path][0]) if path in side else ({}, {}) for side in (old, new)
        ]
        names = sorted(n for n in a.keys() | b.keys() if a.get(n) != b.get(n))
        methods = sorted(n for n in f.keys() & g.keys() if f[n] != g[n])
        if names:
            assignments[path] = names
        if methods and not is_test_file(path):
            functions[path] = methods
    if not functions:
        return "no_surviving_function_edit" if edited else "no_python_edit"
    if not any(p in functions or is_test_file(p) for p in assignments):
        return "no_parallel_assignment"
    return {"functions": functions, "assignments": assignments}


def pairs(repo, tip):
    commits = (
        git(
            repo,
            "rev-list",
            "--first-parent",
            "--before=" + CUTOFF,
            f"--max-count={LIMIT + 1}",
            tip,
        )
        .decode()
        .splitlines()
    )
    new = inventory(repo, commits[0])[0]
    for head, base in pairwise(commits):
        old = inventory(repo, base)[0]
        yield {"base": base, "head": head, "screen": screen(repo, old, new)}
        new = old

"""Bounded AST screen over the preceding study's pinned bare histories."""

import ast

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.search_fixture_receivers import inventory, objects, parse

DATA = budget.ROOT / "datasets/initialization-impact-v1"


def assignment(node):
    if isinstance(node, ast.Assign) and len(node.targets) == 1:
        name = node.targets[0]
    elif isinstance(node, ast.AnnAssign) and node.value:
        name = node.target
    else:
        return None
    if (
        isinstance(name, ast.Name)
        and not name.id.startswith("__")
        and "version" not in name.id.lower()
    ):
        if all(
            isinstance(x, (ast.Constant, ast.Tuple, ast.Load, ast.UnaryOp, ast.USub, ast.UAdd))
            for x in ast.walk(node.value)
        ):
            return name.id
    return None


def delta(path, a, b):
    if len(a.body) != len(b.body):
        return "not_single_statement"
    changes = [(x, y) for x, y in zip(a.body, b.body, strict=True) if ast.dump(x) != ast.dump(y)]
    if len(changes) != 1:
        return "not_single_statement"
    x, y = changes[0]
    functions = [f for f in a.body if isinstance(f, ast.FunctionDef)]
    if {ast.unparse(x), ast.unparse(y)} == {
        "from typing import TYPE_CHECKING",
        "TYPE_CHECKING = False",
    }:
        if not any(
            isinstance(n, ast.If)
            and isinstance(n.test, ast.Name)
            and n.test.id == "TYPE_CHECKING"
            and not n.orelse
            and all(isinstance(s, (ast.Import, ast.ImportFrom)) for s in n.body)
            for n in a.body
        ):
            return "no_inactive_imports"
        kind, key = "guard", "TYPE_CHECKING"
    elif (key := assignment(x)) and key == assignment(y) and ast.dump(x.value) != ast.dump(y.value):
        kind = "state"
        functions = [
            f
            for f in functions
            if any(
                isinstance(n, ast.Name) and n.id == key and isinstance(n.ctx, ast.Load)
                for stmt in f.body
                for n in ast.walk(stmt)
            )
        ]
    else:
        return "other_statement"
    if not functions:
        return "no_reader"
    return dict(
        path=path,
        kind=kind,
        binding=key,
        base=[x.lineno, x.end_lineno],
        head=[y.lineno, y.end_lineno],
        functions=sorted(f.name for f in functions),
    )


def screen(directory, a, b):
    paths = [p for p in a.keys() | b.keys() if a.get(p) != b.get(p)]
    if len(paths) != 1 or paths[0] not in a or paths[0] not in b or is_test_file(paths[0]):
        return "not_single_production_edit"
    p = paths[0]
    for files in (a, b):
        sizes = [v[1] for v in files.values()]
        if len(files) > 300 or sum(sizes) > MAX_TOTAL_BYTES or max(sizes) > MAX_FILE_BYTES:
            return "limits"
    x, y = (parse(blob) for _, blob in objects(directory, [a[p][0], b[p][0]]))
    return delta(p, x, y) if x and y else "parse_error"


def pairs(directory, original):
    """Reuse the verified first-parent hashes, independently inspect affected trees."""
    from scripts.search_fixture_receivers import git

    require(git(directory, "rev-parse", "--is-bare-repository").strip() == b"true", "Not bare")
    head = inventory(directory, original[0]["head"])[0]
    for row in original:
        base = inventory(directory, row["base"])[0]
        yield dict(base=row["base"], head=row["head"], screen=screen(directory, base, head))
        head = base

"""Look beyond a truncated recursive walk. Proposals only, never a skip policy."""

import ast
from collections import defaultdict

from codeimpact.real_evaluate import require

SIDES = ("base", "head")


def index(files):
    """Over-include homonyms, properties, class bodies and uncalled methods."""
    owners = {}
    names = defaultdict(set)
    for path, source in sorted(files.items()):
        tree = ast.parse(source)
        for node in tree.body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            key = f"{path}::{node.name}"
            owners[key] = None if key in owners else node
            names[node.name].add(key)
            if isinstance(node, ast.ClassDef):
                for method in node.body:
                    if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        member = f"{key}.{method.name}"
                        owners[member] = None if member in owners else method
                        names[method.name].add(member)
    return owners, names


def closure(start, owners, names):
    # A name match is a reason to KEEP a test. Absence of a match alone cannot
    # justify a withdrawal. Dispatch and initialization need the separate audit.
    seen = set()
    pending = [start]
    while pending:
        symbol = pending.pop()
        if symbol in seen:
            continue
        seen.add(symbol)
        node = owners[symbol]
        require(node is not None, "Repeated reachable definition")
        for part in ast.walk(node):
            if isinstance(part, ast.Name):
                pending.extend(names[part.id])
            elif isinstance(part, ast.Attribute):
                pending.extend(names[part.attr])
            elif isinstance(node, ast.ClassDef) and isinstance(
                part, (ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                pending.extend(names[part.name])
    return seen


def outside_bodies(source, path, edits):
    """Keep signatures, decorators, defaults, imports and initialization visible."""
    tree = ast.parse(source)
    found = {}
    ignored = []
    for node in list(tree.body):
        if (
            isinstance(node, ast.ImportFrom)
            and ast.unparse(node) == "from ast import Break"
            and not any(isinstance(n, ast.Name) and n.id == "Break" for n in ast.walk(tree))
        ):
            ignored.append([path, node.lineno, ast.unparse(node)])
            tree.body.remove(node)
            continue
        scopes = [(node, "")]
        if isinstance(node, ast.ClassDef):
            scopes.extend((child, node.name + ".") for child in node.body)
        for item, prefix in scopes:
            if isinstance(item, ast.FunctionDef):
                key = f"{path}::{prefix}{item.name}"
                if key in edits:
                    found[key] = [ast.dump(statement) for statement in item.body]
                    item.body = []
    return ast.dump(tree), found, ignored


def compare(pair, edits):
    left, right = (pair[s]["files"] for s in SIDES)
    require(left.keys() == right.keys(), "File inventory changed")
    changes = set()
    imports = {s: [] for s in SIDES}
    for path in sorted(left):
        if left[path] == right[path]:
            continue
        base, old, imports_base = outside_bodies(left[path], path, edits)
        head, new, imports_head = outside_bodies(right[path], path, edits)
        require(base == head and old.keys() == new.keys(), "Change outside audited bodies")
        changes.update(k for k in old if old[k] != new[k])
        imports["base"].extend(imports_base)
        imports["head"].extend(imports_head)
    require(changes == edits, "Incomplete change inventory")
    return imports


def graph(report, side, roots):
    edges = defaultdict(set)
    for edge in report.edges:
        present = edge.before if side == "base" else edge.after
        if present:
            edges[edge.source].add(edge.target)
    seen = set()
    pending = list(roots)
    while pending:
        symbol = pending.pop()
        if symbol not in seen:
            seen.add(symbol)
            pending.extend(edges[symbol])
    return seen


def review(pair, report, frame):
    """Return a witness for each stop or an explicit reason to retain the test."""
    orders = [rec.symbol for rec in report.recommendations]
    require(orders == frame["order"] and len(set(orders)) == len(orders), "Unexpected parent")
    picks = {rec.symbol: rec for rec in report.recommendations}
    indexes = {s: index(pair[s]["files"]) for s in SIDES}
    changes = set(report.changed) | set(report.removed)
    edits = set(frame["edits"])
    blocked = set(frame["protected"]) | set(frame["direct"])
    claims, retained = {}, {}
    for test in frame["stops"]:
        rec = picks[test]
        if (
            test in blocked | changes
            or rec.reason != "Conservative module/import dependency"
            or rec.path_revision != "both"
        ):
            retained[test] = "protected or lacks bilateral fallback"
            continue
        evidence = {}
        for side in SIDES:
            owners, names = indexes[side]
            functions = closure(test, owners, names)
            reachable = graph(report, side, functions)
            possible = set(edits | changes).intersection(reachable)
            targets = sorted(k for k in possible if not k.endswith("::<module>"))
            if targets:
                retained[test] = f"{side} possible dependency on {targets[0]}"
                break
            evidence[side] = {
                "definitions": sorted(
                    [k, owners[k].lineno, owners[k].end_lineno] for k in functions
                ),
                "changed_modules": sorted(possible),
                "edits": sorted([k, owners[k].lineno, owners[k].end_lineno] for k in edits),
            }
        else:
            claims[test] = {
                "fallback": rec.model_dump(mode="json"),
                "imports": compare(pair, edits),
                **evidence,
            }
    return claims, retained

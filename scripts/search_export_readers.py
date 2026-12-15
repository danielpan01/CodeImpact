"""Reproduce the reader-first export history search from pinned bare Git objects."""

import argparse
import ast
import hashlib
import json
from collections import Counter
from pathlib import Path

from codeimpact.real_evaluate import require
from scripts.search_export_membership import exports, test_inventory
from scripts.search_fixture_receivers import git, objects, parse

DATA = Path(__file__).resolve().parents[1] / "datasets/export-reader-history-v1"
CUTOFF = "2026-11-30T23:59:59Z"
PAIRS = 1200
READERS = 20
VALUES = 40
PINS = {
    "PROTOCOL.md": "adf0a5ae485887cae5d40876d44fa770aa7b93f4c037e6ed4626720dfe4ad590",
    "roster.json": "f22a14a9bee9406d9b5990d500f38357eef326d3765929f45b9c0dd5ca78cc42",
    "search.json": "a5dec526e63ce09f5b749ff0f2367bbff0343596859c5ee8d1cfd56fd197b07e",
}


def sites(path, blob):
    """Find assertions before examining export changes. Flag aliases for source review."""
    tree = parse(blob)
    if tree is None:
        return None
    names = {"__all__"} | {
        alias.asname
        for stmt in ast.walk(tree)
        if isinstance(stmt, ast.ImportFrom)
        for alias in stmt.names
        if alias.name == "__all__" and alias.asname
    }

    def export(expr):
        return (
            isinstance(expr, ast.Attribute)
            and expr.attr == "__all__"
            or isinstance(expr, ast.Name)
            and expr.id in names
        )

    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assert):
            continue
        comparisons = []
        for expr in ast.walk(node.test):
            if not isinstance(expr, ast.Compare):
                continue
            left = expr.left
            for op, right in zip(expr.ops, expr.comparators, strict=True):
                if isinstance(op, (ast.In, ast.NotIn)) and export(right):
                    comparisons.append(
                        {
                            "predicate": "in" if isinstance(op, ast.In) else "not in",
                            "operand": ast.unparse(left),
                            "collection": ast.unparse(right),
                            "line": left.lineno,
                        }
                    )
                left = right
        if not comparisons and any(export(expr) for expr in ast.walk(node.test)):
            ordered = (
                isinstance(node.test, ast.Compare)
                and export(node.test.left)
                and isinstance(node.test.ops[0], ast.Eq)
                and isinstance(node.test.comparators[0], (ast.List, ast.Tuple))
            )
            comparisons = [
                {"predicate": "ordered_equality" if ordered else "other", "line": node.lineno}
            ]
        for comp in comparisons:
            found.append({"path": path, "assertion": [node.lineno, node.end_lineno], **comp})
    return sorted(found, key=lambda r: r["line"])


def inventory(repo, tip):
    start = (
        git(repo, "rev-list", "--first-parent", "--max-count=1", "--before=" + CUTOFF, tip)
        .decode()
        .strip()
    )
    if not start:
        return {"tip": tip, "start": None}
    hits, tests = test_inventory(repo, start)
    comparisons = []
    unsupported = []
    for path in sorted(hits):
        result = sites(path, hits[path])
        if result is None:
            unsupported.append(path)
        else:
            comparisons.extend(result)
    readers = [r for r in comparisons if r["predicate"] in {"in", "not in"}]
    return {
        "tip": tip,
        "start": start,
        "tests": tests,
        "unsupported": unsupported,
        "readers": readers[:READERS],
        "over_budget": max(0, len(readers) - READERS),
        "other_assertions": [r for r in comparisons if r["predicate"] not in {"in", "not in"}],
    }


def literal_reader(blob, site):
    """Record source coordinates for the direct literal and loop shapes in this search."""
    tree = parse(blob)
    require(tree is not None, "Unreadable test")
    line = site["line"]
    (fn,) = [
        n
        for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        and n.lineno <= line <= n.end_lineno
    ]
    (assertion,) = [n for n in ast.walk(fn) if isinstance(n, ast.Assert) and n.lineno == line]
    expr = assertion.test
    require(
        isinstance(expr, ast.Compare)
        and len(expr.ops) == 1
        and isinstance(expr.ops[0], (ast.In, ast.NotIn)),
        "Enclosing assertion needs review",
    )
    target = expr.comparators[0]
    require(
        isinstance(target, ast.Attribute)
        and target.attr == "__all__"
        and isinstance(target.value, ast.Name),
        "Collection binding needs review",
    )
    (binding,) = [
        alias
        for stmt in tree.body + fn.body
        if isinstance(stmt, ast.Import)
        for alias in stmt.names
        if (alias.asname or alias.name) == target.value.id and stmt.lineno < line
    ]
    left = expr.left
    if isinstance(left, ast.Name):
        loops = [
            n
            for n in fn.body
            if isinstance(n, ast.For)
            and assertion in n.body
            and isinstance(n.target, ast.Name)
            and n.target.id == left.id
        ]
        require(
            len(loops) == 1 and isinstance(loops[0].iter, (ast.Tuple, ast.List)),
            "Fixture or dynamic input needs review",
        )
        values = loops[0].iter.elts
    else:
        values = [left]
    require(
        0 < len(values) <= VALUES
        and all(isinstance(n, ast.Constant) and type(n.value) is str for n in values),
        "Nonliteral input needs review",
    )
    start = min([fn.lineno, *(d.lineno for d in fn.decorator_list)])
    body = b"\n".join(blob.splitlines()[start - 1 : fn.end_lineno])
    return {
        "test": fn.name,
        "span": [start, fn.end_lineno],
        "test_sha256": hashlib.sha256(body).hexdigest(),
        "import": binding.name,
        "import_line": binding.lineno,
        "input_line": values[0].lineno,
        "inputs": [v.value for v in values],
        "predicate": "not in" if isinstance(expr.ops[0], ast.NotIn) else "in",
        "assertion": "direct",
    }


def changes(repo, chain, path):
    """Return the first index of every distinct run of file bytes, including absence."""
    if "\n" in path:
        raise ValueError("Unsafe Git batch path")
    previous = None
    for i, (oid, blob) in enumerate(objects(repo, [rev + ":" + path for rev in chain])):
        if not i or oid != previous:
            yield i, oid, blob
        previous = oid


def trace(repo, chain, site, package):
    tests = []
    reader = None
    for i, oid, blob in changes(repo, chain, site["path"]):
        if blob is not None:
            current = literal_reader(blob, site)
            if reader is None:
                reader = current
            require(reader == current, "Reader changed during trace")
        tests.append({"index": i, "blob": oid})
    require(reader and reader["predicate"] == site["predicate"], "Missing starting reader")
    module = reader["import"].replace(".", "/")
    suffix = module + ("/__init__.py" if package.endswith("/__init__.py") else ".py")
    require(("/" + package).endswith("/" + suffix), "Import and path disagree")
    tables = []
    for i, oid, blob in changes(repo, chain, package):
        entry = {"index": i, "blob": oid}
        if blob is not None:
            names = exports(blob)
            require(names is not None, "Review dynamic initialization")
            tree = parse(blob)
            references = [
                n
                for n in ast.walk(tree)
                if isinstance(n, ast.Name)
                and n.id == "__all__"
                or isinstance(n, ast.Attribute)
                and n.attr == "__all__"
                or isinstance(n, ast.alias)
                and (n.asname or n.name) == "__all__"
                or isinstance(n, ast.Constant)
                and n.value == "__all__"
            ]
            require(len(references) == 1, "Review additional export references")
            (assignment,) = [
                n
                for n in tree.body
                if isinstance(n, (ast.Assign, ast.AnnAssign))
                and any(
                    isinstance(t, ast.Name) and t.id == "__all__"
                    for t in (n.targets if isinstance(n, ast.Assign) else [n.target])
                )
            ]
            entry.update(
                span=[assignment.lineno, assignment.end_lineno],
                present=[name for name in reader["inputs"] if name in names],
            )
        tables.append(entry)
    return {**reader, "package": package, "test_history": tests, "export_history": tables}


def screen(repo, tip, packages):
    row = inventory(repo, tip)
    if not row.get("readers"):
        require(not packages, "Unexpected package mapping")
        return row
    chain = (
        git(repo, "rev-list", "--first-parent", f"--max-count={PAIRS + 1}", row["start"])
        .decode()
        .splitlines()
    )
    row["chain"] = chain
    for site, path in zip(row["readers"], packages, strict=True):
        site["trace"] = trace(repo, chain, site, path)
    return row


def expand(states, size):
    """Expand file history in newest-to-oldest order. A missing blob is explicit."""
    require(states and states[0]["index"] == 0, "Incomplete history")
    result = []
    for state, following in zip(states, [*states[1:], {"index": size}], strict=True):
        start, stop = state["index"], following["index"]
        require(0 <= start < stop <= size, "Invalid file history")
        result.extend([state] * (stop - start))
    return result


def outcomes(chain, site):
    """Reconstruct each name's truth table. Fail if exhaustion no longer holds."""
    trace = site["trace"]
    require(
        trace["assertion"] == "direct" and trace["predicate"] == site["predicate"],
        "Check enclosing assertion",
    )
    is_package = trace["package"].endswith("/__init__.py")
    tests = expand(trace["test_history"], len(chain))
    tables = expand(trace["export_history"], len(chain))
    require(0 < len(trace["inputs"]) <= VALUES, "Invalid input count")
    records = []
    for name in trace["inputs"]:
        membership = [None if t["blob"] is None else name in t["present"] for t in tables]
        predicate = [
            None if value is None else (value if site["predicate"] == "in" else not value)
            for value in membership
        ]
        require(tests[0]["blob"] and membership[0] is not None, "Missing current witness")
        transitions = []
        common = 0
        for i in range(1, len(chain)):
            same = bool(tests[i]["blob"] and tests[i - 1]["blob"])
            if same:
                require(None not in (predicate[i], predicate[i - 1]), "Unproved initialization")
                common += 1
            if None in (predicate[i], predicate[i - 1]) or predicate[i] == predicate[i - 1]:
                continue
            require(
                not (same and is_package), "Changed predicate with unchanged reader needs review"
            )
            transitions.append(
                {
                    "base": chain[i],
                    "head": chain[i - 1],
                    "member": [membership[i], membership[i - 1]],
                    "predicate_if_queried": [predicate[i], predicate[i - 1]],
                    "assertion_expression": [
                        predicate[j] if tests[j]["blob"] else None for j in (i, i - 1)
                    ],
                    "reader_present": [bool(tests[i]["blob"]), bool(tests[i - 1]["blob"])],
                }
            )
        records.append(
            {
                "name": name,
                "member_at_start": membership[0],
                "predicate_at_start": predicate[0],
                "assertion_expression_at_start": predicate[0],
                "common_pairs": common,
                "transitions": transitions,
                "exclusion": (
                    "non_package"
                    if not is_package
                    else "no_common_reader"
                    if transitions
                    else "stable_membership"
                ),
            }
        )
    return records


def summarize(rows):
    readers = []
    for row in rows:
        require(not row["unsupported"] and not row["over_budget"], "Incomplete screen")
        for site in row["readers"]:
            chain = row["chain"]
            require(1 < len(chain) <= PAIRS + 1 and chain[0] == row["start"], "History drift")
            readers.append(
                {
                    "repository": row["repository"],
                    "path": site["path"],
                    "line": site["line"],
                    "test": site["trace"]["test"],
                    "operator": site["predicate"],
                    "inputs": outcomes(chain, site),
                }
            )
    return {
        "pins": PINS,
        "status": "unmeasured",
        "repositories": len(rows),
        "test_file_count": sum(r["tests"]["count"] for r in rows),
        "first_parent_pairs": sum(len(r["chain"]) - 1 for r in rows if r["readers"]),
        "other_assertions": dict(
            Counter(a["predicate"] for r in rows for a in r["other_assertions"])
        ),
        "readers": readers,
        "exclusions_by_input": dict(
            Counter(item["exclusion"] for r in readers for item in r["inputs"])
        ),
        "selected": None,
        "engines_run": [],
        "runtime_outcomes": None,
        "budgets": [1, 3, 5, 10],
        "full": None,
        "production_only": None,
    }


def replay(data=DATA, mirrors=None):
    for name, digest in PINS.items():
        require(hashlib.sha256((data / name).read_bytes()).hexdigest() == digest, f"{name} drift")
    roster = json.loads((data / "roster.json").read_bytes())
    rows = json.loads((data / "search.json").read_bytes())
    verified = [entry for entry in roster["lookups"] if "reason" not in entry]
    require(
        len(verified) == len({entry["id"] for entry in verified}) == 32
        and all(entry["visibility"] == "public" and entry["kib"] <= 40000 for entry in verified)
        and [entry["canonical"] for entry in verified] == [row["repository"] for row in rows],
        "Repository order drift",
    )
    if mirrors:
        for repo, row in zip(verified, rows, strict=True):
            packages = [site["trace"]["package"] for site in row["readers"]]
            found = screen(mirrors / (repo["id"] + ".git"), row["tip"], packages)
            require({**found, "repository": repo["canonical"]} == row, "Reader evidence drift")
    return summarize(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, help="Recheck sources in ID-named bare Git mirrors")
    result = replay(mirrors=parser.parse_args().mirrors)
    path = DATA.parents[1] / "reports/export-reader-history-v1.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"{result['repositories']} repositories, {len(result['readers'])} membership sites")
    print("Excluded inputs", result["exclusions_by_input"])
    print("No qualifying pair. Full and production-only ranking remain unmeasured.")
    print(path)


if __name__ == "__main__":
    main()

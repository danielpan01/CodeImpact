"""Reproduce the structural screen on bare Git object databases. No upstream imports."""

import argparse
import ast
import json
from pathlib import Path, PurePosixPath

from scripts.replay_subprocess_search import file_entries
from scripts.search_fixture_receivers import git, objects, parse

DATA = Path(__file__).resolve().parents[1] / "datasets/real-fresh-method-v1"
ORDER = (
    "facelessuser/bracex",
    "jmespath/jmespath.py",
    "berkerpeksag/astor",
    "trentm/python-markdown2",
    "erikrose/parsimonious",
)
CUTOFF = "2024-12-31T23:59:59Z"
BUDGET = 60


def test_support(path):
    parts = PurePosixPath(path).parts
    return any(p in {"tests", "test", "testfiles"} for p in parts[:-1]) or (
        parts[-1].startswith("test_")
        or parts[-1].endswith("_test.py")
        or parts[-1] == "conftest.py"
    )


def structural_parts(raw):
    """Mask only method bodies. Class hierarchy, method signatures and decorators stay visible."""
    tree = parse(raw)
    if tree is None:
        return None
    methods = {}
    for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
        for method in cls.body:
            if not isinstance(method, ast.FunctionDef):
                continue
            key = (cls.name, method.name)
            if key in methods:
                return None
            body = method.body
            if ast.get_docstring(method) is not None:
                body = body[1:]
            methods[key] = (
                tuple(ast.dump(stmt) for stmt in body),
                [method.lineno, method.end_lineno],
            )
            method.body = [ast.Pass()]
    return ast.dump(tree), methods


def isolated(base, head):
    left, right = structural_parts(base), structural_parts(head)
    if left is None or right is None:
        return "requires textual review", None
    if left[0] != right[0] or left[1].keys() != right[1].keys():
        return "changes outside method bodies", None
    edits = [key for key in left[1] if left[1][key][0] != right[1][key][0]]
    if len(edits) != 1:
        return f"{len(edits)} changed method bodies", None
    key = edits[0]
    return "one method body", {
        "class": key[0],
        "method": key[1],
        "before": left[1][key][1],
        "after": right[1][key][1],
    }


def sites(raw, member):
    tree = parse(raw)
    if tree is None:
        # Preserve possible textual leads in unsupported or historical syntax for manual review.
        return [
            {"text_line": i}
            for i, line in enumerate(raw.splitlines(), 1)
            if b"." + member.encode() in line
        ]
    return [
        {"line": n.lineno, "end": n.end_lineno, "receiver": ast.unparse(n.func.value.func)}
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == member
        and isinstance(n.func.value, ast.Call)
    ]


def history(repo, tip, *, limit=BUDGET, reverse=False):
    if not 1 <= limit <= BUDGET:
        raise ValueError("Pair count outside declared budget")
    commits = (
        git(repo, "rev-list", "--first-parent", f"--max-count={limit + 1}", tip).decode().split()
    )
    cache = {}
    rows = []

    def fetch(oids):
        missing = sorted(set(oids).difference(cache), reverse=reverse)
        for oid, (actual, raw) in zip(missing, objects(repo, missing), strict=True):
            if actual != oid or raw is None:
                raise ValueError(f"Missing blob {oid}")
            cache[oid] = raw

    for head, base in zip(commits, commits[1:], strict=False):
        old, new = (dict(file_entries(repo, rev, reverse)) for rev in (base, head))
        changes = sorted(p for p in old.keys() | new.keys() if old.get(p) != new.get(p))
        prod = [p for p in changes if not test_support(p) and not p.startswith(("docs/", "doc/"))]
        row = {
            "base": base,
            "head": head,
            "production": prod,
            "other_python": sorted(set(changes) - set(prod)),
        }
        rows.append(row)
        if not prod:
            row["screen"] = "no production edit"
            continue
        # A second file containing only comments/formatting does not disqualify an isolated edit.
        candidates = []
        for p in prod:
            if p not in old or p not in new:
                candidates.append((p, "production file added or removed", None))
                continue
            fetch([old[p], new[p]])
            reason, method = isolated(cache[old[p]], cache[new[p]])
            if reason != "0 changed method bodies":
                candidates.append((p, reason, method))
        if len(candidates) != 1:
            row["screen"] = "multiple production edits" if candidates else "no method edit"
            continue
        path, reason, method = candidates[0]
        row["screen"] = reason
        if method is None:
            continue
        row["target"] = {"path": path, **method}
        for side, files in (("base", old), ("head", new)):
            fetch(files.values())
            row[side + "_sites"] = {
                p: hits
                for p, oid in sorted(files.items())
                if (hits := sites(cache[oid], method["method"]))
            }
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mirrors", type=Path)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    frozen = json.loads((DATA / "search.json").read_bytes())
    for item in frozen["repositories"]:
        repo = args.mirrors / (item["repository"].split("/")[1] + ".git")
        if (
            history(repo, item["tip"], limit=len(item["pairs"]), reverse=args.reverse)
            != item["pairs"]
        ):
            raise ValueError(f"Historical screen drift: {repo}")
        print(item["repository"], len(item["pairs"]), "pairs verified")


if __name__ == "__main__":
    main()

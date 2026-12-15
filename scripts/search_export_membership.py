"""Source-only first-parent export membership screen against local bare mirrors."""

import argparse
import ast
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from codeimpact.discovery import is_test_file
from codeimpact.github import EXCLUDED_DIRS
from codeimpact.real_evaluate import require
from scripts.search_fixture_receivers import git, objects, parse

DATA = Path(__file__).resolve().parents[1] / "datasets/real-export-membership-v1"
CUTOFF = "2025-12-31T23:59:59Z"
BUDGET = 600
PROTOCOL = "e1418e7134a2126d7be78e03d67038a39277d57e868f99aa55692815b41715e9"
LEDGER = "1afeca0103cb5f54e83b2398f181dd5fd897ce841ae02ce917f9aebc1b32b24b"


def order(data=DATA):
    return re.findall(r"^\d+\. ([\w/-]+)$", (data / "PROTOCOL.md").read_text(), re.M)


def exports(blob):
    if not blob or b"__all__" not in blob:
        return None
    tree = parse(blob)
    if tree is None:
        return None
    values = []
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            targets = stmt.targets
        elif isinstance(stmt, ast.AnnAssign):
            targets = [stmt.target]
        else:
            continue
        if any(isinstance(t, ast.Name) and t.id == "__all__" for t in targets):
            values.append(stmt.value)
    if len(values) != 1 or not isinstance(values[0], (ast.Tuple, ast.List)):
        return None
    items = values[0].elts
    if all(isinstance(n, ast.Constant) and type(n.value) is str for n in items):
        return [n.value for n in items]
    return None


def readers(blob, tree):
    """Overapproximate unchanged test bodies with any membership comparison."""
    text = blob.decode()
    lines = text.splitlines()
    found = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if not node.name.startswith("test"):
            continue
        sites = [
            expr.lineno
            for stmt in node.body
            for expr in ast.walk(stmt)
            if isinstance(expr, ast.Compare)
            and any(isinstance(op, (ast.In, ast.NotIn)) for op in expr.ops)
        ]
        if sites:
            start = min([node.lineno, *(d.lineno for d in node.decorator_list)])
            found["\n".join(lines[start - 1 : node.end_lineno])] = (node.name, sites)
    return found


def test_inventory(repo, ref):
    """Commit to every supported test blob, even those without the marker."""

    names = git(repo, "ls-tree", "-r", "-z", "--name-only", ref).decode().split("\0")[:-1]
    tests = [
        p for p in names if is_test_file(p) and not EXCLUDED_DIRS.intersection(Path(p).parts[:-1])
    ]
    if any("\n" in p for p in tests):
        raise ValueError("Unsafe Git batch path")
    digest = hashlib.sha256()
    hits = {}
    for path, (oid, blob) in zip(tests, objects(repo, [ref + ":" + p for p in tests]), strict=True):
        if oid is None:
            raise ValueError("Missing test blob")
        digest.update(f"{oid} {path}\0".encode())
        if b"__all__" in blob:
            hits[path] = blob
    return hits, {"count": len(tests), "sha256": digest.hexdigest(), "mentions": sorted(hits)}


def classify(before, after):
    """Reject mentions confined to text. Genuine references require source review."""
    common = sorted(before.keys() & after.keys())
    if not common:
        return {"reason": "no_reader_file"}
    candidates = []
    references = False
    for path in common:
        bodies = []
        for files in (before, after):
            tree = parse(files[path])
            if tree is None:
                return {"reason": "inspect", "path": path}
            references |= any(
                isinstance(node, ast.Name)
                and node.id == "__all__"
                or isinstance(node, ast.Attribute)
                and node.attr == "__all__"
                or isinstance(node, ast.alias)
                and node.name == "__all__"
                for node in ast.walk(tree)
            )
            bodies.append(readers(files[path], tree))
        old, new = bodies
        for body in sorted(old.keys() & new.keys()):
            candidates.append(
                {"path": path, "test": old[body][0], "base": old[body][1], "head": new[body][1]}
            )
    return {
        "reason": "inspect" if references else "text_only",
        "common": common,
        "membership_sites": candidates,
    }


def screen(repo, base, head):
    paths = (
        git(
            repo,
            "diff",
            "--no-renames",
            "--no-textconv",
            "--no-ext-diff",
            "--name-only",
            "-z",
            base,
            head,
        )
        .decode()
        .split("\0")[:-1]
    )
    initializers = sorted(p for p in paths if p.endswith("/__init__.py"))
    if not initializers:
        return {"reason": "no_initializer"}
    changes = {}
    same = []
    for p in initializers:
        if "\n" in p:
            raise ValueError("Unsafe Git batch path")
        blobs = objects(repo, [base + ":" + p, head + ":" + p])
        a, b = [exports(blob) for _, blob in blobs]
        if a is None or b is None:
            continue
        if set(a) != set(b):
            changes[p] = {
                "blobs": [oid for oid, _ in blobs],
                "added": sorted(set(b) - set(a)),
                "removed": sorted(set(a) - set(b)),
            }
        elif a != b:
            same.append(p)
    if not changes:
        return {"reason": "reorder_only" if same else "no_literal_delta", "paths": initializers}
    before, old = test_inventory(repo, base)
    after, new = test_inventory(repo, head)
    return {"exports": changes, "base_tests": old, "head_tests": new, **classify(before, after)}


def history(repo, tip):
    start = (
        git(repo, "rev-list", "--first-parent", "--max-count=1", "--before=" + CUTOFF, tip)
        .decode()
        .strip()
    )
    return (
        git(repo, "rev-list", "--first-parent", "--max-count=" + str(BUDGET + 1), start)
        .decode()
        .splitlines()
    )


def verify_history(row, mirrors):
    """Optional source replay. The normal offline gate needs no external Git objects."""
    repo = mirrors / (row["repository"].split("/")[1] + ".git")
    chain = history(repo, row["tip"])
    require(chain == row["chain"], f"First-parent drift in {repo.name}")
    for position, (head, base) in enumerate(zip(chain, chain[1:], strict=False), 1):
        expected = row["checks"].get(str(position), {"reason": "no_initializer"})
        require(screen(repo, base, head) == expected, f"Screen drift in {repo.name} at {head}")


def summarize(ledger, repositories):
    """Only exhausted searches with no unresolved source-review candidates qualify here."""
    searches = ledger["searches"]
    require(
        [r["repository"] for r in searches] == repositories
        and ledger["cutoff"] == CUTOFF
        and ledger["budget_per_repository"] == BUDGET
        and ledger["default_reason"] == "no_initializer"
        and ledger["selected"] is None,
        "Search protocol drift",
    )
    counts = Counter()
    unavailable = []
    changes = Counter()
    tests = 0
    for row in searches:
        if "unavailable" in row:
            require(set(row) == {"repository", "unavailable"} and row["unavailable"], "Invalid gap")
            unavailable.append(row["repository"])
            continue
        chain, checks = row["chain"], row["checks"]
        require(
            1 < len(chain) <= BUDGET + 1
            and len(chain) == len(set(chain))
            and all(re.fullmatch("[0-9a-f]{40}", ref) for ref in [row["tip"], *chain])
            and checks.keys() <= {str(i) for i in range(1, len(chain))},
            "Invalid search chain",
        )
        counts["no_initializer"] += len(chain) - 1 - len(checks)
        for check in checks.values():
            reason = check["reason"]
            counts[reason] += 1
            if reason in {"no_literal_delta", "reorder_only"}:
                require(check["paths"] and "exports" not in check, "Invalid initializer exclusion")
                continue
            deltas = check["exports"].values()
            added, removed = (any(d[k] for d in deltas) for k in ("added", "removed"))
            require(added or removed, "Missing literal export change")
            changes["both" if added and removed else "add" if added else "remove"] += 1
            base, head = check["base_tests"], check["head_tests"]
            tests += base["count"] + head["count"]
            common = sorted(set(base["mentions"]) & set(head["mentions"]))
            require(
                (reason == "no_reader_file" and not common)
                or (reason == "text_only" and common and common == check["common"]),
                "Unresolved reader candidate",
            )
    return {
        "status": "unmeasured",
        "protocol_sha256": PROTOCOL,
        "ledger_sha256": LEDGER,
        "repositories_screened": len(searches) - len(unavailable),
        "unavailable": unavailable,
        "pairs": counts.total(),
        "exclusions": dict(counts),
        "literal_changes": dict(changes),
        "test_file_occurrences": tests,
        "selected": None,
        "engines_run": [],
        "budgets": [1, 3, 5, 10],
        "full": None,
        "production_only": None,
        "runtime_outcomes": None,
    }


def replay(data=DATA, mirrors=None):
    for filename, digest in [("PROTOCOL.md", PROTOCOL), ("search.json", LEDGER)]:
        require(
            hashlib.sha256((data / filename).read_bytes()).hexdigest() == digest,
            f"{filename} drift",
        )
    ledger = json.loads((data / "search.json").read_bytes())
    result = summarize(ledger, order(data))
    if mirrors:
        for row in ledger["searches"]:
            if "unavailable" not in row:
                verify_history(row, mirrors)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirrors", type=Path, help="Also re-screen pinned local bare histories")
    result = replay(mirrors=parser.parse_args().mirrors)
    output = DATA.parents[1] / "reports/real-export-membership-v1.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"{result['pairs']} pairs, {result['repositories_screened']} repositories screened")
    print("No qualifying reader. Both ranking projections remain unmeasured.")
    print(output)


if __name__ == "__main__":
    main()

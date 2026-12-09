"""Check the fresh generator search ledger using bare Git objects only."""

import argparse
import ast
import json
from functools import lru_cache
from pathlib import Path, PurePosixPath

from codeimpact.github import EXCLUDED_DIRS
from scripts.replay_subprocess_search import file_entries, review_status
from scripts.search_fixture_receivers import digest, git, objects, parse
from scripts.search_fresh_methods import test_support

DATA = Path(__file__).resolve().parents[1] / "datasets/real-consumed-generator-v1"
ORDER = ("wbolster/jsonlines", "jd/tenacity", "andialbrecht/sqlparse", "tqdm/tqdm")
BUDGET = 100
CUTOFF = "2024-12-31T23:59:59Z"


def has_yield(node):
    if isinstance(node, (ast.Yield, ast.YieldFrom)):
        return True
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
        return False
    return any(has_yield(child) for child in ast.iter_child_nodes(node))


def signature(raw):
    tree = parse(raw)
    if tree is None:
        return None
    for scope in ast.walk(tree):
        if isinstance(scope, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if ast.get_docstring(scope) is not None:
                scope.body = scope.body[1:]
    generators = {}
    for cls in (node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)):
        for method in cls.body:
            if isinstance(method, ast.FunctionDef) and any(has_yield(stmt) for stmt in method.body):
                key = (cls.name, method.name)
                if key in generators:
                    return None
                generators[key] = (
                    tuple(ast.dump(stmt) for stmt in method.body),
                    [method.lineno, method.end_lineno],
                )
                method.body = [ast.Pass()]
    return ast.dump(tree), generators


def production(path):
    parts = PurePosixPath(path).parts
    return (
        path.endswith(".py")
        and not EXCLUDED_DIRS.intersection(parts[:-1])
        and not test_support(path)
        and parts[0] not in {"doc", "docs"}
    )


def history(repo, tip, count=BUDGET, reverse=False):
    if not 1 <= count <= BUDGET:
        raise ValueError("Invalid search budget")
    commits = (
        git(repo, "rev-list", "--first-parent", f"--max-count={count + 1}", tip).decode().split()
    )

    @lru_cache(maxsize=256)
    def blob_signature(oid):
        return signature(objects(repo, [oid])[0][1])

    def inventory(rev):
        entries = file_entries(repo, rev, reverse)
        blobs = objects(repo, [oid for _, oid in entries])
        try:
            sources = {
                p: raw.decode("utf-8") for (p, _), (_, raw) in zip(entries, blobs, strict=True)
            }
        except UnicodeError:
            return {"reason": "non-UTF-8 source"}
        return review_status(sources)

    rows = []
    for head, base in zip(commits, commits[1:], strict=False):
        raw = git(repo, "diff-tree", "--raw", "--no-abbrev", "-r", "-z", "--no-renames", base, head)
        parts = raw.split(b"\0")[:-1]
        changes = sorted(
            (p.decode(), meta.removeprefix(b":").split())
            for meta, p in zip(parts[::2], parts[1::2], strict=True)
            if production(p.decode())
        )
        edits = []
        other_changes = {}
        for path, (oldmode, newmode, old, new, _) in changes:
            if oldmode not in {b"100644", b"100755"} or newmode not in {b"100644", b"100755"}:
                other_changes[path] = "added, deleted or non-regular production file"
                continue
            a, b = blob_signature(old.decode()), blob_signature(new.decode())
            if a is None or b is None:
                other_changes[path] = "unparsed or ambiguous generator identity"
                continue
            if a[0] != b[0]:
                other_changes[path] = "source outside existing generator bodies changed"
            for key in sorted(a[1].keys() & b[1].keys()):
                if a[1][key][0] != b[1][key][0]:
                    edits.append(
                        {
                            "path": path,
                            "class": key[0],
                            "method": key[1],
                            "base_span": a[1][key][1],
                            "head_span": b[1][key][1],
                            "base_blob": old.decode(),
                            "head_blob": new.decode(),
                        }
                    )
        row = {"base": base, "head": head, "production": [p for p, _ in changes]}
        if not changes:
            row["screen"] = "no supported production change"
        elif not edits:
            row["screen"] = "no existing generator body edit established"
        elif other_changes or len(edits) != 1:
            row.update(screen="generator body with companion production edits", generators=edits)
        else:
            row.update(
                screen="isolated generator body",
                target=edits[0],
                base_inventory=inventory(base),
                head_inventory=inventory(head),
            )
        if other_changes:
            row["other_changes"] = other_changes
        rows.append(row)
    return rows


def source_receipt(repo, rev, spans, reverse=False):
    entries = file_entries(repo, rev, reverse)
    blobs = objects(repo, [oid for _, oid in entries])
    support = {p: raw for (p, _), (_, raw) in zip(entries, blobs, strict=True)}
    manifest = {p: digest(raw) for p, raw in support.items()}
    files = {}
    for path, ranges in spans.items():
        oid, raw = objects(repo, [f"{rev}:{path}"])[0]
        lines = raw.splitlines(keepends=True)
        for first, last in ranges:
            if not 1 <= first <= last <= len(lines):
                raise ValueError("Invalid source range")
        files[path] = {"blob": oid, "sha256": digest(raw), "lines": ranges}
    return {
        "tree": git(repo, "rev-parse", f"{rev}^{{tree}}").decode().strip(),
        "python_files": len(entries),
        "supported_manifest_sha256": digest(json.dumps(manifest, sort_keys=True).encode()),
        "inventory": review_status({p: raw.decode("utf-8") for p, raw in support.items()}),
        "cited_sources": files,
    }


def load_ledger(directory=DATA):
    raw = (directory / "search.json").read_bytes()
    if digest(raw) != LEDGER_PIN:
        raise ValueError("Generator search ledger drift")
    ledger = json.loads(raw)
    if digest((directory / "PROTOCOL.md").read_bytes()) != ledger["protocol_sha256"]:
        raise ValueError("Generator search protocol drift")
    return ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mirrors", type=Path)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    ledger = load_ledger()
    for item in ledger["repositories"]:
        repo = args.mirrors / (item["repository"].split("/")[1] + ".git")
        tip = (
            git(
                repo,
                "rev-list",
                "--first-parent",
                "--max-count=1",
                "--before=" + CUTOFF,
                item["default_head"],
            )
            .decode()
            .strip()
        )
        if tip != item["tip"] or history(repo, tip, reverse=args.reverse) != item["pairs"]:
            raise ValueError(f"Generator search drift: {repo}")
        audit = item.get("source_audit")
        if audit:
            for side in ("base", "head"):
                record = audit[side + "_receipt"]
                spans = {p: item["lines"] for p, item in record["cited_sources"].items()}
                if source_receipt(repo, audit[side], spans, args.reverse) != record:
                    raise ValueError(f"Generator source audit drift: {side}")
        print(item["repository"], len(item["pairs"]), "pairs verified")


LEDGER_PIN = "c4ad326980a000a18d19c5167ac4d3d4ef52b3ce53ee7c12e737a5fdc85a9441"


if __name__ == "__main__":
    main()

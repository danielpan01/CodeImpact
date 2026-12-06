"""Screen pinned bare Git trees for fixture reads and trace candidate getter bodies as data."""

import argparse
import ast
import hashlib
import json
import re
import subprocess
import warnings
from collections import defaultdict
from functools import lru_cache
from pathlib import Path, PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.github import EXCLUDED_DIRS
from codeimpact.models import MAX_FILE_BYTES

CUTOFFS = ("2025-10-01T00:00:00Z", "2023-10-01T00:00:00Z")
GETTERS = {"cached_property", "reify", "lazy_property", "under_cached_property"}
FIXTURES = {"fixture", "yield_fixture"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def git(repo, *args, data=None):
    return subprocess.run(
        ["git", "--literal-pathspecs", "--no-replace-objects", "--git-dir", str(repo), *args],
        input=data,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def objects(repo, refs):
    """Use one Git batch per tree/file history. Missing blobs stay missing."""
    raw = git(repo, "cat-file", "--batch", data=b"".join(r.encode() + b"\n" for r in refs))
    result = []
    offset = 0
    for ref in refs:
        end = raw.index(b"\n", offset)
        header = raw[offset:end].split()
        offset = end + 1
        if header[-1] == b"missing":
            result.append((None, None))
            continue
        oid, kind, size = header
        if kind != b"blob":
            raise ValueError(f"Expected a regular-file blob at {ref}")
        length = int(size)
        body = raw[offset : offset + length]
        if hashlib.sha1(b"blob " + size + b"\0" + body).hexdigest() != oid.decode():
            raise ValueError(f"Invalid Git blob at {ref}")
        result.append((oid.decode(), body))
        offset += length + 1
    if offset != len(raw):
        raise ValueError("Incomplete Git batch")
    return result


def parse(raw):
    if raw is None or len(raw) > MAX_FILE_BYTES:
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            return ast.parse(raw.decode("utf-8"))
    except (SyntaxError, UnicodeError, ValueError, RecursionError):
        return None


def decorator_names(tree, names):
    return names | {
        alias.asname
        for stmt in ast.walk(tree)
        if isinstance(stmt, ast.ImportFrom)
        for alias in stmt.names
        if alias.name in names and alias.asname
    }


def decorated(fn, names):
    for dec in fn.decorator_list:
        expr = dec.func if isinstance(dec, ast.Call) else dec
        if (isinstance(expr, ast.Name) and expr.id in names) or (
            isinstance(expr, ast.Attribute) and expr.attr in names
        ):
            return True
    return False


def getters(tree):
    names = decorator_names(tree, GETTERS)
    return {
        (cls.name, fn.name): fn
        for cls in ast.walk(tree)
        if isinstance(cls, ast.ClassDef)
        for fn in cls.body
        if isinstance(fn, FUNCTIONS) and decorated(fn, names)
    }


def receiver_reads(fn):
    # This is a candidate screen. Later assignments, nested scopes, control flow
    # and cache state all require source review at the actual edit.
    names = {arg.arg for arg in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs)}
    body = sorted(ast.walk(fn), key=lambda n: getattr(n, "lineno", 0))
    for node in body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and isinstance(node.value, ast.Name):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if node.value.id in names:
                names.update(t.id for t in targets if isinstance(t, ast.Name))
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
            yield node, isinstance(node.value, ast.Name) and node.value.id in names


def body_key(fn):
    body = list(fn.body)
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        body = body[1:]
    return [ast.dump(stmt) for stmt in body]


def inventory(repo, rev):
    files, licenses = {}, {}
    for record in git(repo, "ls-tree", "-r", "-l", "-z", rev).split(b"\0"):
        if not record:
            continue
        meta, filename = record.split(b"\t", 1)
        mode, kind, oid, size = meta.split()
        if kind != b"blob" or mode not in {b"100644", b"100755"}:
            continue
        path = PurePosixPath(filename.decode("utf-8"))
        if EXCLUDED_DIRS.intersection(path.parts) or "\n" in str(path):
            continue
        if path.suffix == ".py":
            files[str(path)] = (oid.decode(), int(size))
        elif len(path.parts) == 1 and path.name.upper().startswith(
            ("LICENCE", "LICENSE", "COPYING")
        ):
            licenses[str(path)] = oid.decode()
    return files, licenses


@lru_cache(maxsize=128)
def history(repo, tip, path, owner, attr):
    commits = (
        git(repo, "log", "--first-parent", "-100", "--format=%H", tip, "--", path)
        .decode()
        .splitlines()
    )
    edits = []
    skips = []
    for head in commits:
        parents = git(repo, "rev-list", "--parents", "-1", head).decode().split()[1:]
        if not parents:
            continue
        base = parents[0]
        pair = objects(repo, [rev + ":" + path for rev in (base, head)])
        trees = [parse(raw) for _, raw in pair]
        if any(t is None for t in trees):
            skips.append(head)
            continue
        old, new = (getters(t).get((owner, attr)) for t in trees)
        if old and new and body_key(old) != body_key(new):
            edits.append(
                {
                    "base": base,
                    "head": head,
                    "blobs": [oid for oid, _ in pair],
                    "getter_lines": [[fn.lineno, fn.end_lineno] for fn in (old, new)],
                }
            )
    return {
        "file_commits": len(commits),
        "visited_commits_sha256": digest("\n".join(commits).encode()),
        "oldest_visited": commits[-1] if commits else None,
        "missing_or_unparsed_sides": skips,
        "body_change_count": len(edits),
        "edits": edits[:8],
    }


def screen(repo, tip, *, reverse_files=False):
    files, licenses = inventory(repo, tip)
    paths = sorted(
        (p for p, (_, size) in files.items() if size <= MAX_FILE_BYTES), reverse=reverse_files
    )
    skipped = sorted(set(files) - set(paths))
    reads, members = [], defaultdict(list)
    source_hashes = {}
    fixtures = marks = 0
    for path, (_, raw) in zip(paths, objects(repo, [files[p][0] for p in paths]), strict=True):
        source_hashes[path] = digest(raw)
        tree = parse(raw)
        if tree is None:
            skipped.append(path)
            continue
        fixture_names = decorator_names(tree, FIXTURES)
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "usefixtures"
            ):
                marks += 1
            if isinstance(node, FUNCTIONS) and decorated(node, fixture_names):
                fixtures += 1
                for read, supplied in receiver_reads(node):
                    reads.append(
                        (
                            path,
                            node.lineno,
                            read.lineno,
                            node.name,
                            ast.unparse(read.value),
                            read.attr,
                            supplied,
                        )
                    )
        if not is_test_file(path) and not {"tests", "testing", "docs"}.intersection(
            PurePosixPath(path).parts
        ):
            for (owner, attr), fn in getters(tree).items():
                members[attr].append((path, owner, fn.lineno))
    pairs = sorted(
        {
            (fp, fl, rl, gp, owner, attr, fn, receiver, gl, supplied)
            for fp, fl, rl, fn, receiver, attr, supplied in reads
            for gp, owner, gl in members[attr]
        }
    )
    hits = []
    histories = {}
    for fp, fl, rl, gp, owner, attr, fn, receiver, gl, supplied in pairs[:24]:
        key = f"{gp}::{owner}.{attr}"
        hits.append(
            {
                "fixture": f"{fp}::{fn}",
                "fixture_line": fl,
                "read_line": rl,
                "parameter_or_alias": supplied,
                "read": f"{receiver}.{attr}",
                "fixture_blob": files[fp][0],
                "getter": key,
                "getter_line": gl,
                "getter_blob": files[gp][0],
            }
        )
        if key not in histories:
            histories[key] = history(repo, tip, gp, owner, attr)
    return {
        "commit": tip,
        "tree": git(repo, "rev-parse", tip + "^{tree}").decode().strip(),
        "python_files": len(files),
        "python_bytes": sum(size for _, size in files.values()),
        "source_hash_manifest_sha256": digest(
            json.dumps(source_hashes, sort_keys=True, separators=(",", ":")).encode()
        ),
        "python_manifest_sha256": digest(
            json.dumps(files, sort_keys=True, separators=(",", ":")).encode()
        ),
        "licenses": {
            p: {"blob": oid, "sha256": digest(raw)}
            for p, (oid, raw) in zip(
                sorted(licenses),
                objects(repo, [licenses[p] for p in sorted(licenses)]),
                strict=True,
            )
        },
        "unparsed_or_oversized_files": sorted(skipped),
        "fixture_definitions": fixtures,
        "usefixtures_call_sites": marks,
        "cached_getters": sum(map(len, members.values())),
        "matched_sites": len(pairs),
        "receiver_sites": sum(row[-1] for row in pairs),
        "sites": hits,
        "histories": histories,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bare_repo", type=Path)
    parser.add_argument(
        "--tip", action="append", help="Use the exact cutoff commit from the ledger"
    )
    parser.add_argument(
        "--reverse-files", action="store_true", help="Reverse source traversal for verification"
    )
    args = parser.parse_args()
    if git(args.bare_repo, "rev-parse", "--is-bare-repository").strip() != b"true":
        parser.error("supply a bare object database")
    tips = args.tip or [
        git(args.bare_repo, "rev-list", "--first-parent", "-1", "--before=" + cutoff, "HEAD")
        .decode()
        .strip()
        for cutoff in CUTOFFS
    ]
    if any(tip and not re.fullmatch("[0-9a-f]{40}", tip) for tip in tips):
        parser.error("tips must be complete Git commit IDs")
    print(
        json.dumps(
            [
                screen(args.bare_repo, tip, reverse_files=args.reverse_files) if tip else None
                for tip in tips
            ],
            sort_keys=True,
            indent=2,
        )
    )

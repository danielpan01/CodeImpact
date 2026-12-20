"""Bounded source screen over local bare objects. No upstream execution or imports."""

import ast
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES
from codeimpact.real_evaluate import require
from scripts.search_annotation_impact import CUTOFF, signatures
from scripts.search_fixture_receivers import git, inventory, objects, parse

DATA = Path(__file__).resolve().parents[1] / "datasets/postponed-imports-v1"
LIMIT = 200


def repositories():
    for line in (DATA / "PROTOCOL.md").read_text().splitlines():
        if line.startswith("| ") and "/" in line:
            _, repo, branch, tip, _ = map(str.strip, line.split("|"))
            yield repo, branch, tip


def definitions(tree):
    binds = set()
    postponed = False
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and not stmt.level:
            if stmt.module == "__future__":
                postponed |= any(a.name == "annotations" for a in stmt.names)
            if stmt.module == "typing":
                binds.update((a.name, a.asname or a.name) for a in stmt.names)
    if not postponed:
        return None
    uses = {}
    for fn in tree.body:
        if isinstance(fn, ast.FunctionDef):
            uses[fn.name] = {
                x.id
                for hint in [
                    fn.returns,
                    *(a.annotation for a in ast.walk(fn.args) if isinstance(a, ast.arg)),
                ]
                if hint is not None
                for x in ast.walk(hint)
                if isinstance(x, ast.Name)
            }
    return binds, uses, signatures(tree)


@lru_cache(maxsize=96)
def facts(repo, oid):
    tree = parse(objects(repo, [oid])[0][1])
    return definitions(tree) if tree else None


def screen(repo, old, new):
    for files in (old, new):
        sizes = [size for _, size in files.values()]
        if (
            len(files) > 300
            or sum(sizes) > MAX_TOTAL_BYTES
            or max(sizes, default=0) > MAX_FILE_BYTES
        ):
            return "limits"
    result = []
    reason = 0
    for path in sorted(old.keys() & new.keys()):
        if (
            old[path] == new[path]
            or is_test_file(path)
            or path.endswith("/__init__.py")
            or "/" not in path
        ):
            continue
        init = path.rsplit("/", 1)[0] + "/__init__.py"
        if init not in old or init not in new:
            continue
        reason = max(reason, 1)
        a, b = [facts(repo, files[path][0]) for files in (old, new)]
        if not a or not b:
            continue
        reason = max(reason, 2)
        delta = {local for _, local in a[0] ^ b[0]}
        if not delta:
            continue
        reason = max(reason, 3)
        for name in sorted(a[2].keys() & b[2].keys()):
            left, right = a[2][name], b[2][name]
            if left[0] == right[0] or left[1] != right[1]:
                continue
            names = sorted(delta & (a[1][name] | b[1][name]))
            if names:
                result.append(
                    {
                        "target": path + "::" + name,
                        "names": names,
                        "base": left[2],
                        "head": right[2],
                    }
                )
    return (
        result
        or ["no_child_edit", "not_postponed_on_both", "no_typing_delta", "no_matching_function"][
            reason
        ]
    )


def pairs(repo, tip):
    require(git(repo, "rev-parse", "--is-bare-repository").strip() == b"true", "Not bare")
    start = (
        git(repo, "rev-list", "--first-parent", "--before=" + CUTOFF, "-1", tip).decode().strip()
    )
    revisions = (
        git(repo, "rev-list", "--first-parent", f"-{LIMIT + 1}", start).decode().splitlines()
    )
    if len(revisions) <= LIMIT:
        last = git(repo, "cat-file", "commit", revisions[-1]).split(b"\n\n", 1)[0]
        require(b"\nparent " not in last, "Incomplete history")
    head_files = inventory(repo, start)[0]
    for head, base in pairwise(revisions):
        base_files = inventory(repo, base)[0]
        yield dict(head=head, base=base, screen=screen(repo, base_files, head_files))
        head_files = base_files

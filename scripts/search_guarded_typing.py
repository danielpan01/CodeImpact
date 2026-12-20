"""First-parent source screen. Bare objects only, without invoking the analyzer."""

import ast
from functools import lru_cache
from itertools import pairwise

from codeimpact.discovery import is_test_file
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES
from codeimpact.real_evaluate import require
from scripts import evaluate_fixed_budget as budget
from scripts.search_annotation_impact import CUTOFF, signatures
from scripts.search_fixture_receivers import git, inventory, objects, parse

DATA = budget.ROOT / "datasets/guarded-typing-v1"
LIMIT = 200


def repositories():
    for line in (DATA / "PROTOCOL.md").read_text().splitlines():
        if line.startswith("| ") and "/" in line:
            _, repo, branch, tip, _ = map(str.strip, line.split("|"))
            yield repo, branch, tip


def bindings(body):
    for stmt in body:
        if isinstance(stmt, ast.ImportFrom) and stmt.module == "typing" and not stmt.level:
            for alias in stmt.names:
                yield alias.asname or alias.name, alias.name
        if isinstance(stmt, ast.Import):
            for alias in stmt.names:
                if alias.name == "typing":
                    yield alias.asname or alias.name, "*"


def definitions(tree):
    if not any(
        isinstance(n, ast.ImportFrom)
        and n.module == "__future__"
        and any(a.name == "annotations" for a in n.names)
        for n in tree.body
    ):
        return None
    live = list(bindings(tree.body))
    guards = {"TYPE_CHECKING"}
    guards.update(name for name, member in live if member == "TYPE_CHECKING")
    guards.update(name + ".TYPE_CHECKING" for name, member in live if member == "*")
    hidden = []
    for n in tree.body:
        if isinstance(n, ast.If) and ast.unparse(n.test) in guards:
            hidden.extend(bindings(n.body))
    uses = {}
    for n in tree.body:
        if (
            isinstance(n, ast.FunctionDef)
            and n.name.startswith("_")
            and not n.name.startswith("__")
        ):
            args = n.args
            hints = [
                n.returns,
                *(
                    a.annotation
                    for a in (
                        *args.posonlyargs,
                        *args.args,
                        *args.kwonlyargs,
                        args.vararg,
                        args.kwarg,
                    )
                    if a
                ),
            ]
            uses[n.name] = set()
            for hint in hints:
                if hint is None:
                    continue
                for x in ast.walk(hint):
                    for local, member in live + hidden:
                        if isinstance(x, ast.Name) and x.id == local and member != "*":
                            uses[n.name].add((local, member))
                        if (
                            isinstance(x, ast.Attribute)
                            and isinstance(x.value, ast.Name)
                            and x.value.id == local
                            and member == "*"
                        ):
                            uses[n.name].add((local, x.attr))
    return live, hidden, uses, signatures(tree)


@lru_cache(maxsize=64)
def facts(repo, oid):
    tree = parse(objects(repo, [oid])[0][1])
    return definitions(tree) if tree else None


def origins(bindings, uses):
    return {
        member for local, member in uses if (local, member) in bindings or (local, "*") in bindings
    }


def screen(repo, old, new):
    for files in (old, new):
        sizes = [v[1] for v in files.values()]
        if (
            len(files) > 300
            or sum(sizes) > MAX_TOTAL_BYTES
            or max(sizes, default=0) > MAX_FILE_BYTES
        ):
            return "limits"
    step = 0
    leads = []
    for p in sorted(old.keys() & new.keys()):
        if is_test_file(p) or old[p] == new[p]:
            continue
        step = max(step, 1)
        a, b = [facts(repo, x[p][0]) for x in (old, new)]
        if not a or not b:
            continue
        step = max(step, 2)
        if not a[0] or not b[1]:
            continue
        step = max(step, 3)
        for name in sorted(a[2].keys() & b[2].keys() & a[3].keys() & b[3].keys()):
            before, after = a[3][name], b[3][name]
            moved = (origins(a[0], a[2][name]) & origins(b[1], b[2][name])) - origins(
                b[0], b[2][name]
            )
            if moved and before[1] == after[1]:
                leads.append(
                    dict(
                        target=p + "::" + name,
                        members=sorted(moved),
                        base=before[2],
                        head=after[2],
                        changed_header=before[0] != after[0],
                    )
                )
    return (
        leads
        or [
            "no_production_edit",
            "not_postponed_on_both",
            "no_guarded_import",
            "no_matching_private_function",
        ][step]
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

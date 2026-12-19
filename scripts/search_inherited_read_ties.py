"""Screen first-parent histories from local bare Git objects, without ranking."""

import ast
from dataclasses import dataclass
from pathlib import Path

from codeimpact.discovery import is_test_file
from codeimpact.evaluate import discover_tests
from codeimpact.models import Snapshot
from codeimpact.real_evaluate import require
from scripts.search_fixture_receivers import git, objects, parse
from scripts.search_inherited_members import CUTOFF, LIMIT, Tree, snapshot

ROSTER = (
    ("c0fec0de/anytree", "main"),
    ("caesar0301/treelib", "master"),
    ("python-visualization/branca", "main"),
    ("magmax/python-inquirer", "main"),
    ("wtforms/wtforms", "main"),
)


@dataclass
class Leads:
    data: dict[tuple[str, str], str]
    names: set[str]


def describe(tree):
    data, names = {}, set()
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for s in cls.body:
            if isinstance(s, (ast.Assign, ast.AnnAssign)) and s.value is not None:
                for t in s.targets if isinstance(s, ast.Assign) else [s.target]:
                    if isinstance(t, ast.Name):
                        data[cls.name, t.id] = ast.dump(s)
            if isinstance(s, ast.FunctionDef) and any(
                isinstance(d, ast.Name)
                and d.id == "property"
                or isinstance(d, ast.Attribute)
                and d.attr == "property"
                for d in s.decorator_list
            ):
                data[cls.name, s.name] = ast.dump(s)
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load):
            names.add(n.attr)
        if isinstance(n, ast.Call) and len(n.args) >= 2 and isinstance(n.args[1], ast.Constant):
            if isinstance(n.args[1].value, str):
                names.add(n.args[1].value)
    return Leads(data, names)


def tree_at(repo, rev, cache, details, reverse):
    tree = snapshot(repo, rev, cache, reverse)
    if tree.reason:
        return tree
    missing = sorted({oid for oid, _ in tree.files.values()} - details.keys(), reverse=reverse)
    if missing:
        for oid, raw in objects(repo, missing):
            details[oid] = describe(parse(raw))
    if sum(s.tests for p, s in tree.modules.items() if is_test_file(p)) > 250:
        paths = sorted(tree.files)
        raw_files = objects(repo, [tree.files[p][0] for p in paths])
        sources = {p: data.decode() for p, (_, data) in zip(paths, raw_files, strict=True)}
        if len(discover_tests(Snapshot(files=sources))) > 250:
            tree.reason = "label_budget"
    return tree


def screen(old: Tree, new: Tree, details):
    paths = sorted(
        p for p in old.files.keys() | new.files.keys() if old.files.get(p) != new.files.get(p)
    )
    if not paths:
        return {"reason": "no_python_edit"}
    row = {"paths": paths}
    if old.reason or new.reason:
        return row | {"reason": old.reason or new.reason}
    edits = []
    for p in paths:
        if p not in old.modules or p not in new.modules or is_test_file(p):
            continue
        before, after = old.modules[p].classes, new.modules[p].classes
        a, b = [details[t.files[p][0]].data for t in [old, new]]
        for cls in sorted(before.keys() & after.keys()):
            for attr in sorted(before[cls] | after[cls]):
                if (
                    attr not in before[cls]
                    or attr not in after[cls]
                    or a.get((cls, attr)) != b.get((cls, attr))
                ):
                    edits.append((p, cls, attr))
    if not edits:
        return row | {"reason": "no_eligible_member_edit"}
    leads = []
    for p, cls, attr in edits:
        for path, child in sorted(old.subclasses(cls) & new.subclasses(cls)):
            if any(attr in t.modules[path].classes[child] for t in (old, new)):
                continue
            leads.append([f"{p}::{cls}.{attr}", f"{path}::{child}"])
    if not leads:
        return row | {"reason": "no_surviving_inheritor"}
    # Intentional overapproximation. Review actual unchanged definitions,
    # alias and receiver bindings, control flow and the sibling separately.
    for t in (old, new):
        names = set()
        for p, s in t.modules.items():
            if is_test_file(p):
                if s.sites:
                    names.add("*")
                names.update(details[t.files[p][0]].names)
        if "*" not in names:
            leads = [pair for pair in leads if pair[0].rsplit(".", 1)[-1] in names]
    return row | (
        {"reason": "review", "leads": sorted(leads)} if leads else {"reason": "no_test_read"}
    )


def history(repo: Path, tip: str, *, reverse=False, stop=LIMIT):
    require(1 <= stop <= LIMIT, "Invalid search bound")
    start = (
        git(repo, "rev-list", "--first-parent", "-1", "--before=" + CUTOFF, tip).decode().strip()
    )
    if not start:
        return
    revs = (
        git(repo, "rev-list", "--first-parent", f"--max-count={stop + 1}", start)
        .decode()
        .splitlines()
    )
    cache, details = {}, {}
    new = tree_at(repo, start, cache, details, reverse)
    for head, base in zip(revs, revs[1:], strict=False):
        old = tree_at(repo, base, cache, details, reverse)
        yield {"head": head, "base": base, **screen(old, new, details)}
        new = old

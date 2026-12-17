"""Recompute the inherited-member candidate screen from bare Git data only."""

import ast
from dataclasses import dataclass, field
from pathlib import Path

from codeimpact.discovery import is_test_file, mixed_case_methods
from codeimpact.models import MAX_FILE_BYTES, MAX_TOTAL_BYTES
from codeimpact.real_evaluate import require
from scripts.search_fixture_receivers import git, inventory, objects, parse

LIMIT = 300
CUTOFF = "2025-12-31T23:59:59Z"


@dataclass
class Source:
    classes: dict[str, set[str]] = field(default_factory=dict)
    parents: dict[str, set[str]] = field(default_factory=dict)
    sites: list[str] = field(default_factory=list)
    tests: int = 0


def describe(tree: ast.Module) -> Source:
    """Over-approximate leads. A later source trace checks the actual dispatch."""
    result = Source()
    aliases = {
        n.asname: n.name
        for s in tree.body
        if isinstance(s, ast.ImportFrom)
        for n in s.names
        if n.asname
    }
    for cls in tree.body:
        if not isinstance(cls, ast.ClassDef):
            continue
        bases = set()
        for node in cls.bases:
            if isinstance(node, ast.Subscript):
                node = node.value
            if isinstance(node, (ast.Name, ast.Attribute)):
                name = node.id if isinstance(node, ast.Name) else node.attr
                bases.update((name, aliases.get(name, name)))
        result.parents.setdefault(cls.name, set()).update(bases)
        names = result.classes.setdefault(cls.name, set())
        for stmt in cls.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                names.add(stmt.name)
            if isinstance(stmt, (ast.AnnAssign, ast.Assign)) and stmt.value is not None:
                targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
                names.update(t.id for t in targets if isinstance(t, ast.Name))
    mixed = mixed_case_methods(tree)
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
            n.name.startswith("test_") or n in mixed
        ):
            result.tests += 1
        if isinstance(n, ast.Call):
            f = n.func
            name = (
                f.attr
                if isinstance(f, ast.Attribute)
                else aliases.get(f.id, f.id)
                if isinstance(f, ast.Name)
                else ""
            )
            if name in {"dir", "getmembers", "getmembers_static"}:
                result.sites.append(f"{n.lineno}:{name}")
    return result


@dataclass
class Tree:
    files: dict[str, tuple[str, int]]
    modules: dict[str, Source]
    reason: str = ""

    def subclasses(self, root):
        names = {root}
        children = set()
        while True:
            prior = len(names)
            for path, source in self.modules.items():
                for cls, parents in source.parents.items():
                    if parents & names:
                        children.add((path, cls))
                        names.add(cls)
            if len(names) == prior:
                return children


def snapshot(repo: Path, rev: str, cache: dict, reverse: bool) -> Tree:
    files, lic = inventory(repo, rev)
    if not lic:
        return Tree(files, {}, "missing_root_license")
    if (
        len(files) > 300
        or sum(size for _, size in files.values()) > MAX_TOTAL_BYTES
        or any(size > MAX_FILE_BYTES for _, size in files.values())
    ):
        return Tree(files, {}, "snapshot_limit")
    missing = sorted({oid for oid, _ in files.values()} - cache.keys(), reverse=reverse)
    if missing:
        for ref, (oid, raw) in zip(missing, objects(repo, missing), strict=True):
            require(oid == ref and raw is not None, "Missing source blob")
            tree = parse(raw)
            cache[oid] = describe(tree) if tree is not None else None
    modules = {p: cache[files[p][0]] for p in sorted(files, reverse=reverse)}
    if any(s is None for s in modules.values()):
        return Tree(files, {}, "unsupported_source")
    count = sum(s.tests for path, s in modules.items() if is_test_file(path))
    if count < 2:
        return Tree(files, modules, "fewer_than_two_tests")
    if count > 400:
        # The broad count can include nested definitions outside discovery.
        from codeimpact.evaluate import discover_tests
        from codeimpact.models import Snapshot

        entries = sorted(files)
        raw_files = objects(repo, [files[p][0] for p in entries])
        sources = {p: data.decode() for p, (_, data) in zip(entries, raw_files, strict=True)}
        if len(discover_tests(Snapshot(files=sources))) > 400:
            return Tree(files, modules, "label_budget")
    return Tree(files, modules)


def screen(old: Tree, new: Tree):
    paths = sorted(
        p for p in old.files.keys() | new.files.keys() if old.files.get(p) != new.files.get(p)
    )
    if not paths:
        return {"reason": "no_python_edit"}
    row = {"paths": paths}
    if old.reason or new.reason:
        return row | {"reason": old.reason or new.reason}
    edits = []
    for path in paths:
        if path not in old.modules or path not in new.modules:
            continue
        a, b = old.modules[path].classes, new.modules[path].classes
        for cls in sorted(a.keys() & b.keys()):
            for attr in sorted(a[cls] ^ b[cls]):
                edits.append((path, cls, attr, "added" if attr in b[cls] else "removed"))
    if not edits:
        return row | {"reason": "no_member_delta"}
    leads = []
    for path, cls, attr, op in edits:
        for p, child in sorted(old.subclasses(cls) & new.subclasses(cls)):
            if attr in old.modules[p].classes[child] or attr in new.modules[p].classes[child]:
                continue
            leads.append([f"{path}::{cls}.{attr}", op, f"{p}::{child}"])
    if not leads:
        return row | {"reason": "no_surviving_inheritor"}
    row["leads"] = leads
    for side, info in (("base", old), ("head", new)):
        sites = sorted(f"{p}:{site}" for p, s in info.modules.items() for site in s.sites)
        if not sites:
            return row | {"reason": "no_enumeration"}
        row[side + "_sites"] = sites
    return row | {"reason": "review"}


def history(repo, tip, *, reverse=False, stop=LIMIT):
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
    cache = {}
    new = snapshot(repo, start, cache, reverse)
    for head, base in zip(revs, revs[1:], strict=False):
        old = snapshot(repo, base, cache, reverse)
        yield {"head": head, "base": base, **screen(old, new)}
        new = old

"""Inert inputs, syntax limits and wire format for case-owner-v1.

The two lookups have separate namespaces, walks and write inventories.
This module neither resolves a name nor approves a recommendation.
"""

import ast
from dataclasses import dataclass

from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import span
from scripts.meridian_ownership import source_text
from scripts.scope_study import ROOT, checked

VERSION = "case-owner-v1"
CASE = "datasets/safe-runner-v1/unittest/case.py.txt"
FRAMEWORK = "45bac6d80a4fc3a0dea8340a80681e30b263f017b4a5002cb8f489a632e0f987"
SOURCE = (ROOT / CASE).parent
DEPTH = 6
BOUND = 32
MAX_TEXT = 150_000
MAX_NODES = 10_000


@dataclass(frozen=True)
class Query:
    """A member spelled in the receiver class's own lexical scope."""

    path: str
    receiver: str
    member: str
    instance: bool = True


def framework():
    # Never resolve unittest against the host interpreter or a target path.
    return ast.parse(checked(SOURCE, "case.py.txt", FRAMEWORK))


def bounded(files):
    return len(files) <= BOUND and sum(map(len, files.values())) <= MAX_TEXT


def header(files, side, query):
    require(side in ("base", "head"), "Unknown revision")
    require(type(query.instance) is bool, "Unknown receiver")
    require(
        all(x.isidentifier() and len(x) <= 256 for x in (query.receiver, query.member)),
        "Invalid member",
    )
    return dict(
        revision=side,
        identity=canonical_hash([side, files]) if bounded(files) else None,
        path=query.path,
        receiver=query.receiver,
        spelling=query.member,
        instance=query.instance,
    )


def reject(request, reason):
    return dict(**request, kind="unknown", reason=reason)


def phase(path, receiver, owner, writer):
    return dict(source=path, receiver=receiver, method=owner + "." + writer.name, site=span(writer))


def record(request, key, lineage, framework_used, declarations, phases, winner):
    if winner is None:
        return reject(request, "Missing member")
    kind, owner, writer, node = winner
    return dict(
        **request,
        key=key,
        lineage=[[c.name, span(c)] for c in lineage],
        framework=FRAMEWORK if framework_used else None,
        declarations=declarations,
        phases=phases,
        kind=kind,
        owner=owner,
        writer=writer,
        site=span(node),
    )


def literal(n):
    return isinstance(n, ast.Constant) and n.value is not Ellipsis


def simple_writer(fn):
    """Only a plain one-receiver hook with literal attribute writes or pass."""
    a = fn.args
    require(
        not fn.decorator_list
        and len(a.args) == 1
        and not (a.posonlyargs or a.vararg or a.kwarg or a.defaults or a.kwonlyargs),
        "Unsupported hook signature",
    )
    for stmt in fn.body:
        if isinstance(stmt, ast.Pass) or (
            isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
            and isinstance(stmt.value.value, str)
        ):
            continue
        require(
            isinstance(stmt, ast.Assign)
            and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Attribute)
            and isinstance(stmt.targets[0].value, ast.Name)
            and stmt.targets[0].value.id == a.args[0].arg
            and not stmt.targets[0].attr.endswith("__")
            and literal(stmt.value),
            "Unknown hook effect",
        )


def module(files, path, *, launcher=False):
    """Filter eager syntax. The frozen process proof separately binds the vector
    expressions and verifies the typed launcher header and script arguments.
    """
    require(
        bounded(files),
        "Inventory bound",
    )
    source_text(files[path])
    root = ast.parse(files[path])
    require(sum(1 for _ in ast.walk(root)) <= MAX_NODES, "Syntax bound")
    for node in root.body:
        if isinstance(node, ast.Expr) and literal(node.value):
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            require(
                not getattr(node, "level", 0) and all(a.name != "*" for a in node.names),
                "Unresolved import",
            )
            continue
        if launcher and node is root.body[-1] and isinstance(node, ast.If):
            # Its inert __main__ guard is a prerequisite of the inherited proof.
            continue
        require(isinstance(node, ast.ClassDef), "Module rebinding or executable startup")
        require(
            not node.decorator_list
            and not node.type_params
            and not node.keywords
            and len(node.bases) <= 1
            and len(node.body) <= 128,
            "Dynamic class",
        )
        for stmt in node.body:
            if isinstance(stmt, ast.Pass) or isinstance(stmt, ast.Expr) and literal(stmt.value):
                continue
            if isinstance(stmt, ast.Assign):
                require(
                    len(stmt.targets) == 1
                    and isinstance(stmt.targets[0], ast.Name)
                    and (literal(stmt.value) or launcher),
                    "Unknown class value",
                )
                name = stmt.targets[0].id
            else:
                require(
                    isinstance(stmt, ast.FunctionDef) and not stmt.type_params, "Dynamic member"
                )
                name = stmt.name
                if name == "__init_subclass__":
                    # Even a sibling class can trigger a parent hook during import.
                    simple_writer(stmt)
                require(
                    not stmt.decorator_list
                    or (
                        len(stmt.decorator_list) == 1
                        and isinstance(stmt.decorator_list[0], ast.Name)
                        and stmt.decorator_list[0].id in ("staticmethod", "classmethod")
                    ),
                    "Unknown descriptor",
                )
                a = stmt.args
                require(
                    all(x is None or literal(x) for x in (*a.defaults, *a.kw_defaults)),
                    "Eager default",
                )
                if not launcher:
                    require(
                        stmt.returns is None
                        and not any(x.annotation for x in ast.walk(a) if isinstance(x, ast.arg)),
                        "Unsupported annotation",
                    )
            require(
                name not in ("staticmethod", "classmethod", "__debug__")
                and (
                    not name.endswith("__")
                    or isinstance(stmt, ast.FunctionDef)
                    and name in ("__init__", "__init_subclass__")
                ),
                "Dynamic or compiler-owned member",
            )
    return root


def shadow(files):
    return any(segment in {"unittest", "unittest.py"} for p in files for segment in p.split("/"))


def bindings(tree):
    """Syntax only. Both consumers resolve the original declaration nodes."""
    seen = {"object", "staticmethod", "classmethod", "__builtins__", "__debug__"}
    limit = len(seen) + 128
    for stmt in tree.body:
        if isinstance(stmt, ast.ClassDef):
            names = [(stmt.name, None)]
        elif isinstance(stmt, (ast.ImportFrom, ast.Import)):
            names = [(a.asname or a.name.split(".")[0], a) for a in stmt.names]
        else:
            continue
        for key, alias in names:
            require(key not in seen, "Competing module binding")
            require(len(seen) < limit, "Module binding bound")
            seen.add(key)
            yield key, stmt, alias


def selector(sid):
    path, qual = sid.split("::")
    receiver, member = qual.split(".")
    return Query(path, receiver, member)

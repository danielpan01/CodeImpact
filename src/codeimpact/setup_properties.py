"""Bounded inherited property loads on fresh unittest setUp receivers."""

import ast
from copy import copy
from typing import TYPE_CHECKING

from codeimpact.cached_registration import ordinary_args
from codeimpact.construction_members import Owner
from codeimpact.discovery import shadows_unittest, unittest_base
from codeimpact.equality import body
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _support
from codeimpact.partial_bindings import PartialBindings, dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

# The audited tree context covers imports, allocation, special-method
# traps, parent descriptors and attachment hooks. The setup statements
# and individual loads are deliberately outside these fingerprints.
# See datasets/setup-properties-v1/README.md.
_TREE_CONTEXTS = {
    "a0626d8a0ee25d4f123feaa39bbd906c9aaa50f00dcb2966a7216d9f89d7d4ec",
    "dec030451e60e9ff9f9b726dfbbc1b7d5a8cec920230a7c58ebfd2de9051987a",
}


def _method(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.FunctionDef)
        and not node.decorator_list
        and ordinary_args(node, 1)
        and node.args.args[0].arg == "self"
    )


def _load(fn: ast.FunctionDef) -> ast.Attribute | None:
    match body(fn):
        case [
            ast.Assign(
                targets=[ast.Name()],
                value=ast.Attribute(value=ast.Attribute(value=ast.Name(id="self"))) as read,
            )
        ]:
            return read
    return None


def _context(b: PartialBindings, path: str, case: ast.ClassDef) -> bool:
    tree = copy(b.trees[path])
    masked = copy(case)
    tree.body = [masked if n is case else n for n in tree.body]
    masked.body = []
    for n in case.body:
        if isinstance(n, ast.FunctionDef) and (n.name == "setUp" or _load(n)):
            n = copy(n)
            n.body = []
        masked.body.append(n)
    return _support(b.trees | {path: tree}) in _TREE_CONTEXTS


def _parent(b: PartialBindings, path: str, child: ast.ClassDef) -> Owner | None:
    """Follow only unique same-name explicit imports, including package exports."""
    if len(child.bases) != 1 or not isinstance(child.bases[0], ast.Name):
        return None
    name = child.bases[0].id
    node = b.binding(path, name, child)
    for _ in range(3):
        if not isinstance(node, ast.ImportFrom) or name not in b.imports[path]:
            break
        target, declaration = b.imports[path][name]
        module, _, exported = target.rpartition(".")
        if declaration is not node or exported != name or module not in b.modules:
            return None
        path = b.modules[module]
        node = b.binding(path, name)
    if isinstance(node, ast.ClassDef) and not (node.bases or node.keywords or node.decorator_list):
        return Owner(path, node)
    return None


def _plain(tree: ast.Module, parent: Owner, child: ast.ClassDef, case: ast.ClassDef) -> bool:
    # A closed single-file layout with object allocation and no setters,
    # other initialization, mutable descriptors or class construction hooks.
    return (
        len(tree.body) == 4
        and isinstance(tree.body[0], ast.Import)
        and ast.unparse(tree.body[0]) == "import unittest"
        and tree.body[1:] == [parent.node, child, case]
        and not {"property", "super", "unittest", "self"}.intersection(
            {parent.node.name, child.name, case.name}
        )
        and not (
            parent.node.type_params or child.type_params or child.keywords or child.decorator_list
        )
        and len(child.body) == 1
        and isinstance(child.body[0], ast.Pass)
        and len(parent.node.body) == 1
        and len({fn.name for fn in case.body if isinstance(fn, ast.FunctionDef)}) == len(case.body)
        and all(
            isinstance(fn, ast.FunctionDef)
            and _method(fn)
            and (fn.name == "setUp" or (fn.name.startswith("test") and _load(fn) is not None))
            for fn in case.body
        )
    )


def _roots(setup: ast.FunctionDef, case: ast.ClassDef, child: ast.ClassDef, tree: bool) -> set[str]:
    """Check the entire setup, including operations after the candidate assignment."""
    statements = body(setup)
    if statements and isinstance(statements[0], ast.Expr):
        if ast.unparse(statements[0]) not in {
            "super().setUp()",
            f"super({case.name}, self).setUp()",
        }:
            return set()
        statements = statements[1:]
    if not 1 <= len(statements) <= 8:
        return set()
    assigned: set[str] = set()
    roots: set[str] = set()
    for stmt in statements:
        match stmt:
            case ast.Assign(
                targets=[ast.Attribute(value=ast.Name(id="self"), attr=field)],
                value=ast.Call(func=ast.Name(id=cls), args=args, keywords=kw),
            ) if cls == child.name and not field.startswith("_") and field not in assigned:
                if tree:
                    if (
                        len(args) != 1
                        or not isinstance(args[0], ast.Constant)
                        or type(args[0].value) is not str
                    ):
                        return set()
                elif args or kw:
                    return set()
                # Each parent must already exist. Edges to older objects
                # cannot cycle. Attaching a fresh child changes its own
                # parent and the older object's children, never its parent.
                match kw:
                    case []:
                        roots.add(field)
                    case [
                        ast.keyword(
                            arg="parent", value=ast.Attribute(value=ast.Name(id="self"), attr=prior)
                        )
                    ] if prior in assigned:
                        pass
                    case _:
                        return set()
                assigned.add(field)
            case _:
                return set()
    return roots


def _operation(fn: ast.FunctionDef, tree: bool) -> ast.Return | None:
    if (
        fn.name.startswith("_")
        or not ordinary_args(fn, 1)
        or fn.args.args[0].arg != "self"
        or [dotted(d) for d in fn.decorator_list] != ["property"]
    ):
        return None
    statements = body(fn)
    if not tree:
        match statements:
            case [ast.Return(value=ast.Constant()) as ret]:
                return ret
        return None
    # The audited parent getter returns None for the fresh unlinked root.
    # Allow a direct test or a single local copy of that same attribute.
    guard = "self.parent"
    if len(statements) == 3:
        match statements[0]:
            case ast.Assign(targets=[ast.Name(id=alias)], value=value) if dotted(value) == guard:
                guard = alias
                statements = statements[1:]
    match statements:
        case [
            ast.If(
                test=ast.Compare(left=left, ops=[ast.Is()], comparators=[ast.Constant(value=None)]),
                body=[ast.Return() as ret],
                orelse=[],
            ),
            ast.Return(),
        ] if dotted(left) == guard:
            if ast.unparse(ret) in {"return tuple()", "return ()"}:
                return ret
    return None


def setup_property_reads(index: "Index") -> set[tuple[str, str]]:
    b = index.partials
    if (
        not b
        or len(index.sources) > 64
        or len(b.trees) != len(index.sources)
        or shadows_unittest(index.sources)
    ):
        return set()
    candidates = []
    for path, module in b.trees.items():
        for case in module.body:
            if not (
                isinstance(case, ast.ClassDef)
                and len(case.bases) == 1
                and unittest_base(case.bases[0])
                and not (case.keywords or case.decorator_list or case.type_params)
                and b.binding(path, case.name) is case
            ):
                continue
            for fn in case.body:
                if isinstance(fn, ast.FunctionDef) and fn.name == "setUp" and _method(fn):
                    candidates.append((path, case, fn))
                    if len(candidates) > 8:
                        return set()

    reads = set()
    for path, case, setup in candidates:
        statements = body(setup)
        first = next((s for s in statements if isinstance(s, ast.Assign)), None)
        if (
            not first
            or not isinstance(first.value, ast.Call)
            or not isinstance(first.value.func, ast.Name)
        ):
            continue
        child = b.binding(path, first.value.func.id, case)
        if not isinstance(child, ast.ClassDef) or not (parent := _parent(b, path, child)):
            continue
        tree = len(b.trees) > 1
        if tree:
            if not _context(b, path, case) or not any(
                isinstance(n, ast.FunctionDef) and n.name == "__new__" for n in child.body
            ):
                continue
        elif not _plain(b.trees[path], parent, child, case):
            continue
        roots = _roots(setup, case, child, tree)
        for fn in case.body:
            if not isinstance(fn, ast.FunctionDef) or not _method(fn):
                continue
            source = f"{path}::{case.name}.{fn.name}"
            if source not in index.nodes or index.nodes[source].kind != "test":
                continue
            site = _load(fn)
            if (
                not site
                or not isinstance(site.value, ast.Attribute)
                or site.value.attr not in roots
            ):
                continue
            target = parent.method(site.attr)
            getter = index.syntax.get(target)
            if not isinstance(getter, ast.FunctionDef) or not (ret := _operation(getter, tree)):
                continue
            index.add_edge(
                source,
                target,
                "module",
                f"{ast.unparse(site)} reads inherited property {parent.node.name}.{site.attr} "
                f"on the setUp receiver, reaching {parent.path}:{ret.lineno}",
                SourceLocation(
                    path=path, line=site.lineno, end_line=site.end_lineno or site.lineno
                ),
            )
            reads.add((source, target))
    return reads

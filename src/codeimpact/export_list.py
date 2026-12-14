"""Test-scoped module evidence for a guarded type check of a literal __all__."""

import ast
import sys
from typing import TYPE_CHECKING, NamedTuple

from codeimpact.additive_exports import passive_statement
from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body
from codeimpact.explicit_reexports import literal_assignment
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _support
from codeimpact.partial_bindings import PartialBindings

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


class Read(NamedTuple):
    parent: str
    target: str
    names: tuple[str, ...]


def _site(fn: ast.FunctionDef) -> tuple[str, ast.Attribute] | None:
    # Require the complete body. In particular, no later local binding can
    # shadow the module, hasattr, isinstance or list throughout this scope.
    if fn.decorator_list or not ordinary_args(fn, 0):
        return None
    match body(fn):
        case [
            ast.Assert(
                test=ast.Call(
                    func=ast.Name(id="hasattr"),
                    keywords=[],
                    args=[ast.Name(id=first), ast.Constant(value="__all__")],
                ),
                msg=None,
            ),
            ast.Assert(
                test=ast.Call(
                    func=ast.Name(id="isinstance"),
                    keywords=[],
                    args=[
                        ast.Attribute(value=ast.Name(id=second), attr="__all__") as read,
                        ast.Name(id="list"),
                    ],
                ),
                msg=None,
            ),
        ] if first == second:
            return first, read
    return None


def _passive(
    b: PartialBindings,
    client: str,
    fn: ast.FunctionDef,
    binding: ast.ImportFrom,
    parent: str,
    child: str,
    name: str,
) -> bool:
    """A closed three-file package with only literal exports and inert peers."""
    if set(b.trees) != {parent, child, client}:
        return False
    for stmt in b.trees[parent].body:
        if passive_statement(stmt):
            continue
        match stmt:
            case ast.ImportFrom(
                level=1, module=None, names=[ast.alias(name=part, asname=None)]
            ) if part == name:
                continue
        return False
    if not all(
        passive_statement(s) or isinstance(s, ast.Assign) and literal_assignment(s)
        for s in b.trees[child].body
    ):
        return False
    for node in b.trees[client].body:
        if node is fn or node is binding or passive_statement(node):
            continue
        if not (
            isinstance(node, ast.FunctionDef)
            and node.name.startswith("test_")
            and ordinary_args(node, 0)
            and not node.decorator_list
        ):
            return False
        # A sibling may compare a plain exported constant to a literal.
        match body(node):
            case [
                ast.Assert(
                    test=ast.Compare(
                        left=ast.Attribute(value=ast.Name(id=obj), attr=attr),
                        ops=[ast.Eq()],
                        comparators=[ast.Constant()],
                    ),
                    msg=None,
                )
            ] if obj == name and not attr.startswith("_") and b.binding(child, attr) is not None:
                continue
        return False
    return True


# Separately audited package initializers and test contexts. Omit only the
# structurally verified final assignment and reader. This allows a production
# projection with base tests, without ignoring a peer that might mutate the list.
INITIALIZERS = {
    "f6aaf0b32f142dfdb8c83927ddb165db745b5877b0608781122b38c43703e3b4",
    "3ee357e656dfd5150e53008384f8111a09d16bec86e900f9b4dc76b38a5cba50",
}
COLLECTIONS = {
    "2958bfdf94aeb2bdc96e75a498b4972981d8968c296381df6747050e75c05362",
    "b75cff7f4305b19bc242496d6adbb94d4176582bd2c8f775741bebd4d425d656",
}


def _audited(b: PartialBindings, root: str, child: str, client: str, fn: ast.FunctionDef) -> bool:
    package = {}
    peers = {}
    for path, tree in b.trees.items():
        if path.startswith(root + "/"):
            if path == child:
                tree = ast.Module(body=tree.body[:-1], type_ignores=[])
            package[path[len(root) + 1 :]] = tree
        else:
            if path == client:
                tree = ast.Module(body=[s for s in tree.body if s is not fn], type_ignores=[])
            peers[path] = tree
    return _support(package) in INITIALIZERS and _support(peers) in COLLECTIONS


def _resolve(
    b: PartialBindings, client: str, fn: ast.FunctionDef, name: str
) -> tuple[Read, int] | None:
    scope = b.scopes[client]
    if b.binding(client, fn.name) is not fn or any(
        scope.counts[n] or n in scope.blocked for n in ("hasattr", "isinstance", "list")
    ):
        return None
    binding = b.binding(client, name, fn)
    if not (
        isinstance(binding, ast.ImportFrom)
        and not binding.level
        and binding.module
        and binding.module.isidentifier()
        and binding.module not in sys.stdlib_module_names
        and len(binding.names) == 1
        and binding.names[0].asname is None
    ):
        return None
    root = binding.module
    parent = f"{root}/__init__.py"
    child = f"{root}/{name}/__init__.py"
    if (
        name.startswith("_")
        or client.startswith(root + "/")
        or b.modules.get(root) != parent
        or b.modules.get(f"{root}.{name}") != child
    ):
        return None
    table = b.binding(child, "__all__")
    if not (
        isinstance(table, ast.Assign)
        and table is b.trees[child].body[-1]
        and isinstance(table.value, ast.List)
        and literal_assignment(table)
    ):
        return None
    names = tuple(
        n.value
        for n in table.value.elts
        if isinstance(n, ast.Constant) and isinstance(n.value, str)
    )
    if (
        not names
        or len(set(names)) != len(names)
        or any(
            not n.isidentifier() or n.startswith("_") or b.binding(child, n, table) is None
            for n in names
        )
    ):
        return None
    if not (
        _passive(b, client, fn, binding, parent, child, name)
        or _audited(b, root, child, client, fn)
    ):
        return None
    return Read(parent + "::<module>", child + "::<module>", names), table.lineno


def export_reads(index: "Index") -> dict[str, Read]:
    b = index.partials
    if (
        not b
        or len(b.trees) > 64
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return {}
    reads = {}
    attempts = 0
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test" or "." in symbol.name:
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not (site := _site(fn)):
            continue
        attempts += 1
        if attempts > 8:
            break
        name, read = site
        if not (proof := _resolve(b, symbol.path, fn, name)):
            continue
        result, line = proof
        index.add_edge(
            sid,
            result.target,
            "module",
            f"{symbol.path}:{read.lineno} reads {name}.__all__ "
            f"assigned at {index.nodes[result.target].path}:{line}",
            SourceLocation(
                path=symbol.path, line=read.lineno, end_line=read.end_lineno or read.lineno
            ),
        )
        reads[sid] = result
    return reads

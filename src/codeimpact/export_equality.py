"""Ordered literal equality on a child package's stable export list."""

import ast
from typing import TYPE_CHECKING

from codeimpact import export_list
from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body
from codeimpact.export_list import Read
from codeimpact.models import SourceLocation

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _comparison(fn: ast.FunctionDef) -> tuple[str, ast.Attribute, tuple[str, ...]] | None:
    # Check the entire body, including possible later bindings of the package name.
    if fn.decorator_list or not ordinary_args(fn, 0):
        return None
    match body(fn):
        case [
            ast.Assert(
                test=ast.Compare(
                    left=ast.Attribute(value=ast.Name(id=name), attr="__all__") as read,
                    ops=[ast.Eq()],
                    comparators=[ast.List(elts=items)],
                ),
                msg=None,
            )
        ] if 1 <= len(items) <= 256:
            values = tuple(
                item.value
                for item in items
                if isinstance(item, ast.Constant) and isinstance(item.value, str)
            )
            if len(values) == len(items):
                return name, read, values
    return None


def export_reads(index: "Index") -> dict[str, Read]:
    guarded = export_list.export_reads(index)
    b = index.partials
    if (
        not b
        or len(b.trees) > 64
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return guarded

    # A guarded read already verified the import, initializer and all peer
    # tests in this snapshot. Reuse only that static binding, never the
    # execution or the evidence site of another test.
    verified = {}
    for sid, proof in guarded.items():
        client = index.nodes[sid].path
        guard = index.syntax[sid]
        if isinstance(guard, ast.FunctionDef) and (site := export_list._site(guard)):
            binding = b.binding(client, site[0], guard)
            if binding is not None:
                verified[binding] = proof

    attempts = 0
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test" or "." in symbol.name:
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not (comparison := _comparison(fn)):
            continue
        attempts += 1
        if attempts > 8:
            break
        name, read, expected = comparison
        client = symbol.path
        binding = b.binding(client, name, fn)
        if not isinstance(binding, ast.ImportFrom) or b.binding(client, fn.name) is not fn:
            continue
        if binding in verified:
            proof = verified[binding]
            table = b.binding(index.nodes[proof.target].path, "__all__")
            if not isinstance(table, ast.Assign):
                continue
            line = table.lineno
        else:
            # Standalone comparisons in a closed, passive package.
            resolved = export_list._resolve(b, client, fn, name)
            if resolved is None:
                continue
            proof, line = resolved
        # Both operands are builtin lists of exact strings. Tuple representations
        # preserve order, length and duplicates without invoking upstream code.
        index.add_edge(
            sid,
            proof.target,
            "module",
            f"{client}:{read.lineno} reads {name}.__all__ "
            f"assigned at {index.nodes[proof.target].path}:{line}, "
            f"ordered list equality is {proof.names == expected}",
            SourceLocation(path=client, line=read.lineno, end_line=read.end_lineno or read.lineno),
        )
        guarded[sid] = proof
    return guarded

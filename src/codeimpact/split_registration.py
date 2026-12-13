"""A single appended, directly parametrized pytest test in audited collection setup."""

import ast
import hashlib
import json
from typing import TYPE_CHECKING

from codeimpact.discovery import is_test_file
from codeimpact.format_directives import library_fingerprint
from codeimpact.outer_generator import EQUIVALENT_CONTEXT
from codeimpact.partial_bindings import dotted
from codeimpact.pytest_registration import direct_registrations

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

# The reviewed imports, existing definitions and fixture closures. Neither
# audited production delta changes registration. Never mask the added header
# until its eager expressions and fresh binding have been checked separately.
SETUP = "1db1b2bab88a70da0eafb5bf9d3e6918717f75da3890b23c5f97a2697d6eb4e0"


def _setup(index: "Index", omit_last: str | None = None) -> bool:
    if (
        len(index.sources) != 35
        or not index.partials
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return False
    parts = []
    for path, tree in index.partials.trees.items():
        if path == omit_last:
            tree = ast.Module(body=tree.body[:-1], type_ignores=tree.type_ignores)
        digest = library_fingerprint(tree)
        if not is_test_file(path):
            digest = EQUIVALENT_CONTEXT.get(digest, digest)
        parts.append((path, digest))
    encoded = json.dumps(sorted(parts), separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest() == SETUP


def _local_body(index: "Index", path: str, fn: ast.FunctionDef, mark: ast.Call) -> bool:
    """A direct split of a string parameter followed by a local length assertion."""
    match fn.body:
        case [
            ast.Assign(
                targets=[ast.Name(id=result)],
                value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=package), attr="split"),
                    args=[ast.Name(id=text)],
                    keywords=[],
                ) as call,
            ),
            ast.Assert(
                test=ast.Compare(
                    left=ast.Call(
                        func=ast.Name(id="len"), args=[ast.Name(id=observed)], keywords=[]
                    ),
                    ops=[ast.Eq()],
                    comparators=[ast.Name(id=expected)],
                ),
                msg=None,
            ),
        ]:
            binding = index.call_bindings.get(call)
            if (
                not binding
                or binding.source != f"{path}::{fn.name}"
                or binding.target != f"{package}/__init__.py::split"
                or "__debug__" in {text, expected, result}
                or observed != result
                or len({package, text, expected, result, "len"}) != 5
            ):
                return False
        case _:
            return False
    names, rows = mark.args
    # direct_registrations has already checked signature, arity and row count.
    return (
        isinstance(names, ast.Constant)
        and isinstance(names.value, str)
        and [n.strip() for n in names.value.split(",")] == [text, expected]
        and isinstance(rows, (ast.List, ast.Tuple))
        and all(
            isinstance(row, (ast.Tuple, ast.List))
            and isinstance(row.elts[0], ast.Constant)
            and type(row.elts[0].value) is str
            and isinstance(row.elts[1], ast.Constant)
            and type(row.elts[1].value) is int
            for row in rows.elts
        )
    )


def isolated_addition(before: "Index", after: "Index", path: str) -> bool:
    """Only the test-module seed can be ignored by its unchanged neighbors."""
    left, right = before.partials, after.partials
    if not left or not right or not is_test_file(path):
        return False
    old, new = left.trees.get(path), right.trees.get(path)
    if not old or not new or len(new.body) != len(old.body) + 1:
        return False
    fn = new.body[-1]
    if (
        not isinstance(fn, ast.FunctionDef)
        or not fn.name.startswith("test_")
        or fn.name in left.scopes[path].counts
        or right.binding(path, fn.name) is not fn
        or fn.type_params
        or fn.returns
        or len(fn.args.args) != 2
        or any(arg.annotation or arg.arg == "request" for arg in fn.args.args)
        or len(fn.decorator_list) != 1
        or not isinstance(mark := fn.decorator_list[0], ast.Call)
        or dotted(mark.func) != "pytest.mark.parametrize"
        or not isinstance(imp := right.binding(path, "pytest", mark), ast.Import)
        or not any(a.name == "pytest" and not a.asname for a in imp.names)
        or not direct_registrations(after, path, fn, {"pytest"})
        or not _local_body(after, path, fn, mark)
    ):
        return False
    # A new global must not satisfy a previously unresolved lookup.
    if any(isinstance(n, ast.Name) and n.id == fn.name for n in ast.walk(old)):
        return False
    return (
        all(ast.dump(a) == ast.dump(b) for a, b in zip(old.body, new.body[:-1], strict=True))
        and _setup(before)
        and _setup(after, path)
    )

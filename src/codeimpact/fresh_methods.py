"""Immediate instance calls in a closed, passive group of flat source modules."""

import ast
import sys
from typing import TYPE_CHECKING

from codeimpact.cached_registration import ordinary_args
from codeimpact.models import SourceLocation

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _plain_field_method(cls: ast.ClassDef, method: str) -> bool:
    if cls.bases or cls.keywords or cls.decorator_list or cls.type_params or method.startswith("_"):
        return False
    match cls.body:
        case [ast.FunctionDef(name="__init__") as init, ast.FunctionDef() as fn]:
            pass
        case _:
            return False
    if (
        fn.name != method
        or fn.decorator_list
        or init.decorator_list
        or not ordinary_args(init, 2)
        or not ordinary_args(fn, 1)
    ):
        return False
    match init.body:
        case [
            ast.Assign(
                targets=[ast.Attribute(value=ast.Name(id=receiver), attr=field)],
                value=ast.Name(id=arg),
            )
        ]:
            if (
                [receiver, arg] != [a.arg for a in init.args.args]
                or receiver == arg
                or field.startswith("_")
                or field == method
            ):
                return False
        case _:
            return False
    match fn.body:
        case [ast.Return(value=ast.Attribute(value=ast.Name(id=name), attr=attr))]:
            return name == fn.args.args[0].arg and attr == field
        case [ast.Return(value=ast.Constant(value=str()))]:
            return True
    return False


def _passive_statement(stmt: ast.stmt, permitted: set[str]) -> bool:
    match stmt:
        case ast.Return(value=ast.Constant(value=str())):
            return True
        case ast.Assert(
            test=ast.Compare(
                left=ast.Call(func=ast.Name(id=name), args=[], keywords=[]),
                ops=[ast.Eq()],
                comparators=[ast.Constant(value=str())],
            ),
            msg=None,
        ):
            return name in permitted
    return False


def _closed(index: "Index", path: str, cls: ast.ClassDef, helper: ast.FunctionDef) -> bool:
    assert index.partials is not None
    owner = path.removesuffix(".py")
    exported = {n.name for n in index.partials.trees[path].body if isinstance(n, ast.FunctionDef)}
    for filename, tree in index.partials.trees.items():
        permitted = set(exported) if filename == path else set()
        names: set[str] = set()
        for stmt in tree.body:
            if isinstance(stmt, ast.ImportFrom) and filename != path:
                if stmt.level or stmt.module != owner:
                    return False
                for item in stmt.names:
                    if item.asname or item.name not in exported or item.name in names:
                        return False
                    permitted.add(item.name)
                    names.add(item.name)
                continue
            if not isinstance(stmt, (ast.FunctionDef, ast.ClassDef)) or stmt.name in names:
                return False
            names.add(stmt.name)
            if stmt is cls:
                continue
            if (
                not isinstance(stmt, ast.FunctionDef)
                or stmt.decorator_list
                or not ordinary_args(stmt, 0)
                or stmt.name.startswith(("__", "pytest_"))
            ):
                return False
            if stmt is not helper and not all(_passive_statement(s, permitted) for s in stmt.body):
                return False
    return True


def index_fresh_methods(index: "Index") -> set[tuple[str, str]]:
    """Return actual helper/method calls in this revision, retaining the constructor call."""
    added: set[tuple[str, str]] = set()
    if (
        not index.partials
        or len(index.sources) > 8
        or index.sources.keys() != index.partials.trees.keys()
        or any(
            index.sources[p].parse_status != "parsed"
            or not p.endswith(".py")
            or not p[:-3].isidentifier()
            or p[:-3] in sys.stdlib_module_names
            or p.startswith("__")
            or p in {"conftest.py", "sitecustomize.py", "usercustomize.py"}
            for p in index.sources
        )
    ):
        return added
    for path, tree in index.partials.trees.items():
        for fn in tree.body:
            if not isinstance(fn, ast.FunctionDef):
                continue
            match fn.body:
                case [
                    ast.Return(
                        value=ast.Call(
                            func=ast.Attribute(
                                value=ast.Call(
                                    func=ast.Name(id=name),
                                    args=[ast.Constant(value=str())],
                                    keywords=[],
                                ) as inner,
                                attr=method,
                            ),
                            args=[],
                            keywords=[],
                        ) as call
                    )
                ]:
                    pass
                case _:
                    continue
            cls = index.partials.binding(path, name, inner)
            binding = index.call_bindings.get(inner)
            source, owner = f"{path}::{fn.name}", f"{path}::{name}"
            if (
                not isinstance(cls, ast.ClassDef)
                or not binding
                or binding.target != owner
                or binding.source != source
                or not _plain_field_method(cls, method)
                or not _closed(index, path, cls, fn)
            ):
                continue
            target = f"{owner}.{method}"
            index.add_edge(
                source,
                target,
                "call",
                f"{path}:{call.lineno} calls {name}(...).{method}",
                SourceLocation(
                    path=path, line=call.lineno, end_line=call.end_lineno or call.lineno
                ),
            )
            added.add((source, target))
    return added

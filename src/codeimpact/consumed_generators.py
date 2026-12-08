"""Source-audited eager consumption of a fresh range-expansion generator.

The fingerprints cover the parser's support code and import/collection effects.
The test, its literal input, its consumer and its revision-local edges are checked
separately. See docs/CONSUMED_GENERATOR.md for the audited operations.
"""

import ast
import copy
import re
import sys
from functools import cache, partial
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from codeimpact.cached_registration import ordinary_args
from codeimpact.comparison_helper import call_to
from codeimpact.equality import Unproved, body
from codeimpact.format_directives import library_fingerprint
from codeimpact.models import SourceLocation
from codeimpact.partial_bindings import dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

LIBRARY = "63f332f442f57a42ac3c9cc53048a7728007b4a478c48126dc9e8440060448a9"
METADATA = "887a221f537414bf890a956f7faad43132aa97da40e118e67bf22c59138799a4"
COLLECTION = "cd2545104e782ca514507b1323882cad77b8d64f4e1b57a03e192f4fdecab41e"
VERSION_TESTS = "05017ca925c3c550319c0b81c470c4c712dcc59be74818ccfc472e3e255f4418"


def _canonical_body(fn: ast.FunctionDef) -> ast.FunctionDef:
    """Fold only assignment + non-None guard + identical iterator use to direct iteration."""
    for i, stmt in enumerate(fn.body):
        if not isinstance(stmt, ast.If):
            continue
        match stmt.body:
            case [
                prefix,
                ast.Assign(targets=[ast.Name(id=name)], value=expr),
                ast.If(
                    test=ast.Compare(
                        left=ast.Name(id=checked),
                        ops=[ast.IsNot()],
                        comparators=[ast.Constant(value=None)],
                    ),
                    body=[ast.For(iter=ast.Name(id=used)) as loop],
                    orelse=[],
                ),
            ] if name == checked == used:
                # A new binding must not replace any name used by the old source.
                restored = copy.copy(loop)
                restored.iter = expr
                arm = copy.copy(stmt)
                arm.body = [prefix, restored]
                result = copy.copy(fn)
                result.body = [*fn.body[:i], arm, *fn.body[i + 1 :]]
                if any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(result)):
                    continue
                return result
    return fn


def _module(statements: list[ast.stmt]) -> ast.Module:
    return ast.Module(body=statements, type_ignores=[])


def _library(tree: ast.Module, cls: ast.ClassDef, fn: ast.FunctionDef) -> bool:
    owner = copy.copy(cls)
    owner.body = [_canonical_body(fn) if s is fn else s for s in cls.body]
    return library_fingerprint(_module([owner if s is cls else s for s in tree.body])) == LIBRARY


def _test_call(fn: ast.FunctionDef) -> ast.Call | None:
    if fn.decorator_list or not ordinary_args(fn, 1):
        return None
    receiver = fn.args.args[0].arg
    match body(fn):
        case [ast.Expr(value=assertion)] if receiver not in {"len", "list"}:
            pass
        case _:
            return None
    try:
        length, expected = call_to(assertion, f"{receiver}.assertEqual", 2)
        (items,) = call_to(length, "len", 1)
        (call,) = call_to(items, "list", 1)
    except Unproved:
        return None
    match call:
        case ast.Call(
            func=ast.Attribute(value=ast.Name()),
            args=[ast.Constant(value=str() as text)],
            keywords=[ast.keyword(arg="limit", value=ast.Constant(value=limit))],
        ):
            m = re.fullmatch(r"\{1\.\.([1-9][0-9]?)\}", text)
            if (
                m
                and type(limit) is int
                and limit == 0
                and isinstance(expected, ast.Constant)
                and type(expected.value) is int
                and int(m[1]) == expected.value
            ):
                return call
    return None


def _peer(fn: ast.FunctionDef, package: str) -> bool:
    """Accept only the literal helper calls, assertions and exception contexts in this class."""
    if fn.decorator_list or not ordinary_args(fn, 1) or not fn.name.startswith("test_"):
        return False
    receiver = fn.args.args[0].arg
    if receiver in {"len", "list", package}:
        return False
    statements = body(fn)
    match statements:
        case [
            ast.With(items=[ast.withitem(context_expr=context, optional_vars=None)], body=nested)
        ]:
            try:
                (error,) = call_to(context, f"{receiver}.assertRaises", 1)
            except Unproved:
                return False
            if dotted(error) != f"{package}.ExpansionLimitException":
                return False
            statements = nested
    match statements:
        case [ast.Expr(value=ast.Call() as call)]:
            pass
        case _:
            return False
    try:
        if dotted(call.func) == f"{receiver}.assertEqual":
            length, expected = call_to(call, f"{receiver}.assertEqual", 2)
            if not isinstance(expected, ast.Constant) or type(expected.value) is not int:
                return False
            (expr,) = call_to(length, "len", 1)
        else:
            expr = call
        if isinstance(expr, ast.Call) and dotted(expr.func) == "list":
            (expr,) = call_to(expr, "list", 1)
    except Unproved:
        return False
    match expr:
        case ast.Call(
            func=func,
            args=[ast.Constant(value=str())],
            keywords=[ast.keyword(arg="limit", value=ast.Constant(value=value))],
        ):
            return (
                dotted(func) in {f"{package}.expand", f"{package}.iexpand"} and type(value) is int
            )
    return False


def _environment(index: "Index", test: str, case: ast.ClassDef, package: str) -> bool:
    assert index.partials is not None
    trees = index.partials.trees
    root = PurePosixPath(test).parent
    if (
        len(root.parts) > 1
        or root.name in sys.stdlib_module_names
        or root.name in {"pytest", "sitecustomize", "usercustomize"}
        or root.name == package
        or package in sys.stdlib_module_names
        or package in {"pytest", "setup"}
        or PurePosixPath(test).stem in sys.stdlib_module_names
        or PurePosixPath(test).stem in {"conftest", "pytest", package}
    ):
        return False
    meta = f"{package}/__meta__.py"
    if meta not in trees or library_fingerprint(trees[meta]) != METADATA:
        return False
    for p, t in trees.items():
        if p in {test, meta, f"{package}/__init__.py", "setup.py"}:
            continue
        if p == str(root / "__init__.py") and all(
            isinstance(s, ast.Expr)
            and isinstance(s.value, ast.Constant)
            and isinstance(s.value.value, str)
            for s in t.body
        ):
            continue
        if p != str(root / "test_versions.py") or library_fingerprint(t) != VERSION_TESTS:
            return False
    tree = trees[test]
    if (
        case.name.startswith("_")
        or index.partials.binding(test, case.name) is not case
        or case.name in {"list", "len", "unittest", package}
        or case not in tree.body
        or case.decorator_list
        or case.keywords
        or case.type_params
        or len(case.bases) != 1
        or dotted(case.bases[0]) != "unittest.TestCase"
    ):
        return False
    siblings = case.body[1:] if ast.get_docstring(case) is not None else case.body
    if not all(isinstance(s, ast.FunctionDef) and _peer(s, package) for s in siblings):
        return False
    if len({s.name for s in siblings if isinstance(s, ast.FunctionDef)}) != len(siblings):
        return False
    surrounding = [s for s in tree.body if s is not case]
    simple = all(
        isinstance(s, ast.Import)
        and len(s.names) == 1
        and not s.names[0].asname
        and s.names[0].name in {package, "unittest"}
        for s in surrounding
    )
    return simple or library_fingerprint(_module(surrounding)) == COLLECTION


def consumed_paths(index: "Index") -> set[tuple[str, str, str]]:
    trails: set[tuple[str, str, str]] = set()
    partials = index.partials
    if (
        not partials
        or len(index.sources) > 8
        or any(src.parse_status != "parsed" for src in index.sources.values())
    ):
        return trails
    audit_library = cache(_library)
    audit_environment = cache(partial(_environment, index))
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test" or symbol.name.count(".") != 1:
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not (call := _test_call(fn)):
            continue
        binding = index.call_bindings.get(call)
        if not binding or binding.source != sid:
            continue
        helper = index.syntax.get(binding.target)
        if not isinstance(helper, ast.FunctionDef):
            continue
        assert isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name)
        package = call.func.value.id
        path = f"{package}/__init__.py"
        case = index.syntax.get(sid.rsplit(".", 1)[0])
        imp = partials.binding(symbol.path, package, fn)
        unit = partials.binding(symbol.path, "unittest", fn)
        if (
            binding.target != f"{path}::{call.func.attr}"
            or not isinstance(case, ast.ClassDef)
            or not isinstance(imp, ast.Import)
            or not isinstance(unit, ast.Import)
            or not any(n.name == package and n.asname is None for n in imp.names)
            or not any(n.name == "unittest" and n.asname is None for n in unit.names)
            or fn.args.args[0].arg == package
        ):
            continue
        for stmt in body(helper):
            match stmt:
                case ast.For(
                    iter=ast.Call(
                        func=ast.Name(id="enumerate"),
                        args=[
                            ast.Call(
                                func=ast.Attribute(
                                    value=ast.Call(func=ast.Name(id=owner)) as ctor, attr=method
                                )
                            ) as site,
                            ast.Constant(value=1),
                        ],
                        keywords=[],
                    )
                ):
                    pass
                case _:
                    continue
            built = index.call_bindings.get(ctor)
            if not built or built.source != binding.target or built.target != f"{path}::{owner}":
                continue
            cls = index.syntax[built.target]
            target = f"{built.target}.{method}"
            impl = index.syntax.get(target)
            if (
                not isinstance(cls, ast.ClassDef)
                or not isinstance(impl, ast.FunctionDef)
                or not audit_library(partials.trees[path], cls, impl)
                or not audit_environment(symbol.path, case, package)
            ):
                continue
            index.add_edge(
                binding.target,
                target,
                "call",
                f"{path}:{site.lineno} enumerate advances {owner}(...).{method}",
                SourceLocation(
                    path=path, line=site.lineno, end_line=site.end_lineno or site.lineno
                ),
            )
            trails.add((sid, binding.target, target))
    return trails


def guarded_edit(before: "Index", after: "Index", target: str) -> bool:
    """Promote the witness only for the defensive guard around the reached loop."""
    old, new = before.syntax.get(target), after.syntax.get(target)
    if not isinstance(old, ast.FunctionDef) or not isinstance(new, ast.FunctionDef):
        return False
    normalized_old, normalized_new = _canonical_body(old), _canonical_body(new)
    return (normalized_old is old) != (normalized_new is new) and ast.dump(
        normalized_old
    ) == ast.dump(normalized_new)

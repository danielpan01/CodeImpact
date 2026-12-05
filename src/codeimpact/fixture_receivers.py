"""Resolve a first cached-property read on a fresh, function-scoped pytest fixture."""

import ast
import sys
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from codeimpact.cached_registration import from_name, methods, ordinary_args
from codeimpact.discovery import is_test_file
from codeimpact.fixture_marks import _registration, add_fixture_edges
from codeimpact.models import SourceLocation
from codeimpact.partial_bindings import PartialBindings, dotted
from codeimpact.pytest_fixtures import direct_pytest_import, fixture_decorator

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

EdgeKey = tuple[str, str, str]


def _inert(stmt: ast.stmt) -> bool:
    return isinstance(stmt, ast.Pass) or (
        isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant)
    )


def _closed_collection(index: "Index", bindings: PartialBindings, plugin: str, setup: str) -> bool:
    """Exclude other setup, collection hooks and cross-test mutations of the shared class."""
    for path, info in index.sources.items():
        file = PurePosixPath(path)
        if (
            file.name == "functools.py"
            or "functools" in file.parts
            or file.name
            in {
                "sitecustomize.py",
                "usercustomize.py",
            }
        ):
            return False
        if file.name not in {"conftest.py", "__init__.py"} and not is_test_file(path):
            continue
        if info.parse_status != "parsed":
            return False
        for stmt in bindings.trees[path].body:
            if _inert(stmt):
                continue
            if file.name == "conftest.py":
                registration = _registration(bindings, path)
                if (
                    registration
                    and registration[0] == plugin
                    and stmt is bindings.binding(path, "pytest_plugins")
                ):
                    continue
            if is_test_file(path):
                if direct_pytest_import(stmt):
                    continue
                if (
                    isinstance(stmt, ast.FunctionDef)
                    and stmt.name.startswith("test_")
                    and ordinary_args(stmt, 0)
                    and all(
                        _inert(s)
                        or isinstance(s, ast.Assert)
                        and isinstance(s.test, ast.Constant)
                        and s.msg is None
                        for s in stmt.body
                    )
                    and (
                        not stmt.decorator_list
                        or len(stmt.decorator_list) == 1
                        and isinstance(mark := stmt.decorator_list[0], ast.Call)
                        and dotted(mark.func) == "pytest.mark.usefixtures"
                        and not mark.keywords
                        and len(mark.args) == 1
                        and isinstance(mark.args[0], ast.Constant)
                        and mark.args[0].value == setup
                    )
                ):
                    continue
            return False
    return True


def _unique_module(index: "Index", name: str, path: str) -> bool:
    """Reject another import root or a module/package collision under pytest path prepending."""
    parts = name.split(".")
    relative = "/".join(parts)
    if parts[0] in sys.stdlib_module_names or path not in {
        relative + ".py",
        "src/" + relative + ".py",
    }:
        return False
    root = path.removesuffix(relative + ".py")
    package = root + parts[0] + "/"
    leaf = root + relative + "/"
    masked_packages = {root + "/".join(parts[:i]) + ".py" for i in range(1, len(parts))}
    for candidate in index.sources:
        file = PurePosixPath(candidate)
        if candidate == path:
            continue
        if (
            file.name == parts[0] + ".py"
            or parts[0] in file.parts[:-1]
            and not candidate.startswith(package)
            or candidate.startswith(leaf)
            or candidate in masked_packages
        ):
            return False
    return True


def _cold_read(
    index: "Index", bindings: PartialBindings, setup_id: str
) -> tuple[str, str, ast.Attribute, ast.arg] | None:
    setup = index.syntax[setup_id]
    if not (
        isinstance(setup, ast.FunctionDef)
        and ordinary_args(setup, 1)
        and fixture_decorator(setup)
        and len(setup.body) == 1
        and isinstance(stmt := setup.body[0], (ast.Return, ast.Expr))
        and isinstance(read := stmt.value, ast.Attribute)
        and isinstance(read.value, ast.Name)
    ):
        return None
    parameter = setup.args.args[0]
    plugin_path = index.nodes[setup_id].path
    provider = bindings.binding(plugin_path, parameter.arg)
    if not (
        read.value.id == parameter.arg
        and parameter.arg != "request"
        and isinstance(provider, ast.FunctionDef)
        and ordinary_args(provider, 0)
        and fixture_decorator(provider)
        and len(provider.body) == 1
        and isinstance(create := provider.body[0], ast.Return)
        and isinstance(call := create.value, ast.Call)
        and not (call.args or call.keywords)
        and isinstance(call.func, ast.Name)
    ):
        return None

    # The only executable plugin initialization is the two standard fixture
    # registrations and the import of the class whose namespace is audited below.
    owner = call.func.id
    imp = bindings.binding(plugin_path, owner, call)
    if (
        not isinstance(imp, ast.ImportFrom)
        or not imp.module
        or not from_name(imp, imp.module, owner)
    ):
        return None
    if any(
        not (_inert(s) or direct_pytest_import(s) or s in (imp, provider, setup))
        for s in bindings.trees[plugin_path].body
    ):
        return None
    if not all(
        direct_pytest_import(bindings.binding(plugin_path, "pytest", fn.decorator_list[0]))
        for fn in (provider, setup)
    ):
        return None
    model = bindings.modules.get(imp.module)
    plugin = next((name for name, path in bindings.modules.items() if path == plugin_path), None)
    if (
        not model
        or not plugin
        or not _unique_module(index, plugin, plugin_path)
        or not _unique_module(index, imp.module, model)
        or index.sources[model].parse_status != "parsed"
    ):
        return None
    record = methods(bindings.trees[model])
    if not record or record[0] != owner:
        return None
    members = record[1]
    for name, fn in members.items():
        if not fn.decorator_list and name != read.attr:
            continue
        if not (
            len(fn.decorator_list) == 1
            and isinstance(dec := fn.decorator_list[0], ast.Name)
            and dec.id == "cached_property"
            and from_name(bindings.binding(model, dec.id, dec), "functools", "cached_property")
        ):
            return None
    if read.attr not in members or not _closed_collection(index, bindings, plugin, setup.name):
        return None
    return f"{model}::{owner}.{read.attr}", f"{plugin_path}::{provider.name}", read, parameter


def index_fixture_reads(index: "Index") -> tuple[set[EdgeKey], dict[str, str]]:
    injections = add_fixture_edges(index)
    getters: dict[str, str] = {}
    if index.partials is None:
        return injections, getters
    for setup in sorted({target for _, target, _ in injections}):
        proof = _cold_read(index, index.partials, setup)
        if not proof:
            continue
        getter, provider, read, arg = proof
        path = index.nodes[setup].path
        index.add_edge(
            setup,
            provider,
            "fixture",
            f"Required parameter {arg.arg} requests {provider}",
            SourceLocation(path=path, line=arg.lineno, end_line=arg.end_lineno or arg.lineno),
        )
        index.add_edge(
            setup,
            getter,
            "call",
            f"First read of {arg.arg}.{read.attr} on the fresh instance from {provider}",
            SourceLocation(path=path, line=read.lineno, end_line=read.end_lineno or read.lineno),
        )
        getters[setup] = getter
    return injections, getters

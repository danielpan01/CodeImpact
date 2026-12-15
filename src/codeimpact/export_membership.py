"""Test-local module evidence for a literal fixture value in a package export tuple."""

import ast
import sys
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from codeimpact.additive_exports import passive_statement
from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body
from codeimpact.explicit_reexports import literal_assignment
from codeimpact.export_list import Read
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _support
from codeimpact.partial_bindings import PartialBindings, dotted
from codeimpact.pytest_fixtures import direct_pytest_import

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _parameter(fn: ast.FunctionDef, annotation: str) -> str | None:
    args = fn.args
    if (
        fn.type_params
        or args.posonlyargs
        or args.vararg
        or args.kwonlyargs
        or args.kwarg
        or args.defaults
        or len(args.args) != 1
    ):
        return None
    (arg,) = args.args
    if arg.annotation is not None and dotted(arg.annotation) != annotation:
        return None
    return arg.arg


def _literal_pair(node: ast.expr | None) -> bool:
    return (
        isinstance(node, ast.Tuple)
        and len(node.elts) == 2
        and all(
            isinstance(e, ast.Constant) and isinstance(e.value, str) and 0 < len(e.value) <= 64
            for e in node.elts
        )
    )


def _fixture(b: PartialBindings, path: str, name: str) -> ast.FunctionDef | None:
    if (
        path not in b.trees
        or name.startswith(("_", "pytest_", "setup_", "teardown_"))
        or name in {"request", "pytest", "pytestmark", "str"}
    ):
        return None
    fn = b.binding(path, name)
    if not isinstance(fn, ast.FunctionDef) or _parameter(fn, "pytest.FixtureRequest") != "request":
        return None
    if fn.returns is not None and dotted(fn.returns) != "str":
        return None
    match fn.decorator_list, body(fn):
        case [ast.Call(args=[]) as mark], [ast.Return(value=ast.Attribute() as value)] if (
            dotted(mark.func) == "pytest.fixture"
            and dotted(value) == "request.param"
            and direct_pytest_import(b.binding(path, "pytest", mark))
        ):
            options = {k.arg: k.value for k in mark.keywords}
        case _:
            return None
    if (
        len(options) != len(mark.keywords)
        or options.keys() - {"params", "scope", "ids"}
        or not _literal_pair(options.get("params"))
        or ("ids" in options and not _literal_pair(options["ids"]))
    ):
        return None
    scope = options.get("scope")
    if scope is not None and not (isinstance(scope, ast.Constant) and scope.value == "session"):
        return None
    return fn


# The larger audited layouts include the compatibility probe before the
# tuple, both subsequent import branches, ABC registrations and all pytest
# setup and peers. Mask only the verified assignment, preserving its position.
_CONTEXTS = {
    "188c83522df83dcc384a30c5659db0baea902c752f17824fa6550b6d07a40a47",
    "aa4e0802253af10d664cce65ab93bfda3d082bd1ac95cffc61a218c0efdf3164",
}


def _stable(
    b: PartialBindings,
    package: str,
    table: ast.Assign,
    setup: str,
    fixture: ast.FunctionDef,
    client: str,
    reader: ast.FunctionDef,
    binding: ast.Import,
) -> bool:
    if set(b.trees) != {package, setup, client}:
        trees = b.trees.copy()
        trees[package] = ast.Module(
            body=[ast.Pass() if node is table else node for node in trees[package].body],
            type_ignores=[],
        )
        return _support(trees) in _CONTEXTS

    # A closed, passive alternative. Account for every module statement.
    if not all(
        passive_statement(n) or isinstance(n, ast.Assign) and literal_assignment(n)
        for n in b.trees[package].body
    ):
        return False
    if not all(
        n is fixture or direct_pytest_import(n) or passive_statement(n) for n in b.trees[setup].body
    ):
        return False
    for n in b.trees[client].body:
        if n is reader or n is binding or passive_statement(n):
            continue
        if not (
            isinstance(n, ast.FunctionDef)
            and n.name.startswith("test_")
            and not n.decorator_list
            and ordinary_args(n, 0)
        ):
            return False
        match body(n):
            case [
                ast.Assert(
                    test=ast.Compare(
                        left=ast.Attribute(value=ast.Name(id=root), attr=attr),
                        ops=[ast.Eq()],
                        comparators=[ast.Constant()],
                    ),
                    msg=None,
                )
            ] if (
                root == binding.names[0].name
                and not attr.startswith("_")
                and b.binding(package, attr) is not None
            ):
                continue
        return False
    return True


def membership_reads(index: "Index") -> dict[str, Read]:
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
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list:
            continue
        match body(fn):
            case [
                ast.Assert(
                    test=ast.Compare(
                        left=ast.Name(id=param),
                        ops=[ast.In()],
                        comparators=[
                            ast.Attribute(value=ast.Name(id=root), attr="__all__") as site
                        ],
                    ),
                    msg=None,
                )
            ]:
                pass
            case _:
                continue
        attempts += 1
        if attempts > 8:
            break
        client = symbol.path
        setup = str(PurePosixPath(client).with_name("conftest.py"))
        package = f"{root}/__init__.py"
        binding = b.binding(client, root, fn)
        if (
            _parameter(fn, "str") != param
            or (
                fn.returns is not None
                and not (isinstance(fn.returns, ast.Constant) and fn.returns.value is None)
            )
            or root in sys.stdlib_module_names
            or root in {param, "pytest", "conftest", "str"}
            or client.startswith(root + "/")
            or b.binding(client, fn.name) is not fn
            or b.scopes[client].counts[param]
            or not isinstance(binding, ast.Import)
            or len(binding.names) != 1
            or binding.names[0].name != root
            or binding.names[0].asname
            or b.modules.get(root) != package
        ):
            continue
        fixture = _fixture(b, setup, param)
        table = b.binding(package, "__all__")
        if not (
            fixture
            and isinstance(table, ast.Assign)
            and isinstance(table.value, ast.Tuple)
            and literal_assignment(table)
        ):
            continue
        names = tuple(
            e.value
            for e in table.value.elts
            if isinstance(e, ast.Constant) and isinstance(e.value, str)
        )
        if not names or len(set(names)) != len(names) or not all(n.isidentifier() for n in names):
            continue
        if not _stable(b, package, table, setup, fixture, client, fn, binding):
            continue
        target = package + "::<module>"
        index.add_edge(
            sid,
            target,
            "module",
            f"{client}:{site.lineno} checks membership in {root}.__all__ assigned at "
            f"{package}:{table.lineno} using {param} from {setup}:{fixture.lineno}",
            SourceLocation(path=client, line=site.lineno, end_line=site.end_lineno or site.lineno),
        )
        reads[sid] = Read(target, target, names)
    return reads

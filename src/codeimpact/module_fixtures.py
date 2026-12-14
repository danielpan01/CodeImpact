"""Calls on a module supplied by both rows of a local request.param fixture."""

import ast
import sys
from typing import TYPE_CHECKING

from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import Unproved, body, identifier
from codeimpact.models import SourceLocation
from codeimpact.package_methods import (
    Capture,
    _attribute,
    _copies,
    _ordinary,
    audited_setup,
    capture_method,
    plain_methods,
)
from codeimpact.partial_bindings import PartialBindings, audit, dotted
from codeimpact.pytest_fixtures import direct_pytest_import

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _invocation(fn: ast.FunctionDef) -> tuple[str, str, ast.Call]:
    """Only the first operation. No assumptions about subsequent parser calls."""
    if fn.decorator_list or not ordinary_args(fn, 1):
        raise Unproved
    match body(fn):
        case [
            ast.Assert(
                test=ast.Call(
                    func=ast.Name(id="isinstance"), args=[ast.Call() as call, _], keywords=[]
                )
            )
        ]:
            pass
        case [ast.Assign(targets=[ast.Name()], value=ast.Call() as call), *_]:
            pass
        case _:
            raise Unproved
    name, member = _attribute(call.func)
    if (
        name != fn.args.args[0].arg
        or name in {"request", "isinstance", "pytest"}
        or member.startswith("_")
        or call.args
        or call.keywords
        or any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn))
    ):
        raise Unproved
    local = audit(fn.body, local=True)
    if any(local.counts[n] or n in local.blocked for n in (name, "isinstance")):
        raise Unproved
    return name, member, call


def _rows(
    b: PartialBindings, path: str, fixture: ast.FunctionDef
) -> tuple[ast.ImportFrom, str, str]:
    if (
        not ordinary_args(fixture, 1)
        or fixture.args.args[0].arg != "request"
        or fixture.name.startswith(("pytest_", "setup_", "teardown_"))
        or fixture.name == "pytestmark"
    ):
        raise Unproved
    match body(fixture), fixture.decorator_list:
        case [ast.Return(value=ast.Attribute() as value)], [
            ast.Call(args=[], keywords=[_, _]) as mark
        ] if (
            dotted(value) == "request.param"
            and dotted(mark.func) == "pytest.fixture"
            and direct_pytest_import(b.binding(path, "pytest", mark))
        ):
            options = {k.arg: k.value for k in mark.keywords}
        case _:
            raise Unproved
    match options.get("scope"), options.get("params"):
        case ast.Constant(value="module"), ast.List(elts=[ast.Name(id=a), ast.Name(id=c)]) if (
            a != c
        ):
            pass
        case _:
            raise Unproved
    imports = b.binding(path, a, mark)
    if not (
        isinstance(imports, ast.ImportFrom)
        and imports.level == 0
        and imports is b.binding(path, c, mark)
        and len(imports.names) == 2
        and all(not n.asname for n in imports.names)
    ):
        raise Unproved
    return imports, a, c


def _passive_pair(
    b: PartialBindings,
    path: str,
    fixture: ast.FunctionDef,
    imports: ast.ImportFrom,
    parent: str,
    package: str,
    first: Capture,
    second: Capture,
    init: ast.FunctionDef,
) -> None:
    """Closed alternative to the audited larger setup. Account for every initializer."""
    trees = b.trees
    child = package.split("/")[1]
    origin, sibling = (r.holder.split("/")[-1][:-3] for r in (first, second))
    if child in (origin, sibling) or "/" in path or path in {"pytest.py", "conftest.py"}:
        raise Unproved
    for node in trees[path].body:
        if node is imports or node is fixture or direct_pytest_import(node):
            continue
        if not (
            isinstance(node, ast.FunctionDef)
            and node.name.startswith("test_")
            and not node.decorator_list
            and ordinary_args(node, len(node.args.args))
        ):
            raise Unproved
    match trees[parent].body, trees[package].body, trees[first.providers].body:
        case (
            [ast.ImportFrom(level=1, module=mod, names=names)],
            [
                ast.ImportFrom(level=1, module=None, names=[ast.alias(name=base, asname=None)]),
                *exports,
            ],
            [ast.ImportFrom(names=[_, _]), main, wrapper],
        ) if (
            mod == child
            and len(names) == 2
            and {n.name for n in names} == {origin, sibling}
            and all(not n.asname for n in names)
            and base == origin
            and main is first.supply
            and wrapper is second.supply
        ):
            pass
        case _:
            raise Unproved
    if (
        trees[first.owner].body != [first.cls]
        or len(first.backend.body) != 1
        or not isinstance(first.backend.body[0], ast.Pass)
        or second.backend.body != [init]
        or not ordinary_args(init, 2)
        or len(init.body) != 1
    ):
        raise Unproved
    methods = plain_methods(first.cls)
    for row in (first, second):
        backend = row.backend
        if (
            trees[row.provider].body != [backend]
            or backend.bases
            or backend.type_params
            or backend.keywords
            or backend.decorator_list
        ):
            raise Unproved
        match trees[row.holder].body:
            case [ast.ImportFrom(names=[_]), ast.ImportFrom(names=[_]), ctor, *copies] if (
                ctor is row.instance
            ):
                target = ctor.targets[0]
                if not isinstance(target, ast.Name):
                    raise Unproved
                saved = _copies(copies, target.id, methods)
                if row is first and sibling in _copies(exports, origin, saved):
                    raise Unproved
            case _:
                raise Unproved


def _resolve(b: PartialBindings, path: str, fixture: ast.FunctionDef, member: str) -> str:
    imports, left, right = _rows(b, path, fixture)
    if not imports.module or imports.module.count(".") != 1:
        raise Unproved
    root, child = imports.module.split(".")
    if root in sys.stdlib_module_names or root == "pytest" or child.startswith("_"):
        raise Unproved
    parent, package = f"{root}/__init__.py", f"{root}/{child}/__init__.py"
    if parent not in b.trees or package not in b.trees or path.startswith(root + "/"):
        raise Unproved
    first, second = (capture_method(b, root, child, n, member) for n in (left, right))
    if first.dependency is not None:
        first, second = second, first
    # The second backend wraps the already constructed first provider.
    if (
        first.method is not second.method
        or first.providers != second.providers
        or first.dependency is not None
        or second.dependency is None
        or b.binding(first.providers, second.dependency, second.supply) is not first.supply
    ):
        raise Unproved
    init = _ordinary(second.backend, "__init__", 2)
    receiver, arg = init.args.args
    match body(init):
        case [ast.Assign(targets=[target], value=rhs), *_] if identifier(rhs, arg.arg):
            obj, field = _attribute(target)
            if obj != receiver.arg or field.startswith("_"):
                raise Unproved
        case _:
            raise Unproved
    paths = {
        path,
        parent,
        package,
        first.holder,
        second.holder,
        first.owner,
        first.providers,
        first.provider,
        second.provider,
    }
    if len(paths) != 9:
        raise Unproved
    if b.trees.keys() == paths:
        _passive_pair(b, path, fixture, imports, parent, package, first, second, init)
    elif not audited_setup(b.trees, None, root, first.owner, first.cls, first.method):
        raise Unproved
    return first.target


def index_module_fixture_calls(index: "Index") -> set[tuple[str, str]]:
    b = index.partials
    added: set[tuple[str, str]] = set()
    if (
        not b
        or len(b.trees) > 64
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return added
    # Cache only the row proof within this revision. Verify every site independently.
    targets: dict[tuple[ast.FunctionDef, str], str | None] = {}
    cleared = set()
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test" or "." in symbol.name:
            continue
        fn = index.syntax[sid]
        path = symbol.path
        if not isinstance(fn, ast.FunctionDef) or b.binding(path, fn.name) is not fn:
            continue
        try:
            name, member, call = _invocation(fn)
        except Unproved:
            continue
        fixture = b.binding(path, name, fn)
        if not isinstance(fixture, ast.FunctionDef) or b.scopes[path].counts["isinstance"]:
            continue
        key = fixture, member
        if key not in targets:
            if len(targets) >= 32:
                continue
            try:
                targets[key] = _resolve(b, path, fixture, member)
            except Unproved:
                targets[key] = None
        target = targets[key]
        if not target:
            continue
        site = f"{path}:{call.lineno}"
        index.add_edge(
            sid,
            target,
            "call",
            f"{site} calls {dotted(call.func)} via both fixture rows",
            SourceLocation(path=path, line=call.lineno, end_line=call.end_lineno or call.lineno),
        )
        added.add((sid, target))
        cleared.add(f"Unresolved call {dotted(call.func)}: {site}")
    if cleared:
        index.warnings = [w for w in index.warnings if w not in cleared]
    return added

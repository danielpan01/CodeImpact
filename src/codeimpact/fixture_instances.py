"""Method entry on a fresh instance delivered by a module-local pytest fixture."""

import ast
import sys
from typing import TYPE_CHECKING

from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import Unproved, body, identifier
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _attribute, _ordinary, audited_setup, plain_methods
from codeimpact.partial_bindings import PartialBindings, audit, dotted
from codeimpact.pytest_fixtures import direct_pytest_import

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _fixture(b: PartialBindings, path: str, name: str, use: ast.FunctionDef) -> ast.FunctionDef:
    fn = b.binding(path, name, use)
    if (
        name in {"request", "pytestmark"}
        or name.startswith(("pytest_", "setup_", "teardown_", "__"))
        or not isinstance(fn, ast.FunctionDef)
        or len(fn.decorator_list) != 1
        or len(fn.args.args) > 1
        or not ordinary_args(fn, len(fn.args.args))
    ):
        raise Unproved
    mark = fn.decorator_list[0]
    if isinstance(mark, ast.Call):
        match mark.args, mark.keywords:
            case [], [] | [ast.keyword(arg="scope", value=ast.Constant(value="function"))]:
                mark = mark.func
            case _:
                raise Unproved
    if dotted(mark) != "pytest.fixture" or not direct_pytest_import(
        b.binding(path, "pytest", mark)
    ):
        raise Unproved
    return fn


def _passive_pair(
    b: PartialBindings,
    path: str,
    owner: str,
    cls: ast.ClassDef,
    fixture: ast.FunctionDef,
    provider: ast.FunctionDef | None,
    imports: ast.ImportFrom,
) -> None:
    """A flat class module, one test module and no other setup or registrations."""
    if (
        b.trees.keys() != {path, owner}
        or owner != f"{imports.module}.py"
        or "/" in path
        or b.trees[owner].body != [cls]
        or len(imports.names) != 1
        or cls.name.startswith(("test_", "Test", "pytest_", "setup_", "teardown_"))
        or cls.name == "pytestmark"
    ):
        raise Unproved
    methods = plain_methods(cls)
    if ("__init__" in methods) != (provider is not None):
        raise Unproved
    if provider:
        match body(provider):
            case [ast.Return(value=ast.Constant())] if not provider.args.args:
                pass
            case _:
                raise Unproved
    for stmt in b.trees[path].body:
        if stmt in (fixture, provider, imports) or direct_pytest_import(stmt):
            continue
        if not (
            isinstance(stmt, ast.FunctionDef)
            and stmt.name.startswith("test_")
            and not stmt.decorator_list
            and ordinary_args(stmt, len(stmt.args.args))
        ):
            raise Unproved


def _resolve(
    b: PartialBindings, path: str, fixture: ast.FunctionDef, member: str
) -> tuple[str, str | None]:
    match body(fixture):
        case [ast.Return(value=ast.Call(func=ast.Name(id=name), args=args, keywords=[]))]:
            pass
        case _:
            raise Unproved
    # The imported class must not be shadowed by the fixture parameter.
    params = [a.arg for a in fixture.args.args]
    if name in params or len(args) != len(params):
        raise Unproved
    provider = None
    if args:
        if not identifier(args[0], params[0]):
            raise Unproved
        provider = _fixture(b, path, params[0], fixture)

    imports = b.binding(path, name, fixture)
    if not (
        isinstance(imports, ast.ImportFrom)
        and not imports.level
        and imports.module
        and all(not alias.asname and alias.name != "*" for alias in imports.names)
        and any(alias.name == name for alias in imports.names)
    ):
        raise Unproved
    root = imports.module.partition(".")[0]
    owner = b.modules.get(imports.module)
    if not owner or root in sys.stdlib_module_names or root == "pytest":
        raise Unproved
    cls = b.binding(owner, name)
    if (
        not isinstance(cls, ast.ClassDef)
        or cls.bases
        or cls.keywords
        or cls.decorator_list
        or cls.type_params
    ):
        raise Unproved
    method = _ordinary(cls, member, 1)
    if provider:
        init = _ordinary(cls, "__init__", 2)
        receiver, arg = init.args.args
        match body(init):
            case [ast.Assign(targets=[target], value=value)] if identifier(value, arg.arg):
                obj, field = _attribute(target)
                if obj != receiver.arg or field.startswith("_") or field == member:
                    raise Unproved
            case _:
                raise Unproved

    # The larger audited context includes fixture bodies, conftest, the class
    # (apart from the selected method body) and package initialization.
    if len(b.trees) == 2:
        _passive_pair(b, path, owner, cls, fixture, provider, imports)
    elif not audited_setup(b.trees, None, root, owner, cls, method):
        raise Unproved
    # A second parameter can only request the same dependency already
    # required by the audited provider. Never infer what its mock returns.
    extra = provider.args.args[0].arg if provider and provider.args.args else None
    return f"{owner}::{name}.{member}", extra


def index_fixture_instances(index: "Index") -> set[tuple[str, str]]:
    """Resolve only a test's first bare call, independently in this revision."""
    b = index.partials
    added: set[tuple[str, str]] = set()
    if (
        not b
        or len(b.trees) > 64
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return added
    targets: dict[tuple[ast.FunctionDef, str], tuple[str, str | None] | None] = {}
    cleared = set()
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test" or "." in symbol.name:
            continue
        path, fn = symbol.path, index.syntax[sid]
        if (
            not isinstance(fn, ast.FunctionDef)
            or fn.decorator_list
            or len(fn.args.args) not in (1, 2)
            or not ordinary_args(fn, len(fn.args.args))
            or b.binding(path, fn.name) is not fn
        ):
            continue
        match body(fn):
            case [
                ast.Expr(
                    value=ast.Call(
                        func=ast.Attribute(value=ast.Name(id=name), attr=member),
                        args=[],
                        keywords=[],
                    ) as call
                ),
                *_,
            ]:
                pass
            case _:
                continue
        params = [a.arg for a in fn.args.args]
        if (
            name not in params
            or member.startswith("_")
            or any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn))
        ):
            continue
        local = audit(fn.body, local=True)
        if any(local.counts[p] or p in local.blocked for p in params):
            continue
        try:
            fixture = _fixture(b, path, name, fn)
        except Unproved:
            continue
        key = fixture, member
        if key not in targets:
            if len(targets) >= 32:
                continue
            try:
                targets[key] = _resolve(b, path, fixture, member)
            except Unproved:
                targets[key] = None
        result = targets[key]
        if not result:
            continue
        target, extra = result
        if params != [name] and params != [extra, name]:
            continue
        site = f"{path}:{call.lineno}"
        index.add_edge(
            sid,
            target,
            "call",
            f"{site} calls {name}.{member} on a fresh instance from fixture {name}",
            SourceLocation(path=path, line=call.lineno, end_line=call.end_lineno or call.lineno),
        )
        added.add((sid, target))
        cleared.add(f"Unresolved call {name}.{member}: {site}")
    if cleared:
        index.warnings = [w for w in index.warnings if w not in cleared]
    return added

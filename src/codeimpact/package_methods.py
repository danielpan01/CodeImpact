"""Resolve a direct call through a package's saved method on a provider-backed instance."""

import ast
import copy
import hashlib
import sys
from typing import TYPE_CHECKING, NamedTuple

from codeimpact.cached_registration import from_name, ordinary_args
from codeimpact.equality import Unproved, body, identifier
from codeimpact.format_directives import library_fingerprint
from codeimpact.models import SourceLocation
from codeimpact.partial_bindings import PartialBindings, audit, dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _attribute(expr: ast.AST) -> tuple[str, str]:
    if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
        return expr.value.id, expr.attr
    raise Unproved


def _store(b: PartialBindings, path: str, name: str, use: ast.AST | None = None) -> ast.Assign:
    assignment = b.binding(path, name, use)
    if not isinstance(assignment, ast.Assign) or len(assignment.targets) != 1:
        raise Unproved
    return assignment


def _relative(
    b: PartialBindings, path: str, name: str, use: ast.AST, level: int = 1
) -> ast.ImportFrom:
    stmt = b.binding(path, name, use)
    if not (
        isinstance(stmt, ast.ImportFrom)
        and stmt.level == level
        and stmt.module is None
        and all(not a.asname and a.name != "*" for a in stmt.names)
    ):
        raise Unproved
    return stmt


def _ordinary(cls: ast.ClassDef, name: str, count: int) -> ast.FunctionDef:
    found = [s for s in cls.body if isinstance(s, ast.FunctionDef) and s.name == name]
    if len(found) != 1:
        raise Unproved
    (fn,) = found
    args = fn.args
    if (
        fn.decorator_list
        or fn.type_params
        or args.defaults
        or args.posonlyargs
        or args.vararg
        or args.kwarg
        or args.kwonlyargs
        or len(args.args) != count
        or len({a.arg for a in args.args}) != count
        or any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn))
    ):
        raise Unproved
    return fn


def _copies(stmts: list[ast.stmt], obj: str, names: set[str]) -> set[str]:
    """Only plain attribute copies, in order, with no writes to existing names."""
    copied: set[str] = set()
    for stmt in stmts:
        match stmt:
            case ast.Assign(targets=[ast.Name(id=dest)], value=value):
                owner, attr = _attribute(value)
                if (
                    owner != obj
                    or attr not in names
                    or dest in copied
                    or dest == obj
                    or dest.startswith("__")
                ):
                    raise Unproved
                copied.add(dest)
            case _:
                raise Unproved
    return copied


def plain_methods(cls: ast.ClassDef) -> set[str]:
    names = set()
    for fn in cls.body:
        if not (
            isinstance(fn, ast.FunctionDef)
            and not fn.decorator_list
            and ordinary_args(fn, len(fn.args.args))
            and fn.name not in names
            and (not fn.name.startswith("_") or fn.name == "__init__")
        ):
            raise Unproved
        names.add(fn.name)
    return names


def _passive(
    b: PartialBindings,
    root: str,
    package: str,
    holder: str,
    owner: str,
    providers: str,
    provider: str,
    cls: ast.ClassDef,
    backend: ast.ClassDef,
    instance: ast.Assign,
) -> None:
    """Small closed package. All six modules have a complete structural audit."""
    trees = b.trees
    child = package.split("/")[1]
    origin = holder.split("/")[-1][:-3]
    if trees[root].body:
        match trees[root].body:
            case [ast.ImportFrom(level=1, module=mod, names=[ast.alias(name=n, asname=None)])] if (
                mod == child and n == origin and n != child
            ) or (mod is None and n == child):
                pass
            case _:
                raise Unproved
    match trees[package].body, trees[holder].body, trees[providers].body:
        case (
            [ast.ImportFrom(names=[_]), *exports],
            [ast.ImportFrom(names=[_]), ast.ImportFrom(names=[_]), ctor, *captures],
            [ast.ImportFrom(names=[_]), ast.Assign()],
        ) if ctor is instance:
            pass
        case _:
            raise Unproved
    if (
        trees[owner].body != [cls]
        or trees[provider].body != [backend]
        or backend.bases
        or backend.keywords
        or backend.decorator_list
        or backend.type_params
        or len(backend.body) != 1
        or not isinstance(backend.body[0], ast.Pass)
    ):
        raise Unproved
    names = plain_methods(cls)
    instance_name = instance.targets[0]
    assert isinstance(instance_name, ast.Name)
    saved = _copies(captures, instance_name.id, names)
    _copies(exports, origin, saved)


# Larger initializers also construct constants, clocks and sibling providers.
# Pin those audited statements and peer collection separately. Never use a
# digest as call evidence. Omit the target body and unrelated test bodies.
# Keep the constructor, provider classes, collection hooks and fixture setup.
INITIALIZERS = {
    "b2edb1206feed0e96fe9fa2d867ffaa1c3a851f72c1d52ffd9c7b00c40890062",
    "3dc3263e35e3fdfc01cca569a15365f22c801cd0442a273f18254b09356d8b49",
}
COLLECTIONS = {
    "0bb5eb377ff6597bec94e22c215cb22cbb83d8ad4e0ca3c7392f3ea6f6dad398",
    "7ced3fbdadf10c81f19f726ae29704d6c9e3b5f5dfb97caaab9f6202d191fb1e",
}


FIXTURE_COLLECTIONS = {
    "b12267bf39a4e7fba45d55eaf2dd408168a1534a77482a8d707bbb8c481ddf3e",
    "81393c59907ef4990b4dc8f357761cd61b33cac8e7aeb6bdf5e6f6795b99a887",
}


def _support(trees: dict[str, ast.Module]) -> str:
    digest = hashlib.sha256()
    for path, tree in sorted(trees.items()):
        digest.update(path.encode() + b"\0" + library_fingerprint(tree).encode())
    return digest.hexdigest()


def audited_setup(
    trees: dict[str, ast.Module],
    client: str | None,
    root: str,
    owner: str,
    cls: ast.ClassDef,
    method: ast.FunctionDef,
) -> bool:
    production = {p: t for p, t in trees.items() if p.startswith(root + "/")}
    peers = {}
    for path, tree in trees.items():
        if path == client or path in production:
            continue
        declarations: list[ast.stmt] = []
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                node = copy.copy(node)
                node.body = []
            declarations.append(node)
        peers[path] = ast.Module(body=declarations, type_ignores=[])
    stripped = copy.copy(cls)
    stripped.body = []
    for stmt in cls.body:
        if isinstance(stmt, ast.FunctionDef) and stmt is method:
            stmt = copy.copy(stmt)
            stmt.body = []
        stripped.body.append(stmt)
    production[owner] = ast.Module(
        body=[stripped if s is cls else s for s in trees[owner].body], type_ignores=[]
    )
    relative = {p[len(root) + 1 :]: tree for p, tree in production.items()}
    # Fixture-backed clients need their own module's registration and setup
    # checked as well. In that mode no collection module is omitted.
    allowed = COLLECTIONS if client is not None else FIXTURE_COLLECTIONS
    return _support(relative) in INITIALIZERS and _support(peers) in allowed


class Capture(NamedTuple):
    holder: str
    owner: str
    cls: ast.ClassDef
    method: ast.FunctionDef
    instance: ast.Assign
    providers: str
    supply: ast.Assign
    provider: str
    backend: ast.ClassDef
    dependency: str | None

    @property
    def target(self) -> str:
        return f"{self.owner}::{self.cls.name}.{self.method.name}"


def capture_method(b: PartialBindings, root: str, child: str, origin: str, alias: str) -> Capture:
    """Follow a saved method. Callers must still audit setup and any provider argument."""
    holder = f"{root}/{child}/{origin}.py"
    if holder not in b.trees:
        raise Unproved
    capture = _store(b, holder, alias)
    obj, name = _attribute(capture.value)
    instance = _store(b, holder, obj, capture)
    match instance.value:
        case ast.Call(func=make, args=[arg], keywords=[]):
            impl, class_name = _attribute(make)
            group, value = _attribute(arg)
        case _:
            raise Unproved
    _relative(b, holder, impl, instance)
    _relative(b, holder, group, instance, 2)
    owner = f"{root}/{child}/{impl}.py"
    providers = f"{root}/{group}/__init__.py"
    if owner not in b.trees or providers not in b.trees or group == child:
        raise Unproved
    # Follow construction only. Do not extend this edge into provider methods.
    supply = _store(b, providers, value)
    dependency: str | None = None
    match supply.value:
        case ast.Call(func=factory, args=[ast.Name(id=dep)], keywords=[]):
            dependency = dep
            module, provider_type = _attribute(factory)
        case ast.Call(func=factory, args=[], keywords=[]):
            module, provider_type = _attribute(factory)
        case _:
            raise Unproved
    _relative(b, providers, module, supply)
    provider = f"{root}/{group}/{module}.py"
    if provider not in b.trees:
        raise Unproved
    backend = b.binding(provider, provider_type)
    cls = b.binding(owner, class_name)
    if (
        not isinstance(backend, ast.ClassDef)
        or not isinstance(cls, ast.ClassDef)
        or cls.bases
        or cls.decorator_list
        or cls.keywords
        or cls.type_params
        or name.startswith("_")
    ):
        raise Unproved
    init = _ordinary(cls, "__init__", 2)
    method = _ordinary(cls, name, 1)
    receiver, param = init.args.args
    match body(init):
        case [ast.Assign(targets=[target], value=rhs)] if identifier(rhs, param.arg):
            stored, field = _attribute(target)
            if stored != receiver.arg or field.startswith("_") or field == name:
                raise Unproved
        case _:
            raise Unproved
    return Capture(
        holder, owner, cls, method, instance, providers, supply, provider, backend, dependency
    )


def _resolve(b: PartialBindings, client: str, root: str, child: str, public: str) -> str:
    # A qualified import of the actual child package, never a parent attribute
    # with the same spelling. Follow the two stores back to the constructor.
    parent = f"{root}/__init__.py"
    package = f"{root}/{child}/__init__.py"
    if (
        parent not in b.trees
        or package not in b.trees
        or child.startswith("_")
        or public.startswith("_")
    ):
        raise Unproved
    export = _store(b, package, public)
    origin, alias = _attribute(export.value)
    _relative(b, package, origin, export)
    row = capture_method(b, root, child, origin, alias)
    if row.dependency is not None:
        raise Unproved
    paths = {client, parent, package, row.holder, row.owner, row.providers, row.provider}
    if len(paths) != 7:
        raise Unproved
    if paths == b.trees.keys():
        _passive(
            b,
            parent,
            package,
            row.holder,
            row.owner,
            row.providers,
            row.provider,
            row.cls,
            row.backend,
            row.instance,
        )
    elif not audited_setup(b.trees, client, root, row.owner, row.cls, row.method):
        raise Unproved
    return row.target


def _site(fn: ast.FunctionDef) -> tuple[str, str, ast.Call, bool]:
    # The first operation is the call or the argument to standard deepcopy.
    # A later store also makes the imported name local throughout the test.
    match body(fn):
        case [ast.Assign(targets=[ast.Name()], value=ast.Call() as call), ast.Assert()]:
            pass
        case _:
            raise Unproved
    wrapped = dotted(call.func) == "copy.deepcopy"
    if wrapped:
        if len(call.args) != 1 or call.keywords or not isinstance(call.args[0], ast.Call):
            raise Unproved
        call = call.args[0]
    obj, attr = _attribute(call.func)
    local = audit(fn.body, local=True)
    for name in (obj, "copy") if wrapped else (obj,):
        if local.counts[name] or name in local.blocked:
            raise Unproved
    if (
        call.args
        or call.keywords
        or any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn))
    ):
        raise Unproved
    return obj, attr, call, wrapped


def _caller(b: PartialBindings, path: str, fn: ast.FunctionDef, child: str, wrapped: bool) -> str:
    binding = b.binding(path, child, fn)
    if not isinstance(binding, ast.ImportFrom) or not binding.module:
        raise Unproved
    root = binding.module
    if (
        "." in root
        or root in sys.stdlib_module_names
        or root == "pytest"
        or not from_name(binding, root, child)
        or path.startswith(root + "/")
        or b.binding(path, fn.name) is not fn
    ):
        raise Unproved
    for stmt in b.trees[path].body:
        if stmt is binding or isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        if isinstance(stmt, ast.FunctionDef) and stmt.name.startswith("test_"):
            if ordinary_args(stmt, 0) and not stmt.decorator_list:
                continue
        if isinstance(stmt, ast.Import) and len(stmt.names) == 1:
            item = stmt.names[0]
            if item.name in {"copy", "datetime", "pytest"} and not item.asname:
                continue
        raise Unproved
    if wrapped and not isinstance(b.binding(path, "copy", fn), ast.Import):
        raise Unproved
    return root


def index_package_methods(index: "Index") -> set[tuple[str, str]]:
    b = index.partials
    added: set[tuple[str, str]] = set()
    if (
        not b
        or len(b.trees) > 64
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return added
    cleared = set()
    attempts = 0
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test" or "." in symbol.name:
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not body(fn):
            continue
        try:
            child, public, call, wrapped = _site(fn)
            attempts += 1
            if attempts > 32:
                break
            root = _caller(b, symbol.path, fn, child, wrapped)
            target = _resolve(b, symbol.path, root, child, public)
        except Unproved:
            continue
        site = f"{symbol.path}:{call.lineno}"
        index.add_edge(
            sid,
            target,
            "call",
            f"{site} calls {dotted(call.func)}",
            SourceLocation(
                path=symbol.path, line=call.lineno, end_line=call.end_lineno or call.lineno
            ),
        )
        added.add((sid, target))
        cleared.add(f"Unresolved call {dotted(call.func)}: {site}")
    if cleared:
        index.warnings = [w for w in index.warnings if w not in cleared]
    return added

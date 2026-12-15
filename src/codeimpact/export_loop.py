"""Test-local data reads in a literal loop guarded by package attribute checks."""

import ast
import copy
import sys
from typing import TYPE_CHECKING, NamedTuple

from codeimpact.additive_exports import passive_statement
from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body
from codeimpact.explicit_reexports import Proof, literal_assignment
from codeimpact.export_list import Read
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _support
from codeimpact.partial_bindings import PartialBindings

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


class Loop(NamedTuple):
    root: str
    names: tuple[str, ...]
    site: ast.Attribute


def _loop(fn: ast.FunctionDef) -> Loop | None:
    if fn.decorator_list or not ordinary_args(fn, 1):
        return None
    match body(fn):
        case [
            ast.For(
                target=ast.Name(id=item),
                iter=ast.Tuple(elts=elements),
                orelse=[],
                body=[
                    ast.Assert(
                        test=ast.Call(
                            func=ast.Name(id="hasattr"),
                            args=[ast.Name(id=root), ast.Name(id=guard)],
                            keywords=[],
                        ),
                        msg=None,
                    ),
                    ast.Assert(
                        test=ast.Compare(
                            left=ast.Name(id=key),
                            ops=[ast.In()],
                            comparators=[
                                ast.Attribute(value=ast.Name(id=obj), attr="__all__") as site
                            ],
                        ),
                        msg=None,
                    ),
                ],
            )
        ] if (
            root == obj
            and item == guard == key
            and len({fn.args.args[0].arg, item, root, "hasattr"}) == 4
            and not any(s.startswith("__") for s in (fn.args.args[0].arg, item, root))
            and 1 <= len(elements) <= 16
        ):
            names = tuple(
                e.value
                for e in elements
                if isinstance(e, ast.Constant)
                and isinstance(e.value, str)
                and len(e.value) <= 64
                and e.value.isidentifier()
                and not e.value.startswith("_")
            )
            if len(names) == len(elements):
                return Loop(root, names, site)
    return None


def _named_import(stmt: ast.stmt, root: str) -> str | None:
    match stmt:
        case ast.ImportFrom(level=0, module=module, names=[ast.alias(name=name, asname=None)]) if (
            module == root and name.isidentifier() and not name.startswith("_")
        ):
            return name
    return None


def _peer(fn: ast.stmt, root: str, count: int) -> bool:
    """Allow a plain sibling to import an attribute and check its callability."""
    if not (
        isinstance(fn, ast.FunctionDef)
        and fn.name.startswith("test_")
        and not fn.decorator_list
        and ordinary_args(fn, count)
    ):
        return False
    match body(fn):
        case [
            stmt,
            ast.Assert(
                test=ast.Call(func=ast.Name(id="callable"), args=[ast.Name(id=name)], keywords=[]),
                msg=None,
            ),
        ]:
            return name != "callable" and _named_import(stmt, root) == name
    return False


def _closed(
    b: PartialBindings,
    package: str,
    root: str,
    binding: ast.Import,
    cls: ast.ClassDef,
    fn: ast.FunctionDef,
) -> bool:
    # Check the whole passive import closure, including the supplying modules.
    proof = Proof(b)
    if not proof.initialized(package):
        return False
    for path, tree in b.trees.items():
        if path in proof.checked:
            continue
        for stmt in tree.body:
            if stmt is binding or passive_statement(stmt):
                continue
            if stmt is cls:
                if all(m is fn or passive_statement(m) or _peer(m, root, 1) for m in cls.body):
                    continue
            elif _peer(stmt, root, 0):
                continue
            return False
    return True


def _audited(
    b: PartialBindings, root: str, client: str, cls: ast.ClassDef, fn: ast.FunctionDef
) -> bool:
    # Bound the larger transitive imports and collection effects separately.
    # Keep all peers and the class header. Omit only the independently
    # checked final assignment and method, including the method's name.
    package = {p[len(root) + 1 :]: t for p, t in b.trees.items() if p.startswith(root + "/")}
    package["__init__.py"] = ast.Module(body=package["__init__.py"].body[:-1], type_ignores=[])
    if _support(package) != "406bdfa93e0a019acd90b52761ed582c10e0c58d4175feb8fa83d79b88ca4a64":
        return False
    peers = {p: t for p, t in b.trees.items() if not p.startswith(root + "/")}
    owner = copy.copy(cls)
    owner.body = [ast.Pass() if m is fn else m for m in cls.body]
    peers[client] = ast.Module(
        body=[owner if s is cls else s for s in peers[client].body], type_ignores=[]
    )
    return _support(peers) == "cbddf63b858aaef8d863337400f36ed087075cea5462bf964ac70090f4221338"


def _present(b: PartialBindings, root: str, package: str, table: ast.Assign, name: str) -> bool:
    # Require an ordinary, already bound attribute. Never infer it from __all__.
    if f"{root}.{name}" in b.modules:
        return False
    value = b.binding(package, name, table)
    if isinstance(value, ast.ImportFrom):
        if value.level != 1 or not value.module or not value.module.isidentifier():
            return False
        source = b.modules.get(f"{root}.{value.module}")
        if not source or not any(a.name == name and not a.asname for a in value.names):
            return False
        value = b.binding(source, name)
    return (isinstance(value, ast.FunctionDef) and not value.decorator_list) or (
        isinstance(value, ast.Assign) and literal_assignment(value)
    )


def _prefix(
    b: PartialBindings, loop: Loop, package: str, table: ast.Assign, listed: set[str]
) -> int | None:
    for position, name in enumerate(loop.names):
        if not _present(b, loop.root, package, table, name):
            return None
        if name not in listed:
            return position
    return len(loop.names)


def loop_reads(index: "Index") -> dict[str, Read]:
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
        if symbol.kind != "test" or symbol.name.count(".") != 1:
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not (loop := _loop(fn)):
            continue
        attempts += 1
        if attempts > 8:
            break
        root, names, site = loop
        client = symbol.path
        cls = b.binding(client, symbol.name.split(".")[0])
        package = f"{root}/__init__.py"
        scope = b.scopes[client]
        if (
            root in sys.stdlib_module_names
            or client.startswith(root + "/")
            or b.modules.get(root) != package
            or not isinstance(cls, ast.ClassDef)
            or not cls.name.startswith("Test")
            or cls.bases
            or cls.keywords
            or cls.decorator_list
            or cls.type_params
            or fn not in cls.body
            or sum(getattr(m, "name", None) == fn.name for m in cls.body) != 1
            or scope.counts["hasattr"]
            or "hasattr" in scope.blocked
        ):
            continue
        binding = b.binding(client, root, cls)
        table = b.binding(package, "__all__")
        if not (
            isinstance(binding, ast.Import)
            and len(binding.names) == 1
            and binding.names[0].name == root
            and not binding.names[0].asname
            and isinstance(table, ast.Assign)
            and table is b.trees[package].body[-1]
            and isinstance(table.value, ast.List)
            and literal_assignment(table)
        ):
            continue
        listed = b.exports(package)
        if (
            listed is None
            or len(listed) != len(table.value.elts)
            or not all(n.isidentifier() for n in listed)
        ):
            continue
        if not (_closed(b, package, root, binding, cls, fn) or _audited(b, root, client, cls, fn)):
            continue
        # The first failed membership is itself a read, but later iterations
        # cannot contribute. An unproved guard invalidates this revision.
        passed = _prefix(b, loop, package, table, listed)
        if passed is None:
            continue
        reached = min(passed + 1, len(names))
        target = package + "::<module>"
        index.add_edge(
            sid,
            target,
            "module",
            f"{client}:{site.lineno} checks membership in {root}.__all__ assigned at "
            f"{package}:{table.lineno} after hasattr ({reached} of {len(names)} loop inputs)",
            SourceLocation(path=client, line=site.lineno, end_line=site.end_lineno or site.lineno),
        )
        # On an unchanged loop the successful prefix fully describes the
        # observable answers. An unrelated list edit cannot shorten the path.
        reads[sid] = Read(target, target, names[:passed])
    return reads

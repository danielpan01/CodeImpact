"""Data reads of inherited functions in a bounded inspect.getmembers loop."""

import ast
import sys
from typing import TYPE_CHECKING, NamedTuple

from codeimpact.additive_exports import passive_statement
from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _support
from codeimpact.partial_bindings import PartialBindings

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


class Reader(NamedTuple):
    child: str
    parent: str
    enumeration: ast.Call
    lookup: ast.Call
    excluded: set[str]


def _reader(fn: ast.FunctionDef) -> Reader | None:
    if fn.decorator_list or not ordinary_args(fn, 0):
        return None
    match body(fn):
        case [
            ast.For(
                target=ast.Tuple(elts=[ast.Name(id=key), ast.Name(id=value)]),
                iter=ast.Call(
                    func=ast.Attribute(value=ast.Name(id="inspect"), attr="getmembers"),
                    args=[ast.Name(id=child)],
                    keywords=[],
                ) as enumeration,
                orelse=[],
                body=[
                    ast.If(
                        test=ast.Compare(
                            left=ast.Name(id=item),
                            ops=[ast.In()],
                            comparators=[ast.Tuple(elts=items) | ast.List(elts=items)],
                        ),
                        body=[ast.Continue()],
                        orelse=[],
                    ),
                    ast.Assert(
                        test=ast.Compare(
                            left=ast.Name(id=seen),
                            ops=[ast.Is()],
                            comparators=[
                                ast.Call(
                                    func=ast.Name(id="getattr"),
                                    args=[ast.Name(id=parent), ast.Name(id=arg)],
                                    keywords=[],
                                ) as lookup
                            ],
                        ),
                        msg=None,
                    ),
                ],
            )
        ] if (
            item == arg == key
            and seen == value
            and len({key, value, child, parent, "inspect", "getattr"}) == 6
            and 1 <= len(items) <= 16
        ):
            excluded = {
                n.value
                for n in items
                if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) <= 64
            }
            if len(excluded) == len(items):
                return Reader(child, parent, enumeration, lookup, excluded)
    return None


def _class(
    b: PartialBindings, path: str, name: str, use: ast.AST | None
) -> tuple[str, ast.ClassDef] | None:
    """At most a direct import and one explicit relative package re-export."""
    for hop in range(3):
        binding = b.binding(path, name, use)
        if isinstance(binding, ast.ClassDef):
            if not (binding.decorator_list or binding.keywords or binding.type_params):
                return path, binding
            return None
        if not (
            isinstance(binding, ast.ImportFrom)
            and binding.module
            and binding.level in (0, 1)
            and all(not n.asname and n.name != "*" for n in binding.names)
            and (hop == 0 or (path.endswith("/__init__.py") and binding.level == 1))
        ):
            return None
        module = b.imports[path][name][0].rpartition(".")[0]
        if module.partition(".")[0] in sys.stdlib_module_names or module not in b.modules:
            return None
        path = b.modules[module]
        use = None
        # Imported classes must be unique over the entire exporting module.
        if path not in b.trees:
            return None
    return None


# These declarations can precede ordinary method names in the sorted result.
# Some, including annotations and definition lines, vary by Python version.
_CLASS_METADATA = {
    "__doc__",
    "__module__",
    "__dict__",
    "__init_subclass__",
    "__subclasshook__",
    "__annotations__",
    "__firstlineno__",
    "__static_attributes__",
    "__annotate__",
}

# The two audited larger contexts include the package initializers, every
# production module and all peer files. Check the client separately below.
_CONTEXTS = {
    "8c0d328493e615c3765666ddad6d4869acbf859a39fd15456d8c284a4d3f216b",
    "38724214820eb753755e15d21d4e19be076105ae266c56c24d7e448f2d667f89",
}


def _passive(
    b: PartialBindings,
    client: str,
    read: Reader,
    base: tuple[str, ast.ClassDef],
    derived: tuple[str, ast.ClassDef],
) -> bool:
    _, parent = base
    path, child = derived
    # Small layouts contain only the two classes and the reader. More
    # complex imports and definition-time expressions need a separate audit.
    for file, tree in b.trees.items():
        if file == client:
            continue
        for stmt in tree.body:
            if stmt in (parent, child) or passive_statement(stmt):
                continue
            # A passive package may explicitly re-export its classes. The
            # subclass module can import its base from the defining module.
            if (
                isinstance(stmt, ast.ImportFrom)
                and stmt.level == 1
                and stmt.module
                and stmt.module.isidentifier()
                and (file.endswith("/__init__.py") or file == path)
                and all(
                    a.asname is None
                    and a.name in (read.child, read.parent)
                    and (file.endswith("/__init__.py") or a.name == read.parent)
                    and _class(b, file, a.name, None)
                    == (base if a.name == read.parent else derived)
                    for a in stmt.names
                )
            ):
                continue
            return False
    return True


def _members(b: PartialBindings, client: str, fn: ast.FunctionDef, read: Reader) -> list[str]:
    scope = b.scopes[client]
    if (
        b.binding(client, fn.name) is not fn
        or scope.counts["getattr"]
        or "getattr" in scope.blocked
        or any(m.split(".")[0] == "inspect" for m in b.modules)
    ):
        return []
    inspect = b.binding(client, "inspect", fn)
    match inspect:
        case ast.Import(names=[ast.alias(name="inspect", asname=None)]):
            pass
        case _:
            return []
    base = _class(b, client, read.parent, fn)
    derived = _class(b, client, read.child, fn)
    if not base or not derived:
        return []
    owner, parent = base
    path, child = derived
    if (
        parent.bases
        or len(child.bases) != 1
        or not isinstance(child.bases[0], ast.Name)
        or child.bases[0].id != read.parent
        or _class(b, path, read.parent, child) != base
        or not all(passive_statement(s) for s in child.body)
    ):
        return []

    # The complete client is closed. No setup hooks, alias assignments,
    # wildcard imports, additional registrations or ambient mutations.
    for stmt in b.trees[client].body:
        if stmt in (inspect, fn, parent, child) or passive_statement(stmt):
            continue
        if not (
            isinstance(stmt, ast.ImportFrom)
            and not stmt.level
            and all(
                a.asname is None
                and a.name in (read.parent, read.child)
                and b.binding(client, a.name, fn) is stmt
                for a in stmt.names
            )
        ):
            return []

    simple = _passive(b, client, read, base, derived)
    if not simple and _support({p: t for p, t in b.trees.items() if p != client}) not in _CONTEXTS:
        return []
    members = []
    names = set()
    for node in parent.body:
        if passive_statement(node):
            continue
        if not simple and isinstance(node, ast.AnnAssign) and node.value is None:
            continue
        if not (
            isinstance(node, ast.FunctionDef)
            and not node.decorator_list
            and node.name not in names
            and (
                not node.name.startswith("__")
                or node.name
                in {
                    "__init__",
                    "__repr__",
                    "__len__",
                    "__contains__",
                    "__iter__",
                    "__next__",
                }
            )
        ):
            return []
        if simple and not ordinary_args(node, len(node.args.args)):
            return []
        names.add(node.name)
        if not node.name.startswith("__") and node.name not in read.excluded:
            members.append(f"{owner}::{parent.name}.{node.name}")
    return members if len(members) <= 64 else []


def inherited_reads(index: "Index") -> set[tuple[str, str]]:
    """Index object reads, never calls. Enumeration completes before the first assertion."""
    b = index.partials
    if (
        not b
        or len(b.trees) > 64
        or not any("inspect" in imports for imports in b.imports.values())
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return set()
    pairs = set()
    attempts = 0
    for sid, symbol in sorted(index.nodes.items()):
        if symbol.kind != "test" or "." in symbol.name:
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not (read := _reader(fn)):
            continue
        attempts += 1
        if attempts > 8:
            break
        for member in _members(b, symbol.path, fn, read):
            if member not in index.nodes:
                continue
            sites = [read.enumeration]
            # A prior identity assertion can stop the loop. Do not attribute
            # the later getattr unless the literal guard skips class metadata.
            if _CLASS_METADATA <= read.excluded:
                sites.append(read.lookup)
            for site in sites:
                index.add_edge(
                    sid,
                    member,
                    "module",
                    f"{ast.unparse(site)} reads inherited member {index.nodes[member].name}",
                    SourceLocation(
                        path=symbol.path, line=site.lineno, end_line=site.end_lineno or site.lineno
                    ),
                )
            pairs.add((sid, member))
    return pairs

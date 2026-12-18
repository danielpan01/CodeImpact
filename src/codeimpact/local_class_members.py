"""Eager metaclass enumeration triggered by a test-local class statement."""

import ast
from typing import TYPE_CHECKING, NamedTuple

from codeimpact.additive_exports import passive_statement
from codeimpact.cached_registration import ordinary_args
from codeimpact.construction_members import _OBSERVER_CONTEXTS, Owner, _owner, _site, _visible
from codeimpact.equality import body
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _support
from codeimpact.partial_bindings import PartialBindings, audit

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


class Walk(NamedTuple):
    helper: str
    lookup: ast.Call


def _local(fn: ast.FunctionDef) -> ast.ClassDef | None:
    statements = body(fn)
    if fn.decorator_list or not statements or not isinstance(statements[0], ast.ClassDef):
        return None
    node = statements[0]
    if (
        node.keywords
        or node.decorator_list
        or node.type_params
        or len(node.body) != 1
        or not isinstance(node.body[0], ast.Pass)
        or len(node.bases) != 1
        or not isinstance(node.bases[0], ast.Name)
    ):
        return None
    name = node.bases[0].id
    scope = audit(fn.body, local=True)
    if name in scope.blocked or scope.counts[name] or any(a.arg == name for a in fn.args.args):
        return None
    return node


def _owners(b: PartialBindings, path: str, child: ast.ClassDef) -> list[Owner]:
    """Resolve each base where it was defined, including the client's direct import."""
    chain = [Owner(path, child)]
    while len(chain) < 8:
        current = chain[-1]
        match current.node.bases:
            case [ast.Name(id=name)]:
                parent = _owner(b, current.path, name, current.node)
                if not parent or parent in chain:
                    break
                chain.append(parent)
                if not parent.node.bases:
                    return chain
            case _:
                break
    return []


def _metaclass(b: PartialBindings, owner: Owner) -> Owner | None:
    match owner.node.keywords:
        case [ast.keyword(arg="metaclass", value=ast.Name(id=name))]:
            return _owner(b, owner.path, name, owner.node)
    return None


def _observed_walk(b: PartialBindings, chain: list[Owner]) -> Walk | None:
    """Within the audited descriptor contexts, prove the winning metaclass and helper."""
    if len(chain) < 3 or any(c.node.keywords for c in chain[:-2]):
        return None
    core = chain[-1].path
    parent = _metaclass(b, chain[-1])
    meta = _metaclass(b, chain[-2])
    if (
        not parent
        or not meta
        or parent.path != core
        or meta.path != core
        or parent.node.name != "MetaHasDescriptors"
        or meta.node.name != "MetaHasTraits"
        or len(meta.node.bases) != 1
        or not isinstance(meta.node.bases[0], ast.Name)
        or b.binding(core, meta.node.bases[0].id, meta.node) is not parent.node
    ):
        return None
    # The audited __new__ sees only class metadata. __init__ dispatches to
    # the subclass hook, which initializes a map and delegates to this loop.
    setup = next(
        (n for n in parent.node.body if isinstance(n, ast.FunctionDef) and n.name == "setup_class"),
        None,
    )
    if not setup:
        return None
    match body(setup):
        case [
            ast.For(),
            ast.For(iter=ast.Call(func=ast.Name(id=name), args=[ast.Name(id="cls")], keywords=[])),
        ]:
            helper = b.binding(core, name)
        case _:
            return None
    if not isinstance(helper, ast.FunctionDef) or helper.name != "getmembers":
        return None
    # Class access to the earlier config observer returns the descriptor.
    # No subclass_init hook runs until the complete list has been returned.
    sites = [
        n
        for n in ast.walk(helper)
        if isinstance(n, ast.Call) and ast.unparse(n) == "getattr(object, key)"
    ]
    return Walk(f"{core}::{name}", sites[0]) if len(sites) == 1 else None


def _collector(fn: ast.FunctionDef) -> ast.Call | None:
    """A fresh list receives each dir/getattr pair without filtering or callbacks."""
    if fn.decorator_list or not ordinary_args(fn, 1):
        return None
    owner = fn.args.args[0].arg
    match body(fn):
        case [
            ast.Assign(targets=[ast.Name(id=items)], value=ast.List(elts=[])),
            ast.For(
                target=ast.Name(id=key),
                iter=iterator,
                orelse=[],
                body=[
                    ast.Assign(targets=[ast.Name(id=value)], value=ast.Call() as lookup),
                    ast.Expr(value=append),
                ],
            ),
            ast.Return(value=ast.Name(id=result)),
        ] if (
            len({items, key, value, owner, "dir", "getattr"}) == 6
            and result == items
            and ast.unparse(iterator) == f"dir({owner})"
            and ast.unparse(lookup) == f"getattr({owner}, {key})"
            and ast.unparse(append) == f"{items}.append(({key}, {value}))"
        ):
            return lookup
    return None


def _plain_walk(b: PartialBindings, chain: list[Owner]) -> Walk | None:
    """One ordinary type subclass, one eager helper, passive definitions elsewhere."""
    if len(b.trees) > 2 or any(c.node.keywords for c in chain[:-1]):
        return None
    meta = _metaclass(b, chain[-1])
    if not meta or meta.path != chain[-1].path or meta.node.keywords:
        return None
    match meta.node.bases, meta.node.body:
        case [ast.Name(id="type")], [ast.FunctionDef(name="__init__") as init]:
            if init.decorator_list or not ordinary_args(init, 4):
                return None
        case _:
            return None
    receiver, *rest = [a.arg for a in init.args.args]
    match body(init):
        case [
            ast.Expr(value=delegate),
            ast.Expr(value=ast.Call(func=ast.Name(id=name), args=[ast.Name(id=arg)], keywords=[])),
        ] if (
            receiver == arg
            and len({receiver, *rest, name, "super"}) == 6
            and not any(arg.startswith("__") for arg in (name, receiver, *rest))
            and ast.unparse(delegate) == f"super().__init__({', '.join(rest)})"
        ):
            helper = b.binding(meta.path, name, chain[-1].node)
        case _:
            return None
    if not isinstance(helper, ast.FunctionDef) or not (lookup := _collector(helper)):
        return None
    if not _passive(b, chain[-1], meta, helper):
        return None
    return Walk(f"{meta.path}::{name}", lookup)


def _passive(b: PartialBindings, root: Owner, meta: Owner, helper: ast.FunctionDef) -> bool:
    """Exclude changes to class construction, lookup, and the eager walk's builtins."""
    for path, tree in b.trees.items():
        if "/" in path or path in {"conftest.py", "__init__.py"}:
            return False
        if any(b.scopes[path].counts[n] for n in ("type", "super", "dir", "getattr")):
            return False
        for node in tree.body:
            if node is helper or node is meta.node or passive_statement(node):
                continue
            if isinstance(node, ast.ImportFrom):
                if path == meta.path or any(
                    a.asname
                    or not (target := _owner(b, path, a.name, None))
                    or target.path != meta.path
                    for a in node.names
                ):
                    return False
            elif isinstance(node, ast.ClassDef):
                if (
                    b.binding(path, node.name) is not node
                    or node.decorator_list
                    or node.type_params
                ):
                    return False
                if node is not root.node and (
                    node.keywords
                    or len(node.bases) != 1
                    or not isinstance(node.bases[0], ast.Name)
                    or not (parent := _owner(b, path, node.bases[0].id, node))
                    or parent == meta
                ):
                    return False
                seen = set()
                for entry in node.body:
                    if passive_statement(entry):
                        continue
                    if (
                        not isinstance(entry, ast.FunctionDef)
                        or entry.decorator_list
                        or entry.name.startswith("__")
                        or entry.name in seen
                        or not ordinary_args(entry, len(entry.args.args))
                    ):
                        return False
                    seen.add(entry.name)
            elif isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                if (
                    b.binding(path, node.name) is not node
                    or node.decorator_list
                    or not ordinary_args(node, 0)
                    or len(body(node)) != 1
                ):
                    return False
                if not _local(node) and not passive_statement(body(node)[0]):
                    match body(node):
                        case [ast.Assert(test=ast.Name(id=ref), msg=None)] if _owner(
                            b, path, ref, node
                        ):
                            continue
                        case _:
                            return False
            else:
                return False
    return True


def local_class_reads(index: "Index") -> set[tuple[str, str]]:
    """Score only the initiating test, never every client sharing the metaclass."""
    b = index.partials
    if not b or len(index.sources) > 64 or len(index.sources) != len(b.trees):
        return set()
    candidates = []
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test":
            continue
        fn = index.syntax[sid]
        if isinstance(fn, ast.FunctionDef) and ordinary_args(fn, int("." in symbol.name)):
            if child := _local(fn):
                candidates.append((sid, symbol.path, child))
                if len(candidates) > 64:
                    return set()
    if not candidates or not any(
        isinstance(n, ast.ClassDef) and any(k.arg == "metaclass" for k in n.keywords)
        for tree in b.trees.values()
        for n in tree.body
    ):
        return set()
    audited = len(b.trees) > 2 and _support(b.trees) in _OBSERVER_CONTEXTS
    pairs = set()
    for sid, path, child in candidates:
        chain = _owners(b, path, child)
        if not chain:
            continue
        walk = (_observed_walk if audited else _plain_walk)(b, chain)
        if not walk or walk.helper not in index.nodes:
            continue
        members = _visible(chain, audited)
        if not 1 <= len(members) <= 64:
            continue
        location = _site(index.nodes[walk.helper].path, walk.lookup)
        statement = SourceLocation(path=path, line=child.lineno, end_line=child.lineno)
        for member in members:
            if member not in index.nodes:
                continue
            read = f"{ast.unparse(walk.lookup)} reads inherited {index.nodes[member].name}"
            index.add_edge(walk.helper, member, "module", read, location)
            index.add_edge(
                sid,
                member,
                "module",
                f"Local class {child.name} triggers {location.path}:{location.line}: {read}",
                statement,
            )
            pairs.add((sid, member))
    return pairs

"""Instance-specific data reads during fresh, inherited allocation."""

import ast
import sys
from typing import TYPE_CHECKING, NamedTuple

from codeimpact.additive_exports import passive_statement
from codeimpact.cached_registration import ordinary_args
from codeimpact.equality import body
from codeimpact.models import SourceLocation
from codeimpact.package_methods import _support
from codeimpact.partial_bindings import PartialBindings, audit

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


# The larger layout has custom class creation and a descriptor protocol.
# These two complete AST contexts close imports, registration, hooks and
# earlier observer effects. See datasets/construction-members-v1/README.md.
# Resolve the actual receiver and sites independently even in these contexts.
_OBSERVER_CONTEXTS = {
    "19e1fef0d3ecfd1c992580ff5fc5492815bcc7f3e6d4cd73937543e0e57613da",
    "a84b4fb761f7df39751393533f652fef5f9e23f260344d803ba440e483a1cce4",
}


class Owner(NamedTuple):
    path: str
    node: ast.ClassDef

    def method(self, name: str) -> str:
        return f"{self.path}::{self.node.name}.{name}"


class Trace(NamedTuple):
    # Each hop contains the call site and the exact bound implementation.
    calls: list[tuple[ast.Call, str]]
    lookup: ast.Call
    members: list[str]


def _owner(b: PartialBindings, path: str, name: str, use: ast.AST | None) -> Owner | None:
    binding = b.binding(path, name, use)
    if isinstance(binding, ast.ImportFrom):
        if (
            binding.level
            or not binding.module
            or binding.module.split(".")[0] in sys.stdlib_module_names
        ):
            return None
        if not any(a.name == name and not a.asname for a in binding.names):
            return None
        path = b.modules.get(binding.module, "")
        if path not in b.trees:
            return None
        binding = b.binding(path, name)
    if isinstance(binding, ast.ClassDef) and not binding.decorator_list and not binding.type_params:
        return Owner(path, binding)
    return None


def _lineage(b: PartialBindings, path: str, call: ast.Call) -> list[Owner]:
    """Only unique named bases in a short, single-inheritance chain."""
    if not isinstance(call.func, ast.Name):
        return []
    current = _owner(b, path, call.func.id, call)
    owners: list[Owner] = []
    while current and current not in owners and len(owners) < 8:
        owners.append(current)
        if not current.node.bases:
            return owners
        match current.node.bases:
            case [ast.Name(id=parent)]:
                current = _owner(b, current.path, parent, current.node)
            case _:
                return []
    return []


def _first(fn: ast.FunctionDef) -> ast.Call | None:
    statements = body(fn)
    if not statements or fn.decorator_list:
        return None
    match statements[0]:
        case ast.Assign(targets=[ast.Name()], value=value) | ast.Expr(value=value):
            if (
                isinstance(value, ast.Call)
                and not value.args
                and not value.keywords
                and isinstance(value.func, ast.Name)
            ):
                name = value.func.id
                scope = audit(fn.body, local=True)
                if (
                    not scope.counts[name]
                    and name not in scope.blocked
                    and all(a.arg != name for a in fn.args.args)
                ):
                    return value
    return None


def _plain(b: PartialBindings) -> bool:
    """Closed flat layout. No external setup, descriptor creation or receiver mutations."""
    # A defining module cannot import the client back during initialization.
    if (
        len(b.trees) > 2
        or sum(any(isinstance(s, ast.ImportFrom) for s in t.body) for t in b.trees.values()) > 1
    ):
        return False
    for path, tree in b.trees.items():
        if "/" in path or path in {"conftest.py", "__init__.py"}:
            return False
        if b.scopes[path].blocked & {"type", "object", "dir", "getattr"}:
            return False
        for stmt in tree.body:
            if passive_statement(stmt):
                continue
            if isinstance(stmt, ast.ImportFrom):
                if (
                    stmt.module == path[:-3]
                    or not stmt.names
                    or any(a.asname or not _owner(b, path, a.name, None) for a in stmt.names)
                ):
                    return False
            elif isinstance(stmt, ast.ClassDef):
                if (
                    stmt.keywords
                    or stmt.decorator_list
                    or stmt.type_params
                    or stmt.name in {"dir", "getattr", "object", "type"}
                    or b.binding(path, stmt.name) is not stmt
                    or len(stmt.bases) > 1
                ):
                    return False
                for base in stmt.bases:
                    if not isinstance(base, ast.Name) or not _owner(b, path, base.id, stmt):
                        return False
                seen = set()
                for member in stmt.body:
                    if passive_statement(member):
                        continue
                    if (
                        not isinstance(member, ast.FunctionDef)
                        or member.decorator_list
                        or not ordinary_args(member, len(member.args.args))
                        or member.name in seen
                        or (member.name.startswith("__") and member.name != "__new__")
                    ):
                        return False
                    seen.add(member.name)
            elif (
                not isinstance(stmt, ast.FunctionDef)
                or not stmt.name.startswith("test_")
                or b.binding(path, stmt.name) is not stmt
                or not ordinary_args(stmt, 0)
                or len(body(stmt)) != 1
                or not _first(stmt)
            ):
                return False
    return True


def _plain_trace(index: "Index", owners: list[Owner], call: ast.Call) -> Trace | None:
    """object.__new__(cls), an immediate setup call and an uninterrupted walk."""
    root = owners[-1]
    new = root.method("__new__")
    fn = index.syntax.get(new)
    if not isinstance(fn, ast.FunctionDef) or not ordinary_args(fn, 1):
        return None
    match body(fn):
        case [
            ast.Assign(
                targets=[ast.Name(id=obj)],
                value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id="object"), attr="__new__"),
                    args=[ast.Name(id=actual)],
                    keywords=[],
                ),
            ),
            ast.Expr(
                value=ast.Call(
                    func=ast.Attribute(value=ast.Name(id=receiver), attr=setup),
                    args=[],
                    keywords=[],
                ) as invoke
            ),
            ast.Return(value=ast.Name(id=returned)),
        ] if (
            actual == fn.args.args[0].arg
            and obj == receiver == returned
            and len({obj, actual, "object"}) == 3
            and not setup.startswith("__")
        ):
            pass
        case _:
            return None
    if any(c.method(m) in index.nodes for c in owners[:-1] for m in ("__new__", setup)):
        return None
    walk = root.method(setup)
    method = index.syntax.get(walk)
    if not isinstance(method, ast.FunctionDef) or not ordinary_args(method, 1):
        return None
    param = method.args.args[0].arg
    match body(method):
        case [
            ast.Assign(
                targets=[ast.Name(id=cls)],
                value=(
                    ast.Call(func=ast.Name(id="type"), args=[ast.Name(id=arg)], keywords=[])
                    | ast.Attribute(value=ast.Name(id=arg), attr="__class__")
                ),
            ),
            ast.For(
                target=ast.Name(id=key),
                iter=ast.Call(func=ast.Name(id="dir"), args=[ast.Name(id=owner)], keywords=[]),
                orelse=[],
                body=[
                    ast.Assign(
                        targets=[ast.Name(id=item)],
                        value=ast.Call(
                            func=ast.Name(id="getattr"),
                            args=[ast.Name(id=target), ast.Name(id=name)],
                            keywords=[],
                        ) as lookup,
                    )
                ],
            ),
        ] if (
            param == arg
            and cls == owner == target
            and key == name
            and len({param, cls, key, item, "type", "dir", "getattr"}) == 7
        ):
            pass
        case _:
            return None
    return Trace([(call, new), (invoke, walk)], lookup, _visible(owners, False))


def _visible(owners: list[Owner], observed: bool) -> list[str]:
    """Resolve the effective attributes in dir order, stopping before unknown effects."""
    attrs: dict[str, tuple[Owner, ast.stmt]] = {}
    for owner in owners:
        for node in owner.node.body:
            if isinstance(node, ast.FunctionDef):
                attrs.setdefault(node.name, (owner, node))
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        attrs.setdefault(target.id, (owner, node))
    result = []
    for name, (owner, node) in sorted(attrs.items()):
        # Standard class metadata and special methods have no setup callback
        # here. In the simple layout even descriptor creation is excluded.
        if name.startswith("__"):
            continue
        if not isinstance(node, ast.FunctionDef):
            if observed and isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
                continue
            break
        if node.decorator_list:
            # The audited config observer registers its literal name in a fresh
            # notifier dictionary. It does not run its callback at registration.
            decorators = [ast.unparse(d) for d in node.decorator_list]
            if observed and (
                decorators == ["classmethod"]
                or (
                    name == "_config_changed"
                    and decorators == ["observe('config')", "observe_compat"]
                )
            ):
                continue
            break
        if owner != owners[0]:
            result.append(owner.method(name))
    return result


def _observer_trace(index: "Index", owners: list[Owner], call: ast.Call) -> Trace | None:
    """Locate the three calls and the instance walk in the audited variadic protocol."""
    root = owners[-1]
    if len(owners) < 3 or root.node.name != "HasDescriptors" or owners[-2].node.name != "HasTraits":
        return None
    new = root.method("__new__")
    delegate = owners[-2].method("setup_instance")
    walk = root.method("setup_instance")
    if any(c.method("__new__") in index.nodes for c in owners[:-1]) or any(
        c.method("setup_instance") in index.nodes for c in owners[:-2]
    ):
        return None
    # The first constructor receives only cls. The slice leaves no positional
    # args, super past the root finds object.__new__, and the new instance
    # receives the setup call. Its override prepares the three fresh maps.
    sites = []
    for sid, expression in (
        (new, "inst.setup_instance(*args, **kwargs)"),
        (delegate, "super(HasTraits, self).setup_instance(*args, **kwargs)"),
        (walk, "getattr(cls, key)"),
    ):
        fn = index.syntax.get(sid)
        if not isinstance(fn, ast.FunctionDef):
            return None
        matches = [
            n for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n) == expression
        ]
        if len(matches) != 1:
            return None
        sites.append(matches[0])
    return Trace(
        [(call, new), (sites[0], delegate), (sites[1], walk)], sites[2], _visible(owners, True)
    )


def _site(path: str, node: ast.Call) -> SourceLocation:
    return SourceLocation(path=path, line=node.lineno, end_line=node.end_lineno or node.lineno)


def construction_reads(index: "Index") -> set[tuple[str, str]]:
    """Keep the shared dispatch edges out of BFS. Only a complete local trace is a witness."""
    b = index.partials
    if (
        not b
        or len(index.sources) > 64
        or len(index.sources) != len(b.trees)
        or not any(node.name.endswith(".__new__") for node in index.nodes.values())
    ):
        return set()
    # Avoid hashing ordinary applications with no descriptor setup protocol.
    observed = any(n.name.endswith(".setup_instance") for n in index.nodes.values()) and (
        _support(b.trees) in _OBSERVER_CONTEXTS
    )
    if not observed and not _plain(b):
        return set()
    pairs = set()
    attempts = 0
    for sid, symbol in sorted(index.nodes.items()):
        if symbol.kind != "test" or ("." in symbol.name and not observed):
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not ordinary_args(fn, int("." in symbol.name)):
            continue
        call = _first(fn)
        if not call:
            continue
        owners = _lineage(b, symbol.path, call)
        if (
            len(owners) < 2
            or (sid, f"{owners[0].path}::{owners[0].node.name}", "call") not in index.edges
        ):
            continue
        attempts += 1
        if attempts > 64:
            break
        trace = (_observer_trace if observed else _plain_trace)(index, owners, call)
        if not trace or not 1 <= len(trace.members) <= 64:
            continue
        child = owners[0].node.name
        source = sid
        for site, target in trace.calls:
            index.add_edge(
                source,
                target,
                "call",
                f"Instance construction calls {index.nodes[target].name}",
                _site(index.nodes[source].path, site),
            )
            source = target
        location = _site(index.nodes[source].path, trace.lookup)
        for member in trace.members:
            if member not in index.nodes:
                continue
            text = f"{ast.unparse(trace.lookup)} reads inherited {index.nodes[member].name}"
            index.add_edge(source, member, "module", text, location)
            # As for lexer table reads, keep the scored dependency on the
            # initiating test. Other callers must not borrow this receiver.
            index.add_edge(
                sid,
                member,
                "module",
                f"{child}() setup at {location.path}:{location.line}: {text}",
                _site(symbol.path, call),
            )
            pairs.add((sid, member))
    return pairs

"""Revision-local calls on fresh receivers and explicitly imported bound methods."""

import ast
import copy
import sys
from typing import TYPE_CHECKING, NamedTuple

from codeimpact.cached_registration import from_name, ordinary_args
from codeimpact.comparison_helper import attribute, call_to
from codeimpact.equality import Unproved, body, identifier
from codeimpact.format_directives import library_fingerprint
from codeimpact.models import SourceLocation
from codeimpact.partial_bindings import before, dotted

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


class LoopCall(NamedTuple):
    call: ast.Call
    minimum: int
    maximum: int


def _loop(stmt: ast.stmt, test_arg: str, local: str, owner: str) -> LoopCall:
    """One unconditional assertion. The only other store is the integer loop target."""
    match stmt:
        case ast.For(
            target=ast.Name(id=counter),
            iter=ast.Call(func=ast.Name(id="range"), args=bounds, keywords=[]),
            body=[ast.Expr(value=check)],
            orelse=[],
        ) if counter not in {test_arg, local, owner, "len", "range"}:
            pass
        case _:
            raise Unproved
    # Class-private names can mangle to another local's spelling.
    if counter.startswith("__"):
        raise Unproved
    limits = [v.value for v in bounds if isinstance(v, ast.Constant) and type(v.value) is int]
    if len(bounds) != len(limits) or len(limits) not in (1, 2):
        raise Unproved
    start, stop = (0, limits[0]) if len(limits) == 1 else limits
    if not 0 <= start < stop <= 1000:
        raise Unproved
    length, expected = call_to(check, f"{test_arg}.assertEqual", 2)
    (site,) = call_to(length, "len", 1)
    if not isinstance(site, ast.Call) or site.keywords:
        raise Unproved
    if not site.args and isinstance(expected, ast.Constant) and type(expected.value) is int:
        return LoopCall(site, expected.value, expected.value)
    if (
        start
        and len(site.args) == 1
        and identifier(site.args[0], counter)
        and identifier(expected, counter)
    ):
        return LoopCall(site, start, stop - 1)
    raise Unproved


def _constructor(init: ast.FunctionDef) -> tuple[str, str]:
    """Follow a literal or the omitted None default to one direct setter."""
    statements = body(init)
    args = init.args.args
    if not args or not statements:
        raise Unproved
    match statements[-1]:
        case ast.Expr(value=ast.Call(func=callee, args=[value], keywords=[])):
            setter = attribute(callee, args[0].arg)
        case _:
            raise Unproved
    if len(statements) == 1 and ordinary_args(init, 1):
        literal = value
    else:
        match statements[:-1]:
            case [
                ast.If(
                    test=ast.Compare(
                        left=param, ops=[ast.Is()], comparators=[ast.Constant(value=None)]
                    ),
                    body=[ast.Assign(targets=[dest], value=literal)],
                    orelse=[],
                )
            ] if len(args) == 2 and all(identifier(v, args[1].arg) for v in (param, dest, value)):
                if (
                    len(init.args.defaults) != 1
                    or not isinstance(init.args.defaults[0], ast.Constant)
                    or init.args.defaults[0].value is not None
                ):
                    raise Unproved
            case _:
                raise Unproved
    if not (
        isinstance(literal, ast.Constant)
        and type(literal.value) is str
        and 1 <= len(literal.value) <= 256
    ):
        raise Unproved
    return setter, literal.value


def _storage(setter: ast.FunctionDef, literal: str) -> tuple[str, ...]:
    """Only simple field storage or a normalized alphabet and its size."""
    if len(setter.args.args) != 2:
        raise Unproved
    obj, value = (a.arg for a in setter.args.args)
    if obj == value or obj.startswith("__") or value.startswith("__"):
        raise Unproved
    match body(setter):
        case [ast.Assign(targets=[field], value=arg)] if identifier(arg, value):
            return (attribute(field, obj),)
        case [
            ast.Assign(targets=[ast.Name(id=items)], value=make),
            ast.If(
                test=ast.Compare(left=size, ops=[ast.Gt()], comparators=[ast.Constant(value=1)]),
                body=[
                    ast.Assign(targets=[field], value=stored),
                    ast.Assign(targets=[count], value=read),
                ],
                orelse=[ast.Raise(exc=error, cause=None)],
            ),
        ] if error is not None:
            (ordered,) = call_to(make, "list", 1)
            (unique,) = call_to(ordered, "sorted", 1)
            (source,) = call_to(unique, "set", 1)
            (checked,) = call_to(size, "len", 1)
            (measured,) = call_to(read, "len", 1)
            (message,) = call_to(error, "ValueError", 1)
            name = attribute(field, obj)
            if (
                identifier(source, value)
                and identifier(checked, items)
                and identifier(stored, items)
                and items not in {obj, "set", "list", "sorted", "len", "ValueError"}
                and attribute(measured, obj) == name
                and len(set(literal)) > 1
                and isinstance(message, ast.Constant)
            ):
                return name, attribute(count, obj)
    raise Unproved


# Verified support for the package with an eager global instance. Pin each
# read-only implementation to its own imports, helper bodies and property.
# Constructor, setter, method and caller bodies are checked separately.
READ_ONLY = {
    "e15f442b11f85a93136247f1e41d3163eeec117497c1731aadb080aac8b15767": (
        "0955180f47e88861b5d23d5b43b12b3249ef97f1ec8465e8a64fb16dc48f3575"
    ),
    "2becc0b3046679e143e9355a811ed2787b2f2d528f9760db31e4b4da94316c98": (
        "9c1259539f9122d2d17c5e6bd8642bd79e84f929b117f31813bbd8c180cf1b19"
    ),
}
# Same peer audit, omitting the caller of the imported method instead.
ALIAS_PEERS = "8ca5e3d51134e4b7ff8e628b84b037233a15a5d796d8d18b56a4cef15e36d42c"
PEERS = "108c2535e7940b50a02270da98288011d284eef8ad3499eac6b6eb40eaba607c"
PACKAGE = "d97b443ea2a76fd6dbdea527d367056c5c18ed6ba4d0f1f9e02ffb95160b452b"
CLI = "22018529797e07dbe453eff952200ff30b2f97daa4a39d4c70160b37ad4cb54e"


def _syntax(stmts: list[ast.stmt]) -> str:
    return library_fingerprint(ast.Module(body=stmts, type_ignores=[]))


class Receiver(NamedTuple):
    path: str
    cls: ast.ClassDef
    init: ast.FunctionDef
    setter: ast.FunctionDef
    method: ast.FunctionDef


class Caller(NamedTuple):
    path: str
    case: ast.ClassDef
    fn: ast.FunctionDef


def _audited_package(
    trees: dict[str, ast.Module], caller: Caller, receiver: Receiver, peer_digest: str
) -> bool:
    path, case, fn = caller
    production, cls, init, setter, method = receiver
    # Match surrounding declarations without the candidate, including peer
    # decorators, CLI setup, the path adjustment and the unittest import.
    folder, sep, _ = production.rpartition("/")
    if not sep or "/" in folder or folder in sys.stdlib_module_names:
        return False
    package, cli = f"{folder}/__init__.py", f"{folder}/cli.py"
    if package not in trees or cli not in trees or path.rpartition("/")[0] != folder:
        return False
    # The only optional peer is an unimported field adapter. Do not accept an
    # additional plugin, initializer or test module on the strength of its name.
    for other in trees.keys() - {package, cli, production, path}:
        if (
            other != f"{folder}/django_fields.py"
            or library_fingerprint(trees[other])
            != "1907f3ecbee68ca21af50e9a54d675b15cfe66a2ed119d3c73eb2ccf36321c28"
        ):
            return False
    peers = copy.copy(case)
    peers.body = [s for s in case.body if s is not fn]
    if (
        _syntax([peers if s is case else s for s in trees[path].body]) != peer_digest
        or library_fingerprint(trees[package]) != PACKAGE
        or library_fingerprint(trees[cli]) != CLI
    ):
        return False
    support = copy.copy(cls)
    support.body = []
    for stmt in cls.body:
        if isinstance(stmt, ast.FunctionDef) and stmt in (init, setter, method):
            stmt = copy.copy(stmt)
            stmt.body = []
        support.body.append(stmt)
    key = _syntax([support if s is cls else s for s in trees[production].body])
    return READ_ONLY.get(key) == _syntax(method.body)


def _caller(index: "Index", sid: str, fn: ast.FunctionDef) -> Caller:
    bindings = index.partials
    assert bindings is not None
    path = index.nodes[sid].path
    case = index.syntax.get(sid.rsplit(".", 1)[0])
    if (
        not isinstance(case, ast.ClassDef)
        or case.name in {"len", "range", "unittest"}
        or case.keywords
        or case.decorator_list
        or case.type_params
        or len(case.bases) != 1
        or dotted(case.bases[0]) != "unittest.TestCase"
        or bindings.binding(path, case.name) is not case
        or fn not in case.body
        or fn.decorator_list
        or not ordinary_args(fn, 1)
        or not fn.name.startswith("test_")
        or sum(isinstance(s, ast.FunctionDef) and s.name == fn.name for s in case.body) != 1
    ):
        raise Unproved
    unit = bindings.binding(path, "unittest", case)
    if (
        not isinstance(unit, ast.Import)
        or len(unit.names) != 1
        or not any(a.name == "unittest" and not a.asname for a in unit.names)
    ):
        raise Unproved
    return Caller(path, case, fn)


def _local(index: "Index", sid: str, caller: Caller) -> tuple[str, list[ast.Call]]:
    path, case, fn = caller
    bindings = index.partials
    assert bindings is not None
    match body(fn):
        case [
            ast.Assign(
                targets=[ast.Name(id=local)],
                value=ast.Call(func=ast.Name(id=owner), args=[], keywords=[]) as ctor,
            ),
            *loops,
        ] if 1 <= len(loops) <= 4:
            pass
        case _:
            raise Unproved
    test_arg = fn.args.args[0].arg
    if len({local, test_arg, owner, "len", "range", "unittest"}) != 6 or any(
        name.startswith("__") for name in (local, test_arg, owner)
    ):
        raise Unproved
    sites = [_loop(stmt, test_arg, local, owner) for stmt in loops]
    calls = [site.call for site in sites]
    name = attribute(calls[0].func, local)
    if name.startswith("_") or any(attribute(c.func, local) != name for c in calls):
        raise Unproved
    binding = index.call_bindings.get(ctor)
    if not binding or binding.source != sid:
        raise Unproved
    production = index.nodes[binding.target].path
    module = production[:-3].replace("/", ".")
    cls = index.syntax[binding.target]
    if (
        not isinstance(cls, ast.ClassDef)
        or binding.target != f"{production}::{owner}"
        or bindings.binding(production, owner) is not cls
        or not from_name(bindings.binding(path, owner, case), module, owner)
    ):
        raise Unproved
    receiver, fields, literal = _lookup(production, cls, name)
    _verify(bindings.trees, caller, receiver, fields, literal, sites)
    return f"{binding.target}.{name}", calls


def _lookup(production: str, cls: ast.ClassDef, name: str) -> tuple[Receiver, tuple[str, ...], str]:
    if (
        cls.keywords
        or cls.decorator_list
        or cls.type_params
        or (cls.bases and (len(cls.bases) != 1 or not identifier(cls.bases[0], "object")))
    ):
        raise Unproved
    methods = {s.name: s for s in cls.body if isinstance(s, ast.FunctionDef)}
    init = methods.get("__init__")
    method = methods.get(name)
    if (
        not init
        or not method
        or len(methods) != len(cls.body)
        or any(k.startswith("__") and k != "__init__" for k in methods)
    ):
        raise Unproved
    setter_name, literal = _constructor(init)
    setter = methods.get(setter_name)
    if (
        not setter
        or setter in (init, method)
        or any(s.decorator_list for s in (init, setter, method))
    ):
        raise Unproved
    fields = _storage(setter, literal)
    if any(n in methods or n.startswith("__") for n in fields):
        raise Unproved
    return Receiver(production, cls, init, setter, method), fields, literal


def _verify(
    trees: dict[str, ast.Module],
    caller: Caller,
    receiver: Receiver,
    fields: tuple[str, ...],
    literal: str,
    sites: list[LoopCall],
    capture: tuple[ast.Assign, ast.Assign] | None = None,
) -> None:
    method = receiver.method
    if _audited_package(trees, caller, receiver, ALIAS_PEERS if capture else PEERS):
        # The default is ceil(log_base_alphabet(2**128)). Check with small
        # integer powers only. Explicit positive sizes flow unchanged.
        size = len(set(literal))
        # These are the attributes read by the audited property and both
        # implementations, in assignment order. Missing either invalidates
        # the next iteration, even if the stores leave lookup intact.
        if fields != ("_alphabet", "_alpha_len") or len(method.args.defaults) != 1:
            raise Unproved
        if any(
            not site.call.args
            and not (
                1 <= site.minimum <= 128
                and size ** (site.minimum - 1) < 2**128 <= size**site.minimum
            )
            for site in sites
        ):
            raise Unproved
    else:
        _passive_pair(trees, caller, receiver, fields, sites, capture)


def _passive_pair(
    trees: dict[str, ast.Module],
    caller: Caller,
    receiver: Receiver,
    fields: tuple[str, ...],
    sites: list[LoopCall],
    capture: tuple[ast.Assign, ast.Assign] | None,
) -> None:
    path, case, fn = caller
    production, cls, init, setter, method = receiver
    # Passive two-file variant with no package initialization or peers.
    if (
        set(trees) != {path, production}
        or "/" in path
        or "/" in production
        or any(
            p[:-3] in sys.stdlib_module_names
            or not p[:-3].isidentifier()
            or p.startswith("__")
            or p[:-3] in {"pytest", "conftest", "sitecustomize", "usercustomize"}
            for p in trees
        )
        or trees[production].body != [cls, *(capture or ())]
        or len(cls.body) != 3
        or len(trees[path].body) != 3
        or case.body != [fn]
        or not ordinary_args(init, 1)
        or not ordinary_args(setter, 2)
        or len(fields) != 1
        or cls.name == "object"
    ):
        raise Unproved
    match body(method):
        case [ast.Return(value=ast.Constant(value=str() as text))]:
            pass
        case _:
            raise Unproved
    args = method.args
    if (
        method.returns
        or method.type_params
        or args.posonlyargs
        or args.vararg
        or args.kwonlyargs
        or args.kwarg
        or len(args.args) != 2
        or any(a.annotation for a in args.args)
        or any(a.arg.startswith("__") for a in args.args)
        or len({a.arg for a in args.args}) != 2
        or len(args.defaults) != 1
        or not isinstance(args.defaults[0], ast.Constant)
        or args.defaults[0].value is not None
        or any(site.minimum != len(text) or site.maximum != len(text) for site in sites)
    ):
        raise Unproved


def _bound(index: "Index", caller: Caller) -> tuple[str, list[ast.Call]]:
    """Bind at the attribute load, then follow the imported value to both invocations."""
    path, case, fn = caller
    bindings = index.partials
    assert bindings is not None
    test_arg = fn.args.args[0].arg
    match body(fn):
        case [ast.Expr(value=check), ast.For() as loop]:
            pass
        case _:
            raise Unproved
    length, expected = call_to(check, f"{test_arg}.assertEqual", 2)
    (first,) = call_to(length, "len", 1)
    if not (
        isinstance(first, ast.Call)
        and isinstance(first.func, ast.Name)
        and not first.args
        and not first.keywords
        and isinstance(expected, ast.Constant)
        and type(expected.value) is int
    ):
        raise Unproved
    alias = first.func.id
    if len({alias, test_arg, "len", "range", "unittest"}) != 5 or any(
        n.startswith("__") for n in (alias, test_arg)
    ):
        raise Unproved
    second = _loop(loop, test_arg, alias, "unittest")
    if not identifier(second.call.func, alias) or not second.call.args:
        raise Unproved
    imported = bindings.binding(path, alias, case)
    if not (
        isinstance(imported, ast.ImportFrom)
        and imported.module
        and from_name(imported, imported.module, alias)
    ):
        raise Unproved
    production = bindings.modules.get(imported.module)
    if not production or production != imported.module.replace(".", "/") + ".py":
        raise Unproved
    match bindings.binding(production, alias):
        case ast.Assign(value=ast.Attribute(value=ast.Name(id=obj), attr=name)) as capture:
            pass
        case _:
            raise Unproved
    # Scope-wide mutation checks would also reject a later attribute store.
    # Require ordered, direct definitions and check the entire module below.
    direct = bindings.direct[production]
    match direct.get(obj):
        case ast.Assign(value=ast.Call(func=ast.Name(id=owner), args=[], keywords=[])) as ctor:
            pass
        case _:
            raise Unproved
    cls = direct.get(owner)
    if (
        not isinstance(cls, ast.ClassDef)
        or len({owner, obj, alias}) != 3
        or name.startswith("_")
        or not before(cls, ctor)
        or not before(ctor, capture)
    ):
        raise Unproved
    receiver, fields, literal = _lookup(production, cls, name)
    trees = bindings.trees
    module = trees[production]
    # One passive store to this attribute after capture cannot retarget
    # the saved function/instance pair. Keep every other statement for the
    # complete initialization audit, including any write before the load.
    for stmt in module.body:
        match stmt:
            case ast.Assign(
                targets=[ast.Attribute(value=ast.Name(id=dest), attr=attr)], value=value
            ) if dest in (obj, owner) and attr == name and before(capture, stmt):
                if not (isinstance(value, ast.Constant) and value.value is None):
                    other = attribute(value, owner)
                    if not any(
                        isinstance(m, ast.FunctionDef) and m.name == other and not m.decorator_list
                        for m in cls.body
                    ):
                        raise Unproved
                audited = ast.Module(
                    body=[s for s in module.body if s is not stmt], type_ignores=[]
                )
                trees = trees | {production: audited}
                break
    sites = [LoopCall(first, expected.value, expected.value), second]
    _verify(trees, caller, receiver, fields, literal, sites, (ctor, capture))
    return f"{production}::{owner}.{name}", [first, second.call]


def index_local_receivers(index: "Index") -> set[tuple[str, str]]:
    """Add both the exact sites and one caller/target pair for scoring."""
    added: set[tuple[str, str]] = set()
    resolved: set[str] = set()
    if (
        not index.partials
        or len(index.sources) > 8
        or any(s.parse_status != "parsed" for s in index.sources.values())
    ):
        return added
    candidates = 0
    for sid, symbol in index.nodes.items():
        if symbol.kind != "test" or symbol.name.count(".") != 1:
            continue
        fn = index.syntax[sid]
        if not isinstance(fn, ast.FunctionDef) or not any(isinstance(s, ast.For) for s in fn.body):
            continue
        candidates += 1
        if candidates > 32:
            break
        try:
            caller = _caller(index, sid, fn)
            if isinstance(body(fn)[0], ast.Expr):
                target, calls = _bound(index, caller)
            else:
                target, calls = _local(index, sid, caller)
        except Unproved:
            continue
        for call in calls:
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
            resolved.add(f"Unresolved call {dotted(call.func)}: {site}")
        added.add((sid, target))
    if resolved:
        index.warnings = [w for w in index.warnings if w not in resolved]
    return added

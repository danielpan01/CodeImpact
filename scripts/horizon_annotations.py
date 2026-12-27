"""A postponed file-protocol annotation substitution with no observer.

Only normal CPython 3.12 collections, no user plugins, tracing or custom
import machinery. Check every module in the local package and test roots.
The typing import itself executes. The cut concerns observation of its changed
binding and stored annotation, not whether a function can be called.
"""

import ast
from copy import deepcopy

from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import (
    DECLINE,
    SIDES,
    Context,
    body,
    check,
    check_sites,
    event,
    module,
    only,
    span,
)
from scripts.horizon_scope import block
from scripts.postponed_imports import DYNAMIC

REASON = "A postponed annotation and private typing binding have no supported observer."
TYPING = {"IO", "BinaryIO"}
MEMBERS = {
    "__future__": {"annotations"},
    "collections.abc": {"Generator", "Mapping", "Iterable", "Callable"},
    "datetime": {"date", "datetime", "time", "timedelta", "timezone", "tzinfo"},
    "decimal": {"Decimal"},
    "functools": {"lru_cache"},
    "math": {"isnan"},
    "pathlib": {"Path"},
    "types": {"MappingProxyType"},
    "typing": TYPING | {"Any", "NamedTuple", "Union", "Tuple", "Callable"},
}
MODULES = {
    "copy": {"deepcopy"},
    "datetime": MEMBERS["datetime"],
    "json": {"loads"},
    "os": {"environ"},
    "pytest": {"raises", "mark", "xfail"},
    "re": {"compile", "Match", "VERBOSE"},
    "string": {"ascii_letters", "digits", "hexdigits"},
    "tempfile": {"TemporaryDirectory"},
    "unittest": {"TestCase"},
}
STANDARD = {*MODULES, *(k.partition(".")[0] for k in MEMBERS)}
SPECIAL = {
    "__getattr__",
    "__getattribute__",
    "__class__",
    "__globals__",
    "__annotations__",
    "__dict__",
    "__subclasses__",
    "__import__",
    "__loader__",
    "__spec__",
    "__builtins__",
    "__reduce__",
    "__code__",
    "__new__",
    "__init_subclass__",
    "__class_getitem__",
    "__setattr__",
    "__dir__",
    "__get__",
    "__set_name__",
}
REFLECTION = (
    SPECIAL
    | DYNAMIC
    | {
        "compile",
        "import_module",
        "modules",
        "globals",
        "locals",
        "vars",
        "getattr",
        "setattr",
        "attrgetter",
        "annotations",
        "eval",
        "exec",
        "help",
        "delattr",
        "breakpoint",
        "format_map",
        "format",
        "read_text",
        "request",
        "monkeypatch",
        "sys",
        "inspect",
        "f_locals",
        "gi_frame",
        "tb_frame",
        "f_back",
        "builtins",
        "importlib",
    }
)


def hook(key):
    return key.lower().startswith(("pytest_", "setup", "teardown", "load_tests", "pytestmark"))


def delta(rev, target):
    path, _, symbol = target.partition("::")
    tree = deepcopy(rev.tree(path))
    check(ast.unparse(body(tree)[0]) == "from __future__ import annotations", "Eager file")
    imp = only(n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == "typing")
    check(not imp.level and all(not a.asname for a in imp.names), "Renamed typing")
    ref = only(a for a in imp.names if a.name in {"IO", "BinaryIO"})
    fn = only(n for n in tree.body if getattr(n, "name", None) == symbol)
    check(
        isinstance(fn, ast.FunctionDef)
        and not fn.decorator_list
        and not fn.type_params
        and imp.lineno < fn.lineno
        and not symbol.startswith(("test", "_")),
        "Changed callable",
    )
    arg = only(
        a
        for a in (*fn.args.args, *fn.args.posonlyargs, *fn.args.kwonlyargs)
        if a.annotation
        and ast.unparse(a.annotation) == ("IO[bytes]" if ref.name == "IO" else "BinaryIO")
    )
    node = arg.annotation
    arg.annotation = None
    imp.names.remove(ref)
    check(
        not any(
            isinstance(n, ast.Name)
            and n.id in {"IO", "BinaryIO", symbol}
            or isinstance(n, ast.alias)
            and (n.asname or n.name) in {symbol, "IO", "BinaryIO"}
            for n in ast.walk(tree)
        ),
        "Typing use or callable escape",
    )
    return ref, node, ast.dump(tree)


def imports(rev, package, provider, symbol):
    init = "src/" + package + "/__init__.py"
    check(init in rev.files and len(rev.files) <= 20, "No facade")
    facade = rev.tree(init)
    stmt, alias = only(
        (n, a)
        for n in body(facade)
        if isinstance(n, ast.ImportFrom)
        for a in n.names
        if a.name == symbol
    )
    check(
        all(not a.asname and a.name not in TYPING | {provider} for a in stmt.names)
        and len({a.name for a in stmt.names}) == len(stmt.names)
        and (stmt.level, stmt.module) in {(1, provider), (0, package + "." + provider)},
        "Unverified facade",
    )
    public = {a.name for a in stmt.names}
    source = rev.tree(f"src/{package}/{provider}.py")
    check(
        public <= {n.name for n in source.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))},
        "Non-declaration re-export",
    )
    for n in body(facade):
        check(
            n is stmt
            or isinstance(n, ast.Assign)
            and len(n.targets) == 1
            and (
                (
                    ast.unparse(n.targets[0]) in {"__all__", "__version__"}
                    and all(
                        isinstance(v, (ast.Constant, ast.Tuple, ast.Load))
                        for v in ast.walk(n.value)
                    )
                )
                or isinstance(n.targets[0], ast.Attribute)
                and n.targets[0].attr == "__module__"
                and isinstance(n.targets[0].value, ast.Name)
                and n.targets[0].value.id in public - {symbol}
                and ast.unparse(n.value) == "__name__"
            ),
            "Active facade",
        )
    return init, alias, public


def layout(rev, package, provider, symbol, owner):
    check(
        package.isidentifier()
        and provider.isidentifier()
        and package not in STANDARD | {"tests", "src"}
        and provider != "__init__"
        and is_test_file(owner)
        and owner.startswith("tests/"),
        "Invalid source or test layout",
    )
    init, alias, public = imports(rev, package, provider, symbol)
    paths = []
    for p in sorted(rev.files):
        top = p.removeprefix("src/").split("/")[0].removesuffix(".py")
        check(top not in STANDARD and not p.endswith("conftest.py"), "Setup or library shadow")
        if p.startswith(("src/" + package + "/", "tests/")):
            stem = p.rsplit("/", 1)[1].removesuffix(".py")
            check(
                p.count("/") == (2 if p.startswith("src/") else 1)
                and stem.isidentifier()
                and stem not in STANDARD | public | {package},
                "Nested package or shadow",
            )
            paths.append(p)
        else:
            check(
                p.count("/") == 1
                and p.partition("/")[0] not in {package, "src"}
                and "test" not in p
                and not p.endswith("__init__.py"),
                "Other collected source",
            )
    return init, alias, public, paths


def aliases_of(tree, package):
    return {
        a.asname or a.name
        for stmt in tree.body
        if isinstance(stmt, ast.Import)
        for a in stmt.names
        if a.name == package
    }


def local_import(rev, p, n, a, provider, relays):
    # A relative child import also publishes a module object on its parent.
    check(n.level == 1 and not a.asname, "Unknown relative import")
    folder = p.rpartition("/")[0]
    if p.startswith("tests/"):
        check(
            n.module is None
            and p != "tests/__init__.py"
            and (
                a.name in relays
                or f"tests/{a.name}.py" in rev.files
                and not is_test_file(f"tests/{a.name}.py")
            ),
            "Ambiguous test helper",
        )
    else:
        check(
            n.module and n.module != provider and f"{folder}/{n.module}.py" in rev.files,
            "Provider escape",
        )


def scan(rev, p, package, provider, symbol, owner, alias, public, relays):
    tree = rev.tree(p)
    block(tree)
    parent = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
    local = aliases_of(tree, package)
    local.update(
        a.name
        for n in tree.body
        if isinstance(n, ast.ImportFrom) and n.level and n.module is None
        for a in n.names
        if a.name in relays
    )
    scope = audit(tree.body)
    check(
        len(local) <= 4
        and not local & (STANDARD | TYPING | {symbol, "__all__"})
        and all(scope.counts[k] == 1 and k not in scope.blocked for k in local),
        "Competing package alias",
    )
    if p == owner:
        check(local, "Detached client")
    modules = {}
    records = []
    source = f"src/{package}/{provider}.py"
    for n in tree.body:
        if not isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        for a in n.names:
            key = a.asname or a.name
            check(
                a.name != "*"
                and scope.counts[key] == 1
                and not hook(key)
                and not key.startswith("__")
                and key not in REFLECTION - {"annotations"}
                and a.name not in REFLECTION - {"annotations"},
                "Dynamic namespace",
            )
            if {a.name, key} & TYPING:
                check(
                    p == source
                    and isinstance(n, ast.ImportFrom)
                    and not n.level
                    and n.module == "typing"
                    and not a.asname,
                    "Typing import escapes",
                )
            if a.name == symbol or key == symbol:
                check(a is alias, "External consumer binding")
            if isinstance(n, ast.Import):
                if a.name in MODULES:
                    modules[key] = MODULES[a.name]
                elif a.name == package:
                    check(p.startswith("tests/"), "Recursive import")
                else:
                    # Unrelated test files run separately. They cannot be imported
                    # by the subject or by helpers in its package.
                    check(
                        p != owner
                        and is_test_file(p)
                        and p.startswith("tests/test_")
                        and a.name.isidentifier()
                        and a.name not in STANDARD
                        and f"tests/{a.name}.py" not in rev.files,
                        "Unverified dependency",
                    )
            elif alias not in n.names:
                if n.level:
                    local_import(rev, p, n, a, provider, relays)
                else:
                    check(a.name in MEMBERS.get(n.module, set()), "Unverified symbol import")
            if key in local or a is alias or key in TYPING:
                records.append(dict(path=p, site=span(a), name=a.name, local=key))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            check(parent[n] is tree, "Deferred import")
        elif isinstance(n, ast.Name):
            check(
                n.id not in REFLECTION and not hook(n.id) and n.id != symbol,
                "Introspection or callable escape",
            )
            if n.id in local or n.id in modules:
                use = parent[n]
                allowed = public | {"__name__"} if n.id in local else modules[n.id]
                check(
                    isinstance(use, ast.Attribute)
                    and use.value is n
                    and isinstance(use.ctx, ast.Load)
                    and use.attr in allowed,
                    "Module escape",
                )
        elif isinstance(n, ast.Attribute):
            check(
                (
                    n.attr not in REFLECTION | TYPING | relays
                    and (not n.attr.startswith("__") or n.attr in {"__name__", "__module__"})
                )
                or ast.unparse(n) == "re.compile",
                "Reflective access",
            )
            if n.attr == symbol:
                call = parent[n]
                check(
                    isinstance(n.value, ast.Name)
                    and n.value.id in local
                    and isinstance(call, ast.Call)
                    and call.func is n,
                    "Callable consumption",
                )
                records.append(dict(path=p, site=span(n), name=symbol, local=n.value.id))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            check(
                n.name not in SPECIAL | TYPING | local
                and not hook(n.name)
                and not n.type_params
                and (not n.name.startswith("__") or n.name == "__init__")
                and all(
                    ast.unparse(d) == "lru_cache(maxsize=None)"
                    or isinstance(d, ast.Call)
                    and ast.unparse(d.func) == "pytest.mark.parametrize"
                    for d in n.decorator_list
                ),
                "Dynamic registration",
            )
        elif isinstance(n, ast.arg):
            check(n.arg not in REFLECTION | local | TYPING, "Unknown fixture or shadow")
        elif isinstance(n, ast.Constant) and type(n.value) is str:
            check(
                not any(
                    k in n.value for k in ("__annotations__", "__globals__", "__dict__", ".py")
                ),
                "String introspection",
            )
        elif isinstance(n, (ast.Nonlocal, ast.Global, ast.NamedExpr, ast.Match)):
            raise ValueError("Indirect mutation")
    return records


def clients(rev, package, provider, symbol, owner):
    init, alias, public, paths = layout(rev, package, provider, symbol, owner)
    relays = (
        aliases_of(rev.tree("tests/__init__.py"), package)
        if "tests/__init__.py" in paths
        else set()
    )
    records = []
    for p in paths:
        records.extend(uses(rev, p, package, provider, symbol, owner, alias, public, relays))
    check(len(records) <= 40, "Use limit")
    return init, alias, sorted(records, key=lambda x: (x["path"], x["site"]))


def uses(rev, p, package, provider, symbol, owner, alias, public, relays):
    """Local syntax only. Charge the tree even on hits and never share mutable rows."""
    tree = rev.tree(p)
    key = (
        "uses",
        tree,
        package,
        provider,
        symbol,
        owner,
        alias,
        tuple(sorted(public)),
        tuple(sorted(relays)),
    )
    if key not in rev.startup:
        rows = scan(rev, p, package, provider, symbol, owner, alias, public, relays)
        check(len(rows) <= 40, "Use limit")
        rev.startup[key] = tuple((r["name"], r["local"], tuple(r["site"])) for r in rows)
    return [dict(name=n, local=k, path=p, site=list(site)) for n, k, site in rev.startup[key]]


def masked(rev, target):
    tree = rev.tree(target.partition("::")[0])
    key = ("masked", tree, target)
    if key not in rev.startup:
        rev.startup[key] = delta(rev, target)
    return rev.startup[key]


def side(rev, sid, target, change):
    path, _, key = target.partition("::")
    src, pkg, filename = path.split("/")
    check(src == "src" and "." not in key and sid.startswith("tests/"), "Source layout")
    check(
        isinstance(rev.node(sid), ast.FunctionDef) and rev.node(sid).name.startswith("test"),
        "Not a test",
    )
    init, export, providers = clients(rev, pkg, filename[:-3], key, sid.partition("::")[0])
    imp, op, _ = change
    return record(rev, sid, target, init, export, providers, imp, op)


def record(rev, sid, target, init, export, providers, imp, op):
    path = target.partition("::")[0]
    return dict(
        cut="postponed",
        provider=module(init),
        providers=providers,
        operations={target: span(op)},
        target=target,
        expression=span(op),
        steps=[
            event(
                "test", sid, rev.node(sid), "Review includes every local test module and provider."
            ),
            event("import", module(init), export, "The facade exposes an ordinary function."),
            event(
                "binding",
                module(path),
                imp,
                "The typing name has no use outside this postponed annotation.",
            ),
            event(
                "bypass",
                module(path),
                body(rev.tree(path))[0],
                "Annotation evaluation is postponed. No module or callable escapes to a reader.",
            ),
            event(
                "operation",
                target,
                op,
                "The stored annotation changes. Calling the function does not inspect it.",
            ),
        ],
    )


def prove(pair, sid, target):
    return attempt(Context(pair), sid, target)


def attempt(ctx, sid, target):
    try:
        require(
            ctx.base.files.keys() == ctx.head.files.keys()
            and [p for p in ctx.base.files if ctx.base.files[p] != ctx.head.files[p]]
            == [target.partition("::")[0]],
            "Competing edit",
        )
        changes = [masked(rev, target) for rev in (ctx.base, ctx.head)]
        check(
            changes[0][2] == changes[1][2] and changes[0][0].name != changes[1][0].name,
            "Other operation",
        )
        out = dict(action="remove", kind="bypass", assumptions=[], reason=REASON)
        for (k, s), change in zip(SIDES, changes, strict=True):
            out[s] = side(getattr(ctx, k), sid, target, change)
        return out
    except DECLINE:
        return None


def verify_sites(rev, sid, target, claim):
    """Locate the reported argument and import before masking either in a fresh AST."""
    path, _, symbol = target.partition("::")
    root, package, filename = path.split("/")
    owner = sid.partition("::")[0]
    check(
        root == "src"
        and filename.endswith(".py")
        and symbol.isidentifier()
        and not symbol.startswith(("test", "_"))
        and isinstance(rev.node(sid), ast.FunctionDef)
        and rev.node(sid).name.startswith("test"),
        "Wrong test or provider",
    )
    # Independently locate and mask the reported nodes. Both claimed spans
    # are part of the key. Never read the inference pass's cache.
    binding = only(n["site"] for n in claim["steps"] if n["phase"] == "binding")
    op_site = claim["expression"]
    check(all(type(i) is int for i in [*binding, *op_site]), "Invalid site")
    key = ("sites", rev.tree(path), target, tuple(binding), tuple(op_site))
    if key not in rev.startup:
        rev.startup[key] = verify_mask(rev, path, symbol, claim)
    imp, op, dump = rev.startup[key]
    return verify_ledger(rev, sid, target, claim, imp, op, dump, package, filename, owner, symbol)


def verify_mask(rev, path, symbol, claim):
    tree = deepcopy(rev.tree(path))
    future = body(tree)[0]
    check(
        isinstance(future, ast.ImportFrom)
        and future.module == "__future__"
        and not future.level
        and only(future.names).name == "annotations"
        and not only(future.names).asname,
        "Missing postponement",
    )
    fn = only(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == symbol)
    arg = only(
        a
        for a in (*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs)
        if a.annotation and span(a.annotation) == claim["expression"]
    )
    op = arg.annotation
    stmt = only(n for n in tree.body if isinstance(n, ast.ImportFrom) and n.module == "typing")
    binding = only(n["site"] for n in claim["steps"] if n["phase"] == "binding")
    imp = only(a for a in stmt.names if a.name in TYPING)
    check(
        span(imp) == binding
        and not stmt.level
        and not any(a.asname for a in stmt.names)
        and stmt.lineno < fn.lineno
        and not fn.decorator_list
        and not fn.type_params,
        "Detached typing import",
    )
    if imp.name == "IO":
        check(
            isinstance(op, ast.Subscript)
            and isinstance(op.value, ast.Name)
            and op.value.id == "IO"
            and isinstance(op.slice, ast.Name)
            and op.slice.id == "bytes",
            "Unrecognized IO annotation",
        )
    else:
        check(isinstance(op, ast.Name) and op.id == "BinaryIO", "Unrecognized annotation")
    arg.annotation = None
    stmt.names.remove(imp)
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            check(n.id not in TYPING | {symbol}, "Other use")
        if isinstance(n, ast.alias):
            check(not {n.name, n.asname} & (TYPING | {symbol}), "Other import")

    return imp, op, ast.dump(tree)


def verify_ledger(rev, sid, target, claim, imp, op, dump, package, filename, owner, symbol):
    # Verify complete coverage, including imports of a package re-exported
    # through the tests initializer. Each local must originate in this file.
    provider = filename[:-3]
    init, alias, public, paths = layout(rev, package, provider, symbol, owner)
    relays = set()
    if "tests/__init__.py" in paths:
        for n in rev.tree("tests/__init__.py").body:
            if isinstance(n, ast.Import):
                relays.update(a.asname or a.name for a in n.names if a.name == package)
    ledger = claim["providers"]
    check(
        len(ledger) <= 40 and ledger == sorted(ledger, key=lambda r: (r["path"], r["site"])),
        "Provider order",
    )
    check(all(r["path"] in paths for r in ledger), "Unknown provider")
    for p in reversed(paths):
        known = [r for r in ledger if r["path"] == p]
        found = uses(rev, p, package, provider, symbol, owner, alias, public, relays)
        check(sorted(found, key=lambda r: r["site"]) == known, "Missing observer")
        for row in known:
            site = row["site"]
            check(type(site) is list and all(type(v) is int for v in site), "Ill-typed site")
            if row["name"] == symbol and p != init:
                imports = [
                    r
                    for r in known
                    if r["local"] == row["local"] and r["name"] in relays | {package}
                ]
                check(len(imports) == 1, "Detached consumer")
    expected = record(rev, sid, target, init, alias, ledger, imp, op)
    require(canonical_hash(claim) == canonical_hash(expected), "Invalid annotation proof")
    return imp.name, dump


def verify(pair, sid, target, row):
    validate(Context(pair), sid, target, row)


def validate(ctx, sid, target, row):
    try:
        require(
            len(row) == 6
            and row["kind"] == "bypass"
            and row["action"] == "remove"
            and row["assumptions"] == []
            and row["reason"] == REASON,
            "Claim mismatch",
        )
        check_sites(ctx, sid, dict(row, action="exclude"))
        changed = target.partition("::")[0]
        require(
            {k: v for k, v in ctx.base.files.items() if k != changed}
            == {k: v for k, v in ctx.head.files.items() if k != changed},
            "Unrelated change",
        )
        before = verify_sites(ctx.base, sid, target, row["before"])
        after = verify_sites(ctx.head, sid, target, row["after"])
        require(before[0] != after[0] and before[1] == after[1], "Other effective delta")
    except DECLINE as exc:
        raise ValueError(f"Postponement: {exc}") from exc

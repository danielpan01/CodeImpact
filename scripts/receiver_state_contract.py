"""Shared bounds and source locations for an offline, single-instance review."""

import ast

from codeimpact.real_evaluate import require
from scripts import dependency_lifecycle_contract as lifecycle
from scripts.argument_syntax import body, one
from scripts.atlas_core import name, span
from scripts.external_activation_contract import ENTRY, RESERVED, initializer
from scripts.fixture_activation_contract import providers, scalar
from scripts.fixture_identity_syntax import assignment, identifier
from scripts.horizon_driver_scope import runner_tree

SIDES = lifecycle.SIDES


class Stop(Exception):
    """A supported prefix stopped before the proposed operation."""

    def __init__(self, reason, node):
        self.reason = reason
        self.site = span(node)


def assumptions(bound):
    return lifecycle.assumptions() if bound else [row.copy() for row in ENTRY]


def literal(node):
    require(scalar(node), "Unsupported value")
    return dict(kind="scalar", value=node.value, origin=span(node))


def instance(site):
    return dict(kind="instance", origin=site)


def explicit(call):
    """Expose the already resolved receiver as argument zero to the two inert binders."""
    require(
        len(call.args) + len(call.keywords) <= 8
        and all(k.arg for k in call.keywords)
        and not any(isinstance(a, ast.Starred) for a in call.args),
        "Open argument expansion",
    )
    return ast.copy_location(
        ast.Call(func=call.func, args=[call.func.value, *call.args], keywords=call.keywords), call
    )


def members(cls, *, forwarding=False):
    identifier(cls.name)
    require(
        not (cls.keywords or cls.type_params or cls.decorator_list) and 1 <= len(body(cls)) <= 12,
        "Open class",
    )
    if len(body(cls)) == 1 and isinstance(body(cls)[0], ast.Pass):
        return []
    return functions(body(cls), forwarding=forwarding)


def functions(methods, *, bound=True, forwarding=False):
    """Check an ordered set of plain definitions without invoking any defaults."""
    names = set()
    for fn in methods:
        require(
            isinstance(fn, ast.FunctionDef)
            and fn.name not in names
            and not (fn.decorator_list or fn.type_params or fn.returns),
            "Dynamic class",
        )
        names.add(fn.name)
        if fn.name == "__init__":
            require(initializer(fn) != "super", "Hidden super")
        else:
            identifier(fn.name)
        a = fn.args
        params = [*a.args, *a.kwonlyargs]
        if a.kwarg:
            require(forwarding, "Open keywords")
            params.append(a.kwarg)
        require(
            (not bound or len(a.defaults) < len(a.args))
            and not (a.posonlyargs or a.vararg)
            and len(params) <= 9
            and 1 <= len(body(fn)) <= 16
            and len({p.arg for p in params}) == len(params)
            and all(identifier(p.arg) and p.annotation is None for p in params)
            and all(v is None or scalar(v) for v in [*a.defaults, *a.kw_defaults]),
            "Open method",
        )
        # Only straight-line methods and the terminal dictionary closure are in scope.
        for stmt in body(fn):
            require(
                isinstance(stmt, (ast.Assign, ast.Pass, ast.Expr, ast.Return, ast.FunctionDef)),
                "Open control flow",
            )
        for node in ast.walk(fn):
            if isinstance(node, ast.Call):
                labels = [k.arg for k in node.keywords if k.arg is not None]
                require(len(labels) == len(set(labels)), "Repeated keyword")
            require(
                not isinstance(
                    node,
                    (
                        ast.Yield,
                        ast.YieldFrom,
                        ast.Await,
                        ast.NamedExpr,
                        ast.Break,
                        ast.Continue,
                        ast.Nonlocal,
                        ast.Global,
                        ast.Lambda,
                        ast.AsyncFunctionDef,
                        ast.comprehension,
                        ast.ClassDef,
                    ),
                ),
                "Deferred or invalid method",
            )
    return methods


def provider(source, previous):
    """The lifecycle receipt authenticates the complete file map before any positive result."""
    root = source["root"]
    files = source["files"]
    require(previous["binding"]["root"] == root, "Missing binding")
    path = root + ".py"
    if len(files) == 2:
        export = one(lifecycle.parse(files[root + "/__init__.py"]))
        require(isinstance(export, ast.ImportFrom) and export.level == 1, "Relative export")
        item = one(export.names)
        require(
            not item.asname and previous["target"] == root + "." + item.name, "Different export"
        )
        path = root + "/" + identifier(export.module) + ".py"
    cls = one(lifecycle.parse(files[path]))
    require(
        isinstance(cls, ast.ClassDef)
        and not cls.bases
        and root + "." + cls.name == previous["target"],
        "Open provider",
    )
    return path + "::" + cls.name, members(cls)


def frame(rev, path, file, cls, row, *, forwarding=False):
    package = row["package"]
    require(
        providers(rev, path) == {package, file}
        and package.split("/")[0] not in RESERVED
        and len(body(runner_tree(rev, package))) == 1,
        "Open package",
    )
    for n in body(rev.tree(path["client"]))[2:]:
        require(
            isinstance(n, ast.FunctionDef)
            and n.returns is None
            and all(a.annotation is None for a in n.args.args),
            "Open test driver",
        )
    imp, entry = body(rev.tree(row["request"]["path"]))
    local = one(imp.names)
    identifier(local.asname or local.name)
    start, *rows = body(entry)
    obj = assignment(start)
    if rows and isinstance(rows[-1], ast.Return):
        require(name(rows.pop().value) == obj, "Different returned instance")
    require(
        1 <= len(rows) <= 8
        and all(
            isinstance(s, ast.Expr)
            and isinstance(s.value, ast.Call)
            and isinstance(s.value.func, ast.Attribute)
            and name(s.value.func.value) == obj
            for s in rows
        ),
        "Open fixture tail",
    )
    *imports, definition = body(runner_tree(rev, file))
    require(definition is cls, "Unpublished class")
    child = file + "::" + cls.name
    owners = [(child, members(cls, forwarding=forwarding))]
    return owners, entry, obj, [s.value for s in rows], imports


def parent_import(cls, stmt, previous):
    require(
        isinstance(stmt, ast.ImportFrom)
        and not stmt.level
        and cls.name != "super"
        and previous["boundary"]["reason"] == "receiver-exposed",
        "Unverified handoff",
    )
    alias = one(stmt.names)
    key = identifier(alias.asname or alias.name)
    require(
        key == name(one(cls.bases))
        and key not in (cls.name, "super")
        and stmt.module + "." + alias.name == previous["target"],
        "Different class",
    )
    return key


def scope(rev, path, file, cls, row, previous, source):
    owners, entry, obj, calls, imports = frame(rev, path, file, cls, row)
    if cls.bases:
        parent_import(cls, one(imports), previous)
        owners.append(provider(source, previous))
    else:
        require(not imports, "Open module startup")
    return owners, entry, obj, calls


def unknown(rev, cls, method, previous):
    """Show lexical candidates and argument locations only. Never emit calls from this list."""
    owner = previous["provider"] + "::" + cls.name
    definitions = {}
    for fn in body(cls):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            definitions[fn.name] = None if fn.name in definitions else span(fn)
    writes = {w["field"]: w["site"] for w in previous["prefix"]}
    calls = {tuple(span(n)): n for n in ast.walk(cls) if isinstance(n, ast.Call)}
    wanted = {s["member"] for route in previous["followups"] for s in route if s["field"]}
    others = {k: {} for k in wanted}
    for file in sorted(rev.files):
        for candidate in rev.tree(file).body:
            if not isinstance(candidate, ast.ClassDef):
                continue
            key = file + "::" + candidate.name
            if key == owner:
                continue
            for fn in candidate.body:
                if isinstance(fn, ast.FunctionDef) and fn.name in others:
                    others[fn.name].setdefault(key + "." + fn.name, []).append(span(fn))
    routes = []
    for route in previous["followups"]:
        steps = []
        for step in route:
            call = calls[tuple(step["site"])]
            member = step["member"]
            field = step["field"]
            args = [*call.args, *(kw.value for kw in call.keywords)]
            steps.append(
                dict(
                    **step,
                    definition=definitions.get(member) if not field else None,
                    write=writes.get(field),
                    other_owners=others.get(member, {}) if field else {},
                    argument_calls=[
                        dict(site=span(a), member=getattr(a.func, "attr", None))
                        for a in args
                        if isinstance(a, ast.Call)
                    ],
                )
            )
        routes.append(steps)
    return dict(
        status="unbound-parent",
        events=[],
        boundary=previous["boundary"],
        lookups=routes,
        request=dict(**previous["lookup"], definition=span(method)),
        owner=owner,
        identity=previous["identity"],
        target=previous["target"],
    )


def record(row, owners, previous):
    return dict(
        identity=row["identity"],
        entry=row["entry"],
        construct=row["construct"],
        owners=[key for key, _ in owners],
        binding=previous["binding"] if len(owners) > 1 else None,
        events=[],
    )


def emit(row, kind, caller, node, **extra):
    events = row["events"]
    require(len(events) < 96, "Event limit")
    events.append(dict(kind=kind, caller=caller, site=span(node), **extra))
    return len(events) - 1

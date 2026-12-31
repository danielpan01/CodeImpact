"""Offline source bounds and records for an audit of calls before fixture activation."""

import ast
import sys

from codeimpact.real_evaluate import canonical_hash, require
from scripts.argument_syntax import body, one
from scripts.atlas_core import name, span
from scripts.fixture_activation_contract import providers, scalar
from scripts.fixture_identity_syntax import assignment, identifier
from scripts.horizon_driver_scope import runner_tree

# Match the familiar assumption names without changing the operation study's tiers.
ENTRY = [
    ["collection", "The runner starts this test in isolation."],
    ["loader", "Standard path loading creates a fresh module from the captured file."],
]
ISOLATION = "Outside calls cannot reach unpassed project state or re-enter project code."
RESERVED = sys.stdlib_module_names | {"pytest"}


def outside(rev, module):
    """Absence is a dependency assumption, never evidence of installation."""
    root = identifier(module.split(".")[0])
    require(root not in RESERVED, "Standard library or runner operation")
    require(all(identifier(x) for x in module.split(".")), "Invalid module")
    for path in rev.files:
        parts = path.removeprefix("src/").removesuffix(".py").split("/")
        require(root != parts[0].split(".")[0], "Possible local provider")
    return root


def envelope(rev, path, source, cls, method, row):
    """Positive results require closed construction and class publication."""
    package = row["package"]
    require(providers(rev, path) == {source, package}, "Other project initialization")
    require(package.split("/")[0] not in RESERVED, "Ambiguous package")
    require(len(body(runner_tree(rev, package))) == 1, "Additional exports")
    # Parsing alone accepts unresolved annotations and even break outside a loop.
    # Restrict the rest of the entry without compiling or executing the fixture.
    imp, entry = body(rev.tree(row["request"]["path"]))
    alias = one(imp.names)
    identifier(alias.asname or alias.name)
    create, _, *tail = body(entry)
    if tail:
        end = one(tail)
        require(
            isinstance(end, ast.Return) and name(end.value) == assignment(create),
            "Open fixture body",
        )
    require(
        all(
            isinstance(n, ast.FunctionDef)
            and n.returns is None
            and all(arg.annotation is None for arg in n.args.args)
            for n in body(rev.tree(path["client"]))[2:]
        ),
        "Open test startup",
    )
    require(not (cls.bases or cls.type_params or cls.keywords or cls.decorator_list), "Open class")
    require(
        not (method.decorator_list or method.type_params or method.returns)
        and not method.name.startswith("__")
        and not cls.name.startswith("__")
        and all(a.annotation is None for a in (*method.args.args, *method.args.kwonlyargs))
        and all(n is None or scalar(n) for n in (*method.args.defaults, *method.args.kw_defaults)),
        "Open method",
    )
    members = body(cls)
    require(
        all(isinstance(n, ast.FunctionDef) for n in members)
        and len({n.name for n in members}) == len(members)
        and {n.name for n in members} <= {method.name, "__init__"},
        "Open class body",
    )
    rows = body(runner_tree(rev, source))
    require(rows[-1] is cls and len(rows) <= 9, "Open module")
    for imp in rows[:-1]:
        require(isinstance(imp, ast.ImportFrom) and not imp.level, "Unknown import")
        alias = one(imp.names)
        identifier(alias.name)
        identifier(alias.asname or alias.name)
        outside(rev, imp.module)
    return rows[:-1]


def initializer(fn):
    require(not (fn.decorator_list or fn.type_params or fn.returns), "Open constructor")
    args = fn.args
    require(
        not (args.defaults or args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg)
        and len(args.args) == 1
        and args.args[0].annotation is None
        and 0 < len(body(fn)) <= 16,
        "Constructor bounds",
    )
    return identifier(args.args[0].arg)


def common(path, sid, file, cls, method, row):
    return dict(
        identity=path["identity"],
        provider=file,
        owner=cls.name,
        declaration=span(cls),
        request=path["requests"][sid],
        entry=row["entry"],
        construct=row["construct"],
        lookup=dict(method=method.name, site=row["binding"]["call"]),
        package=row["package"],
        export=row["export"],
        base=None,
        writes=[],
        calls=[],
        needs=[v.copy() for v in ENTRY],
        blocker=None,
    )


def exposure(target, site):
    return dict(reason="receiver-exposed", target=target, site=span(site))


def equal(expected, supplied):
    return expected == supplied and canonical_hash(expected) == canonical_hash(supplied)

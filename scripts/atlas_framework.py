"""Explicit external contracts. A source witness never implies an installed version."""

import ast
from hashlib import sha256
from pathlib import Path, PurePosixPath

from scripts.atlas_core import (
    DECLINE,
    Context,
    bilateral,
    check,
    check_sites,
    name,
    only,
    unknown,
)
from scripts.safeconfig_policy import ORDER, _inventory

AUTHORITY = Path(__file__).resolve().parents[1] / "datasets/atlas-v1/contracts.json"
DIGEST = "ae645c1d4ee6bb209401af60319ce6e96f415739ae48bdd502d4dfa64566c512"
CONTRACTS = {
    "framework": (
        "drf-fields-v1",
        "Ordinary settings bootstrap, validation and dataclass field enumeration.",
    ),
    "registration": (
        "flask-registration-v1",
        "Eager import calls the registration method. No request or callback delivery is inferred.",
    ),
    "generator": (
        "session-first-v1",
        "First consumption reaches argument construction before the external response.",
    ),
}


def authenticated(rev):
    check(
        AUTHORITY.stat().st_size < 32768 and sha256(AUTHORITY.read_bytes()).hexdigest() == DIGEST,
        "Unverified versioned assumptions",
    )
    config = {k: v for k, v in rev.extra.items() if PurePosixPath(k).name in ORDER}
    _inventory(rev.files, config, rev.receipt)
    check(
        not any(p.split("/")[-1] == "conftest.py" for p in rev.files), "Competing collection setup"
    )
    imported = {
        "django",
        "rest_framework",
        "rest_enumfield",
        "dataclasses",
        "flask",
        "requests",
        "itertools",
        "unittest",
        "typing",
        "copy",
        "enum",
        "json",
        "os",
        "pytest",
        "jinja2",
        "yaml",
    }
    check(
        not any(p.split("/")[0].split(".")[0] in imported for p in rev.files),
        "Shadowed external module",
    )


def collection(node, var):
    if isinstance(node, ast.ListComp) and len(node.generators) == 1:
        gen = node.generators[0]
        if (
            not gen.ifs
            and not gen.is_async
            and isinstance(gen.target, ast.Name)
            and isinstance(node.elt, ast.Name)
            and node.elt.id == gen.target.id
            and isinstance(gen.iter, ast.Name)
            and gen.iter.id == var
        ):
            return "comprehension"
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "list"
        and not node.keywords
        and len(node.args) == 1
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == var
    ):
        return "list"
    return None


def imports(nodes):
    found = {}
    for n in nodes:
        if not isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        for a in n.names:
            key = a.asname or a.name
            check(key not in found and key != "*" and not key.startswith("__"), "Competing import")
            found[key] = (
                "." * n.level + (n.module or "") + "." if isinstance(n, ast.ImportFrom) else ""
            ) + a.name
    return found


def statements(nodes):
    iterator = iter(nodes)
    rest = list(iterator)
    start = next(
        (i for i, s in enumerate(rest) if not isinstance(s, (ast.Import, ast.ImportFrom))),
        len(rest),
    )
    return imports(rest[:start]), rest[start:]


def plain(cls, base=None):
    check(
        isinstance(cls, ast.ClassDef)
        and not (cls.keywords or cls.decorator_list or cls.type_params)
        and [ast.unparse(n) for n in cls.bases] == ([] if base is None else [base]),
        "Unknown class or overridden provider",
    )


def assigned(stmt):
    check(isinstance(stmt, ast.Assign), "Expected a single assignment")
    return name(only(stmt.targets)), stmt.value


def kw(node):
    check(
        isinstance(node, ast.Call) and all(x.arg for x in node.keywords), "Unknown argument binding"
    )
    return {x.arg: x.value for x in node.keywords}


def prove(ctx: Context, sid, target, kind):
    try:
        if kind == "framework":
            from scripts.atlas_fields import path
        elif kind == "registration":
            from scripts.atlas_registration import path
        elif kind == "generator":
            from scripts.atlas_stream import path
        else:
            return unknown(kind, "Unsupported external prerequisite")
        contract, reason = CONTRACTS[kind]

        def walk(rev):
            authenticated(rev)
            from scripts.atlas_prerequisites import check_entry

            check_entry(rev, sid, target, kind)
            return path(rev, sid, target)

        row = bilateral(ctx, sid, target, kind, reason, walk, scenario=contract)
        check_sites(ctx, sid, row)
        return row
    except (*DECLINE, OSError) as exc:
        return unknown(kind, exc)

"""Bounds, pinned declarations and source-only diagnostics for nested calls."""

import ast
from dataclasses import dataclass

from codeimpact.real_evaluate import require
from scripts import dependency_lifecycle_contract as lifecycle
from scripts import receiver_state_contract as state
from scripts.argument_syntax import one
from scripts.atlas_core import span
from scripts.fixture_identity_syntax import identifier


@dataclass(frozen=True)
class Module:
    alias: str
    path: str
    functions: tuple[ast.FunctionDef, ...]
    site: list[int]
    export: list[int] | None


def declarations(source, previous, stmt, excluded, *, forwarding=False):
    """Only the module supplying the separately bound parent may supply free functions."""
    root, files = source["root"], source["files"]
    alias = one(stmt.names)
    local = identifier(alias.asname or alias.name)
    require(
        alias.name == root == previous["binding"]["root"]
        and local not in excluded
        and local != "super",
        "Unverified module import",
    )
    path = root + ".py"
    export = None
    if len(files) == 2:
        export = one(lifecycle.parse(files[root + "/__init__.py"]))
        require(isinstance(export, ast.ImportFrom) and export.level == 1, "No relative export")
        path = root + "/" + identifier(export.module) + ".py"
    rows = lifecycle.parse(files[path])
    cls = one(n for n in rows if isinstance(n, ast.ClassDef))
    require(
        not cls.bases and root + "." + cls.name == previous["target"],
        "Different provider",
    )
    functions = state.functions(
        [n for n in rows if n is not cls], bound=False, forwarding=forwarding
    )
    require(1 <= len(functions) <= 8, "Helper budget")
    names = {identifier(fn.name) for fn in functions}
    require(cls.name not in names, "Class replaced")
    if export:
        require(
            all(not a.asname for a in export.names)
            and len(export.names) == len(rows)
            and {a.name for a in export.names} == names | {cls.name},
            "Incomplete publication",
        )
    module = Module(local, path, tuple(functions), span(stmt), span(export) if export else None)
    return (path + "::" + cls.name, state.members(cls)), module


def scope(rev, path, file, cls, row, previous, source, *, forwarding=False):
    owners, entry, obj, calls, imports = state.frame(
        rev, path, file, cls, row, forwarding=forwarding
    )
    module = None
    if not cls.bases:
        require(not imports, "Open module")
    else:
        base = one(n for n in imports if isinstance(n, ast.ImportFrom))
        key = state.parent_import(cls, base, previous)
        if len(imports) == 1:
            owners.append(state.provider(source, previous))
        else:
            other = one(n for n in imports if n is not base)
            require(isinstance(other, ast.Import), "Open project imports")
            parent, module = declarations(
                source, previous, other, {key, cls.name}, forwarding=forwarding
            )
            owners.append(parent)
    record = state.record(row, owners, previous)
    if module:
        record["module"] = dict(
            alias=module.alias, path=module.path, site=module.site, export=module.export
        )
    return owners, entry, obj, calls, module, record


def inert(node, bound):
    """Give the existing binders locations, never call expressions to interpret."""
    require(
        len(node.args) + len(node.keywords) <= 8
        and all(k.arg is not None for k in node.keywords)
        and not any(isinstance(a, ast.Starred) for a in node.args),
        "Open expansion",
    )

    def token(expr):
        return ast.copy_location(ast.Constant(value=None), expr)

    args = [token(node.func.value)] if bound else []
    args.extend(token(x) for x in node.args)
    keywords = [
        ast.copy_location(ast.keyword(arg=k.arg, value=token(k.value)), k) for k in node.keywords
    ]
    return ast.copy_location(ast.Call(func=node.func, args=args, keywords=keywords), node)


def references(rev, old, walk):
    """Preserve the earlier stop. Describe syntax behind it without adding runtime events."""
    tree = rev.tree(old["owner"].split("::")[0])
    calls = {tuple(span(n)): n for n in ast.walk(tree) if isinstance(n, ast.Call)}
    imports = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and not stmt.level:
            for item in stmt.names:
                key = item.asname or item.name
                imports.setdefault(key, []).append(
                    dict(site=span(stmt), source=stmt.module + "." + item.name)
                )
    plans = []
    for route in old["lookups"]:
        for step in route:
            if not step["argument_calls"]:
                continue
            node = calls[tuple(step["site"])]
            steps = []
            for kind, expr in walk(node):
                require(len(steps) < 64, "Argument inventory")
                if kind in ("read", "lookup"):
                    require(
                        all(
                            isinstance(n, (ast.Name, ast.Constant, ast.Attribute, ast.Load))
                            for n in ast.walk(expr)
                        ),
                        "Unmodeled argument expression",
                    )
                fact = dict(kind=kind, site=span(expr))
                if kind == "lookup":
                    fact["name"] = ast.unparse(expr)
                    if isinstance(expr, ast.Attribute) and isinstance(expr.value, ast.Name):
                        fact["imports"] = imports.get(expr.value.id, [])
                steps.append(fact)
            plans.append(dict(caller=step["caller"], site=step["site"], steps=steps))
    return dict(
        status="unbound-parent",
        identity=old["identity"],
        boundary=old["boundary"],
        owner=old["owner"],
        events=[],
        plans=plans,
    )

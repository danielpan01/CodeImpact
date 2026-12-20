"""Offline refinement of one direct call witness. No change to graph construction."""

import ast
from pathlib import PurePosixPath

from codeimpact import analyzer
from codeimpact.partial_bindings import audit, dotted, passive
from scripts.postponed_imports import DYNAMIC, Unsupported, plain, require, span

build_index = analyzer.build_index

GUARD = "TYPE_CHECKING"
SENSITIVE = {GUARD, "Any", "typing", "collections", "Iterable"}
FUTURE = "from __future__ import annotations"
STANDARD = {
    "datetime",
    "math",
    "enum",
    "functools",
    "typing",
    "collections",
    "__future__",
    "inspect",
    "builtins",
    "sys",
    "pytest",
    "freezegun",
    "gettext",
    "threading",
    "re",
    "importlib",
    "fractions",
    "os",
    "pathlib",
    "typing_extensions",
}
READERS = DYNAMIC | {"__getattr__", "__loader__", "__spec__", "__wrapped__", "hasattr"}
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def unique(tree):
    scope = audit(tree.body)
    require(not scope.wildcard and not scope.blocked & (scope.counts.keys() | READERS))
    require(
        not (READERS | {"int", "zip", "isinstance"}) & scope.counts.keys()
        and all(v == 1 for v in scope.counts.values())
    )
    return scope.counts


def simple(fn):
    require(not fn.decorator_list and not fn.type_params)
    require(not fn.args.vararg and not fn.args.kwarg)
    require(all(d is None or passive(d) for d in fn.args.kw_defaults + fn.args.defaults))


def provider(tree, name, moved, packaged):
    """Identify the guard and all reads before comparing executable syntax."""
    names = unique(tree)
    functions = {}
    imports = {}
    rest = []
    condition = None
    guard_body = []
    guarded = []
    methods = []
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            simple(n)
            functions[n.name] = n
        elif isinstance(n, ast.If):
            require(moved and condition is None and not n.orelse and dotted(n.test) == GUARD)
            condition = n.test
            guard_body = n.body
            guarded = [ast.unparse(k) for k in n.body]
            require(
                guarded
                in (
                    ["from typing import Any"],
                    ["from collections.abc import Iterable", "from typing import Any"],
                )
            )
        elif isinstance(n, ast.ClassDef):
            # Only integer Enum members and an ordinary comparison method.
            require(packaged and not n.keywords and not n.type_params and not methods)
            require([dotted(x) for x in n.bases] == ["Enum"])
            require([dotted(x) for x in n.decorator_list] == ["total_ordering"])
            for stmt in n.body:
                if isinstance(stmt, ast.FunctionDef):
                    simple(stmt)
                    require(stmt.name == "__lt__")
                    methods.append(stmt)
                else:
                    require(
                        isinstance(stmt, ast.Assign)
                        and len(stmt.targets) == 1
                        and isinstance(stmt.targets[0], ast.Name)
                        and stmt.targets[0].id.isupper()
                        and isinstance(stmt.value, ast.Constant)
                        and type(stmt.value.value) is int
                    )
            require(len(methods) == 1)
            rest.append(n)
        elif plain(n):
            rest.append(n)
        elif (
            isinstance(n, ast.Assign) and len(n.targets) == 1 and dotted(n.targets[0]) == "__all__"
        ):
            require(
                isinstance(n.value, (ast.List, ast.Tuple))
                and all(
                    isinstance(x, ast.Constant)
                    and x.value in names
                    and x.value not in SENSITIVE | {name}
                    for x in n.value.elts
                )
            )
            rest.append(n)
        else:
            text = ast.unparse(n)
            if text in {
                FUTURE,
                "import typing",
                "import collections.abc",
                "from typing import Any",
                "from typing import TYPE_CHECKING",
                "TYPE_CHECKING = False",
            }:
                imports[text] = n.lineno
            else:
                require(
                    packaged
                    and (
                        text
                        in {
                            "import datetime as dt",
                            "import math",
                            "from enum import Enum",
                            "from functools import total_ordering",
                        }
                        or (
                            isinstance(n, ast.ImportFrom)
                            and n.level == 1
                            and n.module
                            and all((a.asname or a.name) not in SENSITIVE for a in n.names)
                        )
                    )
                )
                rest.append(n)
    require(name in functions and FUTURE in imports and not any(k in SENSITIVE for k in functions))
    require(next((ast.unparse(n) for n in tree.body if not plain(n)), None) == FUTURE)
    if moved:
        guard = set(imports) - {FUTURE}
        require(
            len(guard) == 1
            and guard <= {"TYPE_CHECKING = False", "from typing import TYPE_CHECKING"}
        )
        require(
            condition and imports[next(iter(guard))] < condition.lineno < functions[name].lineno
        )
    else:
        require("import typing" in imports and imports["import typing"] < functions[name].lineno)
        require(GUARD not in names and "Iterable" not in names)
    if methods:
        before_class = {
            ast.unparse(n)
            for n in rest
            if isinstance(n, ast.ImportFrom) and n.lineno < methods[0].lineno
        }
        require({"from enum import Enum", "from functools import total_ordering"} <= before_class)
    reads = []
    focal = []
    for f in [*functions.values(), *methods]:
        start = len(reads)
        for hint in [
            f.returns,
            *(a.annotation for a in (*f.args.posonlyargs, *f.args.args, *f.args.kwonlyargs)),
        ]:
            if hint is None:
                continue
            for n in ast.walk(hint):
                if isinstance(n, ast.Name) and n.id in SENSITIVE:
                    require(n.id in names and n.id != GUARD)
                    if moved:
                        require(n.id == "Any" or n.id == "Iterable" and len(guarded) == 2)
                    reads.append(n)
        if f.name == name:
            focal = reads[start:]
    # Specifically require a qualified Any changing to a guarded bare Any.
    require(any(n.id == ("Any" if moved else "typing") for n in focal))
    if not moved:
        require(any(dotted(x) == "typing.Any" for x in ast.walk(functions[name])))
    ignored = set(reads) | {condition}
    direct = {n.func for n in ast.walk(tree) if isinstance(n, ast.Call) and dotted(n.func) == name}
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            require(n.id not in READERS)
            if n.id == name:
                require(n in direct)
            if n.id in SENSITIVE:
                require(n in ignored or n.id == GUARD and isinstance(n.ctx, ast.Store))
        elif isinstance(n, ast.Attribute):
            require(n.attr not in READERS)
        elif isinstance(n, ast.arg):
            require(n.arg not in SENSITIVE | {name})
        elif isinstance(n, (ast.Global, ast.Nonlocal, ast.Match, ast.NamedExpr, ast.Lambda)):
            raise Unsupported
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            require(name not in n.value and not any(key in n.value.split() for key in SENSITIVE))
        elif isinstance(n, ast.alias):
            require(n.name != "*" and (n.asname or n.name) != name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)) and n not in tree.body:
            require(n in guard_body)
    return (
        functions,
        rest,
        dict(
            imports=imports,
            guarded=guarded,
            guard_line=condition.lineno if condition else None,
            definition=span(functions[name]),
            reads=sorted((n.lineno, n.id) for n in reads),
        ),
    )


class Normalize(ast.NodeTransformer):
    """Canonicalize only these postponed references. Runtime reads were rejected first."""

    def visit_Attribute(self, node):
        match dotted(node):
            case "typing.Any":
                return ast.Name(id="Any", ctx=ast.Load())
            case "typing.Iterable" | "collections.abc.Iterable":
                return ast.Name(id="Iterable", ctx=ast.Load())
            case _:
                return node


def definition(node):
    return ast.dump(Normalize().visit(node))


def isolated(fn, permitted):
    """Small straight-line expressions. No indirect calls, writes or object escapes."""
    simple(fn)
    for n in ast.walk(fn):
        if isinstance(n, ast.Call):
            require(dotted(n.func) in permitted)
        elif isinstance(n, ast.Attribute):
            require(dotted(n) in permitted)
        elif isinstance(n, ast.Name):
            require(isinstance(n.ctx, ast.Load) and n.id not in READERS)
        elif isinstance(n, ast.stmt):
            require(n is fn or isinstance(n, (ast.Return, ast.Assert, ast.Expr)))
        elif isinstance(n, ast.expr):
            require(
                isinstance(
                    n, (ast.Constant, ast.BinOp, ast.Compare, ast.Tuple, ast.UnaryOp, ast.BoolOp)
                )
            )


def caller(tree, test, module, name, functions, packaged):
    """Prove the import and account for every appearance of the alias in this test."""
    binding = None
    target = None
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            if n.name == test:
                target = n
            if not packaged:
                simple(n)
                require(n.name.startswith("test_") and not ast.unparse(n.args) and not n.returns)
                for x in ast.walk(n):
                    if isinstance(x, ast.stmt):
                        require(x is n or isinstance(x, (ast.Assert, ast.Return, ast.Expr)))
                    if isinstance(x, ast.Call):
                        require(dotted(x.func) not in READERS - {"get_type_hints", "signature"})
                    if isinstance(x, ast.Name):
                        require(isinstance(x.ctx, ast.Load))
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                local = a.asname or a.name
                if (
                    isinstance(n, ast.Import)
                    and a.name == module
                    or (
                        isinstance(n, ast.ImportFrom)
                        and not n.level
                        and n.module
                        and n.module + "." + a.name == module
                    )
                ):
                    require(binding is None)
                    binding = (local, local + ".", n)
                elif (
                    isinstance(n, ast.ImportFrom)
                    and not n.level
                    and n.module == module
                    and a.name == name
                ):
                    require(binding is None)
                    binding = (local, "", n)
                elif not packaged:
                    require(
                        isinstance(n, ast.Import)
                        and a.name in {"inspect", "typing"}
                        and not a.asname
                    )
        elif not packaged:
            require(plain(n))
    require(binding and target)
    local, prefix, source = binding
    simple(target)
    require(not ast.unparse(target.args) and source.lineno < target.lineno)
    permitted = {prefix + k for k in functions} if prefix else {local}
    if not packaged:
        isolated(target, permitted)
    refs = set()
    calls = []
    for n in ast.walk(target):
        if isinstance(n, ast.Call) and dotted(n.func) in permitted:
            refs.add(n.func.value if prefix else n.func)
            if dotted(n.func) == prefix + name or not prefix:
                calls.append(span(n))
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            require(name not in n.value and local not in n.value)
    require(
        calls and refs == {n for n in ast.walk(target) if isinstance(n, ast.Name) and n.id == local}
    )
    return dict(binding=ast.unparse(source), line=source.lineno, calls=sorted(calls))


def closed_calls(tree, entry, external):
    """Follow the caller and callee's local helpers. Admit only ordinary scalar/date work."""
    definitions = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}
    pending = [entry]
    seen = set()
    while pending:
        key = pending.pop()
        if key in seen:
            continue
        seen.add(key)
        fn = definitions[key]
        simple(fn)
        allowed = external | {"isinstance", "int", "zip", "dt.datetime.now", "dt.timedelta"}
        for stmt in fn.body:
            if isinstance(stmt, ast.Assign) and dotted(stmt.value) == "dt.timedelta":
                require(len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name))
                allowed.add(stmt.targets[0].id)
            for node in ast.walk(stmt):
                if isinstance(node, ast.Call):
                    call = dotted(node.func)
                    if call in definitions:
                        pending.append(call)
                    else:
                        require(call in allowed)
                elif isinstance(node, ast.Attribute):
                    require(
                        isinstance(node.ctx, ast.Load)
                        and (
                            node.attr in {"days", "seconds"}
                            or dotted(node) in allowed | {"dt.datetime"}
                        )
                    )
                elif isinstance(
                    node,
                    (
                        *DEFS,
                        ast.Lambda,
                        ast.Import,
                        ast.ImportFrom,
                        ast.Global,
                        ast.Nonlocal,
                        ast.NamedExpr,
                        ast.With,
                        ast.Match,
                    ),
                ):
                    raise Unsupported
    return seen


def package_context(files, path, client, module, lib, tests, test, name, functions):
    """Larger packages only permit a downgrade, never removing the initialization path."""
    package, child = module.split(".")
    folder = path.rsplit("/", 1)[0]
    init = folder + "/__init__.py"
    require(
        init in files
        and not any(p != path and PurePosixPath(p).stem in {child, package} for p in files)
    )
    require(not any(p.endswith(("/" + child + "/__init__.py", "conftest.py")) for p in files))
    siblings = {PurePosixPath(p).stem for p in files if p.rsplit("/", 1)[0] == folder}
    for n in lib.body:
        if isinstance(n, ast.ImportFrom) and n.level:
            require(n.module in siblings - {child, "__init__"})
    for tree in (lib, tests):
        require(
            "import datetime as dt"
            in [ast.unparse(n) for n in tree.body if isinstance(n, ast.Import)]
        )
    require(
        f"from {package} import {child}"
        in [ast.unparse(n) for n in tests.body if isinstance(n, ast.ImportFrom)]
    )

    called = closed_calls(lib, name, set())
    closed_calls(tests, test, {child + "." + name})
    # Reject metadata inspection, wildcard imports and namespace mutation.
    # Other tests are independent; no setup hooks or extra production roots.
    blocked = (READERS - {"__spec__"}) | {name}
    for p, source in files.items():
        if p == path:
            continue
        if p != client and p.startswith("tests/"):
            require(name not in source and (not p.endswith("__init__.py") or not source.strip()))
            continue
        require(p == client or p.rsplit("/", 1)[0] == folder)
        tree = tests if p == client else ast.parse(source)
        if p == client:
            permitted = {package, "freezegun", "pytest", "datetime", "typing", "__future__"}
            for stmt in tree.body:
                if isinstance(stmt, ast.Import):
                    require(all(a.name in permitted for a in stmt.names))
                elif isinstance(stmt, ast.ImportFrom):
                    require(not stmt.level and stmt.module in permitted)
                elif not isinstance(stmt, (ast.FunctionDef, ast.ClassDef)):
                    require(plain(stmt) or isinstance(stmt, (ast.Assign, ast.With)))
                    for expr in ast.walk(stmt):
                        if isinstance(expr, ast.Name):
                            require(expr.id not in {package, child})
        elif p != init:
            for stmt in tree.body:
                if isinstance(stmt, ast.FunctionDef):
                    require(
                        not stmt.decorator_list
                        and all(
                            v is None or passive(v)
                            for v in stmt.args.defaults + stmt.args.kw_defaults
                        )
                    )
                else:
                    require(
                        plain(stmt)
                        or isinstance(
                            stmt, (ast.Import, ast.ImportFrom, ast.Assign, ast.AnnAssign, ast.If)
                        )
                    )
                    for expression in ast.walk(stmt):
                        if isinstance(expression, ast.Call):
                            require(
                                dotted(expression.func)
                                in {"gettext_module.NullTranslations", "local", "NS_"}
                            )
        if p == init:
            require(
                child not in unique(tree)
                and all(
                    plain(n)
                    or isinstance(n, ast.ImportFrom)
                    or isinstance(n, ast.Assign)
                    and len(n.targets) == 1
                    and dotted(n.targets[0]) == "__all__"
                    and isinstance(n.value, ast.List)
                    and all(isinstance(x, ast.Constant) for x in n.value.elts)
                    for n in tree.body
                )
            )
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                require(all(a.name.split(".")[0] in STANDARD | {package} for a in n.names))
            if isinstance(n, ast.ImportFrom):
                require(
                    n.module
                    and (
                        (not n.level and n.module.split(".")[0] in STANDARD | {package})
                        or (n.level == 1 and n.module in siblings)
                        or (p == init and ast.unparse(n) == "from ._version import __version__")
                    )
                )
            if isinstance(n, ast.alias):
                require(n.name not in {"*", name, module} and n.name.split(".")[0] not in READERS)
                if p != client:
                    require(n.name not in {package, child})
            elif isinstance(n, ast.ImportFrom) and n.module in {module, child}:
                require(
                    p == init
                    and all(a.name in functions and not a.name.startswith("_") for a in n.names)
                )
            elif isinstance(n, ast.Attribute):
                require(
                    n.attr not in READERS and (n.attr not in SENSITIVE or dotted(n) == "typing.Any")
                )
                if n.attr == name:
                    require(p == client and dotted(n.value) == child)
                if dotted(n.value) in {child, package}:
                    require(isinstance(n.ctx, ast.Load))
            elif isinstance(n, ast.Name):
                require(n.id not in blocked)
            elif isinstance(n, ast.Constant) and isinstance(n.value, str):
                require(name not in n.value)
            elif isinstance(n, (ast.Global, ast.Nonlocal)):
                raise Unsupported
    return sorted(called)


def sites(edge, side):
    require(edge and edge.revision == "both" and edge.before and edge.after)
    return sorted([s.location.line, s.location.end_line] for s in getattr(edge, side))


def replacement(report, rec, edges, precise):
    """Use the same distance, graph fan-in and reason as the original ordinary path."""
    require(all(sites(e, "before") for e in edges))
    target = edges[-1].target
    incoming = {e.source for e in report.edges if e.target == target}
    require(target in report.changed)
    return rec.model_copy(
        update=dict(
            score=(90 if precise else 50) - 10 * len(edges) + min(10, len(incoming)),
            reason=rec.reason if precise else "Conservative module/import dependency",
            evidence_path=[rec.symbol, *(e.target for e in edges)],
            evidence_edges=[e.id for e in edges],
            distance=len(edges),
        )
    )


def prove(pair, report, rec):
    sid, focal = rec.evidence_path
    client, test = sid.split("::")
    path, name = focal.split("::")
    require(
        pair.base.files[client] == pair.head.files[client]
        and "TYPE_CHECKING" in pair.head.files[path]
    )
    module = path.removeprefix("src/").removesuffix(".py").replace("/", ".")
    packaged = "." in module
    require(len(module.split(".")) <= 2 and client != path)
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    edge = edges.get((sid, focal, "call"))
    require(edge and [edge.id] == rec.evidence_edges)
    evidence = {}
    executable = []
    # The unchanged client has one syntax tree. Verify resolution and every site twice.
    tests = ast.parse(pair.base.files[client])
    unique(tests)
    for side, snapshot in (("before", pair.base), ("after", pair.head)):
        files = snapshot.files
        require(
            all(
                not STANDARD.intersection(PurePosixPath(p.removesuffix(".py")).parts) for p in files
            )
        )
        lib = ast.parse(files[path])
        functions, rest, info = provider(lib, name, side == "after", packaged)
        info["caller"] = caller(tests, test, module, name, functions, packaged)
        require(sites(edge, side) == info["caller"]["calls"])
        require(
            all(
                [x.target_location.line, x.target_location.end_line] == info["definition"]
                for x in getattr(edge, side)
            )
        )
        if packaged:
            info["closed_calls"] = package_context(
                files, path, client, module, lib, tests, test, name, functions
            )
        else:
            require(files.keys() == {path, client})
            for f in functions.values():
                isolated(f, {"typing.Any"})
        evidence[side] = info
        executable.append(
            ({k: definition(f) for k, f in functions.items()}, [definition(n) for n in rest])
        )
    (a, left), (b, right) = executable
    require(a.keys() == b.keys() and a[name] == b[name] and left == right)
    changed = [k for k in a if a[k] != b[k]]
    mod = path + "::<module>"
    require({sid, focal, mod} & set(report.changed) == {focal, mod})
    if packaged:
        dependencies = [
            e
            for e in report.edges
            if e.source == mod and e.kind == "import" and e.target in report.changed
        ]
        require(not changed and dependencies and all(sites(e, "before") for e in dependencies))
        evidence["companion_edges"] = sorted(e.id for e in dependencies)
        alt = replacement(report, rec, [edge, edges.get((focal, mod, "module"))], False)
    elif changed:
        require(len(changed) == 1)
        other = edges.get((sid, path + "::" + changed[0], "call"))
        require(other)
        alt = replacement(report, rec, [other], True)
    else:
        require(set(report.changed) == {focal, mod})
        alt = None
    return evidence, alt


def refinements(pair, report):
    if any(
        len(x.files) > 16 or sum(map(len, x.files.values())) > 110_000
        for x in (pair.base, pair.head)
    ):
        return {}
    eligible = [
        r
        for r in report.recommendations
        if r.path_revision == "both"
        and r.distance == 1
        and r.reason == "Resolved call path"
        and "::_" in r.evidence_path[-1]
        and "::__" not in r.evidence_path[-1]
    ]
    if len(eligible) > 4 or report.removed or pair.base.files.keys() != pair.head.files.keys():
        return {}
    result = {}
    for r in eligible:
        try:
            result[r.symbol] = prove(pair, report, r)
        except (SyntaxError, ValueError, RecursionError, Unsupported):
            continue
    return result


def analyze(request, **settings):
    report = analyzer.analyze(request, **settings)
    updates = refinements(request, report)
    if updates:
        rows = {r.symbol: r for r in report.recommendations}
        for sid, (_, replacement_row) in updates.items():
            if replacement_row:
                rows[sid] = replacement_row
            else:
                del rows[sid]
                report.impacted.remove(sid)
        report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))
        report.stats.update(impacted=len(report.impacted), recommended_tests=len(rows))
    return report

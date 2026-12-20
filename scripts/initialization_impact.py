"""Offline equivalent-guard filter over existing bilateral paths."""

import ast
from copy import deepcopy
from pathlib import PurePosixPath

from codeimpact.partial_bindings import audit, dotted
from scripts import guarded_typing as previous
from scripts.postponed_imports import DYNAMIC, Unsupported, plain, require, span
from scripts.search_annotation_impact import signatures

build_index = previous.build_index
FLAG = "TYPE_CHECKING"
IMPORT = "from typing import TYPE_CHECKING"
FALSE = "TYPE_CHECKING = False"
STDLIB = previous.STANDARD | {"collections.abc", "typing_extensions"}
DANGEROUS = DYNAMIC | {"__getattr__", "hasattr", "find_spec", "__loader__", "__package__"}
MODULE = "::<module>"


def literal(node):
    return all(
        isinstance(x, (ast.Constant, ast.Tuple, ast.List, ast.Dict, ast.Load))
        for x in ast.walk(node)
    )


def safe_reads(tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            require(n.id not in DANGEROUS)
        elif isinstance(n, ast.Attribute):
            require(n.attr not in DANGEROUS | {FLAG})
        elif isinstance(n, ast.alias):
            require(n.name not in DANGEROUS | {"*"})
        elif isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr, ast.Match)):
            raise Unsupported


def provider(tree):
    """Remove just one initializer from the comparison, after proving its value."""
    scope = audit(tree.body)
    require(not scope.wildcard and all(c == 1 for c in scope.counts.values()))
    require(not scope.counts.keys() & DANGEROUS and FLAG not in scope.blocked)
    safe_reads(tree)
    binding = guard = None
    imports = set()
    functions = {}
    for stmt in tree.body:
        if plain(stmt):
            continue
        if isinstance(stmt, ast.FunctionDef):
            previous.simple(stmt)
            functions[stmt.name] = stmt
        elif isinstance(stmt, ast.If):
            require(binding and not guard and not stmt.orelse and dotted(stmt.test) == FLAG)
            require(
                all(
                    isinstance(n, ast.Import)
                    and all(a.name in {"os", "pathlib"} and not a.asname for a in n.names)
                    for n in stmt.body
                )
            )
            guard = stmt
        else:
            text = ast.unparse(stmt)
            if text in {IMPORT, FALSE}:
                require(not binding)
                binding = stmt
            elif text in {
                previous.FUTURE,
                "import gettext as gettext_module",
                "from threading import local",
            }:
                imports.add(text)
            else:
                require(isinstance(stmt, (ast.Assign, ast.AnnAssign)))
                if isinstance(stmt, ast.Assign):
                    require(len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name))
                else:
                    require(isinstance(stmt.target, ast.Name) and stmt.value is not None)
                require(
                    literal(stmt.value)
                    or (
                        "from threading import local" in imports
                        and ast.unparse(stmt.value) == "local()"
                    )
                    or (
                        "import gettext as gettext_module" in imports
                        and ast.unparse(stmt.value) == "{None: gettext_module.NullTranslations()}"
                    )
                )
    require(guard and previous.FUTURE in imports and not (functions.keys() & scope.blocked))
    allowed = {guard.test}
    if isinstance(binding, ast.Assign):
        allowed.add(binding.targets[0])
    for n in ast.walk(tree):
        if isinstance(n, ast.Name) and n.id == FLAG:
            require(n in allowed)
        if isinstance(n, ast.ImportFrom):
            require(n in tree.body)
        if isinstance(n, ast.Import):
            require(
                n in tree.body or n in guard.body or ast.unparse(n) == "import importlib.resources"
            )
    normalized = [ast.dump(n) for n in tree.body if n is not binding]
    return (
        functions,
        normalized,
        dict(
            binding=ast.unparse(binding),
            line=binding.lineno,
            block=span(guard),
            inactive=[ast.unparse(n) for n in guard.body],
        ),
    )


def siblings(trees, folder, package, path):
    """No back import of the package or observer of typing import state at setup."""
    exports = {}
    counts = {}
    init = folder + "/__init__.py"
    require(init in trees)
    for stmt in trees[init].body:
        if plain(stmt) or ast.unparse(stmt) in {
            previous.FUTURE,
            "from ._version import __version__",
        }:
            continue
        if isinstance(stmt, ast.Assign):
            require(
                len(stmt.targets) == 1
                and dotted(stmt.targets[0]) == "__all__"
                and literal(stmt.value)
            )
            continue
        require(
            isinstance(stmt, ast.ImportFrom)
            and not stmt.level
            and stmt.module
            and stmt.module.startswith(package + ".")
            and stmt.module.count(".") == 1
        )
        target = folder + "/" + stmt.module.split(".")[1] + ".py"
        require(target in trees)
        for a in stmt.names:
            require(not a.asname and a.name not in exports and not a.name.startswith("_"))
            exports[a.name] = (target, stmt)
    for p, tree in trees.items():
        if p in {path, init}:
            continue
        safe_reads(tree)
        scope = audit(tree.body)
        counts[p] = scope.counts
        require(not scope.wildcard and not scope.blocked and scope.counts[FLAG] <= 1)
        require(all(v == 1 or k == "TypeAlias" for k, v in scope.counts.items()))
        # A module-level translation table may call an imported pair constructor.
        constructors = set()
        guard_bound = False
        for n in tree.body:
            if plain(n):
                continue
            if isinstance(n, ast.FunctionDef):
                previous.simple(n)
            elif isinstance(n, ast.Import):
                require(
                    all(
                        a.name in STDLIB - {"pytest", "freezegun", "typing_extensions"}
                        for a in n.names
                    )
                )
            elif isinstance(n, ast.ImportFrom):
                if ast.unparse(n) == IMPORT:
                    guard_bound = True
                if n.level == 1 and n.module == PurePosixPath(path).stem:
                    for alias in n.names:
                        for f in trees[path].body:
                            if isinstance(f, ast.FunctionDef) and f.name == alias.name:
                                body = [x for x in f.body if not plain(x)]
                                if (
                                    len(body) == 1
                                    and isinstance(body[0], ast.Return)
                                    and isinstance(body[0].value, ast.Tuple)
                                ):
                                    args = [a.arg for a in f.args.args]
                                    if (
                                        len(args) == 2
                                        and [dotted(x) for x in body[0].value.elts] == args
                                    ):
                                        constructors.add(alias.asname or alias.name)
                require(
                    n.module
                    and (
                        (not n.level and n.module in STDLIB | {"collections.abc"})
                        or (n.level == 1 and folder + "/" + n.module + ".py" in trees)
                    )
                )
            elif isinstance(n, ast.ClassDef):
                require(
                    [dotted(x) for x in n.bases] == ["Enum"]
                    and [dotted(x) for x in n.decorator_list] == ["total_ordering"]
                    and not n.keywords
                    and not n.type_params
                )
                for member in n.body:
                    if isinstance(member, ast.FunctionDef):
                        previous.simple(member)
                    else:
                        require(isinstance(member, ast.Assign) and literal(member.value))
            elif isinstance(n, ast.If):
                require(
                    guard_bound
                    and dotted(n.test) == FLAG
                    and not n.orelse
                    and not any(isinstance(x, ast.Call) for x in ast.walk(n))
                )
            else:
                require(isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None)
                if isinstance(n, ast.Assign):
                    require(len(n.targets) == 1 and isinstance(n.targets[0], ast.Name))
                    if n.targets[0].id == FLAG:
                        require(ast.unparse(n) == FALSE)
                        guard_bound = True
                for expr in ast.walk(n.value):
                    if isinstance(expr, ast.Call):
                        require(
                            dotted(expr.func) in constructors
                            and len(expr.args) == 2
                            and not expr.keywords
                            and all(literal(x) for x in expr.args)
                        )

    return exports, counts


def test_scope(tree, root, packaged):
    """Verify shared setup before inspecting any individual test."""
    previous.unique(tree)
    imports = {}
    tests = {}
    postponed = any(
        isinstance(stmt, ast.ImportFrom) and ast.unparse(stmt) == previous.FUTURE
        for stmt in tree.body
    )
    for n in tree.body:
        if plain(n):
            continue
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name == root:
                    imports[a.asname or a.name] = n
                else:
                    require(packaged and a.name in {"datetime", "pytest", "importlib"})
        elif isinstance(n, ast.FunctionDef):
            require(n.name.startswith("test_"))
            tests[n.name] = n
        elif packaged and isinstance(n, ast.ClassDef):
            require(not n.bases and not n.keywords and not n.decorator_list and not n.type_params)
            for m in n.body:
                if isinstance(m, ast.FunctionDef):
                    require(m.name.startswith("test_"))
                    tests[n.name + "." + m.name] = m
                else:
                    require(isinstance(m, ast.Assign) and literal(m.value))
        elif packaged and isinstance(n, ast.With):
            require(
                len(n.items) == 1
                and isinstance(n.items[0].context_expr, ast.Call)
                and dotted(n.items[0].context_expr.func) == "freeze_time"
            )
            require(all(isinstance(m, ast.Assign) for m in n.body))
            for x in ast.walk(n):
                if isinstance(x, ast.Call):
                    require(dotted(x.func) in {"freeze_time", "dt.datetime.now"})
                if isinstance(x, ast.Name):
                    require(x.id in {"dt", "freeze_time"} or isinstance(x.ctx, ast.Store))
        else:
            require(
                packaged
                and ast.unparse(n) in {previous.FUTURE, "from freezegun import freeze_time"}
            )
    require(len(imports) == 1)
    local, source = next(iter(imports.items()))
    for f in tests.values():
        require(not f.args.defaults and not f.args.kw_defaults and not f.type_params)
        require(
            postponed
            or (
                not f.returns
                and not any(isinstance(arg, ast.arg) and arg.annotation for arg in ast.walk(f.args))
            )
        )
        for d in f.decorator_list:
            require(
                packaged
                and isinstance(d, ast.Call)
                and dotted(d.func) in {"freeze_time", "pytest.mark.parametrize"}
                and not any(isinstance(x, ast.Name) and x.id == local for x in ast.walk(d))
                and not any(x is not d and isinstance(x, ast.Call) for x in ast.walk(d))
            )
    return local, source, tests


def client_calls(fn, local, child):
    safe_reads(fn)
    require(ast.unparse(fn.args) in ("", "self"))
    require(
        all(
            dotted(d.func) == "freeze_time" and len(d.args) == 1 and literal(d.args[0])
            for d in fn.decorator_list
        )
    )
    uses = set()
    direct = {}
    public = {}
    for n in ast.walk(fn):
        if isinstance(
            n, (ast.Import, ast.ImportFrom, ast.Lambda, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            raise Unsupported
        if isinstance(n, ast.FunctionDef):
            require(n is fn)
        if not isinstance(n, ast.Call):
            continue
        call = dotted(n.func)
        require(call)
        parts = call.split(".")
        if parts[0] != local:
            require(child and call in {"freeze_time", "dt.timedelta", "pytest.skip"})
            continue
        if len(parts) == 3 and parts[1] == child:
            uses.add(n.func.value.value)
            direct.setdefault(parts[-1], []).append(span(n))
        else:
            require(len(parts) == 2)
            uses.add(n.func.value)
            (public if child else direct).setdefault(parts[-1], []).append(span(n))
    require(uses == {n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == local})
    require(len(public) == int(bool(child)))
    return direct, public


def hop(edges, source, target, kind, side, spans=None):
    e = edges.get((source, target, kind))
    locations = previous.sites(e, side)
    if spans is not None:
        require(locations == sorted(spans))
    return e


def examine(snapshot, path, clients):
    files = snapshot.files
    require(all(not set(PurePosixPath(p.removesuffix(".py")).parts) & STDLIB for p in files))
    package = path.removeprefix("src/").removesuffix(".py").split("/")
    require(1 <= len(package) <= 2)
    root = package[0]
    child = package[-1] if len(package) == 2 else None
    lib = ast.parse(files[path])
    functions, normalized, info = provider(lib)
    exports, counts = {}, {}
    init = None
    trees = {path: lib}
    if child:
        folder = path.rsplit("/", 1)[0]
        init = folder + "/__init__.py"
        for p, text in files.items():
            if p.startswith(folder + "/") and p != path:
                require("/" not in p[len(folder) + 1 :])
                trees[p] = ast.parse(text)
            elif p != path and p not in clients:
                require(
                    not any(t in text for t in (FLAG, "sys.modules", "__dict__", "__builtins__"))
                )
                require(
                    p.startswith("tests/")
                    and (
                        p.endswith("/__init__.py")
                        and not text.strip()
                        or PurePosixPath(p).name.startswith("test_")
                    )
                )
        exports, counts = siblings(trees, folder, root, path)
        require(child not in exports)
    else:
        require(files.keys() == {path, *clients})
        for f in functions.values():
            for stmt in f.body:
                require(
                    isinstance(stmt, ast.Return)
                    and (
                        stmt.value is None
                        or literal(stmt.value)
                        or isinstance(stmt.value, ast.Name)
                    )
                )
    scopes = {p: test_scope(ast.parse(files[p]), root, child) for p in clients}
    return normalized, dict(
        child=child,
        functions=functions,
        info=info,
        trees=trees,
        counts=counts,
        init=init,
        exports=exports,
        scopes=scopes,
    )


def proof(context, rec, side, edges):
    sid, target, mod = rec.evidence_path
    client, test = sid.split("::")
    path, name = target.split("::")
    child = context["child"]
    require(mod == path + MODULE)
    local, source, tests = context["scopes"][client]
    require(test in tests and source.lineno < tests[test].lineno)
    direct, public = client_calls(tests[test], local, child)
    require(name in direct)
    used = []
    for k, lines in sorted(direct.items()):
        require(k in context["functions"])
        edge = hop(edges, sid, path + "::" + k, "call", side, lines)
        require(
            all(
                [e.target_location.line, e.target_location.end_line]
                == span(context["functions"][k])
                for e in getattr(edge, side)
            )
        )
        used.append(edge.id)
    head = hop(edges, sid, target, "call", side)
    tail = hop(edges, target, mod, "module", side, [span(context["functions"][name])])
    require(rec.evidence_edges == [head.id, tail.id])
    details = dict(**context["info"], calls=direct, public=public, verified_edges=used)
    route = [
        hop(edges, sid, client + MODULE, "module", side),
        hop(
            edges,
            client + MODULE,
            (context["init"] or path) + MODULE,
            "import",
            side,
            [span(source)],
        ),
    ]
    if not child:
        details["imports"] = [e.id for e in route]
        return details, None, None
    member = next(iter(public))
    require(member in context["exports"])
    other, export = context["exports"][member]
    require(other != path)
    fn = [
        f
        for f in context["trees"][other].body
        if isinstance(f, ast.FunctionDef) and f.name == member
    ]
    require(len(fn) == 1 and context["counts"][other][member] == 1)
    init = context["init"] + MODULE
    provider_import = hop(edges, init, mod, "import", side)
    route.append(hop(edges, init, other + MODULE, "import", side, [span(export)]))
    details.update(
        export=span(export),
        definition=span(fn[0]),
        imports=[e.id for e in route] + [provider_import.id],
    )
    return details, route, other + "::" + member


def executable(context, path, func):
    require(path in context["trees"])
    tree = context["trees"][path]
    require(
        any(isinstance(n, ast.ImportFrom) and ast.unparse(n) == previous.FUTURE for n in tree.body)
    )
    nodes = [deepcopy(f) for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == func]
    recorded = signatures(ast.Module(body=nodes, type_ignores=[]))
    require(func in recorded)
    return recorded[func][1]


def decisions(pair, report, path, rows):
    clients = {r.symbol.split("::")[0] for r in rows}
    require(all(pair.base.files[p] == pair.head.files[p] for p in clients))
    (left, a), (right, b) = [examine(s, path, clients) for s in (pair.base, pair.head)]
    require(left == right and {a["info"]["binding"], b["info"]["binding"]} == {IMPORT, FALSE})
    if a["init"]:
        require(pair.base.files[a["init"]] == pair.head.files[a["init"]])
    edges = {(e.source, e.target, e.kind): e for e in report.edges}
    changed = set(report.changed)
    out = {}
    for rec in rows:
        try:
            before, route, member = proof(a, rec, "before", edges)
            after, new_route, new_member = proof(b, rec, "after", edges)
            require(route == new_route and member == new_member)
            replacement = None
            if changed != {path + MODULE}:
                # Keep a real sibling initialization path. Never substitute a generic
                # package import for a changed implementation or a direct body dependency.
                require(route and route[-1].target in changed and member not in changed)
                dependencies = []
                for e in report.edges:
                    if e.kind == "call" and e.source == member and e.target in changed:
                        require(e.before and e.after)
                        filename, func = e.target.split("::")
                        require(filename + MODULE == route[-1].target)
                        require(executable(a, filename, func) == executable(b, filename, func))
                        dependencies.append(e.id)
                require(dependencies)
                for info in (before, after):
                    info["postponed_dependencies"] = sorted(dependencies)
                replacement = previous.replacement(report, rec, route, False)
            out[rec.symbol] = (dict(before=before, after=after), replacement)
        except Unsupported:
            continue
    return out


def refinements(pair, report):
    if (
        report.removed
        or pair.base.files.keys() != pair.head.files.keys()
        or any(
            len(v.files) > 16 or sum(map(len, v.files.values())) > 110_000
            for v in (pair.base, pair.head)
        )
    ):
        return {}
    paths = [x.removesuffix(MODULE) for x in report.changed if x.endswith(MODULE)]
    providers = [
        p
        for p in paths
        if p in pair.base.files
        and p in pair.head.files
        and {IMPORT, FALSE}
        <= set(pair.base.files[p].splitlines() + pair.head.files[p].splitlines())
        and pair.base.files[p].replace(IMPORT, FALSE).split()
        == pair.head.files[p].replace(IMPORT, FALSE).split()
    ]
    if len(providers) != 1:
        return {}
    path = providers[0]
    rows = [
        r
        for r in report.recommendations
        if r.distance == 2
        and r.path_revision == "both"
        and r.evidence_path[2] == path + MODULE
        and r.evidence_path[1].startswith(path + "::")
    ]
    if not rows or len(rows) > 16:
        return {}
    try:
        return decisions(pair, report, path, rows)
    except (Unsupported, ValueError, SyntaxError, RecursionError):
        return {}


def analyze(request, **settings):
    report = previous.analyze(request, **settings)
    updates = refinements(request, report)
    if updates:
        rows = {r.symbol: r for r in report.recommendations}
        for sid, (_, alternate) in updates.items():
            if alternate:
                rows[sid] = alternate
            else:
                del rows[sid]
                report.impacted.remove(sid)
        report.recommendations = sorted(rows.values(), key=lambda r: (-r.score, r.symbol))
        report.stats.update(impacted=len(report.impacted), recommended_tests=len(rows))
    return report

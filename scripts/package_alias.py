"""Offline proof of a four-hop fallback through a test package namespace."""

import ast
from pathlib import PurePosixPath

from codeimpact import analyzer
from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit
from scripts import alias_initialization as init
from scripts.postponed_imports import (
    DYNAMIC,
    MAX_BYTES,
    MAX_FILES,
    Unsupported,
    plain,
    require,
    span,
)

build_index = analyzer.build_index

TEST_MODULES = {"unittest", "datetime", "json", "tempfile", "copy", "io", "inspect", "typing"}
TEST_IMPORTS = {
    "decimal": {"Decimal"},
    "pathlib": {"Path"},
    "io": {"BytesIO"},
    "typing": {"Any", "get_type_hints"},
    "inspect": {"signature", "get_annotations"},
}
LIBRARIES = (
    TEST_MODULES | TEST_IMPORTS.keys() | {m.split(".")[0] for m in init.LIBRARY} | {"re", "string"}
)


def module(path):
    return path + "::<module>"


def bridge_binding(tree, package):
    body = [n for n in tree.body if not plain(n)]
    require(len(body) in (1, 2))
    stmt = body[-1]
    require(isinstance(stmt, ast.Import) and len(stmt.names) == 1)
    imp = stmt.names[0]
    require(imp.name == package and imp.asname and not imp.asname.startswith("__"))
    if len(body) == 2:
        require(init.declaration(body[0]) == [imp.asname])
    return imp.asname, stmt


def reads(nodes, local, public, error):
    """Account for every reference to the alias. A function value may not escape."""
    references = set()
    accepted = set()
    sites = []
    for n in nodes:
        if isinstance(n, ast.Name):
            require(n.id not in DYNAMIC)
            if n.id == local:
                references.add(n)
        elif isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
            require(n.name != local)
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            # A forward reference may be resolved by an aliased hints reader.
            require(not local or local not in n.value)
        elif isinstance(n, ast.arg):
            require(n.arg != local)
        elif isinstance(n, (ast.Match, ast.Global, ast.Nonlocal, ast.NamedExpr)):
            raise Unsupported
        elif isinstance(n, ast.ExceptHandler):
            require(n.name != local)
        elif isinstance(n, ast.Attribute):
            require(
                n.attr not in DYNAMIC and (n.attr != "__module__" or isinstance(n.ctx, ast.Load))
            )
        elif isinstance(n, ast.Call):
            f = n.func
            if not isinstance(f, ast.Attribute) or not isinstance(f.value, ast.Name):
                continue
            if f.value.id == local:
                require(f.attr in public)
                accepted.add(f.value)
                sites.append(dict(member=public[f.attr], call=span(n)))
            elif f.value.id == "self" and f.attr == "assertRaises" and len(n.args) == 1:
                exc = n.args[0]
                if (
                    isinstance(exc, ast.Attribute)
                    and isinstance(exc.value, ast.Name)
                    and exc.value.id == local
                ):
                    require(exc.attr == error)
                    accepted.add(exc.value)
            elif f.value.id == "self" and f.attr == "assertEqual" and len(n.args) == 2:
                first, last = n.args
                if (
                    isinstance(first, ast.Attribute)
                    and first.attr == "__module__"
                    and isinstance(first.value, ast.Call)
                    and analyzer.dotted(first.value.func) == local + "." + error
                    and analyzer.dotted(last) == local + ".__name__"
                ):
                    accepted.add(last.value)
    require(references == accepted)
    return sites


def client(tree, path, alias, public, error, helpers, edge):
    """Shared setup must be independent. Isolate each ordinary TestCase method."""
    scope = audit(tree.body)
    require(
        not scope.wildcard
        and not {
            "__getattr__",
            "__all__",
            "__builtins__",
            "pytest_plugins",
            "load_tests",
        }.intersection(scope.counts)
    )
    imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    local = None
    statement = None
    unittest = None
    for n in imports:
        for a in n.names:
            if isinstance(n, ast.Import):
                require(a.name in TEST_MODULES and not a.asname)
                if a.name == "unittest":
                    unittest = n
            elif not n.level:
                require(a.name in TEST_IMPORTS.get(n.module, set()))
            else:
                require(n.level == 1 and not n.module)
                if a.name == alias:
                    require(local is None)
                    local = a.asname or a.name
                    statement = n
                else:
                    require(a.name in helpers and not a.asname)
                    edge(path, helpers[a.name], n)
    if not is_test_file(path):
        require(local is None)
    else:
        require(
            local
            and not local.startswith("__")
            and local != "unittest"
            and unittest
            and scope.counts[local] == scope.counts["unittest"] == 1
            and not {local, "unittest"}.intersection(scope.blocked)
        )
    shared = []
    methods = {}
    for n in tree.body:
        if n in imports:
            continue
        if isinstance(n, ast.ClassDef) and n.bases:
            require(
                unittest
                and statement
                and unittest.lineno < n.lineno
                and statement.lineno < n.lineno
                and len(n.bases) == 1
                and analyzer.dotted(n.bases[0]) == "unittest.TestCase"
                and not n.keywords
                and not n.decorator_list
                and not n.type_params
                and scope.counts[n.name] == 1
            )
            for fn in n.body:
                if plain(fn):
                    continue
                require(
                    isinstance(fn, ast.FunctionDef)
                    and fn.name.startswith("test_")
                    and not fn.decorator_list
                    and not fn.type_params
                    and not fn.returns
                    and ast.unparse(fn.args) == "self"
                    and fn.name != local
                )
                sid = path + "::" + n.name + "." + fn.name
                require(sid not in methods)
                methods[sid] = fn
        else:
            shared.extend(ast.walk(n))
    # A helper or module-level expression can affect multiple methods.
    require(not reads(shared, local, public, error))
    method_names = {fn.name for fn in methods.values()}
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            require(n in imports)
        elif isinstance(n, (ast.Nonlocal, ast.Global)):
            raise Unsupported
        elif isinstance(n, ast.Attribute):
            require(n.attr not in method_names)
    for sid, fn in methods.items():
        try:
            calls = reads(ast.walk(fn), local, public, error)
        except Unsupported:
            continue
        if calls:
            yield sid, (statement, fn, calls)


def shape(pair, report):
    base, head = pair.base.files, pair.head.files
    require(
        len(base) <= MAX_FILES
        and base.keys() == head.keys()
        and len(report.changes) == 2
        and all(c.status == "modified" for c in report.changes)
    )
    root = report.changes[0].path
    require(all(c.path == root for c in report.changes) and module(root) in report.changed)
    names = set(report.changed) - {module(root)}
    require(len(names) == 1)
    name = names.pop().split("::")[1]
    package = analyzer.module_name(root).split(".")[0]
    folder = PurePosixPath(root).parent
    entry = str(folder / "__init__.py")
    require(
        package.isidentifier()
        and name.isidentifier()
        and str(folder) in {package, "src/" + package}
        and root != entry
        and entry in base
        and not is_test_file(root)
    )
    bridges = {
        r.evidence_path[2].split("::")[0]
        for r in report.recommendations
        if len(r.evidence_path) == 5 and r.evidence_path[-2:] == [module(entry), module(root)]
    }
    require(len(bridges) == 1)
    bridge = bridges.pop()
    require(
        bridge in base
        and bridge.endswith("/__init__.py")
        and len(PurePosixPath(bridge).parts) == 2
        and bridge != entry
    )
    require(
        all(base[p] == head[p] for p in base if p != root)
        and all(sum(len(t.encode()) for t in files.values()) <= MAX_BYTES for files in (base, head))
    )
    return root, entry, package, name, bridge


def proof(pair, report):
    root, entry, package, name, bridge = shape(pair, report)
    files = pair.base.files
    test_dir = PurePosixPath(bridge).parent
    prod_dir = PurePosixPath(root).parent
    edges = {(e.source, e.target, e.kind): e for e in report.edges}

    def check(src, dst, stmt, kind="import"):
        e = edges.get((src, module(dst), kind))
        require(e is not None and e.revision == "both")
        for side in (e.before, e.after):
            require(
                any(
                    x.target_location is not None
                    and x.location.path == src.split("::")[0]
                    and x.target_location.path == dst
                    and [x.location.line, x.location.end_line] == span(stmt)
                    for x in side
                )
            )
        return e.id

    def edge(path, dst, stmt):
        return check(module(path), dst, stmt)

    # Unchanged bytes may share a parse. Import state is rebuilt for each side.
    common = {p: ast.parse(t) for p, t in files.items() if p != root}
    shared = {}
    clients = {}
    alias, link = bridge_binding(common[bridge], package)
    require(alias not in {package, test_dir.name} and test_dir.name != "src")
    for path in files:
        item = PurePosixPath(path)
        parts = item.with_suffix("").parts
        require(
            not (LIBRARIES | {"conftest", "sitecustomize", "usercustomize"}).intersection(parts)
        )
        if item.parent == prod_dir:
            if path not in {entry, root}:
                shared[path] = common[path]
        elif item.parent == test_dir:
            require(item.stem != alias)
            if path != bridge:
                clients[path] = common[path]
        else:
            # Disconnected programs may consume the package. Neither tests nor
            # production can load them under the closed import rules above.
            require(not is_test_file(path) and not {package, test_dir.name}.intersection(parts))
            for n in ast.walk(common[path]):
                if isinstance(n, ast.Attribute):
                    require(
                        n.attr not in DYNAMIC
                        and n.attr != name
                        and n.attr != PurePosixPath(root).stem
                    )
                elif isinstance(n, ast.ImportFrom):
                    require(not n.level and n.module.split(".")[0] not in {package, test_dir.name})
                elif isinstance(n, ast.Import):
                    require(not any(a.name.startswith(package + ".") for a in n.names))
    helpers = {PurePosixPath(p).stem: p for p in clients if not is_test_file(p)}
    roots = [ast.parse(s.files[root], type_comments=True) for s in (pair.base, pair.head)]
    delta = init.typing_change(roots, name)
    histories = []
    for tree in roots:
        bindings, imports = init.initialize(shared | {root: tree}, root, name, delta[2], edge)
        stmt, public, error, write = init.package(common[entry], root, bindings, name)
        require(not set(public).intersection(PurePosixPath(p).stem for p in (*shared, root)))
        histories.append(
            dict(
                siblings=imports,
                export=span(stmt),
                exception=error,
                assignment=write,
                alias=span(link),
            )
        )
    require(histories[0] == histories[1])
    for history, detail in zip(histories, init.compare(roots, name, delta), strict=True):
        history.update(detail)
    require(not any(e.target == root + "::" + name for e in report.edges))
    suffix = [edge(bridge, entry, link), edge(entry, root, stmt)]
    callers = {}
    for path in sorted(clients):
        callers.update(client(clients[path], path, alias, public, error, helpers, edge))
    result = {}
    for rec in report.recommendations:
        sid = rec.symbol
        path = sid.split("::")[0]
        if sid not in callers or rec.path_revision != "both":
            continue
        statement, method, calls = callers[sid]
        require(
            rec.evidence_path == [sid, module(path), module(bridge), module(entry), module(root)]
            and rec.evidence_edges
            == [check(sid, path, method, "module"), edge(path, bridge, statement), *suffix]
        )
        result[sid] = dict(
            before=histories[0], after=histories[1], relative_import=span(statement), calls=calls
        )
    return result


def exclusions(request, report):
    try:
        return proof(request, report)
    except (SyntaxError, RecursionError, Unsupported, ValueError):
        return {}


def analyze(request, **settings):
    report = analyzer.analyze(request, **settings)
    removed = exclusions(request, report)
    if removed:
        report.recommendations = [r for r in report.recommendations if r.symbol not in removed]
        report.impacted = [s for s in report.impacted if s not in removed]
        report.stats.update(
            impacted=len(report.impacted), recommended_tests=len(report.recommendations)
        )
    return report

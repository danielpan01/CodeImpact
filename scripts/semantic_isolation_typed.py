"""An unused client fixture and an edited sibling exception.

Require an empty package root, explicit class imports, a closed declaration
surface and ordinary pytest parameter and fixture visibility in both revisions.
"""

import ast
from pathlib import PurePosixPath

from codeimpact.analyzer import import_targets, module_name
from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit, dotted
from scripts.argument_syntax import DECLINE, body, one, site
from scripts.scope_companion import check
from scripts.semantic_isolation_imports import DYNAMIC, stable_syntax

LIBRARIES = {
    "__future__",
    "typing",
    "types",
    "os",
    "time",
    "random",
    "logging",
    "ssl",
    "unittest",
    "httpx",
    "pydantic",
    "pytest",
    "respx",
    "pathlib",
    "json",
    "re",
    "base64",
    "functools",
    "warnings",
    "urllib",
    "datetime",
}
DANGERS = (DYNAMIC - {"pytestmark"}) | {
    "hasattr",
    "getfixturevalue",
    "usefixtures",
    "pytest_generate_tests",
}
TYPING = {"Optional", "Union", "List", "Dict", "Literal", "Mapping", "Unpack", "Callable"}
HEADER_BUILTINS = {
    "property",
    "classmethod",
    "staticmethod",
    "str",
    "int",
    "bool",
    "float",
    "object",
    "type",
    "dict",
    "tuple",
    "list",
    "set",
    "BaseException",
    "Exception",
    "bytes",
}


def expect(value):
    check(value, "Unproved import, fixture or class execution")


def direct_imports(path, tree, modules, package):
    bindings = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            expect(n in tree.body)
            for a in n.names:
                root = a.name.partition(".")[0]
                expect(root in LIBRARIES and not a.asname)
                bindings[root] = a.name
        if not isinstance(n, ast.ImportFrom):
            continue
        expect(
            n in tree.body
            or (
                n.col_offset == 4
                and any(
                    isinstance(i, ast.If) and dotted(i.test) == "TYPE_CHECKING" and n in i.body
                    for i in tree.body
                )
            )
        )
        links, mods = import_targets(n, path, modules)
        expect(len(links) == len(n.names) and all(not a.asname for a in n.names))
        root = mods[0].partition(".")[0]
        expect(root in LIBRARIES or root == package and mods[0] in modules)
        for key, source in links:
            expect(source not in modules and key not in bindings)
            bindings[key] = source
    return bindings


def observations(tree, watched):
    permitted = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            expect(n.id not in watched | DANGERS and (n.id != "getattr" or n in permitted))
        elif isinstance(n, ast.Attribute):
            expect(n.attr not in watched | DANGERS)
        elif isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            expect(
                n.name not in DANGERS and not n.name.startswith(("setup_", "teardown_", "pytest_"))
            )
        elif isinstance(n, ast.alias):
            expect(n.name not in DANGERS | watched | {"getattr"})
        elif isinstance(n, (ast.Nonlocal, ast.Global, ast.NamedExpr, ast.Match)):
            expect(False)
        elif isinstance(n, ast.Call) and dotted(n.func) == "getattr":
            expect(
                len(n.args) >= 2
                and isinstance(n.args[1], ast.Constant)
                and n.args[1].value not in watched | DANGERS
            )
            permitted.add(n.func)


def hint(node, bindings):
    if not node:
        return
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            expect(n.value.isidentifier())
        expect(
            isinstance(
                n,
                (
                    ast.Name,
                    ast.Load,
                    ast.Constant,
                    ast.Subscript,
                    ast.Tuple,
                    ast.List,
                    ast.Attribute,
                    ast.Slice,
                ),
            )
        )
        if isinstance(n, ast.Subscript):
            name = dotted(n.value)
            expect(
                name in {"type", "list", "dict", "tuple"}
                or (name in TYPING and bindings.get(name) == "typing." + name)
            )
            parameters = n.slice.elts if isinstance(n.slice, ast.Tuple) else [n.slice]
            if name in {"Optional", "List", "type", "list", "Unpack"}:
                expect(len(parameters) == 1)
            if name in {"Dict", "Mapping", "dict", "Callable"}:
                expect(len(parameters) == 2)
            if name == "Callable":
                first = parameters[0]
                expect(
                    isinstance(first, ast.List)
                    or isinstance(first, ast.Constant)
                    and first.value is Ellipsis
                )
            expect(
                len(parameters) <= 12
                and all(
                    isinstance(p, (ast.Name, ast.Attribute, ast.Subscript, ast.Constant))
                    or (name == "Callable" and i == 0 and isinstance(p, ast.List))
                    for i, p in enumerate(parameters)
                )
            )
        if isinstance(n, ast.Attribute):
            expect(
                dotted(n)
                in {"ssl.SSLContext", "httpx.Response", "httpx.Headers", "pytest.MonkeyPatch"}
                and bindings.get(dotted(n.value)) == dotted(n.value)
            )
        if isinstance(n, ast.Name):
            expect(
                n.id in bindings
                or n.id
                in {
                    "str",
                    "int",
                    "bool",
                    "float",
                    "object",
                    "type",
                    "dict",
                    "tuple",
                    "list",
                    "BaseException",
                    "Exception",
                    "bytes",
                }
            )


def signature(fn, bindings):
    expect(isinstance(fn, ast.FunctionDef) and not fn.type_params)
    for n in ast.walk(fn.args):
        if isinstance(n, ast.arg):
            hint(n.annotation, bindings)
    hint(fn.returns, bindings)
    for v in fn.args.defaults + fn.args.kw_defaults:
        expect(
            not v
            or isinstance(v, ast.Constant)
            or isinstance(v, ast.Name)
            and bindings.get(v.id, "").startswith("httpx.")
        )


def harmless_header(tree):
    scope = audit(tree.body)
    expect(not scope.wildcard and all(v == 1 for v in scope.counts.values()))
    expect(not scope.counts.keys() & (HEADER_BUILTINS | {"__getattr__", "__init_subclass__"}))


def exception_class(path, t, bindings):
    harmless_header(t)
    expect(ast.unparse(body(t)[0]) == "from __future__ import annotations")
    parents = {"Exception"}
    records = {}
    for n in body(t):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(n, ast.If):
            expect(
                dotted(n.test) == "TYPE_CHECKING"
                and not n.orelse
                and bindings.get("TYPE_CHECKING") == "typing.TYPE_CHECKING"
                and all(isinstance(stmt, ast.ImportFrom) for stmt in n.body)
            )
            continue
        expect(
            isinstance(n, ast.ClassDef)
            and not n.keywords
            and not n.decorator_list
            and not n.type_params
            and dotted(one(n.bases)) in parents
        )
        parents.add(n.name)
        records[n.name] = n
        for m in body(n):
            if isinstance(m, ast.Pass):
                continue
            signature(m, bindings)
            expect(
                m.name not in DANGERS | HEADER_BUILTINS
                and [dotted(d) for d in m.decorator_list] in ([], ["property"])
            )
    return records


def exceptions(path, trees, modules, package):
    values = [exception_class(path, t, direct_imports(path, t, modules, package)) for t in trees]
    a, b = values
    expect(a.keys() == b.keys())
    name = one(k for k in a if ast.dump(a[k]) != ast.dump(b[k]))
    rest = []
    for t, v in zip(trees, values, strict=True):
        selected = v[name]
        expect(all(n.name == "__init__" for n in body(selected)))
        expect(not selected.decorator_list and len(body(selected)) == 1)
        peers = [n for n in t.body if n is not selected]
        rest.append((stable_syntax(peers), stable_syntax(selected.bases)))
        for n in peers:
            observations(n, {name})
    expect(rest[0] == rest[1])
    return name, [site(path, v[name]) for v in values]


def typed_surface(t, path, modules, package):
    harmless_header(t)
    deps = direct_imports(path, t, modules, package)
    expect(deps.get("Self") == "typing.Self")
    rest = []
    names = set()
    sites = []
    classes = []
    declared = False
    for n in body(t):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            expect(not declared)
        else:
            declared = True
        if isinstance(n, ast.ImportFrom) and not n.level and n.module == "typing":
            rest.append(
                tuple(
                    a.name for a in n.names if a.name not in {"TypedDict", "TypeAlias", "Mapping"}
                )
            )
            continue
        if isinstance(n, ast.AnnAssign):
            expect(
                dotted(n.annotation) == "TypeAlias"
                and deps.get("TypeAlias") == "typing.TypeAlias"
                and isinstance(n.target, ast.Name)
                and n.value
            )
            hint(n.value, deps)
            key = n.target.id
        elif isinstance(n, ast.ClassDef):
            expect(not n.decorator_list and not n.type_params)
            if n.bases:
                expect(
                    dotted(one(n.bases)) == "TypedDict"
                    and deps.get("TypedDict") == "typing.TypedDict"
                )
                expect(
                    all(
                        k.arg == "total"
                        and isinstance(k.value, ast.Constant)
                        and type(k.value.value) is bool
                        for k in n.keywords
                    )
                )
                for field in body(n):
                    if isinstance(field, ast.Expr) and isinstance(field.value, ast.Constant):
                        continue
                    expect(
                        isinstance(field, ast.AnnAssign)
                        and isinstance(field.target, ast.Name)
                        and not field.target.id.startswith("__")
                        and field.value is None
                    )
                    hint(field.annotation, deps)
            else:
                expect(not n.keywords)
                classes.append(n)
                members = set()
                for method in body(n):
                    signature(method, deps)
                    expect(
                        not method.decorator_list
                        and method.name not in DANGERS | HEADER_BUILTINS | members | set(deps)
                    )
                    members.add(method.name)
            key = n.name
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        else:
            if isinstance(n, ast.FunctionDef):
                signature(n, deps)
                expect(not n.decorator_list)
            elif isinstance(n, ast.Assign):
                expect(
                    isinstance(one(n.targets), ast.Name)
                    and isinstance(n.value, ast.Call)
                    and dotted(n.value.func) == "logging.getLogger"
                    and deps.get("logging") == "logging"
                    and not n.value.keywords
                    and isinstance(one(n.value.args), ast.Constant)
                )
            else:
                expect(isinstance(n, (ast.Import, ast.ImportFrom)))
            rest.append(ast.dump(n))
            continue
        names.add(key)
        deps[key] = "local"
        sites.append(site(path, n))
    cls = one(classes)
    return cls.name, names, rest, sites


def visible(p, q):
    return PurePosixPath(q).parent in PurePosixPath(p).parents


def fixture_inventory(path, trees, modules, package, watched, client, cls):
    fixtures = {}
    imports = []
    for p, t in trees.items():
        if not p.endswith("conftest.py") or not visible(path, p):
            continue
        deps = direct_imports(p, t, modules, package)
        expect(deps.get("pytest") == "pytest")
        expect(all(k == cls or not link.startswith(client + ".") for k, link in deps.items()))
        harmless_header(t)
        for n in body(t):
            if isinstance(n, (ast.ImportFrom, ast.Import)):
                if any(a.name in watched for a in n.names):
                    imports.append(site(p, n))
                continue
            signature(n, deps | {"pytest": "pytest"})
            expect(
                not any(
                    isinstance(k, ast.Name) and k.id in watched
                    for arg in (n.args, n.returns)
                    if arg
                    for k in ast.walk(arg)
                )
            )
            expect(
                dotted(one(n.decorator_list)) == "pytest.fixture"
                and n.name not in fixtures
                and not n.name.startswith("pytest_")
            )
            fixtures[n.name] = (p, n)
    return fixtures, imports


def visible_fixtures(fn, fixtures, watch, imports):
    requests = set(a.arg for a in fn.args.args)
    marks = fn.decorator_list
    expect(
        not (
            fn.args.posonlyargs
            or fn.args.kwonlyargs
            or fn.args.vararg
            or fn.args.kwarg
            or fn.args.defaults
            or fn.returns
            or fn.type_params
        )
    )
    expect(all(not a.annotation for a in fn.args.args))
    expect(dotted(marks[-1]) == "staticmethod" and len(marks) <= 2)
    if len(marks) > 1:
        mark = marks[0]
        expect(
            isinstance(mark, ast.Call)
            and not mark.keywords
            and dotted(mark.func) == "pytest.mark.parametrize"
            and len(mark.args) == 2
        )
        label, rows = mark.args
        expect(isinstance(label, ast.Constant) and isinstance(label.value, str))
        bound = [k.strip() for k in label.value.split(",")]
        expect(set(bound) <= requests and len(bound) == len(set(bound)))
        requests -= set(bound)
        expect(isinstance(rows, (ast.Name, ast.List, ast.Tuple)))
        if isinstance(rows, ast.Name):
            expect(rows.id in imports)
        else:
            expect(len(rows.elts) <= 128)
        for c in ast.walk(rows):
            if isinstance(c, ast.Call):
                expect(dotted(c.func) in imports)
    sites = []
    for name in sorted(requests):
        if name == "tmp_path" and name not in fixtures:
            continue
        expect(name in fixtures)
        p, n = fixtures[name]
        expect(not ast.unparse(n.args))
        observations(n, watch | (fixtures.keys() - {name}))
        sites.append(site(p, n))
    return sites


def client_module(path, t, fixtures, imports, watched):
    expect(imports.get("pytest") == "pytest" and not (watched & imports.keys()))
    observations(t, watched)
    harmless_header(t)
    methods = {}
    for n in body(t):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(n, ast.Assign):
            expect(
                dotted(one(n.targets)) == "pytestmark"
                and (dotted(n.value) or "").startswith("pytest.mark.")
                and n.value.attr not in {"usefixtures", "parametrize"}
            )
            continue
        expect(
            isinstance(n, ast.ClassDef)
            and not (n.bases or n.keywords or n.type_params or n.decorator_list)
        )
        for fn in body(n):
            expect(isinstance(fn, ast.FunctionDef) and fn.name.startswith("test_"))
            sid = f"{path}::{n.name}.{fn.name}"
            expect(sid not in methods)
            sites = visible_fixtures(fn, fixtures, watched, imports)
            methods[sid] = (site(path, fn), sites)
    return methods


def inactive_siblings(path, t, deps, changed):
    """Other folders' fixtures do not register autouse setup in this subtree."""
    for n in body(t):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(n, ast.Assign):
            expect(
                isinstance(one(n.targets), ast.Name)
                and (
                    (dotted(n.value) or "").startswith("pytest.mark.")
                    or isinstance(n.value, ast.Constant)
                    or isinstance(n.value, ast.Call)
                    and dotted(n.value.func) == "logging.getLogger"
                    and isinstance(one(n.value.args), ast.Constant)
                )
            )
            continue
        if isinstance(n, ast.ClassDef):
            expect(not (n.bases or n.decorator_list or n.keywords or n.type_params))
        for f in body(n) if isinstance(n, ast.ClassDef) else [n]:
            expect(
                isinstance(f, ast.FunctionDef)
                and not f.name.startswith("pytest_")
                and not f.type_params
                and not any(
                    isinstance(x, ast.Call) for v in (f.args, f.returns) if v for x in ast.walk(v)
                )
            )
            for expr in (f.args, f.returns):
                if expr:
                    expect(not any(isinstance(k, ast.Subscript) for k in ast.walk(expr)))
            for k in ast.walk(f):
                if isinstance(k, ast.Name):
                    expect(k.id not in {"setattr", "delattr", "globals", "exec", "eval", "vars"})
                if isinstance(k, ast.Attribute) and not isinstance(k.ctx, ast.Load):
                    expect(dotted(k.value) not in deps)
            for mark in f.decorator_list:
                fn = mark.func if isinstance(mark, ast.Call) else mark
                expect(dotted(fn) in {"pytest.fixture", "pytest.mark.parametrize", "respx.mock"})
                root = dotted(fn).partition(".")[0]
                expect(deps.get(root) == root)
                if isinstance(mark, ast.Call):
                    expect(dotted(fn) != "respx.mock")
                    observations(mark, changed)
                    expect(
                        all(
                            c is mark or dotted(c.func) in deps
                            for c in ast.walk(mark)
                            if isinstance(c, ast.Call)
                        )
                    )


def hooks(projection, left, right):
    paths = [p for p in projection.edits if not (is_test_file(p) or p.endswith("conftest.py"))]
    expect(len(paths) == 2)
    client = one(p for p in paths if "TypedDict" in projection.pair.head.files[p])
    errors = one(p for p in paths if p != client)
    package = module_name(client).partition(".")[0]
    modules = {module_name(p): p for p in left}
    expect(not LIBRARIES & {k.partition(".")[0] for k in modules})
    expect(module_name(errors).partition(".")[0] == package)
    data = (left, right)
    name, exceptions_at = exceptions(errors, [t[errors] for t in data], modules, package)
    surfaces = [typed_surface(t[client], client, modules, package) for t in data]
    expect(surfaces[0][0] == surfaces[1][0] and surfaces[0][2] == surfaces[1][2])
    changed = {name} | surfaces[0][1] | surfaces[1][1]
    client_module_name = module_name(client)
    for trees in data:
        expect(not body(trees[modules[package]]))
        for p, t in trees.items():
            if p.endswith("conftest.py"):
                scope = audit(t.body)
                expect(
                    not scope.wildcard and not any(k.startswith("pytest_") for k in scope.counts)
                )
            if p in {client, errors}:
                continue
            if p in projection.edits:
                deps = direct_imports(p, t, modules, package)
                inactive_siblings(p, t, deps, changed)
            elif module_name(p).partition(".")[0] == package:
                deps = direct_imports(p, t, modules, package)
                expect(not any(link.startswith(client_module_name + ".") for link in deps.values()))
                observations(t, changed)
            elif p.endswith("/__init__.py"):
                expect(not body(t))
    modules_to_check = {sid.partition("::")[0] for sid in projection.rows}
    for sid, row in projection.rows.items():
        p = sid.partition("::")[0]
        if any(q.endswith("conftest.py") and visible(p, q) for q in projection.edits):
            row["reason"] = "A changed shared fixture is visible from this test."
        elif p in projection.edits:
            row["reason"] = "The test module itself changed and imports an edited class."
        else:
            row["reason"] = (
                "An import, parameter or requested fixture may observe client execution."
            )
    for p in sorted(modules_to_check):
        if p in projection.edits or any(
            q.endswith("conftest.py") and visible(p, q) for q in projection.edits
        ):
            continue
        try:
            accepted = []
            for i, trees in enumerate(data):
                imports = direct_imports(p, trees[p], modules, package)
                expect(
                    not any(link.startswith(client_module_name + ".") for link in imports.values())
                )
                fixtures, shared = fixture_inventory(
                    p, trees, modules, package, changed, client_module_name, surfaces[i][0]
                )
                methods = client_module(p, trees[p], fixtures, imports, changed)
                shared = [exceptions_at[i], *surfaces[i][3], *shared]
                accepted.append(
                    {
                        sid: dict(
                            sites=[test, *shared, *used], requested=used, excluded=sorted(changed)
                        )
                        for sid, (test, used) in methods.items()
                    }
                )
        except DECLINE:
            continue
        for sid in sorted(accepted[0].keys() & accepted[1].keys() & projection.rows.keys()):
            projection.propose(
                sid,
                "Only sibling exceptions and independent fixtures are used. "
                "Client construction and the event hooks are outside this path.",
                accepted[0][sid],
                accepted[1][sid],
            )

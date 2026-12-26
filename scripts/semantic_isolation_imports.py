"""Closed unobserved bindings, version guards and postponed typing imports."""

import ast

from codeimpact.analyzer import import_targets, module_name
from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit, dotted
from scripts.argument_syntax import body, one, site
from scripts.package_exports import REFLECTION
from scripts.scope_companion import check
from scripts.scope_engine import MODULE

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
DYNAMIC = REFLECTION | {
    "dir",
    "__class__",
    "__doc__",
    "__dict__",
    "__getattr__",
    "__getattribute__",
    "__setattr__",
    "__set_name__",
    "__get__",
    "__new__",
    "__init_subclass__",
    "__subclasses__",
    "__annotations__",
    "__globals__",
    "__builtins__",
    "__wrapped__",
    "__code__",
    "__bases__",
    "__mro__",
    "get_annotations",
    "get_type_hints",
    "signature",
    "getmembers",
    "getsource",
    "getattr_static",
    "patch",
    "monkeypatch",
    "modules",
    "meta_path",
    "import_module",
    "importlib",
    "methodcaller",
    "attrgetter",
    "format",
    "format_map",
    "vformat",
    "get_field",
    "Formatter",
    "_getframe",
    "sysconfig",
    "runpy",
    "inspect",
    "pytest_plugins",
    "pytestmark",
    "load_tests",
    "reload",
}
COMMON = {
    "__future__",
    "pytest",
    "sys",
    "abc",
    "time",
    "asyncio",
    "random",
    "six",
    "unittest",
    "mock",
    "functools",
    "os",
    "pathlib",
    "datetime",
    "string",
    "types",
    "collections",
    "decimal",
    "typing",
    "math",
    "tomli",
}


def declarations(tree):
    return {n.name: n for n in tree.body if isinstance(n, (*FUNCTIONS, ast.ClassDef))}


def inert(node):
    return isinstance(node, ast.Constant) or (
        isinstance(node, (ast.Tuple, ast.List)) and all(inert(i) for i in node.elts)
    )


def stable_syntax(nodes):
    return [ast.dump(n) for n in nodes]


def changed_flag(before, after):
    for t in (before, after):
        first, *values = body(t)
        check(ast.unparse(first) == "import sys", "Shadowed version provider")
        seen = set()
        for assign in values:
            check(isinstance(assign, ast.Assign), "Computed version table")
            k = one(assign.targets)
            check(
                isinstance(k, ast.Name) and k.id not in seen | {"sys", "__all__"},
                "Conflicting flag",
            )
            seen.add(k.id)
            v = assign.value
            if isinstance(v, ast.Compare):
                rhs = one(v.comparators)
                check(
                    isinstance(one(v.ops), (ast.GtE, ast.Gt, ast.LtE, ast.Lt))
                    and dotted(v.left) == "sys.version_info"
                    and isinstance(rhs, ast.Tuple)
                    and 1 <= len(rhs.elts) <= 3
                    and all(
                        isinstance(a, ast.Constant) and type(a.value) is int and 0 <= a.value <= 100
                        for a in rhs.elts
                    ),
                    "Unknown version comparison",
                )
            else:
                check(inert(v), "Non-passive configuration")
    original = audit(before.body).counts
    extra = one(
        n
        for n in after.body
        if isinstance(n, ast.Assign)
        and isinstance(n.value, ast.Compare)
        and dotted(n.targets[0]) not in original
    )
    check(
        stable_syntax(before.body) == stable_syntax(n for n in after.body if n != extra),
        "Other configuration edits",
    )
    return extra


def async_change(path, before, after, flag, configuration):
    inserted = one(
        n
        for n in after.body
        if isinstance(n, ast.ImportFrom)
        and import_targets(n, path, {})[0] == [(flag, module_name(configuration) + "." + flag)]
    )
    check(len(inserted.names) == 1 and audit(after.body).counts[flag] == 1, "Additional import")
    facts = []
    current = None
    for tree in (before, after):
        owner = one(n for n in tree.body if isinstance(n, ast.ClassDef))
        check(
            not (owner.decorator_list or owner.keywords or owner.type_params)
            and len(owner.bases) <= 1
            and all(isinstance(b, ast.Name) for b in owner.bases),
            "Unresolved class construction",
        )
        check(
            all(isinstance(n, (ast.Import, ast.ImportFrom)) or n is owner for n in body(tree)),
            "Class module includes other initialization",
        )
        check(all(v == 1 for v in audit(tree.body).counts.values()), "Competing class binding")
        members = {}
        headers = []
        for member in body(owner):
            if isinstance(member, ast.Assign) and inert(member.value):
                check(isinstance(one(member.targets), ast.Name), "Class initialization effects")
                headers.append(ast.dump(member))
                continue
            check(
                isinstance(member, FUNCTIONS)
                and not member.decorator_list
                and not member.type_params
                and member.returns is None
                and not any(isinstance(n, ast.arg) and n.annotation for n in ast.walk(member.args))
                and all(inert(d) for d in member.args.defaults + member.args.kw_defaults if d),
                "Executable class member or eager default",
            )
            check(member.name not in members, "Duplicate method")
            headers.append((type(member).__name__, member.name, ast.dump(member.args)))
            members[member.name] = member
        shape = (
            stable_syntax(n for n in tree.body if n not in (owner, inserted)),
            owner.name,
            stable_syntax(owner.bases),
            headers,
        )
        if current is None:
            current = shape
            old = members
        else:
            check(current == shape, "Additional class or header edit")
            name = one(
                k
                for k, method in members.items()
                if stable_syntax(method.body) != stable_syntax(old[k].body)
            )
            check(
                isinstance(members[name], ast.AsyncFunctionDef)
                and not name.startswith("__")
                and any(isinstance(n, ast.Name) and n.id == flag for n in ast.walk(members[name])),
                "No version-selected async operation",
            )
        facts.append((owner, members))
    return inserted, [(cls, m[name]) for cls, m in facts]


def static_keys(node):
    return (
        isinstance(node, ast.Call)
        and len(node.args) >= 2
        and isinstance(node.args[1], ast.Constant)
    )


def plain_template(node):
    if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
        return False
    text = node.value.replace("{}", "")
    return "{" not in text and "}" not in text


def scan(tree, path, roots, *, flags=False, package=None, templates=()):
    """Reject reflection, unsupported imports and implicit dependency paths."""
    keys = set()
    allowed = set()
    formatting = set()
    rebound = set()
    imported = set()
    formats = {
        key
        for n in tree.body
        if templates and isinstance(n, ast.ImportFrom)
        for key, module in import_targets(n, path, {})[0]
        if module in templates
    }
    size = 0
    for n in ast.walk(tree):
        size += 1
        if formats:
            if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
                rebound.add(n.id)
            elif isinstance(n, ast.arg):
                rebound.add(n.arg)
            elif isinstance(n, ast.alias):
                if n.name in imported:
                    rebound.add(n.name)
                imported.add(n.name)
            elif getattr(n, "name", None) in formats:
                rebound.add(n.name)
        if isinstance(n, ast.Name):
            if n.id in {"getattr", "hasattr"}:
                check(n in allowed, "Dynamic attribute lookup")
            if not flags:
                keys.add(n.id)
            else:
                check(n.id not in DYNAMIC, "Dynamic name")
        elif isinstance(n, ast.Attribute):
            if n.attr == "format" and flags:
                if not plain_template(n.value):
                    check(isinstance(n.value, ast.Name), "Unverified format field")
                    formatting.add(n.value.id)
                continue
            keys.add(n.attr)
            check(n.attr != "version_info" or isinstance(n.ctx, ast.Load), "Version mutation")
        elif isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name) and n.func.id in {"getattr", "hasattr"}:
                check(
                    flags and static_keys(n) and n.args[1].value not in DYNAMIC,
                    "Unknown attribute read",
                )
                allowed.add(n.func)
                keys.add(n.args[1].value)
        elif isinstance(n, ast.alias):
            keys.add(n.name)
            check(not n.asname and n.name not in {"getattr", "hasattr"}, "Aliased import")
            if n.name == "*":
                check(flags and path.endswith("/__init__.py"), "Wildcard may expose a binding")
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            names = (
                [a.name for a in n.names]
                if isinstance(n, ast.Import)
                else import_targets(n, path, {})[1]
            )
            for module in names:
                root = module.partition(".")[0]
                check(root in COMMON or root in roots, "Unreviewed import path")
                if root in roots and flags:
                    check(isinstance(n, ast.ImportFrom), "Module object may escape")
                    if root != package:
                        keys.add("<external>")
        elif isinstance(n, (*FUNCTIONS, ast.ClassDef)):
            check(n.name not in DYNAMIC and not n.name.startswith("pytest_"), "Test runner hook")
        elif isinstance(n, ast.Constant) and isinstance(n.value, str):
            check("{" not in n.value or ".__" not in n.value, "Reflective formatting")
        elif isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr, ast.Match)):
            check(False, "Dynamic assignment")
    check(formatting <= formats - rebound, "Unknown template or dynamic format field")
    check(not keys & DYNAMIC, "Observable metadata, mutation or discovery hook")
    return (keys, size) if flags else keys


def source_roots(trees, path):
    roots = {module_name(path).partition(".")[0]}
    roots.update(
        module_name(p).partition(".")[0]
        for p in trees
        if (is_test_file(p) or p.endswith("conftest.py")) and "." in module_name(p)
    )
    shadow = {module_name(p).partition(".")[0] for p in trees}
    shadow.update(
        p.rsplit("/", 1)[-1].removesuffix(".py")
        for p in trees
        if any(k in p.split("/") for k in roots - {module_name(path).partition(".")[0]})
    )
    check(not shadow & COMMON, "Shadowed library import")
    return roots


def ordinary_base(trees, worker, owner):
    """Reject class-creation hooks, even if the client never instantiates the subclass."""
    if not owner.bases:
        return
    base = one(owner.bases).id
    modules = {module_name(p): p for p in trees}
    imports = dict(
        entry
        for n in trees[worker].body
        if isinstance(n, (ast.ImportFrom, ast.Import))
        for entry in import_targets(n, worker, modules)[0]
    )
    if base == "object" and base not in imports:
        return
    src = imports[base].rpartition(".")[0]
    tree = trees[modules[src]]
    parent = one(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == base)
    check(
        not (parent.keywords or parent.type_params or parent.decorator_list)
        and [dotted(b) for b in parent.bases] in ([], ["object"])
        and not any(
            isinstance(n, (ast.Assign, ast.AnnAssign))
            and any(isinstance(m, ast.Name) and m.id in {base, "object"} for m in ast.walk(n))
            for n in tree.body
        ),
        "Unsupported superclass protocol",
    )


def ordinary_client(t, fixture_names):
    """Only imported session helpers, direct literal marks and ordinary test entry."""
    for n in body(t):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(n, ast.ClassDef):
            check(
                not (n.keywords or n.type_params or n.decorator_list)
                and all(isinstance(b, ast.Name) for b in n.bases),
                "Client class effects",
            )
            continue
        check(
            isinstance(n, ast.FunctionDef)
            and n.name.startswith("test_")
            and not n.type_params
            and not n.returns
            and not (
                n.args.kwarg
                or n.args.vararg
                or n.args.kwonlyargs
                or n.args.posonlyargs
                or n.args.defaults
            )
            and all(a.annotation is None for a in n.args.args),
            "Unverified test registration",
        )
        requested = {a.arg for a in n.args.args}
        for mark in n.decorator_list:
            check(
                isinstance(mark, ast.Call)
                and dotted(mark.func) == "pytest.mark.parametrize"
                and len(mark.args) == 2
                and not mark.keywords
                and isinstance(mark.args[0], ast.Constant)
                and isinstance(mark.args[0].value, str)
                and isinstance(mark.args[1], (ast.List, ast.Tuple))
                and len(mark.args[1].elts) <= 64,
                "Nonliteral registration",
            )
            requested -= {s.strip() for s in mark.args[0].value.split(",")}
        check(requested <= fixture_names, "Unknown fixture provider")


def isolated_import_client(t):
    """Even a client retained for its own dispatch must not eagerly call the changed class."""
    pending = list(body(t))
    while pending:
        n = pending.pop()
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.Pass)):
            continue
        if isinstance(n, ast.If):
            check(isinstance(n.test, ast.Name), "Computed import guard")
            pending.extend(n.body + n.orelse)
        elif isinstance(n, ast.Try):
            check(not (n.finalbody or n.orelse), "Unsupported import fallback")
            pending.extend(n.body)
            for h in n.handlers:
                check(dotted(h.type) in {"Exception", "ImportError"}, "Dynamic import error")
                pending.extend(h.body)
        elif isinstance(n, ast.Assign):
            check(
                inert(n.value)
                and all(
                    isinstance(k, (ast.Name, ast.Store, ast.Tuple))
                    for k in ast.walk(one(n.targets))
                ),
                "Eager package execution",
            )
        else:
            check(
                isinstance(n, ast.FunctionDef)
                and not n.returns
                and not n.type_params
                and not any(isinstance(k, ast.arg) and k.annotation for k in ast.walk(n.args))
                and not (n.args.defaults or n.args.kw_defaults),
                "Unknown eager registration",
            )
            for d in n.decorator_list:
                check(
                    dotted(d) == "pytest.fixture"
                    or isinstance(d, ast.Call)
                    and dotted(d.func) == "pytest.mark.skipif"
                    and not any(isinstance(k, ast.Call) and k is not d for k in ast.walk(d)),
                    "Deferred test has active registration",
                )


def supported_fixture(tree):
    """An autouse fixture may only return an imported mock, including a fallback."""
    for n in body(tree):
        if isinstance(n, ast.Import) and ast.unparse(n) == "import pytest":
            continue
        check(
            isinstance(n, ast.FunctionDef) and not ast.unparse(n.args) and not n.returns,
            "Unknown fixture registration",
        )
        mark = one(n.decorator_list)
        check(
            isinstance(mark, ast.Call)
            and dotted(mark.func) == "pytest.fixture"
            and not mark.args
            and all(k.arg in {"scope", "autouse"} and inert(k.value) for k in mark.keywords),
            "Unsupported shared fixture marker",
        )
        import_block, result = body(n)
        check(
            isinstance(import_block, ast.Try)
            and not (import_block.finalbody or import_block.orelse)
            and isinstance(result, ast.Return)
            and isinstance(result.value, ast.Name),
            "Unsupported shared setup",
        )
        handler = one(import_block.handlers)
        check(
            dotted(handler.type) in {"ImportError", "Exception"}
            and handler.name != result.value.id,
            "Unsupported fixture fallback",
        )
        for stmt in (one(import_block.body), one(handler.body)):
            check(
                isinstance(stmt, ast.ImportFrom)
                and stmt.module in {"unittest.mock", "mock"}
                and not stmt.level
                and one(stmt.names).name == result.value.id,
                "Unknown fixture provider",
            )


def version(projection, cold, limit):
    """The unchanged modules use a single proof valid for exactly identical source.
    Cold reconstruction reparses and checks them independently in both revisions.
    """
    files = projection.pair.head.files
    roots = source_roots(files, projection.edits[0])
    core = module_name(projection.edits[0]).partition(".")[0]
    paths = [
        p
        for p in sorted(files)
        if (
            is_test_file(p)
            or p.endswith("conftest.py")
            or module_name(p).partition(".")[0] in roots
        )
    ]
    size = 0
    right = {}
    left = {}
    observed = {}
    worker = one(p for p in projection.edits if "async def " in projection.pair.head.files[p])
    config = one(p for p in projection.edits if p != worker)
    right[config] = ast.parse(files[config])
    left[config] = ast.parse(projection.pair.base.files[config])
    addition = changed_flag(left[config], right[config])
    templates = {
        module_name(config) + "." + one(n.targets).id
        for n in body(left[config])
        if isinstance(n, ast.Assign) and plain_template(n.value)
    }
    for path in paths:
        if path not in right:
            right[path] = ast.parse(files[path])
        keys, n = scan(right[path], path, roots, flags=True, package=core, templates=templates)
        observed[path] = keys
        size += n
        check(size <= limit, "Version inventory size limit")
    for path in paths:
        if cold or path in projection.edits:
            if path not in left:
                left[path] = ast.parse(projection.pair.base.files[path])
            keys, n = scan(left[path], path, roots, flags=True, package=core, templates=templates)
            if path not in projection.edits:
                check(keys == observed[path], "Base namespace changed")
            else:
                size += n
                check(size <= limit, "Combined inventory size limit")
        else:
            left[path] = right[path]
    flag = addition.targets[0].id
    inserted, facts = async_change(worker, left[worker], right[worker], flag, config)
    cls = facts[0][0].name
    projection.added_import = (
        worker + MODULE,
        config + MODULE,
        inserted.lineno,
        inserted.end_lineno,
    )
    check(core == module_name(config).partition(".")[0], "Cross-package version guard")
    ordinary_base(right, worker, facts[1][0])
    tainted = {cls, flag, module_name(config).split(".")[-1], module_name(worker).split(".")[-1]}
    covered = {}
    fixtures = []
    fixture_names = set()
    for path, t in right.items():
        module = module_name(path)
        if module.partition(".")[0] not in roots and not (
            is_test_file(path) or path.endswith("conftest.py")
        ):
            continue
        keys = observed[path]
        if path.endswith("conftest.py"):
            supported_fixture(t)
            fixtures.extend(site(path, n) for n in t.body if isinstance(n, ast.FunctionDef))
            fixture_names.update(declarations(t))
        if path.endswith("/__init__.py"):
            check(
                all(
                    (isinstance(n, ast.ImportFrom) and n.level)
                    or isinstance(n, ast.Assign)
                    and inert(n.value)
                    and isinstance(one(n.targets), ast.Name)
                    for n in body(t)
                ),
                "Executable package initialization",
            )
            continue
        if path in (worker, config):
            continue
        covered[path] = (keys, module.partition(".")[0] == core and not is_test_file(path))
    # A module with a reference to a changed class can export builders
    # selecting that class. Mark *all* its functions and classes. Iterate
    # until every client of such a builder has been considered.
    pending = {p for p, (_, production) in covered.items() if production}
    for _ in range(8):
        active = sorted(p for p in pending if covered[p][0] & tainted)
        if not active:
            break
        for p in active:
            t = right[p]
            check(
                all(
                    isinstance(n, (ast.ImportFrom, ast.Import, ast.FunctionDef, ast.If))
                    for n in body(t)
                ),
                "Possible module-level class execution",
            )
            for n in body(t):
                if isinstance(n, ast.If):
                    check(
                        isinstance(n.test, ast.Name)
                        and n.test.id not in tainted
                        and all(isinstance(i, (ast.Import, ast.ImportFrom)) for i in n.body)
                        and all(
                            isinstance(i, ast.Assign)
                            and inert(i.value)
                            and all(
                                isinstance(j, (ast.Tuple, ast.Name, ast.Store))
                                for j in ast.walk(one(i.targets))
                            )
                            for i in n.orelse
                        ),
                        "Conditional builder effects",
                    )
                if isinstance(n, ast.FunctionDef):
                    check(
                        not (n.decorator_list or n.returns or n.type_params)
                        and not any(
                            isinstance(a, ast.arg) and a.annotation for a in ast.walk(n.args)
                        )
                        and all(inert(d) for d in n.args.defaults + n.args.kw_defaults if d),
                        "Eager builder expressions",
                    )
                    tainted.add(n.name)
            pending.remove(p)
    else:
        check(False, "Import propagation depth")
    check(
        not any(covered[p][0] & tainted for p in covered if p.endswith("conftest.py")),
        "Shared fixture imports a version-dependent operation",
    )
    for p, (keys, production) in covered.items():
        if production:
            check("<external>" not in keys, "Provider uses a test helper")
        if is_test_file(p):
            if keys & tainted or "<external>" in keys:
                isolated_import_client(right[p])
            else:
                ordinary_client(right[p], fixture_names)
    for sid, row in projection.rows.items():
        path, _, name = sid.partition("::")
        if path not in covered or name not in declarations(right[path]):
            continue
        test = declarations(right[path])[name]
        if covered[path][0] & tainted or "<external>" in covered[path][0]:
            row["reason"] = "The test module can select the asynchronous class or its builder."
            continue
        sides = []
        for (owner, method), tree in zip(facts, (left, right), strict=True):
            config_node = addition if tree is right else body(tree[config])[0]
            sites = [
                site(path, test),
                site(config, config_node),
                site(worker, owner),
                site(worker, method),
                *fixtures,
            ]
            if tree is right:
                sites.append(site(worker, inserted))
            sides.append(
                dict(
                    sites=sites,
                    class_symbol=worker + "::" + cls,
                    async_method=method.name,
                    configuration=flag if tree is right else None,
                    rejected_bindings=sorted(tainted),
                )
            )
        projection.propose(
            sid,
            "The version flag and async class stay outside all client and fixture uses.",
            *sides,
        )


def annotation(projection, left, right):
    path = one(projection.edits)
    roots = source_roots(right, path)
    edits = []
    names = set()
    allowed = {"BinaryIO", "TextIO", "IO"}
    shapes = []
    for tree in (left[path], right[path]):
        check(
            ast.unparse(body(tree)[0]) == "from __future__ import annotations",
            "Annotations are evaluated eagerly",
        )
        imported = one(
            n
            for n in tree.body
            if isinstance(n, ast.ImportFrom)
            and n.module == "typing"
            and not n.level
            and any(a.name in allowed for a in n.names)
        )
        name = one(a.name for a in imported.names if a.name in allowed)
        names.add(name)
        check(
            all(not a.asname for a in imported.names) and audit(tree.body).counts[name] == 1,
            "Unknown typing binding",
        )
        fn, arg = one(
            (fn, a)
            for fn in tree.body
            if isinstance(fn, ast.FunctionDef)
            for a in fn.args.args + fn.args.posonlyargs + fn.args.kwonlyargs
            if a.annotation and any(dotted(n) == name for n in ast.walk(a.annotation))
        )
        check(
            not (fn.decorator_list or fn.type_params)
            and ast.unparse(arg.annotation) in {"IO[bytes]", "IO[str]", "BinaryIO", "TextIO"},
            "Unproved annotation",
        )
        check(
            all(
                n is arg.annotation or n is getattr(arg.annotation, "value", None)
                for n in ast.walk(tree)
                if isinstance(n, ast.Name) and n.id == name
            ),
            "Runtime typing reference",
        )
        edits.append((imported, fn, arg.annotation))
        # Private trees only. Restore all syntax after comparing the rest.
        hint = arg.annotation
        try:
            arg.annotation = None
            shapes.append(
                (
                    fn.name,
                    arg.arg,
                    tree.body.index(imported),
                    stable_syntax(n for n in tree.body if n is not imported),
                    [a.name for a in imported.names if a.name != name],
                )
            )
        finally:
            arg.annotation = hint
    check(len(names) == 2 and shapes[0] == shapes[1], "Other executable edits")
    target = edits[0][1].name
    observations = {}

    def refers(node, names):
        return any(
            isinstance(n, ast.Attribute)
            and n.attr in names
            or isinstance(n, ast.Name)
            and n.id in names
            or isinstance(n, ast.alias)
            and n.name in names
            for n in ast.walk(node)
        )

    for p, t in right.items():
        if module_name(p).partition(".")[0] not in roots and not is_test_file(p):
            continue
        keys = scan(t, p, roots)
        check(not p.endswith("conftest.py"), "Additional shared setup")
        if p == path:
            check(not refers(t, {target}), "The provider also uses the annotated function")
        else:
            check(not names & keys, "Changed typing name may be observed")
            if is_test_file(p):
                names_used = set()
                for stmt in body(t):
                    if not refers(stmt, {target}):
                        continue
                    check(
                        isinstance(stmt, ast.FunctionDef)
                        and stmt.name.startswith("test_")
                        and not stmt.decorator_list
                        and not stmt.returns
                        and not refers(stmt.args, {target}),
                        "Independent call or metadata read",
                    )
                    names_used.add(stmt.name)
                check(not names_used or not refers(t, names_used), "Test invoked independently")
                observations[p] = names_used
            elif target in keys:
                check(
                    p.endswith("/__init__.py")
                    and not any(
                        isinstance(n, (ast.Attribute, ast.Name))
                        and dotted(n).split(".")[-1] == target
                        for n in ast.walk(t)
                        if dotted(n)
                    ),
                    "Additional references to the annotated function",
                )
    scan(left[path], path, roots)
    for sid, row in projection.rows.items():
        p, _, name = sid.partition("::")
        if p not in observations or name not in declarations(right[p]):
            continue
        if name in observations[p]:
            row["reason"] = "The client uses the function with the edited annotation."
            continue
        facts = []
        for tree, (imp, fn, hint) in zip((left, right), edits, strict=True):
            facts.append(
                dict(
                    sites=[
                        site(p, declarations(tree[p])[name]),
                        site(path, imp),
                        site(path, hint),
                        site(path, fn),
                    ],
                    annotation=ast.unparse(hint),
                    bound_function=path + "::" + fn.name,
                )
            )
        projection.propose(
            sid, "Only a postponed annotation changes. The client uses a sibling export.", *facts
        )

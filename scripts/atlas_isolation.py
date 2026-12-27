"""A body edit behind a flat re-export package, under isolated test invocation.

The edited namespace must be disjoint from the entire test module and every
provider it can access. Inference also requires the graph veto in atlas_engine.
"""

import ast
import tomllib
from pathlib import PurePosixPath

from scripts.atlas_core import (
    DECLINE,
    Context,
    bilateral,
    body,
    check,
    event,
    module,
    name,
    only,
    unknown,
)
from scripts.safeconfig_policy import ORDER, _inventory

# Only ordinary library imports. No assumed calls into a third-party adapter.
MODULES = {"functools", "time", "traceback", "pickle", "cProfile", "pstats", "inspect", "unittest"}
EXPORTS = {
    "typing": {"Type", "TypeVar", "Generic"},
    "pstats": {"SortKey"},
    "tabulate": {"tabulate"},
    "concurrent.futures": {"ThreadPoolExecutor"},
}
DYNAMIC = {
    "globals",
    "locals",
    "vars",
    "getattr",
    "setattr",
    "delattr",
    "dir",
    "__import__",
    "eval",
    "exec",
    "compile",
    "open",
    "breakpoint",
    "help",
    "inspect",
    "pickle",
    "unittest",
    "traceback",
    "input",
    "type",
}
ATTRS = {
    "wraps",
    "sleep",
    "submit",
    "perf_counter",
    "print_exc",
    "assertEqual",
    "assertTrue",
    "assertFalse",
    "assertGreaterEqual",
    "assertLess",
    "assertRaises",
    "TestCase",
}


def compatible_header(fn):
    args = [*fn.args.args, *fn.args.kwonlyargs, *fn.args.posonlyargs, fn.args.vararg, fn.args.kwarg]
    check(
        not any(x.annotation for x in args if x)
        and not (fn.returns or fn.type_params or fn.decorator_list),
        "Active function header",
    )
    for d in (*fn.args.defaults, *fn.args.kw_defaults):
        check(
            d is None or isinstance(d, ast.Constant) or ast.unparse(d) == "time.perf_counter",
            "Unverified default",
        )


def inert(v):
    return isinstance(v, ast.Constant) or isinstance(v, ast.Dict) and not v.keys


def declarations(tree):
    defined = {}
    classes = {"object"}
    for stmt in body(tree):
        keys = []
        if isinstance(stmt, ast.Import):
            for a in stmt.names:
                check(not a.asname and a.name in MODULES, "Unresolved imported module")
                keys.append(a.name)
        elif isinstance(stmt, ast.ImportFrom):
            for a in stmt.names:
                check(
                    not stmt.level and not a.asname and a.name in EXPORTS.get(stmt.module, set()),
                    "Unverified external import",
                )
                keys.append(a.name)
        elif isinstance(stmt, ast.FunctionDef):
            compatible_header(stmt)
            keys = [stmt.name]
        elif isinstance(stmt, ast.ClassDef):
            check(
                not (stmt.keywords or stmt.decorator_list or stmt.type_params)
                and len(stmt.bases) <= 1,
                "Class hook",
            )
            if stmt.bases:
                base = stmt.bases[0]
                generic = (
                    ast.unparse(base) == "Generic[T]"
                    and isinstance(defined.get("Generic"), ast.ImportFrom)
                    and defined["Generic"].module == "typing"
                    and "T" in defined
                    and isinstance(defined["T"], ast.Assign)
                    and ast.unparse(defined["T"].value) == "TypeVar('T')"
                )
                check(
                    generic or isinstance(base, ast.Name) and base.id in classes,
                    "Competing base class",
                )
            for x in body(stmt):
                if isinstance(x, ast.FunctionDef):
                    compatible_header(x)
                    check(
                        x.name
                        not in (
                            "__init_subclass__",
                            "__class_getitem__",
                            "__classcell__",
                            "__slots__",
                            "__set_name__",
                        ),
                        "Class construction",
                    )
                elif not isinstance(x, ast.Pass):
                    check(
                        isinstance(x, ast.Assign)
                        and not name(only(x.targets)).startswith("__")
                        and inert(x.value),
                        "Class side effect",
                    )
            keys = [stmt.name]
            classes.add(stmt.name)
        elif isinstance(stmt, ast.Assign):
            key = name(only(stmt.targets))
            init = ast.unparse(stmt.value)
            check(
                inert(stmt.value)
                or init == "TypeVar('T')"
                and isinstance(defined.get("TypeVar"), ast.ImportFrom)
                or init == "ThreadPoolExecutor()"
                and isinstance(defined.get("ThreadPoolExecutor"), ast.ImportFrom),
                "Active initializer",
            )
            keys = [key]
        else:
            check(False, "Executable package initializer")
        for key in keys:
            check(
                key not in defined
                and key != "object"
                and (key != "time" or isinstance(stmt, ast.Import))
                and not key.startswith(("__", "pytest_")),
                "Namespace collision",
            )
            defined[key] = stmt
    return defined


def boundary(rev, p, key):
    # Parent package is restricted to a direct sequence of wildcard imports.
    exports = {}
    paths = set()
    for stmt in body(rev.tree(p)):
        check(
            isinstance(stmt, ast.ImportFrom)
            and not stmt.level
            and only(stmt.names).name == "*"
            and stmt.module.startswith(key + ".")
            and stmt.module.count(".") == 1,
            "Active package facade",
        )
        source = stmt.module.replace(".", "/") + ".py"
        check(source not in paths, "Duplicate re-export")
        paths.add(source)
        for k, v in declarations(rev.tree(source)).items():
            if not k.startswith("_"):
                exports.setdefault(k, []).append((source, v))
    return exports, paths


def inspect_calls(tree, *, test):
    for n in ast.walk(tree):
        if isinstance(n, ast.Name):
            check(
                not n.id.startswith(("__", "pytest_"))
                and n.id not in DYNAMIC - {"traceback", "unittest", "type"},
                "Reflective dependency",
            )
        if isinstance(n, ast.Attribute):
            check(
                isinstance(n.ctx, ast.Load)
                and (
                    n.attr in ATTRS
                    or test
                    and n.attr.isupper()
                    and not n.attr.startswith("_")
                    and isinstance(n.value, ast.Name)
                    and n.value.id == "self"
                ),
                "Competing receiver",
            )
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "type":
            check(len(n.args) == 1 and not n.keywords, "Dynamic construction")
        if isinstance(
            n,
            (
                ast.Global,
                ast.Nonlocal,
                ast.AsyncFunctionDef,
                ast.Lambda,
                ast.With,
                ast.Match,
                ast.Delete,
            ),
        ):
            check(False, "Dynamic control or state")
        if isinstance(n, ast.Subscript) and not isinstance(n.ctx, ast.Load):
            check(test, "Nonlocal write")
            local_increment(tree, n)


def side(rev, sid, target, leaf):
    path = sid.partition("::")[0]
    changed = target.partition("::")[0]
    package, filename = changed.split("/")
    init = package + "/__init__.py"
    check(
        package.isidentifier() and package not in MODULES | {p.partition(".")[0] for p in EXPORTS},
        "Shadowed package",
    )
    config = {k: v for k, v in rev.extra.items() if PurePosixPath(k).name in ORDER}
    _inventory(rev.files, config, rev.receipt)
    for k, v in config.items():
        check(k == "pyproject.toml" and len(v) < 16384, "Unverified collection options")
        project = tomllib.loads(v)
        check(
            project.keys() <= {"tool", "build-system"}
            and project.get("tool", {}).keys() <= {"poetry"}
            and "plugins" not in project.get("tool", {}).get("poetry", {}),
            "Unknown runner activation",
        )
    for p in sorted(rev.files):
        parts = PurePosixPath(p).parts
        check(
            len(parts) == 2
            and (parts[0] == package or parts[0] == path.partition("/")[0])
            and parts[-1] != "conftest.py",
            "Unclosed package layout",
        )
        if parts[0] != package:
            check(
                parts[0] not in MODULES | {p.partition(".")[0] for p in EXPORTS} | {"pytest"},
                "Import shadow",
            )
    parent = path.partition("/")[0]
    check(
        parent != package and not rev.tree(parent + "/__init__.py").body,
        "Test package initialization",
    )
    exports, paths = boundary(rev, init, package)
    check(
        changed in paths
        and paths | {init} == {p for p in rev.files if p.startswith(package + "/")},
        "Missing sibling",
    )
    tree = rev.tree(path)
    dependencies = {}
    imports = []
    seen = set()
    for stmt in body(tree):
        if isinstance(stmt, ast.Import):
            check(
                all(a.name in {"time", "unittest"} and not a.asname for a in stmt.names),
                "External test dependency",
            )
            keys = [a.name for a in stmt.names]
        elif isinstance(stmt, ast.ImportFrom):
            check(not stmt.level and stmt.module == package, "Independent test dependency")
            keys = []
            for alias in stmt.names:
                origin, definition = only(exports[alias.name])
                check(
                    origin != changed and isinstance(definition, ast.FunctionDef),
                    "Competing provider or edited namespace",
                )
                keys.append(alias.asname or alias.name)
                dependencies[origin] = definition
            imports.append(stmt)
        else:
            check(
                isinstance(stmt, ast.ClassDef)
                and ast.unparse(only(stmt.bases)) == "unittest.TestCase"
                and "unittest" in seen
                and not (stmt.decorator_list or stmt.keywords or stmt.type_params),
                "Shared registration",
            )
            keys = [stmt.name]
            for fn in body(stmt):
                if isinstance(fn, ast.Assign):
                    check(name(only(fn.targets)).isupper() and inert(fn.value), "Test class state")
                    continue
                check(
                    isinstance(fn, ast.FunctionDef)
                    and fn.name.startswith("test")
                    and [a.arg for a in fn.args.args] == ["self"]
                    and not fn.args.kwonlyargs,
                    "Setup, fixture or helper",
                )
                compatible_header(fn)
                check(
                    not any(
                        isinstance(v, (ast.Import, ast.ImportFrom, ast.ClassDef))
                        for v in ast.walk(fn)
                    ),
                    "Deferred import",
                )
        for k in keys:
            check(k not in seen and not k.startswith(("__", "pytest_")), "Overlapping test names")
            seen.add(k)
    check(dependencies and len(dependencies) <= 8, "No independent exports")
    inspect_calls(tree, test=True)
    steps = [
        event(
            "test",
            sid,
            rev.node(sid),
            "Isolated synchronous TestCase method with no setup overrides.",
        )
    ]
    for stmt in imports:
        steps.append(
            event(
                "import",
                module(path),
                stmt,
                "Only named functions from independent package siblings.",
            )
        )
    for p in sorted(dependencies):
        provider = rev.tree(p)
        check(
            not any(
                isinstance(n, ast.ClassDef)
                or isinstance(n, (ast.Import, ast.ImportFrom))
                and n not in provider.body
                for n in ast.walk(provider)
            ),
            "Deferred binding in sibling",
        )
        inspect_calls(provider, test=False)
        fn = dependencies[p]
        steps.append(
            event(
                "binding",
                p + "::" + fn.name,
                fn,
                "Entire provider inspected, with no import back to the changed namespace.",
            )
        )
    outer = target.rpartition(".")[0]
    steps.append(
        event(
            "bypass",
            outer,
            rev.node(outer),
            "Import binds this outer function without invoking it. No exported path "
            "into this provider.",
        )
    )
    steps.append(
        event(
            "operation", target, leaf, "This edited expression is inside the unentered nested body."
        )
    )
    return steps


def prove(ctx: Context, sid, target):
    try:
        p, _, qual = target.partition("::")
        check(qual.count(".") == 1 and p.count("/") == 1, "Not a nested package function")
        check(
            ctx.base.files.keys() == ctx.head.files.keys()
            and [k for k in sorted(ctx.base.files) if ctx.base.files[k] != ctx.head.files[k]]
            == [p],
            "Independent source change",
        )
        import copy

        leaves = {}
        skeleton = []
        for key, rev in (("base", ctx.base), ("head", ctx.head)):
            outer = rev.node(target.rpartition(".")[0])
            fn = rev.node(target)
            check(
                isinstance(outer, ast.FunctionDef) and isinstance(fn, ast.FunctionDef),
                "Unverified enclosure",
            )
            check(not fn.decorator_list, "Nested decorator")
            skeleton.append(copy.deepcopy(rev.tree(p)))
            other = only(
                x
                for x in ast.walk(skeleton[-1])
                if isinstance(x, ast.FunctionDef) and x.name == fn.name and x.lineno == fn.lineno
            )
            leaves[key] = other.body
            other.body = []
        check(ast.dump(skeleton[0]) == ast.dump(skeleton[1]), "Changes outside the nested body")
        a, b = leaves.values()
        i = only(i for i, (x, y) in enumerate(zip(a, b, strict=True)) if ast.dump(x) != ast.dump(y))
        values = []
        for x in (a[i], b[i]):
            check(isinstance(x, (ast.Assign, ast.Return)), "Unsupported nested statement")
            values.append(x.value)
        check(ast.dump(values[0]) != ast.dump(values[1]), "Missing expression")
        return bilateral(
            ctx,
            sid,
            target,
            "isolation",
            "Closed sibling exports. No invocation of the edited provider.",
            lambda rev: side(rev, sid, target, values[int(rev is ctx.head)]),
            bypass=True,
        )
    except DECLINE as e:
        return unknown("isolation", e)


def local_increment(tree, node):
    """One nonescaping nested counter helper. No writes through attributes or arbitrary keys."""
    check(ast.unparse(node.slice) == "0", "Nonliteral mutation")
    inner = only(
        (f, child)
        for cls in body(tree)
        if isinstance(cls, ast.ClassDef)
        for f in body(cls)
        if isinstance(f, ast.FunctionDef)
        for child in body(f)
        if isinstance(child, ast.FunctionDef) and any(n is node for n in ast.walk(child))
    )
    parent, fn = inner
    param = name(node.value)
    check(
        ast.unparse(fn.args) == param
        and ast.unparse(only(body(fn))) == param + "[0] += 1"
        and not fn.returns
        and not fn.type_params,
        "Unproven counter operation",
    )
    refs = [n for n in ast.walk(parent) if isinstance(n, ast.Name) and n.id == fn.name]
    ref = only(refs)
    use = only(
        n.value
        for n in parent.body
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and n.value.func is ref
    )
    local = name(only(use.args))
    writes = only(
        n
        for n in ast.walk(parent)
        if isinstance(n, ast.Name) and n.id == local and isinstance(n.ctx, ast.Store)
    )
    previous = only(n for n in body(parent) if isinstance(n, ast.Assign) and n.targets == [writes])
    check(
        not use.keywords
        and previous.lineno < fn.lineno < use.lineno
        and ast.unparse(previous.value) == "[0]",
        "External mutation",
    )

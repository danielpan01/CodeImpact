"""Closed import and header prerequisites for the decorator slice.

Synchronous focused collection in a clean process. Model creation and
registration by third-party libraries remain explicit external hypotheses.
This module recognizes syntax only and never imports any candidate module.
"""

import ast
from pathlib import PurePosixPath

from scripts.atlas_core import body, check, name, only
from scripts.horizon_scope import block

LIBRARIES = {
    "functools": {"wraps"},
    "collections": {"deque", "defaultdict"},
    "contextlib": {"contextmanager"},
    "typing": {
        "TypeVar",
        "Generic",
        "ParamSpec",
        "TypeAlias",
        "Union",
        "List",
        "Optional",
        "Awaitable",
        "Callable",
    },
    "unittest.mock": {"Mock"},
    "mock": {"Mock"},
    "abc": {"abstractmethod", "ABC"},
    "pydantic": {"BaseModel", "ConfigDict"},
}
BARE = {"pytest", "asyncio"}
PRIMITIVES = {"str", "bool", "object", "bytes", "int"}
GENERIC = {"Callable", "Generic", "Optional", "Union", "List", "deque", "Awaitable"}


def annotation(node, env, depth=0):
    check(depth < 7, "Nested annotation")
    if node is None or isinstance(node, ast.Constant) and node.value is None:
        return
    if isinstance(node, ast.Name):
        check(node.id in env | PRIMITIVES, "Unresolved header")
        return
    check(isinstance(node, ast.Subscript) and name(node.value) in GENERIC & env, "Dynamic header")
    key = node.value.id
    items = node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]
    if key == "Callable":
        args, result = items
        check(isinstance(args, ast.List) and len(args.elts) <= 4, "Unsupported callable signature")
        items = [*args.elts, result]
    else:
        check(
            1 <= len(items) <= 4 if key in {"Generic", "Union"} else len(items) == 1,
            "Invalid subscript",
        )
    for item in items:
        annotation(item, env, depth + 1)


def klass(cls, env, model):
    check(not cls.keywords and not cls.type_params and not cls.decorator_list, "Active class")
    for base in cls.bases:
        annotation(base, env)
    for n in body(cls):
        if model and isinstance(n, ast.AnnAssign):
            annotation(n.annotation, env)
            check(
                isinstance(n.target, ast.Name)
                and (
                    not n.value
                    or isinstance(n.value, ast.Constant)
                    or ast.unparse(n.value) == "deque()"
                    and "deque" in env
                ),
                "Model initializer",
            )
        elif model and isinstance(n, ast.Assign):
            check(
                ast.unparse(n.value) == "ConfigDict(arbitrary_types_allowed=True)"
                and "ConfigDict" in env
                and name(only(n.targets)) == "model_config",
                "Model settings",
            )
        else:
            check(
                isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.type_params,
                "Unsupported class state",
            )
            for d in n.decorator_list:
                check(name(d) in env & {"contextmanager", "abstractmethod"}, "Dynamic method")
            for arg in ast.walk(n.args):
                if isinstance(arg, ast.arg):
                    annotation(arg.annotation, env)
            annotation(n.returns, env)
            for d in [*n.args.defaults, *n.args.kw_defaults]:
                check(
                    d is None
                    or isinstance(d, ast.Constant)
                    or isinstance(d, ast.Tuple)
                    and not d.elts
                    or isinstance(d, ast.Name)
                    and d.id in env
                    and d.id == "Scope",
                    "Method default",
                )


def activation(rev, sid, target, model):
    path = sid.partition("::")[0]
    target_path = target.partition("::")[0]
    root = target_path.partition("/")[0].removesuffix(".py")
    complete = {}
    visiting = set()
    standard = BARE | {m.partition(".")[0] for m in LIBRARIES}
    for p in rev.files:
        top = p.removeprefix("src/").partition("/")[0].removesuffix(".py")
        check(top not in standard and not p.endswith("/" + root + ".py"), "Alternate module root")
    for directory in PurePosixPath(path).parents:
        init = str(directory / "__init__.py")
        check(init not in rev.files or not body(rev.tree(init)), "Active test package")

    def load(unit, test=False):
        check(unit not in visiting and len(visiting) < 6, "Cycle or import limit")
        if unit in complete:
            return complete[unit]
        visiting.add(unit)
        tree = rev.tree(unit)
        block(tree)
        env = set()
        for n in body(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name == root and test:
                        load(target_path if target_path == root + ".py" else root + "/__init__.py")
                    else:
                        check(a.name in BARE and not a.asname, "Unresolved module import")
                    enter(env, a.asname or a.name)
            elif isinstance(n, ast.ImportFrom):
                check(n.module and n.level <= 1, "Unsupported relative import")
                external = not n.level and n.module in LIBRARIES
                if external:
                    available = LIBRARIES[n.module]
                else:
                    module = (root + "." if n.level else "") + n.module
                    check(
                        (test and not n.level and module == root)
                        or (not test and "/" in unit and module.startswith(root + ".")),
                        "Unknown dependency",
                    )
                    filename = module.replace(".", "/")
                    local = only(
                        p for p in (filename + ".py", filename + "/__init__.py") if p in rev.files
                    )
                    available = load(local)
                for a in n.names:
                    check(
                        a.name in available and (not a.asname or test and not external),
                        "Missing export",
                    )
                    enter(env, a.asname or a.name)
            elif test:
                check(
                    isinstance(n, ast.FunctionDef) and (not n.decorator_list or "pytest" in env),
                    "Test decorator prerequisite",
                )
                enter(env, n.name)
            elif isinstance(n, ast.ClassDef):
                klass(n, env, model)
                enter(env, n.name)
            elif isinstance(n, ast.AnnAssign) and model:
                check(
                    name(n.annotation) == "TypeAlias" and "TypeAlias" in env, "Unknown alias kind"
                )
                key = name(n.target)
                if isinstance(n.value, ast.Call):
                    call = n.value
                    check(
                        name(call.func) == "ParamSpec"
                        and "ParamSpec" in env
                        and isinstance(only(call.args), ast.Constant)
                        and call.args[0].value == key
                        and only(call.keywords).arg == "bound"
                        and name(call.keywords[0].value) in env,
                        "Unresolved parameter specification",
                    )
                else:
                    annotation(n.value, env)
                enter(env, key)
            else:
                check(isinstance(n, ast.Assign) and isinstance(n.value, ast.Call), "Active startup")
                ctor = name(n.value.func)
                k = name(only(n.targets))
                check(
                    ctor in env
                    and (
                        (
                            unit.endswith("/__init__.py")
                            and not n.value.args
                            and not n.value.keywords
                        )
                        or (
                            model
                            and ctor == "TypeVar"
                            and isinstance(only(n.value.args), ast.Constant)
                            and n.value.args[0].value == k
                            and not n.value.keywords
                        )
                        or (not model and ast.unparse(n.value) == "Scope(value=None)")
                    ),
                    "Constructor prerequisite",
                )
                enter(env, k)
        visiting.remove(unit)
        complete[unit] = env
        return env

    for p in sorted(rev.files):
        if p.endswith("conftest.py"):
            load(p, True)
    load(path, True)
    check(target_path in complete, "Unloaded receiver")


def enter(env, key):
    check(
        key not in env | PRIMITIVES and key.isidentifier() and not key.startswith("__"),
        "Competing import or declaration",
    )
    env.add(key)

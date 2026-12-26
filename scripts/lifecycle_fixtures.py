"""Resolve request order separately from consumption. No plugin import or loading."""

import ast
from dataclasses import dataclass
from pathlib import PurePosixPath

from scripts.argument_syntax import DECLINE, one
from scripts.lifecycle_headers import ready
from scripts.lifecycle_ir import FUNCTION, LIMITS, Value, valid_name
from scripts.scope_companion import check


@dataclass(frozen=True)
class Provider:
    symbol: str
    auto: bool
    asynchronous: bool


def string(n):
    check(isinstance(n, ast.Constant) and valid_name(n.value), "Computed fixture name")
    return n.value


def decorator(rev, p, node):
    return rev.ref(p, node.func if isinstance(node, ast.Call) else node)


def provider(rev, p, fn, alias):
    fixture = None
    for d in fn.decorator_list:
        try:
            key = decorator(rev, p, d).key
        except DECLINE:
            key = None
        if key in {"pytest.fixture", "pytest_asyncio.fixture"}:
            fixture = (key, d)
    if not fixture:
        return None
    key, d = fixture
    check(len(fn.decorator_list) == 1, "Wrapped fixture")
    kwargs = {}
    if isinstance(d, ast.Call):
        kwargs = {a.arg: a.value for a in d.keywords}
        check(
            not d.args
            and len(kwargs) == len(d.keywords)
            and kwargs.keys() <= {"name", "autouse", "scope"},
            "Parametrized or computed fixture",
        )
    if "scope" in kwargs:
        scope = kwargs["scope"]
        check(isinstance(scope, ast.Constant) and scope.value == "function", "Shared fixture state")
    name = string(kwargs["name"]) if "name" in kwargs else alias
    auto = kwargs.get("autouse", ast.Constant(value=False))
    check(isinstance(auto, ast.Constant) and type(auto.value) is bool, "Computed activation")
    check(
        not isinstance(fn, ast.AsyncFunctionDef) or key == "pytest_asyncio.fixture",
        "Async fixture scheduling",
    )
    return name, Provider(p + "::" + fn.name, auto.value, isinstance(fn, ast.AsyncFunctionDef))


def visibility(rev, path):
    modules = [path] + [
        str(d / "conftest.py")
        for d in PurePosixPath(path).parents
        if str(d / "conftest.py") in rev.files
    ]
    seen = set()
    visible = {}
    for p in modules:
        check(p not in seen and len(seen) < 16, "Plugin ambiguity or limit")
        seen.add(p)
        ready(rev, p)
        names = rev.names(p)
        check(
            not names.wildcard
            and not any(
                k.startswith(("setup_", "teardown_", "pytest_"))
                and k != "pytest_plugins"
                or k in {"pytestmark", "setUpModule", "tearDownModule"}
                for k in names.counts
            ),
            "External registration",
        )
        for n in rev.tree(p).body:
            if isinstance(n, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "pytest_plugins" for t in n.targets
            ):
                check(len(n.targets) == names.counts["pytest_plugins"] == 1, "Plugin rebinding")
                for el in n.value.elts if isinstance(n.value, (ast.Tuple, ast.List)) else [n.value]:
                    check(
                        isinstance(el, ast.Constant) and el.value in rev.modules,
                        "Unresolved plugin",
                    )
                    modules.append(rev.modules[el.value])
            candidates = []
            if isinstance(n, FUNCTION):
                candidates.append((p, n, n.name))
            elif isinstance(n, ast.ImportFrom):
                for a in n.names:
                    local = a.asname or a.name
                    try:
                        val = rev.resolve(p, local).value
                    except DECLINE:
                        continue
                    if val.kind == "function":
                        candidates.append((val.key.split("::")[0], rev.definition(val.key), local))
            for origin, fn, alias in candidates:
                f = provider(rev, origin, fn, alias)
                if not f and origin == p and fn.decorator_list:
                    check(
                        all(
                            decorator(rev, p, d).key.startswith("pytest.mark.")
                            for d in fn.decorator_list
                        ),
                        "Unsupported registration",
                    )
                if f:
                    key, bind = f
                    check(
                        key not in visible and names.counts[alias] == 1,
                        "Override or fixture shadowing",
                    )
                    visible[key] = bind
        if names.counts["pytest_plugins"]:
            one(
                n
                for n in rev.tree(p).body
                if isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id == "pytest_plugins"
            )
    return visible


def arguments(fn):
    args = fn.args
    check(
        not (
            args.posonlyargs or args.vararg or args.kwarg or args.defaults or any(args.kw_defaults)
        ),
        "Ambiguous fixture signature",
    )
    return [a.arg for a in args.args + args.kwonlyargs]


def requests(rev, sid):
    path = sid.partition("::")[0]
    fn = rev.definition(sid)
    needed = []
    async_mark = False
    for d in fn.decorator_list:
        mark = decorator(rev, path, d)
        if mark == Value("external", "pytest.mark.asyncio") and not isinstance(d, ast.Call):
            async_mark = True
        else:
            check(
                mark == Value("external", "pytest.mark.usefixtures")
                and isinstance(d, ast.Call)
                and not d.keywords,
                "Unverified test mark",
            )
            needed.extend(map(string, d.args))
    check(async_mark == isinstance(fn, ast.AsyncFunctionDef), "Unverified async execution")
    visible = visibility(rev, path)
    needed = [k for k, v in visible.items() if v.auto] + needed + arguments(fn)
    plan = {}

    def visit(name, trail):
        check(name not in trail and len(trail) < LIMITS["fixtures"], "Fixture cycle or depth")
        if name in plan:
            return
        check(name in visible, "Unavailable fixture " + name)
        definition = visible[name]
        for dep in arguments(rev.definition(definition.symbol)):
            if dep != "request":
                visit(dep, (*trail, name))
        check(len(plan) < LIMITS["fixtures"], "Fixture budget")
        plan[name] = definition

    for name in needed:
        visit(name, ())
    return plan

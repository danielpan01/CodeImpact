"""Extra preconditions under a named asynchronous driver. Never import the driver."""

import ast
import tomllib
from dataclasses import dataclass

from codeimpact.partial_bindings import audit
from scripts import http_setup as setup
from scripts.http_setup import Fact, Work, contracts, loc, one, require


@dataclass(frozen=True)
class Scenario:
    http: str
    signal: str
    frozen: str
    fixture: str
    pure_python: bool = True


# The inherited study explicitly fixes the aiohttp version outside the
# unpinned project. No inference about any user's installed version.
AUDITED = Scenario("3.9.5", "1.3.1", "1.4.1", "1.0.5")
DEPENDENCIES = {
    "aiohttp",
    "pytest",
    "random",
    "logging",
    "pytest_aiohttp",
    "aiosignal",
    "frozenlist",
}
MEMBERS = {"TraceConfig", "BasicAuth"}


def bindings(tree, fn):
    imports = {}
    scope = audit(fn.body, local=True)
    for s in tree.body:
        if not isinstance(s, ast.ImportFrom) or s.module != "aiohttp" or s.level:
            continue
        for alias in s.names:
            if alias.name in MEMBERS:
                name = alias.asname or alias.name
                origin = contracts.imported(tree.body, name, "aiohttp", alias.name)
                require(not scope.counts[name] and name not in scope.blocked)
                require(all(a.arg != name for a in ast.walk(fn.args) if isinstance(a, ast.arg)))
                imports[name] = (alias.name, origin)
    require(imports)
    return imports


def environment(snapshot, driver):
    require(set(driver) == {"pyproject.toml", "requirements.txt", "requirements_ci.txt"})
    require(all(type(v) is str and len(v) <= 32768 for v in driver.values()))
    contracts.fixture_driver(driver)
    require(
        tomllib.loads(driver["pyproject.toml"])["tool"]["pytest"]
        == {"ini_options": {"asyncio_mode": "auto"}}
    )
    dependencies = [
        r.split("#", 1)[0].strip().lower().replace("_", "-")
        for file in ("requirements.txt", "requirements_ci.txt")
        for r in driver[file].splitlines()
    ]
    require(
        sorted(x for x in dependencies if x.startswith("pytest"))
        == ["pytest-aiohttp==1.0.5", "pytest==7.4.4"]
    )
    require(
        all(
            not r
            or r
            in {
                "pytest-aiohttp==1.0.5",
                "pytest==7.4.4",
                "aiohttp",
                "yarl",
                "aiosignal==1.3.1",
                "frozenlist==1.4.1",
            }
            or r.startswith(("mypy==", "ruff=="))
            for r in dependencies
        )
    )
    remaining = 30000
    require(len(snapshot.files) <= setup.SOURCES)
    require(sum(map(len, snapshot.files.values())) <= setup.MAX_CHARS)
    for path in sorted(snapshot.files):
        require(not path.endswith("conftest.py"))
        require(DEPENDENCIES.isdisjoint(path.removesuffix(".py").split("/")))
        for n in ast.walk(ast.parse(snapshot.files[path])):
            remaining -= 1
            require(remaining >= 0)
            if isinstance(n, ast.Name):
                require(
                    n.id
                    not in {
                        "setattr",
                        "delattr",
                        "exec",
                        "eval",
                        "globals",
                        "locals",
                        "vars",
                        "__import__",
                    }
                )
            if isinstance(n, ast.Attribute):
                require(n.attr not in {"__dict__", "patch", "modules", "__setattr__"})
                if not isinstance(n.ctx, ast.Load):
                    require(
                        n.attr
                        not in MEMBERS | {"append", "on_request_start", "__new__", "__init__"}
                    )
            if isinstance(n, (ast.Global, ast.Nonlocal)):
                require(MEMBERS.isdisjoint(n.names))


class Prerequisite(setup.Query):
    """Two known pure constructions and one registration. Delegate all later work."""

    def begin(self, tree, fn):
        self.imports = bindings(tree, fn)
        self.prerequisite = None
        self.registered = False
        self.callbacks = {n.name: n for n in fn.body if isinstance(n, ast.AsyncFunctionDef)}

    def evaluate(self, path, node, env, depth):
        if isinstance(node, ast.Call) and len(self.route) == 1:
            if isinstance(node.func, ast.Name) and node.func.id in self.imports:
                name, pos = self.imports[node.func.id]
                self.work.use(depth)
                require(self.prerequisite is None and node.func.id not in env)
                require(not node.keywords)
                self.prerequisite = name
                self.contracts.add("aiohttp 3.9.5")
                if name == "BasicAuth":
                    require(1 <= len(node.args) <= 2)
                    require(
                        all(
                            isinstance(x, ast.Constant)
                            and type(x.value) is str
                            and len(x.value) <= 256
                            and x.value.isascii()
                            for x in node.args
                        )
                    )
                    require(":" not in node.args[0].value)
                else:
                    require(not node.args)
                return Fact("external", name).at(loc(path, pos), loc(path, node))
            if isinstance(node.func, ast.Attribute) and node.func.attr == "append":
                self.work.use(depth)
                signal = node.func.value
                require(isinstance(signal, ast.Attribute) and signal.attr == "on_request_start")
                require(isinstance(signal.value, ast.Name))
                ref = env[signal.value.id]
                require(
                    ref.kind == "external" and ref.value == "TraceConfig" and not self.registered
                )
                arg = one(node.args)
                require(not node.keywords and isinstance(arg, ast.Name))
                require(env[arg.id].kind == "callable" and arg.id in self.callbacks)
                callback = self.callbacks[arg.id]
                require(not callback.decorator_list and len(callback.args.args) == 3)
                self.registered = True
                self.contracts.update({"aiosignal 1.3.1", "frozenlist 1.4.1"})
                return Fact("literal", None).at(loc(path, node), *ref.sites, loc(path, callback))
        return super().evaluate(path, node, env, depth)


def trace(snapshot, driver, sid, target):
    path, name = sid.split("::")
    parse = setup.parser(snapshot)
    environment(snapshot, driver)
    tree = parse(path)
    counts = audit(tree.body).counts
    require(
        counts[name] == 1
        and not any(
            counts[k]
            for k in (
                "pytestmark",
                "pytest_plugins",
                "setup_function",
                "setup_module",
                "aiohttp_client_cls",
            )
        )
    )
    fn = one(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == name)
    require(not fn.decorator_list)
    work = Work()
    row = one(contracts.rows(fn, tree, path, driver, work))
    query = Prerequisite(snapshot.files, parse, sid, target, driver, work)
    query.begin(tree, fn)
    query.contracts.add("pytest auto")
    try:
        query.walk(path, fn, row)
    except setup.Reached as hit:
        require(query.prerequisite and (query.prerequisite != "TraceConfig" or query.registered))
        r = hit.row
        return r | dict(
            prerequisite=query.prerequisite,
            registered=query.registered,
            invoked=False,
            sites=r["provenance"] + list(r["operations"].values()) + [h["call"] for h in r["hops"]],
        )
    raise setup.Unsupported


def prove(pair, metadata, sid, target, *, scenario):
    if scenario != AUDITED or pair.base.files.keys() != pair.head.files.keys():
        return {}
    try:
        a, b = (trace(getattr(pair, k), metadata[k], sid, target) for k in ("base", "head"))
        require(a["path"] == b["path"] and a["field"] == b["field"])
        require(a["prerequisite"] == b["prerequisite"])
        require("assign" in a["operations"] and "normalize" in b["operations"])
        return dict(before=a, after=b)
    except setup.ERRORS:
        return {}

"""Conditional setup contracts for CPython 3.10, pytest-aiohttp 1.0.5 and aiohttp 3.9.5."""

import ast
import re
import tomllib

from codeimpact.arguments import binding
from codeimpact.partial_bindings import audit, dotted
from scripts.http_flow import ITEMS, Fact, loc, read
from scripts.postponed_imports import require
from scripts.transfer_setup import one


def imported(body, name, package, member=None):
    scope = audit(body)
    require(not scope.wildcard and scope.counts[name] == 1 and name not in scope.blocked)
    return one(
        n
        for n in body
        if isinstance(n, ast.Import if not member else ast.ImportFrom)
        and (not member or n.module == package and not n.level)
        for a in n.names
        if a.name == (member or package) and (a.asname or a.name) == name
    )


def fixture_driver(metadata):
    config = tomllib.loads(metadata.get("pyproject.toml", ""))
    require(config["tool"]["pytest"]["ini_options"]["asyncio_mode"] == "auto")
    requirements = metadata.get("requirements_ci.txt", "").splitlines()
    require(
        [r.strip() for r in requirements if r.strip().startswith("pytest-aiohttp")]
        == ["pytest-aiohttp==1.0.5"]
    )
    # The project declares the dependency but not its exact installed version.
    # This proof is conditional on the external scenario, never on a live server.
    deps = metadata.get("requirements.txt", "").splitlines()
    require([r.strip() for r in deps if r.strip().startswith("aiohttp")] == ["aiohttp"])


def rows(fn, tree, path, metadata, work):
    args = fn.args
    require(not (args.posonlyargs or args.kwonlyargs or args.defaults or args.kwarg or args.vararg))
    names = [p.arg for p in args.args]
    data = [{}]
    if fn.decorator_list:
        dec = one(fn.decorator_list)
        imported(tree.body, "pytest", "pytest")
        require(
            isinstance(dec, ast.Call)
            and dotted(dec.func) == "pytest.mark.parametrize"
            and not dec.keywords
            and len(dec.args) == 2
        )
        keys, items = dec.args
        require(isinstance(items, (ast.List, ast.Tuple)) and 0 < len(items.elts) <= ITEMS)
        multiple = isinstance(keys, (ast.Tuple, ast.List))
        keys = keys.elts if multiple else [keys]
        require(all(isinstance(x, ast.Constant) and type(x.value) is str for x in keys))
        columns = [x.value for x in keys]
        require(len(set(columns)) == len(columns) <= ITEMS and set(columns) <= set(names))
        names = [s for s in names if s not in columns]
        data = []
        for value in items.elts:
            if multiple:
                require(isinstance(value, (ast.Tuple, ast.List)))
            values = value.elts if multiple else [value]
            data.append({k: read(v, {}, path, work) for k, v in zip(columns, values, strict=True)})
    if isinstance(fn, ast.AsyncFunctionDef):
        fixture_driver(metadata)
        require(names == ["aiohttp_client"] and not audit(tree.body).counts[names[0]])
        for row in data:
            row[names[0]] = Fact(
                "fixture", names[0], (loc(path, one(p for p in args.args if p.arg == names[0])),)
            )
    else:
        require(not names)
    return data


def random_fact(expr, tree, env, path, work):
    target = expr if isinstance(expr, ast.Call) else expr.value
    require(isinstance(target, ast.Call) and len(target.args) == 1 and not target.keywords)
    require("random" not in env)
    origin = imported(tree.body, "random", "random")
    seed = read(target.args[0], env, path, work)
    require(seed.kind == "literal" and type(seed.value) is int)
    sites = (loc(path, origin), loc(path, expr), *seed.sites)
    if isinstance(expr, ast.Attribute):
        require(expr.attr == "random" and dotted(target.func) == "random.Random")
        return Fact("callable", "random.Random.random").at(*sites)
    require(dotted(target.func) == "random.seed")
    return Fact("literal", None).at(*sites)


def plain_members(cls):
    require(not cls.bases and not cls.keywords and not cls.decorator_list and not cls.type_params)
    functions = {}
    for n in cls.body:
        require(
            isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            and n.name not in functions
            and (
                not n.name.startswith("__")
                or n.name
                in {"__init__", "__del__", "__aenter__", "__aexit__", "__enter__", "__exit__"}
            )
            and (not n.decorator_list or [dotted(d) for d in n.decorator_list] == ["property"])
        )
        functions[n.name] = n
    return functions


def application(tree, cls, path, work):
    """Check a newly owned application, each route registration and the property load."""
    imported(tree.body, "web", "aiohttp", "web")
    scope = audit(tree.body)
    require(not scope.counts["property"] and not scope.counts["__getattr__"])
    require(
        all(isinstance(n, (ast.ImportFrom, ast.ClassDef)) for n in tree.body)
        and sum(isinstance(n, ast.ClassDef) for n in tree.body) == 1
    )
    methods = plain_members(cls)
    require("__del__" not in methods and not methods.keys() & {"property", "web"})
    init = methods["__init__"]
    require(
        isinstance(init, ast.FunctionDef)
        and ast.unparse(init.args) == "self"
        and not init.decorator_list
        and 2 <= len(init.body) <= ITEMS
    )
    local = None
    owned = set()
    routes = set()
    sites = []
    for n in init.body:
        work.step()
        sites.append(loc(path, n))
        if item := binding(n):
            name, v = item
            require(
                not local and name not in {"self", "web"} and ast.unparse(v) == "web.Application()"
            )
            local = name
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
            call = n.value
            require(
                local
                and isinstance(call.func, ast.Attribute)
                and dotted(call.func.value) == local + ".router"
                and not call.keywords
            )
            verb = call.func.attr
            require(
                verb
                in {
                    "add_get",
                    "add_post",
                    "add_put",
                    "add_patch",
                    "add_head",
                    "add_delete",
                    "add_options",
                }
            )
            url, handler = call.args
            require(
                isinstance(url, ast.Constant)
                and type(url.value) is str
                and re.fullmatch(r"/[a-zA-Z0-9/_-]*", url.value)
                and isinstance(handler, ast.Attribute)
                and dotted(handler.value) == "self"
            )
            fn = methods[handler.attr]
            require(
                isinstance(fn, ast.AsyncFunctionDef)
                and not fn.decorator_list
                and len(fn.args.args) == 2
                and not fn.args.kwonlyargs
            )
            for method in ["add_head", verb] if verb == "add_get" else [verb]:
                require((method, url.value) not in routes)
                routes.add((method, url.value))
        else:
            require(isinstance(n, ast.Assign) and len(n.targets) == 1)
            field = n.targets[0]
            require(
                isinstance(field, ast.Attribute)
                and dotted(field.value) == "self"
                and not field.attr.startswith("__")
                and field.attr not in methods | dict.fromkeys(owned)
            )
            if isinstance(n.value, ast.Constant):
                continue
            require(local and dotted(n.value) == local)
            owned.add(field.attr)
    require(local and len(owned) == 1)
    getter = one(f for f in methods.values() if f.decorator_list)
    ret = one(getter.body)
    require(
        isinstance(getter, ast.FunctionDef)
        and ast.unparse(getter.args) == "self"
        and isinstance(ret, ast.Return)
        and dotted(ret.value) == "self." + one(owned)
    )
    return Fact("application_owner", getter.name).at(*sites, loc(path, ret))

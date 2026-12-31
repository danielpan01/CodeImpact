"""Reconstruct default registration and fixture supply independently of the projection."""

import ast
import json
import keyword
import re
import tomllib
from pathlib import PurePosixPath

from scripts import reach_check
from scripts.operation_record import digest


def need(ok):
    if not ok:
        raise ValueError("Unsupported activation")


def default_hooks(body, hooks):
    if not hooks:
        return
    need(set(hooks) == {"pytest_addoption", "pytest_configure"})
    fields = {}
    writes = []
    for name, fn in hooks.items():
        need(
            not fn.decorator_list
            and len(fn.args.args) == 1
            and not (
                fn.args.posonlyargs
                or fn.args.kwonlyargs
                or fn.args.vararg
                or fn.args.kwarg
                or fn.args.defaults
            )
        )
        arg = fn.args.args[0].arg
        need(arg == ("parser" if name == "pytest_addoption" else "config"))
        for node in fn.body:
            if isinstance(node, ast.Assign) and name == "pytest_configure":
                (target,) = node.targets
                need(isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name))
                value = node.value
                need(
                    isinstance(value, ast.Attribute) and ast.unparse(value.value) == arg + ".option"
                )
                writes.append((target.value.id, target.attr, value.attr))
                continue
            need(isinstance(node, ast.Expr) and isinstance(node.value, ast.Call))
            call = node.value
            if ast.unparse(call.func) in ("print", "log.debug"):
                need(
                    not call.keywords
                    and len(call.args) == 1
                    and isinstance(call.args[0], (ast.JoinedStr, ast.Constant))
                )
                need(
                    not any(
                        isinstance(v, (ast.Call, ast.NamedExpr, ast.Subscript))
                        for v in ast.walk(call.args[0])
                    )
                )
                continue
            need(name == "pytest_addoption" and ast.unparse(call.func) == arg + ".addoption")
            (option,) = call.args
            need(isinstance(option, ast.Constant) and re.fullmatch("--[a-z-]+", option.value))
            attrs = {
                kw.arg: kw.value.value for kw in call.keywords if isinstance(kw.value, ast.Constant)
            }
            need(
                len(attrs) == len(call.keywords)
                and set(attrs) <= {"help", "action", "dest"}
                and attrs["action"] == "store_true"
            )
            need(not fields)
            fields[attrs["dest"]] = False
    ((owner, attr, key),) = writes
    need(len(fields) == 1 and key in fields)
    (cls,) = [s for s in body if isinstance(s, ast.ClassDef) and s.name == owner]
    (binding,) = [
        s
        for s in cls.body
        if isinstance(s, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == attr for t in s.targets)
    ]
    need(isinstance(binding.value, ast.Constant) and binding.value.value is False)


def startup(tree):
    """Refuse visible effects whose order changes under earlier installation."""
    for stmt in tree.body:
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        if isinstance(stmt, ast.ClassDef):
            need(
                not stmt.keywords
                and all(isinstance(b, (ast.Name, ast.Attribute)) for b in stmt.bases)
            )
            need(all(ast.unparse(d) == "dataclass" for d in stmt.decorator_list))
            continue
        if isinstance(stmt, ast.FunctionDef):
            for d in stmt.decorator_list:
                need(
                    ast.unparse(d) == "pytest.fixture"
                    or isinstance(d, ast.Call)
                    and ast.unparse(d.func) == "pytest.mark.parametrize"
                )
            need(
                all(
                    isinstance(x, ast.Constant)
                    for x in (*stmt.args.defaults, *stmt.args.kw_defaults)
                    if x is not None
                )
            )
            continue
        need(
            isinstance(stmt, ast.Assign)
            and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Name)
        )
        need(
            isinstance(stmt.value, ast.Constant)
            or ast.unparse(stmt.value) == "logging.getLogger(__name__)"
        )


def identify(files, settings, test):
    texts = settings["texts"]
    tox = texts.get("tox.ini", "").lower()
    need(
        not any(
            token in tox
            for token in ("[pytest", "addopts", "disable_plugin", "-p ", "setenv", "set_env")
        )
    )
    need(len(files) <= 128 and len(texts["pyproject.toml"]) <= 131072)
    need(
        not any(
            p.endswith(
                (
                    "/pytest.ini",
                    "/.pytest.ini",
                    "/pytest.toml",
                    "/pyproject.toml",
                    "/tox.ini",
                    "/setup.cfg",
                )
            )
            for p in texts
        )
    )
    need(
        not set(texts).intersection(
            {"pytest.ini", ".pytest.ini", "pytest.toml", ".pytest.toml", "setup.cfg"}
        )
    )
    doc = tomllib.loads(texts["pyproject.toml"])
    need("pytest" not in doc.get("tool", {}))
    ((key, module),) = doc["project"]["entry-points"]["pytest11"].items()
    package, leaf = module.split(".")
    need(re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]*", key))
    need(
        all(x.isascii() and x.isidentifier() and not keyword.iskeyword(x) for x in (package, leaf))
    )
    path = f"src/{package}/{leaf}.py"
    init = f"src/{package}/__init__.py"
    need(init in files and path in files and path != init)
    testfile, _, name = test.partition("::")
    conf = str(PurePosixPath(testfile).with_name("conftest.py"))
    need([p for p in files if PurePosixPath(p).name == "conftest.py"] == [conf])
    (assign,) = ast.parse(files[conf]).body
    need(ast.dump(assign) == ast.dump(ast.parse("pytest_plugins='pytester'").body[0]))
    need(
        not any(
            p.startswith(package + "/")
            or p in (package + ".py", f"src/{package}.py")
            or p.startswith(f"src/{package}/{leaf}/")
            or PurePosixPath(p).stem in ("pytest", "pytester")
            or any(x in ("pytest", "pytester") for x in PurePosixPath(p).parts)
            for p in files
        )
    )
    body = ast.parse(files[path]).body
    fixtures = {}
    hooks = {}
    need(sum(isinstance(n, ast.Import) and ast.unparse(n) == "import pytest" for n in body) == 1)
    for fn in body:
        if isinstance(fn, ast.FunctionDef):
            if fn.name.startswith("pytest_"):
                need(fn.name not in hooks)
                hooks[fn.name] = fn
            if any("fixture" in ast.unparse(d) for d in fn.decorator_list):
                need(
                    fn.name not in fixtures
                    and [ast.unparse(d) for d in fn.decorator_list] == ["pytest.fixture"]
                )
                fixtures[fn.name] = fn
    default_hooks(body, hooks)
    need(
        fixtures
        and all(
            isinstance(n, (ast.ImportFrom, ast.Import))
            or isinstance(n, ast.Assign)
            and ast.unparse(n.targets[0]) == "__all__"
            and isinstance(n.value, (ast.Tuple, ast.List))
            and all(isinstance(x, (ast.Name, ast.Constant)) for x in n.value.elts)
            for n in ast.parse(files[init]).body
        )
    )
    for p, src in files.items():
        if p == conf:
            continue
        module_tree = ast.parse(src)
        if p != init:
            startup(module_tree)
        methods = {
            fn
            for cls in module_tree.body
            if isinstance(cls, ast.ClassDef)
            for fn in cls.body
            if isinstance(fn, ast.FunctionDef)
        }
        for node in ast.walk(module_tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                need(
                    node.name not in ("__getattr__", "pytest")
                    and (
                        node.name not in fixtures
                        or node in methods
                        or (p == path and node.lineno == fixtures[node.name].lineno)
                    )
                    and (not node.name.startswith("pytest_") or p == path and node.name in hooks)
                )
                if p != path:
                    need(not any("fixture" in ast.unparse(d) for d in node.decorator_list))
            if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                need(node.id not in {*fixtures, "pytest"} and not node.id.startswith("pytest_"))
            if isinstance(node, ast.alias):
                local = node.asname or node.name.partition(".")[0]
                need(not local.startswith("pytest_") or node.name.startswith(local + "."))
                need(local != "pytest" or node.name == "pytest")
                need(node.name != "*" and (node.asname or node.name.split(".")[0]) not in fixtures)
            if isinstance(node, ast.Call):
                need(ast.unparse(node.func) not in {"globals", "locals", "setattr", "exec", "eval"})
    (fn,) = [
        x
        for x in ast.parse(files[testfile]).body
        if isinstance(x, ast.FunctionDef) and x.name == name
    ]
    demand = set()
    stack = [fn]
    while stack:
        node = stack.pop()
        for arg in node.args.args + node.args.kwonlyargs:
            if arg.arg in fixtures and arg.arg not in demand:
                demand.add(arg.arg)
                stack.append(fixtures[arg.arg])
    need(demand)
    projection = files | {conf: "pytest_plugins = ('pytester', '" + module + "')\n"}
    return (
        dict(name=key, module=module, path=path, config=conf, fixtures=sorted(fixtures)),
        demand,
        projection,
    )


def verify(base, head, inputs, sid, record):
    try:
        need(
            sid in inputs["tests"]
            and not any(sid in inputs[k] for k in ("direct", "parent", "withdrawn"))
        )
        settings = inputs["settings"]
        need(
            settings["base"]["texts"]["pyproject.toml"]
            == settings["head"]["texts"]["pyproject.toml"]
        )
        proof = record["proof"]
        need(proof["test"] == sid and proof["claim"] == "reach")
        checks = []
        for side, files in zip(("base", "head"), (base, head), strict=True):
            info, names, projection = identify(files, settings[side], sid)
            need(info == record["provider"])
            modes = set()
            for arrival in proof[side]["arrivals"]:
                need(arrival["symbol"].split("::")[0] == info["path"])
                matches = [
                    q
                    for _, _, symbol in arrival["chain"]
                    for p, q in [symbol.split("::")]
                    if p == info["path"] and q.partition(".")[0] in names
                ]
                need(matches)
                modes.add("factory" if any("." in q for q in matches) else "fixture")
            need(modes == {record["route"]})
            checks.append(projection)
        expected = dict(
            version="entry-delivery-v1",
            test=sid,
            provider=info,
            route=record["route"],
            conditions=[
                "installed exact distribution",
                "pytest default entry point loading",
                "no ambient plugins or overrides",
                "ordinary successful collection and setup",
            ],
            inputs=[digest(f) for f in (base, head, settings)],
            proof=proof,
        )
        need(digest(record) == digest(expected) and json.loads(json.dumps(record)) == record)
        return reach_check.check(*checks, proof) is None
    except Exception:
        return False

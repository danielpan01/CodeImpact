"""Authenticated pytest scenarios, lexical activation surface and fixture registration.

No imports from the inspected project. Installed status is always a hypothesis.
"""

import ast
import base64
import json
import re
import tomllib
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path, PurePosixPath
from typing import NamedTuple

from codeimpact.analyzer import module_name
from codeimpact.partial_bindings import dotted
from scripts import atlas_plugin_scope as scope
from scripts import batch_paths
from scripts.argument_syntax import body, match, one
from scripts.atlas_core import name
from scripts.lifecycle_ir import valid_name
from scripts.safeconfig_policy import ORDER, _inventory
from scripts.scope_companion import Blocked, check

INSTALLED = "pytest-installed-v1"
EXPLICIT = "pytest-nested-v1"
DATA = Path(__file__).resolve().parents[1] / "datasets"
CONTRACT = DATA / "horizon-v1/driver/contract-v1.json"
DIGEST = "23092d62e5593f40aa605ebd9622db9d3490e2fb24206401535dd7df6487b966"
IMPORTS = {
    "pytest",
    "pytest.fixture",
    "yaml",
    "time",
    "datetime.datetime",
    "freezegun",
    "os",
    "codecs",
    "logging",
    "re",
    "copier.run_copy",
    "pathlib.Path",
    "shutil.rmtree",
    "dataclasses.field",
    "dataclasses.dataclass",
    "typing.Generator",
    "typing.Optional",
    "typing.Union",
    "typing.Callable",
}
BUILTINS = {
    "__name__",
    "__file__",
    "str",
    "int",
    "dict",
    "next",
    "StopIteration",
    "Exception",
    "ValueError",
    "SystemExit",
    "FileNotFoundError",
    "ImportError",
    "bool",
    "open",
    "exec",
}
HOOKS = {"pytest_addoption", "pytest_configure", "pytest_collection_modifyitems"}
INJECTED = {"request", "tmpdir", "tmp_path", "tmp_path_factory", "pytester", "testdir"}
ACTIVE_MARKS = {
    "skip",
    "skipif",
    "xfail",
    "parametrize",
    "filterwarnings",
    "tryfirst",
    "trylast",
}


def runner_syntax(raw, tree):
    """Check runner-specific syntax without importing a codec or compiling a target."""
    for line in raw.split("\n", 2)[:2]:
        cookie = re.match(r"^[ \t\f]*#.*?coding[:=][ \t]*([-\w.]+)", line, re.ASCII)
        if cookie:
            check(cookie[1].lower() in {"utf8", "utf-8", "utf_8"}, "Unknown source encoding")
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            check(
                node.module != "__future__" and all(a.name != "*" for a in node.names),
                "Unsupported import inside a runner unit",
            )
        if isinstance(node, ast.FormattedValue):
            # Host parsing accepts PEP 701 even with feature_version set to 3.11.
            check(
                all(
                    isinstance(v, (ast.Name, ast.Attribute, ast.Load, ast.BoolOp, ast.Or))
                    for v in ast.walk(node.value)
                ),
                "Unverified f-string grammar",
            )
        if isinstance(node, (ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp)):
            check(
                not any(
                    isinstance(v, (ast.NamedExpr, ast.Yield, ast.YieldFrom)) for v in ast.walk(node)
                ),
                "Unsupported comprehension binding",
            )
        check(not isinstance(node, ast.TypeAlias), "Unavailable Python 3.11 syntax")


def runner_tree(rev, path):
    tree = rev.tree(path)
    runner_syntax(rev.files[path], tree)
    return tree


def digest(path, pin):
    check(path.is_file() and not path.is_symlink(), "Missing driver manifest")
    with path.open("rb") as f:
        raw = f.read(32769)
    check(sha256(raw).hexdigest() == pin, "Changed driver manifest")
    return json.loads(raw)


def authenticate(ctx):
    contract = digest(CONTRACT, DIGEST)
    for path, pin in contract["source_receipts"].items():
        digest(DATA / path, pin)
    if ctx.revisions is not None:
        check(set(ctx.revisions) == {"base", "head"}, "Missing runner revision")
        for rev in (ctx.base, ctx.head):
            _inventory(dict(rev.files), dict(rev.extra), rev.receipt)
            raw = rev.receipt["raw_commit_base64"]
            check(len(raw) <= 131072, "Oversize commit")
            headers, message = base64.b64decode(raw, validate=True).split(b"\n\n", 1)
            commit = rev.receipt["receipt"]["commit"]
            check(
                [h[7:].decode() for h in headers.splitlines() if h.startswith(b"parent ")]
                == [p["sha"] for p in commit["parents"]]
                and message.decode() == commit["message"],
                "Detached commit metadata",
            )
        batch_paths.authenticate(
            ctx.pair,
            {
                "license": ctx.base.receipt["receipt"]["license"]["spdx"],
                "revisions": ctx.revisions,
                "review_data": ctx.extra,
            },
        )
    else:
        check(not ctx.base.extra and not ctx.head.extra, "Unverified extra source")


def text(node):
    value = scope.one_string(node)
    check(len(value) <= 512 and value.isascii(), "Unsupported text")
    return value


def assign(stmt):
    check(isinstance(stmt, ast.Assign), "Expected a direct local binding")
    return name(one(stmt.targets)), stmt.value


def keywords(call):
    check(isinstance(call, ast.Call), "Expected a call")
    options = {k.arg: k.value for k in call.keywords}
    check(None not in options and len(options) == len(call.keywords), "Dynamic keyword arguments")
    return options


class Declaration(NamedTuple):
    path: str
    entry: str
    plugin: str
    site: ast.AST | None
    detail: str


def declaration(rev):
    config = {k for k in rev.extra if PurePosixPath(k).name in ORDER}
    check(config <= {"pyproject.toml", "tox.ini"}, "Competing configuration")
    if "tox.ini" in config:
        from scripts.safeconfig_policy import _sections

        opts = _sections(rev.extra["tox.ini"])
        check(opts.keys() <= {"tox", "testenv", "testenv:flake8"}, "Unknown tox configuration")
    doc = rev.extra.get("pyproject.toml")
    if doc is not None:
        check(len(doc) <= 16384 and "setup.py" not in rev.files, "Ambiguous metadata")
        content = tomllib.loads(doc)
        settings = content.get("tool", {}).get("pytest", {})
        check(settings.keys() <= {"ini_options"}, "Unknown pytest table")
        options = settings.get("ini_options", {})
        check(options.keys() <= {"testpaths"}, "Unverified pytest options")
        paths = options.get("testpaths", [])
        check(isinstance(paths, list) and all(valid_name(k) for k in paths), "Unknown test roots")
        project = content["project"]
        check(not project.get("dynamic"), "Dynamic metadata")
        entry, plugin = one(project["entry-points"]["pytest11"].items())
        source = sha256(doc.encode()).hexdigest()
        return Declaration("pyproject.toml", entry, plugin, None, "pyproject.toml SHA256 " + source)
    if "setup.py" in rev.files:
        # Inspect the static entry-point declaration. No attempt to run or build setup.py.
        seq = body(runner_tree(rev, "setup.py"))
        check(
            match(seq[:3], "import os\nimport codecs\nfrom setuptools import setup")
            and len(seq) == 5
            and isinstance(seq[3], ast.FunctionDef)
            and not seq[3].decorator_list
            and seq[3].name != "setup"
            and isinstance(seq[4], ast.Expr),
            "Unknown setup binding",
        )
        call = seq[4].value
        opts = keywords(call)
        check(name(call.func) == "setup" and not call.args, "Unknown metadata provider")
        # Additional arguments must be inert. A declared long description reader
        # is corroborated structurally, never invoked.
        helper = seq[3]
        check(
            match(
                [helper],
                """
            def read(fname):
                file_path = os.path.join(os.path.dirname(__file__), fname)
                return codecs.open(file_path, encoding="utf-8").read()
        """,
            ),
            "Unknown metadata helper",
        )
        for opt, node in opts.items():
            if opt == "long_description":
                check(
                    isinstance(node, ast.Call)
                    and name(node.func) == "read"
                    and not node.keywords
                    and re.fullmatch(r"README[.][a-z]+", text(one(node.args))),
                    "Unexpected metadata call",
                )
            else:
                literal(node)
        ep = opts["entry_points"]
        check(isinstance(ep, ast.Dict) and text(one(ep.keys)) == "pytest11", "Registration")
        values = one(ep.values)
        check(isinstance(values, ast.List), "Dynamic entry point")
        site = one(values.elts)
        entry, plugin = (v.strip() for v in text(site).split("="))
        check(
            isinstance(opts["py_modules"], ast.List)
            and text(one(opts["py_modules"].elts)) == plugin,
            "Competing package",
        )
        return Declaration(
            "setup.py", entry, plugin, site, "Static setuptools pytest11 declaration"
        )
    return None


def environment(rev, path, plugin):
    # Validate all import roots, including prepend mode in the selected directory.
    reserved = scope.authenticate().union(v.split(".")[0] for v in IMPORTS)
    scope._module_surface(rev, path, reserved | {"ConfigParser", "setuptools"})
    # A module can win over a namespace package before the selected child is imported.
    parts = plugin.split(".")
    check(len(PurePosixPath(path).parts) <= 8, "Conftest depth")
    check(
        len(parts) <= 8 and all(valid_name(s) and s.isascii() for s in parts),
        "Invalid plugin module",
    )
    for root in (PurePosixPath("src"), *PurePosixPath(path).parents):
        for i in range(1, len(parts)):
            check(
                str(root.joinpath(*parts[:i]).with_suffix(".py")) not in rev.files,
                "Module masks plugin package",
            )
    key = one(p for p in rev.files if module_name(p) == plugin)
    check(key != path and not key.endswith("conftest.py"), "Competing plugin location")
    for src in [key, path]:
        for d in PurePosixPath(src).parents:
            init = str(d / "__init__.py")
            if init in rev.files:
                for stmt in body(runner_tree(rev, init)):
                    binding, value = assign(stmt)
                    check(
                        binding in {"__version__", "__author__", "__email__"}
                        and isinstance(value, ast.Constant),
                        "Active package initialization",
                    )
    return key


def literal(expr, depth=0):
    """Tiny data grammar. Dicts have distinct string keys, leaves are strings."""
    check(depth < 5, "Literal depth")
    if isinstance(expr, ast.Dict):
        keys = [text(k) for k in expr.keys]
        check(len(set(keys)) == len(keys) <= 24, "Duplicate or excessive keys")
        return {k: literal(v, depth + 1) for k, v in zip(keys, expr.values, strict=True)}
    if isinstance(expr, ast.List):
        check(len(expr.elts) <= 24, "Sequence size")
        return tuple(text(v) for v in expr.elts)
    return text(expr)


def hint(expr, env, depth=0):
    check(depth <= 3, "Eager annotation depth")
    if expr is None or isinstance(expr, ast.Constant) and expr.value is None:
        return
    if isinstance(expr, ast.Subscript):
        key = env[name(expr.value)]
        if key == "typing.Optional":
            hint(expr.slice, env, depth + 1)
        else:
            check(
                key == "typing.Union" and isinstance(expr.slice, ast.Tuple) and expr.slice.elts,
                "Unknown type",
            )
            for arg in expr.slice.elts:
                hint(arg, env, depth + 1)
        return
    n = name(expr)
    check(
        n in {"Exception", "SystemExit", "dict", "int", "str"}
        or env.get(n) in ("pathlib.Path", "typing.Generator", "typing.Callable")
        or isinstance(env.get(n), ast.ClassDef),
        "Unresolved eager type",
    )


def signature(fn, env):
    scope.parameters(fn)
    check(
        not (
            fn.type_params
            or fn.args.kwonlyargs
            or fn.args.posonlyargs
            or fn.args.kwarg
            or fn.args.vararg
        ),
        "Unsupported function header",
    )
    for arg in fn.args.args:
        hint(arg.annotation, env)
    hint(fn.returns, env)
    for default in fn.args.defaults:
        check(
            isinstance(default, ast.Constant)
            or isinstance(default, ast.Dict)
            and not default.keys
            or fn.name == "pytest_addoption"
            and dotted(default) == "os.environ"
            and env["os"] == "os",
            "Active default",
        )


def dataclass_fields(cls, env):
    check(
        not (cls.bases or cls.keywords or cls.type_params)
        and env[name(one(cls.decorator_list))] == "dataclasses.dataclass",
        "Dynamic class",
    )
    fields = {}
    members = set()
    for stmt in body(cls):
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
            continue
        if isinstance(stmt, ast.FunctionDef):
            check(
                not stmt.decorator_list
                and (not stmt.name.startswith("_") or stmt.name == "__repr__"),
                "Overridden class behavior",
            )
            signature(stmt, env)
            key = stmt.name
        else:
            check(isinstance(stmt, ast.AnnAssign) and stmt.simple, "Unknown member")
            key = name(stmt.target)
            hint(stmt.annotation, env)
            check(
                not key.startswith("_")
                and (
                    stmt.value is None
                    or isinstance(stmt.value, ast.Constant)
                    or name(stmt.annotation) == "dict"
                    and match([ast.Expr(stmt.value)], "field(default_factory=dict)")
                    and env["field"] == "dataclasses.field"
                ),
                "Active dataclass default",
            )
            fields[key] = stmt.value
        check(key not in env and key not in BUILTINS and key not in members, "Class shadowing")
        members.add(key)
    check(
        list(fields.values()) == sorted(fields.values(), key=lambda x: x is not None),
        "Non-default follows default",
    )
    return fields


def _passive(stmt, env):
    if isinstance(stmt, ast.If):
        cmp = stmt.test
        check(
            isinstance(cmp, ast.Compare)
            and isinstance(one(cmp.ops), ast.In)
            and re.fullmatch(r"PYTEST_[A-Z]+_AUTOLOAD_[A-Z]+", text(cmp.left))
            and dotted(one(cmp.comparators)) == "os.environ"
            and env["os"] == "os"
            and not stmt.orelse,
            "Unverified startup guard",
        )
        return
    if isinstance(stmt, ast.Try):
        check(
            match(
                [stmt],
                """
            try:
                import ConfigParser
            except ImportError:
                import configparser as ConfigParser
        """,
            )
            or (
                match(stmt.body, "from logging import NullHandler")
                and not stmt.orelse
                and not stmt.finalbody
            ),
            "Import fallback",
        )
        if isinstance(stmt.body[0], ast.ImportFrom):
            bind(env, "NullHandler", "logging.NullHandler")
        else:
            bind(env, "ConfigParser", "configparser")
        return
    if match([stmt], "log.addHandler(NullHandler())"):
        check(
            isinstance(env["log"], ast.Call) and env["NullHandler"] == "logging.NullHandler",
            "Unknown logger",
        )
        return
    key, value = assign(stmt)
    if match([stmt], "log = logging.getLogger(__name__)"):
        check(env["logging"] == "logging", "Expected logger")
    elif isinstance(value, ast.Dict):
        check(
            len(value.keys) <= 12
            and len({text(k) for k in value.keys}) == len(value.keys)
            and all(isinstance(env[name(v)], ast.FunctionDef) for v in value.values),
            "Mutable or competing registry",
        )
    elif isinstance(value, ast.Name):
        check(
            isinstance(env[key], ast.Dict)
            and not env[key].keys
            and isinstance(env[value.id], ast.Dict)
            and not env[value.id].keys,
            "Registry alias",
        )
        return
    else:
        check(isinstance(value, ast.Constant), "Active initialization")
    bind(env, key, value)


def bind(env, key, value):
    check(
        key not in env
        and key not in BUILTINS | INJECTED
        and key
        not in {
            "pytestmark",
            "__getattr__",
            "__dir__",
            "setup_module",
            "setup_function",
            "setUpModule",
            "teardown_module",
            "teardown_function",
        }
        and not key.startswith(("pytest_", "__")),
        "Competing startup binding",
    )
    env[key] = value


@dataclass
class Unit:
    path: str
    env: dict = field(default_factory=dict)
    providers: dict = field(default_factory=dict)
    tests: list = field(default_factory=list)
    hooks: dict = field(default_factory=dict)
    declarations: dict = field(default_factory=dict)


def imports(stmt, env, generated):
    if isinstance(stmt, ast.ImportFrom):
        check(not stmt.level, "Relative external import")
    for a in stmt.names:
        target = a.name if isinstance(stmt, ast.Import) else stmt.module + "." + a.name
        check(
            valid_name(a.name) and (isinstance(stmt, ast.ImportFrom) or "." not in target),
            "Invalid import binding",
        )
        check(
            target in IMPORTS
            or generated
            and isinstance(stmt, ast.ImportFrom)
            and stmt.module == generated,
            "Unknown startup import",
        )
        bind(env, a.asname or a.name, target)


def read_unit(path, tree, *, plugin=False, conftest=False, generated=None):
    """Audit the eager surface, recording namespaces without running definitions."""
    result = Unit(path)
    if plugin:
        # Scope check globals separately. Global writes cannot alter hook or fixture
        # delivery inside a supported prefix.
        globals_in_plugin = {n for n in ast.walk(tree) if isinstance(n, ast.Global)}
        if globals_in_plugin:
            supported = set()
            for fn in body(tree):
                if isinstance(fn, ast.FunctionDef):
                    for i, stmt in enumerate(body(fn)):
                        if isinstance(stmt, ast.Global):
                            check(
                                i <= 1
                                and not set(stmt.names) & scope.parameters(fn)
                                and (
                                    i == 0
                                    or not any(
                                        isinstance(n, ast.Name) and n.id in stmt.names
                                        for n in ast.walk(body(fn)[0])
                                    )
                                ),
                                "Invalid global declaration",
                            )
                            supported.add(stmt)
            check(supported == globals_in_plugin, "Unknown global declaration")
            # Do not mutate any shared tree when checking startup control constructs.
            import copy

            checked = copy.deepcopy(tree)
            for fn in body(checked):
                if isinstance(fn, ast.FunctionDef):
                    fn.body = [s for s in fn.body if not isinstance(s, ast.Global)]
            scope._startup(checked)
        else:
            scope._startup(tree)
    env = result.env
    for stmt in body(tree):
        if isinstance(stmt, (ast.Import, ast.ImportFrom)):
            imports(stmt, env, generated)
        elif isinstance(stmt, ast.FunctionDef):
            signature(stmt, env)
            if stmt.name.startswith("pytest_"):
                check(
                    plugin
                    and stmt.name in HOOKS
                    and stmt.name not in result.hooks
                    and not stmt.decorator_list,
                    "Unknown hook",
                )
                result.hooks[stmt.name] = stmt
                continue
            bind(env, stmt.name, stmt)
            dec = one(stmt.decorator_list) if stmt.decorator_list else None
            fn = dec.func if isinstance(dec, ast.Call) else dec
            if dec and (
                env.get(dotted(fn)) == "pytest.fixture"
                or isinstance(fn, ast.Attribute)
                and env.get(dotted(fn.value)) == "pytest"
                and fn.attr == "fixture"
            ):
                key, provider = scope.fixture(stmt, path, dec)
                check(
                    key not in result.providers and key not in INJECTED and not generated,
                    "Competing provider",
                )
                result.providers[key] = provider
            else:
                if dec:
                    check(
                        stmt.name.startswith("test_")
                        and (dotted(fn) or "").startswith("pytest.mark.")
                        and fn.attr not in ACTIVE_MARKS
                        and env["pytest"] == "pytest",
                        "Unsupported mark",
                    )
                    if isinstance(dec, ast.Call):
                        keywords(dec)
                        for v in [*dec.args, *(k.value for k in dec.keywords)]:
                            text(v)
                if stmt.name.startswith("test"):
                    check(
                        stmt.name.startswith("test_")
                        and not any(
                            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
                            for n in ast.walk(stmt)
                        ),
                        "Deferred body",
                    )
                    result.tests.append(stmt)
        elif conftest and isinstance(stmt, ast.Assign):
            key, value = assign(stmt)
            check(
                key == "pytest_plugins" and not result.declarations, "Dynamic plugin registration"
            )
            values = (
                [text(n) for n in value.elts]
                if isinstance(value, (ast.List, ast.Tuple))
                else [text(value)]
            )
            check(
                0 < len(values) <= 2 and len(set(values)) == len(values), "Duplicate registration"
            )
            result.declarations = {v: stmt for v in values}
        elif plugin and isinstance(stmt, ast.ClassDef):
            dataclass_fields(stmt, env)
            bind(env, stmt.name, stmt)
        elif plugin:
            _passive(stmt, env)
        else:
            raise Blocked("Unknown setup statement")
    return result

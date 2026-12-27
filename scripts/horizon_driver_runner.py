"""Separate runner selection, temporary declarations and nested collection."""

import ast
import re
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import PurePosixPath
from textwrap import dedent

from codeimpact.analyzer import module_name
from codeimpact.partial_bindings import dotted
from scripts import atlas_plugin_scope as scope
from scripts.argument_syntax import body, one
from scripts.atlas_core import event, headers, module, name
from scripts.horizon_driver_files import Directory, Storage, provide
from scripts.horizon_driver_scope import (
    EXPLICIT,
    INSTALLED,
    assign,
    declaration,
    environment,
    keywords,
    read_unit,
    runner_syntax,
    runner_tree,
    text,
)
from scripts.lifecycle_fixtures import arguments
from scripts.lifecycle_ir import valid_name
from scripts.scope_companion import Blocked, check


@dataclass
class Launch:
    rev: object
    sid: str
    target: str
    plugin: object
    test: ast.FunctionDef
    unit: object
    mode: str
    given: dict
    providers: dict
    steps: list
    storage: Storage = field(default_factory=Storage)
    written: dict = field(default_factory=dict)
    argv: dict = field(default_factory=dict)
    generated: ast.AST | None = None
    execution: ast.AST | None = None
    path_literal: Directory | None = None

    def add(self, phase, symbol, node, detail):
        self.steps.append(event(phase, symbol, node, detail))
        check(len(self.steps) <= 32, "Too many activation events")

    def consumer(self, phase, node, detail):
        if self.generated:
            node, detail = self.generated, f"{self.unit.path}:{node.lineno} · {detail}"
        self.add(phase, self.sid, node, detail)

    def hook(self, phase, node, key, detail):
        self.add(phase, self.plugin.path + "::" + key, node, detail)


def _local(run, provider):
    symbol = provider.symbol
    fn = run.rev.node(symbol)
    check(provider.scope == "function" or not arguments(fn), "Broader fixture scope")
    check(
        not provider.auto
        and not any(
            isinstance(n, (ast.Global, ast.Nonlocal, ast.Yield, ast.YieldFrom))
            for n in ast.walk(fn)
        ),
        "Dynamic setup",
    )
    namespace = run.given[symbol.partition("::")[0]]
    scope.fresh_globals(fn, set(namespace.env) | {"str"})
    value = provide(fn, namespace.env, symbol, run.storage)
    run.add("setup", symbol, fn, f"Resolve {provider.scope}-scoped prerequisite {fn.name}.")
    run.add(
        "return",
        symbol,
        body(fn)[-1],
        "Provide the temporary input."
        if isinstance(value, Directory)
        else "Return a prerequisite without invoking callbacks.",
    )
    return value


def subsource(run, expr, values):
    if isinstance(expr, ast.BinOp):
        check(
            isinstance(expr.op, ast.Mod) and isinstance(expr.left, ast.Constant),
            "Unknown generated substitution",
        )
        raw = expr.left.value
        value = values[name(expr.right)]
        check(
            isinstance(raw, str) and raw.count("%") == raw.count("%s") == 1, "Nonliteral formatting"
        )
        if isinstance(value, Directory):
            check('r"%s"' in raw and "HORIZON_PATH" not in raw, "Dynamic path substitution")
            run.path_literal = value
            value = "HORIZON_PATH"
        check(isinstance(value, str) and len(value) <= 512, "Unknown interpolation")
        raw = raw.replace("%s", value)
    else:
        raw = scope.one_string(expr)
    check(
        len(raw) <= 8192
        and raw.isascii()
        and not any(ord(c) < 32 and c not in "\n\t" for c in raw),
        "Generated source bound",
    )
    return dedent(raw).strip()


def _generated(run, expr, values, path, *, conftest=False):
    raw = subsource(run, expr, values)
    check(len(path) <= 120 and path not in run.written, "Duplicate generated path")
    tree = ast.parse(raw, feature_version=(3, 11))
    runner_syntax(raw, tree)
    headers(tree)
    scope._startup(tree)
    check(sum(1 for _ in ast.walk(tree)) <= 1024, "Generated syntax limit")
    unit = read_unit(path, tree, conftest=conftest, generated=module_name(run.plugin.path))
    for n in body(tree):
        if isinstance(n, ast.ImportFrom) and n.module == module_name(run.plugin.path):
            check(
                all(isinstance(run.plugin.env[a.name], (ast.Dict, ast.Constant)) for a in n.names),
                "Unverified generated import",
            )
    if run.path_literal and not conftest:
        # The symbolic token must originate at this substitution site, not
        # through an escape or concatenation elsewhere in generated source.
        node = one(
            n for n in ast.walk(tree) if isinstance(n, ast.Constant) and n.value == "HORIZON_PATH"
        )
        check(ast.get_source_segment(raw, node) == 'r"HORIZON_PATH"', "Detached path argument")
    check(not conftest or len(tree.body) == 1 and unit.declarations, "Unknown nested conftest")
    run.written[path] = raw
    run.add(
        "storage",
        run.sid,
        expr,
        f"{path} from literal source · SHA256 {sha256(raw.encode()).hexdigest()}",
    )
    return unit


def _option(expr, local, run):
    if isinstance(expr, ast.JoinedStr):
        pre, arg = expr.values
        check(
            isinstance(arg, ast.FormattedValue)
            and not arg.format_spec
            and arg.conversion == -1
            and text(pre).endswith("="),
            "Unsupported runner argument",
        )
        value = local[name(arg.value)]
        check(isinstance(value, Directory), "Unknown temporary root")
        return text(pre)[:-1], value
    if isinstance(expr, ast.Call):
        check(
            isinstance(expr.func, ast.Attribute)
            and expr.func.attr == "format"
            and not keywords(expr)
            and local[name(one(expr.args))] is run.storage,
            "Unknown directory provenance",
        )
        opt, path = text(expr.func.value).split("={}/")
        check(
            path in run.written and path != run.unit.path and path != "conftest.py", "Missing data"
        )
        return opt, PurePosixPath(path)
    opt, sep, arg = text(expr).partition("=")
    check(not sep or re.fullmatch("[a-z]+", arg), "Unknown argument")
    return opt, arg if sep else True


def _nested(run, driver, local):
    """Admit at most one payload, generated conftest, test file and first synchronous run."""
    fn = run.test
    check(not fn.decorator_list, "Marked outer launch")
    registrations = {}
    scope.fresh_globals(fn, ["os"])
    check(len(body(fn)) <= 32, "Long launcher")
    for stmt in body(fn):
        check(
            isinstance(stmt, (ast.Expr, ast.Assign)) and isinstance(stmt.value, ast.Call),
            "Interference before nested request",
        )
        call = stmt.value
        if isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Call):
            call = call.func.value
        if dotted(call.func) == "os.getcwd":
            key, value = assign(stmt)
            check(
                run.unit.env["os"] == "os"
                and not keywords(call)
                and not call.args
                and value is call
                and key != driver
                and key not in local
                and key not in run.unit.env,
                "Rebound cwd",
            )
            local[key] = run.storage
            run.add("binding", run.sid, call, "Current directory is the pytester temporary root.")
            continue
        check(name(call.func.value) == driver, "Unknown driver identity")
        method = call.func.attr
        if method == "runpytest":
            check(
                not keywords(call) and len(call.args) <= 10 and run.generated,
                "Missing generated test or dynamic launch",
            )
            pending = False
            for arg in call.args:
                if pending:
                    check(not registrations, "Duplicate plugin selection")
                    registrations[text(arg)] = arg
                    pending = False
                    continue
                opt, value = _option(arg, local, run)
                if opt == "-p":
                    check(value is True, "Unknown -p form")
                    pending = True
                elif opt in {"-v", "-s"}:
                    check(value is True, "Unexpected value")
                else:
                    check(
                        re.fullmatch("--[a-z][a-z-]{1,48}", opt) and opt not in run.argv,
                        "Unknown or duplicate option",
                    )
                    run.argv[opt] = (arg, value)
            check(not pending, "Missing plugin argument")
            run.execution = call
            run.add("invocation", run.sid, call, "Enter the first in-process pytest session.")
            return registrations
        check(isinstance(stmt, ast.Expr) and call is stmt.value, "Escaped temporary output")
        if method == "makefile":
            key, value = one(keywords(call).items())
            ext = text(one(call.args))
            check(
                re.fullmatch(r"[.](ini|json|yaml|py|txt)", ext)
                and valid_name(key)
                and not key.startswith(("test", "conftest"))
                and not (ext == ".py" and key.endswith("_test"))
                and key
                not in scope.authenticate()
                | {
                    module_name(run.plugin.path).split(".")[0],
                    "setup",
                    "pytest",
                    "tox",
                    "pyproject",
                    "__init__",
                    "yaml",
                }
                and not run.written,
                "Unknown or competing temporary data",
            )
            path = key + ext
            raw = subsource(run, value, {})
            run.written[path] = raw
            run.add(
                "storage",
                run.sid,
                call,
                f"Declare {path} as data · SHA256 {sha256(raw.encode()).hexdigest()}",
            )
        elif method == "makepyfile":
            check(not keywords(call) and not run.generated, "Unknown generated test")
            path = fn.name + ".py"
            check(
                all(PurePosixPath(p).name != path for p in run.given),
                "Generated filename shadows a loaded module",
            )
            run.unit = _generated(run, one(call.args), local, path)
            check(1 <= len(run.unit.tests) <= 4 and not run.unit.providers, "Unknown nested tests")
            check(
                not any(t.decorator_list for t in run.unit.tests[1:]),
                "Unsupported sibling collection",
            )
            run.test = run.unit.tests[0]
            run.generated = call
        elif method == "makeconftest":
            check(not keywords(call) and not registrations, "Competing conftest")
            unit = _generated(run, one(call.args), {}, "conftest.py", conftest=True)
            registrations = {one(unit.declarations): call}
        else:
            raise Blocked("Unknown pytester operation")
    raise Blocked("No nested request")


def launch(rev, sid, target):
    path, _, key = sid.partition("::")
    filename = PurePosixPath(path)
    check(
        key.startswith("test_")
        and valid_name(key)
        and key.isascii()
        and (filename.name.startswith("test_") or filename.name.endswith("_test.py")),
        "Unavailable outer test",
    )
    confs = [
        str(d / "conftest.py")
        for d in reversed(filename.parents)
        if str(d / "conftest.py") in rev.files
    ]
    check(len(confs) <= 4, "Conftest depth")
    units = {}
    registrations = {}
    local = {}
    for src in [*confs, path]:
        tree = runner_tree(rev, src)
        scope._startup(tree)
        unit = units[src] = read_unit(src, tree, conftest=src != path)
        check(
            registrations.keys().isdisjoint(unit.declarations)
            and unit.providers.keys().isdisjoint(local)
            and not any(p.auto for p in unit.providers.values()),
            "Override or autouse ambiguity",
        )
        local.update(unit.providers)
        registrations.update({k: (module(src), v) for k, v in unit.declarations.items()})
    test = one(fn for fn in unit.tests if fn.name == key)
    args = arguments(test)
    check(
        len(args) <= 8 and set(args).isdisjoint(unit.env.keys() - local.keys()),
        "Shadowed test binding",
    )
    plugin = target.partition("::")[0]
    mod = module_name(plugin)
    check(plugin == environment(rev, path, mod) and plugin not in units, "Ambiguous provider")
    meta = declaration(rev)
    code = runner_tree(rev, plugin)
    check(not any(isinstance(n, ast.Nonlocal) for n in ast.walk(code)), "Dynamic closure")
    app = read_unit(plugin, code, plugin=True)
    units[plugin] = app
    check(set(local).isdisjoint(app.providers), "Shadowed fixture")
    providers = {**app.providers, **local}
    mode = INSTALLED if meta else EXPLICIT
    run = Launch(rev, sid, target, app, test, unit, mode, units, providers, [])
    run.add("test", sid, test, "Select this synchronous test in an isolated process.")
    nested = set(args) & {"pytester", "testdir"}
    if nested:
        driver = one(nested)
        owner, site = registrations.pop("pytester")
        check(
            not registrations and (not meta or not any(p.auto for p in app.providers.values())),
            "Unknown outer activation",
        )
        run.add("plugin", owner, site, "Literal pytest_plugins makes pytester available.")
        run.add(
            "request",
            sid,
            one(v for v in test.args.args if v.arg == driver),
            f"Request {driver} from pytester with a fresh temporary directory.",
        )
        provided = {k: _local(run, local[k]) for k in args if k != driver}
        choices = _nested(run, driver, provided)
        registrations = {k: (sid, v) for k, v in choices.items()}
        run.providers = app.providers
    if meta:
        src, entry, selected, site, summary = meta
        check(
            rev.receipt
            and not registrations
            and selected == mod
            and valid_name(entry)
            and entry not in scope.authenticate(),
            "Conflicting installed scenario",
        )
        run.add(
            "plugin",
            module(src if site else plugin),
            site or code.body[0],
            f"{summary} · pytest11 {entry} → {mod}.",
        )
        run.add(
            "activation",
            module(plugin),
            code.body[0],
            "Assume the verified declaration is installed and autoloaded in each session.",
        )
    else:
        check(set(registrations) == {mod}, "Unverified plugin selection")
        owner, site = registrations[mod]
        run.add("activation", owner, site, f"Explicitly load {mod} with autoload disabled.")
    return run

"""Registered options and hook dispatch. Configuration precedes collection."""

import ast
import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from codeimpact.partial_bindings import dotted
from scripts.argument_syntax import body, match, one
from scripts.atlas_core import module, name
from scripts.atlas_plugin_proxy import Roles
from scripts.atlas_plugin_scope import fresh_globals
from scripts.horizon_driver_files import Directory
from scripts.horizon_driver_scope import assign, keywords, text
from scripts.lifecycle_fixtures import arguments
from scripts.lifecycle_ir import valid_name
from scripts.scope_companion import check

OPTIONS = "pytest_addoption"
CONFIGURE = "pytest_configure"
MODIFY = "pytest_collection_modifyitems"

# A plugin declaration cannot turn a runner option into an ordinary parameter.
RUNNER_FLAGS = frozenset(
    """help version verbose quiet exitfirst capture show-capture collect-only collectonly
    continue-on-collection-errors markers fixtures fixtures-per-test funcargs pyargs ignore
    ignore-glob deselect confcutdir noconftest keep-duplicates collect-in-virtualenv
    import-mode doctest-modules basetemp rootdir override-ini strict strict-config
    strict-markers disable-warnings disable-pytest-warnings maxfail assert cache-clear
    cache-show last-failed failed-first new-first stepwise trace trace-config debug
    setup-only setup-show setup-plan tb color code-highlight full-trace showlocals
    durations durations-min pdb pdbcls runxfail junitxml junit-xml pastebin
    pythonwarnings verbosity""".split()
)


@dataclass(frozen=True)
class Option:
    flag: str
    action: str
    site: ast.Call
    default: object
    value: object


def _default(expr, env, has_env):
    if isinstance(expr, ast.Constant):
        return expr.value
    if isinstance(expr, ast.Name):
        return text(env[expr.id])
    if isinstance(expr, ast.List):
        check(len(expr.elts) <= 1, "Multiple defaults")
        return tuple(_default(v, env, has_env) for v in expr.elts)
    if isinstance(expr, ast.BoolOp):
        check(isinstance(expr.op, ast.Or), "Unknown default guard")
        first, last = expr.values
        check(_default(first, env, has_env) is None, "Competing default")
        return _default(last, env, has_env)
    check(has_env and dotted(expr.func) == "env.get" and not keywords(expr), "Dynamic default")
    key = _default(one(expr.args), env, False)
    check(re.fullmatch(r"PY_[A-Z_]+", key), "Unknown environment variable")
    return None


def options(run):
    app = run.plugin
    env = app.env
    if OPTIONS not in app.hooks:
        check(not run.argv, "No registered options")
        return {}
    fn = app.hooks[OPTIONS]
    keys = [k.arg for k in fn.args.args]
    has_env = len(keys) == 2
    check(
        (keys == ["parser"] and not fn.args.defaults)
        or (
            keys == ["parser", "env"]
            and dotted(one(fn.args.defaults)) == "os.environ"
            and env["os"] == "os"
        ),
        "Unexpected hook signature",
    )
    select, *stmts = body(fn)
    group, call = assign(select)
    check(
        dotted(call.func) == "parser.getgroup"
        and not keywords(call)
        and re.fullmatch("[a-z][a-z-]{1,48}", text(one(call.args)))
        and group not in keys
        and group not in env,
        "Unknown option group",
    )
    result = {}
    seen = set()
    check(0 < len(stmts) <= 10, "Too many options")
    for stmt in stmts:
        check(isinstance(stmt, ast.Expr), "Unverified option registration")
        call = stmt.value
        if dotted(call.func) == "parser.addini":
            check(
                len(call.args) == 3
                and not keywords(call)
                and text(call.args[2]) == "args"
                and valid_name(text(call.args[0]))
                and text(call.args[1]),
                "Dynamic ini",
            )
            continue
        check(dotted(call.func) == group + ".addoption", "Unknown parser action")
        flag = text(one(call.args))
        opts = keywords(call)
        check(
            re.fullmatch("--[a-z][a-z-]{1,48}", flag)
            and flag not in seen
            and flag[2:] not in RUNNER_FLAGS
            and not flag.startswith(("--log-", "--doctest-", "--junit-"))
            and opts.keys() <= {"action", "dest", "default", "help", "type"}
            and ("type" not in opts or name(opts["type"]) == "str")
            and ("help" not in opts or text(opts["help"])),
            "Dynamic option registration",
        )
        seen.add(flag)
        dest = text(opts["dest"])
        act = text(opts["action"])
        check(
            valid_name(dest)
            and dest not in result
            and dest.replace("_", "-") not in RUNNER_FLAGS
            and act in {"append", "store", "store_true"}
            and not ("type" in opts and act == "store_true"),
            "Conflicting destinations",
        )
        default = _default(opts["default"], env, has_env)
        check(
            act == "append"
            and isinstance(default, tuple)
            or act == "store"
            and isinstance(default, str)
            or act == "store_true"
            and default is False,
            "Unsupported option default",
        )
        value = default
        if flag in run.argv:
            _, arg = run.argv[flag]
            check((arg is True) == (act == "store_true"), "Unexpected option arity")
            value = (*default, arg) if act == "append" else arg
        result[dest] = Option(flag, act, call, default, value)
    check(run.argv.keys() <= seen, "Unregistered option")
    run.hook(
        "registration", fn, OPTIONS, "Register options before parsing. " + ", ".join(sorted(seen))
    )
    for dest, opt in result.items():
        if opt.flag in run.argv:
            site, value = run.argv[opt.flag]
            label = "verified temporary directory" if isinstance(value, Directory) else str(value)
            run.add("argument", run.sid, site, f"{opt.flag} supplies {dest} = {label}.")
    return result


def _loader(run, fn, opts):
    """The guard and the subscript call must use the same nonempty format."""
    check(MODIFY not in run.plugin.hooks, "Earlier collection hook")
    rows = list(body(fn))
    if isinstance(rows[0], ast.Global):
        check(
            len(rows[0].names) == 1 and isinstance(run.plugin.env[one(rows[0].names)], ast.Dict),
            "Dynamic configuration",
        )
        rows = rows[1:]
    check(len(rows) == 5, "Additional outer configuration effect")
    first, second, loop, overrides, apply = rows
    r = Roles()
    r.match(
        [first],
        """
        if not config.getoption("R_file") and not config.getoption("R_other"):
            return
    """,
    )
    r.match(
        [ast.Expr(second.test), second.body[0]],
        """
        config.getoption("R_format")
        R_selected = config.getoption("R_format")
    """,
    )
    guard = second.body[1]
    check(
        isinstance(second, ast.If)
        and len(second.body) == 2
        and not second.orelse
        and isinstance(guard, ast.If)
        and not guard.orelse
        and isinstance(one(guard.body), ast.Raise),
        "Competing format branch",
    )
    r.match([ast.Expr(guard.test)], "R_selected not in R_registry.keys()")
    r.match(
        [loop],
        """
        for R_input in config.getoption("R_file"):
            if R_input:
                R_registry[R_selected](R_input,config.getoption("R_encoding"))
    """,
    )
    r.distinct("file other format encoding")
    r.distinct("selected input registry")
    check("config" not in r.keys_for("selected input registry"), "Shadowed config")
    fresh_globals(fn, [r["registry"]])
    file, other, fmt, encoding = (opts[k] for k in r.keys_for("file other format encoding"))
    check(
        file.action == other.action == "append"
        and file.default == (None,)
        and not other.value
        and fmt.action == encoding.action == "store"
        and fmt.value
        and isinstance(fmt.value, str)
        and encoding.value == "utf-8"
        and file.flag in run.argv,
        "Unknown format, encoding or input",
    )
    # In an installed-plugin scenario the outer run finishes configuration before
    # pytester starts. The default list contains only None and overrides is empty.
    check(
        not other.default and fmt.default and isinstance(fmt.default, str),
        "Unexpected outer option defaults",
    )
    r.match([overrides], 'R_values = R_list(config.getoption("R_other")) or []')
    check(
        isinstance(apply, ast.For) and name(apply.iter) == r["values"] and not apply.orelse,
        "Unverified outer override branch",
    )
    helper = run.plugin.env[r["list"]]
    check(
        isinstance(helper, ast.FunctionDef)
        and not helper.decorator_list
        and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(helper)),
        "Unknown default helper",
    )
    r["arg"] = one(arguments(helper))
    guard_none, attempt = body(helper)[:2]
    r.match([guard_none], "if R_arg is None: return None")
    check(
        isinstance(attempt, ast.Try) and not attempt.finalbody and not attempt.orelse,
        "Default conversion failure",
    )
    r.match(attempt.body, "R_arg.extend([])\nreturn R_arg")
    fresh_globals(fn, [r["list"]])
    selected = one(v for v in file.value if v)
    check(isinstance(selected, PurePosixPath) and str(selected) in run.written, "Unverified file")
    app = run.plugin
    table = app.env[r["registry"]]
    check(fmt.default in {text(k) for k in table.keys}, "Outer format rejected")
    index = one(i for i, k in enumerate(table.keys) if text(k) == fmt.value)
    slot = table.values[index]
    callee = app.env[name(slot)]
    check(
        isinstance(callee, ast.FunctionDef)
        and app.path + "::" + callee.name == run.target
        and not callee.decorator_list,
        "Different configured loader",
    )
    run.hook(
        "prerequisite",
        loop,
        CONFIGURE,
        f"Outer default {fmt.default!r} skips the None file entry and has no overrides.",
    )
    run.hook("guard", guard.test, CONFIGURE, f"Format {fmt.value!r} is present in the registry.")
    run.add("binding", module(app.path), slot, f"Select {callee.name} for {fmt.value}.")
    run.hook(
        "invocation",
        loop.body[0].body[0].value,
        CONFIGURE,
        f"Skip the empty environment default and call the loader for {selected}.",
    )
    return opening(callee, app.env)


def opening(fn, env):
    """Stop at opening. Nothing here interprets or consumes file contents."""
    check(
        not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)), "Deferred loader"
    )
    file, encoding = arguments(fn)
    fresh_globals(fn, ["codecs", "os", "exec"])
    check(env["codecs"] == "codecs" and env["os"] == "os", "Unknown file API")
    rows = body(fn)
    imported_yaml = False
    if isinstance(rows[0], ast.Try):
        check(
            match(rows[0].body, "import yaml")
            and not rows[0].orelse
            and not rows[0].finalbody
            and name(one(rows[0].handlers).type) == "ImportError"
            and "yaml" not in {file, encoding},
            "Unknown loader prerequisite",
        )
        imported_yaml = True
        rows = rows[1:]
    if match(rows[:1], "import json"):
        check("json" not in {file, encoding}, "Input replaced")
        rows = rows[1:]
    if isinstance(rows[0], ast.Global):
        check(set(rows[0].names).isdisjoint({file, encoding}), "Conflicting parameters")
        rows = rows[1:]
    expr = rows[0]
    if isinstance(expr, ast.With):
        call = one(expr.items).context_expr
        terminal = expr
    else:
        check(isinstance(expr, (ast.Assign, ast.Expr)), "Active loader prefix")
        outer = expr.value
        check(
            dotted(outer.func) in {"exec", "yaml.safe_load"} and not keywords(outer),
            "Hidden prerequisite",
        )
        if dotted(outer.func) == "yaml.safe_load" and not imported_yaml:
            fresh_globals(fn, ["yaml"])
            check(env.get("yaml") == "yaml", "Unbound loader before opening")
        read = one(outer.args)
        check(
            read.func.attr == "read" and not read.args and not keywords(read), "Dynamic file read"
        )
        call = read.func.value
        terminal = outer
    opts = keywords(call)
    enc = opts.get("encoding") if opts else call.args[2]
    check(
        dotted(call.func) == "codecs.open"
        and opts.keys() <= {"encoding"}
        and len(call.args) == 3 - len(opts)
        and name(enc) == encoding
        and text(call.args[1]) == "r"
        and dotted(call.args[0].func) == "os.path.expanduser"
        and not keywords(call.args[0])
        and name(one(call.args[0].args)) == file,
        "Unknown opening operation",
    )
    return terminal, call


def configure(run):
    opts = options(run)
    app = run.plugin
    if CONFIGURE not in app.hooks:
        check(not opts, "Unverified option effects")
        return None, None
    fn = app.hooks[CONFIGURE]
    check(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)), "Deferred hook")
    check(arguments(fn) == ["config"], "Invalid hook signature")
    run.hook("registration", fn, CONFIGURE, "Resolve the configuration hook signature.")
    run.hook(
        "invocation", fn, CONFIGURE, "Invoke configuration after parsing and before collection."
    )
    rows = body(fn)
    if len(rows) == 1 and isinstance(rows[0], ast.Expr):
        call = rows[0].value
        check(
            dotted(call.func) == "config.addinivalue_line"
            and len(call.args) == 2
            and text(call.args[0]) == "markers"
            and not keywords(call),
            "Unverified marker registration",
        )
        return text(call.args[1]).partition("(")[0], None
    if len(rows) == 1 and isinstance(rows[0], ast.Assign):
        r = Roles()
        r.match(rows, "config.option.R_dest = str(R_path(config.option.R_dest).resolve())")
        r.external(app.env, path="pathlib.Path")
        entry = opts[r["dest"]]
        check(isinstance(entry.value, Directory) or entry.value == ".", "Unknown root selection")
        return (r["dest"], entry.value), None
    return None, _loader(run, fn, opts)


def requests(run, setting):
    """Distinguish explicit requests, usefixtures, autouse and marker insertion."""
    fn = run.test
    req = arguments(fn)
    automatic = [k for k, p in run.providers.items() if p.auto]
    check(len(automatic) <= 1, "Unknown autouse order")
    requested = automatic + req
    mark = None
    if fn.decorator_list:
        dec = one(fn.decorator_list)
        check(isinstance(dec, ast.Call) and not keywords(dec), "Dynamic mark")
        key = dotted(dec.func).removeprefix("pytest.mark.")
        if key == "usefixtures":
            requested.insert(0, text(one(dec.args)))
        else:
            check(
                key == setting
                and MODIFY in run.plugin.hooks
                and not req
                and len(dec.args) == 1
                and text(one(dec.args)),
                "Unknown marker delivery",
            )
            mark = dec
    if MODIFY in run.plugin.hooks:
        hook = run.plugin.hooks[MODIFY]
        check(arguments(hook) == ["items"], "Unknown hook argument")
        r = Roles()
        r.match(
            body(hook),
            """
            for R_item in items:
                if R_item.get_closest_marker("R_marker"):
                    R_item.fixturenames.insert(0, "R_fixture")
        """,
        )
        check(r["marker"] == setting and r["item"] != "items", "Different marker hook")
        run.hook("registration", hook, MODIFY, "Register collection marker inspection.")
        branch = one(body(hook)).body[0]
        run.hook("guard", branch.test, MODIFY, f"Closest {setting} marker present = {bool(mark)}.")
        if mark:
            requested.insert(0, r["fixture"])
            run.hook("activation", branch.body[0], MODIFY, f"Prepend fixture {r['fixture']}.")
    check(len(set(requested)) == len(requested) <= 8, "Ambiguous requests")
    run.consumer("request", fn, "Request fixture setup for " + ", ".join(requested))
    return requested, mark

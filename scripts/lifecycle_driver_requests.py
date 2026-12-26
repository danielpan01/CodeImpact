"""Bounded data flow to the first nested run, before framework delivery.

Resolve fixture dependency order, then distinguish a returned closure, setup
invocation, and the case where a direct call uses an alias of testdir. No
nested source is imported. Text destined for a temporary file stays inert.
"""

import ast
import re
from dataclasses import dataclass
from pathlib import PurePosixPath
from textwrap import dedent

from codeimpact.analyzer import import_targets
from codeimpact.partial_bindings import audit, dotted
from scripts.argument_syntax import body, match, one
from scripts.lifecycle_driver_contract import (
    assignment,
    keywords,
    name,
    params,
    plain,
    step,
    string,
)
from scripts.lifecycle_fixtures import arguments, provider
from scripts.lifecycle_ir import LIMITS
from scripts.scope_companion import Blocked, check

FRAMEWORK = {
    "pytest",
    "_pytest",
    "setuptools",
    "collections",
    "contextlib",
    "logging",
    "os",
    "json",
    "sys",
    "time",
    "warnings",
    "__future__",
}
TESTDIR = object()
FILE_PATH = object()


def fixture_rows(rev, path, fn):
    d = one(fn.decorator_list)
    if isinstance(d, ast.Call) and set(keywords(d)) == {"params"}:
        values = keywords(d)["params"]
        check(
            rev.ref(path, d.func).key == "pytest.fixture"
            and not d.args
            and isinstance(values, (ast.Tuple, ast.List))
            and 1 <= len(values.elts) <= 8
            and all(
                isinstance(n, ast.Constant) and type(n.value) is int and 0 <= n.value <= 16
                for n in values.elts
            )
            and arguments(fn) == ["request"]
            and match(body(fn), "return request.param"),
            "Unresolved parameter rows",
        )
        return [n.value for n in values.elts]
    key, prov = provider(rev, path, fn, fn.name)
    check(
        key == fn.name and not prov.auto and not prov.asynchronous,
        "Unresolved fixture registration",
    )
    return []


def startup(rev, plugin):
    """Reject extra auto-delivery and live namespace edits in the startup surface."""
    conf = one(p for p in rev.files if PurePosixPath(p).name == "conftest.py")
    check(all(mod.split(".")[0] not in FRAMEWORK for mod in rev.modules), "Shadowed framework")
    fixtures = {}
    rows = {}
    plugin_marker = None
    for path in sorted(rev.files):
        if path == "setup.py":
            continue
        tree = rev.tree(path)
        scope = rev.names(path)
        check(
            not scope.wildcard
            and max(scope.counts.values(), default=0) <= 1
            and not set(scope.counts).intersection(scope.blocked)
            and not set(scope.counts).intersection(
                {"pytestmark", "__getattr__", "__dir__", "testdir", "pytester", "request"}
            ),
            "Shadowed fixture or namespace",
        )
        classes = set()
        for n in body(tree):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                _, mods = import_targets(n, path, rev.modules)
                check(
                    all(mod in rev.modules or mod.split(".")[0] in FRAMEWORK for mod in mods)
                    and not any(a.asname for a in n.names),
                    "Unknown import at startup",
                )
                continue
            if isinstance(n, ast.Assign) and path == conf:
                target, value = assignment(n)
                if name(target) == "pytest_plugins":
                    check(string(value) == "pytester", "Unverified pytester availability")
                    plugin_marker = n
                elif isinstance(value, ast.Dict):
                    check(
                        all(isinstance(v, ast.Constant) for v in value.keys + value.values),
                        "Dynamic dictionary",
                    )
                else:
                    check(isinstance(value, ast.Constant), "Active fixture module")
                continue
            if isinstance(n, ast.FunctionDef):
                plain(n)
                if path == plugin:
                    check(
                        not n.name.startswith("pytest_")
                        or n.name in {"pytest_configure", "pytest_addoption", "pytest_unconfigure"},
                        "Competing startup hook",
                    )
                    check(
                        not n.decorator_list
                        or (
                            len(n.decorator_list) == 1
                            and dotted(n.decorator_list[0]) == "pytest.fixture"
                            and rev.ref(path, n.decorator_list[0]).key == "pytest.fixture"
                            and n.name not in rev.names(conf).counts
                        ),
                        "Additional plugin fixture",
                    )
                else:
                    check(
                        not n.name.startswith(("pytest_", "setup_", "teardown_")),
                        "Additional setup or hook",
                    )
                    if n.decorator_list:
                        check(path == conf, "Module fixture override or marked test")
                        values = fixture_rows(rev, path, n)
                        fixtures[n.name] = n
                        if values:
                            rows[n.name] = values
                continue
            check(
                path == plugin
                and isinstance(n, ast.ClassDef)
                and not (n.keywords or n.decorator_list or n.type_params)
                and all(dotted(b) in classes | {"logging.Handler"} for b in n.bases),
                "Active startup statement",
            )
            classes.add(n.name)
            for m in body(n):
                if isinstance(m, ast.Pass):
                    continue
                if isinstance(m, ast.If):
                    check(
                        not m.orelse
                        and match(
                            [ast.Expr(value=m.test)],
                            "not hasattr(_pytest.hookspec, 'pytest_warning_recorded')",
                        )
                        and any(match([s], "import _pytest.hookspec") for s in tree.body),
                        "Active class condition",
                    )
                    continue
                check(
                    isinstance(m, ast.FunctionDef) and m.name != "__init_subclass__",
                    "Class initialization",
                )
                plain(m)
                for d in m.decorator_list:
                    if isinstance(d, ast.Call):
                        check(
                            dotted(d.func) in {"pytest.hookimpl", "pytest.hookspec"}
                            and not d.args
                            and set(keywords(d))
                            <= {"tryfirst", "trylast", "hookwrapper", "firstresult"}
                            and all(
                                isinstance(k.value, ast.Constant) and k.value.value is True
                                for k in d.keywords
                            ),
                            "Unknown hook decorator",
                        )
                    else:
                        check(dotted(d) in {"contextmanager", "staticmethod"}, "Unknown decorator")
    check(
        plugin_marker is not None and len(rows) <= 1,
        "Driver fixture visibility or parameter product",
    )
    return Requests(rev, conf, fixtures, rows, plugin_marker)


@dataclass(frozen=True)
class Closure:
    symbol: str
    fn: ast.FunctionDef
    defaults: dict
    captured: dict

    def bind(self, call, env):
        keys = params(self.fn)
        check(len(call.args) <= len(keys), "Too many closure arguments")
        args = {k: literal(v, env) for k, v in zip(keys, call.args, strict=False)}
        kw = keywords(call)
        check(not args.keys() & kw.keys() and kw.keys() <= set(keys), "Competing closure arguments")
        bound = {**self.defaults, **args, **{k: literal(v, env) for k, v in kw.items()}}
        check(set(keys) == bound.keys(), "Missing closure arguments")
        return {**self.captured, **bound}


def literal(node, env):
    if isinstance(node, ast.Name):
        check(node.id in env, "Unknown argument or shadowed local")
        return env[node.id]
    if isinstance(node, ast.Constant):
        check(
            (type(node.value) is str and len(node.value) <= 8192)
            or (type(node.value) is int and 0 <= node.value <= 16),
            "Unsupported literal",
        )
        return node.value
    if isinstance(node, (ast.List, ast.Tuple)):
        check(len(node.elts) <= 16, "Argument sequence limit")
        return tuple(literal(n, env) for n in node.elts)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod):
        prefix = string(node.left)
        value = literal(node.right, env)
        if prefix == "-n=%d" and type(value) is int:
            return f"-n={value}"
        if prefix == "--tb=%s" and type(value) is str:
            return "--tb=" + value
    raise Blocked("Nonliteral or computed request argument")


def runner_args(call, env):
    check(not call.keywords and len(call.args) <= 16, "Unresolved runpytest call")
    args = []
    for expr in call.args:
        if isinstance(expr, ast.Starred):
            values = literal(expr.value, env)
            check(isinstance(values, tuple), "Unknown unpacking")
            args.extend(values)
        else:
            args.append(literal(expr, env))
    check(
        len(args) <= 16
        and all(
            v is FILE_PATH
            or (type(v) is str and v.isascii() and 0 < len(v) <= 128 and v.isprintable())
            for v in args
        ),
        "Unverified pytest arguments",
    )
    return args


def parse_options(args, controller):
    """Narrow argparse subset. Every argument must be accounted for."""
    enabled = file_disabled = False
    options = controller.options
    tokens = iter(args)
    seen = set()
    for token in tokens:
        if token is FILE_PATH or token in {"-v", "-vv", "-q"}:
            continue
        flag, sep, text = token.partition("=")
        check(flag not in seen, "Repeated option")
        seen.add(flag)
        if token == "--metadata":
            pair = [next(tokens), next(tokens)]
            check(all(type(v) is str and v.isalnum() for v in pair), "Unknown metadata")
        elif token == "--help" and len(args) == 1:
            continue
        elif flag == "--log-level" and text in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            continue
        elif flag == "-n" and sep and text.isdigit() and int(text) <= 16:
            continue
        elif flag == "--tb" and text in {"long", "short", "native", "line", "no"}:
            continue
        elif flag in options:
            opt = options[flag]
            if opt == "bool" and not sep:
                enabled |= flag == controller.flag
            elif opt == "optional-file" and re.fullmatch("[A-Za-z0-9_./-]+", text):
                file_disabled = text.lower() == "none"
            elif opt == "list" and text.isalpha():
                continue
            elif opt == "int" and text.isdigit():
                continue
            else:
                raise Blocked("Unsupported option value")
        else:
            raise Blocked("Unknown option, plugin override or positional path")
    return dict(
        status="enabled" if enabled else "disabled",
        file_disabled=file_disabled,
        argv=["<generated test file>" if v is FILE_PATH else v for v in args],
    )


def ordinary(fn):
    check("pytest" not in audit(fn.body, local=True).counts, "Shadowed pytest name")
    check(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
            for n in ast.walk(fn)
        ),
        "Deferred or nonlocal execution",
    )


def closure(symbol, fn, env):
    plain(fn, closure=True)
    ordinary(fn)
    check(
        not fn.decorator_list and not fn.args.vararg and not fn.args.kwarg,
        "Unknown closure wrapper",
    )
    keys = params(fn)
    values = fn.args.defaults
    defaults = {
        k: literal(v, env) for k, v in zip(keys[len(keys) - len(values) :], values, strict=True)
    }
    mask = audit(fn.body, local=True).counts
    return Closure(symbol, fn, defaults, {k: v for k, v in env.items() if k not in mask})


def written_file(expr, env):
    """A generated conftest is an eager plugin. A generated test is read only after config."""
    path = isinstance(expr, ast.Attribute) and expr.attr == "strpath"
    call = expr.value if path else expr
    check(
        isinstance(call, ast.Call)
        and isinstance(call.func, ast.Attribute)
        and env.get(name(call.func.value)) is TESTDIR
        and call.func.attr in {"makepyfile", "makeconftest"}
        and not call.keywords,
        "Unknown preparation call",
    )
    text = literal(one(call.args), env)
    check(type(text) is str and "\x00" not in text, "Unsupported generated text")
    if call.func.attr == "makeconftest":
        check(len(text) <= 2048, "Generated conftest limit")
        for hook in ast.parse(dedent(text)).body:
            check(
                isinstance(hook, ast.FunctionDef)
                and not hook.decorator_list
                and hook.name.startswith(("pytest_json_", "pytest_sessionfinish"))
                and not hook.args.defaults
                and not hook.args.kw_defaults,
                "Early nested hook",
            )
            plain(hook)
    return FILE_PATH if path else None


@dataclass(frozen=True)
class Requests:
    rev: object
    conf: str
    fixtures: dict
    rows: dict
    marker: ast.Assign

    def target(self, sid):
        path = sid.partition("::")[0]
        check(
            PurePosixPath(self.conf).parent in PurePosixPath(path).parents
            and not (self.rev.names(path).counts.keys() & self.fixtures.keys()),
            "Fixture override or outside conftest visibility",
        )
        test = self.rev.definition(sid)
        check(
            isinstance(test, ast.FunctionDef) and not test.decorator_list,
            "Unsupported test or scheduling",
        )
        ordinary(test)
        needed = set()

        def request(key, chain):
            if key == "testdir":
                return
            check(
                len(chain) < LIMITS["fixtures"] and key not in chain and key in self.fixtures,
                "Missing fixture, cycle or depth limit",
            )
            if key in needed:
                return
            needed.add(key)
            check(len(needed) <= LIMITS["fixtures"], "Fixture count limit")
            if key not in self.rows:
                for dep in arguments(self.fixtures[key]):
                    request(dep, chain + (key,))

        for key in arguments(test):
            request(key, ())
        return test, next((values for key, values in self.rows.items() if key in needed), [None])

    def globals(self, path, fn):
        values = {}
        # Only direct literal constants or one explicit import of such a constant.
        masked = audit(fn.body, local=True).counts
        for n in self.rev.tree(path).body:
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant):
                values[name(one(n.targets))] = n.value.value
            elif isinstance(n, ast.ImportFrom):
                for local, origin in import_targets(n, path, self.rev.modules)[0]:
                    if origin.rpartition(".")[0] not in self.rev.modules:
                        continue
                    p = self.rev.modules[origin.rpartition(".")[0]]
                    for a in self.rev.tree(p).body:
                        if (
                            isinstance(a, ast.Assign)
                            and isinstance(a.value, ast.Constant)
                            and name(one(a.targets)) == origin.rpartition(".")[2]
                        ):
                            values[local] = a.value.value
        return {k: v for k, v in values.items() if k not in masked}


class Reached(Exception):
    """A proof ends at the first request, including one made inside fixture setup."""


class Trace:
    def __init__(self, source, sid, test, param, controller):
        self.source = source
        self.sid = sid
        self.controller = controller
        self.param = param
        self.steps = [step("test", sid, test, "Outer pytest definition")]
        self.facts = {}
        self.values = {"testdir": TESTDIR}
        self.route = ""
        self.row = {"parameter": param}

    def obtain(self, key):
        if key in self.values:
            return self.values[key]
        fn = self.source.fixtures[key]
        ordinary(fn)
        p = self.source.conf
        symbol = p + "::" + key
        if key in self.source.rows:
            self.facts["parameter"] = [p, fn.lineno, fn.end_lineno]
            return self.param
        self.steps.append(step("fixture", symbol, fn, f"Request {key}"))
        env = self.bind(p, fn)
        stmts = body(fn)
        if isinstance(stmts[0], ast.FunctionDef):
            inner, ret = stmts
            check(
                isinstance(ret, ast.Return)
                and name(ret.value) == inner.name
                and inner.name not in env,
                "Reassigned closure",
            )
            value = closure(symbol, inner, env)
            self.steps.append(
                step("return", symbol, ret, f"Return {inner.name}, awaiting invocation")
            )
        elif isinstance(stmts[-1], ast.Return) and isinstance(stmts[-1].value, ast.Name):
            check(len(stmts) <= 3, "Fixture preparation limit")
            for s in stmts[:-1]:
                check(isinstance(s, ast.Expr), "Unknown setup")
                written_file(s.value, env)
            value = literal(stmts[-1].value, env)
            check(value is TESTDIR, "Unresolved fixture result")
            self.steps.append(step("return", symbol, stmts[-1], "Return the original testdir"))
        else:
            self.prefix(symbol, stmts, env, "setup")
            raise Blocked("Fixture completion unresolved before test")
        self.values[key] = value
        return value

    def bind(self, path, fn):
        env = self.source.globals(path, fn)
        for key in arguments(fn):
            env[key] = self.obtain(key)
        return env

    def skip(self, symbol, stmt, env):
        cond = stmt.test
        check(
            not stmt.orelse
            and isinstance(cond, ast.Compare)
            and isinstance(one(cond.ops), ast.Lt)
            and isinstance(cond.left, ast.Name)
            and self.source.rev.resolve(symbol.partition("::")[0], "pytest").value.key == "pytest"
            and "pytest" not in env,
            "Unknown precondition",
        )
        left = literal(cond.left, env)
        right = literal(one(cond.comparators), env)
        skip = one(stmt.body)
        check(
            type(left) is int
            and type(right) is int
            and isinstance(skip, ast.Expr)
            and isinstance(skip.value, ast.Call)
            and dotted(skip.value.func) == "pytest.skip"
            and not skip.value.keywords
            and string(one(skip.value.args)),
            "Unverified skip",
        )
        if left < right:
            self.row.update(
                status="skipped", site=[symbol.partition("::")[0], skip.lineno, skip.end_lineno]
            )
            raise Reached
        self.steps.append(step("branch", symbol, cond, f"{left} < {right} is false"))

    def launch(self, symbol, call, env, route):
        if isinstance(call.func, ast.Name):
            callback = literal(call.func, env)
            check(
                isinstance(callback, Closure) and route != "invoked",
                "Missing returned callable or repeated expansion",
            )
            self.steps.append(
                step("invoke", symbol, call, f"Call {call.func.id} → {callback.fn.name}")
            )
            self.route = "setup" if route == "setup" else "closure"
            self.prefix(callback.symbol, body(callback.fn), callback.bind(call, env), "invoked")
            raise Blocked("Closure completed without invocation")
        check(
            isinstance(call.func, ast.Attribute)
            and call.func.attr == "runpytest"
            and env.get(name(call.func.value)) is TESTDIR,
            "Unverified nested runner",
        )
        self.row.update(parse_options(runner_args(call, env), self.controller))
        self.route = self.route or route
        self.steps.append(
            step("invoke", symbol, call, "testdir.runpytest " + " ".join(self.row["argv"]))
        )
        raise Reached

    def prefix(self, symbol, stmts, env, route):
        for index, stmt in enumerate(stmts):
            check(index < 8, "Driver prefix limit")
            if isinstance(stmt, ast.If):
                self.skip(symbol, stmt, env)
                continue
            if isinstance(stmt, ast.For):
                seq = literal(stmt.iter, env)
                check(isinstance(seq, tuple) and seq, "No proven loop entry")
                self.steps.append(step("branch", symbol, stmt.iter, "First literal iteration"))
                self.prefix(symbol, stmt.body, {**env, name(stmt.target): seq[0]}, route)
                raise Blocked("First iteration ended")
            check(
                isinstance(stmt, (ast.Expr, ast.Assert, ast.Assign, ast.Return)),
                "Unsupported statement before nested request",
            )
            expr = stmt.test if isinstance(stmt, ast.Assert) else stmt.value
            if isinstance(stmt, ast.Assign) and isinstance(expr, (ast.Constant, ast.Name)):
                env[name(one(stmt.targets))] = literal(expr, env)
                continue
            call = (
                expr.value if isinstance(expr, ast.Attribute) and expr.attr == "strpath" else expr
            )
            if (
                isinstance(call, ast.Call)
                and isinstance(call.func, ast.Attribute)
                and call.func.attr in {"makepyfile", "makeconftest"}
            ):
                generated = written_file(expr, env)
                if isinstance(stmt, ast.Assign):
                    env[name(one(stmt.targets))] = generated
                else:
                    check(isinstance(stmt, ast.Expr), "Unresolved preparation result")
                continue
            if isinstance(expr, ast.Compare):
                expr = expr.comparators[0] if isinstance(expr.left, ast.Constant) else expr.left
            # A subscript or bound method consumes its receiver first.
            if (
                isinstance(expr, ast.Call)
                and isinstance(expr.func, ast.Attribute)
                and isinstance(expr.func.value, ast.Call)
            ):
                expr = expr.func.value
            while isinstance(expr, (ast.Subscript, ast.Attribute)):
                expr = expr.value
            check(isinstance(expr, ast.Call), "No unconditional nested call")
            self.launch(symbol, expr, env, route)
        raise Blocked("No invoked nested runner")

    def run(self, test):
        try:
            self.prefix(
                self.sid, body(test), self.bind(self.sid.partition("::")[0], test), "direct"
            )
        except Reached:
            return self.row

"""A conditional, single-node pytest run. Only source-visible startup facts enter the proof."""

import ast
import json
import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path, PurePosixPath

from codeimpact.analyzer import import_targets, module_name
from codeimpact.partial_bindings import audit, dotted
from codeimpact.real_evaluate import canonical_hash
from scripts.argument_syntax import body, one
from scripts.atlas_core import event, module
from scripts.lifecycle_fixtures import arguments
from scripts.lifecycle_ir import FUNCTION, Revision, package_chain, valid_name
from scripts.safeconfig_policy import ORDER, _inventory, _sections
from scripts.safeproof_flow import mangled
from scripts.scope_companion import Blocked, check

DRIVER = "pytest-explicit-v1"
CONTRACT = Path(__file__).resolve().parents[1] / f"datasets/atlas-v1/plugin/{DRIVER}.json"
DIGEST = "ff7fd198335eb09656a200bd710a5bfcfda0aa152a8aef86305511f05961fdb0"
FRAMEWORK = {
    "pytest",
    "pytest_asyncio",
    "_pytest",
    "pluggy",
    "asyncio",
    "pathlib",
    "gzip",
    "pickle",
    "inspect",
    "itertools",
    "typing",
    "functools",
    "contextlib",
    "importlib",
    "time",
    "enum",
    "sys",
    "builtins",
    "zlib",
    "collections",
    "io",
    "os",
}
MODULES = {"pytest", "gzip", "inspect", "itertools", "time", "pickle", "importlib", "contextlib"}
EXTERNAL = {
    "functools.partial",
    "enum.Enum",
    "pytest.fixture",
    "typing.Any",
    "typing.Callable",
    "typing.Dict",
    "typing.Optional",
    "typing.Union",
    "pathlib.Path",
}
BUILTINS = {
    "next",
    "tuple",
    "map",
    "int",
    "str",
    "bytes",
    "bool",
    "dict",
    "Exception",
    "RuntimeError",
    "TypeError",
    "getattr",
    "isinstance",
    "staticmethod",
    "property",
}
RESERVED = {
    "event_loop",
    "event_loop_policy",
    "request",
    "tmp_path",
    "tmp_path_factory",
    "monkeypatch",
    "pytestconfig",
    "pytestmark",
    "__test__",
    "__getattr__",
    "__dir__",
    "pytest_plugins",
    "pytest_addoption",
    "setUpModule",
    "tearDownModule",
}


def authenticate():
    check(CONTRACT.is_file() and not CONTRACT.is_symlink(), "Missing plugin driver")
    with CONTRACT.open("rb") as stream:
        raw = stream.read(16385)
        check(sha256(raw).hexdigest() == DIGEST, "Plugin driver drift")
        return FRAMEWORK.union(json.loads(raw)["reserved_imports"])


def _module_surface(rev, path, reserved):
    """A pytest prepend import must identify the same file as a root import."""
    roots = {PurePosixPath("src"), *(d for d in PurePosixPath(path).parents)}
    imports = {}
    for filename in sorted(rev.files):
        relative = PurePosixPath(filename).with_suffix("")
        check(all(valid_name(k) for k in relative.parts), "Ambiguous import path")
        for parent in roots.intersection(relative.parents):
            parts = relative.relative_to(parent).parts
            if parts[-1] == "__init__":
                parts = parts[:-1]
            if not parts:
                continue
            key = ".".join(parts)
            # Pytest loads same-named conftests independently by directory.
            if key == "conftest" and relative.name == key:
                continue
            check(parts[0] not in reserved, "Shadowed runtime module or built-in plugin")
            check(imports.setdefault(key, filename) == filename, "Competing import roots")


def one_string(expr):
    check(isinstance(expr, ast.Constant) and isinstance(expr.value, str), "Expected literal text")
    return expr.value


def _config(extra):
    """Keep the experimental -o addopts= override local to this contract."""
    check(len(extra) <= 16, "Configuration count")
    records = {p: v for p, v in extra.items() if PurePosixPath(p).name in ORDER}
    check(records.keys() <= {"setup.cfg", "pytest.ini"}, "Competing configuration")
    for raw in records.values():
        check(
            len(raw) <= 16384 and re.fullmatch(r"[ -~\n\t]*", raw.replace("\r\n", "\n")),
            "Invalid configuration",
        )
    ini = _sections(records.get("pytest.ini", ""))
    check(ini.keys() <= {"pytest"}, "Unknown configuration section")
    for k, item in ini.get("pytest", {}).items():
        words = item["value"]
        if k == "addopts":
            # This profile is never passed to pytest. It is replaced before
            # parsing, preserving the older engine's rejection of coverage flags.
            check(
                len(words) == 7
                and words[0] == "--cov-config=.coveragerc"
                and re.fullmatch(r"--cov=[a-zA-Z_]\w*", words[1])
                and words[2:]
                == [
                    "--cov-report=term-missing",
                    "--cov-report=xml",
                    "-x",
                    "--durations=10",
                    "--cov-append",
                ],
                "Unverified project arguments",
            )
        else:
            check(
                (k, words) in (("log_level", ["NOTSET"]), ("asyncio_mode", ["strict"])),
                "Unsupported pytest settings",
            )
    if "setup.cfg" not in records:
        return records, None
    cfg = _sections(records["setup.cfg"])
    check(
        cfg.keys() <= {"metadata", "options", "options.entry_points", "options.extras_require"}
        and cfg["options.entry_points"].keys() == {"pytest11"},
        "Missing or ambiguous plugin metadata",
    )
    name, sep, mod = cfg["options.entry_points"]["pytest11"]["value"]
    check(
        sep == "="
        and valid_name(name)
        and "." in mod
        and all(valid_name(part) for part in mod.split("."))
        and cfg["options"]["packages"]["value"] == [mod.rpartition(".")[0]],
        "Ambiguous plugin entry point",
    )
    return records, mod


def _registration(rev, path, declared):
    confs = [
        str(d / "conftest.py")
        for d in reversed(PurePosixPath(path).parents)
        if str(d / "conftest.py") in rev.files
    ]
    check(len(confs) <= 4, "Too many conftests")
    for conf in confs:
        for node in rev.tree(conf).body:
            if isinstance(node, ast.Assign) and any(
                isinstance(n, ast.Name) and n.id == "pytest_plugins" for n in node.targets
            ):
                check(
                    conf == "conftest.py" and len(node.targets) == 1 and declared is None,
                    "Competing registration",
                )
                spec = node.value
                declared = one_string(
                    one(spec.elts) if isinstance(spec, (ast.Tuple, ast.List)) else spec
                )
    check(
        declared in rev.modules and all(valid_name(k) for k in declared.split(".")),
        "Unavailable plugin",
    )
    check(declared.split(".")[0] != "conftest", "Competing plugin identity")
    plugin = rev.modules[declared]
    check(
        plugin not in confs + [path] and not plugin.endswith("conftest.py"),
        "Competing plugin identity",
    )
    return plugin, confs


def parameters(fn):
    a = fn.args
    items = [*a.posonlyargs, *a.args, *a.kwonlyargs]
    items.extend(v for v in (a.vararg, a.kwarg) if v is not None)
    names = {arg.arg for arg in items}
    check(
        len(names) == len(items) and not any(n.startswith("__") for n in names),
        "Ambiguous arguments",
    )
    return names


def _startup(node, depth=0, loops=0, current=None, outer=None):
    """Reject scope errors that a successful syntax parse alone can miss."""
    check(depth <= 64, "Startup scope depth")
    if isinstance(node, FUNCTION):
        outer, current, loops = current, node, 0
        parameters(node)
    elif isinstance(node, ast.ClassDef):
        current, loops = None, 0
    elif isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
        check(node.id != "__debug__", "Invalid assignment")
    elif isinstance(node, (ast.Break, ast.Continue)):
        check(loops, "Misplaced loop control")
    elif isinstance(node, ast.Nonlocal):
        # The dormant body of a local callback may refer to a local literal.
        # A nonlocal statement on the actual execution path remains unsupported.
        check(
            outer
            and current
            and node is current.body[0]
            and not parameters(current).intersection(node.names)
            and set(node.names)
            <= {
                s.targets[0].id
                for s in outer.body
                if isinstance(s, ast.Assign)
                and isinstance(s.targets[0], ast.Name)
                and isinstance(s.value, ast.Constant)
            },
            "Unbound nonlocal",
        )
    elif isinstance(node, ast.Global):
        raise Blocked("Global effect in loaded module")
    elif isinstance(node, (ast.Await, ast.AsyncWith, ast.AsyncFor)):
        check(isinstance(current, ast.AsyncFunctionDef), "Invalid async scope")
    elif isinstance(node, ast.Call):
        keys = [k.arg for k in node.keywords if k.arg]
        check(len(keys) == len(set(keys)), "Repeated keyword")
    loop = set(node.body) if isinstance(node, (ast.For, ast.While, ast.AsyncFor)) else ()
    for child in ast.iter_child_nodes(node):
        _startup(child, depth + 1, loops + int(child in loop), current, outer)


def ordinary(fn):
    check(
        isinstance(fn, ast.FunctionDef)
        and not fn.decorator_list
        and not fn.type_params
        and not any(
            isinstance(n, (ast.Global, ast.Nonlocal, ast.Yield, ast.YieldFrom))
            for n in ast.walk(fn)
        ),
        "Unknown callable delivery",
    )


def fresh_globals(fn, names):
    scope = audit(fn.body, local=True)
    check(
        not (set(names) & (scope.counts.keys() | scope.blocked | parameters(fn))), "Local shadowing"
    )


@dataclass(frozen=True)
class Fixture:
    symbol: str
    scope: str
    auto: bool


def fixture(fn, path, marker):
    opts = {}
    if isinstance(marker, ast.Call):
        options = {k.arg: k.value for k in marker.keywords}
        check(
            not marker.args
            and len(options) == len(marker.keywords)
            and options.keys() <= {"scope", "name", "autouse"}
            and all(isinstance(v, ast.Constant) for v in options.values()),
            "Unsupported fixture options",
        )
        opts = {k: v.value for k, v in options.items()}
    name = opts.get("name", fn.name)
    scope = opts.get("scope", "function")
    auto = opts.get("autouse", False)
    check(
        valid_name(name)
        and name not in RESERVED
        and not name.startswith("pytest_")
        and scope in ("session", "function")
        and type(auto) is bool
        and isinstance(fn, ast.FunctionDef)
        and not fn.name.startswith("pytest_"),
        "Unavailable fixture scope or driver",
    )
    arguments(fn)
    return name, Fixture(path + "::" + fn.name, scope, auto)


def _hint(n, env, depth=0):
    """Eager type expressions in this slice are plain types or a few typing shapes."""
    check(depth <= 6, "Annotation depth")
    if n is None or isinstance(n, ast.Constant) and n.value is None:
        return
    if isinstance(n, ast.Name):
        bound = env.get(n.id)
        check(
            n.id in {"str", "int", "bool", "bytes"}
            or isinstance(bound, ast.ClassDef)
            or isinstance(bound, str)
            and bound in EXTERNAL - {"functools.partial", "pytest.fixture"},
            "Unavailable annotation",
        )
        return
    check(isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name), "Unsupported annotation")
    base = env[n.value.id]
    if base == "typing.Optional":
        _hint(n.slice, env, depth + 1)
        return
    check(
        base in {"typing.Union", "typing.Callable"} and isinstance(n.slice, ast.Tuple),
        "Unverified typing import",
    )
    first, last = n.slice.elts
    if base == "typing.Callable":
        check(isinstance(first, ast.List), "Unknown callable signature")
        for item in first.elts:
            _hint(item, env, depth + 1)
    else:
        _hint(first, env, depth + 1)
    _hint(last, env, depth + 1)


def signature(fn, env):
    check(not fn.type_params, "Unsupported Python syntax")
    parameters(fn)
    for default in [*fn.args.defaults, *fn.args.kw_defaults]:
        check(
            default is None
            or isinstance(default, ast.Constant)
            or isinstance(default, ast.Name)
            and isinstance(env[default.id], ast.FunctionDef)
            and not env[default.id].decorator_list,
            "Unverified default argument",
        )
    _hint(fn.returns, env)
    for arg in ast.walk(fn.args):
        if isinstance(arg, ast.arg):
            _hint(arg.annotation, env)


def class_body(cls, env, depth=0):
    check(
        depth < 2 and not cls.type_params and not cls.keywords and not cls.decorator_list,
        "Dynamic class",
    )
    base = one(cls.bases).id if cls.bases else None
    enum = base and env.get(base) == "enum.Enum"
    check(not base or base == "Exception" or enum, "Unknown class base")
    members = set()
    for n in body(cls):
        if isinstance(n, ast.Pass):
            continue
        if enum:
            name = one(n.targets).id
            check(
                isinstance(n, ast.Assign)
                and valid_name(name)
                and not name.startswith("_")
                and name != "mro"
                and isinstance(n.value, ast.Constant)
                and type(n.value.value) is str,
                "Computed enum",
            )
        else:
            name = n.name
            if isinstance(n, ast.ClassDef):
                check(not name.startswith("__"), "Unsupported nested class")
                class_body(n, env, depth + 1)
            else:
                check(
                    isinstance(n, FUNCTION)
                    and (
                        not name.startswith("__")
                        or not name.endswith("__")
                        or name in {"__init__", "__call__", "__repr__", "__getattr__"}
                    )
                    and (
                        not n.decorator_list
                        or dotted(one(n.decorator_list)) in {"staticmethod", "property"}
                    ),
                    "Unsupported class member",
                )
                signature(n, env)
                # Earlier class locals cannot replace an annotation, default or decorator.
                for item in (n.args, n.returns, *n.decorator_list):
                    if item:
                        check(
                            not any(
                                isinstance(x, ast.Name)
                                and (mangled(cls, x.id) != x.id or x.id in members)
                                for x in ast.walk(item)
                            ),
                            "Eager class shadowing",
                        )
        key = mangled(cls, name)
        check(key not in members, "Conflicting class binding")
        members.add(key)


class Program:
    """Analyze one snapshot in isolation. Only inspect the startup surface used by the node."""

    def __init__(self, snapshot, sid, extra, revision, reserved):
        self.rev = Revision(snapshot)
        self.sid = sid
        self.path, _, local = sid.partition("::")
        check(
            local.startswith("test_") and valid_name(local) and self.path in snapshot.files,
            "Unverified pytest node",
        )
        self.test = self.rev.definition(sid)
        check(isinstance(self.test, FUNCTION), "Unknown test definition")
        config, declared = _config(extra)
        _module_surface(self.rev, self.path, reserved)
        tree = _inventory(snapshot.files, config, revision)
        self.plugin, self.confs = _registration(self.rev, self.path, declared)
        self.manifest = dict(
            config=canonical_hash(config),
            source=canonical_hash(snapshot.files),
            tree=tree,
            registration="explicit" if declared else "literal",
            plugin=self.plugin,
            contract=DIGEST,
        )
        self.env = {}
        self.origins = {}
        self.refs = {}
        self.providers = {}
        self.exports = {}
        self.options = {}
        self.steps = []
        self.add("test", sid, self.test, "Isolated pytest node under the explicit runner contract.")
        for path in (self.plugin, *self.confs, self.path):
            self.load(path)
        check(self.env[self.path].get(local) is self.test, "Unknown test binding")
        check(
            not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(self.test)),
            "Generator test",
        )
        if declared:
            self.add(
                "activation",
                module(self.plugin),
                self.rev.tree(self.plugin).body[0],
                "Explicit -p " + declared + " with plugin autoload disabled.",
            )
        else:
            self.add(
                "activation",
                module("conftest.py"),
                self.env["conftest.py"]["pytest_plugins"],
                "Literal root declaration loads " + module_name(self.plugin) + ".",
            )
        for option, stmt in self.options.items():
            self.add(
                "registration",
                self.plugin + "::pytest_addoption",
                stmt,
                option + " is store_true, default False.",
            )
        arguments(self.test)
        if isinstance(self.test, ast.AsyncFunctionDef):
            check(
                dotted(one(self.test.decorator_list)) == "pytest.mark.asyncio",
                "Unscheduled coroutine",
            )
            self.add(
                "prerequisite",
                sid,
                self.test.decorator_list[0],
                "Strict pytest-asyncio driver and unmodified function loop required.",
            )
            self.add(
                "invocation",
                sid,
                self.test,
                "The driver runs the marked coroutine to its first suspension.",
            )
        else:
            check(not self.test.decorator_list, "Unknown test decoration")

    def add(self, phase, symbol, node, detail):
        check(len(self.steps) < 32, "Plugin evidence limit")
        self.steps.append(event(phase, symbol, node, detail))

    def _imports(self, node, path, stack):
        if isinstance(node, ast.Import):
            for a in node.names:
                check(a.name in MODULES, "Unsupported module")
                yield a.asname or a.name, a.name
            return
        check(
            node.module
            and node.level
            <= len(module_name(path).split(".")) - (not path.endswith("__init__.py")),
            "Unresolved import",
        )
        binds, mods = import_targets(node, path, self.rev.modules)
        source = mods[0]
        if source not in self.rev.modules:
            check(
                not node.level
                and len(binds) == len(node.names)
                and all(k in EXTERNAL for _, k in binds),
                "External import",
            )
            yield from binds
            return
        origin = self.rev.modules[source]
        self.load(origin, stack)
        for a in node.names:
            if a.name == "*":
                check(path.endswith("/__init__.py") and len(node.names) == 1, "Unbounded wildcard")
                for key in self.exports[origin]:
                    yield key, self.env[origin][key]
            else:
                value = self.env[origin][a.name]
                check(
                    not isinstance(value, FUNCTION) or not value.decorator_list,
                    "Imported fixture or decorated function",
                )
                yield a.asname or a.name, value

    def _function(self, fn, path, env):
        signature(fn, env)
        if fn.name == "pytest_addoption" and path == self.plugin:
            ordinary(fn)
            parser = one(arguments(fn))
            check(not fn.args.kwonlyargs and parser == "parser", "Incompatible hook signature")
            for stmt in body(fn):
                call = stmt.value
                check(
                    isinstance(stmt, ast.Expr)
                    and isinstance(call, ast.Call)
                    and dotted(call.func) == parser + ".addoption",
                    "Unsupported plugin hook",
                )
                opt = one_string(one(call.args))
                kw = {k.arg: k.value for k in call.keywords}
                check(
                    re.fullmatch(r"--[a-z][a-z0-9]{1,20}-(unlocked|remove)", opt)
                    and opt not in self.options
                    and len(kw) == len(call.keywords) == 3
                    and one_string(kw["action"]) == "store_true"
                    and kw["default"].value is False
                    and "%" not in one_string(kw["help"]),
                    "Unsupported plugin options",
                )
                self.options[opt] = stmt
        elif fn.decorator_list:
            d = one(fn.decorator_list)
            deco = d.func if isinstance(d, ast.Call) else d
            if dotted(deco) == "pytest.mark.asyncio" and d is deco:
                check(
                    env["pytest"] == "pytest"
                    and isinstance(fn, ast.AsyncFunctionDef)
                    and path == self.path,
                    "Competing async marker",
                )
            else:
                check(
                    (
                        dotted(deco) == "pytest.fixture"
                        and env["pytest"] == "pytest"
                        or isinstance(deco, ast.Name)
                        and env.get(deco.id) == "pytest.fixture"
                    )
                    and path in [self.plugin, self.path, *self.confs],
                    "Unsupported registration",
                )
                name, provider = fixture(fn, path, d)
                check(name not in self.providers, "Fixture override")
                self.providers[name] = provider

    def _constant(self, n, path, env):
        name = one(n.targets).id
        value = n.value
        if name == "__all__":
            check(isinstance(value, (ast.List, ast.Tuple)), "Dynamic wildcard")
            keys = tuple(map(one_string, value.elts))
            check(len(set(keys)) == len(keys) <= 32, "Conflicting exports")
            self.exports[path] = keys
        elif name == "pytest_plugins":
            check(path == "conftest.py", "Non-root registration")
        elif isinstance(value, ast.Call):
            v = one(value.args).args[1].func.value
            check(
                isinstance(v, ast.Name)
                and valid_name(v.id)
                and re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,6}){1,4}", one_string(env[v.id].value))
                and ast.unparse(value) == f"tuple(map(int, {v.id}.split('.')))",
                "Computed module value",
            )
        else:
            check(isinstance(value, ast.Constant), "Active module value")
        return name

    def load(self, path, stack=()):
        if path in self.env:
            return
        check(len(stack) < 10 and path not in stack, "Import cycle or depth")
        for p in package_chain(self.rev, path):
            if p not in stack:
                self.load(p, (*stack, path))
        env = {}
        # Grammar must also parse on the interpreter selected by the runner.
        ast.parse(self.rev.files[path], feature_version=(3, 11))
        _startup(self.rev.tree(path))
        for n in body(self.rev.tree(path)):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                pairs = self._imports(n, path, (*stack, path))
            else:
                if isinstance(n, ast.ClassDef):
                    class_body(n, env)
                    name = n.name
                elif isinstance(n, FUNCTION):
                    self._function(n, path, env)
                    name = n.name
                elif isinstance(n, ast.Assign):
                    name = self._constant(n, path, env)
                elif isinstance(n, ast.Pass):
                    continue
                else:
                    raise Blocked("Executable import prefix")
                self.refs[n] = path + "::" + name
                pairs = [(name, n)]
            for key, value in pairs:
                check(
                    key not in env
                    and key not in BUILTINS
                    and (not key.startswith("__") or key in {"__all__", "__version__"})
                    and (
                        not path.endswith("/__init__.py")
                        or module_name(path) + "." + key not in self.rev.modules
                    )
                    and (
                        not key.startswith(("setup_", "teardown_", "pytest_", "collect_ignore"))
                        or key == "pytest_plugins"
                        and isinstance(n, ast.Assign)
                        or key == "pytest_addoption"
                        and isinstance(n, ast.FunctionDef)
                        and path == self.plugin
                    )
                    and (key not in RESERVED or key.startswith("pytest_")),
                    "Competing module or runner binding",
                )
                env[key] = value
                self.origins[path, key] = n
        self.env[path] = env

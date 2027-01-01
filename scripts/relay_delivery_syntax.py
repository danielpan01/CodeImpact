"""Shared inert syntax and provenance for conditional request delivery."""

import ast
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from codeimpact.real_evaluate import blob_hash
from scripts.operation_record import digest
from scripts.runner_settings import RUNNER, compare, inventory

VERSION = "request-delivery-v2"
SHARED = [
    "exact captured modules installed with compatible external dependencies",
    "direct pytest invocation in isolation, successful collection and setup",
    "no ambient configuration, plugins, sibling state or import-time overrides",
    "framework construction, registration and synchronous request startup succeed",
]
CONDITIONS = {
    "pyramid": SHARED
    + [
        "Pyramid testing configurator commits queued actions when building its WSGI app",
        "WebTest calls that router's execution policy before any view dispatch",
        "request context creation and begin succeed, registration helpers return normally",
    ],
    "django": SHARED
    + [
        "pytest-django with initially unconfigured settings and a fresh test database",
        "legacy URL patterns, standard middleware and Client dispatch without interception",
        "compatible header bytes, and any PyJWT encode produces one ASCII field",
    ],
}
FAILURES = (
    ValueError,
    SyntaxError,
    LookupError,
    TypeError,
    AttributeError,
    RecursionError,
    OverflowError,
)


def need(condition):
    if not condition:
        raise ValueError("unresolved delivery step")


def unique(nodes):
    (item,) = nodes
    return item


def body(node):
    return node.body[1:] if ast.get_docstring(node) is not None else node.body


def literal(node):
    need(isinstance(node, ast.Constant))
    return node.value


def name(node):
    need(isinstance(node, ast.Name))
    return node.id


def dotted(node):
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + "." + node.attr
    return name(node)


def put(node):
    need(isinstance(node, ast.Assign))
    return unique(node.targets)


def call(node, func=None, n=0, allowed=()):
    need(isinstance(node, ast.Call) and len(node.args) == n)
    if func is not None:
        need(dotted(node.func) == func)
    keys = {item.arg: item.value for item in node.keywords}
    need(len(keys) == len(node.keywords) and keys.keys() <= set(allowed))
    return keys


def sent(stmt):
    need(isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call))
    return stmt.value


def params(fn, count=None, *, decorated=False, defaults=False, variadic=False):
    need(isinstance(fn, ast.FunctionDef) and (decorated or not fn.decorator_list))
    a = fn.args
    need(not (a.posonlyargs or a.kwonlyargs or fn.type_params or fn.returns))
    need(variadic or not (a.vararg or a.kwarg))
    need(defaults or not a.defaults)
    need(all(isinstance(v, ast.Constant) for v in a.defaults))
    need(not any(p.annotation for p in a.args))
    names = [p.arg for p in a.args]
    need(count is None or len(names) == count)
    need(len(set(names)) == len(names))
    return names


def mapping(node):
    need(isinstance(node, ast.Dict))
    result = {literal(k): v for k, v in zip(node.keys, node.values, strict=True)}
    need(len(result) == len(node.keys) and all(type(k) is str for k in result))
    return result


def declaration(scope, key, cls=ast.FunctionDef):
    return unique(n for n in body(scope) if isinstance(n, cls) and n.name == key)


def assignment(scope, key):
    return unique(n for n in body(scope) if isinstance(n, ast.Assign) and name(put(n)) == key)


def imports(scope):
    """Closed, explicit import bindings. Multiple imports of children share a root."""
    out = {}
    for n in body(scope):
        if not isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        for item in n.names:
            key = item.asname or item.name.partition(".")[0]
            need(key != "*")
            if isinstance(n, ast.ImportFrom):
                need(not n.level)
                value = n.module + "." + item.name
            else:
                value = item.name if item.asname else key
            need(key not in out or out[key] == value)
            out[key] = value
    return out


def scope_names(scope):
    names = set(imports(scope))
    for n in body(scope):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            key = n.name
            need(key not in {"__getattr__", "__getattribute__", "__init_subclass__"})
        else:
            key = name(put(n))
        need(key not in names and key not in {"pytest_plugins", "pytestmark", "__test__"})
        names.add(key)
    return names


def complete(files, settings):
    need(len(settings["texts"]) <= 256)
    need(sum(len(x) for x in settings["texts"].values()) <= 1_500_000)
    tree = settings["tree"]
    rows = tree["tree"]
    need(len(rows) <= 4096 and len({r["path"] for r in rows}) == len(rows))
    entries = {r["path"]: r for r in rows if r["path"].endswith(".py")}
    need(entries.keys() == files.keys())
    for path, source in files.items():
        raw = source.encode()
        row = entries[path]
        need(row["mode"] in {"100644", "100755"} and row["type"] == "blob")
        need((row["sha"], row["size"]) == (blob_hash(raw), len(raw)))
    return inventory(**settings)


def eligible(base, head, settings, adapter):
    need(settings.keys() == {"base", "head"} and adapter in CONDITIONS)
    need(max(len(base), len(head)) <= 128)
    need(sum(len(v) for f in (base, head) for v in f.values()) <= 1_500_000)
    b, h = complete(base, settings["base"]), complete(head, settings["head"])
    need(not any(v is None for t in (b, h) for v in t.values()))
    cfg = compare(b, h)
    # This is a direct pytest run. setup.py test commands and computed package
    # names have no authority here. The Django contract supplies one known plugin.
    need(not cfg.changes and cfg.status in ("supported", "unsupported"))
    for fact in cfg.open:
        need(
            adapter == "django"
            and (
                (fact.key == "plugin" and fact.value == "pytest-django")
                or (
                    fact.file == "setup.py"
                    and (fact.key, fact.value) in {("cmdclass", "test"), ("project name", "")}
                )
            )
        )
    for path in b.keys() | h.keys():
        if PurePosixPath(path).name in RUNNER or path == "setup.py":
            need(b.get(path) == h.get(path))
            text = b[path].lower()
            need(not any(x in text for x in ("django_settings_module", "pytest_addopts", "-p no:")))


class Index:
    """No target AST or state survives a request. Eliminate ambiguous layouts."""

    def __init__(self, files):
        self.by_path = {}
        self.modules = {}
        self.nodes = {}
        count = 0
        for path, text in sorted(files.items()):
            parts = PurePosixPath(path).parts
            need(path.endswith(".py") and not path.startswith("/") and ".." not in parts)
            key = path.removeprefix("src/")[:-3].removesuffix("/__init__").replace("/", ".")
            need(
                key not in self.modules
                and key.partition(".")[0]
                not in {
                    "pyramid",
                    "django",
                    "webtest",
                    "pytest",
                    "jwt",
                    "importlib",
                    "os",
                    "zope",
                }
            )
            tree = ast.parse(text)
            count += sum(1 for _ in ast.walk(tree))
            need(count <= 100_000)
            self.modules[key] = path
            self.by_path[path] = tree
        self.conf = unique(p for p in files if PurePosixPath(p).name == "conftest.py")

    def load(self, path):
        if path not in self.nodes:
            tree = self.by_path[path]
            scope_names(tree)
            for n in ast.walk(tree):
                need(
                    not isinstance(
                        n, (ast.Global, ast.Nonlocal, ast.NamedExpr, ast.AsyncFunctionDef)
                    )
                )
                if isinstance(n, ast.Name):
                    need(
                        n.id
                        not in {"globals", "locals", "vars", "setattr", "delattr", "exec", "eval"}
                    )
                if isinstance(n, ast.FunctionDef):
                    need(
                        not n.name.startswith(("setup_", "pytest_"))
                        or (path == self.conf and n.name == "pytest_configure")
                    )
            self.nodes[path] = tree
        return self.nodes[path]

    def module(self, key):
        path = self.modules[key]
        return path, self.load(path)

    def caller(self, sid):
        path, qualified = sid.split("::")
        need(str(PurePosixPath(path).with_name("conftest.py")) == self.conf)
        tree = self.load(path)
        parts = qualified.split(".")
        need(len(parts) in (1, 2) and parts[-1].startswith("test_"))
        cls = declaration(tree, parts[0], ast.ClassDef) if len(parts) == 2 else None
        if cls:
            scope_names(cls)
        fn = declaration(cls or tree, parts[-1])
        params(fn, 1)
        need(not any(isinstance(v, (ast.Yield, ast.YieldFrom)) for v in ast.walk(fn)))
        return path, tree, cls, fn


@dataclass
class Route:
    """Site objects stay revision-local. Only checked locations leave the engine."""

    adapter: str
    test: str
    method: str = ""
    route: str = ""
    application: str = ""
    endpoints: list = field(default_factory=list)
    allowed: set = field(default_factory=set)
    header: str = ""
    scheme: str = ""
    receivers: list = field(default_factory=list)
    sites: list = field(default_factory=list)

    def at(self, phase, owner, node):
        self.sites.append((phase, owner, node))

    def wire(self):
        path = []
        for phase, owner, node in self.sites:
            path.append(
                dict(
                    phase=phase,
                    owner=owner,
                    kind=type(node).__name__,
                    span=[node.lineno, node.col_offset, node.end_lineno, node.end_col_offset],
                    syntax=digest(ast.dump(node)),
                )
            )
        return dict(path=path, route=self.route, method=self.method, application=self.application)

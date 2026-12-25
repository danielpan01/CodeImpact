"""Source declarations for the offline HTTP query. No runtime imports of input."""

import ast
import tomllib
from http import HTTPStatus
from pathlib import PurePosixPath

from codeimpact.analyzer import import_targets, module_name
from codeimpact.arguments import Value, binding, literal
from codeimpact.partial_bindings import audit, dotted
from scripts.http_flow import ITEMS, MAX_CHARS, SOURCES
from scripts.postponed_imports import Unsupported, plain, require, span
from scripts.retry_contracts import FUNCTIONS

PACKAGES = {"httpx": "0.28.1", "pytest": "8.3.4", "pytest-asyncio": "0.25.2"}
EXTERNAL = {
    "asyncio",
    "collections",
    "datetime",
    "email",
    "enum",
    "functools",
    "http",
    "httpx",
    "logging",
    "pytest",
    "random",
    "sys",
    "time",
    "typing",
    "unittest",
}
BUILTINS = {
    "float",
    "frozenset",
    "int",
    "isinstance",
    "min",
    "next",
    "str",
    "tuple",
    "ValueError",
    "RuntimeError",
}
GENERICS = {
    "list",
    "tuple",
    "dict",
    "frozenset",
    *("typing." + n for n in ("Dict", "Final", "List", "Optional", "Tuple", "Type", "Union")),
    *(
        "collections.abc." + n
        for n in ("AsyncGenerator", "Callable", "Coroutine", "Generator", "Iterable", "Mapping")
    ),
}
TYPES = GENERICS | {
    "int",
    "float",
    "bool",
    "str",
    "bytes",
    "typing.Any",
    "http.HTTPStatus",
    "pytest.MonkeyPatch",
    "pytest.LogCaptureFixture",
    *("unittest.mock." + n for n in ("Mock", "MagicMock", "AsyncMock")),
    *(
        "httpx." + n
        for n in (
            "Response",
            "Request",
            "Client",
            "AsyncClient",
            "Headers",
            "HTTPError",
            "HTTPTransport",
            "AsyncHTTPTransport",
            "BaseTransport",
            "AsyncBaseTransport",
        )
    ),
}
MEMBERS = TYPES | {
    "enum.Enum",
    "functools.partial",
    "unittest.mock.call",
    "unittest.mock.patch",
    "email.utils.parsedate_to_datetime",
    "time.sleep",
    "asyncio.sleep",
    "httpx.TimeoutException",
    "httpx.NetworkError",
    "httpx.RemoteProtocolError",
}

BASES = {
    (),
    ("httpx.BaseTransport",),
    ("httpx.AsyncBaseTransport",),
    ("httpx.BaseTransport", "httpx.AsyncBaseTransport"),
    ("httpx.HTTPTransport",),
    ("httpx.AsyncHTTPTransport",),
}


def driver(metadata):
    require(isinstance(metadata, dict))
    text = metadata.get("uv.lock")
    require(isinstance(text, str) and 0 < len(text) <= 200_000)
    packages = tomllib.loads(text).get("package")
    require(isinstance(packages, list) and len(packages) <= 256)
    require(all(isinstance(p, dict) and isinstance(p.get("name"), str) for p in packages))
    for package, version in PACKAGES.items():
        require([p.get("version") for p in packages if p["name"] == package] == [version])


def where(sid, node):
    return [sid.split("::")[0], *span(node)]


def scalar(value):
    require(value.kind == "literal")
    return value.literal


def external(name):
    return Value("external", name=name)


def typed(expr, table):
    """Eager annotations may use bound types and passive standard generics only."""
    if expr is None:
        return
    if isinstance(expr, ast.Constant):
        require(expr.value is None or expr.value is Ellipsis or isinstance(expr.value, str))
        return
    subscript = isinstance(expr, ast.Subscript)
    root = dotted(expr.value if subscript else expr)
    require(root)
    name, _, attr = root.partition(".")
    if name in table:
        value = table[name]
        if value.kind != "external":
            require(not attr and not subscript and value.kind in {"class", "type", "enum"})
            return
        root = value.name + ("." + attr if attr else "")
    else:
        require(not attr)
    require(root in (GENERICS if subscript else TYPES))
    if subscript:
        args = expr.slice.elts if isinstance(expr.slice, ast.Tuple) else [expr.slice]
        require(0 < len(args) <= ITEMS)
        if root in {
            "typing.Final",
            "typing.List",
            "typing.Optional",
            "typing.Type",
            "collections.abc.Iterable",
        }:
            require(len(args) == 1)
        if root == "typing.Dict":
            require(len(args) == 2)
        for arg in args:
            typed(arg, table)


def fresh(name, table):
    require(
        name not in table
        and name not in BUILTINS
        and name not in {"setup_function", "setup_module", "pytestmark", "setUpModule"}
        and not name.startswith(("pytest_", "__"))
    )


def assignment(node):
    pair = binding(node)
    require(pair is not None)
    return pair


class Scope:
    """Resolve imports in declaration order and reject competing registration and writes."""

    def __init__(self, files):
        require(len(files) <= SOURCES and sum(map(len, files.values())) <= MAX_CHARS)
        self.modules = {module_name(p): p for p in sorted(files)}
        require(len(self.modules) == len(files))
        self.tables, self.bases, self.syntax, self.locals = {}, {}, {}, {}
        self.fixtures, self.generators, self.classes = {}, set(), {}
        self.trees = {}
        for path in sorted(files):
            require(not set(PurePosixPath(path[:-3]).parts) & EXTERNAL)
            tree = ast.parse(files[path], feature_version=(3, 10))
            require(
                not any(
                    isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr)) for n in ast.walk(tree)
                )
            )
            self.trees[path] = tree
        require(sum(sum(1 for _ in ast.walk(t)) for t in self.trees.values()) <= 20_000)
        for path in self.trees:
            self.table(path)

    def table(self, path):
        if path in self.tables:
            require(self.tables[path] is not None)
            return self.tables[path]
        self.tables[path] = None
        table = {}
        for node in self.trees[path].body:
            if plain(node):
                continue
            if isinstance(node, (ast.ImportFrom, ast.Import)):
                require(all(a.name != "*" for a in node.names))
                if isinstance(node, ast.ImportFrom):
                    require(node.module and node.level <= 1)
                    if node.level:
                        require("/" in path)
                for name, target in import_targets(node, path, self.modules)[0]:
                    fresh(name, table)
                    module, _, member = target.rpartition(".")
                    if target.split(".")[0] in EXTERNAL:
                        if isinstance(node, ast.ImportFrom):
                            require(target in MEMBERS)
                        else:
                            require(
                                all(
                                    a.name in EXTERNAL | {"unittest.mock", "collections.abc"}
                                    for a in node.names
                                )
                            )
                        table[name] = external(target)
                    else:
                        require(isinstance(node, ast.ImportFrom) and module in self.modules)
                        require(target not in self.modules)
                        table[name] = self.table(self.modules[module])[member]
                continue
            if isinstance(node, ast.If):
                # Python 3.10 takes the fallback only for the checked version guard.
                require(
                    ast.unparse(node.test) == "sys.version_info >= (3, 11)"
                    and table["sys"].name == "sys"
                    and len(node.orelse) == 1
                )
                node = node.orelse[0]
            name = (
                node.name if isinstance(node, (*FUNCTIONS, ast.ClassDef)) else assignment(node)[0]
            )
            if name == "__all__":
                require(isinstance(node, ast.Assign) and name not in table)
            else:
                fresh(name, table)
            sid = f"{path}::{name}"
            if isinstance(node, FUNCTIONS):
                table[name] = self.function(sid, node, table)
            elif isinstance(node, ast.ClassDef):
                table[name] = self.class_value(sid, node, table)
            else:
                expr = assignment(node)[1]
                if isinstance(node, ast.AnnAssign):
                    typed(node.annotation, table)
                if isinstance(expr, ast.Subscript):
                    typed(expr, table)
                    table[name] = Value("type")
                elif (
                    ast.unparse(expr) == "logging.getLogger(__name__)"
                    and table["logging"].name == "logging"
                ):
                    table[name] = Value("logger")
                else:
                    table[name] = self.constant(expr, table)
        self.tables[path] = table
        return table

    def constant(self, node, table):
        if isinstance(node, ast.Constant):
            require(type(node.value) in (int, bool, str, type(None)))
            return literal(node.value)
        if isinstance(node, (ast.List, ast.Tuple)):
            require(len(node.elts) <= ITEMS)
            return Value(
                type(node).__name__.lower(), items=tuple(self.constant(x, table) for x in node.elts)
            )
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            root = table[node.value.id]
            if root.kind == "enum":
                return root.fields[node.attr]
            require(root.kind == "external")
            if root.name == "http.HTTPStatus":
                return literal(HTTPStatus[node.attr].value)
            require(
                root.name == "httpx"
                and node.attr
                in {"TimeoutException", "NetworkError", "RemoteProtocolError", "HTTPError"}
            )
            return external(root.name + "." + node.attr)
        if isinstance(node, ast.Call):
            require(
                dotted(node.func) == "frozenset"
                and "frozenset" not in table
                and len(node.args) == 1
                and not node.keywords
            )
            seq = self.constant(node.args[0], table)
            require(seq.kind in {"tuple", "list"} and all(v.kind == "literal" for v in seq.items))
            return Value("frozenset", items=seq.items)
        raise Unsupported

    def class_value(self, sid, cls, table):
        require(not (cls.keywords or cls.decorator_list or cls.type_params))
        bases = []
        for expr in cls.bases:
            target = dotted(expr)
            require(target)
            name, _, rest = target.partition(".")
            base = table.get(name, external(name) if name in BUILTINS else None)
            require(base and base.kind == "external")
            bases.append(base.name + ("." + rest if rest else ""))
        enum = bases == ["str", "enum.Enum"]
        require(enum or tuple(bases) in BASES)
        self.bases[sid] = tuple(bases)
        result = Value("enum" if enum else "class", name=sid)
        for n in cls.body:
            if plain(n) or isinstance(n, ast.Pass):
                continue
            if isinstance(n, FUNCTIONS):
                require(not enum and not n.decorator_list)
                require(not n.name.startswith("__") or n.name == "__init__")
                name, value = n.name, self.function(sid + "." + n.name, n, table | result.fields)
            else:
                if isinstance(n, ast.AnnAssign):
                    typed(n.annotation, table | result.fields)
                name, expr = assignment(n)
                require(not name.startswith("_"))
                value = self.constant(expr, table | result.fields)
                if enum:
                    require(type(scalar(value)) is str and name == scalar(value))
            require(name not in result.fields and name not in BUILTINS)
            result.fields[name] = value
        self.classes[sid] = result
        return result

    def function(self, sid, fn, table):
        require(not fn.type_params and sid not in self.syntax)
        args = fn.args
        for param in (*args.posonlyargs, *args.args, *args.kwonlyargs, args.vararg, args.kwarg):
            if param:
                typed(param.annotation, table)
        typed(fn.returns, table)
        require(
            all(x is None or isinstance(x, ast.Constant) for x in args.defaults + args.kw_defaults)
        )
        if fn.decorator_list:
            require(table["pytest"].name == "pytest" and len(fn.decorator_list) == 1)
            marker = dotted(fn.decorator_list[0])
            if marker == "pytest.fixture":
                require(
                    isinstance(fn, ast.FunctionDef)
                    and fn.name not in self.fixtures
                    and fn.name != "monkeypatch"
                )
                self.fixtures[fn.name] = sid
            else:
                require(marker == "pytest.mark.asyncio" and isinstance(fn, ast.AsyncFunctionDef))
        for i, child in enumerate(fn.body):
            if isinstance(child, FUNCTIONS):
                require(not child.decorator_list and sid in self.fixtures.values())
                require(
                    not set(audit(fn.body[:i], local=True).counts)
                    & set(audit(fn.body[i + 1 :], local=True).counts)
                )
                self.function(sid + "." + child.name, child, table)
        self.syntax[sid] = fn
        self.locals[sid] = set(audit(fn.body, local=True).counts)
        if any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)):
            self.generators.add(sid)
        return Value("ref", name=sid)

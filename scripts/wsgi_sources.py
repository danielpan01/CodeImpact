"""Inert, request-local syntax and the conditional WSGI evidence vocabulary."""

import ast
import re
import warnings
from pathlib import PurePosixPath

from scripts.operation_record import digest
from scripts.relay_delivery_syntax import SHARED, body, complete
from scripts.relay_site import SIDES, coordinates, signature
from scripts.runner_settings import compare

VERSION = "wsgi-delivery-v1"
CONDITIONS = SHARED + [
    "pytest prepend imports, ordinary object allocation and isolated function fixtures",
    "WebTest TestApp dispatches a local path synchronously to exactly its supplied WSGI object",
    "standard WSGI environment and seekable form input, compatible legacy CGI when used",
    "no route, response, assertion or later submission is inferred",
]
EXTERNAL = {"pytest", "webtest", "cgi", "wsgiref", "builtins", "functools", "re"}
BANNED = {
    "pytestmark",
    "pytest_plugins",
    "__getattr__",
    "__getattribute__",
    "__init_subclass__",
    "__setattr__",
    "__get__",
    "__new__",
    "__test__",
    "__class__",
    "__del__",
    "__set_name__",
}
HOOKS = {
    "setup",
    "setup_function",
    "setup_module",
    "setUpModule",
    "setup_class",
    "setup_method",
    "tearDownModule",
    "load_tests",
}


class Open(ValueError):
    """First unestablished obligation."""


def require(ok, reason):
    if not ok:
        raise Open(reason)


def site(src, phase, owner, node):
    # Producer and verifier have separate trees for each side. Only the
    # immutable structural hash is shared across callers of the same node.
    if node not in src.signatures:
        src.signatures[node] = signature(node)
    return dict(
        phase=phase,
        owner=owner,
        kind=type(node).__name__,
        span=list(coordinates(node)),
        syntax=src.signatures[node],
    )


def path_id(path, name):
    return path + "::" + name


def wire(sid, pins, left, right):
    return dict(
        version=VERSION,
        test=sid,
        conditions=list(CONDITIONS),
        inputs=list(pins),
        base=left,
        head=right,
        operation=digest([pins[:2], left["path"][-1], right["path"][-1]]),
    )


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return dotted(node.value) + "." + node.attr
    raise Open("nonliteral attribute chain")


def function(fn, count):
    require(type(fn) is ast.FunctionDef, "synchronous function required")
    a = fn.args
    require(
        not (
            a.vararg
            or a.kwarg
            or a.kwonlyargs
            or a.posonlyargs
            or a.defaults
            or fn.type_params
            or fn.returns
            or any(x.annotation for x in a.args)
        ),
        "ambiguous arguments",
    )
    names = [x.arg for x in a.args]
    require(len(names) == len(set(names)) == count, "call arity")
    require(
        not any(
            isinstance(
                x, (ast.Yield, ast.YieldFrom, ast.Await, ast.NamedExpr, ast.Global, ast.Nonlocal)
            )
            for x in ast.walk(fn)
        ),
        "suspended or mutable scope",
    )
    return names


def ordinary(cls):
    require(
        isinstance(cls, ast.ClassDef)
        and not (cls.keywords or cls.decorator_list or cls.type_params)
        and (not cls.bases or (len(cls.bases) == 1 and dotted(cls.bases[0]) == "object")),
        "inherited or dynamic callback",
    )
    methods = {}
    for x in body(cls):
        if isinstance(x, ast.Pass):
            continue
        if (
            isinstance(x, ast.Assign)
            and len(x.targets) == 1
            and isinstance(x.targets[0], ast.Name)
            and x.targets[0].id == "__repr__"
            and isinstance(x.value, ast.Name)
            and x.value.id in methods
        ):
            continue
        require(
            type(x) is ast.FunctionDef and x.name not in BANNED and x.name not in methods,
            "dynamic or ambiguous method ownership",
        )
        require(
            not x.decorator_list or [dotted(d) for d in x.decorator_list] == ["property"],
            "unsupported descriptor",
        )
        methods[x.name] = x
    return methods


def method(methods, name, count):
    fn = methods.get(name)
    require(fn is not None and not fn.decorator_list, "missing or decorated callback")
    return fn, function(fn, count)


def immutable(node):
    if type(node) is ast.Constant and type(node.value) in (
        str,
        int,
        bytes,
        float,
        bool,
        type(None),
    ):
        return True
    if isinstance(node, (ast.List, ast.Tuple)):
        return all(immutable(v) for v in node.elts)
    if isinstance(node, ast.Dict):
        return all(immutable(v) for v in node.keys + node.values)
    return False


def plain_assignment(stmt):
    require(
        isinstance(stmt, ast.Assign)
        and len(stmt.targets) == 1
        and type(stmt.targets[0]) is ast.Name,
        "unsupported assignment",
    )
    return stmt.targets[0].id


def safe_url(text):
    require(
        type(text) is str
        and 0 < len(text) <= 256
        and re.fullmatch(r"/[A-Za-z0-9/_=&?.~-]*", text)
        and "//" not in text
        and ".." not in text
        and "." not in text.partition("?")[0].split("/")
        and text.count("?") <= 1,
        "nonlocal or unknown request URL",
    )
    return text


def forms(values):
    require(
        type(values) is dict
        and 0 < len(values) <= 16
        and all(
            type(x) is str and 0 < len(x) <= 256 and x.isascii() and x.isprintable()
            for item in values.items()
            for x in item
        ),
        "empty or unverified form input",
    )
    return digest(values)


def fixture(index, path, fn):
    if len(fn.decorator_list) != 1:
        return False
    d = fn.decorator_list[0]
    if isinstance(d, ast.Call):
        if d.args or d.keywords:
            return False
        d = d.func
    return index.external(path, d) == "pytest.fixture"


class Source:
    """Index only definite bindings. Scope order and import roots stay explicit."""

    def __init__(self, files):
        self.trees = {}
        self.signatures = {}
        self.initializers = {}
        self.modules = {}
        self.imports = {}
        self.bindings = {}
        self.decorators = []
        count = 0
        for p, source in sorted(files.items()):
            parts = PurePosixPath(p).parts
            require(
                0 < len(parts) <= 12
                and not p.startswith("/")
                and ".." not in parts
                and p == str(PurePosixPath(p))
                and p.endswith(".py")
                and "\\" not in p,
                "unsafe layout",
            )
            mod = p.removeprefix("src/")[:-3].removesuffix("/__init__").replace("/", ".")
            require(
                mod not in self.modules
                and all(x.isidentifier() for x in mod.split("."))
                and not set(mod.split(".")) & EXTERNAL,
                "ambiguous module root",
            )
            self.modules[mod] = p
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", SyntaxWarning)
                tree = ast.parse(source)
            count += sum(1 for _ in ast.walk(tree))
            require(count <= 100000, "syntax budget")
            self.trees[p] = tree
        for p, tree in self.trees.items():
            self.index(p, tree)
        for p, tree in self.trees.items():
            self.startup(p, tree)
        require(len(self.decorators) <= 32, "registration budget")

    def index(self, p, tree):
        names = self.bindings[p] = {}
        self.imports[p] = {}

        def put(key, node):
            require(
                key not in names
                and key not in BANNED
                and key
                not in {
                    "list",
                    "object",
                    "property",
                    "staticmethod",
                    "classmethod",
                    "type",
                    "str",
                    "__builtins__",
                    "setattr",
                    "__debug__",
                }
                and not key.startswith("pytest_"),
                "ambiguous or shadowed module binding",
            )
            names[key] = node

        for n in body(tree):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                for alias in n.names:
                    key = alias.asname or alias.name.split(".")[0]
                    require(
                        "setup" not in (getattr(n, "module", None) or "").split(".")
                        and "setup" not in alias.name.split(".")
                        or p == "setup.py",
                        "packaging import",
                    )
                    require(key != "*", "wildcard import")
                    put(key, n)
                    self.imports[p][key] = (alias, n)
            elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                require(n.name not in HOOKS, "runner setup hook")
                put(n.name, n)
            elif isinstance(n, ast.Assign):
                if (
                    len(n.targets) == 1
                    and isinstance(n.targets[0], ast.Tuple)
                    and immutable(n.value)
                ):
                    for item in n.targets[0].elts:
                        require(isinstance(item, ast.Name), "mutable unpacking")
                        put(item.id, n)
                else:
                    put(plain_assignment(n), n)
            elif isinstance(n, ast.Try):
                require(
                    not n.orelse
                    and not n.finalbody
                    and len(n.handlers) == 1
                    and len(n.body) == len(n.handlers[0].body) == 1
                    and all(
                        isinstance(x, ast.ImportFrom)
                        and x.module in ("http.cookies", "Cookie")
                        and not x.level
                        and len(x.names) == 1
                        and x.names[0].name == "SimpleCookie"
                        and not x.names[0].asname
                        for x in (n.body[0], n.handlers[0].body[0])
                    )
                    and ast.unparse(n.handlers[0].type) in ("ImportError", "(ImportError,)")
                    and n.handlers[0].name is None,
                    "conditional import or setup",
                )
                put("SimpleCookie", n)
            elif (
                p == "setup.py"
                and isinstance(n, ast.Expr)
                and isinstance(n.value, ast.Call)
                and dotted(n.value.func) == "setup"
            ):
                continue
            else:
                require(isinstance(n, ast.Pass), "unsupported import-time statement")

    def external(self, p, expr):
        try:
            first, *tail = dotted(expr).split(".")
        except Open:
            return ""
        match = self.imports[p].get(first)
        if not match:
            return ""
        a, n = match
        if isinstance(n, ast.ImportFrom):
            if n.level:
                return ""
            root = n.module + "." + a.name
        else:
            root = a.name if a.asname else first
        return ".".join([root, *tail])

    def module(self, p, n):
        key = n.module or ""
        if n.level:
            require(n.level == 1, "relative import depth")
            parent = PurePosixPath(p).parent
            mod = str(parent).removeprefix("src/").replace("/", ".")
            key = mod + "." + key
            require(str(parent / "__init__.py") in self.trees, "relative import without package")
        else:
            require(key, "empty import")
        roots = {key}
        if not n.level:
            parent = PurePosixPath(p).parent
            if str(parent) != "." and str(parent / "__init__.py") not in self.trees:
                roots.add(str(parent).replace("/", ".") + "." + key)
        paths = {self.modules[k] for k in roots if k in self.modules}
        require(len(paths) == 1, "missing or competing import root")
        return next(iter(paths))

    def startup(self, p, tree):
        if p == "setup.py":
            require(
                not any(
                    isinstance(x, ast.FunctionDef) and x.name.startswith("test_") for x in tree.body
                ),
                "setup module test",
            )
            return
        # Method parameter spelling is immaterial. Restrict direct attribute
        # writes to syntactic receivers. The later prefix walk handles aliasing.
        own_writes = {
            node
            for cls in tree.body
            if isinstance(cls, ast.ClassDef)
            for fn in cls.body
            if isinstance(fn, ast.FunctionDef) and fn.args.args
            for node in ast.walk(fn)
            if isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == fn.args.args[0].arg
        }
        for n in ast.walk(tree):
            require(
                not isinstance(n, (ast.Global, ast.Nonlocal, ast.NamedExpr, ast.AsyncFunctionDef)),
                "unbounded mutation or asynchronous scope",
            )
            if isinstance(n, ast.Name):
                require(
                    n.id not in {"globals", "locals", "vars", "monkeypatch", "exec", "delattr"},
                    "dynamic namespace or patch",
                )
            if isinstance(n, ast.Attribute) and isinstance(n.ctx, (ast.Store, ast.Del)):
                require(
                    (n in own_writes or isinstance(n.value, ast.Subscript))
                    and n.attr not in BANNED,
                    "nonlocal attribute mutation",
                )
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "setattr":
                require(
                    len(n.args) == 3 and ast.unparse(n.args[0]) == "self" and not n.keywords,
                    "external setattr",
                )
        for n in body(tree):
            if isinstance(n, ast.ClassDef):
                require(
                    not (n.keywords or n.decorator_list or n.type_params)
                    and all(
                        isinstance(x, ast.Name)
                        and (
                            x.id in {"object", "Exception"}
                            or isinstance(self.bindings[p].get(x.id), ast.ClassDef)
                            and self.bindings[p][x.id].lineno < n.lineno
                        )
                        for x in n.bases
                    ),
                    "class creation effects",
                )
                for stmt in body(n):
                    if isinstance(stmt, ast.FunctionDef):
                        require(stmt.name not in BANNED, "dynamic class attribute")
                        self.defaults(stmt)
                        require(
                            not stmt.decorator_list
                            or [dotted(x) for x in stmt.decorator_list] == ["property"],
                            "unverified method decorator",
                        )
                    elif isinstance(stmt, ast.Assign):
                        plain_assignment(stmt)
                        require(
                            isinstance(stmt.value, (ast.Name, ast.Attribute))
                            or immutable(stmt.value),
                            "class body effect",
                        )
                    else:
                        require(isinstance(stmt, ast.Pass), "class body execution")
            if isinstance(n, ast.FunctionDef):
                self.defaults(n)
                if n.decorator_list and not fixture(self, p, n):
                    self.decorators.append((p, n))
            if isinstance(n, ast.Assign):
                v = n.value
                if isinstance(v, ast.Name):
                    self.startup_owner(p, v.id, n.lineno)
                    continue
                if immutable(v):
                    continue
                require(isinstance(v, ast.Call), "dynamic initialization")
                if self.external(p, v.func) == "re.compile":
                    require(
                        not v.keywords
                        and len(v.args) == 1
                        and all(
                            isinstance(
                                x, (ast.Name, ast.Tuple, ast.Load, ast.Constant, ast.BinOp, ast.Mod)
                            )
                            for x in ast.walk(v.args[0])
                        ),
                        "dynamic regex setup",
                    )
                    continue
                require(
                    isinstance(v.func, ast.Name) and not v.args and not v.keywords,
                    "unverified module allocation",
                )
                owner = self.startup_owner(p, v.func.id, n.lineno)
                require(isinstance(owner, ast.ClassDef), "unknown startup factory")
                audit_initializer(owner)

    def startup_owner(self, p, key, line):
        for _ in range(12):
            node = self.bindings[p].get(key)
            require(node is not None, "unverified startup binding")
            require(node.lineno < line, "use before initialization")
            line = node.lineno
            if type(node) is ast.ImportFrom:
                key = self.imports[p][key][0].name
                p = self.module(p, node)
                line = float("inf")
            elif type(node) is ast.Assign and type(node.value) is ast.Name:
                key = node.value.id
            else:
                return node
        raise Open("startup binding depth")

    def defaults(self, n):
        a = n.args
        require(
            not n.type_params
            and not n.returns
            and not any(
                x.annotation
                for x in (*a.args, *a.kwonlyargs, *a.posonlyargs, a.vararg, a.kwarg)
                if x
            )
            and all(
                immutable(d)
                or isinstance(d, ast.Attribute)
                and dotted(d).startswith("simple_server.")
                for d in (*a.defaults, *a.kw_defaults)
            ),
            "eager annotation or default",
        )


def lexical(fn, names, fixture_params=False):
    """An assignment after a call still makes its name local in Python."""
    forbidden = set(names) | {"list"}
    if not fixture_params:
        require(not forbidden.intersection(x.arg for x in fn.args.args), "parameter shadows global")
    for node in ast.walk(fn):
        if type(node) is ast.Name and type(node.ctx) in (ast.Store, ast.Del):
            require(node.id not in forbidden, "lexical rebinding")
        if node is not fn and isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            require(node.name not in forbidden, "nested definition shadow")
        require(
            not isinstance(
                node, (ast.Import, ast.ImportFrom, ast.ExceptHandler, ast.Match, ast.TypeAlias)
            ),
            "unsupported lexical binding",
        )


def audit_initializer(cls):
    """No external state writes in a zero-argument module allocation."""
    methods = ordinary(cls)
    if "__init__" not in methods:
        return
    fn, (this,) = method(methods, "__init__", 1)
    for stmt in body(fn):
        if type(stmt) is ast.Pass:
            continue
        for node in ast.walk(stmt):
            if isinstance(node, ast.Assign):
                require(len(node.targets) == 1, "startup unpacking")
                t = node.targets[0]
                if type(t) is ast.Name:
                    require(
                        t.id != this
                        and isinstance(node.value, ast.BinOp)
                        and isinstance(node.value.op, ast.Mod)
                        and isinstance(node.value.left, ast.Constant)
                        and type(node.value.left.value) is str,
                        "initializer local alias",
                    )
                else:
                    require(
                        type(t) is ast.Attribute
                        and dotted(t.value) == this
                        and t.attr not in methods
                        and not t.attr.startswith("__")
                        and (
                            immutable(node.value)
                            or isinstance(node.value, ast.DictComp)
                            or type(node.value) is ast.Attribute
                            and dotted(node.value) == "httplib.responses"
                        ),
                        "external initialization or borrowed state",
                    )
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                require(
                    ast.unparse(node) in {"from http.server import HTTPStatus", "import httplib"},
                    "constructor import",
                )
            if type(node) is ast.For:
                require(
                    type(node.target) is ast.Tuple
                    and all(type(x) is ast.Name and x.id != this for x in node.target.elts)
                    and isinstance(node.iter, ast.Call)
                    and isinstance(node.iter.func, ast.Attribute)
                    and isinstance(node.iter.func.value, ast.Attribute)
                    and dotted(node.iter.func.value.value) == this,
                    "startup loop",
                )
            if isinstance(node, ast.DictComp):
                (g,) = node.generators
                require(
                    dotted(g.iter) == "HTTPStatus"
                    and type(g.target) is ast.Name
                    and not g.ifs
                    and not g.is_async
                    and all(
                        type(x) is ast.Attribute
                        and dotted(x.value) == g.target.id
                        and x.attr in ("value", "phrase")
                        for x in [node.key, node.value]
                    ),
                    "dynamic startup enumeration",
                )
            if isinstance(node, ast.stmt):
                require(
                    isinstance(
                        node, (ast.Assign, ast.Try, ast.For, ast.Import, ast.ImportFrom, ast.Expr)
                    ),
                    "unsupported startup effect",
                )
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name):
                    require(
                        f.id == "setattr"
                        and len(node.args) == 3
                        and all(isinstance(a, ast.Name) for a in node.args)
                        and node.args[0].id == this
                        and not node.keywords,
                        "startup mutator",
                    )
                else:
                    require(
                        isinstance(f, ast.Attribute)
                        and f.attr in {"replace", "items", "upper"}
                        and all(isinstance(x, ast.Constant) for x in node.args)
                        and not node.keywords
                        and (
                            f.attr != "items"
                            or type(f.value) is ast.Attribute
                            and dotted(f.value.value) == this
                        ),
                        "opaque startup constructor",
                    )
            require(
                not isinstance(node, (ast.Delete, ast.AugAssign, ast.With, ast.Raise)),
                "startup side effect",
            )


def prepare(base, head, settings):
    require(type(settings) is dict and set(settings) == set(SIDES), "missing runner evidence")
    require(
        len(base) <= 128
        and len(head) <= 128
        and sum(len(x) for f in (base, head) for x in f.values()) <= 1500000,
        "snapshot budget",
    )
    b, h = (complete(f, settings[s]) for s, f in zip(SIDES, (base, head), strict=True))
    require(
        not any(v is None for t in (b, h) for v in t.values())
        and all(settings[s]["tree"].get("truncated") is False for s in SIDES),
        "incomplete runner inventory",
    )
    result = compare(b, h)
    require(
        result.status == "supported" and not result.changes and not result.open, "runner ambiguity"
    )
    return (Source(base), Source(head)), [digest(f) for f in (base, head, settings)]

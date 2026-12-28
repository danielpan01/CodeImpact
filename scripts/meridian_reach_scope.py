"""Forward, closed module writes for public helper calls. No target execution."""

import ast
import sys
import tomllib
from dataclasses import dataclass

from codeimpact.real_evaluate import require
from scripts.atlas_core import module, name, only
from scripts.meridian_reach_contract import (
    BUILTINS,
    FRAMEWORK,
    LIBRARIES,
    MODULES,
    RESERVED,
    Reference,
)
from scripts.prism_reach import literal


@dataclass(frozen=True)
class Export:
    value: object
    # Provenance of the imported value, consumer first.
    sources: tuple = ()


def header(expr, scope):
    if expr is None or isinstance(expr, ast.Constant) and expr.value is None:
        return
    if isinstance(expr, ast.Name):
        if expr.id in scope:
            ref = scope[expr.id].value
            require(
                isinstance(ref, Reference)
                and (ref.key.startswith("typing.") or "::" in ref.key)
                and ref.key not in {"typing.Union", "typing.Optional"},
                "Unknown annotation owner",
            )
        else:
            require(expr.id in BUILTINS - {"hasattr", "range"}, "Unresolved annotation")
        return
    require(isinstance(expr, ast.Subscript), "Unsupported type expression")
    owner = scope[name(expr.value)].value.key
    if owner == "typing.Optional":
        header(expr.slice, scope)
    elif owner == "typing.Union":
        require(
            isinstance(expr.slice, ast.Tuple) and 2 <= len(expr.slice.elts) <= 8, "Unknown union"
        )
        for item in expr.slice.elts:
            header(item, scope)
    else:
        require(
            owner == "typing.Callable" and isinstance(expr.slice, ast.Tuple),
            "Unknown type constructor",
        )
        args, result = expr.slice.elts
        require(isinstance(args, ast.List) and len(args.elts) <= 8, "Dynamic callable type")
        for expr in [*args.elts, result]:
            header(expr, scope)


def legal(n, depth=0, *, inside=False, loops=0):
    """Reject obvious syntax invalid at compile time without compiling target code."""
    require(
        depth < 20
        and not isinstance(
            n,
            (
                ast.Nonlocal,
                ast.Global,
                ast.AsyncFunctionDef,
                ast.Await,
                ast.AsyncFor,
                ast.AsyncWith,
                ast.Match,
                ast.TryStar,
                ast.TypeAlias,
                ast.Yield,
                ast.YieldFrom,
            ),
        ),
        "Unknown lexical scope or context",
    )
    # CPython rewrites private class identifiers even in nested lexical scopes.
    # Exclude them and implicit class cells before resolving any lexical alias.
    for key, ident in ast.iter_fields(n):
        if key in {"name", "asname", "arg", "attr", "id", "module"} and isinstance(ident, str):
            require(
                all(
                    not part.startswith("__")
                    or part in {"__init__", "__call__", "__all__"}
                    or key == "attr"
                    and part in {"__name__", "__doc__"}
                    or part == "__name__"
                    and isinstance(n, ast.Name)
                    and isinstance(n.ctx, ast.Load)
                    for part in ident.split(".")
                ),
                "Private or compiler-owned name",
            )
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
        require(not n.type_params, "Unsupported type parameter scope")
    if isinstance(n, ast.With):
        require(len(n.items) == 1, "Stacked contexts")
    if isinstance(n, ast.Starred):
        require(isinstance(n.ctx, ast.Load), "Starred target")
    if isinstance(n, ast.Try):
        require(all(h.type is not None for h in n.handlers[:-1]), "Early catch-all")
        depth += 3  # Reserve block slots for nested handlers and finally.
    if isinstance(n, (ast.Return, ast.NamedExpr)):
        require(inside, "Invalid expression context")
    if isinstance(n, (ast.Continue, ast.Break)):
        require(loops, "Invalid loop control")
    if isinstance(n, ast.ImportFrom):
        require(n.module != "__future__", "Future import")
        require(depth == 1 or all(a.name != "*" for a in n.names), "Non-module wildcard")
    if isinstance(n, ast.comprehension):
        require(not n.is_async, "Async comprehension")
    body_nodes = set(n.body) if isinstance(n, (ast.For, ast.While)) else set()
    for child in ast.iter_child_nodes(n):
        if isinstance(child, ast.Starred):
            require(isinstance(n, ast.Call) and child in n.args, "Unsupported star context")
        if isinstance(child, ast.NamedExpr):
            require(isinstance(n, ast.If) and child is n.test, "Unscoped assignment expression")
        if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and isinstance(child, ast.stmt):
            legal(child, depth + 1, inside=isinstance(n, ast.FunctionDef))
        else:
            loop = child in body_nodes
            legal(child, depth + 1, inside=inside, loops=loops + int(loop))


def declaration(n, scope, *, member=False, provider=False):
    require(not n.type_params, "Generic declaration")
    if n.decorator_list and not provider:
        d = only(n.decorator_list)
        require(member and name(d) == "property" and "property" not in scope, "Unknown decorator")
    args = n.args
    for arg in [*args.args, *args.posonlyargs, *args.kwonlyargs, args.vararg, args.kwarg]:
        if arg:
            header(arg.annotation, scope)
    header(n.returns, scope)
    for d in [*args.defaults, *args.kw_defaults]:
        if d and not (isinstance(d, ast.Dict) and not d.keys):
            literal(d)


def declared_class(cls, scope):
    require(
        not (cls.keywords or cls.type_params) and len(cls.bases) <= 1, "Dynamic class ownership"
    )
    kind = "class"
    if cls.bases:
        parent = only(cls.bases)
        if isinstance(parent, ast.Name) and parent.id == "Exception" and "Exception" not in scope:
            kind = "exception"
        else:
            if isinstance(parent, ast.Attribute):
                key = scope[name(parent.value)].value.key + "." + parent.attr
            else:
                key = scope[name(parent)].value.key
            require(key == "unittest.TestCase", "Unresolved class base")
            kind = "testcase"
    if cls.decorator_list:
        d = only(cls.decorator_list)
        require(
            kind == "class" and scope[name(d)].value == Reference("dataclasses.dataclass"),
            "Class decorator",
        )
        kind = "record"
    members = set()
    for stmt in cls.body:
        if (
            isinstance(stmt, ast.Pass)
            or isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Constant)
        ):
            continue
        if isinstance(stmt, ast.FunctionDef):
            key = stmt.name
            require(
                kind != "record"
                and (kind != "testcase" or key == "setUp" or not key.startswith(FRAMEWORK)),
                "Setup, override or unknown lifecycle",
            )
            require(
                key
                not in {
                    "__new__",
                    "__getattr__",
                    "__getattribute__",
                    "__setattr__",
                    "__set_name__",
                    "__del__",
                    "__init_subclass__",
                },
                "Dynamic class behavior",
            )
            declaration(stmt, scope, member=kind == "class")
        elif isinstance(stmt, ast.AnnAssign):
            key = name(stmt.target)
            require(kind == "record" and not key.startswith("_"), "Unsupported class field")
            header(stmt.annotation, scope)
            literal(stmt.value)
        else:
            require(isinstance(stmt, ast.Assign) and kind == "testcase", "Active class body")
            key = name(only(stmt.targets))
            require(key == "maxDiff" and literal(stmt.value) is None, "Unknown instance lookup")
        require(
            key not in members and key not in scope and key not in BUILTINS | {"property"},
            "Competing class name",
        )
        members.add(key)
    return kind


class Public:
    """One initialized package, pure module exports, no pending package reads."""

    def __init__(self, rev, entry, extra):
        from scripts import meridian_ownership

        for file in sorted(rev.files):
            meridian_ownership.source_text(rev.files[file])
        self.rev = rev
        self.entry = entry
        self.active = set()
        self.loading = {}
        self.modules = {}
        self.classes = {}
        self.providers = set()
        self.public = {}
        self.count = 0
        self.paths = {}
        self.root = self.native = ""
        self.used_native = False
        if extra and "pyproject.toml" in extra:
            raw = extra["pyproject.toml"]
            require(len(raw) <= 8192, "Build metadata bound")
            cfg = tomllib.loads(raw)
            if cfg.get("build-system", {}).get("build-backend") == "maturin":
                spec = cfg["tool"]["maturin"]
                self.root = spec["python-source"]
                self.native = spec["module-name"]
                require(
                    self.root.isidentifier()
                    and self.root != "src"
                    and len(self.native.split(".")) == 2
                    and all(k.isidentifier() for k in self.native.split(".")),
                    "Unknown extension layout",
                )
        for p in sorted(rev.files):
            parts = p[:-3].split("/")
            require(all(x.isidentifier() for x in parts), "Unresolved path ownership")
            if parts[0] == "src" or self.root and parts[0] == self.root:
                parts.pop(0)
            if parts and parts[-1] == "__init__":
                parts.pop()
            key = ".".join(parts)
            require(
                key and key != self.native and key not in self.paths, "Conflicting source roots"
            )
            self.paths[key] = p
        require(
            not any(p.endswith("conftest.py") for p in rev.files), "Fixture setup is not closed"
        )
        ambient = sys.stdlib_module_names | {"__main__", "_pytest", "pytest"}
        for k, p in self.paths.items():
            require(
                k.split(".")[0] not in ambient,
                "Possible library shadow",
            )
            if "/" in entry and p.startswith(entry.rsplit("/", 1)[0] + "/"):
                nearby = p.removeprefix(entry.rsplit("/", 1)[0] + "/").removesuffix(".py")
                if "/" not in nearby or nearby.endswith("/__init__"):
                    target = nearby.removesuffix("/__init__")
                    require(
                        target not in ambient and target not in self.paths,
                        "Local import competition",
                    )
        for p in sorted(rev.files):
            if p.endswith("/__init__.py") and entry.startswith(p[:-11]):
                require(
                    all(
                        isinstance(n, ast.Pass)
                        or isinstance(n, ast.Expr)
                        and isinstance(n.value, ast.Constant)
                        for n in rev.tree(p).body
                    ),
                    "Test package startup",
                )
        self.load(entry)

    def put(self, scope, key, value):
        if self.active:
            self.count += 1
        require(
            self.count <= 256
            and key not in scope
            and key not in RESERVED | BUILTINS
            and not key.startswith("pytest_"),
            "Reserved, duplicate or excessive module write",
        )
        scope[key] = value

    def load(self, path):
        if path in self.modules:
            return
        require(path not in self.active and len(self.active) < 6, "Recursive import")
        self.active.add(path)
        if self.root and path.startswith(self.root + "/"):
            require(
                path.startswith(self.root + "/" + self.native.partition(".")[0] + "/"),
                "Unverified Python root",
            )
            self.used_native = True
        scope = self.loading[path] = {}
        from scripts import meridian_ownership

        tree = self.rev.tree(path)
        meridian_ownership.startup(tree)
        legal(tree)
        for n in tree.body:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                self.request(n, path, scope)
            elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                sid = path + "::" + n.name
                if isinstance(n, ast.FunctionDef):
                    if path == self.entry and n.decorator_list:
                        d = only(n.decorator_list)
                        if isinstance(d, ast.Attribute):
                            value = scope[name(d.value)].value.key + "." + d.attr
                        else:
                            value = scope[name(d)].value.key
                        require(
                            value == "pytest.fixture"
                            and not n.name.startswith(("test_", "_"))
                            and n.name != "request",
                            "Opaque fixture",
                        )
                        self.providers.add(sid)
                    declaration(n, scope, provider=sid in self.providers)
                else:
                    self.classes[sid] = declared_class(n, scope)
                self.put(scope, n.name, Export(Reference(sid)))
            elif isinstance(n, ast.Assign):
                dest = name(only(n.targets))
                if dest == "__all__":
                    require(
                        path not in self.public
                        and isinstance(n.value, (ast.List, ast.Tuple))
                        and len(n.value.elts) <= 32,
                        "Dynamic export inventory",
                    )
                    self.public[path] = tuple(map(literal, n.value.elts))
                elif isinstance(n.value, ast.Name):
                    source = scope[n.value.id]
                    self.put(scope, dest, Export(source.value, ((path, n, dest),) + source.sources))
                else:
                    self.put(scope, dest, Export(literal(n.value)))
            elif isinstance(n, ast.If):
                test = n.test
                require(
                    not n.orelse
                    and isinstance(test, ast.Compare)
                    and name(test.left) == "__name__"
                    and isinstance(only(test.ops), ast.Eq)
                    and literal(only(test.comparators)) == "__main__",
                    "Active initializer",
                )
            else:
                require(
                    isinstance(n, ast.Pass)
                    or isinstance(n, ast.Expr)
                    and isinstance(n.value, ast.Constant),
                    "Unclosed initializer",
                )
        if path in self.public:
            keys = self.public[path]
            require(len(keys) == len(set(keys)) and set(keys) <= scope.keys(), "Unowned export")
        self.modules[path] = scope
        self.active.remove(path)

    def request(self, n, path, scope, *, local=False):
        require(len(n.names) <= 32, "Import width")
        if isinstance(n, ast.Import):
            for alias in n.names:
                require("." not in alias.name, "Dotted import may replace parent")
                if alias.name in MODULES:
                    origin = alias.name
                else:
                    origin = module(self.provider(alias.name, path, local))
                name_ = alias.asname or alias.name
                self.put(scope, name_, Export(Reference(origin), ((path, n, name_),)))
            return
        origin = n.module
        if n.level:
            require(
                n.level == 1 and "/" in path and origin,
                "Unresolved relative import",
            )
            origin = path.split("/")[-2] + "." + origin
        require(origin and origin.count(".") <= 1, "Unknown package depth")
        if origin in self.paths and not (
            self.native and len(n.names) == 1 and origin + "." + n.names[0].name == self.native
        ):
            source = self.provider(origin, path, local)
            provider = self.modules[source]
            if n.names[0].name == "*":
                require(
                    not source.endswith("/__init__.py") or source in self.public,
                    "Implicit package wildcard",
                )
                keys = self.public.get(source, [k for k in provider if not k.startswith("_")])
                items = [(k, k) for k in keys]
            else:
                items = [(a.name, a.asname or a.name) for a in n.names]
            require(len(items) <= 32, "Export width")
            for remote, key in items:
                value = provider[remote]
                self.put(scope, key, Export(value.value, ((path, n, key),) + value.sources))
            return
        for a in n.names:
            target = origin + "." + a.name
            require(
                target in LIBRARIES
                or (
                    self.used_native
                    and target == self.native
                    and self.paths.get(origin) in self.active
                    and path != self.paths[origin]
                    and a.name not in self.loading[self.paths[origin]]
                ),
                "Unverified external package",
            )
            self.put(scope, a.asname or a.name, Export(Reference(target)))

    def provider(self, origin, path, local):
        if "." in origin:
            parent, child = origin.split(".")
            require(
                self.paths[parent] in self.active
                and self.paths[parent].endswith("/__init__.py")
                and not local
                and child not in self.loading[self.paths[parent]],
                "Indirect package publication",
            )
            require(
                self.paths[origin] == path.rpartition("/")[0] + "/" + child + ".py",
                "Missing submodule owner",
            )
        else:
            require(path == self.entry, "Only consumer and explicit child imports")
        source = self.paths[origin]
        require(not local or source in self.modules, "Function-local startup is not established")
        self.load(source)
        return source

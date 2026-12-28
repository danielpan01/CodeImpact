"""Independent evidence consumer. Rebuild import ownership from the consumer file.

This pass constructs each namespace as a list of destinations and origins,
then chases import slots back to declarations. No producer indexes, timelines
or acceptance flags enter the audit.
"""

import ast
import sys
import tomllib
from pathlib import PurePosixPath

from codeimpact.real_evaluate import require
from scripts.meridian_reach_contract import (
    BUILTINS,
    FRAMEWORK,
    LIBRARIES,
    MODULES,
    RESERVED,
    Reference,
)
from scripts.prism_reach_check import fixed, valid


class Owners:
    def __init__(self, files, entry, extra):
        valid(0 < len(files) <= 32 and sum(map(len, files.values())) <= 150000)
        from scripts import meridian_recheck

        for file in sorted(files):
            meridian_recheck.decoding(files[file])
        self.files = files
        self.entry = entry
        self.native = None
        self.prefix = None
        self.external = False
        self.fixtures = {}
        self.classes = {}
        self.nodes = {}
        self.index = {}
        self.keys = {}
        self.bindings = {}
        self.public = {}
        self.open = []
        self.budget = 30000
        self.width = 0
        if extra and "pyproject.toml" in extra:
            raw = extra["pyproject.toml"]
            valid(len(raw) <= 8192)
            parsed = tomllib.loads(raw)
            if parsed.get("build-system", {}).get("build-backend") == "maturin":
                build = parsed["tool"]["maturin"]
                self.prefix = build["python-source"]
                self.native = build["module-name"]
                valid(
                    self.prefix != "src"
                    and self.prefix.isidentifier()
                    and self.native.count(".") == 1
                    and all(k.isidentifier() for k in self.native.split("."))
                )
        libs = frozenset({*sys.stdlib_module_names, "pytest", "_pytest", "__main__"})
        for p in files:
            file = PurePosixPath(p)
            valid(file.name != "conftest.py")
            if file.name == "__init__.py" and file.parent in PurePosixPath(entry).parents:
                package = ast.parse(files[p])
                body = package.body
                valid(
                    all(
                        isinstance(n, ast.Pass)
                        or isinstance(n, ast.Expr)
                        and isinstance(n.value, ast.Constant)
                        for n in body
                    )
                )
                self.budget -= sum(1 for _ in ast.walk(package))
            parts = file.with_suffix("").parts
            valid(all(t.isidentifier() for t in parts))
            if parts[0] in ("src", self.prefix):
                parts = parts[1:]
            if parts[-1] == "__init__":
                parts = parts[:-1]
            path = ".".join(parts)
            valid(parts and parts[0] not in libs and path not in self.index and path != self.native)
            self.index[path] = p
            self.keys[p] = path
        if "/" in entry:
            for p in files:
                path = PurePosixPath(p)
                if path.parent == PurePosixPath(entry).parent:
                    valid(path.stem not in libs | set(self.index))
                if path.name == "__init__.py" and path.parent.parent == PurePosixPath(entry).parent:
                    valid(path.parent.name not in libs | set(self.index))
        self.inspect(entry)

    def inspect(self, file):
        valid(file not in self.open and len(self.open) < 6)
        if file in self.bindings:
            return
        self.open.append(file)
        if self.prefix and PurePosixPath(file).parts[0] == self.prefix:
            valid(PurePosixPath(file).parts[1] == self.native.split(".")[0])
            self.external = True
        from scripts import meridian_recheck

        root = ast.parse(self.files[file])
        meridian_recheck.declarations(root)
        self.nodes[file + "::<module>"] = root
        stack = [(root, 0, False, False)]
        while stack:
            stmt, depth, inside, loop = stack.pop()
            valid(
                depth < 20
                and not isinstance(
                    stmt,
                    (
                        ast.AsyncFunctionDef,
                        ast.Await,
                        ast.AsyncFor,
                        ast.AsyncWith,
                        ast.Global,
                        ast.Nonlocal,
                        ast.Match,
                        ast.TryStar,
                        ast.TypeAlias,
                        ast.Yield,
                        ast.YieldFrom,
                    ),
                )
            )
            if isinstance(stmt, (ast.FunctionDef, ast.ClassDef)):
                valid(stmt.type_params == [])
            if isinstance(stmt, ast.With):
                valid(len(stmt.items) == 1)
            if isinstance(stmt, ast.Try):
                depth += 3
            if isinstance(stmt, (ast.Break, ast.Continue)):
                valid(loop)
            if isinstance(stmt, (ast.Return, ast.NamedExpr)):
                valid(inside)
            if isinstance(stmt, ast.ImportFrom) and depth != 1:
                valid(all(k.name != "*" for k in stmt.names))
            if isinstance(stmt, ast.comprehension):
                valid(not stmt.is_async)
            nested = set(stmt.body) if isinstance(stmt, (ast.While, ast.For)) else set()
            for part in ast.iter_child_nodes(stmt):
                if isinstance(part, ast.Starred):
                    valid(type(stmt) is ast.Call and part in stmt.args)
                if isinstance(part, ast.NamedExpr):
                    valid(isinstance(stmt, ast.If) and part is stmt.test)
                if isinstance(stmt, (ast.FunctionDef, ast.ClassDef)) and isinstance(part, ast.stmt):
                    stack.append((part, depth + 1, type(stmt) is ast.FunctionDef, False))
                else:
                    stack.append(
                        (
                            part,
                            depth + 1,
                            inside,
                            loop or part in nested,
                        )
                    )
        for n in ast.walk(root):
            self.budget -= 1
            valid(self.budget >= 0)
            match n:
                case ast.ImportFrom(module=str() as provider):
                    tokens = provider.split(".")
                case ast.alias(name=source, asname=target):
                    tokens = [*source.split("."), target]
                case ast.Attribute(attr=label) | ast.Name(id=label):
                    tokens = [label]
                case ast.arg(arg=label) | ast.keyword(arg=label):
                    tokens = [label]
                case (
                    ast.ClassDef(name=label)
                    | ast.FunctionDef(name=label)
                    | ast.ExceptHandler(name=label)
                ):
                    tokens = [label]
                case _:
                    tokens = []
            for token in tokens:
                if not token or not token.startswith("__"):
                    continue
                if isinstance(n, ast.Attribute) and token in ("__name__", "__doc__"):
                    continue
                if isinstance(n, ast.Name) and type(n.ctx) is ast.Load and token == "__name__":
                    continue
                valid(token in ("__all__", "__init__", "__call__"))
            if isinstance(n, ast.Try):
                for h in n.handlers:
                    valid(h.type is not None or h is n.handlers[-1])
            if isinstance(n, ast.Starred):
                valid(type(n.ctx) is ast.Load)
            if isinstance(n, ast.ImportFrom):
                valid(n.module != "__future__")
            if isinstance(n, ast.arguments):
                keys = [
                    i.arg for i in [*n.posonlyargs, *n.args, *n.kwonlyargs, n.vararg, n.kwarg] if i
                ]
                valid(len(set(keys)) == len(keys) and "__debug__" not in keys)
            if isinstance(n, ast.Call):
                opts = [k.arg for k in n.keywords if k.arg]
                valid(len(opts) == len(set(opts)))
            if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                valid(n.name not in {"__test__", "__debug__", "__slots__", "__classcell__"})
            if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
                valid(n.id not in {"__test__", "__debug__", "__slots__", "__classcell__"})
        names = self.bindings[file] = {}
        for stmt in root.body:
            match stmt:
                case ast.Import() | ast.ImportFrom():
                    for key, slot in self.links(file, stmt):
                        self.record(names, key, slot)
                case ast.FunctionDef() | ast.ClassDef():
                    sid = file + "::" + stmt.name
                    if isinstance(stmt, ast.ClassDef):
                        self.inspect_class(stmt, sid, names)
                    elif file == self.entry and stmt.decorator_list:
                        [decorator] = stmt.decorator_list
                        match decorator:
                            case ast.Name(id=key):
                                valid(names[key][0].key == "pytest.fixture")
                            case ast.Attribute(value=ast.Name(id=module), attr="fixture"):
                                valid(names[module][0].key == "pytest")
                            case _:
                                raise ValueError("Unverified fixture registration")
                        valid(stmt.name != "request" and not stmt.name.startswith(("_", "test_")))
                        self.fixtures[stmt.name] = sid
                        self.function(stmt, names, fixture=True)
                    else:
                        self.function(stmt, names)
                    self.nodes[sid] = stmt
                    self.record(names, stmt.name, (Reference(sid), []))
                case ast.Assign(targets=[ast.Name(id=dest)], value=v):
                    if dest == "__all__":
                        valid(
                            file not in self.public
                            and isinstance(v, (ast.List, ast.Tuple))
                            and len(v.elts) <= 32
                        )
                        self.public[file] = [fixed(x) for x in v.elts]
                    elif isinstance(v, ast.Name):
                        data, chain = names[v.id]
                        self.record(names, dest, (data, [(file, stmt, dest), *chain]))
                    else:
                        self.record(names, dest, (fixed(v), []))
                case (
                    ast.If(
                        test=ast.Compare(
                            left=ast.Name(id="__name__"),
                            ops=[ast.Eq()],
                            comparators=[ast.Constant(value="__main__")],
                        ),
                        orelse=[],
                    )
                    | ast.Pass()
                    | ast.Expr(value=ast.Constant())
                ):
                    continue
                case _:
                    raise ValueError("Unsupported eager effect")
        visible = self.public.get(file, [k for k in names if k[:1] != "_"])
        valid(len(set(visible)) == len(visible) and set(visible) <= names.keys())
        self.open.pop()

    def record(self, ns, key, slot):
        self.width += 1
        valid(
            self.width <= 256
            and key not in ns
            and key not in BUILTINS | RESERVED
            and not key.startswith("pytest_")
        )
        ns[key] = slot

    def provider(self, file, key, local):
        target = self.index[key]
        if "." in key:
            parent, child = key.split(".")
            valid(
                not local
                and self.index[parent] in self.open
                and child not in self.bindings[self.index[parent]]
                and PurePosixPath(self.index[parent]).name == "__init__.py"
                and str(PurePosixPath(file).with_name(child + ".py")) == target
            )
        else:
            valid(file == self.entry)
        valid(not local or target in self.bindings)
        self.inspect(target)
        return target

    def links(self, file, n, local=False):
        valid(len(n.names) <= 32)
        if isinstance(n, ast.Import):
            for a in n.names:
                valid("." not in a.name)
                key = a.asname or a.name
                origin = (
                    a.name
                    if a.name in MODULES
                    else self.provider(file, a.name, local) + "::<module>"
                )
                yield key, (Reference(origin), [(file, n, key)])
            return
        source = n.module
        if n.level:
            valid(n.level == 1 and "/" in file and source)
            source = PurePosixPath(file).parent.name + "." + source
        valid(source and source.count(".") < 2)
        if source not in self.index or (
            len(n.names) == 1 and source + "." + n.names[0].name == self.native
        ):
            for a in n.names:
                external = source + "." + a.name
                valid(
                    external in LIBRARIES
                    or (
                        self.external
                        and external == self.native
                        and self.index[source] in self.open
                        and file != self.index[source]
                        and a.name not in self.bindings[self.index[source]]
                    )
                )
                yield a.asname or a.name, (Reference(external), [])
            return
        target = self.provider(file, source, local)
        specs = [(a.asname or a.name, a.name) for a in n.names]
        if specs == [("*", "*")]:
            valid(not target.endswith("/__init__.py") or target in self.public)
            specs = [
                (k, k)
                for k in self.public.get(
                    target, [x for x in self.bindings[target] if not x.startswith("_")]
                )
            ]
        valid(len(specs) <= 32)
        for key, remote in specs:
            val, chain = self.bindings[target][remote]
            yield key, (val, [(file, n, key), *chain])

    def type_of(self, n, ns):
        match n:
            case None | ast.Constant(value=None):
                return
            case ast.Name(id=key):
                if key not in ns:
                    valid(key in BUILTINS - {"range", "hasattr"})
                else:
                    actual = ns[key][0].key
                    valid(
                        "::" in actual
                        or actual
                        in {
                            "typing.Callable",
                            "typing.Dict",
                            "typing.List",
                            "typing.Tuple",
                            "typing._BaseGenericAlias",
                        }
                    )
            case ast.Subscript(value=ast.Name(id=origin), slice=expression):
                match ns[origin][0].key, expression:
                    case "typing.Optional", _:
                        self.type_of(expression, ns)
                    case "typing.Union", ast.Tuple(elts=items) if 2 <= len(items) <= 8:
                        for t in items:
                            self.type_of(t, ns)
                    case "typing.Callable", ast.Tuple(elts=[ast.List(elts=items), out]) if (
                        len(items) <= 8
                    ):
                        self.type_of(out, ns)
                        for t in items:
                            self.type_of(t, ns)
                    case _:
                        raise ValueError("Unsupported annotation")
            case _:
                raise ValueError("Unresolved type")

    def function(self, fn, ns, member=False, fixture=False):
        valid(not fn.type_params)
        if fn.decorator_list and not fixture:
            [d] = fn.decorator_list
            valid(
                member and isinstance(d, ast.Name) and d.id == "property" and "property" not in ns
            )
        sig = fn.args
        self.type_of(fn.returns, ns)
        for p in (*sig.posonlyargs, *sig.args, *sig.kwonlyargs, sig.vararg, sig.kwarg):
            if p:
                self.type_of(p.annotation, ns)
        for x in (*sig.defaults, *sig.kw_defaults):
            if x is not None and not (isinstance(x, ast.Dict) and x.keys == []):
                fixed(x)

    def inspect_class(self, cls, sid, ns):
        valid(not cls.keywords and not cls.type_params)
        match cls.bases, cls.decorator_list:
            case [], []:
                kind = "plain"
            case [ast.Name(id="Exception")], [] if "Exception" not in ns:
                kind = "exception"
            case [ast.Attribute(value=ast.Name(id=u), attr="TestCase")], [] if (
                ns[u][0].key == "unittest"
            ):
                kind = "test"
            case [ast.Name(id=t)], [] if ns[t][0].key == "unittest.TestCase":
                kind = "test"
            case [], [ast.Name(id=d)] if ns[d][0].key == "dataclasses.dataclass":
                kind = "data"
            case _:
                raise ValueError("Competing class behavior")
        self.classes[sid] = kind
        used = (
            set(ns)
            | BUILTINS
            | {
                "property",
                "__new__",
                "__getattr__",
                "__getattribute__",
                "__setattr__",
                "__set_name__",
                "__del__",
                "__init_subclass__",
            }
        )
        for n in cls.body:
            match n:
                case ast.Pass() | ast.Expr(value=ast.Constant()):
                    continue
                case ast.Assign(
                    targets=[ast.Name(id="maxDiff")], value=ast.Constant(value=None)
                ) if kind == "test":
                    name = "maxDiff"
                case ast.AnnAssign(target=ast.Name(id=name), value=v) if (
                    kind == "data" and not name.startswith("_")
                ):
                    self.type_of(n.annotation, ns)
                    fixed(v)
                case ast.FunctionDef(name=name) if kind != "data":
                    valid(kind != "test" or name == "setUp" or not name.startswith(FRAMEWORK))
                    self.function(n, ns, member=kind == "plain")
                    self.nodes[sid + "." + name] = n
                case _:
                    raise ValueError("Unknown class startup")
            require(name not in used, "Competing declaration")
            used.add(name)

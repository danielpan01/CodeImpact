"""Rebuild the safety scan from bytes with a parent map and local binding index.

This module never imports the producer. Its only shared nontrivial dependencies
are the earlier Git tree commitment and pytest settings reader.
"""

import ast
import hashlib
import json
import re
import tomllib
from collections import defaultdict
from pathlib import PurePosixPath

from scripts import cross_file_check


def digest(data):
    return hashlib.sha256(
        json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def demand(ok, why):
    if not ok:
        raise ValueError(why)


def settings(files, cap, side):
    demand(sum(len(x) for x in cap["texts"].values()) <= 500_000, "capture size")
    entries = cross_file_check.inventory(files, cap, side)
    demand(
        0 < len(files) <= 64 and sum(len(source) for source in files.values()) <= 500_000,
        "inventory",
    )
    demand(set(files) == {p for p in entries if p.endswith(".py")}, "missing source")
    owners = set()
    for path in sorted(entries):
        pure = PurePosixPath(path)
        demand(
            pure.suffix not in (".pth", ".pyc", ".egg", ".so", ".pyd")
            and pure.name
            not in ("sitecustomize.py", "pytest.py", "usercustomize.py", ".coveragerc"),
            "startup",
        )
        if path in (
            "pytest.ini",
            ".pytest.ini",
            "tox.ini",
            "pytest.toml",
            ".pytest.toml",
            "pyproject.toml",
            "setup.cfg",
        ):
            demand(path in cap["texts"], "unknown settings")
        if path not in files:
            continue
        owner = path.removesuffix(".py").removesuffix("/__init__")
        demand(owner not in owners, "two module definitions")
        owners.add(owner)
        for i in range(1, len(pure.parts)):
            tail = "/".join(pure.parts[i:])
            demand(tail in ("__init__.py", "setup.py", "conftest.py") or tail not in files, "alias")
    for file, text in sorted(cap["texts"].items()):
        if file.endswith(".py"):
            continue
        lowered = text.lower()
        demand(
            not re.search(
                r"\b(?:pytest11|plugins?|tox|testenv|rootdir|confcutdir|pythonpath)\b"
                r"|--cov|pytest_|\bpackage[-_]dir\b|\-p\s+\w",
                lowered,
            ),
            f"{file}: runner activation",
        )
        # Check structured package settings as well, including quoted and escaped keys.
        if file == "pyproject.toml":
            pending = [tomllib.loads(text)]
            while pending:
                value = pending.pop()
                if isinstance(value, list):
                    pending.extend(value)
                if not isinstance(value, dict):
                    continue
                for key, setting in value.items():
                    word = key.lower().replace("-", "_")
                    demand(
                        word
                        not in {
                            "plugin",
                            "plugins",
                            "package_dir",
                            "pytest11",
                            "pythonpath",
                            "backend_path",
                            "wheel_sources",
                            "tox",
                        },
                        "dynamic package",
                    )
                    if word in {"where", "from"}:
                        roots = setting if isinstance(setting, list) else [setting]
                        demand(all(x in (".", "lib", "python", "src") for x in roots), "root")
                    pending.append(setting)
        elif file.endswith((".cfg", ".ini")):
            demand(not re.search(r"(?m)^\s*(from|where)\s*=", lowered), "unknown roots")


class Inspection:
    def __init__(self, path, root, runs, sibling, deferred, enums):
        self.path = path
        self.sibling = sibling
        self.deferred = deferred
        self.runs = runs
        self.root = root
        self.enums = enums
        self.parents = {child: n for n in ast.walk(root) for child in ast.iter_child_nodes(n)}
        self.refs = defaultdict(list)
        self.imports = {}
        self.assignments = defaultdict(list)
        self.bad = set()
        self.budgets = 0
        self.bindings = set()
        for n in self.parents:
            if isinstance(n, ast.alias):
                parent = self.parents[n]
                prefix = (
                    "." * parent.level + (parent.module or "") + "."
                    if isinstance(parent, ast.ImportFrom)
                    else ""
                )
                local = n.asname or n.name.split(".")[0]
                self.bindings.add(local)
                if local in self.imports:
                    self.bad.add(local)
                if self.parents[parent] is self.root:
                    self.imports[local] = prefix + n.name if n.asname or prefix else local
            elif isinstance(n, (ast.Global, ast.Nonlocal)):
                self.bad.update(n.names)
            elif type(n) in (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef):
                self.bad.add(n.name)
                self.bindings.add(n.name)
            elif type(n) in (ast.ExceptHandler, ast.MatchAs, ast.MatchStar):
                self.bindings.add(n.name)
            elif type(n) is ast.MatchMapping:
                self.bindings.add(n.rest)
            elif type(n) is ast.Name and not isinstance(n.ctx, ast.Load):
                self.refs[n.id].append(n)
                self.bad.add(n.id)
            elif isinstance(n, ast.arg):
                self.bad.add(n.arg)
            elif isinstance(n, (ast.Assign, ast.AnnAssign)):
                targets = n.targets if isinstance(n, ast.Assign) else [n.target]
                for t in targets:
                    for name in ast.walk(t):
                        if type(name) is ast.Name and isinstance(name.ctx, ast.Store):
                            self.assignments[name.id].append((n, t))

    def resolved(self, n):
        name = ast.unparse(n)
        first, dot, tail = name.partition(".")
        return self.imports.get(first, first) + dot + tail if first not in self.bad else "?"

    def local(self, n, through):
        if type(n) is not ast.Name:
            return False
        if n.id in self.bindings:
            return False
        stores = self.refs[n.id]
        self.budgets += len(stores)
        demand(self.budgets <= 80_000, "local evidence bound")
        stores = [x for x in stores if not isinstance(self.parents[x], ast.AugAssign)]
        enclosing = []
        step = through
        while step in self.parents:
            step = self.parents[step]
            if isinstance(step, (ast.FunctionDef, ast.AsyncFunctionDef)):
                enclosing.append(step)
        for scope in enclosing:
            nodes = set(ast.walk(scope))
            self.budgets += len(nodes)
            demand(self.budgets <= 500_000, "scope evidence bound")
            if any(
                (isinstance(t, ast.arg) and t.arg == n.id)
                or (isinstance(t, (ast.Nonlocal, ast.Global)) and n.id in t.names)
                for t in nodes
            ):
                return False
            points = [s for s in stores if s in nodes]
            if not points:
                continue
            if len(points) != 1:
                return False
            pivot = self.parents[points[0]]
            stmt = self.parents[pivot] if isinstance(pivot, (ast.List, ast.Tuple)) else pivot
            if not isinstance(stmt, (ast.Assign, ast.AnnAssign)) or stmt not in scope.body:
                return False
            if stmt.lineno >= through.lineno or stmt.value is None:
                return False
            if isinstance(stmt, ast.Assign) and len(stmt.targets) != 1:
                return False
            if stmt is not pivot and (
                not isinstance(stmt.value, (ast.Tuple, ast.List))
                or len(stmt.value.elts) != len(pivot.elts)
            ):
                return False
            return self.literal(stmt.value)
        return False

    @staticmethod
    def literal(node):
        if type(node) is ast.JoinedStr:
            return True
        return node is not None and all(
            type(x) in (ast.Constant, ast.Load, ast.List, ast.Tuple, ast.Dict, ast.Set)
            for x in ast.walk(node)
        )

    def definition(self, n):
        blocked = {
            "__set__",
            "__delete__",
            "__get__",
            "__getattr__",
            "__getattribute__",
            "__setattr__",
            "__delattr__",
            "__init_subclass__",
            "__set_name__",
            "__new__",
            "__del__",
        }
        if self.runs:
            blocked.update(
                [
                    "runTest",
                    "run",
                    "__init__",
                    "setUp",
                    "tearDown",
                    "setUpClass",
                    "tearDownClass",
                    "setup_method",
                    "teardown_method",
                    "setup_class",
                    "teardown_class",
                    "setup",
                    "teardown",
                    "setup_module",
                    "teardown_module",
                    "setup_package",
                    "teardown_package",
                    "setup_function",
                    "teardown_function",
                    "setUpModule",
                    "tearDownModule",
                ]
            )
        demand(n.name not in blocked and not n.name.startswith("pytest_"), "implicit method")
        if isinstance(n, ast.ClassDef):
            demand(
                not n.keywords
                and all(
                    self.resolved(x)
                    in {
                        "object",
                        "unittest.TestCase",
                        "RuntimeError",
                        "Exception",
                        "KeyError",
                        "TypeError",
                        "ValueError",
                        "logging.Formatter",
                        "enum.Enum",
                    }
                    for x in n.bases
                ),
                "inheritance",
            )
        for row in n.decorator_list:
            fn = row.func if type(row) is ast.Call else row
            target = self.resolved(fn)
            demand(
                target
                in (
                    "dataclasses.dataclass",
                    "unittest.mock.patch.object",
                    "unittest.mock.patch",
                    "pytest.fixture",
                    "pytest.mark.parametrize",
                    "property",
                    "classmethod",
                    "staticmethod",
                    "functools.lru_cache",
                    "functools.wraps",
                ),
                "decorator",
            )
            if self.runs:
                demand(target != "property", "collection descriptor")
            if target == "pytest.mark.parametrize":
                demand(type(row) is ast.Call and len(row.args) == 2 and not row.keywords, "options")
                key, cells = row.args
                demand(
                    type(key) is ast.Constant and type(cells) in (ast.List, ast.Tuple), "parameters"
                )
                for item in ast.walk(cells):
                    if type(item) is ast.Name:
                        parent = self.parents[item]
                        demand(type(parent) is ast.Attribute, "callback parameter")
                        demand(self.resolved(parent) in self.enums, "parameter declaration")
                    elif type(item) is ast.BinOp:
                        demand(
                            type(item.op) is ast.Add
                            and all(
                                type(value) in (ast.BinOp, ast.Call)
                                or type(value) is ast.Constant
                                and type(value.value) is str
                                for value in (item.left, item.right)
                            ),
                            "concatenation",
                        )
                    elif type(item) is ast.Call:
                        (items,) = item.args
                        demand(
                            not item.keywords
                            and type(item.func) is ast.Attribute
                            and item.func.attr == "join"
                            and type(item.func.value) is ast.Constant
                            and type(item.func.value.value) is str
                            and type(items) in (ast.Tuple, ast.List)
                            and all(
                                type(v) is ast.Constant and type(v.value) is str for v in items.elts
                            ),
                            "parameter call",
                        )
                    elif type(item) is ast.Add:
                        continue
                    else:
                        demand(
                            type(item)
                            in (
                                ast.Attribute,
                                ast.List,
                                ast.Set,
                                ast.Tuple,
                                ast.Dict,
                                ast.UnaryOp,
                                ast.Constant,
                                ast.Load,
                                ast.USub,
                                ast.UAdd,
                            ),
                            "input",
                        )
            if target == "pytest.fixture" and fn is not row:
                demand(not row.args and not row.keywords, "dynamic fixture")

    def explicit(self, n):
        if not self.sibling or type(n.value) is not ast.Name or n.value.id not in self.imports:
            return False
        assign = self.parents[n]
        if (
            type(assign) is not ast.Assign
            or len(assign.targets) != 1
            or not self.literal(assign.value)
        ):
            return False
        caller = self.parents[assign]
        if (
            type(caller) is ast.FunctionDef
            and not caller.decorator_list
            and self.parents[caller] is self.root
            and caller.name.startswith("test")
            and not n.attr.startswith("__")
            and n.attr
            not in {
                "setup",
                "teardown",
                "runTest",
                "setup_module",
                "teardown_module",
                "setup_package",
                "teardown_package",
                "setup_function",
                "teardown_function",
                "setUpModule",
                "tearDownModule",
            }
        ):
            self.deferred.append([self.path, assign.lineno, n.attr])
            return True
        return False

    def check(self, n):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            self.definition(n)
        elif isinstance(n, ast.TypeAlias):
            raise ValueError("deferred type")
        elif isinstance(n, ast.Name):
            demand(
                n.id
                not in (
                    "pytestmark",
                    "__getattr__",
                    "setattr",
                    "delattr",
                    "getattr",
                    "locals",
                    "globals",
                    "vars",
                )
                and not n.id.startswith("pytest_"),
                "dynamic binding",
            )
            if self.runs and not isinstance(n.ctx, ast.Load):
                demand(
                    n.id
                    not in {
                        "setup",
                        "teardown",
                        "runTest",
                        "run",
                        "__init__",
                        "setUp",
                        "tearDown",
                        "setUpClass",
                        "tearDownClass",
                        "setup_method",
                        "teardown_method",
                        "setup_class",
                        "teardown_class",
                        "setup_package",
                        "teardown_package",
                        "setup_module",
                        "teardown_module",
                        "setUpModule",
                        "tearDownModule",
                        "setup_function",
                        "teardown_function",
                    },
                    "hook",
                )
        elif isinstance(n, ast.alias):
            demand(not (n.asname or n.name).startswith("pytest_"), "plugin alias")
            demand(n.name not in ("vars", "getattr", "locals", "globals"), "hidden lookup")
            demand(
                n.name
                not in (
                    "register",
                    "register_at_fork",
                    "register_converter",
                    "register_adapter",
                    "register_namespace",
                    "setprofile",
                    "settrace",
                    "setattr",
                    "delattr",
                    "addfinalizer",
                    "add_handler",
                    "setLoggerClass",
                ),
                "imported mutator",
            )
            if n.name == "*":
                demand(
                    not self.runs and self.parents[n].module in ("decimal", "math"), "star import"
                )
            if self.runs:
                demand(
                    (n.asname or n.name)
                    not in (
                        "runTest",
                        "run",
                        "__init__",
                        "setUp",
                        "tearDown",
                        "setUpClass",
                        "tearDownClass",
                        "setup_method",
                        "teardown_method",
                        "setup_class",
                        "teardown_class",
                        "__getattr__",
                        "setup",
                        "teardown",
                        "setup_module",
                        "teardown_module",
                        "setup_function",
                        "teardown_function",
                        "pytestmark",
                        "pytest_plugins",
                    ),
                    "hidden hook",
                )
        elif isinstance(n, (ast.Yield, ast.YieldFrom, ast.Await)):
            step = self.parents[n]
            demand(type(step) is ast.Expr and type(n) is ast.Yield, "resumption")
            fn = self.parents[step]
            demand(
                isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.body[-1] is step,
                "resume",
            )
        elif type(n) is ast.AugAssign:
            if self.runs:
                demand(self.local(n.target, n), "in-place update")
            elif type(n.target) is ast.Name:
                for stmt, _ in self.assignments.get(n.target.id, []):
                    value = stmt.value
                    if isinstance(value, ast.Subscript) and isinstance(value.slice, ast.Slice):
                        continue
                    demand(self.literal(value) or self.local(n.target, n), "borrowed target")
        elif type(n) is ast.Attribute:
            demand(
                n.attr not in ("__dict__", "__globals__", "__setattr__", "__delattr__"),
                "attribute interception",
            )
            if self.runs and type(n.ctx) is not ast.Load and not self.explicit(n):
                demand(
                    type(n.value) is not ast.Subscript
                    and not any(
                        type(v) is ast.Name
                        and (
                            v.id in self.imports
                            or any(
                                isinstance(a.value, (ast.Name, ast.Attribute, ast.Subscript))
                                for a, _ in self.assignments[v.id]
                            )
                        )
                        for v in ast.walk(n.value)
                    ),
                    "container member",
                )
            if n.attr in ("getattr", "setattr", "delattr", "vars", "locals", "globals"):
                demand(self.resolved(n.value) != "builtins", "lookup")
            parent = self.parents[n]
            if type(parent) is not ast.Call or parent.func is not n:
                demand(
                    n.attr
                    not in (
                        "register",
                        "register_at_fork",
                        "register_converter",
                        "register_adapter",
                        "register_namespace",
                        "setprofile",
                        "settrace",
                        "addfinalizer",
                        "add_handler",
                        "setLoggerClass",
                    ),
                    "saved registry",
                )
                if self.runs:
                    demand(
                        n.attr
                        not in (
                            "append",
                            "extend",
                            "add",
                            "clear",
                            "remove",
                            "pop",
                            "discard",
                            "insert",
                            "setdefault",
                            "sort",
                            "reverse",
                            "update",
                            "popitem",
                            "difference_update",
                            "intersection_update",
                            "symmetric_difference_update",
                            "__imul__",
                            "__iadd__",
                            "__setitem__",
                            "__delitem__",
                        ),
                        "saved mutable operation",
                    )
        elif self.runs and type(n) is ast.Subscript and type(n.ctx) is not ast.Load:
            demand(type(n.value) is ast.Name and n.value.id not in self.imports, "nested target")
            if type(n.value) is ast.Name:
                demand(
                    not any(
                        isinstance(s.value, (ast.Name, ast.Attribute, ast.Subscript))
                        for s, _ in self.assignments[n.value.id]
                    ),
                    "alias target",
                )
        elif isinstance(n, ast.keyword) and self.path == "setup.py":
            demand(n.arg not in ("where", "package_dir"), "package location")
            if n.arg == "entry_points":
                demand(
                    type(n.value) is ast.Dict
                    and all(
                        getattr(k, "value", None) in ("gui_scripts", "console_scripts")
                        for k in n.value.keys
                    ),
                    "entry points",
                )
        elif isinstance(n, ast.Call):
            fn = n.func
            tail = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
            demand(
                tail
                not in {
                    "register",
                    "register_converter",
                    "register_adapter",
                    "register_at_fork",
                    "settrace",
                    "setprofile",
                    "register_namespace",
                    "add_handler",
                    "addfinalizer",
                    "setLoggerClass",
                },
                "registry",
            )
            if tail in ("setattr", "delattr"):
                demand(
                    type(fn) is ast.Attribute and self.resolved(fn.value) != "builtins",
                    "dynamic assignment",
                )
            if (
                self.runs
                and type(fn) is ast.Attribute
                and tail
                in (
                    "clear",
                    "append",
                    "extend",
                    "insert",
                    "add",
                    "pop",
                    "remove",
                    "update",
                    "popitem",
                    "setdefault",
                    "discard",
                    "reverse",
                    "sort",
                    "difference_update",
                    "intersection_update",
                    "symmetric_difference_update",
                    "__imul__",
                    "__iadd__",
                    "__setitem__",
                    "__delitem__",
                )
            ):
                demand(not any(type(x) is ast.Subscript for x in ast.walk(fn.value)), "container")
                if isinstance(fn.value, ast.Name):
                    demand(self.local(fn.value, n), "borrowed mutator")
                else:
                    demand(
                        tail == "pop" and self.resolved(fn.value) == "sys.modules",
                        "unknown borrowed attribute",
                    )


def enumerations(trees):
    data = set()
    for file, mod in trees.items():
        imports = [
            imp
            for imp in mod.body
            if type(imp) is ast.ImportFrom and not imp.level and imp.module == "enum"
            for a in imp.names
            if a.name == "Enum" and a.asname is None
        ]
        if len(imports) != 1:
            continue
        for row in mod.body:
            if type(row) is not ast.ClassDef or row.decorator_list or row.keywords:
                continue
            if [ast.unparse(t) for t in row.bases] != ["Enum"]:
                continue
            names = [
                a.targets[0].id
                for a in row.body
                if type(a) is ast.Assign
                and type(a.value) is ast.Constant
                and len(a.targets) == 1
                and type(a.targets[0]) is ast.Name
            ]
            notes = sum(type(t) is ast.Expr and type(t.value) is ast.Constant for t in row.body)
            if len(set(names)) + notes == len(row.body):
                data.update(
                    ".".join((*PurePosixPath(file).with_suffix("").parts, row.name, n))
                    for n in names
                )
    return data


def reconstruct(base, head, capture, sid):
    try:
        both = {"base": base, "head": head}
        demand(capture.keys() == both.keys(), "pair")
        for side, sources in both.items():
            settings(sources, capture[side], side)
        patterns = cross_file_check.supported(both, capture)
        chosen, name = sid.split("::")
        parts = name.split(".")
        demand(len(parts) <= 2 and parts[-1].startswith("test"), "caller")
        answer = {"version": "isolation-guard-v1", "test": sid}
        for side, files in both.items():
            scopes, tests = cross_file_check.gathered(files, patterns)
            demand(chosen in tests, "uncollected")
            collected = sorted(
                tests | {p for p in scopes if PurePosixPath(p).name == "conftest.py"}
            )
            deps = {p[:-3]: set() for p in files if "/" not in p}
            count = 0
            deferred = []
            syntax = {p: ast.parse(v) for p, v in sorted(files.items())}
            enums = enumerations(syntax)
            for path, tree in syntax.items():
                count += sum(1 for _ in ast.walk(tree))
                demand(count <= 80_000, "syntax budget")
                inspection = Inspection(
                    path, tree, path in collected, path in tests and path != chosen, deferred, enums
                )
                for node, parent in inspection.parents.items():
                    if path[:-3] in deps and type(node) is ast.alias:
                        name = (
                            node.name
                            if type(parent) is ast.Import
                            else parent.module
                            if not parent.level
                            else None
                        )
                        if name in deps:
                            deps[path[:-3]].add(name)
                    try:
                        inspection.check(node)
                    except ValueError as exc:
                        raise ValueError(f"{path}:{getattr(node, 'lineno', 0)} {exc}") from exc
                if chosen == path:
                    target = tree
                    for word in parts:
                        [target] = [v for v in target.body if getattr(v, "name", None) == word]
                    demand(type(target) in (ast.FunctionDef, ast.AsyncFunctionDef), "definition")
                    site = [
                        target.lineno,
                        target.col_offset,
                        target.end_lineno,
                        target.end_col_offset,
                    ]
            while deps:
                ready = {key for key, row in deps.items() if not row}
                demand(ready, "circular loading")
                deps = {key: row - ready for key, row in deps.items() if key not in ready}
            answer[side] = dict(
                site=site,
                tree=capture[side]["tree"]["sha"],
                source=digest(files),
                capture=digest(capture[side]),
                nodes=count,
                collected=collected,
                deferred=sorted(deferred),
            )
        return answer
    except Exception as error:
        raise ValueError(f"{side if 'side' in locals() else 'pair'} {error}") from error


def confirm(base, head, capture, sid, record):
    built = reconstruct(base, head, capture, sid)
    sig = digest(built)
    demand(record == built and sig == digest(record), "isolation evidence mismatch")
    return sig

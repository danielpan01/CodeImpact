"""Milestone 102. An additional source veto, never authority to drop a selection."""

import ast
import re
import warnings
from fnmatch import fnmatchcase
from graphlib import TopologicalSorter
from pathlib import PurePosixPath

from codeimpact.real_evaluate import blob_hash, canonical_hash, require
from scripts import isolation_guard_check, runner_settings
from scripts.protection_check import sealed

VERSION = "isolation-guard-v1"
SIDES = ("base", "head")
HOOKS = {
    "setup",
    "teardown",
    "setup_module",
    "teardown_module",
    "setup_package",
    "teardown_package",
    "setUpModule",
    "tearDownModule",
    "setup_function",
    "teardown_function",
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
}
SPECIAL = {
    "__getattr__",
    "__getattribute__",
    "__setattr__",
    "__delattr__",
    "__init_subclass__",
    "__set_name__",
    "__set__",
    "__delete__",
    "__get__",
    "__new__",
    "__del__",
}
MUTATE = set(
    "append extend add clear remove pop popitem discard update insert setdefault "
    "sort reverse difference_update intersection_update symmetric_difference_update "
    "__setitem__ __delitem__ __imul__ __iadd__".split()
)
REGISTRY = {
    "register",
    "setLoggerClass",
    "addfinalizer",
    "register_at_fork",
    "register_adapter",
    "register_converter",
    "settrace",
    "setprofile",
    "add_handler",
    "register_namespace",
}
FUNCTION = (ast.FunctionDef, ast.AsyncFunctionDef)
CLASSES = {
    "object",
    "Exception",
    "ValueError",
    "RuntimeError",
    "TypeError",
    "KeyError",
    "unittest.TestCase",
    "enum.Enum",
    "logging.Formatter",
}
DECORATORS = {
    "classmethod",
    "staticmethod",
    "property",
    "dataclasses.dataclass",
    "functools.lru_cache",
    "functools.wraps",
    "unittest.mock.patch",
    "unittest.mock.patch.object",
    "pytest.fixture",
    "pytest.mark.parametrize",
}
ROOTS = {".", "src", "python", "lib"}


def configs(files, info):
    """Inputs are authenticated by the caller. Recheck paths, blobs and tree commitments."""
    require(type(info) is dict and info.keys() == {"texts", "tree"}, "capture")
    require(sum(map(len, info["texts"].values())) <= 500_000, "configuration size")
    tree = info["tree"]
    require(tree["truncated"] is False and len(tree["tree"]) <= 20_000, "tree bounds")
    require(0 < len(files) <= 64 and sum(map(len, files.values())) <= 500_000, "source bounds")
    blobs, folders = {}, {}
    for entry in tree["tree"]:
        path = entry["path"]
        place = PurePosixPath(path)
        require(
            path
            and str(place) == path
            and not place.is_absolute()
            and ".." not in place.parts
            and path not in blobs
            and path not in folders,
            "path identity",
        )
        if (entry["type"], entry["mode"]) == ("tree", "040000"):
            folders[path] = entry
        else:
            require(entry["type"] == "blob" and entry["mode"] in ("100644", "100755"), "file type")
            blobs[path] = entry
    require(sealed(folders, blobs) == tree["sha"], "tree commitment")
    require(files.keys() == {p for p in blobs if p.endswith(".py")}, "incomplete python inventory")
    for path, text in [*sorted(files.items()), *sorted(info["texts"].items())]:
        raw = text.encode()
        require(blob_hash(raw) == blobs[path]["sha"] and len(raw) == blobs[path]["size"], "blob")
    for path in sorted(blobs):
        name = PurePosixPath(path).name
        require(
            name not in {".coveragerc", "sitecustomize.py", "usercustomize.py", "pytest.py"}
            and not name.endswith((".pth", ".egg", ".so", ".pyc", ".pyd")),
            f"{path}: startup",
        )
        if name in runner_settings.RUNNER and "/" not in path:
            require(path in info["texts"], f"{path}: unknown configuration")
    for path, text in sorted(info["texts"].items()):
        if path.endswith(".py"):
            continue
        require(
            not re.search(
                r"(?i)\b(?:plugins?|pytest11|testenv|tox|pythonpath|package[-_]dir|"
                r"rootdir|confcutdir)\b|--cov|PYTEST_|-p\s+\w",
                text,
            ),
            f"{path}: activation or root",
        )
        if path in runner_settings.RUNNER:
            for match in re.finditer(
                r"""(?im)\b(?:from|where)\s*=\s*(?:\[\s*)?['"]?([\w./-]+)""", text
            ):
                require(match[1] in ROOTS, f"{path}: import root")
    for path in files:
        parts = path.split("/")
        for i in range(1, len(parts)):
            shorter = "/".join(parts[i:])
            require(
                shorter not in files or shorter in {"__init__.py", "conftest.py", "setup.py"},
                f"{path}: competing module",
            )
        if path.endswith("/__init__.py"):
            require(
                path.removesuffix("/__init__.py") + ".py" not in files, f"{path}: package conflict"
            )
    roots = {p: t for p, t in files.items() if "/" not in p}
    return runner_settings.inventory(info["texts"] | roots, tree)


def symbol(node, imports):
    if type(node) is ast.Name:
        return imports.get(node.id, node.id)
    if type(node) is ast.Attribute:
        return symbol(node.value, imports) + "." + node.attr
    return "?"


def fresh(node):
    if type(node) is ast.JoinedStr:
        return True
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return all(fresh(item) for item in node.elts)
    if isinstance(node, ast.Dict):
        return all(fresh(item) for item in node.keys + node.values)
    return False


def text_cell(node):
    if isinstance(node, ast.Constant):
        return isinstance(node.value, str)
    if isinstance(node, ast.BinOp):
        return type(node.op) is ast.Add and text_cell(node.left) and text_cell(node.right)
    return (
        type(node) is ast.Call
        and type(node.func) is ast.Attribute
        and node.func.attr == "join"
        and type(node.func.value) is ast.Constant
        and type(node.func.value.value) is str
        and not node.keywords
        and len(node.args) == 1
        and type(node.args[0]) in (ast.Tuple, ast.List)
        and all(type(x) is ast.Constant and type(x.value) is str for x in node.args[0].elts)
    )


def enum_members(syntax):
    """Names permitted as parameter data belong to a plain source enum."""
    members = set()
    for path, root in syntax.items():
        prefix = path.removesuffix(".py").replace("/", ".")
        direct = any(
            type(stmt) is ast.ImportFrom
            and not stmt.level
            and stmt.module == "enum"
            and any(a.name == "Enum" and not a.asname for a in stmt.names)
            for stmt in root.body
        )
        if not direct:
            continue
        for item in root.body:
            if type(item) is not ast.ClassDef or item.decorator_list or item.keywords:
                continue
            if len(item.bases) != 1 or symbol(item.bases[0], {}) != "Enum":
                continue
            values = set()
            for row in item.body:
                if type(row) is ast.Expr and type(row.value) is ast.Constant:
                    continue
                if not (
                    type(row) is ast.Assign
                    and len(row.targets) == 1
                    and type(row.targets[0]) is ast.Name
                    and type(row.value) is ast.Constant
                ):
                    break
                values.add(prefix + "." + item.name + "." + row.targets[0].id)
            else:
                members.update(values)
    return members


def parameter_cell(node):
    if type(node) in (ast.BinOp, ast.Call):
        return text_cell(node)
    if type(node) is ast.Attribute:
        return type(node.value) is ast.Name
    if type(node) in (ast.List, ast.Tuple, ast.Set):
        return all(parameter_cell(value) for value in node.elts)
    if type(node) is ast.Dict:
        return all(parameter_cell(value) for value in node.keys + node.values)
    if type(node) is ast.UnaryOp:
        return type(node.operand) is ast.Constant
    return type(node) is ast.Constant


def extra_binding(n, name):
    if isinstance(n, ast.alias):
        return name == (n.asname or n.name.partition(".")[0])
    if isinstance(n, (*FUNCTION, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
        return name == n.name
    return isinstance(n, ast.MatchMapping) and n.rest == name


def independent(scopes, name, site):
    """An unconditional allocation in this frame or an enclosing function.

    Count nested stores too. A second origin, capture write or nonlocal declaration
    is enough to make a local identity uncertain.
    """
    for scope in reversed(scopes):
        if not isinstance(scope, FUNCTION):
            return False
        writes, augmented = [], set()
        for n in ast.walk(scope):
            if extra_binding(n, name):
                return False
            if isinstance(n, ast.AugAssign):
                augmented.add(n.target)
            if isinstance(n, (ast.Global, ast.Nonlocal)) and name in n.names:
                return False
            if isinstance(n, ast.arg) and n.arg == name:
                return False
            if isinstance(n, ast.Name) and n.id == name and not isinstance(n.ctx, ast.Load):
                writes.append(n)
        if writes:
            for stmt in scope.body:
                if stmt.lineno >= site.lineno:
                    break
                if type(stmt) is ast.Assign and len(stmt.targets) == 1:
                    target = stmt.targets[0]
                elif type(stmt) is ast.AnnAssign:
                    target = stmt.target
                else:
                    continue
                if not fresh(stmt.value):
                    continue
                if type(target) in (ast.List, ast.Tuple) and type(stmt.value) in (
                    ast.List,
                    ast.Tuple,
                ):
                    if len(target.elts) != len(stmt.value.elts):
                        continue
                    options = target.elts
                else:
                    options = [target]
                for opt in options:
                    if opt in writes:
                        return all(w is opt or w in augmented for w in writes)
            return False
    return False


class Scanner(ast.NodeVisitor):
    def __init__(self, path, collected, sibling, deferred, enums):
        self.path = path
        self.enums = enums
        self.sibling = sibling
        self.deferred = deferred
        self.test = collected
        self.scopes = []
        self.imports = {}
        self.called = set()

    def block(self, n, reason):
        raise ValueError(f"{self.path}:{n.lineno} {reason}")

    def visit_Import(self, n):
        if not self.scopes:
            for a in n.names:
                root = a.name.split(".")[0]
                self.imports[a.asname or root] = a.name if a.asname else root

    def visit_ImportFrom(self, n):
        for a in n.names:
            if a.name == "*" and (self.test or n.module not in {"decimal", "math"}):
                self.block(n, "star binding")
            if a.name in REGISTRY | {"setattr", "delattr", "getattr", "vars", "locals", "globals"}:
                self.block(n, "imported mutator")
            if (a.asname or a.name).startswith("pytest_"):
                self.block(n, "hook alias")
            if self.test and (a.asname or a.name) in HOOKS | SPECIAL:
                self.block(n, "implicit alias")
            if not self.scopes:
                self.imports[a.asname or a.name] = "." * n.level + (n.module or "") + "." + a.name

    def visit_TypeAlias(self, n):
        self.block(n, "lazy type alias")

    def visit_Name(self, n):
        if n.id in {"setattr", "delattr", "getattr", "vars", "locals", "globals"}:
            self.block(n, "mutator reference")
        if n.id in {"pytest_plugins", "pytestmark", "__getattr__"} or n.id.startswith("pytest_"):
            self.block(n, "runner or lookup binding")
        if self.test and isinstance(n.ctx, ast.Store) and n.id in HOOKS:
            self.block(n, "hook binding")

    def visit_ClassDef(self, n):
        if n.keywords or any(symbol(base, self.imports) not in CLASSES for base in n.bases):
            self.block(n, "inherited creation")
        self.definition(n)

    def visit_FunctionDef(self, n):
        if n.name in SPECIAL or n.name.startswith("pytest_") or self.test and n.name in HOOKS:
            self.block(n, "implicit call")
        waits = [v for v in ast.walk(n) if isinstance(v, (ast.Yield, ast.YieldFrom, ast.Await))]
        if waits:
            for pause in waits:
                if not (
                    type(pause) is ast.Yield
                    and type(n.body[-1]) is ast.Expr
                    and n.body[-1].value is pause
                ):
                    self.block(pause, "unverified resume")
        self.definition(n)

    visit_AsyncFunctionDef = visit_FunctionDef

    def definition(self, n):
        for dec in n.decorator_list:
            target = dec.func if isinstance(dec, ast.Call) else dec
            tag = symbol(target, self.imports)
            if tag == "pytest.mark.parametrize":
                if (
                    type(dec) is not ast.Call
                    or len(dec.args) != 2
                    or dec.keywords
                    or type(dec.args[0]) is not ast.Constant
                    or not isinstance(dec.args[1], (ast.List, ast.Tuple))
                    or any(not parameter_cell(v) for v in dec.args[1].elts)
                ):
                    self.block(dec, "dynamic parameter binding")
                for item in ast.walk(dec.args[1]):
                    if isinstance(item, ast.Attribute) and isinstance(item.value, ast.Name):
                        if symbol(item, self.imports) not in self.enums:
                            self.block(item, "unknown parameter reference")
            if tag not in DECORATORS or self.test and tag == "property":
                self.block(dec, "unverified decorator")
            if tag == "pytest.fixture" and isinstance(dec, ast.Call) and (dec.args or dec.keywords):
                self.block(dec, "fixture lifetime or selection")
        self.scopes.append(n)
        self.generic_visit(n)
        self.scopes.pop()

    def visit_AugAssign(self, n):
        left = n.target
        if isinstance(left, ast.Name):
            # Ordinary assignments and nonalias production expressions are
            # checked by the prerequisite avoidance and isolation passes.
            if (self.test or self.alias_source(left.id)) and not independent(
                self.scopes, left.id, left
            ):
                self.block(n, "in-place alias")
        elif self.test:
            self.block(n, "in-place shared target")
        self.generic_visit(n)

    def alias_source(self, name):
        if not self.scopes:
            return True
        for row in ast.walk(self.scopes[-1]):
            if isinstance(row, (ast.Assign, ast.AnnAssign)):
                targets = row.targets if type(row) is ast.Assign else [row.target]
                for target in targets:
                    if any(type(t) is ast.Name and t.id == name for t in ast.walk(target)):
                        rhs = row.value
                        if isinstance(rhs, ast.Subscript) and isinstance(rhs.slice, ast.Slice):
                            continue
                        if not fresh(rhs):
                            return True
            if isinstance(row, ast.arg) and row.arg == name:
                return True
        return False

    def visit_Call(self, n):
        self.called.add(n.func)
        if self.path == "setup.py":
            for kw in n.keywords:
                if kw.arg in {"package_dir", "where"}:
                    self.block(n, "setup root")
                if kw.arg == "entry_points" and (
                    not isinstance(kw.value, ast.Dict)
                    or any(
                        not isinstance(k, ast.Constant)
                        or k.value not in {"console_scripts", "gui_scripts"}
                        for k in kw.value.keys
                    )
                ):
                    self.block(n, "setup plugins")
        name = symbol(n.func, self.imports)
        tail = name.rpartition(".")[2]
        if tail in REGISTRY or name in {
            "setattr",
            "delattr",
            "builtins.setattr",
            "builtins.delattr",
        }:
            self.block(n, "dynamic mutation")
        if isinstance(n.func, ast.Attribute) and tail in MUTATE:
            obj = n.func.value
            if type(obj) is ast.Name:
                if self.test and not independent(self.scopes, obj.id, obj):
                    self.block(n, "shared mutator")
            elif self.test and not (tail == "pop" and symbol(obj, self.imports) == "sys.modules"):
                self.block(n, "indirect mutator")
        self.generic_visit(n)

    def visit_Assign(self, n):
        # Delegate only explicit writes already covered by a checked sibling
        # isolation record. All implicit writes still need a hard veto.
        if (
            self.sibling
            and len(self.scopes) == 1
            and len(n.targets) == 1
            and type(self.scopes[0]) is ast.FunctionDef
            and self.scopes[0].name.startswith("test")
            and n in self.scopes[0].body
            and not self.scopes[0].decorator_list
            and fresh(n.value)
        ):
            left = n.targets[0]
            if (
                type(left) is ast.Attribute
                and type(left.value) is ast.Name
                and left.value.id in self.imports
                and left.attr not in SPECIAL | HOOKS
                and not left.attr.startswith("__")
            ):
                self.deferred.append([self.path, n.lineno, left.attr])
                self.visit(left.value)
                self.visit(n.value)
                return
        self.generic_visit(n)

    def borrowed(self, target):
        owners = {n.id for n in ast.walk(target) if type(n) is ast.Name}
        return bool(owners.intersection(self.imports)) or any(
            isinstance(v, (ast.Assign, ast.AnnAssign))
            and isinstance(v.value, (ast.Attribute, ast.Subscript, ast.Name))
            and any(
                getattr(t, "id", None) in owners
                for t in (v.targets if type(v) is ast.Assign else [v.target])
            )
            for scope in self.scopes
            for v in ast.walk(scope)
        )

    def visit_Attribute(self, n):
        if (
            n.attr in {"getattr", "setattr", "delattr", "vars", "locals", "globals"}
            and symbol(n.value, self.imports) == "builtins"
        ):
            self.block(n, "dynamic namespace")
        if n.attr in REGISTRY or n.attr in MUTATE and self.test and n not in self.called:
            self.block(n, "hidden registration or saved mutation")
        if n.attr in {"__dict__", "__globals__", "__setattr__", "__delattr__"}:
            self.block(n, "dynamic lookup")
        if self.test and isinstance(n.ctx, (ast.Store, ast.Del)):
            if isinstance(n.value, ast.Subscript) or self.borrowed(n.value):
                self.block(n, "external store")
        self.generic_visit(n)

    def visit_Subscript(self, n):
        if (
            self.test
            and not isinstance(n.ctx, ast.Load)
            and (type(n.value) is not ast.Name or self.borrowed(n.value))
        ):
            self.block(n, "container store")
        self.generic_visit(n)


def revision(files, info, sid, patterns):
    own, key = sid.split("::")
    require(len(key.split(".")) <= 2 and key.split(".")[-1].startswith("test"), "test identifier")
    graph = TopologicalSorter()
    nodes = 0
    collected = []
    deferred = []
    location = None
    syntax = {p: ast.parse(t) for p, t in sorted(files.items())}
    enums = enum_members(syntax)
    for path, root in syntax.items():
        if "/" not in path:
            edges = set()
            for node in ast.walk(root):
                if type(node) is ast.Import:
                    edges.update(a.name for a in node.names)
                elif type(node) is ast.ImportFrom and not node.level and node.module:
                    edges.add(node.module)
            graph.add(path.removesuffix(".py"), *sorted(edges))

        size = sum(1 for _ in ast.walk(root))
        nodes += size
        pressure = sum(
            1
            for n in ast.walk(root)
            if isinstance(n, (*FUNCTION, ast.AugAssign))
            or isinstance(n, ast.Attribute)
            and n.attr in MUTATE
            or isinstance(n, (ast.Attribute, ast.Subscript))
            and not isinstance(n.ctx, ast.Load)
        )
        require(size * pressure <= 1_000_000, "scope work limit")
        require(nodes <= 80_000, "node limit")
        name = PurePosixPath(path).name
        is_test = any(fnmatchcase(name, w) for w in patterns)
        scan = is_test or name == "conftest.py"
        if scan:
            collected.append(path)
        if path == own:
            require(is_test, "not collected")
            rows = root.body
            for part in key.split("."):
                [found] = [
                    n for n in rows if isinstance(n, (*FUNCTION, ast.ClassDef)) and n.name == part
                ]
                rows = found.body
            require(isinstance(found, FUNCTION), "not a test definition")
            location = [found.lineno, found.col_offset, found.end_lineno, found.end_col_offset]
        Scanner(path, scan, is_test and path != own, deferred, enums).visit(root)
    graph.prepare()
    require(location is not None, "missing test")
    return dict(
        site=location,
        collected=collected,
        deferred=sorted(deferred),
        nodes=nodes,
        tree=info["tree"]["sha"],
        source=canonical_hash(files),
        capture=canonical_hash(info),
    )


def propose(base, head, capture, sid):
    require(type(capture) is dict and set(capture) == set(SIDES), "two captures required")
    record = dict(version=VERSION, test=sid)
    settings = []
    for side, files in zip(SIDES, (base, head), strict=True):
        try:
            settings.append(configs(files, capture[side]))
        except Exception as exc:
            raise ValueError(f"{side} {exc}") from exc
    compared = runner_settings.compare(*settings)
    require(compared.status == "supported", "runner settings")
    patterns = {
        value for fact in compared.facts if fact.key == "python_files" for value in fact.value
    }
    patterns = patterns or set(runner_settings.DEFAULTS["python_files"])
    for side, files in zip(SIDES, (base, head), strict=True):
        try:
            record[side] = revision(files, capture[side], sid, patterns)
        except Exception as exc:
            raise ValueError(f"{side} {exc}") from exc
    return record


def review(base, head, capture, sid):
    """Only a well-formed positive reply can let an independently eligible proposal continue."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            record = propose(base, head, capture, sid)
            key = canonical_hash(record)
            result = isolation_guard_check.confirm(base, head, capture, sid, record)
            require(
                type(result) is str and result == key == canonical_hash(record),
                "checker did not confirm",
            )
            return dict(accepted=True, record=record, reason="")
    except Exception as exc:
        reason = str(exc)[:220] if type(exc) is ValueError else type(exc).__name__
        return dict(accepted=False, record=None, reason=reason or "unresolved")

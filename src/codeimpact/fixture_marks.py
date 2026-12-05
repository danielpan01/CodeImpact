"""Resolve literal fixture requests against a captured conftest plugin, per revision."""

import ast
from functools import cache
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from codeimpact.models import SourceLocation
from codeimpact.partial_bindings import PartialBindings, dotted
from codeimpact.pytest_fixtures import add_fixture_edges as parameter_edges
from codeimpact.pytest_fixtures import direct_pytest_import

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _literal_name(node: ast.expr) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.isidentifier():
        return node.value
    return None


def _table(bindings: PartialBindings, path: str, expr: ast.expr) -> list[ast.expr] | None:
    if isinstance(expr, ast.Name):
        binding = bindings.binding(path, expr.id, expr)
        if not isinstance(binding, ast.Assign) or any(
            n is not expr
            and isinstance(n, ast.Name)
            and n.id == expr.id
            and isinstance(n.ctx, ast.Load)
            for n in ast.walk(bindings.trees[path])
        ):
            return None
        expr = binding.value
    if isinstance(expr, (ast.List, ast.Tuple)) and 0 < len(expr.elts) <= 64:
        return expr.elts
    return None


def _scalar(expr: ast.expr) -> bool:
    return isinstance(expr, ast.Constant) and type(expr.value) in (str, bool, int, type(None))


def _marked_names(
    bindings: PartialBindings, path: str, fn: ast.FunctionDef
) -> list[tuple[str, ast.expr]]:
    """Admit one literal mark, optionally alongside an independent direct parameter table."""
    requested: list[tuple[str, ast.expr]] = []
    parameters: set[str] = set()
    if len(fn.decorator_list) > 2:
        return []
    for mark in fn.decorator_list:
        if (
            not isinstance(mark, ast.Call)
            or mark.keywords
            or not direct_pytest_import(bindings.binding(path, "pytest", mark))
        ):
            return []
        spelling = dotted(mark.func)
        if spelling == "pytest.mark.usefixtures":
            if requested or not 0 < len(mark.args) <= 16:
                return []
            for arg in mark.args:
                name = _literal_name(arg)
                if not name:
                    return []
                requested.append((name, arg))
        elif spelling == "pytest.mark.parametrize" and len(mark.args) == 2:
            fields, values = mark.args
            if not isinstance(fields, ast.Constant) or not isinstance(fields.value, str):
                return []
            names = [part.strip() for part in fields.value.split(",")]
            rows = _table(bindings, path, values)
            if (
                parameters
                or len(names) != len(set(names))
                or not set(names) <= {arg.arg for arg in fn.args.args + fn.args.kwonlyargs}
                or rows is None
            ):
                return []
            parameters.update(names)
            for row in rows:
                if len(names) == 1 and _scalar(row):
                    continue
                if (
                    not isinstance(row, (ast.Tuple, ast.List))
                    or len(row.elts) != len(names)
                    or not all(map(_scalar, row.elts))
                ):
                    return []
        else:
            return []
    return [(name, arg) for name, arg in requested if name not in parameters]


def _provider(bindings: PartialBindings, path: str, name: str) -> bool:
    node = bindings.binding(path, name)
    if not isinstance(node, ast.FunctionDef) or len(node.decorator_list) != 1:
        return False
    dec = node.decorator_list[0]
    func = dec.func if isinstance(dec, ast.Call) else dec
    if dotted(func) != "pytest.fixture" or not direct_pytest_import(
        bindings.binding(path, "pytest", dec)
    ):
        return False
    if not isinstance(dec, ast.Call):
        return True
    if dec.args or len(dec.keywords) > 1:
        return False
    if not dec.keywords:
        return True
    option = dec.keywords[0]
    rows = _table(bindings, path, option.value)
    return option.arg == "params" and rows is not None and all(map(_scalar, rows))


def _registration(bindings: PartialBindings, path: str) -> tuple[str, int] | None:
    stmt = bindings.binding(path, "pytest_plugins")
    if (
        not isinstance(stmt, ast.Assign)
        or not isinstance(stmt.value, (ast.Tuple, ast.List))
        or len(stmt.value.elts) != 1
    ):
        return None
    entry = stmt.value.elts[0]
    if not isinstance(entry, ast.Constant) or not isinstance(entry.value, str):
        return None
    if not all(part.isidentifier() for part in entry.value.split(".")):
        return None
    if any(
        isinstance(n, ast.Name) and n.id == "pytest_plugins" and isinstance(n.ctx, ast.Load)
        for n in ast.walk(bindings.trees[path])
    ):
        return None
    return entry.value, stmt.lineno


def _imported_fixture_aliases(
    bindings: PartialBindings, path: str, member: str, depth: int = 0
) -> set[str] | None:
    """A fixture's explicit registration name survives an import under another name."""
    if depth >= 8:
        return None
    node = bindings.binding(path, member)
    if isinstance(node, ast.ImportFrom):
        target = bindings.imports[path][member][0]
        module, _, exported = target.rpartition(".")
        if module in bindings.modules:
            return _imported_fixture_aliases(
                bindings, bindings.modules[module], exported, depth + 1
            )
    aliases = set()
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Call):
                for kw in decorator.keywords:
                    if kw.arg is None:
                        return None
                    if kw.arg == "name":
                        alias = _literal_name(kw.value)
                        if alias is None:
                            return None
                        aliases.add(alias)
    return aliases


def _reserved_names(bindings: PartialBindings, path: str, plugin: str) -> set[str] | None:
    """Audit the participating modules' fixture namespaces under ordinary pytest collection."""
    tree = bindings.trees[path]
    # A source-visible mutation through an imported plugin module (including
    # an alias) can replace its fixture before pytest inspects the namespace.
    for node in ast.walk(tree):
        if isinstance(node, ast.Import) and any(
            a.name == "pytest" and a.asname for a in node.names
        ):
            return None
        if isinstance(node, ast.ImportFrom) and node.module == "pytest":
            if any(a.name in {"fixture", "mark", "*"} for a in node.names):
                return None
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            defined, imported = bindings.decode(node, path, bindings.modules)
            if (isinstance(node, ast.Import) and plugin in imported) or any(
                target == plugin for _, target in defined
            ):
                return None
        if (
            isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr))
            and node.value
            and dotted(node.value)
            in {
                "pytest",
                "pytest.fixture",
                "pytest.mark",
                "pytest.mark.usefixtures",
                "pytest.mark.parametrize",
            }
        ):
            return None
    reserved: set[str] = set()
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom):
            for _, target in bindings.decode(stmt, path, bindings.modules)[0]:
                module, _, member = target.rpartition(".")
                if module in bindings.modules:
                    aliases = _imported_fixture_aliases(bindings, bindings.modules[module], member)
                    if aliases is None:
                        return None
                    reserved.update(aliases)
        if isinstance(stmt, ast.If):
            # Type-checking-only imports do not register runtime fixtures.
            typing_import = bindings.binding(path, "TYPE_CHECKING", stmt)
            if not (
                dotted(stmt.test) == "TYPE_CHECKING"
                and isinstance(typing_import, ast.ImportFrom)
                and typing_import.level == 0
                and "typing" not in bindings.modules
                and typing_import.module == "typing"
                and any(a.name == "TYPE_CHECKING" and a.asname is None for a in typing_import.names)
                and not stmt.orelse
                and all(isinstance(n, (ast.Import, ast.ImportFrom)) for n in stmt.body)
            ):
                return None
        elif not isinstance(
            stmt,
            (
                ast.Expr,
                ast.Import,
                ast.ImportFrom,
                ast.Pass,
                ast.Assign,
                ast.AnnAssign,
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
            ),
        ):
            return None
        if isinstance(stmt, ast.Expr) and not isinstance(stmt.value, ast.Constant):
            # An environment update with literal data can coexist with plugin
            # registration. Decline environment settings that configure pytest or Python.
            value = stmt.value
            os_import = bindings.binding(path, "os", stmt)
            if not (
                isinstance(value, ast.Call)
                and dotted(value.func) == "os.environ.update"
                and "os" not in bindings.modules
                and isinstance(os_import, ast.Import)
                and any(a.name == "os" and a.asname is None for a in os_import.names)
                and not value.args
                and value.keywords
                and all(
                    k.arg
                    and not k.arg.startswith(("PYTEST", "PYTHON"))
                    and isinstance(k.value, ast.Constant)
                    and isinstance(k.value.value, str)
                    for k in value.keywords
                )
            ):
                return None
        if (
            isinstance(stmt, (ast.Assign, ast.AnnAssign))
            and stmt.value
            and any(isinstance(n, ast.Call) for n in ast.walk(stmt.value))
        ):
            return None
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in stmt.decorator_list:
                spelling = dotted(dec.func if isinstance(dec, ast.Call) else dec) or ""
                if spelling != "pytest.fixture" and not spelling.startswith("pytest.mark."):
                    return None
        elif isinstance(stmt, ast.ClassDef) and stmt.decorator_list:
            # An opaque decorator can replace a class with a registered fixture.
            dec = stmt.decorator_list[0]
            binding = bindings.binding(path, "dataclass", dec)
            if not (
                len(stmt.decorator_list) == 1
                and not (stmt.bases or stmt.keywords or stmt.type_params)
                and isinstance(dec, ast.Name)
                and dec.id == "dataclass"
                and "dataclasses" not in bindings.modules
                and isinstance(binding, ast.ImportFrom)
                and binding.level == 0
                and binding.module == "dataclasses"
                and any(a.name == "dataclass" and a.asname is None for a in binding.names)
            ):
                return None
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        call = dotted(node.func) or ""
        if (
            call.startswith(("sys.path.", "sys.modules."))
            or call in {"globals", "exec", "eval"}
            or call.endswith((".pluginmanager.register", ".addinivalue_line"))
        ):
            return None
        if (
            call.split(".")[-1] in {"setattr", "delattr"}
            and node.args
            and (dotted(node.args[0]) or "").split(".")[0] == "pytest"
        ):
            return None
        if call.split(".")[-1] == "fixture":
            for option in node.keywords:
                if option.arg is None:
                    return None
                if option.arg == "name":
                    name = _literal_name(option.value)
                    if name is None:
                        return None
                    reserved.add(name)
    return reserved


def add_fixture_edges(index: "Index") -> set[tuple[str, str, str]]:
    edges = parameter_edges(index)
    bindings = index.partials
    if bindings is None:
        return edges
    conftests = {p for p in bindings.trees if PurePosixPath(p).name == "conftest.py"}
    registrations = [p for p, scope in bindings.scopes.items() if "pytest_plugins" in scope.counts]
    # Pytest may register plugins process-wide. Competing declarations in a
    # sibling conftest cannot supply a unique scoped proof.
    if len(registrations) != 1 or "pytest" in bindings.modules:
        return edges
    conf = registrations[0]
    if conf not in conftests or any(
        str(ancestor / "conftest.py") in conftests
        for ancestor in PurePosixPath(conf).parent.parents
    ):
        return edges
    registration = _registration(bindings, conf)
    if not registration:
        return edges
    plugin, line = registration
    provider = bindings.modules.get(plugin)
    if provider is None:
        return edges
    # A regular parent package from another source root masks a namespace
    # directory. Only admit captured package initializers with inert bodies.
    directory = PurePosixPath(provider).parent
    prefixes = plugin.split(".")
    if provider.endswith("/__init__.py"):
        directory = directory.parent
    for count in range(len(prefixes) - 1, 0, -1):
        parent = bindings.modules.get(".".join(prefixes[:count]))
        if parent is not None and (
            parent != str(directory / "__init__.py")
            or index.sources[parent].parse_status != "parsed"
            or any(
                not (
                    isinstance(s, ast.Pass)
                    or isinstance(s, ast.Expr)
                    and isinstance(s.value, ast.Constant)
                )
                for s in bindings.trees[parent].body
            )
        ):
            return edges
        directory = directory.parent

    @cache
    def inventory(path: str) -> set[str] | None:
        scope = bindings.scopes[path]
        if (
            index.sources[path].parse_status != "parsed"
            or scope.wildcard
            or {"pytest", "sys"} & scope.blocked
            or any(n in scope.counts for n in ("__getattr__", "__dir__", "__test__", "pytestmark"))
            or any(
                n.startswith("pytest_") and (n != "pytest_plugins" or path != conf)
                for n in scope.counts
            )
        ):
            return None
        return _reserved_names(bindings, path, plugin)

    @cache
    def bound(path: str, name: str) -> bool:
        parents = PurePosixPath(path).parents
        scopes = [
            str(parent / "conftest.py")
            for parent in parents
            if str(parent / "conftest.py") in conftests
        ]
        if (
            name == "request"
            or conf not in scopes
            or any(
                str(parent / "pytest.py") in index.sources
                or str(parent / "pytest/__init__.py") in index.sources
                for parent in parents
            )
        ):
            return False
        for place in (*scopes, path, provider):
            aliases = inventory(place)
            scope = bindings.scopes[place]
            if aliases is None or name in aliases or name in scope.blocked:
                return False
            if place != provider and scope.counts[name]:
                return False
        return _provider(bindings, provider, name)

    for sid, node in index.syntax.items():
        if (
            not isinstance(node, ast.FunctionDef)
            or not node.decorator_list
            or index.nodes[sid].kind != "test"
        ):
            continue
        path = index.nodes[sid].path
        if bindings.binding(path, node.name) is not node:
            continue
        for name, arg in _marked_names(bindings, path, node):
            if bound(path, name):
                target = f"{provider}::{name}"
                index.add_edge(
                    sid,
                    target,
                    "fixture",
                    f"pytest.mark.usefixtures requests {name} from {plugin} "
                    f"registered at {conf}:{line}",
                    SourceLocation(
                        path=path, line=arg.lineno, end_line=arg.end_lineno or arg.lineno
                    ),
                )
                edges.add((sid, target, "fixture"))
    return edges

"""Selection-only short-circuit proof for the ordinary find_dotenv route."""

import ast
import copy
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Literal

from codeimpact.call_arguments import Query, Uncertain, changed_bodies
from codeimpact.explicit_reexports import Proof, passive_definition
from codeimpact.partial_bindings import audit
from codeimpact.xml_declaration import dump, shape

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


FIND = """def find_dotenv(filename: str = ".env", raise_error_if_not_found: bool = False,
                usecwd: bool = False) -> str:
    def _is_interactive():
        pass
    def _is_debugger():
        return sys.gettrace() is not None
    if usecwd or _is_interactive() or _is_debugger() or getattr(sys, "frozen", False):
        path = os.getcwd()
    else:
        frame = sys._getframe()
        current_file = __file__
        while frame.f_code.co_filename == current_file or not os.path.exists(
            frame.f_code.co_filename
        ):
            assert frame.f_back is not None
            frame = frame.f_back
        frame_filename = frame.f_code.co_filename
        path = os.path.dirname(os.path.abspath(frame_filename))
    for dirname in _walk_to_root(path):
        check_path = os.path.join(dirname, filename)
        if os.path.isfile(check_path):
            return check_path
    if raise_error_if_not_found:
        raise IOError("File not found")
    return ""
"""

WALK = """def _walk_to_root(path: str) -> Iterator[str]:
    if not os.path.exists(path):
        raise IOError("Starting path not found")
    if os.path.isfile(path):
        path = os.path.dirname(path)
    last_dir = None
    current_dir = os.path.abspath(path)
    while last_dir != current_dir:
        yield current_dir
        parent_dir = os.path.abspath(os.path.join(current_dir, os.path.pardir))
        last_dir, current_dir = current_dir, parent_dir
"""


def body(fn: ast.FunctionDef) -> list[ast.stmt]:
    first = fn.body[0]
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    ):
        return fn.body[1:]
    return fn.body


def masked_helper(fn: ast.FunctionDef) -> tuple[ast.FunctionDef, ast.FunctionDef] | None:
    outer = copy.deepcopy(fn)
    outer.body = body(outer)
    if not outer.body or not isinstance(helper := outer.body[0], ast.FunctionDef):
        return None
    changed = copy.deepcopy(helper)
    helper.body = [ast.Pass()]
    return (outer, changed) if shape(outer, FIND) else None


class Initialization(Proof):
    """Admit only closed definitions and the specific standard setup bindings."""

    def imported(self, path: str, name: str, target: str) -> bool:
        entry = self.resolver.imports[path].get(name)
        return (
            target.split(".")[0] not in self.resolver.modules
            and entry is not None
            and entry[0] == target
            and self.resolver.binding(path, name) is entry[1]
        )

    def builtin(self, path: str, name: str) -> bool:
        scope = self.resolver.scopes[path]
        return name not in scope.counts and name not in scope.blocked and not scope.wildcard

    def statement(self, path: str, stmt: ast.stmt) -> bool:
        if isinstance(stmt, ast.Import) and all(
            a.asname is None
            and a.name in {"os", "sys", "pytest"}
            and self.imported(path, a.name, a.name)
            for a in stmt.names
        ):
            return True
        if (
            isinstance(stmt, ast.ImportFrom)
            and stmt.module == "typing"
            and not stmt.level
            and [(a.name, a.asname) for a in stmt.names] == [("Iterator", None)]
            and self.imported(path, "Iterator", "typing.Iterator")
        ):
            return True
        if not isinstance(stmt, ast.FunctionDef):
            return super().statement(path, stmt)
        if stmt.name.startswith(("__", "pytest_", "setup", "teardown")) or stmt.name in {
            "setUpModule",
            "tearDownModule",
            "load_tests",
            "tmp_path",
        }:
            return False
        if stmt.decorator_list and not (
            PurePosixPath(path).name == "conftest.py"
            and len(stmt.decorator_list) == 1
            and shape(ast.Expr(value=stmt.decorator_list[0]), "pytest.fixture")
            and self.imported(path, "pytest", "pytest")
        ):
            return False
        return (
            not stmt.type_params
            and all(
                annotation is None
                or (
                    isinstance(annotation, ast.Name)
                    and annotation.id in {"str", "bool"}
                    and self.builtin(path, annotation.id)
                )
                or (
                    shape(ast.Expr(value=annotation), "Iterator[str]")
                    and self.imported(path, "Iterator", "typing.Iterator")
                    and self.builtin(path, "str")
                )
                for annotation in [
                    stmt.returns,
                    *(a.annotation for a in ast.walk(stmt.args) if isinstance(a, ast.arg)),
                ]
            )
            and all(
                default is None or isinstance(default, ast.Constant)
                for default in [*stmt.args.defaults, *stmt.args.kw_defaults]
            )
        )


Value = Literal["path", "str", "none"]


@dataclass(frozen=True)
class Route:
    package: str
    package_path: str
    implementation: str
    function: ast.FunctionDef


class TestRoute:
    """Recognize the captured test's path operations and the direct public call."""

    def __init__(self, query: Query, route: Route, initialization: Initialization, sid: str):
        self.query = query
        self.route = route
        self.init = initialization
        self.path = query.index.nodes[sid].path
        self.locals: dict[str, Value] = {}
        self.called = False

    def public_call(self, call: ast.Call) -> bool:
        if not shape(ast.Expr(value=call.func), f"{self.route.package}.find_dotenv"):
            return False
        kwargs = {
            kw.arg: kw.value.value
            for kw in call.keywords
            if kw.arg is not None and isinstance(kw.value, ast.Constant)
        }
        if (
            self.route.package in self.locals
            or call.args
            or len(kwargs) != len(call.keywords)
            or kwargs.get("usecwd") is not True
            or kwargs.keys() - {"usecwd", "filename", "raise_error_if_not_found"}
            or type(kwargs.get("filename", "")) is not str
            or type(kwargs.get("raise_error_if_not_found", False)) is not bool
        ):
            raise Uncertain("unproved find_dotenv arguments")
        self.query.bind(
            f"{self.route.implementation}::find_dotenv", self.route.function, [], kwargs
        )
        self.called = True
        return True

    def path_join(self, node: ast.expr) -> bool:
        while isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            self.query.tick()
            if not isinstance(node.right, ast.Constant) or type(node.right.value) is not str:
                return False
            node = node.left
        return isinstance(node, ast.Name) and self.locals.get(node.id) == "path"

    def setup_helper(self, call: ast.Call) -> bool:
        if (
            not isinstance(call.func, ast.Name)
            or call.func.id in self.locals
            or len(call.args) != 1
            or call.keywords
            or not self.path_join(call.args[0])
        ):
            return False
        fn = self.init.resolver.binding(self.path, call.func.id)
        if not isinstance(fn, ast.FunctionDef) or not passive_definition(fn):
            return False
        statements = body(fn)
        args = fn.args
        if (
            len(args.args) != 1
            or len(statements) != 3
            or any((args.defaults, args.posonlyargs, args.kwonlyargs, args.vararg, args.kwarg))
            or not isinstance(assign := statements[0], ast.Assign)
            or len(assign.targets) != 1
            or not isinstance(target := assign.targets[0], ast.Name)
        ):
            return False
        params = self.locals
        self.locals = {args.args[0].arg: "path"}
        try:
            return (
                self.path_join(assign.value)
                and shape(statements[1], f"{target.id}.mkdir(parents=True, exist_ok=True)")
                and shape(statements[2], f"return {target.id}")
            )
        finally:
            self.locals = params

    def value(self, node: ast.expr) -> Value:
        self.query.tick()
        if isinstance(node, ast.Constant) and type(node.value) is str:
            return "str"
        if isinstance(node, ast.Name) and node.id in self.locals:
            return self.locals[node.id]
        if self.path_join(node):
            return "path"
        if isinstance(node, ast.Call):
            if self.public_call(node):
                return "str"
            if self.setup_helper(node):
                return "path"
            if len(node.args) == 1 and not node.keywords:
                if (
                    shape(ast.Expr(value=node.func), "os.chdir")
                    and self.init.imported(self.path, "os", "os")
                    and self.path_join(node.args[0])
                ):
                    return "none"
                if (
                    shape(ast.Expr(value=node.func), "str")
                    and self.init.builtin(self.path, "str")
                    and self.path_join(node.args[0])
                ):
                    return "str"
                if (
                    isinstance(node.func, ast.Attribute)
                    and node.func.attr == "write_bytes"
                    and self.path_join(node.func.value)
                    and isinstance(node.args[0], ast.Constant)
                    and type(node.args[0].value) is bytes
                ):
                    return "none"
        raise Uncertain("unproved test expression")

    def test(self, fn: ast.FunctionDef) -> bool:
        args = fn.args
        parameters = [a.arg for a in args.args]
        scope = audit(fn.body, local=True)
        protected = self.init.resolver.scopes[self.path].counts.keys() | {"str", "IOError"}
        if (
            not passive_definition(fn)
            or parameters not in ([], ["tmp_path"])
            or any((args.defaults, args.posonlyargs, args.kwonlyargs, args.vararg, args.kwarg))
            or scope.blocked
            or scope.wildcard
            or protected.intersection(scope.counts.keys() | set(parameters))
        ):
            return False
        self.locals = dict.fromkeys(parameters, "path")
        for stmt in body(fn):
            self.query.tick()
            match stmt:
                case ast.Assign(targets=[ast.Name(id=name)], value=value):
                    self.locals[name] = self.value(value)
                case ast.Expr(value=value) | ast.Return(value=value) if value is not None:
                    self.value(value)
                case ast.Assert(
                    test=ast.Compare(left=left, ops=[ast.Eq()], comparators=[right]), msg=None
                ) if self.value(left) == self.value(right) == "str":
                    continue
                case ast.With(
                    items=[ast.withitem(context_expr=ctx, optional_vars=None)],
                    body=[ast.Expr(value=ast.Call() as call)],
                ) if (
                    shape(ast.Expr(value=ctx), "pytest.raises(IOError)")
                    and self.init.imported(self.path, "pytest", "pytest")
                    and self.init.builtin(self.path, "IOError")
                    and self.public_call(call)
                ):
                    continue
                case _:
                    return False
        return self.called


class UsecwdFallback:
    def __init__(self, before: "Index", after: "Index", paths: set[str]):
        self.indexes = (before, after)
        self.routes: dict[str, tuple[Route, Route]] = {}
        for path in sorted(paths):
            target = f"{path}::find_dotenv"
            old, new = (index.syntax.get(target) for index in self.indexes)
            if not (
                isinstance(old, ast.FunctionDef)
                and isinstance(new, ast.FunctionDef)
                and (left := masked_helper(old)) is not None
                and (right := masked_helper(new)) is not None
                and dump(left[0]) == dump(right[0])
                and dump(left[1]) != dump(right[1])
                and changed_bodies(before, after, path) == {target}
            ):
                continue
            a, b = (self.route(index, path) for index in self.indexes)
            if a is not None and b is not None and a.package == b.package:
                self.routes[path] = (a, b)

    @staticmethod
    def route(index: "Index", path: str) -> Route | None:
        resolver = index.partials
        assert resolver is not None
        module = index.nodes[f"{path}::<module>"].name
        package, dot, name = module.partition(".")
        package_path = resolver.modules.get(package)
        if not (
            dot
            and name == "main"
            and package_path
            and package_path.endswith("/__init__.py")
            and resolver.modules.get(module) == path
            and f"{package}.find_dotenv" not in resolver.modules
            and isinstance(fn := resolver.binding(path, "find_dotenv"), ast.FunctionDef)
        ):
            return None
        entry = resolver.imports[package_path].get("find_dotenv")
        if (
            entry is None
            or entry[0] != f"{module}.find_dotenv"
            or not isinstance(entry[1], ast.ImportFrom)
            or entry[1].level != 1
            or resolver.binding(package_path, "find_dotenv") is not entry[1]
            or not isinstance(walk := resolver.binding(path, "_walk_to_root"), ast.FunctionDef)
        ):
            return None
        normalized = copy.copy(walk)
        normalized.body = body(walk)
        if not shape(normalized, WALK):
            return None
        return Route(package, package_path, path, fn)

    def excludes(self, sid: str, path: str) -> bool:
        routes = self.routes.get(path)
        if routes is None:
            return False
        before, after = self.indexes
        test_path = sid.partition("::")[0]
        parents = PurePosixPath(test_path).parents
        for source in {test_path, routes[0].package_path, routes[1].package_path} | {
            str(parent / file) for parent in parents for file in ("__init__.py", "conftest.py")
        }:
            if before.sources.get(source) != after.sources.get(source):
                return False
        for index, route in zip(self.indexes, routes, strict=True):
            resolver = index.partials
            assert resolver is not None
            query = Query(index, {f"{path}::find_dotenv"})
            proof = Initialization(resolver)
            fn = index.syntax.get(sid)
            required = {test_path, route.package_path, path} | {
                str(p / name)
                for p in parents
                for name in ("__init__.py", "conftest.py")
                if str(p / name) in index.sources
            }
            try:
                if (
                    not isinstance(fn, ast.FunctionDef)
                    or resolver.binding(test_path, fn.name) is not fn
                    or len(resolver.modules)
                    != sum(n.kind == "module" for n in index.nodes.values())
                    or query.customized_functions
                    or any(
                        {"pytest_plugins", "pytestmark"} & resolver.scopes[item].counts.keys()
                        for item in required
                    )
                    or not all(proof.initialized(item) for item in sorted(required))
                    or not isinstance(
                        stmt := resolver.binding(test_path, route.package), ast.Import
                    )
                    or not any(a.name == route.package and a.asname is None for a in stmt.names)
                    or not proof.imported(path, "os", "os")
                    or not proof.imported(path, "sys", "sys")
                    or not proof.imported(path, "Iterator", "typing.Iterator")
                    or not proof.builtin(path, "IOError")
                    or not TestRoute(query, route, proof, sid).test(fn)
                ):
                    return False
            except (KeyError, RecursionError, Uncertain):
                return False
        return True

"""Keep import evidence when repr receives a locally supplied pytest fixture."""

import ast
from collections import defaultdict
from collections.abc import Iterator

from codeimpact.explicit_reexports import passive_definition
from codeimpact.pytest_fixtures import direct_pytest_import, fixture_decorator
from codeimpact.selection import AggregateFallback, References


def fixture_repr_paths(fallback: AggregateFallback) -> set[tuple[str, str, str]]:
    paths: set[tuple[str, str, str]] = set()
    for refs in (fallback.before, fallback.after):
        owners: dict[str, list[ast.FunctionDef]] = defaultdict(list)
        for path, declarations in fallback.changed.items():
            for name in declarations:
                member = f"{path}::{name}"
                node = refs.index.syntax.get(member)
                if isinstance(node, ast.FunctionDef) and (
                    owner := getter_owner(refs, member, node)
                ):
                    owners[owner].append(node)
        if not owners:
            continue
        dependencies: dict[str, set[str]] = {}
        for sid, symbol in refs.index.nodes.items():
            if symbol.kind != "test":
                continue
            module = f"{symbol.path}::<module>"
            if (sid, module, "module") not in refs.index.edges:
                continue
            for fixture_id in set(rendered_fixtures(refs, sid, symbol.path)):
                if fixture_id not in dependencies:
                    dependencies[fixture_id] = fixture_modules(refs, fixture_id, owners)
                for dependency in dependencies[fixture_id]:
                    if (module, dependency, "import") in refs.index.edges:
                        paths.add((sid, module, dependency))
    return paths


def fixture_modules(
    refs: References, fixture_id: str, owners: dict[str, list[ast.FunctionDef]]
) -> set[str]:
    modules = set()
    for expr in refs.scope_nodes[fixture_id]:
        if not isinstance(expr, (ast.Name, ast.Attribute)) or not (spelling := refs.dotted(expr)):
            continue
        target = refs.lookup(spelling, fixture_id)
        if (
            target is not None
            and target in owners
            and needs_fixture_evidence(refs, fixture_id, expr, target, owners[target])
        ):
            modules.add(f"{refs.index.nodes[target].path}::<module>")
    return modules


def needs_fixture_evidence(
    refs: References,
    fixture_id: str,
    reference: ast.expr,
    owner: str,
    getters: list[ast.FunctionDef],
) -> bool:
    # The ordinary reference walk already considers the rendering methods. Only
    # supplement it for an additional setup, construction or registration risk.
    fixture = refs.index.syntax[fixture_id]
    cls = refs.index.syntax[owner]
    if not (
        isinstance(fixture, ast.FunctionDef)
        and not any(isinstance(arg, ast.arg) for arg in ast.walk(fixture.args))
        and len(fixture.body) == 1
        and isinstance(stmt := fixture.body[0], ast.Expr)
        and isinstance(stmt.value, ast.Yield)
        and isinstance(call := stmt.value.value, ast.Call)
        and call.func is reference
        and not call.args
        and not call.keywords
        and isinstance(cls, ast.ClassDef)
        and not (cls.bases or cls.keywords or cls.decorator_list)
        and literal_rendering(refs, owner)
        and all(
            isinstance(s, ast.FunctionDef)
            and (not s.name.startswith("__") or s.name in {"__repr__", "__str__"})
            for s in cls.body
        )
    ):
        return True
    path = refs.index.nodes[owner].path
    partials = refs.index.partials
    test_path = refs.index.nodes[fixture_id].path
    if (
        partials is None
        or "functools" in refs.modules
        or "pytest" in refs.modules
        or not direct_pytest_import(partials.binding(test_path, "pytest", fixture))
        or partials.binding(test_path, fixture.name) is not fixture
        or any(p.rsplit("/", 1)[-1] == "conftest.py" for p in refs.index.sources)
    ):
        return True
    for statement in partials.trees[test_path].body:
        if statement is fixture or direct_pytest_import(statement):
            continue
        if (
            isinstance(statement, ast.ImportFrom)
            and statement.level == 0
            and statement.module == refs.index.nodes[f"{path}::<module>"].name
            and all(alias.name == cls.name for alias in statement.names)
        ):
            continue
        if not (
            isinstance(statement, ast.FunctionDef)
            and passive_definition(statement)
            and not statement.name.startswith(("setup_", "teardown_", "pytest_"))
        ):
            return True
    for getter in getters:
        if len(getter.decorator_list) != 1:
            return True
        decorator = getter.decorator_list[0]
        binding = partials.binding(path, "functools", decorator)
        if not (
            refs.dotted(decorator) == "functools.cached_property"
            and isinstance(binding, ast.Import)
            and len(binding.names) == 1
            and binding.names[0].name == "functools"
            and binding.names[0].asname is None
            and partials.trees[path].body == [binding, cls]
            and all(
                member in getters
                or (isinstance(member, ast.FunctionDef) and passive_definition(member))
                for member in cls.body
            )
        ):
            return True
    return False


def literal_rendering(refs: References, owner: str) -> bool:
    """A trivial repr or repr -> str can use the pre-existing body-only decision."""
    for method in ("__repr__", "__str__"):
        sid = f"{owner}.{method}"
        node = refs.index.syntax.get(sid)
        if not (
            isinstance(node, ast.FunctionDef)
            and not node.decorator_list
            and len(node.args.args) == 1
            and len(node.body) == 1
            and isinstance(stmt := node.body[0], ast.Return)
        ):
            return False
        value = stmt.value
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            return True
        if not (
            method == "__repr__"
            and isinstance(value, ast.Call)
            and isinstance(value.func, ast.Name)
            and value.func.id == "str"
            and refs.is_builtin("str", sid)
            and len(value.args) == 1
            and not value.keywords
            and isinstance(value.args[0], ast.Name)
            and value.args[0].id == node.args.args[0].arg
        ):
            return False
    return False


def getter_owner(refs: References, sid: str, node: ast.FunctionDef) -> str | None:
    owner = refs.owner(sid)
    if not owner or not node.decorator_list:
        return None
    args = node.args
    if (
        sid == f"{owner}.{node.name}"
        and len(args.posonlyargs) + len(args.args) == 1
        and not (args.vararg or args.kwarg or args.kwonlyargs)
    ):
        return owner
    return None


def rendered_fixtures(refs: References, sid: str, path: str) -> Iterator[str]:
    fn = refs.index.syntax[sid]
    if not isinstance(fn, ast.FunctionDef):
        return
    parameters = {arg.arg for arg in (*fn.args.args, *fn.args.kwonlyargs)}
    for node in refs.scope_nodes[sid]:
        if not (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "repr"
            and len(node.args) == 1
            and isinstance(arg := node.args[0], ast.Name)
            and arg.id in parameters
        ):
            continue
        fixture_id = f"{path}::{arg.id}"
        fixture = refs.index.syntax.get(fixture_id)
        if isinstance(fixture, ast.FunctionDef) and fixture_decorator(fixture) is not None:
            # Setup can read the getter before yielding. Neither the fixture
            # name nor a repr implementation establishes the injected receiver.
            # A possibly shadowed decorator is also insufficient for pruning.
            yield fixture_id

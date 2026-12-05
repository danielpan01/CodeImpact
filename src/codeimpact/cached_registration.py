"""A closed snapshot in which adding one cached descriptor cannot affect a peer call."""

import ast
import sys
from typing import TYPE_CHECKING

from codeimpact.discovery import is_test_file
from codeimpact.pytest_fixtures import direct_pytest_import, fixture_decorator

if TYPE_CHECKING:
    from codeimpact.analyzer import Index
    from codeimpact.selection import AggregateFallback, References


def ordinary_args(fn: ast.FunctionDef, count: int) -> bool:
    args = fn.args
    return (
        len(args.args) == count
        and not (args.posonlyargs or args.vararg or args.kwonlyargs or args.kwarg or args.defaults)
        and not (fn.returns or fn.type_params)
        and all(a.annotation is None for a in args.args)
    )


def from_name(node: ast.AST | None, module: str, name: str) -> bool:
    return (
        isinstance(node, ast.ImportFrom)
        and node.level == 0
        and node.module == module
        and len(node.names) == 1
        and node.names[0].name == name
        and node.names[0].asname is None
    )


def methods(tree: ast.Module) -> tuple[str, dict[str, ast.FunctionDef]] | None:
    # Both revisions already resolve the same standard-library import. A new
    # decorator import or any executable class/module setup is a different proof.
    if len(tree.body) != 2 or not from_name(tree.body[0], "functools", "cached_property"):
        return None
    cls = tree.body[1]
    if not (
        isinstance(cls, ast.ClassDef)
        and cls.name[0].isupper()
        and not cls.name.startswith("Test")
        and not (cls.bases or cls.keywords or cls.decorator_list or cls.type_params)
    ):
        return None
    members = {}
    for fn in cls.body:
        if not (
            isinstance(fn, ast.FunctionDef)
            and not fn.name.startswith("_")
            and fn.name != "cached_property"
            and fn.name not in members
            and ordinary_args(fn, 1)
            and len(fn.body) == 1
            and isinstance(fn.body[0], ast.Return)
            and isinstance(fn.body[0].value, ast.Constant)
        ):
            return None
        members[fn.name] = fn
    return cls.name, members


def reads(
    tree: ast.Module, module: str, owner: str, peers: set[str], getter: str
) -> dict[str, tuple[str, bool]] | None:
    if (
        len(tree.body) < 4
        or not direct_pytest_import(tree.body[0])
        or not from_name(tree.body[1], module, owner)
    ):
        return None
    fixture = tree.body[2]
    if not (
        isinstance(fixture, ast.FunctionDef)
        and fixture_decorator(fixture) is not None
        and not fixture.name.startswith(("_", "test", "pytest", "setup", "teardown"))
        and fixture.name not in (owner, "request")
        and ordinary_args(fixture, 0)
        and len(fixture.body) == 1
        and isinstance(fixture.body[0], ast.Return)
        and isinstance(call := fixture.body[0].value, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == owner
        and not (call.args or call.keywords)
    ):
        return None
    tests = {}
    for fn in tree.body[3:]:
        if not (
            isinstance(fn, ast.FunctionDef)
            and fn.name.startswith("test_")
            and fn.name not in tests
            and not fn.decorator_list
            and ordinary_args(fn, 1)
            and fn.args.args[0].arg == fixture.name
        ):
            return None
        uses_getter = False
        for stmt in fn.body:
            if not (
                isinstance(stmt, ast.Assert)
                and stmt.msg is None
                and isinstance(expr := stmt.test, ast.Compare)
                and len(expr.ops) == 1
                and isinstance(expr.ops[0], ast.Eq)
                and isinstance(expr.comparators[0], ast.Constant)
            ):
                return None
            operand = expr.left
            if isinstance(operand, ast.Call) and not (operand.args or operand.keywords):
                attr = operand.func
                if not isinstance(attr, ast.Attribute) or attr.attr not in peers:
                    return None
            elif isinstance(operand, ast.Attribute) and operand.attr == getter:
                attr = operand
                uses_getter = True
            else:
                return None
            if not isinstance(attr.value, ast.Name) or attr.value.id != fixture.name:
                return None
        tests[fn.name] = (ast.dump(fn), uses_getter)
    return tests


def registration_exclusions(before: "Index", after: "Index") -> dict[str, str]:
    if len(after.sources) != 2 or before.sources.keys() != after.sources.keys():
        return {}
    paths = sorted(after.sources, key=is_test_file)
    prod, test = paths
    if (
        is_test_file(prod)
        or not is_test_file(test)
        or "/" in prod
        or "/" in test
        or prod in {"conftest.py", "pytest.py", "functools.py", "builtins.py", "__init__.py"}
        or prod[:-3] in sys.stdlib_module_names
        or not prod[:-3].isidentifier()
    ):
        return {}
    pairs = []
    for index in (before, after):
        if any(index.sources[p].parse_status != "parsed" for p in paths):
            return {}
        tree = index.syntax[f"{prod}::<module>"]
        if not isinstance(tree, ast.Module) or (record := methods(tree)) is None:
            return {}
        pairs.append(record)
    (owner, old), (name, new) = pairs
    added = new.keys() - old.keys()
    if owner != name or len(added) != 1 or [k for k in new if k in old] != list(old):
        return {}
    (getter,) = added
    decorators = new[getter].decorator_list
    if not (
        len(decorators) == 1
        and isinstance(decorators[0], ast.Name)
        and decorators[0].id == "cached_property"
    ):
        return {}
    if any(fn.decorator_list or ast.dump(fn) != ast.dump(new[k]) for k, fn in old.items()):
        return {}
    consumers = []
    for index in (before, after):
        t = index.syntax[f"{test}::<module>"]
        if (
            not isinstance(t, ast.Module)
            or (usage := reads(t, prod[:-3], owner, set(old), getter)) is None
        ):
            return {}
        consumers.append(usage)
    first, last = consumers
    if first.keys() != last.keys():
        return {}
    return {
        f"{test}::{k}": prod
        for k, (body, uses) in last.items()
        if not uses and first.get(k) == (body, False)
    }


def setup_getter(refs: "References", fixture_id: str, fixture: ast.FunctionDef) -> str | None:
    """Recognize a direct getter read on the object constructed in this fixture."""
    if not (ordinary_args(fixture, 0) and fixture_decorator(fixture) and len(fixture.body) == 3):
        return None
    bind, read, finish = fixture.body
    if not (
        isinstance(bind, ast.Assign)
        and len(bind.targets) == 1
        and isinstance(local := bind.targets[0], ast.Name)
        and isinstance(call := bind.value, ast.Call)
        and not (call.args or call.keywords)
        and isinstance(call.func, ast.Name)
        and local.id != call.func.id
        and isinstance(read, ast.Expr)
        and isinstance(attr := read.value, ast.Attribute)
        and isinstance(attr.value, ast.Name)
        and attr.value.id == local.id
        and isinstance(finish, ast.Return)
        and isinstance(finish.value, ast.Name)
        and finish.value.id == local.id
    ):
        return None
    owner = refs.lookup(call.func.id, fixture_id)
    if owner is None:
        return None
    return f"{owner}.{attr.attr}"


def fixture_getter_paths(fallback: "AggregateFallback") -> set[tuple[str, str, str]]:
    """Retain an existing import path when the requested fixture itself reads the target."""
    paths = set()
    for refs in (fallback.before, fallback.after):
        partials = refs.index.partials
        if partials is None:
            continue
        changed = {}
        for source, names in fallback.changed.items():
            for name in names:
                sid = f"{source}::{name}"
                node = refs.index.syntax.get(sid)
                if not (isinstance(node, ast.FunctionDef) and len(node.decorator_list) == 1):
                    continue
                decorator = node.decorator_list[0]
                if (
                    isinstance(decorator, ast.Name)
                    and decorator.id == "cached_property"
                    and from_name(
                        partials.binding(source, decorator.id, decorator),
                        "functools",
                        "cached_property",
                    )
                ):
                    changed[sid] = source
        if not changed:
            continue
        for path, tree in partials.trees.items():
            if not is_test_file(path):
                continue
            fixtures = {}
            for fn in tree.body:
                if not isinstance(fn, ast.FunctionDef) or not fixture_decorator(fn):
                    continue
                if not direct_pytest_import(partials.binding(path, "pytest", fn)):
                    continue
                sid = f"{path}::{fn.name}"
                getter = setup_getter(refs, sid, fn)
                if getter not in changed or partials.binding(path, fn.name) is not fn:
                    continue
                fixtures[fn.name] = f"{changed[getter]}::<module>"
            if not fixtures:
                continue
            module = f"{path}::<module>"
            for test in tree.body:
                if not isinstance(test, ast.FunctionDef) or test.decorator_list:
                    continue
                sid = f"{path}::{test.name}"
                if (sid, module, "module") not in refs.index.edges:
                    continue
                # Pytest requests required arguments. A defaulted parameter can
                # have the fixture's name without invoking its setup.
                if test.args.posonlyargs:
                    continue
                required = len(test.args.args) - len(test.args.defaults)
                for arg in test.args.args[:required]:
                    target = fixtures.get(arg.arg)
                    if target and (module, target, "import") in refs.index.edges:
                        paths.add((sid, module, target))
    return paths

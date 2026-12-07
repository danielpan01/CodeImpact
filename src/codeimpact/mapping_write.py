"""A fresh literal mapping can bypass an edit confined to its present-key arm."""

import ast
from typing import TYPE_CHECKING

from codeimpact.guarded_writes import simple_args

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def write_value(stmt: ast.stmt, mapping: str, key: str) -> str | None:
    match stmt:
        case ast.Assign(
            targets=[ast.Subscript(value=ast.Name(id=name), slice=ast.Constant(value=k))],
            value=ast.Constant(value=str(value)),
        ) if name == mapping and k == key:
            return value
    return None


def branches(node: ast.AST | None) -> tuple[str, str, str] | None:
    if not isinstance(node, ast.FunctionDef) or node.args.defaults:
        return None
    match node.body:
        case [
            ast.If(
                test=ast.Compare(
                    left=ast.Constant(value=str(key)),
                    ops=[ast.In()],
                    comparators=[ast.Name(id=mapping)],
                ),
                body=[present],
                orelse=[absent],
            )
        ] if simple_args(node) == [mapping]:
            rewrite = write_value(present, mapping, key)
            create = write_value(absent, mapping, key)
            if rewrite is not None and create is not None:
                return key, create, rewrite
    return None


def literal_module_binding(stmt: ast.stmt, reserved: set[str]) -> bool:
    match stmt:
        case ast.Assign(targets=[ast.Name(id=name)], value=ast.Constant()):
            return name not in reserved and not name.startswith("__") and name != "pytest_plugins"
    return False


def literal_keys(index: "Index", test: ast.FunctionDef, target: str) -> set[str] | None:
    if simple_args(test) != []:
        return None
    match test.body:
        case [
            ast.Assign(targets=[ast.Name(id=local)], value=ast.Dict(keys=keys, values=values)),
            ast.Expr(
                value=ast.Call(
                    func=ast.Name(id=callee), args=[ast.Name(id=arg)], keywords=[]
                ) as call
            ),
            ast.Assert(
                test=ast.Compare(
                    left=ast.Subscript(
                        value=ast.Name(id=observed), slice=ast.Constant(value=str())
                    ),
                    ops=[ast.Eq()],
                    comparators=[ast.Constant(value=str())],
                ),
                msg=None,
            ),
        ] if local == arg == observed and len(keys) <= 32 and local != callee:
            binding = index.call_bindings.get(call)
            if binding is None or binding.target != target:
                return None
            if not all(isinstance(v, ast.Constant) and isinstance(v.value, str) for v in values):
                return None
            names = set()
            for k in keys:
                if not isinstance(k, ast.Constant) or not isinstance(k.value, str):
                    return None
                names.add(k.value)
            return names
    return None


def absent_tests(index: "Index", target: str, key: str) -> set[str]:
    # Close initialization and collection in the supported flat source tree.
    # An opaque sibling test or hook could rebind the imported writer before its call.
    path, name = target.split("::")
    if "/" in path or not path[:-3].isidentifier() or path == "conftest.py":
        return set()
    # An imported pytest/xunit hook can receive an independent framework call.
    if name.startswith(("test", "pytest", "setup", "teardown", "setUp", "tearDown", "__")):
        return set()
    result = set()
    for source in index.sources:
        tree = index.syntax.get(f"{source}::<module>")
        if not isinstance(tree, ast.Module) or index.sources[source].parse_status != "parsed":
            return set()
        if not tree.body:
            continue
        if "/" in source or source == "conftest.py":
            return set()
        if source == path:
            if not all(
                s is index.syntax[target] or literal_module_binding(s, {name}) for s in tree.body
            ):
                return set()
            continue
        functions = [s for s in tree.body if isinstance(s, ast.FunctionDef)]
        names = {s.name for s in functions}
        reserved = names | {name, "pytestmark"}
        imports = [s for s in tree.body if isinstance(s, ast.ImportFrom)]
        if len(names) != len(functions) or name in names or len(imports) != 1:
            return set()
        imp = imports[0]
        if (
            imp.level
            or imp.module != path[:-3]
            or len(imp.names) != 1
            or imp.names[0].name != name
            or imp.names[0].asname
        ):
            return set()
        for stmt in tree.body:
            if stmt is imp or literal_module_binding(stmt, reserved):
                continue
            sid = f"{source}::{stmt.name}" if isinstance(stmt, ast.FunctionDef) else ""
            if (
                not isinstance(stmt, ast.FunctionDef)
                or sid not in index.nodes
                or index.nodes[sid].kind != "test"
            ):
                return set()
            keys = literal_keys(index, stmt, target)
            if keys is None:
                return set()
            if key not in keys:
                result.add(sid)
    return result


def mapping_write_bypasses(
    before: "Index", after: "Index", seeds: list[str]
) -> dict[str, set[str]]:
    result = {}
    for target in seeds:
        old = branches(before.syntax.get(target))
        if old is None:
            continue
        new = branches(after.syntax.get(target))
        if new is None or old[:2] != new[:2] or old[2] == new[2]:
            continue
        excluded = absent_tests(before, target, old[0]) & absent_tests(after, target, new[0])
        if excluded:
            result[target] = excluded
    return result

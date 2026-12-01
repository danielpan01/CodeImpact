"""Selection proof for additions to a closed pytest module on a tokenizer route."""

import ast
from collections.abc import Callable
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, cast

from codeimpact.discovery import is_test_file
from codeimpact.middle_tokens import MiddleTokenFilter, closed_test, literal, test_mark
from codeimpact.partial_bindings import dotted
from codeimpact.xml_declaration import dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

MAX_ADDITIONS = 8
MAX_ROWS = 32
MAX_COLUMNS = 8


def direct_registrations(
    index: "Index", path: str, function: ast.FunctionDef, imports: set[str]
) -> bool:
    """Prove that marking this definition neither requests nor creates fixtures."""
    args = function.args
    if args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg or args.defaults:
        return False
    if not function.decorator_list:
        return not args.args
    resolver = index.partials
    assert resolver is not None
    if not test_mark(function, imports):
        return False
    mark = function.decorator_list[0]
    assert isinstance(mark, ast.Call)
    if resolver.binding(path, "pytest", mark) is None:
        return False
    if dotted(mark.func) == "pytest.mark.skipif":
        reason = mark.keywords[0].value
        return (
            not args.args
            and resolver.binding(path, "sys", mark) is not None
            and isinstance(reason, ast.Constant)
            and type(reason.value) is str
        )
    names, rows = mark.args
    if isinstance(names, ast.Constant) and isinstance(names.value, str):
        columns = [name.strip() for name in names.value.split(",")]
    elif isinstance(names, (ast.Tuple, ast.List)) and all(
        isinstance(name, ast.Constant) and type(name.value) is str for name in names.elts
    ):
        columns = [cast(str, name.value) for name in names.elts if isinstance(name, ast.Constant)]
    else:
        return False
    if (
        not (1 <= len(columns) <= MAX_COLUMNS)
        or len(set(columns)) != len(columns)
        or set(columns) != {arg.arg for arg in args.args}
        or not isinstance(rows, (ast.List, ast.Tuple))
        or not (1 <= len(rows.elts) <= MAX_ROWS)
    ):
        return False
    for row in rows.elts:
        if len(columns) == 1:
            if not literal(row):
                return False
        elif (
            not isinstance(row, (ast.Tuple, ast.List))
            or len(row.elts) != len(columns)
            or not all(literal(cell) for cell in row.elts)
        ):
            return False
    return True


def additive_test_module(
    before: "Index", after: "Index", path: str, library: str, production: str
) -> bool:
    old, new = (index.syntax.get(f"{path}::<module>") for index in (before, after))
    if not isinstance(old, ast.Module) or not isinstance(new, ast.Module):
        return False
    count = len(new.body) - len(old.body)
    if not 1 <= count <= MAX_ADDITIONS:
        return False
    if not all(
        closed_test(index, path, library)
        and all(
            index.sources[init].parse_status == "parsed"
            for parent in PurePosixPath(path).parents
            if (init := str(parent / "__init__.py")) in index.sources
        )
        for index in (before, after)
    ):
        return False

    left = before.partials
    right = after.partials
    assert left is not None and right is not None
    reserved = set(left.scopes[path].counts)
    reserved.update(node.id for node in ast.walk(old) if isinstance(node, ast.Name))
    imports = {target for target, _ in right.imports[path].values()}
    originals = [dump(stmt) for stmt in old.body]
    position = 0
    loaded = False
    added_test = False
    for stmt in new.body:
        if position < len(originals) and dump(stmt) == originals[position]:
            position += 1
            if isinstance(stmt, ast.ImportFrom) and stmt.module == library and not stmt.level:
                loaded = True
            continue
        if isinstance(stmt, ast.FunctionDef):
            if stmt.name in reserved or not direct_registrations(after, path, stmt, imports):
                return False
            added_test = True
        elif (
            loaded
            and isinstance(stmt, ast.ImportFrom)
            and stmt.level == 0
            and stmt.module == library
            and len(stmt.names) == 1
        ):
            name = stmt.names[0].name
            if (
                name in reserved
                or name.casefold().startswith(("test", "pytest", "setup", "teardown", "__"))
                or name == "load_tests"
                or not isinstance(right.binding(production, name), ast.FunctionDef)
            ):
                return False
        else:
            return False
    return position == len(originals) and added_test


class PytestRegistration:
    def __init__(
        self,
        middle: MiddleTokenFilter,
        modules: set[str],
        body_edits: dict[str, set[str]],
        test_proof: Callable[["Index", str, str, str], bool] | None = None,
    ):
        self.middle = middle
        self.test_modules: dict[str, list[tuple[str, str]]] = {}
        self.body_edits = body_edits
        self.test_proof = test_proof
        self.proved_tests: dict[tuple[str, str], bool] = {}
        before, after = middle.indexes
        for converter, routes in middle.routes.items():
            library = routes.get(converter)
            if library is None:
                continue
            production = before.nodes[converter].path
            for path in sorted(p for p in modules if p != production and is_test_file(p)):
                if additive_test_module(before, after, path, library, production):
                    self.test_modules.setdefault(path, []).append((converter, production))

    def excludes(self, sid: str, seed_path: str) -> bool:
        path = sid.partition("::")[0]
        if seed_path == path and self.test_proof is not None:
            before, after = self.middle.indexes
            for _, production in self.test_modules.get(path, ()):
                key = (sid, production)
                if key not in self.proved_tests:
                    library = before.nodes[f"{production}::<module>"].name
                    self.proved_tests[key] = self.test_proof(
                        before, sid, path, library
                    ) and self.test_proof(after, sid, path, library)
                if self.proved_tests[key]:
                    return True
        return any(
            (
                seed_path == path
                or (seed_path == production and self.body_edits.get(production) == {converter})
            )
            and self.middle.excludes(sid, converter, converter)
            for converter, production in self.test_modules.get(path, ())
        )

"""Prove the closed Token and Offset operations used by unchanged tests."""

import ast
from collections.abc import Callable
from typing import TYPE_CHECKING, Literal

from codeimpact.middle_tokens import TOKEN_TUPLES
from codeimpact.pytest_registration import PytestRegistration
from codeimpact.regex_helpers import closed_regex_operations
from codeimpact.regex_initializer import RegexInitializerFallback
from codeimpact.xml_declaration import direct_assignment, dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

TupleType = Literal["Token", "Offset"]
TEXT_FIELDS = ("name", "src")
OFFSET_FIELDS = ("line", "utf8_byte_offset")
CONSTRUCTORS: dict[str, TupleType] = {"Token": "Token", "Offset": "Offset"}
TUPLE_MODULES = {"typing", "collections", "types"}


def closed_tuple_types(index: "Index", production: str) -> bool:
    resolver = index.partials
    assert resolver is not None
    namedtuple = resolver.imports[production].get("NamedTuple")
    if (
        namedtuple is None
        or namedtuple[0] != "typing.NamedTuple"
        or TUPLE_MODULES.intersection(resolver.modules)
    ):
        return False
    for name in CONSTRUCTORS:
        cls = resolver.binding(production, name)
        if (
            not isinstance(cls, ast.ClassDef)
            or dump(cls) not in TOKEN_TUPLES
            or resolver.binding(production, "NamedTuple", cls) is not namedtuple[1]
        ):
            return False
    return True


def literal_arguments(
    call: ast.Call, fields: tuple[str, ...], required: tuple[str, ...] = ()
) -> bool:
    """Bind the supported literal arguments to the already verified signature."""
    if len(call.args) > len(fields):
        return False
    values = dict(zip(fields[: len(call.args)], call.args, strict=True))
    for kw in call.keywords:
        if kw.arg not in fields or kw.arg in values:
            return False
        assert kw.arg is not None
        values[kw.arg] = kw.value
    return all(field in values for field in required) and all(
        isinstance(node, ast.Constant)
        and (
            type(node.value) is str
            if field in TEXT_FIELDS
            else type(node.value) in {int, type(None)}
        )
        for field, node in values.items()
    )


class TestBody:
    def __init__(self, imported: dict[str, TupleType], bound_names: set[str]):
        self.imported = imported
        self.bound_names = bound_names
        self.locals: dict[str, TupleType] = {}

    def tuple_value(self, expr: ast.expr) -> TupleType | None:
        if isinstance(expr, ast.Name):
            return self.locals.get(expr.id)
        if not isinstance(expr, ast.Call) or not isinstance(expr.func, ast.Name):
            return None
        owner = self.imported.get(expr.func.id)
        if owner == "Token" and literal_arguments(
            expr, (*TEXT_FIELDS, *OFFSET_FIELDS), TEXT_FIELDS
        ):
            return owner
        if owner == "Offset" and literal_arguments(expr, OFFSET_FIELDS):
            return owner
        return None

    def instance(self, expr: ast.expr) -> TupleType | None:
        if isinstance(expr, ast.Attribute) and expr.attr == "offset":
            return "Offset" if self.tuple_value(expr.value) == "Token" else None
        return self.tuple_value(expr)

    def assertion(self, expr: ast.expr) -> bool:
        if isinstance(expr, ast.Compare):
            if len(expr.ops) != 1 or not isinstance(expr.ops[0], ast.Eq):
                return False
            left = self.instance(expr.left)
            return left is not None and left == self.instance(expr.comparators[0])
        if isinstance(expr, ast.UnaryOp) and isinstance(expr.op, ast.Not):
            expr = expr.operand
        return (
            isinstance(expr, ast.Call)
            and isinstance(expr.func, ast.Attribute)
            and expr.func.attr == "matches"
            and self.tuple_value(expr.func.value) == "Token"
            and not expr.args
            and literal_arguments(expr, TEXT_FIELDS, TEXT_FIELDS)
        )

    def proves(self, body: list[ast.stmt]) -> bool:
        asserted = False
        for stmt in body:
            if isinstance(stmt, ast.Assert):
                if stmt.msg is not None or not self.assertion(stmt.test):
                    return False
                asserted = True
                continue
            pair = direct_assignment(stmt)
            if (
                pair is None
                or not isinstance(name := pair[0], ast.Name)
                or name.id in self.locals
                or name.id in self.bound_names
                or (owner := self.instance(pair[1])) is None
            ):
                return False
            self.locals[name.id] = owner
        return asserted


def closed_operations(index: "Index", sid: str, path: str, library: str) -> bool:
    fn = index.syntax.get(sid)
    if (
        not isinstance(fn, ast.FunctionDef)
        or fn.decorator_list
        or fn.args.posonlyargs
        or fn.args.args
        or fn.args.kwonlyargs
        or fn.args.vararg
        or fn.args.kwarg
        or len(fn.body) > 16
    ):
        return False
    resolver = index.partials
    assert resolver is not None
    imports = resolver.imports[path]
    known = {
        name: owner
        for name, owner in CONSTRUCTORS.items()
        if (entry := imports.get(name)) is not None
        and entry[0] == f"{library}.{name}"
        and isinstance(entry[1], ast.ImportFrom)
        and resolver.binding(path, name, fn) is entry[1]
    }
    return TestBody(known, set(resolver.scopes[path].counts)).proves(fn.body)


class TokenizerOperationsFallback:
    def __init__(
        self,
        registration: PytestRegistration,
        regex: RegexInitializerFallback | None,
        *,
        token_operations: bool,
        regex_helpers: bool,
    ):
        self.indexes = registration.middle.indexes
        self.routes: dict[str, list[tuple[str, str, bool]]] = {}
        self.proofs: dict[str, list[Callable[[Index, str, str, str], bool]]] = {}
        self.cache: dict[tuple[str, str], bool] = {}
        before, _ = self.indexes
        for path, routes in registration.test_modules.items():
            for converter, production in routes:
                if production not in self.proofs:
                    proofs = self.proofs.setdefault(production, [])
                    if token_operations and all(
                        closed_tuple_types(index, production) for index in self.indexes
                    ):
                        proofs.append(closed_operations)
                    if regex_helpers:
                        proofs.append(closed_regex_operations)
                if not self.proofs[production]:
                    continue
                library = before.nodes[f"{production}::<module>"].name
                isolated_production = (
                    registration.body_edits.get(production) == {converter}
                    or regex is not None
                    and regex.routes.get((path, production)) == converter
                )
                self.routes.setdefault(path, []).append((library, production, isolated_production))

    def excludes(self, sid: str, seed_path: str) -> bool:
        path = sid.partition("::")[0]
        for library, production, isolated in self.routes.get(path, ()):
            if seed_path != path and (seed_path != production or not isolated):
                continue
            key = (sid, library)
            if key not in self.cache:
                self.cache[key] = any(
                    all(proof(index, sid, path, library) for index in self.indexes)
                    for proof in self.proofs[production]
                )
            if self.cache[key]:
                return True
        return False

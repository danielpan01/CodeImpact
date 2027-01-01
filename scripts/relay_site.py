"""Relay v1 source vocabulary. Coordinates use UTF-8 bytes, ends exclusive."""

import ast
from hashlib import sha256

from scripts.operation_record import digest

DEFS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
COMPS = (ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)
SIDES = ("base", "head")


def names(tree):
    """Lexical decorator bindings. Refuse to guess through a second store."""
    result = {}
    for n in ast.walk(tree):
        pairs = []
        if isinstance(n, ast.Import):
            pairs = [(a.asname or a.name, a.name) for a in n.names]
        if isinstance(n, ast.ImportFrom):
            pairs = [(a.asname or a.name, f"{n.module}.{a.name}") for a in n.names]
        if isinstance(n, ast.arg):
            pairs = [(n.arg, None)]

        if isinstance(n, DEFS):
            pairs = [(n.name, None)]
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            pairs = [(n.id, None)]
        for k, v in pairs:
            result[k] = None if k in result else v
    return result


def decorators(fn, bindings):
    for d in fn.decorator_list:
        x = d.func if isinstance(d, ast.Call) else d
        if isinstance(x, ast.Name):
            yield bindings.get(x.id, x.id)
        if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name):
            if x.value.id == fn.name and x.attr in ("setter", "deleter", "getter"):
                yield "property"
            yield f"{bindings.get(x.value.id)}.{x.attr}"


def phase(node, key, index, inherited, bindings):
    """Lexical evaluation phase. The dynamic stack stays separate."""
    if key == "decorator_list":
        return "decorator"
    if key == "finalbody":
        return "cleanup"
    if isinstance(node, ast.ExceptHandler):
        return "exception"
    if key != "body":
        return inherited
    if isinstance(node, ast.ClassDef):
        return "class construction"
    if isinstance(node, ast.Lambda):
        return "invocation"
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        tags = set(decorators(node, bindings))
        if tags & {"pytest.fixture", "pytest.yield_fixture"}:
            points = [
                i
                for i, s in enumerate(node.body)
                if isinstance(s, (ast.Expr, ast.Assign)) and isinstance(s.value, ast.Yield)
            ]
            if points and index > points[0]:
                return "fixture teardown"
            return "fixture setup"
        if inherited != "class construction":
            return "invocation"
        if tags & {"property", "functools.cached_property"}:
            return "property"
        if node.name in ("__init__", "__new__"):
            return "constructor"
        if node.name in ("__get__", "__set__", "__delete__"):
            return "descriptor"
        return "invocation"
    return inherited


def coordinates(node):
    return node.lineno, node.col_offset, node.end_lineno, node.end_col_offset


def signature(node):
    return sha256(ast.dump(node).encode()).hexdigest()


def address(entry):
    return entry["kind"], entry["symbol"], tuple(entry["span"])


def token(pair, revisions):
    return digest([revisions, pair]) if pair else None

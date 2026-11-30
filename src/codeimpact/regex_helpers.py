"""Closed source proofs for the tokenizer's unchanged regex helpers."""

import ast
from typing import TYPE_CHECKING

from codeimpact.middle_tokens import RE_PARTITION_SETUP, STRING_RE_SETUP, statements
from codeimpact.partial_bindings import PartialBindings, dotted
from codeimpact.regex_initializer import REGEX_MODULES
from codeimpact.xml_declaration import direct_assignment, dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

PARSE_STRING_LITERAL = statements('''
def parse_string_literal(src: str) -> tuple[str, str]:
    """parse a string literal's source into (prefix, string)"""
    match = _string_re.match(src)
    assert match is not None
    return match.group(1), match.group(2)
''')
MAX_TEXT = 128
MAX_ROWS = 16


def direct_import(
    resolver: PartialBindings, path: str, name: str, target: str, use: ast.AST
) -> bool:
    entry = resolver.imports[path].get(name)
    return (
        entry is not None and entry[0] == target and resolver.binding(path, name, use) is entry[1]
    )


def text_literal(node: ast.expr) -> str | None:
    if (
        isinstance(node, ast.Constant)
        and type(node.value) is str
        and len(node.value) <= MAX_TEXT
        and node.value.isascii()
        and node.value.isprintable()
    ):
        return node.value
    return None


def expected_tuple(node: ast.expr, values: tuple[str, ...]) -> bool:
    return isinstance(node, ast.Tuple) and tuple(map(text_literal, node.elts)) == values


def exact_equality(stmt: ast.stmt) -> tuple[ast.expr, ast.expr] | None:
    match stmt:
        case ast.Assert(test=ast.Compare(left=left, ops=[ast.Eq()], comparators=[right]), msg=None):
            return left, right
        case _:
            return None


def partition_test(
    fn: ast.FunctionDef,
    resolver: PartialBindings,
    path: str,
    library: str,
    production: str,
) -> bool:
    if len(fn.body) != 2 or fn.args.args or fn.decorator_list:
        return False
    assignment = direct_assignment(fn.body[0])
    equality = exact_equality(fn.body[1])
    if assignment is None or equality is None:
        return False
    result, call = assignment
    if (
        not isinstance(result, ast.Name)
        or result.id in resolver.scopes[path].counts
        or not isinstance(equality[0], ast.Name)
        or equality[0].id != result.id
        or not isinstance(call, ast.Call)
        or dotted(call.func) != "_re_partition"
        or len(call.args) != 2
        or call.keywords
    ):
        return False
    compile_call, subject = call.args
    if (
        not isinstance(compile_call, ast.Call)
        or dotted(compile_call.func) != "re.compile"
        or len(compile_call.args) != 1
        or compile_call.keywords
        or (text := text_literal(subject)) is None
        or (pattern := text_literal(compile_call.args[0])) not in {"b", "z"}
    ):
        return False
    assert pattern is not None
    helper = resolver.binding(production, "_re_partition")
    if not (
        direct_import(resolver, path, "_re_partition", f"{library}._re_partition", fn)
        and direct_import(resolver, path, "re", "re", fn)
        and isinstance(helper, ast.FunctionDef)
        and dump(helper) in RE_PARTITION_SETUP
    ):
        return False
    # These single ASCII letters have no regex metacharacters or flags.
    # Searching them is equivalent to finding the first literal occurrence.
    start = text.find(pattern)
    expected = (
        (text, "", "") if start < 0 else (text[:start], text[start : start + 1], text[start + 1 :])
    )
    return expected_tuple(equality[1], expected)


def parse_literal_test(
    fn: ast.FunctionDef,
    resolver: PartialBindings,
    path: str,
    library: str,
    production: str,
) -> bool:
    if len(fn.body) != 1 or len(fn.args.args) != 2 or len(fn.decorator_list) != 1:
        return False
    source, expected = (arg.arg for arg in fn.args.args)
    if source == expected or {"parse_string_literal", "request"} & {source, expected}:
        return False
    equality = exact_equality(fn.body[0])
    if equality is None:
        return False
    match equality:
        case (
            ast.Call(
                func=ast.Name(id="parse_string_literal"), args=[ast.Name(id=arg)], keywords=[]
            ),
            ast.Name(id=result),
        ) if (arg, result) == (source, expected):
            pass
        case _:
            return False
    match fn.decorator_list[0]:
        case ast.Call(
            func=mark,
            keywords=[],
            args=[
                ast.Tuple(elts=[ast.Constant(value=first), ast.Constant(value=second)]),
                ast.Tuple(elts=rows) | ast.List(elts=rows),
            ],
        ) if dotted(mark) == "pytest.mark.parametrize" and (first, second) == (source, expected):
            pass
        case _:
            return False
    helper = resolver.binding(production, "parse_string_literal")
    binding = resolver.binding(production, "_string_re", helper)
    if not (
        1 <= len(rows) <= MAX_ROWS
        and direct_import(resolver, path, "pytest", "pytest", fn.decorator_list[0])
        and direct_import(
            resolver, path, "parse_string_literal", f"{library}.parse_string_literal", fn
        )
        and isinstance(helper, ast.FunctionDef)
        and dump(helper) in PARSE_STRING_LITERAL
        and isinstance(binding, ast.Assign)
        and dump(binding) in STRING_RE_SETUP
        and direct_import(resolver, production, "re", "re", binding)
    ):
        return False
    for row in rows:
        if not isinstance(row, ast.Tuple) or len(row.elts) != 2:
            return False
        text = text_literal(row.elts[0])
        if text is None:
            return False
        # The first group consumes exactly the prefix before the first quote.
        # With these printable literals the second group consumes the remainder.
        split = next((i for i, char in enumerate(text) if char in ('"', "'")), None)
        if split is None or not expected_tuple(row.elts[1], (text[:split], text[split:])):
            return False
    return True


def closed_regex_operations(index: "Index", sid: str, path: str, library: str) -> bool:
    fn = index.syntax.get(sid)
    if (
        not isinstance(fn, ast.FunctionDef)
        or fn.args.posonlyargs
        or fn.args.kwonlyargs
        or fn.args.defaults
        or fn.args.vararg
        or fn.args.kwarg
    ):
        return False
    resolver = index.partials
    assert resolver is not None
    if REGEX_MODULES.intersection(resolver.modules):
        return False
    production = resolver.modules[library]
    if fn.decorator_list:
        return parse_literal_test(fn, resolver, path, library, production)
    return partition_test(fn, resolver, path, library, production)

"""Closed token and offset proofs for three audited f-string inputs."""

import ast
from typing import TYPE_CHECKING

from codeimpact.middle_tokens import NAMED_ESCAPE_INITIALIZER, middle_guard, statements
from codeimpact.regex_helpers import direct_import
from codeimpact.regex_initializer import named_escape_helper
from codeimpact.token_ordinary_strings import TokenRecord
from codeimpact.xml_declaration import dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

VERSION_312 = statements("sys.version_info >= (3, 12)")
RESTORE_CURLY = statements("""
if '{' in tok_text or '}' in tok_text:
    new_tok_text = curly_escape(tok_text)
    ecol += len(new_tok_text) - len(tok_text)
    tok_text = new_tok_text
""")
EMPTY_FSTRING = "f''"
NAMED_MIDDLE = r" \N{SNOWMAN}"
# These are raw standard tokenizer text and columns before brace restoration.
# Brace restoration accounts for each apparent column gap on the ASCII lines.
RAW_FSTRINGS = {
    EMPTY_FSTRING: (
        ("FSTRING_START", "f'", 0, 2),
        ("FSTRING_END", "'", 2, 3),
    ),
    'f" a {{ {b} }} c"': (
        ("FSTRING_START", 'f"', 0, 2),
        ("FSTRING_MIDDLE", " a {", 2, 6),
        ("FSTRING_MIDDLE", " ", 7, 8),
        ("OP", "{", 8, 9),
        ("NAME", "b", 9, 10),
        ("OP", "}", 10, 11),
        ("FSTRING_MIDDLE", " }", 11, 13),
        ("FSTRING_MIDDLE", " c", 14, 16),
        ("FSTRING_END", '"', 16, 17),
    ),
    r'f" \N{SNOWMAN} "': (
        ("FSTRING_START", 'f"', 0, 2),
        ("FSTRING_MIDDLE", NAMED_MIDDLE, 2, 14),
        ("FSTRING_MIDDLE", " ", 14, 15),
        ("FSTRING_END", '"', 15, 16),
    ),
}


def version_branches(stmt: ast.stmt, index: "Index", path: str) -> tuple[ast.stmt, ast.stmt] | None:
    resolver = index.partials
    assert resolver is not None
    if (
        isinstance(stmt, ast.If)
        and dump(ast.Expr(value=stmt.test)) in VERSION_312
        and len(stmt.body) == len(stmt.orelse) == 1
        and "sys" not in resolver.modules
        and direct_import(resolver, path, "sys", "sys", stmt)
    ):
        return stmt.body[0], stmt.orelse[0]
    return None


def restores_fstring_braces(index: "Index", converter: str, production: str) -> bool:
    resolver = index.partials
    assert resolver is not None
    fn = index.syntax.get(converter)
    if not isinstance(fn, ast.FunctionDef):
        return False
    guard = middle_guard(fn)
    if guard is None or len(guard.body) != 1 or dump(guard.body[0]) not in RESTORE_CURLY:
        return False
    call = next(
        node
        for node in ast.walk(guard)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "curly_escape"
    )
    binding = index.call_bindings.get(call)
    helper = resolver.binding(production, "curly_escape", call)
    scope = resolver.scopes[production]
    if not (
        binding is not None
        and binding.source == converter
        and binding.target == f"{production}::curly_escape"
        and isinstance(helper, ast.FunctionDef)
        and "enumerate" not in scope.counts
        and "enumerate" not in scope.blocked
        and named_escape_helper(helper, "NAMED_UNICODE_RE")
    ):
        return False
    pattern = resolver.binding(production, "NAMED_UNICODE_RE", helper)
    return (
        isinstance(pattern, ast.Assign)
        and dump(pattern) in NAMED_ESCAPE_INITIALIZER
        and direct_import(resolver, production, "re", "re", pattern)
    )


def fstring_records(source: str) -> tuple[tuple[TokenRecord, ...], tuple[TokenRecord, ...]] | None:
    """Derive the modern and legacy records using the verified converter scope."""
    raw = RAW_FSTRINGS.get(source)
    if raw is None:
        return None
    tail: tuple[TokenRecord, ...] = (
        ("NEWLINE", "", 1, len(source.encode("utf-8"))),
        ("ENDMARKER", "", 2, 0),
    )
    modern = []
    cursor = 0
    for kind, text, start, end in raw:
        restored = text
        if kind == "FSTRING_MIDDLE" and text != NAMED_MIDDLE:
            # The audited capture preserves the full named Unicode escape.
            # Ordinary braces are outside that capture and are doubled.
            restored = text.replace("{", "{{").replace("}", "}}")
        adjusted_end = end + (len(restored) - len(text))
        if start != cursor or source[start:adjusted_end] != restored:
            return None
        modern.append((kind, restored, 1, cursor))
        cursor += len(restored.encode("utf-8"))
        if cursor != adjusted_end:
            return None
    if cursor != len(source):
        return None
    return (*modern, *tail), (("STRING", source, 1, 0), *tail)

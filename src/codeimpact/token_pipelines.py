"""Closed tests that pass freshly tokenized literals to source-owned consumers."""

import ast
import re
from typing import TYPE_CHECKING

from codeimpact.middle_tokens import statements
from codeimpact.regex_helpers import direct_import, exact_equality
from codeimpact.regex_initializer import REGEX_MODULES
from codeimpact.token_operations import closed_tuple_types
from codeimpact.token_ordinary_strings import (
    ADJACENT_STREAMS,
    MULTILINE_RECORDS,
    MULTILINE_SOURCE,
    NUMERIC_ASSIGNMENT_RECORDS,
    NUMERIC_ASSIGNMENT_SOURCE,
    TokenText,
    matches_token_assertion,
)
from codeimpact.token_versioned_fstrings import (
    EMPTY_FSTRING,
    fstring_records,
    restores_fstring_braces,
    version_branches,
)
from codeimpact.xml_declaration import direct_assignment, dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

REVERSE_HELPER = statements("""
def reversed_enumerate(
        tokens: Sequence[Token],
) -> Generator[tuple[int, Token]]:
    for i in reversed(range(len(tokens))):
        yield i, tokens[i]
""")

STRING_PARTS_HELPER = statements('''
def rfind_string_parts(tokens: Sequence[Token], i: int) -> tuple[int, ...]:
    """find the indicies of the string parts of a (joined) string literal

    - `i` should start at the end of the string literal
    - returns `()` (an empty tuple) for things which are not string literals
    """
    ret = []
    depth = 0
    for i in range(i, -1, -1):
        token = tokens[i]
        if token.name == 'STRING':
            ret.append(i)
        elif token.name in NON_CODING_TOKENS:
            pass
        elif token.src == ')':
            depth += 1
        elif depth and token.src == '(':
            depth -= 1
            if depth == 0:
                for j in range(i - 1, -1, -1):
                    tok = tokens[j]
                    if tok.name in NON_CODING_TOKENS:
                        pass
                    elif (
                            tok.src in {']', ')'} or (
                                tok.name == 'NAME' and
                                tok.src not in keyword.kwlist
                            )
                    ):
                        return ()
                    else:
                        break
                break
        elif depth:
            return ()
        else:
            break
    return tuple(reversed(ret))
''')

NON_CODING = statements("""
NON_CODING_TOKENS = frozenset(('COMMENT', ESCAPED_NL, 'NL', UNIMPORTANT_WS))
""")
UNIMPORTANT_SPACE = statements("UNIMPORTANT_WS = 'UNIMPORTANT_WS'")
TOKENIZER_MODULES = REGEX_MODULES | {"__future__", "codecs", "io", "itertools", "token", "tokenize"}


# For the single audited assignment, the ASCII columns plus the loop's
# whitespace insertions fix every Token field. The generator first yields
# index 6, then descends to 0 without replacing or modifying the list.
def reverse_consumer_shape() -> tuple[str, ...]:
    entries = []
    for i, (kind, text, line, offset) in enumerate(NUMERIC_ASSIGNMENT_RECORDS):
        kind_arg = kind if kind == "UNIMPORTANT_WS" else repr(kind)
        fields = f"name={kind_arg}, src={text!r}" if kind == "NEWLINE" else f"{kind_arg}, {text!r}"
        entries.append(f"({i}, Token({fields}, line={line}, utf8_byte_offset={offset}))")
    return tuple(
        map(
            dump,
            ast.parse(f"""
ret = reversed_enumerate(tokens)
assert next(ret) == {entries[-1]}
rest = list(ret)
assert rest == [{", ".join(reversed(entries[:-1]))}]
""").body,
        )
    )


REVERSE_CONSUMER = reverse_consumer_shape()

# These spellings begin with one NAME or STRING token on the verified
# standard-library stream. Index zero never enters the backward paren scan.
LITERAL_SOURCES = {'""', "b''", "r'''.'''"}
MAX_ROWS = 16
# A single physical line of ordinary tokens. Restrict the lexical split
# to the audited spellings so string prefixes, escapes and comments never enter it.
PARENTHESIZED_SOURCES = {
    '("foo")',
    '((("foo")))',
    'a + ("foo")',
    'a or ("foo")',
    'x(1, "foo")',
    'x ("foo")',
    'x[0]("foo")',
    'x(0)("foo")',
}
PARENTHESIZED_TOKEN = re.compile(r'"foo"|[a-z]+|[0-9]+| +|[\[\]()+,]')
PARENTHESIZED_KINDS = {
    '"foo"': "STRING",
    " ": "UNIMPORTANT_WS",
    "a": "NAME",
    "or": "NAME",
    "x": "NAME",
    "0": "NUMBER",
    "1": "NUMBER",
}
NON_CODING_KINDS = {"COMMENT", "ESCAPED_NL", "NL", "UNIMPORTANT_WS"}


def parenthesized_result(source: str, start: int) -> tuple[int, ...] | None:
    if source not in PARENTHESIZED_SOURCES:
        return None
    # For this grammar the converter emits one item per lexeme and one
    # UNIMPORTANT_WS per inter-token gap. NEWLINE and ENDMARKER come later.
    tokens = PARENTHESIZED_TOKEN.findall(source)
    if "".join(tokens) != source or start != len(tokens) - 1 or tokens[start] != ")":
        return None
    return string_parts_result(
        tuple((PARENTHESIZED_KINDS.get(text, "OP"), text) for text in tokens), start
    )


def string_parts_result(tokens: tuple[TokenText, ...], start: int) -> tuple[int, ...] | None:
    """Trace the audited backward search up to its first boundary."""
    depth = 0
    parts = []
    for i in range(start, -1, -1):
        kind, current = tokens[i]
        if kind == "STRING":
            parts.append(i)
        elif kind in NON_CODING_KINDS:
            continue
        elif current == ")":
            depth += 1
        elif depth and current == "(":
            depth -= 1
            if depth == 0:
                preceding_kind, preceding = next(
                    (token for token in reversed(tokens[:i]) if token[0] not in NON_CODING_KINDS),
                    ("", ""),
                )
                # 'x' is a NAME outside kwlist. 'or' is a NAME inside kwlist
                # on the supported Python versions, established under the import guard.
                if preceding in {"]", ")"} or (preceding_kind == "NAME" and preceding == "x"):
                    return ()
                if preceding not in {"", "+"} and (preceding_kind, preceding) != ("NAME", "or"):
                    return None
                break
        elif depth:
            return ()
        else:
            break
    return tuple(reversed(parts)) if depth == 0 else None


def binds_call(index: "Index", call: ast.Call, sid: str, target: str) -> bool:
    binding = index.call_bindings.get(call)
    return binding is not None and binding.source == sid and binding.target == target


def untouched(index: "Index", path: str, names: set[str]) -> bool:
    resolver = index.partials
    assert resolver is not None
    scope = resolver.scopes[path]
    return not names.intersection(scope.counts.keys() | scope.blocked)


def reverse_consumer(
    fn: ast.FunctionDef, index: "Index", sid: str, path: str, library: str, production: str
) -> bool:
    resolver = index.partials
    assert resolver is not None
    helper = resolver.binding(production, "reversed_enumerate")
    ws = resolver.binding(production, "UNIMPORTANT_WS")
    assignment = direct_assignment(fn.body[1])
    return (
        not fn.args.args
        and not fn.decorator_list
        and assignment is not None
        and isinstance(assignment[1], ast.Call)
        and tuple(map(dump, fn.body[1:])) == REVERSE_CONSUMER
        and binds_call(index, assignment[1], sid, f"{production}::reversed_enumerate")
        and untouched(index, path, {"next", "list", "ret", "rest"})
        and untouched(index, production, {"reversed", "range", "len"})
        and isinstance(helper, ast.FunctionDef)
        and dump(helper) in REVERSE_HELPER
        and isinstance(ws, ast.Assign)
        and dump(ws) in UNIMPORTANT_SPACE
        and all(
            direct_import(resolver, path, name, f"{library}.{name}", fn)
            for name in ("reversed_enumerate", "Token", "UNIMPORTANT_WS")
        )
    )


def parameter_rows(
    fn: ast.FunctionDef, names: tuple[str, ...], index: "Index", path: str
) -> list[ast.expr] | None:
    if (
        tuple(arg.arg for arg in fn.args.args) != names
        or len(set(names)) != len(names)
        or {"request", "src_to_tokens", "rfind_string_parts"}.intersection(names)
        or len(fn.decorator_list) != 1
    ):
        return None
    resolver = index.partials
    assert resolver is not None
    mark = fn.decorator_list[0]
    match mark:
        case ast.Call(
            func=ast.Attribute(
                value=ast.Attribute(value=ast.Name(id="pytest"), attr="mark"),
                attr="parametrize",
            ),
            args=[columns, ast.List(elts=rows) | ast.Tuple(elts=rows)],
            keywords=[],
        ):
            if not (
                1 <= len(rows) <= MAX_ROWS
                and direct_import(resolver, path, "pytest", "pytest", mark)
            ):
                return None
            if len(names) == 1 and isinstance(columns, ast.Constant) and columns.value == names[0]:
                return rows
            if (
                len(names) > 1
                and isinstance(columns, ast.Tuple)
                and (
                    tuple(
                        col.value if isinstance(col, ast.Constant) else None for col in columns.elts
                    )
                    == names
                )
            ):
                return rows
            return None
        case _:
            return None


def literal_rows(fn: ast.FunctionDef, source: ast.Name, index: "Index", path: str) -> bool:
    rows = parameter_rows(fn, (source.id,), index, path)
    return rows is not None and all(
        isinstance(row, ast.Constant) and type(row.value) is str and row.value in LITERAL_SOURCES
        for row in rows
    )


def proves_parenthesized_row(row: ast.expr, width: int) -> bool:
    if not (
        isinstance(row, ast.Tuple)
        and len(row.elts) == width
        and all(isinstance(cell, ast.Constant) for cell in row.elts)
    ):
        return False
    source, start, *expected = [cell.value for cell in row.elts if isinstance(cell, ast.Constant)]
    return (
        type(source) is str
        and type(start) is int
        and all(type(value) is int for value in expected)
        and parenthesized_result(source, start) == tuple(expected)
    )


def proves_adjacent_row(row: ast.expr) -> bool:
    match row:
        case ast.Tuple(
            elts=[
                ast.Constant(value=source),
                ast.Constant(value=start),
                ast.Tuple(elts=expected),
            ],
        ) if type(source) is str and type(start) is int:
            audited = ADJACENT_STREAMS.get(source)
            if audited is None or start != audited[0]:
                return False
            positions = string_parts_result(audited[1], start)
            return (
                positions is not None
                and len(expected) == len(positions)
                and all(
                    isinstance(node, ast.Constant)
                    and type(node.value) is int
                    and node.value == position
                    for node, position in zip(expected, positions, strict=True)
                )
            )
        case _:
            return False


def closed_string_parts(
    fn: ast.FunctionDef, index: "Index", path: str, library: str, production: str
) -> ast.FunctionDef | None:
    resolver = index.partials
    assert resolver is not None
    helper = resolver.binding(production, "rfind_string_parts")
    non_coding = resolver.binding(production, "NON_CODING_TOKENS")
    if (
        direct_import(resolver, path, "rfind_string_parts", f"{library}.rfind_string_parts", fn)
        and isinstance(helper, ast.FunctionDef)
        and dump(helper) in STRING_PARTS_HELPER
        and isinstance(non_coding, ast.Assign)
        and dump(non_coding) in NON_CODING
        and untouched(index, production, {"reversed", "range", "tuple"})
    ):
        return helper
    return None


def string_parts_consumer(
    fn: ast.FunctionDef,
    index: "Index",
    sid: str,
    path: str,
    library: str,
    production: str,
    tokens: str,
    source: ast.expr,
    token_string_parts: bool,
    token_adjacent_strings: bool,
) -> bool:
    resolver = index.partials
    assert resolver is not None
    match exact_equality(fn.body[1]):
        case (
            ast.Call(
                func=ast.Name(id="rfind_string_parts"),
                args=[ast.Name(id=local), position],
                keywords=[],
            ) as call,
            expected,
        ) if local == tokens:
            pass
        case _:
            return False
    helper = closed_string_parts(fn, index, path, library, production)
    if helper is None or not binds_call(index, call, sid, f"{production}::rfind_string_parts"):
        return False
    if (
        (token_string_parts or token_adjacent_strings)
        and isinstance(source, ast.Name)
        and isinstance(position, ast.Name)
        and "keyword" not in resolver.modules
        and direct_import(resolver, production, "keyword", "keyword", helper)
        and isinstance(ws := resolver.binding(production, "UNIMPORTANT_WS"), ast.Assign)
        and dump(ws) in UNIMPORTANT_SPACE
    ):
        names: tuple[str, ...] = (source.id, position.id)
        if token_adjacent_strings and isinstance(expected, ast.Name):
            names = (*names, expected.id)
            rows = parameter_rows(fn, names, index, path)
            return (
                tokens not in names
                and rows is not None
                and all(proves_adjacent_row(row) for row in rows)
            )
        if not token_string_parts or not isinstance(expected, ast.Tuple):
            return False
        if len(expected.elts) == 1 and isinstance(expected.elts[0], ast.Name):
            names = (*names, expected.elts[0].id)
        elif expected.elts:
            return False
        rows = parameter_rows(fn, names, index, path)
        return (
            tokens not in names
            and rows is not None
            and all(proves_parenthesized_row(row, len(names)) for row in rows)
        )
    if not (
        isinstance(position, ast.Constant)
        and type(position.value) is int
        and position.value == 0
        and isinstance(expected, ast.Tuple)
    ):
        return False
    if isinstance(source, ast.Constant) and source.value == "print":
        return not fn.args.args and not fn.decorator_list and not expected.elts
    return (
        isinstance(source, ast.Name)
        and source.id != tokens
        and literal_rows(fn, source, index, path)
        and len(expected.elts) == 1
        and isinstance(expected.elts[0], ast.Constant)
        and type(expected.elts[0].value) is int
        and expected.elts[0].value == 0
    )


def assigned_text(
    fn: ast.FunctionDef, index: "Index", path: str, tokens: str, source: ast.expr
) -> str | None:
    if not isinstance(source, ast.Name):
        return None
    match direct_assignment(fn.body[0]):
        case ast.Name(id=local), ast.Constant(value=text) if (
            local == source.id
            and local != tokens
            and type(text) is str
            and untouched(index, path, {local})
        ):
            return text
        case _:
            return None


def multiline_consumer(
    fn: ast.FunctionDef,
    index: "Index",
    path: str,
    library: str,
    production: str,
    tokens: str,
    source: ast.expr,
) -> bool:
    resolver = index.partials
    assert resolver is not None
    ws = resolver.binding(production, "UNIMPORTANT_WS")
    return (
        not (fn.decorator_list or fn.args.args)
        and assigned_text(fn, index, path, tokens, source) == MULTILINE_SOURCE
        and isinstance(ws, ast.Assign)
        and dump(ws) in UNIMPORTANT_SPACE
        and direct_import(resolver, path, "Token", f"{library}.Token", fn)
        and matches_token_assertion(fn.body[2], tokens, MULTILINE_RECORDS)
    )


def empty_fstring_branch(
    stmt: ast.stmt,
    index: "Index",
    sid: str,
    production: str,
    tokens: str,
    stream: tuple[TokenText, ...],
) -> bool:
    match exact_equality(stmt):
        case (
            ast.Call(
                func=ast.Name(id="rfind_string_parts"),
                args=[ast.Name(id=local), ast.Constant(value=start)],
                keywords=[],
            ) as call,
            ast.Tuple(elts=items),
        ) if (
            local == tokens
            and type(start) is int
            and start == 0
            and binds_call(index, call, sid, f"{production}::rfind_string_parts")
        ):
            expected = string_parts_result(stream, start)
            return (
                expected is not None
                and len(items) == len(expected)
                and all(
                    isinstance(item, ast.Constant)
                    and type(item.value) is int
                    and item.value == part
                    for item, part in zip(items, expected, strict=True)
                )
            )
        case _:
            return False


def versioned_consumer(
    fn: ast.FunctionDef,
    index: "Index",
    sid: str,
    converter: str,
    library: str,
    tokens: str,
    source: ast.expr,
) -> bool:
    if fn.decorator_list or fn.args.args:
        return False
    path = index.nodes[sid].path
    production = index.nodes[converter].path
    branches = version_branches(fn.body[-1], index, path)
    if branches is None:
        return False
    if len(fn.body) == 2:
        if (
            not isinstance(source, ast.Constant)
            or source.value != EMPTY_FSTRING
            or closed_string_parts(fn, index, path, library, production) is None
        ):
            return False
        records = fstring_records(EMPTY_FSTRING)
        assert records is not None
        return all(
            empty_fstring_branch(
                stmt,
                index,
                sid,
                production,
                tokens,
                tuple((kind, text) for kind, text, _, _ in stream),
            )
            for stmt, stream in zip(branches, records, strict=True)
        )

    text = assigned_text(fn, index, path, tokens, source)
    records = fstring_records(text) if text is not None and text != EMPTY_FSTRING else None
    resolver = index.partials
    assert resolver is not None
    return (
        records is not None
        and direct_import(resolver, path, "Token", f"{library}.Token", fn)
        and restores_fstring_braces(index, converter, production)
        and all(
            matches_token_assertion(stmt, tokens, stream)
            for stmt, stream in zip(branches, records, strict=True)
        )
    )


def closed_token_pipeline(
    index: "Index",
    sid: str,
    converter: str,
    library: str,
    *,
    token_string_parts: bool = False,
    token_adjacent_strings: bool = False,
    token_versioned_fstrings: bool = False,
) -> bool:
    fn = index.syntax.get(sid)
    if not isinstance(fn, ast.FunctionDef):
        return False
    has_source_assignment = (token_adjacent_strings or token_versioned_fstrings) and len(
        fn.body
    ) == 3
    if not has_source_assignment and len(fn.body) not in {2, 5}:
        return False
    args = fn.args
    if args.posonlyargs or args.kwonlyargs or args.defaults or args.vararg or args.kwarg:
        return False
    path = index.nodes[sid].path
    production = index.nodes[converter].path
    resolver = index.partials
    assert resolver is not None
    match direct_assignment(fn.body[1 if has_source_assignment else 0]):
        case (
            ast.Name(id=tokens),
            ast.Call(func=ast.Name(id="src_to_tokens"), args=[source], keywords=[]) as call,
        ):
            pass
        case _:
            return False
    if not (
        not TOKENIZER_MODULES.intersection(resolver.modules)
        and untouched(index, path, {tokens})
        and binds_call(index, call, sid, converter)
        and direct_import(resolver, path, "src_to_tokens", f"{library}.src_to_tokens", fn)
        and closed_tuple_types(index, production)
    ):
        return False
    if token_versioned_fstrings and len(fn.body) in {2, 3} and isinstance(fn.body[-1], ast.If):
        return versioned_consumer(fn, index, sid, converter, library, tokens, source)
    if has_source_assignment:
        return token_adjacent_strings and multiline_consumer(
            fn, index, path, library, production, tokens, source
        )
    if len(fn.body) == 5:
        return (
            tokens == "tokens"
            and isinstance(source, ast.Constant)
            and source.value == NUMERIC_ASSIGNMENT_SOURCE
            and reverse_consumer(fn, index, sid, path, library, production)
        )
    return string_parts_consumer(
        fn,
        index,
        sid,
        path,
        library,
        production,
        tokens,
        source,
        token_string_parts,
        token_adjacent_strings,
    )

"""Closed tests that pass freshly tokenized literals to source-owned consumers."""

import ast
from typing import TYPE_CHECKING

from codeimpact.middle_tokens import statements
from codeimpact.regex_helpers import direct_import, exact_equality
from codeimpact.regex_initializer import REGEX_MODULES
from codeimpact.token_operations import closed_tuple_types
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
REVERSE_CONSUMER = tuple(
    map(
        dump,
        ast.parse(r"""
ret = reversed_enumerate(tokens)
assert next(ret) == (6, Token('ENDMARKER', '', line=2, utf8_byte_offset=0))
rest = list(ret)
assert rest == [
    (5, Token(name='NEWLINE', src='\n', line=1, utf8_byte_offset=5)),
    (4, Token('NUMBER', '5', line=1, utf8_byte_offset=4)),
    (3, Token(UNIMPORTANT_WS, ' ', line=1, utf8_byte_offset=3)),
    (2, Token('OP', '=', line=1, utf8_byte_offset=2)),
    (1, Token(UNIMPORTANT_WS, ' ', line=1, utf8_byte_offset=1)),
    (0, Token('NAME', 'x', line=1, utf8_byte_offset=0)),
]
""").body,
    )
)

# These spellings begin with one NAME or STRING token on the verified
# standard-library stream. Index zero never enters the backward paren scan.
LITERAL_SOURCES = {'""', "b''", "r'''.'''"}
MAX_ROWS = 16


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


def literal_rows(fn: ast.FunctionDef, source: ast.Name, index: "Index", path: str) -> bool:
    if (
        [arg.arg for arg in fn.args.args] != [source.id]
        or source.id in {"request", "src_to_tokens", "rfind_string_parts"}
        or len(fn.decorator_list) != 1
    ):
        return False
    resolver = index.partials
    assert resolver is not None
    mark = fn.decorator_list[0]
    match mark:
        case ast.Call(
            func=ast.Attribute(
                value=ast.Attribute(value=ast.Name(id="pytest"), attr="mark"),
                attr="parametrize",
            ),
            args=[ast.Constant(value=column), ast.List(elts=rows) | ast.Tuple(elts=rows)],
            keywords=[],
        ) if column == source.id:
            return (
                direct_import(resolver, path, "pytest", "pytest", mark)
                and 1 <= len(rows) <= MAX_ROWS
                and all(
                    isinstance(row, ast.Constant)
                    and type(row.value) is str
                    and row.value in LITERAL_SOURCES
                    for row in rows
                )
            )
        case _:
            return False


def string_parts_consumer(
    fn: ast.FunctionDef,
    index: "Index",
    sid: str,
    path: str,
    library: str,
    production: str,
    tokens: str,
    source: ast.expr,
) -> bool:
    resolver = index.partials
    assert resolver is not None
    helper = resolver.binding(production, "rfind_string_parts")
    non_coding = resolver.binding(production, "NON_CODING_TOKENS")
    match exact_equality(fn.body[1]):
        case (
            ast.Call(
                func=ast.Name(id="rfind_string_parts"),
                args=[ast.Name(id=local), ast.Constant(value=position)],
                keywords=[],
            ) as call,
            ast.Tuple(elts=expected),
        ) if local == tokens and type(position) is int and position == 0:
            pass
        case _:
            return False
    if not (
        binds_call(index, call, sid, f"{production}::rfind_string_parts")
        and direct_import(resolver, path, "rfind_string_parts", f"{library}.rfind_string_parts", fn)
        and isinstance(helper, ast.FunctionDef)
        and dump(helper) in STRING_PARTS_HELPER
        and isinstance(non_coding, ast.Assign)
        and dump(non_coding) in NON_CODING
        and untouched(index, production, {"reversed", "range", "tuple"})
    ):
        return False
    if isinstance(source, ast.Constant) and source.value == "print":
        return not fn.args.args and not fn.decorator_list and not expected
    return (
        isinstance(source, ast.Name)
        and source.id != tokens
        and literal_rows(fn, source, index, path)
        and len(expected) == 1
        and isinstance(expected[0], ast.Constant)
        and type(expected[0].value) is int
        and expected[0].value == 0
    )


def closed_token_pipeline(index: "Index", sid: str, converter: str, library: str) -> bool:
    fn = index.syntax.get(sid)
    if not isinstance(fn, ast.FunctionDef) or len(fn.body) not in {2, 5}:
        return False
    args = fn.args
    if args.posonlyargs or args.kwonlyargs or args.defaults or args.vararg or args.kwarg:
        return False
    path = index.nodes[sid].path
    production = index.nodes[converter].path
    resolver = index.partials
    assert resolver is not None
    match direct_assignment(fn.body[0]):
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
    if len(fn.body) == 5:
        return (
            tokens == "tokens"
            and isinstance(source, ast.Constant)
            and source.value == "x = 5\n"
            and reverse_consumer(fn, index, sid, path, library, production)
        )
    return string_parts_consumer(fn, index, sid, path, library, production, tokens, source)

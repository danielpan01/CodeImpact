"""Audited token streams for the bounded adjacent and multiline string proof."""

import ast

from codeimpact.regex_helpers import exact_equality

type TokenText = tuple[str, str]
type TokenRecord = tuple[str, str, int, int]

# Ordinary literals remain distinct STRING tokens. Indentation within the
# parentheses is a converter-inserted gap following each non-terminating NL.
FOO: TokenText = ("STRING", '"foo"')
BAR: TokenText = ("STRING", '"bar"')
SPACE: TokenText = ("UNIMPORTANT_WS", " ")
NEWLINE: TokenText = ("NEWLINE", "\n")
END: TokenText = ("ENDMARKER", "")
CONTINUATION: tuple[TokenText, ...] = (
    ("OP", "("),
    ("NL", "\n"),
    ("UNIMPORTANT_WS", "    "),
    FOO,
    ("NL", "\n"),
    ("UNIMPORTANT_WS", "    "),
    BAR,
    ("NL", "\n"),
    ("OP", ")"),
)

ADJACENT_STREAMS = {
    "".join(text for _, text in tokens): (start, tokens)
    for start, tokens in (
        (2, (FOO, SPACE, BAR)),
        (2, (("STRING", '"""foo"""'), SPACE, BAR)),
        (8, CONTINUATION),
        (7, (("NAME", "print"), *CONTINUATION)),
    )
}

MULTILINE_STREAM: tuple[TokenText, ...] = (
    ("NAME", "x"),
    SPACE,
    ("OP", "="),
    SPACE,
    ("STRING", '"""\n  y\n"""'),
    ("OP", "."),
    ("NAME", "format"),
    ("OP", "("),
    ("NUMBER", "1"),
    ("OP", ")"),
    NEWLINE,
    END,
)
MULTILINE_SOURCE = "".join(text for _, text in MULTILINE_STREAM)
NUMERIC_ASSIGNMENT_STREAM: tuple[TokenText, ...] = (
    ("NAME", "x"),
    SPACE,
    ("OP", "="),
    SPACE,
    ("NUMBER", "5"),
    NEWLINE,
    END,
)
NUMERIC_ASSIGNMENT_SOURCE = "".join(text for _, text in NUMERIC_ASSIGNMENT_STREAM)
TOKEN_FIELDS = ("name", "src", "line", "utf8_byte_offset")


def token_records(tokens: tuple[TokenText, ...]) -> tuple[TokenRecord, ...]:
    records = []
    line, offset = 1, 0
    for kind, text in tokens:
        records.append((kind, text, line, offset))
        if "\n" in text:
            # For an audited token spanning physical lines, its last fragment
            # is the full prefix of its ending line used by the converter.
            line += text.count("\n")
            offset = 0
        offset += len(text.rsplit("\n", 1)[-1].encode("utf-8"))
    return tuple(records)


MULTILINE_RECORDS = token_records(MULTILINE_STREAM)
NUMERIC_ASSIGNMENT_RECORDS = token_records(NUMERIC_ASSIGNMENT_STREAM)


def exact_token_literal(node: ast.expr, record: TokenRecord) -> bool:
    match node:
        case ast.Call(func=ast.Name(id="Token"), args=[], keywords=fields):
            if len(fields) != len(TOKEN_FIELDS):
                return False
            values = {field.arg: field.value for field in fields}
            return all(
                isinstance(literal := values.get(field), ast.Constant)
                and type(literal.value) is type(value)
                and literal.value == value
                for field, value in zip(TOKEN_FIELDS, record, strict=True)
            )
        case _:
            return False


def matches_token_assertion(stmt: ast.stmt, local: str, records: tuple[TokenRecord, ...]) -> bool:
    match exact_equality(stmt):
        case ast.Name(id=name), ast.List(elts=items) if name == local:
            return len(items) == len(records) and all(
                exact_token_literal(node, record)
                for node, record in zip(items, records, strict=True)
            )
        case _:
            return False

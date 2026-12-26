"""Match inert syntax contracts with consistently bound names. No AST edits."""

import ast
from functools import lru_cache
from textwrap import dedent

from scripts.argument_syntax import guard


@lru_cache(maxsize=128)
def _pattern(text):
    # Patterns are authored constants, never source text.
    return ast.parse(dedent(text)).body


def match(actual, pattern, env):
    if isinstance(pattern, ast.Name) and pattern.id == "ANY_CONSTANT":
        guard(isinstance(actual, ast.Constant))
        return
    guard(type(actual) is type(pattern))
    if isinstance(pattern, list):
        guard(len(actual) == len(pattern))
        for a, b in zip(actual, pattern, strict=True):
            match(a, b, env)
    elif isinstance(pattern, ast.AST):
        for key, x in ast.iter_fields(pattern):
            value = getattr(actual, key)
            if (
                key in ("id", "attr", "arg", "name")
                and isinstance(x, str)
                and x.startswith("role_")
            ):
                guard(isinstance(value, str) and value.isidentifier())
                guard(env.setdefault(x[5:], value) == value)
            else:
                match(value, x, env)
    else:
        guard(actual == pattern)


def contract(actual, text, **names):
    match(actual, _pattern(text), names)
    return names

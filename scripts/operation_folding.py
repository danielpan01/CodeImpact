"""Fold documented pure standard-library calls over closed literals.

Every operand is a bounded host literal that was parsed from inert text. Only the functions and
immutable value types named here are evaluated, all of them from this interpreter's own standard
library. Anything else, including a regular expression that could backtrack badly, stays unknown.
"""

import base64
import datetime
import decimal
import fractions
import html
import math
import ntpath
import os
import pathlib
import posixpath
import re
import shlex
import textwrap
import unicodedata
import urllib.parse

from scripts.operation_contract import LIMITS
from scripts.operation_values import (
    END,
    NATIVE,
    Const,
    Iter,
    Raised,
    Stop,
    foreign,
    lift,
    python,
    tracked,
)

FUNCTIONS = {
    f"math.{n}": getattr(math, n)
    for n in """floor ceil sqrt log log2 log10 exp isfinite isnan isinf copysign sin cos tan atan2
    degrees radians isclose modf""".split()
}
FUNCTIONS |= {
    f"os.path.{n}": getattr(posixpath, n)
    for n in "join dirname basename splitext split normpath".split()
}
FUNCTIONS |= {
    f"urllib.parse.{n}": getattr(urllib.parse, n)
    for n in """quote quote_plus unquote unquote_plus urlencode urljoin urlparse urlsplit urlunparse
    urlunsplit parse_qs parse_qsl""".split()
}
FUNCTIONS |= {f"textwrap.{n}": getattr(textwrap, n) for n in "indent fill wrap shorten".split()}
FUNCTIONS |= {f"html.{n}": getattr(html, n) for n in ("escape", "unescape")}
FUNCTIONS |= {f"shlex.{n}": getattr(shlex, n) for n in ("split", "quote", "join")}
FUNCTIONS |= {f"base64.{n}": getattr(base64, n) for n in ("b64encode", "b64decode")}
FUNCTIONS |= {
    f"unicodedata.{n}": getattr(unicodedata, n) for n in "normalize category combining name".split()
}
FUNCTIONS |= {
    "datetime.datetime": datetime.datetime,
    "datetime.date": datetime.date,
    "datetime.time": datetime.time,
    "datetime.timedelta": datetime.timedelta,
    "datetime.timezone": datetime.timezone,
    "datetime.datetime.strptime": datetime.datetime.strptime,
    "datetime.datetime.fromisoformat": datetime.datetime.fromisoformat,
    "datetime.datetime.combine": datetime.datetime.combine,
    "datetime.date.fromisoformat": datetime.date.fromisoformat,
    "decimal.Decimal": decimal.Decimal,
    "fractions.Fraction": fractions.Fraction,
    "os.fspath": os.fspath,
}
OPERATORS = {
    "eq": "Eq",
    "ne": "NotEq",
    "lt": "Lt",
    "le": "LtE",
    "gt": "Gt",
    "ge": "GtE",
}
BINARY = dict(
    add="Add", sub="Sub", mul="Mult", truediv="Div", floordiv="FloorDiv", mod="Mod", pow="Pow"
)

# Methods and attributes that read only the immutable value itself. Local time zone is excluded.
METHODS = {
    datetime.date: """isoformat strftime weekday isoweekday toordinal replace date time utcoffset
        tzname dst __format__ __str__ total_seconds""".split(),
    datetime.time: "isoformat strftime replace utcoffset tzname".split(),
    datetime.timedelta: ["total_seconds"],
    datetime.timezone: ["utcoffset", "tzname"],
    decimal.Decimal: """quantize is_nan is_finite is_infinite is_zero is_signed to_integral_value
        as_tuple normalize copy_abs adjusted""".split(),
    fractions.Fraction: ["limit_denominator", "as_integer_ratio"],
    pathlib.PurePath: """as_posix joinpath with_suffix with_name with_stem relative_to
        is_relative_to match""".split(),
    re.Match: "group groups groupdict start end span __getitem__".split(),
}
ERRORS = (TypeError, ValueError, OverflowError, ZeroDivisionError, IndexError, KeyError)
PATTERN = ("match", "search", "fullmatch", "findall", "split", "sub", "subn", "finditer")


def closed(args, kw):
    values = [python(a) for a in args]
    options = {k: python(v) for k, v in kw.items()}
    return values, options


def small(value, room=LIMITS["text"]):
    if isinstance(value, (str, bytes)):
        return len(value) <= room
    if isinstance(value, (list, tuple, set, frozenset)):
        return len(value) <= LIMITS["items"] and all(small(x, room) for x in value)
    if isinstance(value, dict):
        return small(list(value), room) and small(list(value.values()), room)
    return not isinstance(value, int) or value.bit_length() <= 4096


def failed(run, exc, node):
    """Raise the error that a constant operation gives."""
    name = type(exc).__name__
    if name in NATIVE:
        run.throw(name, node)
    raise Raised(foreign(f"{type(exc).__module__}.{name}"), node, run.path) from None


def attempt(run, fn, values, options, node):
    """Evaluate one named function. Its documented error becomes a traced exception."""
    try:
        out = fn(*values, **options)
        return lift(out) if small(out) else None
    except re.error:
        raise Stop("invalid pattern") from None
    except (*ERRORS, decimal.DecimalException) as exc:
        failed(run, exc, node)


# The only texts that `fromisoformat` took before Python 3.11.
ISO = re.compile(
    r"\d{4}-\d\d-\d\d(.\d\d(:\d\d(:\d\d(\.\d{3}(\d{3})?)?)?)?([+-]\d\d:\d\d(:\d\d(\.\d{6})?)?)?)?"
)


def fold(run, name, args, kw, node):
    """A tracked result, or None when the call has to stay external."""
    if getattr(args, "loose", False):
        return None
    if name.startswith("re."):
        return expression(run, name[3:], None, args, kw, node)
    fn = FUNCTIONS.get(name)
    if fn is None:
        return None
    if not constant(args) or not constant(kw.values()):
        return None
    values, options = closed(args, kw)
    if not small([*values, *options.values()]):
        return None
    if name == "datetime.datetime.combine" and len(values) + len(options) > 2:
        return None
    out = attempt(run, fn, values, options, node)
    if name.endswith(".fromisoformat") and not ISO.fullmatch(values[0]):
        run.since("fromisoformat(text)", "ValueError", node)
    if name == "os.fspath" and local(values[0]) and "/" in str(values[0]):
        return foreign("str")
    if name.startswith("os.path.") and out is not None:
        if python(out) != getattr(ntpath, name[8:])(*values):
            return foreign("str" if isinstance(python(out), str) else None)
    return out


def local(value):
    """A path has another text on another platform."""
    return isinstance(value, pathlib.PurePath)


def attribute(run, v, name, node):
    """An attribute of an immutable value. Callables return None and become methods."""
    value = v.value
    try:
        getattr(value, name, None)
    except ValueError:  # the port of a parsed address
        run.throw("ValueError", node)
    if isinstance(value, pathlib.PurePath) and hasattr(pathlib.Path, name):
        if callable(getattr(pathlib.Path, name)):
            return None
    elif not hasattr(value, name):
        run.throw("AttributeError", node)
    if name.startswith("_") or callable(getattr(type(value), name, None)):
        return None
    if isinstance(value, pathlib.PurePath) and name not in (
        *("name", "stem", "suffix", "suffixes", "parent", "parents"),
        *(() if value.root else ("parts",)),
    ):
        return foreign()
    out = getattr(value, name)
    if name == "parents":
        out = list(out)
    try:
        return lift(out) if small(out) else foreign()
    except ValueError:
        return foreign()


def method(run, v, name, args, kw, node):
    """A method of an immutable value, or None when it reads the host or an unknown operand."""
    if isinstance(v.value, re.Pattern):
        return expression(run, name, v.value, args, kw, node)
    allowed = {n for kind, names in METHODS.items() if isinstance(v.value, kind) for n in names}
    if name not in allowed:
        return None
    if not constant(args) or not constant(kw.values()):
        return None
    values, options = closed(args, kw)
    if not small([*values, *options.values()]):
        return None
    return attempt(run, getattr(v.value, name), values, options, node)


def repeats(tree, inside=False):
    """Count unbounded repeats. Nested or ambiguous ones refuse the pattern."""
    total = 0
    for op, arg in tree:
        name = str(op)
        if name in ("MAX_REPEAT", "MIN_REPEAT", "POSSESSIVE_REPEAT"):
            low, high, body = arg
            if inside:
                return None
            wide = high is re._constants.MAXREPEAT or high > 32
            inner = repeats(body, inside or wide)
            if inner is None:
                return None
            total += inner + wide
        elif name == "SUBPATTERN":
            inner = repeats(arg[-1], inside)
            if inner is None:
                return None
            total += inner
        elif name == "BRANCH":
            for body in arg[1]:
                inner = repeats(body, inside)
                if inner is None:
                    return None
                total += inner
        elif name in ("ASSERT", "ASSERT_NOT"):
            inner = repeats(arg[1], inside)
            if inner is None:
                return None
            total += inner
        elif name not in ("LITERAL", "NOT_LITERAL", "ANY", "IN", "AT", "RANGE", "CATEGORY"):
            return None
    return total


def cheap(pattern, subject):
    """A polynomial work bound, checked on the parsed pattern before any matching starts."""
    if len(pattern) > 400 or len(subject) > 2_000:
        return False
    count = repeats(re._parser.parse(pattern))
    return count is not None and (len(subject) + 1) ** min(count + 1, 8) <= 4_000_000


def expression(run, name, compiled, args, kw, node):
    """Match a tracked pattern on tracked text when the work is certainly small."""
    if not constant(args) or not constant(kw.values()):
        return None
    values, options = closed(args, kw)
    if name == "compile" and compiled is None:
        flags = [*values[1:], *options.values()]
        if not values or not isinstance(values[0], (str, re.Pattern)):
            return None
        if not all(isinstance(x, int) for x in flags):
            return None
        try:
            return Const(re.compile(values[0], *map(int, flags)))
        except re.error:
            raise Stop("invalid pattern") from None
        except (ValueError, TypeError, OverflowError):
            return None
    if name == "escape" and compiled is None:
        return attempt(run, re.escape, values, options, node)
    if name not in PATTERN:
        return None
    if compiled is None:
        if not values or not isinstance(values[0], (str, re.Pattern)):
            return None
        room = {"sub": 4, "subn": 4, "split": 3}.get(name, 2)
        flags = options.pop("flags", values.pop() if len(values) > room else 0)
        source = values.pop(0)
        if isinstance(source, re.Pattern):
            compiled = source
        else:
            try:
                compiled = re.compile(source, int(flags))
            except re.error:
                raise Stop("invalid pattern") from None
            except (ValueError, TypeError):
                return None
    subject = values[1] if name in ("sub", "subn") and len(values) > 1 else values[-1:]
    subject = subject[0] if isinstance(subject, list) and subject else subject
    if not isinstance(subject, str) or not isinstance(compiled.pattern, str):
        return None
    if not cheap(compiled.pattern, subject):
        return None
    if name == "finditer":
        matches = compiled.finditer(*values, **options)

        def pull():
            match = next(matches, None)
            return END if match is None else Const(match)
            yield

        return Iter(pull, [])
    return attempt(run, getattr(compiled, name), values, options, node)


def constant(values):
    try:
        for v in values:
            python(v)
    except (ValueError, TypeError):
        return False
    return True


def path(run, args, kw, node):
    """`pathlib.Path` over tracked parts keeps its pure text. File access stays external."""
    if kw or not constant(args):
        return None
    return attempt(run, Location, [python(a) for a in args], {}, node)


class Location(pathlib.PurePosixPath):
    """Pure path text. It has no file access of its own."""

    __slots__ = ()


Location.__name__ = Location.__qualname__ = "PosixPath"
Location.__module__ = "pathlib"
VALUES = (
    datetime.date,
    datetime.time,
    datetime.timedelta,
    datetime.timezone,
    decimal.Decimal,
    fractions.Fraction,
    pathlib.PurePosixPath,
    re.Pattern,
    re.Match,
    urllib.parse.ParseResult,
    urllib.parse.SplitResult,
)
tracked.extend(VALUES)

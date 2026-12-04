"""Bounded selection proofs for audited Parse format edits."""

import ast
import copy
import hashlib
import re
import sys
from collections.abc import Callable
from datetime import date, datetime, timedelta
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Literal

from codeimpact.discovery import is_test_file
from codeimpact.explicit_reexports import DYNAMIC_NAMES, NAMESPACE_ATTRS, passive_definition
from codeimpact.middle_tokens import import_statement
from codeimpact.partial_bindings import dotted
from codeimpact.xml_declaration import direct_assignment, dump, shape

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

FormatDirectiveMode = (
    bool
    | Literal[
        "date-or-time",
        "timezone",
        "multi-date",
        "legacy-datetime",
        "plain-captures",
        "repeated-captures",
        "typed-captures",
        "aligned-captures",
        "fixed-point",
        "deferred-match",
        "findall",
        "eager-search",
        "literal-escaping",
        "untyped-flags",
        "hyphenated-fields",
        "hyphenated-typed-captures",
        "hyphenated-alignment",
        "guarded-writes",
    ]
)

TABLE = "dt_format_to_regex"
ENTRY = "%f"
# AST of the audited flat module with only the fractional value blanked.
# This closes initialization and the dynamic Parser/result routes as a unit.
# Comments, positions and the test files are outside the fingerprint.
LIBRARY_AST = "312897860fb9ec88ed9079ae876174eee5987a3bdd3484cdcd9729c0c4349722"
# The complete library pair closes initialization, tokenization, and result
# construction around the tokenizer expansion and group-name normalization.
HYPHENATED_LIBRARY_AST = (
    "08e509963b4f36f822a4a4640dee2bda27139d4875b876d303b2c1e5ed673dc5",
    "a4505bbd34d1468e9d794a5befd2a93ad6c57d8e133a0df36af49dfb38bb29f0",
)
FIELD_TOKENS_BEFORE = re.compile(r"({{|}}|{\w*(?:\.\w+|\[[^]]+])*(?::[^}]+)?})")
FIELD_TOKENS_AFTER = re.compile(r"({{|}}|{[\w-]*(?:\.[\w-]+|\[[^]]+])*(?::[^}]+)?})")
HYPHENATED_MODES = {"hyphenated-fields", "hyphenated-typed-captures", "hyphenated-alignment"}
FRACTION = re.compile(r"\[0-9\]\{[1-9](?:,[1-9])?\}")
FORMAT = re.compile(r"\{([a-zA-Z_][a-zA-Z_0-9]{0,31}):%Y-%m-%d %H:%M:%S\}")
UTC_FORMAT = re.compile(r"\{([a-zA-Z_][a-zA-Z_0-9]{0,31}):%Y-%m-%d %H:%M:%S %z\}")
DATETIME_TEXT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}")
DATE_OR_TIME_FORMAT = re.compile(
    r"([a-zA-Z0-9 ]{0,16})\{([a-zA-Z_][a-zA-Z_0-9]{0,31}):"
    r"(%Y/%m/%d|%Y/%j|%H:%M:%S|%M:%S)\}([a-zA-Z0-9 ]{0,16})"
)
DATE_OR_TIME_TEXT = {
    "%Y/%m/%d": re.compile(r"([0-9]{4})/([0-9]{1,2})/([0-9]{1,2})"),
    "%Y/%j": re.compile(r"([0-9]{4})/([0-9]{1,3})"),
    "%H:%M:%S": re.compile(r"([0-9]{1,2}):([0-9]{2}):([0-9]{2})"),
    "%M:%S": re.compile(r"([0-9]{2}):([0-9]{2})"),
}
DATE_CAPTURE_FORMAT = re.compile(
    r"a \{([a-zA-Z][a-zA-Z_0-9]{0,31}|):(%Y-%m-%d|%Y-%b-%d|%Y-%B-%d|%Y%m%d)\}"
    r"(?: \{([a-zA-Z][a-zA-Z_0-9]{0,31}|):d\})? b"
)
DATE_CAPTURE_TEXT = {
    "%Y-%m-%d": re.compile(r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})"),
    "%Y-%b-%d": re.compile(r"([0-9]{4})-Feb-([0-9]{1,2})"),
    "%Y-%B-%d": re.compile(r"([0-9]{4})-February-([0-9]{1,2})"),
    "%Y%m%d": re.compile(r"([0-9]{4})([0-9]{2})([0-9]{2})"),
}
SHORT_DECIMAL = re.compile(r"[0-9]{1,3}")
# Exact match and converter inputs audited against LIBRARY_AST. Legacy aliases
# inspect the directive keys before dispatching to their fixed regex branches.
LEGACY_DATETIME_TEXT = {
    "{:ti} {}": "1972-01-01 spam",
    "{:tg} {}": "1-1-1972 spam",
    "{:ta} {}": "1-1-1972 spam",
    "{:th} {}": "21/Nov/2011:10:21:36 +1000 spam",
    "{:te} {}": "21 Nov 2011 10:21:36 +1000 spam",
    "{:tc} {}": "Mon Nov 21 10:21:36 2011 spam",
    "{:tt} {}": "10:21 spam",
}
PLAIN_CAPTURE_WORD = re.compile(r"[A-Za-z0-9]{1,32}")
PLAIN_CAPTURE_FIELD = re.compile(r"\{([A-Za-z][A-Za-z0-9_]{0,31}|)\}")
REPEATED_CAPTURE_FIELD = re.compile(r"\{([A-Za-z][A-Za-z0-9_]{0,31})(:d)?\}")
TYPED_CAPTURE_FIELD = re.compile(r"\{([A-Za-z][A-Za-z0-9_]{0,31}|)(?::([dw]))?\}")
ALIGNED_FIXED_FORMAT = re.compile(r"(?:([A-Za-z0-9]{1,32}) )?\{:([<>^])\}(?: ([A-Za-z0-9]{1,32}))?")
ALIGNED_NAMED_FORMAT = re.compile(
    r"([A-Za-z0-9]{1,32}) \{([A-Za-z][A-Za-z0-9_]{0,31}):([<>^])d\}"
    r" \{([A-Za-z][A-Za-z0-9_]{0,31})\}"
)
ALIGNED_TEXT = re.compile(r"[A-Za-z0-9 ]{1,160}")
FIXED_POINT_FORMAT = re.compile(
    r"([A-Za-z][A-Za-z0-9]{0,15}(?:/[0-9]{1,3})? = )\{:[+ -]?(8)?\.[1-9]f\}"
)
FIXED_POINT_DIGITS = r"[-+ ]?[0-9]{0,8}\.[0-9]{1,8}"
DECIMAL_SEARCH_FORMAT = re.compile(r"([A-Za-z][A-Za-z0-9]{0,31}: )\{:d\}\n")
DECIMAL_GROUP_WITHOUT_WIDTH = r"([-+ ]?[0-9]+|[-+ ]?0x[0-9a-f]+|[-+ ]?0b[01]+|[-+ ]?0o[0-7]+)"
FINDALL_PATTERNS = {">{}<": r">(.+?)<", "x({})x": r"x\((.+?)\)x"}
PLAIN_SEARCH_PATTERN = re.compile(r"a (.+?) c", re.DOTALL | re.IGNORECASE | re.ASCII)
LITERAL_PARSE_PATTERNS = {"{{hello}}": r"\{hello\}", '"{}"?': r'"(.+?)"\?', "| {}": r"\| (.+?)"}
MULTILINE_CAPTURE_FORMAT = "hello\n{}\nworld"
CASE_CAPTURE_FORMAT = "SPAM {} SPAM"
TEST_IMPORTS = {
    "datetime.date",
    "datetime.datetime",
    "datetime.time",
    "decimal.Decimal",
    "pickle",
    "pytest",
    "sys",
}
LIBRARY_IMPORTS = {"__future__", "datetime", "decimal", "functools", "logging", "re", "sys"}
HOOKS = ("__", "pytest_", "setup", "teardown", "setUp", "tearDown", "load_tests")


def library_fingerprint(tree: ast.Module) -> str:
    # Include empty AST fields as Python 3.12 did by default.
    if sys.version_info >= (3, 13):
        syntax = ast.dump(tree, show_empty=True)  # type: ignore[call-arg]
    else:
        syntax = dump(tree)
    return hashlib.sha256(syntax.encode()).hexdigest()


def audited_fraction(tree: ast.Module) -> str | None:
    for position, statement in enumerate(tree.body):
        pair = direct_assignment(statement)
        if pair is None or dotted(pair[0]) != TABLE or not isinstance(pair[1], ast.Dict):
            continue
        table = pair[1]
        for column, key in enumerate(table.keys):
            if not isinstance(key, ast.Constant) or key.value != ENTRY:
                continue
            value = table.values[column]
            if not isinstance(value, ast.Constant) or type(value.value) is not str:
                return None
            if not FRACTION.fullmatch(value.value):
                return None
            # Copy only the changed statement. The indexed AST remains untouched.
            masked = copy.deepcopy(statement)
            assert isinstance(masked, ast.Assign) and isinstance(masked.value, ast.Dict)
            masked.value.values[column] = ast.Constant(value="")
            module = ast.Module(
                body=[*tree.body[:position], masked, *tree.body[position + 1 :]],
                type_ignores=tree.type_ignores,
            )
            if library_fingerprint(module) == LIBRARY_AST:
                return value.value
            return None
    return None


def passive_test_header(fn: ast.FunctionDef, imports: set[str]) -> bool:
    if not fn.decorator_list:
        return passive_definition(fn)
    if len(fn.decorator_list) != 1 or not {"pytest", "sys"} <= imports:
        return False
    mark = fn.decorator_list[0]
    header = copy.copy(fn)
    header.decorator_list = []
    return (
        passive_definition(header)
        and isinstance(mark, ast.Call)
        and dotted(mark.func) == "pytest.mark.skipif"
        and len(mark.args) == len(mark.keywords) == 1
        and (
            shape(ast.Expr(value=mark.args[0]), "sys.version_info[0] < 3")
            or shape(ast.Expr(value=mark.args[0]), "sys.version_info >= (3, 5)")
        )
        and mark.keywords[0].arg == "reason"
        and isinstance(mark.keywords[0].value, ast.Constant)
        and type(mark.keywords[0].value.value) is str
    )


def closed_collection(index: "Index", production: str, library: str) -> bool:
    resolver = index.partials
    if resolver is None or (LIBRARY_IMPORTS | {"pytest", "pickle"}) & resolver.modules.keys():
        return False
    for path in index.sources:
        if path == production:
            continue
        if not is_test_file(path) or not (tree := resolver.trees.get(path)):
            return False
        if PurePosixPath(path).name.startswith("__"):
            return False
        imports = {
            target
            for name, (target, statement) in resolver.imports[path].items()
            if resolver.binding(path, name) is statement
        }
        if not all(
            import_statement(statement, imports & (TEST_IMPORTS | {library}))
            or (
                isinstance(statement, ast.FunctionDef)
                and not statement.name.startswith(HOOKS)
                and resolver.binding(path, statement.name) is statement
                and passive_test_header(statement, imports)
            )
            for statement in tree.body
        ):
            return False
        top_level = set(tree.body)
        for parent in ast.walk(tree):
            for child in ast.iter_child_nodes(parent):
                if (
                    isinstance(child, (ast.Import, ast.ImportFrom))
                    and child not in top_level
                    and not import_statement(child, {"datetime.timezone"})
                ):
                    return False
                if isinstance(child, (ast.Global, ast.Nonlocal)):
                    return False
                if isinstance(child, ast.Name) and (
                    child.id in DYNAMIC_NAMES
                    or child.id == library
                    and (
                        not isinstance(child.ctx, ast.Load) or not isinstance(parent, ast.Attribute)
                    )
                ):
                    return False
                if isinstance(child, ast.Attribute) and (
                    child.attr in DYNAMIC_NAMES | NAMESPACE_ATTRS | {"__class__"}
                    or not isinstance(child.ctx, ast.Load)
                    and (dotted(child) or "").split(".")[0] in {library, "pytest", "sys"}
                ):
                    return False
                if (
                    isinstance(child, ast.Attribute)
                    and isinstance(child.value, ast.Name)
                    and child.value.id == library
                    and not (
                        isinstance(parent, ast.Call)
                        and parent.func is child
                        or isinstance(parent, ast.comprehension)
                        and parent.iter is child
                        and child.attr == TABLE
                        or isinstance(parent, ast.Call)
                        and dotted(parent.func) == "pytest.raises"
                        and child.attr in {"RepeatedNameError", "TooManyFields"}
                    )
                ):
                    return False
    return True


def isolated_registration(before: ast.Module, after: ast.Module) -> bool:
    """Allow fresh unmarked, fixture-free test definitions only."""
    original = [dump(statement) for statement in before.body]
    mentioned = {node.id for node in ast.walk(before) if isinstance(node, ast.Name)}
    prior_names = {node.name for node in before.body if isinstance(node, ast.FunctionDef)}
    position = 0
    new_tests: set[str] = set()
    for statement in after.body:
        if position < len(original) and dump(statement) == original[position]:
            position += 1
        elif (
            isinstance(statement, ast.FunctionDef)
            and statement.name.startswith("test_")
            and statement.name not in mentioned | prior_names | new_tests
            and passive_test_header(statement, set())
            and not statement.args.posonlyargs
            and not statement.args.args
            and not statement.args.kwonlyargs
            and not statement.args.vararg
            and not statement.args.kwarg
        ):
            new_tests.add(statement.name)
        else:
            return False
    return position == len(original) and 1 <= len(new_tests) <= 8


def fixed_offset(fn: ast.FunctionDef, library: str, name: str) -> bool:
    return shape(
        fn,
        f"""
def {fn.name}():
    {name} = {library}.FixedTzOffset(0, 'UTC')
    assert {name} is not None
    assert {name} != 'spam'
""",
    )


def literal_datetime(
    fn: ast.FunctionDef,
    library: str,
    name: str,
    call: ast.Call,
    imports: dict[str, str],
    *,
    utc: bool,
) -> bool:
    if len(call.args) != 2 or call.keywords or imports.get("datetime") != "datetime.datetime":
        return False
    fmt, text = call.args
    if not (
        isinstance(fmt, ast.Constant)
        and type(fmt.value) is str
        and isinstance(text, ast.Constant)
        and type(text.value) is str
    ):
        return False
    match = (UTC_FORMAT if utc else FORMAT).fullmatch(fmt.value)
    clock = text.value
    if utc:
        clock, _, offset = clock.rpartition(" ")
        if offset not in {"+0000", "+00:00:00"}:
            return False
    if match is None or DATETIME_TEXT.fullmatch(clock) is None:
        return False
    fields = tuple(map(int, re.findall(r"[0-9]+", clock)))
    header = f"def {fn.name}():"
    expected = f"datetime{fields!r}"
    if utc:
        if (
            name == "timezone"
            or imports.get("sys") != "sys"
            or imports.get("pytest") != "pytest"
            or not fn.decorator_list
            or not passive_test_header(fn, set(imports.values()))
        ):
            return False
        year, month, day, hour, minute, second = fields
        try:
            datetime(year, month, day, hour, minute, second)
        except ValueError:
            return False
        mark = fn.decorator_list[0]
        assert isinstance(mark, ast.Call) and isinstance(
            reason := mark.keywords[0].value, ast.Constant
        )
        header = (
            f"@pytest.mark.skipif(sys.version_info[0] < 3, reason={reason.value!r})\n"
            f"{header}\n    from datetime import timezone"
        )
        expected = f"datetime({', '.join(map(str, fields))}, tzinfo=timezone.utc)"
    return shape(
        fn,
        f"""
{header}
    {name} = {library}.parse({fmt.value!r}, {text.value!r})
    assert {name}.named[{match[1]!r}] == {expected}
""",
    )


def date_or_time_value(fmt: str, text: str) -> tuple[str, str, tuple[int, ...]] | None:
    field = DATE_OR_TIME_FORMAT.fullmatch(fmt)
    if field is None:
        return None
    prefix, name, directives, suffix = field.groups()
    if not text.startswith(prefix) or not text.endswith(suffix):
        return None
    numbers = DATE_OR_TIME_TEXT[directives].fullmatch(text[len(prefix) : len(text) - len(suffix)])
    if numbers is None:
        return None
    parts = tuple(map(int, numbers.groups()))
    if directives.startswith("%Y"):
        try:
            year = parts[0]
            if directives == "%Y/%j":
                ordinal = parts[1]
                if not 1 <= ordinal <= 366:
                    return None
                value = date(year, 1, 1) + timedelta(days=ordinal - 1)
                if value.year != year:
                    return None
            else:
                value = date(*parts)
        except (ValueError, OverflowError):
            return None
        return name, "date", (value.year, value.month, value.day)
    hours, minutes, seconds = parts if len(parts) == 3 else (0, *parts)
    if hours >= 24 or minutes >= 60 or seconds >= 60:
        return None
    return name, "time", (hours, minutes, seconds)


def literal_parse_call(
    index: "Index",
    sid: str,
    call: ast.expr,
    library: str,
    production: str,
    *,
    entry: str = "parse",
    flag: tuple[str, bool] | None = None,
    pos: int | None = None,
) -> tuple[str, str] | None:
    if (
        not isinstance(call, ast.Call)
        or dotted(call.func) != f"{library}.{entry}"
        or len(call.args) != (2 if pos is None else 3)
    ):
        return None
    if flag is not None:
        if len(call.keywords) != 1:
            return None
        keyword = call.keywords[0]
        if (
            keyword.arg != flag[0]
            or not isinstance(keyword.value, ast.Constant)
            or keyword.value.value is not flag[1]
        ):
            return None
    elif call.keywords:
        return None
    if pos is not None and (
        not isinstance(offset := call.args[2], ast.Constant)
        or type(offset.value) is not int
        or offset.value != pos
    ):
        return None
    binding = index.call_bindings.get(call)
    if binding is None or binding.source != sid or binding.target != f"{production}::{entry}":
        return None
    fmt, text = call.args[:2]
    if not (
        isinstance(fmt, ast.Constant)
        and type(fmt.value) is str
        and isinstance(text, ast.Constant)
        and type(text.value) is str
    ):
        return None
    return fmt.value, text.value


def literal_parse_assignment(
    index: "Index",
    sid: str,
    statement: ast.stmt,
    library: str,
    production: str,
    imports: dict[str, str],
) -> tuple[str, str, str] | None:
    pair = direct_assignment(statement)
    if pair is None or not isinstance(local := pair[0], ast.Name) or local.id in imports:
        return None
    parsed = literal_parse_call(index, sid, pair[1], library, production)
    if parsed is None:
        return None
    return local.id, *parsed


def literal_date_or_time(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    # Repeated calls qualify only when every assignment and assertion is proved.
    if len(fn.body) not in (2, 4, 6, 8):
        return False
    verified = [f"def {fn.name}():"]
    for statement in fn.body[::2]:
        parsed = literal_parse_assignment(index, sid, statement, library, production, imports)
        if parsed is None:
            return False
        local, fmt, text = parsed
        value = date_or_time_value(fmt, text)
        if value is None:
            return False
        name, constructor, fields = value
        if imports.get(constructor) != f"datetime.{constructor}":
            return False
        verified.extend(
            (
                f"    {local} = {library}.parse({fmt!r}, {text!r})",
                f"    assert {local}.named[{name!r}] == {constructor}{fields!r}",
            )
        )
    return shape(fn, "\n".join(verified))


def date_capture_assertions(fmt: str, text: str, result: str) -> tuple[str, list[str]] | None:
    fields = DATE_CAPTURE_FORMAT.fullmatch(fmt)
    if fields is None or not text.startswith("a ") or not text.endswith(" b"):
        return None
    date_name, directives, number_name = fields.groups()
    clock = text[2:-2]
    integer = None
    if number_name is not None:
        if bool(date_name) != bool(number_name) or (date_name and date_name == number_name):
            return None
        clock, _, number = clock.rpartition(" ")
        if SHORT_DECIMAL.fullmatch(number) is None:
            return None
        integer = int(number)
    parts = DATE_CAPTURE_TEXT[directives].fullmatch(clock)
    if parts is None:
        return None
    year, *rest = map(int, parts.groups())
    # Feb and February denote February in the English month tables. The audited
    # converter consults the same ambient locale in both revisions, including
    # locales where the conversion fails. Never consult the analyzer's locale.
    month, day = rest if len(rest) == 2 else (2, rest[0])
    try:
        date(year, month, day)
    except ValueError:
        return None
    date_slot = f"{result}.named[{date_name!r}]" if date_name else f"{result}[0]"
    expected_date = f"assert {date_slot} == date({year}, {month}, {day})"
    optional = []
    if not date_name:
        optional.append(f"assert len({result}.fixed) == {2 if integer is not None else 1}")
    if integer is not None:
        number_slot = f"{result}.named[{number_name!r}]" if number_name else f"{result}[1]"
        optional.append(f"assert {number_slot} == {integer}")
    return expected_date, optional


def literal_date_captures(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if imports.get("date") != "datetime.date" or not 2 <= len(fn.body) <= 24:
        return False
    header = copy.copy(fn)
    header.body = [ast.Pass()]
    if not shape(header, f"def {fn.name}(): pass"):
        return False
    resolver = index.partials
    assert resolver is not None
    scope = resolver.scopes[index.nodes[sid].path]
    if scope.counts["len"] or "len" in scope.blocked or scope.wildcard:
        return False
    required_date = ""
    has_date_assertion = False
    optional: list[str] = []
    for statement in fn.body:
        if isinstance(statement, ast.Assert):
            if not required_date:
                return False
            if shape(statement, required_date):
                has_date_assertion = True
            elif not any(shape(statement, pattern) for pattern in optional):
                return False
            continue
        if required_date and not has_date_assertion:
            return False
        parsed = literal_parse_assignment(index, sid, statement, library, production, imports)
        if parsed is None:
            return False
        local, fmt, text = parsed
        if local == "len":
            return False
        expected = date_capture_assertions(fmt, text, local)
        if expected is None:
            return False
        required_date, optional = expected
        has_date_assertion = False
    return has_date_assertion


def literal_legacy_datetimes(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if not 2 <= len(fn.body) <= 14 or len(fn.body) % 2:
        return False
    verified = [f"def {fn.name}():"]
    for statement in fn.body[::2]:
        parsed = literal_parse_assignment(index, sid, statement, library, production, imports)
        if parsed is None:
            return False
        local, fmt, text = parsed
        if LEGACY_DATETIME_TEXT.get(fmt) != text:
            return False
        verified.extend(
            (
                f"    {local} = {library}.parse({fmt!r}, {text!r})",
                f"    assert {local}.fixed[1] == 'spam'",
            )
        )
    return shape(fn, "\n".join(verified))


def literal_plain_captures(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if len(fn.body) not in (2, 3):
        return False
    parsed = literal_parse_assignment(index, sid, fn.body[0], library, production, imports)
    if parsed is None:
        return False
    local, fmt, text = parsed
    prefix, *fields = fmt.split(" ", 4)
    start, *values = text.split(" ", 4)
    if (
        not 1 <= len(fields) <= 4
        or len(fields) != len(values)
        or PLAIN_CAPTURE_WORD.fullmatch(prefix) is None
        or prefix != start
    ):
        return False
    # The anchored match has a space between fields and exactly that many
    # separators in the input. Each untyped group therefore captures one word.
    fixed = []
    named: dict[str, str] = {}
    for field, value in zip(fields, values, strict=True):
        match = PLAIN_CAPTURE_FIELD.fullmatch(field)
        if match is None or PLAIN_CAPTURE_WORD.fullmatch(value) is None:
            return False
        name = match[1]
        if not name:
            fixed.append(value)
        elif name in named:
            return False
        else:
            named[name] = value
    verified = [f"def {fn.name}():", f"    {local} = {library}.parse({fmt!r}, {text!r})"]
    if fixed:
        verified.append(f"    assert {local}.fixed == {tuple(fixed)!r}")
    if named:
        verified.append(f"    assert {local}.named == {named!r}")
    return shape(fn, "\n".join(verified))


def literal_repeated_captures(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if len(fn.body) != 2:
        return False
    parsed = literal_parse_assignment(index, sid, fn.body[0], library, production, imports)
    if parsed is None:
        return False
    local, fmt, text = parsed
    field, _, repeated = fmt.partition(" ")
    match = REPEATED_CAPTURE_FIELD.fullmatch(field)
    if match is None or field != repeated:
        return False
    name, decimal_spec = match.groups()
    first, _, second = text.partition(" ")
    word = SHORT_DECIMAL if decimal_spec else PLAIN_CAPTURE_WORD
    if word.fullmatch(first) is None or word.fullmatch(second) is None:
        return False
    # The audited parser compares the captured text under IGNORECASE before
    # converting the single registered group. Both operands are ASCII.
    if first.lower() == second.lower():
        value = int(first, 10) if decimal_spec else first
        assertion = f"{local}.named == {{{name!r}: {value!r}}}"
    else:
        assertion = f"{local} is None"
    return shape(
        fn,
        f"def {fn.name}():\n"
        f"    {local} = {library}.parse({fmt!r}, {text!r})\n"
        f"    assert {assertion}",
    )


def typed_capture_assertion(fmt: str, text: str, result: str) -> str | None:
    fields = fmt.split(" ", 2)
    values = text.split(" ", 2)
    if len(fields) != len(values):
        return None
    if len(fields) == 3 and PLAIN_CAPTURE_WORD.fullmatch(fields[0]) and fields[0] == values[0]:
        fields, values = fields[1:], values[1:]
    elif fields != ["{:d}"]:
        return None

    fixed: list[int | str] = []
    named: dict[str, int | str] = {}
    typed = False
    matched = True
    for field, value in zip(fields, values, strict=True):
        match = TYPED_CAPTURE_FIELD.fullmatch(field)
        if match is None or PLAIN_CAPTURE_WORD.fullmatch(value) is None:
            return None
        name, kind = match.groups()
        typed = typed or kind is not None
        captured: int | str = value
        if kind == "d":
            if SHORT_DECIMAL.fullmatch(value):
                captured = int(value, 10)
            elif value.isalpha():
                # Bare ASCII letters cannot start any alternative in the
                # audited decimal pattern. Mixed alphanumerics may be prefixes.
                matched = False
            else:
                return None
        if not name:
            fixed.append(captured)
        elif name in named:
            return None
        else:
            named[name] = captured
    if not typed or (fixed and named):
        return None
    if not matched:
        return f"assert {result} is None"
    if named:
        return f"assert {result}.named == {named!r}"
    return f"assert {result}.fixed == {tuple(fixed)!r}"


def aligned_group(alignment: str, pattern: str) -> str:
    before = " *" if alignment in ">^" else ""
    after = " *" if alignment in "<^" else ""
    return f"{before}({pattern}){after}"


def aligned_capture_assertion(fmt: str, text: str, result: str) -> str | None:
    if ALIGNED_TEXT.fullmatch(text) is None:
        return None
    if fixed := ALIGNED_FIXED_FORMAT.fullmatch(fmt):
        prefix, alignment, suffix = fixed.groups()
        if bool(prefix) != (alignment in ">^") or bool(suffix) != (alignment in "<^"):
            return None
        before = f"{re.escape(prefix)} " if prefix else ""
        after = f" {re.escape(suffix)}" if suffix else ""
        expression = before + aligned_group(alignment, ".+?") + after
        capture = re.fullmatch(expression, text, re.IGNORECASE)
        if capture is None or PLAIN_CAPTURE_WORD.fullmatch(capture[1]) is None:
            return None
        return f"assert {result}.fixed == {(capture[1],)!r}"

    named = ALIGNED_NAMED_FORMAT.fullmatch(fmt)
    if named is None:
        return None
    prefix, number, alignment, word = named.groups()
    if number == word:
        return None
    # Restrict the numeric alternative to short ASCII decimal runs. The optional
    # space belongs to the numeric capture, while the alignment spaces are outside it.
    decimal = aligned_group(alignment, r" ?[0-9]{1,3}")
    capture = re.fullmatch(rf"{re.escape(prefix)} {decimal} (.+?)", text, re.IGNORECASE)
    if capture is None or PLAIN_CAPTURE_WORD.fullmatch(capture[2]) is None:
        return None
    # The audited converter recognizes only explicit +/- signs and removes
    # the captured space before converting the decimal digits.
    values = {number: int(capture[1].lstrip(" "), 10), word: capture[2]}
    return f"assert {result}.named == {values!r}"


def fixed_point_capture_assertion(fmt: str, text: str, result: str) -> str | None:
    if len(text) > 96 or (field := FIXED_POINT_FORMAT.fullmatch(fmt)) is None:
        return None
    prefix, width = field.groups()
    # The audited f branch uses the same signed decimal pattern regardless of
    # the declared sign or precision. Width adds default padding before the group.
    group = aligned_group(">", FIXED_POINT_DIGITS) if width else f"({FIXED_POINT_DIGITS})"
    capture = re.fullmatch(re.escape(prefix) + group, text, re.IGNORECASE | re.ASCII)
    if capture is None:
        return None
    return f"assert {result}.fixed == {(float(capture[1]),)!r}"


def literal_capture_assertions(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
    *,
    capture_assertion: Callable[[str, str, str], str | None] = typed_capture_assertion,
    max_calls: int = 2,
) -> bool:
    verified = [f"def {fn.name}():"]
    if len(fn.body) == 1 and capture_assertion is typed_capture_assertion:
        statement = fn.body[0]
        if not isinstance(statement, ast.Assert) or not isinstance(statement.test, ast.Compare):
            return False
        parsed_call = literal_parse_call(index, sid, statement.test.left, library, production)
        if parsed_call is None:
            return False
        fmt, text = parsed_call
        call = f"{library}.parse({fmt!r}, {text!r})"
        assertion = typed_capture_assertion(fmt, text, call)
        return assertion == f"assert {call} is None" and shape(
            fn, "\n".join([*verified, f"    {assertion}"])
        )
    if not 2 <= len(fn.body) <= 2 * max_calls or len(fn.body) % 2:
        return False
    for statement in fn.body[::2]:
        parsed_assignment = literal_parse_assignment(
            index, sid, statement, library, production, imports
        )
        if parsed_assignment is None:
            return False
        local, fmt, text = parsed_assignment
        assertion = capture_assertion(fmt, text, local)
        if assertion is None:
            return False
        verified.extend((f"    {local} = {library}.parse({fmt!r}, {text!r})", f"    {assertion}"))
    return shape(fn, "\n".join(verified))


def deferred_match_value(entry: str, fmt: str, text: str) -> str | int | None:
    if len(text) > 256 or not text.isascii():
        return None
    if entry == "parse":
        prefix, _, field = fmt.partition(" ")
        start, _, word = text.partition(" ")
        if (
            field == "{}"
            and PLAIN_CAPTURE_WORD.fullmatch(prefix)
            and prefix.lower() == start.lower()
            and PLAIN_CAPTURE_WORD.fullmatch(word)
        ):
            return word
        return None
    return decimal_search_value(fmt, text)


def decimal_search_value(fmt: str, text: str) -> int | None:
    field_format = DECIMAL_SEARCH_FORMAT.fullmatch(fmt)
    if field_format is None:
        return None
    # Search with every audited :d alternative before checking the capture.
    # An earlier sign or base prefix can win, even if a later match is decimal.
    expression = re.escape(field_format[1]) + DECIMAL_GROUP_WITHOUT_WIDTH + "\n"
    capture = re.search(expression, text, re.IGNORECASE | re.ASCII)
    if capture is None or SHORT_DECIMAL.fullmatch(capture[1]) is None:
        return None
    return int(capture[1], 10)


def literal_deferred_match(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if len(fn.body) != 3:
        return False
    match_assignment = direct_assignment(fn.body[0])
    result_assignment = direct_assignment(fn.body[1])
    if (
        match_assignment is None
        or not isinstance(local := match_assignment[0], ast.Name)
        or local.id in imports
        or not isinstance(call := match_assignment[1], ast.Call)
        or not isinstance(call.func, ast.Attribute)
        or (entry := call.func.attr) not in {"parse", "search"}
        or result_assignment is None
        or not isinstance(result := result_assignment[0], ast.Name)
        or result.id in imports
    ):
        return False
    parsed = literal_parse_call(
        index, sid, call, library, production, entry=entry, flag=("evaluate_result", False)
    )
    if parsed is None:
        return False
    fmt, text = parsed
    value = deferred_match_value(entry, fmt, text)
    return value is not None and shape(
        fn,
        f"def {fn.name}():\n"
        f"    {local.id} = {library}.{entry}({fmt!r}, {text!r}, evaluate_result=False)\n"
        f"    {result.id} = {local.id}.evaluate_result()\n"
        f"    assert {result.id}.fixed == {(value,)!r}",
    )


def literal_findall(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if len(fn.body) not in (2, 4):
        return False
    verified = [f"def {fn.name}():"]
    for statement in fn.body[::2]:
        pair = direct_assignment(statement)
        if pair is None or not isinstance(local := pair[0], ast.Name) or local.id in imports:
            return False
        expression = pair[1]
        joined = isinstance(expression, ast.Call)
        if isinstance(expression, ast.Call):
            if len(expression.args) != 1 or not isinstance(
                comprehension := expression.args[0], ast.GeneratorExp
            ):
                return False
        elif isinstance(expression, ast.ListComp):
            comprehension = expression
        else:
            return False
        if len(comprehension.generators) != 1:
            return False
        generator = comprehension.generators[0]
        if not isinstance(item := generator.target, ast.Name) or not isinstance(
            call := generator.iter, ast.Call
        ):
            return False
        flag = None
        if call.keywords:
            flag = ("evaluate_result", False) if joined else ("case_sensitive", True)
        parsed = literal_parse_call(
            index, sid, call, library, production, entry="findall", flag=flag
        )
        if parsed is None:
            return False
        fmt, text = parsed
        pattern = FINDALL_PATTERNS.get(fmt)
        if pattern is None or len(text) > 256 or not text.isascii():
            return False
        # The delimited, nonempty group consumes input on every match, so
        # finditer advances to the same match ends as the audited iterator.
        flags = re.DOTALL | re.ASCII
        if flag != ("case_sensitive", True):
            flags |= re.IGNORECASE
        captures = [match[1] for match in re.finditer(pattern, text, flags)]
        options = f", {flag[0]}={flag[1]}" if flag is not None else ""
        receiver = f"{item.id}.evaluate_result()" if flag == ("evaluate_result", False) else item.id
        body = f"{receiver}.fixed[0] for {item.id} in {library}.findall({fmt!r}, {text!r}{options})"
        value = "".join(captures) if joined else captures
        output = f"''.join({body})" if joined else f"[{body}]"
        verified.extend((f"    {local.id} = {output}", f"    assert {local.id} == {value!r}"))
    return shape(fn, "\n".join(verified))


def literal_eager_search(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if len(fn.body) != 2:
        return False
    pair = direct_assignment(fn.body[0])
    if (
        pair is None
        or not isinstance(local := pair[0], ast.Name)
        or local.id in imports
        or not isinstance(call := pair[1], ast.Call)
    ):
        return False
    pos = 2 if len(call.args) == 3 else None
    parsed = literal_parse_call(index, sid, call, library, production, entry="search", pos=pos)
    if parsed is None:
        return False
    fmt, text = parsed
    if len(text) > 256 or not text.isascii():
        return False
    assignment = f"    {local.id} = {library}.search({fmt!r}, {text!r}"
    if pos is not None:
        if fmt != "a {} c" or PLAIN_SEARCH_PATTERN.search(text, pos) is not None:
            return False
        # Require that a match exists before the offset, as in the audited miss.
        if PLAIN_SEARCH_PATTERN.search(text) is None:
            return False
        return shape(fn, f"def {fn.name}():\n{assignment}, {pos})\n    assert {local.id} is None")
    match = PLAIN_SEARCH_PATTERN.search(text) if fmt == "a {} c" else None
    value = match[1] if match is not None else decimal_search_value(fmt, text)
    return value is not None and shape(
        fn, f"def {fn.name}():\n{assignment})\n    assert {local.id}.fixed == {(value,)!r}"
    )


def literal_escaping(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if len(fn.body) not in (1, 2, 3):
        return False
    first = fn.body[0]
    local = None
    if isinstance(first, ast.Assert) and isinstance(first.test, ast.Compare):
        call = first.test.left
    else:
        pair = direct_assignment(first)
        if pair is None or not isinstance(target := pair[0], ast.Name) or target.id in imports:
            return False
        local, call = target.id, pair[1]
    parsed = literal_parse_call(index, sid, call, library, production)
    if parsed is None:
        return False
    fmt, text = parsed
    pattern = LITERAL_PARSE_PATTERNS.get(fmt)
    if pattern is None or len(text) > 256 or not text.isascii():
        return False
    # The audited parser wraps the escaped format in \A and \Z.
    match = re.fullmatch(pattern, text, re.IGNORECASE | re.DOTALL | re.ASCII)
    invocation = f"{library}.parse({fmt!r}, {text!r})"
    header = f"def {fn.name}():\n"
    if local is None:
        return (
            fmt == "{{hello}}"
            and match is None
            and shape(fn, f"{header}    assert {invocation} is None")
        )
    if match is None:
        return False
    assignment = f"{header}    {local} = {invocation}\n"
    if match.lastindex is None:
        return shape(
            fn, f"{assignment}    assert {local}.fixed == ()\n    assert {local}.named == {{}}"
        )
    return shape(fn, f"{assignment}    assert {local}[0] == {match[1]!r}")


def literal_untyped_flags(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
) -> bool:
    if len(fn.body) not in (2, 3):
        return False
    pair = direct_assignment(fn.body[0])
    if pair is None or not isinstance(local := pair[0], ast.Name) or local.id in imports:
        return False
    parsed = literal_parse_call(index, sid, pair[1], library, production)
    if parsed is None:
        return False
    fmt, text = parsed
    if fmt not in {"{}", MULTILINE_CAPTURE_FORMAT, CASE_CAPTURE_FORMAT} or len(text) > 256:
        return False
    # Bare captures have no literal letters whose Unicode case mapping can vary.
    if fmt != "{}" and not text.isascii():
        return False
    prefix, suffix = fmt.split("{}")
    pattern = re.escape(prefix) + r"(.+?)" + re.escape(suffix)
    match = re.fullmatch(pattern, text, re.IGNORECASE | re.DOTALL)
    if match is None:
        return False
    field = f"{local.id}.fixed" if fmt == MULTILINE_CAPTURE_FORMAT else local.id
    verified = (
        f"def {fn.name}():\n"
        f"    {local.id} = {library}.parse({fmt!r}, {text!r})\n"
        f"    assert {field}[0] == {match[1]!r}"
    )
    if fmt == CASE_CAPTURE_FORMAT:
        if len(fn.body) != 3 or not isinstance(assertion := fn.body[2], ast.Assert):
            return False
        if not isinstance(comparison := assertion.test, ast.Compare):
            return False
        sensitive = literal_parse_call(
            index, sid, comparison.left, library, production, flag=("case_sensitive", True)
        )
        if sensitive != parsed or re.fullmatch(pattern, text, re.DOTALL) is not None:
            return False
        verified += f"\n    assert {library}.parse({fmt!r}, {text!r}, case_sensitive=True) is None"
    return shape(fn, verified)


def same_field_tokens(fmt: str) -> bool:
    return len(fmt) <= 256 and FIELD_TOKENS_BEFORE.split(fmt) == FIELD_TOKENS_AFTER.split(fmt)


def literal_numeric_layout(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
    *,
    fixed_point: bool,
) -> bool:
    if literal_capture_assertions(
        index,
        sid,
        fn,
        library,
        production,
        imports,
        capture_assertion=aligned_capture_assertion,
        max_calls=3,
    ):
        return True
    return fixed_point and literal_capture_assertions(
        index,
        sid,
        fn,
        library,
        production,
        imports,
        capture_assertion=fixed_point_capture_assertion,
        max_calls=4,
    )


def literal_hyphenated_route(
    index: "Index",
    sid: str,
    fn: ast.FunctionDef,
    library: str,
    production: str,
    imports: dict[str, str],
    mode: FormatDirectiveMode,
) -> bool:
    if mode != "hyphenated-fields" and (
        literal_capture_assertions(index, sid, fn, library, production, imports)
        or literal_repeated_captures(index, sid, fn, library, production, imports)
        or mode == "hyphenated-alignment"
        and literal_numeric_layout(index, sid, fn, library, production, imports, fixed_point=True)
    ):
        # The assertion proofs cover the whole body and admit only unchanged
        # field names. Compare the two tokenizers for every admitted format.
        return all(
            (parsed := literal_parse_call(index, sid, call, library, production)) is not None
            and same_field_tokens(parsed[0])
            for call in ast.walk(fn)
            if isinstance(call, ast.Call)
        )
    first = fn.body[0]
    if isinstance(first, ast.Assert) and isinstance(first.test, ast.Compare):
        call = first.test.left
    elif (pair := direct_assignment(first)) is not None:
        call = pair[1]
    else:
        return False
    parsed = literal_parse_call(index, sid, call, library, production)
    if parsed is None or not same_field_tokens(parsed[0]):
        return False
    # The plain proof admits only unique ASCII identifiers. Neither
    # normalization changes those names, and the collision branch is dead.
    # The remaining shapes have only anonymous fields or no fields.
    return (
        literal_plain_captures(index, sid, fn, library, production, imports)
        or literal_escaping(index, sid, fn, library, production, imports)
        or len(fn.body) == 2
        and literal_untyped_flags(index, sid, fn, library, production, imports)
    )


def closed_route(
    index: "Index",
    sid: str,
    library: str,
    production: str,
    mode: FormatDirectiveMode,
    *,
    hyphenation: bool = False,
) -> bool:
    fn = index.syntax.get(sid)
    resolver = index.partials
    if not isinstance(fn, ast.FunctionDef) or resolver is None:
        return False
    path = index.nodes[sid].path
    untyped_flags = mode == "untyped-flags" or mode in HYPHENATED_MODES
    escaping = mode == "literal-escaping" or untyped_flags
    eager_search = mode == "eager-search" or escaping
    findall = mode == "findall" or eager_search
    deferred = mode == "deferred-match" or findall
    fixed_point = mode == "fixed-point" or deferred
    aligned = mode == "aligned-captures" or fixed_point
    typed_captures = mode == "typed-captures" or aligned
    repeated_captures = mode == "repeated-captures" or typed_captures
    plain_captures = mode == "plain-captures" or repeated_captures
    legacy_datetime = mode == "legacy-datetime" or plain_captures
    multi_date = mode == "multi-date" or legacy_datetime
    date_or_time = multi_date or mode in {"date-or-time", "timezone"}
    if fn not in resolver.trees[path].body or (len(fn.body) not in (2, 3) and not date_or_time):
        return False
    imports = {
        name: target
        for name, (target, statement) in resolver.imports[path].items()
        if resolver.binding(path, name) is statement
    }
    if imports.get(library) != library:
        return False
    if hyphenation:
        return literal_hyphenated_route(
            index,
            sid,
            fn,
            library,
            production,
            imports,
            mode,
        )
    if untyped_flags and literal_untyped_flags(index, sid, fn, library, production, imports):
        return True
    if escaping and literal_escaping(index, sid, fn, library, production, imports):
        return True
    if eager_search and literal_eager_search(index, sid, fn, library, production, imports):
        return True
    if findall and literal_findall(index, sid, fn, library, production, imports):
        return True
    if deferred and literal_deferred_match(index, sid, fn, library, production, imports):
        return True
    if typed_captures and literal_capture_assertions(index, sid, fn, library, production, imports):
        return True
    if aligned and literal_numeric_layout(
        index, sid, fn, library, production, imports, fixed_point=fixed_point
    ):
        return True
    utc = (multi_date or mode == "timezone") and import_statement(fn.body[0], {"datetime.timezone"})
    if utc and len(fn.body) != 3:
        return False
    pair = direct_assignment(fn.body[1] if utc else fn.body[0])
    if not pair or not isinstance(pair[0], ast.Name) or not isinstance(pair[1], ast.Call):
        return False
    local, call = pair[0].id, pair[1]
    if local in imports:
        return False
    binding = index.call_bindings.get(call)
    if binding is None or binding.source != sid:
        return False
    if binding.target == f"{production}::FixedTzOffset":
        return fixed_offset(fn, library, local)
    return binding.target == f"{production}::parse" and (
        literal_datetime(fn, library, local, call, imports, utc=utc)
        or date_or_time
        and literal_date_or_time(index, sid, fn, library, production, imports)
        or multi_date
        and literal_date_captures(index, sid, fn, library, production, imports)
        or legacy_datetime
        and literal_legacy_datetimes(index, sid, fn, library, production, imports)
        or plain_captures
        and literal_plain_captures(index, sid, fn, library, production, imports)
        or repeated_captures
        and literal_repeated_captures(index, sid, fn, library, production, imports)
    )


class FormatDirectiveFallback:
    def __init__(
        self, before: "Index", after: "Index", paths: set[str], mode: FormatDirectiveMode
    ) -> None:
        self.exclusions: dict[str, set[str]] = {}
        self.paths: set[str] = set()
        left, right = before.partials, after.partials
        if left is None or right is None:
            return
        for library, path in left.modules.items():
            if path not in paths or "." in library or right.modules.get(library) != path:
                continue
            old, new = left.trees.get(path), right.trees.get(path)
            if old is None or new is None:
                continue
            a, b = audited_fraction(old), audited_fraction(new)
            fractional = a is not None and b is not None and a != b
            hyphenation = (
                not fractional
                and mode in HYPHENATED_MODES
                and library_fingerprint(old) == HYPHENATED_LIBRARY_AST[0]
                and library_fingerprint(new) == HYPHENATED_LIBRARY_AST[1]
            )
            if not fractional and not hyphenation:
                continue
            if not all(closed_collection(index, path, library) for index in (before, after)):
                continue
            for sid, node in after.nodes.items():
                if (
                    node.kind != "test"
                    or sid not in before.nodes
                    or before.nodes[sid].fingerprint != node.fingerprint
                    or not all(
                        closed_route(i, sid, library, path, mode, hyphenation=hyphenation)
                        for i in (before, after)
                    )
                ):
                    continue
                seeds = {path}
                if isolated_registration(left.trees[node.path], right.trees[node.path]):
                    seeds.add(node.path)
                elif hyphenation:
                    continue
                self.exclusions[sid] = seeds
                self.paths.update(seeds)

    def excludes(self, sid: str, path: str) -> bool:
        return path in self.exclusions.get(sid, ())

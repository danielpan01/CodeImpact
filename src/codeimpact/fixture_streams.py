"""Direct local fixture construction with a fresh standard-library text stream."""

import ast
import keyword
import sys
from typing import TYPE_CHECKING

from codeimpact.cached_registration import from_name, ordinary_args
from codeimpact.discovery import is_test_file
from codeimpact.models import SourceLocation
from codeimpact.pytest_fixtures import direct_pytest_import, fixture_decorator

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def _quote_constructor(tree: ast.Module) -> tuple[str, str, str, str] | None:
    """Recognize an ordinary class with one initializer and an inert instance field."""
    match tree.body:
        case [ast.ClassDef(body=[ast.FunctionDef(name="__init__") as fn]) as cls]:
            pass
        case _:
            return None
    if (
        cls.bases
        or cls.keywords
        or cls.decorator_list
        or cls.type_params
        or fn.decorator_list
        or not ordinary_args(fn, 2)
    ):
        return None
    match fn.body:
        case [
            ast.Assign(targets=[ast.Name(id=value)]),
            ast.Assign(targets=[ast.Attribute(attr=field)]),
            ast.If(
                test=ast.BoolOp(values=[_, ast.Compare(comparators=[_, ast.Constant(value=quote)])])
            ),
        ]:
            pass
        case _:
            return None
    receiver, stream = [a.arg for a in fn.args.args]
    if (
        any(not n.isascii() or keyword.iskeyword(n) for n in (receiver, stream, value, field))
        or not isinstance(quote, str)
        or quote not in ("'", '"')
        or field.startswith("_")
        or len({receiver, stream, value, "len"}) != 4
        or cls.name == "len"
    ):
        return None
    # Only AST-derived identifiers and one of two literal delimiters enter this template.
    for operation, expression in (
        ("strip", f"{value}.strip({quote!r})"),
        ("slice", f"{value}[1:-1]"),
    ):
        expected = ast.parse(f"""
{value} = {stream}.read()
{receiver}.{field} = {value}
if len({value}) >= 2 and {value}[0] == {value}[-1] == {quote!r}:
    {receiver}.{field} = {expression}
""")
        if all(ast.dump(a) == ast.dump(b) for a, b in zip(fn.body, expected.body, strict=True)):
            return cls.name, field, quote, operation
    return None


def quote_arm_changed(before: "Index", after: "Index", target: str) -> bool:
    """A changed class fingerprint alone cannot identify an edit to the reached arm."""
    path = target.split("::", 1)[0]
    if not before.partials or not after.partials:
        return False
    old_tree, new_tree = before.partials.trees.get(path), after.partials.trees.get(path)
    if old_tree is None or new_tree is None:
        return False
    old, new = _quote_constructor(old_tree), _quote_constructor(new_tree)
    return old is not None and new is not None and old[:3] == new[:3] and old[3] != new[3]


def _stream_input(fn: ast.FunctionDef, owner: str) -> ast.expr | None:
    match fn.body:
        case [
            ast.Return(
                value=ast.Call(
                    func=ast.Name(id=name),
                    args=[ast.Call(func=ast.Name(id="StringIO"), args=[value], keywords=[])],
                    keywords=[],
                )
            )
        ] if name == owner:
            return value
    return None


def _option_input(value: ast.expr, fn: ast.FunctionDef) -> bool:
    # A sibling fixture may choose between strings using pytest's verbosity option.
    # Its value remains unknown. Do not treat arbitrary sibling callbacks as passive.
    return (
        ordinary_args(fn, 1)
        and fn.args.args[0].arg == "request"
        and isinstance(value, ast.IfExp)
        and ast.dump(value.test)
        == ast.dump(ast.parse("request.config.getoption('verbose')", mode="eval").body)
        and all(
            isinstance(v, ast.Constant) and type(v.value) is str for v in (value.body, value.orelse)
        )
    )


def _plain_reader(fn: ast.FunctionDef, field: str) -> bool:
    if fn.decorator_list or not ordinary_args(fn, 1):
        return False
    match fn.body:
        case [ast.Assert(test=test, msg=None)]:
            if isinstance(test, ast.Compare):
                match test:
                    case ast.Compare(
                        left=read, ops=[ast.Eq()], comparators=[ast.Constant(value=str())]
                    ):
                        test = read
                    case _:
                        return False
            return (
                isinstance(test, ast.Attribute)
                and test.attr == field
                and isinstance(test.value, ast.Name)
                and test.value.id == fn.args.args[0].arg
            )
    return False


def index_stream_fixtures(index: "Index") -> dict[str, list[str]]:
    """Add only witnesses whose bindings, construction and quote arm hold in this index."""
    if len(index.sources) != 2 or not index.partials:
        return {}
    paths = sorted(index.sources, key=is_test_file)
    model, tests = paths
    if (
        is_test_file(model)
        or not is_test_file(tests)
        or any("/" in p or index.sources[p].parse_status != "parsed" for p in paths)
        or any(
            p[:-3]
            in sys.stdlib_module_names
            | {"pytest", "conftest", "__init__", "sitecustomize", "usercustomize"}
            for p in paths
        )
    ):
        return {}
    trees = index.partials.trees
    signature = _quote_constructor(trees[model])
    if not signature:
        return {}
    owner, field, quote, _ = signature
    module = model.removesuffix(".py")
    tree = trees[tests]
    # All imports execute before fixture registration. No hooks, wildcard imports,
    # alternate providers, class patches or other executable setup are admitted.
    imports = tree.body[:3]
    if (
        owner in {"pytest", "StringIO", "request"}
        or owner.lower().startswith(("_", "test", "pytest", "setup", "teardown"))
        or not any(direct_pytest_import(s) for s in imports)
        or not any(from_name(s, "io", "StringIO") for s in imports)
        or not any(from_name(s, module, owner) for s in imports)
    ):
        return {}
    names = {owner, "StringIO", "pytest", "request"}
    qualifying = {}
    readers = []
    providers = set()
    for stmt in tree.body[3:]:
        if not isinstance(stmt, ast.FunctionDef) or stmt.name in names:
            return {}
        names.add(stmt.name)
        if stmt.name.startswith("test_") and _plain_reader(stmt, field):
            readers.append(stmt)
        elif fixture_decorator(stmt) and not stmt.name.lower().startswith(
            ("_", "test", "pytest", "setup", "teardown")
        ):
            providers.add(stmt.name)
            value = _stream_input(stmt, owner)
            if value is None:
                return {}
            if (
                isinstance(value, ast.Constant)
                and type(value.value) is str
                and ordinary_args(stmt, 0)
            ):
                text = value.value
                if len(text) >= 2 and text[0] == text[-1] == quote:
                    qualifying[stmt.name] = stmt
            elif not _option_input(value, stmt):
                return {}
        else:
            return {}
    if any(fn.args.args[0].arg not in providers for fn in readers):
        return {}
    paths_by_test = {}
    initializer = f"{model}::{owner}.__init__"
    for fn in readers:
        arg = fn.args.args[0]
        provider = qualifying.get(arg.arg)
        if provider is None:
            continue
        caller, fixture = f"{tests}::{fn.name}", f"{tests}::{provider.name}"
        stmt = provider.body[0]
        index.add_edge(
            caller,
            fixture,
            "fixture",
            f"Parameter {arg.arg} requests module-local fixture",
            SourceLocation(path=tests, line=arg.lineno, end_line=arg.end_lineno or arg.lineno),
        )
        index.add_edge(
            fixture,
            initializer,
            "call",
            f"Fresh StringIO input reaches the matching-quote branch of {owner}.__init__",
            SourceLocation(path=tests, line=stmt.lineno, end_line=stmt.end_lineno or stmt.lineno),
        )
        paths_by_test[caller] = [caller, fixture, initializer]
    return paths_by_test

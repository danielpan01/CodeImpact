"""Close the aggregate module contribution for a literal filename-only dispatch."""

import ast
import re
from copy import copy
from typing import TYPE_CHECKING

from codeimpact.format_directives import library_fingerprint
from codeimpact.import_provenance import VENDOR, VENDOR_TREE, VendorTrees
from codeimpact.partial_bindings import dotted
from codeimpact.xml_declaration import dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

PRODUCTION = "identify/identify.py"
TEST_MODULE = "tests/cli_test.py"
# Exact audited import/collection closure. The CLI kernel binds one store_true option
# and one positional path. In production only the shebang body differs. Pin
# both audited bodies too: a replacement that installs hooks for later tests
# would invalidate an otherwise local bypass.
EMPTY = "3543b4693a36a1098850b8bc928887694ed59a6deb7d3dfd0339de01f55a77b6"
CLOSURE = {
    PRODUCTION: {
        "cc1185569913befe74c2b092f1c31d9e6169e63b3220ac6f5d974cdf2c7b5e54",
        "8225aa4ae86bb37bcd2e68cdbdf634530cf5fbdb0237083d17a483e295544e17",
    },
    "identify/__init__.py": {EMPTY},
    "tests/__init__.py": {EMPTY},
    "identify/extensions.py": {"9e9fa6cf2f78d2db7ca95d5ca2ec1aa5240c0192ba5203f385d7d97fae9ad0b2"},
    "identify/interpreters.py": {
        "5a1053ca94ac7b48866f715873cff94aaff080fe6d1f52fa5d71e6b54eb716c4"
    },
    "setup.py": {"72ea6d9bff45dfa0d186220c07c0d3fe41d77541cdbb63f96c398ed2306b2f58"},
    "tests/extensions_test.py": {
        "6509cff37124618cc3faa4c7056290e458deb716256736cda672fe8e6fd44f51"
    },
    "tests/identify_test.py": {
        "1d96167438621e2b6d043a347ecfa9266d253c9e5487753c64e2a3514a62a890",
        "de2645715bb707cf28507fe415b98525c9ee85b0c3efcf5b05aa0fbd04ef069c",
    },
}


def data_only_import(trees: dict[str, ast.Module], certificate: str | None) -> bool:
    init, data = (f"{VENDOR}/{name}.py" for name in ("__init__", "licenses"))
    if init not in trees and data not in trees:
        return certificate == VENDOR_TREE
    if init not in trees or trees[init].body or data not in trees:
        return False
    body = trees[data].body
    if body and dump(body[0]) == dump(ast.parse("from __future__ import annotations").body[0]):
        body = body[1:]
    return (
        len(body) == 1
        and isinstance(stmt := body[0], ast.Assign)
        and len(stmt.targets) == 1
        and dotted(stmt.targets[0]) == "LICENSES"
        and isinstance(stmt.value, ast.Tuple)
        and all(
            isinstance(row, ast.Tuple)
            and len(row.elts) == 2
            and all(isinstance(cell, ast.Constant) and type(cell.value) is str for cell in row.elts)
            for row in stmt.value.elts
        )
    )


def dispatch_switch(tree: ast.Module) -> str | None:
    """Resolve the positional argument and the long store_true option of a fresh parser."""
    funcs = [s for s in tree.body if isinstance(s, ast.FunctionDef) and s.name == "main"]
    if len(funcs) != 1 or len(funcs[0].body) != 7:
        return None
    main = funcs[0]
    declaration = main.body[1]
    if not (
        isinstance(declaration, ast.Expr)
        and isinstance(call := declaration.value, ast.Call)
        and len(call.args) == 1
        and isinstance(option := call.args[0], ast.Constant)
        and type(option.value) is str
        and len(option.value) <= 64
        and re.fullmatch(r"--[a-z]+(?:-[a-z]+)*", option.value)
        and option.value not in {"--help", "--path"}
    ):
        return None
    flag = option.value
    # Build the expected AST from trusted syntax. Only literal data and the
    # standard argparse destination spelling vary in this five-statement prefix.
    prefix = ast.parse(
        "parser = argparse.ArgumentParser()\n"
        "parser.add_argument('--flag', action='store_true')\n"
        "parser.add_argument('path')\n"
        "args = parser.parse_args(argv)\n"
        "if args.flag:\n    func = identify.tags_from_filename\n"
        "else:\n    func = identify.tags_from_path"
    ).body
    registration = prefix[1]
    branch = prefix[4]
    assert isinstance(registration, ast.Expr) and isinstance(registration.value, ast.Call)
    assert isinstance(branch, ast.If) and isinstance(branch.test, ast.Attribute)
    registration.value.args[0] = ast.Constant(value=flag)
    branch.test.attr = flag[2:].replace("-", "_")
    if list(map(dump, main.body[:5])) != list(map(dump, prefix)):
        return None
    # Check all imports, the function signature, the sorted(func(args.path))
    # call, output handling and the guarded CLI entry. Keep the source AST intact.
    tail = copy(main)
    tail.body = main.body[5:]
    rest = copy(tree)
    rest.body = [tail if stmt is main else stmt for stmt in tree.body]
    if (
        library_fingerprint(rest)
        != "3a7fa0b8ead9d10e007ec3bde571b5bf5ec9dbb0f8b35e3eab8a174e014484c4"
    ):
        return None
    return flag


def argv_of(fn: ast.FunctionDef) -> tuple[str, ...] | None:
    """A single direct call followed only by inspecting the capture fixture and literals."""
    if len(fn.body) != 4 or not isinstance(first := fn.body[0], ast.Assign):
        return None
    call = first.value
    if (
        len(first.targets) != 1
        or dotted(first.targets[0]) != "ret"
        or not isinstance(call, ast.Call)
        or dotted(call.func) != "cli.main"
        or call.keywords
        or len(call.args) != 1
        or not isinstance(seq := call.args[0], ast.Tuple)
        or not 1 <= len(seq.elts) <= 2
    ):
        return None
    argv = tuple(v.value for v in seq.elts if isinstance(v, ast.Constant) and type(v.value) is str)
    if len(argv) != len(seq.elts) or any(len(v) > 256 for v in argv):
        return None
    if dump(fn.body[1]) != dump(ast.parse("out, _ = capsys.readouterr()").body[0]):
        return None
    for stmt, name, kind in zip(fn.body[2:], ("ret", "out"), (int, str), strict=True):
        if not (
            isinstance(stmt, ast.Assert)
            and stmt.msg is None
            and isinstance(test := stmt.test, ast.Compare)
            and dotted(test.left) == name
            and len(test.ops) == 1
            and isinstance(test.ops[0], ast.Eq)
            and isinstance(value := test.comparators[0], ast.Constant)
            and type(value.value) is kind
        ):
            return None
    return argv


def revision(index: "Index", certificate: str | None) -> set[str]:
    if index.partials is None:
        return set()
    trees = index.partials.trees
    required = CLOSURE.keys() | {TEST_MODULE, "identify/cli.py"}
    visible_vendor = {f"{VENDOR}/__init__.py", f"{VENDOR}/licenses.py"}
    if (
        set(index.sources) not in (required, required | visible_vendor)
        or trees.keys() != index.sources.keys()
    ):
        return set()
    if any(source.parse_status != "parsed" for source in index.sources.values()):
        return set()
    if not data_only_import(trees, certificate):
        return set()
    if any(library_fingerprint(trees[p]) not in hashes for p, hashes in CLOSURE.items()):
        return set()
    flag = dispatch_switch(trees["identify/cli.py"])
    if flag is None:
        return set()
    body = trees[TEST_MODULE].body
    imports = ast.parse("from __future__ import annotations\nfrom identify import cli").body
    if list(map(dump, body[:2])) != list(map(dump, imports)):
        return set()
    names: set[str] = set()
    supported = set()
    signature = ast.parse("def test(capsys): pass").body[0]
    assert isinstance(signature, ast.FunctionDef)
    for item in body[2:]:
        if not (
            isinstance(item, ast.FunctionDef)
            and item.name.startswith("test_")
            and item.name not in names
            and not item.decorator_list
            and not item.returns
            and not item.type_params
            and dump(item.args) == dump(signature.args)
            and (argv := argv_of(item))
        ):
            return set()
        names.add(item.name)
        if len(argv) == 2 and argv.count(flag) == 1:
            path = next(value for value in argv if value != flag)
            if path and not path.startswith("-") and "\x00" not in path:
                supported.add(f"{TEST_MODULE}::{item.name}")
    return supported


def filename_exclusions(
    before: "Index", after: "Index", aggregate: set[str], trees: VendorTrees
) -> set[str]:
    if PRODUCTION not in aggregate or TEST_MODULE not in after.sources:
        return set()
    return revision(before, trees[0]) & revision(after, trees[1])

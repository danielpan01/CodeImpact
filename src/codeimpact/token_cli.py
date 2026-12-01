"""Closed symbolic pytest file and stdout proof for the tokenizer CLI test."""

import ast
import copy
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from codeimpact.discovery import is_test_file
from codeimpact.middle_tokens import statements
from codeimpact.regex_helpers import direct_import, exact_equality
from codeimpact.token_operations import closed_tuple_types
from codeimpact.token_ordinary_strings import NUMERIC_ASSIGNMENT_RECORDS, NUMERIC_ASSIGNMENT_SOURCE
from codeimpact.token_pipelines import TOKENIZER_MODULES, UNIMPORTANT_SPACE, binds_call, untouched
from codeimpact.xml_declaration import dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

# These two source shapes couple the same symbolic file path to the full
# read. The fixture path and its contents never leave this source proof.
TEST_PREFIX = statements(f"""
def test_main(capsys, tmp_path):
    f = tmp_path.joinpath('simple.py')
    f.write_text({NUMERIC_ASSIGNMENT_SOURCE!r})
    main((str(f),))
    out, _ = capsys.readouterr()
""")
CLI_ENTRY = statements("""
def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('filename')
    args = parser.parse_args(argv)
    with open(args.filename) as f:
        tokens = src_to_tokens(f.read())

    for token in tokens:
        line, col = str(token.line), str(token.utf8_byte_offset)
        print(f'{line}:{col} {token.name} {token.src!r}')

    return 0
""")
EXPECTED_STDOUT = "".join(
    f"{line}:{offset} {kind} {text!r}\n" for kind, text, line, offset in NUMERIC_ASSIGNMENT_RECORDS
)
CLI_MODULES = TOKENIZER_MODULES | {
    "_pytest",
    "argparse",
    "builtins",
    "collections",
    "fnmatch",
    "gettext",
    "locale",
    "ntpath",
    "os",
    "pathlib",
    "posixpath",
    "pytest",
    "shutil",
    "tempfile",
    "textwrap",
}
COLLECTION_FILES = {
    "conftest.py",
    "pytest.ini",
    ".pytest.ini",
    "pyproject.toml",
    "setup.cfg",
    "tox.ini",
}


def closed_cli_test(index: "Index", sid: str, converter: str, library: str) -> bool:
    fn = index.syntax.get(sid)
    if not isinstance(fn, ast.FunctionDef) or fn.name != "test_main" or len(fn.body) != 5:
        return False
    prefix = copy.copy(fn)
    prefix.body = fn.body[:-1]
    if dump(prefix) not in TEST_PREFIX:
        return False
    match exact_equality(fn.body[-1]):
        case ast.Name(id="out"), ast.Constant(value=text) if text == EXPECTED_STDOUT:
            pass
        case _:
            return False

    path = index.nodes[sid].path
    production = index.nodes[converter].path
    resolver = index.partials
    assert resolver is not None
    if any(name.partition(".")[0] in CLI_MODULES for name in resolver.modules) or any(
        PurePosixPath(source).name in COLLECTION_FILES or (source != path and is_test_file(source))
        for source in index.sources
    ):
        return False

    # The surrounding closed module proof checks collection and initialization.
    # Own the specific import, builtin bindings, and Token fields used here.
    entry = resolver.binding(production, "main")
    separator = resolver.binding(production, "UNIMPORTANT_WS")
    if not (
        isinstance(entry, ast.FunctionDef)
        and dump(entry) in CLI_ENTRY
        and untouched(index, path, {"str", "tmp_path", "capsys"})
        and untouched(index, production, {"open", "str", "print"})
        and direct_import(resolver, path, "main", f"{library}.main", fn)
        and direct_import(resolver, production, "argparse", "argparse", entry)
        and isinstance(separator, ast.Assign)
        and dump(separator) in UNIMPORTANT_SPACE
        and closed_tuple_types(index, production)
    ):
        return False

    entry_id = f"{production}::main"
    fixture_call = next(
        node
        for node in ast.walk(fn.body[2])
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "main"
    )
    tokenizer_call = next(
        node
        for node in ast.walk(entry.body[3])
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "src_to_tokens"
    )
    return binds_call(index, fixture_call, sid, entry_id) and binds_call(
        index, tokenizer_call, entry_id, converter
    )

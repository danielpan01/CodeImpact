"""Selection proof for a closed StringIO/tokenize middle-token branch."""

import ast
import copy
import re
from collections.abc import Callable
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from codeimpact.partial_bindings import dotted
from codeimpact.xml_declaration import direct_assignment, dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index


def statements(source: str) -> set[str]:
    return {dump(stmt) for stmt in ast.parse(source).body}


# Match the complete stream and loop, with only the middle-token branch
# masked. Unrecognized calls or writes anywhere else can invalidate the proof.
TOKEN_LOOP = statements("""
def convert(src: str) -> list[Token]:
    tokenize_target = io.StringIO(src)
    lines = ('',) + tuple(tokenize_target)
    tokenize_target.seek(0)
    tokens = []
    last_line = 1
    last_col = 0
    end_offset = 0
    gen = tokenize.generate_tokens(tokenize_target.readline)
    for tok_type, tok_text, (sline, scol), (eline, ecol), line in gen:
        if sline > last_line:
            newtok = lines[last_line][last_col:]
            for lineno in range(last_line + 1, sline):
                newtok += lines[lineno]
            if scol > 0:
                newtok += lines[sline][:scol]
            while _escaped_nl_re.search(newtok):
                ws, nl, newtok = _re_partition(_escaped_nl_re, newtok)
                if ws:
                    tokens.append(Token(UNIMPORTANT_WS, ws, last_line, end_offset))
                    end_offset += len(ws.encode())
                tokens.append(Token(ESCAPED_NL, nl, last_line, end_offset))
                end_offset = 0
                last_line += 1
            if newtok:
                tokens.append(Token(UNIMPORTANT_WS, newtok, sline, 0))
                end_offset = len(newtok.encode())
            else:
                end_offset = 0
        elif scol > last_col:
            newtok = line[last_col:scol]
            tokens.append(Token(UNIMPORTANT_WS, newtok, sline, end_offset))
            end_offset += len(newtok.encode())
        tok_name = tokenize.tok_name[tok_type]
        pass
        tokens.append(Token(tok_name, tok_text, sline, end_offset))
        last_line, last_col = eline, ecol
        if sline != eline:
            end_offset = len(lines[last_line][:last_col].encode())
        else:
            end_offset += len(tok_text.encode())
    return tokens
""")

GUARDS = statements("""
tok_name == 'FSTRING_MIDDLE'
tok_name in {'FSTRING_MIDDLE', 'TSTRING_MIDDLE'}
""")

CACHE_SETUP = statements("""
if sys.version_info < (3, 10) and callable(getattr(tokenize, '_compile', None)):
    from functools import lru_cache
    tokenize._compile = lru_cache(tokenize._compile)
""")

NAMED_ESCAPE_INITIALIZER = statements(r"""
NAMED_UNICODE_RE = re.compile(r'(?<!\\)(?:\\\\)*(\\N\{[^}]+\})')
""")

TOKEN_TUPLES = statements("""
class Offset(NamedTuple):
    line: int | None = None
    utf8_byte_offset: int | None = None

class Token(NamedTuple):
    name: str
    src: str
    line: int | None = None
    utf8_byte_offset: int | None = None

    @property
    def offset(self) -> Offset:
        return Offset(self.line, self.utf8_byte_offset)

    def matches(self, *, name: str, src: str) -> bool:
        return self.name == name and self.src == src
""")

STRING_RE_SETUP = statements(r"""
_string_re = re.compile('^([^\'"]*)(.*)$', re.DOTALL)
""")

RE_PARTITION_SETUP = statements("""
def _re_partition(regex: Pattern[str], s: str) -> tuple[str, str, str]:
    match = regex.search(s)
    if match:
        return s[:match.start()], s[slice(*match.span())], s[match.end():]
    else:
        return (s, '', '')
""")

SETUP = (
    NAMED_ESCAPE_INITIALIZER
    | TOKEN_TUPLES
    | STRING_RE_SETUP
    | RE_PARTITION_SETUP
    | statements(r"""

if __name__ == '__main__':
    raise SystemExit(main())

ESCAPED_NL = 'ESCAPED_NL'
UNIMPORTANT_WS = 'UNIMPORTANT_WS'
NON_CODING_TOKENS = frozenset(('COMMENT', ESCAPED_NL, 'NL', UNIMPORTANT_WS))
_escaped_nl_re = re.compile(r'\\(\n|\r\n|\r)')
""")
)

LIBRARY_IMPORTS = {
    "argparse",
    "collections.abc.Generator",
    "collections.abc.Iterable",
    "collections.abc.Sequence",
    "io",
    "keyword",
    "re",
    "re.Pattern",
    "sys",
    "tokenize",
    "typing.NamedTuple",
}
REQUIRED_IMPORTS = {"io", "tokenize", "re", "typing.NamedTuple"}
TEST_IMPORTS = {"re", "sys", "pytest"}
FUTURE = statements("from __future__ import annotations")
VERSION_TEST = statements("sys.version_info < (3, 14)")
BUILTINS = {"callable", "frozenset", "getattr", "len", "property", "range", "slice", "tuple"}
HELPERS = {"Token", "_re_partition", "_escaped_nl_re", "ESCAPED_NL", "UNIMPORTANT_WS"}

# Empty strings, quotes, prefixes and unknown syntax are outside this grammar.
# A numeric fragment cannot produce interpolation-middle tokens even on a
# Python version with a different set of recognized string prefixes.
NUMERIC_SOURCE = re.compile(
    r"(?:[0-9]+|[A-Za-z_][A-Za-z_0-9]* *= *(?:[0-9]+|\\\n +[0-9]+|"
    r"\(\n(?: +[0-9]+,\n)+\)))\n?"
)


def middle_guard(function: ast.FunctionDef) -> ast.If | None:
    for pos, stmt in enumerate(function.body):
        if not isinstance(stmt, ast.For):
            continue
        for inner_pos, inner in enumerate(stmt.body):
            if (
                not isinstance(inner, ast.If)
                or inner.orelse
                or dump(ast.Expr(value=inner.test)) not in GUARDS
            ):
                continue
            loop, masked = copy.copy(stmt), copy.copy(function)
            loop.body = [*stmt.body[:inner_pos], ast.Pass(), *stmt.body[inner_pos + 1 :]]
            masked.body = [*function.body[:pos], loop, *function.body[pos + 1 :]]
            masked.name = "convert"
            return inner if dump(masked) in TOKEN_LOOP else None
    return None


def literal(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and type(node.value) in {str, int, bool, type(None)}


def plain_header(fn: ast.FunctionDef) -> bool:
    return not fn.type_params and all(
        node is None or literal(node) for node in [*fn.args.defaults, *fn.args.kw_defaults]
    )


def test_mark(fn: ast.FunctionDef, imports: set[str]) -> bool:
    if not fn.decorator_list:
        return True
    if len(fn.decorator_list) != 1 or "pytest" not in imports:
        return False
    mark = fn.decorator_list[0]
    if not isinstance(mark, ast.Call):
        return False
    if dotted(mark.func) == "pytest.mark.parametrize":
        return (
            len(mark.args) == 2
            and not mark.keywords
            and all(
                isinstance(node, (ast.Tuple, ast.List, ast.Load)) or literal(node)
                for arg in mark.args
                for node in ast.walk(arg)
            )
        )
    return (
        dotted(mark.func) == "pytest.mark.skipif"
        and "sys" in imports
        and len(mark.args) == len(mark.keywords) == 1
        and dump(ast.Expr(value=mark.args[0])) in VERSION_TEST
        and mark.keywords[0].arg == "reason"
        and literal(mark.keywords[0].value)
    )


def closed_imports(index: "Index", path: str, allowed: set[str], source: str = "") -> set[str]:
    resolver = index.partials
    assert resolver is not None
    imports = resolver.imports[path]
    return {
        target
        for name, (target, stmt) in imports.items()
        if resolver.binding(path, name) is stmt
        and (
            (target in allowed and target.split(".")[0] not in resolver.modules)
            or (source and target.startswith(source + "."))
        )
    }


def closed_library(index: "Index", path: str) -> bool:
    resolver = index.partials
    if resolver is None or not (tree := resolver.trees.get(path)):
        return False
    imports = closed_imports(index, path, LIBRARY_IMPORTS)
    scope = resolver.scopes[path]
    setup = [dump(stmt) for stmt in tree.body]
    # On 3.9 the sole supported attribute write wraps tokenize's private
    # regex compiler in an LRU cache. It leaves the stream API and token
    # names intact. The usual import auditor blocks even this attribute write.
    tokenize_import = resolver.imports[path].get("tokenize")
    if (
        CACHE_SETUP.intersection(setup)
        and scope.counts["tokenize"] == 1
        and tokenize_import is not None
        and tokenize_import[0] == "tokenize"
        and "tokenize" not in resolver.modules
        and "sys" in imports
    ):
        imports.add("tokenize")
    if BUILTINS & (scope.counts.keys() | scope.blocked) or not REQUIRED_IMPORTS <= imports:
        return False
    if not HELPERS <= resolver.direct[path].keys() or "functools" in resolver.modules:
        return False
    # No package initialization on this top-level import route.
    if "." in resolver_name(index, path) or not FUTURE.intersection(setup):
        return False
    return all(
        dump(stmt) in SETUP | CACHE_SETUP
        or (
            isinstance(stmt, ast.FunctionDef)
            and not stmt.decorator_list
            and not stmt.name.startswith("__")
            and stmt.name not in HELPERS
            and plain_header(stmt)
            and resolver.binding(path, stmt.name) is stmt
        )
        or import_statement(stmt, imports)
        for stmt in tree.body
    ) and all(resolver.binding(path, name) is not None for name in HELPERS)


def import_statement(stmt: ast.stmt, imports: set[str]) -> bool:
    if isinstance(stmt, ast.Import):
        return all(a.asname is None and a.name in imports for a in stmt.names)
    if isinstance(stmt, ast.ImportFrom) and not stmt.level:
        if stmt.module == "__future__":
            return [(a.name, a.asname) for a in stmt.names] == [("annotations", None)]
        return all(a.asname is None and f"{stmt.module}.{a.name}" in imports for a in stmt.names)
    return False


def resolver_name(index: "Index", path: str) -> str:
    assert index.partials is not None
    return next((name for name, file in index.partials.modules.items() if file == path), "")


def closed_test(index: "Index", path: str, library: str) -> bool:
    resolver = index.partials
    if resolver is None or not (tree := resolver.trees.get(path)):
        return False
    for directory in PurePosixPath(path).parents:
        if str(directory / "conftest.py") in index.sources:
            return False
        init = str(directory / "__init__.py")
        if init in index.sources and (init not in resolver.trees or resolver.trees[init].body):
            return False
    imports = closed_imports(index, path, TEST_IMPORTS, library)
    return all(
        import_statement(stmt, imports)
        or (
            isinstance(stmt, ast.FunctionDef)
            and stmt.name.startswith("test_")
            and not stmt.returns
            and all(not n.annotation for n in ast.walk(stmt.args) if isinstance(n, ast.arg))
            and plain_header(stmt)
            and test_mark(stmt, imports)
            and resolver.binding(path, stmt.name) is stmt
        )
        for stmt in tree.body
    )


def ordinary_calls(index: "Index", sid: str, target: str, library: str) -> bool:
    fn = index.syntax.get(sid)
    if (
        not isinstance(fn, ast.FunctionDef)
        or fn.decorator_list
        or fn.returns
        or dump(fn.args)
        != dump(
            ast.arguments(
                posonlyargs=[],
                args=[],
                kwonlyargs=[],
                kw_defaults=[],
                defaults=[],
            )
        )
        or len(fn.body) > 64
    ):
        return False
    path = index.nodes[sid].path
    resolver = index.partials
    assert resolver is not None
    values: dict[str, str | None] = {}
    seen = False
    for stmt in fn.body:
        if isinstance(stmt, ast.Assert):
            if stmt.msg is not None or not token_assertion(stmt.test, values, index, path, library):
                return False
            continue
        pair = direct_assignment(stmt)
        if pair is not None:
            lhs, expr = pair
            if (
                not isinstance(lhs, ast.Name)
                or lhs.id in values
                or lhs.id in resolver.scopes[path].counts
            ):
                return False
            local = lhs.id
        elif isinstance(stmt, ast.Expr):
            expr, local = stmt.value, None
        else:
            return False
        if isinstance(expr, ast.Constant) and type(expr.value) is str and local is not None:
            values[local] = expr.value
            continue
        if (
            not isinstance(expr, ast.Call)
            or not isinstance(expr.func, ast.Name)
            or expr.func.id in values
            or len(expr.args) != 1
            or expr.keywords
        ):
            return False
        binding = index.call_bindings.get(expr)
        imported = resolver.imports[path].get(expr.func.id)
        if (
            binding is None
            or binding.source != sid
            or binding.target != target
            or imported is None
            or imported[0] != f"{library}.{target.split('::')[-1]}"
            or resolver.binding(path, expr.func.id) is not imported[1]
        ):
            return False
        arg = expr.args[0]
        value = (
            arg.value
            if isinstance(arg, ast.Constant)
            else (values.get(arg.id) if isinstance(arg, ast.Name) else None)
        )
        if (
            type(value) is not str
            or len(value) > 4096
            or NUMERIC_SOURCE.fullmatch(value.replace("\r\n", "\n")) is None
        ):
            return False
        seen = True
        if local is not None:
            values[local] = None
    return seen


def token_assertion(
    expr: ast.expr, values: dict[str, str | None], index: "Index", path: str, library: str
) -> bool:
    # Assertions about an already returned token list do not call back into
    # the tokenizer. Reject other operations that might contribute a path.
    if (
        not isinstance(expr, ast.Compare)
        or len(expr.ops) != 1
        or not isinstance(expr.ops[0], ast.Eq)
        or not isinstance(expr.left, ast.Name)
        or expr.left.id not in values
        or values[expr.left.id] is not None
        or not isinstance(items := expr.comparators[0], ast.List)
        or len(items.elts) > 128
    ):
        return False
    imports = closed_imports(index, path, set(), library)
    if f"{library}.Token" not in imports:
        return False
    return all(
        isinstance(item, ast.Call)
        and dotted(item.func) == "Token"
        and all(
            literal(arg)
            or (
                isinstance(arg, ast.Name)
                and arg.id in {"ESCAPED_NL", "UNIMPORTANT_WS"}
                and f"{library}.{arg.id}" in imports
            )
            for arg in item.args
        )
        and all(
            kw.arg in {"name", "src", "line", "utf8_byte_offset"} and literal(kw.value)
            for kw in item.keywords
        )
        for item in items.elts
    )


class MiddleTokenFilter:
    def __init__(
        self,
        before: "Index",
        after: "Index",
        changed: list[str],
        pipeline_proof: Callable[["Index", str, str, str], bool] | None = None,
        cli_proof: Callable[["Index", str, str, str], bool] | None = None,
    ):
        self.indexes = (before, after)
        self.pipeline_proof = pipeline_proof
        self.cli_proof = cli_proof
        self.routes: dict[str, dict[str, str]] = {}
        self.results: dict[tuple[str, str, bool], bool] = {}
        self.test_modules: dict[tuple[int, str, str], bool] = {}
        for sid in changed:
            left, right = (index.syntax.get(sid) for index in self.indexes)
            if not isinstance(left, ast.FunctionDef) or not isinstance(right, ast.FunctionDef):
                continue
            # Cheap prefilter before comparing the closed loop AST.
            if not any(
                isinstance(node, ast.Constant) and node.value == "FSTRING_MIDDLE"
                for node in ast.walk(left)
            ):
                continue
            old, new = middle_guard(left), middle_guard(right)
            if old is None or new is None or dump(old) == dump(new):
                continue
            path = before.nodes[sid].path
            library = resolver_name(before, path)
            if library and all(
                resolver_name(index, path) == library and closed_library(index, path)
                for index in self.indexes
            ):
                self.routes.setdefault(sid, {})[sid] = library
                enclosed = [set(ast.walk(guard)) for guard in (old, new)]
                for dependency in branch_targets(self.indexes, sid, enclosed, changed):
                    self.routes.setdefault(dependency, {})[sid] = library

    def excludes(self, sid: str, target: str, seed: str) -> bool:
        routes = self.routes.get(seed, {})
        via_cli = target not in routes
        converter = target
        if via_cli:
            if self.cli_proof is None or not target.endswith("::main"):
                return False
            # Only cut the test-to-entry edge for this converter's seed.
            # The shared entry-to-converter edge remains available to other callers.
            converter = f"{target.rpartition('::')[0]}::src_to_tokens"
        library = routes.get(converter)
        if library is None:
            return False
        key = (sid, converter, via_cli)
        if key not in self.results:
            self.results[key] = all(
                self.proves(index, sid, converter, library, via_cli=via_cli)
                for index in self.indexes
            )
        return self.results[key]

    def proves(
        self, index: "Index", sid: str, converter: str, library: str, *, via_cli: bool = False
    ) -> bool:
        node = index.nodes.get(sid)
        if node is None:
            return False
        key = (id(index), node.path, library)
        if key not in self.test_modules:
            self.test_modules[key] = closed_test(index, node.path, library)
        if not self.test_modules[key]:
            return False
        if not via_cli and (
            ordinary_calls(index, sid, converter, library)
            or self.pipeline_proof is not None
            and self.pipeline_proof(index, sid, converter, library)
        ):
            return True
        return self.cli_proof is not None and self.cli_proof(index, sid, converter, library)


def branch_targets(
    indexes: tuple["Index", "Index"],
    converter: str,
    branches: list[set[ast.AST]],
    changed: list[str],
) -> set[str]:
    inside: set[str] = set()
    outside: set[str] = set()
    for index, branch in zip(indexes, branches, strict=True):
        for call, binding in index.call_bindings.items():
            if binding.source == converter:
                (inside if call in branch else outside).add(binding.target)
    return (inside - outside).intersection(changed)

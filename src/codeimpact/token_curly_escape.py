"""Prove four direct literal assertions of the unchanged brace escape helper."""

import ast
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from codeimpact.discovery import is_test_file
from codeimpact.middle_tokens import NAMED_ESCAPE_INITIALIZER
from codeimpact.partial_bindings import dotted
from codeimpact.regex_helpers import direct_import, exact_equality, text_literal
from codeimpact.regex_initializer import REGEX_MODULES, named_escape_helper
from codeimpact.token_cli import COLLECTION_FILES
from codeimpact.token_pipelines import binds_call, untouched
from codeimpact.xml_declaration import dump

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

# The audited split keeps the capture between the text before and after it.
# No captured pattern is compiled and no captured helper is called.
NAMED_ESCAPE = r"\N{SNOWMAN}"
AUDITED_SPLITS = {
    "": ("",),
    "{foo}": ("{foo}",),
    NAMED_ESCAPE: ("", NAMED_ESCAPE, ""),
    f"{NAMED_ESCAPE} {{bar}}": ("", NAMED_ESCAPE, " {bar}"),
}
SHADOWED_MODULES = REGEX_MODULES | {"_pytest", "builtins", "pytest"}


def closed_curly_escape(index: "Index", sid: str, path: str, library: str) -> bool:
    fn = index.syntax.get(sid)
    if (
        not isinstance(fn, ast.FunctionDef)
        or len(fn.body) != 1
        or len(fn.decorator_list) != 1
        or tuple(arg.arg for arg in fn.args.args) != ("s", "expected")
        or fn.args.posonlyargs
        or fn.args.kwonlyargs
        or fn.args.defaults
        or fn.args.vararg
        or fn.args.kwarg
    ):
        return False
    match exact_equality(fn.body[0]):
        case (
            ast.Call(
                func=ast.Name(id="curly_escape"), args=[ast.Name(id="s")], keywords=[]
            ) as call,
            ast.Name(id="expected"),
        ):
            pass
        case _:
            return False
    mark = fn.decorator_list[0]
    match mark:
        case ast.Call(
            func=decorator,
            args=[
                ast.Tuple(elts=[ast.Constant(value="s"), ast.Constant(value="expected")]),
                ast.Tuple(elts=rows) | ast.List(elts=rows),
            ],
            keywords=[],
        ) if dotted(decorator) == "pytest.mark.parametrize" and len(rows) == len(AUDITED_SPLITS):
            pass
        case _:
            return False

    resolver = index.partials
    assert resolver is not None
    production = resolver.modules[library]
    # Collection must still load every explicit import from this module.
    for target, _ in resolver.imports[path].values():
        owner, _, member = target.rpartition(".")
        if owner == library and resolver.binding(production, member) is None:
            return False
    helper = resolver.binding(production, "curly_escape")
    pattern = resolver.binding(production, "NAMED_UNICODE_RE", helper)
    if not (
        isinstance(helper, ast.FunctionDef)
        and named_escape_helper(helper, "NAMED_UNICODE_RE")
        and isinstance(pattern, ast.Assign)
        and dump(pattern) in NAMED_ESCAPE_INITIALIZER
        and untouched(index, production, {"enumerate"})
        and direct_import(resolver, production, "re", "re", pattern)
        and direct_import(resolver, path, "pytest", "pytest", mark)
        and direct_import(resolver, path, "curly_escape", f"{library}.curly_escape", fn)
        and binds_call(index, call, sid, f"{production}::curly_escape")
        and not any(name.partition(".")[0] in SHADOWED_MODULES for name in resolver.modules)
        and not any(
            PurePosixPath(source).name in COLLECTION_FILES
            or (source != path and is_test_file(source))
            for source in index.sources
        )
    ):
        return False

    remaining = set(AUDITED_SPLITS)
    for row in rows:
        if not isinstance(row, ast.Tuple) or len(row.elts) != 2:
            return False
        text = text_literal(row.elts[0])
        if text is None or text not in remaining:
            return False
        remaining.remove(text)
        result = "".join(
            part.replace("{", "{{").replace("}", "}}") if i % 2 == 0 else part
            for i, part in enumerate(AUDITED_SPLITS[text])
        )
        if text_literal(row.elts[1]) != result:
            return False
    return True

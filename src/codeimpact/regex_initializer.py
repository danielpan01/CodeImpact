"""Narrow the production seed for the closed named-escape tokenizer edit."""

import ast
import copy
from typing import TYPE_CHECKING

from codeimpact.middle_tokens import CACHE_SETUP, NAMED_ESCAPE_INITIALIZER, middle_guard, statements
from codeimpact.pytest_registration import PytestRegistration
from codeimpact.xml_declaration import direct_assignment, dump, shape

if TYPE_CHECKING:
    from codeimpact.analyzer import Index

OLD_GUARD = statements("""
if tok_name == 'FSTRING_MIDDLE':
    ecol += tok_text.count('{') + tok_text.count('}')
    tok_text = tok_text.replace('{', '{{').replace('}', '}}')
""")

REFLECTION = {
    "__builtins__",
    "__code__",
    "__dict__",
    "__getattr__",
    "__getattribute__",
    "__globals__",
    "__import__",
    "delattr",
    "dir",
    "eval",
    "exec",
    "f_globals",
    "f_locals",
    "getattr",
    "globals",
    "import_module",
    "locals",
    "modules",
    "setattr",
    "vars",
}
REGEX_CACHE = {"_cache", "_cache2", "purge"}
# Python 3.9 uses top-level sre modules. Later versions package the
# compiler under re, which is covered by the same root binding check.
REGEX_MODULES = {"re", "enum", "functools", "copyreg", "sre_compile", "sre_parse", "sre_constants"}


def observes_namespace(module: ast.Module, names: set[str]) -> bool:
    attributes = names | REFLECTION | REGEX_CACHE
    for statement in module.body:
        if dump(statement) in CACHE_SETUP:
            continue  # Known tokenizer compatibility code only wraps its regex compiler.
        for node in ast.walk(statement):
            if (
                isinstance(node, ast.Name)
                and node.id in REFLECTION
                or isinstance(node, ast.Attribute)
                and node.attr in attributes
                or isinstance(node, (ast.Global, ast.Nonlocal))
                and names.intersection(node.names)
            ):
                return True
    return False


def uses_name(tree: ast.AST, name: str) -> list[ast.Name]:
    return [node for node in ast.walk(tree) if isinstance(node, ast.Name) and node.id == name]


def named_escape_helper(fn: ast.FunctionDef, binding: str) -> bool:
    return shape(
        fn,
        f"""
def {fn.name}(s: str) -> str:
    parts = {binding}.split(s)
    return ''.join(
        part.replace('{{', '{{{{').replace('}}', '}}}}') if i % 2 == 0 else part
        for i, part in enumerate(parts)
    )
""",
    )


def unchanged_statements(
    module: ast.Module, converter: ast.FunctionDef, added: set[ast.stmt]
) -> list[str]:
    header = copy.copy(converter)
    header.body = []
    return [
        dump(header if stmt is converter else stmt) for stmt in module.body if stmt not in added
    ]


def isolated_initializer(
    before: "Index", after: "Index", production: str, converter: str, helper: str
) -> bool:
    old, new = (index.syntax.get(f"{production}::<module>") for index in (before, after))
    old_fn, new_fn = (index.syntax.get(converter) for index in (before, after))
    fn = after.syntax.get(helper)
    if not (
        isinstance(old, ast.Module)
        and isinstance(new, ast.Module)
        and isinstance(old_fn, ast.FunctionDef)
        and isinstance(new_fn, ast.FunctionDef)
        and isinstance(fn, ast.FunctionDef)
        and fn in new.body
        and old_fn in old.body
        and new_fn in new.body
        and helper not in before.nodes
    ):
        return False
    if len(new.body) != len(old.body) + 2:
        return False
    candidates = [stmt for stmt in new.body if dump(stmt) in NAMED_ESCAPE_INITIALIZER]
    if len(candidates) != 1:
        return False
    initializer = candidates[0]
    assignment = direct_assignment(initializer)
    if (
        assignment is None
        or not isinstance(binding := assignment[0], ast.Name)
        or not initializer.lineno < fn.lineno < new_fn.lineno
    ):
        return False
    if unchanged_statements(new, new_fn, {initializer, fn}) != unchanged_statements(
        old, old_fn, set()
    ):
        return False

    left, right = before.partials, after.partials
    assert left is not None and right is not None  # Closed library pair from MiddleTokenFilter.
    names = {binding.id, fn.name}
    compiler = right.imports[production].get("re")
    if (
        compiler is None
        or compiler[0] != "re"
        or REGEX_MODULES.intersection(left.modules.keys() | right.modules.keys())
        or right.binding(production, "re", initializer) is not compiler[1]
        or names.intersection(left.scopes[production].counts)
        or right.binding(production, binding.id) is not initializer
        or right.binding(production, fn.name) is not fn
        or "enumerate" in right.scopes[production].counts
        or "enumerate" in right.scopes[production].blocked
        or any(uses_name(old, name) for name in names)
        or observes_namespace(old, names)
        or observes_namespace(new, names)
    ):
        return False

    old_guard, new_guard = middle_guard(old_fn), middle_guard(new_fn)
    if old_guard is None or new_guard is None or dump(old_guard) not in OLD_GUARD:
        return False
    # Both templates are syntax checks. The regex itself is never compiled.
    return (
        shape(
            new_guard,
            f"""
if tok_name == 'FSTRING_MIDDLE':
    if '{{' in tok_text or '}}' in tok_text:
        new_tok_text = {fn.name}(tok_text)
        ecol += len(new_tok_text) - len(tok_text)
        tok_text = new_tok_text
""",
        )
        and named_escape_helper(fn, binding.id)
        and uses_name(new, binding.id) == [binding, *uses_name(fn, binding.id)]
        and uses_name(new, fn.name) == uses_name(new_guard, fn.name)
    )


class RegexInitializerFallback:
    def __init__(self, registration: PytestRegistration):
        self.registration = registration
        self.routes: dict[tuple[str, str], str] = {}
        self.production_paths: set[str] = set()
        middle = registration.middle
        before, after = middle.indexes
        old_resolver, resolver = before.partials, after.partials
        assert old_resolver is not None and resolver is not None
        for helper, routes in middle.routes.items():
            for converter, library in routes.items():
                if helper == converter:
                    continue
                production = before.nodes[converter].path
                if not isolated_initializer(before, after, production, converter, helper):
                    continue
                name = after.nodes[helper].name
                for path, routes_for_test in registration.test_modules.items():
                    imported = resolver.imports[path].get(name)
                    if (
                        (converter, production) in routes_for_test
                        and name not in old_resolver.imports[path]
                        and imported is not None
                        and imported[0] == f"{library}.{name}"
                    ):
                        # The registration proof has already proved the import is
                        # fresh, direct and follows an unchanged import of the library.
                        self.routes[path, production] = converter
                        self.production_paths.add(production)

    def excludes(self, sid: str, production: str) -> bool:
        converter = self.routes.get((sid.partition("::")[0], production))
        return converter is not None and self.registration.middle.excludes(
            sid, converter, converter
        )

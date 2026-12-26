"""Identify one additive test definition and check all eager registration effects."""

import ast
from dataclasses import dataclass

from codeimpact.partial_bindings import audit, dotted
from scripts.argument_syntax import body, one, site
from scripts.scope_companion import check


@dataclass(frozen=True)
class Addition:
    path: str
    owner: str | None
    method: ast.FunctionDef
    imported: str | None
    imports: tuple

    def registration(self, index):
        locations = []
        if self.imports:
            locations.append(site(self.path, self.imports[index]))
        if index:
            locations.append(site(self.path, self.method))
        return locations


def test_header(node, method):
    check(
        isinstance(node, ast.FunctionDef)
        and not node.decorator_list
        and not node.type_params
        and not node.returns
        and not (
            node.args.kwonlyargs
            or node.args.kwarg
            or node.args.vararg
            or node.args.defaults
            or node.args.posonlyargs
        )
        and len(node.args.args) == int(method)
        and not any(a.annotation for a in node.args.args),
        "Executable test header or fixture",
    )


def added_test(path, left, right):
    """Only an extension of an existing import and one ordinary test are admitted."""
    new = []

    def compare(a, b, cls=None):
        names = audit(a.body)
        final = audit(b.body)
        check(
            not (names.wildcard or final.wildcard)
            and all(v == 1 for v in final.counts.values())
            and all(v == 1 for v in names.counts.values()),
            "Ambiguous registration binding",
        )
        for n in b.body:
            if isinstance(n, ast.FunctionDef) and n.name not in names.counts:
                check(n.name.startswith("test_"), "Helper, setup or discovery edit")
                test_header(n, cls is not None)
                new.append((b, cls, n))

    old, new_tree = left[path], right[path]
    compare(old, new_tree)
    prior = {n.name: n for n in old.body if isinstance(n, ast.ClassDef)}
    for n in new_tree.body:
        if isinstance(n, ast.ClassDef):
            check(
                n.name in prior and not (n.decorator_list or n.keywords or n.type_params),
                "New class or metaclass effects",
            )
            compare(prior[n.name], n, n.name)
    container, owner, test = one(new)
    names = {test.name}
    old_imports = [n for n in old.body if isinstance(n, ast.ImportFrom)]
    imports = [n for n in new_tree.body if isinstance(n, ast.ImportFrom)]
    check(len(old_imports) == len(imports), "New import provider")
    statements = ()
    extra = None
    for a, b in zip(old_imports, imports, strict=True):
        if ast.dump(a) == ast.dump(b):
            continue
        check(
            not statements
            and a.module == b.module
            and a.level == b.level == 0
            and len(a.names) + 1 == len(b.names)
            and not b.names[-1].asname
            and all(ast.dump(x) == ast.dump(y) for x, y in zip(a.names, b.names[:-1], strict=True)),
            "Changed import source, order or aliases",
        )
        extra = b.names[-1].name
        check(
            extra != "*" and extra not in names and not extra.startswith("_"),
            "Wildcard or ambiguous new binding",
        )
        names.add(extra)
        statements = (a, b)
    # Only these nodes are masked. Restore the local tree for further analysis.
    previous = container.body
    try:
        container.body = [n for n in previous if n is not test]
        if statements:
            removed = statements[1].names.pop()
        check(ast.dump(old) == ast.dump(new_tree), "Independent change to initialization or tests")
    finally:
        container.body = previous
        if statements:
            statements[1].names.append(removed)
    for file, tree in left.items():
        names = {test.name} if file != path or not extra else {test.name, extra}
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                check(node.id not in names, "Existing test or helper consumes the new binding")
            if isinstance(node, ast.Attribute):
                check(node.attr not in names, "Existing attribute path to the new definition")
            if isinstance(node, ast.alias):
                check(not ({node.name, node.asname} & names), "Conflicting imported name")
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                check(
                    not node.name.startswith(("pytest_", "setup_", "teardown_"))
                    and node.name not in {"setUpModule", "tearDownModule", "load_tests"},
                    "Unresolved test hook",
                )
    return Addition(path, owner, test, extra, statements)


def passive(node):
    """Literals and elementary assertions cannot modify collection or global state."""
    test_header(node, bool(node.args.args))
    for stmt in body(node):
        if isinstance(stmt, ast.Pass):
            continue
        if isinstance(stmt, ast.Assert) and not stmt.msg and isinstance(stmt.test, ast.Constant):
            continue
        check(
            node.args.args
            and isinstance(stmt, ast.Expr)
            and isinstance(stmt.value, ast.Call)
            and isinstance(stmt.value.func, ast.Attribute)
            and dotted(stmt.value.func.value) == node.args.args[0].arg
            and stmt.value.func.attr in {"assertEqual", "assertTrue", "assertFalse", "assertIs"}
            and not stmt.value.keywords
            and all(isinstance(a, ast.Constant) for a in stmt.value.args),
            "Additional invocation in test",
        )


def standalone(projection, left, right):
    p = one(projection.edits)
    check(
        all(k == p or (k.endswith("/__init__.py") and not body(t)) for k, t in right.items()),
        "Independent package or setup dependencies",
    )
    edit = added_test(p, left, right)
    check(
        not edit.imported or (edit.imports[0].module == "functools" and edit.imported == "wraps"),
        "Unproved additional import",
    )
    facts = {}
    for side, tree in enumerate((left[p], right[p])):
        defs = {}
        imported = False
        for n in body(tree):
            if isinstance(n, ast.Import) and ast.unparse(n) == "import unittest":
                imported = True
            elif isinstance(n, ast.ImportFrom):
                check(
                    n.module == "functools"
                    and not n.level
                    and all(a.name in {"partial", "wraps"} and not a.asname for a in n.names),
                    "Unproved test import",
                )
            elif isinstance(n, ast.ClassDef):
                check(
                    imported and [dotted(b) for b in n.bases] == ["unittest.TestCase"],
                    "Nonstandard test superclass",
                )
                for fn in body(n):
                    check(
                        isinstance(fn, ast.FunctionDef) and fn.name.startswith("test_"),
                        "Class body, setup or helper execution",
                    )
                    test_header(fn, True)
                    passive(fn)
                    defs[f"{p}::{n.name}.{fn.name}"] = [site(p, n), site(p, fn)]
            else:
                check(
                    isinstance(n, ast.FunctionDef) and n.name.startswith("test_"),
                    "Executable module initialization",
                )
                test_header(n, False)
                passive(n)
                defs[f"{p}::{n.name}"] = [site(p, n)]
        facts[side] = defs
    for sid in projection.rows:
        if sid not in facts[0] or sid not in facts[1]:
            continue
        projection.propose(
            sid,
            "A fresh test binds an unused name without changing setup.",
            *(dict(sites=facts[i][sid] + edit.registration(i)) for i in (0, 1)),
        )


def registrations(projection, left, right):
    """Report newly visible global registration sites. Never establish execution or removal."""
    paths = [p for p in projection.edits if "addLevelName" in projection.pair.head.files[p]]
    path = one(paths)
    observations = {}
    for key, trees in (("before", left), ("after", right)):
        tree = trees[path]
        sites = [
            site(path, node)
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and dotted(node.func) == "logging.addLevelName"
        ]
        if sites:
            check(
                audit(tree.body).counts["logging"] == 1
                and any(
                    isinstance(n, ast.Import) and ast.unparse(n) == "import logging"
                    for n in tree.body
                ),
                "Unresolved logging import",
            )
        observations[key] = dict(sites=[site(path, tree.body[0]), *sites], registrations=sites)
    check(
        not observations["before"]["registrations"] and observations["after"]["registrations"],
        "No distinct logging registration sites",
    )
    for row in projection.rows.values():
        row.update(
            **observations, reason="Added logging level registrations can affect shared state."
        )

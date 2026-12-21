"""Closed, revision-local initialization and public call binding checks."""

import ast
import tomllib
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit, dotted
from scripts import guarded_typing as guards
from scripts import initialization_impact as setup
from scripts.postponed_imports import Unsupported, plain, require, span

STANDARD = {
    guards.FUTURE,
    setup.IMPORT,
    "import math",
    "import sys",
    "import re",
    "import datetime as dt",
    "import collections.abc",
    "import typing",
    "from typing import Any",
    "from enum import Enum",
    "from functools import total_ordering",
}
BUILTINS = {
    "str",
    "float",
    "int",
    "isinstance",
    "abs",
    "AttributeError",
    "KeyError",
    "ValueError",
    "TypeError",
}


def generated(metadata, folder):
    """A missing ordinary sibling is never silently treated as passive."""
    config = tomllib.loads(metadata.get("pyproject.toml", ""))
    for key in ("tool", "hatch", "build", "hooks", "vcs"):
        require(isinstance(config, dict))
        config = config.get(key)
    require(config == {"version-file": folder + "/_version.py"})
    return config["version-file"]


def body(fn):
    require(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal, ast.NamedExpr))
            for n in ast.walk(fn)
        )
    )
    return [s for s in fn.body if not plain(s)]


def names(fn):
    a = fn.args
    require(not (a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg or fn.type_params))
    return [arg.arg for arg in a.args]


def code(stmts):
    return [ast.unparse(s) for s in stmts]


def powers(expr):
    """The only eager comprehension here builds small integer powers from constants."""
    if not isinstance(expr, ast.ListComp) or len(expr.generators) != 1:
        return False
    g = expr.generators[0]
    return (
        not g.ifs
        and not g.is_async
        and isinstance(g.target, ast.Name)
        and isinstance(g.iter, ast.Tuple)
        and len(g.iter.elts) <= 32
        and all(
            isinstance(n, ast.Constant) and type(n.value) is int and 0 <= n.value <= 128
            for n in g.iter.elts
        )
        and isinstance(expr.elt, ast.BinOp)
        and isinstance(expr.elt.op, ast.Pow)
        and dotted(expr.elt.right) == g.target.id
        and ast.unparse(expr.elt.left) == "10"
    )


def children(trees, folder):
    """Bind each eager sibling import to a definition in an acyclic package."""
    functions = {
        p: {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
        for p, tree in trees.items()
    }
    links = {}
    providers = set()
    for path, tree in trees.items():
        scope = audit(tree.body)
        require(not scope.wildcard and not BUILTINS.intersection(scope.counts))
        require(all(v == 1 or k == "TypeAlias" for k, v in scope.counts.items()))
        local = links[path] = {}
        if any(isinstance(n, ast.ImportFrom) and n.module == "threading" for n in tree.body):
            setup.provider(tree)
            providers.add(path)
            continue
        setup.safe_reads(tree)
        require(not scope.blocked)
        imports = set()
        for n in tree.body:
            if plain(n):
                continue
            if isinstance(n, ast.FunctionDef):
                guards.simple(n)
                require(
                    guards.FUTURE in imports
                    or (
                        n.returns is None
                        and not any(
                            isinstance(a, ast.arg) and a.annotation for a in ast.walk(n.args)
                        )
                    )
                )
                continue
            text = ast.unparse(n)
            if text in STANDARD or text == setup.FALSE:
                imports.add(text)
            elif isinstance(n, ast.ImportFrom):
                require(n.level == 1 and n.module and "." not in n.module)
                dep = folder + "/" + n.module + ".py"
                require(dep in trees)
                for a in n.names:
                    require(a.name in functions[dep])
                    local[a.asname or a.name] = (dep, functions[dep][a.name], n)
            elif isinstance(n, ast.If):
                require(
                    imports & {setup.IMPORT, setup.FALSE}
                    and dotted(n.test) == setup.FLAG
                    and not n.orelse
                )
            elif isinstance(n, ast.ClassDef):
                require(
                    {"from enum import Enum", "from functools import total_ordering", guards.FUTURE}
                    <= imports
                )
                require(
                    n.name == "Unit"
                    and code(n.bases) == ["Enum"]
                    and code(n.decorator_list) == ["total_ordering"]
                    and not n.keywords
                    and not n.type_params
                )
                units = "MICROSECONDS MILLISECONDS SECONDS MINUTES HOURS DAYS MONTHS YEARS".split()
                require(code(n.body[:-1]) == [f"{name} = {i}" for i, name in enumerate(units)])
                method = n.body[-1]
                require(isinstance(method, ast.FunctionDef) and method.name == "__lt__")
                guards.simple(method)
            else:
                require(isinstance(n, (ast.Assign, ast.AnnAssign)))
                if isinstance(n, ast.AnnAssign):
                    require(guards.FUTURE in imports and isinstance(n.target, ast.Name))
                else:
                    require(len(n.targets) == 1 and isinstance(n.targets[0], ast.Name))
                require(n.value is not None)
                if setup.literal(n.value) or powers(n.value):
                    continue
                require(isinstance(n.value, ast.Tuple))
                for expr in n.value.elts:
                    require(
                        isinstance(expr, ast.Call)
                        and dotted(expr.func) in local
                        and len(expr.args) == 2
                        and not expr.keywords
                        and all(isinstance(x, ast.Constant) for x in expr.args)
                    )
                    _, ctor, _ = local[dotted(expr.func)]
                    require(
                        names(ctor) == ["singular", "plural"]
                        and code(body(ctor)) == ["return (singular, plural)"]
                    )
    done = set()

    def visit(p, active):
        require(p not in active)
        if p not in done:
            for dep, _, _ in links[p].values():
                visit(dep, active | {p})
            done.add(p)

    for p in trees:
        visit(p, set())
    return functions, links, providers


def package(snapshot, metadata):
    files = snapshot.files
    roots = [p for p in files if p.endswith("/__init__.py") and files[p].strip()]
    require(len(roots) == 1)
    init = roots[0]
    folder = init.rsplit("/", 1)[0]
    root = folder.removeprefix("src/")
    require(root.isidentifier() and root not in setup.STDLIB)
    trees = {}
    for p, text in sorted(files.items()):
        require(not set(PurePosixPath(p.removesuffix(".py")).parts) & setup.STDLIB)
        if p == init:
            continue
        if p.startswith(folder + "/"):
            require("/" not in p[len(folder) + 1 :])
            trees[p] = ast.parse(text)
        else:
            require(is_test_file(p) or (p == "tests/__init__.py" and not text.strip()))
    functions, links, providers = children(trees, folder)
    exports = {}
    tree = ast.parse(files[init])
    guards.unique(tree)
    version = None
    for n in tree.body:
        if plain(n) or ast.unparse(n) == guards.FUTURE:
            continue
        if isinstance(n, ast.Assign):
            require(
                len(n.targets) == 1 and dotted(n.targets[0]) == "__all__" and setup.literal(n.value)
            )
            continue
        if ast.unparse(n) == "from ._version import __version__":
            version = generated(metadata, folder)
            require(version not in files)
            continue
        require(isinstance(n, ast.ImportFrom) and n.module)
        if n.level == 1:
            child = n.module
        else:
            require(n.level == 0 and n.module.startswith(root + "."))
            child = n.module[len(root) + 1 :]
        path = folder + "/" + child + ".py"
        require(path in trees and "." not in child)
        for a in n.names:
            public = a.asname or a.name
            require(
                not public.startswith("_")
                and a.name in functions[path]
                and folder + "/" + public + ".py" not in trees
            )
            exports[public] = (path, functions[path][a.name], n, span(a))
    return dict(
        root=root,
        init=init,
        exports=exports,
        trees=trees,
        links=links,
        providers=providers,
        generated=version,
    )


def client(tree, root):
    """One package or named import. Recognize clock setup only with its genuine bindings."""
    guards.unique(tree)
    aliases = {}
    tests = {}
    for n in tree.body:
        if plain(n) or isinstance(n, ast.ImportFrom) and ast.unparse(n) == guards.FUTURE:
            continue
        if isinstance(n, ast.Import) and len(n.names) == 1 and n.names[0].name == root:
            aliases[n.names[0].asname or root] = (None, n)
        elif isinstance(n, ast.ImportFrom) and not n.level and n.module == root:
            for a in n.names:
                aliases[a.asname or a.name] = (a.name, n)
        elif isinstance(n, ast.FunctionDef) and not n.decorator_list:
            require(
                n.name.startswith("test_")
                and not (n.args.defaults or n.args.kw_defaults or n.type_params)
            )
            require(
                not n.returns
                and not any(isinstance(a, ast.arg) and a.annotation for a in ast.walk(n.args))
            )
            tests[n.name] = n
        else:
            local, source, tests = setup.test_scope(tree, root, True)
            imports = {
                ast.unparse(stmt)
                for stmt in tree.body
                if isinstance(stmt, (ast.Import, ast.ImportFrom))
            }
            require(len(source.names) == 1 and local not in {"dt", "freeze_time", "pytest"})
            for stmt in tree.body:
                if isinstance(stmt, ast.With):
                    require(
                        {"import datetime as dt", "from freezegun import freeze_time"} <= imports
                    )
                    require(len(stmt.body) == 1 and not stmt.items[0].optional_vars)
                    require(
                        ast.unparse(stmt.body[0]) == "NOW = dt.datetime.now(tz=dt.timezone.utc)"
                    )
                    call = stmt.items[0].context_expr
                    require(
                        len(call.args) == 1
                        and isinstance(call.args[0], ast.Constant)
                        and not call.keywords
                    )
            for f in tests.values():
                for dec in f.decorator_list:
                    require(all(setup.literal(v) for v in dec.args) and not dec.keywords)
                    expected = (
                        "import pytest"
                        if dotted(dec.func) == "pytest.mark.parametrize"
                        else "from freezegun import freeze_time"
                    )
                    require(expected in imports)
            return {local: (None, source)}, tests
    return aliases, tests


def integer(n):
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult):
        value = integer(n.left) * integer(n.right)
    else:
        require(isinstance(n, ast.Constant) and type(n.value) is int)
        value = n.value
    require(0 <= value <= 2**45)
    return value


def entry(fn, aliases, context):
    """Only the first straight-line call, before any skip, mutation or opaque setup."""
    require(not names(fn) and not fn.decorator_list)
    scope = audit(fn.body, local=True)
    require(not scope.wildcard and not scope.blocked and not scope.counts.keys() & aliases.keys())
    statements = body(fn)
    require(statements)
    first = statements[0]
    binding = None
    if isinstance(first, ast.Assign):
        require(
            len(first.targets) == 1
            and isinstance(first.targets[0], ast.Name)
            and len(statements) > 1
        )
        binding = first
        first = statements[1]
    if isinstance(first, ast.Assert):
        call = first.test.left if isinstance(first.test, ast.Compare) else first.test
    elif isinstance(first, (ast.Expr, ast.Return)):
        call = first.value
    else:
        raise Unsupported
    require(isinstance(call, ast.Call) and len(call.args) == 1 and not call.keywords)
    arg = call.args[0]
    if binding:
        require(
            isinstance(arg, ast.Name)
            and arg.id == binding.targets[0].id
            and scope.counts[arg.id] == 1
        )
        arg = binding.value
    spelling = dotted(call.func)
    require(spelling)
    local, _, member = spelling.partition(".")
    require(local in aliases)
    named, source = aliases[local]
    require(bool(named) != bool(member))
    public = named or member
    require(public in context["exports"])
    path, callee, export, alias = context["exports"][public]
    return (
        path,
        callee,
        dict(
            test=span(fn),
            binding=span(source),
            public=public,
            export=span(export),
            alias=alias,
            spelling=spelling,
            call=span(call),
            input=span(arg),
            value=integer(arg),
            definition=span(callee),
            generated=context["generated"],
            initializer=context["init"],
        ),
    )

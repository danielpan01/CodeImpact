"""Shared syntax bounds for one conditional, source-only file loader."""

import ast
from hashlib import sha256
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from scripts.argument_syntax import body, guard, match, one
from scripts.atlas_core import Revision, name, span
from scripts.horizon_driver_scope import runner_tree
from scripts.lifecycle_ir import valid_name

RESERVED = {"__file__", "importlib", "Path", "RuntimeError", "str"}
DYNAMIC = {
    "__import__",
    "eval",
    "exec",
    "globals",
    "locals",
    "vars",
    "setattr",
    "delattr",
    "sys",
    "runpy",
    "importlib",
    "pathlib",
    "SourceFileLoader",
    "spec_from_file_location",
    "module_from_spec",
    "exec_module",
    "load_module",
    "import_module",
}


def identifier(value):
    guard(valid_name(value) and value.isascii() and not value.startswith("__"))
    return value


def definition(fn, count):
    guard(isinstance(fn, ast.FunctionDef) and not fn.decorator_list and not fn.type_params)
    identifier(fn.name)
    args = fn.args
    guard(not (args.vararg or args.kwarg or args.posonlyargs or args.kwonlyargs or args.defaults))
    guard(len(args.args) == count)
    for annotation in (fn.returns, *(arg.annotation for arg in args.args)):
        guard(annotation is None or isinstance(annotation, ast.Name))
    for node in ast.walk(fn):
        guard(not isinstance(node, (ast.Global, ast.Nonlocal, ast.Yield, ast.YieldFrom, ast.Await)))
    if count:
        return identifier(args.args[0].arg)


def _client(tree):
    rows = body(tree)
    # Only these unaliased imports may supply the path and spec operations.
    guard(match(rows[:2], "import importlib.util\nfrom pathlib import Path"))
    seen = RESERVED.copy()
    helpers, tests = {}, {}
    for node in rows[2:]:
        if isinstance(node, ast.ImportFrom):
            guard(not helpers and not tests and node.module and not node.level)
            guard(node.module.split(".")[0] not in DYNAMIC)
            for alias in node.names:
                guard(not alias.asname and identifier(alias.name) not in seen)
                seen.add(alias.name)
            continue
        guard(isinstance(node, ast.FunctionDef) and node.name not in seen)
        seen.add(node.name)
        if node.name.startswith("test_"):
            definition(node, 0)
            tests[node.name] = node
        else:
            definition(node, 1)
            helpers[node.name] = node
    guard(len(helpers) == 2 and tests)
    protected = seen | DYNAMIC
    for test in tests.values():
        statements = body(test)
        for i, node in enumerate(statements):
            if isinstance(node, (ast.Assign, ast.AnnAssign)):
                target = node.target if isinstance(node, ast.AnnAssign) else one(node.targets)
                guard(name(target) not in seen and node.value is not None)
                if isinstance(node, ast.AnnAssign):
                    guard(isinstance(node.annotation, ast.Name) and node.simple)
            else:
                guard(isinstance(node, ast.Assert if i else ast.Expr))
            if i:
                # A later local write can make an earlier lookup unbound. Never
                # ignore a second use of either helper or an alternate loader.
                for n in ast.walk(node):
                    guard(not isinstance(n, (ast.NamedExpr, ast.Lambda)))
                    if isinstance(n, ast.Name):
                        guard(n.id not in protected)
                    if isinstance(n, ast.Attribute):
                        guard(n.attr not in DYNAMIC and not n.attr.startswith("__"))
    return helpers, tests


def _imports(tree, client, roots):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            guard(not (node.level and client))
            modules = [] if node.level else [node.module]
        else:
            if not client and isinstance(node, (ast.Name, ast.Attribute)):
                guard((node.id if isinstance(node, ast.Name) else node.attr) not in DYNAMIC)
            continue
        for module in modules:
            root = module.split(".")[0]
            guard(root not in roots and (client or root not in DYNAMIC))


def scope(snapshot, issues):
    """Limit the exception to one isolated folder of dotted sibling files."""
    guard(issues and all(i["kind"] == "noncanonical" for i in issues))
    paths = sorted(one(i["paths"]) for i in issues)
    folder = one({PurePosixPath(p).parent for p in paths})
    identifier(folder.name)
    endings = set()
    for path in paths:
        stem, suffix, extension = PurePosixPath(path).name.split(".")
        identifier(stem)
        endings.add(identifier(suffix))
        guard(extension == "py" and not is_test_file(path))
    guard(len(endings) == 1)
    rev = Revision(snapshot, {}, None)
    client = one(p for p in rev.files if is_test_file(p))
    guard(PurePosixPath(client).parent == folder.parent)
    helpers, tests = _client(runner_tree(rev, client))
    return rev, client, helpers, tests, paths


def isolate(rev, client, paths, alias):
    """Block ordinary module competitors, library shadowing and other load routes."""
    reserved = {"importlib", "pathlib", "sys", "runpy"}
    guard(identifier(alias) not in reserved)
    parts = PurePosixPath(paths[0].removeprefix("src/")).parent.parts
    guard(parts)
    root = identifier(parts[0])
    blocked = {root, parts[-1], alias}
    for path in sorted(rev.files):
        components = path.removeprefix("src/").removesuffix(".py").split("/")
        guard(set(components).isdisjoint(reserved | {alias}) and components[-1] != "conftest")
        if path != client and path not in paths:
            guard(components[0] not in blocked)
        tree = rev.tree(path)
        _imports(tree, path == client, blocked)
        if path in paths:
            guard(all(not isinstance(n, ast.ImportFrom) for n in ast.walk(tree)))


def fixture(rev, path, entry):
    rows = body(runner_tree(rev, path))
    *imports, fn = rows
    for node in imports:
        guard(isinstance(node, ast.Import))
        for alias in node.names:
            guard((alias.asname or alias.name.split(".")[0]) != entry)
    definition(fn, 0)
    guard(fn.name == entry and entry not in DYNAMIC and fn.returns is None)
    return dict(
        entry=path + "::" + entry,
        definition=span(fn),
        sha256=sha256(rev.files[path].encode()).hexdigest(),
    )


def assignment(node):
    guard(isinstance(node, ast.Assign))
    return identifier(name(one(node.targets)))


def literal(node):
    guard(isinstance(node, ast.Constant) and type(node.value) is str)
    return node.value


def direct(node, count):
    guard(isinstance(node, ast.Call) and len(node.args) == count and not node.keywords)
    return node.func


def failure(node):
    """Optional guard may only raise on the missing-spec or missing-loader branch."""
    guard(isinstance(node, ast.If) and not node.orelse)
    error = one(node.body)
    guard(isinstance(error, ast.Raise) and error.cause is None)
    guard(name(direct(error.exc, 1)) == "RuntimeError")
    for n in ast.walk(error.exc.args[0]):
        guard(isinstance(n, (ast.Constant, ast.JoinedStr, ast.FormattedValue, ast.Name, ast.Load)))


def invocation(rows):
    if len(rows) == 1:
        guard(isinstance(rows[0], ast.Return))
    else:
        assign, end = rows
        var = assignment(assign)
        guard(isinstance(end, ast.Return))
        method = direct(end.value, 0)
        guard(isinstance(method, ast.Attribute) and name(method.value) == var)
        guard(identifier(method.attr) not in DYNAMIC)
    return rows[0].value

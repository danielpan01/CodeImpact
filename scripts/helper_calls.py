"""Bind the first eager public call without executing test setup or target code."""

import ast
import math
from pathlib import PurePosixPath

from codeimpact.analyzer import Index
from codeimpact.cached_registration import ordinary_args
from codeimpact.call_arguments import Query
from codeimpact.partial_bindings import audit, dotted
from scripts import batch_paths
from scripts import package_exports as exports
from scripts.package_registry_source import Unknown, assigned, body, call, only, site
from scripts.package_registry_source import require as check

MAX_TESTS = 64
DECLINE = (*exports.DECLINE, Unknown, LookupError, AttributeError, TypeError)
STANDARD = {"os", "shutil", "pytest", "tqdm", "pathlib", "random"}
RESERVED = {*STANDARD, "__file__", "ImportError", "ValueError"}
OPTIONAL = """
try:
    from tqdm import tqdm
    FLAG = True
except ImportError:
    FLAG = False
"""


def provider(rev, path):
    """An optional progress reporter binds two fixed names in a known block.

    Validate both outcomes before asking the existing resolver to evaluate
    the remaining declarations. Keep the original syntax, scopes and spans.
    """
    tree = rev.tree(path)
    tries = [s for s in tree.body if isinstance(s, ast.Try)]
    if tries:
        optional = only(tries)
        flag = batch_paths.shape([optional], OPTIONAL)["FLAG"]
        check(flag not in RESERVED and not flag.startswith("__"))
        rest = [n for n in tree.body if n is not optional]
        scope = audit(rest)
        check(not scope.wildcard)
        check(not ({"tqdm", flag, "ImportError"} & (scope.counts.keys() | scope.blocked)))
        rev.filters[path] = exports.exports(ast.Module(body=rest, type_ignores=[]))
        return site(path, optional)
    return None


def client(rev, path):
    tree = rev.tree(path)
    # No eager module setup, fixtures or collection hooks in this slice.
    for node in body(tree):
        if isinstance(node, ast.FunctionDef):
            check(
                not node.name.startswith(("pytest_", "setup", "teardown"))
                and ordinary_args(node, len(node.args.args))
                and not node.decorator_list
            )
        else:
            check(isinstance(node, (ast.Import, ast.ImportFrom)))
    for ancestor in PurePosixPath(path).parents:
        init = str(ancestor / "__init__.py")
        if init in rev.files:
            check(not body(rev.tree(init)))
    scope = rev.scopes[path]
    check(not scope.wildcard and not RESERVED & scope.blocked)
    check(not {"__file__", "ValueError"} & scope.counts.keys())
    standard = {
        a.name for n in tree.body if isinstance(n, ast.Import) for a in n.names if a.asname is None
    }
    check(all(scope.counts[s] == 1 and s in standard for s in STANDARD & scope.counts.keys()))
    return tree, standard


def relative(value):
    check(type(value) is str and 0 < len(value) <= 255)
    path = PurePosixPath(value)
    check(not path.is_absolute() and str(path) == value and path.parts and ".." not in path.parts)
    check(not set(value) & set("\\\0:"))
    return path


def location(stmt, path):
    key, expr = assigned(stmt)
    check(dotted(call(expr, 2)) == "os.path.join")
    root, leaf = expr.args
    check(dotted(call(root, 1)) == "os.path.dirname" and dotted(root.args[0]) == "__file__")
    check(isinstance(leaf, ast.Constant))
    return key, str(PurePosixPath(path).parent / relative(leaf.value))


def literal(value):
    if type(value) is tuple:
        return len(value) <= 12 and all(literal(item) for item in value)
    if type(value) is float:
        return math.isfinite(value)
    return type(value) in (bool, int, str, type(None))


def imports(rev, path, source, links):
    """A side import might mutate the fixture before the test starts."""
    sites = {tuple(link) for link in links}
    check(source.count("/") == 1)
    for current in {link[0] for link in links} - {source}:
        check(current == path or current.endswith("/__init__.py"))
        for node in rev.tree(current).body:
            if isinstance(node, ast.Import):
                if current == path and all(a.name in STANDARD and not a.asname for a in node.names):
                    continue
                check(len(node.names) == 1)
            elif not isinstance(node, ast.ImportFrom):
                continue
            check(tuple(site(current, node)) in sites)
            # Explicit sibling imports must not trigger loading another module.
            if isinstance(node, ast.ImportFrom):
                check(
                    all(
                        a.name == "*"
                        or not any(
                            q.endswith("/" + a.name + ".py")
                            or q.endswith("/" + a.name + "/__init__.py")
                            for q in rev.files
                        )
                        for a in node.names
                    )
                )


def arguments(definition, symbol, node, env):
    q = Query(Index(), set())
    check(not definition.args.vararg and not definition.args.kwarg)
    values = [*node.args, *(k.value for k in node.keywords)]
    check(
        len(values) <= 12
        and all(q.immutable(v) or isinstance(v, ast.Name) and v.id in env for v in values)
    )
    keys = {k.arg: q.value(k.value, env, symbol) for k in node.keywords}
    check(None not in keys and len(keys) == len(node.keywords))
    bound = q.bind(symbol, definition, [q.value(a, env, symbol) for a in node.args], keys)
    check(all(q.known(v) and literal(v) for v in bound.values()))
    return bound


def invocation(rev, tree, standard, path, fn):
    check(ordinary_args(fn, 0))
    scope = audit(fn.body, local=True)
    check(not RESERVED & (scope.counts.keys() | scope.blocked))
    check(not any(isinstance(x, (ast.Yield, ast.YieldFrom)) for x in ast.walk(fn)))
    env = {}
    prelude = []
    cleanup = None
    statements = body(fn)
    for stmt in statements:
        if not isinstance(stmt, ast.Assign):
            break
        check("os" in standard and len(env) < 2)
        key, value = location(stmt, path)
        check(key not in env and scope.counts[key] == 1 and key not in scope.blocked)
        env[key] = value
        prelude.append(site(path, stmt))
    stmt = statements[len(env)]
    if (
        isinstance(stmt, ast.Expr)
        and isinstance(stmt.value, ast.Call)
        and dotted(stmt.value.func) == "shutil.rmtree"
    ):
        check("shutil" in standard)
        slot = batch_paths.shape([stmt], "shutil.rmtree(OUTPUT, ignore_errors=True)")["OUTPUT"]
        cleanup = env[slot]
        prelude.append(site(path, stmt))
        stmt = statements[len(env) + 1]
    caught = None
    if isinstance(stmt, ast.With):
        check("pytest" in standard)
        item = only(stmt.items)
        check(not item.optional_vars and dotted(call(item.context_expr, 1)) == "pytest.raises")
        check(dotted(item.context_expr.args[0]) == "ValueError")
        caught = site(path, item.context_expr)
        stmt = only(stmt.body)
    check(isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call))
    invoke = stmt.value
    target, links = rev.lookup(path, tree, fn, invoke)
    source, name = target.split("::")
    imports(rev, path, source, links)
    callee = batch_paths.lookup(rev.tree(source), name)
    args = arguments(callee, target, invoke, env)
    if env:
        root, out = map(relative, list(args.values())[:2])
        check(str(root) in env.values() and str(out) in env.values() and root != out)
        check(root not in out.parents and out not in root.parents)
        check(cleanup is None or cleanup == str(out))
    return dict(
        target=target,
        call=site(path, invoke),
        bindings=links,
        args=args,
        setup=prelude,
        cleanup=cleanup,
        raises=caught,
    )


def bindings(snapshot, target, ids):
    files = snapshot.files
    if not (
        0 < len(ids) <= MAX_TESTS
        and len(files) <= exports.MAX_FILES
        and sum(map(len, files.values())) <= exports.MAX_TEXT
    ):
        return {}
    result = {}
    try:
        rev = exports.Revision(snapshot)
        check(not STANDARD & {k.split(".")[0] for k in rev.modules})
        check(not any(PurePosixPath(p).name == "conftest.py" for p in files))
        check(
            not rev.written
            & {
                "__code__",
                "__defaults__",
                "__kwdefaults__",
                "path",
                "join",
                "dirname",
                "rmtree",
                "raises",
            }
        )
        optional = provider(rev, target.split("::")[0])
        for path in sorted({sid.partition("::")[0] for sid in ids}):
            try:
                tree, standard = client(rev, path)
            except DECLINE:
                continue
            for name, fn in exports.declarations(tree):
                sid = path + "::" + name
                if sid in ids:
                    try:
                        result[sid] = invocation(rev, tree, standard, path, fn) | dict(
                            optional=optional
                        )
                    except DECLINE:
                        continue
    except DECLINE:
        return {}
    return result

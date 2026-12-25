"""A reusable single-guard fast exit in front of a changed return expression."""

import ast

from codeimpact.analyzer import Index
from codeimpact.call_arguments import Query
from codeimpact.discovery import is_test_file
from scripts import package_exports as exports
from scripts.argument_syntax import (
    DECLINE,
    body,
    clean,
    entry,
    function,
    guard,
    hop,
    revision,
    site,
)


def value(n, env, depth=0):
    guard(depth <= 8)

    def child(node):
        return value(node, env, depth + 1)

    if isinstance(n, ast.Constant):
        guard(type(n.value) in (int, str, bool) or n.value is None)
        if isinstance(n.value, str):
            guard(len(n.value) <= 256)
        return n.value
    if isinstance(n, ast.Name):
        return env[n.id]
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
        return not child(n.operand)
    if isinstance(n, ast.BoolOp):
        guard(len(n.values) <= 4)
        for item in n.values:
            result = child(item)
            if bool(result) == isinstance(n.op, ast.Or):
                break
        return result
    if isinstance(n, ast.Compare) and len(n.ops) == 1:
        a, b = child(n.left), child(n.comparators[0])
        guard(isinstance(n.ops[0], (ast.Eq, ast.NotEq)))
        return (a == b) == isinstance(n.ops[0], ast.Eq)
    guard(
        isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and not n.keywords
        and len(n.args) == 1
    )
    text, pattern = child(n.func.value), child(n.args[0])
    guard(type(text) is str and type(pattern) is str and n.func.attr in {"startswith", "endswith"})
    return text.startswith(pattern) if n.func.attr == "startswith" else text.endswith(pattern)


def bind(fn, call, local):
    args = fn.args
    guard(not (args.vararg or args.kwarg or args.kwonlyargs or args.posonlyargs or fn.returns))
    guard(
        all(not p.annotation for p in args.args)
        and all(isinstance(d, ast.Constant) for d in args.defaults)
    )
    kw = {k.arg: value(k.value, local) for k in call.keywords}
    guard(None not in kw and len(kw) == len(call.keywords))
    env = Query(Index(), set()).bind(fn.name, fn, [value(n, local) for n in call.args], kw)
    guard(0 < len(env) <= 6 and all(type(x) in (int, bool, str) or x is None for x in env.values()))
    guard(any(type(x) is str for x in env.values()))
    return env


def candidate(rev, path, target):
    tree = rev.tree(path)
    imp, *tests = body(tree)
    guard(
        isinstance(imp, ast.ImportFrom)
        and not imp.level
        and len(imp.names) == 1
        and imp.names[0].name == "*"
    )
    guard(
        all(
            isinstance(n, ast.FunctionDef)
            and not n.decorator_list
            and not ast.unparse(n.args)
            and not n.returns
            for n in tests
        )
    )
    for test in tests:
        try:
            guard(test.name.startswith("test_") and rev.scopes[path].counts[test.name] == 1)
            first = body(test)[0]
            guard(isinstance(first, (ast.Assert, ast.Expr)))
            invoke = first.test if isinstance(first, ast.Assert) else first.value
            if isinstance(invoke, ast.Compare):
                invoke = invoke.left
            guard(isinstance(invoke, ast.Call) and isinstance(invoke.func, ast.Name))
            name = invoke.func.id
            clean(test, {name})
            guard(not rev.scopes[path].counts[name])
            public, links = rev.binding(imp.module, name, star=True)
            source, key = public.split("::")
            guard(source == target.split("::")[0] and source != path and public != target)
            # Only explicit links, no additional modules with unknown effects.
            for file in {p for p, _, _ in links}:
                for n in body(rev.tree(file)):
                    if isinstance(n, (ast.Import, ast.ImportFrom)):
                        guard(
                            site(file, n) in links
                            and isinstance(n, ast.ImportFrom)
                            and len(n.names) == 1
                        )
            fn = function(rev.tree(source), key)
            guard(
                not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in body(rev.tree(source)))
            )
            branch, tail = body(fn)
            guard(
                isinstance(branch, ast.If)
                and not branch.orelse
                and len(branch.body) == 1
                and isinstance(branch.body[0], ast.Return)
            )
            guard(isinstance(tail, ast.Return) and isinstance(tail.value, ast.Call))
            helper = tail.value.func.id
            clean(fn, {helper})
            guard(helper not in {a.arg for a in fn.args.args})
            guard(rev.binding(exports.module_name(source), helper)[0] == target)
            inner = function(rev.tree(source), helper)
            guard(len(body(inner)) == 1 and isinstance(body(inner)[0], ast.Return))
            env = bind(fn, invoke, {})
            decision = value(branch.test, env)
            facts = dict(
                input=env,
                bindings=[site(path, imp), *links],
                decision=bool(decision),
                condition=site(source, branch.test),
                guard=site(source, body(inner)[0]),
            )
            if decision:
                guard(
                    branch.body[0].value is None or isinstance(branch.body[0].value, ast.Constant)
                )
                row = dict(reach=False, **facts)
            else:
                bound = bind(inner, tail.value, env)
                row = entry(
                    [hop(path, test, invoke), hop(source, fn, tail.value)],
                    target,
                    arguments=bound,
                    **facts,
                )
            yield path + "::" + test.name, row
        except DECLINE:
            continue


def trace(snapshot, target):
    files = snapshot.files
    path = target.partition("::")[0]
    if (
        len(files) > 24
        or path not in files
        or "if " not in files[path]
        or not any(is_test_file(p) and "import *" in s for p, s in files.items())
    ):
        return {}
    try:
        rev = revision(snapshot)
        guard(not rev.written)
        return dict(
            item
            for p in sorted(files)
            if is_test_file(p) and "import *" in files[p]
            for item in candidate(rev, p, target)
        )
    except DECLINE:
        return {}

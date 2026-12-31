"""Verify a path receipt backwards from the load site. Never create an import alias."""

import ast

from codeimpact.real_evaluate import canonical_hash
from scripts import fixture_identity_syntax as syntax
from scripts import layout_eligibility_check
from scripts.argument_syntax import body, guard, match, one
from scripts.atlas_core import DECLINE, name, span


def _builder(fn):
    start, end = body(fn)
    guard(isinstance(end, ast.Return))
    match end.value:
        case ast.BinOp(left=ast.Name(id=local), op=ast.Div(), right=ast.Name(id=arg)):
            guard(local == syntax.assignment(start) and arg == fn.args.args[0].arg)
            guard(local != arg and "Path" not in (local, arg))
        case _:
            guard(False)
    expr = start.value
    guard(isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Div))
    guard(match([ast.Expr(value=expr.left)], "Path(__file__).parent"))
    return dict(
        helper=fn.name,
        directory=syntax.identifier(syntax.literal(expr.right)),
        root=span(expr),
        join=span(end.value),
    )


def _guard(stmt, spec):
    syntax.failure(stmt)
    match stmt.test:
        case ast.BoolOp(op=ast.Or(), values=[first, second]):
            for expr in (first, second):
                guard(isinstance(expr, ast.Compare) and isinstance(one(expr.ops), ast.Is))
                value = one(expr.comparators)
                guard(isinstance(value, ast.Constant) and value.value is None)
            guard(name(first.left) == spec and isinstance(second.left, ast.Attribute))
            guard(second.left.attr == "loader" and name(second.left.value) == spec)
        case _:
            guard(False)
    return span(stmt.test)


def _loader(fn, call):
    # The receiver used for execution must be the loader of the same spec that
    # created this object. Work back through local definitions in lexical order.
    rows = body(fn)
    guard(not call.keywords and isinstance(call.func.value, ast.Attribute))
    receiver = call.func.value
    guard(receiver.attr == "loader")
    spec = name(receiver.value)
    obj = name(one(call.args))
    execute = one(s for s in rows if isinstance(s, ast.Expr) and s.value is call)
    *prefix, create = rows[: rows.index(execute)]
    tail = rows[rows.index(execute) + 1 :]
    invoke = syntax.invocation(tail)
    method = syntax.direct(invoke, 0)
    guard(isinstance(method, ast.Attribute) and name(method.value) == obj)
    guard(syntax.assignment(create) == obj)
    make = create.value
    guard(match([ast.Expr(value=syntax.direct(make, 1))], "importlib.util.module_from_spec"))
    guard(name(make.args[0]) == spec)
    start, *condition = prefix
    guard(syntax.assignment(start) == spec)
    init = start.value
    guard(match([ast.Expr(value=syntax.direct(init, 2))], "importlib.util.spec_from_file_location"))
    label, arg = init.args
    guard(name(arg) == fn.args.args[0].arg)
    locals_ = [name(arg), *(syntax.assignment(s) for s in rows if isinstance(s, ast.Assign))]
    guard(len(locals_) == len(set(locals_)) and not {"importlib", "RuntimeError"} & set(locals_))
    return dict(
        helper=fn.name,
        name=syntax.literal(label),
        spec=span(init),
        guard=_guard(one(condition), spec) if condition else None,
        create=span(make),
        execute=span(call),
        invoke=span(invoke),
        entry=syntax.identifier(method.attr),
    )


def _rebuild(snapshot, layout):
    rev, client, helpers, tests, paths = syntax.scope(snapshot, layout["issues"])
    fn, call = one(
        (fn, node)
        for fn in helpers.values()
        for node in ast.walk(fn)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "exec_module"
    )
    loader = _loader(fn, call)
    builder = _builder(one(h for h in helpers.values() if h is not fn))
    syntax.isolate(rev, client, paths, loader["name"])
    directory, slash, _ = client.rpartition("/")
    prefix = directory + slash + builder["directory"] + "/"
    leaves = {}
    files = {}
    for path in paths:
        folder, _, leaf = path.rpartition("/")
        guard(folder + "/" == prefix and leaf not in leaves)
        leaves[leaf] = path
        files[path] = syntax.fixture(rev, path, loader["entry"])
    pending = set(files)
    requests = {}
    for test in tests.values():
        first = body(test)[0].value
        guard(name(syntax.direct(first, 1)) == fn.name)
        path_call = one(first.args)
        guard(name(syntax.direct(path_call, 1)) == builder["helper"])
        literal = one(path_call.args)
        path = leaves[syntax.literal(literal)]
        requests[client + "::" + test.name] = dict(
            path=path, call=span(first), literal=span(literal)
        )
        pending.discard(path)
    return dict(
        identity=layout["identity"],
        client=client,
        builder=builder,
        loader=loader,
        requests=dict(sorted(requests.items())),
        files=files,
        no_direct_request=sorted(pending),
    )


def _changes(revisions):
    targets = {}
    for key, rev in revisions.items():
        targets[key] = {
            sid: dict(name=rev["loader"]["name"], **rev["files"][row["path"]])
            for sid, row in rev["requests"].items()
        }
    left, right = targets["base"], targets["head"]
    return [
        dict(test=sid, base=left.get(sid), head=right.get(sid))
        for sid in sorted(left.keys() | right.keys())
        if left.get(sid) != right.get(sid)
    ]


def verify(pair, evidence):
    """A path result is evidence for a downstream review, never a graph permission."""
    try:
        guard(evidence.keys() == {"layout", "fixtures"})
        layout = evidence["layout"]
        earlier = layout_eligibility_check.verify(pair, layout)
        if earlier["status"] != "incompatible":
            guard(evidence["fixtures"] is None)
            return earlier
        try:
            actual = {s: _rebuild(getattr(pair, s), layout[s]) for s in ("base", "head")}
        except DECLINE:
            guard(evidence["fixtures"] is None)
            return earlier
        # bool and float compare equal to some integer coordinates in Python.
        supplied = evidence["fixtures"]
        guard(actual == supplied and canonical_hash(actual) == canonical_hash(supplied))
        return dict(status="path-verified", revisions=actual, changes=_changes(actual))
    except DECLINE:
        return dict(status="unverified")

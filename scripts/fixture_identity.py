"""Follow first test requests to captured files. All loader operations are syntax only."""

import ast
from pathlib import PurePosixPath

from codeimpact.analyzer import dotted
from scripts import fixture_identity_syntax as syntax
from scripts import layout_eligibility
from scripts.argument_syntax import body, guard, one
from scripts.atlas_core import DECLINE, SIDES, name, span


def _directory(fn):
    arg = syntax.definition(fn, 1)
    start, end = body(fn)
    local = syntax.assignment(start)
    guard(len({local, arg, "Path", "__file__"}) == 4)
    folder = start.value
    guard(isinstance(folder, ast.BinOp) and isinstance(folder.op, ast.Div))
    parent = folder.left
    guard(isinstance(parent, ast.Attribute) and parent.attr == "parent")
    guard(
        name(syntax.direct(parent.value, 1)) == "Path" and name(parent.value.args[0]) == "__file__"
    )
    guard(isinstance(end, ast.Return) and isinstance(end.value, ast.BinOp))
    guard(isinstance(end.value.op, ast.Div))
    guard(name(end.value.left) == local and name(end.value.right) == arg)
    return dict(
        helper=fn.name,
        directory=syntax.identifier(syntax.literal(folder.right)),
        root=span(folder),
        join=span(end.value),
    )


def _loader(fn):
    arg = syntax.definition(fn, 1)
    start, *tail = body(fn)
    spec = syntax.assignment(start)
    guard(dotted(syntax.direct(start.value, 2)) == "importlib.util.spec_from_file_location")
    label, source = start.value.args
    guard(name(source) == arg)
    check = None
    if isinstance(tail[0], ast.If):
        check = tail.pop(0)
        syntax.failure(check)
        guard(isinstance(check.test, ast.BoolOp) and isinstance(check.test.op, ast.Or))
        guard(len(check.test.values) == 2)
        for node, key in zip(check.test.values, (spec, spec + ".loader"), strict=True):
            guard(isinstance(node, ast.Compare) and isinstance(one(node.ops), ast.Is))
            right = one(node.comparators)
            guard(
                dotted(node.left) == key and isinstance(right, ast.Constant) and right.value is None
            )
    create, execute, *rest = tail
    obj = syntax.assignment(create)
    guard(len({spec, obj, arg, "importlib", "RuntimeError"}) == 5)
    guard(dotted(syntax.direct(create.value, 1)) == "importlib.util.module_from_spec")
    guard(name(create.value.args[0]) == spec)
    guard(isinstance(execute, ast.Expr))
    guard(dotted(syntax.direct(execute.value, 1)) == spec + ".loader.exec_module")
    guard(name(execute.value.args[0]) == obj)
    call = syntax.invocation(rest)
    method = syntax.direct(call, 0)
    guard(isinstance(method, ast.Attribute) and name(method.value) == obj)
    if len(rest) == 2:
        guard(syntax.assignment(rest[0]) not in {spec, obj, arg, "importlib", "RuntimeError"})
    return dict(
        helper=fn.name,
        name=syntax.literal(label),
        spec=span(start.value),
        guard=span(check.test) if check else None,
        create=span(create.value),
        execute=span(execute.value),
        invoke=span(call),
        entry=syntax.identifier(method.attr),
    )


def _trace(snapshot, layout):
    rev, client, helpers, tests, paths = syntax.scope(snapshot, layout["issues"])
    requests = {}
    names = set()
    for key, test in sorted(tests.items()):
        call = body(test)[0].value
        load = name(syntax.direct(call, 1))
        nested = call.args[0]
        build = name(syntax.direct(nested, 1))
        names.add((build, load))
        leaf = syntax.literal(nested.args[0])
        guard(PurePosixPath(leaf).name == leaf)
        requests[client + "::" + key] = dict(
            path=leaf, call=span(call), literal=span(nested.args[0])
        )
    build, load = one(names)
    guard({build, load} == helpers.keys())
    builder = _directory(helpers[build])
    loader = _loader(helpers[load])
    syntax.isolate(rev, client, paths, loader["name"])
    root = PurePosixPath(client).parent / builder["directory"]
    for row in requests.values():
        row["path"] = str(root / row["path"])
        guard(row["path"] in paths)
    files = {path: syntax.fixture(rev, path, loader["entry"]) for path in paths}
    return dict(
        identity=layout["identity"],
        client=client,
        builder=builder,
        loader=loader,
        requests=requests,
        files=files,
        no_direct_request=sorted(files.keys() - {r["path"] for r in requests.values()}),
    )


def propose(pair):
    layout = layout_eligibility.propose(pair)
    if layout is None:
        return None
    try:
        fixtures = {s: _trace(getattr(pair, s), layout[s]) for s, _ in SIDES}
    except DECLINE:
        fixtures = None
    return dict(layout=layout, fixtures=fixtures)

"""Prove entry to one changed literal argument during ordinary TestCase setup.

This is a prefix proof. No claim is made about the result, subsequent writes,
the test body, successful teardown, a network request or the response.
"""

import ast
from hashlib import sha256
from pathlib import Path

from scripts.argument_syntax import DECLINE, body, one
from scripts.lifecycle_ir import Revision, event, valid_name
from scripts.saferunner_imports import surface, valid_parameters
from scripts.scope_companion import check

SOURCES = {
    "case.py.txt": "45bac6d80a4fc3a0dea8340a80681e30b263f017b4a5002cb8f489a632e0f987",
    "mock.py.txt": "4e2a39b5ea866c252b368cb23ba13a2a3a056e26ad0e9344c23b88ef027f8e2f",
}
CONTRACT = "CPython 3.12.0 TestCase and mock 5.1.0"
ROOT = Path(__file__).resolve().parents[1] / "datasets/safe-runner-v1/unittest"


def literal(n):
    return isinstance(n, ast.Constant) and type(n.value) in (str, bytes, int, bool, type(None))


def simple(fn):
    check(valid_parameters(fn), "Duplicate parameter")
    a = fn.args
    check(
        isinstance(fn, ast.FunctionDef)
        and not (
            fn.decorator_list
            or fn.returns
            or fn.type_params
            or a.kwonlyargs
            or a.posonlyargs
            or a.vararg
        )
        and all(not arg.annotation for arg in [*a.args, *([a.kwarg] if a.kwarg else [])])
        and all(literal(d) for d in a.defaults),
        "Unsupported method header",
    )
    return [arg.arg for arg in a.args]


def driver(rev, sid, target):
    owner, _, test_name = sid.rpartition(".")
    check(test_name.startswith("test") and target == owner + ".setUp", "Different setup owner")
    lineage = rev.lineage(owner)
    check(
        2 <= len(lineage) <= 3 and lineage[-1] == "unittest.TestCase",
        "Unsupported TestCase hierarchy",
    )
    check(
        not any(p.endswith("conftest.py") for p in rev.files)
        and not {"mock", "unittest", "pytest", "os"}.intersection(rev.modules),
        "Competing fixture or library",
    )
    members = set()
    for key in lineage[:-1]:
        p, _, name = key.partition("::")
        cls = rev.definition(key)
        check(len(cls.bases) == 1 and rev.names(p).counts[name] == 1, "Ambiguous test base")
        header(rev, p, cls)
        for n in body(cls):
            check(
                isinstance(n, ast.FunctionDef)
                and n.name not in members
                and not n.name.startswith(("__", "setup_", "teardown_", "pytest_", "_call"))
                and n.name
                not in {
                    "run",
                    "skipTest",
                    "doCleanups",
                    "addCleanup",
                    "addTypeEqualityFunc",
                    "_testMethodName",
                    "_outcome",
                    "_testMethodDoc",
                    "_cleanups",
                    "_subtest",
                    "_type_equality_funcs",
                    "setUpClass",
                    "tearDownClass",
                    "setup",
                    "teardown",
                    "setUpModule",
                },
                "Unsupported lifecycle override",
            )
            simple(n)
            members.add(n.name)
    check(
        rev.method(owner, test_name) == sid and rev.method(owner, "setUp") == target,
        "Unbound test or setup",
    )
    for key in (sid, target):
        fn = rev.definition(key)
        check(
            simple(fn) == ["self"]
            and not fn.args.kwarg
            and not fn.args.defaults
            and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)),
            "Unknown lifecycle delivery",
        )
    return owner, members, surface(rev, owner, {k.partition("::")[0] for k in lineage[:-1]})


def header(rev, p, cls):
    paths = {"__file__"}
    names = rev.names(p)
    check(
        not names.wildcard and all(v == 1 for v in names.counts.values()), "Competing test bindings"
    )
    for n in body(rev.tree(p)):
        if n is cls or isinstance(n, (ast.Import, ast.ImportFrom)):
            continue
        # Only unconditional path constants derived from the module filename.
        check(
            isinstance(n, ast.Assign)
            and isinstance(one(n.targets), ast.Name)
            and n.targets[0].id.isupper()
            and isinstance(n.value, ast.Call)
            and "import os"
            in [
                ast.unparse(i)
                for i in rev.tree(p).body
                if i.lineno < n.lineno and isinstance(i, ast.Import)
            ],
            "Active test module",
        )
        for x in ast.walk(n.value):
            if isinstance(x, ast.Call):
                name = ast.unparse(x.func)
                check(
                    name in ("os.path.dirname", "os.path.abspath", "os.path.join")
                    and len(x.args) == (2 if name == "os.path.join" else 1)
                    and not x.keywords
                    and all(
                        isinstance(v, ast.Call)
                        or isinstance(v, ast.Name)
                        and v.id in paths
                        or isinstance(v, ast.Constant)
                        and isinstance(v.value, str)
                        for v in x.args
                    ),
                    "Unknown path initializer",
                )
        paths.add(n.targets[0].id)
    check(
        not set(names.counts).intersection(
            {"pytestmark", "pytest_plugins", "__test__", "setUpModule", "setup_module"}
        ),
        "Custom test activation",
    )


def patch_steps(rev, owner, members, target, stmt):
    dest = one(stmt.targets)
    check(
        isinstance(stmt, ast.Assign)
        and isinstance(dest, ast.Attribute)
        and ast.unparse(dest.value) == "self"
        and not dest.attr.startswith("_")
        and dest.attr not in members,
        "Competing field",
    )
    call = stmt.value
    check(
        isinstance(call, ast.Call)
        and isinstance(call.func, ast.Attribute)
        and ast.unparse(call.func.value) == "self"
        and not call.keywords,
        "Unknown setup prefix",
    )
    value = one(call.args)
    check(
        literal(value)
        and type(value.value) is str
        and len(value.value) <= 180
        and all(valid_name(part) and not part.startswith("_") for part in value.value.split(".")),
        "Unknown patch target",
    )
    mod, _, attr = value.value.rpartition(".")
    provider = rev.modules[mod]
    source = rev.names(provider)
    check(
        source.counts[attr] == 1
        and attr not in source.blocked
        and not source.wildcard
        and any(
            isinstance(n, ast.ImportFrom) and any((a.asname or a.name) == attr for a in n.names)
            for n in rev.tree(provider).body
        )
        and any(
            isinstance(n, ast.ImportFrom) and not n.level and n.module == mod
            for n in rev.tree(target.split("::")[0]).body
        ),
        "Patch target is not an imported module attribute",
    )
    key = rev.method(owner, call.func.attr)
    check(key and not call.func.attr.startswith("__"), "Unknown patch helper")
    p = key.partition("::")[0]
    check(
        any(
            isinstance(n, ast.Import) and ast.unparse(n) == "import mock" for n in rev.tree(p).body
        ),
        "Unverified mock import",
    )
    fn = rev.definition(key)
    instance, path, other = simple(fn)
    options = fn.args.kwarg.arg
    check(instance == "self" and one(fn.args.defaults).value is None, "Unknown replacement default")
    first, guard, create, cleanup, start = body(fn)
    var = one(create.targets).id
    check(
        len({instance, path, other, options, var, "mock"}) == 6
        and ast.unparse(first) == f"if {other} is None:\n    {other} = mock.Mock()"
        and isinstance(guard, ast.If)
        and not guard.orelse
        and isinstance(guard.test, ast.Compare)
        and isinstance(one(guard.test.ops), ast.In)
        and literal(guard.test.left)
        and ast.unparse(one(guard.test.comparators)) == options
        and isinstance(one(guard.body), ast.Assign)
        and isinstance(one(guard.body[0].targets), ast.Attribute)
        and isinstance(guard.body[0].value, ast.Subscript)
        and not any(
            isinstance(x, (ast.Name, ast.Global, ast.Nonlocal))
            and (not isinstance(x, ast.Name) or not isinstance(x.ctx, ast.Load))
            for x in ast.walk(guard)
        )
        and ast.unparse(create) == f"{var} = mock.patch({path}, {other})"
        and ast.unparse(cleanup) == f"self.addCleanup({var}.stop)"
        and ast.unparse(start) == f"return {var}.start()"
        and not any(isinstance(x, (ast.Yield, ast.YieldFrom)) for x in ast.walk(fn)),
        "Unverified patch or cleanup order",
    )
    return [
        event(
            "invoke", target, call, "Pass one literal dotted path. Replacement defaults to None."
        ),
        event("branch", key, first, "Construct mock.Mock with no arguments."),
        event("branch", key, guard.test, "No keyword options supplied. Membership is false."),
        event("method", key, create, "Existing imported attribute " + value.value),
        event("registration", key, cleanup, "Register stop as cleanup without invoking it."),
        event("return", key, start, "Start patch and return replacement under " + CONTRACT),
    ]


def side(rev, sid, target):
    owner, members, imports = driver(rev, sid, target)
    fn = rev.definition(target)
    rows = body(fn)
    check(1 <= len(rows) <= 2, "Unsupported setup prefix")
    steps = [
        event("test", sid, rev.definition(sid), "Ordinary synchronous TestCase method."),
        event("setup", target, fn, "TestCase.run dispatches setUp before the body."),
    ]
    if len(rows) == 2:
        steps.extend(patch_steps(rev, owner, members, target, rows[0]))
    last = rows[-1]
    check(isinstance(last, (ast.Expr, ast.Assign)), "Unknown setup expression")
    call = last.value
    check(
        isinstance(call, ast.Call)
        and isinstance(call.func, ast.Attribute)
        and ast.unparse(call.func.value) == "self"
        and not call.func.attr.startswith("__")
        and not call.keywords
        and rev.method(owner, call.func.attr),
        "Unsupported argument receiver",
    )
    arg = one(call.args)
    check(literal(arg), "Nonliteral argument")
    steps.append(
        event(
            "operation",
            target,
            arg,
            "Enter changed argument after binding self."
            + call.func.attr
            + ". No claim about the return.",
        )
    )
    return arg, dict(
        target=target,
        steps=steps,
        imports=imports,
        expression=[arg.lineno, arg.col_offset, arg.end_lineno, arg.end_col_offset],
    )


def authenticated():
    for name, digest in SOURCES.items():
        source = ROOT / name
        if source.is_symlink():
            return False
        with source.open("rb") as stream:
            if sha256(stream.read(120001)).hexdigest() != digest:
                return False
    return True


def prove(pair, sid, target, *, revisions=None):
    try:
        revs = revisions if revisions is not None else [Revision(pair.base), Revision(pair.head)]
        check(
            len(revs) == 2
            and revs[0] is not revs[1]
            and revs[0].files == pair.base.files
            and revs[1].files == pair.head.files,
            "Detached revision",
        )
        (a, before), (b, after) = [side(r, sid, target) for r in revs]
        check(ast.dump(a) != ast.dump(b), "Argument is unchanged")
        check(
            authenticated(),
            "Setup contract mismatch",
        )
        return dict(
            kind="setup",
            action="add",
            reason="Changed literal evaluated during TestCase setup.",
            before=before,
            after=after,
            contract=None,
            assumptions=CONTRACT,
            source_hashes=SOURCES.copy(),
        )
    except (*DECLINE, OSError) as e:
        return dict(
            kind="setup", action="retain", reason=str(e)[:180] or "Unsupported setup", contract=None
        )

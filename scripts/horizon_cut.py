"""Negative certificates for closed, rejected dispatches.

Restrict withdrawals to ordinary TestCase methods with literal setup. A proven
raise or a failed binding precludes demand for every edited callee. In addition
to these syntax checks the engine checks both graph closures and capture trees.
"""

import ast
import inspect
from pathlib import PurePosixPath

from codeimpact.discovery import is_test_file
from codeimpact.partial_bindings import audit
from codeimpact.real_evaluate import canonical_hash, require
from scripts.atlas_core import (
    DECLINE,
    SIDES,
    Context,
    body,
    check,
    check_sites,
    event,
    module,
    name,
    only,
    span,
)
from scripts.horizon_scope import block
from scripts.horizon_values import arguments, guard, value

REASON = "Every route passes a call rejected before the edited callee bodies."
EXITS = {"Exception", "ValueError", "TypeError"}


def reserved(key):
    # Imported functions are also eligible for pytest's module xunit hooks.
    return key.lower().startswith(("pytest", "setup", "teardown", "load_tests", "__"))


def metadata(tree):
    imp, stmt = body(tree)
    check(
        ast.unparse(imp) == "from distutils.core import setup"
        and isinstance(stmt, ast.Expr)
        and isinstance(call := stmt.value, ast.Call)
        and name(call.func) == "setup"
        and not call.args
        and 0 < len(call.keywords) <= 24,
        "Active build script",
    )
    for arg in call.keywords:
        check(
            arg.arg
            and arg.arg not in {"cmdclass", "setup_requires", "entry_points"}
            and all(isinstance(n, (ast.Constant, ast.List, ast.Load)) for n in ast.walk(arg.value)),
            "Build hook",
        )


def literals(node, depth=0):
    check(depth <= 10, "Setup depth")
    if isinstance(node, ast.List):
        check(len(node.elts) <= 32, "Setup list")
        return [literals(x, depth + 1) for x in node.elts]
    if isinstance(node, ast.Dict):
        check(
            len(node.keys) <= 32 and all(isinstance(k, ast.Constant) for k in node.keys),
            "Setup mapping",
        )
        return {
            value(k, {}): literals(v, depth + 1)
            for k, v in zip(node.keys, node.values, strict=True)
        }
    check(isinstance(node, ast.Constant), "Nonliteral setup")
    return value(node, {})


def plain(fn):
    a = fn.args
    check(
        isinstance(fn, ast.FunctionDef)
        and not fn.decorator_list
        and not fn.returns
        and not fn.type_params
        and not (a.kwonlyargs or a.vararg or a.kwarg or a.posonlyargs),
        "Function header",
    )
    check(
        len(a.args) <= 24
        and all(not n.annotation and n.arg not in EXITS for n in a.args)
        and all(isinstance(n, ast.Constant) for n in a.defaults)
        and not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(fn)),
        "Eager expression",
    )


def closed(rev, sid, target):
    owner = sid.partition("::")[0]
    path = target.partition("::")[0]
    check(
        len(rev.files) <= 10
        and is_test_file(owner)
        and not is_test_file(path)
        and PurePosixPath(path).name not in {"__init__.py", "conftest.py"}
        and sid.partition("::")[2].count(".") == 1,
        "Layout",
    )
    for p in rev.files:
        block(rev.tree(p))
        check(
            p in {owner, path, "setup.py"}
            or PurePosixPath(p).name == "__init__.py"
            and not body(rev.tree(p)),
            "Independent provider or fixture",
        )
        check(
            not set(PurePosixPath(p).with_suffix("").parts) & {"unittest", "re", "pytest"},
            "External shadow",
        )
        if p == "setup.py":
            metadata(rev.tree(p))
    check(
        "setup.py" not in {owner, path} and path.split("/")[0] != "setup", "Separate build script"
    )
    definitions = {}
    for node in body(rev.tree(path)):
        if isinstance(node, ast.Import):
            check(ast.unparse(node) == "import re", "Producer import")
        else:
            plain(node)
            check(
                node.name not in definitions
                and not reserved(node.name)
                and node.name not in EXITS | {"re"},
                "Changed module hooks",
            )
            definitions[node.name] = node
    test = rev.node(sid)
    cls = rev.node(sid.rpartition(".")[0])
    check(
        isinstance(test, ast.FunctionDef)
        and test.name.startswith("test")
        and isinstance(cls, ast.ClassDef)
        and cls.name not in EXITS | {"unittest"}
        and not reserved(cls.name)
        and ast.unparse(only(cls.bases)) == "unittest.TestCase"
        and not cls.keywords
        and not cls.decorator_list
        and not cls.type_params,
        "Nonordinary runner",
    )
    imports = {}
    unit = False
    for n in body(rev.tree(owner)):
        if n is cls:
            check(unit, "Missing unittest binding")
        elif isinstance(n, ast.Import):
            check(ast.unparse(n) == "import unittest" and not unit, "Test dependency")
            unit = True
        else:
            check(isinstance(n, ast.ImportFrom) and n.module, "Test startup")
            parts = owner.split("/")[:-1]
            if n.level:
                check(n.level <= len(parts) + 1, "Relative import")
                check(
                    all(
                        "/".join([*parts[:i], "__init__.py"]) in rev.files
                        for i in range(len(parts) + 1 - n.level, len(parts) + 1)
                    ),
                    "Ambiguous package ancestor",
                )
            root = parts[: len(parts) + 1 - n.level] if n.level else []
            check(
                "/".join([*root, n.module.replace(".", "/")]) + ".py" == path, "Different provider"
            )
            for a in n.names:
                key = a.asname or a.name
                check(
                    key not in imports
                    and key
                    not in {
                        "unittest",
                        cls.name,
                        "Exception",
                        "setUpModule",
                        "tearDownModule",
                        "load_tests",
                    }
                    and not key.startswith("test")
                    and not reserved(key)
                    and key not in {"self", "__debug__"}
                    and a.name in definitions,
                    "Competing import or setup",
                )
                imports[key] = (a, definitions[a.name])
    fields = {}
    seen = set()
    for fn in body(cls):
        plain(fn)
        check(
            fn.name not in seen
            and ast.unparse(fn.args) == "self"
            and (fn.name.startswith("test") or fn.name == "setUp"),
            "Independent fixture or cleanup",
        )
        seen.add(fn.name)
        if fn.name == "setUp":
            for stmt in body(fn):
                check(isinstance(stmt, ast.Assign), "Setup call")
                attr = only(stmt.targets)
                check(
                    name(attr.value) == "self"
                    and attr.attr not in fields
                    and attr.attr.startswith("_")
                    and not attr.attr.startswith(("__", "_test", "_class"))
                    and attr.attr
                    not in {"_cleanups", "_outcome", "_subtest", "_type_equality_funcs"},
                    "Rebound field",
                )
                fields[attr.attr] = literals(stmt.value)
        else:
            check(
                not any(
                    isinstance(x, (ast.Global, ast.Nonlocal, ast.Import, ast.ImportFrom))
                    for x in ast.walk(fn)
                ),
                "Shared state",
            )
    return test, imports, fields, definitions


def changed(ctx, target):
    path = target.partition("::")[0]
    check(
        [p for p in ctx.base.files if ctx.base.files[p] != ctx.head.files[p]] == [path]
        and ctx.base.files.keys() == ctx.head.files.keys(),
        "Other file edited",
    )
    left, right = (rev.tree(path).body for rev in (ctx.base, ctx.head))
    result = {}
    for a, b in zip(left, right, strict=True):
        if ast.dump(a) == ast.dump(b):
            continue
        check(
            isinstance(a, ast.FunctionDef)
            and isinstance(b, ast.FunctionDef)
            and a.name == b.name
            and ast.dump(a.args) == ast.dump(b.args)
            and ast.get_docstring(a, clean=False) == ast.get_docstring(b, clean=False),
            "Function changes",
        )
        for key, n in (("before", a), ("after", b)):
            plain(n)
            ret = only(body(n))
            check(isinstance(ret, ast.Return) and ret.value, "Multiple edited operations")
            result.setdefault(path + "::" + n.name, {})[key] = ret.value
        check(ast.dump(only(body(a)).value) != ast.dump(only(body(b)).value), "No execution delta")
    check(target in result and len(result) <= 4, "Unknown change set")
    return result


def operands(call):
    check(
        len(call.args) + len(call.keywords) <= 16
        and all(k.arg is not None and not k.arg.startswith("__") for k in call.keywords),
        "Argument expansion or private keyword",
    )
    for v in [*call.args, *(k.value for k in call.keywords)]:
        if isinstance(v, ast.Attribute):
            check(v in call.args and name(v.value) == "self", "Unknown field")
        elif not isinstance(v, ast.Name):
            literals(v)


def first_call(test, imports, fields):
    env = {}
    for stmt in body(test):
        if isinstance(stmt, ast.Assign) and not isinstance(stmt.value, ast.Call):
            key = name(only(stmt.targets))
            check(
                key not in env and key not in imports and key not in {"self", "Exception"},
                "Ambiguous local",
            )
            env[key] = literals(stmt.value)
            continue
        check(isinstance(stmt, (ast.Assign, ast.Expr, ast.Return)), "Unclosed exception boundary")
        call = stmt.value
        check(isinstance(call, ast.Call), "Unsupported demand")
        if isinstance(call.func, ast.Attribute):
            check(
                ast.unparse(call.func) == "self.assertRaises"
                and len(call.args) == 2
                and ast.unparse(call.args[0]) == "Exception"
                and not call.keywords,
                "Prior evaluation",
            )
            call = call.args[1]
        imported, fn = imports[name(call.func)]
        operands(call)
        # Normalize field loads by location, never by evaluating arbitrary attributes.
        values = {}
        for x in call.args:
            if isinstance(x, ast.Attribute):
                check(name(x.value) == "self", "Unknown instance")
                values[ast.unparse(x)] = fields[x.attr]
        if values:
            import copy

            normalized = copy.deepcopy(call)
            for i, x in enumerate(call.args):
                if isinstance(x, ast.Attribute):
                    k = ast.unparse(x)
                    normalized.args[i] = ast.copy_location(ast.Name(id=k, ctx=ast.Load()), x)
                    env[k] = values[k]
        else:
            normalized = call
        return imported, fn, call, normalized, env
    raise ValueError("No demand")


def raise_guard(fn):
    first = body(fn)[0]
    check(
        isinstance(first, ast.If)
        and not first.orelse
        and isinstance(n := first.test, ast.Compare)
        and isinstance(only(n.ops), ast.NotIn)
        and isinstance(only(n.comparators), ast.Tuple)
        and len(n.comparators[0].elts) <= 16
        and all(isinstance(x, ast.Constant) and type(x.value) is str for x in n.comparators[0].elts)
        and name(n.left) in {a.arg for a in fn.args.args},
        "Unknown guard",
    )
    throw = only(first.body)
    check(
        isinstance(throw, ast.Raise)
        and not throw.cause
        and isinstance(throw.exc, ast.Call)
        and name(throw.exc.func) in EXITS
        and all(isinstance(v, ast.Constant) for v in throw.exc.args)
        and not throw.exc.keywords,
        "Unknown exit",
    )
    return first.test


def linked(test, imports, call, fn, provider, ops):
    local = audit(test.body, local=True)
    callee = audit(fn.body, local=True)
    keys = {k.partition("::")[2] for k in ops}
    check(
        provider not in ops
        and imports[name(call.func)][1] is fn
        and not (local.counts.keys() | local.blocked) & {name(call.func), "Exception"}
        and not (callee.counts.keys() | callee.blocked | {a.arg for a in fn.args.args})
        & (keys | EXITS)
        and not any(
            isinstance(
                n,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                    ast.ClassDef,
                    ast.Lambda,
                    ast.Import,
                    ast.ImportFrom,
                ),
            )
            for stmt in fn.body
            for n in ast.walk(stmt)
        )
        and keys
        <= {
            n.func.id
            for n in ast.walk(fn)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
        },
        "Unaccounted or shadowed dispatcher",
    )


def premises(rev, sid, target, ops, s):
    test, imports, fields, _ = closed(rev, sid, target)
    alias, fn, call, norm, env = first_call(test, imports, fields)
    provider = target.partition("::")[0] + "::" + fn.name
    linked(test, imports, call, fn, provider, ops)
    bound = arguments(fn, norm, env)
    check(bound.state in {"rejected", "bound"}, "Missing input")
    branch = None
    if bound.state == "bound":
        branch = raise_guard(fn)
        check(
            type(bound.values[name(branch.left)]) is str and guard(branch, bound.values),
            "Nonrejecting branch",
        )
    return record(sid, target, ops, s, test, alias, call, fn, provider, branch)


def record(sid, target, ops, s, test, alias, call, fn, provider, guard_node):
    kind = "guard" if guard_node else "binding"
    events = [
        event("test", sid, test, "Ordinary TestCase with no other setup demand."),
        event(
            "import",
            module(sid.partition("::")[0]),
            alias,
            "Direct named import from the unchanged dispatcher.",
        ),
        event(
            "argument", sid, call, "All arguments are local literal values or literal setup fields."
        ),
        event("binding", provider, fn, "Bind to the sole dispatcher declaration."),
    ]
    if guard_node:
        events.append(
            event(
                "guard", provider, guard_node, "The known option selects the first raising branch."
            )
        )
    events.extend(
        [
            event(
                "bypass",
                sid,
                call,
                "Binding fails before entry."
                if kind == "binding"
                else "The first raise escapes the test before any later statement.",
            ),
            event(
                "operation",
                target,
                ops[target][s],
                "An edited return expression in an unentered provider.",
            ),
        ]
    )
    return dict(
        target=target,
        expression=span(ops[target][s]),
        steps=events,
        provider=provider,
        operations={k: span(n[s]) for k, n in sorted(ops.items())},
        cut=kind,
    )


def prove(pair, sid, target):
    try:
        ctx = Context(pair)
        ops = changed(ctx, target)
        out = dict(action="remove", kind="bypass", reason=REASON, assumptions=[])
        for k, s in SIDES:
            out[s] = premises(getattr(ctx, k), sid, target, ops, s)
        check(out["before"]["cut"] == out["after"]["cut"], "Different route")
        return out
    except DECLINE:
        return None


def validate_rejection(rev, sid, target, ops, s, claim):
    """Work backwards from the reported call, without normalized operands or inference."""
    test, imports, fields, _ = closed(rev, sid, target)
    site = only(step["site"] for step in claim["steps"] if step["phase"] == "argument")
    call = only(n for n in ast.walk(test) if isinstance(n, ast.Call) and span(n) == site)
    alias, fn = imports[name(call.func)]
    provider = claim["provider"]
    check(rev.node(provider) is fn, "Wrong provider")
    linked(test, imports, call, fn, provider, ops)
    operands(call)
    prefix = {}
    for stmt in body(test):
        if any(n is call for n in ast.walk(stmt)):
            break
        check(isinstance(stmt, ast.Assign), "Earlier demand")
        key = name(only(stmt.targets))
        check(key not in {*imports, *prefix, "self", "Exception"}, "Rebinding")
        prefix[key] = literals(stmt.value)
    check(isinstance(stmt, (ast.Expr, ast.Assign, ast.Return)), "Caught or conditional call")
    outer = stmt.value
    if outer is not call:
        check(
            isinstance(outer, ast.Call)
            and ast.unparse(outer.func) == "self.assertRaises"
            and len(outer.args) == 2
            and name(outer.args[0]) == "Exception"
            and outer.args[1] is call
            and not outer.keywords,
            "Unproved prefix",
        )

    def read(node):
        if isinstance(node, ast.Name):
            return prefix[node.id]
        if isinstance(node, ast.Attribute):
            return fields[node.attr]
        return literals(node)

    pos = [read(x) for x in call.args]
    kw = {k.arg: read(k.value) for k in call.keywords}
    start = len(fn.args.args) - len(fn.args.defaults)
    signature = inspect.Signature(
        [
            inspect.Parameter(
                p.arg,
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
                default=inspect.Parameter.empty if i < start else fn.args.defaults[i - start].value,
            )
            for i, p in enumerate(fn.args.args)
        ]
    )
    # This is a local signature of inert literals. No source callable exists.
    branch = None
    try:
        bound = signature.bind(*pos, **kw)
    except TypeError:
        pass
    else:
        bound.apply_defaults()
        branch = raise_guard(fn)
        arg = bound.arguments[name(branch.left)]
        check(
            type(arg) is str and all(x.value != arg for x in branch.comparators[0].elts),
            "Guard does not raise",
        )
    expected = record(sid, target, ops, s, test, alias, call, fn, provider, branch)
    require(canonical_hash(claim) == canonical_hash(expected), "Missing provider or operation")


def verify(pair, sid, target, row):
    ctx = Context(pair)
    try:
        require(
            row["action"] == "remove"
            and row["reason"] == REASON
            and row["kind"] == "bypass"
            and row["assumptions"] == []
            and len(row) == 6,
            "Bypass identity",
        )
        check_sites(ctx, sid, dict(row, action="exclude"))
        ops = changed(ctx, target)
        for key, s in SIDES:
            rev = getattr(ctx, key)
            validate_rejection(rev, sid, target, ops, s, row[s])
            require(
                all(
                    span(only(body(rev.node(k))).value) == v
                    for k, v in row[s]["operations"].items()
                ),
                "Detached edit",
            )
        require(row["before"]["cut"] == row["after"]["cut"], "Mixed rejection")
    except DECLINE as exc:
        raise ValueError(f"Invalid withdrawal: {exc}") from exc

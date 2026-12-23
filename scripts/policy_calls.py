"""Recognize one driven attempt. Stop before hooks, sleeps or further attempts."""

import ast
import math

from scripts.postponed_imports import require, span
from scripts.retry_contracts import FUNCTIONS, body, check, function, matches

ERRORS = {"RuntimeError", "ValueError", "KeyError", "TypeError"}
RESERVED = ERRORS | {
    "bool",
    "pytest",
    "retry",
    "monotonic",
    "UserWarning",
    "__getattr__",
    "__builtins__",
    "setup_module",
    "setup_function",
    "pytest_plugins",
    "pytestmark",
}


def scope(snapshot, path, root):
    parent, _ = path.split("/")
    require(
        parent in {"tests", "test"} and not snapshot.files.get(parent + "/__init__.py", "").strip()
    )
    nodes = body(ast.parse(snapshot.files[path]))
    if matches(nodes[:2], "import pytest\nfrom time import monotonic"):
        nodes.pop(1)
    check(nodes[:2], f"import pytest\nfrom {root} import retry")
    names = {}
    for n in nodes[2:]:
        require(isinstance(n, (*FUNCTIONS, ast.ClassDef)) and not n.type_params)
        require(n.name not in names and n.name not in RESERVED)
        if isinstance(n, ast.ClassDef):
            require(not (n.bases or n.keywords or n.decorator_list))
            for item in body(n):
                require(
                    isinstance(item, ast.FunctionDef) and item.name in {"__init__", "__await__"}
                )
                require(not (item.decorator_list or item.returns or item.type_params))
                require(ast.unparse(item.args) in {"self", "self, info"})
        else:
            require(not n.returns and not n.args.defaults and not n.args.kwonlyargs)
            require(
                all(
                    x.annotation is None or ast.unparse(x.annotation) == "bool"
                    for x in ast.walk(n.args)
                    if isinstance(x, ast.arg)
                )
            )
            require(
                not n.decorator_list
                or [ast.unparse(d) for d in n.decorator_list] == ["pytest.mark.asyncio"]
            )
        names[n.name] = n
    return names, span(nodes[1])


def driven(stmt, name):
    # The context managers must bind before the await, even if they never
    # handle an exception. Restrict them to imported pytest and builtins.
    for _ in range(2):
        if not isinstance(stmt, ast.With):
            break
        (item,) = stmt.items
        (stmt,) = stmt.body
        ctx = item.context_expr
        require(item.optional_vars is None and isinstance(ctx, ast.Call))
        (exc,) = ctx.args
        require(
            (ast.unparse(ctx.func) == "pytest.raises" and ast.unparse(exc) in ERRORS)
            or (ast.unparse(ctx.func) == "pytest.warns" and ast.unparse(exc) == "UserWarning")
        )
        require(
            len(ctx.keywords) <= 1
            and all(
                k.arg == "match"
                and isinstance(k.value, ast.Constant)
                and isinstance(k.value.value, str)
                and k.value.value.replace(" ", "").replace('"', "").replace("_", "").isalnum()
                for k in ctx.keywords
            )
        )
    if isinstance(stmt, ast.Assert):
        comparison = stmt.test
        require(
            isinstance(comparison, ast.Compare)
            and len(comparison.ops) == 1
            and isinstance(comparison.ops[0], ast.Eq)
            and isinstance(comparison.comparators[0], ast.Constant)
            and stmt.msg is None
        )
        awaited = comparison.left
    else:
        require(isinstance(stmt, ast.Expr))
        awaited = stmt.value
    require(isinstance(awaited, ast.Await) and isinstance(awaited.value, ast.Call))
    call = awaited.value
    require(ast.unparse(call.func) == name and not call.keywords)
    require(
        not call.args
        or (
            len(call.args) == 1
            and isinstance(call.args[0], ast.Constant)
            and type(call.args[0].value) is int
            and call.args[0].value == 1
        )
    )
    return call


def failure(n):
    require(isinstance(n, ast.Raise) and n.cause is None and isinstance(n.exc, ast.Call))
    exc = n.exc
    require(
        ast.unparse(exc.func) in ERRORS
        and not exc.keywords
        and len(exc.args) <= 1
        and all(isinstance(a, ast.Constant) for a in exc.args)
    )


def decision(expr, info):
    require(isinstance(expr, ast.Tuple))
    flag, delay = expr.elts
    if isinstance(flag, ast.Constant):
        require(type(flag.value) is bool)
        abandon = flag.value
    else:
        require(
            isinstance(flag, ast.Compare)
            and ast.unparse(flag.left) == info + ".fails"
            and len(flag.ops) == 1
            and isinstance(flag.ops[0], ast.Gt)
        )
        (bound,) = flag.comparators
        require(isinstance(bound, ast.Constant) and type(bound.value) is int)
        abandon = 1 > bound.value
    if isinstance(delay, ast.BinOp):
        require(isinstance(delay.op, ast.Mult) and ast.unparse(delay.left) == info + ".fails")
        delay = delay.right
    require(
        isinstance(delay, ast.Constant)
        and type(delay.value) in (float, int)
        and 0 <= delay.value <= 10000
        and math.isfinite(delay.value)
    )
    return [abandon, delay.value]


def result(policy, names, modern, ops, sites):
    require(isinstance(policy, FUNCTIONS))
    async_def = isinstance(policy, ast.AsyncFunctionDef)
    signature = ast.unparse(policy.args)
    (stmt,) = function(policy, signature, coro=async_def)
    require(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(stmt)))
    if not signature:
        return "arity", None, {}
    require(
        len(policy.args.args) == 1
        and signature == policy.args.args[0].arg
        and signature not in RESERVED
    )
    if isinstance(stmt, ast.Raise):
        require(not async_def)
        failure(stmt)
        return "raises", None, {"raise": span(stmt)}
    require(isinstance(stmt, ast.Return))
    source = {}
    if not async_def or modern:
        source["return"] = span(stmt)
    if isinstance(stmt.value, ast.Call):
        call = stmt.value
        require(
            not async_def
            and isinstance(call.func, ast.Name)
            and not call.args
            and not call.keywords
            and call.func.id != signature
        )
        cls = names[call.func.id]
        require(isinstance(cls, ast.ClassDef))
        (method,) = body(cls)
        require(method.name == "__await__")
        first, returned = function(method, "self")
        check([first], "yield")
        require(
            isinstance(returned, ast.Return)
            and isinstance(returned.value, ast.Tuple)
            and all(isinstance(x, ast.Constant) for x in returned.value.elts)
        )
        pair = decision(returned.value, "self")
        source["constructor"] = span(call)
        if modern:
            source["resume"] = span(first)
            source["await_return"] = span(returned)
        kind = "custom"
    else:
        pair = decision(stmt.value, signature)
        kind = "coroutine" if async_def else "tuple"
    if modern:
        ops["inspect"] = sites["inspect"]
        if kind != "tuple":
            ops["await"] = sites["wait"]
    ops["unpack"] = sites["unpack"]
    # Legacy unpack is attempted, but neither awaitable is iterable.
    return kind, pair if modern or kind == "tuple" else None, source


def trace(scoped, name, lib):
    names, package_import = scoped
    test = names[name]
    seq = function(test, "", coro=True, decorators=["pytest.mark.asyncio"])
    *prefix, job, driver = seq
    require(isinstance(job, ast.AsyncFunctionDef) and job.name not in RESERVED)
    (dec,) = job.decorator_list
    require(isinstance(dec, ast.Call) and ast.unparse(dec.func) == "retry" and not dec.keywords)
    (arg,) = dec.args
    call = driven(driver, job.name)
    target = function(job, "n" if call.args else "", coro=True, decorators=[ast.unparse(dec)])
    require(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(job)))
    ops = {}
    row = dict(
        path=lib["path"],
        definition=lib["definition"],
        modern=lib["modern"],
        export=lib["export"],
        package_import=package_import,
        factory=lib["factory"],
        target=lib["target"],
        test=span(test),
        name=job.name,
        decorator=span(dec),
        call=span(call),
        lookup=lib["lookup"],
        lookups=lib["lookups"],
        lookup_definition=lib["lookup_definition"],
        operations=ops,
        pair=None,
        unpacked=False,
    )
    if isinstance(arg, ast.Constant):
        require(isinstance(arg.value, str) and not call.args and not prefix)
        return dict(row, outcome="lookup", lookup_failure=lib["lookup_failure"])
    require(isinstance(arg, ast.Name) and arg.id not in RESERVED | {job.name})
    local = bool(prefix and isinstance(prefix[0], FUNCTIONS))
    policy = prefix.pop(0) if local else names[arg.id]
    require(policy.name == arg.id and isinstance(policy, FUNCTIONS) and not policy.decorator_list)
    if local:
        require(
            not (
                policy.returns
                or policy.type_params
                or policy.args.defaults
                or policy.args.kwonlyargs
                or any(a.annotation for a in ast.walk(policy.args) if isinstance(a, ast.arg))
            )
        )
    row.update(
        policy=span(policy),
        binding="local" if local else "module",
        dispatch=lib["dispatch"],
        attempt=lib["attempt"],
    )
    if call.args:
        require(not prefix)
        check(target, "assert n==1\nreturn 1")
        return dict(row, outcome="success", success=span(target[-1]))
    (stmt,) = target
    if isinstance(stmt, ast.Return):
        require(not prefix and isinstance(stmt.value, ast.Constant))
        return dict(row, outcome="success", success=span(stmt))
    shadowed = {job.name, policy.name}
    if prefix:
        (init,) = prefix
        require(isinstance(stmt, ast.If) and not stmt.orelse and isinstance(stmt.test, ast.Name))
        flag = stmt.test.id
        require(flag not in RESERVED | {arg.id, job.name})
        check([init], f"{flag}=True")
        shadowed.add(flag)
        row.update(captured=span(init), condition=span(stmt.test))
        (stmt,) = stmt.body
    failure(stmt)
    ops["invoke"] = lib["invoke"]
    visible = {k: v for k, v in names.items() if not local or k not in shadowed}
    outcome, pair, source = result(policy, visible, lib["modern"], ops, lib)
    return dict(
        row,
        outcome=outcome,
        pair=pair,
        unpacked=pair is not None,
        info=lib["info"],
        failure=span(stmt),
        source=source,
    )

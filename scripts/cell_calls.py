"""Prove ordered calls, separating wrapper-local state from the shared supplier."""

import ast
from types import SimpleNamespace

from scripts.postponed_imports import require, span
from scripts.retry_bindings import client
from scripts.retry_contracts import FUNCTIONS, check, function, matches

MAX_ATTEMPTS = 8
MAX_CALLS = 2
CLOCK = """nows = [datetime.datetime(2020, 1, 1, 0, 0, i) for i in range(10)]
class Clock:
    @staticmethod
    def now():
        return nows.pop(0)
monkeypatch.setattr("datetime.datetime", Clock)"""
RESERVED = {
    "pytest",
    "ValueError",
    "KeyError",
    "monkeypatch",
    "datetime",
    "len",
    "range",
    "log",
    "limits",
    "Clock",
    "nows",
    "staticmethod",
    "_await_none",
    "_save_target",
    "_log_hdlrs",
    "__builtins__",
}


def scope(snapshot, path, root):
    # The preceding checker accepts a single test package. An intermediate
    # directory without an initializer adds no executed statements.
    parts = path.split("/")
    if len(parts) == 3:
        require(parts[0] == "tests" and "/".join(parts[:2]) + "/__init__.py" not in snapshot.files)
        short = "tests/" + parts[-1]
        require(short not in snapshot.files)
        snapshot = SimpleNamespace(files={**snapshot.files, short: snapshot.files[path]})
        path = short
    local, binding, names = client(snapshot, path, root)
    require(
        local not in RESERVED
        and not names.keys() & {"ValueError", "range", "staticmethod", "__getattr__"}
    )
    return local, binding, names


def positive(node):
    require(
        isinstance(node, ast.Constant)
        and type(node.value) is int
        and 1 <= node.value <= MAX_ATTEMPTS
    )
    return node.value


def supplier(stmts, local):
    """A constant function or a private, nonescaping finite queue."""
    values = []
    if isinstance(stmts[0], ast.Assign) and ast.unparse(stmts[0].targets[0]) == "limits":
        init = stmts.pop(0)
        require(
            len(init.targets) == 1
            and isinstance(init.value, ast.List)
            and 1 <= len(init.value.elts) <= MAX_CALLS
        )
        values = [positive(n) for n in init.value.elts]
    if not isinstance(stmts[0], ast.FunctionDef) or stmts[0].decorator_list:
        require(not values)
        return None, None, []
    fn = stmts.pop(0)
    require(fn.name not in RESERVED | {local})
    code = function(fn, "")
    if values:
        check(code, "return limits.pop(0)")
    else:
        require(len(code) == 1 and isinstance(code[0], ast.Return))
        values = [positive(code[0].value)] * MAX_CALLS
    return fn.name, span(fn), values


def application(fn, coro, local, lookup, timed, logged):
    require(
        isinstance(fn, ast.AsyncFunctionDef if coro else ast.FunctionDef)
        and len(fn.decorator_list) == 1
        and not fn.type_params
        and not fn.returns
    )
    dec = fn.decorator_list[0]
    require(isinstance(dec, ast.Call) and ast.unparse(dec.func) == local + ".on_exception")
    error = "ValueError" if logged else "KeyError"
    wait = "constant" if logged else "expo"
    require([ast.unparse(x) for x in dec.args] == [local + "." + wait, error])
    kw = {x.arg: x.value for x in dec.keywords}
    require(len(kw) == len(dec.keywords))
    if "jitter" in kw:
        require(ast.unparse(kw.pop("jitter")) == "None")
    key = "max_time" if timed else "max_tries"
    require(kw.keys() == {key})
    value = kw[key]
    if isinstance(value, ast.Name):
        require(value.id == lookup)
        limit = lookup
    else:
        limit = positive(value)
    if logged:
        require(ast.unparse(fn.args) == "")
        check(fn.body, "log.append(True)\nraise ValueError()")
    else:
        require(ast.unparse(fn.args) == "log, n, foo=None")
        check(
            fn.body,
            """if len(log)==n:
    return True
e=KeyError()
log.append(e)
raise e""",
        )
    return dict(
        factory=span(dec),
        target=span(fn),
        limit=limit,
        argument=span(value),
        bound=key,
        spelling=ast.unparse(dec.func),
        exception=error,
    )


def trace(scope, name, contracts):
    local, binding, names = scope
    test = names[name]
    coro = isinstance(test, ast.AsyncFunctionDef)
    lib = contracts[coro]
    stmts = function(
        test, "monkeypatch", coro=coro, decorators=["pytest.mark.asyncio"] if coro else []
    )
    if coro:
        check(stmts[:1], "monkeypatch.setattr('asyncio.sleep',_await_none)")
        check(function(names["_await_none"], "x", coro=True), "return None")
    else:
        check(stmts[:1], "monkeypatch.setattr('time.sleep',lambda x:None)")
    stmts = stmts[1:]
    timed = matches(stmts[:3], CLOCK)
    if timed:
        require(isinstance(names.get("datetime"), ast.Import))
        stmts = stmts[3:]
    lookup, origin, values = supplier(stmts, local)
    logged = matches(stmts[:1], "log=[]")
    if logged:
        stmts.pop(0)
    instances = {}
    while stmts and isinstance(stmts[0], FUNCTIONS):
        fn = stmts.pop(0)
        require(fn.name not in RESERVED | {local, lookup} and fn.name not in instances)
        instances[fn.name] = application(fn, coro, local, lookup, timed, logged)
    require(1 <= len(instances) <= 2)
    if not logged:
        check(stmts[:1], "log=[]")
        stmts.pop(0)
    # Values belong to the supplier. A cell belongs only to its application.
    cells = {k: v["limit"] for k, v in instances.items()}
    calls = []
    ticks = 0
    failures = 0
    while stmts and isinstance(stmts[0], ast.With):
        require(len(calls) < MAX_CALLS)
        block = stmts.pop(0)
        require(len(block.body) == 1 and isinstance(block.body[0], ast.Expr))
        call = block.body[0].value
        if coro:
            require(isinstance(call, ast.Await))
            call = call.value
        require(isinstance(call, ast.Call) and isinstance(call.func, ast.Name))
        key = call.func.id
        require(key in instances)
        info = instances[key]
        args = "" if logged else "log,10,foo='bar'"
        check(
            [block],
            f"with pytest.raises({info['exception']}):\n"
            f"    {'await ' if coro else ''}{key}({args})",
        )
        incoming = cells[key]
        evaluated = isinstance(incoming, str)
        if evaluated:
            require(values)
            limit = values.pop(0)
        else:
            limit = incoming
        if lib["storage"] == "cell":
            cells[key] = limit
        # No real-time assumption. The checked fixture returns consecutive
        # seconds once for start and once per attempt. Each sleep is inert.
        if timed:
            require(ticks + 1 + limit <= 10)
            ticks += 1 + limit
        require(logged or failures + limit <= 10)
        failures += limit
        calls.append(
            dict(
                instance=key,
                call=span(call),
                incoming=incoming,
                evaluated=evaluated,
                effective=limit,
                outgoing=cells[key],
                attempts=limit,
                elapsed=list(range(1, limit + 1)) if timed else None,
            )
        )
    require(calls and {c["instance"] for c in calls} == instances.keys())
    if stmts:
        require(failures == 3)
        check(stmts, "assert len(log)==3" if logged else "assert 3==len(log)")
    return dict(
        **lib,
        binding=binding,
        test=span(test),
        supplier=origin,
        instances=instances,
        calls=calls,
        awaited=coro,
        path=[lib["provider"] + "::retry_exception.retry"],
    )

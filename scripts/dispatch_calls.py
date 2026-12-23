"""Recognize a small straight-line client language and a checked pytest fixture."""

import ast
import math

from scripts.postponed_imports import require, span
from scripts.retry_contracts import body, check, function, matches

FIXTURE = """if PY_35:
    @pytest.fixture
    def coro():
        scope={'calls':0, 'times':0}
        async def task(x,y,foo=0):
            scope['calls']+=1
            if scope['calls']<scope['times']:
                raise RuntimeError('invalid call')
            return x+y+foo
        def setup(times=0):
            scope['times']=times
            return task
        return setup
    def run_coro(coro):
        loop=asyncio.get_event_loop()
        return loop.run_until_complete(coro)
else:
    @pytest.fixture
    def coro(): pass"""
MOCK = """import pytest
@pytest.fixture(scope='session',autouse=True)
def MagicMock():
    try:
        from unittest.mock import MagicMock
    except Exception as error:
        from mock import MagicMock
    return MagicMock"""
LOOP = "loop=asyncio.get_event_loop()"
RESERVED = set(
    "asyncio functools pytest MagicMock ConstantBackoff AsyncRetrier retry result loop on_retry "
    "count PY_34 PY_35 run_coro MaxRetriesExceeded AssertionError ImportError".split()
)


def scope(snapshot, root, path):
    files = snapshot.files
    require(
        path.startswith("tests/")
        and path.count("/") == 1
        and not files.get("tests/__init__.py", "").strip()
    )
    if "tests/conftest.py" in files:
        check(body(ast.parse(files["tests/conftest.py"])), MOCK)
    nodes = body(ast.parse(files[path]))
    if matches(
        nodes[:4],
        f"""import pytest
import functools
from {root}.constants import PY_34
from {root} import retry,ConstantBackoff""",
    ):
        mode, count, binding = "decorated", 4, 3
    elif matches(nodes[:2], f"import asyncio\nfrom {root} import AsyncRetrier"):
        mode, count, binding = "direct", 2, 1
    else:
        check(
            nodes[:6],
            f"""import time
import pytest
from {root} import ConstantBackoff, MaxRetriesExceeded
from {root}.constants import PY_35
try:
    import asyncio
    from {root} import AsyncRetrier
except Exception:
    asyncio, AsyncRetrier=None,None
{FIXTURE}""",
        )
        mode, count, binding = "fixture", 6, 2
    if mode != "direct":
        require("tests/conftest.py" in files)
    tests = {}
    for fn in nodes[count:]:
        require(isinstance(fn, ast.FunctionDef) and fn.name not in RESERVED | tests.keys())
        require(
            not fn.args.defaults
            and not fn.args.kwonlyargs
            and not fn.type_params
            and not fn.returns
        )
        require(not any(isinstance(n, ast.arg) and n.annotation for n in ast.walk(fn.args)))
        if fn.decorator_list:
            require(mode == "decorated" and len(fn.decorator_list) == 1)
            dec = fn.decorator_list[0]
            require(
                isinstance(dec, ast.Call)
                and ast.unparse(dec.func) == "pytest.mark.skipif"
                and len(dec.args) == 1
                and ast.unparse(dec.args[0]) == "not PY_34"
                and all(
                    k.arg == "reason" and isinstance(k.value, ast.Constant) for k in dec.keywords
                )
            )
        tests[fn.name] = fn
    extra = {}
    if mode == "fixture":
        extra = dict(
            receiver_import=span(nodes[4].body[1]),
            fixture=span(nodes[5].body[0]),
            driver_body=span(nodes[5].body[1]),
        )
    return tests, dict(mode=mode, client=path, package_import=span(nodes[binding]), **extra)


def assign(n):
    require(
        isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
    )
    return n.targets[0].id, n.value


def number(n):
    require(
        isinstance(n, ast.Constant)
        and type(n.value) in (float, int)
        and 0 <= n.value <= 1000000
        and math.isfinite(n.value)
    )
    return n.value


def options(call, name, allowed):
    require(
        isinstance(call, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == name
        and not call.args
    )
    kw = {k.arg: k.value for k in call.keywords}
    require(len(kw) == len(call.keywords) and kw.keys() <= allowed)
    return kw


def constructor(n, factory=False, *, evaluator=False, mock=True):
    key, call = assign(n)
    kw = options(
        call,
        "retry" if factory else "AsyncRetrier",
        {"timeout", "backoff", "on_retry", "evaluator"},
    )
    if "on_retry" in kw:
        require(mock and ast.unparse(kw["on_retry"]) == "on_retry")
    if "evaluator" in kw:
        require(evaluator and ast.unparse(kw["evaluator"]) == "evaluator")
    strategy = {}
    if "backoff" in kw:
        require(mock)
        strategy = {
            k: number(v)
            for k, v in options(kw["backoff"], "ConstantBackoff", {"interval", "retries"}).items()
        }
        require(type(strategy.get("retries", 10)) is int)
    supplied = number(kw["timeout"]) if "timeout" in kw else (0 if factory else None)
    return key, dict(
        construction=span(call), configured=supplied, timeout=supplied or None, strategy=strategy
    )


def passive(fn, *, coro=False, marked=False):
    require(isinstance(fn, ast.AsyncFunctionDef if coro else ast.FunctionDef))
    require(
        [ast.unparse(d) for d in fn.decorator_list] == (["asyncio.coroutine"] if marked else [])
    )
    require(not (fn.returns or fn.type_params or fn.args.defaults or fn.args.kwonlyargs))
    require(
        not any(
            isinstance(n, (ast.Yield, ast.YieldFrom)) or isinstance(n, ast.arg) and n.annotation
            for n in ast.walk(fn)
        )
    )


def invocation(node, driver, receiver, task=None):
    if isinstance(node, ast.With):
        require(driver == "run_coro")
        require(len(node.items) == len(node.body) == 1 and node.items[0].optional_vars is None)
        require(
            ast.unparse(node.items[0].context_expr)
            in {
                f"pytest.raises({exc})"
                for exc in (
                    "ImportError",
                    "asyncio.CancelledError",
                    "MaxRetriesExceeded",
                    "asyncio.TimeoutError",
                )
            }
        )
        node = node.body[0]
    if isinstance(node, ast.Assign):
        name, node = assign(node)
        require(name in {"res", "result"})
    else:
        require(isinstance(node, ast.Expr))
        node = node.value
    require(isinstance(node, ast.Call) and ast.unparse(node.func) == driver and not node.keywords)
    (call,) = node.args
    require(isinstance(call, ast.Call))
    args = call.args
    if task:
        require(ast.unparse(call.func) == receiver + ".run" and ast.unparse(args[0]) == task)
        args = args[1:]
    else:
        require(ast.unparse(call.func) == receiver and not call.keywords)
    require(all(isinstance(a, ast.Constant) for a in args))
    require(
        all(k.arg == "foo" and isinstance(k.value, ast.Constant) for k in call.keywords)
        and len(call.keywords) <= 1
    )
    return dict(
        driver=span(node),
        call=span(call),
        receiver=receiver,
        arguments=[ast.unparse(n) for n in [*args, *call.keywords]],
    )


def decorated(seq):
    check(seq[:2], "import asyncio\n" + LOOP)
    seq = seq[2:]
    if matches(seq[:1], "count={'calls':0}"):
        seq = seq[1:]
    fn, mock, create, apply, drive = seq
    passive(fn, marked=True)
    check([mock], "on_retry=MagicMock()")
    factory, info = constructor(create, True)
    wrapped, call = assign(apply)
    require(len({fn.name, factory, wrapped}) == 3 and not {fn.name, factory, wrapped} & RESERVED)
    require(isinstance(call, ast.Call) and ast.unparse(call.func) == factory and not call.keywords)
    (mark,) = call.args
    require(
        isinstance(mark, ast.Call)
        and ast.unparse(mark.func) == "asyncio.coroutine"
        and not mark.keywords
    )
    (partial,) = mark.args
    require(
        isinstance(partial, ast.Call)
        and ast.unparse(partial.func) == "functools.partial"
        and not partial.keywords
    )
    target, *values = partial.args
    require(
        ast.unparse(target) == fn.name
        and values
        and all(isinstance(n, ast.Constant) for n in values)
    )
    return dict(
        **info,
        **invocation(drive, "loop.run_until_complete", wrapped),
        application=span(call),
        marker=span(mark),
        partial_site=span(partial),
        partial=[ast.unparse(v) for v in values],
        task=span(fn),
    )


def direct(seq):
    fn, create, loop, drive = seq
    passive(fn, coro=True)
    receiver, info = constructor(create, mock=False)
    require(receiver != fn.name and not {receiver, fn.name} & RESERVED)
    check([loop], LOOP)
    return dict(
        **info,
        **invocation(drive, "loop.run_until_complete", receiver, fn.name),
        task=span(fn),
        partial=[],
    )


def fixture(seq):
    # The fixture returns an async function. A local async def can replace
    # the fixture argument only without any other use of that name.
    parts = {}
    for n in seq[:-1]:
        if isinstance(n, ast.Assign):
            name, value = assign(n)
        else:
            require(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
            name = n.name
        require(name not in parts)
        if name == "task":
            require(
                isinstance(n, ast.Assign)
                and isinstance(value, ast.Call)
                and ast.unparse(value.func) == "coro"
                and len(value.args) == 1
                and not value.keywords
            )
            number(value.args[0])
        elif name == "coro":
            passive(n, coro=True)
        elif name == "evaluator":
            passive(n)
        elif name == "on_retry":
            check([n], "on_retry=MagicMock()")
        elif name == "retrier":
            require("on_retry" in parts)
            _, info = constructor(n, evaluator="evaluator" in parts)
        else:
            require(False)
        parts[name] = n
    (task,) = parts.keys() & {"task", "coro"}
    require("retrier" in parts)
    return dict(
        **info,
        **invocation(seq[-1], "run_coro", "retrier", task),
        task=span(parts[task]),
        partial=[],
    )


def context(snapshot, root, fn, seq):
    # Follow the checked relative import to the nested await, preserving
    # the two original call edges. The imported function is outside discovery.
    name = fn.name
    check(seq, f"from .async_retrier_context import {name}\n{name}(MagicMock,coro,run_coro)")
    path = "tests/async_retrier_context.py"
    require("tests/async_retrier_context/__init__.py" not in snapshot.files)
    imp, helper = body(ast.parse(snapshot.files[path]))
    check([imp], f"from {root} import AsyncRetrier, ConstantBackoff")
    require(helper.name == name)
    setup = function(helper, "MagicMock, coro, run_coro")
    check(setup[:1], "on_retry=MagicMock()")
    key, info = constructor(setup[1])
    require(key == "retrier")
    inner = setup[2]
    require(inner.name == "run_context")
    steps = function(inner, "", coro=True)
    check(
        steps,
        """assert (await retrier.__aenter__()) is retrier
try:
    await retrier.run(coro(10),2,4,foo='bar')
except Exception:
    await retrier.__aexit__(None,None,None)
else:
    raise AssertionError('must raise exception')""",
    )
    check(setup[3:4], "run_coro(run_context())")
    tail(setup[4:])
    call = steps[1].body[0].value.value
    return dict(
        **info,
        receiver="retrier",
        helper=path + "::" + name,
        helper_import=span(imp),
        delegate=span(seq[-1]),
        driver=span(setup[3]),
        call=span(call),
        arguments=[ast.unparse(n) for n in [*call.args[1:], *call.keywords]],
        task=span(call.args[0]),
        partial=[],
    )


def tail(stmts):
    require(all(isinstance(n, ast.Assert) for n in stmts))
    require(
        not any(
            isinstance(x, (ast.NamedExpr, ast.Yield, ast.YieldFrom))
            for n in stmts
            for x in ast.walk(n)
        )
    )


def trace(snapshot, root, scoped, name, lib):
    tests, meta = scoped
    fn = tests[name]
    mode = meta["mode"]
    args = dict(direct="", fixture="MagicMock, coro", decorated="MagicMock")[mode]
    seq = function(fn, args, decorators=[ast.unparse(d) for d in fn.decorator_list])
    while seq and isinstance(seq[-1], ast.Assert):
        tail([seq.pop()])
    if mode == "fixture":
        result = (
            context(snapshot, root, fn, seq) if isinstance(seq[0], ast.ImportFrom) else fixture(seq)
        )
    elif mode == "direct":
        result = direct(seq)
    else:
        result = decorated(seq)
    path = [lib["provider"] + "::AsyncRetrier.run"]
    if "helper" in result:
        path[:0] = [result["helper"], result["helper"] + ".run_context"]
    return dict(**lib, **meta, **result, path=path, test=span(fn))

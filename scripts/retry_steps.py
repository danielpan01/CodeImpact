"""Follow a single decorated binding through at most eight calls to the target."""

import ast

from scripts.postponed_imports import require, span
from scripts.retry_contracts import FUNCTIONS, check, function

MAX_STEPS = 8
HANDLERS = {"on_backoff": "backoffs", "on_success": "successes", "on_giveup": "giveups"}


def options(call, local, option, finite):
    require(isinstance(call, ast.Call) and ast.unparse(call.func) == local + ".on_exception")
    wait = "constant" if finite else "expo"
    require([ast.unparse(a) for a in call.args] == [local + "." + wait, "KeyError"])
    args = {x.arg: x.value for x in call.keywords}
    require(len(args) == len(call.keywords))
    allowed = {"max_tries", "jitter"}
    if option:
        allowed.add("raise_on_giveup")
    if finite:
        allowed.update(HANDLERS)
        allowed.add("interval")
    require(args.keys() <= allowed)
    require("jitter" not in args or ast.unparse(args["jitter"]) == "None")
    limit = None
    if "max_tries" in args:
        n = args["max_tries"]
        require(isinstance(n, ast.Constant) and type(n.value) is int and 1 <= n.value <= MAX_STEPS)
        limit = n.value
    flag = True
    if "raise_on_giveup" in args:
        n = args["raise_on_giveup"]
        require(isinstance(n, ast.Constant) and type(n.value) is bool)
        flag = n.value
    intervals = None
    if finite:
        require(all(ast.unparse(args[k]) == v + ".append" for k, v in HANDLERS.items()))
        interval = args["interval"]
        require(isinstance(interval, ast.Tuple) and len(interval.elts) < MAX_STEPS)
        require(
            all(
                isinstance(x, ast.Constant) and type(x.value) is int and 0 <= x.value <= 128
                for x in interval.elts
            )
        )
        intervals = [x.value for x in interval.elts]
    return dict(
        max_tries=limit,
        raise_on_giveup=flag,
        intervals=intervals,
        jitter="none" if "jitter" in args else "full",
        wait=wait,
    )


def simulate(opts, n, conditional):
    events = []
    for i in range(1, MAX_STEPS + 1):
        event = dict(attempt=i, prior_failures=i - 1)
        events.append(event)
        if n == i - 1:
            event["action"] = "success"
            return events, "return True"
        event["error"] = "KeyError"
        if i == opts["max_tries"]:
            event["action"] = "giveup"
            return events, "raise" if not conditional or opts["raise_on_giveup"] else "return None"
        waits = opts["intervals"]
        if waits is not None and i > len(waits):
            event["action"] = "exhausted"
            return events, "raise"
        delay = waits[i - 1] if waits is not None else 2 ** (i - 1)
        event.update(action="wait", seconds=[delay if opts["jitter"] == "none" else 0, delay])
    require(False)


def invoke(nodes, fn, coro, finite):
    stmt = nodes[0]
    if isinstance(stmt, ast.With):
        require(
            len(stmt.items) == 1
            and not stmt.items[0].optional_vars
            and ast.unparse(stmt.items[0].context_expr) == "pytest.raises(KeyError)"
            and len(stmt.body) == 1
        )
        stmt = stmt.body[0]
    if isinstance(stmt, ast.Assert):
        require(
            isinstance(stmt.test, ast.Compare)
            and len(stmt.test.ops) == 1
            and isinstance(stmt.test.ops[0], ast.Is)
            and ast.unparse(stmt.test.comparators[0]) == "True"
        )
        value = stmt.test.left
    else:
        require(isinstance(stmt, ast.Expr))
        value = stmt.value
    if coro:
        require(isinstance(value, ast.Await))
        value = value.value
    require(
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and value.func.id == fn.name
    )
    if finite:
        require(not value.args and not value.keywords)
        return span(value), None
    require(len(value.args) == 2 and ast.unparse(value.args[0]) == "log")
    require(
        not value.keywords
        or (
            len(value.keywords) == 1
            and ast.unparse(value.keywords[0]) == "foo='bar'"
            and fn.args.defaults
        )
    )
    n = value.args[1]
    require(isinstance(n, ast.Constant) and type(n.value) is int and 0 <= n.value <= 1000)
    return span(value), n.value


def trace(scope, name, contracts):
    local, binding, names = scope
    test = names[name]
    require(
        not any(
            isinstance(n, (ast.NamedExpr, ast.Yield, ast.YieldFrom, ast.Global, ast.Nonlocal))
            for n in ast.walk(test)
        )
    )
    require(isinstance(test, FUNCTIONS))
    coro = isinstance(test, ast.AsyncFunctionDef)
    contract = contracts[coro]
    steps = function(
        test, "monkeypatch", coro=coro, decorators=["pytest.mark.asyncio"] if coro else []
    )
    if coro:
        check(steps[:1], "monkeypatch.setattr('asyncio.sleep',_await_none)")
        check(function(names["_await_none"], "x", coro=True), "return None")
    else:
        check(steps[:1], "monkeypatch.setattr('time.sleep',lambda x:None)")
    steps = steps[1:]
    finite = isinstance(steps[0], ast.Assign)
    if finite:
        check(steps[:3], "backoffs=[]\ngiveups=[]\nsuccesses=[]")
        steps = steps[3:]
    fn, *remaining = steps
    require(
        isinstance(fn, FUNCTIONS)
        and isinstance(fn, ast.AsyncFunctionDef) == coro
        and not fn.returns
        and not fn.type_params
        and len(fn.decorator_list) == 1
    )
    require(
        not {local, fn.name}
        & {"pytest", "len", "KeyError", "monkeypatch", "log", "_await_none", *HANDLERS.values()}
        and fn.name != local
    )
    call = fn.decorator_list[0]
    opts = options(call, local, contract["option"], finite)
    if finite:
        require(ast.unparse(fn.args) == "")
        check(fn.body, "raise KeyError('foo')")
    else:
        require(ast.unparse(fn.args) in {"log, n", "log, n, foo=None"})
        check(
            fn.body,
            """if len(log)==n:
    return True
e=KeyError()
log.append(e)
raise e""",
        )
    invocation = None
    events = []
    outcome = "created"
    threshold = None
    if remaining:
        if not finite:
            check(remaining[:1], "log=[]")
            remaining = remaining[1:]
        invocation, threshold = invoke(remaining, fn, coro, finite)
        events, outcome = simulate(opts, threshold, contract["conditional"])
        if finite:
            check(
                remaining[1:],
                """assert len(backoffs)==3
assert len(giveups)==1
assert len(successes)==0""",
            )
        elif len(remaining) > 1:
            check(remaining[1:], "assert 3==len(log)")
    return dict(
        **contract,
        binding=binding,
        spelling=ast.unparse(call.func),
        factory=span(call),
        test=span(test),
        target=span(fn),
        bound=fn.name,
        invocation=invocation,
        awaited=coro and bool(invocation),
        threshold=threshold,
        steps=events,
        result=outcome,
        **opts,
    )

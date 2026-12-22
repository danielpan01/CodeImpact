"""Structural contracts for a small family of retry decorators.

The patterns below describe the MIT-licensed implementation in
datasets/returned-wrappers-v1/backoff.LICENSE. Only parse source as data.
"""

import ast
from copy import deepcopy
from functools import lru_cache

from scripts.postponed_imports import plain, require, span

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def body(node):
    return [x for x in node.body if not plain(x)]


def bounds(nodes):
    return [nodes[0].lineno, nodes[-1].end_lineno]


@lru_cache(maxsize=64)
def pattern(text):
    return tuple(ast.dump(x) for x in ast.parse(text).body)


def matches(nodes, text):
    return tuple(ast.dump(x) for x in nodes) == pattern(text)


def check(nodes, text):
    require(matches(nodes, text))


def function(node, signature, *, coro=False, decorators=()):
    require(isinstance(node, ast.AsyncFunctionDef if coro else ast.FunctionDef))
    require(not node.type_params and not node.returns)
    require([ast.unparse(x) for x in node.decorator_list] == list(decorators))
    require(ast.unparse(node.args) == signature)
    return body(node)


def loop(builder, coro, option):
    """Select one return value and prove the control flow around both exception exits."""
    flag = "raise_on_giveup, " if option else ""
    steps = function(
        builder,
        "target, wait_gen, exception, *, max_tries, max_time, jitter, giveup, "
        f"on_success, on_backoff, on_giveup, {flag}wait_gen_kwargs",
    )
    if coro:
        check(
            steps[:-2],
            """on_success = _ensure_coroutines(on_success)
on_backoff = _ensure_coroutines(on_backoff)
on_giveup = _ensure_coroutines(on_giveup)
giveup = _ensure_coroutine(giveup)
assert not asyncio.iscoroutinefunction(max_tries)
assert not asyncio.iscoroutinefunction(jitter)""",
        )
    else:
        require(len(steps) == 2)
    retry, ret = steps[-2:]
    check([ret], "return retry")
    require(isinstance(retry, FUNCTIONS) and retry.name == "retry")
    init = function(retry, "*args, **kwargs", coro=coro, decorators=["functools.wraps(target)"])
    check(
        init[:-1],
        """nonlocal max_tries, max_time
max_tries = _maybe_call(max_tries)
max_time = _maybe_call(max_time)
tries = 0
start = datetime.datetime.now()
wait = _init_wait_gen(wait_gen, wait_gen_kwargs)""",
    )
    repeat = init[-1]
    require(
        isinstance(repeat, ast.While) and ast.unparse(repeat.test) == "True" and not repeat.orelse
    )
    check(
        repeat.body[:-1],
        """tries += 1
elapsed = timedelta.total_seconds(datetime.datetime.now() - start)
details = {'target':target,'args':args,'kwargs':kwargs,'tries':tries,'elapsed':elapsed}""",
    )
    attempt = repeat.body[-1]
    require(isinstance(attempt, ast.Try) and not attempt.finalbody and len(attempt.handlers) == 1)
    prefix = "await " if coro else ""
    check(attempt.body, f"ret = {prefix}target(*args, **kwargs)")
    check(attempt.orelse, f"{prefix}_call_handlers(on_success, **details)\nreturn ret")
    catch = attempt.handlers[0]
    require(isinstance(catch.type, ast.Name) and catch.type.id == "exception" and catch.name == "e")
    pre = "giveup_result = await giveup(e)\n" if coro else ""
    check(
        catch.body[:-4],
        pre
        + """max_tries_exceeded = tries == max_tries
max_time_exceeded = max_time is not None and elapsed >= max_time""",
    )
    branch, wait, notify, sleep = catch.body[-4:]
    cond = "giveup_result" if coro else "giveup(e)"
    require(
        isinstance(branch, ast.If)
        and not branch.orelse
        and ast.unparse(branch.test) == cond + " or max_tries_exceeded or max_time_exceeded"
    )
    check(branch.body[:1], f"{prefix}_call_handlers(on_giveup, **details)")
    decision = branch.body[1:]
    conditional = not matches(decision, "raise")
    if conditional:
        require(option)
        check(decision, "if raise_on_giveup:\n    raise\nreturn None")
    check(
        [wait, notify, sleep],
        f"""try:
    seconds = _next_wait(wait, jitter, elapsed, max_time)
except StopIteration:
    {prefix}_call_handlers(on_giveup, **details)
    raise e
{prefix}_call_handlers(on_backoff, **details, wait=seconds)
{prefix}{"asyncio" if coro else "time"}.sleep(seconds)""",
    )
    return dict(
        wrapper=[retry.decorator_list[0].lineno, retry.end_lineno],
        builder=span(builder),
        returned=span(ret),
        invoke_target=span(attempt.body[0]),
        limit=span(branch.test),
        decision=bounds(decision),
        conditional=conditional,
        exhaustion=span(wait.handlers[0]),
        success=bounds(attempt.orelse),
        sleep=span(sleep),
        counter=span(repeat.body[0]),
        helper_sites={
            "_maybe_call": [span(init[1].value), span(init[2].value)],
            "_init_wait_gen": [span(init[5].value)],
            "_next_wait": [span(wait.body[0].value)],
        },
        predicate=span(decision[0].test) if conditional else None,
        reraised=span(decision[0].body[0]) if conditional else span(decision[0]),
        suppressed=span(decision[-1]) if conditional else None,
    )


def factory(fn):
    """Check the defaults, returned decorator, handler configuration and argument forwarding."""
    args = fn.args
    require(
        not args.posonlyargs
        and not args.defaults
        and not args.vararg
        and args.kwarg
        and args.kwarg.arg == "wait_gen_kwargs"
        and [x.arg for x in args.args] == ["wait_gen", "exception"]
    )
    names = [x.arg for x in args.kwonlyargs]
    option = "raise_on_giveup" in names
    require(
        names
        == [
            "max_tries",
            "max_time",
            "jitter",
            "giveup",
            "on_success",
            "on_backoff",
            "on_giveup",
            *(["raise_on_giveup"] if option else []),
            "logger",
            "backoff_log_level",
            "giveup_log_level",
        ]
    )
    require(all(args.kw_defaults))
    defaults = [ast.unparse(x) for x in args.kw_defaults]
    require(
        defaults
        == [
            "None",
            "None",
            "full_jitter",
            "lambda e: False",
            "None",
            "None",
            "None",
            *(["True"] if option else []),
            "'backoff'",
            "logging.INFO",
            "logging.ERROR",
        ]
    )
    parts = body(fn)
    require(len(parts) == 2)
    dec, ret = parts
    check([ret], "return decorate")
    require(isinstance(dec, ast.FunctionDef) and dec.name == "decorate")
    steps = function(dec, "target")
    check(
        steps[:-1],
        """nonlocal logger, on_success, on_backoff, on_giveup
logger = _prepare_logger(logger)
on_success = _config_handlers(on_success)
on_backoff = _config_handlers(on_backoff, default_handler=_log_backoff,
                              logger=logger, log_level=backoff_log_level)
on_giveup = _config_handlers(on_giveup, default_handler=_log_giveup,
                             logger=logger, log_level=giveup_log_level)
if asyncio.iscoroutinefunction(target):
    retry = _async.retry_exception
else:
    retry = _sync.retry_exception""",
    )
    passed = names[:-3] + ["wait_gen_kwargs"]
    check(
        steps[-1:],
        "return retry(target, wait_gen, exception, " + ", ".join(f"{n}={n}" for n in passed) + ")",
    )
    return dict(
        option=option,
        setup=span(steps[-1].value),
        dispatch=span(steps[-2]),
        factory_definition=span(fn),
        application=span(dec),
        factory_return=span(ret),
        option_site=span(steps[-1].value.keywords[-2]) if option else None,
    )


def helpers(functions, coro):
    """All handlers are built-in loggers or fresh list append methods."""

    def verify(name, signature, text, async_fn=False):
        check(function(functions[name], signature, coro=async_fn), text)

    verify("_maybe_call", "f, *args, **kwargs", "return f(*args, **kwargs) if callable(f) else f")
    verify(
        "_init_wait_gen",
        "wait_gen, wait_gen_kwargs",
        """kwargs = {k:_maybe_call(v) for k,v in wait_gen_kwargs.items()}
return wait_gen(**kwargs)""",
    )
    # Only None or the checked full jitter function, so no TypeError recovery.
    wait = function(functions["_next_wait"], "wait, jitter, elapsed, max_time")
    require(len(wait) == 4 and isinstance(wait[1], ast.Try))
    require(len(wait[1].handlers) == 1)
    # A binding in the recovery suite can change name resolution even on the normal path.
    check(
        wait[1].handlers[0].body,
        """warnings.warn(
    'Nullary jitter function signature is deprecated. Use unary signature '
    'accepting a wait value in seconds and returning a jittered version of it.',
    DeprecationWarning, stacklevel=2)
seconds = value + jitter()""",
    )
    require(wait[1].handlers[0].name is None)
    check(wait[0:1], "value = next(wait)")
    check(
        wait[1].body,
        "if jitter is not None:\n    seconds = jitter(value)\nelse:\n    seconds = value",
    )
    require(not wait[1].orelse and not wait[1].finalbody and len(wait[1].handlers) == 1)
    require(ast.unparse(wait[1].handlers[0].type or ast.Pass()) == "TypeError")
    check(
        wait[2:],
        "if max_time is not None:\n    seconds = min(seconds, max_time - elapsed)\nreturn seconds",
    )
    verify(
        "_prepare_logger",
        "logger",
        "if isinstance(logger, str):\n    logger = logging.getLogger(logger)\nreturn logger",
    )
    verify(
        "_config_handlers",
        "user_handlers, *, default_handler=None, logger=None, log_level=None",
        """handlers = []
if logger is not None:
    assert log_level is not None, "Log level is not specified"
    log_handler = functools.partial(default_handler, logger=logger, log_level=log_level)
    handlers.append(log_handler)
if user_handlers is None:
    return handlers
if hasattr(user_handlers, '__iter__'):
    handlers += list(user_handlers)
else:
    handlers.append(user_handlers)
return handlers""",
    )
    for name, msg, field in [
        ("_log_backoff", "Backing off %s(...) for %.1fs (%s)", "wait"),
        ("_log_giveup", "Giving up %s(...) after %d tries (%s)", "tries"),
    ]:
        verify(
            name,
            "details, logger, log_level",
            f"""msg = {msg!r}
log_args = [details['target'].__name__, details['{field}']]
exc_typ, exc, _ = sys.exc_info()
if exc is not None:
    exc_fmt = traceback.format_exception_only(exc_typ, exc)[-1]
    log_args.append(exc_fmt.rstrip('\\n'))
else:
    log_args.append(details['value'])
logger.log(log_level,msg,*log_args)""",
        )
    if coro:
        verify(
            "_ensure_coroutine",
            "coro_or_func",
            """if asyncio.iscoroutinefunction(coro_or_func):
    return coro_or_func
else:
    @functools.wraps(coro_or_func)
    async def f(*args, **kwargs):
        return coro_or_func(*args, **kwargs)
    return f""",
        )
        verify(
            "_ensure_coroutines",
            "coros_or_funcs",
            "return [_ensure_coroutine(f) for f in coros_or_funcs]",
        )
    first = "handlers, *, " if coro else "hdlrs, "
    end = (
        "for handler in handlers:\n    await handler(details)"
        if coro
        else "for hdlr in hdlrs:\n    hdlr(details)"
    )
    verify(
        "_call_handlers",
        first + "target, args, kwargs, tries, elapsed, **extra",
        """details = {'target':target,'args':args,'kwargs':kwargs,'tries':tries,'elapsed':elapsed}
details.update(extra)
"""
        + end,
        coro,
    )


def waits(functions):
    for name, args, text in [
        (
            "expo",
            "base=2, factor=1, max_value=None",
            """n=0
while True:
    a=factor*base**n
    if max_value is None or a<max_value:
        yield a
        n+=1
    else:
        yield max_value""",
        ),
        (
            "constant",
            "interval=1",
            """try:
    itr=iter(interval)
except TypeError:
    itr=itertools.repeat(interval)
for val in itr:
    yield val""",
        ),
        ("full_jitter", "value", "return random.uniform(0,value)"),
    ]:
        fn = functions[name]
        require(isinstance(fn, ast.FunctionDef))
        parameters = deepcopy(fn.args)
        for arg in parameters.args:
            arg.annotation = None
        require(ast.unparse(parameters) == args)
        check(body(fn), text)

"""Checked Backoff-style setup and retry storage, parsed separately on each side.

Patterns follow the MIT-licensed source in datasets/retry-wrappers-v1.
"""

import ast

from scripts.postponed_imports import require, span
from scripts.retry_bindings import IMPORTS, STDLIB, definitions
from scripts.retry_contracts import FUNCTIONS, body, check, function, helpers, waits


def dispatch(fn, root, legacy):
    steps = function(
        fn,
        "wait_gen, exception, max_tries=None, max_time=None, jitter=full_jitter, "
        "giveup=lambda e: False, on_success=None, on_backoff=None, on_giveup=None, "
        "logger='backoff', backoff_log_level=logging.INFO, giveup_log_level=logging.ERROR, "
        "**wait_gen_kwargs",
    )
    require(
        len(steps) == 2 and isinstance(steps[0], ast.FunctionDef) and steps[0].name == "decorate"
    )
    check(steps[1:], "return decorate")
    apply = function(steps[0], "target")
    suffix = "_" if legacy else ""
    handlers = f"""logger{suffix} = _prepare_logger(logger)
on_success{suffix} = _config_handlers(on_success)
on_backoff{suffix} = _config_handlers(on_backoff,_log_backoff,logger{suffix},backoff_log_level)
on_giveup_ = _config_handlers(on_giveup,_log_giveup,logger{suffix},giveup_log_level)
"""
    if legacy:
        setup = (
            handlers
            + f"""retry=None
if sys.version_info[:2] >= (3,5):
    import asyncio
    if asyncio.iscoroutinefunction(target):
        import {root}._async
        retry={root}._async.retry_exception
if retry is None:
    retry=_sync.retry_exception
"""
        )
    else:
        setup = (
            "nonlocal logger,on_success,on_backoff,on_giveup\n"
            + handlers
            + """if asyncio.iscoroutinefunction(target):
    retry=_async.retry_exception
else:
    retry=_sync.retry_exception
"""
        )
    check(
        apply,
        setup
        + f"""return retry(target,wait_gen,exception,max_tries,max_time,jitter,giveup,
                             on_success{suffix},on_backoff{suffix},on_giveup_,wait_gen_kwargs)""",
    )
    return dict(
        factory=span(fn),
        apply=span(steps[0]),
        forward=span(apply[-1]),
        dispatch=[apply[-3 if legacy else -2].lineno, apply[-2].end_lineno],
        lazy_async_import=span(apply[-3].body[1].body[0]) if legacy else None,
        legacy=legacy,
    )


def wrapper(fn, coro):
    stmts = function(
        fn,
        "target, wait_gen, exception, max_tries, max_time, jitter, giveup, "
        "on_success, on_backoff, on_giveup, wait_gen_kwargs",
    )
    if coro:
        check(
            stmts[:-2],
            """on_success=_ensure_coroutines(on_success)
on_backoff=_ensure_coroutines(on_backoff)
on_giveup=_ensure_coroutines(on_giveup)
giveup=_ensure_coroutine(giveup)
assert not asyncio.iscoroutinefunction(max_tries)
assert not asyncio.iscoroutinefunction(jitter)""",
        )
    require(
        (coro or len(stmts) == 2) and isinstance(stmts[-2], FUNCTIONS) and stmts[-2].name == "retry"
    )
    inner = stmts[-2]
    check(stmts[-1:], "return retry")
    seq = function(inner, "*args, **kwargs", coro=coro, decorators=["functools.wraps(target)"])
    cell = isinstance(seq[0], ast.Nonlocal)
    if cell:
        require(not coro)
        check(seq[:1], "nonlocal max_tries, max_time")
        seq = seq[1:]
    suffix = "" if cell else "_"
    prefix = "await " if coro else ""
    predicate = "giveup_result" if coro else "giveup(e)"
    test = "giveup_result = await giveup(e)\n        " if coro else ""
    check(
        seq,
        f"""max_tries{suffix}=_maybe_call(max_tries)
max_time{suffix}=_maybe_call(max_time)
tries=0
start=datetime.datetime.now()
wait=_init_wait_gen(wait_gen, wait_gen_kwargs)
while True:
    tries+=1
    elapsed=timedelta.total_seconds(datetime.datetime.now()-start)
    details=(target,args,kwargs,tries,elapsed)
    try:
        ret={prefix}target(*args,**kwargs)
    except exception as e:
        {test}max_tries_exceeded=tries==max_tries{suffix}
        max_time_exceeded=max_time{suffix} is not None and elapsed>=max_time{suffix}
        if {predicate} or max_tries_exceeded or max_time_exceeded:
            {prefix}_call_handlers(on_giveup,*details)
            raise
        try:
            seconds=_next_wait(wait,jitter,elapsed,max_time{suffix})
        except StopIteration:
            {prefix}_call_handlers(on_giveup,*details)
            raise e
        {prefix}_call_handlers(on_backoff,*details,wait=seconds)
        {prefix}{"asyncio" if coro else "time"}.sleep(seconds)
    else:
        {prefix}_call_handlers(on_success,*details)
        return ret""",
    )
    loop = seq[-1]
    handler = loop.body[-1].handlers[0].body
    return dict(
        storage="cell" if cell else "local",
        builder=span(fn),
        definition=[inner.decorator_list[0].lineno, inner.end_lineno],
        returned=span(stmts[-1]),
        assignments=[span(n) for n in seq[:2]],
        loop=span(loop),
        comparisons=[span(n) for n in handler[-6:-4]],
        target_call=span(loop.body[-1].body[0]),
        nonlocal_site=span(inner.body[0]) if cell else None,
    )


def support(common, legacy, sync, asynchronous):
    # Adapt only the checked calling conventions to the previous helper verifier.
    config = common["_config_handlers"]
    function(config, "user_handlers, default_handler=None, logger=None, log_level=None")
    config.args = (
        ast.parse(
            "def config(user_handlers, *, default_handler=None, logger=None, log_level=None): pass"
        )
        .body[0]
        .args
    )
    if legacy:
        logger = common["_prepare_logger"]
        check(
            logger.body,
            "if isinstance(logger, basestring):\n"
            "    logger = logging.getLogger(logger)\nreturn logger",
        )
        logger.body[0].test.args[1].id = "str"
    helpers(common | sync, False)
    # This release passes positional details to both handler loops.
    handler = asynchronous["_call_handlers"]
    statements = function(
        handler, "hdlrs, target, args, kwargs, tries, elapsed, **extra", coro=True
    )
    check(statements[-1:], "for hdlr in hdlrs:\n    await hdlr(details)")
    check(
        statements[:-1],
        """details={'target':target,'args':args,'kwargs':kwargs,'tries':tries,'elapsed':elapsed}
details.update(extra)""",
    )
    for name, signature, expected in [
        (
            "_ensure_coroutines",
            "coros_or_funcs",
            "return [_ensure_coroutine(f) for f in coros_or_funcs]",
        ),
        (
            "_ensure_coroutine",
            "coro_or_func",
            """if asyncio.iscoroutinefunction(coro_or_func):
    return coro_or_func
else:
    @functools.wraps(coro_or_func)
    async def f(*args, **kwargs):
        return coro_or_func(*args, **kwargs)
    return f""",
        ),
    ]:
        check(function(asynchronous[name], signature), expected)


def library(snapshot, root):
    files = snapshot.files
    require(root.isidentifier() and root not in STDLIB | {"tests", "__future__", "retry", "target"})
    for path in files:
        parts = path.removesuffix(".py").split("/")
        require(not set(parts) & (STDLIB | {"conftest", "__future__"}))
        if root in parts:
            require(len(parts) == 2 and parts[0] == root)

    def read(stem):
        return body(ast.parse(files[f"{root}/{stem}.py"]))

    init = read("__init__")
    check(
        init[:6],
        f"""import sys
import warnings
from {root}._decorator import on_predicate,on_exception
from {root}._jitter import full_jitter,random_jitter
from {root}._wait_gen import constant,expo,fibo
__all__=['on_predicate','on_exception','constant','expo','fibo','full_jitter','random_jitter']""",
    )
    require(
        isinstance(init[6], ast.Assign)
        and len(init[6].targets) == 1
        and ast.unparse(init[6].targets[0]) == "__version__"
        and isinstance(init[6].value, ast.Constant)
    )
    if init[7:]:
        check(
            init[7:],
            """if sys.version_info[0]<3:
    warnings.warn("Python 2.7 support is deprecated and will be dropped in the next release",
                  DeprecationWarning)""",
        )
    dec = read("_decorator")
    legacy = isinstance(dec[0], ast.ImportFrom)
    prologue = (
        "from __future__ import unicode_literals\nimport logging\nimport operator\nimport sys"
        if legacy
        else "import asyncio\nimport logging\nimport operator"
    )
    check(
        dec[:-2],
        f"""{prologue}
from {root}._common import _prepare_logger,_config_handlers,_log_backoff,_log_giveup
from {root}._jitter import full_jitter
from {root} import {"_sync" if legacy else "_async, _sync"}""",
    )
    factories = definitions(dec[-2:], ["on_predicate", "on_exception"])
    setup = dispatch(factories["on_exception"], root, legacy)
    common = read("_common")
    header = IMPORTS["_common"]
    if legacy:
        header = header.replace(
            "_logger =", "try:\n    basestring\nexcept NameError:\n    basestring=str\n_logger ="
        )
    check(common[:-7], header)
    shared = definitions(
        common[-7:],
        [
            "_maybe_call",
            "_init_wait_gen",
            "_next_wait",
            "_prepare_logger",
            "_config_handlers",
            "_log_backoff",
            "_log_giveup",
        ],
    )
    generators = read("_wait_gen")
    jitter = read("_jitter")
    check(generators[:1], "import itertools")
    check(jitter[:1], "import random")
    waits(
        definitions(generators[1:], ["expo", "fibo", "constant"])
        | definitions(jitter[1:], ["random_jitter", "full_jitter"])
    )
    groups = {}
    for coro, stem in [(False, "_sync"), (True, "_async")]:
        module = read(stem)
        check(module[:5], IMPORTS[stem].replace("ROOT", root))
        names = ["_call_handlers", "retry_predicate", "retry_exception"]
        if coro:
            names += ["_ensure_coroutine", "_ensure_coroutines"]
        groups[coro] = definitions(module[5:], names)
    support(shared, legacy, groups[False], groups[True])
    return {
        coro: dict(
            **setup,
            **wrapper(group["retry_exception"], coro),
            root=root,
            provider=root + ("/_async.py" if coro else "/_sync.py"),
            export=span(init[2]),
            generator_export=span(init[4]),
            builder_import=span(dec[-3]) if not (legacy and coro) else None,
            maybe_call=span(shared["_maybe_call"]),
        )
        for coro, group in groups.items()
    }

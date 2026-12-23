"""First failed await and two policy result protocols, checked independently.

Structural contracts describe the MIT provider in datasets/async-dispatch-v1.
All inputs are syntax trees. No target code is imported or executed.
"""

import ast

from scripts.postponed_imports import require, span
from scripts.retry_contracts import body, check, matches

EXTERNAL = {
    "inspect",
    "typing",
    "typing_extensions",
    "sys",
    "time",
    "asyncio",
    "warnings",
    "pytest",
}
TARGET = "/retry.py::perform"
WRAPPED = "/retry.py::retry.wrapper.wrapped"

# Explicit shapes also check the evaluated type expressions, defaults and
# module initialization. The annotation edit alone never proves a policy call.
HEADER = """
import sys
from typing import Tuple, Union, Callable, {await_type}, Optional, TypeVar
if sys.version_info >= (3,10):
    from typing import ParamSpec
    PS = ParamSpec("PS")
else:
    from typing_extensions import ParamSpec
    PS = ParamSpec("PS")
import warnings
import inspect
import asyncio
import time
class RetryInfo:
    __slots__ = ('fails','exception','since')
    fails: int
    exception: Exception
    since: float
    def __init__(self, fails: int, exception: Exception, since: float) -> None:
        self.fails = fails
        self.exception = exception
        self.since = since
    def update(self, exception: Exception) -> 'RetryInfo':
        return RetryInfo(self.fails + 1, exception, self.since)
RetryPolicyStrategy = Tuple[bool, Union[int, float]]
{policy}
BeforeRetryRT = Optional[{hook}]
BeforeRetry = Callable[[RetryInfo], BeforeRetryRT]
ParamRetryPolicy = Union[RetryPolicy, str]
ParamBeforeRetry = Union[BeforeRetry, str]
Exceptions = Tuple[Exception,...]
ExceptionsOrException = Union[Exceptions, Exception]
T = TypeVar('T', RetryPolicy, BeforeRetry)
RT = TypeVar('RT')
TargetFunction = Callable[PS, {target}]
async def await_coro(coro: BeforeRetryRT) -> None:
    if inspect.isawaitable(coro):
        await coro
"""
LEGACY = HEADER.format(
    await_type="Coroutine",
    policy="RetryPolicy = Callable[[RetryInfo], RetryPolicyStrategy]",
    hook="Coroutine[None,None,None]",
    target="Coroutine[None,None,RT]",
)
CURRENT = HEADER.format(
    await_type="Awaitable",
    policy="""RetryPolicyRT = Union[RetryPolicyStrategy, Awaitable[RetryPolicyStrategy]]
RetryPolicy = Callable[[RetryInfo], RetryPolicyRT]""",
    hook="Awaitable[None]",
    target="Awaitable[RT]",
)
PERFORM = """
async def perform(fn: TargetFunction[PS,RT], retry_policy: RetryPolicy,
                  before_retry: Optional[BeforeRetry], *args: PS.args, **kwargs: PS.kwargs) -> RT:
    info = None
    while True:
        try:
            return await fn(*args, **kwargs)
        except Exception as fne:
            if info is None:
                info = RetryInfo(1, fne, time.monotonic())
            else:
                info = info.update(fne)
            try:
                {decision}
            except Exception as pe:
                warn('retry_policy', pe)
                raise pe
            if abandon:
                raise fne
            if before_retry is not None:
                try:
                    await await_coro(before_retry(info))
                except Exception as be:
                    warn('before_retry', be)
                    raise be
            if delay > 0:
                await asyncio.sleep(delay)
"""
PLAIN = "abandon, delay = retry_policy(info)"
INSPECTED = """retry_policy_rt = retry_policy(info)
                abandon, delay = (await retry_policy_rt
                                  if inspect.isawaitable(retry_policy_rt)
                                  else retry_policy_rt)"""
FACTORY = """
def retry(retry_policy: ParamRetryPolicy,
          before_retry: Optional[ParamBeforeRetry]=None
          ) -> Callable[[TargetFunction[PS,RT]], TargetFunction[PS,RT]]:
    def wrapper(fn: TargetFunction[PS,RT]) -> TargetFunction[PS,RT]:
        async def wrapped(*args: PS.args, **kwargs: PS.kwargs) -> RT:
            return await perform(fn, get_method(retry_policy,args,'retry_policy'),
                get_method(before_retry,args,'before_retry') if before_retry is not None else None,
                *args, **kwargs)
        return wrapped
    return wrapper
"""


def provider(snapshot, root):
    require(root.isidentifier() and root not in EXTERNAL | {"test", "tests", "conftest"})
    for path in snapshot.files:
        parts = path.removesuffix(".py").split("/")
        require(not (EXTERNAL | {"conftest"}) & set(parts))
        if root in parts:
            require(path in {root + "/retry.py", root + "/__init__.py"})

    def module(name):
        return body(ast.parse(snapshot.files[root + "/" + name + ".py"]))

    version, export = module("__init__")
    require(
        isinstance(version, ast.Assign)
        and len(version.targets) == 1
        and ast.unparse(version.targets[0]) == "__version__"
        and isinstance(version.value, ast.Constant)
    )
    check(
        [export],
        "from .retry import retry, RetryPolicy, RetryPolicyStrategy, BeforeRetry, RetryInfo",
    )
    *prefix, warning, perform, lookup, factory = module("retry")
    # Remove docstrings without erasing any executable statements.
    for node in [*prefix, factory]:
        for part in ast.walk(node):
            if isinstance(part, ast.FunctionDef):
                part.body = body(part)
    require(matches(prefix, LEGACY) or matches(prefix, CURRENT))
    # warn's body is not reached before the decision.
    require(
        isinstance(warning, ast.FunctionDef)
        and warning.name == "warn"
        and not (warning.decorator_list or warning.returns or warning.type_params)
        and ast.unparse(warning.args) == "method_name: str, exception: Exception"
    )
    check([factory], FACTORY)
    require(
        isinstance(lookup, ast.FunctionDef)
        and lookup.name == "get_method"
        and not (lookup.decorator_list or lookup.type_params)
        and ast.unparse(lookup.args) == "target: Union[T, str], args: Tuple, name: str"
        and ast.unparse(lookup.returns) == "T"
    )
    first, empty, local, final = body(lookup)
    check([first], "if not isinstance(target,str): return target")
    check([local, final], "self=args[0]\nreturn getattr(self,target)")
    require(
        isinstance(empty, ast.If)
        and ast.unparse(empty.test) == "len(args) == 0"
        and not empty.orelse
    )
    (invalid,) = empty.body
    require(
        isinstance(invalid, ast.Raise)
        and invalid.cause is None
        and isinstance(invalid.exc, ast.Call)
        and ast.unparse(invalid.exc.func) == "RuntimeError"
        and not invalid.exc.keywords
    )
    (message,) = invalid.exc.args
    require(
        isinstance(message, ast.JoinedStr)
        and all(
            isinstance(x, ast.Constant)
            or (
                isinstance(x, ast.FormattedValue)
                and ast.unparse(x.value) in {"name", "target"}
                and x.conversion == -1
                and x.format_spec is None
            )
            for x in message.values
        )
    )
    modern = matches([perform], PERFORM.format(decision=INSPECTED))
    require(modern or matches([perform], PERFORM.format(decision=PLAIN)))
    wrapped = factory.body[0].body[0]
    dispatch = wrapped.body[0].value.value
    attempt = perform.body[1].body[0]
    info, decision = attempt.handlers[0].body[:2]
    stmts = decision.body
    return dict(
        path=[root + WRAPPED, root + TARGET],
        export=span(export),
        factory=span(factory),
        definition=span(wrapped),
        dispatch=span(dispatch),
        lookup=span(dispatch.args[1]),
        lookups=[span(dispatch.args[1]), span(dispatch.args[2].body)],
        lookup_definition=span(lookup),
        lookup_failure=span(empty.body[0]),
        target=span(perform),
        attempt=span(attempt.body[0].value),
        info=span(info.body[0]),
        modern=modern,
        invoke=span(stmts[0].value),
        unpack=span(stmts[-1]),
        inspect=span(stmts[-1].value.test) if modern else None,
        wait=span(stmts[-1].value.body) if modern else None,
    )

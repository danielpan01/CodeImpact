"""Check bindings up to argument binding at an awaited timeout call.

The small structural contracts follow the MIT library in
datasets/retry-cells-v1/riprova.LICENSE. Never execute a client or library.
"""

import ast

from scripts.postponed_imports import require, span
from scripts.retry_contracts import FUNCTIONS, body, check, function

VERSIONS = ((3, 9), (3, 10))
EXTERNAL = {
    "sys",
    "functools",
    "asyncio",
    "abc",
    "six",
    "random",
    "time",
    "pytest",
    "unittest",
    "mock",
}
TARGET = "/async_retrier.py::AsyncRetrier.run"


def methods(cls, name, base, *, attributes=""):
    require(
        isinstance(cls, ast.ClassDef)
        and cls.name == name
        and not (cls.decorator_list or cls.keywords or cls.type_params)
    )
    require([ast.unparse(n) for n in cls.bases] == [base])
    statements = body(cls)
    count = len(attributes.splitlines())
    check(statements[:count], attributes)
    result = {}
    for n in statements[count:]:
        require(isinstance(n, FUNCTIONS) and not (n.returns or n.type_params))
        require(not any(isinstance(x, ast.arg) and x.annotation for x in ast.walk(n.args)))
        require(
            all(
                x is None or isinstance(x, ast.Constant) or ast.unparse(x) == "15 * 60"
                for x in [*n.args.defaults, *n.args.kw_defaults]
            )
        )
        dec = [ast.unparse(d) for d in n.decorator_list]
        require(
            not dec
            or (name == "Backoff" and dec == ["abc.abstractmethod"] and n.name in {"reset", "next"})
            or (
                name == "ErrorWhitelist"
                and n.name == "errors"
                and dec in (["property"], ["errors.setter"])
            )
            or (
                name in {"ExponentialBackOff", "FibonacciBackoff"}
                and dec == ["property"]
                and n.name in {"elapsed", "interval"}
            )
        )
        require(n.name not in result or dec == ["errors.setter"])
        require(
            not n.name.startswith("__")
            or n.name in {"__init__", "__enter__", "__exit__", "__aenter__", "__aexit__"}
        )
        result[n.name] = n
    return result


def dependencies(read):
    # Static exports, including the only accepted wildcard and its complete __all__.
    init = read("__init__")
    check(
        init[:7],
        """from .retry import retry
from .retrier import Retrier
from .backoff import Backoff
from .errors import ErrorWhitelist, ErrorBlacklist, add_whitelist_error
from .strategies import *
from .async_retrier import AsyncRetrier
from .exceptions import RetryError, MaxRetriesExceeded, RetryTimeoutError, NotRetriableError""",
    )
    for n, key in zip(
        init[7:], ("__author__", "__license__", "__version__", "__all__"), strict=True
    ):
        require(
            isinstance(n, ast.Assign) and len(n.targets) == 1 and ast.unparse(n.targets[0]) == key
        )
        require(all(isinstance(x, (ast.Constant, ast.Tuple, ast.Load)) for x in ast.walk(n.value)))
    check(
        read("strategies/__init__"),
        """from .constant import ConstantBackoff
from .fibonacci import FibonacciBackoff
from .exponential import ExponentialBackOff
__all__=('ConstantBackoff','FibonacciBackoff','ExponentialBackOff')""",
    )
    abc = read("backoff")
    check(abc[:-1], "import abc\nfrom six import with_metaclass")
    require(
        methods(
            abc[-1], "Backoff", "with_metaclass(abc.ABCMeta, object)", attributes="STOP=-1"
        ).keys()
        == {"reset", "next"}
    )
    strategies = {}
    for module, name in [
        ("exponential", "ExponentialBackOff"),
        ("fibonacci", "FibonacciBackoff"),
        ("constant", "ConstantBackoff"),
    ]:
        nodes = read("strategies/" + module)
        header = "import time\nimport random\n" if module == "exponential" else ""
        check(
            nodes[:-1],
            header + "from ..backoff import Backoff\nfrom ..constants import INT_ERROR, POS_ERROR",
        )
        strategy = methods(nodes[-1], name, "Backoff")
        require({"next", "reset"} <= strategy.keys())
        strategies[module] = strategy
    strategy = strategies["constant"]
    check(
        function(strategy["__init__"], "self, interval=0.1, retries=10"),
        """assert isinstance(retries,int), INT_ERROR.format('retries')
assert isinstance(interval,(int,float)),INT_ERROR.format('interval')
assert retries>=0,POS_ERROR.format('retries')
assert interval>=0,POS_ERROR.format('interval')
self.retries=retries
self.pending_retries=retries
self.interval=interval""",
    )
    check(function(strategy["reset"], "self"), "self.pending_retries=self.retries")
    exc = read("exceptions")
    for cls, name, base in zip(
        exc,
        ("RetryError", "MaxRetriesExceeded", "RetryTimeoutError", "NotRetriableError"),
        ("Exception", "RetryError", "RetryError", "Exception"),
        strict=True,
    ):
        methods(
            cls, name, base, attributes="__retry__ = False" if name == "NotRetriableError" else ""
        )
    errors = read("errors")
    check(errors[:1], "from .exceptions import NotRetriableError")
    require(len(errors) == 4 and errors[3].name == "add_whitelist_error")
    function(errors[3], "*errors")
    whitelist = methods(
        errors[1],
        "ErrorWhitelist",
        "object",
        attributes="WHITELIST=set([SystemExit,IndexError,ImportError,SyntaxError,ReferenceError,KeyboardInterrupt,NotRetriableError])",
    )
    check(
        function(whitelist["__init__"], "self, errors=None"),
        "self._list=set(errors if errors else ErrorWhitelist.WHITELIST.copy())",
    )
    methods(errors[2], "ErrorBlacklist", "ErrorWhitelist")
    retrier = read("retrier")
    check(
        retrier[:-1],
        """import time
from six import raise_from
from .backoff import Backoff
from .errors import ErrorWhitelist
from .strategies import ConstantBackoff
from .exceptions import MaxRetriesExceeded, RetryError, RetryTimeoutError""",
    )
    base = methods(retrier[-1], "Retrier", "object", attributes="whitelist=None\nblacklist=None")
    require("is_whitelisted_error" in base)
    return dict(export=span(init[5]), retry_export=span(init[0]), reset=span(strategy["reset"]))


def factory(nodes):
    check(
        nodes[:-2],
        """import functools
from .constants import PY_34
from .retrier import Retrier
if PY_34:
    import asyncio
    from .async_retrier import AsyncRetrier
else:
    asyncio,AsyncRetrier,partial=None,None,None""",
    )
    require(nodes[-2].name == "iscallable" and nodes[-1].name == "retry")
    check(
        function(nodes[-2], "x"),
        "return any([hasattr(x,'__call__'), asyncio and asyncio.iscoroutinefunction(x)])",
    )
    dec, ret = function(
        nodes[-1],
        "timeout=0, backoff=None, evaluator=None, error_evaluator=None, on_retry=None, **kw",
    )
    check([ret], "return decorator(timeout,False) if iscallable(timeout) else decorator")
    require(dec.name == "decorator")
    steps = function(dec, "fn, decorated=True")
    check(
        steps[:-2],
        """if not iscallable(fn):
    raise TypeError('first argument must a coroutine function, a function or a method.')
RetrierClass=AsyncRetrier if asyncio and asyncio.iscoroutinefunction(fn) else Retrier
_timeout=timeout if decorated else 0""",
    )
    wrapper = steps[-2]
    require(wrapper.name == "wrapper")
    check(steps[-1:], "return wrapper")
    invoke = function(wrapper, "*args, **_kw", decorators=["functools.wraps(fn)"])
    check(
        invoke,
        """retrier=RetrierClass(backoff=backoff,timeout=_timeout,evaluator=evaluator,error_evaluator=error_evaluator,on_retry=on_retry,**kw)
return retrier.run(fn,*args,**_kw)""",
    )
    return dict(
        factory=span(nodes[-1]),
        selection=span(steps[1]),
        constructor=span(invoke[0]),
        forwarded=span(invoke[1]),
        wrapper=span(wrapper),
    )


def library(snapshot, root, version):
    require(
        version in VERSIONS and root.isidentifier() and root not in EXTERNAL | {"tests", "conftest"}
    )
    for path in snapshot.files:
        parts = path.removesuffix(".py").split("/")
        require(not EXTERNAL.intersection(parts))
        if parts[0] == root and parts[-1] == "__init__":
            require(parts[1:-1] in ([], ["strategies"]))
        if root in parts:
            require(parts[0] == root and len(parts) > 1 and parts.count(root) == 1)
        if "conftest" in parts:
            require(path == "tests/conftest.py")

    def read(module):
        return body(ast.parse(snapshot.files[root + "/" + module + ".py"]))

    exports = dependencies(read)
    flags = read("constants")
    check(flags[:3], "import sys\nPY_34=sys.version_info>=(3,4)\nPY_35=sys.version_info>=(3,5)")
    guarded = len(flags) == 6
    if guarded:
        check(flags[3:4], "PY_310=sys.version_info>=(3,10)")
    check(
        flags[4 if guarded else 3 :],
        """INT_ERROR='{} param must be an int'
POS_ERROR='{} param must be a positive number'""",
    )
    dispatch = factory(read("retry"))
    nodes = read("async_retrier")
    check(
        nodes[:-1],
        """import asyncio
from six import raise_from
from .backoff import Backoff
from .retrier import Retrier
from .errors import ErrorWhitelist
from .strategies import ConstantBackoff
from .exceptions import MaxRetriesExceeded, RetryError"""
        + (f"\nfrom {root}.constants import PY_310" if guarded else ""),
    )
    members = methods(
        nodes[-1], "AsyncRetrier", "Retrier", attributes="whitelist=None\nblacklist=None"
    )
    init = members["__init__"]
    check(
        function(
            init,
            "self, timeout=None, backoff=None, evaluator=None, error_evaluator=None, "
            "on_retry=None, sleep_coro=None, loop=None",
        ),
        """if timeout is not None:
    assert isinstance(timeout,(int,float)), 'timeout must be number'
    assert timeout>=0,'timeout cannot be a negative number'
self.loop=loop or asyncio.get_event_loop()
self.attempts=0
self.error=None
self.timeout=timeout or None
self.evaluator=asyncio.coroutine(evaluator) if evaluator else None
self.error_evaluator=error_evaluator or self.is_whitelisted_error
self.on_retry=asyncio.coroutine(on_retry) if on_retry else None
self.backoff=backoff or ConstantBackoff()
self.sleep=sleep_coro or asyncio.sleep
self.whitelist=AsyncRetrier.blacklist or AsyncRetrier.whitelist or ErrorWhitelist()""",
    )
    check(function(members["__aenter__"], "self", coro=True), "return self")
    inner = members["_run"]
    function(inner, "self, coro, *args, **kw", coro=True)
    require(not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(inner)))
    run = members["run"]
    seq = function(run, "self, coro, *args, **kw", coro=True)
    check(
        seq[:-1],
        """if not asyncio.iscoroutinefunction(coro):
    raise TypeError('coro param must be a coroutine function')
self.backoff.reset()
self.error=None
self.attempts=0""",
    )
    old = "return await asyncio.wait_for(self._run(coro,*args,**kw),self.timeout,loop=self.loop)"
    new = "return await asyncio.wait_for(self._run(coro,*args,**kw),self.timeout)"
    tail = seq[-1]
    modern = guarded and version >= (3, 10)
    if guarded:
        check([tail], f"if PY_310:\n    {new}\nelse:\n    {old}")
        reached = (tail.body if modern else tail.orelse)[0]
    else:
        check([tail], old)
        reached = tail
    rejected = not modern and version >= (3, 10)
    return dict(
        **exports,
        dispatch=dispatch,
        version=list(version),
        guard=span(flags[3]) if guarded else None,
        guard_import=span(nodes[-2]) if guarded else None,
        branch=span(tail.test) if guarded else None,
        provider=root + "/async_retrier.py",
        definition=span(run),
        init=span(init),
        timeout_write=span(body(init)[4]),
        operation=span(reached.value.value),
        loop_keyword=not modern,
        binding="invalid_keyword" if rejected else "accepted",
        inner_started=False if rejected else None,
    )

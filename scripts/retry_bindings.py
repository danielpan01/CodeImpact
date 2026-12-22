"""Validate eager bindings before following either retry builder."""

import ast
from pathlib import PurePosixPath

from scripts.postponed_imports import require, span
from scripts.retry_contracts import FUNCTIONS, body, check, factory, helpers, loop, waits

IMPORTS = {
    "_common": """import functools
import logging
import sys
import traceback
import warnings
_logger = logging.getLogger('backoff')
_logger.addHandler(logging.NullHandler())
_logger.setLevel(logging.INFO)""",
    "_decorator": """import asyncio
import logging
import operator
from typing import Any, Callable, Optional, Type
from ROOT._common import _prepare_logger, _config_handlers, _log_backoff, _log_giveup
from ROOT._jitter import full_jitter
from ROOT import _async, _sync
from ROOT._typing import (_CallableT, _Handler, _Jitterer, _MaybeCallable,
    _MaybeLogger, _MaybeSequence, _Predicate, _WaitGenerator)""",
    "_wait_gen": """import itertools
from typing import Generator, Iterable, Optional, Union""",
    "_jitter": "import random",
    "_typing": """import logging
from typing import Any, Callable, Dict, Generator, Sequence, Union, TypeVar
T = TypeVar('T')
_CallableT = TypeVar('_CallableT', bound=Callable[..., Any])
_Handler = Callable[[Dict[str, Any]], None]
_Jitterer = Callable[[float], float]
_MaybeCallable = Union[T, Callable[[], T]]
_MaybeLogger = Union[str, logging.Logger]
_MaybeSequence = Union[T, Sequence[T]]
_Predicate = Callable[[T], bool]
_WaitGenerator = Callable[..., Generator[float, None, None]]""",
    **{
        key: f"""import datetime
import functools
import {lib}
from datetime import timedelta
from ROOT._common import _init_wait_gen, _maybe_call, _next_wait"""
        for key, lib in [("_async", "asyncio"), ("_sync", "time")]
    },
}
STDLIB = set(
    (
        "functools logging sys traceback warnings typing datetime time asyncio operator "
        "itertools random collections pytest re threading unittest"
    ).split()
)
TYPES = set(
    (
        "Any Callable Optional Type Generator Iterable Union int bool float Exception "
        "_WaitGenerator _MaybeSequence _MaybeCallable _Handler _Jitterer _Predicate "
        "_MaybeLogger _CallableT"
    ).split()
)


def definitions(nodes, names):
    """Accept only the expected definitions, with passive annotations and defaults."""
    require(len(nodes) == len(names) and all(isinstance(n, FUNCTIONS) for n in nodes))
    require({n.name for n in nodes} == set(names))
    for fn in nodes:
        require(not fn.decorator_list and not fn.type_params)
        for x in [fn.returns, *(n.annotation for n in ast.walk(fn.args) if isinstance(n, ast.arg))]:
            if x:
                require(
                    all(
                        isinstance(k, (ast.Subscript, ast.Load, ast.Constant, ast.Tuple, ast.List))
                        or isinstance(k, ast.Name)
                        and k.id in TYPES
                        for k in ast.walk(x)
                    )
                )
        for value in [*fn.args.defaults, *fn.args.kw_defaults]:
            require(
                value is None
                or isinstance(value, ast.Constant)
                or ast.unparse(value)
                in {
                    "operator.not_",
                    "full_jitter",
                    "lambda e: False",
                    "logging.INFO",
                    "logging.ERROR",
                }
            )
    return {n.name: n for n in nodes}


def provider(snapshot, root):
    files = snapshot.files
    require(
        root.isidentifier() and root not in STDLIB | {"tests", "KeyError", "len", "monkeypatch"}
    )
    for path in files:
        parts = PurePosixPath(path.removesuffix(".py")).parts
        require(not set(parts) & (STDLIB | {"conftest"}))
        if root in parts:
            require(len(parts) == 2 and parts[0] == root)

    def read(name):
        return body(ast.parse(files[f"{root}/{name}.py"]))

    init = read("__init__")
    check(
        init[:3],
        f"""from {root}._decorator import on_predicate, on_exception
from {root}._jitter import full_jitter, random_jitter
from {root}._wait_gen import constant, expo, fibo""",
    )
    require(len(init) in (3, 4, 5))
    if len(init) > 3:
        check(
            [init[3]],
            "__all__=['on_predicate','on_exception','constant','expo','fibo','full_jitter','random_jitter']",
        )
    if len(init) == 5:
        require(
            isinstance(init[4], ast.Assign)
            and isinstance(init[4].value, ast.Constant)
            and len(init[4].targets) == 1
            and ast.unparse(init[4].targets[0]) == "__version__"
        )
    groups = {}
    for name, text in IMPORTS.items():
        rows = read(name)
        start = next((i for i, x in enumerate(rows) if isinstance(x, FUNCTIONS)), len(rows))
        check(rows[:start], text.replace("ROOT", root))
        groups[name] = rows[start:]
        if name == "_decorator":
            dispatch = span(rows[6])
    require(not groups["_typing"])
    funcs = definitions(groups["_decorator"], ["on_predicate", "on_exception"])
    require(isinstance(funcs["on_exception"], ast.FunctionDef))
    data = factory(funcs["on_exception"])
    common = definitions(
        groups["_common"],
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
    generators = definitions(groups["_wait_gen"], ["constant", "expo", "fibo"])
    jitter = definitions(groups["_jitter"], ["full_jitter", "random_jitter"])
    waits(generators | jitter)
    result = {}
    for coro, stem in [(False, "_sync"), (True, "_async")]:
        names = ["_call_handlers", "retry_predicate", "retry_exception"]
        if coro:
            names += ["_ensure_coroutine", "_ensure_coroutines"]
        group = definitions(groups[stem], names)
        helpers(common | group, coro)
        result[coro] = dict(
            **data,
            **loop(group["retry_exception"], coro, data["option"]),
            root=root,
            initializer=root + "/__init__.py",
            export=span(init[0]),
            wait_binding=span(init[2]),
            builder_binding=dispatch,
            provider=f"{root}/{stem}.py",
            library=root + "/_decorator.py",
            common={n: span(f) for n, f in common.items()},
            generators={n: span(f) for n, f in generators.items()},
        )
    return result


def client(snapshot, path, root):
    files = snapshot.files
    if "/" in path:
        require(path.startswith("tests/") and path.count("/") == 1)
        require(not body(ast.parse(files.get("tests/__init__.py", ""))))
    names = {}
    binding = None
    for stmt in body(ast.parse(files[path])):
        if isinstance(stmt, ast.Import):
            require(len(stmt.names) == 1)
            a = stmt.names[0]
            key = a.asname or a.name.split(".")[0]
            if a.name == root:
                require(
                    not binding
                    and key
                    not in STDLIB
                    | {
                        "KeyError",
                        "len",
                        "monkeypatch",
                        "log",
                        "n",
                        "e",
                        "foo",
                        "_save_target",
                        "_log_hdlrs",
                        "__builtins__",
                        "__getattr__",
                    }
                )
                binding = (key, span(stmt))
            else:
                require(not a.asname and (a.name in STDLIB or a.name == "unittest.mock"))
        elif isinstance(stmt, ast.ImportFrom):
            require(
                ast.unparse(stmt)
                in {
                    "from tests.common import _save_target",
                    "from tests.common import _log_hdlrs, _save_target",
                }
            )
            support = body(ast.parse(files["tests/common.py"]))
            check(support[:2], "import collections\nimport functools")
            definitions(support[2:], ["_log_hdlrs", "_save_target"])
            continue
        else:
            require(isinstance(stmt, FUNCTIONS))
            key = stmt.name
            require(
                key
                not in {
                    "KeyError",
                    "len",
                    "setup_module",
                    "setup_function",
                    "pytest_generate_tests",
                    "__getattr__",
                    "__builtins__",
                    "pytestmark",
                }
            )
            require(
                not stmt.type_params
                and not stmt.returns
                and not stmt.args.defaults
                and not stmt.args.kw_defaults
            )
            require(not any(isinstance(x, ast.arg) and x.annotation for x in ast.walk(stmt.args)))
            for marker in stmt.decorator_list:
                require("pytest" in names and isinstance(names["pytest"], ast.Import))
                if ast.unparse(marker) in {
                    "pytest.mark.asyncio",
                    "pytest.mark.parametrize('raise_on_giveup', [True, False])",
                }:
                    continue
                check(
                    [ast.Expr(value=marker)],
                    """pytest.mark.parametrize(
    ('func_factory','backoff_log_level','giveup_log_level'),
    ((factory,backoff_log_level,giveup_log_level)
     for backoff_log_level,giveup_log_level in itertools.product(
        (logging.DEBUG,logging.INFO,logging.WARNING,logging.ERROR,logging.CRITICAL),repeat=2)
     for factory in (_on_predicate_factory,_on_exception_factory)))""",
                )
                require(all(isinstance(names.get(x), ast.Import) for x in ("itertools", "logging")))
        require(key not in names)
        names[key] = stmt
    require(binding and isinstance(names.get("pytest"), ast.Import))
    return *binding, names

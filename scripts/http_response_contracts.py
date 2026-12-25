"""The small HTTPX, unittest.mock and stdlib boundary. See RESPONSE.md."""

import ast
import re
from http import HTTPStatus

from codeimpact.arguments import NONE, Value, literal
from scripts.http_flow import exact
from scripts.http_response_scope import scalar, where
from scripts.postponed_imports import Unsupported, plain, require

HANDLERS = {
    "httpx.HTTPTransport.handle_request": False,
    "httpx.AsyncHTTPTransport.handle_async_request": True,
}
CLIENTS = {"httpx.Client": False, "httpx.AsyncClient": True}
MOCKS = {"unittest.mock." + t for t in ("Mock", "MagicMock", "AsyncMock")}
SLEEP = {"time.sleep": False, "asyncio.sleep": True}


class Raised(Exception):
    """A known validation failure or exhausted mock. Never enter an unknown handler."""


class Reached(Exception):
    """A completed first response witness. No claim about eventual test completion."""


def response(args, kwargs):
    require(kwargs.keys() <= {"status_code", "request", "headers"})
    if "request" in kwargs:
        require(kwargs["request"].kind == "request")
    require(len(args) + ("status_code" in kwargs) == 1)
    status = args[0] if args else kwargs["status_code"]
    require(type(scalar(status)) is int and 100 <= scalar(status) < 600)
    supplied = kwargs.get("headers", Value("dict"))
    require(supplied.kind == "dict")
    headers = {}
    for key, value in supplied.fields.items():
        require(key.isascii() and key.lower() not in headers)
        require(type(scalar(value)) is str and scalar(value).isascii())
        headers[key.lower()] = value
    return Value(
        "response", fields={"status_code": status, "headers": Value("headers", fields=headers)}
    )


def pure(name, args):
    if name == "min":
        require(len(args) == 2 and all(type(scalar(v)) in (float, int) for v in args))
        return literal(min(map(scalar, args)))
    if name == "isinstance":
        value, cls = args
        require(
            cls.kind == "external"
            and cls.name in {"httpx.Response", "httpx.HTTPTransport", "httpx.AsyncHTTPTransport"}
        )
        if value.kind == "response":
            return literal(cls.name == "httpx.Response")
        require(value.kind == "transport")
        return literal(value.name == cls.name)
    (arg,) = args
    if name in {"tuple", "frozenset"}:
        require(arg.kind in {"tuple", "list", "frozenset"})
        if name == "frozenset":
            require(all(v.kind == "literal" for v in arg.items))
        else:
            require(arg.kind != "frozenset")
        return Value(name, items=arg.items)
    value = scalar(arg)
    if name == "str":
        require(isinstance(value, str))
        return arg
    if name in {"http.HTTPStatus", "int"}:
        require(type(value) is int)
        if name == "http.HTTPStatus":
            HTTPStatus(value)
        return arg
    if name == "float":
        require(
            type(value) in (int, float)
            or isinstance(value, str)
            and value.isascii()
            and value.isdigit()
            and len(value) <= 12
        )
        return literal(exact(float(value)).value)
    raise Unsupported


def advance(q, gen, asynchronous):
    # Analyze the first yield only. The rest of the generator need not terminate.
    require(gen.kind == "generator" and gen.name not in q.advanced)
    q.advanced.add(gen.name)
    fn = q.scope.syntax[gen.name]
    require(isinstance(fn, ast.AsyncFunctionDef) == asynchronous)
    (param,) = fn.args.args
    rows = gen.fields[param.arg]
    require(rows.kind in {"tuple", "list"} and rows.items)
    first = next(n for n in fn.body if not plain(n))
    if isinstance(first, ast.For):
        (item,) = first.body
        require(
            isinstance(first.target, ast.Name)
            and isinstance(first.iter, ast.Name)
            and first.iter.id == param.arg
            and isinstance(item, ast.Expr)
            and isinstance(item.value, ast.Yield)
            and isinstance(item.value.value, ast.Name)
            and item.value.value.id == first.target.id
        )
    else:
        require(
            isinstance(first, ast.Expr)
            and isinstance(first.value, ast.YieldFrom)
            and not asynchronous
            and isinstance(first.value.value, ast.Name)
            and first.value.value.id == param.arg
        )
    q.mark("advance", first, gen.name)
    return rows.items[0]


def mock_result(q, mock, args, kwargs, node, awaited):
    require(awaited == (mock.name == "unittest.mock.AsyncMock"))
    if q.delay:
        raise Reached
    effect = mock.fields.get("side_effect")
    if effect is None:
        value = mock.fields["return_value"]
    elif effect.kind in {"tuple", "list"}:
        i = len(mock.items)
        if i == len(effect.items):
            q.mark("raise", node)
            raise Raised
        value = effect.items[i]
        mock.items += (value,)
    elif effect.kind == "exception":
        value = effect
    else:
        require(effect.kind in {"ref", "bound"})
        coroutine = isinstance(q.scope.syntax[effect.name], ast.AsyncFunctionDef)
        require(not coroutine or awaited)
        value = q.call(effect, args, kwargs, node, coroutine)
    if value.kind == "exception":
        q.mark("raise", node)
        raise Raised
    require(value.kind == "response")
    q.received(value, node)
    return value


def enter(q, ctx, asynchronous, node):
    if ctx.kind == "patch":
        require(not asynchronous and ctx.name not in q.patches)
        mock = Value(
            "mock",
            name="unittest.mock." + ("AsyncMock" if HANDLERS[ctx.name] else "MagicMock"),
            fields=ctx.fields,
        )
        q.patches[ctx.name] = mock
        q.mark("patch", node)
        return mock
    require(ctx.kind == "client" and CLIENTS[ctx.name] == asynchronous)
    require("entered" not in ctx.fields)
    ctx.fields["entered"] = literal(True)
    q.mark("enter", node)
    return ctx


def request(q, client, method, args, node, awaited):
    require(CLIENTS[client.name] == awaited and "entered" in client.fields)
    (url,) = args
    # Deliberately reject inputs requiring URL canonicalization.
    require(
        isinstance(scalar(url), str)
        and re.fullmatch(
            r"https?://[a-z][a-z0-9]*(?:\.[a-z][a-z0-9]*)*(?:/[a-zA-Z0-9_-]+)*/?", scalar(url)
        )
    )
    handler = "handle_async_request" if awaited else "handle_request"
    action = q.attr(client.receiver, handler, q.frame)
    q.mark("request", node)
    req = Value("request", fields={"url": url, "method": literal(method.upper())})
    result = q.call(action, [req], {}, node, awaited)
    require(result.kind == "response")
    # Do not model post-response stream, cookie or redirect processing.
    raise Reached


def builtin(q, fn, args, kwargs, node, awaited):
    name = fn.name
    if fn.kind == "mock":
        return mock_result(q, fn, args, kwargs, node, awaited)
    if fn.kind == "builtin_method":
        obj = fn.receiver
        require(not kwargs)
        if obj.kind == "client":
            return request(q, obj, name, args, node, awaited)
        if obj.kind == "generator" and name == "__anext__":
            require(awaited and not args)
            return advance(q, obj, True)
        require(not awaited)
        if obj.kind == "monkeypatch" and name == "setattr":
            key, mock = args
            target = scalar(key)
            require(
                target in SLEEP
                and target not in q.patches
                and mock.kind == "mock"
                and not mock.fields
                and SLEEP[target] == mock.name.endswith(".AsyncMock")
            )
            q.patches[target] = mock
            q.mark("sleep_patch", node)
            return NONE
        if obj.kind in {"headers", "dict"} and name == "get":
            require(1 <= len(args) <= 2)
            key = scalar(args[0])
            require(isinstance(key, str) and key.isascii())
            if obj.kind == "headers":
                key = key.lower()
                q.mark("header_lookup", node)
            return obj.fields.get(key, args[1] if len(args) == 2 else NONE)
        require(not args and isinstance(scalar(obj), str) and scalar(obj).isascii())
        actions = {"upper": str.upper, "strip": str.strip, "isdigit": str.isdigit}
        return literal(actions[name](scalar(obj)))
    require(fn.kind == "external")
    if name in SLEEP:
        require(awaited == SLEEP[name] and not kwargs)
        (seconds,) = args
        q.sleep(node, scalar(seconds))
        if name not in q.patches:
            raise Reached
        require(not q.patches[name].fields)
        return Value("opaque")
    require(not awaited)
    if name == "httpx.Response":
        value = response(args, kwargs)
        q.responses[value] = where(q.frame.sid, node)
        return value
    if name in {"httpx.HTTPTransport", "httpx.AsyncHTTPTransport"}:
        require(not args and not kwargs)
        return Value("transport", name=name)
    if name in CLIENTS:
        require(not args and set(kwargs) == {"transport"})
        transport = kwargs["transport"]
        base = "httpx.AsyncBaseTransport" if CLIENTS[name] else "httpx.BaseTransport"
        require(transport.kind == "instance" and base in q.scope.bases[transport.name])
        return Value("client", name=name, receiver=transport)
    if name in MOCKS:
        require(not args and kwargs.keys() <= {"side_effect", "return_value"})
        return Value("mock", name=name, fields=kwargs)
    if name == "unittest.mock.patch":
        (target,) = args
        require(scalar(target) in HANDLERS and kwargs.keys() <= {"side_effect", "return_value"})
        return Value("patch", name=scalar(target), fields=kwargs)
    if name == "functools.partial":
        require(args and args[0].kind in {"ref", "bound", "mock"})
        q.mark("partial", node)
        return Value("partial", receiver=args[0], items=tuple(args[1:]), fields=kwargs)
    require(not kwargs)
    if name in {"ValueError", "RuntimeError"}:
        require(len(args) <= 1 and all(type(scalar(a)) is str for a in args))
        return Value("exception", name=name)
    if name == "next":
        (gen,) = args
        return advance(q, gen, False)
    return pure(name, args)

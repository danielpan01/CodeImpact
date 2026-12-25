"""Source-only controls. Labels describe the edit and are never input to dispatch."""

from textwrap import indent

from codeimpact.models import AnalysisRequest

DRIVER = """[[package]]
name = "httpx"
version = "0.28.1"

[[package]]
name = "pytest"
version = "8.3.4"

[[package]]
name = "pytest-asyncio"
version = "0.25.2"
"""
MODULE = "service.py"
CLIENT = "test_service.py"
TEST = CLIENT + "::test_send"
SOURCE = """import time
import asyncio

class Sender:
    def __init__(self, limit=3):
        if limit < 0:
            raise ValueError("invalid limit")
        self.limit = limit

    def send(self, fetch):
        index = 0
        while True:
            reply = fetch()
            if index >= self.limit or reply.status_code not in (429, 503):
                return reply
            time.sleep(float(reply.headers.get("Retry-After", "0")))
            index = index + 1
"""
HEADER = """import pytest
from functools import partial
from unittest.mock import Mock, AsyncMock
from httpx import Response
from service import Sender
"""


def examples():
    cases = {}

    def case(
        name,
        label="affected",
        *,
        effects="[Response(429), Response(200)]",
        arg="",
        before=SOURCE,
        replace=None,
        call="sender.send(fetch)",
        prelude="",
        extra="",
        asynchronous=False,
        setup=False,
        driver=DRIVER,
    ):
        mock = f"Mock(side_effect={effects})"
        test = "def test_send():\n"
        if asynchronous:
            before = (
                before.replace("def send(", "async def send(")
                .replace(" = fetch()", " = await fetch()")
                .replace("time.sleep", "await asyncio.sleep")
            )
            mock = "Async" + mock
            test = "@pytest.mark.asyncio\nasync " + test
        client = (
            HEADER
            + prelude
            + "\n"
            + test
            + indent(f"fetch = {mock}\nsender = Sender({arg})\n{extra}{call}\n", "    ")
        )
        change = replace or ('"Retry-After", "0"', '"Retry-After", "1"')
        if setup:
            change = ("self.limit = limit", "self.limit = limit + 1")
        assert before.count(change[0]) == 1
        after = before.replace(*change)
        pair = AnalysisRequest(
            label=name,
            base={"files": {MODULE: before, CLIENT: client}},
            head={"files": {MODULE: after, CLIENT: client}},
        )
        cases[name] = pair, {TEST: label}, {side: {"uv.lock": driver} for side in ("base", "head")}

    case("retry")
    case("unavailable", effects="[Response(503)]")
    case("immediate", "unaffected", effects="[Response(200)]")
    case("exhausted", "unaffected", arg="limit=0")
    case("forbidden", "unaffected", effects="[Response(403)]")
    case("invalid", "unaffected", arg="-1")
    case("empty", "unaffected", effects="[]")
    case("unknown", "uncertain", effects="[external()]")
    case("before_raise", "unaffected", effects="[RuntimeError()]")
    case("after_raise", effects="[Response(429), RuntimeError()]")
    case("header", effects='[Response(429, headers={"Retry-After": "6"})]')
    case(
        "callback",
        "unaffected",
        prelude="def accept():\n    return Response(200)\n",
        effects="accept",
    )
    case("decision", effects="[Response(500)]", replace=("(429, 503)", "(429, 500, 503)"))
    case("setup", setup=True)
    case("setup_success", effects="[Response(200)]", setup=True)
    case("unawaited", "unaffected", asynchronous=True)
    case("replaced", "unaffected", extra="fetch = Mock(return_value=Response(200))\n")
    case("shared", extra="sender.send(Mock(return_value=Response(200)))\n")
    case(
        "alternate",
        effects="[Response(200)]",
        call="sender.send(fetch)\nsender.send(Mock(return_value=Response(503)))",
    )
    case("bound", call="action = sender.send\naction(fetch)")
    case("partial", call="action = partial(sender.send, fetch)\naction()")
    case("awaited", asynchronous=True, call="await sender.send(fetch)")
    case(
        "delegated",
        asynchronous=True,
        prelude="async def drive(operation):\n    return await operation()\n",
        call="await drive(partial(sender.send, fetch))",
    )
    case("wrong_version", "uncertain", driver=DRIVER.replace("0.28.1", "0.27.0"))
    return cases

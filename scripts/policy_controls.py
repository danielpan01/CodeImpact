"""Synthetic callers of the relocated MIT provider in the async-dispatch snapshot."""

from textwrap import indent

from codeimpact.models import AnalysisRequest
from scripts import evaluate_fixed_budget as budget
from scripts.dispatch_validation import DATA

CLIENT = "tests/test_client.py"
TEST = CLIENT + "::test_attempt"
LIB = "again/retry.py"
WRAPPER = LIB + "::retry.wrapper.wrapped"
TARGET = LIB + "::perform"
HEADER = """import pytest
from again import retry
"""
CUSTOM = """
class Decision:
    def __await__(self):
        yield
        return True, 0.5
"""
TUPLE = """def decide(info):
    return True, 0.5"""
FAIL = "raise ValueError('attempt')"


def client(policy=TUPLE, *, prefix="", action=FAIL, binding="decide", driver="await work()"):
    return (
        HEADER
        + prefix
        + "\n@pytest.mark.asyncio\nasync def test_attempt():\n"
        + indent(policy, "    ")
        + f"\n    @retry({binding})\n    async def work():\n        {action}\n    {driver}\n"
    )


def examples():
    pinned = budget.read(DATA, "aioretry_policy.json")["inputs"]
    libraries = [
        {
            p.replace("aioretry/", "again/"): t
            for p, t in pinned[s]["files"].items()
            if p.startswith("aioretry/")
        }
        for s in ("base", "head")
    ]
    cases = {}

    def add(name, text, label="uncertain", edit=None, side=1):
        files = [group | {CLIENT: text} for group in libraries]
        if edit:
            path, old, new = edit
            assert old in files[side][path]
            files[side][path] = files[side][path].replace(old, new)
        cases[name] = (
            AnalysisRequest(label=name, base={"files": files[0]}, head={"files": files[1]}),
            {TEST: label},
        )

    add("tuple", client(), "affected")
    add("coroutine", client("async " + TUPLE), "affected")
    custom = client("def decide(info):\n    return Decision()", prefix=CUSTOM)
    add("custom", custom, "affected")
    add("raises", client("def decide(info):\n    raise RuntimeError('stop')"), "affected")
    add("arity", client(TUPLE.replace("info", "")), "affected")
    add("success", client(action="return 3"), "unaffected")
    add("lookup", client("", binding="'missing'"), "unaffected")
    add("ambiguous", client(TUPLE + "\ndecide = choose()"))
    add("opaque", client("def decide(info):\n    return dynamic(info)"))
    add("unknown_failure", client(action="return await choose()"))
    add("undriven", client(driver="work()"), "unaffected")
    add("rebound", client(driver="work = unknown\n    await work()"))
    add("ambiguous_await", custom.replace("yield", "yield from unknown()"))
    add("shadow", client(prefix="retry = other\n"))
    add("context", client(driver="with unknown():\n        await work()"))
    add("inspect", client(), edit=(LIB, "import inspect", "import inspect\ninspect = unknown()"))
    add(
        "independent",
        client() + "    assert marker()\n\ndef marker(): return True\n",
        "affected",
        (CLIENT, "marker(): return True", "marker(): return False"),
    )
    add("direct", client(), "affected", (CLIENT, "'attempt'", "'other'"))
    for side in range(2):
        add(
            f"missing_{side}",
            client(),
            edit=(LIB, "retry_policy(info)", "unknown(info)"),
            side=side,
        )
    return cases

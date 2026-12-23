"""Source-only clients of a relocated copy of the pinned MIT library."""

from codeimpact.models import AnalysisRequest
from scripts import evaluate_fixed_budget as budget
from scripts.cell_validation import DATA

CLIENT = "tests/test_client.py"
TEST = CLIENT + "::test_use"
PROVIDER = "attempts/async_retrier.py"
TARGET = PROVIDER + "::AsyncRetrier.run"
DECO = """import pytest
import functools
from attempts.constants import PY_34
from attempts import retry, ConstantBackoff

def test_use(MagicMock):
    import asyncio
    loop = asyncio.get_event_loop()
    @asyncio.coroutine
    def job(n, x):
        return n * x
    on_retry = MagicMock()
    build = retry(on_retry=on_retry, backoff=ConstantBackoff(interval=.1, retries=3))
    wrapped = build(asyncio.coroutine(functools.partial(job, 5)))
    result = loop.run_until_complete(wrapped(7))
    assert result == 35
"""
DIRECT = """import asyncio
from attempts import AsyncRetrier

def test_use():
    async def work(x):
        return x
    runner = AsyncRetrier(timeout=2)
    loop = asyncio.get_event_loop()
    result = loop.run_until_complete(runner.run(work, 5))
    assert result == 5
"""
ORDINARY = """from attempts import retry

def test_use():
    @retry
    def square(n):
        return n*n
    assert square(2)==4
"""
INVALID = """import pytest
from attempts import AsyncRetrier

def test_use():
    with pytest.raises(AssertionError):
        AsyncRetrier(timeout=-1)
"""


def examples():
    inputs = budget.read(DATA, "riprova_timeout.json")["inputs"]
    lib = [
        {
            path.replace("riprova/", "attempts/"): text.replace("from riprova.", "from attempts.")
            for path, text in inputs[side]["files"].items()
            if path.startswith("riprova/") or path in ("tests/__init__.py", "tests/conftest.py")
        }
        for side in ("base", "head")
    ]
    cases = {}

    def add(key, source, label="uncertain", edit=None, side=1):
        files = [dict(group) for group in lib]
        for group in files:
            group[CLIENT] = source
        if edit:
            path, old, new = edit
            assert old in files[side][path]
            files[side][path] = files[side][path].replace(old, new)
        pair = AnalysisRequest(label=key, base={"files": files[0]}, head={"files": files[1]})
        cases[key] = pair, {TEST: label}

    add("marked", DECO, "affected")
    add("direct", DIRECT, "affected")
    add("constructor", INVALID, "unaffected")
    add("ordinary", ORDINARY, "unaffected")
    add(
        "undriven",
        DIRECT.split("    result =")[0] + "    return runner.run(work, 5)\n",
        "unaffected",
    )
    add("created", DECO.split("    result =")[0] + "    wrapped(7)\n", "unaffected")
    add("receiver", DIRECT.replace("    loop =", "    runner = other()\n    loop ="))
    add("conditional", DIRECT.replace("    result =", "    if flag:\n        result ="))
    add("partial", DECO.replace("    wrapped =", "    functools.partial = unknown\n    wrapped ="))
    add("alias", DECO.replace("    result =", "    wrapped = other\n    result ="))
    add("driver", DIRECT.replace("asyncio.get_event_loop()", "mystery()"))
    add("timeout", DIRECT.replace("timeout=2", "timeout=duration()"))
    add("flag", DIRECT, edit=("attempts/constants.py", "(3, 10)", "dynamic()"))
    add(
        "import",
        DECO,
        edit=(
            "attempts/retry.py",
            "from .async_retrier import AsyncRetrier",
            "from .other import AsyncRetrier",
        ),
    )
    add("opaque", DIRECT, edit=(PROVIDER, "self.backoff.reset()", "opaque()"))
    add(
        "independent",
        DIRECT + "    assert marker()\n\ndef marker(): return True\n",
        "affected",
        (CLIENT, "return True", "return False"),
    )
    for side in range(2):
        add(f"missing_{side}", DECO, edit=(PROVIDER, "asyncio.wait_for(", "unknown("), side=side)
    return cases

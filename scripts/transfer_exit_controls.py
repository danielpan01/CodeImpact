"""Controls for closed exits, setup and companion edits. Sources are data only."""

from codeimpact.models import AnalysisRequest
from scripts import policy_controls as old

CLIENT, TEST, LIB = old.CLIENT, old.TEST, old.LIB
INIT = "again/__init__.py"
SUCCESS = old.client(action="return 3")
CLOSED = old.client(driver="work().close()")
LOOKUP = old.client(
    "", binding="'missing'", driver="with pytest.raises(RuntimeError):\n        await work()"
)


def examples():
    original, _ = old.examples()["success"]
    base, head = original.base.files, original.head.files
    # A binding-preserving projection keeps all definitions, typing aliases and
    # exports. Both decision blocks have the names they use in the old preamble.
    boundary = "async def perform("
    projected = base[LIB].split(boundary)[0] + boundary + head[LIB].split(boundary)[1]
    cases = {}

    def add(name, text=SUCCESS, label="uncertain", *, before=None, after=None):
        cases[name] = (
            AnalysisRequest(
                label=name,
                base={"files": base | {CLIENT: text} | (before or {})},
                head={"files": head | {CLIENT: text, LIB: projected} | (after or {})},
            ),
            {TEST: label},
        )

    for case, text in [("success", SUCCESS), ("lookup", LOOKUP), ("closed", CLOSED)]:
        add(case, text, "unaffected")
    add("aliases", after={LIB: head[LIB]})
    add("package", after={INIT: head[INIT] + "\nconfigure()\n"})
    add("version", after={INIT: head[INIT].replace("6.1.1", "6.1.2")})
    add(
        "registration",
        label="affected",
        after={CLIENT: SUCCESS + "\npytestmark = pytest.mark.skip\n"},
    )
    add(
        "setup",
        label="affected",
        after={CLIENT: SUCCESS + "\ndef setup_function(): raise RuntimeError()\n"},
    )
    add("deleted", before={CLIENT: SUCCESS + "\ndef marker(): return 1\n"})
    add("direct", label="affected", after={CLIENT: SUCCESS.replace("return 3", "return 2")})
    add(
        "companion",
        label="affected",
        after={LIB: projected.replace("return await fn(*args, **kwargs)", "return 2")},
    )
    add(
        "independent",
        SUCCESS + "    assert marker()\n\ndef marker(): return True\n",
        "affected",
        after={CLIENT: SUCCESS + "    assert marker()\n\ndef marker(): return False\n"},
    )
    add(
        "second_call",
        SUCCESS
        + "    @retry(decide)\n    async def other(): raise ValueError()\n    await other()\n",
        "affected",
    )
    add("driven", old.client(), "affected")
    add(
        "reassigned", CLOSED.replace("    @retry(decide)", "    decide = other\n    @retry(decide)")
    )
    add("unknown", SUCCESS.replace("return 3", "return await other()"))
    add("observer", SUCCESS + "    assert retry.__globals__['perform'].__code__\n")
    add(
        "conftest",
        before={"tests/conftest.py": "def pytest_runtest_setup(): run()\n"},
        after={"tests/conftest.py": "def pytest_runtest_setup(): run()\n"},
    )
    extra = {f"extra_{i}.py": "" for i in range(30)}
    add("over_limit", before=extra, after=extra)
    for side, src in (("before", base[LIB]), ("after", projected)):
        change = {side: {LIB: src.replace("return wrapped", "return choose(wrapped)")}}
        add("ambiguous_" + side, **change)
        add("closed_" + side, CLOSED, **change)
    return cases

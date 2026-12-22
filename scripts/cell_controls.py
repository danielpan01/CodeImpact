"""Source-only clients over the two retry limit implementations."""

from codeimpact.models import AnalysisRequest
from scripts import evaluate_fixed_budget as budget
from scripts.retry_validation import DATA

CLIENT = "test_calls.py"
TEST = CLIENT + "::test_reuse"
TARGET = "attempts/_sync.py::retry_exception.retry"
PREFIX = """import pytest
import attempts as api

def test_reuse(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda x: None)
"""
LOOKUP = """    limits = [2, 3]
    def limit():
        return limits.pop(0)
"""
WRAPPER = """    @api.on_exception(api.constant, ValueError, max_tries=limit)
    def run():
        log.append(True)
        raise ValueError()
"""
CALL = """    with pytest.raises(ValueError):
        run()
"""
CLOCK = """    nows = [datetime.datetime(2020, 1, 1, 0, 0, i) for i in range(10)]
    class Clock:
        @staticmethod
        def now():
            return nows.pop(0)
    monkeypatch.setattr("datetime.datetime", Clock)
"""
LOG = "    log = []\n"
SAME = PREFIX + LOOKUP + LOG + WRAPPER + CALL * 2
ASYNC = (
    SAME.replace(
        "def test_reuse",
        "async def _await_none(x): return None\n\n@pytest.mark.asyncio\nasync def test_reuse",
    )
    .replace('time.sleep", lambda x: None', 'asyncio.sleep", _await_none')
    .replace("def run", "async def run")
    .replace("        run()", "        await run()")
)


def examples():
    snapshots = budget.read(DATA, "backoff_limits.json")["inputs"]
    lib = [
        {
            path.replace("backoff/", "attempts/"): text.replace("from backoff", "from attempts")
            .replace("import backoff.", "import attempts.")
            .replace("backoff._async", "attempts._async")
            for path, text in snapshots[rev]["files"].items()
            if path.startswith("backoff/")
        }
        for rev in ("base", "head")
    ]
    cases = {}

    def add(name, text=SAME, label="uncertain", *, patch=None, side=1, isolated=False):
        pair = [dict(files) for files in lib]
        if isolated:
            pair[0] = dict(pair[1])
            pair[0]["attempts/_sync.py"] = lib[0]["attempts/_sync.py"]
        for files in pair:
            files[CLIENT] = text
        if patch:
            path, old, new = patch
            assert old in pair[side][path]
            pair[side][path] = pair[side][path].replace(old, new)
        request = AnalysisRequest(label=name, base={"files": pair[0]}, head={"files": pair[1]})
        cases[name] = request, {TEST: label}

    add("twice", label="affected")
    add("literal", SAME.replace(LOOKUP, "").replace("=limit)", "=3)"), "affected")
    add("pure", SAME.replace(LOOKUP, "    def limit(): return 3\n"), "affected")
    add("once", SAME.removesuffix(CALL), "affected")
    add(
        "separate",
        PREFIX
        + LOOKUP
        + LOG
        + WRAPPER
        + WRAPPER.replace("run", "other")
        + CALL
        + CALL.replace("run", "other"),
        "affected",
    )
    add("async", ASYNC, "affected")
    add("async_isolated", ASYNC, "unaffected", isolated=True)
    add("sync_isolated", label="affected", isolated=True)
    timed = "import datetime\n" + SAME.replace(LOOKUP, CLOCK + LOOKUP).replace(
        "max_tries=", "max_time="
    )
    add("time", timed, "affected")
    add("clock", timed.replace(CLOCK, ""))
    add("clock_unknown", timed.replace("return nows.pop(0)", "return read_time()"))
    add("rebound", SAME.removesuffix(CALL) + "    run = other\n" + CALL)
    add("limit_rebound", SAME.replace(LOG, LOG + "    limit = other\n"))
    add("opaque", SAME.replace("return limits.pop(0)", "return unknown()"))
    add("depleted", SAME.replace("[2, 3]", "[2]"))
    add("order", SAME.replace("        run()", "        if check(): run()"))
    add("escape", SAME.replace(LOG, LOG + "    leak(limits)\n"))
    add("hook", SAME.replace("=limit)", "=limit, on_backoff=unknown)"))
    add("too_many", SAME.replace("[2, 3]", "[9, 10]"))
    add("setup_only", SAME.replace(CALL, ""), "affected")
    add(
        "independent",
        SAME + "    assert marker()\n\ndef marker(): return True\n",
        "affected",
        patch=(CLIENT, "return True", "return False"),
    )
    for i in range(2):
        add(
            "invalid_" + str(i),
            patch=("attempts/_sync.py", "_maybe_call(max_tries)", "unknown(max_tries)"),
            side=i,
        )
    return cases

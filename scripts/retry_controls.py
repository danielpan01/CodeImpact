"""Small clients over renamed, source-only retry library fixtures."""

from codeimpact.models import AnalysisRequest
from scripts import evaluate_fixed_budget as budget
from scripts.search_returned_wrappers import DATA

CLIENT = "test_attempt.py"
TEST = CLIENT + "::test_attempt"
FACTORY = "retrykit/_decorator.py::on_exception"
SYNCHRONOUS = "retrykit/_sync.py::retry_exception.retry"
ASYNCHRONOUS = "retrykit/_async.py::retry_exception.retry"
CLIENT_CODE = """import pytest
import retrykit as policy

def test_attempt(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda x: None)
    @policy.on_exception(policy.expo, KeyError, jitter=None, max_tries=3)
    def attempt(log, n):
        if len(log) == n:
            return True
        e = KeyError()
        log.append(e)
        raise e
    log = []
    with pytest.raises(KeyError):
        attempt(log, 8)
"""


def examples():
    raw = budget.read(DATA, "backoff_giveup.json")["inputs"]
    libs = [
        {
            path.replace("backoff/", "retrykit/"): text.replace("from backoff", "from retrykit")
            for path, text in raw[side]["files"].items()
            if path.startswith("backoff/")
        }
        for side in ("base", "head")
    ]
    result = {}

    def add(key, text=CLIENT_CODE, label="uncertain", *, old=None, new=None, changed=False):
        files = [dict(lib) for lib in libs]
        for i, patches in enumerate((old, new)):
            files[i][CLIENT] = text
            if changed and not i:
                files[i] = files[1].copy()
                files[i][CLIENT] = text
            for path, before, after in patches or []:
                require_file = files[i][path]
                assert before in require_file
                files[i][path] = require_file.replace(before, after)
        pair = AnalysisRequest(label=key, base={"files": files[0]}, head={"files": files[1]})
        result[key] = (pair, {TEST: label})

    add("limit", label="affected")
    success = (
        CLIENT_CODE[: CLIENT_CODE.index("    with pytest")] + "    assert attempt(log, 1) is True\n"
    )
    add("early", success, "affected")
    add("setup", success[: success.index("    log = []")], "affected")
    add("bound", CLIENT_CODE.replace("max_tries=3", "max_tries=8"), "affected")
    coro = (
        CLIENT_CODE.replace(
            "def test_attempt",
            "async def _await_none(x): return None\n\n@pytest.mark.asyncio\nasync def test_attempt",
        )
        .replace('time.sleep", lambda x: None', 'asyncio.sleep", _await_none')
        .replace("def attempt", "async def attempt")
        .replace("        attempt(log", "        await attempt(log")
    )
    add("async", coro, "affected")
    add("not_awaited", coro.replace("await attempt", "attempt"))
    add("unbounded", CLIENT_CODE.replace("max_tries=3", "max_tries=9"))
    add("unknown", CLIENT_CODE.replace("log, 8", "log, unknown"))
    add("opaque", CLIENT_CODE.replace("raise e", "return other(e)"))
    add("timeout", CLIENT_CODE.replace("max_tries=3", "max_time=1"))
    add("hook", CLIENT_CODE.replace("max_tries=3", "max_tries=3, on_backoff=record"))
    add("choice", CLIENT_CODE.replace("max_tries=3", "max_tries=get_limit"))
    add("rebound", CLIENT_CODE.replace("    log = []", "    attempt = other\n    log = []"))
    add("decorated", CLIENT_CODE.replace("    def attempt", "    @opaque\n    def attempt"))
    add("shadow", CLIENT_CODE.replace("    log = []", "    policy = other\n    log = []"))
    add("wrong_sleep", CLIENT_CODE.replace("lambda x: None", "lambda x: other()"))
    path = "retrykit/_sync.py"
    undo = (
        path,
        "if raise_on_giveup:\n                        raise\n                    return None",
        "raise",
    )
    add("decision_only", label="affected", old=[undo], changed=True)
    add("skip_decision", success, "unaffected", old=[undo], changed=True)
    explicit = CLIENT_CODE.replace("max_tries=3", "max_tries=3, raise_on_giveup=False")
    explicit = explicit.replace("    with pytest.raises(KeyError):\n        attempt", "    attempt")
    add("false", explicit, "affected", old=[undo], changed=True)
    for side in ("old", "new"):
        add("broken_" + side, **{side: [(path, "tries += 1", "tries += 2")]})
        add(
            "dispatch_" + side,
            **{
                side: [
                    ("retrykit/_decorator.py", "retry = _sync.retry_exception", "retry = choose()")
                ]
            },
        )
    add(
        "independent",
        CLIENT_CODE + "    assert companion() == 1\n\ndef companion(): return 1\n",
        "affected",
        new=[(CLIENT, "return 1", "return 2")],
    )
    add("edited", label="affected", new=[(CLIENT, "log, 8", "log, 9")])
    return result

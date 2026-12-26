"""Audit the real missed operations as AST data under a named dependency scenario."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets/policy-transfer-v1"
TEST = "tests/test_client.py"
TRACE = TEST + "::test_add_trace_request_ctx"
AUTH = TEST + "::test_additional_params"
TARGET = "aiohttp_retry/retry_options.py::RetryOptionsBase.__init__"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import semantic_prerequisites as module

    return module


def example():
    payload = json.loads((DATA / "group-a/aiohttp_methods.json").read_bytes())
    return AnalysisRequest.model_validate(payload["inputs"]), json.loads(
        (DATA / "group-a-driver.json").read_bytes()
    )


@pytest.mark.parametrize("sid,lines", [(AUTH, (467, 478)), (TRACE, (165, 165))])
def test_conditional_path(api, sid, lines):
    pair, meta = example()
    assert not api.prove(pair, meta, sid, TARGET, scenario=None)
    row = api.prove(pair, meta, sid, TARGET, scenario=api.AUDITED)
    for side, line in zip(("before", "after"), lines, strict=True):
        p = row[side]
        assert [TEST, line, line] in p["sites"]
        assert p["path"][0] == sid and p["path"][-1] == TARGET
        assert p["operations"]["assign" if side == "before" else "normalize"][1] == 35
        assert "aiohttp 3.9.5" in p["contracts"]
        if sid == TRACE:
            assert p["registered"] and not p["invoked"]
        else:
            assert p["path"][1].endswith("::get_retry_client_and_test_app_for_test")


@pytest.mark.parametrize(
    "sid,old,new",
    [
        (AUTH, "BasicAuth(", "BadAuth("),
        (AUTH, 'BasicAuth("username", "password")', 'BasicAuth("a:b", "password")'),
        (AUTH, 'BasicAuth("username", "password")', 'BasicAuth("ok", None)'),
        (AUTH, 'BasicAuth("username", "password")', 'BasicAuth(untrusted, "password")'),
        (AUTH, 'BasicAuth("username", "password")', 'BasicAuth("ok", "pw", "invalid")'),
        (AUTH, "auth = BasicAuth", "return\n    auth = BasicAuth"),
        (AUTH, "auth = BasicAuth", "BasicAuth = Other\n    auth = BasicAuth"),
        (AUTH, "from aiohttp import (", "from other import ("),
        (AUTH, "auth = BasicAuth", "raise TypeError\n    auth = BasicAuth"),
        (TRACE, "TraceConfig()", "TraceConfig(unknown)"),
        (
            TRACE,
            "trace_config.on_request_start.append",
            "trace_config.freeze()\n    trace_config.on_request_start.append",
        ),
        (
            TRACE,
            "trace_config.on_request_start.append",
            "on_request_start = other\n    trace_config.on_request_start.append",
        ),
        (TRACE, "trace_config.on_request_start.append", "trace_config.on_request_end.append"),
        (
            TRACE,
            "trace_config.on_request_start.append",
            "trace_config.on_request_start = other\n    trace_config.on_request_start.append",
        ),
        (
            TRACE,
            "trace_config = TraceConfig()",
            "trace_config = TraceConfig()\n"
            "    trace_config.on_request_start.append(on_request_start)",
        ),
        (
            TRACE,
            "trace_config = TraceConfig()",
            "TraceConfig.on_request_start = something\n    trace_config = TraceConfig()",
        ),
        (TRACE, "from aiohttp import (", "from other import ("),
    ],
)
def test_no_one_sided_assumptions(api, sid, old, new):
    pair, meta = example()
    assert old in pair.head.files[TEST]
    pair.head.files[TEST] = pair.head.files[TEST].replace(old, new)
    assert not api.prove(pair, meta, sid, TARGET, scenario=api.AUDITED)


@pytest.mark.parametrize("sid", [AUTH, TRACE])
def test_prerequisite_environment(api, sid):
    pair, meta = example()
    meta["base"]["requirements.txt"] = "aiohttp==4.0"
    assert not api.prove(pair, meta, sid, TARGET, scenario=api.AUDITED)
    pair, meta = example()
    pair.base.files["aiohttp.py"] = "from other import *"
    assert not api.prove(pair, meta, sid, TARGET, scenario=api.AUDITED)

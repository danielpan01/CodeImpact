"""External client contracts stay narrow. Test programs are always data."""

import json
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TEST = "test_service.py::test_send"
REAL = "tests/test_transport.py::test_async_"
POLICY = "httpx_retries/retry.py"
TRANSPORT = "httpx_retries/transport.py"


@pytest.fixture
def dispatch(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.http_response")


@pytest.fixture
def controls(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    return import_module("scripts.http_response_controls").examples()


@pytest.fixture
def httpx_pair():
    data = ROOT / "datasets"
    source = json.loads((data / "policy-transfer-v1/group-b/httpx_retry_sleep.json").read_bytes())
    lock = (data / "http-dispatch-v1/driver/uv.lock.txt").read_text()
    return AnalysisRequest(**source["inputs"]), {s: {"uv.lock": lock} for s in ("base", "head")}


def test_frozen_entry_lacks_precise_evidence(httpx_pair):
    pair, _ = httpx_pair
    report = analyze(pair)
    for name in ("failed_request", "successful_request"):
        rec = next(r for r in report.recommendations if r.symbol == REAL + name)
        assert rec.reason == "Conservative module/import dependency"


def test_httpx_request_reaches_changed_delay(dispatch, httpx_pair):
    pair, metadata = httpx_pair
    report = analyze(pair)
    original = report.model_dump()
    proof = dispatch.prove(pair, report, metadata)
    assert original == report.model_dump()
    for revision, request, send, decision, delay, setup in (
        ("before", 184, 130, 131, 208, 104),
        ("after", 257, 139, 147, 223, 115),
    ):
        row = proof[REAL + "failed_request"][revision]
        assert row["outcome"] == "delay"
        assert row["path"] == [
            REAL + "failed_request",
            TRANSPORT + "::RetryTransport.handle_async_request",
            TRANSPORT + "::RetryTransport._retry_operation_async",
            POLICY + "::Retry.asleep",
        ]
        ops = row["operations"]
        assert ops["request"] == ["tests/test_transport.py", request, request]
        assert ops["send"] == [TRANSPORT, send, send]
        assert ops["decision"] == [TRANSPORT, decision, decision]
        assert ops["delay"] == [POLICY, delay, delay]
        assert ops["setup"][-1] == setup
        assert row["status"] == 429 and row["headers"] == {}
        assert row["seconds"] == 0
        assert row["attempts"] == 1
        assert row["setup"]["path"] == [
            REAL + "failed_request",
            TRANSPORT + "::RetryTransport.__init__",
            POLICY + "::Retry.__init__",
        ]
        ok = proof[REAL + "successful_request"][revision]
        assert ok["outcome"] == "bypass"
        assert ok["status"] == 200 and "delay" not in ok["operations"]
        assert ok["operations"]["setup"][-1] == setup
        assert ok["path"] == ok["setup"]["path"]


def test_httpx_sync_header_and_competing_scope(dispatch, httpx_pair):
    pair, metadata = httpx_pair
    report = analyze(pair)
    proof = dispatch.prove(pair, report, metadata)
    assert proof["tests/test_transport.py::test_failed_request"]["after"]["status"] == 429
    row = proof["tests/test_transport.py::test_retry_respects_retry_after_header"]["before"]
    assert row["outcome"] == "delay"
    assert row["seconds"] == 5
    assert row["headers"] == {"retry-after": "5"}
    assert "tests/test_transport.py::test_retryable_exception" not in proof
    assert not dispatch.prove(pair, report, {"base": metadata["base"]})
    pair.head.files = dict(reversed(pair.head.files.items()))
    assert dispatch.prove(pair, report, metadata) == proof


@pytest.mark.parametrize(
    "name",
    "retry unavailable after_raise header shared alternate bound partial awaited delegated".split(),
)
def test_literal_response_reaches_changed_delay(dispatch, controls, name):
    pair, _, metadata = controls[name]
    rows = dispatch.prove(pair, analyze(pair), metadata)[TEST]
    for row in rows.values():
        assert row["outcome"] == "delay"
        assert row["path"][-1] == "service.py::Sender.send"
        assert row["status"] in (429, 503)
        assert row["operations"]["delay"][0] == "service.py"
    if name == "header":
        assert rows["before"]["seconds"] == rows["after"]["seconds"] == 6
    else:
        assert rows["before"]["seconds"] == 0
        assert rows["after"]["seconds"] == 1


@pytest.mark.parametrize(
    "name",
    (
        "immediate exhausted forbidden invalid empty unknown before_raise callback "
        "unawaited replaced wrong_version"
    ).split(),
)
def test_no_unreached_delay(dispatch, controls, name):
    pair, _, metadata = controls[name]
    assert dispatch.prove(pair, analyze(pair), metadata) == {}


@pytest.mark.parametrize(
    ("name", "outcome"), [("decision", "decision"), ("setup", "setup"), ("setup_success", "bypass")]
)
def test_operation_isolation(dispatch, controls, name, outcome):
    pair, _, metadata = controls[name]
    rows = dispatch.prove(pair, analyze(pair), metadata)[TEST]
    assert all(row["outcome"] == outcome for row in rows.values())
    if name == "decision":
        assert "delay" not in rows["before"]["operations"]
        assert "delay" in rows["after"]["operations"]
    else:
        assert rows["after"]["path"][-1].endswith(".__init__")


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        ("tests/conftest.py", "@pytest.fixture", "@pytest.fixture(autouse=True)"),
        ("tests/test_transport.py", "yield code\n", "return\n        yield code\n"),
        ("tests/test_transport.py", "status_code_gen.__anext__()", "custom()"),
        ("tests/test_transport.py", ".side_effect =", ".return_value ="),
        (
            "tests/test_transport.py",
            "async with httpx.AsyncClient(",
            "transport = other()\n    async with httpx.AsyncClient(",
        ),
        ("tests/test_transport.py", "await client.get(", "client.get("),
        (
            "tests/test_transport.py",
            "httpx.AsyncHTTPTransport.handle_async_request",
            "httpx.HTTPTransport.handle_request",
        ),
        ("httpx_retries/__init__.py", "__all__ =", "RetryTransport = Retry\n__all__ ="),
        (POLICY, "class Retry:", "class Retry:\n    def __getattribute__(self, name): pass"),
        (POLICY, "self.attempts_made = attempts_made", "self.attempts_made = other()"),
        (TRANSPORT, "send_method = partial", "send_method = another"),
        (TRANSPORT, "response = await send_method(request)", "raise ValueError()"),
        (
            TRANSPORT,
            "from functools import partial",
            "from functools import partial\npartial = custom",
        ),
        (
            TRANSPORT,
            "response = await self._retry_operation_async",
            "response = self._retry_operation_async",
        ),
    ],
)
def test_unknown_binding_or_driving_cannot_prove_dispatch(dispatch, httpx_pair, path, old, new):
    pair, metadata = httpx_pair
    assert old in pair.head.files[path]
    pair.head.files[path] = pair.head.files[path].replace(old, new)
    rows = dispatch.prove(pair, analyze(pair), metadata)
    assert REAL + "failed_request" not in rows


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        ("test_service.py", "fetch = Mock", "fetch = Mock"),
        ("test_service.py", "sender.send(fetch)", "sender.send(fetch)\n    Mock = other"),
        ("test_service.py", "import Response", "import Response\nResponse = other"),
        ("test_service.py", "sender = Sender()", "sender = Sender(missing=3)"),
        ("test_service.py", "sender = Sender()", "sender = Sender(*unknown)"),
        ("test_service.py", "sender = Sender()", "sender = Sender()\n    sender.send = custom"),
        ("test_service.py", "sender = Sender()", "if external():\n        sender = Sender()"),
        ("test_service.py", "sender = Sender()", "sender = Sender()\n    raise RuntimeError()"),
        ("test_service.py", "import Sender", "import Sender\nfrom other import *"),
        ("test_service.py", "Response(429)", "Response(429, headers=unknown)"),
        ("test_service.py", "Response(429)", "Response(429, text='unknown')"),
        ("test_service.py", "Response(429)", "Response(429, headers={'Retry-After': 'A'})"),
        (
            "test_service.py",
            "import Sender",
            "import Sender\n\n@pytest.fixture(autouse=True)\ndef hook(): pass",
        ),
        ("service.py", "class Sender:", "class Sender(metaclass=Unknown):"),
        (
            "service.py",
            "class Sender:",
            "class Sender:\n    def __setattr__(self, key, value): pass",
        ),
        ("service.py", "class Sender:", "class Sender:\n    def __new__(cls): return other()"),
        ("service.py", "def send(", "@property\n    def send("),
        ("service.py", "index = 0", "index = self.send(fetch)"),
        ("service.py", "index = 0", "index = 0\n        float = other"),
        ("service.py", "index = 0", "index = 0\n        self.limit = 0"),
        ("service.py", "reply = fetch()", "reply = fetch()\n            reply.status_code = 200"),
        ("service.py", "reply = fetch()", "reply = fetch()\n            raise RuntimeError()"),
        ("service.py", "reply = fetch()", "reply = fetch()\n            yield reply"),
        ("service.py", "while True:", "while False:"),
    ],
)
def test_revocation_on_either_revision(dispatch, controls, path, old, new):
    pair, _, metadata = controls["retry"]
    for side in ("base", "head"):
        request = pair.model_copy(deep=True)
        files = getattr(request, side).files
        assert old in files[path]
        files[path] = files[path].replace(old, new)
        if old == new:
            files["httpx.py"] = "Response = None"
        assert dispatch.prove(request, analyze(request), metadata) == {}


def test_same_call_but_only_untaken_delay_branch_changed(dispatch, controls):
    pair, _, metadata = controls["retry"]
    for side, number in zip((pair.base, pair.head), ("0", "1"), strict=True):
        source = side.files["service.py"]
        side.files["service.py"] = source.replace(
            f'"Retry-After", "{number}"', f'"Retry-After", "0" if True else "{number}"'
        )
    assert dispatch.prove(pair, analyze(pair), metadata) == {}


def test_no_changed_operation_at_later_call(dispatch, controls):
    pair, _, metadata = controls["retry"]
    for side, number in zip((pair.base, pair.head), ("0", "1"), strict=True):
        side.files["service.py"] = (
            side.files["service.py"].replace(f'"Retry-After", "{number}"', '"Retry-After", "0"')
            + f"\n            time.sleep({number})\n"
        )
    assert dispatch.prove(pair, analyze(pair), metadata) == {}


def test_missing_inconsistent_and_conflicting_pins(dispatch, controls):
    pair, _, metadata = controls["retry"]
    report = analyze(pair)
    for value in (
        "",
        "unclosed = [",
        "x" * 210000,
        metadata["base"]["uv.lock"] * 2,
        metadata["base"]["uv.lock"].replace("0.28.1", "0.28.0"),
        metadata["base"]["uv.lock"].replace("pytest-asyncio", "another"),
    ):
        assert dispatch.prove(pair, report, metadata | {"base": {"uv.lock": value}}) == {}


@pytest.mark.parametrize(
    ("case", "outcome", "status"),
    [
        ("immediate", "bypass", 200),
        ("exhausted", "bypass", 429),
        ("forbidden", "bypass", 403),
        ("callback", "bypass", 200),
        ("replaced", "bypass", 200),
        ("before_raise", "raise", None),
        ("invalid", "raise", None),
        ("empty", "raise", None),
        ("setup_success", "bypass", 200),
        ("after_raise", "delay", 429),
    ],
)
def test_diagnostics_are_distinct_from_changed_operation_evidence(
    dispatch, controls, case, outcome, status
):
    pair, _, metadata = controls[case]
    for side in ("base", "head"):
        trace = dispatch.traces(getattr(pair, side), [TEST], metadata[side])[TEST]
        assert trace["outcome"] == outcome
        assert trace["status"] == status
        assert ("delay" in trace["operations"]) is (outcome == "delay")
        if case == "exhausted":
            # Exhaustion short-circuits the status read.
            assert "status" not in trace["operations"]


@pytest.mark.parametrize("case", ["unknown", "unawaited", "wrong_version"])
def test_no_claim_for_unsupported_or_undriven(dispatch, controls, case):
    pair, _, metadata = controls[case]
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])


def test_response_sequence_and_helper_limits(dispatch, controls):
    pair, _, metadata = controls["retry"]
    data = pair.head.files
    data["test_service.py"] = data["test_service.py"].replace(
        "Response(429), Response(200)", ",".join(["Response(429)"] * 65)
    )
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])
    recursive, _, metadata = controls["delegated"]
    files = recursive.head.files
    files["test_service.py"] = files["test_service.py"].replace(
        "return await operation()", "return await drive(operation)"
    )
    assert not dispatch.traces(recursive.head, [TEST], metadata["head"])


def test_generated_status_budget_interactions(dispatch, controls):
    pair, _, metadata = controls["retry"]
    for status in (201, 301, 409, 429, 500, 503, 504):
        for limit in (0, 1, 2):
            head = pair.head.model_copy(deep=True)
            head.files["test_service.py"] = (
                head.files["test_service.py"]
                .replace("Sender()", f"Sender({limit})")
                .replace("Response(429)", f"Response({status})")
            )
            row = dispatch.traces(head, [TEST], metadata["head"])[TEST]
            assert (row["outcome"] == "delay") == (status in {429, 503} and limit > 0)


def test_relocated_classes_methods_and_fixture_names(dispatch, httpx_pair):
    pair, metadata = httpx_pair
    substitutions = {
        "httpx_retries": "service",
        "tests/test_transport.py": "tests/test_driver.py",
        "RetryTransport": "Proxy",
        "_retry_operation_async": "process",
        "test_async_failed_request": "test_first",
        "mock_async_responses": "mock_rows",
        "asleep": "pause",
        "Retry": "Strategy",
    }

    def replace(text):
        for key, value in substitutions.items():
            text = text.replace(key, value)
        return text

    for side in (pair.base, pair.head):
        side.files = {replace(path): replace(value) for path, value in side.files.items()}
        side.files["notes.py"] = "irrelevant = True\n"
    report = analyze(pair)
    proof = dispatch.prove(pair, report, metadata)
    row = proof["tests/test_driver.py::test_first"]["after"]
    assert row["outcome"] == "delay"
    assert row["path"] == [
        "tests/test_driver.py::test_first",
        "service/transport.py::Proxy.handle_async_request",
        "service/transport.py::Proxy.process",
        "service/retry.py::Strategy.pause",
    ]


@pytest.mark.parametrize(
    ("status", "outcome"),
    [(503, "delay"), (500, "bypass"), (401, "bypass"), (201, "bypass")],
)
def test_only_source_collection_determines_eligibility(dispatch, httpx_pair, status, outcome):
    pair, metadata = httpx_pair
    sid = REAL + "failed_request"
    for revision, snapshot in (("base", pair.base), ("head", pair.head)):
        path = "tests/test_transport.py"
        snapshot.files[path] = snapshot.files[path].replace(
            "astatus_codes([(429, None)])", f"astatus_codes([({status}, None)])"
        )
        row = dispatch.traces(snapshot, [sid], metadata[revision])[sid]
        assert (row["status"], row["outcome"]) == (status, outcome)


@pytest.mark.parametrize(
    ("url", "result"),
    [
        ("https://example.com/works", 429),
        ("https://api.invalid/error", 429),
        ("https://example.com/../error", None),
        ("https://example.com/ok?x=1", None),
        ("https://EXAMPLE.COM/FAIL", None),
        ("custom://example.com/fail", None),
    ],
)
def test_only_owned_sequence_determines_result(dispatch, httpx_pair, url, result):
    pair, metadata = httpx_pair
    sid = REAL + "failed_request"
    path = "tests/test_transport.py"
    pair.head.files[path] = pair.head.files[path].replace("https://example.com/fail", url)
    rows = dispatch.traces(pair.head, [sid], metadata["head"])
    if result is None:
        assert not rows
    else:
        assert rows[sid]["status"] == result


def test_distinct_client_uses_mock_default(dispatch, httpx_pair):
    pair, metadata = httpx_pair
    sid = REAL + "failed_request"
    path = "tests/test_transport.py"
    pair.head.files[path] = pair.head.files[path].replace(
        'await client.get("https://example.com/fail")',
        'await client.get("https://example.com/missing")',
    )
    row = dispatch.traces(pair.head, [sid], metadata["head"])[sid]
    assert row["status"] == 200
    assert row["outcome"] == "bypass"


def test_changed_setup_ignored_if_unreached(dispatch, controls):
    pair, _, metadata = controls["setup_success"]
    for revision in (pair.base, pair.head):
        revision.files["test_service.py"] = revision.files["test_service.py"].replace(
            "Sender()", "Sender(-1)"
        )
    assert not dispatch.prove(pair, analyze(pair), metadata)


def test_known_raise_after_sending_dispatches_no_sleep(dispatch, controls):
    pair, _, metadata = controls["retry"]
    for revision in (pair.base, pair.head):
        revision.files["service.py"] = revision.files["service.py"].replace(
            "reply = fetch()", "reply = fetch()\n            raise ValueError()"
        )
    row = dispatch.traces(pair.base, [TEST], metadata["base"])[TEST]
    assert row["outcome"] == "raise"
    assert row["status"] == 429
    assert "delay" not in row["operations"]
    assert not dispatch.prove(pair, analyze(pair), metadata)


def test_short_circuit_blocks_unevaluated_operation(dispatch, controls):
    pair, _, metadata = controls["decision"]
    for revision in (pair.base, pair.head):
        revision.files["test_service.py"] = revision.files["test_service.py"].replace(
            "Sender()", "Sender(0)"
        )
    assert not dispatch.prove(pair, analyze(pair), metadata)


def test_validate_against_revision_syntax(dispatch, controls):
    pair, _, metadata = controls["retry"]
    report = analyze(pair)
    rows = dispatch.prove(pair, report, metadata)
    dispatch.validate(pair, report, metadata, rows)
    rows[TEST]["before"]["operations"]["decision"][1] += 1
    with pytest.raises(ValueError):
        dispatch.validate(pair, report, metadata, rows)


def test_misdirected_hop_cannot_certify_response(dispatch, httpx_pair):
    pair, metadata = httpx_pair
    report = analyze(pair)
    rows = dispatch.prove(pair, report, metadata)
    dispatch.validate(pair, report, metadata, rows)
    rows[REAL + "failed_request"]["after"]["hops"][0]["target"][0] = POLICY
    with pytest.raises(ValueError):
        dispatch.validate(pair, report, metadata, rows)


def test_removed_evidence_fails_validation(dispatch, controls):
    pair, _, metadata = controls["bound"]
    with pytest.raises(ValueError):
        dispatch.validate(pair, analyze(pair), metadata, {})


@pytest.mark.parametrize(
    "change",
    [
        "from service import Sender as setup_function\n",
        "import pytest as pytest_plugins\n",
        "from unittest.mock import Mock as setUpModule\n",
        "from service import Sender as __getattr__\n",
        "def pytest_configure(): pass\n",
        "exec_unknown()\n",
        "unknown.field = 5\n",
        "del Response\n",
    ],
)
def test_collection_effects_are_not_a_clean_environment(dispatch, controls, change):
    pair, _, metadata = controls["retry"]
    pair.head.files["test_service.py"] += change
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])


def test_guard_ignores_unrelated_increment(dispatch, httpx_pair):
    pair, metadata = httpx_pair
    sid = REAL + "failed_request"
    pair.head.files[POLICY] = pair.head.files[POLICY].replace(
        "attempts_made=self.attempts_made + 1", "attempts_made=self.total + 1"
    )
    rows = dispatch.traces(pair.head, [sid], metadata["head"])
    if sid in rows:
        assert rows[sid]["attempts"] is None
        assert "increment" not in rows[sid]["operations"]


def test_unknown_custom_mock_yield_does_not_supply_a_fixture(dispatch, httpx_pair):
    pair, metadata = httpx_pair
    sid = REAL + "failed_request"
    path = "tests/test_transport.py"
    pair.head.files[path] = pair.head.files[path].replace(
        "yield mock_asleep, status_code_sequences", "return mock_asleep, status_code_sequences"
    )
    assert not dispatch.traces(pair.head, [sid], metadata["head"])


def test_copied_headers_do_not_describe_another_response(dispatch, controls):
    pair, _, metadata = controls["retry"]
    pair.head.files["service.py"] = pair.head.files["service.py"].replace(
        "reply.headers.get", "dict().get"
    )
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])


def test_dictionary_overwrite_cannot_shadow_builtin(dispatch, controls):
    pair, _, metadata = controls["retry"]
    pair.head.files["service.py"] = pair.head.files["service.py"].replace(
        "reply.headers.get", "obj.unknown().get"
    )
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])


def test_no_implicit_retry_after_trust(dispatch, controls):
    pair, _, metadata = controls["header"]
    pair.head.files["test_service.py"] = pair.head.files["test_service.py"].replace(
        '"Retry-After": "6"', '"Retry-After": "6", "reTRY-afTER": "2"'
    )
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])


@pytest.mark.parametrize(
    "declaration",
    [
        "def test_registration(arg: Sender.__dict__['unknown']): pass",
        "def test_registration(arg: Sender.send): pass",
        "def test_registration(arg: Missing): pass",
        "def test_registration(arg: Sender[str]): pass",
        "def test_registration(arg: func()): pass",
        "from httpx import missing",
    ],
)
def test_unverified_annotation_registration_blocks_proof(dispatch, controls, declaration):
    pair, _, metadata = controls["retry"]
    pair.head.files["test_service.py"] += declaration + "\n"
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])


@pytest.mark.parametrize("bad", ["'text'.unknown", "Response.missing", "fetch.unknown"])
def test_missing_attribute_stops_before_dispatch(dispatch, controls, bad):
    pair, _, metadata = controls["retry"]
    pair.head.files["test_service.py"] = pair.head.files["test_service.py"].replace(
        "sender.send(fetch)", f"unused = {bad}\n    sender.send(fetch)"
    )
    assert not dispatch.traces(pair.head, [TEST], metadata["head"])


def test_header_lookup_outside_the_changed_action(dispatch, controls):
    pair, _, metadata = controls["retry"]
    for side, n in zip((pair.base, pair.head), (1, 2), strict=True):
        source = side.files["service.py"]
        side.files["service.py"] = source.replace(
            'time.sleep(float(reply.headers.get("Retry-After", "0")))',
            f"unused = reply.headers\n            time.sleep({n})",
        )
    assert not dispatch.prove(pair, analyze(pair), metadata)

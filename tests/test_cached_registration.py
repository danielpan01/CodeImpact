"""Separate an added cached getter from unrelated calls on a fixture receiver."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest, Snapshot

V9 = Path(__file__).resolve().parents[1] / "datasets/real-v9"
MODULE = """from functools import cached_property

class Message:
    def caption(self):
        return "visible"

    def version(self):
        return 1
"""
GETTER = """
    @cached_property
    def identifier(self):
        return "key"
"""
TESTS = """import pytest
from messages import Message

@pytest.fixture
def sample():
    return Message()

def test_visible(sample):
    assert sample.caption() == "visible"
    assert sample.version() == 1

def test_detail(sample):
    assert sample.version() == 1
"""


def request(module=MODULE, tests=TESTS):
    return AnalysisRequest(
        base=Snapshot(files={"messages.py": module, "test_messages.py": tests}),
        head=Snapshot(
            files={
                "messages.py": module + GETTER,
                "test_messages.py": tests + '    assert sample.identifier == "key"\n',
            }
        ),
    )


def rows(req):
    result = analyze(req)
    validate_report(req, result)
    return {r.symbol: r for r in result.recommendations}


@pytest.mark.parametrize("old,new", [("Message", "Message"), ("Message", "Invoice")])
def test_closed_fixture_calls_bypass_an_added_cached_property(old, new):
    req = request(MODULE.replace(old, new), TESTS.replace(old, new))
    selected = rows(req)
    assert set(selected) == {"test_messages.py::test_detail"}
    assert selected["test_messages.py::test_detail"].reason == "Test itself changed"


@pytest.mark.parametrize(
    "setup",
    [
        "item = Message()\n    getattr(item, 'identifier', None)\n    return item",
        "return factory(Message)",
    ],
)
def test_unproved_setup_keeps_import_path(setup):
    selected = rows(request(tests=TESTS.replace("return Message()", setup)))
    sid = "test_messages.py::test_visible"
    assert selected[sid].evidence_path == [
        sid,
        "test_messages.py::<module>",
        "messages.py::<module>",
    ]


def test_registration_observer_or_independent_body_edit_retains_evidence():
    req = request()
    observed = "registered = hasattr(Message, 'identifier')\n"
    req.base.files["messages.py"] += observed
    req.head.files["messages.py"] += observed
    sid = "test_messages.py::test_visible"
    assert sid in rows(req)
    req = request()
    req.head.files["messages.py"] = req.head.files["messages.py"].replace(
        'return "visible"', 'return "different"'
    )
    assert sid in rows(req)


def test_pinned_transport_boundary_and_direct_test_evidence():
    case = json.loads((V9 / "cases/pybotb_registration.json").read_bytes())
    selected = rows(AnalysisRequest.model_validate(case["request"]))
    frozen = json.loads((V9 / "first-result.json").read_bytes())
    expected = frozen["cases"]["pybotb_registration"]["evidence"]["merged"]["recommendations"]
    assert {k: v.model_dump(mode="json") for k, v in selected.items()} == {
        r["symbol"]: r for r in expected
    }
    misc = selected["tests/test_botb_api.py::test_botb_api_misc"]
    assert (misc.evidence_path, misc.path_revision, misc.score) == (
        [misc.symbol, "tests/test_botb_api.py::<module>", "pybotb/botb.py::<module>"],
        "both",
        40,
    )


def test_existing_fixture_reads_edited_getter_before_return():
    original = MODULE + GETTER
    tests = TESTS.replace(
        "return Message()", "item = Message()\n    item.identifier\n    return item"
    )
    req = request(tests=tests)
    req.base.files["messages.py"] = original
    req.head.files["messages.py"] = original.replace('return "key"', 'return "edited"')
    req.head.files["test_messages.py"] = tests
    selected = rows(req)
    assert set(selected) == {"test_messages.py::test_visible", "test_messages.py::test_detail"}
    for row in selected.values():
        assert row.path_revision == "both"
        assert row.evidence_path[-1] == "messages.py::<module>"


@pytest.mark.parametrize("side", ["base", "head"])
def test_one_sided_unknown_initialization_retains_path(side):
    req = request()
    getattr(req, side).files["messages.py"] += "observe(Message)\n"
    sid = "test_messages.py::test_visible"
    assert rows(req)[sid].evidence_path == [
        sid,
        "test_messages.py::<module>",
        "messages.py::<module>",
    ]


def test_independent_resolved_change_keeps_its_call_evidence():
    req = request()
    for snapshot, value in ((req.base, 1), (req.head, 2)):
        snapshot.files["messages.py"] += f"\ndef counter():\n    return {value}\n"
        snapshot.files["test_messages.py"] = (
            snapshot.files["test_messages.py"]
            .replace("from messages import Message", "from messages import Message, counter")
            .replace("assert sample.caption()", "assert counter()\n    assert sample.caption()")
        )
    sid = "test_messages.py::test_visible"
    assert rows(req)[sid].evidence_path == [sid, "messages.py::counter"]


@pytest.mark.parametrize("only, count", [("tests/", 1), ("pybotb/", 12)])
def test_pinned_neighbor_and_production_edits_in_isolation(only, count):
    case = json.loads((V9 / "cases/pybotb_registration.json").read_bytes())
    req = AnalysisRequest.model_validate(case["request"])
    for path, text in req.base.files.items():
        if not path.startswith(only):
            req.head.files[path] = text
    selected = rows(req)
    assert len(selected) == count
    botbr = "tests/test_botb_api.py::test_botb_api_botbr"
    misc = "tests/test_botb_api.py::test_botb_api_misc"
    if only == "tests/":
        assert selected[botbr].evidence_path == [botbr]
    else:
        assert selected[misc].evidence_path == [
            misc,
            "tests/test_botb_api.py::<module>",
            "pybotb/botb.py::<module>",
        ]
        assert selected[misc].path_revision == "both"


def test_default_argument_does_not_request_the_fixture():
    source = MODULE + GETTER
    tests = TESTS.replace(
        "return Message()", "item = Message()\n    item.identifier\n    return item"
    ).replace(
        'def test_visible(sample):\n    assert sample.caption() == "visible"\n'
        "    assert sample.version() == 1",
        "def test_visible(sample=None):\n    assert sample is None",
    )
    req = request(tests=tests)
    req.base.files["messages.py"] = source
    req.head.files["messages.py"] = source.replace('return "key"', 'return "edited"')
    req.head.files["test_messages.py"] = tests
    assert set(rows(req)) == {"test_messages.py::test_detail"}

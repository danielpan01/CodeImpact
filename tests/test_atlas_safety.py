from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def guard(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import atlas_safety

    return atlas_safety


def request(files, change="47", updated="93", head=None):
    return AnalysisRequest.model_validate(
        dict(
            base=dict(files=files),
            head=dict(
                files={p: t.replace(change, updated) for p, t in files.items()} | (head or {})
            ),
        )
    )


def async_source(test, provider="return supply"):
    return request(
        {
            "test_ticket.py": f"""import pytest
from pricing import supply
@pytest.fixture
def counter():
    {provider}

{test}
""",
            "pricing.py": "def supply():\n    return 47\n",
        }
    )


@pytest.mark.parametrize("marker", ["@pytest.mark.asyncio\n", ""])
def test_unscheduled_coroutine(guard, marker):
    pair = async_source(marker + "async def test_ticket(counter):\n    counter()")
    row = guard.generic(pair, "test_ticket.py::test_ticket", "pricing.py::supply")
    assert row["action"] == "retain"


@pytest.mark.parametrize("fn", ["def", "@pytest.mark.asyncio\nasync def"])
def test_sync_prerequisite_can_finish_first(guard, fn):
    pair = async_source(fn + " test_ticket(counter):\n    pass", "return supply()")
    assert (
        guard.generic(pair, "test_ticket.py::test_ticket", "pricing.py::supply")["action"] == "add"
    )


def test_sync_body(guard):
    pair = async_source("def test_ticket(counter):\n    counter()")
    assert (
        guard.generic(pair, "test_ticket.py::test_ticket", "pricing.py::supply")["action"] == "add"
    )


@pytest.mark.parametrize(
    "source",
    [
        "class Rider:\n def __slots__(self): pass",
        "class Rider:\n __slots__ = 1",
        "class Rider:\n def __new__(cls): pass",
        "class Rider:\n def __init_subclass__(cls): pass",
        "class Rider:\n def __classcell__(cls): pass",
        "class Rider:\n def __set_name__(self, owner, name): pass",
        "class Rider:\n def __getattr__(self, key): pass",
        "class Rider:\n x = proxy()",
        "class Rider(metaclass=Meta): pass",
        "class Rider(base()): pass",
        "@wrapped\nclass Rider: pass",
        "class Rider:\n x=1\n x=2",
        "class Rider: pass\nRider=None",
        "class Rider:\n if choose: x=0",
        "class Rider:\n def x(self): pass\n def x(self): pass",
        "class Rider:\n raise ValueError",
    ],
)
@pytest.mark.parametrize("side", ["base", "head"])
def test_construction_precedes_delivery(guard, source, side):
    pair = setup_pair()
    getattr(pair, side).files["pricing.py"] = source
    assert guard.setup(pair, TEST, TARGET)["action"] == "retain"


TEST = "test_ticket.py::TestStation.test_ticket"
TARGET = "test_ticket.py::TestStation.setUp"


def setup_pair():
    return request(
        {
            "test_ticket.py": """import unittest
from pricing import Rider

class TestStation(unittest.TestCase):
    def setUp(self):
        self.amount = self.audited(47)

    def audited(self, amount):
        return amount

    def test_ticket(self):
        pass
""",
            "pricing.py": "class Rider:\n def __init__(self): pass\n",
        }
    )


def test_plain_import_and_source_identity(guard):
    p = setup_pair()
    assert guard.setup(p, TEST, TARGET)["action"] == "add"
    p.head.files["pricing.py"] += "class T:\n def __slots__(self): pass\n"
    assert guard.setup(p, TEST, TARGET)["action"] == "retain"


@pytest.mark.parametrize("path", ["test_ticket.py", "pricing.py"])
@pytest.mark.parametrize(
    "extra",
    [
        "__test__=False",
        "class Wrong:\n __slots__=1",
        "class Wrong:\n __classcell__=1",
        "def other(self,self): pass",
        "__debug__=4",
        "class Incorrect(metaclass=Base): pass",
        "class Active:\n holder=build()",
    ],
)
def test_import_failure_precedes_delivery(guard, path, extra):
    pair = async_source("def test_ticket(counter):\n    counter()")
    pair.base.files[path] += "\n" + extra + "\n"
    assert (
        guard.generic(pair, "test_ticket.py::test_ticket", "pricing.py::supply")["action"]
        == "retain"
    )


def test_inherited_observation_needs_matching_terminal(guard):
    c = async_source("def test_ticket(counter):\n    counter()")
    sid = "test_ticket.py::test_ticket"
    cert = guard.generic(c, sid, "pricing.py::supply")
    cert["before"]["expression"][1] += 1
    assert guard.recheck(c, sid, cert)["action"] == "retain"

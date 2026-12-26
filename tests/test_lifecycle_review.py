"""Independent negative controls for lifecycle order, binding and delivery."""

from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

TARGET = "transport.py::send"
UNIT = """import unittest
from transport import send

class Station(unittest.TestCase):
    def setUp(self):
        send()

    def test_route(self):
        pass
"""
FIXTURE = """import pytest
from transport import send

@pytest.fixture
def clock():
    return send

def test_route(clock):
    clock()
"""
LIB = """def send(number=6):
    return 700
"""


@pytest.fixture
def probe(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_flow import prove

    def inspect(source, lib=LIB, **others):
        before = {"test_platform.py": source, "transport.py": lib, **others}
        after = before | {"transport.py": lib.replace("700", "701")}
        pair = AnalysisRequest.model_validate(dict(base={"files": before}, head={"files": after}))
        name = "Station.test_route" if "class Station" in source else "test_route"
        return prove(pair, "test_platform.py::" + name, TARGET)["action"]

    return inspect


def test_plain_setup_and_fresh_function(probe):
    assert probe(UNIT) == "add"
    assert probe(FIXTURE) == "add"


@pytest.mark.parametrize(
    "method",
    [
        "    @unittest.skip('closed')\n    def test_route(self):",
        "    __unittest_skip__ = True\n    def test_route(self):",
        "    def run(self, result=None): pass\n    def test_route(self):",
        "    def _callSetUp(self): pass\n    def test_route(self):",
    ],
)
def test_unittest_delivery_invalidates_setup(probe, method):
    assert probe(UNIT.replace("    def test_route(self):", method)) == "retain"


def test_async_setup_requires_an_awaiting_runner(probe):
    assert probe(UNIT.replace("setUp", "asyncSetUp")) == "retain"
    isolated = UNIT.replace("unittest.TestCase", "unittest.IsolatedAsyncioTestCase")
    assert probe(isolated.replace("def setUp", "async def setUp")) == "retain"


def test_generator_test_is_not_a_regular_pytest_body(probe):
    assert probe(FIXTURE + "    yield 2\n") == "retain"


@pytest.mark.parametrize(
    "lib",
    [
        LIB.replace("number=6", "number=1/0"),
        LIB.replace("number=6", "number: UnknownType=6"),
        LIB.replace("number=6", "number: 'class'=6"),
        "raise RuntimeError('closed')\n" + LIB,
    ],
)
def test_import_or_default_error_blocks_test_entry(probe, lib):
    assert probe(FIXTURE.replace("    clock()", "    clock(8)"), lib) == "retain"


def test_fixture_return_must_yield_when_generator_shape_is_present(probe):
    source = FIXTURE.replace("return send", "return send\n    yield send")
    assert probe(source) == "retain"


def test_shadowed_decorator_cannot_hide_a_competing_autouse_fixture(probe):
    source = (
        FIXTURE
        + """
flags = {"autouse": True}
@pytest.fixture(**flags)
def disabled():
    raise RuntimeError()
"""
    )
    assert probe(source) == "retain"


@pytest.mark.parametrize(
    "extra",
    [
        """
def replace(fn):
    return pytest.fixture(name="clock")(fn)

@replace
def alternative():
    return lambda: None
""",
        """
if True:
    @pytest.fixture
    def clock():
        return lambda: None
""",
    ],
)
def test_competing_fixture_variants_are_not_silent(probe, extra):
    provider = FIXTURE.partition("def test_route")[0]
    request = "import pytest\ndef test_route(clock): clock()\n"
    assert probe(request + extra, **{"conftest.py": provider}) == "retain"


def test_relative_import_above_root(probe):
    assert probe(FIXTURE.replace("from transport", "from ..transport")) == "retain"


def test_premature_import_cycle(probe):
    assert probe(FIXTURE, "from test_platform import clock\n" + LIB) == "retain"


def test_decorator_used_before_it_is_imported(probe):
    assert probe(FIXTURE.replace("import pytest\n", "") + "import pytest\n") == "retain"


def test_replaced_test_definition(probe):
    assert probe(FIXTURE + "test_route = None\n") == "retain"


def test_lifecycle_receiver_class_replacement(probe):
    lib = (
        LIB
        + """
class Quiet:
    def forward(self): pass

class Device:
    def __init__(self):
        self.__class__ = Quiet

    def forward(self): send()
"""
    )
    source = UNIT.replace("import send", "import Device").replace("send()", "Device().forward()")
    assert probe(source, lib) == "retain"

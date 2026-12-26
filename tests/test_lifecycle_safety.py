"""Independent controls for identity isolation and prerequisite delivery."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def sources(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def test_function_local_alias_can_supply_the_singleton():
    from scripts.lifecycle_identity import prove
    from tests.test_lifecycle_identity import APP, SID, TARGET, TEST, example

    module = (
        APP
        + """
def provide():
    from demo import FIRST as local_token
    return local_token
"""
    )
    source = "from demo.dispatch import provide\n" + TEST
    pair = example("provide()", src=module, call=source)
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "declaration,extra",
    [
        ("async def visit", ""),
        ("def visit", " yield 4\n"),
        ("def visit", " \nif True: raise RuntimeError()\n"),
    ],
)
def test_registration_does_not_guarantee_matcher_delivery(declaration, extra):
    from scripts.lifecycle_identity import prove
    from tests.test_lifecycle_identity import APP, SID, TARGET, example

    pair = example(src=APP.replace("def visit", declaration) + extra)
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "declaration",
    [
        "def bad(x:int[str]): pass",
        "import typing\ndef bad(x:typing.Invalid):pass",
        "class Stuck(MissingBase):pass",
        "from studio import MissingObject",
        "class Other:\n def __init_subclass__(cls):raise RuntimeError\nclass Third(Other):pass",
    ],
)
def test_known_failing_prerequisites(declaration):
    from scripts.lifecycle_flow import prove
    from tests.test_lifecycle_flow import CALL, SID, TARGET, sample

    pair = sample(call=CALL + "\n" + declaration + "\n")
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "change",
    [
        "def setUpModule():raise RuntimeError\n",
        "import pytest\nclass TestNight(Rail):\n @pytest.fixture(autouse=True)\n"
        " def abort(self): raise RuntimeError()\n def test_signal(self):self.push(key='blue')\n",
        "class TestNight(Rail):\n def setup_method(self):raise RuntimeError()\n"
        " def test_signal(self):self.push(key='blue')\n",
    ],
)
def test_other_unittest_prerequisites(change):
    from scripts.lifecycle_flow import prove
    from tests.test_lifecycle_flow import MEMBER, TARGET, UNIT, sample

    case = UNIT.partition("class TestNight")[0] if "class TestNight" in change else UNIT
    pair = sample(case + change, "")
    assert prove(pair, MEMBER, TARGET)["action"] == "retain"


def test_unittest_is_an_actual_mro_participant():
    from scripts.lifecycle_flow import prove
    from tests.test_lifecycle_flow import MEMBER, TARGET, UNIT, sample

    # TestCase.setUp wins over the second base.
    case = UNIT.replace("Rail(unit.TestCase)", "Rail").replace(
        "TestNight(Rail)", "TestNight(unit.TestCase,Rail)"
    )
    pair = sample(case, "")
    assert prove(pair, MEMBER, TARGET)["action"] == "retain"


def test_local_annotation_is_not_an_executable_edit():
    from scripts.lifecycle_flow import prove
    from tests.test_lifecycle_flow import LIB, SID, TARGET, sample

    pair = sample(lib=LIB.replace("return 21", "local: int"))
    pair.head.files["src/studio.py"] = pair.head.files["src/studio.py"].replace(
        "local: int", "local: str"
    )
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "replace,edited",
    [
        ("test_case(self):\n  self.", "test_case(Z):\n  Z."),
        ("setUp(self):\n  self.", "setUp(demo):\n  demo."),
        ("  self.check([Z]", "  with self.assertRaises(unittest):\n   self.check([Z]"),
    ],
)
def test_identity_requires_unshadowed_bindings_and_live_context(replace, edited):
    from scripts.lifecycle_identity import prove
    from tests.test_lifecycle_identity import SID, TARGET, TEST, example

    assert replace in TEST
    assert prove(example(call=TEST.replace(replace, edited)), SID, TARGET)["action"] == "retain"

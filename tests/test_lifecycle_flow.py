"""Independent source fragments for the offline inference boundary."""

from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def prove(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_flow import prove

    return prove


LIB = """class Meter:
 def __init__(self, mode):
  self.mode = mode
 def send(self, *, key):
  if key != self.mode:
   return False
  return 21
"""
FIX = """from pytest import fixture as serve
from studio import Meter
@serve(name="dial")
def office():
 return Meter("blue")
@serve
def dispatch(dial):
 def route(value="blue"):
  return dial.send(key=value)
 return route
"""
CALL = """def test_signal(dispatch):
 dispatch()
"""
SID = "checks/sub/test_new.py::test_signal"
TARGET = "src/studio.py::Meter.send"


def sample(call=CALL, fix=FIX, lib=LIB, **extra):
    files = {SID.split("::")[0]: call, "checks/conftest.py": fix, "src/studio.py": lib, **extra}
    return AnalysisRequest.model_validate(
        {
            "base": {"files": files},
            "head": {"files": {p: t.replace("21", "22") for p, t in files.items()}},
        }
    )


def test_returned_captured_lexical_value(prove):
    facts = prove(sample(), SID, TARGET)
    assert facts["action"] == "add"
    for side in ("before", "after"):
        trace = facts[side]["steps"]
        assert trace[0]["symbol"] == SID
        assert trace[-1]["symbol"] == TARGET
        assert {"fixture", "return", "invoke", "branch", "operation"} <= {s["kind"] for s in trace}


@pytest.mark.parametrize(
    "broken",
    [
        sample(CALL.replace("dispatch()", "return dispatch")),
        sample(CALL.replace("dispatch()", 'dispatch("red")')),
        sample(CALL.replace("dispatch()", "raise RuntimeError\n dispatch()")),
        sample(CALL.replace("dispatch()", "dispatch=object()\n dispatch()")),
        sample(fix=FIX.replace("return route", "dial = None\n return route")),
        sample(fix=FIX.replace("return route", "return route if flag else None")),
        sample(fix=FIX.replace("office()", "office(dispatch)")),
        sample(fix=FIX.replace('name="dial"', "name=get_name()")),
        sample(fix=FIX + "\nMeter=unknown\n"),
        sample(fix=FIX + "\npytest_plugins=get_plugins()\n"),
        sample(lib=LIB + " def __getattr__(self, attr): return 7\n"),
        sample(lib=LIB.replace("class Meter:", "class Meter(metaclass=Other):")),
        sample(lib=LIB.replace("class Meter:", "class Meter(get_base()):")),
        sample(lib=LIB + "Meter.send = fake\n"),
        sample(CALL.replace("dispatch()", "request.getfixturevalue(name)\n dispatch()")),
        sample(
            **{
                "checks/sub/conftest.py": "from pytest import fixture\n"
                "@fixture\ndef dial():return None\n"
            }
        ),
    ],
)
def test_unsupported_is_not_a_dependency_or_exclusion(prove, broken):
    assert prove(broken, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "declaration,requested,invocation",
    [
        ("@serve\ndef use(dial):return dial.send", "use", "use(key='blue')"),
        ("@serve\ndef use(dial):yield dial", "use", "use.send(key='blue')"),
        ("@serve\ndef use():return Meter", "use", "use('blue').send(key='blue')"),
        (
            "import studio\n@serve\ndef use():return studio",
            "use",
            "use.Meter('blue').send(key='blue')",
        ),
        ("@serve\ndef use(dispatch):return dispatch()", "use", "pass"),
        ("@serve(autouse=True)\ndef use(dispatch):return dispatch()", "", "pass"),
    ],
)
def test_provided_values_and_invocation_in_setup(prove, declaration, requested, invocation):
    pair = sample(f"def test_signal({requested}):\n {invocation}\n", FIX + declaration + "\n")
    assert prove(pair, SID, TARGET)["action"] == "add"


UNIT = """import unittest as unit
from studio import Meter as Station
class Depot(Station):
 def __init__(self):
  super().__init__("blue")
class Rail(unit.TestCase):
 def setUp(self):
  self.push=Depot().send
class TestNight(Rail):
 def test_signal(self):
  self.push(key="blue")
"""
MEMBER = SID.replace("::", "::TestNight.")


def test_inherited_setup_and_mixed_revisions(prove):
    pair = sample(UNIT, "")
    assert prove(pair, MEMBER, TARGET)["action"] == "add"
    pair.base.files[SID.split("::")[0]] = UNIT.replace("blue", "red", 1)
    assert prove(pair, MEMBER, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "change",
    [
        " def setUp(self):pass\n",
        " def __getattribute__(self,key):raise ValueError\n",
        " @unit.skip('closed')\n",
        " def setUp(self):raise RuntimeError\n",
    ],
)
def test_effective_setup(prove, change):
    pair = sample(UNIT.replace(" def test_signal", change + " def test_signal"), "")
    assert prove(pair, MEMBER, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "fix,call,extension",
    [
        (
            FIX + "@serve\ndef runner(request):return request.getfixturevalue('dial')\n",
            "def test_signal(runner): runner.send(key='blue')\n",
            "",
        ),
        (
            FIX + "from functools import partial\n"
            "@serve\ndef runner(dial):return partial(dial.send,key='red')\n",
            "def test_signal(runner): runner(key='blue')\n",
            "",
        ),
        (
            FIX + "@serve\ndef runner():return Meter.create()\n",
            "def test_signal(runner): runner.send(key='blue')\n",
            " @classmethod\n def create(cls):return cls('blue')\n",
        ),
        (
            FIX + "@serve\ndef runner():return Meter('blue')\n",
            "def test_signal(runner): runner('blue')\n",
            " def __call__(self,v): return self.send(key=v)\n",
        ),
        (
            FIX + "@serve\ndef runner(dispatch):dispatch()\n",
            "import pytest\n@pytest.mark.usefixtures('runner')\ndef test_signal():pass\n",
            "",
        ),
        (
            FIX + "@serve\ndef runner(dial):return dial.send\n",
            "import pytest\n"
            "@pytest.mark.asyncio\nasync def test_signal(runner):runner(key='blue')\n",
            "",
        ),
        (
            FIX + "@serve\ndef runner(dial):return dial.ready\n",
            "def test_signal(runner):runner(key='blue')\n",
            " @property\n def ready(self):return self.send\n",
        ),
    ],
)
def test_explicit_provider_and_forwarding(prove, fix, call, extension):
    assert prove(sample(call, fix, LIB + extension), SID, TARGET)["action"] == "add"


@pytest.mark.parametrize(
    "fix,call",
    [
        (
            FIX + "@serve\ndef runner(request):return request.getfixturevalue(chosen)\n",
            "def test_signal(runner): runner.send(key='blue')\n",
        ),
        (
            FIX + "from functools import partial\n"
            "@serve\ndef runner(dial):return partial(dial.send,key='blue')\n",
            "def test_signal(runner): runner(key='red')\n",
        ),
        (FIX, "async def test_signal(dispatch):dispatch()\n"),
        (FIX + "@serve(autouse=True)\ndef explode():raise RuntimeError()\n", CALL),
        (FIX.replace("office():", "office():\n assert False"), CALL),
    ],
)
def test_unproved_delivery(prove, fix, call):
    assert prove(sample(call, fix), SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "pair",
    [
        sample(lib=LIB + "\nclass SideEffect:\n raise RuntimeError()\n"),
        sample(lib=LIB + "\nclass SideEffect:\n flag = 1/0\n"),
        sample(lib=LIB + "\n@hack\nclass SideEffect:pass\n"),
        sample(call=CALL + "\n@pytest.fixture(autouse=True)\ndef halt():raise RuntimeError\n"),
        sample(
            fix=FIX.replace("from studio import Meter", "from lab.studio import Meter"),
            **{"lab/__init__.py": "raise Exception()\n", "lab/studio.py": LIB},
        ),
        sample(fix=FIX + "\nunknown = missing_name\n"),
        sample(lib=LIB.replace("self.mode = mode", "self.mode = mode\n  self.mode = 'red'")),
        sample(
            fix=FIX + "\nclass SideEffect:\n @property\n def x(self):return 5\n z = missing()\n"
        ),
        sample(CALL.replace("dispatch()", "dispatch(other=2)")),
    ],
)
def test_unsupported_setup_is_not_success(prove, pair):
    assert prove(pair, SID, TARGET)["action"] == "retain"


def test_package_can_load_submodule_before_its_explicit_import(prove):
    pair = sample(fix=FIX.replace("from studio", "from observatory.studio"))
    for side in (pair.base, pair.head):
        side.files["src/observatory/studio.py"] = side.files.pop("src/studio.py")
        side.files["src/observatory/__init__.py"] = "from .studio import Meter\n"
    assert prove(pair, SID, TARGET.replace("src/", "src/observatory/"))["action"] == "add"


@pytest.mark.parametrize(
    "extra",
    [
        "q: int = crash()",
        "class Error(1 / 0): pass",
        "marker = (1 / 0,)",
        "def invalid(a=Meter.missing): pass",
        "from functools import wraps\n@wraps(1 / 0)\ndef wrapped(): pass",
        "def property(v): raise RuntimeError\nclass Sample:\n @property\n def bad(self): pass",
        "class Holder:\n staticmethod = 1\n @staticmethod\n def safe(): pass",
    ],
)
def test_other_executable_headers_prevent_fixture_delivery(prove, extra):
    pair = sample(lib=LIB + "\n" + extra + "\n")
    assert prove(pair, SID, TARGET)["action"] == "retain"


def test_awaiting_a_boolean_does_not_continue(prove):
    text = """import pytest
from studio import Meter
@pytest.mark.asyncio
async def test_signal(dial, dispatch):
 await isinstance(dial, Meter)
 dispatch()
"""
    assert prove(sample(text), SID, TARGET)["action"] == "retain"


def test_unittest_with_pytest_prior_setup(prove):
    setup = "from pytest import fixture\n@fixture(autouse=True)\ndef stop():raise RuntimeError\n"
    assert prove(sample(UNIT, setup), MEMBER, TARGET)["action"] == "retain"


@pytest.mark.parametrize("prepare", [False, True])
def test_warm_ancestor_does_not_expand_the_inheritance_budget(prove, prepare):
    from scripts.lifecycle_ir import Revision
    from scripts.scope_companion import Blocked

    classes = "class Base: pass\n" + "".join(
        f"class Base{i}(Base{(i - 1) or ''}):pass\n" for i in range(1, 7)
    )
    rev = Revision(sample(lib=classes).head)
    if prepare:
        assert len(rev.lineage("src/studio.py::Base5")) == 6
    with pytest.raises(Blocked):
        rev.lineage("src/studio.py::Base6")

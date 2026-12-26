from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def prove(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_identity import prove

    return prove


APP = """from collections.abc import Iterable
from itertools import zip_longest
class Marker: pass
FIRST=Marker()
EMPTY=Marker()
def visit(keys, items):
 if not isinstance(keys, Iterable) or not isinstance(items, Iterable):
  return False, []
 saved = []
 pairs=list(zip_longest(keys,items,fillvalue=EMPTY))
 for index,(key,value) in enumerate(pairs):
  if key is FIRST:
   if index != 0:
    raise ValueError()
  else:
   return False
"""
TEST = """import unittest
from demo import FIRST as Z
import demo
class TestPlan(unittest.TestCase):
 def setUp(self):
  self.check=demo.visit
 def test_case(self):
  self.check([Z], [9])
"""
SID = "suite/test_unit.py::TestPlan.test_case"
TARGET = "demo/dispatch.py::visit"


def example(arg="Z", extra="", src=APP, call=TEST):
    files = {
        "demo/dispatch.py": src,
        "demo/__init__.py": "from .dispatch import FIRST,visit\n",
        "suite/test_unit.py": call.replace("[Z]", f"[{arg}]") + extra,
    }
    return AnalysisRequest.model_validate(
        {
            "base": {"files": files},
            "head": {"files": {k: v.replace("index != 0", "index == 0") for k, v in files.items()}},
        }
    )


def test_changed_identity_gate(prove):
    assert prove(example(), SID, TARGET)["action"] == "add"
    assert prove(example("2"), SID, TARGET)["action"] == "remove"


@pytest.mark.parametrize(
    "pair",
    [
        example("2", "  self.check([Z],[2])\n"),
        example("2", "  getattr(self,name)()\n"),
        example("2", src=APP + "bad=visit([FIRST],[1])\n"),
        example("2", src=APP.replace(" is FIRST", " == FIRST")),
        example("2", src=APP.replace("EMPTY=Marker()", "EMPTY=FIRST")),
        example(
            "2",
            src=APP.replace("class Marker: pass", "class Marker:\n def __new__(cls):return shared"),
        ),
        example("2", call=TEST.replace("demo.visit", "demo.visit\n  self.check([Z],[2])")),
        example("Z", call=TEST.replace("  self.check([", "  raise Exception()\n  self.check([")),
        example("Z", call=TEST + "\nZ=other\n"),
    ],
)
def test_no_ambient_proof(prove, pair):
    assert prove(pair, SID, TARGET)["action"] == "retain"


@pytest.mark.parametrize(
    "change",
    [
        dict(
            extra="  from inspect import getmembers\n"
            "  self.check([dict(getmembers(demo))['FIRST']],[9])\n"
        ),
        dict(extra="  demo.visit([Z],[1])\n"),
        dict(extra="  self.check([__builtins__.get('getattr')(demo,'FIRST')],[1])\n"),
        dict(
            src=APP.replace(
                "FIRST=Marker()",
                "FIRST=Marker()\nfrom inspect import getmembers\n"
                "def obtain(): return dict(getmembers(module))['FIRST']",
            )
        ),
        dict(src=APP + "\nfrom inspect import getmembers\n"),
    ],
)
def test_block_introspection(prove, change):
    assert prove(example("1", **change), SID, TARGET)["action"] == "retain"


def test_receiver_name_cannot_also_supply_the_import(prove):
    ambiguous = TEST.replace("setUp(self):\n  self.check", "setUp(demo):\n  demo.check")
    assert prove(example(call=ambiguous), SID, TARGET)["action"] == "retain"


def test_definition_order_must_allow_allocator_to_run(prove):
    delayed = APP.replace("class Marker: pass\n", "") + "\nclass Marker: pass\n"
    assert prove(example(src=delayed), SID, TARGET)["action"] == "retain"


def test_generator_setup_is_never_consumed(prove):
    delayed = TEST.replace("self.check=demo.visit", "self.check=(yield demo.visit)")
    assert prove(example(call=delayed), SID, TARGET)["action"] == "retain"

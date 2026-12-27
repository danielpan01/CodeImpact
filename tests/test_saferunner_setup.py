"""Only the changed setup argument, never the target service or response."""

from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

BASE = """import unittest
import mock
class Driver(unittest.TestCase):
 def install(self, name, other=None, **options):
  if other is None:
   other = mock.Mock()
  if 'answer' in options:
   other.answer = options['answer']
  token = mock.patch(name, other)
  self.addCleanup(token.stop)
  return token.start()
 def wrap(self, data):
  raise NotImplementedError
"""
SUITE = """from . import Driver
from catalog.rates import price
class TestPrice(Driver):
 def setUp(self):
  self.stub = self.install('catalog.rates.price')
  self.stub.answer = self.wrap("eur")
 def test_list(self):
  pass
"""
FILES = {
    "catalog/__init__.py": "",
    "catalog/rates.py": "from math import ceil as price\n",
    "spec/__init__.py": BASE,
    "spec/test_plan.py": SUITE,
}
OWNER = "spec/test_plan.py::TestPrice"


@pytest.fixture
def attempt(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.saferunner_setup import prove

    def run(files=FILES, update=None):
        head = dict(files)
        head["spec/test_plan.py"] = head["spec/test_plan.py"].replace('"eur"', 'b"eur"')
        head.update(update or {})
        pair = AnalysisRequest.model_validate({"base": {"files": files}, "head": {"files": head}})
        return prove(pair, OWNER + ".test_list", OWNER + ".setUp")

    return run


def test_reaches_argument_even_if_receiver_method_raises_later(attempt):
    row = attempt()
    assert row["action"] == "add"
    assert row["before"]["expression"] == [6, 31, 6, 36]
    assert row["after"]["expression"] == [6, 31, 6, 37]
    for side in ("before", "after"):
        steps = row[side]["steps"]
        assert steps[-1]["symbol"] == OWNER + ".setUp"
        assert any(s["symbol"] == "spec/__init__.py::Driver.install" for s in steps)


@pytest.mark.parametrize(
    "a,b",
    [
        ("self.install", "self.unknown"),
        ("rates.price", "rates.missing"),
        ("self.stub =", "self.wrap ="),
        ("def test_list", "@unittest.skip('no')\n def test_list"),
        ("def setUp", "def setUpClass(cls): raise ValueError\n def setUp"),
        ("def setUp", "def __setattr__(self,k,v): pass\n def setUp"),
        ("def setUp", "def run(self): pass\n def setUp"),
        ("def setUp", "def addCleanup(self, f): raise TypeError\n def setUp"),
        ("def setUp", "def install(self,*args): raise ValueError\n def setUp"),
        ("self.stub =", "raise Exception\n  self.stub ="),
        ("test_list(self)", "test_list(self, missing)"),
        ("pass", "yield 1"),
        ("self.wrap(", "False and self.wrap("),
        ("class TestPrice", "pytestmark = skip\nclass TestPrice"),
        ("class TestPrice", "def setUpModule(): raise Exception\nclass TestPrice"),
        ("class TestPrice", "def setup_module(): raise Exception\nclass TestPrice"),
    ],
)
def test_setup_preconditions(attempt, a, b):
    assert attempt(FILES | {"spec/test_plan.py": SUITE.replace(a, b)})["action"] == "retain"


@pytest.mark.parametrize(
    "a,b",
    [
        ("token.stop", "token.stop()"),
        ("**options", "**options"),
        ("'answer' in", "'answer' not in"),
        ("import mock", "import mock as fake"),
        ("return token.start()", "return token.stop()"),
        ("other = mock.Mock()", "other = fail()"),
        ("name, other=None", "name, other=True"),
        ("import unittest", "import unittest\nunittest.TestCase = Bad"),
    ],
)
def test_one_bad_revision_stops(attempt, a, b):
    change = BASE.replace(a, b) if a != b else BASE + "\nDriver.install = other\n"
    assert attempt(update={"spec/__init__.py": change})["action"] == "retain"


def test_rebound_target_and_plugin_shadow(attempt):
    for patch in [
        {"catalog/rates.py": "from math import ceil as price\ndel price\n"},
        {"mock.py": "raise Exception"},
        {"spec/conftest.py": "def pytest_runtest_setup(item): raise Exception"},
    ]:
        assert attempt(update=patch)["action"] == "retain"


@pytest.mark.parametrize(
    "path,src",
    [
        (
            "spec/__init__.py",
            BASE.replace("other.answer = options['answer']", "import sys as mock"),
        ),
        (
            "spec/__init__.py",
            BASE.replace("import mock", "import mock\nfrom pathlib import Path as __file__"),
        ),
        ("catalog/rates.py", FILES["catalog/rates.py"] + "import mock\nmock.Mock=None"),
        ("catalog/rates.py", FILES["catalog/rates.py"] + "raise ValueError"),
        ("catalog/__init__.py", "from spec import Driver\nDriver.install=None"),
        ("catalog/__init__.py", "raise RuntimeError"),
        ("catalog/rates.py", "from math import missing as price"),
        ("spec/__init__.py", BASE.replace("import mock", "import mock\nfrom . import injected")),
        ("spec/test_plan.py", SUITE.replace("def setUp", "def _callSetUp(self): pass\n def setUp")),
    ],
)
def test_import_closure_and_lexical_side_effects(attempt, path, src):
    assert attempt(update={path: src.replace('"eur"', 'b"eur"')})["action"] == "retain"


@pytest.mark.parametrize("bad", ["_cleanups", "_outcome", "addTypeEqualityFunc"])
def test_reserved_instance_attributes(attempt, bad):
    files = {k: v.replace("install", bad) for k, v in FILES.items()}
    assert attempt(files)["action"] == "retain"


def test_missing_external_contract(attempt, monkeypatch, tmp_path):
    from scripts import saferunner_setup

    monkeypatch.setattr(saferunner_setup, "ROOT", tmp_path)
    assert attempt()["action"] == "retain"


@pytest.mark.parametrize(
    "p,v",
    [
        ("spec/__init__.py", BASE.replace("wrap(self, data)", "wrap(self, self)")),
        (
            "catalog/rates.py",
            FILES["catalog/rates.py"] + "class R:\n property = 0\n @property\n def msg(self): pass",
        ),
        (
            "catalog/rates.py",
            FILES["catalog/rates.py"]
            + "class R:\n def property(self): pass\n @property\n def msg(self): pass",
        ),
    ],
)
def test_class_header_side_effects(attempt, p, v):
    assert attempt(update={p: v})["action"] == "retain"


def test_supplied_revision_identity(attempt):
    from scripts.saferunner_setup import Revision, prove

    def pair(label):
        return AnalysisRequest.model_validate(
            {
                "base": {"files": FILES},
                "head": {
                    "files": dict(FILES, **{"spec/test_plan.py": SUITE.replace("eur", label)})
                },
            }
        )

    original = pair("dollar")
    edited = pair("pound")
    assert (
        prove(
            edited,
            OWNER + ".test_list",
            OWNER + ".setUp",
            revisions=[Revision(original.base), Revision(original.head)],
        )["action"]
        == "retain"
    )


def test_review_blocks_special_imported_class_construction(attempt):
    from scripts import saferunner_setup

    update = {
        "catalog/rates.py": FILES["catalog/rates.py"] + "class R:\n def __slots__(self): pass\n"
    }
    frozen = attempt(update=update)
    assert frozen["action"] == "add"  # Preserve the post-freeze observation.
    from scripts.audit_safe_runner import review

    pair = AnalysisRequest.model_validate(
        {
            "base": {"files": FILES},
            "head": {
                "files": FILES | update | {"spec/test_plan.py": SUITE.replace('"eur"', 'b"eur"')}
            },
        }
    )
    with pytest.raises(ValueError, match="Unsupported class construction"):
        review(pair, OWNER + ".test_list", frozen, runner=True)
    assert saferunner_setup.authenticated()

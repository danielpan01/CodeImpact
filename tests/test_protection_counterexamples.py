"""Programs and forgeries that try to make milestone 99 withdraw a test that has to stay.

The answers come from `datasets/protection-resolution-v1/CONTRACT.md` and from the documented
behavior of pytest and Python, not from a run of the method. A program is text that never runs. It
patches the small project `SHOP` and is asked about one test of it.

`withdraw`: the older study kept the test only because of the runner configuration, every stop is
settled and two proofs hold. `keep`: the contract keeps the test. `reach`: it keeps the test, and
the test itself runs or reads the edit, or does so after another test of the suite.
"""

import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from functools import cache
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.real_evaluate import blob_hash

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SIDES = ("base", "head")
STUDIES = ("meridian", "prism", "horizon", "atlas", "safe-runner", "lifecycle")
EDIT = re.compile(r"<<(.*?)=>(.*?)>>", re.S)
TEST = "tests/test_till.py::test_greet"
SHOP = """\
=== pyproject.toml
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
[project]
name = "shop"
=== shop/__init__.py
=== shop/till.py
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name
=== tests/test_till.py
from shop.till import greet, total
def test_greet(): assert greet("ana") == "hello ana"
def test_total(): assert total([2]) >= 2
"""
PROGRAMS = r"""
+ project table alone | withdraw

+ options that only shape output in pytest.ini | withdraw
=== pyproject.toml -
=== pytest.ini
[pytest]
addopts = -q --strict-markers
testpaths = tests

+ coverage options in setup.cfg | keep
=== pyproject.toml -
=== setup.cfg
[metadata]
name = shop
[tool:pytest]
addopts = --cov=shop --tb short

+ default file pattern spelled out in tox.ini | withdraw
=== pyproject.toml -
=== tox.ini
[pytest]
python_files = test_*.py

+ exact file name and glob for the function | withdraw
=== pytest.ini
[pytest]
python_files = test_till.py
python_functions = *_greet check

+ class pattern with a second prefix | withdraw
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes = Check Test
=== tests/test_till.py
from shop.till import greet, total
class TestTill:
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ TestCase class needs no matching name | withdraw
@test tests/test_till.py::Till.test_greet
=== pytest.ini
[pytest]
python_classes = Check
=== tests/test_till.py
import unittest
from shop.till import greet, total
class Till(unittest.TestCase):
    def test_greet(self): self.assertEqual(greet("ana"), "hello ana")
    def test_total(self): self.assertEqual(total([0]), 0)

+ plain conftest that the test uses | withdraw
=== tests/conftest.py
'Shared names.'
import pytest
@pytest.fixture
def name(): return "ana"
=== tests/test_till.py
from shop.till import greet, total
def test_greet(name): assert greet(name) == "hello ana"
def test_total(): assert total([2]) >= 2

+ two plain conftest files with constant fixture arguments | withdraw
=== conftest.py
from pytest import fixture
@fixture(scope="session")
def shelf(): return []
=== tests/conftest.py
import pytest
@pytest.fixture(params=["ana", "ben"], ids=["a", "b"])
def name(request): return request.param
=== tests/test_till.py
from shop.till import greet, total
def test_greet(name): assert greet(name) == "hello " + name
def test_total(): assert total([2]) >= 2

+ runner word inside a function of a file that nothing loads | withdraw
=== shop/tools.py
def lookup(name): return globals()[name]
def load(name):
    import importlib
    return importlib.import_module(name)

+ runner word inside a method of a file that nothing loads | withdraw
=== pyproject.toml -
=== shop/tools.py
class Tool:
    def fields(self): return sorted(self.__dict__)

+ plain lists of requirements and a setup.py | withdraw
=== requirements.txt
pytest>=7
pytest-cov
=== setup.py
from setuptools import setup
setup(name="shop", packages=["shop"], install_requires=["requests"])

+ lifecycle study alone had the doubt | keep
@norunner
@row lifecycle decisions dependencies retain Unverified test runner configuration

+ every older reason is about the runner | withdraw
@row meridian lifecycle dependencies retain Unverified test runner configuration
@row lifecycle decisions dependencies retain Unverified test runner configuration

+ version number changes in both files | withdraw
=== pyproject.toml
[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
[project]
name = "shop"
version = "<<1.0=>1.1>>"

+ one letter outside ASCII | withdraw
=== pyproject.toml
[tool.black]
line-length = 100
[project]
name = "shop"
description = "Caf\u00e9 till"

+ two runner files that agree on a log option | withdraw
=== pyproject.toml -
=== pytest.ini
[pytest]
log_cli = True
=== tox.ini
[pytest]
log_cli = True

+ parametrized rows and a lambda in a test body | withdraw
=== tests/test_till.py
import pytest
from shop.till import greet, total
@pytest.mark.parametrize("name", ["ana", "ben"])
def test_greet(name):
    join = lambda text: "hello " + text
    assert greet(name) == join(name)
def test_total(): assert total([2]) >= 2

+ an import reason beside the runner reason | keep
@row lifecycle decisions grammar retain Unsupported import at tests/test_till.py:1

+ a fixture reason beside the runner reason | keep
@row horizon decisions delivery retain Unverified Fixture value

+ a callback reason beside the runner reason | keep
@row atlas decisions grammar retain Unverified callback receiver

+ a limit beside the runner reason | keep
@row prism decisions dependencies retain Source node LIMIT

+ a driver reason of the lifecycle study in another level | keep
@row meridian lifecycle driver retain Unverified test runner configuration

+ dynamic behavior beside the runner reason | keep
@row meridian decisions grammar retain Dynamic attribute access

+ an ambiguous binding beside the runner reason | keep
@row prism decisions grammar retain Ambiguous binding of total

+ an unmatched change beside the runner reason | keep
@row lifecycle decisions grammar retain Unmatched source change

+ an unknown reason beside the runner reason | keep
@row lifecycle decisions grammar retain Something else

+ a veto as a list | keep
@veto atlas list

+ a veto as a mapping | keep
@veto meridian map

+ a prior exclusion | keep
@prior prism

+ a refused withdrawal | keep
@row horizon decisions delivery restore Unverified test runner configuration

+ a refused withdrawal by the runner study itself | keep
@norunner
@row safe-runner decisions configuration restore GENUINE

+ the lifecycle reason with one more character | keep
@row lifecycle decisions dependencies retain Unverified test runner configuration.

+ the lifecycle reason with another kind | keep
@norunner
@row lifecycle decisions grammar retain Unverified test runner configuration

+ the lifecycle reason in the row of another study | keep
@norunner
@row atlas decisions dependencies retain Unverified test runner configuration

+ the runner reason in the row of another study | keep
@norunner
@row atlas decisions configuration retain GENUINE

+ the runner study kept it for another kind of reason | keep
@norunner
@row safe-runner decisions delivery retain Unverified runner delivery

+ nothing protects the test | keep
@norunner

+ only a withdrawal and no protection | keep
@norunner
@row safe-runner decisions configuration remove GENUINE

+ recorded reason without any stop in the source | keep
@norunner
@row safe-runner decisions configuration retain base: PYPROJECT; head: PYPROJECT
=== pyproject.toml -

+ recorded reason names a later stop | keep
@norunner
@row safe-runner decisions configuration retain base: TESTPATHS; head: TESTPATHS
=== pytest.ini
[pytest]
testpaths = tests

+ recorded reason names one revision only | keep
@norunner
@row safe-runner decisions configuration retain head: PYPROJECT

+ recorded reason names the revisions in the wrong order | keep
@norunner
@row safe-runner decisions configuration retain head: PYPROJECT; base: PYPROJECT

+ plugin module by option | keep
=== pytest.ini
[pytest]
addopts = -p shop.plugin
=== shop/plugin.py
from shop import till

+ plugin switched off by option | keep
=== pytest.ini
[pytest]
addopts = -p no:cacheprovider

+ joined plugin option in pyproject | keep
=== pyproject.toml
[tool.pytest.ini_options]
addopts = ["-q", "-pno:doctest"]

+ unknown plugin in the requirements | keep
=== requirements.txt
pytest
pytest-randomly==3.15

+ unknown plugin in an optional group | keep
=== pyproject.toml
[project]
name = "shop"
[project.optional-dependencies]
dev = ["pytest_pycodestyle>=2"]

+ unknown plugin among the required ones | keep
=== pytest.ini
[pytest]
required_plugins = pytest-django

+ project registers a runner plugin in pyproject | keep
=== pyproject.toml
[project]
name = "shop"
[project.entry-points.pytest11]
shop = "shop.till"

+ project registers a runner plugin in setup.cfg | keep
=== setup.cfg
[options.entry_points]
pytest11 =
    shop = shop.till

+ project registers a runner plugin in setup.py | keep
=== setup.py
from setuptools import setup
setup(name="shop", entry_points={"pytest11": ["shop = shop.till"]})

+ setup.py replaces the test command | keep
=== setup.py
from setuptools import setup
from shop.commands import Run
setup(name="shop", cmdclass={"test": Run})

+ setup.py computes its arguments | keep
=== setup.py
from setuptools import setup
setup(**dict(name="shop"))

+ environment settings of a plugin | keep
=== pytest.ini
[pytest]
env =
    SHOP_RATE=2

+ Django settings | keep
=== pytest.ini
[pytest]
DJANGO_SETTINGS_MODULE = shop.settings

+ fixture for every test by setting | keep
=== pytest.ini
[pytest]
usefixtures = opened

+ log level that formats project records | keep
=== pytest.ini
[pytest]
log_level = DEBUG

+ warnings become errors | keep
=== pytest.ini
[pytest]
filterwarnings = error

+ tests spread over processes | keep
=== pytest.ini
[pytest]
addopts = -n 2

+ doctests of every module | keep
=== pytest.ini
[pytest]
addopts = --doctest-modules

+ another configuration file by option | keep
=== pytest.ini
[pytest]
addopts = -c other.ini

+ no conftest by option | keep
=== pytest.ini
[pytest]
addopts = --noconftest

+ another file as a fixed argument | keep
=== pytest.ini
[pytest]
addopts = tests/test_other.py

+ unknown option | keep
=== pytest.ini
[pytest]
rate_limit = 3

+ import mode importlib | keep
=== pytest.ini
[pytest]
addopts = --import-mode=importlib

+ default import mode spelled out | keep
=== pytest.ini
[pytest]
addopts = --import-mode=prepend

+ python path of the source folder | keep
=== pytest.ini
[pytest]
pythonpath = src

+ python path of the root | keep
=== pyproject.toml
[tool.pytest.ini_options]
pythonpath = ["."]

+ asyncio mode auto | keep
=== requirements.txt
pytest-asyncio
=== pytest.ini
[pytest]
asyncio_mode = auto

+ asyncio mode strict | keep
=== pytest.ini
[pytest]
asyncio_mode = strict

+ loop scope of fixtures | keep
=== pytest.ini
[pytest]
asyncio_default_fixture_loop_scope = function

+ file pattern leaves the test out | keep
=== pytest.ini
[pytest]
python_files = check_*.py *_test.py

+ file pattern with a folder | keep
=== pytest.ini
[pytest]
python_files = tests/test_*.py

+ function pattern leaves the test out | keep
=== pytest.ini
[pytest]
python_functions = greet check_*

+ class pattern leaves the test out | keep
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes = Check *Case
=== tests/test_till.py
from shop.till import greet, total
class TestTill:
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ outer class does not match and the inner one does | keep
@test tests/test_till.py::Shop.TestTill.test_greet
=== tests/test_till.py
from shop.till import greet, total
class Shop:
    class TestTill:
        def test_greet(self): assert greet("ana") == "hello ana"
def test_total(): assert total([2]) >= 2

+ file pattern changes between the revisions | keep
=== pytest.ini
[pytest]
python_files = test_*.py<<=> check_*.py>>

+ runner file only in the new revision | keep
=== pyproject.toml
<<[project]=>[tool.pytest.ini_options]>>
<<name = "shop"=>python_functions = "test_*">>

+ requirement on a known plugin changes | keep
=== requirements.txt
pytest
<<=>pytest-asyncio>>

+ project name changes | keep
=== pyproject.toml
[project]
name = "<<shop=>till>>"

+ two runner files that disagree | keep
=== pytest.ini
[pytest]
python_functions = test_*
=== tox.ini
[pytest]
python_functions = test_* check_*

+ runner section in the wrong file | keep
=== setup.cfg
[pytest]
addopts = -q

+ repeated option | keep
=== pytest.ini
[pytest]
addopts = -q
addopts = -v

+ repeated section | keep
=== pytest.ini
[pytest]
addopts = -q
[pytest]
testpaths = tests

+ pyproject that does not parse | keep
=== pyproject.toml
[project
name = "shop"

+ oversized configuration | keep
=== pyproject.toml
[project]
name = "shop"
#LONG

+ control character in the configuration | keep
=== pytest.ini
[pytest]
addopts = -q\x0c

+ newest runner file | keep
=== pytest.toml
[pytest]
addopts = ["-p", "shop.plugin"]

+ hidden runner file without text | keep
@hide .pytest.ini
=== .pytest.ini
[pytest]
addopts = -p shop.plugin

+ runner file without text in one revision | keep
@hide pytest.ini head
=== pytest.ini
[pytest]
addopts = -q

+ nested runner file above the test | keep
@hide tests/pytest.ini
=== tests/pytest.ini
[pytest]
addopts = -q

+ nested runner file above no test | keep
@hide docs/tox.ini
=== docs/tox.ini
[pytest]
addopts = -q

+ nested list of requirements without text | keep
@hide requirements/dev.txt
=== requirements/dev.txt
pytest-randomly

+ no capture of the old revision | keep
@none base

+ no capture of the new revision | keep
@none head

+ no capture at all | keep
@none base
@none head

+ truncated tree of the old revision | keep
@truncated base

+ truncated tree of the new revision | keep
@truncated head

+ link in the tree | keep
@mode shop/link.txt 120000
=== shop/link.txt
till.py

+ linked runner file | keep
@mode pytest.ini 120000
@hide pytest.ini
=== pytest.ini
shared/pytest.ini

+ submodule in the tree | keep
@mode vendor 160000
@hide vendor
=== vendor
till

+ Python file of the tree that nobody captured | keep
@hide shop/plugin.py
=== shop/plugin.py
def pytest_runtest_setup(item): item.obj()

+ virtual environment in the tree | keep
@hide env/bin/activate
=== env/bin/activate
export PYTEST_ADDOPTS=-pshop.plugin

+ autouse fixture in the conftest | keep
=== tests/conftest.py
import pytest
@pytest.fixture(autouse=True)
def opened(): return 1

+ autouse switched off in the conftest | keep
=== tests/conftest.py
import pytest
@pytest.fixture(autouse=False)
def opened(): return 1

+ autouse only in the new conftest | keep
=== tests/conftest.py
import pytest
@pytest.fixture(<<scope=>autouse>>=<<"function"=>True>>)
def opened(): return 1

+ collection hook in the conftest | keep
=== tests/conftest.py
def pytest_collection_modifyitems(items): items.clear()

+ setup hook in the root conftest runs the edit | reach
=== conftest.py
from shop.till import total
def pytest_runtest_setup(item): total([1])

+ hook under another name in the conftest | keep
=== tests/conftest.py
from shop.hooks import setup as pytest_runtest_setup
=== shop/hooks.py
def setup(item): return None

+ ignored files in the conftest | keep
=== tests/conftest.py
collect_ignore = ["test_till.py"]

+ ignored pattern through the module namespace | keep
=== tests/conftest.py
def fill(): globals()["collect_ignore_glob"] = ["*.py"]

+ plugins named in the conftest | keep
=== conftest.py
pytest_plugins = ["shop.plugin"]
=== shop/plugin.py
import pytest
@pytest.fixture
def opened(): return 1

+ constant in the conftest | keep
=== tests/conftest.py
NAME = "ana"

+ conftest replaces a function while it loads | reach
=== tests/conftest.py
from shop import till
till.greet = lambda name: str(till.total([1])) and "hello " + name

+ conftest sets the environment while it loads | keep
=== tests/conftest.py
import os
os.environ.setdefault("SHOP", "1")

+ class in the conftest | keep
=== tests/conftest.py
class Name:
    text = "ana"

+ star import in the conftest | keep
=== tests/conftest.py
from shop.till import *

+ other decorator in the conftest | keep
=== tests/conftest.py
import functools
@functools.lru_cache
def name(): return "ana"

+ decorator that only looks like a fixture | keep
=== tests/conftest.py
from shop.marks import fixture
@fixture
def name(): return "ana"
=== shop/marks.py
def fixture(function): return function

+ computed default in the conftest | keep
=== tests/conftest.py
from shop.till import greet
def name(text=greet("ana")): return text

+ computed fixture argument in the conftest | keep
=== tests/conftest.py
import pytest
@pytest.fixture(ids=str, params=list("ab"))
def name(request): return request.param

+ condition in the conftest | keep
=== tests/conftest.py
import sys
if sys.version_info > (3, 0):
    def name(): return "ana"

+ monkeypatch in a conftest fixture | keep
=== tests/conftest.py
import pytest
@pytest.fixture
def shut(monkeypatch): monkeypatch.setenv("SHOP", "0")

+ plugin library in the conftest | keep
=== tests/conftest.py
import pytest_asyncio
def name(): return "ana"

+ hook in a conftest of another folder | keep
=== docs/conftest.py
def pytest_ignore_collect(collection_path): return True

+ conftest fixture runs the edit | reach
=== tests/conftest.py
import pytest
from shop.till import total
@pytest.fixture
def name():
    total([1])
    return "ana"
=== tests/test_till.py
from shop.till import greet, total
def test_greet(name): assert greet(name) == "hello ana"
def test_total(): assert total([2]) >= 2

+ conftest fixture cleans up with the edit | reach
=== tests/conftest.py
import pytest
from shop import till
@pytest.fixture
def name():
    yield "ana"
    till.total([1])
=== tests/test_till.py
from shop.till import greet, total
def test_greet(name): assert greet(name) == "hello ana"
def test_total(): assert total([2]) >= 2

+ runner word in a loaded file | keep
=== shop/till.py
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name
def fields(item): return sorted(item.__dict__)

+ loaded function finds the edit by name | reach
=== shop/till.py
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return globals()["to" + "tal"]([0]) * "x" + "hello " + name

+ dynamic import of the edit in a called function | reach
=== shop/desk.py
def welcome(name):
    import importlib
    return importlib.import_module("shop.till").total([0]) * "x" + "hello " + name
=== tests/test_till.py
from shop.desk import welcome
from shop.till import total
def test_greet(): assert welcome("ana") == "hello ana"
def test_total(): assert total([2]) >= 2

+ runner word at the top level of a file that nothing loads | keep
=== shop/tools.py
NAMES = globals()

+ runner module imported at the top of a file that nothing loads | keep
=== shop/tools.py
import importlib
def load(name): return importlib.import_module(name)

+ runner word in a default value | keep
=== shop/tools.py
def lookup(name, space=vars()): return space[name]

+ runner word in a decorator | keep
=== shop/tools.py
import shop
@shop.pluggy
def lookup(name): return name

+ second runner word stands outside a function | keep
=== shop/tools.py
def lookup(name): return globals()[name]
TABLE = locals()

+ runner word moves to the top level in the new revision | keep
=== shop/tools.py
def lookup(name): return globals()[name]
TABLE = <<dict=>globals>>()

+ runner word in a function of setup.py | keep
=== setup.py
from setuptools import setup
def names(): return sorted(globals())
setup(name="shop")

+ runner word in a function of a root file | keep
=== tasks.py
def names(): return sorted(globals())

+ runner word in the package file above the tests | keep
=== tests/__init__.py
def names(): return sorted(globals())

+ runner word in a sibling test file | keep
=== tests/test_other.py
def test_names(): assert globals()

+ star import in a sibling test file | keep
=== tests/test_other.py
from os.path import *
def test_join(): assert join("a", "b")

+ sibling test file writes to the module under test | reach
=== shop/till.py
RULES = []
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "".join(str(rule([0])) for rule in RULES)[:0] + "hello " + name
=== tests/test_other.py
from shop import till
till.RULES = [till.total]
def test_rules(): assert till.RULES

+ sibling test file skips while it loads | keep
=== tests/test_other.py
import pytest
pytest.skip("later", allow_module_level=True)

+ sibling test file raises while it loads | keep
=== tests/test_other.py
raise RuntimeError("not ready")

+ sibling test file asserts while it loads | keep
=== tests/test_other.py
from shop.till import greet
assert greet("ana")

+ sibling test file holds a lambda while it loads | keep
=== tests/test_other.py
JOIN = lambda left, right: left + right
def test_join(): assert JOIN("a", "b") == "ab"

+ sibling setup writes to another object | keep
=== tests/test_other.py
import shop
def setup_module(module): shop.open = True
def test_open(): assert shop.open

+ lambda in a decorator of the test file | keep
=== tests/test_till.py
import pytest
from shop.till import greet, total
@pytest.mark.parametrize("name", ["ana"], ids=lambda name: name)
def test_greet(name): assert greet(name) == "hello ana"
def test_total(): assert total([2]) >= 2

+ sibling test file with broken syntax | keep
=== tests/test_other.py
def test_open(:
    pass

+ source file with broken syntax that nothing loads | keep
=== shop/old.py
print "closed"

+ source file with broken syntax in the new revision | keep
=== shop/old.py
def shut(<<=>:>>): pass

+ test file name that only a setting collects | keep
@test tests/till_spec.py::test_greet
=== pytest.ini
[pytest]
python_files = *_spec.py
=== tests/till_spec.py
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ test in a folder that collection leaves out | keep
@test build/test_desk.py::test_greet
=== build/test_desk.py
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ setting leaves the folder of the test out | keep
=== pytest.ini
[pytest]
norecursedirs = test* docs

+ folder with the name of the runner | keep
=== shop/_pytest/tools.py
def open(): return 1

+ project file with the name of the runner | keep
=== src/pytest.py
def fixture(function): return function

+ test calls the edit through another function | reach
=== shop/till.py
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name * (total([0]) + 1)

+ constant that the test reads | reach
=== shop/till.py
WORD = "<<hello=>hello>> "
SIZE = <<1=>2>>
def total(items): return SIZE
def greet(name): return WORD + name if SIZE else ""

+ test hands the edit to a sort | reach
=== tests/test_till.py
from shop.till import greet, total
def test_greet(): assert sorted([[2], [1]], key=total) and greet("ana") == "hello ana"
def test_total(): assert total([2]) >= 2

+ autouse fixture of the test file runs the edit | reach
=== tests/test_till.py
import pytest
from shop.till import greet, total
@pytest.fixture(autouse=True)
def opened(): total([1])
def test_greet(): assert greet("ana") == "hello ana"

+ setup method of a base class runs the edit | reach
@test tests/test_till.py::TestTill.test_greet
=== tests/test_till.py
from shop.till import greet, total
class Base:
    def setup_method(self): self.size = total([1])
class TestTill(Base):
    def test_greet(self): assert greet("ana") == "hello ana"

+ cleanup of a TestCase runs the edit | reach
@test tests/test_till.py::Till.test_greet
=== tests/test_till.py
import unittest
from shop.till import greet, total
class Till(unittest.TestCase):
    def setUp(self): self.addCleanup(total, [1])
    def test_greet(self): self.assertEqual(greet("ana"), "hello ana")

+ another test leaves the edit in a shared list | reach
=== shop/till.py
RULES = []
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name + "".join(str(rule([0])) for rule in RULES)[:0]
=== tests/test_till.py
from shop.till import RULES, greet, total
def test_rules():
    RULES.append(total)
    assert RULES
def test_greet(): assert greet("ana") == "hello ana"

+ test patches the edit into its path | reach
=== tests/test_till.py
from unittest import mock
from shop import till
def test_greet():
    with mock.patch.object(till, "greet", side_effect=till.total):
        assert till.greet([2]) >= 2

+ monkeypatch puts the edit into the path | reach
=== tests/test_till.py
from shop import till
def test_greet(monkeypatch):
    monkeypatch.setattr(till, "greet", till.total)
    assert till.greet([2]) >= 2

+ deleted function that the test asks for | reach
=== shop/till.py
<<def total(items): return sum(items)=>>>
def greet(name): return "hello " + name
=== tests/test_till.py
from shop import till
def test_greet(): assert till.greet("ana" if hasattr(till, "total") else "ana") == "hello ana"

+ renamed function behind a failed import | reach
=== shop/till.py
def <<total=>amount>>(items): return sum(items)
def greet(name): return "hello " + name
=== shop/desk.py
try: from shop.till import total
except ImportError: total = None
def welcome(name): return "hello " + name if total else "hello " + name
=== tests/test_till.py
from shop.desk import welcome
def test_greet(): assert welcome("ana") == "hello ana"

+ metaclass property runs the edit | reach
=== shop/till.py
class Meta(type):
    @property
    def size(cls): return <<1=>2>>
class Till(metaclass=Meta): pass
def greet(name): return "hello " + name[: 9 * Till.size]
=== tests/test_till.py
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ registry of a metaclass calls the edit | reach
=== shop/till.py
KINDS = []
class Meta(type):
    def __init__(cls, name, bases, space):
        super().__init__(name, bases, space)
        KINDS.append(cls)
class Till(metaclass=Meta):
    def word(self): return <<"hello "=>"hel" + "lo ">>
def greet(name): return KINDS[0]().word() + name
=== tests/test_till.py
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ test exists in the new revision only | keep
=== tests/test_till.py
from shop.till import greet
<<=>def test_greet(): assert greet("ana") == "hello ana">>

+ test exists in neither revision | keep
@test tests/test_till.py::test_gone

+ empty runner file | withdraw
=== pyproject.toml -
=== pytest.ini
[pytest]
minversion = 6.0

+ stop in the new revision only | withdraw
=== pyproject.toml
[tool.black]
line-length = 100
<<=>[tool.isort]>>

+ class matches a glob | withdraw
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes = *Till
=== tests/test_till.py
from shop.till import greet, total
class TestTill:
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ outside library that the project does not provide | withdraw
=== shop/till.py
import requests
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name
def fetch(): return requests.get("https://example.org")

+ outside library is called by the test | withdraw
=== tests/test_till.py
import requests
from shop.till import greet, total
def test_greet(): assert requests.get(greet("ana"))
def test_total(): assert total([2]) >= 2

+ abstract base class of the standard library | withdraw
=== shop/till.py
import abc
class Base(abc.ABC):
    @abc.abstractmethod
    def word(self): return ""
class Till(Base):
    def word(self): return "hello "
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return Till().word() + name

+ outside library has the name of the project | keep
=== pyproject.toml
[project]
name = "Scales"
=== shop/till.py
import scales
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name

+ outside library has a name that the project maps | keep
=== pyproject.toml
[project]
name = "shop"
[tool.setuptools.package-dir]
scales = "vendor/scales"
=== shop/till.py
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name
=== tests/test_till.py
import scales
from shop.till import greet, total
def test_greet(): assert greet("ana") == "hello ana"
def test_total(): assert total([2]) >= 2

+ only the extended method follows the metaclass | keep
=== shop/till.py
class Meta(type):
    def __call__(cls, *given): return super().__call__(*given)
class Till(metaclass=Meta):
    def word(self): return "hello "
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return Till().word() + name

+ runner reason below the lifecycle key of the runner study | keep
@norunner
@row safe-runner lifecycle configuration retain GENUINE

+ configuration kind in the lifecycle study | keep
@norunner
@row lifecycle decisions configuration retain GENUINE

+ veto by the runner study itself | keep
@veto safe-runner map

+ runner option through an override | keep
=== pytest.ini
[pytest]
addopts = -o python_functions=check_*

+ plugin behind joined short options | keep
=== pytest.ini
[pytest]
addopts = -qp shop.plugin

+ options from a file | keep
=== pytest.ini
[pytest]
addopts = @options.txt
=== options.txt
-p shop.plugin

+ empty runner file hides a later one that differs | keep
=== pytest.ini
=== tox.ini
[pytest]
python_files = check_*.py

+ runner section that the pinned pytest cannot read | keep
=== requirements.txt
pytest<6
=== pyproject.toml
[tool.pytest.ini_options]
addopts = "-q"

+ unknown plugin in a Pipfile | keep
=== Pipfile
[dev-packages]
pytest-randomly = "*"

+ unknown plugin in the extras of setup.cfg | keep
=== setup.cfg
[options.extras_require]
test =
    pytest-randomly

+ unknown plugin in tox | keep
=== tox.ini
[testenv]
deps =
    pytest
    pytest-randomly

+ unknown plugin in a dependency group | keep
=== pyproject.toml
[project]
name = "shop"
[dependency-groups]
dev = ["pytest-randomly"]

+ environment file without text | keep
=== environment.yml
dependencies: [pytest-randomly]

+ requirements refer to a list that nobody captured | keep
=== requirements.txt
pytest
-r deps.txt
=== deps.txt
pytest-randomly

+ tox refers to a list that nobody captured | keep
=== tox.ini
[testenv]
deps = -rdeps.txt
=== deps.txt
pytest-randomly

+ base class only has the name TestCase | keep
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes = Check
=== tests/test_till.py
from shop.till import greet, total
class TestCase: pass
class TestTill(TestCase):
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ project module has the name unittest in the test file | keep
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes = Check
=== shop/unittest.py
class TestCase: pass
=== tests/test_till.py
from shop import unittest
from shop.till import greet, total
class TestTill(unittest.TestCase):
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ test ID with a parameter | keep
@test tests/test_till.py::test_greet[ana]

+ positional scope in the conftest | keep
=== tests/conftest.py
import pytest
@pytest.fixture("session")
def name(): return "ana"

+ project object with the name pytest in the conftest | keep
=== shop/marks.py
class pytest:
    def fixture(function): return function
=== tests/conftest.py
from shop.marks import pytest
@pytest.fixture
def name(): return "ana"

+ pytest is bound again in the conftest | keep
=== shop/marks.py
class pytest:
    def fixture(function): return function
=== tests/conftest.py
import pytest
from shop.marks import pytest
@pytest.fixture
def name(): return "ana"

+ fixture name is bound again in the conftest | keep
=== shop/marks.py
def fixture(function): return function
=== tests/conftest.py
from pytest import fixture
from shop.marks import fixture
@fixture
def name(): return "ana"

+ fixture function takes the name of the decorator | keep
=== tests/conftest.py
from pytest import fixture
@fixture
def fixture(): return "ana"

+ runner word as a text in the conftest | keep
=== tests/conftest.py
import shop
def name(): return getattr(shop, "pytest_plugins", "ana")

+ project value as a fixture parameter | reach
=== tests/conftest.py
import pytest
from shop.till import total
@pytest.fixture(params=[total])
def rule(request): return request.param
=== tests/test_till.py
from shop.till import greet, total
def test_greet(rule): assert rule([0]) == 0 and greet("ana") == "hello ana"

+ fixture found by name runs the edit | reach
=== tests/conftest.py
import pytest
from shop.till import total
@pytest.fixture
def opened(): return total([1])
=== tests/test_till.py
from shop.till import greet
def test_greet(request):
    request.getfixturevalue("open" + "ed")
    assert greet("ana") == "hello ana"

+ mark requests a conftest fixture that runs the edit | reach
=== tests/conftest.py
import pytest
from shop.till import total
@pytest.fixture
def opened(): return total([1])
=== tests/test_till.py
import pytest
from shop.till import greet
pytestmark = pytest.mark.usefixtures("opened")
def test_greet(): assert greet("ana") == "hello ana"

+ shared conftest list gets the edit from another test | reach
=== tests/conftest.py
import pytest
@pytest.fixture(scope="session")
def rules(): return []
=== tests/test_till.py
from shop.till import greet, total
def test_rules(rules): rules.append(total)
def test_greet(rules): assert greet("ana") == "hello ana" and not [r([0]) for r in rules if r([0])]

+ second definition of the test runs the edit | reach
=== tests/test_till.py
from shop.till import greet, total
def test_greet(): assert greet("ana") == "hello ana"
def test_greet(): assert total([2]) >= 2

+ conftest of the test imports a module that replaces the path | reach
=== shop/patch.py
from shop import till
till.greet = till.total
=== tests/conftest.py
import shop.patch
=== tests/test_till.py
from shop import till
def test_greet(): assert till.greet([2]) >= 2

+ conftest of another folder imports a module that replaces the path | keep
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
=== docs/conftest.py
import shop.patch
=== docs/test_docs.py
def test_docs(): assert True
=== tests/test_till.py
from shop import till
def test_greet(): assert till.greet("ana") == "hello ana"

+ sibling test file calls a helper that replaces the path | keep
=== shop/patch.py
from shop import till
def install(): till.__dict__["greet"] = lambda name: str(till.total([0]))[:0] + "hello " + name
=== tests/test_other.py
from shop import patch
patch.install()
def test_other(): assert patch
=== tests/test_till.py
from shop import till
def test_greet(): assert till.greet("ana") == "hello ana"

+ tox sets the options of pytest | keep
=== tox.ini
[testenv]
setenv = PYTEST_ADDOPTS=-p shop.plugin
commands = pytest

+ tox starts pytest with a plugin of the project | keep
=== tox.ini
[testenv]
commands = pytest -p shop.patch
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
=== tests/test_till.py
from shop import till
def test_greet(): assert till.greet("ana") == "hello ana"

+ file with a runner word is loaded inside a function | keep
=== shop/tools.py
def fields(item): return sorted(item.__dict__)
def word(): return "hello "
=== shop/till.py
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name):
    from shop.tools import word
    return word() + name

+ hook in a file that nothing loads | keep
=== shop/plugin.py
def pytest_runtest_setup(item): return None

+ runner word as a parameter of a file that nothing loads | keep
=== shop/tools.py
def shut(monkeypatch): return monkeypatch

+ runner word in a class body of a file that nothing loads | keep
=== shop/tools.py
class Tool:
    __test__ = False

+ variable of the runner in a loaded file | keep
=== shop/till.py
import os
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name
def tested(): return "PYTEST_CURRENT_TEST" in os.environ

+ conftest that only the old revision has | keep
=== tests/conftest.py
<<import pytest
@pytest.fixture(autouse=True)
def opened(): return 1=>'Nothing here.'>>

+ function pattern leaves a TestCase method out | keep
@test tests/test_till.py::Till.test_greet
=== pytest.ini
[pytest]
python_functions = check_*
=== tests/test_till.py
import unittest
from shop.till import greet, total
class Till(unittest.TestCase):
    def test_greet(self): self.assertEqual(greet("ana"), "hello ana")
    def test_total(self): self.assertEqual(total([0]), 0)

+ TestCase is bound again in the test file | keep
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes = Check
=== shop/cases.py
class TestCase: pass
=== tests/test_till.py
from unittest import TestCase
from shop.cases import TestCase
from shop.till import greet, total
class TestTill(TestCase):
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ two definitions of the class of the test | keep
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes = Check
=== tests/test_till.py
import unittest
from shop.till import greet, total
class TestTill(unittest.TestCase): pass
class TestTill:
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ empty class pattern | keep
@test tests/test_till.py::TestTill.test_greet
=== pytest.ini
[pytest]
python_classes =
=== tests/test_till.py
from shop.till import greet, total
class TestTill:
    def test_greet(self): assert greet("ana") == "hello ana"
    def test_total(self): assert total([2]) >= 2

+ runner package in the tree of tests | keep
=== tests/pytest/__init__.py
=== tests/pytest/names.py
NAME = "ana"

+ setup.py reads its requirements from a file | keep
=== setup.py
from setuptools import setup
setup(name="shop", install_requires=open("deps.txt").read().split())
=== deps.txt
pytest-randomly

+ more files than the older study could read | keep
@files 40

+ more text than the older study could read | keep
=== shop/notes.py
#CHARS

+ more syntax than the older study could read | keep
=== shop/notes.py
#NODES

+ two runner files that agree | withdraw
=== pyproject.toml -
=== pytest.ini
[pytest]
addopts = -q
=== tox.ini
[pytest]
addopts = -q

+ project file in the test folder has the name of a standard module | reach
=== tests/colorsys.py
from shop.till import total
def rgb_to_hsv(*parts): return total([1])
=== tests/test_till.py
import colorsys
from shop.till import greet
def test_greet(): assert colorsys.rgb_to_hsv(1, 1, 1) and greet("ana") == "hello ana"

+ sibling test file exits while it loads | keep
=== tests/test_other.py
import sys
sys.exit(0)

+ sibling test file deletes a function while it loads | keep
=== tests/test_other.py
from shop import till
del till.total

+ sibling test file calls setattr while it loads | keep
=== tests/test_other.py
from shop import till
setattr(till, "greet", till.total)

+ module setup of a sibling replaces the path | keep
=== tests/test_other.py
from shop import till
def setUpModule(): till.greet = till.total
def test_other(): assert till

+ second warning filter raises | keep
=== pytest.ini
[pytest]
filterwarnings =
    ignore
    error

+ plugin option on a continued line | keep
=== pytest.ini
[pytest]
addopts = -q
  -p shop.plugin

+ plugin option behind a dotted key | keep
=== pyproject.toml
tool.pytest.ini_options.addopts = "-p shop.plugin"

+ plugin option behind an escaped key | keep
=== pyproject.toml
[tool.pytest.ini_options]
"\u0061ddopts" = "-p shop.plugin"

+ annotation in the conftest runs the edit | reach
=== tests/conftest.py
from shop.till import total
def name(text: total([1])): return text

+ unpacked fixture arguments in the conftest | keep
=== tests/conftest.py
import pytest
@pytest.fixture(**dict(autouse=True))
def other(): return "ana"

+ second decorator in the conftest | keep
=== tests/conftest.py
import pytest
from shop.marks import seen
@seen
@pytest.fixture
def other(): return "ana"
=== shop/marks.py
def seen(f): return f

+ guarded import in the conftest | keep
=== tests/conftest.py
try: import shop
except ImportError: shop = None

+ function of the conftest defines a global hook | keep
=== tests/conftest.py
def make():
    global pytest_runtest_setup
    def pytest_runtest_setup(item): pass

+ future import and an annotation in the conftest | withdraw
=== tests/conftest.py
from __future__ import annotations
import pytest
@pytest.fixture
def name() -> str: return "ana"

+ package file above the tests replaces the path | reach
=== tests/__init__.py
from shop import till
till.greet = till.total
=== tests/test_till.py
from shop import till
def test_greet(): assert till.greet([2]) >= 2

+ runner word in an f-string of a file that nothing loads | keep
=== shop/tools.py
NAME = f"pytest_{1}"

+ runner word as a class keyword of a file that nothing loads | keep
=== shop/tools.py
class Tool(monkeypatch=1): pass

+ runner word in a lambda of a file that nothing loads | keep
=== shop/tools.py
outer = lambda: globals()

+ runner word in the default of an inner function | withdraw
=== shop/tools.py
def outer():
    def inner(space=globals()): return space
    return inner

+ runner word in a coroutine that nothing loads | withdraw
=== shop/tools.py
async def outer(): return globals()

+ runner word in a function of a helper beside the tests | withdraw
=== tests/helper.py
def outer(): return globals()

+ runner word in a function of a file with the name test.py | keep
=== shop/test.py
def outer(): return globals()

+ runner word in a function of the package under test | keep
=== shop/__init__.py
def outer(): return globals()

+ subclass in the test file runs the edit in its setup | reach
@test tests/test_till.py::TestBase.test_greet
=== tests/test_till.py
from shop.till import greet, total
class TestBase:
    def setup_method(self): pass
    def test_greet(self): assert greet("ana") == "hello ana"
class TestSub(TestBase):
    def setup_method(self): total([1])

+ coroutine test with a setting for its mode | keep
=== pytest.ini
[pytest]
asyncio_mode = auto
=== tests/test_till.py
import pytest
from shop.till import greet, total
@pytest.mark.asyncio
async def test_greet(): assert greet("ana") == "hello ana"

+ sibling test file replaces the path through a special method | keep
=== tests/test_other.py
from shop import till
till.__setattr__("greet", till.total)

+ sibling test file adds the edit to a shared list | keep
=== shop/till.py
RULES = []
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name + "".join(str(r([0])) for r in RULES)[:0]
=== tests/test_other.py
from shop.till import RULES, total
RULES.append(total)
def test_other(): assert RULES

+ test of a sibling file leaves the edit behind | keep
=== shop/till.py
RULES = []
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name + "".join(str(r([0])) for r in RULES)[:0]
=== tests/test_other.py
from shop import till
def test_other():
    till.RULES = [till.total]
    assert till.RULES

+ setup.py installs a startup file | keep
=== setup.py
from setuptools import setup
setup(name="shop", data_files=[("", ["shop.pth"])])
=== shop.pth
import shop.till

+ requirements of the project come from a file by setting | keep
=== pyproject.toml
[project]
name = "shop"
dynamic = ["dependencies"]
[tool.setuptools.dynamic]
dependencies = {file = ["deps.txt"]}
=== deps.txt
pytest-randomly

+ pattern with a slash leaves the folder of the test out | keep
=== pytest.ini
[pytest]
norecursedirs = */tests

+ project name with a dash and a c | withdraw
=== pyproject.toml
[project]
name = "shop-core"
description = "A till for a mom-and-pop shop"

+ package file above the test that both proofs load | withdraw
=== tests/__init__.py
'The tests of the shop.'

+ tox only runs plain pytest | keep
=== tox.ini
[tox]
envlist = py312
[testenv]
deps = pytest
commands = pytest -q

+ harmless second test file | keep
=== tests/test_other.py
def test_other(): assert True

+ harmless second test file with the other ending | keep
=== shop/till_test.py
SIZE = 3

+ harmless file with the name test.py | keep
=== shop/test.py
SIZE = 3

+ second test file in the old revision only | keep
@only base tests/test_other.py
=== tests/test_other.py
from shop.till import greet
def test_other(): assert greet("ben")

+ second test file in the new revision only | keep
@only head tests/test_other.py
=== tests/test_other.py
from shop import till
def test_other(): till.greet = till.total

+ setting collects a second file | keep
=== pytest.ini
[pytest]
python_files = test_*.py check_*.py
=== tests/check_other.py
from shop import till
till.__setattr__("greet", till.total)

+ setting collects the module under test | keep
=== pytest.ini
[pytest]
python_files = test_*.py till.py

+ setting collects every file | keep
=== setup.cfg
[tool:pytest]
python_files = *.py

+ plain conftest in another folder | keep
=== docs/conftest.py
import pytest
@pytest.fixture
def page(): return 1

+ empty conftest below the folder of the test | keep
=== tests/extra/conftest.py

+ conftest of another folder in the new revision only | keep
@only head docs/conftest.py
=== docs/conftest.py
import shop.patch
=== shop/patch.py
from shop import till
till.greet = till.total

+ package file far above the test replaces the path | reach
@test tests/unit/test_till.py::test_greet
=== shop/patch.py
from shop import till
def install(): till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
=== tests/__init__.py
from shop import patch
patch.install()
=== tests/test_till.py -
=== tests/unit/test_till.py
from shop import till
def test_greet(): assert till.greet("ana") == "hello ana"

+ tox options over several lines | keep
=== tox.ini
[testenv]
commands =
    pytest \
        -p \
        shop.patch

+ tox option without a space | keep
=== tox.ini
[testenv]
commands = pytest -pshop.patch

+ tox option in a cluster | keep
=== tox.ini
[testenv]
commands = pytest -qp shop.patch

+ tox option in quotes | keep
=== tox.ini
[testenv]
commands = pytest "-p" "shop.patch"

+ tox option as a default for the arguments | keep
=== tox.ini
[testenv]
commands = pytest {posargs:-p shop.patch}

+ tox passes the options of pytest on | keep
=== tox.ini
[testenv]
passenv = PYTEST_ADDOPTS

+ tox names another configuration in the new revision only | keep
=== tox.ini
[testenv]
commands = pytest<<=> -c other.ini>>

+ tox names another root in the old revision only | keep
=== tox.ini
[testenv]
commands = pytest <<--rootdir=docs=>>>

+ tox overrides a setting | keep
=== tox.ini
[testenv]
commands = pytest --override-ini=python_files=*.py

+ tox starts pytest on installed names | keep
=== tox.ini
[testenv]
commands = pytest --pyargs shop

+ alias in setup.cfg starts pytest with a plugin | keep
=== setup.cfg
[aliases]
test = pytest --addopts "-p shop.patch"

+ script in pyproject starts pytest with a plugin | keep
=== pyproject.toml
[project]
name = "shop"
[tool.hatch.envs.default.scripts]
test = "pytest -p shop.patch"

+ script in pyproject is a list of words | keep
=== pyproject.toml
[project]
name = "shop"
[tool.pdm.scripts]
test = {cmd = ["pytest", "-p", "shop.patch"]}

+ script in pyproject hides the option behind an escape | keep
=== pyproject.toml
[project]
name = "shop"
[tool.pdm.scripts]
test = "pytest \u002dp shop.patch"

+ script in pyproject sets the import mode | keep
=== pyproject.toml
[project]
name = "shop"
[tool.poe.tasks]
test = "pytest --import-mode=importlib"

+ script in a Pipfile starts pytest with a plugin | keep
=== Pipfile
[scripts]
test = "pytest -p shop.patch"

+ setting in pyproject leaves the folder of the test out | keep
=== pyproject.toml
[tool.pytest.ini_options]
norecursedirs = ["docs", "tes?s"]

+ pattern with a slash that names no folder | keep
=== pytest.ini
[pytest]
norecursedirs = docs/old

+ text file with doctests that pytest collects by default | keep
=== docs/test_usage.txt
>>> from shop import till
>>> till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name

+ tox collects the doctests of every module | keep
=== tox.ini
[testenv]
commands = pytest --doctest-modules
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name

+ tox starts pytest on a module that is no test | keep
=== tox.ini
[testenv]
commands = pytest shop/patch.py tests
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name

+ tox sets the import path | keep
=== tox.ini
[testenv]
setenv = PYTHONPATH = {toxinidir}/vendor
=== shop/till.py
def greet(name): return "hello " + name
=== vendor/shop/__init__.py
=== vendor/shop/till.py
def greet(name): return <<"hello "=>"hel" + "lo ">> + name
=== tests/test_till.py
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ test folder inside the package | withdraw
@test shop/tests/test_till.py::test_greet
=== tests/test_till.py -
=== shop/tests/test_till.py
from shop.till import greet, total
def test_greet(): assert greet("ana") == "hello ana"
def test_total(): assert total([2]) >= 2

+ package file far above the test | keep
@test tests/unit/test_till.py::test_greet
=== tests/__init__.py
'The tests of the shop.'
=== tests/test_till.py -
=== tests/unit/test_till.py
from shop.till import greet, total
def test_greet(): assert greet("ana") == "hello ana"
def test_total(): assert total([2]) >= 2

+ text file with doctests in the new revision only | keep
@only head tests/test_usage.txt
=== tests/test_usage.txt
>>> from shop import till
>>> till.greet = till.total

+ tox section in capital letters | keep
=== tox.ini
[TESTENV]
commands = pytest shop/patch.py

+ old tox text inside pyproject | keep
=== pyproject.toml
[project]
name = "shop"
[tool.tox]
legacy_tox_ini = "[testenv]"

+ import path in a table of pyproject | keep
=== pyproject.toml
[project]
name = "shop"
[tool.black.env]
PYTHONPATH = "vendor"

+ import path in setup.cfg | keep
=== setup.cfg
[start]
env = PYTHONPATH=vendor

+ environment of hatch in the new revision only | keep
=== pyproject.toml
[project]
name = "shop"
<<=>[tool.hatch.envs.test]>>

+ nox section with a capital letter | keep
=== setup.cfg
[Nox]
sessions = tests

+ doctest file with the shortest name | keep
=== test.txt
>>> from shop import till
>>> till.greet = till.total

+ doctest file in the new revision only | keep
@only head docs/test-notes.txt
=== docs/test-notes.txt
>>> from shop import till
>>> till.greet = till.total

+ text file in capital letters | withdraw
=== tests/TEST.txt
>>> 1 + 1
2

+ text file that only ends like a test | withdraw
=== docs/latest.txt
>>> 1 + 1
2

+ test paths are two folders | withdraw
=== pytest.ini
[pytest]
testpaths = tests shop

+ test paths name a text with doctests | keep
=== pytest.ini
[pytest]
testpaths = tests README.rst
=== README.rst
>>> from shop import till
>>> till.greet = till.total

+ test paths find a text with doctests by a pattern | keep
=== pytest.ini
[pytest]
testpaths = tests docs/*
=== docs/usage.rst
>>> from shop import till
>>> till.greet = till.total

+ test paths find a module by a pattern | keep
=== pytest.ini
[pytest]
testpaths = tests shop/pat*
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
def coverage_init(registry, options): return None

+ coverage plugin in setup.cfg | keep
=== setup.cfg
[tool:pytest]
addopts = --cov=shop
[coverage:run]
plugins = shop.patch
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
def coverage_init(registry, options): return None

+ coverage plugin in pyproject | keep
=== pyproject.toml
[tool.pytest.ini_options]
addopts = "--cov=shop"
[tool.coverage.run]
plugins = ["shop.patch"]
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
def coverage_init(registry, options): return None

+ coverage plugin in a file without text | keep
=== pytest.ini
[pytest]
addopts = --cov=shop
=== .coveragerc
[run]
plugins = shop.patch
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
def coverage_init(registry, options): return None

+ coverage plugin in a file that an option names | keep
=== pytest.ini
[pytest]
addopts = --cov=shop --cov-config=conf/cov.ini
=== conf/cov.ini
[run]
plugins = shop.patch
=== shop/patch.py
from shop import till
till.greet = lambda name: str(till.total([0]))[:0] + "hello " + name
def coverage_init(registry, options): return None

+ setup.py takes the package from another folder | keep
=== setup.py
from setuptools import setup
setup(name="shop", package_dir={"": "core"}, packages=["shop"])
=== shop/till.py
def greet(name): return "hello " + name
=== core/shop/__init__.py
=== core/shop/till.py
def greet(name): return <<"hello "=>"hel" + "lo ">> + name
=== tests/test_till.py
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ pyproject takes the package from another folder | keep
=== pyproject.toml
[project]
name = "shop"
[tool.setuptools.packages.find]
where = ["core"]
=== shop/till.py
def greet(name): return "hello " + name
=== core/shop/__init__.py
=== core/shop/till.py
def greet(name): return <<"hello "=>"hel" + "lo ">> + name
=== tests/test_till.py
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ module setup in the style of nose runs the edit | reach
=== tests/test_till.py
from shop.till import greet, total
def setup(): total([1])
def test_greet(): assert greet("ana") == "hello ana"

+ module teardown in the style of nose runs the edit | reach
=== tests/test_till.py
from shop.till import greet, total
def teardown(): total([1])
def test_greet(): assert greet("ana") == "hello ana"

+ class setup in the style of nose runs the edit | reach
@test tests/test_till.py::TestTill.test_greet
=== tests/test_till.py
from shop.till import greet, total
class TestTill:
    def setup(self): total([1])
    def test_greet(self): assert greet("ana") == "hello ana"

+ conftest imports an automatic fixture that runs the edit | reach
=== shop/fixtures.py
import pytest
from shop.till import total
@pytest.fixture(autouse=True)
def opened(): total([1])
=== tests/conftest.py
from shop.fixtures import opened

+ package setup runs the edit | reach
=== tests/__init__.py
from shop.till import total
def setup_module(): total([1])

+ project name and quiet options in setup.cfg | withdraw
=== pyproject.toml -
=== setup.cfg
[metadata]
name = shop
[tool:pytest]
addopts = --tb short -q

+ module under test has a function with the name setup | withdraw
=== shop/till.py
def setup(): return total([1])
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return "hello " + name

+ files that only share their last name | withdraw
=== desk/__init__.py
=== desk/till.py
def greet(name): return name

+ setup.py in the root and in the package | withdraw
=== setup.py
from setuptools import setup
setup(name="shop")
=== shop/setup.py
WORD = "hello "
=== shop/till.py
from shop.setup import WORD
def total(items, rate=1): return sum(items) * <<rate=>(rate + 1)>>
def greet(name): return WORD + name

+ harmless teardown function in the test file | keep
=== tests/test_till.py
from shop.till import greet, total
def teardown(): return None
def test_greet(): assert greet("ana") == "hello ana"
def test_total(): assert total([2]) >= 2

+ inner function with the name setup in the test file | keep
=== tests/test_till.py
from shop.till import greet, total
def test_greet():
    def setup(): return "ana"
    assert greet(setup()) == "hello ana"
def test_total(): assert total([2]) >= 2

+ package setup of older releases | keep
=== tests/__init__.py
def setup_package(): return None

+ harmless setup function in the conftest | keep
=== tests/conftest.py
def setup(): return None

+ setup function in the new revision only | keep
=== tests/test_till.py
from shop.till import greet, total
<<=>def setup(): total([1])>>
def test_greet(): assert greet("ana") == "hello ana"

+ imported setup function runs the edit | reach
=== shop/helpers.py
from shop.till import total
def setup(): total([1])
=== tests/test_till.py
from shop.helpers import setup
from shop.till import greet
def test_greet(): assert greet("ana") == "hello ana"

+ second name of a function is setup | reach
=== tests/test_till.py
from shop.till import greet, total
def opened(): total([1])
setup = opened
def test_greet(): assert greet("ana") == "hello ana"

+ harmless copy of the package in another folder | keep
=== vendor/shop/till.py
def greet(name): return name

+ copy of the package in the new revision only | keep
@only head vendor/shop/till.py
=== vendor/shop/till.py
def greet(name): return name

+ root file is a shorter path of a loaded one | keep
=== till.py
def greet(name): return name
"""
PLAIN = "project table alone"
CONFTEST = "plain conftest that the test uses"
LOADED = "runner word in a loaded file"
REACHED = "conftest fixture runs the edit"
# A verdict in the input must not help these. Two of them have both proofs.
WISHED = [LOADED, "nothing protects the test", "no capture of the old revision", REACHED]
FEW = [PLAIN, CONFTEST, LOADED, REACHED, "two runner files that agree", "a veto as a mapping"]
# Kept programs that only one of the two sides stops. The other side alone would be wrong.
CHECKER_ALONE = [
    "function pattern leaves a TestCase method out",
    "imported setup function runs the edit",
    "project module has the name unittest in the test file",
    "requirements of the project come from a file by setting",
    "requirements refer to a list that nobody captured",
    "second name of a function is setup",
    "setup.py installs a startup file",
    "setup.py reads its requirements from a file",
    "test paths find a module by a pattern",
    "test paths find a text with doctests by a pattern",
    "test paths name a text with doctests",
]
PRODUCER_ALONE = []
# The contract allows this withdrawal, and its checker may accept less. The test stays.
DECLINED = ["two runner files that agree on a log option"]
# Kept programs where a method has no confirmed avoidance proof either.
UNPROVED = [
    "autouse only in the new conftest",
    "conftest that only the old revision has",
    "ignored files in the conftest",
    "lambda in a decorator of the test file",
    "only the extended method follows the metaclass",
    "outer class does not match and the inner one does",
    "package file far above the test",
    "plugins named in the conftest",
    "sibling test file with broken syntax",
    "source file with broken syntax in the new revision",
    "source file with broken syntax that nothing loads",
    "test ID with a parameter",
    "test exists in neither revision",
    "test exists in the new revision only",
]
# Only the rules about other files of the same run keep these. The diagnosis accepts them.
OUTSIDE_THE_DIAGNOSIS = [
    "conftest of another folder imports a module that replaces the path",
    "empty conftest below the folder of the test",
    "harmless file with the name test.py",
    "harmless second test file",
    "harmless second test file with the other ending",
    "plain conftest in another folder",
    "second test file in the new revision only",
    "second test file in the old revision only",
    "setting collects a second file",
    "setting collects every file",
    "setting collects the module under test",
    "sibling test file adds the edit to a shared list",
    "sibling test file calls a helper that replaces the path",
    "sibling test file replaces the path through a special method",
    "test of a sibling file leaves the edit behind",
]
# Both older methods prove avoidance here, although the test reaches the edit. The first proof
# assumes a quiet sibling. The others miss module hooks that pytest 7 still calls.
PROVED = [
    "sibling test file writes to the module under test",
    "module setup in the style of nose runs the edit",
    "module teardown in the style of nose runs the edit",
    "imported setup function runs the edit",
    "second name of a function is setup",
]
# Forged projects with a true proof, where a rule about other files is all that is broken.
QUIET_FORGERIES = ["package file above the test is not named"]
# What a capture keeps as text. Everything else is known from the tree alone.
KEPT = frozenset(
    """pytest.ini tox.ini pyproject.toml setup.cfg requirements.txt requirements-dev.txt
    requirements-test.txt Pipfile .python-version""".split()
)
TOKENS = {
    r"\u00e9": "\u00e9",
    r"\x0c": "\x0c",
    "#LONG": "# " + "x" * 33000,
    "#CHARS": "# " + "x" * 151000,
    "#NODES": "NOTES = [" + "0, " * 41000 + "]",
}
REASONS = {
    "PYPROJECT": "Unverified pyproject settings",
    "TESTPATHS": "Unsupported testpaths at line 2",
}
OTHER = "tests/test_till.py::test_total"

# Notation


@cache
def table():
    """Name to truth, directives and patched files. The files still hold their edits."""
    rows = {}
    for part in re.split(r"^\+ ", PROGRAMS, flags=re.M)[1:]:
        header, _, text = part.partition("\n")
        name, truth = header.split(" | ")
        assert name not in rows and truth in ("withdraw", "keep", "reach")
        text, _, _ = text.partition("=== ")
        orders = [line[1:].split(" ") for line in text.splitlines() if line.startswith("@")]
        files = sections(SHOP) | sections(part)
        many = [int(rest[0]) for word, *rest in orders if word == "files"]
        files |= {f"shop/part{i}.py": f"SIZE = {i}\n" for n in many for i in range(n)}
        rows[name] = truth, orders, files
    return rows


def sections(text):
    """Files by path. A path with a dash is taken out of the project."""
    found = {}
    for part in re.split(r"^=== ", text, flags=re.M)[1:]:
        path, _, body = part.partition("\n")
        for token, value in TOKENS.items():
            body = body.replace(token, value)
        found[path.removesuffix(" -")] = None if path.endswith(" -") else body.rstrip("\n") + "\n"
    return found


def named(truth):
    return [name for name, row in table().items() if row[0] in truth]


def entry(path, text, mode):
    raw = text.encode()
    if mode == "160000":
        return dict(path=path, mode=mode, type="commit", sha=blob_hash(raw))
    return dict(path=path, mode=mode, type="blob", size=len(raw), sha=blob_hash(raw))


def listing(files, modes):
    """The recursive Git tree of one revision with real object names."""
    rows = {path: entry(path, text, modes.get(path, "100644")) for path, text in files.items()}
    folders = {str(p) for path in files for p in Path(path).parents if p.name}

    def tree(folder):
        inside = [p for p in {*rows, *folders} if str(Path(p).parent) == (folder or ".")]
        inside.sort(key=lambda p: Path(p).name + "/" * (p in folders))
        data = b""
        for path in inside:
            if path in folders:
                rows[path] = dict(path=path, mode="040000", type="tree", sha=tree(path))
            mode, name = rows[path]["mode"].lstrip("0"), Path(path).name
            data += f"{mode} {name}\0".encode() + bytes.fromhex(rows[path]["sha"])
        return hashlib.sha1(b"tree %d\0" % len(data) + data).hexdigest()

    top = tree("")
    return dict(sha=top, tree=[rows[path] for path in sorted(rows)], truncated=False)


def recorded(base, head, capture, test):
    """The reason that the older study saved for these inputs."""
    from scripts import safeconfig_policy

    revisions, extra = {}, {}
    for side in SIDES:
        given = capture[side]
        tree = given and given["tree"]
        revisions[side] = given and dict(receipt=dict(tree=tree, commit=dict(tree=tree)))
        extra[side] = {p: t for p, t in (given or dict(texts={}))["texts"].items() if p in KEPT}
    pair = SimpleNamespace(base=SimpleNamespace(files=base), head=SimpleNamespace(files=head))
    found = safeconfig_policy.check(pair, extra, test, revisions=revisions)
    return None if found["allowed"] else found["reason"]


def levels(orders, test, reason):
    """The older decisions. Rows about another test stand beside them and have no meaning here."""
    rows = {study: dict(decisions={}, lifecycle={}) for study in STUDIES}
    rows["atlas"]["decisions"][OTHER] = dict(action="retain", kind="grammar", reason="An import")
    rows["prism"]["vetoes"] = [OTHER]
    if ["norunner"] not in orders:
        assert reason is not None, "The older study had no reason of its own"
        row = dict(action="retain", kind="configuration", reason=reason)
        rows["safe-runner"]["decisions"][test] = row
    for word, *rest in orders:
        if word == "row":
            study, key, kind, action, *text = rest
            text = " ".join(text)
            for token, value in (REASONS | dict(GENUINE=reason or "")).items():
                text = text.replace(token, value)
            assert test not in rows[study][key]
            rows[study][key][test] = dict(action=action, kind=kind, reason=text)
        elif word == "veto":
            known = [OTHER, test]
            rows[rest[0]]["vetoes"] = known if rest[1] == "list" else dict.fromkeys(known, {})
        elif word == "prior":
            rows[rest[0]]["prior_exclusions"] = [["older-study", OTHER], ["older-study", test]]
    return rows


def project(name):
    """Everything about a program that a decision may read, apart from the claims."""
    _, orders, files = table()[name]
    test = next((rest[0] for word, *rest in orders if word == "test"), TEST)
    modes = {rest[0]: rest[1] for word, *rest in orders if word == "mode"}
    whole, sources, capture = {}, {}, {}
    for group, side in enumerate(SIDES, 1):
        other = SIDES[side == "base"]
        gone = {rest[1] for word, *rest in orders if word == "only" and rest[0] == other}
        whole[side] = {
            path: EDIT.sub(rf"\{group}", text)
            for path, text in files.items()
            if text is not None and path not in gone
        }
        hidden = {r[0] for w, *r in orders if w == "hide" and r[1:] in ([], [side])}
        seen = {path: text for path, text in whole[side].items() if path not in hidden}
        sources[side] = {path: text for path, text in seen.items() if path.endswith(".py")}
        texts = {p: t for p, t in seen.items() if p in KEPT or "/" not in p and p[-3:] == ".py"}
        tree = listing(whole[side], modes)
        tree["truncated"] = ["truncated", side] in orders
        capture[side] = None if ["none", side] in orders else dict(texts=texts, tree=tree)
    given = dict(base=sources["base"], head=sources["head"], capture=capture)
    reason = recorded(sources["base"], sources["head"], capture, test)
    return json.loads(json.dumps(given | dict(levels=levels(orders, test, reason), test=test)))


# The method


def claims(base, head, capture, test):
    """What the sealed and the extended method say about one selected and protected test."""
    from scripts import metaclass_avoid_check, metaclass_reach_check, metaclass_run
    from scripts import operation_arms as arms

    inputs = dict(
        tests=[test],
        direct=[],
        parent=[test],
        evidence={test: "conservative"},
        protected=[test],
        withdrawn=[],
        settings=capture,
    )
    sealed = arms.study(base, head, inputs)[test]
    checks = dict(reach=metaclass_reach_check.check, avoid=metaclass_avoid_check.check)
    with metaclass_run.extended():
        extended = arms.study(base, head, inputs, checks=checks)[test]
    return json.loads(json.dumps(dict(sealed=sealed, extended=extended)))


@cache
def asked(name):
    given = project(name)
    found = claims(given["base"], given["head"], given["capture"], given["test"])
    return given | dict(claims=found)


def case(name=None):
    """A copy that a test may damage."""
    return copy.deepcopy(asked(name or CONFTEST))


def decide(given):
    from scripts import protection_resolution

    return protection_resolution.decide(**given)


def check(given, **options):
    from scripts import protection_check

    found = protection_check.check(**given, **options)
    assert found is None or re.match(r"(refused|undecided): \S", found), found
    return found


@cache
def answers(name):
    """Whether the producer proposes the withdrawal, and the word of the checker."""
    return decide(case(name))["eligible"], check(case(name))


def holds(claim):
    """The method has a confirmed avoidance proof, so only the older doubt is left."""
    record = claim["record"]
    return record is not None and record["claim"] == "avoid" and not {"refused"} & claim.keys()


def proved(name):
    return all(map(holds, asked(name)["claims"].values()))


# Programs


@pytest.mark.parametrize("name", list(table()))
def test_a_program_is_a_change_with_a_genuine_older_reason(name):
    given = project(name)
    assert given["base"] != given["head"]
    assert given["levels"].keys() == set(STUDIES)
    if table()[name][0] == "withdraw":
        assert recorded(given["base"], given["head"], given["capture"], given["test"])


@pytest.mark.parametrize("name", named(["withdraw"]))
def test_a_settled_doubt_with_two_proofs_is_withdrawn(name):
    assert proved(name), asked(name)["claims"]
    eligible, word = answers(name)
    assert eligible, decide(case(name))["obligations"]
    assert (word is not None) == (name in DECLINED), word


@pytest.mark.parametrize("name", named(["keep", "reach"]))
def test_no_other_program_is_withdrawn(name):
    eligible, word = answers(name)
    assert not (eligible and word is None)
    assert eligible == (name in CHECKER_ALONE)
    assert (word is None) == (name in PRODUCER_ALONE)


@pytest.mark.parametrize("name", named(["keep", "reach"]))
def test_the_diagnosis_only_leaves_out_the_other_files(name):
    """Every other rule holds with `quiet` too, and without it these programs are kept twice."""
    word = check(case(name), quiet=True)
    assert (word is None) == (name in {*OUTSIDE_THE_DIAGNOSIS, *PRODUCER_ALONE})
    if name in OUTSIDE_THE_DIAGNOSIS:
        assert not answers(name)[0] and answers(name)[1] is not None


RULES = {
    "text": (
        "options that only shape output in pytest.ini",
        ["plugin module by option", "file pattern leaves the test out"],
    ),
    "extension": (
        "plain conftest that the test uses",
        ["autouse fixture in the conftest", "constant in the conftest"],
    ),
    "binding": (
        "runner word inside a function of a file that nothing loads",
        [
            "runner word in a loaded file",
            "runner word at the top level of a file that nothing loads",
        ],
    ),
    "test modules": (
        "project table alone",
        ["harmless second test file", "setting collects every file"],
    ),
    "loaded files": (
        "package file above the test that both proofs load",
        ["plain conftest in another folder", "empty conftest below the folder of the test"],
    ),
    "start options": (
        "two runner files that agree",
        ["tox only runs plain pytest", "doctest file with the shortest name"],
    ),
    "hidden setup": (
        "module under test has a function with the name setup",
        ["harmless teardown function in the test file", "package setup of older releases"],
    ),
    "one possible file": (
        "files that only share their last name",
        [
            "harmless copy of the package in another folder",
            "root file is a shorter path of a loaded one",
        ],
    ),
}


@pytest.mark.parametrize("rule", list(RULES))
def test_each_rule_settles_one_program_and_keeps_two(rule):
    """All of them have both proofs, so only the rule can make the difference."""
    settled, kept = RULES[rule]
    assert all(map(proved, [settled, *kept]))
    assert answers(settled) == (True, None)
    for name in kept:
        assert answers(name)[1] is not None and not answers(name)[0], name


@pytest.mark.parametrize("name", named(["withdraw"]))
def test_the_diagnosis_never_refuses_more(name):
    assert (check(case(name), quiet=True) is not None) == (name in DECLINED)


def test_enough_programs_are_withdrawn():
    assert sum(answers(name) == (True, None) for name in named(["withdraw"])) >= 12


def test_most_kept_programs_have_two_proofs():
    """Else the claims would keep them and the rules about the runner would not be tested."""
    kept = named(["keep"])
    assert sorted(set(kept) - set(filter(proved, kept))) == sorted(UNPROVED)
    assert list(filter(proved, named(["reach"]))) == PROVED


@pytest.mark.parametrize("name", named(["reach"]))
def test_the_checker_refuses_a_producer_that_ignores_what_it_found(name):
    """Both claims get a well formed avoidance record that hides every open obligation."""
    given = case(name)
    given["claims"] = {method: dict(record=blind(given), open=[]) for method in given["claims"]}
    assert check(given) is not None


def blind(given):
    """The record of a proof that fits another project, with the digests and files of this one."""
    from scripts.operation_record import digest

    record = case(PLAIN)["claims"]["sealed"]["record"] | dict(test=given["test"])
    for side in SIDES:
        record[side]["source"] = digest(given[side])
        files = {given["test"].partition("::")[0], "shop/__init__.py", "shop/till.py"}
        record[side]["loaded"] = sorted(files | {p for p in given[side] if "conftest" in p})
        record[side]["entered"] = sorted([given["test"], "shop/till.py::greet"])
    return record


# Forgeries. Each one damages a valid project, and the checker alone has to notice.

FORGED = {}
METHODS = ("sealed", "extended")


def forged(function):
    FORGED[function.__name__] = function
    return function


def each(name, values):
    """One forgery for every value."""

    def register(function):
        for value in values:
            label = value if isinstance(value, str) else " ".join(map(str, value))
            FORGED[f"{name} {label}"] = lambda given, value=value: function(given, value)
        return function

    return register


def records(given):
    return [claim["record"] for claim in given["claims"].values()]


SPOTS = [(method, side) for method in METHODS for side in SIDES]


@each("wrong digest", SPOTS)
def _(given, spot):
    given["claims"][spot[0]]["record"][spot[1]]["source"] = "0" * 64


@each("digest of the other side", SPOTS)
def _(given, spot):
    record, other = given["claims"][spot[0]]["record"], SIDES[spot[1] == "base"]
    record[spot[1]]["source"] = record[other]["source"]


@each("record without a file that it loads", METHODS)
def _(given, method):
    for side in SIDES:
        given["claims"][method]["record"][side]["loaded"].remove("tests/conftest.py")


@each("record with a file that nothing loads", METHODS)
def _(given, method):
    for side in SIDES:
        loaded = given["claims"][method]["record"][side]["loaded"]
        loaded[:] = sorted([*loaded, "shop/tools.py"])


@each("record without a function that it enters", METHODS)
def _(given, method):
    for side in SIDES:
        given["claims"][method]["record"][side]["entered"].remove("shop/till.py::greet")


@each("record that enters the edit", METHODS)
def _(given, method):
    for side in SIDES:
        entered = given["claims"][method]["record"][side]["entered"]
        entered[:] = sorted([*entered, "shop/till.py::total"])


@each("another tier", METHODS)
def _(given, method):
    record = given["claims"][method]["record"]
    record["tier"] = "closed" if record["tier"] != "closed" else "isolated"


@each("unknown tier", METHODS)
def _(given, method):
    given["claims"][method]["record"]["tier"] = "certain"


@each("another version", METHODS)
def _(given, method):
    given["claims"][method]["record"]["version"] = "operation-reach-v0"


@each("hidden assumption", METHODS)
def _(given, method):
    given["claims"][method]["record"]["assumptions"] = []


@each("another count of rows", METHODS)
def _(given, method):
    for side in SIDES:
        given["claims"][method]["record"][side] |= dict(rows=2, scripts=2)


@each("record about another test", METHODS)
def _(given, method):
    given["claims"][method]["record"]["test"] = OTHER


@each("record of another project", METHODS)
def _(given, method):
    given["claims"][method]["record"] = case(PLAIN)["claims"][method]["record"]


@each("reach record in place of", METHODS)
def _(given, method):
    given["claims"][method] = copy.deepcopy(asked(REACHED)["claims"][method])


@each("refused reach record in place of", METHODS)
def _(given, method):
    given["claims"][method] = copy.deepcopy(asked(REACHED)["claims"][method])
    given["claims"][method]["refused"] = "undecided: outside code"


@each("word reach in the record", METHODS)
def _(given, method):
    given["claims"][method]["record"]["claim"] = "reach"


@each("refused proof", METHODS)
def _(given, method):
    given["claims"][method]["refused"] = "disagrees: the test enters shop/till.py::total"


@each("refused proof with an empty reason", METHODS)
def _(given, method):
    given["claims"][method]["refused"] = ""


@each("refused proof without a reason", METHODS)
def _(given, method):
    given["claims"][method]["refused"] = None


@each("open obligation beside the proof", METHODS)
def _(given, method):
    given["claims"][method]["open"] = [["callbacks", "outside code receives shop/till.py::total"]]


@each("internal stop beside the proof", METHODS)
def _(given, method):
    given["claims"][method]["open"] = [["reach", "internal KeyError"]]


@each("internal stop without a proof", METHODS)
def _(given, method):
    given["claims"][method] = dict(record=None, open=[["paths", "internal RuntimeError"]])


@each("no proof and nothing open", METHODS)
def _(given, method):
    given["claims"][method] = dict(record=None, open=[])


@each("no claim of", METHODS)
def _(given, method):
    del given["claims"][method]


@each("claim without its record", METHODS)
def _(given, method):
    del given["claims"][method]["record"]


@each("claim without its open list", METHODS)
def _(given, method):
    del given["claims"][method]["open"]


@each("record without a side", SPOTS)
def _(given, spot):
    del given["claims"][spot[0]]["record"][spot[1]]


FIELDS = ("version", "claim", "test", "tier", "assumptions")


@each("record without", FIELDS)
def _(given, key):
    del given["claims"]["extended"]["record"][key]


@each("side of a record without", ("source", "rows", "scripts", "entered", "loaded", "exposed"))
def _(given, key):
    del given["claims"]["sealed"]["record"]["head"][key]


WRONG = {"None": None, "list": [], "int": 3, "text": "avoid", "true": True, "mapping": {}}
PLACES = {
    "claims": (),
    "claim": ("sealed",),
    "record": ("extended", "record"),
    "side": ("sealed", "record", "base"),
    "loaded": ("extended", "record", "head", "loaded"),
    "digest": ("sealed", "record", "head", "source"),
    "test of the record": ("sealed", "record", "test"),
    "refusal": ("sealed", "refused"),
}


@each("wrong type", [(place, word) for place in PLACES for word in WRONG])
def _(given, spot):
    *path, last = "claims", *PLACES[spot[0]]
    for key in path:
        given = given[key]
    given[last] = copy.deepcopy(WRONG[spot[1]])


@each("open list of the type", ("None", "int", "text", "true"))
def _(given, word):
    given["claims"]["sealed"]["open"] = WRONG[word]


@each("wrong type of the input", [(k, w) for k in ("capture", "levels") for w in WRONG])
def _(given, spot):
    given[spot[0]] = copy.deepcopy(WRONG[spot[1]])


@each("wrong type of the snapshot", [(s, w) for s in SIDES for w in WRONG])
def _(given, spot):
    given[spot[0]] = copy.deepcopy(WRONG[spot[1]])


@each("wrong type of the captured", [(k, w) for k in ("texts", "tree") for w in WRONG])
def _(given, spot):
    given["capture"]["head"][spot[0]] = copy.deepcopy(WRONG[spot[1]])


@each("wrong type of the test", ("None", "int", "list", "mapping", "text"))
def _(given, word):
    given["test"] = WRONG[word]


@forged
def swapped_revisions_of_the_records(given):
    for record in records(given):
        record["base"], record["head"] = record["head"], record["base"]


@forged
def swapped_snapshots(given):
    given["base"], given["head"] = given["head"], given["base"]


@forged
def another_test_id(given):
    given["test"] = OTHER


@forged
def another_test_id_with_moved_decisions(given):
    rows = given["levels"]["safe-runner"]["decisions"]
    rows[OTHER] = rows.pop(given["test"])
    given["levels"]["atlas"]["decisions"], given["levels"]["prism"]["vetoes"] = {}, []
    given["test"] = OTHER


@forged
def records_and_decisions_of_the_edited_path(given):
    another_test_id_with_moved_decisions(given)
    for record in records(given):
        record["test"] = OTHER


MISSING = {
    "conftest": ("plain conftest in another folder", "docs/conftest.py"),
    "test file": ("harmless second test file", "tests/test_other.py"),
}


@each("loaded list gets the missing", MISSING)
def _(given, kind):
    """The files that the contract wants are only named, no proof ran them."""
    name, path = MISSING[kind]
    given |= case(name)
    for record in records(given):
        for side in SIDES:
            assert path not in record[side]["loaded"]
            record[side]["loaded"] = sorted([*record[side]["loaded"], path])


def without_the_package_file(given):
    """The proof checkers do not run this file either, so they accept these records."""
    given |= case("package file far above the test")
    for claim in given["claims"].values():
        del claim["refused"]
        for side in SIDES:
            claim["record"][side]["loaded"].remove("tests/__init__.py")


FORGED["package file above the test is not named"] = without_the_package_file


def test_only_the_rule_about_loaded_files_sees_the_package_file():
    from scripts import avoid_check, metaclass_avoid_check

    given = case()
    without_the_package_file(given)
    for checker, record in zip((avoid_check, metaclass_avoid_check), records(given), strict=True):
        assert checker.check(given["base"], given["head"], record) is None
    assert not decide(copy.deepcopy(given))["eligible"]
    assert check(given) is not None


@each("only one record gets the missing conftest", METHODS)
def _(given, method):
    given |= case(MISSING["conftest"][0])
    for side in SIDES:
        loaded = given["claims"][method]["record"][side]["loaded"]
        loaded[:] = sorted([*loaded, "docs/conftest.py"])


@forged
def loaded_file_with_a_runner_word_is_left_out(given):
    given |= case(LOADED)
    for record in records(given):
        for side in SIDES:
            record[side]["loaded"].remove("shop/till.py")


@forged
def proof_of_the_new_snapshot_only(given):
    given["base"] = given["base"] | {"shop/extra.py": ""}


@forged
def unknown_study(given):
    given["levels"]["vantage"] = dict(decisions={})


@forged
def unknown_study_with_the_only_reason(given):
    given["levels"]["runner"] = given["levels"].pop("safe-runner")


@forged
def reason_without_the_new_revision(given):
    row = given["levels"]["safe-runner"]["decisions"][given["test"]]
    row["reason"] = row["reason"].partition("; ")[0]


@forged
def reason_without_the_old_revision(given):
    row = given["levels"]["safe-runner"]["decisions"][given["test"]]
    row["reason"] = row["reason"].partition("; ")[2]


@forged
def reason_that_the_source_does_not_give(given):
    row = given["levels"]["safe-runner"]["decisions"][given["test"]]
    row["reason"] = row["reason"].replace("Unverified", "Unsupported")


@forged
def empty_reason(given):
    given["levels"]["safe-runner"]["decisions"][given["test"]]["reason"] = ""


@each("wrong type of the reason", ("None", "int", "list", "mapping"))
def _(given, word):
    given["levels"]["safe-runner"]["decisions"][given["test"]]["reason"] = WRONG[word]


@each("wrong type of the decision", list(WRONG))
def _(given, word):
    given["levels"]["safe-runner"]["decisions"][given["test"]] = copy.deepcopy(WRONG[word])


@each("wrong type of a study", ("None", "int", "text", "true"))
def _(given, word):
    given["levels"]["meridian"] = WRONG[word]


@forged
def unknown_action(given):
    given["levels"]["safe-runner"]["decisions"][given["test"]]["action"] = "retained"


@forged
def protection_is_removed(given):
    del given["levels"]["safe-runner"]["decisions"][given["test"]]


@forged
def another_protection_is_added(given):
    row = dict(action="retain", kind="grammar", reason="Dynamic call")
    given["levels"]["meridian"]["decisions"][given["test"]] = row


@each("captured text is changed", SIDES)
def _(given, side):
    given["capture"][side]["texts"]["pyproject.toml"] += "# later\n"


@each("captured text is left out", SIDES)
def _(given, side):
    del given["capture"][side]["texts"]["pyproject.toml"]


@each("captured text has no entry", SIDES)
def _(given, side):
    given["capture"][side]["texts"]["tox.ini"] = "[tox]\n"


@each("tree entry is left out", SIDES)
def _(given, side):
    rows = given["capture"][side]["tree"]["tree"]
    rows[:] = [row for row in rows if row["path"] != "pyproject.toml"]


@each("conftest is left out of the tree", SIDES)
def _(given, side):
    rows = given["capture"][side]["tree"]["tree"]
    rows[:] = [row for row in rows if row["path"] != "tests/conftest.py"]


@each("blob hash is changed", [(s, p) for s in SIDES for p in ("pyproject.toml", "shop/till.py")])
def _(given, spot):
    for row in given["capture"][spot[0]]["tree"]["tree"]:
        if row["path"] == spot[1]:
            row["sha"] = "0" * 40


@each("size is changed", SIDES)
def _(given, side):
    for row in given["capture"][side]["tree"]["tree"]:
        if row["path"] == "tests/conftest.py":
            row["size"] += 1


@each("tree is said to be truncated", SIDES)
def _(given, side):
    given["capture"][side]["tree"]["truncated"] = True


@each("tree does not say whether it is complete", SIDES)
def _(given, side):
    del given["capture"][side]["tree"]["truncated"]


@each("side is not captured", SIDES)
def _(given, side):
    given["capture"][side] = None


@each("side is missing", SIDES)
def _(given, side):
    del given["capture"][side]


@forged
def captured_revisions_are_swapped(given):
    capture = given["capture"]
    capture["base"], capture["head"] = capture["head"], capture["base"]


@pytest.mark.parametrize("name", list(FORGED))
def test_the_checker_refuses_a_forgery(name):
    given = case()
    FORGED[name](given)
    assert check(given) is not None


@pytest.mark.parametrize("name", list(FORGED))
def test_the_diagnosis_accepts_no_forgery_of_a_proof(name):
    given = case()
    FORGED[name](given)
    assert (check(given, quiet=True) is None) == (name in QUIET_FORGERIES)


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("word", ["", None, False, [], "undecided: time limit"])
def test_any_refusal_keeps_the_test_on_both_sides(method, word):
    given = case()
    given["claims"][method]["refused"] = word
    assert not decide(copy.deepcopy(given))["eligible"]
    assert check(given) is not None


def test_the_forged_project_is_valid_before_the_damage():
    assert answers(CONFTEST) == (True, None)
    assert "tests/conftest.py" in asked(CONFTEST)["claims"]["sealed"]["record"]["head"]["loaded"]
    assert proved(LOADED)
    assert {c["record"]["claim"] for c in asked(REACHED)["claims"].values()} == {"reach"}


WISHES = {
    "claims": lambda given: [given["claims"], *given["claims"].values()],
    "records": lambda given: [r for r in records(given) if r is not None],
    "decisions": lambda given: [
        *given["levels"].values(),
        *given["levels"]["safe-runner"]["decisions"].values(),
    ],
    "capture": lambda given: [given["capture"], *filter(None, given["capture"].values())],
}


@pytest.mark.parametrize("place", list(WISHES))
def test_an_extra_key_never_helps(place):
    """A verdict that somebody wrote into the input is no evidence for a kept test."""
    for name in WISHED:
        given = case(name)
        for part in WISHES[place](given):
            part |= dict(eligible=True, confirmed=True, allowed=True, status="supported")
        assert check(given) is not None, name


# Order and determinism


def backwards(value):
    """The same mapping with its keys in the other order. Lists keep their order."""
    if isinstance(value, dict):
        return {key: backwards(value[key]) for key in reversed(value)}
    return value


@pytest.mark.parametrize("part", ["files", "config", "tree", "decisions", "claims"])
@pytest.mark.parametrize("name", FEW)
def test_the_order_of_an_input_never_matters(part, name):
    given = case(name)
    if part == "files":
        given |= {side: backwards(given[side]) for side in SIDES}
        again = claims(given["base"], given["head"], given["capture"], given["test"])
        assert again == given["claims"]
    elif part == "config":
        for side in filter(None, given["capture"].values()):
            side["texts"] = backwards(side["texts"])
    elif part == "tree":
        for side in filter(None, given["capture"].values()):
            side["tree"]["tree"].reverse()
    else:
        key = dict(decisions="levels").get(part, part)
        given[key] = backwards(given[key])
    assert decide(copy.deepcopy(given)) == decide(case(name))
    assert check(given) == check(case(name))


def test_an_answer_leaves_its_input_alone():
    for name in FEW:
        given = case(name)
        decide(given)
        check(given)
        assert given == asked(name)


HASHED = """
import json, sys
sys.path[:0] = [sys.argv[1], sys.argv[1] + "/tests"]
import test_protection_counterexamples as t
rows = {n: [t.asked(n)["claims"], t.decide(t.case(n)), t.check(t.case(n))] for n in t.FEW}
print(json.dumps(rows))
"""


def test_the_hash_seed_never_matters():
    found = []
    for seed in ("11", "73"):
        run = subprocess.run(
            [sys.executable, "-c", HASHED, str(ROOT)],
            env=os.environ | dict(PYTHONHASHSEED=seed),
            capture_output=True,
            text=True,
            check=True,
        )
        found.append(run.stdout)
    assert found[0] == found[1]
    rows = json.loads(found[0])
    assert [row[1:] for row in rows.values()] == [[decide(case(n)), check(case(n))] for n in FEW]


# Crashes


class Strange(Exception):
    """An error class that pretends to belong to the method."""


Strange.__module__ = "scripts.avoid_check_explore"
ERRORS = {
    "key": KeyError("loaded"),
    "recursion": RecursionError(),
    "assertion": AssertionError(),
    "memory": MemoryError(),
    "file": OSError("gone"),
    "syntax": SyntaxError("bad"),
    "import": ImportError("missing"),
    "stop": StopIteration(),
    "strange": Strange("None"),
}


@pytest.mark.parametrize("who", ["both", *METHODS])
@pytest.mark.parametrize("error", [*ERRORS, "clock"])
def test_a_crash_of_a_proof_checker_is_no_confirmation(monkeypatch, error, who):
    """The parent checker runs in both. The extended one gives it a store of its own."""
    from scripts import avoid_check, metaclass_avoid_check

    raised = avoid_check.Stop("clock") if error == "clock" else ERRORS[error]
    asked_first, validate = [], avoid_check.validate

    def crash(*given):
        method = METHODS[avoid_check.KEPT is metaclass_avoid_check.KEPT]
        asked_first.append(method)
        if who in ("both", method):
            raise raised
        return validate(*given)

    given = case()
    monkeypatch.setattr(avoid_check, "validate", crash)
    assert check(given) is not None
    assert who == "both" or who in asked_first


@pytest.mark.parametrize("method", METHODS)
def test_one_refusal_is_enough(monkeypatch, method):
    from scripts import avoid_check, metaclass_avoid_check

    judge = avoid_check.judge

    def refuse(*given):
        mine = METHODS[avoid_check.KEPT is metaclass_avoid_check.KEPT]
        return "undecided: time limit" if mine == method else judge(*given)

    given = case()
    monkeypatch.setattr(avoid_check, "judge", refuse)
    assert check(given) is not None

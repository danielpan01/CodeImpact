"""The independent check of avoidance proofs, on small authored programs with records by hand."""

import copy
import re
from pathlib import Path

import pytest

TEST = "test_lib.py::test_it"
DERIVED = re.compile(r"(undecided|disagrees): (base|head): ")  # not a mere conflict with the record


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def check(base, head, record):
    from scripts import avoid_check

    return avoid_check.check(base, head, record)


def digest(files):
    from scripts import avoid_check

    return avoid_check.digest(files)


def sources(lib, test, **more):
    """Both revisions. CHANGE stands for the only text that differs."""
    files = {"lib.py": lib, "test_lib.py": test}
    files |= {name.replace("__", "/") + ".py": text for name, text in more.items()}
    return [{p: t.replace("CHANGE", v) for p, t in files.items()} for v in ("1", "2")]


def record(base, head, entered=(), *, rows=1, scripts=None, inert=((), ()), exposed=(), **more):
    """What a producer would claim: the named functions run, and nothing touches the change."""
    test, outside = more.get("test", TEST), more.get("outside")
    pairs = [["dependency", name] for name in more.get("packages", ())]
    pairs += [["external", outside], ["isolation", "outside operations"]] if outside else []
    sides = {}
    for name, files, statements in zip(("base", "head"), (base, head), inert, strict=True):
        sides[name] = {
            "source": digest(files),
            "rows": rows,
            "scripts": scripts or rows,
            "entered": sorted([*(f"lib.py::{n}" for n in entered), test]),
            "loaded": sorted(more.get("loaded", ("lib.py", "test_lib.py"))),
            "inert": [{"symbol": s, "span": list(span)} for s, span in statements],
            "exposed": sorted(f"lib.py::{n}" for n in exposed),
        }
    return {
        "version": "operation-reach-v1",
        "claim": "avoid",
        "test": test,
        "tier": "isolated" if outside else "dependency" if pairs else "closed",
        "assumptions": sorted(pairs),
    } | sides


GUARD = """
def pick(x):
    if x < 0:
        return 0
    return CHANGE
"""
LOAD = """
def load(kind):
    if kind not in ("a", "b"):
        raise ValueError(kind)
    return CHANGE
"""
EXITS = {
    "guard": (
        GUARD,
        "import lib\ndef test_it():\n    assert lib.pick(-1) == 0\n",
        dict(entered=["pick"]),
        [("pick(-1)", "pick(1)")],
        [("x < 0", "x < -5")],
        [("return 0", "x = 0")],
    ),
    "raised-error": (
        LOAD,
        "import pytest\nimport lib\ndef test_it():\n"
        "    with pytest.raises(ValueError):\n        lib.load('c')\n",
        dict(entered=["load"], packages=["pytest"]),
        [("'c'", "'a'")],
        [("raise ValueError(kind)", "kind = 'a'")],
        [('("a", "b")', '("a", "c")')],
    ),
    "missing-key": (
        "TABLE = {'a': 1}\ndef find(key):\n    found = TABLE.get(key)\n"
        "    if found is None:\n        return 'none'\n    return found + CHANGE\n",
        "import lib\ndef test_it():\n    assert lib.find('b') == 'none'\n",
        dict(entered=["find"]),
        [("find('b')", "find('a')")],
        [("{'a': 1}", "{'a': 1, 'b': 1}")],
        [("TABLE.get(key)", "TABLE.get(key, 0)")],
    ),
    "short-circuit": (
        "def allowed(user):\n    return bool(user) and len(user) > CHANGE\n",
        "import lib\ndef test_it():\n    assert not lib.allowed('')\n",
        dict(entered=["allowed"]),
        [("allowed('')", "allowed('x')")],
        [(" and ", " or ")],
        [("bool(user)", "not user")],
    ),
    "loop-that-returns": (
        "def first(items):\n    for item in items:\n        if item > 2:\n"
        "            return item\n        if item < 0:\n            return CHANGE\n",
        "import lib\ndef test_it():\n    assert lib.first([1, 3, -1]) == 3\n",
        dict(entered=["first"]),
        [("[1, 3, -1]", "[1, -1, 3]")],
        [("item > 2", "item > 5")],
        [("return item", "continue")],
    ),
    "empty-loop": (
        "def total(items):\n    found = 0\n    while items:\n"
        "        found += items.pop() * CHANGE\n    return found\n",
        "import lib\ndef test_it():\n    assert lib.total([]) == 0\n",
        dict(entered=["total"]),
        [("total([])", "total([3])")],
        [("while items:", "while not items:")],
    ),
    "matched-case": (
        "def kind(x):\n    match x:\n        case 1:\n            return 'one'\n"
        "        case 2:\n            return CHANGE\n    return 'other'\n",
        "import lib\ndef test_it():\n    assert lib.kind(1) == 'one'\n",
        dict(entered=["kind"]),
        [("kind(1)", "kind(2)")],
        [("case 1:", "case 1 if x > 5:"), ("case 2:", "case _:")],
    ),
    "handled-error": (
        "def read(text):\n    try:\n        value = int(text)\n    except ValueError:\n"
        "        return None\n    return value + CHANGE\n",
        "import lib\ndef test_it():\n    assert lib.read('x') is None\n",
        dict(entered=["read"]),
        [("read('x')", "read('7')")],
        [("return None", "value = 0")],
    ),
    "suspended-generator": (
        "def steps():\n    yield 1\n    yield CHANGE\n",
        "import lib\ndef test_it():\n    assert next(lib.steps()) == 1\n",
        dict(entered=["steps"]),
        [("next(lib.steps())", "list(lib.steps())[0]")],
        [("    yield 1\n", "    try:\n        yield 1\n    finally:\n        print(CHANGE)\n")],
    ),
    "every-row": (
        GUARD,
        "import pytest\nimport lib\n@pytest.mark.parametrize('x', [-1, -2])\n"
        "def test_it(x):\n    assert lib.pick(x) == 0\n",
        dict(entered=["pick"], packages=["pytest"], rows=2),
        [("[-1, -2]", "[-1, 2]")],
        [("[-1, -2]", "[-1, pytest.param(3)]")],
    ),
    "both-ways": (
        "def other():\n    return CHANGE\ndef mode(x):\n"
        "    if id(x) % 2:\n        return 5\n    return 6\n",
        "import lib\ndef test_it():\n    assert lib.mode('a') > 4\n",
        dict(entered=["mode"], scripts=2),
        [("return 5", "return other()")],
        [("return 6", "return other()")],
    ),
    "other-class": (
        "class Plain:\n    def run(self):\n        return 0\nclass Special(Plain):\n"
        "    def run(self):\n        return CHANGE\n",
        "import lib\ndef test_it():\n    assert lib.Plain().run() == 0\n",
        dict(entered=["Plain.run"]),
        [("Plain()", "Special()")],
        [("class Special(Plain):", "class Special:"), ("return 0", "return Special().run()")],
    ),
    "added-operand": (
        "def ready(a, b):\n    return a and b and CHANGE\n",
        "import lib\ndef test_it():\n    assert not lib.ready(0, 5)\n",
        dict(entered=["ready"]),
        [("ready(0, 5)", "ready(3, 5)")],
        [("a and b", "a or b")],
    ),
}


def variant(files, replacements):
    found = dict(files)
    for old, new in replacements:
        assert any(old in text for text in found.values()), old
        found = {p: t.replace(old, new) for p, t in found.items()}
    return found


def programs(entry):
    lib, test, facts, *flips = entry
    yield sources(lib, test), facts
    for flip in flips:
        files = variant({"lib": lib, "test": test}, flip)
        yield sources(files["lib"], files["test"]), facts


@pytest.mark.parametrize("name", EXITS)
def test_early_exit_is_accepted(name):
    (base, head), facts = next(programs(EXITS[name]))
    assert check(base, head, record(base, head, **facts)) is None


@pytest.mark.parametrize("name", EXITS)
def test_flipped_exit_is_refused(name):
    _, *flips = programs(EXITS[name])
    assert len(flips) > 1
    for (base, head), facts in flips:
        assert DERIVED.match(check(base, head, record(base, head, **facts)))


CALL = "import lib\ndef test_it():\n    lib.work()\n"
QUIET = "import lib\ndef test_it():\n    assert True\n"
CHANGED = "def changed(*args, **named):\n    return CHANGE\n"
EFFECTS = {
    "module startup": (CHANGED + "changed()\n", QUIET),
    "startup of an imported name": ("LIMIT = CHANGE\n", "from lib import *\n" + CALL),
    "class body": (CHANGED + "class Box:\n    size = changed()\n", QUIET),
    "decorator": (CHANGED + "@changed\ndef other():\n    pass\n", QUIET),
    "default": (CHANGED + "def other(x=changed()):\n    pass\n", QUIET),
    "annotation": (CHANGED + "def other(x: changed()):\n    pass\n", QUIET),
    "generated method": (
        "from dataclasses import dataclass, field\n" + CHANGED + "@dataclass\nclass Box:\n"
        "    size: int = field(default_factory=changed)\ndef work():\n    return Box()\n",
        CALL,
    ),
    "descriptor": (
        CHANGED + "class Slot:\n    __get__ = changed\nclass Box:\n    size = Slot()\n"
        "def work():\n    return Box().size\n",
        CALL,
    ),
    "init subclass": (
        "class Base:\n    def __init_subclass__(cls):\n        cls.size = CHANGE\n",
        "import lib\ndef test_it():\n    class Mine(lib.Base):\n        pass\n",
    ),
    "set name": (
        "class Slot:\n    def __set_name__(self, owner, name):\n        self.x = CHANGE\n",
        "import lib\ndef test_it():\n    class Mine:\n        size = lib.Slot()\n",
    ),
    "missing attribute": (
        "class Box:\n    def __getattr__(self, name):\n        return CHANGE\n"
        "def work():\n    return Box().size\n",
        CALL,
    ),
    "implicit special method": (
        "class Box:\n    def __len__(self):\n        return CHANGE\n"
        "def work():\n    return 5 if Box() else 6\n",
        CALL,
    ),
    "special method in outside code": (
        "import json\nclass Box(dict):\n    def items(self):\n        return CHANGE\n"
        "def work():\n    return json.dumps(Box(a=1))\n",
        CALL,
    ),
    "stored callback": (
        CHANGED + "HOOKS = [changed]\ndef work():\n    for hook in HOOKS:\n        hook()\n",
        CALL,
    ),
    "error of an outside call": (
        "import outside\ndef work():\n    try:\n        outside.send()\n"
        "    except Exception:\n        return CHANGE\n",
        CALL,
    ),
    "patch": (
        CHANGED + "def step():\n    return 0\ndef work():\n    return step()\n",
        "from unittest import mock\nimport lib\ndef test_it():\n"
        "    with mock.patch('lib.step', lib.changed):\n        lib.work()\n",
    ),
    "restored patch": (
        "def step():\n    return CHANGE\ndef work():\n    return step()\n",
        "from unittest import mock\nimport lib\ndef test_it():\n"
        "    with mock.patch('lib.step'):\n        pass\n    lib.work()\n",
    ),
    "marked fixture": (
        CHANGED,
        "import pytest\nimport lib\npytestmark = pytest.mark.usefixtures('ready')\n"
        "@pytest.fixture\ndef ready():\n    lib.changed()\ndef test_it():\n    assert True\n",
    ),
    "computed attribute": (
        CHANGED + "import sys\ndef work():\n"
        "    return getattr(sys.modules[__name__], 'chan' + 'ged')()\n",
        CALL,
    ),
    "globals": (CHANGED + "def work():\n    return globals()['changed']()\n", CALL),
    "importlib": (
        CHANGED,
        "import importlib\nimport lib\ndef test_it():\n"
        "    importlib.import_module('lib').changed()\n",
    ),
    "eval": (CHANGED + "def work():\n    return eval('changed()')\n", CALL),
    "name of a module in a string": (
        CHANGED,
        "import outside\nimport lib\ndef test_it():\n    outside.run('lib:changed')\n",
    ),
    "subprocess": (
        CHANGED,
        "import subprocess\nimport sys\nimport lib\ndef test_it():\n"
        "    subprocess.run([sys.executable, '-m', 'lib'])\n",
    ),
    "thread": (
        CHANGED + "import threading\ndef work():\n    threading.Thread(target=changed).start()\n",
        CALL,
    ),
    "released object": (
        "class Box:\n    def __del__(self):\n        return CHANGE\ndef work():\n    Box()\n",
        CALL,
    ),
    "state shared between rows": (
        "SEEN = []\ndef work():\n    if SEEN:\n        return CHANGE\n    SEEN.append(1)\n",
        "import pytest\nimport lib\n@pytest.mark.parametrize('x', [1, 2])\n"
        "def test_it(x):\n    lib.work()\n",
    ),
    "release of Python": (
        "import sys\ndef work():\n    if sys.version_info < (3, 9):\n        return CHANGE\n",
        CALL,
    ),
    "environment": (
        "import os\ndef work():\n    if os.environ.get('MODE') == 'x':\n        return CHANGE\n",
        CALL,
    ),
    "suspended generator": (
        "def steps():\n    try:\n        yield 1\n    finally:\n        print(CHANGE)\n",
        "import lib\ndef test_it():\n    g = lib.steps()\n    next(g)\n",
    ),
    "cleanup": (
        CHANGED,
        "import unittest\nimport lib\nclass TestBox(unittest.TestCase):\n    def test_it(self):\n"
        "        self.addCleanup(lib.changed)\n",
    ),
}


@pytest.mark.parametrize("effect", EFFECTS)
def test_forgotten_effect_is_refused(effect):
    lib, test = EFFECTS[effect]
    base, head = sources(lib, test)
    name = "test_lib.py::TestBox.test_it" if "class TestBox" in test else TEST
    claimed = record(base, head, test=name)
    assert DERIVED.match(check(base, head, claimed))


STORES = {
    "plain": "    lib.Mode.level = value\n",
    "type": "    type.__setattr__(Mode, 'level', value)\n",
    "builtins": "    builtins.setattr(Mode, 'level', value)\n",
    "partial": "    functools.partial(setattr, Mode, 'level')(value)\n",
    "table": "    vars(sys.modules[__name__])['Mode'] = value\n",
    "patch": "    mock.patch.object(Mode, 'level', value).start()\n",
    "patch by text": "    mock.patch('lib.Mode.level', value).start()\n",
    "globals of a function": "    lift.__globals__['Mode'] = value\n",
}


@pytest.mark.parametrize("way", STORES)
def test_attribute_that_a_received_function_can_set_is_undecided(way):
    lib = (
        "import builtins\nimport functools\nimport sys\nfrom unittest import mock\n"
        "import outside\nimport lib\n"
        "class Mode:\n    level = 0\ndef lift(value):\nSTORE"
        "def work():\n    outside.send(lift)\n    return CHANGE if Mode.level else 5\n"
    )
    facts = dict(packages=["outside"], outside="outside.send", exposed=["lift"])
    answers = []
    for body in ("    return value\n", STORES[way]):
        base, head = sources(lib.replace("STORE", body), CALL)
        answers.append(check(base, head, record(base, head, ["work"], **facts)))
    assert answers[0] is None
    assert DERIVED.match(answers[1])


def test_changed_autouse_fixture_of_conftest_is_refused():
    conftest = "import pytest\n@pytest.fixture(autouse=True)\ndef ready():\n    return CHANGE\n"
    base, head = sources("", QUIET, conftest=conftest)
    claimed = record(base, head, packages=["pytest"], loaded=["conftest.py", "lib.py", TEST[:11]])
    assert DERIVED.match(check(base, head, claimed))


READER = "def test_it():\n    assert lib.work() == 'none'\n"
KEEPER = CHANGED + (
    "import logging\nimport platform\nimport sys\nTABLE = {}\nclass Box:\n    call = None\n"
    "def work():\n    if platform.system() == 0:\n        return changed()\n"
    "    if TABLE or Box.call:\n        return changed()\n    return 'none'\n"
)
NEIGHBOURS = {
    "reads the platform": (
        "    assert platform.system()\n",
        "    platform.system = lib.changed\n",
    ),
    "reads the module table": (
        "    assert 'lib' in sys.modules and sys.modules['lib'] is lib\n",
        "    sys.modules['lib'].Box.call = lib.changed\n",
    ),
    "sets an attribute of its own object": (
        "    box = lib.Box()\n    box.call = lib.changed\n",
        "    box = lib.Box\n    box.call = lib.changed\n",
    ),
    "reads a dict": (
        "    assert 'a' not in lib.TABLE and len(lib.TABLE) == 0 and not lib.TABLE.get('a')\n",
        "    lib.TABLE['a'] = 1\n",
    ),
    "gives a function to sorted": (
        "    assert sorted([2, 1], key=lib.changed)\n",
        "    lib.TABLE.update(a=sorted([2, 1], key=lib.changed))\n",
    ),
}


@pytest.mark.parametrize("rule", NEIGHBOURS)
def test_neighbour_counts_only_when_it_changes_what_the_test_reads(rule):
    answers = []
    for body in NEIGHBOURS[rule]:
        test = f"import platform\nimport sys\nimport lib\ndef test_other():\n{body}{READER}"
        base, head = sources(KEEPER, test)
        answers.append(check(base, head, record(base, head, ["work"])))
    assert answers[0] is None
    assert DERIVED.match(answers[1])


FILTER = (
    "import logging\nLOG = logging.getLogger('x')\nclass Filter(logging.Filter):\n"
    "    def filter(self, entry):\n        return CHANGE\n"
    "def work():\n    LOG.warning('a')\n    return 'none'\n"
)


def test_neighbour_that_adds_a_filter_to_a_logger_is_refused():
    answers = []
    for body in ("    assert lib.Filter\n", "    lib.LOG.addFilter(lib.Filter())\n"):
        base, head = sources(FILTER, f"import lib\ndef test_other():\n{body}{READER}")
        answers.append(check(base, head, record(base, head, ["work"])))
    assert answers[0] is None
    assert DERIVED.match(answers[1])


AGAIN = """import os
import sys
from unittest import mock
def test_other():
    sys.modules.pop("lib", None)
    with mock.patch("os.path.NAME", return_value=True):
        import lib
    sys.modules.pop("lib", None)
    assert lib
def test_it():
    import lib
    assert lib.work() == "none"
"""


def test_module_that_a_neighbour_loads_again_has_equal_contents_only_without_the_patch():
    lib = (
        "import os\nREADY = os.path.exists('/none') and False\n" + CHANGED + "def work():\n"
        "    return changed() if READY else 'none'\n"
    )
    answers = []
    for name in ("isdir", "exists"):
        base, head = sources(lib, AGAIN.replace("NAME", name))
        answers.append(check(base, head, record(base, head, ["work"])))
    assert answers[0] is None
    assert DERIVED.match(answers[1])


RELEASES = ["len[0]", "print('a', sep=1)", "{slice(1): 1}", "bool(NotImplemented)", "{} | {}"]
HANDLED = "def work():\n    try:\n        VALUE\n    except TypeError:\n        return CHANGE\n"


@pytest.mark.parametrize("expression", RELEASES)
def test_error_that_only_some_releases_raise_is_undecided(expression):
    base, head = sources(HANDLED.replace("VALUE", expression), CALL)
    assert DERIVED.match(check(base, head, record(base, head, ["work"])))


# Each program raises, so the handler with the change runs.
FAILURES = {
    "class with a final base": "class Flag(bool):\n            pass",
    "class with two layouts": "class Both(int, str):\n            pass",
    "class with a repeated base": "class Twice(Plain, Plain):\n            pass",
    "negative length": "len(Short())",
    "length that is no number": "bool(Wordy())",
    "protocol": "Shape()",
    "frozen field": "del Point(1).x",
    "value of a fixed class": "Whole('a')",
}
FAILING = """
from dataclasses import dataclass
from typing import Protocol
class Plain:
    pass
class Short:
    def __len__(self):
        return -1
class Wordy:
    def __len__(self):
        return "a"
class Shape(Protocol):
    pass
@dataclass(frozen=True)
class Point:
    x: int
class Whole(int):
    pass
def work():
    try:
        BODY
    except Exception:
        return CHANGE
"""


@pytest.mark.parametrize("name", FAILURES)
def test_handler_of_an_error_is_never_avoided(name):
    base, head = sources(FAILING.replace("BODY", FAILURES[name]), CALL)
    assert DERIVED.match(check(base, head, record(base, head, ["work"])))


@pytest.mark.parametrize("body", ["len('ab')", "Point(1).x", "Whole('1')"])
def test_handler_without_an_error_is_avoided(body):
    base, head = sources(FAILING.replace("BODY", body), CALL)
    assert check(base, head, record(base, head, ["work"])) is None


# (definitions, condition that is false when Python runs it)
NAMES = {
    "private method": "Child().go() != 'base'",
    "private attribute": "Child().size() != 1",
    "private name in a text": "Child().has()",
    "slots without a table": "hasattr(Slim(), '__dict__')",
    "named tuple without a table": "hasattr(Pair(1), '__dict__')",
    "table of a subclass": "not hasattr(Wide(), '__dict__')",
    "abstract method that is set later": "not refused(Kid)",
    "class below it": "refused(Late)",
}
CLASSES = """
import abc
from collections import namedtuple
Pair = namedtuple("Pair", "x")
class Base:
    def __init__(self):
        self.__size = 1
    def __step(self):
        return "base"
    def go(self):
        def run():
            return self.__step()
        return run()
    def size(self):
        return self.__size
    def has(self):
        return hasattr(self, "__step")
class Child(Base):
    def __init__(self):
        super().__init__()
        self.__size = 2
    def __step(self):
        return "child"
class Slim:
    __slots__ = ("a",)
class Wide(Slim):
    pass
class Root(abc.ABC):
    @abc.abstractmethod
    def go(self): ...
class Kid(Root):
    pass
Kid.go = lambda self: 1
class Late(Kid):
    pass
def refused(kind):
    try:
        kind()
    except TypeError:
        return True
    return False
def work():
    if CONDITION:
        return CHANGE
"""


@pytest.mark.parametrize("name", NAMES)
def test_rules_of_names_and_classes_follow_python(name):
    answers = []
    for condition in (NAMES[name], f"not ({NAMES[name]})"):
        base, head = sources(CLASSES.replace("CONDITION", condition), CALL)
        answers.append(check(base, head, record(base, head, ["work"])) or "")
    assert "operation at lib.py::work" not in answers[0]
    assert "operation at lib.py::work" in answers[1]


# What a test writes with a line of the library, and a condition that reads it.
SETTINGS = {
    "decimal": ("decimal.getcontext().prec = 2", "str(decimal.Decimal(1) / 3) == '0.33'"),
    "json": ("json.JSONEncoder.item_separator = ';'", "json.dumps([1, 2]) != '[1, 2]'"),
    "urllib": ("parse.uses_relative.append('zz')", "parse.urljoin('zz://a/b', 'c') != 'c'"),
    "attribute of a function": ("work.x = 1", "hasattr(work, 'x')"),
}


@pytest.mark.parametrize("name", SETTINGS)
def test_state_of_the_library_that_captured_code_sets_is_undecided(name):
    line, condition = SETTINGS[name]
    lib = (
        "import decimal\nimport json\nfrom urllib import parse\ndef other():\n    LINE\n"
        f"def work():\n    if {condition}:\n        return CHANGE\n"
    )
    test = "import lib\ndef test_other():\n    lib.other()\ndef test_it():\n    lib.work()\n"
    answers = []
    for files in ((lib.replace("LINE", "pass"), test), (lib.replace("LINE", line), test)):
        base, head = sources(*files)
        answers.append(check(base, head, record(base, head, ["work"])))
    assert answers[0] is None
    assert DERIVED.match(answers[1])


ERRORS = {
    "union of classes": ("int | str", "TypeError"),
    "with statement, new": ("open_plain()", "TypeError"),
    "with statement, old": ("open_plain()", "AttributeError"),
}


@pytest.mark.parametrize("name", ERRORS)
def test_error_that_another_release_raises_is_followed(name):
    expression, kind = ERRORS[name]
    lib = (
        "def open_plain():\n    with object():\n        pass\n"
        f"def work():\n    try:\n        {expression}\n    except {kind}:\n"
        "        return CHANGE\n    except Exception:\n        return 1\n"
    )
    base, head = sources(lib, CALL)
    assert "operation at lib.py::work" in check(base, head, record(base, head, ["work"]))


GUARDED = (
    "import functools, itertools, logging, operator, os, typing\n"
    "from contextlib import nullcontext\n"
    "from unittest import mock\nT = typing.TypeVar('T')\nclass Box(typing.Generic[T]):\n    pass\n"
    "def work():\n    try:\n        LINE\n    except Exception:\n        return CHANGE\n"
)
WRONG_CALLS = """repr(1, 2)
callable()
all([1], [2])
[].append()
{}.get(1, 2, 3)
'a'.join([], [])
isinstance([], typing.List[int])
typing.List[1, 2]
typing.Callable[int]
typing.Union[()]
Box[int, str]
os.environ.update(a=1)
os.getenv(1)
functools.partial()
functools.partial(1)
itertools.repeat(1, other=2)
operator.itemgetter()
nullcontext(1, 2)
property(1, 2, 3, 4, 5)
print(1, file=1)
logging.getLogger(1)
typing.TypeVar('U', int)
mock.Mock(1, 2, 3, 4, 5, 6, 7, 8, 9)""".splitlines()
RIGHT_CALLS = """repr(1)
all([1])
[].append(1)
{}.get(1, 2)
isinstance([], typing.List)
typing.Callable[[int], str]
typing.Union[int, None]
Box[int]
os.environ.update(a='1')
functools.partial(len, [1])
operator.itemgetter(1, 2)
nullcontext(1)
logging.getLogger(None)
mock.Mock(return_value=1)""".splitlines()


@pytest.mark.parametrize("line", WRONG_CALLS)
def test_call_that_python_refuses_is_never_avoided(line):
    base, head = sources(GUARDED.replace("LINE", line), CALL)
    assert DERIVED.match(check(base, head, record(base, head, ["work"])))


@pytest.mark.parametrize("line", RIGHT_CALLS)
def test_call_that_python_accepts_is_avoided(line):
    base, head = sources(GUARDED.replace("LINE", line), CALL)
    assert check(base, head, record(base, head, ["work"])) is None


# Each function reaches the change in its second row or on another platform or release.
SECOND = {
    "outside registry": "if isinstance(x, Sized):\n        return CHANGE\n    Sized.register(int)",
    "deleted attribute": (
        "try:\n        del BOX.n\n    except AttributeError:\n        return CHANGE"
    ),
    "line separator": "if os.linesep != chr(10):\n        return CHANGE",
    "private name in an enum": "if len(Kind) == 1:\n        return CHANGE",
}


@pytest.mark.parametrize("name", SECOND)
def test_state_and_facts_that_are_easy_to_forget(name):
    lib = (
        "import enum\nimport os\nfrom collections.abc import Sized\n"
        "class Box:\n    n = 0\n    def __init__(self):\n        self.n = 1\nBOX = Box()\n"
        "class Kind(enum.Enum):\n    __hidden = 1\n    SHOWN = 2\n"
        f"def work(x):\n    {SECOND[name]}\n    return 0\n"
    )
    test = (
        "import pytest\nimport lib\n@pytest.mark.parametrize('x', [1, 2])\n"
        "def test_it(x):\n    lib.work(x)\n"
    )
    base, head = sources(lib, test)
    claimed = record(base, head, ["work"], rows=2, packages=["pytest"])
    assert DERIVED.match(check(base, head, claimed))


NEIGHBOUR = """
import collections
import copy
import json
import logging
import math
import threading
from collections import namedtuple
from collections.abc import Sized
Pair = namedtuple("Pair", "a b")
class Box:
    pass
FAULT = ValueError(0)
CURRENT = threading.local()
GROUPS = collections.defaultdict(int)
LOG = logging.getLogger("a")
def own(*args):
    return CHANGE
def work():
    if CONDITION:
        return CHANGE
    return 0
"""
# What another test does first, and the condition that is true only after it.
LEFT = {
    "registration": ("lib.Sized.register(int)", "isinstance(5, Sized)"),
    "registration by text": ("getattr(lib.Sized, 'register')(int)", "isinstance(5, Sized)"),
    "namespace of a module": ("lib.math.__dict__['pi'] = 3", "math.pi == 3"),
    "table of the library": ("lib.copy._deepcopy_dispatch[list] = lib.own", "copy.deepcopy([])"),
    "method of a library class": ("lib.json.JSONDecoder.decode = lib.own", "json.loads('[]')"),
    "object that a name holds": ("lib.CURRENT.place = 1", "hasattr(CURRENT, 'place')"),
    "method of a library object": ("lib.LOG.error = lib.own", "LOG.error('x')"),
    "class of a library object": ("type(lib.LOG).error = lib.own", "LOG.error('x')"),
    "class as an attribute": ("lib.LOG.__class__.error = lib.own", "LOG.error('x')"),
    "handed function": ("lib.GROUPS.default_factory = lib.own", "GROUPS['x']"),
    "generated class": ("lib.Pair.x = 1", "hasattr(Pair, 'x')"),
    "name of a class": ("setattr(lib.Box, '__name__', 'b')", "Box.__name__ == 'b'"),
    "note": ("lib.FAULT.add_note('a')", "hasattr(FAULT, '__notes__')"),
    "namespace of an exception": ("lib.FAULT.__dict__.update(x=1)", "hasattr(FAULT, 'x')"),
    "globals of a function": ("lib.work.__globals__.update(x=1)", "'x' in globals()"),
}
PLACES = {
    "test": "def test_first():\n    {}\n",
    "class hook": (
        "class TestOther:\n    @classmethod\n    def teardown_class(cls):\n        {}\n"
        "    def test_first(self):\n        pass\n"
    ),
    "fixture": ("@pytest.fixture\ndef rig():\n    yield\n    {}\ndef test_first(rig):\n    pass\n"),
}


def beside(change, condition, place="test"):
    lib = NEIGHBOUR.replace("CONDITION", condition)
    test = (
        f"import pytest\nimport lib\n{PLACES[place].format(change)}def test_it():\n    lib.work()\n"
    )
    base, head = sources(lib, test)
    known = dict(packages=["pytest"], outside="logging.getLogger")
    return check(base, head, record(base, head, ["work"], **known))


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("name", LEFT)
def test_library_objects_that_another_test_changes(name, place):
    assert DERIVED.match(beside(*LEFT[name], place))


@pytest.mark.parametrize("place", PLACES)
def test_library_objects_that_another_test_only_reads(place):
    assert beside("assert lib.math.pi > 3", "math.pi == 3", place) is None


@pytest.mark.parametrize("change", ["lib.CURRENT.place = 1", "lib.Box.__name__ = 'b'"])
def test_objects_that_the_asked_test_does_not_read(change):
    assert beside(change, "math.pi == 3") is None


def test_the_same_calls_without_a_change_are_accepted():
    del_known = {"object that a name holds"}  # whether it has the attribute stays open
    for name, (_, condition) in LEFT.items():
        assert (beside("pass", condition) is None) == (name not in del_known), name


@pytest.mark.parametrize("name", ["registration", "namespace of a module", "handed function"])
def test_functions_that_another_test_hands_over(name):
    place = (
        "import threading\ndef put():\n    {}\n"
        "def test_first():\n    threading.Thread(target=put).start()\n"
    )
    test = f"import lib\n{place.format(LEFT[name][0])}def test_it():\n    lib.work()\n"
    base, head = sources(NEIGHBOUR.replace("CONDITION", LEFT[name][1]), test)
    claimed = record(base, head, ["work"], outside="logging.getLogger")
    assert DERIVED.match(check(base, head, claimed))


RELEASED = """
import enum
import functools
import logging
import typing
class Kind(enum.Enum):
    FIRST = 1
class Quiet(logging.Logger):
    pass
def free(a, b):
    return a
def work():
    BODY
    return 0
"""
# Other releases or a merged object make each of these reach the change.
RELEASES = {
    "merged partial": "if functools.partial(functools.partial(free, 1), 2).args == (1, 2): CHANGED",
    "check against a union": "try:\n        isinstance(1, typing.Union[int, str])\n    HANDLER",
    "subclass of a union": "try:\n        issubclass(int, typing.Optional[int])\n    HANDLER",
    "value in an enumeration": "try:\n        1 in Kind\n    HANDLER",
    "class of new loggers": (
        "logging.setLoggerClass(Quiet)\n    if type(logging.getLogger('new.one')) is Quiet: CHANGED"
    ),
}
STEADY = {
    "partial": "if functools.partial(free, 1).args == (1, 2): CHANGED",
    "member": "if Kind.FIRST not in Kind: CHANGED",
    "class of loggers": "if type(logging.getLogger('new.one')) is Quiet: CHANGED",
}


def released(body):
    body = body.replace("HANDLER", "except TypeError:\n        CHANGED")
    lib = RELEASED.replace("BODY", body.replace("CHANGED", "return CHANGE"))
    base, head = sources(lib, CALL)
    return check(base, head, record(base, head, ["work"], outside="logging.getLogger"))


@pytest.mark.parametrize("name", RELEASES)
def test_results_that_other_releases_change(name):
    assert DERIVED.match(released(RELEASES[name]))


@pytest.mark.parametrize("name", STEADY)
def test_results_that_every_release_gives(name):
    assert released(STEADY[name]) is None


PATCHED = """
import math
import pytest
import lib
def test_first(monkeypatch):
    with monkeypatch.context() as inner:
        inner.setattr(math, "pi", 3)
def test_it():
    lib.work()
"""


def test_patch_of_the_library_that_another_test_takes_back():
    known = dict(packages=["pytest"], outside="logging.getLogger")
    lib = NEIGHBOUR.replace("CONDITION", "math.pi == 3")
    base, head = sources(lib, PATCHED)
    assert check(base, head, record(base, head, ["work"], **known)) is None
    base, head = sources(lib, PATCHED.replace('inner.setattr(math, "pi", 3)', "math.pi = 3"))
    assert DERIVED.match(check(base, head, record(base, head, ["work"], **known)))


def test_value_that_no_release_refuses_is_accepted():
    base, head = sources(HANDLED.replace("VALUE", "str(1)"), CALL)
    assert check(base, head, record(base, head, ["work"])) is None


TIMEOUT = """
import asyncio
import socket
def work():
    try:
        raise VALUE
    except TimeoutError:
        return 0
    except Exception:
        return CHANGE
"""
SAME = """
from dataclasses import dataclass
@dataclass
class Box:
    n: object
class Odd:
    def __eq__(self, other):
        return CHANGE == other
def work():
    x = Odd()
    return Box(x) == Box(x)
"""
FACTS = {
    "timeout of asyncio": TIMEOUT.replace("VALUE", "asyncio.TimeoutError()"),
    "timeout of socket": TIMEOUT.replace("VALUE", "socket.timeout()"),
    "sum of floats": "def work():\n    return 0 if sum([0.1] * 10) == 1.0 else CHANGE\n",
    "same field of two data classes": SAME,
}


@pytest.mark.parametrize("fact", FACTS)
def test_fact_of_one_release_is_undecided(fact):
    base, head = sources(FACTS[fact], CALL)
    assert DERIVED.match(check(base, head, record(base, head, ["work"])))


def test_added_operand_counts_once_all_equal_parts_were_evaluated():
    test = "import lib\ndef test_it():\n    assert not lib.ready(A, B)\n"
    answers = {}
    for a, b in ((0, 1), (1, 0), (1, 1)):
        text = test.replace("A", str(a)).replace("B", str(b))
        base = sources("def ready(a, b):\n    return a and b\n", text)[0]
        head = sources("def ready(a, b):\n    return a and b and b > 1\n", text)[0]
        answers[a, b] = check(base, head, record(base, head, ["ready"]))
    assert answers[0, 1] is None
    assert DERIVED.match(answers[1, 0]) and DERIVED.match(answers[1, 1])


# One valid record with every kind of fact, for the changes below.
RICH = (
    "import outside\nLIMIT = CHANGE\ndef unused():\n    return LIMIT\ndef on():\n    return 0\n"
    "def pick(x):\n    outside.connect(on)\n    return x\ndef quiet():\n    return 0\n"
)
ROWS = (
    "import pytest\nimport lib\n@pytest.mark.parametrize('x', [1, 2])\n"
    "def test_it(x):\n    assert lib.pick(x) == x\ndef test_more():\n    assert lib.quiet() == 0\n"
)


def rich():
    base, head = sources(RICH, ROWS)
    statement = [("lib.py::<module>", (2, 0, 2, 9))]
    facts = dict(packages=["outside", "pytest"], outside="outside.connect", exposed=["on"])
    return base, head, record(base, head, ["pick"], rows=2, inert=(statement, statement), **facts)


def both(change):
    def run(r):
        for side in ("base", "head"):
            change(r[side])

    return run


CORRUPTIONS = {
    "other test": lambda r: r.update(test="test_lib.py::test_more"),
    "unknown test": lambda r: r.update(test="test_lib.py::test_none"),
    "test without a path": lambda r: r.update(test="test_it"),
    "fewer rows": both(lambda s: s.update(rows=1)),
    "more rows": both(lambda s: s.update(rows=3)),
    "no rows": both(lambda s: s.update(rows=0)),
    "rows as text": both(lambda s: s.update(rows="2")),
    "rows as a truth value": both(lambda s: s.update(rows=True)),
    "no scripts": both(lambda s: s.update(scripts=0)),
    "fewer scripts than rows": both(lambda s: s.update(scripts=1)),
    "too many scripts": both(lambda s: s.update(scripts=10**6)),
    "entered function is missing": both(lambda s: s["entered"].remove("lib.py::pick")),
    "function that was not entered": both(lambda s: s["entered"].insert(1, "lib.py::quiet")),
    "entered set out of order": both(lambda s: s["entered"].reverse()),
    "entered function twice": both(lambda s: s["entered"].insert(0, s["entered"][0])),
    "unknown function": both(lambda s: s["entered"].insert(0, "lib.py::a")),
    "loaded module is missing": both(lambda s: s["loaded"].remove("lib.py")),
    "unknown module": both(lambda s: s["loaded"].insert(0, "a.py")),
    "no loaded modules": both(lambda s: s["loaded"].clear()),
    "inert statement is missing": both(lambda s: s["inert"].clear()),
    "inert statement that did not change": both(
        lambda s: s["inert"].insert(0, {"symbol": "lib.py::<module>", "span": [1, 0, 1, 14]})
    ),
    "inert statement of another owner": both(
        lambda s: s["inert"][0].update(symbol="lib.py::unused")
    ),
    "inert statement with a shifted span": both(lambda s: s["inert"][0].update(span=[2, 0, 2, 8])),
    "inert statement outside of the file": both(
        lambda s: s["inert"][0].update(span=[99, 0, 99, 1])
    ),
    "exposed function is missing": both(lambda s: s["exposed"].clear()),
    "function that was not exposed": both(lambda s: s["exposed"].append("lib.py::quiet")),
    "closed tier": lambda r: r.update(tier="closed"),
    "dependency tier": lambda r: r.update(tier="dependency"),
    "unknown tier": lambda r: r.update(tier="open"),
    "stale digest": both(lambda s: s.update(source="0" * 64)),
    "short digest": both(lambda s: s.update(source=s["source"][:-1])),
    "swapped digests": lambda r: (
        r["base"].update(source=r["head"]["source"]),
        r["head"].update(source=r["base"]["source"]),
    ),
    "swapped revisions": lambda r: r.update(base=r["head"], head=r["base"]),
    "other claim": lambda r: r.update(claim="reach"),
    "other version": lambda r: r.update(version="operation-reach-v0"),
    "additional key": lambda r: r.update(note="safe"),
    "additional key of a side": both(lambda s: s.update(note="safe")),
    "missing key": lambda r: r.pop("tier"),
    "missing key of a side": both(lambda s: s.pop("exposed")),
    "missing side": lambda r: r.pop("head"),
    "side as a list": lambda r: r.update(base=[]),
    "unknown assumption": lambda r: r["assumptions"].insert(0, ["also", "x"]),
    "missing assumption": lambda r: r["assumptions"].remove(["isolation", "outside operations"]),
    "missing package": lambda r: r["assumptions"].remove(["dependency", "outside"]),
    "no assumptions": lambda r: r["assumptions"].clear(),
    "assumptions as text": lambda r: r.update(assumptions="none"),
    "nothing": lambda r: r.clear(),
}


def test_rich_record_is_accepted():
    assert check(*rich()) is None


@pytest.mark.parametrize("name", CORRUPTIONS)
def test_corrupted_record_is_refused(name):
    base, head, valid = rich()
    broken = copy.deepcopy(valid)
    CORRUPTIONS[name](broken)
    assert broken != valid
    assert re.match(r"(malformed|undecided|disagrees): ", check(base, head, broken))


@pytest.mark.parametrize("value", [None, 1, "x", [], {}, {"claim": "avoid"}, float("nan")])
def test_other_values_are_malformed(value):
    base, head, _ = rich()
    assert check(base, head, value).startswith("malformed: ")


def test_revisions_in_the_wrong_order_are_refused():
    base, head, valid = rich()
    assert check(head, base, valid) is not None


def test_file_that_cannot_be_parsed_is_undecided():
    base, head = sources("def work(:\n", QUIET)
    assert check(base, head, record(base, head)).startswith("undecided: ")


def test_answers_do_not_depend_on_earlier_records():
    first, second = programs(EXITS["guard"]), programs(EXITS["missing-key"])
    pairs = [x for both_programs in zip(first, second, strict=True) for x in both_programs]
    answers = [check(b, h, record(b, h, **facts)) for (b, h), facts in pairs]
    again = [check(b, h, record(b, h, **facts)) for (b, h), facts in reversed(pairs)]
    assert answers == again[::-1]

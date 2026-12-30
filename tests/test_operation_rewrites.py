"""Smallest programs of the defects that the rewrites in `scripts/scenario_transform.py` led to.

Each one got a wrong claim, a lost proof or an internal error from an earlier version of the
producer. A program is text for the analyzer and never runs. `MARK` is 1 in the base and 2 in the
head. The first lines are `lib.py` and `=== path` opens another file. The sign says what
Python 3.12 does and what the proofs may say about `test_it`.

    + the test runs the edit, so it must not be avoided
    - the test never runs the edit, and the avoidance proof says so
    < the test never runs the edit, so it must not be reached
    ? outside code decides, so neither proof may succeed
"""

import re
from pathlib import Path

import pytest

ALLOWED = {
    "+": {("confirmed", ""), ("conditional", ""), ("", "")},
    "-": {("", "avoided")},
    "<": {("", "avoided"), ("", "")},
    "?": {("", "")},
}
PROGRAMS = r"""
+ relative import in a module without a package
def cut():
    return MARK
=== low.py
def cut():
    return 0
=== main.py
try:
    from .low import cut
except ImportError:
    from lib import cut
def run():
    cut()
=== test_lib.py
from main import run
def test_it():
    run()

+ call in an annotation
def rule():
    return MARK
=== test_lib.py
import lib
def test_it():
    def inner(x: lib.rule()):
        pass

+ call in the annotation of an attribute
def rule():
    return MARK
=== test_lib.py
import lib
def test_it():
    class Inner:
        x: lib.rule()

+ subclass hook
def rule():
    return MARK
=== test_lib.py
import abc
import lib
class Shape(abc.ABC):
    @classmethod
    def __subclasshook__(cls, other):
        return bool(lib.rule())
def test_it():
    isinstance(1, Shape)

+ default that a module evaluates while it loads
def touched():
    raise ValueError(MARK)
def load():
    try:
        touched()
    except ValueError:
        return 1
=== test_lib.py
import lib
def test_it():
    pass
def late(value=lib.load()):
    return value

< module table without the dependency
def load():
    try:
        import yaml
    except ImportError:
        return 0
    return MARK
=== test_lib.py
import sys
import lib
def test_it(monkeypatch):
    monkeypatch.setitem(sys.modules, "yaml", None)
    lib.load()

< patched module table
def load():
    try:
        import yaml
    except ImportError:
        return 0
    return MARK
=== test_lib.py
from unittest import mock
import lib
def test_it():
    with mock.patch.dict("sys.modules", {"yaml": None}):
        lib.load()

< replaced import function
def load():
    try:
        import yaml
    except ImportError:
        return 0
    return MARK
=== test_lib.py
from unittest import mock
import lib
def test_it():
    with mock.patch("builtins.__import__", side_effect=ImportError):
        lib.load()

< name replaced through the patch class of pytest
def touched():
    return MARK
=== test_lib.py
import lib
import pytest
def test_it():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(lib, "touched", lambda: 5)
        lib.touched()

< name replaced in the namespace of a module
def touched():
    return MARK
=== test_lib.py
import lib
def test_it():
    lib.__dict__["touched"] = lambda: 5
    lib.touched()

< name replaced through the globals of a function
def touched():
    return MARK
def run():
    return touched()
=== test_lib.py
import lib
def test_it():
    lib.run.__globals__["touched"] = lambda: 5
    lib.run()

< replaced code object
def touched():
    return MARK
=== test_lib.py
import lib
def other():
    return 5
def test_it():
    lib.touched.__code__ = other.__code__
    lib.touched()

< identity before equality
class Item:
    def __eq__(self, other):
        return MARK == 1
=== test_lib.py
import lib
def test_it():
    x = lib.Item()
    [x].index(x)
    [x].remove(x)

- printed exception info
def touched():
    return MARK
=== test_lib.py
import lib
import pytest
def test_it():
    with pytest.raises(ValueError) as info:
        raise ValueError("a")
    print(info)
    assert str(info.value)

< class that another test gives to outside code
state = []
class Store:
    pass
def touched():
    return MARK
=== test_lib.py
import lib
import outside
def test_it():
    assert lib.state == []
def test_other():
    lib.state.append(1)
    outside.call(lib.Store)

< missing key of a kind with its own hash
class Key:
    def __init__(self, n):
        self.n = n
    def __hash__(self):
        return hash(self.n)
    def __eq__(self, other):
        return self.n == other.n
def cached(cache, n):
    key = Key(n)
    try:
        value = cache[key]
        note = MARK
        return value
    except KeyError:
        cache[key] = n * 2
        return n * 2
=== test_lib.py
import lib
def test_it():
    cache = {}
    assert lib.cached(cache, 1) == 2
    assert lib.cached(cache, 2) == 4

< removal of an absent pair
def drop(items, item):
    try:
        items.remove(item)
    except ValueError:
        return False
    return MARK > 0
=== test_lib.py
import lib
def test_it():
    assert not lib.drop([("a", 1)], ("b", 1))

< text as the index of a list
def put(box, key, value):
    try:
        box[key] = value
    except TypeError:
        return None
    return MARK
=== test_lib.py
import lib
def test_it():
    assert lib.put([1], "a", 2) is None

? attribute name that an object holds
LIMIT = 0
def apply(target, field, value):
    setattr(target, field.name, value)
def run():
    if LIMIT:
        return 0
    return MARK
=== test_lib.py
import lib
import outside
def test_it():
    outside.run(lib.apply, lib)
    lib.run()

? attribute name that an object holds, in a class for outside code
import outside
class Store(outside.Base):
    def save(self, target, field, value):
        setattr(target, field.name, value)
def touched():
    return MARK
=== test_lib.py
import dataclasses
from outside import Case
import lib
@dataclasses.dataclass
class Row:
    pass
class TestIt(Case):
    def test_it(self):
        pass
"""


def programs():
    found = []
    for part in re.split(r"^(?=[-+<?] )", PROGRAMS, flags=re.M)[1:]:
        title, text = part.split("\n", 1)
        lib, *others = re.split(r"^=== ", text, flags=re.M)
        files = {"lib.py": lib} | dict(x.split("\n", 1) for x in others)
        found.append(pytest.param(title[0], files, id=title[2:]))
    return found


@pytest.mark.parametrize("sign, files", programs())
def test_smallest_program_of_a_repaired_defect(monkeypatch, sign, files):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import scenario_transform

    base, head = ({p: t.replace("MARK", side) for p, t in files.items()} for side in "12")
    owner = "TestIt." if "class TestIt" in files["test_lib.py"] else ""
    test = f"test_lib.py::{owner}test_it"
    outcome = scenario_transform.observe(scenario_transform.Triple(base, head, test))[test]
    assert not scenario_transform.failure(outcome)
    assert outcome.verdict in ALLOWED[sign], outcome

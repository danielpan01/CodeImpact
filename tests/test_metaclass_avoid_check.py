"""Avoidance proofs through project metaclasses, on small authored programs that never run.

Every program is a positive example: no test of it reaches `touched`. Each edit behind it turns the
program into one that has to be refused, for the reason that the edit names."""

from pathlib import Path

import pytest

TOUCHED = "def touched():\n    return CHANGE\n\n"
TEST = "test_lib.py::test_it"
WORK = "import lib\n\ndef test_it():\n    lib.work()\n"


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def sources(lib, test=WORK):
    """Both revisions. CHANGE stands for the only text that differs."""
    files = {"lib.py": TOUCHED + lib, "test_lib.py": test}
    return [{p: t.replace("CHANGE", v) for p, t in files.items()} for v in ("1", "2")]


def check(base, head, record):
    from scripts import metaclass_avoid_check

    return metaclass_avoid_check.check(base, head, record)


def derived(base, head, name=TEST):
    """The record of the findings of the checker itself, or its reason for having none."""
    from scripts import avoid_check, metaclass_avoid_check

    trees = [avoid_check.parse(files) for files in (base, head)]
    sources = [avoid_check.digest(files) for files in (base, head)]
    key = {side: {"source": source} for side, source in zip(("base", "head"), sources, strict=True)}
    sides, pairs = {}, set()
    with metaclass_avoid_check.installed({}):
        made = avoid_check.worlds(trees, (base, head), key)
        for side, files, world in zip(key, (base, head), made, strict=True):
            found = avoid_check.derive(world, name, avoid_check.Clock())
            if isinstance(found, str):
                return f"{side}: {found}"
            pairs |= {("dependency", d) for d in found.distributions}
            if found.operations:
                pairs |= {("external", min(found.operations)), ("isolation", "outside operations")}
            sides[side] = {
                "source": key[side]["source"],
                "rows": found.rows,
                "scripts": max(found.rows, 1),
                "entered": sorted(found.entered),
                "loaded": sorted(found.loaded),
                "inert": [
                    {"symbol": f"{path}::{holder(files[path], place)}", "span": list(place)}
                    for path, place in found.inert
                ],
                "exposed": sorted(found.exposed.keys() - found.handed.keys()),
            }
    kinds = {kind for kind, _ in pairs}
    tier = "isolated" if "isolation" in kinds else "dependency" if pairs else "closed"
    return {
        "version": "operation-reach-v1",
        "claim": "avoid",
        "test": name,
        "tier": tier,
        "assumptions": [list(pair) for pair in sorted(pairs)],
    } | sides


def holder(text, place):
    """The body that directly holds the statement at this place."""
    from scripts import avoid_check

    return avoid_check.body_of(avoid_check.parse({"a.py": text})["a.py"], list(place)) or "<module>"


def answer(lib, test=WORK):
    """None when the checker accepts the record that belongs to its own findings."""
    base, head = sources(lib, test)
    record = derived(base, head)
    return record if isinstance(record, str) else check(base, head, record)


REGISTRY = """
SHAPES = {}

class Kind(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        SHAPES[name] = made
        return made

class Shape(metaclass=Kind):
    sides = 0

    def area(self):
        return 0

class Square(Shape):
    sides = 4

    def area(self):
        return 1

class Odd(Shape):
    def area(self):
        return touched()

def work():
    return SHAPES["Square"]().area()
"""
COPY = """
class Kind(type):
    def __new__(mcs, name, bases, space):
        space["added"] = len(name)
        space.pop("extra")
        made = super().__new__(mcs, name, bases, space)
        space["late"] = 1
        return made

    def __init__(cls, name, bases, space):
        super().__init__(name, bases, space)
        cls.seen = "late" in space

class Card(metaclass=Kind):
    extra = 3

def work():
    if Card.seen is not True or Card.added != 4:
        touched()
    if hasattr(Card, "late") or hasattr(Card, "extra"):
        touched()
"""
STEPS = """
LOG = []

class Slot:
    def __set_name__(self, owner, name):
        LOG.append("slot " + name)

class Kind(type):
    def __new__(mcs, name, bases, space, **options):
        LOG.append("before")
        made = super().__new__(mcs, name, bases, space, **options)
        LOG.append("after")
        return made

    def __init__(cls, name, bases, space, **options):
        LOG.append("init")

class Base(metaclass=Kind):
    def __init_subclass__(cls, size=0):
        LOG.append(size)

class Card(Base, size=5):
    one = Slot()
    two = Slot()

def work():
    if LOG[3:] != ["before", "slot one", "slot two", 5, "after", "init"]:
        touched()
"""
NAMES = """
SEEN = []

class Kind(type):
    def __new__(mcs, name, bases, space):
        SEEN.append(list(space))
        return super().__new__(mcs, name, bases, space)

class Card(metaclass=Kind):
    'A card.'
    size = 1

    def __hidden(self):
        return super().__repr__()

def work():
    names = ["__module__", "__qualname__", "__doc__", "size", "_Card__hidden", "__classcell__"]
    if SEEN != [names]:
        touched()
"""
WINNER = """
class Plain(type):
    pass

class Loud(Plain):
    tone = "loud"

class First(metaclass=Plain):
    pass

class Second(metaclass=Loud):
    pass

class Both(First, Second):
    pass

def work():
    if type(Both) is not Loud or Both.tone != "loud":
        touched()
    if type(First) is not Plain or not isinstance(Both, Plain) or isinstance(First, Loud):
        touched()
    if not isinstance(Both, type) or not issubclass(Loud, type) or Both.__class__ is not Loud:
        touched()
"""
CONFLICT = """
class One(type):
    pass

class Two(type):
    pass

class First(metaclass=One):
    pass

class Second(metaclass=Two):
    pass

def work():
    try:
        class Both(First, Second):
            pass
    except TypeError:
        return 0
    touched()
"""
CALL = """
class Single(type):
    def __call__(cls, *args):
        if args:
            return super().__call__(*args)
        return None

class Card(metaclass=Single):
    def __init__(self, size):
        self.size = size

    def __call__(self):
        return touched()

def work():
    if Card() is not None:
        touched()
    if Card(3).size != 3:
        touched()
"""
LOOKUP = """
class Kind(type):
    default = 7
    shared = 1

    @property
    def label(cls):
        return cls.title.upper()

    def describe(cls):
        return cls.title

class Card(metaclass=Kind):
    title = "a"
    label = "own"
    shared = 2

def work():
    if Card.label != "A" or Card.shared != 2 or Card.default != 7 or Card.describe() != "a":
        touched()
    if Card().label != "own" or hasattr(Card(), "default") or hasattr(Card(), "describe"):
        touched()
"""
SETTER = """
class Kind(type):
    @property
    def size(cls):
        return cls._size

    @size.setter
    def size(cls, value):
        cls._size = value + 1

    @property
    def fixed(cls):
        return 1

class Card(metaclass=Kind):
    _size = 0

def work():
    class Own(Card):
        pass
    Own.size = 4
    if Own.size != 5 or "size" in Own.__name__:
        touched()
    try:
        Own.fixed = 2
    except AttributeError:
        return 1
    touched()
"""
OTHER = """
class Kind(type):
    def __new__(mcs, name, bases, space):
        if space.get("plain"):
            return space["value"]
        return super().__new__(mcs, name, bases, space)

    def __init__(cls, name, bases, space):
        cls.ready = True

class Number(metaclass=Kind):
    plain = True
    value = 5

class Card(metaclass=Kind):
    pass

def work():
    if Number != 5 or not Card.ready:
        touched()
"""
ABSTRACT = """
from abc import ABCMeta, abstractmethod

class Kind(ABCMeta):
    def __new__(mcs, name, bases, space):
        return super().__new__(mcs, name, bases, space)

class Shape(metaclass=Kind):
    @abstractmethod
    def area(self):
        pass

class Square(Shape):
    def area(self):
        return 4

def work():
    Square().area()
    try:
        Shape()
    except TypeError:
        return 1
    touched()
"""
CELL = """
class Kind(type):
    def __new__(mcs, name, bases, space):
        rest = {k: v for k, v in space.items() if k != "drop"}
        return super().__new__(mcs, name, bases, rest)

class Base(metaclass=Kind):
    def area(self):
        return 1

class Card(Base):
    drop = 1

    def area(self):
        return super().area() + 1

def work():
    if Card().area() != 2 or hasattr(Card, "drop"):
        touched()
"""
KEYWORDS = """
class Kind(type):
    def __new__(mcs, name, bases, space, size=0):
        made = super().__new__(mcs, name, bases, space)
        made.size = size
        return made

    def __init__(cls, name, bases, space, size=0):
        super().__init__(name, bases, space)

class Card(metaclass=Kind, size=3):
    pass

def work():
    if Card.size != 3:
        touched()
"""
FORMS = """
class Kind(type):
    def __new__(mcs, name, bases, space):
        return type.__new__(mcs, name, bases, space)

    def __call__(cls):
        return type.__call__(cls)

    def __init__(cls, name, bases, space):
        super(Kind, cls).__init__(name, bases, space)

class Card(metaclass=Kind):
    size = 1

def work():
    return Card().size
"""
TABLE = """
class Kind(type):
    def __new__(mcs, name, bases, space):
        space["handlers"] = {k[3:]: v for k, v in space.items() if k.startswith("on_")}
        return super().__new__(mcs, name, bases, space)

class Bus(metaclass=Kind):
    def on_start(self):
        return 1

    def on_stop(self):
        return touched()

    def send(self, name):
        return self.handlers[name](self)

def work():
    return Bus().send("start")
"""
NOTED = """
class Kind(type):
    def __new__(mcs, name, bases, space):
        rest = {}
        for key, value in space.items():
            rest[key] = value
        return super().__new__(mcs, name, bases, rest)

class Card(metaclass=Kind):
    size: int = 1

def work():
    return Card.size
"""

NEW = "    def __new__(mcs, name, bases, space):\n"
MADE = "super().__new__(mcs, name, bases, space)"
CASES = {
    "registry": (
        REGISTRY,
        ('SHAPES["Square"]', 'SHAPES["Odd"]', "disagrees"),
        ('SHAPES["Square"]().area()', "[c().area() for c in SHAPES.values()]", "disagrees"),
        ("SHAPES[name] = made", "SHAPES[name] = touched()", "disagrees"),
        ("sides = 4", "sides = CHANGE", "disagrees"),
        ("sides = 4", "sides: CHANGE = 4", "disagrees"),
        ("        return touched()", "        return 2\n    tone = CHANGE", "disagrees"),
    ),
    "copy-of-the-namespace": (
        COPY,
        ("Card.seen is not True", "Card.seen", "disagrees"),
        ('hasattr(Card, "late")', 'not hasattr(Card, "late")', "disagrees"),
        ('hasattr(Card, "extra")', 'hasattr(Card, "added")', "disagrees"),
        ('space.pop("extra")', 'space.get("extra")', "disagrees"),
    ),
    "order-of-the-steps": (
        STEPS,
        ('"slot one", "slot two", 5', '5, "slot one", "slot two"', "disagrees"),
        ('5, "after", "init"', '"after", 5, "init"', "disagrees"),
        ("LOG.append(size)", "touched()", "disagrees"),
        ('LOG.append("slot " + name)', "touched()", "disagrees"),
        ('LOG.append("slot " + name)', "raise ValueError(name)", "__set_name__ fails"),
    ),
    "names-of-the-namespace": (
        NAMES,
        ('"_Card__hidden"', '"__hidden"', "disagrees"),
        (', "__classcell__"]', "]", "disagrees"),
        ("super().__repr__()", "1", "disagrees"),
        ('"__doc__", "size"', '"size", "__doc__"', "disagrees"),
    ),
    "most-derived-metaclass": (
        WINNER,
        ("class Loud(Plain)", "class Loud(type)", "uncaught exception builtins.TypeError"),
        ("type(Both) is not Loud", "type(Both) is Loud", "disagrees"),
        ("or isinstance(First, Loud)", "or isinstance(First, Plain)", "disagrees"),
        ("class Both(First, Second)", "class Both(First)", "disagrees"),
        ("    tone =", "    __prepare__ =", "metaclass with __prepare__"),
    ),
    "conflict": (
        CONFLICT,
        ("class Two(type)", "class Two(One)", "disagrees"),
        ("except TypeError", "except ValueError", "uncaught exception builtins.TypeError"),
        ("First, Second):", "First):", "disagrees"),
    ),
    "call-of-the-class": (
        CALL,
        ("        return None", "        return super().__call__(1)", "disagrees"),
        ("return super().__call__(*args)", "return touched()", "disagrees"),
        ("self.size = size", "self.size = touched()", "disagrees"),
        ("return super().__call__(*args)", "return cls.__call__(None)", "disagrees"),
    ),
    "order-of-the-lookup": (
        LOOKUP,
        ("    @property\n", "", "disagrees"),
        ("Card.shared != 2", "Card.shared != 1", "disagrees"),
        ('hasattr(Card(), "default")', 'hasattr(Card, "default")', "disagrees"),
        ("return cls.title.upper()", "return touched()", "disagrees"),
        ("    default = 7", "    __getattr__ = None", "metaclass with __getattr__"),
    ),
    "assignment": (
        SETTER,
        ("Own.size != 5", "Own.size != 4", "disagrees"),
        ("value + 1", "touched()", "disagrees"),
        ("Own.fixed = 2", "Own.other = 2", "disagrees"),
    ),
    "another-result": (
        OTHER,
        ("cls.ready = True", "cls.ready = touched()", "disagrees"),
        ("Number != 5", "Number == 5", "disagrees"),
        ('return space["value"]', "return type(name, bases, space)", "type()"),
        ("    value = 5", "    value = int", "undecided object"),
        ('return space["value"]', "return mcs", "another class"),
        ('return space["value"]', "return Card", "NameError"),
    ),
    "abstract-members": (
        ABSTRACT,
        ("    @abstractmethod\n", "", "disagrees"),
        ("super().__new__(", "type.__new__(", "passes over"),
        (
            "    def area(self):\n        return 4",
            "    size = 4",
            "uncaught exception builtins.TypeError",
        ),
        ("return super()", "touched(); return super()", "disagrees"),
    ),
    "class-cell": (
        CELL,
        ('k != "drop"', 'k[:2] != "__"', "another __module__"),
        ("Card().area() != 2", "Card().area() == 2", "disagrees"),
        ('k != "drop"', 'k != "__qualname__"', "another __qualname__"),
        ('k != "drop"', 'k != "area"', "uncaught exception"),
        ('k != "drop"', 'k != "__classcell__"', "cell of the class"),
    ),
    "keywords": (
        KEYWORDS,
        ("bases, space)\n        made.", "bases, space, size=1)\n        made.", "TypeError"),
        ("Card.size != 3", "Card.size == 3", "disagrees"),
        ("size=0):\n        super()", "size=0):\n        touched()\n        super()", "disagrees"),
        ("    def __init__(cls, name, bases, space, size=0)", "    def __init__(cls, *a)", "Type"),
    ),
    "explicit-forms": (
        FORMS,
        ("return type.__call__(cls)", "return touched()", "disagrees"),
        ("type.__new__(mcs, name,", 'type.__new__(mcs, "X",', "changes the name"),
        ("name, bases, space)\n\n    def __call__", "name, (), {})\n\n    def __call__", "cell|__"),
        ("type.__new__(mcs, name, bases", "type.__new__(type, name, bases", "no class statement"),
        ("type.__new__(mcs, name, bases", "type.__new__(mcs, name, (object,)", "changes the base"),
        ("return Card().size", 'return Kind("X", (), {})', "explicit call"),
        ("return Card().size", 'return type("X", (Card,), {})', "class created by type()"),
        ("return Card().size", 'return Kind.__new__(Kind, "X", (), {})', "no class statement"),
    ),
    "table-of-handlers": (
        TABLE,
        ('send("start")', 'send("stop")', "disagrees"),
        ("self.handlers[name](self)", "[h(self) for h in self.handlers.values()]", "disagrees"),
        ("return 1", "return CHANGE", "disagrees"),
    ),
    "annotations": (
        NOTED,
        ("rest = {}", 'rest = {}; space["__annotations__"]', "annotations of a namespace"),
        ("rest = {}", 'rest = {}; space.get("__annotations__")', "annotations of a namespace"),
        ("rest = {}", 'rest = {}; space.pop("__annotations__")', "annotations of a namespace"),
        ("rest = {}", 'rest = {}; "__annotations__" in space', "annotations of a namespace"),
        ("rest[key] = value", 'rest[key] = value\n        rest["__annotations__"] = {}', "annota"),
        ("space.items():\n", 'space.items():\n            if key[:3] == "__a": continue\n', "anno"),
        ("size: int", "size: CHANGE", "disagrees"),
    ),
}


def edited(name, old, new):
    lib = CASES[name][0]
    assert lib.count(old) >= 1, old
    return lib.replace(old, new, 1)


@pytest.mark.parametrize("name", CASES)
def test_program_without_a_touch_is_accepted(name):
    assert answer(CASES[name][0]) is None


@pytest.mark.parametrize(
    ("name", "old", "new", "why"),
    [
        pytest.param(name, *edit, id=f"{name}-{k}")
        for name, (_, *edits) in CASES.items()
        for k, edit in enumerate(edits)
    ],
)
def test_edited_program_is_refused(name, old, new, why):
    found = answer(edited(name, old, new))
    assert found is not None, "accepted"
    assert any(part in found for part in why.split("|")), found


SIBLING = """
KNOWN = {}

class Kind(type):
    def __init__(cls, name, bases, space):
        super().__init__(name, bases, space)
        KNOWN[name] = cls

    def count(self):
        self.total = 1

class Card(metaclass=Kind):
    total = 0

    def area(self):
        return 1

def work():
    if "Extra" in KNOWN or Card.total:
        touched()
"""
OTHERS = {
    "registers": "    class Extra(lib.Card):\n        pass\n",
    "stores-on-the-class": "    lib.Card.count()\n",
    "stores-out-of-sight": "    getattr(lib.Card, name)()\n",
}


@pytest.mark.parametrize("name", OTHERS)
def test_state_that_another_test_leaves_in_the_metaclass_counts(name):
    fixture = "import pytest\n\n@pytest.fixture\ndef name():\n    return input()\n\n"
    given = "name" if "name)" in OTHERS[name] else ""
    before = f"def test_before({given}):\n"
    assert answer(SIBLING, fixture + WORK + before + "    lib.Card().area()\n") is None
    found = answer(SIBLING, fixture + WORK + before + OTHERS[name])
    assert found is not None and "test_before" in found


REFUSED = {
    "a function": ("def Kind(name, bases, space):\n    return 1\n", "no class"),
    "an object": ("class Maker:\n    pass\nKind = Maker()\n", "no class"),
    "enumeration": ("import enum\nclass Kind(enum.EnumMeta):\n    pass\n", "outside base"),
    "built": (
        "class Top(type):\n    pass\nclass Kind(type, metaclass=Top):\n    pass\n",
        "another",
    ),
    "abstract": ("import abc\nclass Kind(type, metaclass=abc.ABCMeta):\n    pass\n", "another"),
}
SPECIAL = """__prepare__ __getattribute__ __getattr__ __setattr__ __delattr__ __instancecheck__
    __subclasscheck__ __eq__ __ne__ __hash__ __bool__ __len__ __iter__ __next__ __contains__
    __getitem__ __dir__ mro __subclasses__ __lt__ __or__ __enter__ __get__ __set_name__ __del__"""


@pytest.mark.parametrize("name", REFUSED)
def test_unsupported_metaclass_is_refused(name):
    text, why = REFUSED[name]
    tail = "class Card(metaclass=Kind):\n    size = 1\n\ndef work():\n    return 1\n"
    assert answer("class Kind(type):\n    pass\n" + tail) is None
    assert why in answer(f"{text}\n{tail}")


@pytest.mark.parametrize("name", SPECIAL.split())
@pytest.mark.parametrize("above", [False, True])
def test_special_method_of_a_metaclass_is_refused(name, above):
    lib = "class Top(type):\n    {0} = 1\n\nclass Kind({2}):\n    {1} = 1\n\n"
    lib += "class Card(metaclass=Kind):\n    size = 1\n\ndef work():\n    return 1\n"
    assert answer(lib.format("one", "two", "Top")) is None
    names = (name, "two", "Top") if above else ("one", name, "type")
    assert f"metaclass with {name}" in answer(lib.format(*names))


BASES = {
    "protocol": ("from typing import Protocol\n", "Protocol", "metaclass conflict"),
    "subscripted": (
        "from typing import Generic, TypeVar\nT = TypeVar('T')\n",
        "Generic[T]",
        "subscripted",
    ),
    "generic": ("from typing import Generic\n", "Generic", "plain Generic"),
    "error": ("", "ValueError", "outside base class"),
    "distribution": ("from shop import Thing\n", "Thing", "undecided one"),
    "enumeration": ("from enum import Enum\n", "Enum", "metaclass conflict"),
    "dictionary": ("", "dict", "outside base class"),
    "abstract": ("from abc import ABC\n", "ABC", "metaclass conflict"),
}


@pytest.mark.parametrize("name", BASES)
def test_outside_base_beside_a_metaclass_is_refused(name):
    lib = "{}\nclass Kind(type):\n    pass\n\nclass Card({}, metaclass=Kind):\n    size = 1\n\n"
    lib += "def work():\n    return 1\n"
    start, base, why = BASES[name]
    assert answer(lib.format("", "object")) is None
    generic = "from typing import Generic, TypeVar\nT = TypeVar('T')\n"
    assert answer(lib.format(generic + "class Box(Generic[T]):\n    pass\n", "Box")) is None
    assert why in answer(lib.format(start, base))


UNFINISHED = """
class Kind(type):
    def __init__(cls, name, bases, space):
        super().__init__(name, bases, space)
        cls.parts = len(bases)

class Card(metaclass=Kind):
    pass

def work():
    return Card.parts, Card.__mro__
"""


@pytest.mark.parametrize("name", ["__mro__", "__bases__", "__abstractmethods__"])
def test_unfinished_class_keeps_its_order_closed(name):
    assert answer(UNFINISHED) is None
    assert "base: undecided: reads" in answer(UNFINISHED.replace("len(bases)", f"cls.{name}"))
    assert answer(UNFINISHED.replace("len(bases)", f"1\n        cls.{name} = ()")) is not None


GUARDED = """
class Kind(type):
    def __new__(mcs, name, bases, space, **options):
        return super().__new__(mcs, name, bases, space)

    def __init__(cls, name, bases, space, **options):
        super().__init__(name, bases, space, **options)

def same(cls):
    return cls

try:
    @same
    class Card(metaclass=Kind, size=1):
        tone = 1
except TypeError:
    touched()

def work():
    return Card.tone
"""


def test_complete_class_statement_cannot_fail():
    assert answer(GUARDED) is None
    for old, new in (
        ("bases, space)\n\n    def", "bases, space, **options)\n\n    def"),
        ("tone = 1", "tone = 1\n        __slots__ = ('size',)"),
        ("(cls):\n    return cls", "(cls):\n    raise TypeError"),
        ("Card(metaclass=Kind", "Card(int, metaclass=Kind"),
    ):
        assert GUARDED.count(old) == 1
        assert answer(GUARDED.replace(old, new)) is not None


JOINED = """
import abc

class One(type):
    pass

class Two(abc.ABCMeta):
    pass

class Both(One, Two):
    pass

class Left(metaclass=One):
    pass

class Right(metaclass=Two):
    pass

try:
    class Mixed(Left, Right, abc.ABC, metaclass=Both):
        pass
    failed = False
except TypeError:
    failed = True

def work():
    if failed:
        touched()
"""


def test_common_metaclass_is_no_conflict():
    assert answer(JOINED) is None
    assert answer(JOINED.replace(", metaclass=Both)", ")")) is not None
    assert answer(JOINED.replace("class Both(One, Two)", "class Both(One)")) is not None


ONE_WAY = """
class Slot:
    def __set__(self, owner, value):
        LOG.append(value)

LOG = []

class Kind(type):
    size = Slot()

class Card(metaclass=Kind):
    size = 3

class Item:
    size = Slot()

    def __init__(self):
        self.__dict__["size"] = 5

def work():
    if Card.size != 3 or Item().size != 5:
        touched()
    Card.size = 4
    if Card.size != 3 or LOG != [4]:
        touched()
"""


def test_descriptor_without_get_takes_writes_only():
    """Reads go past it to the class, or to the table of the instance."""
    assert answer(ONE_WAY) is None
    for old, new in (
        ("Card.size != 3 or Item", "Card.size == 3 or Item"),
        ("Item().size != 5", "Item().size == 5"),
        ("LOG != [4]", "LOG == [4]"),
        ("LOG = []\n", "LOG = []\nSlot.__get__ = lambda self, obj, kind=None: 0\n"),
    ):
        assert ONE_WAY.count(old) == 1
        assert "disagrees" in answer(ONE_WAY.replace(old, new))


HIDDEN = {
    "read": "Card.__abstractmethods__",
    "read-by-an-instance": "hasattr(Full(), '__abstractmethods__')",
    "read-with-a-default": "getattr(Card, '__abstractmethods__', None)",
    "found-in-the-table": "'__abstractmethods__' in vars(Card)",
    "taken-from-the-table": "Card.__dict__.get('__abstractmethods__')",
    "other-state": "hasattr(Card, '_abc_impl')",
    "write": "Card.__abstractmethods__ = frozenset()",
    "delete": "del Card.__abstractmethods__",
    "write-by-name": "setattr(Card, '__abstractmethods__', frozenset())",
    "count-again": "abc.update_abstractmethods(Card)",
    "new-class": "types.new_class('Late', (Card,))",
    "data-class": "dataclasses.make_dataclass('Late', [], bases=(Card,))",
}
ABSTRACT_STATE = """
import abc
import dataclasses
import types

class Kind(abc.ABCMeta):
    pass

class Card(metaclass=Kind):
    @abc.abstractmethod
    def area(self):
        pass

class Full(Card):
    def area(self):
        return 1

def work():
    {}
"""


@pytest.mark.parametrize("name", HIDDEN)
def test_abstract_members_stay_closed(name):
    assert answer(ABSTRACT_STATE.format("'area' in vars(Card)")) is None
    assert "undecided" in answer(ABSTRACT_STATE.format(HIDDEN[name]))


COUNTED = """
import abc
from dataclasses import dataclass

class Kind(abc.ABCMeta):
    pass

class Card(metaclass=Kind):
    @abc.abstractmethod
    def __eq__(self, other):
        pass

@dataclass
class Item(Card):
    size: int = 1

    def __eq__(self, other):
        return True

def work():
    return Item().size
"""


def test_data_class_may_not_change_the_abstract_members():
    """From 3.10 on the decorator counts them again. Before, its own `__eq__` came too late."""
    assert answer(COUNTED) is None
    own = "\n    def __eq__(self, other):\n        return True\n"
    assert "counts its abstract members" in answer(COUNTED.replace(own, ""))
    assert "created twice" in answer(COUNTED.replace("@dataclass", "@dataclass(slots=True)"))


def test_member_of_object_called_with_a_class_is_refused():
    call = 'SHAPES["Square"]().area()'
    assert answer(REGISTRY.replace(call, "Square.sides")) is None
    for name in ("__getattribute__(Square, 'sides')", "__repr__(Square)", "__eq__(Square, 1)"):
        assert "of a class" in answer(REGISTRY.replace(call, "object." + name))


SHARED = """
import six

SEEN = []

class Kind(type):
    def __init__(cls, name, bases, space):
        SEEN.append(name)

class Card(six.with_metaclass(Kind, object)):
    size = 1

def work():
    return Card
"""


def test_outside_code_that_applies_a_metaclass_runs_it():
    assert answer(SHARED) is None
    assert "may enter" in answer(SHARED.replace("SEEN.append(name)", "touched()"))
    assert "disagrees" in answer(SHARED.replace("return Card", "SEEN and touched()"))
    assert "disagrees" in answer(SHARED.replace("size = 1", "size = CHANGE"))


REPORTED = """
import shop

class Kind(type):
    def report(cls):
        return 1

    def __call__(cls):
        return 2

class Card(metaclass=Kind):
    size = 1

def work():
    shop.show(Card)
"""


def test_outside_code_can_use_the_metaclass_of_a_class():
    assert answer(REPORTED) is None
    for old in ("return 1", "return 2"):
        assert "may enter" in answer(REPORTED.replace(old, "return touched()"))


def test_changed_class_statement_may_not_run_a_metaclass():
    """A class that only one revision has registers itself, so its import has an effect."""
    base, head = sources(REGISTRY)
    extra = "\nclass Late(Shape):\n    pass\n"
    assert isinstance(derived(base, head), dict)
    found = derived(base, head | {"lib.py": head["lib.py"] + extra})
    assert isinstance(found, str) and found.startswith("head: disagrees: ")
    quiet = "class Kind(type):\n    size = 1\n\nclass Card(metaclass=Kind):\n    pass\n"
    base, head = sources(quiet + "\ndef work():\n    return Card.size\n")
    found = derived(base, head | {"lib.py": head["lib.py"] + "\nclass Late(Card):\n    pass\n"})
    assert isinstance(found, dict)


def test_changed_docstring_is_undecided_for_the_metaclass():
    lib = REGISTRY.replace("    sides = 0", "    'Has CHANGE sides.'\n    sides = 0")
    assert answer(lib) is None
    test = 'space.get("__doc__") == "Has 1 sides." and touched()'
    read = lib.replace("SHAPES[name] = made", f"SHAPES[name] = made\n        {test}")
    assert "disagrees" in answer(read)
    base, head = sources(REGISTRY.replace("    sides = 0", "    'Has sides.'\n    sides = 0"))
    found = derived(base, head | {"lib.py": head["lib.py"].replace("    'Has sides.'\n", "")})
    assert "lost its docstring" in found


LOOKS = """
import inspect

class Kind(type):
    def __new__(mcs, name, bases, space):
        {}
        return super().__new__(mcs, name, bases, space)

class Card(metaclass=Kind):
    def area(self, size={}):
        return {}

def work():
    return 1
"""


def test_metaclass_that_looks_into_a_changed_method_is_refused():
    assert answer(LOOKS.format("space['area']", 1, "CHANGE")) is None
    assert answer(LOOKS.format("space['area'](1)", 1, 2)) is None
    for look in ("space['area'](1)", "space['area'].__code__", "inspect.getsource(space['area'])"):
        assert answer(LOOKS.format(look, 1, "CHANGE")) is not None, look
    for look in ("space['area'].__defaults__", "inspect.signature(space['area'])"):
        assert answer(LOOKS.format(look, "CHANGE", 2)) is not None, look


TESTED = """import lib

class TestCard(metaclass=lib.Kind):
    def test_it(self):
        lib.work()
"""


def test_runner_calls_a_test_class_through_its_metaclass():
    lib = "class Kind(type):\n    {} = 1\n\ndef work():\n    return 1\n"
    name = "test_lib.py::TestCard.test_it"
    assert isinstance(derived(*sources(lib.format("size"), TESTED), name), dict)
    for asked in ("__call__", "setup_class", "pytestmark"):
        assert asked in derived(*sources(lib.format(asked), TESTED), name)


# The record ---------------------------------------------------------------------------------------


def by_hand():
    """Both revisions of the registry with the record that a producer would write."""
    base, head = sources(REGISTRY)
    symbols = ["lib.py::Kind.__new__", "lib.py::Square.area", "lib.py::work", TEST]
    record = {
        "version": "operation-reach-v1",
        "claim": "avoid",
        "test": TEST,
        "tier": "closed",
        "assumptions": [],
    }
    from scripts.avoid_check import digest

    for side, files in (("base", base), ("head", head)):
        record[side] = {
            "source": digest(files),
            "rows": 1,
            "scripts": 1,
            "entered": symbols,
            "loaded": ["lib.py", "test_lib.py"],
            "inert": [],
            "exposed": [],
        }
    return base, head, record


def test_record_by_hand_is_compared():
    base, head, record = by_hand()
    assert check(base, head, record) is None
    short = dict(record, head=dict(record["head"], entered=record["head"]["entered"][1:]))
    assert check(base, head, short) == "disagrees: head: the test enters lib.py::Kind.__new__"
    wrong = dict(record, base=dict(record["base"], loaded=["lib.py"]))
    assert check(base, head, wrong).startswith("disagrees: base: initialized modules differ")
    assert check(base, head, dict(record, tier="open")).startswith("malformed: ")


# Answers of the language --------------------------------------------------------------------------

HELP = """
import abc
import collections.abc
import enum
import functools
from dataclasses import dataclass

def fails(run, *errors):
    try:
        run()
    except errors:
        return True
    return False

class Slot:
    def __set__(self, obj, value):
        pass

class Drop:
    def __delete__(self, obj):
        pass
"""
# Programs with a condition that is true in Python. The machine has to follow it, or to stop.
ANSWERS = {
    "set-only": (
        """
class Card:
    size = Slot()
    def __init__(self):
        self.__dict__['size'] = 3
""",
        "Card().size == 3",
    ),
    "set-only-late": (
        """
class Card:
    pass

def late():
    c = Card()
    c.size = 3
    Card.size = Slot()
    return c.size
""",
        "late() == 3",
    ),
    "delete-only-read": (
        """
class Card:
    size = Drop()
    def __init__(self):
        self.__dict__['size'] = 3
""",
        "Card().size == 3",
    ),
    "delete-only-write": (
        """
class Card:
    size = Drop()
""",
        "fails(lambda: setattr(Card(), 'size', 1), AttributeError)",
    ),
    "delete-only-write-class": (
        """
class Kind(type):
    size = Drop()

class Card(metaclass=Kind):
    size = 1
""",
        "fails(lambda: setattr(Card, 'size', 1), AttributeError)",
    ),
    "set-only-delete": (
        """
class Card:
    size = Slot()
    def __init__(self):
        self.__dict__['size'] = 3
""",
        "fails(lambda: delattr(Card(), 'size'), AttributeError)",
    ),
    "function-metaclass": (
        """
def make(name, bases, space):
    return 5

class Card(metaclass=make):
    pass
""",
        "Card == 5",
    ),
    "abc-keyword": (
        """
class Card(metaclass=abc.ABCMeta):
    @abc.abstractmethod
    def area(self):
        pass
""",
        "fails(Card, TypeError)",
    ),
    "abc-keyword-sub": (
        """
class Top(metaclass=abc.ABCMeta):
    @abc.abstractmethod
    def area(self):
        pass

class Card(Top):
    pass
""",
        "fails(Card, TypeError)",
    ),
    "abc-outside-members": (
        """
class Card(collections.abc.Sized):
    pass
""",
        "fails(Card, TypeError)",
    ),
    "abc-outside-implemented": (
        """
class Card(collections.abc.Sized):
    def __len__(self):
        return 2
""",
        "not fails(Card, TypeError)",
    ),
    "abc-keyword-type": (
        """
class Card(metaclass=abc.ABCMeta):
    pass
""",
        "type(Card) is abc.ABCMeta",
    ),
    "abc-type": (
        """
class Card(abc.ABC):
    pass
""",
        "type(Card) is abc.ABCMeta",
    ),
    "abc-class": (
        """
class Card(abc.ABC):
    pass
""",
        "Card.__class__ is abc.ABCMeta",
    ),
    "abc-isinstance": (
        """
class Card(abc.ABC):
    pass
""",
        "isinstance(Card, abc.ABCMeta) and isinstance(Card, type)",
    ),
    "enum-type": (
        """
class Card(enum.Enum):
    A = 1
""",
        "type(Card) is enum.EnumMeta",
    ),
    "enum-class": (
        """
class Card(enum.Enum):
    A = 1
""",
        "Card.__class__ is enum.EnumMeta",
    ),
    "enum-isinstance": (
        """
class Card(enum.Enum):
    A = 1
""",
        "isinstance(Card, enum.EnumMeta)",
    ),
    "local-class-name": (
        """
def make():
    class Card:
        pass
    return Card
""",
        "make().__qualname__ == 'make.<locals>.Card'",
    ),
    "nested-class-name": (
        """
class Top:
    class Card:
        pass
""",
        "Top.Card.__qualname__ == 'Top.Card'",
    ),
    "local-function-name": (
        """
def make():
    def run():
        pass
    return run
""",
        "make().__qualname__ == 'make.<locals>.run'",
    ),
    "method-name": (
        """
class Card:
    def run(self):
        pass
""",
        "Card.run.__qualname__ == 'Card.run' and Card().run.__qualname__ == 'Card.run'",
    ),
    "global-class-name": (
        """
def make():
    global Card
    class Card:
        pass

make()
""",
        "Card.__qualname__ == 'Card'",
    ),
    "object-getattribute": (
        """
class Card:
    size = 1
""",
        "fails(lambda: object.__getattribute__(Card, 'size'), AttributeError)",
    ),
    "object-setattr": (
        """
class Card:
    size = 1
""",
        "fails(lambda: object.__setattr__(Card, 'size', 2), TypeError)",
    ),
    "vars-write": (
        """
class Card:
    size = 1

def write():
    Card.__dict__['size'] = 4
""",
        "fails(write, TypeError) and Card.size == 1",
    ),
    "vars-delete": (
        """
class Card:
    size = 1

def write():
    del Card.__dict__['size']
""",
        "fails(write, TypeError)",
    ),
    "vars-update": (
        """
class Card:
    size = 1
""",
        "fails(lambda: vars(Card).update(size=2), AttributeError)",
    ),
    "vars-type": (
        """
class Card:
    size = 1
""",
        "not isinstance(vars(Card), dict)",
    ),
    "vars-hidden": (
        """
class Card:
    size = 1
""",
        "'__dict__' in vars(Card)",
    ),
    "vars-write-instance": (
        """
class Card:
    size = 1

def write():
    c = Card()
    c.__dict__['size'] = 4
    return c.size
""",
        "write() == 4",
    ),
    "default-from-base": (
        """
class Top:
    size = 3

@dataclass
class Card(Top):
    size: int
""",
        "Card().size == 3",
    ),
    "default-from-metaclass": (
        """
class Kind(type):
    size = 3

@dataclass
class Card(metaclass=Kind):
    size: int
""",
        "Card().size == 3",
    ),
    "default-over-metaclass": (
        """
class Kind(type):
    @property
    def size(cls):
        return 3

@dataclass
class Card(metaclass=Kind):
    size: int = 1
""",
        "Card().size == 3",
    ),
    "default-of-its-own": (
        """
@dataclass
class Card:
    size: int = 1
    name: str = 'a'
""",
        "Card().size == 1",
    ),
    "no-default": (
        """
@dataclass
class Card:
    size: int
""",
        "fails(Card, TypeError) and Card(2).size == 2",
    ),
    "data-class-open": (
        """
@dataclass
class Card(abc.ABC):
    size: int = 1
    @abc.abstractmethod
    def area(self):
        pass
""",
        "fails(Card, TypeError)",
    ),
    "mixin-not-counted": (
        """
class Mixin:
    @abc.abstractmethod
    def area(self):
        pass

class Card(Mixin, abc.ABC):
    pass
""",
        "not fails(Card, TypeError)",
    ),
    "hidden-by-metaclass": (
        """
class Kind(abc.ABCMeta):
    @property
    def area(cls):
        return 1

class Top(metaclass=Kind):
    @abc.abstractmethod
    def area(self):
        pass

class Card(Top):
    pass
""",
        "not fails(Card, TypeError)",
    ),
    "object-new": (
        """
class Card(abc.ABC):
    @abc.abstractmethod
    def area(self):
        pass
""",
        "fails(lambda: object.__new__(Card), TypeError)",
    ),
    "super-new": (
        """
class Card(abc.ABC):
    def __new__(cls):
        return super().__new__(cls)

    @abc.abstractmethod
    def area(self):
        pass
""",
        "fails(Card, TypeError)",
    ),
    "super-new-meta": (
        """
class Kind(abc.ABCMeta):
    pass

class Card(metaclass=Kind):
    def __new__(cls):
        return super().__new__(cls)

    @abc.abstractmethod
    def area(self):
        pass
""",
        "fails(Card, TypeError)",
    ),
    "open-with-builtin": (
        """
class Card(dict, abc.ABC):
    @abc.abstractmethod
    def area(self):
        pass
""",
        "not fails(Card, TypeError)",
    ),
    "cached-property-flag": (
        """
class Card(abc.ABC):
    @functools.cached_property
    @abc.abstractmethod
    def area(self):
        return 1
""",
        "not fails(Card, TypeError)",
    ),
    "open-during-hook": (
        """
LOG = []

class Top(abc.ABC):
    def __init_subclass__(cls):
        LOG.append(fails(cls, TypeError))

class Card(Top):
    @abc.abstractmethod
    def area(self):
        pass
""",
        "LOG == [False]",
    ),
    "property-open": (
        """
class Card(abc.ABC):
    @property
    @abc.abstractmethod
    def area(self):
        return 1
""",
        "fails(Card, TypeError)",
    ),
    "implemented": (
        """
class Top(abc.ABC):
    @abc.abstractmethod
    def area(self):
        pass

class Card(Top):
    def area(self):
        return 1
""",
        "not fails(Card, TypeError)",
    ),
    "slots-above-a-table": (
        """
class Bad(Exception):
    __slots__ = ()
""",
        "not fails(lambda: setattr(Bad(), 'size', 1), AttributeError)",
    ),
    "slot-behind-a-value": (
        """
class Top:
    __slots__ = ("size",)

class Card(Top):
    __slots__ = ()
    size = 1
""",
        "fails(lambda: setattr(Card(), 'size', 1), AttributeError)",
    ),
    "private-slot": (
        """
class Card:
    __slots__ = ("__size",)

    def store(self):
        self.__size = 2
        return self.__size
""",
        "Card().store() == 2 and fails(lambda: setattr(Card(), 'size', 1), AttributeError)",
    ),
    "object-setattr-and-setter": (
        """
class Card:
    @property
    def size(self):
        return self.kept

    @size.setter
    def size(self, value):
        self.kept = value + 1

def store():
    card = Card()
    object.__setattr__(card, "size", 3)
    return card.size
""",
        "store() == 4",
    ),
    "object-setattr-and-frozen": (
        """
@dataclass(frozen=True)
class Card:
    size: int = 1

    def __post_init__(self):
        object.__setattr__(self, "size", self.size + 1)
""",
        "Card(3).size == 4",
    ),
    "frozen-field-below": (
        """
@dataclass(frozen=True)
class Top:
    size: int = 1

class Card(Top):
    pass
""",
        "fails(lambda: setattr(Card(), 'size', 2), AttributeError)"
        " and not fails(lambda: setattr(Card(), 'tone', 2), AttributeError)",
    ),
    "frozen-field-deleted-below": (
        """
@dataclass(frozen=True)
class Top:
    size: int = 1

class Card(Top):
    pass
""",
        "fails(lambda: delattr(Card(), 'size'), AttributeError)",
    ),
    "generated-init-and-hook": (
        """
LOG = []

class Top:
    def __setattr__(self, name, value):
        LOG.append(name)
        object.__setattr__(self, name, value)

@dataclass
class Card(Top):
    size: int = 1
""",
        "Card().size == 1 and LOG == ['size']",
    ),
    "member-assigned": (
        """
class Card(enum.Enum):
    A = 1
""",
        "fails(lambda: setattr(Card, 'A', 2), AttributeError) and Card.A.value == 1",
    ),
    "member-deleted": (
        """
class Card(enum.Enum):
    A = 1
""",
        "fails(lambda: delattr(Card, 'A'), AttributeError)",
    ),
}
OPEN_ANSWERS = """function-metaclass object-getattribute object-setattr object-new vars-hidden
    default-from-base default-from-metaclass default-over-metaclass hidden-by-metaclass
    open-with-builtin""".split()


@pytest.mark.parametrize("name", ANSWERS)
def test_machine_gives_the_answer_of_the_language(name):
    lib, fact = ANSWERS[name]
    work = "\ndef work():\n    if {}:\n        touched()\n"
    assert answer(HELP + lib + work.format(fact)) is not None
    other = answer(HELP + lib + work.format(f"not ({fact})"))
    assert (other is None) is (name not in OPEN_ANSWERS), other


# Patches ------------------------------------------------------------------------------------------

PATCHED = """
import dataclasses
import enum
from typing import NamedTuple

class Drop:
    def __delete__(self, obj):
        pass

class Kind(type):
    @property
    def fixed(cls):
        return 1

class Empty:
    __slots__ = ()
    size = 1

class Built(metaclass=Kind):
    __slots__ = ("name",)
    size = 1

class Color(enum.Enum):
    RED = 1
    ALSO = 1

@dataclasses.dataclass(frozen=True)
class Frozen:
    size: int = 1

class Below(Frozen):
    tone = 1

class Pair(NamedTuple):
    size: int = 1

class Card:
    drop = Drop()
    tone = 1

    def __init__(self):
        self.size = 1

    @property
    def fixed(self):
        return 1
"""
TOOLS = {
    "mock": "with mock.patch.object({}, 3):\n            pass",
    "monkeypatch": "monkeypatch.setattr({}, 3)",
    "context": "with monkeypatch.context() as patch:\n            patch.setattr({}, 3)",
    "plain": "setattr({}, 3)",
}
USE = """import lib
from unittest import mock

def test_it(monkeypatch):
    failed = False
    try:
        {}
    except AttributeError:
        failed = True
    if {}:
        lib.touched()
"""
CLOSED = {
    "empty-slots": "lib.Empty(), 'size'",
    "slots-and-metaclass": "lib.Built(), 'size'",
    "member": "lib.Color, 'RED'",
    "alias-of-a-member": "lib.Color, 'ALSO'",
    "frozen": "lib.Frozen(), 'size'",
    "inherited-frozen-field": "lib.Below(), 'size'",
    "named-tuple": "lib.Pair(), 'size'",
    "no-setter": "lib.Card(), 'fixed'",
    "no-setter-in-the-metaclass": "lib.Built, 'fixed'",
    "delete-only": "lib.Card(), 'drop'",
}
WRITABLE = {
    "own-value": "lib.Card(), 'size'",
    "class-value": "lib.Card(), 'tone'",
    "class": "lib.Empty, 'size'",
    "other-name-below-frozen": "lib.Below(), 'tone'",
}


@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("name", [*CLOSED, *WRITABLE])
def test_patch_fails_where_an_assignment_fails(name, tool):
    use = TOOLS[tool].format((CLOSED | WRITABLE)[name])
    found = [answer(PATCHED, USE.format(use, fact)) for fact in ("failed", "not failed")]
    if name in WRITABLE:
        found.reverse()
    assert "disagrees" in found[0]
    # A failed monkeypatch.setattr() fails once more at the end of the test.
    late = tool == "monkeypatch" and name in CLOSED
    assert "uncaught" in found[1] if late else found[1] is None


NOTED_CARD = """
LOG = []

class Card:
    def __init__(self):
        self.kept = 1

    @property
    def size(self):
        LOG.append("get")
        return self.kept

    @size.setter
    def size(self, value):
        LOG.append(value)
        if value == 4:
            raise ValueError
        self.kept = value

    @size.deleter
    def size(self):
        LOG.append("delete")
        self.kept = 7

class Loud:
    size = 1

    def __setattr__(self, name, value):
        LOG.append(value)
        object.__setattr__(self, name, value)

    def __delattr__(self, name):
        LOG.append("delete")
        object.__delattr__(self, name)
"""
STEPS_OF_A_PATCH = {
    "mock-property": (
        "with mock.patch.object(lib.Card(), 'size', 3): pass",
        ["get", 3, "delete", "get"],
    ),
    "mock-failing-setter": (
        "with pytest.raises(ValueError), mock.patch.object(lib.Card(), 'size', 4): pass",
        ["get", 4, "delete", "get"],
    ),
    "mock-hooks": ("with mock.patch.object(lib.Loud(), 'size', 3): pass", [3, "delete"]),
    "context-property": (
        "with monkeypatch.context() as m: m.setattr(lib.Card(), 'size', 3)",
        ["get", 3, 1],
    ),
    "context-deletion": (
        "with monkeypatch.context() as m: m.delattr(lib.Card(), 'size')",
        ["get", "delete", 1],
    ),
}


@pytest.mark.parametrize("name", STEPS_OF_A_PATCH)
def test_patch_runs_the_hooks_of_its_target(name):
    use, steps = STEPS_OF_A_PATCH[name]
    text = "import lib\nimport pytest\nfrom unittest import mock\n\ndef test_it(monkeypatch):\n"
    text += f"    {use}\n    if lib.LOG {{}} {steps}:\n        lib.touched()\n"
    assert answer(NOTED_CARD, text.format("!=")) is None
    assert "disagrees" in answer(NOTED_CARD, text.format("=="))


RELEASES = """import lib

def test_it(monkeypatch):
    card = lib.Loud()
    with monkeypatch.context() as patch:
        patch.setattr(card, "size", 3)
    if lib.LOG == {}:
        lib.touched()
"""


def test_undo_of_a_monkeypatch_follows_each_release():
    """Before 9.2 it assigns the value of the class to the object, later it deletes the entry."""
    assert answer(NOTED_CARD, RELEASES.format([3])) is None
    for steps in ([3, 1], [3, "delete"]):
        assert "disagrees" in answer(NOTED_CARD, RELEASES.format(steps))


def test_older_monkeypatch_leaves_a_value_on_a_shared_object():
    lib = "\nclass Card:\n    size = 1\n\nCARD = Card()\n"
    use = "import lib\n\ndef test_it(monkeypatch):\n    monkeypatch.setattr(lib.Card, 'size', 3)\n"
    use += "    if lib.CARD.size != 3:\n        lib.touched()\n"
    before = "\ndef test_before(monkeypatch):\n    monkeypatch.setattr({}, 'size', 2)\n"
    assert answer(lib, use) is None
    assert answer(lib, use + before.format("lib.Card")) is None
    assert "test_before" in answer(lib, use + before.format("lib.CARD"))


def test_log_of_a_hook_stays_after_the_patch():
    before = (
        "\ndef test_before():\n    with mock.patch.object(lib.Loud(), 'size', 3):\n        pass\n"
    )
    use = "import lib\nfrom unittest import mock\n\ndef test_it():\n    if lib.LOG:\n"
    use += "        lib.touched()\n"
    assert answer(NOTED_CARD, use) is None
    assert "test_before" in answer(NOTED_CARD, use + before)


def test_property_mock_answers_for_the_object():
    lib = "\nclass Card:\n    def __init__(self):\n        self.size = 1\n"
    use = "import lib\nfrom unittest import mock\n\ndef test_it():\n    card = lib.Card()\n"
    use += (
        "    with mock.patch.object(lib.Card, 'size', new_callable=mock.PropertyMock, create=True)"
    )
    use += " as size:\n        size.return_value = 5\n        if card.size {} 5:\n"
    use += "            lib.touched()\n"
    assert answer(lib, use.format("!=")) is None
    assert "disagrees" in answer(lib, use.format("=="))


STOPS = {
    "outside metaclass": """
class Card(metaclass=enum.EnumMeta):
    pass

def work():
    pass
""",
    "undecided base": """
import shop

class Card(shop.Thing):
    pass

def work():
    Card.__class__
""",
    "__subclasshook__": """
class Kind(type):
    pass

class Card(metaclass=Kind):
    pass

class Has(abc.ABC):
    @classmethod
    def __subclasshook__(cls, other):
        return other is Kind

def work():
    return isinstance(Card, Has)
""",
}


@pytest.mark.parametrize("why", STOPS)
def test_undecided_metaclass_is_refused(why):
    assert why in answer(HELP + STOPS[why])


# The parent checker -------------------------------------------------------------------------------

UNRELATED = {
    "accepted": "def work():\n    return 1\n",
    "touched": "def work():\n    return touched()\n",
    "abstract": "from abc import ABC\nclass Card(ABC):\n    pass\ndef work():\n    Card()\n",
    "outside-metaclass": (
        "from abc import ABCMeta\nclass Card(metaclass=ABCMeta):\n    pass\n"
        "def work():\n    Card()\n"
    ),
    "stopped": "def work():\n    eval('1')\n",
}


@pytest.mark.parametrize("name", UNRELATED)
def test_ordinary_program_gets_the_answer_of_the_parent(name):
    from scripts import avoid_check

    base, head = sources(UNRELATED[name])
    _, _, record = by_hand()
    for side, files in (("base", base), ("head", head)):
        record[side] |= {"source": avoid_check.digest(files), "entered": ["lib.py::work", TEST]}
    expected = avoid_check.check(base, head, record)
    assert (expected is None) is (name in ("accepted", "abstract", "outside-metaclass"))
    assert check(base, head, record) == expected


def parts():
    from scripts import avoid_check, avoid_check_explore, avoid_check_share

    names = [(avoid_check, "KEPT")]
    for module in (avoid_check_explore, avoid_check_share):
        names += [(module, n) for n in ("Machine", "Runner", "Changes") if hasattr(module, n)]
    from scripts.avoid_check_kinds import KINDS

    return [getattr(module, name) for module, name in names] + list(KINDS.values())


def test_parent_checker_is_left_as_it_was(monkeypatch):
    from scripts import avoid_check

    base, head, record = by_hand()
    expected = avoid_check.check(base, head, record)
    before, kept = parts(), dict(avoid_check.KEPT)
    left = [dict(world.left) for world in next(iter(kept.values()))]
    assert check(base, head, record) is None
    assert all(a is b for a, b in zip(parts(), before, strict=True))
    assert avoid_check.KEPT == kept
    assert [world.left for world in avoid_check.KEPT[next(iter(kept))]] == left
    assert avoid_check.check(base, head, record) == expected

    def fail(*_):
        raise KeyboardInterrupt

    monkeypatch.setattr(avoid_check, "judge", fail)
    with pytest.raises(KeyboardInterrupt):
        check(base, head, record)
    assert all(a is b for a, b in zip(parts(), before, strict=True))


@pytest.mark.parametrize("base", [object, BaseException, Exception, ValueError])
@pytest.mark.parametrize("name", ["__setattr__", "__delattr__"])
def test_builtin_mutation_slots_follow_inheritance(base, name):
    from scripts.metaclass_avoid_check_machine import ACTION_SLOTS

    descriptor = getattr(base, name)
    assert descriptor.__objclass__ in (object, BaseException)
    assert any(descriptor is slot for slot in ACTION_SLOTS)


@pytest.mark.parametrize("base", ["object", "BaseException", "Exception", "ValueError"])
def test_builtin_mutation_respects_explicit_dispatch(base):
    lib = f"""
class Item({base}):
    def __setattr__(self, name, value):
        touched()

    def __delattr__(self, name):
        touched()

def work():
    item = Item()
    {base}.__setattr__(item, 'size', 3)
    if item.size != 3:
        touched()
    {base}.__delattr__(item, 'size')
"""
    assert answer(lib) is None
    assert answer(lib.replace(f"{base}.__setattr__", "Item.__setattr__")) is not None
    assert answer(lib.replace(f"{base}.__delattr__", "Item.__delattr__")) is not None
    assert answer(lib.replace("'size', 3", "'__class__', Item")) is not None


@pytest.mark.parametrize("name", ["__setattr__", "__delattr__"])
def test_shadowed_or_missing_mutation_is_not_a_builtin(name):
    lib = f"""
class Item:
    {name} = None

def work():
    Item.{name}(Item(), 'size')
"""
    assert answer(lib) is not None
    assert answer(lib.replace(f"    {name} = None", "    pass").replace(name, "absent")) is not None

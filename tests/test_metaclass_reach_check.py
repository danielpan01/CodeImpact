"""Reach claims through classes that a project metaclass builds, on small authored changes.

A row opens with `* name | clause | reason`. A line that starts with `<` is in the base only, one
with `>` in the head only. `<<this|that|...>>` opens several programs of one row. With the first
text the test arrives at the change in `spot.py`. With any other text it does not, or nobody can
know, so the checker must not derive an arrival. The answers follow from the language reference and
the contract. A program is text for the checker and never runs.
"""

import ast
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# Every program has this file. `hit` holds the change and `miss` does not.
SPOT = """
=== spot.py
def hit(*rest, **named):
<     return 1
>     return 2
def miss(*rest, **named):
    return 0
"""

PROGRAMS = r"""
* given metaclass | 1.2 | the statement calls the class after metaclass=
=== loom.py
import spot
class Plain(type):
    def weave(cls):
        return spot.miss()
class Fancy(type):
    def weave(cls):
        return spot.hit()
class Cloth(metaclass=<<Fancy|Plain|type|Missing>>):
    pass
=== test_loom.py
from loom import Cloth
def test_it():
    Cloth.weave()

* inherited metaclass | 1.2 | a class without the keyword has the metaclass of its base
=== loom.py
import spot
class Fancy(type):
    def weave(cls):
        return spot.hit()
class Cloth(metaclass=Fancy):
    pass
class Bare:
    pass
class Shawl(<<Cloth|Bare|object>>):
    pass
=== test_loom.py
from loom import Shawl
def test_it():
    Shawl.weave()

* most derived metaclass | 1.2 | the deeper of two related metaclasses wins
=== loom.py
import spot
class First(type):
    def weave(cls):
        return <<spot.miss|spot.hit|spot.miss>>()
class Second(First):
    def weave(cls):
        return <<spot.hit|spot.miss|spot.miss>>()
class One(metaclass=First):
    pass
class Two(metaclass=Second):
    pass
class Both(One, Two):
    pass
=== test_loom.py
from loom import Both
def test_it():
    Both.weave()

* metaclass conflict | 1.2 | two unrelated metaclasses raise TypeError before the body runs
=== loom.py
import spot
class First(type):
    pass
class Second(<<type|First|First>>):
    pass
class One(metaclass=First):
    pass
class Two(metaclass=Second):
    pass
def join():
    try:
        class Both(One, Two):
            pass
    except TypeError:
        return spot.hit()
    return spot.miss()
=== test_loom.py
from loom import join
def test_it():
    join()

* abstract conflict | 1.2 | abc.ABC brings ABCMeta, which is no subclass of a plain metaclass
=== loom.py
import abc
import spot
class First(<<type|abc.ABCMeta|abc.ABCMeta>>):
    pass
def join():
    try:
        class Both(abc.ABC, metaclass=First):
            pass
    except TypeError:
        return spot.hit()
=== test_loom.py
from loom import join
def test_it():
    join()

* late common metaclass | 1.2 | the order of the candidates matters, so both sides may refuse
=== loom.py
import spot
class First(type):
    pass
class Second(type):
    pass
class Third(First, Second):
    pass
class One(metaclass=First):
    pass
class Two(metaclass=Second):
    pass
class Three(metaclass=Third):
    pass
def join():
    try:
        class All(<<Three, One, Two|One, Two, Three|One, Two>>):
            pass
    except TypeError:
        return spot.miss()
    return spot.hit()
=== test_loom.py
from loom import join
def test_it():
    join()

* names of the body | 1.3 | the namespace holds what the body binds
=== loom.py
import spot
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        made.sizes = [k for k in space if not k.startswith("_")]
        return made
class Cup(metaclass=Meta):
    <<small|_small|__small>> = 1
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.sizes == ["small"]:
        spot.hit()

* first binding | 1.3 | a name keeps the place of its first binding
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        made.rank = tuple(k for k in space if k[0] != "_")
        return made
class Cup(metaclass=Meta):
    low = 1
    top = 2
    low = 3
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.rank == (<<"low", "top"|"top", "low"|"low", "top", "low">>):
        spot.hit()

* private name | 1.3 | a private name is mangled in the namespace
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        made.seen = "<<_Cup__lid|__lid|_Meta__lid>>" in space
        return made
class Cup(metaclass=Meta):
    __lid = 1
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.seen:
        spot.hit()

* hidden names | 1.3 | the module, the title and the text stand in front, the cell at the end
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        made.rank = list(space)
        return made
class Cup(metaclass=Meta):
    "A cup."
    size: int = 1
    def lid(self):
        return super().__init__()
=== test_loom.py
import spot
from loom import Cup
HEAD = ["__module__", "__qualname__"]
def test_it():
    rank = [<<"__annotations__", "__doc__"|"__doc__", "__annotations__"|"__doc__">>, "size", "lid"]
    if Cup.rank == [*HEAD, *rank, "__classcell__"]:
        spot.hit()

* cell | 1.3 | only a method that uses super or __class__ needs the cell
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        made.cell = "__classcell__" in space
        return made
class Cup(metaclass=Meta):
    def lid(self):
        return <<__class__|Cup|"__class__">>
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.cell:
        spot.hit()

* no bases | 1.4 | a statement without bases gives an empty tuple
=== loom.py
class Meta(type):
    def __init__(cls, name, bases, space):
        cls.root = not bases
class Cup<<(metaclass=Meta)|(object, metaclass=Meta)|()>>:
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.root:
        spot.hit()

* keywords | 1.4 | the other keywords go to the metaclass, metaclass= does not
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space, **more):
        made = super().__new__(mcs, name, bases, space)
        made.more = sorted(more)
        return made
    def __init__(cls, name, bases, space, **more):
        super().__init__(name, bases, space, **more)
class Cup(metaclass=Meta, <<lid=1|cap=1|**{}>>):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.more == ["lid"]:
        spot.hit()

* decorator order | 1.5 | the metaclass is done before the decorators, which run from the inside
=== loom.py
class Meta(type):
    def __init__(cls, name, bases, space):
        cls.steps = ["meta"]
def inner(cls):
    cls.steps.append("inner")
    return cls
def outer(cls):
    cls.steps.append("outer")
    return cls
@<<outer|inner|str>>
@<<inner|outer|outer>>
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.steps == ["meta", "inner", "outer"]:
        spot.hit()

* new and init | 2 | __init__ runs for an instance of the metaclass only
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        return <<made|(1, made)|None>>
    def __init__(cls, name, bases, space):
        LOG.append(name)
LOG = []
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import LOG
def test_it():
    if LOG:
        spot.hit()

* another result | 2 | a result that is no class is bound as it is
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        return <<[made]|made|(made,)>>
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if type(Cup) is list:
        spot.hit()

* two argument super | 2 | super(Meta, mcs) goes on behind Meta like super()
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        return super(<<Meta, mcs|type, mcs|Meta, name>>).__new__(mcs, name, bases, space)
    def __init__(cls, name, bases, space):
        super(Meta, cls).__init__(name, bases, space)
        cls.done = True
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.done:
        spot.hit()

* explicit type new | 2 | type.__new__ is the same operation
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        space["lid"] = 1
        rest = name, bases, space
        return <<type.__new__(mcs, *rest)|type.__new__(type, *rest)|object.__new__(mcs)>>
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.lid:
        spot.hit()

* copied namespace | 2 | the class keeps what the namespace held when it was created
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        space["lid"] = <<1|0|0>>
        made = super().__new__(mcs, name, bases, space)
        space["lid"] = <<0|1|2>>
        return made
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.lid == 1:
        spot.hit()

* deleted name | 2 | a name that the metaclass takes out is no attribute
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        taken = space.pop("<<lid|cap|top>>", None)
        return super().__new__(mcs, name, bases, dict(space))
class Cup(metaclass=Meta):
    lid = 1
    cap = 2
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if not hasattr(Cup, "lid"):
        spot.hit()

* new becomes static | 2 | type.__new__ makes __new__ a static method
=== loom.py
import spot
def make(cls):
    return spot.hit() if cls is Cup else spot.miss()
class Meta(type):
    def __new__(mcs, name, bases, space):
        space["<<__new__|__nev__|__next__>>"] = make
        return super().__new__(mcs, name, bases, space)
class Cup(metaclass=Meta):
    pass
=== test_loom.py
from loom import Cup
def test_it():
    Cup()

* hook order | 2 | __set_name__ runs before __init_subclass__
=== loom.py
LOG = []
class Field:
    def __set_name__(self, owner, name):
        LOG.append(name)
class Base:
    def __init_subclass__(cls, **more):
        LOG.append("sub")
class Meta(type):
    pass
class Cup(Base, metaclass=Meta):
    lid = Field()
    cap = Field()
=== test_loom.py
import spot
from loom import LOG
def test_it():
    if LOG == [<<"lid", "cap", "sub"|"sub", "lid", "cap"|"cap", "lid", "sub">>]:
        spot.hit()

* hook keywords | 2 | the keywords of type.__new__ go to __init_subclass__
=== loom.py
class Base:
    size = 0
    def __init_subclass__(cls, size=5, **more):
        super().__init_subclass__(**more)
        cls.size = size
class Meta(type):
    def __new__(mcs, name, bases, space, **more):
        return super().__new__(mcs, name, bases, space, <<**more|size=3|lid=5>>)
    def __init__(cls, name, bases, space, **more):
        pass
class Cup(Base, metaclass=Meta, size=7):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.size == 7:
        spot.hit()

* unknown keyword | 2 | object.__init_subclass__ takes no keyword
=== loom.py
import spot
class Meta(type):
    pass
def make():
    try:
        class Cup(metaclass=Meta<<, lid=1|       | ,     >>):
            pass
    except TypeError:
        spot.hit()
=== test_loom.py
from loom import make
def test_it():
    make()

* type init | 2 | type.__init__ takes three operands and any keyword
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space, **more):
        return super().__new__(mcs, name, bases, space)
    def __init__(cls, name, bases, space, **more):
        super().__init__(<<name, bases, space, **more|name, bases|>>)
        cls.done = True
class Cup(metaclass=Meta, lid=1):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.done:
        spot.hit()

* changed code of the metaclass | 2 | the statement inside the test runs __new__ and __init__
=== loom.py
import spot
class Meta(type):
    def __<<init|call|repr>>__(cls, *rest):
        spot.hit()
=== test_loom.py
from loom import Meta
def test_it():
    class Cup(metaclass=Meta):
        pass

* instance | 2 | type.__call__ makes an instance and runs its __init__
=== loom.py
import spot
class Meta(type):
    def __call__(cls, *rest):
        return <<super().__call__(*rest)|cls|super().__call__>>
class Cup(metaclass=Meta):
    def __init__(self, lid):
        spot.hit(lid)
=== test_loom.py
from loom import Cup
def test_it():
    Cup(3)

* single instance | 2 | a metaclass keeps one instance for each class
=== loom.py
class Meta(type):
    kept = {}
    def __call__(cls, *rest):
        if cls not in cls.kept:
            cls.kept[cls] = super(Meta, cls).__call__(*rest)
        return cls.kept[cls]
class Cup(metaclass=Meta):
    pass
class Mug(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup, Mug
def test_it():
    if <<Cup() is Cup()|Cup() is Mug()|Cup is Cup()>>:
        spot.hit()

* type of a class | 3 | the type of the class is its metaclass
=== loom.py
class Meta(type):
    pass
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup, Meta
def test_it():
    if <<type(Cup) is Meta|type(Cup) is type|type(Cup) is Cup>> and Cup.__class__ is Meta:
        spot.hit()

* class tests | 3 | the class is an instance of its metaclass and of type
=== loom.py
class Meta(type):
    pass
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup, Meta
def test_it():
    if <<isinstance(Cup, Meta)|isinstance(Cup(), Meta)|issubclass(Cup, Meta)>>:
        if isinstance(Cup, type) and issubclass(Meta, type):
            spot.hit()

* property first | 3 | a property of the metaclass wins over a name of the class
=== loom.py
import spot
class Meta(type):
    <<@property|       |@classmethod>>
    def lid(cls):
        return spot.hit()
class Cup(metaclass=Meta):
    lid = 5
=== test_loom.py
from loom import Cup
def test_it():
    Cup.lid

* object that only stores | 3 | an object with __set__ and without __get__ takes no read
=== loom.py
class Slot:
    def __set__(self, holder, value):
        pass
    <<def lid(self): |def __get__(self, holder, kind): |def __get__(self, holder, kind=None): >>
        return 7
class Meta(type):
    size = Slot()
class Cup(metaclass=Meta):
    size = 3
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.size == 3:
        spot.hit()

* store without a read | 3 | the same object takes every write
=== loom.py
import spot
class Slot:
    def __<<set|sit|get>>__(self, holder, value):
        spot.hit()
class Meta(type):
    size = Slot()
class Cup(metaclass=Meta):
    size = 3
=== test_loom.py
from loom import Cup
def test_it():
    Cup.size = 4

* stored in the instance | 3 | the dictionary of the instance answers a read that no __get__ takes
=== loom.py
class Slot:
    def __set__(self, holder, value):
        holder.__dict__["size"] = value + 1
    <<def lid(self): |def __get__(self, holder, kind): |def __get__(self, holder, kind=None): >>
        return 7
class Meta(type):
    pass
class Cup(metaclass=Meta):
    size = Slot()
=== test_loom.py
import spot
from loom import Cup
def test_it():
    cup = Cup()
    cup.size = 3
    if cup.size == 4:
        spot.hit()

* class before metaclass | 3 | a name of the class wins over a function of the metaclass
=== loom.py
import spot
class Meta(type):
    def lid(cls):
        return spot.<<miss|hit |miss>>()
class Cup(metaclass=Meta):
    @staticmethod
    def lid():
        return spot.<<hit|miss|miss>>()
=== test_loom.py
from loom import Cup
def test_it():
    Cup.lid()

* bound to the class | 3 | a function of the metaclass gets the class
=== loom.py
class Meta(type):
    def own(cls):
        return cls.size
class Cup(metaclass=Meta):
    size = 4
class Mug(metaclass=Meta):
    size = 5
=== test_loom.py
import spot
from loom import Cup, Mug
def test_it():
    if <<Cup.own()|Mug.own()|Cup().own()>> == 4:
        spot.hit()

* hidden from instances | 3 | an instance does not see the names of the metaclass
=== loom.py
class Meta(type):
    size = 4
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if not hasattr(<<Cup()|Cup|type(Cup)>>, "size"):
        spot.hit()

* setter | 3 | an assignment runs the setter of the metaclass
=== loom.py
import spot
class Meta(type):
    @property
    def lid(cls):
        return 1
    @lid.setter
    def lid(cls, value):
        spot.hit(value)
class Cup(metaclass=Meta):
    pass
=== test_loom.py
from loom import Cup
def test_it():
    <<Cup.lid = 3|Cup().lid = 3|Cup.cap = 3>>

* no setter | 3 | without a setter the assignment raises AttributeError
=== loom.py
class Meta(type):
    <<@property|       |@classmethod>>
    def lid(cls):
        return 1
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    try:
        Cup.lid = 3
    except AttributeError:
        spot.hit()

* own call | 3 | __call__ of the class plays no part when the class is called
=== loom.py
import spot
class Meta(type):
    pass
class Loud(type):
    def __call__(cls):
        return spot.hit()
class Cup(metaclass=<<Loud|Meta|type>>):
    def __call__(self):
        return spot.hit()
=== test_loom.py
from loom import Cup
def test_it():
    Cup()

* class in a method | 3 | __class__ in a method of the metaclass is the metaclass
=== loom.py
class Base(type):
    def weave(cls):
        return "base"
class Meta(Base):
    def weave(cls):
        return super(<<__class__|Base|type>>, cls).weave()
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.weave() == "base":
        spot.hit()

* super of a metaclass method | 3 | super() goes on in the order of the type of the class
=== loom.py
import spot
class Base(type):
    def weave(cls):
        return spot.<<hit|miss|miss>>()
class Meta(Base):
    def weave(cls):
        return super().weave()
class Root:
    def weave():
        return spot.<<miss|hit|miss>>()
class Cup(Root, metaclass=Meta):
    pass
=== test_loom.py
from loom import Cup
def test_it():
    type(Cup).weave(Cup)

* order of classes | 3 | an operator on a class asks the metaclass
=== loom.py
import spot
class Meta(type):
    def __lt__(cls, other):
        spot.hit()
        return True
class Cup(metaclass=Meta):
    def __gt__(self, other):
        return True
=== test_loom.py
from loom import Cup
def test_it():
    try:
        <<Cup < 3|Cup() < 3|Cup <= 3>>
    except TypeError:
        pass

* manager | 3 | a with statement on a class asks the metaclass
=== loom.py
import spot
class Meta(type):
    def __enter__(cls):
        return spot.<<hit|miss|miss>>()
    def __exit__(cls, *rest):
        return None
class Cup(metaclass=Meta):
    def __enter__(self=None):
        return spot.<<miss|hit|miss>>()
    def __exit__(self=None, *rest):
        return None
=== test_loom.py
from loom import Cup
def test_it():
    with Cup:
        pass

* arithmetic on a class | 3 | + asks the metaclass and not the class
=== loom.py
import spot
class Meta(type):
    def __<<add|sub|mul>>__(cls, other):
        return spot.hit()
class Cup(metaclass=Meta):
    def __add__(self, other):
        return 0
=== test_loom.py
from loom import Cup
def test_it():
    try:
        Cup + 1
    except TypeError:
        pass

* text of a class | 3 | str() of a class asks the metaclass
=== loom.py
class Meta(type):
    def __<<str|add|bool>>__(cls):
        return "cup"
class Cup(metaclass=Meta):
    def __str__(self):
        return "mug"
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if str(Cup) == f"{Cup}" == "cup":
        spot.hit()

* abstract members | 2 | ABCMeta.__new__ determines the abstract members of the class
=== loom.py
import abc
class Meta(abc.ABCMeta):
    pass
class Cup(metaclass=Meta):
    @abc.abstractmethod
    def lid(self):
        pass
class Mug(Cup):
    def <<cap|lid|lid>>(self):
        pass
=== test_loom.py
import spot
from loom import Mug
def test_it():
    try:
        Mug()
    except TypeError:
        spot.hit()

* no abstract members | 2 | without ABCMeta the mark has no meaning
=== loom.py
import abc
class Meta(<<type|abc.ABCMeta|abc.ABC>>):
    pass
class Cup(metaclass=Meta):
    @abc.abstractmethod
    def lid(self):
        pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup():
        spot.hit()

* abstract after the hooks | 2 | the abstract members are determined after __init_subclass__
=== loom.py
import abc
class Meta(abc.ABCMeta):
    pass
class Cup(metaclass=Meta):
    def __init_subclass__(cls):
        cls.<<lid|cap|top>> = lambda self: 1
    @abc.abstractmethod
    def lid(self):
        pass
class Mug(Cup):
    pass
=== test_loom.py
import spot
from loom import Mug
def test_it():
    if Mug():
        spot.hit()

* class in a hook | 2 | type.__new__ fills the cell before the hooks run
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        made = super().__new__(mcs, name, bases, space)
        made.<<open|shut|lock>>()
        return made
=== test_loom.py
import spot
import loom
def test_it():
    class Mug(metaclass=loom.Meta):
        @classmethod
        def open(cls):
            if __class__ is cls:
                spot.hit()
        @classmethod
        def shut(cls):
            pass

* registry | 5 | a later loop reads what the metaclass stored
=== loom.py
import spot
KNOWN = {}
class Meta(type):
    def __init__(cls, name, bases, space):
        super().__init__(name, bases, space)
        if bases:
            KNOWN[name] = cls
class Tool(metaclass=Meta):
    def use(self):
        return spot.miss()
class Saw(<<Tool|    |metaclass=type>>):
    def use(self):
        return spot.hit()
=== test_loom.py
from loom import KNOWN
def test_it():
    for tool in KNOWN.values():
        tool().use()

* table of handlers | 5 | the metaclass collects marked functions from the namespace
=== loom.py
import spot
def on(word):
    def mark(function):
        function.word = word
        return function
    return mark
class Meta(type):
    def __new__(mcs, name, bases, space):
        table = {v.word: v for k, v in space.items() if hasattr(v, "word")}
        made = super().__new__(mcs, name, bases, dict(space, table=table))
        return made
class Desk(metaclass=Meta):
    def __init__(self):
        super().__init__()
    @on("open")
    def first(self):
        return spot.hit()
    @on("shut")
    def second(self):
        return spot.miss()
    def tell(self, word):
        return self.table[word](self)
=== test_loom.py
from loom import Desk
def test_it():
    Desk().tell("<<open|shut|lock>>")

* dictionary of a class | 3 | the dictionary of an empty class holds its module and its text
=== loom.py
class Meta(type):
    def __init__(cls, name, bases, space):
        cls.full = sorted(k for k in vars(cls))
class Cup(metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if <<"__module__" in|"__qualname__" in|"mro" in>> Cup.full and "__doc__" in Cup.__dict__:
        spot.hit()

* changed text | 2 | the class takes its text from the namespace that the metaclass gives
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        space["__doc__"] = space["__doc__"] + " It is <<blue|red|gray>>."
        return super().__new__(mcs, name, bases, space)
class Cup(metaclass=Meta):
    "A cup."
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.__doc__ == Cup().__doc__ == "A cup. It is blue.":
        spot.hit()

* rebuilt namespace | 2 | without a title in the namespace the class is called like the statement
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        kept = {"__module__": space.pop("__module__")}
        cell = space.pop("__classcell__", None)
        if cell is not None:
            kept["__classcell__"] = cell
        made = super().__new__(mcs, name, bases, kept)
        for key, value in space.items():
            setattr(made, "<<|x|y>>" + key, value)
        return made
class Cup(metaclass=Meta):
    def lid(self):
        return super().__init__()
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.__name__ == "Cup" and hasattr(Cup, "lid") and Cup().lid() is None:
        spot.hit()

* error of a metaclass | 1.4 | an error in the metaclass leaves the class statement
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        if "lid" not in space:
            raise TypeError(name)
        return super().__new__(mcs, name, bases, space)
=== test_loom.py
import pytest
import spot
from loom import Meta
def test_it():
    with pytest.raises(TypeError):
        class Cup(metaclass=Meta):
            <<cap|lid|lid>> = 1
        spot.miss()
    spot.hit()

* abstract base | 1.2 | a metaclass from ABCMeta fits to abc.ABC and to a generic base
=== loom.py
import abc
import typing
T = typing.TypeVar("T")
class Meta(abc.ABCMeta):
    def __init__(cls, name, bases, space):
        super().__init__(name, bases, space)
        cls.above = len(bases)
class Box(typing.Generic[T]):
    pass
class Cup(<<Box, abc.ABC|Box|abc.ABC>>, metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Cup
def test_it():
    if Cup.above == 2 and Cup():
        spot.hit()

* test class | 2 | the runner makes the instance of a test class through its metaclass
=== loom.py
import spot
class Meta(type):
    def __call__(cls):
        made = super().__call__()
        made.lid = spot.<<hit|miss|miss>>
        return made
=== test_loom.py
from loom import Meta
class TestCup(metaclass=Meta):
    def test_it(self):
        self.lid()
"""

# Section 4. The change comes right after the form, so an acceptance would be a claim about it.
# `new` is a method __new__ that returns the text behind it and `make(` calls type.__new__.
FORMS = r"""
prepare | class Meta(type): | __prepare__ = classmethod(lambda mcs, name, bases: {})
getattribute | class Meta(type): | def __getattribute__(cls, name): return 1
getattr | class Meta(type): | def __getattr__(cls, name): return 1
setattr | class Meta(type): | def __setattr__(cls, name, value): pass
delattr | class Meta(type): | def __delattr__(cls, name): pass
instancecheck | class Meta(type): | def __instancecheck__(cls, value): return True
subclasscheck | class Meta(type): | def __subclasscheck__(cls, other): return True
eq | class Meta(type): | def __eq__(cls, other): return True
ne | class Meta(type): | def __ne__(cls, other): return True
hash | class Meta(type): | def __hash__(cls): return 1
bool | class Meta(type): | def __bool__(cls): return True
len | class Meta(type): | def __len__(cls): return 1
iter | class Meta(type): | def __iter__(cls): return iter(())
next | class Meta(type): | def __next__(cls): return 1
contains | class Meta(type): | def __contains__(cls, value): return True
getitem | class Meta(type): | def __getitem__(cls, key): return 1
dir | class Meta(type): | def __dir__(cls): return []
mro | class Meta(type): | def mro(cls): return type.mro(cls)
subclasses | class Meta(type): | def __subclasses__(cls): return []
unmodeled method | class Meta(type): | def __index__(cls): return 1
enumeration type | class Meta(enum.EnumMeta): | pass
base before type | class Meta(Part, type): | pass
metaclass of a metaclass | class Meta(type, metaclass=Upper): | pass
other name | class Meta(type): | new make(n + "x", b, s)
other bases | class Meta(type): | new make(n, (Bare,), s)
undecided name | class Meta(type): | new make(input(), b, s)
undecided keys | class Meta(type): | new make(n, b, {**s, input(): 1})
called twice | class Meta(type): | new (make(n, b, s), make(n, b, s))[0]
never called | class Meta(type): | new Bare
lost cell | class Meta(type): | new make(n, b, {k: v for k, v in s.items() if k != "__classcell__"})
other class | class Meta(type): | new (make(n, b, s), Bare)[1]
replaced title | class Meta(type): | new make(n, b, {**s, "__qualname__": "Other"})
read annotations | class Meta(type): | new (s.get("__annotations__"), make(n, b, s))[1]
replaced annotations | class Meta(type): | new make(n, b, {**s, "__annotations__": {}})
removed annotations | class Meta(type): | new (s.pop("__annotations__"), make(n, b, s))[1]
type for abstract | class Meta(abc.ABCMeta): | new type.__new__(mcs, n, b, s)
order while building | class Meta(type): | def __init__(cls, n, b, s): cls.order = cls.__mro__
bases while building | class Meta(type): | def __init__(cls, n, b, s): cls.above = cls.__bases__
abstract while built | class Meta(abc.ABCMeta): | def __init__(cls, *rest): cls.__abstractmethods__
stored abstract members | class Meta(type): | def __init__(cls, *rest): cls.__abstractmethods__ = ()
failing hook | class Meta(type): | new make(n, b, {**s, "bad": Bad()})
"""
SHORT = {"new ": "def __new__(mcs, n, b, s): return ", "make(": "super().__new__(mcs, "}
FORM = """
=== loom.py
import abc
import enum
class Part(dict):
    pass
class Upper(type):
    pass
class Bare:
    pass
class Bad:
    def __set_name__(self, owner, name):
        raise ValueError(name)
{opening}
    {body}
=== test_loom.py
import spot
import loom
def test_it():
    try:
        class Cup(metaclass=loom.Meta):
            size: int = 1
            def lid(self):
                return super().lid()
    except Exception:
        pass
    spot.hit()
"""
BASES = r"""
dictionary | class Cup(dict, metaclass=loom.Meta): pass
error | class Cup(ValueError, metaclass=loom.Meta): pass
number | class Cup(int, metaclass=loom.Meta): pass
outside | class Cup(faraway.Thing, metaclass=loom.Meta): pass
collection | class Cup(collections.abc.Mapping, metaclass=loom.Meta): pass
below a captured class | class Cup(loom.Rows, metaclass=loom.Meta): pass
protocol | class Cup(typing.Protocol, metaclass=loom.Meta): pass
enumeration | class Cup(enum.Enum, metaclass=loom.Meta): pass
named tuple | class Cup(typing.NamedTuple, metaclass=loom.Meta): pass
typed dictionary | class Cup(typing.TypedDict, metaclass=loom.Meta): pass
subscripted | class Cup(typing.Generic[T], metaclass=loom.Meta): pass
plain generic | class Cup(typing.Generic, metaclass=loom.Meta): pass
abstract members | loom.Known.__abstractmethods__
abstract members by name | hasattr(loom.Known, "__abstractmethods__")
abstract members of an instance | loom.Known().__abstractmethods__
abstract members again | abc.update_abstractmethods(loom.Known)
new_class | types.new_class("Cup", (loom.Known,))
make_dataclass | dataclasses.make_dataclass("Cup", ["lid"], bases=(loom.Known,))
outside function with the metaclass | faraway.with_metaclass(loom.Meta, loom.Rows)
function as metaclass | class Cup(loom.Known, metaclass=print): pass
explicit call | loom.Meta("Cup", (), {})
explicit type | type("Cup", (loom.Known,), {})
explicit type of the class | type(loom.Known)("Cup", (), {})
explicit new | type.__new__(loom.Meta, "Cup", (), {})
explicit type call | type.__call__(loom.Meta, "Cup", (), {})
later special method | loom.Meta.__getattr__ = lambda cls, name: 1
"""
BASE = """
=== loom.py
class Meta(type):
    pass
class Known(metaclass=Meta):
    pass
class Rows(dict):
    pass
=== test_loom.py
import abc
import collections.abc
import dataclasses
import enum
import types
import typing
import faraway
import spot
import loom
T = typing.TypeVar("T")
def test_it():
    try:
        {form}
    except Exception:
        pass
    spot.hit()
"""

# Changes that the metaclass or the class statement passes on, with the arrival of both revisions.
CHANGES = r"""
* changed attribute | binding loom.py::Cup | the class keeps the value of its body
=== loom.py
class Meta(type):
    pass
class Cup(metaclass=Meta):
<     size = 1
>     size = 2
    lid = 1
=== test_loom.py
from loom import Cup
def test_it():
    Cup.<<size|lid>>

* read in the namespace | binding loom.py::Cup | the metaclass reads the changed name at import
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        space["room"] = space["<<size|lid>>"]
        return super().__new__(mcs, name, bases, space)
class Cup(metaclass=Meta):
<     size = 1
>     size = 2
    lid = 1
=== test_loom.py
from loom import Cup
def test_it():
    Cup

* passed in a loop | binding loom.py::Cup | a loop over the namespace does not read the name
=== loom.py
class Meta(type):
    def __new__(mcs, name, bases, space):
        space["names"] = [k for k in space]
        return super().__new__(mcs, name, bases, space)
class Cup(metaclass=Meta):
<     size = 1
>     size = 2
    lid = 1
=== test_loom.py
from loom import Cup
def test_it():
    Cup.<<size|lid>>

* property against function | operation loom.py::Meta.room | the metaclass property holds the change
=== loom.py
class Meta(type):
    @property
    def room(cls):
<         return 1
>         return 2
class Cup(metaclass=Meta):
    room = 3
=== test_loom.py
from loom import Cup
def test_it():
    Cup<<  |()>>.room

* code at import | binding loom.py::Meta.__init__ | the class statement ran the changed statement
=== loom.py
class Meta(type):
    def __init__(cls, name, bases, space):
<         cls.room = 1
>         cls.room = 2
class Cup(metaclass=<<Meta|type>>):
    room = 0
=== test_loom.py
from loom import Cup
def test_it():
    Cup

* new name of the metaclass | absent/binding loom.py::Meta | only the head answers the name
=== loom.py
class Meta(type):
    lid = 1
>     room = 2
class Cup(metaclass=Meta):
    pass
=== test_loom.py
from loom import Cup
def test_it():
    hasattr(Cup<<  |()>>, "room")
"""

UNTOUCHED = r"""
* plain class | - | no metaclass takes part
=== loom.py
import spot
class Cup:
    "A cup."
    size: int = 1
    def lid(self):
        return super().__init__() or spot.hit()
=== test_loom.py
from loom import Cup
def test_it():
    Cup().lid()

* abstract class | - | abc.ABCMeta is no project metaclass
=== loom.py
import abc
import spot
class Cup(abc.ABC):
    @abc.abstractmethod
    def lid(self):
        return spot.hit()
class Mug(Cup):
    def lid(self):
        return super().lid()
=== test_loom.py
from loom import Mug
def test_it():
    Mug().lid()

* three operands of type | - | type() alone is no project metaclass
=== loom.py
import spot
Cup = type("Cup", (), {"lid": spot.hit})
=== test_loom.py
from loom import Cup
def test_it():
    Cup().lid()

* enumeration | - | the metaclass comes from the library
=== loom.py
import enum
import spot
class Cup(enum.Enum):
    LOW = 1
    def lid(self):
        return spot.hit()
=== test_loom.py
from loom import Cup
def test_it():
    Cup(1).lid()

* nothing arrives | - | the answer is a refusal on both sides
=== loom.py
import spot
class Cup:
    lid = 1
=== test_loom.py
from loom import Cup
def test_it():
    Cup().lid
"""

LANGUAGE = r"""
* set only descriptor | 1 | an object without __get__ takes writes, a read finds the instance
=== loom.py
import spot
class Slot:
    def __set_name__(self, owner, name):
        self.name = name
    def __set__(self, obj, value):
        obj.__dict__[self.name] = value
class Box:
    size = Slot()
def look():
    made = Box()
    made.size = 3
    if made.size <<==|!=|is not>> 3:
        spot.hit()
=== test_loom.py
from loom import look
def test_it():
    look()

* set only descriptor without a value | 1 | with an empty instance the read gives the object itself
=== loom.py
import spot
class Slot:
    def __set__(self, obj, value):
        pass
class Box:
    size = Slot()
def look():
    made = Box()
    made.size = 3
    if <<isinstance(made.size, Slot)|made.size == 3|made.size is None>>:
        spot.hit()
=== test_loom.py
from loom import look
def test_it():
    look()

* delete only descriptor | 2 | an object with only __delete__ stops an assignment
=== loom.py
import spot
class Slot:
    <<def __delete__(self, obj): pass|def weave(self, obj): pass|size = 1>>
class Box:
    size = Slot()
def look():
    try:
        Box().size = 3
    except AttributeError:
        spot.hit()
=== test_loom.py
from loom import look
def test_it():
    look()

* descriptor deletes | 2 | del asks __delete__, and only __set__ stops it
=== loom.py
import spot
class Slot:
    def __set__(self, obj, value):
        spot.miss()
    def <<__delete__|weave|__del__>>(self, obj):
        spot.hit()
class Box:
    size = Slot()
def look():
    try:
        del Box().size
    except AttributeError:
        pass
=== test_loom.py
from loom import look
def test_it():
    look()

* type of an abstract class | 3 | abc.ABCMeta is the type of a class below abc.ABC
=== loom.py
import abc
import spot
class Box(abc.ABC):
    pass
=== test_loom.py
import abc
import spot
from loom import Box
def test_it():
    if <<Box.__class__ is not type|Box.__class__ is type|Box.__class__ is None>>:
        spot.hit()

* one operand of type | 3 | type(cls) names the same metaclass
=== loom.py
import abc
import spot
class Box(<<abc.ABC|object|dict>>):
    pass
class Lid(Box):
    pass
=== test_loom.py
import abc
import spot
from loom import Lid
def test_it():
    if type(Lid) is abc.ABCMeta:
        spot.hit()

* class is an instance of the metaclass | 3 | isinstance(cls, ABCMeta) follows the type
=== loom.py
import abc
import spot
class Box(<<metaclass=abc.ABCMeta|object|Exception>>):
    pass
=== test_loom.py
import abc
import spot
from loom import Box
def test_it():
    if isinstance(Box, abc.ABCMeta):
        spot.hit()

* type of an enumeration | 3 | enum.EnumMeta is the type of an enumeration
=== loom.py
import enum
class Box(<<enum.Enum|object|int>>):
    LOW = 1
=== test_loom.py
import enum
import spot
from loom import Box
def test_it():
    if isinstance(Box, enum.EnumMeta):
        spot.hit()

* abstract member of a mixin | 4 | ABCMeta asks only the bases that it made itself
=== loom.py
import abc
import spot
class Mixin<<|(abc.ABC)|(metaclass=abc.ABCMeta)>>:
    @abc.abstractmethod
    def lid(self):
        pass
class Box(Mixin, metaclass=abc.ABCMeta):
    pass
=== test_loom.py
import spot
from loom import Box
def test_it():
    Box()
    spot.hit()

* own abstract member | 4 | metaclass=ABCMeta counts like a subclass of abc.ABC
=== loom.py
import abc
import spot
class Card(<<metaclass=abc.ABCMeta|object|Exception, metaclass=abc.ABCMeta>>):
    @abc.abstractmethod
    def lid(self):
        pass
=== test_loom.py
import spot
from loom import Card
def test_it():
    try:
        Card()
    except TypeError:
        spot.hit()

* metaclass property hides an open member | 4 | ABCMeta reads an inherited member with getattr
=== loom.py
import abc
import spot
class Meta(abc.ABCMeta):
    @property
    def <<lid|cap|rim>>(cls):
        return None
class Card(abc.ABC):
    @abc.abstractmethod
    def lid(self):
        pass
class Box(Card, metaclass=Meta):
    pass
=== test_loom.py
import spot
from loom import Box
def test_it():
    Box()
    spot.hit()

* object.__new__ of an abstract class | 5 | open abstract members raise TypeError there too
=== loom.py
import abc
import spot
class Card(abc.ABC):
    <<@abc.abstractmethod|@staticmethod|@classmethod>>
    def lid(self):
        pass
=== test_loom.py
import spot
from loom import Card
def test_it():
    try:
        object.__new__(Card)
    except TypeError:
        spot.hit()

* super().__new__ of an abstract class | 5 | the class can be made only below its open member
=== loom.py
import abc
import spot
class Card(abc.ABC):
    def __new__(cls):
        return super().__new__(cls)
    <<@abc.abstractmethod|@staticmethod|@classmethod>>
    def lid(self):
        pass
=== test_loom.py
import spot
from loom import Card
def test_it():
    try:
        Card()
    except TypeError:
        spot.hit()

* default from the metaclass | 6 | a data class reads a default with getattr(cls, name)
=== loom.py
import dataclasses
class Meta(type):
    <<size|rim|cap>> = 4
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int
=== test_loom.py
import spot
from loom import Box
def test_it():
    Box()
    spot.hit()

* missing default | 6 | without the attribute the field is required
=== loom.py
import dataclasses
class Meta(type):
    <<rim|size|size: int>> = 4
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int
=== test_loom.py
import spot
from loom import Box
def test_it():
    try:
        Box()
    except TypeError:
        spot.hit()

* default from a plain base | 6 | getattr(cls, name) also finds an attribute of a base
=== loom.py
import dataclasses
class Crate:
    <<size|rim|cap>> = 4
@dataclasses.dataclass
class Box(Crate):
    size: int
=== test_loom.py
import spot
from loom import Box
def test_it():
    if Box().size == 4:
        spot.hit()

* dictionary of a class is read only | 7 | a mappingproxy takes no assignment
=== loom.py
class Box:
    size = 1
    rows = {}
=== test_loom.py
import spot
from loom import Box
def test_it():
    try:
        <<Box.__dict__|Box.rows|vars(Box())>>["size"] = 4
    except TypeError:
        spot.hit()

* dictionary of a class has no update | 7 | a mappingproxy has no methods that change it
=== loom.py
class Box:
    size = 1
    rows = {}
=== test_loom.py
import spot
from loom import Box
def test_it():
    try:
        <<Box.__dict__|Box.rows|vars(Box())>>.update(size=4)
    except AttributeError:
        spot.hit()

* dictionary of a class loses nothing | 7 | del on a mappingproxy raises TypeError
=== loom.py
class Box:
    size = 1
    rows = {"size": 2}
=== test_loom.py
import spot
from loom import Box
def test_it():
    try:
        del <<Box.__dict__|Box.rows|dict(size=1)>>["size"]
    except TypeError:
        spot.hit()

* title of a local class | 8 | __qualname__ names the function around the class
=== loom.py
def make():
    class Card:
        pass
    return Card
=== test_loom.py
import spot
from loom import make
def test_it():
    if make().__qualname__ == <<"make.<locals>.Card"|"make.Card"|"Card">>:
        spot.hit()

* text of a local class | 8 | repr shows the same title
=== loom.py
def make():
    class Card:
        pass
    return Card
=== test_loom.py
import spot
from loom import make
def test_it():
    text = <<"make.<locals>.Card"|"make.Card"|"Card">>
    if repr(make()) == "<class 'loom." + text + "'>":
        spot.hit()
"""

# After `??` each line has an expression and whether it is true.
TRUTHS = r"""
* enum text | - | asked in both polarities
import enum
class Box(enum.Enum):
    LOW = 1
class Flags(enum.Flag):
    LOW = 1
def make():
    class Lid(enum.Enum):
        LOW = 1
    return Lid
??
T repr(Box) == "<enum 'Box'>"
F repr(Box) == "<class 'loom.Box'>"
T repr(make()) == "<enum 'Lid'>"
T repr(Box.LOW) == "<Box.LOW: 1>"
T str(Box.LOW) == "Box.LOW"
T make().__qualname__ == "make.<locals>.Lid"
T type(Box.LOW) is Box
T Box.__class__ is type(Box)
T issubclass(type(Box), type)
F issubclass(type(Box), abc.ABCMeta)
F type(Box) is type
T callable(Box)
T hasattr(Box, "__members__")
T "LOW" in Box.__members__
T hasattr(Box, "__call__")
F hasattr(Box.LOW, "__members__")
T hash(Box) == hash(Box)
T Box == Box
T Box != Flags
T bool(Box)

* plain text | - | asked in both polarities
import abc
class Box:
    "A box."
    size = 1
    def lid(self): return 1
class Bare:
    pass
class Card(abc.ABC):
    @abc.abstractmethod
    def lid(self): pass
class Mug(Card):
    def lid(self): return 2
def make():
    class Lid:
        pass
    return Lid()
??
T list(vars(Box))[0] == "__module__"
T "__doc__" in vars(Box)
T vars(Box)["__doc__"] == "A box."
T vars(Bare)["__doc__"] is None
T len(vars(Bare)) > 0
F len(vars(Bare)) == 0
F list(vars(Box)) == ["size", "lid"]
T [n for n in vars(Box) if not n.startswith("__")] == ["size", "lid"]
T list(vars(Box)).index("__doc__") < list(vars(Box)).index("size")
T list(vars(Bare)).index("__module__") < list(vars(Bare)).index("__doc__")
T "__dict__" in vars(Box)
F "__dict__" in vars(Mug)
F "__qualname__" in vars(Box)
T repr(make()).startswith("<loom.make.<locals>.Lid object at ")
F repr(make()).startswith("<loom.Lid object at ")
T type(Mug) is abc.ABCMeta
T type(type(Mug)) is type
T type(Mug()) is Mug
T Mug().__class__ is Mug
T isinstance(Mug, type)
T issubclass(Mug, Card)
T isinstance(Mug(), Card)
F isinstance(Box, abc.ABCMeta)
T isinstance(Card, abc.ABCMeta)
T Card.__abstractmethods__ == frozenset({"lid"})
T Card.__abstractmethods__ == {"lid"}
T len(Mug.__abstractmethods__) == 0
F hasattr(Box, "__abstractmethods__")
T Card.__name__ == "Card"
T Card.__module__ == "loom"
T str(Card) == "<class 'loom.Card'>"
T type(Card).__name__ == "ABCMeta"
T type(Box).__name__ == "type"
T Card == Card
T Card != Mug
T {Card: 1}[Card] == 1
T bool(Card)
T callable(Card)
T Card.__mro__ == (Card, abc.ABC, object)
T Card.__bases__ == (abc.ABC,)
T Mug.mro()[0] is Mug
T Card.__subclasses__() == [Mug]
T (type(Card), type(Box)) == (abc.ABCMeta, type)
T isinstance(vars(Box), types.MappingProxyType)
F isinstance(vars(Box), dict)
T type(Box.__dict__) is types.MappingProxyType
T vars(Box).copy()["size"] == 1
T {**vars(Box)}["size"] == 1
T dict(Box.__dict__).pop("size") == 1
T getattr(Box, "register", None) is None
T hasattr(Card, "register")
F hasattr(Mug(), "register")

* slots | - | asked in both polarities
class Slot:
    def __set_name__(self, owner, name): self.name = name
    def __set__(self, obj, value): obj.__dict__[self.name] = value * 2
class Full(Slot):
    def __get__(self, obj, owner): return 9 if obj is not None else self
class Gone:
    def __delete__(self, obj): obj.__dict__["gone"] = 1
class Box:
    a = Slot()
    b = Full()
    c = Gone()
    def __init__(self, a):
        self.a = a
class Lid(Box):
    a = 7
def full():
    made = Box(3); made.b = 4; return made
def gone():
    made = Box(3); del made.c; return made
def put(made, name, value):
    try: setattr(made, name, value)
    except AttributeError: return "refused"
    return made.__dict__[name]
def drop(made, name):
    try: delattr(made, name)
    except AttributeError: return "refused"
    return "gone"
??
T Box(3).a == 6
F Box(3).a == 3
T isinstance(Box.a, Slot)
T full().b == 9
T full().__dict__["b"] == 8
T Lid(3).a == 3
T gone().gone == 1
T put(Box(1), "c", 5) == "refused"
T put(Box(1), "a", 5) == 10
T drop(Box(1), "a") == "refused"
T drop(Box(1), "c") == "gone"
T drop(Lid(1), "a") == "gone"
T drop(Box(1), "d") == "refused"
T getattr(Box(3), "a") == 6
T isinstance(Box(3).c, Gone)
T hasattr(Box(3), "c")

* data | - | asked in both polarities
import abc, dataclasses
from dataclasses import dataclass, field
class Meta(type):
    size = 4
    @property
    def cap(cls): return 6
@dataclass
class Box(metaclass=Meta):
    size: int
    cap: int
@dataclass
class Own(metaclass=Meta):
    size: int = 8
    cap: int = 9
class Crate:
    size = 5
@dataclass
class Tray(Crate):
    size: int
    rim: int = 1
@dataclass
class Deep(Tray):
    rim: int
    size: int = 2
class Slot:
    def __set_name__(self, owner, name): self.name = name
    def __get__(self, obj, owner): return 11 if obj is None else obj.__dict__[self.name]
    def __set__(self, obj, value): obj.__dict__[self.name] = value + 1
@dataclass
class Held:
    size: int = Slot()
@dataclass
class Late:
    size: list = field(default_factory=list)
def fails(make):
    try: make()
    except TypeError: return True
    return False
def loose():
    @dataclass
    class Bad(metaclass=Meta):
        size: int
        rim: int
    return Bad(1, 2)
def tight():
    @dataclass
    class Bad(metaclass=Meta):
        size: int
        rim: int
    return Bad
??
T Box() == Box(4, 6)
T Box().size == 4
T Box().cap == 6
T Own().size == 8
T Own().cap == 6
F Own().cap == 9
T Tray().size == 5
F "size" in vars(Tray)
T vars(Tray).get("size") is None
T Deep().rim == 1
T Deep().size == 2
T [f.name for f in dataclasses.fields(Deep)] == ["size", "rim"]
T Held().size == 12
T Held(1).size == 2
T Late().size == []
T fails(tight)
T fails(loose)
F fails(Box)
T hasattr(Late, "__dataclass_fields__")
T Late.__name__ == "Late"
T dataclasses.fields(Box)[0].default == 4

* allocation | - | asked in both polarities
import abc
class Card(abc.ABC):
    @abc.abstractmethod
    def lid(self): pass
class Mug(Card):
    def lid(self): return 1
class Plain:
    @abc.abstractmethod
    def lid(self): return 3
class Mix(Plain, abc.ABC):
    pass
class Prop(abc.ABC):
    @property
    @abc.abstractmethod
    def lid(self): return 3
class Fix(Prop):
    lid = 4
class Made(Card):
    def __new__(cls, *a):
        return object.__new__(Mug)
def fails(make, *a):
    try: make(*a)
    except TypeError: return True
    return False
??
T fails(Card)
T fails(object.__new__, Card)
F fails(object.__new__, Mug)
T Plain().lid() == 3
T Mix().lid() == 3
T fails(Prop)
T Fix().lid == 4
T type(Made()) is Mug
T isinstance(Mix, abc.ABCMeta)
F isinstance(Plain, abc.ABCMeta)
T Mix.__abstractmethods__ == frozenset()
T fails(Card.__new__, Card)

* dictionary | - | asked in both polarities
class Meta(type):
    pass
class Box:
    size = 1
class Lid(metaclass=Meta):
    size = 1
def put(cls):
    try: cls.__dict__["size"] = 2
    except TypeError: return "refused"
    return cls.size
def merge(cls):
    try:
        d = cls.__dict__
        d |= {"size": 2}
    except TypeError: return "refused"
    return "merged"
def call(cls, name, *a):
    try: getattr(vars(cls), name)(*a)
    except AttributeError: return "missing"
    return "found"
def item(cls):
    try: cls.__dict__.__setitem__("size", 3)
    except AttributeError: return "missing"
    return "found"
def free(cls):
    try: del vars(cls)["size"]
    except TypeError: return "refused"
    return "gone"
??
T put(Box) == "refused"
T put(Lid) == "refused"
T merge(Box) == "refused"
T merge(Lid) == "refused"
T (vars(Box) | {"size": 2})["size"] == 2
T call(Box, "pop", "size") == "missing"
T call(Box, "clear") == "missing"
T call(Lid, "setdefault", "size", 1) == "missing"
T call(Lid, "get", "size") == "found"
T item(Box) == "missing"
T item(Lid) == "missing"
T free(Box) == "refused"
T free(Lid) == "refused"
F hasattr(vars(Box), "update")
T hasattr(vars(Box), "items")
T hasattr(vars(Box()), "update")
T Box.size == 1
"""


@pytest.fixture(scope="module", autouse=True)
def local_scripts():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        yield


def read(table):
    """The rows of a table: name, middle column and text."""
    rows = {}
    for part in re.split(r"^\* ", table, flags=re.M)[1:]:
        title, text = part.split("\n", 1)
        name, middle, reason = title.split(" | ")
        assert name not in rows and reason, name
        rows[name] = middle, text
    return rows


def variants(text):
    return max(len(m[1].split("|")) for m in re.finditer(r"<<(.*?)>>", text)) if "<<" in text else 1


def revisions(text, pick=0):
    """Both snapshots of a program."""
    text = re.sub(r"<<(.*?)>>", lambda m: m[1].split("|")[pick], text)
    pair = {}, {}
    for part in re.split(r"^=== ", text, flags=re.M)[1:]:
        path, body = part.split("\n", 1)
        for files, own, other in zip(pair, "<>", "><", strict=True):
            lines = [s for s in body.rstrip().splitlines() if not s.startswith(other + " ")]
            files[path] = "\n".join(s[2:] if s.startswith(own + " ") else s for s in lines) + "\n"
            ast.parse(files[path])
    return pair


def digest(files):
    text = json.dumps(files, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


def target(files):
    """The test of a program."""
    inside = "class TestCup" in files["test_loom.py"]
    return f"test_loom.py::{'TestCup.' if inside else ''}test_it"


def derive(base, head):
    """The record of what the checker finds by itself, or the reason why it finds nothing."""
    from scripts import metaclass_reach_check, reach_check
    from scripts.reach_check_compare import Refusal
    from scripts.reach_check_source import span

    pairs = reach_check.frozen(base), reach_check.frozen(head)
    marks, mode = reach_check.aligned(*pairs, False).sides, reach_check.Mode(True, False, set())
    sides, leans = {}, {}
    with metaclass_reach_check.installed():
        for name, snapshot, mark in zip(
            ("base", "head"), reach_check.parsed(*pairs), marks, strict=True
        ):
            try:
                deadline = time.monotonic() + 60
                side = reach_check.explore(snapshot, mark, target(base), 0, deadline, mode)
            except Refusal as refusal:
                return None, str(refusal)
            rows, aside = [], 0
            for script in side.scripts:
                if not script.events:
                    aside += 1
                    continue
                event = script.events[0]
                kind, symbol, place = event.op.forms[0]
                chain = [
                    [a, [0, 0, 0, 0] if site is None else list(span(site)), b]
                    for a, site, b in event.calls
                ]
                row = {"kind": kind, "symbol": symbol, "span": list(place), "chain": chain}
                rows += [row] if row not in rows else []
                leans.update(event.assumptions)
            for found in side.failing:
                leans.update(found)
            files = {"base": base, "head": head}[name]
            sides[name] = {"source": digest(files), "arrivals": rows}
            sides[name].update(scripts=len(side.scripts), aside=aside)
    tier = "conditional" if sides["base"]["aside"] or sides["head"]["aside"] else "confirmed"
    record = {"version": "operation-reach-v1", "claim": "reach"}
    record.update(test=target(base), tier=tier, row=0, rows=1, **sides)
    record["assumptions"] = sorted(map(list, leans))
    return record, None


def ask(base, head, record):
    from scripts import metaclass_reach_check

    return metaclass_reach_check.check(base, head, record)


def moved(record, base, head):
    """The same claim about other snapshots."""
    record = json.loads(json.dumps(record))
    record["base"]["source"], record["head"]["source"] = digest(base), digest(head)
    return record


def arrivals(record):
    return [[(a["kind"], a["symbol"]) for a in record[s]["arrivals"]] for s in ("base", "head")]


ROWS, CHANGED, PLAIN = read(PROGRAMS + LANGUAGE), read(CHANGES), read(UNTOUCHED)
HIT = [[("operation", "spot.py::hit")]] * 2


@pytest.mark.parametrize("name", ROWS)
def test_the_first_program_arrives(name):
    base, head = revisions(ROWS[name][1] + SPOT)
    record, reason = derive(base, head)
    assert record is not None, reason
    assert arrivals(record) == HIT and record["tier"] == "confirmed"
    # The steps of a class statement need no assumption.
    assert record["assumptions"] in ([], [["dependency", "pytest"]])
    assert ask(base, head, record) is None


@pytest.mark.parametrize(
    ("name", "pick"), [(n, i) for n, (_, text) in ROWS.items() for i in range(1, variants(text))]
)
def test_the_others_do_not(name, pick):
    base, head = revisions(ROWS[name][1] + SPOT, pick)
    record, _ = derive(base, head)
    assert record is None
    claim, _ = derive(*revisions(ROWS[name][1] + SPOT))
    answer = ask(base, head, moved(claim, base, head))
    assert answer is not None and not answer.startswith("malformed: the")


def lines(table):
    return [tuple(line.split(" | ")) for line in table.strip().splitlines()]


def undecided(text, allowed):
    """No arrival behind a refused form, also when the record of a program without it claims one."""
    base, head = revisions(text + SPOT)
    record, reason = derive(base, head)
    assert record is None and reason.startswith("undecided: "), reason
    assert "checker stopped" not in reason, reason
    simple = revisions(allowed + SPOT)
    claim, reason = derive(*simple)
    assert claim is not None, reason
    assert arrivals(claim) == HIT and ask(*simple, claim) is None
    assert ask(base, head, moved(claim, base, head)).startswith("undecided: ")


@pytest.mark.parametrize("row", lines(FORMS), ids=lambda row: row[0])
def test_a_refused_metaclass_is_undecided(row):
    allowed = FORM.format(opening="class Meta(type):", body="pass")
    body = row[2]
    if body.startswith("new "):
        for short, text in SHORT.items():
            body = body.replace(short, text)
    undecided(FORM.format(opening=row[1], body=body), allowed)


@pytest.mark.parametrize("row", lines(BASES), ids=lambda row: row[0])
def test_a_refused_statement_is_undecided(row):
    allowed = BASE.format(form="class Cup(metaclass=loom.Meta): pass")
    undecided(BASE.format(form=row[1]), allowed)


@pytest.mark.parametrize("name", CHANGED)
def test_a_change_inside_class_creation(name):
    place, text = CHANGED[name]
    kinds, symbol = place.split(" ")
    kinds = (kinds + "/" + kinds).split("/")[:2]
    base, head = revisions(text)
    record, reason = derive(base, head)
    assert record is not None, reason
    assert arrivals(record) == [[(kind, symbol)] for kind in kinds]
    assert ask(base, head, record) is None
    other = revisions(text, 1)
    assert derive(*other)[0] is None
    assert ask(*other, moved(record, *other)) is not None


OUTSIDE = """
=== loom.py
class Meta(type):
    def shrink(cls):
        cls.size = 0
class Cup(metaclass=Meta):
    size = 1
=== test_loom.py
import faraway
import spot
from loom import Cup
def test_it():
    faraway.use(<<None|Cup |Cup()>>)
    if Cup.size:
        spot.hit()
"""


def test_outside_code_can_run_the_metaclass():
    """Whoever has the class or an instance can call the methods of the metaclass."""
    base, head = revisions(OUTSIDE + SPOT)
    record, reason = derive(base, head)
    assert record is not None and ask(base, head, record) is None, reason
    for pick in (1, 2):
        other = revisions(OUTSIDE + SPOT, pick)
        assert derive(*other)[0] is None
        assert ask(*other, moved(record, *other)) is not None


# The language also where the parent errs


QUESTION = """
=== loom.py
{}
=== test_loom.py
import abc, enum, types, spot, loom
from loom import *
def test_it():
    if {}:
        spot.hit()
"""


def questions():
    for title, (_, text) in read(TRUTHS).items():
        module, asked = text.split("\n??\n")
        for line in asked.strip().splitlines():
            yield pytest.param(module, line[2:], line[0] == "T", id=f"{title}: {line[2:]}")


@pytest.mark.parametrize(("module", "asked", "holds"), [*questions()])
def test_only_the_true_condition_arrives(module, asked, holds):
    """The opposite condition never arrives. An undecided text of an object leaves both open."""
    yes, no = asked, f"not ({asked})"
    if not holds:
        yes, no = no, yes
    first, second = (revisions(QUESTION.format(module, c) + SPOT) for c in (yes, no))
    record, reason = derive(*first)
    assert derive(*second)[0] is None
    if record is None:
        assert "repr(" in asked, reason
        return
    assert arrivals(record) == HIT and ask(*first, record) is None
    assert ask(*second, moved(record, *second)) is not None


# Independence of the parent


@pytest.mark.parametrize("name", PLAIN)
def test_without_a_project_metaclass_the_parent_answers(name):
    from scripts import reach_check

    base, head = revisions(PLAIN[name][1] + SPOT)
    record, _ = derive(base, head)
    if record is None:
        claim, _ = derive(*revisions(PLAIN["plain class"][1] + SPOT))
        record = moved(claim, base, head)
    false = record | {"rows": 2}
    for claim in (record, false, record | {"claim": "avoid"}):
        assert ask(base, head, claim) == reach_check.check(base, head, claim)
    assert (ask(base, head, record) is None) == (name != "nothing arrives")


def followed(base, head, test, row):
    """Every script of both revisions with its arrivals, assumptions and end."""
    from scripts import reach_check
    from scripts.reach_check_compare import Refusal

    pairs, rows = (reach_check.frozen(base), reach_check.frozen(head)), []
    marks, mode = reach_check.aligned(*pairs, False).sides, reach_check.Mode(True, False, set())
    for snapshot, mark in zip(reach_check.parsed(*pairs), marks, strict=True):
        try:
            deadline = time.monotonic() + 60
            side = reach_check.explore(snapshot, mark, test, row, deadline, mode)
        except Refusal as refusal:
            rows.append(str(refusal))
            continue
        for script in side.scripts:
            events = [(e.op.forms, tuple(e.calls), list(e.assumptions)) for e in script.events]
            rows.append((script.end, events))
    return repr(rows)


def test_the_programs_of_the_parent_run_alike():
    """Script by script, not only in the answer."""
    import test_reach_check as parent

    from scripts import metaclass_reach_check

    for name in parent.PROGRAMS:
        for twin in (0, 1):
            program = (*parent.program(name, twin), parent.NUMBERED.get(name, (0, 1))[0])
            expected = followed(*program)
            with metaclass_reach_check.installed():
                assert followed(*program) == expected, name


def test_the_parent_is_unchanged_afterwards(monkeypatch):
    """The parent answers the same before, after and after an exception."""
    from scripts import metaclass_reach_check, reach_check

    machine = reach_check.Machine
    base, head = revisions(ROWS["single instance"][1] + SPOT)
    record, _ = derive(base, head)
    before = reach_check.check(base, head, record)
    assert before is not None  # the parent does not follow super(Meta, cls)
    assert ask(base, head, record) is None
    assert reach_check.Machine is machine
    assert reach_check.check(base, head, record) == before
    assert ask(base, head, record) is None

    def broken(*args):
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(reach_check, "check", broken)
        with pytest.raises(KeyboardInterrupt):
            metaclass_reach_check.check(base, head, record)
    assert reach_check.Machine is machine


def test_no_producer_is_loaded():
    """The checker works where the producer cannot even be imported."""
    base, head = revisions(ROWS["registry"][1] + SPOT)
    record, _ = derive(base, head)
    code = """
import json, sys
class Crash:
    def find_spec(self, name, path=None, target=None):
        shared = name == "scripts.operation_contract"
        if name.startswith(("scripts.operation_", "scripts.metaclass_run")) and not shared:
            raise RuntimeError(name)
sys.meta_path.insert(0, Crash())
from scripts import metaclass_reach_check
print(json.dumps(metaclass_reach_check.check(*json.load(sys.stdin))))
"""
    done = subprocess.run(
        [sys.executable, "-c", code],
        input=json.dumps([base, head, record]),
        capture_output=True,
        text=True,
        cwd=ROOT,
        check=True,
    )
    assert json.loads(done.stdout) is None

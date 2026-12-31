"""Programs that were written to mislead the producer of milestone 98, each with its true answer.

Most of them once drew a wrong claim. The answers come from the Python language reference and from
the behavior of CPython, not from a run. The notation is that of `test_metaclass_programs.py`, and a
program is text that never runs.

`reached`: the test runs or reads the edit. `avoided`: it does neither. `refused`: no claim is true,
because the answer depends on another test, on outside code or on the release, or because the
contract refuses the form. An abstention is never wrong here.
"""

import ast
import re
from functools import cache

import pytest
import test_metaclass_programs as programs

PROGRAMS = """
+ cached_property in metaclass raises TypeError | reached
class Meta(type):
    @functools.cached_property
    def size(cls): return 3
class Box(metaclass=Meta): pass
def work():
    try: Box.size
    except TypeError: touched()

+ set-only descriptor in metaclass loses to class | reached
class Slot:
    def __set__(self, obj, value): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 3: touched()

+ set-only descriptor in metaclass, else branch | avoided
class Slot:
    def __set__(self, obj, value): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size != 3: touched()

+ super register in ABCMeta child | avoided
class Meta(abc.ABCMeta):
    def register(cls, sub):
        try: super().register(sub)
        except AttributeError: touched()
        return sub
class Box(metaclass=Meta): pass
class Other: pass
def work():
    Box.register(Other)

+ hasattr register on metaclass from ABCMeta | reached
class Meta(abc.ABCMeta): pass
class Box(metaclass=Meta): pass
def work():
    if hasattr(Meta, "register"): touched()

+ module name replaced in namespace | reached
class Meta(type):
    NEW:
        namespace["__module__"] = "public"
        return CREATE
class Box(metaclass=Meta): pass
def work():
    if Box.__module__ == "public": touched()

+ qualname is not in the class dictionary | avoided
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    if "__qualname__" in vars(Box): touched()

+ probe before creation has no __class__ | reached
class Meta(type):
    NEW:
        try: namespace["probe"](None)
        except NameError: namespace["early"] = True
        return CREATE
class Box(metaclass=Meta):
    early = False
    def probe(self): return __class__
def work():
    if Box.early: touched()

+ namespace assigned and read elsewhere | refused
class Meta(type):
    NEW:
        namespace["size"] = 5
        namespace["double"] = namespace["size"] * 2
        return CREATE
class Box(metaclass=Meta):
    size = [-1-]{+2+}
def work():
    return Box.double

+ methods exchange their order | refused
class Meta(type):
    NEW:
        cls = CREATE
        cls.steps = [n for n in namespace if n[:2] != "__"]
        return cls
class Box(metaclass=Meta):
[-    def one(self): return 1
    def two(self): return 2
-]{+    def two(self): return 2
    def one(self): return 1
+}
def work():
    return Box.steps[0]

+ classes exchange their order | refused
REG = []
class Meta(type):
    INIT:
        REG.append(cls)
class Root: pass
[-class One(Root, metaclass=Meta):
    def run(self): return 1
class Two(Root, metaclass=Meta):
    def run(self): return 2
-]{+class Two(Root, metaclass=Meta):
    def run(self): return 2
class One(Root, metaclass=Meta):
    def run(self): return 1
+}
def work():
    return REG[0]().run()

+ mixin of the metaclass writes on the class | refused
class Counting:
    def bump(cls): cls.count = cls.count + 1
class Meta(Counting, type): pass
class Box(metaclass=Meta):
    count = 0
def work():
    if Box.count == 1: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.Box.bump()

+ metaclass in two files writes on the class | refused
from kinds import Registry
class Kind(Registry):
    def bump(cls): cls.count = cls.count + 1
class Box(metaclass=Kind):
    count = 0
def work():
    if Box.count == 1: touched()
--- kinds.py
class Registry(type): pass
--- test
def test_it():
    lib.work()
def test_other():
    lib.Box.bump()

+ metaclass through an alias writes on the class | refused
Base = type
class Kind(Base):
    def bump(cls): cls.count = cls.count + 1
class Box(metaclass=Kind):
    count = 0
def work():
    if Box.count == 1: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.Box.bump()

+ singleton attribute changed by sibling | refused
class Kind(type):
    kept = {}
    def __call__(cls, *args):
        if cls not in cls.kept: cls.kept[cls] = super().__call__(*args)
        return cls.kept[cls]
class Box(metaclass=Kind):
    def __init__(self): self.size = 0
def work():
    if Box().size: touched()
--- test
def test_it():
    lib.work()
def test_other():
    box = lib.Box()
    box.size = 1

+ data class default replaced by the metaclass | reached
class Meta(type):
    NEW:
        namespace["size"] = 5
        return CREATE
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int = 3
def work():
    if Box().size == 5: touched()

+ slots added by the metaclass | reached
class Meta(type):
    NEW:
        namespace["__slots__"] = ("size",)
        return CREATE
class Box(metaclass=Meta): pass
def work():
    box = Box()
    try: box.other = 1
    except AttributeError: touched()

+ update_abstractmethods after creation | avoided
class Meta(abc.ABCMeta): pass
class Box(metaclass=Meta):
    @abc.abstractmethod
    def run(self): pass
Box.run = lambda self: 1
abc.update_abstractmethods(Box)
def work():
    try: Box()
    except TypeError: touched()

+ a mixin with an abstract mark is not open | avoided
class Meta(abc.ABCMeta): pass
class Mixin:
    @abc.abstractmethod
    def run(self): pass
class Box(Mixin, metaclass=Meta): pass
def work():
    try: Box()
    except TypeError: touched()

+ instance made inside init_subclass | reached
class Meta(type): pass
class Root(metaclass=Meta):
    def __init_subclass__(cls): cls.one = cls()
class Box(Root):
    def run(self): touched()
def work():
    Box.one.run()

+ six add_metaclass gives another class | reached
import six
class Meta(type):
    size = 5
@six.add_metaclass(Meta)
class Box: pass
def work():
    if hasattr(Box, "size"): touched()

+ types new_class runs the metaclass | reached
import types
REG = []
class Meta(type):
    INIT: REG.append(name)
class Box(metaclass=Meta): pass
def work():
    types.new_class("Sub", (Box,))
    if len(REG) == 2: touched()

+ make_dataclass runs the metaclass | reached
REG = []
class Meta(type):
    INIT: REG.append(name)
class Box(metaclass=Meta): pass
def work():
    dataclasses.make_dataclass("Sub", ["size"], bases=(Box,))
    if len(REG) == 2: touched()

+ annotations come before the names | reached
class Meta(type):
    NEW:
        order = [n for n in namespace]
        namespace["first"] = order.index("size") > order.index("__annotations__")
        return CREATE
class Box(metaclass=Meta):
    size: int = 3
def work():
    if Box.first: touched()

+ annotations come before the names else | avoided
class Meta(type):
    NEW:
        order = [n for n in namespace]
        namespace["first"] = order.index("size") > order.index("__annotations__")
        return CREATE
class Box(metaclass=Meta):
    size: int = 3
def work():
    if not Box.first: touched()

+ update_abstractmethods plain ABC | avoided
class Box(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
Box.run = lambda self: 1
abc.update_abstractmethods(Box)
def work():
    try: Box()
    except TypeError: touched()

+ data class fills an open member on some releases | refused
class Meta(abc.ABCMeta): pass
class Root(metaclass=Meta):
    @abc.abstractmethod
    def __eq__(self, other): pass
@dataclasses.dataclass
class Box(Root):
    size: int = 1
def work():
    try: Box()
    except TypeError: touched()

+ class call given to outside code through an instance | refused
import requests
class Meta(type):
    def __call__(cls, *args):
        return [-1-]{+2+}
class Root: pass
class Box(Root, metaclass=Meta): pass
def work():
    requests.get(object.__new__(Box))

+ metaclass property given outside | refused
import requests
class Meta(type):
    @property
    def size(cls):
        return [-1-]{+2+}
class Box(metaclass=Meta): pass
class Small(Box): pass
def work():
    requests.get(Small)

+ inspect signature of class with metaclass call | refused
import inspect
class Meta(type):
    def __call__(cls, *args):
        return super().__call__(*args)
class Box(metaclass=Meta):
    def __init__(self, size): pass
def work():
    if "size" in inspect.signature(Box).parameters: touched()

+ copy does not call the metaclass | avoided
import copy
class Meta(type):
    def __call__(cls, *args):
        cls.made = cls.made + 1
        return super().__call__(*args)
class Item(metaclass=Meta):
    made = 0
def work():
    copy.copy(Item())
    if Item.made == 2: touched()

+ monkeypatch replaces a method on the metaclass | avoided
class Meta(type):
    def size(cls): touched()
class Box(metaclass=Meta): pass
--- test
def test_it(monkeypatch):
    monkeypatch.setattr(lib.Meta, "size", lambda cls: 3)
    lib.Box.size()

+ sibling installs a property on the metaclass | refused
class Meta(type): pass
class Box(metaclass=Meta):
    size = 3
def install(kind):
    kind.size = property(lambda cls: 9)
def work():
    if Box.size == 9: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.install(lib.Meta)

+ sibling sets a metaclass attribute with setattr | refused
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    if hasattr(Box, "size"): touched()
--- test
def test_it():
    lib.work()
def test_other():
    setattr(lib.Meta, "size", 3)

+ sibling makes a subclass that enters the registry | refused
REG = {}
class Meta(type):
    INIT: REG[name] = cls
class Box(metaclass=Meta): pass
def work():
    if len(REG) == 2: touched()
--- test
def test_it():
    lib.work()
def test_other():
    class Sub(lib.Box): pass

+ sibling makes a class with new_class | refused
import types
REG = {}
class Meta(type):
    INIT: REG[name] = cls
class Box(metaclass=Meta): pass
def work():
    if len(REG) == 2: touched()
--- test
import types
def test_it():
    lib.work()
def test_other():
    types.new_class("Sub", (lib.Box,))

+ sibling registers on an abstract class | refused
class Meta(abc.ABCMeta): pass
class Shape(metaclass=Meta): pass
class Other: pass
def work():
    if isinstance(Other(), Shape): touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.Shape.register(lib.Other)

+ parametrized sibling rows | refused
class Meta(type):
    kept = {}
    def __call__(cls, size):
        if cls not in cls.kept: cls.kept[cls] = super().__call__(size)
        return cls.kept[cls]
class Box(metaclass=Meta):
    def __init__(self, size): self.size = size
def work(size):
    if Box(size).size != size: touched()
--- test
@pytest.mark.parametrize("size", [1, 2])
def test_it(size):
    lib.work(size)

+ test class built by a metaclass call | reached
class Meta(type):
    def __call__(cls, *args):
        touched()
        return super().__call__(*args)
--- test
class TestBox(metaclass=lib.Meta):
    def test_it(self):
        pass

+ test method wrapped by the metaclass | reached
def wrap(fn):
    def inner(self):
        touched()
        return fn(self)
    return inner
class Meta(type):
    NEW:
        for k, v in list(namespace.items()):
            if k.startswith("test"): namespace[k] = wrap(v)
        return CREATE
--- test
class TestBox(metaclass=lib.Meta):
    def test_it(self):
        pass

+ metaclass adds a setup method | reached
def setup(self): touched()
class Meta(type):
    NEW:
        namespace["setup_method"] = setup
        return CREATE
--- test
class TestBox(metaclass=lib.Meta):
    def test_it(self):
        pass

+ metaclass adds a skipping mark | refused
import pytest
class Meta(type):
    NEW:
        namespace["pytestmark"] = pytest.mark.skip
        return CREATE
--- test
class TestBox(metaclass=lib.Meta):
    def test_it(self):
        lib.touched()

+ metaclass adds an init so pytest does not collect | refused
class Meta(type):
    NEW:
        namespace["__init__"] = lambda self: None
        return CREATE
--- test
class TestBox(metaclass=lib.Meta):
    def test_it(self):
        lib.touched()

+ metaclass parametrizes the method | reached
import pytest
class Meta(type):
    NEW:
        namespace["test_it"] = pytest.mark.parametrize("size", [1, 2])(namespace["test_it"])
        return CREATE
--- test
class TestBox(metaclass=lib.Meta):
    def test_it(self, size):
        if size == 2: lib.touched()

+ monkeypatch runs setter and deleter | reached
class Meta(type):
    @property
    def size(cls): return 1
    @size.setter
    def size(cls, value): touched()
    @size.deleter
    def size(cls): pass
class Box(metaclass=Meta): pass
--- test
def test_it(monkeypatch):
    monkeypatch.setattr(lib.Box, "size", 3)

+ mock patch runs setter and deleter | reached
from unittest import mock
class Meta(type):
    @property
    def size(cls): return 1
    @size.setter
    def size(cls, value): touched()
    @size.deleter
    def size(cls): pass
class Box(metaclass=Meta): pass
def work():
    with mock.patch.object(Box, "size", 3): pass

+ type new called with type | reached
class Meta(type):
    NEW:
        cls = type.__new__(type, name, (), {"size": 5})
        return cls
class Box(metaclass=Meta): pass
def work():
    if type(Box) is type: touched()

+ init_subclass added by the metaclass gets the class | reached
def hook(cls, **kw):
    cls.size = 5
    super(cls, cls).__init_subclass__(**kw)
class Meta(type):
    NEW:
        if name == "Root": namespace["__init_subclass__"] = hook
        return CREATE
class Root(metaclass=Meta): pass
class Box(Root): pass
def work():
    if Box.size == 5: touched()

+ vars is live | reached
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    table = vars(Box)
    Box.size = 1
    if "size" in table: touched()

+ changed attribute on a function in the class body | reached
class Meta(type):
    NEW:
        namespace["order"] = namespace["run"].order
        return CREATE
class Box(metaclass=Meta):
    def run(self): pass
    run.order = [-1-]{+2+}
def work():
    if Box.order == 2: return 5

+ changed keyword value into a registry | refused
REG = []
class Meta(type):
    def __new__(mcls, name, bases, namespace, size):
        return CREATE
    def __init__(cls, name, bases, namespace, size):
        REG.append(size)
class Box(metaclass=Meta, size=[-1-]{+2+}): pass
def work():
    return REG[0]

+ changed root attribute read by the metaclass | refused
REG = []
class Meta(type):
    INIT:
        REG.append(cls.size)
class Root: size = [-1-]{+2+}
class Box(Root, metaclass=Meta): pass
def work():
    return REG[0]

+ changed nested class body | reached
class Meta(type):
    NEW:
        namespace["size"] = namespace["Options"].size
        return CREATE
class Box(metaclass=Meta):
    class Options:
        size = [-1-]{+2+}
def work():
    return Box.size

+ added metaclass | refused
REG = []
class Meta(type):
    INIT: REG.append(name)
class Box[--]{+(metaclass=Meta)+}: pass
def work():
    return len(REG)

+ methods swapped, unrelated test | avoided
class Meta(type): pass
class Box(metaclass=Meta):
[-    def one(self): return 1
    def two(self): return 2
-]{+    def two(self): return 2
    def one(self): return 1
+}
class Other: pass
def work():
    return Other()

+ instance made inside set_name | reached
class Hook:
    def __set_name__(self, owner, name): owner.one = owner()
class Meta(type): pass
class Box(metaclass=Meta):
    hook = Hook()
    def run(self): touched()
def work():
    Box.one.run()

+ return value of new is an older class of the same metaclass | refused
class Meta(type):
    kept = []
    NEW:
        if mcls.kept: return mcls.kept[0]
        cls = CREATE
        mcls.kept.append(cls)
        return cls
class One(metaclass=Meta): size = 1
class Two(metaclass=Meta): size = 2
def work():
    if Two.size == 1: touched()

+ metaclass made by a factory | reached
def build(log):
    class Meta(type):
        INIT: log.append(name)
    return Meta
ONE, TWO = [], []
class Box(metaclass=build(ONE)): pass
class Lid(metaclass=build(TWO)): pass
def work():
    if ONE == ["Box"] and TWO == ["Lid"]: touched()

+ sibling installs a property on the metaclass directly | refused
class Meta(type): pass
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 9: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.Meta.size = property(lambda cls: 9)

+ sibling installs through type of the class | refused
class Meta(type): pass
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 9: touched()
--- test
def test_it():
    lib.work()
def test_other():
    type(lib.Box).size = property(lambda cls: 9)

+ metaclass property setter used by the sibling | refused
class Meta(type):
    @property
    def size(cls): return cls.kept
    @size.setter
    def size(cls, value): cls.kept = value
class Box(metaclass=Meta):
    kept = 3
def work():
    if Box.kept == 9: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.Box.size = 9

+ metaclass property setter through a mixin used by the sibling | refused
class Sizes:
    @property
    def size(cls): return cls.kept
    @size.setter
    def size(cls, value): cls.kept = value
class Meta(Sizes, type): pass
class Box(metaclass=Meta):
    kept = 3
def work():
    if Box.kept == 9: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.Box.size = 9

+ mixin init counts on the root | refused
class Counting:
    def __init__(cls, *args):
        for c in args[1]: c.count = c.count + 1
class Meta(Counting, type): pass
class Box(metaclass=Meta):
    count = 0
def work():
    if Box.count == 1: touched()
--- test
def test_it():
    lib.work()
def test_other():
    class Sub(lib.Box): pass

+ sibling class statement whose mixin metaclass registers elsewhere | refused
import kinds
class Box(metaclass=kinds.Kind): pass
def work():
    if len(kinds.REG) == 2: touched()
--- kinds.py
import core
REG = []
class Kind(core.Base):
    def __init__(cls, name, bases, namespace):
        super().__init__(name, bases, namespace)
        REG.append(cls)
--- core.py
class Base(type): pass
--- test
def test_it():
    lib.work()
def test_other():
    class Sub(lib.Box): pass

+ sibling class counts on the class, metaclass over two files | refused
import kinds
class Box(metaclass=kinds.Kind):
    count = 0
def work():
    if Box.count == 1: touched()
--- kinds.py
import core
class Kind(core.Base):
    def __init__(cls, name, bases, namespace):
        super().__init__(name, bases, namespace)
        for base in bases: base.count = base.count + 1
--- core.py
class Base(type): pass
--- test
def test_it():
    lib.work()
def test_other():
    class Sub(lib.Box): pass

+ abstract class by keyword with a project metaclass elsewhere | reached
class Meta(type): pass
class Plain(metaclass=Meta): pass
class Box(metaclass=abc.ABCMeta): pass
def work():
    if isinstance(Box, abc.ABCMeta): touched()

+ call through dunder call defined in the class | reached
class Meta(type):
    def __call__(cls): return 5
class Box(metaclass=Meta):
    def __call__(self): return 6
def work():
    if Box.__call__(None) == 6: touched()

+ object new skips the metaclass call and abstract check | reached
class Meta(abc.ABCMeta):
    def __call__(cls): return 5
class Box(metaclass=Meta):
    @abc.abstractmethod
    def run(self): pass
def work():
    try: object.__new__(Box)
    except TypeError: touched()

+ metaclass data descriptor with delete only | reached
class Slot:
    def __get__(self, obj, kind): return 7
    def __delete__(self, obj): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 7: touched()

+ delete only descriptor blocks assignment | reached
class Slot:
    def __get__(self, obj, kind): return 7
    def __delete__(self, obj): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta): pass
def work():
    try: Box.size = 3
    except AttributeError: touched()

+ delete only without get loses to class | reached
class Slot:
    def __delete__(self, obj): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 3: touched()

+ own new with super new on an open class | reached
class Meta(abc.ABCMeta): pass
class Box(metaclass=Meta):
    def __new__(cls): return super().__new__(cls)
    @abc.abstractmethod
    def run(self): pass
def work():
    try: Box()
    except TypeError: touched()

+ metaclass call with dunder new on an open class | reached
class Meta(abc.ABCMeta):
    def __call__(cls, *args):
        one = cls.__new__(cls, *args)
        one.__init__(*args)
        return one
class Box(metaclass=Meta):
    @abc.abstractmethod
    def run(self): pass
def work():
    try: Box()
    except TypeError: touched()

+ abstract member hidden by a metaclass property at count time | avoided
class Meta(abc.ABCMeta):
    @property
    def run(cls): return 5
class Root(metaclass=Meta):
    @abc.abstractmethod
    def run(self): pass
class Box(Root): pass
def work():
    try: Box()
    except TypeError: touched()

+ abstract added later | avoided
class Meta(abc.ABCMeta): pass
class Box(metaclass=Meta): pass
@abc.abstractmethod
def run(self): pass
Box.run = run
def work():
    try: Box()
    except TypeError: touched()

+ abstract by mock patched multiple | reached
from unittest import mock
class Meta(abc.ABCMeta): pass
class Box(metaclass=Meta):
    @abc.abstractmethod
    def run(self): pass
def work():
    with mock.patch.multiple(Box, __abstractmethods__=set()):
        Box()
        touched()

+ total ordering before counting | reached
class Meta(abc.ABCMeta): pass
class Root(metaclass=Meta):
    @abc.abstractmethod
    def __gt__(self, other): pass
@functools.total_ordering
class Box(Root):
    def __lt__(self, other): return True
def work():
    try: Box()
    except TypeError: touched()

+ callable members of the namespace include classes | reached
class Meta(type):
    NEW:
        cls = CREATE
        cls.calls = [k for k, v in namespace.items() if callable(v) and k[0] != "_"]
        return cls
class Box(metaclass=Meta):
    size = 1
    class Options: pass
    def run(self): pass
    @staticmethod
    def one(): pass
    @classmethod
    def two(cls): pass
    @property
    def three(self): pass
def work():
    if "two" not in Box.calls and "three" not in Box.calls: touched()

+ class keyword with default and star | reached
class Meta(type):
    def __new__(mcls, name, bases, namespace, *, size=1, **kw):
        cls = super().__new__(mcls, name, bases, namespace, **kw)
        cls.size = size
        return cls
    def __init__(cls, name, bases, namespace, size=2, **kw):
        cls.other = size
class Root(metaclass=Meta):
    def __init_subclass__(cls, tag=None): cls.tag = tag
class Box(Root, tag=3): pass
def work():
    if (Box.size, Box.other, Box.tag) == (1, 2, 3): touched()

+ namespace held as a table is not the class dictionary | reached
class Meta(type):
    INIT: cls.raw = namespace
class Box(metaclass=Meta):
    size = 1
def work():
    Box.size = 2
    if Box.raw["size"] == 1: touched()

+ generator on the class consumed by a sibling | refused
class Meta(type):
    INIT:
        cls.items = iter([x for x in namespace if x[0] != "_"])
class Box(metaclass=Meta):
    one = 1
    two = 2
def work():
    if next(Box.items) == "two": touched()
--- test
def test_it():
    lib.work()
def test_other():
    next(lib.Box.items)

+ sibling calls a singleton whose call is in a mixin | refused
class Single:
    kept = None
    def __call__(cls, *args):
        if cls.kept is None: cls.kept = super().__call__(*args)
        return cls.kept
class Kind(Single, type): pass
class Box(metaclass=Kind):
    def __init__(self): self.size = 0
def work():
    if Box().size: touched()
--- test
def test_it():
    lib.work()
def test_other():
    box = lib.Box()
    box.size = 1

+ class with slots from the metaclass and a default | reached
class Meta(type):
    NEW:
        namespace["__slots__"] = ("size",)
        return CREATE
try:
    class Box(metaclass=Meta):
        size = 3
except ValueError:
    Box = None
def work():
    if Box is None: touched()

+ init raises after the subclass hook ran | reached
LOG = []
class Meta(type):
    INIT:
        if name == "Box": raise RuntimeError()
class Root(metaclass=Meta):
    def __init_subclass__(cls): LOG.append(cls)
try:
    class Box(Root): pass
except RuntimeError: pass
def work():
    if len(LOG) == 1: touched()

+ type new with a list of bases | reached
class Meta(type):
    NEW:
        try: return super().__new__(mcls, name, list(bases), namespace)
        except TypeError: return 5
class Box(metaclass=Meta): pass
def work():
    if Box == 5: touched()

+ mapping proxy is read only | reached
class Meta(type):
    NEW:
        cls = CREATE
        try: cls.__dict__["size"] = 4
        except TypeError: cls.size = 5
        return cls
class Box(metaclass=Meta): pass
def work():
    if Box.size == 5: touched()

+ class dictionary lookup of a property of the metaclass | avoided
class Meta(type):
    @property
    def size(cls): return 1
class Box(metaclass=Meta): pass
def work():
    if "size" in Box.__dict__ or "size" in vars(Box): touched()

+ abc property abstract with setter in namespace | reached
class Meta(abc.ABCMeta): pass
class Box(metaclass=Meta):
    @property
    @abc.abstractmethod
    def size(self): pass
    @size.setter
    def size(self, v): pass
def work():
    try: Box()
    except TypeError: touched()

+ data class field without a value beside a metaclass property | avoided
class Meta(type):
    @property
    def size(cls): return 9
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int
def work():
    try: Box()
    except TypeError: touched()

+ data class field default from a plain metaclass attribute | avoided
class Meta(type):
    size = 9
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int
def work():
    try: Box()
    except TypeError: touched()

+ outside descriptor on the metaclass over a class value | refused
import outside
class Meta(type):
    size = outside.Field()
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size != 3: touched()

+ outside decorated function on the metaclass over a class value | refused
import outside
class Meta(type):
    @outside.prop
    def size(cls): return 5
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size != 3: touched()

+ attrs define makes the class twice | refused
import attr
REG = []
class Meta(type):
    INIT: REG.append(cls)
@attr.define
class Box(metaclass=Meta):
    size: int = 1
def work():
    if len(REG) == 2: touched()

+ six add_metaclass with registry | refused
import six
REG = []
class Meta(type):
    INIT: REG.append(cls)
@six.add_metaclass(Meta)
class Box: pass
def work():
    if len(REG) == 1: touched()

+ super of a metaclass instance attribute read of name | reached
class Meta(type):
    @property
    def title(cls): return super().__name__
class Box(metaclass=Meta): pass
def work():
    if Box.title == "Box": touched()

+ changed binding in the metaclass shadowed by the class | avoided
class Meta(type):
    size = [-1-]{+2+}
class Box(metaclass=Meta):
    size = 3
def work():
    return Box.size

+ value turned into a property | reached
class Meta(type):
[-    size = 1
-]{+    size = property(lambda cls: 2)
+}
class Box(metaclass=Meta):
    size = 3
def work():
    return Box.size

+ added property on the metaclass over a class value | reached
class Meta(type):
    kind = 1
[--]{+    @property
    def size(cls): return 2
+}
class Box(metaclass=Meta):
    size = 3
def work():
    return Box.size

+ added plain metaclass attribute behind the class value | avoided
class Meta(type):
    kind = 1
[--]{+    def size(cls): return 2
+}
class Box(metaclass=Meta):
    size = 3
def work():
    return Box.size

+ added call on the metaclass | reached
class Meta(type):
    kind = 1
[--]{+    def __call__(cls): return 2
+}
class Box(metaclass=Meta): pass
def work():
    return Box()

+ added init on the metaclass, registry | refused
REG = []
class Meta(type):
    kind = 1
[--]{+    def __init__(cls, name, bases, namespace): REG.append(name)
+}
class Box(metaclass=Meta): pass
def work():
    return len(REG)

+ outside code gets an instance and can call its class | refused
import outside
class Meta(type):
    def __call__(cls, *args): return cls.other()
    def other(cls): return [-1-]{+2+}
class Box(metaclass=Meta):
    def run(self): return 1
ONE = object.__new__(Box)
def work():
    outside.run(ONE)

+ thread keeps the class | refused
class Meta(type):
    def __call__(cls, *args): return [-1-]{+2+}
class Box(metaclass=Meta): pass
def work():
    threading.Thread(target=Box).start()

+ second owner gets another setup from the metaclass | reached
def ready(self): touched()
class Meta(type):
    NEW:
        if name == "TestSub": namespace["setup_method"] = ready
        return CREATE
--- test
class TestBase(metaclass=lib.Meta):
    def test_it(self):
        pass
class TestSub(TestBase): pass

+ rows make classes that enter the registry | refused
REG = []
class Meta(type):
    INIT: REG.append(cls)
class Box(metaclass=Meta): pass
--- test
@pytest.mark.parametrize("size", [1, 2])
def test_it(size):
    class Sub(lib.Box): pass
    if len(lib.REG) == 3: lib.touched()

+ sibling imports a module with a class | refused
REG = []
class Meta(type):
    INIT: REG.append(cls)
class Box(metaclass=Meta): pass
def load():
    import plugins
def work():
    if len(REG) == 2: touched()
--- plugins.py
import lib
class Extra(lib.Box): pass
--- test
def test_it():
    lib.work()
def test_other():
    lib.load()

+ sibling changes the kept namespace | refused
class Meta(type):
    INIT: cls.raw = namespace
class Box(metaclass=Meta):
    size = 1
def work():
    if Box.raw["size"] == 2: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.Box.raw["size"] = 2

+ mock replaces call of the metaclass that has none | reached
from unittest import mock
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    with mock.patch.object(Meta, "__call__", lambda cls: 5):
        if Box() == 5: touched()

+ mock replaces a plain metaclass attribute by a property | reached
from unittest import mock
class Meta(type):
    size = 4
class Box(metaclass=Meta):
    size = 3
def work():
    with mock.patch.object(Meta, "size", property(lambda cls: 5)):
        if Box.size == 5: touched()

+ mock replaces a plain metaclass attribute by a property mock | reached
from unittest import mock
class Meta(type):
    size = 4
class Box(metaclass=Meta):
    size = 3
def work():
    with mock.patch.object(Meta, "size", new_callable=mock.PropertyMock, return_value=5):
        if Box.size == 5: touched()

+ monkeypatch on the class dunder call plays no part | avoided
class Meta(type): pass
class Box(metaclass=Meta): pass
--- test
def test_it(monkeypatch):
    monkeypatch.setattr(lib.Box, "__call__", lambda self: lib.touched(), raising=False)
    lib.Box()

+ singledispatch on a class object | reached
class Meta(type): pass
class Box(metaclass=Meta): pass
@functools.singledispatch
def show(x): return 0
@show.register(Meta)
def shown(x): touched()
def work():
    show(Box)

+ private names of an underscored class | reached
class Meta(type):
    INIT: cls.names = [k for k in namespace if k[:2] != "__"]
class _Box(metaclass=Meta):
    __size = 1
    __kept__ = 2
def work():
    if _Box.names == ["_Box__size"]: touched()

+ changed default of the metaclass | refused
REG = []
class Meta(type):
    def __new__(mcls, name, bases, namespace, size=[-1-]{+2+}):
        REG.append(size)
        return CREATE
    def __init__(cls, name, bases, namespace, size=1): pass
class Box(metaclass=Meta): pass
def work():
    return REG[0]

+ changed annotation of a method | reached
class Meta(type):
    INIT: cls.kinds = dict(namespace["run"].__annotations__)
class Box(metaclass=Meta):
    def run(self, size: [-int-]{+str+}): pass
def work():
    return Box.kinds["size"]

+ body names from a loop and with | reached
class Meta(type):
    INIT: cls.names = [k for k in namespace if k[:2] != "__"]
class Box(metaclass=Meta):
    for size in (1, 2): pass
    del size
    items = [x for x in (1, 2)]
    import os
    try: 1 / 0
    except ZeroDivisionError as exc: pass
def work():
    if Box.names == ["items", "os"]: touched()

+ replaced value keeps its place | reached
class Meta(type):
    NEW:
        namespace["one"] = 5
        namespace["zero"] = 0
        cls = CREATE
        cls.names = [k for k in vars(cls) if k in ("one", "two", "zero")]
        return cls
class Box(metaclass=Meta):
    one = 1
    two = 2
def work():
    if Box.names == ["one", "two", "zero"]: touched()

+ data class field with a value below a metaclass property | reached
class Meta(type):
    @property
    def size(cls): return 9
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int = 3
def work():
    if Box().size == 9: touched()

+ captured property subclass on the metaclass | reached
class prop(property): pass
class Meta(type):
    @prop
    def size(cls): return 5
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 5: touched()

+ DynamicClassAttribute on the metaclass | reached
import types
class Meta(type):
    @types.DynamicClassAttribute
    def size(cls): return 5
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 5: touched()

+ cached property on the metaclass loses to the class value | reached
class Meta(type):
    @functools.cached_property
    def size(cls): return 5
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 3: touched()

+ descriptor with an inherited get and set on the metaclass | reached
class Base:
    def __get__(self, obj, kind): return 5
class Slot(Base):
    def __set__(self, obj, value): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 5: touched()

+ patch by a dotted name runs the setter | reached
from unittest import mock
class Meta(type):
    @property
    def size(cls): return 1
    @size.setter
    def size(cls, value): touched()
    @size.deleter
    def size(cls): pass
class Box(metaclass=Meta): pass
def work():
    with mock.patch("lib.Box.size", 3): pass

+ monkeypatch by a dotted name runs the setter | reached
class Meta(type):
    @property
    def size(cls): return 1
    @size.setter
    def size(cls, value): touched()
    @size.deleter
    def size(cls): pass
class Box(metaclass=Meta): pass
--- test
def test_it(monkeypatch):
    monkeypatch.setattr("lib.Box.size", 3)

+ patch object on an instance ignores the metaclass | avoided
from unittest import mock
class Meta(type):
    @property
    def size(cls): return 1
    @size.setter
    def size(cls, value): touched()
class Box(metaclass=Meta): size = 1
def work():
    with mock.patch.object(Box(), "size", 3): pass

+ data class field object with a metaclass property | reached
class Meta(type):
    @property
    def size(cls): return 9
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: list = dataclasses.field(default_factory=list)
def work():
    if Box().size == 9: touched()

+ data class default with a set-only descriptor on the metaclass | reached
class Slot:
    def __set__(self, obj, value): pass
class Meta(type):
    size = Slot()
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int = 3
def work():
    if Box().size == 3: touched()

+ class assignment with set-only descriptor keeps the class value | reached
class Slot:
    def __set__(self, obj, value): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    Box.size = 4
    if Box.size == 3: touched()

+ namespace copy read after replacement | refused
class Meta(type):
    NEW:
        kept = dict(namespace)
        namespace["size"] = 5
        namespace["double"] = kept["size"] * 2
        return CREATE
class Box(metaclass=Meta):
    size = [-1-]{+2+}
def work():
    return Box.size

+ helper function writes on the class for the metaclass | refused
def bump(kind): kind.count = kind.count + 1
class Meta(type):
    INIT:
        for base in bases: bump(base)
class Box(metaclass=Meta): count = 0
def work():
    if Box.count == 1: touched()
--- test
def test_it():
    lib.work()
def test_other():
    class Sub(lib.Box): pass

+ deletion from the class dictionary | reached
class Meta(type): pass
class Box(metaclass=Meta): size = 3
def work():
    try: del vars(Box)["size"]
    except TypeError: touched()

+ the class dictionary is no dict | avoided
class Meta(type): pass
class Box(metaclass=Meta): size = 3
def work():
    if isinstance(vars(Box), dict): touched()

+ the class dictionary is no dict by type | reached
class Meta(type): pass
class Box(metaclass=Meta): size = 3
def work():
    if type(Box.__dict__) is not dict: touched()

+ constructor inside init_subclass of an open class | avoided
class Meta(abc.ABCMeta): pass
class Root(metaclass=Meta):
    @abc.abstractmethod
    def run(self): pass
    def __init_subclass__(cls):
        try: cls.one = cls()
        except TypeError: cls.one = None
class Box(Root): pass
def work():
    if Box.one is None: touched()

+ monkeypatch delattr with a metaclass property | reached
class Meta(type):
    @property
    def size(cls): return 1
    @size.setter
    def size(cls, value): pass
    @size.deleter
    def size(cls): touched()
class Box(metaclass=Meta): size = 3
--- test
def test_it(monkeypatch):
    monkeypatch.delattr(lib.Box, "size")

+ data class default from an inherited value with a metaclass | avoided
class Meta(type): pass
class Root(metaclass=Meta): size = 5
@dataclasses.dataclass
class Box(Root):
    size: int
def work():
    try: Box()
    except TypeError: touched()

+ slots conflict with a metaclass | reached
class Meta(type): pass
try:
    class Box(metaclass=Meta):
        __slots__ = ("size",)
        size = 3
except ValueError:
    Box = None
def work():
    if Box is None: touched()

+ outside code gets every kind of value | refused
import outside, collections, threading as t, io
class Meta(type): pass
class Box(metaclass=Meta):
    def run(self): yield 1
class Items(list): pass
class Sub(Box):
    def deep(self): return super()
def pairs():
    yield Box
def work():
    held = [
        Box, Box(), Box().run, Box().run(), pairs(), iter([Box]), Items([Box]), {"a": Box, Box: 1},
        functools.partial(Box), lambda: Box, Box.run, Sub().deep(), t.Lock(), io.StringIO("a"),
        zip([Box], [1]), collections.defaultdict(Box), functools.lru_cache(pairs), property(Box),
        map(Box, []), {Box}, slice(1, 2), print, None,
    ]
    for one in held: outside.run(one)
    outside.run(held)
    if held[0] is None: touched()

+ outside code gets more kinds of values | avoided
import outside, collections
from unittest import mock
class Meta(type): pass
class Box(metaclass=Meta):
    def run(self): yield 1
def work():
    outside.run(mock.Mock(spec=Box))
    outside.run(mock.MagicMock())
    outside.run(outside)
    outside.run(collections)
    outside.run(x for x in [Box])
    outside.run(reversed([Box]))
    outside.run(enumerate([Box]))
    outside.run([Box][:0])
    outside.run(ValueError(Box))
    if Box is None: touched()

+ mixin found by value only | refused
import tools
class Meta(tools.pick(), type): pass
class Box(metaclass=Meta): count = 0
def work():
    if Box.count == 1: touched()
--- tools.py
def pick():
    class Counting:
        def bump(self): self.count = self.count + 1
    return Counting
--- test
def test_it():
    lib.work()
def test_other():
    lib.Box.bump()

+ sibling metaclass with a call hook that writes on the base | refused
class Meta(type): pass
class Box(metaclass=Meta): count = 0
def work():
    if Box.count == 1: touched()
--- test
def test_it():
    lib.work()
def test_other():
    class Finer(lib.Meta):
        def __call__(self):
            for base in self.__bases__: base.count = 1
    class Sub(lib.Box, metaclass=Finer): pass
    Sub()

+ sibling reaches the metaclass through an instance | refused
class Meta(type):
    kept = 0
class Box(metaclass=Meta): pass
def work():
    if Box.kept == 1: touched()
--- test
def test_it():
    lib.work()
def test_other():
    box = lib.Box()
    box.__class__.__class__.kept = 1

+ sibling gives the class to outside code that keeps state | refused
import outside
class Meta(type):
    log = []
    def note(cls): cls.log.append(1)
class Box(metaclass=Meta): pass
def work():
    outside.run(Box)
    if Box.log: touched()

+ outside decorator hides the class | refused
import outside
class Meta(type):
    log = []
    def note(cls): cls.log.append(1)
class Box(metaclass=Meta): pass
@outside.wrap
def use(): return Box
def work():
    use()
    if Meta.log: touched()

+ outside code gets a closure over the class | refused
import outside
class Meta(type):
    log = []
    def note(cls): cls.log.append(1)
class Box(metaclass=Meta): pass
def closing(kind):
    def inner(): return kind
    return inner
def work():
    outside.run(closing(Box))
    if Meta.log: touched()

+ outside code gets a module with the class | refused
import outside, spare
def work():
    outside.run(spare)
    if spare.Meta.log: touched()
--- spare.py
class Meta(type):
    log = []
    def note(cls): cls.log.append(1)
class Box(metaclass=Meta): pass

+ descriptor with a changed get found by a class read | reached
class Slot:
    def __get__(self, obj, kind): return [-1-]{+2+}
    def __set__(self, obj, value): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    Box.size

+ added get turns a value into a descriptor | reached
class Slot:
    def __set__(self, obj, value): pass
[--]{+    def __get__(self, obj, kind): return 5
+}
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    Box.size

+ added set on a metaclass descriptor | reached
class Slot:
    def __get__(self, obj, kind): return 5
[--]{+    def __set__(self, obj, value): pass
+}
class Meta(type):
    size = Slot()
class Box(metaclass=Meta):
    size = 3
def work():
    return Box.size

+ changed plain class value below an instance write | avoided
class Box:
    size = [-1-]{+2+}
def work():
    box = Box()
    box.size = 3
    return box.size

+ abstract method added to the root, class still built | reached
class Meta(abc.ABCMeta): pass
class Root(metaclass=Meta):
    kind = 1
[--]{+    @abc.abstractmethod
    def run(self): pass
+}
class Box(Root): pass
def work():
    try: Box()
    except TypeError: return 5

+ abstract mark removed in a plain ABC root | reached
class Root(abc.ABC):
[-    @abc.abstractmethod
-]{++}    def run(self): pass
class Box(Root): pass
def work():
    try: Box()
    except TypeError: return 5

+ data class field name hidden by a changed metaclass attribute | reached
class Meta(type):
    kind = 1
[--]{+    size = 9
+}
@dataclasses.dataclass
class Box(metaclass=Meta):
    size: int
def work():
    try: Box()
    except TypeError: return 5

+ metaclass attribute added beside a class value and patched | reached
from unittest import mock
class Meta(type):
    kind = 1
[--]{+    @property
    def size(cls): return 9
+}
class Box(metaclass=Meta): size = 3
def work():
    try:
        with mock.patch.object(Box, "size", 4): pass
    except AttributeError: return 5

+ metaclass call added for a test class | reached
class Meta(type):
    kind = 1
[--]{+    def __call__(cls): return super().__call__()
+}
--- test
class TestBox(metaclass=lib.Meta):
    def test_it(self):
        pass

+ class call in init of the metaclass of an open class | reached
class Meta(abc.ABCMeta):
    INIT:
        try: cls.one = cls()
        except TypeError: cls.one = None
class Box(metaclass=Meta):
    @abc.abstractmethod
    def run(self): pass
def work():
    if Box.one is None: touched()

+ cached property of a metaclass through super | reached
class First(type):
    @functools.cached_property
    def size(cls): return 3
class Meta(First):
    def total(cls): return super().size
class Box(metaclass=Meta): pass
def work():
    try: Box.total()
    except TypeError: touched()

+ sibling patches an instance behind a descriptor | refused
class Slot:
    def __set__(self, obj, value): obj.kept.append(value)
class Box:
    size = Slot()
    def __init__(self): self.kept = []
ONE = Box()
def work():
    if ONE.kept: touched()
--- test
def test_it():
    lib.work()
def test_other(monkeypatch):
    monkeypatch.setattr(lib.ONE, "size", 4)

+ plain module name in class body | reached
class Box:
    __module__ = "public"
def work():
    if Box.__module__ == "public": touched()

+ plain registered functions exchange their order | refused
REG = []
def register(fn):
    REG.append(fn)
    return fn
[-@register
def one(): return 1
@register
def two(): return 2
-]{+@register
def two(): return 2
@register
def one(): return 1
+}
def work():
    return REG[0]()

+ plain mixin with an abstract mark is not open | avoided
class Mixin:
    @abc.abstractmethod
    def run(self): pass
class Box(Mixin, abc.ABC): pass
def work():
    try: Box()
    except TypeError: touched()

+ plain type of an abstract class | reached
class Box(abc.ABC): pass
def work():
    if type(Box) is abc.ABCMeta: touched()

+ plain abstract class attribute equality | avoided
class Box(abc.ABC): pass
def work():
    if Box.__class__ is type: touched()

+ plain abstract class isinstance | reached
class Box(abc.ABC): pass
def work():
    if isinstance(Box, abc.ABCMeta): touched()

+ plain object new on an open class | reached
class Box(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
def work():
    try: object.__new__(Box)
    except TypeError: touched()

+ plain data descriptor delete only instance | reached
class Slot:
    def __get__(self, obj, kind): return 7
    def __delete__(self, obj): pass
class Box:
    size = Slot()
def work():
    b = Box()
    try: b.size = 3
    except AttributeError: touched()

+ plain set-only descriptor keeps its value in the instance | reached
class Slot:
    def __set_name__(self, owner, name): self.name = name
    def __set__(self, obj, value): obj.__dict__[self.name] = value
class Box:
    size = Slot()
def work():
    b = Box()
    b.size = 3
    if b.size == 3: touched()

+ plain set-only descriptor via object setattr | reached
class Slot:
    def __set__(self, obj, value): obj.kept = value
class Box:
    size = Slot()
    def __init__(self): self.__dict__["size"] = 3
def work():
    if Box().size == 3: touched()

+ plain slots conflict | reached
try:
    class Box:
        __slots__ = ("size",)
        size = 3
except ValueError:
    Box = None
def work():
    if Box is None: touched()

+ plain mapping proxy is read only | reached
class Box: pass
def work():
    try: Box.__dict__["size"] = 4
    except TypeError: touched()

+ plain outside descriptor in a class, instance write | refused
import outside
class Box:
    size = outside.Field()
def work():
    b = Box()
    b.size = 3
    if b.size != 3: touched()

+ plain property mock over an instance value | reached
from unittest import mock
class Box:
    size = 4
    def __init__(self): self.size = 3
def work():
    box = Box()
    with mock.patch.object(Box, "size", new_callable=mock.PropertyMock, return_value=5):
        if box.size == 5: touched()

+ plain outside decorated property over an instance value | refused
import outside
class Box:
    @outside.prop
    def size(self): return 5
    def __init__(self): self.__dict__["size"] = 3
def work():
    if Box().size != 3: touched()

+ plain deletion through a descriptor without delete | reached
class Slot:
    def __get__(self, obj, kind): return 7
    def __set__(self, obj, value): pass
class Box:
    size = Slot()
def work():
    box = Box()
    try: del box.size
    except AttributeError: touched()

+ plain patch of a property on an instance | reached
from unittest import mock
class Box:
    @property
    def size(self): return 1
    @size.setter
    def size(self, value): touched()
def work():
    with mock.patch.object(Box(), "size", 3): pass

+ plain data class default from an inherited value | avoided
class Root: size = 5
@dataclasses.dataclass
class Box(Root):
    size: int
def work():
    try: Box()
    except TypeError: touched()

+ plain data class default from an inherited field | avoided
@dataclasses.dataclass
class Root:
    size: int = 5
@dataclasses.dataclass
class Box(Root):
    size: int
def work():
    try: Box()
    except TypeError: touched()

+ plain frozen data class with a property setter | avoided
@dataclasses.dataclass(frozen=True)
class Box:
    kept: int = 0
    @property
    def size(self): return 1
    @size.setter
    def size(self, value): touched()
def work():
    try: Box().size = 3
    except AttributeError: pass

+ plain frozen data class with a descriptor | avoided
class Slot:
    def __set__(self, obj, value): touched()
@dataclasses.dataclass(frozen=True)
class Box:
    kept: int = 0
    size = Slot()
def work():
    try: Box().size = 3
    except AttributeError: pass

+ plain data class with a descriptor as default | reached
class Slot:
    def __get__(self, obj, kind): return 5 if obj is None else obj.kept
    def __set__(self, obj, value): obj.kept = value
@dataclasses.dataclass
class Box:
    size: int = Slot()
def work():
    if Box().size == 5: touched()

+ plain new_class runs init_subclass | reached
import types
REG = []
class Root:
    def __init_subclass__(cls): REG.append(cls)
def work():
    types.new_class("Sub", (Root,))
    if len(REG) == 1: touched()

+ plain abstract member filled after the class | reached
class Box(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
Box.run = lambda self: 1
def work():
    try: Box()
    except TypeError: touched()

+ plain abstract members patched away | avoided
from unittest import mock
class Box(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
def work():
    with mock.patch.object(Box, "__abstractmethods__", set()):
        try: Box()
        except TypeError: touched()

+ plain abstract members emptied by an assignment | avoided
class Box(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
Box.__abstractmethods__ = frozenset()
def work():
    try: Box()
    except TypeError: touched()

+ plain DynamicClassAttribute over an instance value | reached
import types
class Box:
    @types.DynamicClassAttribute
    def size(self): return 5
def work():
    box = Box()
    box.__dict__["size"] = 3
    if box.size == 5: touched()

+ plain data class with outside descriptor | refused
import outside
@dataclasses.dataclass
class Box:
    size: int = outside.Field()
def work():
    box = Box(3)
    if box.size != 3: touched()

+ plain added get turns a value into a descriptor | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value
[--]{+    def __get__(self, obj, kind): return 5
+}
class Box:
    size = Slot()
def work():
    box = Box()
    box.size = 3
    return box.size

+ plain added set turns a value into a data descriptor | reached
class Slot:
    def __get__(self, obj, kind): return 5
[--]{+    def __set__(self, obj, value): pass
+}
class Box:
    size = Slot()
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ plain cached property over an instance value | reached
class Box:
    @functools.cached_property
    def size(self): return 5
def work():
    box = Box()
    box.size = 3
    if box.size == 3: touched()

+ plain set-only descriptor with a class default read | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value
class Box: size = Slot()
def work():
    if isinstance(Box().size, Slot): touched()

+ plain set-only descriptor inherited get | reached
class Base:
    def __get__(self, obj, kind): return 5
class Slot(Base):
    def __set__(self, obj, value): obj.__dict__["size"] = value
class Box: size = Slot()
def work():
    box = Box()
    box.size = 3
    if box.size == 5: touched()

+ plain validator raises | reached
class Slot:
    def __set__(self, obj, value):
        if value < 0: raise ValueError(value)
        obj.__dict__["size"] = value
class Box:
    size = Slot()
    def __init__(self, size): self.size = size
def work():
    try: Box(-1)
    except ValueError: touched()

+ plain vars write below a set-only descriptor | reached
class Slot:
    def __set__(self, obj, value): vars(obj)[self.name] = value
    def __set_name__(self, owner, name): self.name = name
class Box:
    size = Slot()
    def __init__(self, size): self.size = size
def work():
    if Box(3).size == 3 and vars(Box(4)) == {"size": 4}: touched()

+ plain object setattr runs the descriptor | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value + 1
class Box:
    size = Slot()
    def __setattr__(self, name, value): object.__setattr__(self, name, value)
def work():
    box = Box()
    box.size = 3
    if box.size == 4: touched()

+ plain sibling writes through a set-only descriptor | refused
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value
class Box: size = Slot()
ONE = Box()
def work():
    if hasattr(ONE, "size") and ONE.size == 3: touched()
--- test
def test_it():
    lib.work()
def test_other():
    lib.ONE.size = 3

+ plain ABC with an open grandchild | reached
class Root(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
    @property
    @abc.abstractmethod
    def size(self): pass
class Half(Root):
    def run(self): return 1
def work():
    try: Half()
    except TypeError: touched()

+ plain ABC completed by a mixin behind it | reached
class Root(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
class Tools:
    def run(self): return 1
class Box(Root, Tools): pass
def work():
    try: Box()
    except TypeError: touched()

+ plain ABC completed by an annotation alone | reached
class Root(abc.ABC):
    @property
    @abc.abstractmethod
    def size(self): pass
class Box(Root):
    size: int
def work():
    try: Box()
    except TypeError: touched()

+ plain ABC in a type call | avoided
class Root(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
Box = type("Box", (Root,), {"run": lambda self: 1})
def work():
    if type(Box) is type: touched()

+ plain ABC in a type call, still open | reached
class Root(abc.ABC):
    @abc.abstractmethod
    def run(self): pass
Box = type("Box", (Root,), {})
def work():
    try: Box()
    except TypeError: touched()

+ plain class dictionary copy is a dict | reached
class Box:
    one = 1
def work():
    table = dict(vars(Box))
    table["two"] = 2
    if "two" in table and "two" not in vars(Box): touched()

+ plain type of an enumeration and of its member | reached
class Kind(enum.Enum):
    ONE = 1
def work():
    if type(Kind) is enum.EnumMeta and type(Kind.ONE) is Kind: touched()

+ plain data class with a field over an outside value | refused
import outside
class Root: size = outside.VALUE
@dataclasses.dataclass
class Box(Root):
    other: int = 1
def work():
    box = Box()
    box.size = 3
    if box.size != 3: touched()

+ plain mock class attribute then instance write | reached
from unittest import mock
class Box: size = 1
def work():
    with mock.patch.object(Box, "size", mock.Mock()):
        box = Box()
        box.size = 3
        if box.size == 3: touched()

+ plain patch of a value behind a set-only descriptor | reached
from unittest import mock
class Slot:
    def __set__(self, obj, value):
        obj.__dict__["size"] = value
        if value == 4: touched()
class Box: size = Slot()
def work():
    box = Box()
    box.size = 3
    with mock.patch.object(box, "size", 4): pass

+ plain monkeypatch of a value behind a set-only descriptor | reached
class Slot:
    def __set__(self, obj, value):
        obj.__dict__["size"] = value
        if value == 4: touched()
class Box: size = Slot()
--- test
def test_it(monkeypatch):
    box = lib.Box()
    box.size = 3
    monkeypatch.setattr(box, "size", 4)

+ plain patch on a frozen data class | reached
from unittest import mock
@dataclasses.dataclass(frozen=True)
class Box: size: int = 3
def work():
    try:
        with mock.patch.object(Box(), "size", 4): pass
    except AttributeError: touched()

+ plain deletion on a frozen data class | reached
@dataclasses.dataclass(frozen=True)
class Box: size: int = 3
def work():
    box = Box()
    try: del box.size
    except AttributeError: touched()

+ plain deletion of a property on a frozen data class | avoided
@dataclasses.dataclass(frozen=True)
class Box:
    kept: int = 3
    @property
    def size(self): return 1
    @size.deleter
    def size(self): touched()
def work():
    try: del Box().size
    except AttributeError: pass

+ plain property on a subclass of a frozen data class | reached
@dataclasses.dataclass(frozen=True)
class Box: size: int = 3
class Sub(Box):
    @property
    def other(self): return 1
    @other.setter
    def other(self, value): touched()
def work():
    Sub().other = 4

+ plain attribute hook beside a descriptor | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value + 1
class Box:
    size = Slot()
    def __setattr__(self, name, value): super().__setattr__(name, value * 2)
def work():
    box = Box()
    box.size = 3
    if box.size == 7: touched()

+ plain attribute hook that skips the descriptor | avoided
class Slot:
    def __set__(self, obj, value): touched()
class Box:
    size = Slot()
    def __setattr__(self, name, value): self.__dict__[name] = value
def work():
    box = Box()
    box.size = 3

+ abstract dict subclass can be made | avoided
class Box(dict, abc.ABC):
    @abc.abstractmethod
    def light(self): return 1
def work():
    try: Box()
    except TypeError: touched()

+ abstract exception can be made | avoided
class Bad(Exception, abc.ABC):
    @abc.abstractmethod
    def light(self): return 1
def work():
    try: Bad("x")
    except TypeError: touched()

+ abstract exception raised is caught as itself | reached
class Bad(Exception, abc.ABC):
    @abc.abstractmethod
    def light(self): return 1
def work():
    try: raise Bad("x")
    except Bad: touched()
    except TypeError: pass

+ data class supplies abstract eq | avoided
class Base(abc.ABC):
    @abc.abstractmethod
    def __eq__(self, other): return False
@dataclasses.dataclass
class Point(Base):
    x: int = 1
def work():
    try: Point()
    except TypeError: touched()

+ data class supplies abstract init | avoided
class Base(abc.ABC):
    @abc.abstractmethod
    def __init__(self): pass
@dataclasses.dataclass
class Point(Base):
    x: int = 1
def work():
    try: Point()
    except TypeError: touched()

+ private slot conflicts | reached
def work():
    try:
        class Box:
            __slots__ = ("__x",)
            __x = 1
    except ValueError: touched()

+ private slot conflicts else | avoided
def work():
    try:
        class Box:
            __slots__ = ("__x",)
            __x = 1
    except ValueError: return 1
    touched()

+ slots dict conflicts | avoided
def work():
    try:
        class Box:
            __slots__ = {"size": "text"}
            size = 1
    except ValueError: return 1
    touched()

+ slots doc conflicts | avoided
def work():
    try:
        class Box:
            'Doc.'
            __slots__ = ("__doc__",)
    except ValueError: return 1
    touched()

+ slots private with metaclass | avoided
class Meta(type): pass
def work():
    try:
        class Box(metaclass=Meta):
            __slots__ = ("__x",)
            __x = 1
    except ValueError: return 1
    touched()

+ patch object runs setattr | reached
class Box:
    size = 1
    def __setattr__(self, name, value):
        touched()
        object.__setattr__(self, name, value)
def work():
    box = Box()
    with mock.patch.object(box, "size", 3):
        return box.size

+ patch object undo runs delattr | reached
class Box:
    size = 1
    def __delattr__(self, name):
        touched()
        object.__delattr__(self, name)
def work():
    box = Box()
    with mock.patch.object(box, "size", 3):
        return box.size

+ abstractproperty beats stored value | reached
class Box:
    @abc.abstractproperty
    def size(self): touched()
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ property subclass write | reached
class prop(property): pass
class Box:
    def _get(self): return 1
    def _set(self, value): touched()
    size = prop(_get, _set)
def work():
    Box().size = 3

+ property subclass read | reached
class prop(property): pass
class Box:
    @prop
    def size(self): return touched()
def work():
    return Box().size

+ property subclass on metaclass read | reached
class prop(property): pass
class Meta(type):
    @prop
    def size(cls): return touched()
class Box(metaclass=Meta): pass
def work():
    return Box.size

+ property subclass on metaclass write | reached
class prop(property): pass
class Meta(type):
    def _get(cls): return 1
    def _set(cls, value): touched()
    size = prop(_get, _set)
class Box(metaclass=Meta): pass
def work():
    Box.size = 4

+ stored value wins over changed set only descriptor | refused
class Slot:
    def __init__(self, n): self.n = n
    def __set__(self, obj, value): obj.__dict__["size"] = value
class Box:
    size = Slot([-1-]{+2+})
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ collections abc abstract | reached
class Box(collections.abc.Sized): pass
def work():
    try: Box()
    except TypeError: touched()

+ dataclass field mro | avoided
@dataclasses.dataclass
class Box:
    mro: int
def work():
    try: Box()
    except TypeError: touched()

+ patch object runs setattr again | reached
from unittest import mock
class Box:
    size = 1
    def __setattr__(self, name, value):
        touched()
        object.__setattr__(self, name, value)
def work():
    box = Box()
    with mock.patch.object(box, "size", 3):
        return box.size

+ patch object undo runs delattr again | reached
from unittest import mock
class Box:
    size = 1
    def __delattr__(self, name):
        touched()
        object.__delattr__(self, name)
def work():
    box = Box()
    with mock.patch.object(box, "size", 3):
        return box.size

+ patch missing attribute of an instance | reached
from unittest import mock
class Box: pass
def work():
    try:
        with mock.patch.object(Box(), "size", 3): pass
    except AttributeError: touched()

+ patch missing attribute of a class | reached
from unittest import mock
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    try:
        with mock.patch.object(Box, "size", 3): pass
    except AttributeError: touched()

+ patch slot attribute not storable | reached
from unittest import mock
class Box:
    __slots__ = ()
    size = 1
def work():
    try:
        with mock.patch.object(Box(), "size", 3): pass
    except AttributeError: touched()

+ patched inherited class attribute deleted on undo | reached
from unittest import mock
class Meta(type): pass
class Root(metaclass=Meta):
    size = 1
class Box(Root): pass
def work():
    with mock.patch.object(Box, "size", 3): pass
    Root.size = 9
    if Box.size == 9: touched()

+ patched metaclass plain attribute seen through class | reached
from unittest import mock
class Meta(type):
    size = 1
class Box(metaclass=Meta): pass
def work():
    with mock.patch.object(Meta, "size", 3):
        if Box.size == 3: touched()

+ patched class attribute over metaclass attribute | reached
from unittest import mock
class Meta(type):
    size = 1
class Box(metaclass=Meta): pass
def work():
    with mock.patch.object(Box, "size", 3):
        if Box.size == 3: touched()
    if Box.size == 3: touched()

+ sized abstract | reached
import collections.abc
class Box(collections.abc.Sized): pass
def work():
    try: Box()
    except TypeError: touched()

+ sized abstract else | avoided
import collections.abc
class Box(collections.abc.Sized): pass
def work():
    try: Box()
    except TypeError: return
    touched()

+ metaclass call returns cached instance | avoided
class Meta(type):
    seen = {}
    def __call__(cls, *args):
        if cls not in Meta.seen:
            Meta.seen[cls] = super().__call__(*args)
        return Meta.seen[cls]
class Box(metaclass=Meta):
    def __init__(self, n): self.n = n
def work():
    Box(1)
    if Box(2).n == 2: touched()

+ set name before init subclass before meta init | reached
LOG = []
class Slot:
    def __set_name__(self, owner, name): LOG.append("slot")
class Meta(type):
    INIT:
        LOG.append("meta")
class Root(metaclass=Meta):
    def __init_subclass__(cls): LOG.append("sub")
class Box(Root):
    a = Slot()
def work():
    if LOG == ["meta", "slot", "sub", "meta"]: touched()

+ non data metaclass descriptor loses to class attr | reached
class Lazy:
    def __get__(self, obj, owner): return 7
class Meta(type):
    size = Lazy()
class Box(metaclass=Meta):
    size = 3
class Bag(metaclass=Meta): pass
def work():
    if (Box.size, Bag.size) == (3, 7): touched()

+ metaclass descriptor receives cls and meta | reached
class Lazy:
    def __get__(self, obj, owner): return (obj, owner)
class Meta(type):
    size = Lazy()
class Bag(metaclass=Meta): pass
def work():
    if Bag.size == (Bag, Meta): touched()

+ staticmethod and classmethod on metaclass | reached
class Meta(type):
    @staticmethod
    def one(): return 1
    @classmethod
    def two(mcls): return mcls
class Bag(metaclass=Meta): pass
def work():
    if Bag.one() == 1 and Bag.two() is Meta: touched()

+ instance does not see metaclass | reached
class Meta(type):
    size = 3
class Bag(metaclass=Meta): pass
def work():
    if not hasattr(Bag(), "size"): touched()

+ vars of class updated live | reached
class Meta(type): pass
class Bag(metaclass=Meta): pass
def work():
    space = Bag.__dict__
    Bag.size = 3
    if "size" in space: touched()

+ vars of class updated live not in | avoided
class Meta(type): pass
class Bag(metaclass=Meta): pass
def work():
    space = Bag.__dict__
    Bag.size = 3
    if "size" not in space: touched()

+ vars of plain class live | avoided
class Bag: pass
def work():
    space = vars(Bag)
    Bag.size = 3
    if "size" not in space: touched()

+ vars of an instance live | avoided
class Bag: pass
def work():
    bag = Bag()
    space = vars(bag)
    bag.size = 3
    if "size" not in space: touched()

+ namespace includes dict weakref | reached
class Meta(type): pass
class Bag(metaclass=Meta): pass
def work():
    if "__dict__" in Bag.__dict__ and "__weakref__" in vars(Bag): touched()

+ namespace includes dict weakref not | avoided
class Meta(type): pass
class Bag(metaclass=Meta): pass
def work():
    if "__dict__" not in Bag.__dict__: touched()

+ namespace length | avoided
class Meta(type): pass
class Bag(metaclass=Meta): pass
def work():
    if len(vars(Bag)) == 2: touched()

+ count of names in dict | avoided
class Meta(type): pass
class Bag(metaclass=Meta):
    a = 1
def work():
    names = [n for n in Bag.__dict__]
    if names == ["__module__", "a", "__doc__"]: touched()

+ hash defined eq removes hash | reached
class Meta(type): pass
class Bag(metaclass=Meta):
    def __eq__(self, other): return True
def work():
    try: hash(Bag())
    except TypeError: touched()

+ hash name in dict | avoided
class Meta(type): pass
class Bag(metaclass=Meta):
    def __eq__(self, other): return True
def work():
    if "__hash__" not in Bag.__dict__: touched()

+ new in dict is static | avoided
class Meta(type): pass
class Bag(metaclass=Meta):
    def __new__(cls): return super().__new__(cls)
def work():
    if not isinstance(Bag.__dict__["__new__"], staticmethod): touched()

+ stored value beside mock descriptor | reached
from unittest import mock
class Box:
    def __init__(self): self.size = 1
def work():
    box = Box()
    with mock.patch.object(Box, "size", new_callable=mock.PropertyMock, create=True) as p:
        p.return_value = 5
        if box.size == 5: touched()

+ slots private with metaclass caught | reached
class Meta(type): pass
def work():
    try:
        class Box(metaclass=Meta):
            __slots__ = ("__x",)
            __x = 1
    except ValueError: touched()

+ slots dict conflicts caught | reached
def work():
    try:
        class Box:
            __slots__ = {"size": "text"}
            size = 1
    except ValueError: touched()

+ slot instance patched, metaclass | reached
from unittest import mock
class Meta(type): pass
class Box(metaclass=Meta):
    __slots__ = ()
    size = 1
def work():
    try:
        with mock.patch.object(Box(), "size", 3): pass
    except AttributeError: touched()

+ slot instance patched, method, decorator free | reached
from unittest import mock
class Box:
    __slots__ = ("name",)
    def run(self): return 1
def work():
    box = Box()
    try:
        with mock.patch.object(box, "run", lambda: 2): box.run()
    except AttributeError: touched()

+ slot descriptor on own name patched | reached
from unittest import mock
class Box:
    __slots__ = ("size",)
    def __init__(self): self.size = 1
def work():
    box = Box()
    with mock.patch.object(box, "size", 3):
        if box.size == 3: touched()

+ frozen instance patched | reached
from unittest import mock
@dataclasses.dataclass(frozen=True)
class Box:
    size: int = 1
def work():
    try:
        with mock.patch.object(Box(), "size", 3): pass
    except AttributeError: touched()

+ patched function attribute missing | reached
from unittest import mock
def fn(): return 1
def work():
    try:
        with mock.patch.object(fn, "size", 3): pass
    except AttributeError: touched()

+ enum member patched | reached
from unittest import mock
class Color(enum.Enum):
    RED = 1
def work():
    try:
        with mock.patch.object(Color, "RED", 3): pass
    except AttributeError: touched()

+ delattr slot | reached
class Box:
    __slots__ = ("size",)
    size2 = 1
def work():
    box = Box()
    try: del box.size
    except AttributeError: touched()

+ write only delete descriptor in meta | reached
class Slot:
    def __delete__(self, obj): pass
class Meta(type):
    size = Slot()
class Box(metaclass=Meta): pass
def work():
    try: Box.size = 3
    except AttributeError: touched()

+ meta property raising AttributeError falls to nothing | reached
class Meta(type):
    @property
    def size(cls): raise AttributeError("x")
class Box(metaclass=Meta):
    size = 3
def work():
    if not hasattr(Box, "size"): touched()

+ super in classmethod of class | reached
class Meta(type):
    def make(cls): return "meta"
class Root(metaclass=Meta):
    @classmethod
    def make(cls): return "root"
class Box(Root):
    @classmethod
    def make(cls): return super().make() + "box"
def work():
    if Box.make() == "rootbox": touched()

+ super in classmethod does not see metaclass | reached
class Meta(type):
    def make(cls): return "meta"
class Root(metaclass=Meta): pass
class Box(Root):
    @classmethod
    def make(cls): return super().make()
def work():
    try: Box.make()
    except AttributeError: touched()

+ two parameter super of a metaclass method | reached
class Base(type):
    def make(cls): return 1
class Meta(Base):
    def make(cls): return super(Meta, cls).make() + 1
class Box(metaclass=Meta): pass
def work():
    if Box.make() == 2: touched()

+ registry order with duplicates | reached
class Meta(type):
    REG = {}
    INIT:
        super().__init__(name, bases, namespace)
        Meta.REG.setdefault(name, []).append(cls)
class A(metaclass=Meta): n = 1
class A(metaclass=Meta): n = 2
def work():
    if [c.n for c in lib_reg()] == [1, 2]: touched()
def lib_reg(): return Meta.REG["A"]

+ init kwargs only init | reached
class Meta(type):
    def __new__(mcls, name, bases, ns, **kw): return super().__new__(mcls, name, bases, ns)
    def __init__(cls, name, bases, ns, tag=None):
        super().__init__(name, bases, ns)
        cls.tag = tag
class Box(metaclass=Meta, tag="x"): pass
def work():
    if Box.tag == "x": touched()

+ bool of class with len | reached
class Meta(type): pass
class Box(metaclass=Meta):
    def __len__(self): return 0
def work():
    if Box: touched()

+ equality and hash of classes in set | reached
class Meta(type): pass
class Box(metaclass=Meta):
    def __eq__(self, o): return True
    def __hash__(self): return 1
class Bag(metaclass=Meta): pass
def work():
    if Box != Bag and len({Box, Bag}) == 2: touched()

+ deleted class attribute reveals base | reached
class Meta(type):
    NEW:
        cls = CREATE
        if "tmp" in namespace: del cls.tmp
        return cls
class Root(metaclass=Meta): pass
class Box(Root):
    tmp = 1
def work():
    if not hasattr(Box, "tmp"): touched()

+ namespace mutated after creation | reached
class Meta(type):
    NEW:
        cls = CREATE
        namespace["late"] = 1
        return cls
class Box(metaclass=Meta): pass
def work():
    if not hasattr(Box, "late"): touched()

+ super __init__ via init_subclass changed namespace | reached
class Meta(type):
    INIT:
        namespace["late"] = 1
        cls.seen = "late" in vars(cls)
class Box(metaclass=Meta): pass
def work():
    if not Box.seen: touched()

+ callable class attr named call | reached
class Meta(type): pass
class Box(metaclass=Meta):
    def __call__(self): return 3
def work():
    if isinstance(Box(), Box) and Box()() == 3: touched()

+ Exception in new of meta leaves name unbound | reached
class Meta(type):
    NEW:
        raise ValueError(name)
def work():
    try:
        class Box(metaclass=Meta): pass
    except ValueError: pass
    try: Box
    except UnboundLocalError: touched()

+ abstract with ABCMeta child new override | reached
class Meta(abc.ABCMeta): pass
class Root(metaclass=Meta):
    @abc.abstractmethod
    def run(self): return 1
class Box(Root):
    def __new__(cls): return object.__new__(cls)
def work():
    try: Box()
    except TypeError: touched()

+ abstract class registered late impl | reached
class Meta(abc.ABCMeta): pass
class Root(metaclass=Meta):
    @abc.abstractmethod
    def run(self): return 1
class Box(Root): pass
Box.run = lambda self: 2
def work():
    try: Box()
    except TypeError: touched()

+ init subclass raising for keywords | reached
class Meta(type): pass
def work():
    try:
        class Box(metaclass=Meta, tag=1): pass
    except TypeError: touched()

+ instance setattr hook with class level slot descriptors | reached
class Box:
    __slots__ = ("size",)
    def __init__(self): object.__setattr__(self, "size", 1)
    def __setattr__(self, n, v): raise AttributeError(n)
def work():
    try: Box().size = 2
    except AttributeError: touched()

+ enum member patched by monkeypatch | reached
class Color(enum.Enum):
    RED = 1
def work(): return Color
--- test
def test_it(monkeypatch):
    try: monkeypatch.setattr(lib.Color, "RED", 3)
    except AttributeError: lib.touched()

+ slot instance monkeypatched | reached
class Box:
    __slots__ = ()
    size = 1
def work(): return Color
--- test
def test_it(monkeypatch):
    try: monkeypatch.setattr(lib.Box(), "size", 3)
    except AttributeError: lib.touched()

+ slot instance monkeypatched metaclass | reached
class Meta(type): pass
class Box(metaclass=Meta):
    __slots__ = ()
    size = 1
def work(): return Color
--- test
def test_it(monkeypatch):
    try: monkeypatch.setattr(lib.Box(), "size", 3)
    except AttributeError: lib.touched()

+ slot instance plain write | reached
class Box:
    __slots__ = ()
    size = 1
def work():
    try: Box().size = 3
    except AttributeError: touched()

+ namedtuple patched | reached
from unittest import mock
class P(typing.NamedTuple):
    x: int
def work():
    try:
        with mock.patch.object(P(1), "x", 3): pass
    except AttributeError: touched()

+ slot instance patched successful claims false arrival | avoided
from unittest import mock
class Box:
    __slots__ = ()
    size = 1
def work():
    box = Box()
    try:
        with mock.patch.object(box, "size", 3): touched()
    except AttributeError: return 1

+ enum member patched false arrival | avoided
from unittest import mock
class Color(enum.Enum):
    RED = 1
def work():
    try:
        with mock.patch.object(Color, "RED", 3): touched()
    except AttributeError: return 1

+ instance setattr with metaclass data descriptor set only then stored | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value + 1
class Meta(type): pass
class Box(metaclass=Meta):
    size = Slot()
def work():
    box = Box()
    box.size = 3
    if box.size == 4: touched()

+ augmented write through set only descriptor | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value * 2
class Box:
    size = Slot()
def work():
    box = Box()
    box.size = 1
    box.size += 1
    if box.size == 6: touched()

+ hasattr set only descriptor without value | reached
class Slot:
    def __set__(self, obj, value): pass
class Box:
    size = Slot()
def work():
    box = Box()
    if isinstance(box.size, Slot): touched()

+ delete through set only descriptor | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = value
class Box:
    size = Slot()
def work():
    box = Box()
    box.size = 1
    try: del box.size
    except AttributeError: touched()

+ get only descriptor own value wins | reached
class Lazy:
    def __get__(self, obj, owner):
        obj.__dict__["size"] = 5
        return 4
class Box:
    size = Lazy()
def work():
    box = Box()
    if (box.size, box.size) == (4, 5): touched()

+ data class with set only descriptor default | reached
class Slot:
    def __set__(self, obj, value): obj.__dict__["size"] = 7
@dataclasses.dataclass
class Box:
    size: int = Slot()
def work():
    if Box(1).size == 7: touched()

+ data class with get descriptor default | reached
class Slot:
    def __get__(self, obj, owner):
        if obj is None: return 9
        return obj.__dict__["size"]
    def __set__(self, obj, value): obj.__dict__["size"] = value
@dataclasses.dataclass
class Box:
    size: int = Slot()
def work():
    if Box().size == 9: touched()

+ frozen data class in metaclass | reached
class Meta(type): pass
@dataclasses.dataclass(frozen=True)
class Box(metaclass=Meta):
    size: int = 1
def work():
    try: Box().size = 3
    except AttributeError: touched()

+ subclass of a frozen data class takes a new name | avoided
@dataclasses.dataclass(frozen=True)
class Box:
    size: int = 1
class Sub(Box): pass
def work():
    try: Sub().other = 3
    except AttributeError: touched()

+ enum with metaclass project patched slot, method after patch | reached
from unittest import mock
class Meta(type): pass
class Box(metaclass=Meta):
    __slots__ = ("name",)
    limit = 1
    def run(self): return self.limit
def work():
    box = Box()
    try:
        with mock.patch.object(box, "limit", 5): return box.run()
    except AttributeError: touched()

+ patch multiple enum | reached
from unittest import mock
class Color(enum.Enum):
    RED = 1
def work():
    try:
        with mock.patch.multiple(Color, RED=3): pass
    except AttributeError: touched()

+ delete enum member | reached
class Color(enum.Enum):
    RED = 1
def work():
    try: del Color.RED
    except AttributeError: touched()

+ builtin class patched | reached
from unittest import mock
def work():
    try:
        with mock.patch.object(dict, "size", 3, create=True): pass
    except TypeError: touched()

+ chosen property beats stored value | reached
import random
class Box:
    def _a(self): touched()
    def _b(self): touched()
    size = random.choice([property(_a), property(_b)])
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ property out of a dict by unknown key | reached
import random
class Box:
    def _a(self): touched()
    size = {0: property(_a), 1: property(_a)}[random.randint(0, 1)]
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ property chosen by environment | reached
class Box:
    def _a(self): touched()
    size = property(_a) if os.environ.get("X") else property(_a)
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ property from popped list | reached
import random
class Box:
    def _a(self): touched()
    size = random.sample([property(_a), property(_a)], 2)[0]
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ copy of a property | reached
import copy
class Box:
    def _a(self): touched()
    size = copy.copy(property(_a))
def work():
    box = Box()
    box.__dict__["size"] = 3
    return box.size

+ chosen descriptor instance in metaclass | reached
import random
class Meta(type):
    def _a(cls): touched()
    size = random.choice([property(_a), property(_a)])
class Box(metaclass=Meta):
    size = 3
def work():
    return Box.size
"""
# Wrong claims that the producer still makes, as the sealed one does. Its checker rejects them.
REJECTED = ["stored value wins over changed set only descriptor", "sized abstract else"]
local_scripts = programs.local_scripts


@cache
def table():
    rows = {}
    for part in re.split(r"^\+ ", PROGRAMS, flags=re.M)[1:]:
        title, _, text = part.partition("\n")
        name, truth = title.split(" | ")
        assert name not in rows and truth in ("reached", "avoided", "refused")
        rows[name] = truth, text
    return rows


@cache
def answers(name):
    """The wrong claims, each with the word of its checker, and the reasons against the others."""
    from scripts import metaclass_avoid_check, metaclass_reach_check, metaclass_run
    from scripts import operation_bypass as B
    from scripts import operation_harness as H
    from scripts import operation_record as R

    truth, text = table()[name]
    base, head = programs.revisions(text)
    owner = re.search(r"class (Test\w+)[^\n]*\n    def test_it\(self", text)
    qual = f"{owner[1]}.test_it" if owner else "test_it"
    given, wrong = ((R.digest(base), R.digest(head)), f"test_lib.py::{qual}"), {}
    with metaclass_run.extended():
        pair = H.worlds(base, head)
        proof, why = H.prove(pair, "test_lib.py", qual)
        verdict = B.clear(pair, "test_lib.py", qual)
    if proof is not None and truth != "reached":
        wrong["reached"] = metaclass_reach_check.check(base, head, R.reach(*given, proof))
    if not verdict.failed and truth != "avoided":
        wrong["avoided"] = metaclass_avoid_check.check(base, head, R.avoid(*given, verdict))
    return wrong, f"{why} {verdict.failed}"


@pytest.mark.parametrize("name", list(table()))
def test_a_program_has_one_edit_and_two_valid_revisions(name):
    text = table()[name][1]
    assert len(programs.EDIT.findall(text)) == (0 if "touched()" in text else 1)
    base, head = programs.revisions(text)
    assert [path for path in base if base[path] != head[path]] == ["lib.py"]
    for source in (*base.values(), *head.values()):
        ast.parse(source)


@pytest.mark.parametrize("name", list(table()))
def test_the_producer_makes_no_wrong_claim_and_does_not_break(name):
    """Each form once gave a wrong claim or stands beside one. The checkers saw many of them."""
    wrong, reasons = answers(name)
    assert bool(wrong) == (name in REJECTED)
    assert None not in wrong.values()
    assert "internal " not in reasons

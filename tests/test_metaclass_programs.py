"""Small programs around a project metaclass, each with the outcome that the contract gives.

The outcomes were written by hand from `datasets/metaclass-flow-v1/CONTRACT.md` and the Python
language reference, before any implementation. A program is text and never runs. One marked edit
separates its revisions. `touched()` stands for a call of a function whose returned number differs.

`reached`: every script of the test starts the edit. `avoided`: no script of any row does.
`refused`: neither claim may be accepted. A question mark after the outcome allows an abstention.
"""

import ast
import re
from collections import Counter
from functools import cache
from pathlib import Path

import pytest

HEAD = "import abc, dataclasses, enum, functools, os, threading, typing\n\n\n"
TOUCHED = "def touched():\n    return [-1-]{+2+}\n\n\n"
IMPORTS = "import lib\nimport pytest\n\n\n"
TEST = "def test_it():\n    lib.work()\n"
SHORT = {
    "NEW:": "def __new__(mcls, name, bases, namespace):",
    "INIT:": "def __init__(cls, name, bases, namespace):",
    "CREATE": "super().__new__(mcls, name, bases, namespace)",
}
EDIT = re.compile(r"\[-(.*?)-\]\{\+(.*?)\+\}", re.S)

PROGRAMS = """
+ 1 order | reached | the decorator expression runs before the body
LOG = []
def mark(text):
    LOG.append(text)
    return lambda cls: cls
class Meta(type): pass
@mark("decorator")
class Box(metaclass=Meta):
    LOG.append("body")
def work():
    if LOG == ["decorator", "body"]: touched()

+ 1 order | avoided | the body never comes before the decorator expression
LOG = []
def mark(text):
    LOG.append(text)
    return lambda cls: cls
class Meta(type): pass
@mark("decorator")
class Box(metaclass=Meta):
    LOG.append("body")
def work():
    if LOG[0] == "body": touched()

+ 1 order | reached | the bases evaluate before the keywords
LOG = []
def seen(text, value):
    LOG.append(text)
    return value
class Meta(type): pass
class Root: pass
class Box(seen("base", Root), metaclass=seen("meta", Meta)): pass
def work():
    if LOG == ["base", "meta"]: touched()

+ 1 order | avoided | the metaclass is not called before the body ran
LOG = []
class Meta(type):
    NEW:
        LOG.append("new")
        return CREATE
class Box(metaclass=Meta):
    LOG.append("body")
def work():
    if LOG[0] == "new": touched()

+ 1 decorated | reached | decorators apply from the inside out
class Meta(type): pass
def doubled(cls):
    cls.size = cls.size * 2
    return cls
def raised(cls):
    cls.size = cls.size + 1
    return cls
@doubled
@raised
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 8: touched()

+ 1 decorated | avoided | decorators never apply from the outside in
class Meta(type): pass
def doubled(cls):
    cls.size = cls.size * 2
    return cls
def raised(cls):
    cls.size = cls.size + 1
    return cls
@doubled
@raised
class Box(metaclass=Meta):
    size = 3
def work():
    if Box.size == 7: touched()

+ 1 decorated | reached | the name is bound to what the decorator returns
class Meta(type): pass
def made(cls):
    return cls()
@made
class Lamp(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Lamp.light()

+ 1 decorated | avoided | a decorator that drops the class drops its methods
class Meta(type): pass
class Other:
    def light(self): return 7
def swapped(cls):
    return Other
@swapped
class Lamp(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Lamp().light()

+ 1 winner | reached | the more derived metaclass of a base wins over the keyword
class Meta(type):
    NEW:
        cls = CREATE
        cls.label = "meta"
        return cls
class Finer(Meta):
    NEW:
        cls = CREATE
        cls.label = "finer"
        return cls
class First(metaclass=Finer): pass
class Second(First, metaclass=Meta): pass
def work():
    if Second.label == "finer": touched()

+ 1 winner | reached | the most derived metaclass among two bases wins
class Meta(type):
    def tag(cls): return "meta"
class Finer(Meta):
    def tag(cls): return [-1-]{+2+}
class Left(metaclass=Meta): pass
class Right(metaclass=Finer): pass
class Mixed(Left, Right): pass
def work():
    Mixed.tag()

+ 1 winner | avoided | a sibling with a finer metaclass changes nothing
class Meta(type):
    def tag(cls): return "meta"
class Finer(Meta):
    def tag(cls): return [-1-]{+2+}
class Left(metaclass=Meta): pass
class Right(metaclass=Finer): pass
class Child(Left): pass
def work():
    Child.tag()

+ 1 winner | reached | a subclass inherits the metaclass
SEEN = []
class Meta(type):
    NEW:
        SEEN.append(name)
        return CREATE
class Base(metaclass=Meta): pass
class Child(Base): pass
def work():
    if "Child" in SEEN: touched()

+ 1 winner | avoided | a base without the metaclass was not built by it
SEEN = []
class Meta(type):
    NEW:
        SEEN.append(name)
        return CREATE
class Plain: pass
class Child(Plain, metaclass=Meta): pass
def work():
    if "Plain" in SEEN: touched()

+ 1 clash | reached | two unrelated metaclasses raise TypeError
class One(type): pass
class Two(type): pass
class Left(metaclass=One): pass
class Right(metaclass=Two): pass
try:
    class Mixed(Left, Right): pass
    CLASH = False
except TypeError:
    CLASH = True
def work():
    if CLASH: touched()

+ 1 clash | avoided | a common subclass of both metaclasses is no conflict
class One(type): pass
class Two(type): pass
class Both(One, Two): pass
class Left(metaclass=One): pass
class Right(metaclass=Two): pass
try:
    class Mixed(Left, Right, metaclass=Both): pass
    CLASH = False
except TypeError:
    CLASH = True
def work():
    if CLASH: touched()

+ 1 clash | avoided | the body does not run after a conflict
RAN = []
class One(type): pass
class Two(type): pass
class Left(metaclass=One): pass
class Right(metaclass=Two): pass
try:
    class Mixed(Left, Right):
        RAN.append("body")
except TypeError:
    pass
def work():
    if RAN: touched()

+ 1 clash | reached | abc.ABC does not fit a metaclass that only derives from type
class Meta(type): pass
try:
    class Box(abc.ABC, metaclass=Meta): pass
    CLASH = False
except TypeError:
    CLASH = True
def work():
    if CLASH: touched()

+ 1 clash | avoided | abc.ABC fits a metaclass that derives from ABCMeta
class Meta(abc.ABCMeta): pass
try:
    class Box(abc.ABC, metaclass=Meta): pass
    CLASH = False
except TypeError:
    CLASH = True
def work():
    if CLASH: touched()

+ 1 clash | reached? | a conflict inside of a function
class One(type): pass
class Two(type): pass
class Left(metaclass=One): pass
class Right(metaclass=Two): pass
def work():
    try:
        class Mixed(Left, Right): pass
    except TypeError:
        touched()

+ 1 namespace | reached | names keep the order of their first binding
class Meta(type):
    NEW:
        cls = CREATE
        cls.order = [key for key in namespace if not key.startswith("__")]
        return cls
class Row(metaclass=Meta):
    beta = 1
    alpha = 2
    beta = 3
def work():
    if Row.order == ["beta", "alpha"]: touched()

+ 1 namespace | avoided | names are not sorted
class Meta(type):
    NEW:
        cls = CREATE
        cls.order = [key for key in namespace if not key.startswith("__")]
        return cls
class Row(metaclass=Meta):
    beta = 1
    alpha = 2
def work():
    if Row.order == ["alpha", "beta"]: touched()

+ 1 namespace | reached | the namespace holds module and qualified name first
class Meta(type):
    NEW:
        cls = CREATE
        cls.first = list(namespace)[:2]
        return cls
class Row(metaclass=Meta):
    alpha = 2
def work():
    if Row.first == ["__module__", "__qualname__"]: touched()

+ 1 namespace | avoided | without a text there is no __doc__
class Meta(type):
    NEW:
        cls = CREATE
        cls.told = "__doc__" in namespace
        return cls
class Row(metaclass=Meta):
    alpha = 2
def work():
    if Row.told: touched()

+ 1 namespace | reached | with a text there is a __doc__
class Meta(type):
    NEW:
        cls = CREATE
        cls.told = "__doc__" in namespace
        return cls
class Row(metaclass=Meta):
    "One row."
def work():
    if Row.told: touched()

+ 1 namespace | reached | an annotation without a value binds no name
class Meta(type):
    NEW:
        cls = CREATE
        cls.found = "size" not in namespace
        return cls
class Row(metaclass=Meta):
    size: int
def work():
    if Row.found: touched()

+ 1 namespace | avoided | an annotated name with a value is bound
class Meta(type):
    NEW:
        cls = CREATE
        cls.found = "size" not in namespace
        return cls
class Row(metaclass=Meta):
    size: int = 4
def work():
    if Row.found: touched()

+ 1 namespace | reached | private names arrive mangled
class Meta(type):
    NEW:
        cls = CREATE
        cls.found = "_Safe__code" in namespace
        return cls
class Safe(metaclass=Meta):
    __code = 4
def work():
    if Safe.found: touched()

+ 1 namespace | avoided | private names do not arrive as written
class Meta(type):
    NEW:
        cls = CREATE
        cls.found = "__code" in namespace
        return cls
class Safe(metaclass=Meta):
    __code = 4
def work():
    if Safe.found: touched()

+ 1 namespace | avoided | no cell without super or __class__
class Meta(type):
    NEW:
        found = "__classcell__" in namespace
        cls = CREATE
        cls.found = found
        return cls
class Row(metaclass=Meta):
    def size(self): return 1
def work():
    if Row.found: touched()

+ 1 namespace | reached | a method with super brings the cell
class Meta(type):
    NEW:
        found = "__classcell__" in namespace
        cls = CREATE
        cls.found = found
        return cls
class Row(metaclass=Meta):
    def size(self): return super().__hash__()
def work():
    if Row.found: touched()

+ 1 bases | reached | without a base the tuple is empty
class Meta(type):
    NEW:
        cls = CREATE
        cls.root = bases == ()
        return cls
class Box(metaclass=Meta): pass
def work():
    if Box.root: touched()

+ 1 bases | avoided | a named object is in the tuple
class Meta(type):
    NEW:
        cls = CREATE
        cls.root = not bases
        return cls
class Box(object, metaclass=Meta): pass
def work():
    if Box.root: touched()

+ 1 clash | reached? | a common subclass that comes third is too late
class One(type): pass
class Two(type): pass
class Both(One, Two): pass
class Left(metaclass=One): pass
class Right(metaclass=Two): pass
class Last(metaclass=Both): pass
try:
    class Mixed(Left, Right, Last): pass
    CLASH = False
except TypeError:
    CLASH = True
def work():
    if CLASH: touched()

+ 1 keywords | reached | the metaclass gets the other keywords
class Meta(type):
    def __new__(mcls, name, bases, namespace, **options):
        cls = CREATE
        cls.options = options
        return cls
class Box(metaclass=Meta, size=3): pass
def work():
    if Box.options == {"size": 3}: touched()

+ 1 keywords | avoided | metaclass is not among the keywords
class Meta(type):
    def __new__(mcls, name, bases, namespace, **options):
        cls = CREATE
        cls.options = options
        return cls
class Box(metaclass=Meta, size=3): pass
def work():
    if "metaclass" in Box.options: touched()

+ 2 table | reached | a table collected in __new__ leads to the marked function
def handles(kind):
    def mark(function):
        function.kind = kind
        return function
    return mark
class Meta(type):
    NEW:
        table = {}
        for value in namespace.values():
            kind = getattr(value, "kind", None)
            if kind is not None:
                table[kind] = value
        namespace["table"] = table
        return CREATE
class Desk(metaclass=Meta):
    @handles("open")
    def start(self): return [-1-]{+2+}
    @handles("close")
    def stop(self): return 5
    def run(self, kind):
        return self.table[kind](self)
def work():
    Desk().run("open")

+ 2 table | avoided | the same table with the other kind
def handles(kind):
    def mark(function):
        function.kind = kind
        return function
    return mark
class Meta(type):
    NEW:
        table = {}
        for value in namespace.values():
            kind = getattr(value, "kind", None)
            if kind is not None:
                table[kind] = value
        namespace["table"] = table
        return CREATE
class Desk(metaclass=Meta):
    @handles("open")
    def start(self): return [-1-]{+2+}
    @handles("close")
    def stop(self): return 5
    def run(self, kind):
        return self.table[kind](self)
def work():
    Desk().run("close")

+ 2 table | reached | a loop calls every collected function
def step(function):
    function.is_step = True
    return function
class Meta(type):
    NEW:
        steps = [v for v in namespace.values() if getattr(v, "is_step", False)]
        cls = CREATE
        cls.steps = steps
        return cls
class Plan(metaclass=Meta):
    @step
    def pack(self): return 1
    @step
    def ship(self): return [-1-]{+2+}
    def run(self):
        for function in self.steps:
            function(self)
def work():
    Plan().run()

+ 2 table | avoided | the loop skips the function without the mark
def step(function):
    function.is_step = True
    return function
class Meta(type):
    NEW:
        steps = [v for v in namespace.values() if getattr(v, "is_step", False)]
        cls = CREATE
        cls.steps = steps
        return cls
class Plan(metaclass=Meta):
    @step
    def pack(self): return 1
    def ship(self): return [-1-]{+2+}
    def run(self):
        for function in self.steps:
            function(self)
def work():
    Plan().run()

+ 2 replace | reached | a wrapper put into the namespace calls the original
class Meta(type):
    NEW:
        original = namespace["area"]
        def timed(self):
            return original(self)
        namespace["area"] = timed
        return CREATE
class Shape(metaclass=Meta):
    def area(self): return [-1-]{+2+}
def work():
    Shape().area()

+ 2 replace | avoided | the replacement never calls the original
class Meta(type):
    NEW:
        namespace["area"] = lambda self: 0
        return CREATE
class Shape(metaclass=Meta):
    def area(self): return [-1-]{+2+}
def work():
    Shape().area()

+ 2 replace | avoided | the wrapper is made and never called
class Meta(type):
    NEW:
        for key, value in list(namespace.items()):
            if callable(value):
                namespace[key] = wrapped(value)
        return CREATE
def wrapped(function):
    @functools.wraps(function)
    def inner(*args):
        return function(*args)
    return inner
class Shape(metaclass=Meta):
    def area(self): return [-1-]{+2+}
    def edge(self): return 4
def work():
    Shape().edge()

+ 2 replace | reached | every callable is wrapped and the edited one runs
class Meta(type):
    NEW:
        for key, value in list(namespace.items()):
            if callable(value):
                namespace[key] = wrapped(value)
        return CREATE
def wrapped(function):
    @functools.wraps(function)
    def inner(*args):
        return function(*args)
    return inner
class Shape(metaclass=Meta):
    def area(self): return [-1-]{+2+}
    def edge(self): return 4
def work():
    Shape().area()

+ 2 copy | reached | a name replaced after the creation keeps the first function
class Meta(type):
    NEW:
        cls = CREATE
        namespace["area"] = lambda self: 0
        return cls
class Shape(metaclass=Meta):
    def area(self): return [-1-]{+2+}
def work():
    Shape().area()

+ 2 copy | avoided | the late replacement is not on the class
def late(self): return [-1-]{+2+}
class Meta(type):
    NEW:
        cls = CREATE
        namespace["area"] = late
        return cls
class Shape(metaclass=Meta):
    def area(self): return 3
def work():
    Shape().area()

+ 2 copy | reached | clearing the namespace after the creation changes nothing
class Meta(type):
    NEW:
        cls = CREATE
        namespace.clear()
        return cls
class Shape(metaclass=Meta):
    def area(self): return [-1-]{+2+}
def work():
    Shape().area()

+ 2 copy | avoided | a late name is missing on the class
class Meta(type):
    NEW:
        cls = CREATE
        namespace["extra"] = 1
        return cls
class Shape(metaclass=Meta): pass
def work():
    if hasattr(Shape, "extra"): touched()

+ 2 copy | reached | __init__ receives the same namespace object
class Meta(type):
    NEW:
        cls = CREATE
        namespace["late"] = 1
        return cls
    INIT:
        cls.told = "late" in namespace
class Shape(metaclass=Meta): pass
def work():
    if Shape.told: touched()

+ 2 delete | reached | a deleted method falls back to the base
class Meta(type):
    NEW:
        namespace.pop("draft", None)
        return CREATE
class Base:
    def draft(self): return [-1-]{+2+}
class Text(Base, metaclass=Meta):
    def draft(self): return 3
def work():
    Text().draft()

+ 2 delete | avoided | the deleted method itself never runs
class Meta(type):
    NEW:
        if "draft" in namespace:
            del namespace["draft"]
        return CREATE
class Base:
    def draft(self): return 3
class Text(Base, metaclass=Meta):
    def draft(self): return [-1-]{+2+}
def work():
    Text().draft()

+ 2 delete | reached | a popped function that is kept elsewhere still runs
class Meta(type):
    NEW:
        saved = namespace.pop("draft")
        cls = CREATE
        cls.saved = saved
        return cls
class Text(metaclass=Meta):
    def draft(self): return [-1-]{+2+}
def work():
    Text().saved()

+ 2 delete | avoided | a deleted name is not found
class Meta(type):
    NEW:
        del namespace["draft"]
        return CREATE
class Text(metaclass=Meta):
    draft = 1
def work():
    if hasattr(Text, "draft"): touched()

+ 2 special | reached | __new__ from the namespace is a static method
class Meta(type): pass
class Box(metaclass=Meta):
    def __new__(cls):
        touched()
        return super().__new__(cls)
def work():
    Box()

+ 2 special | reached? | __class_getitem__ is a class method
class Meta(type): pass
class Box(metaclass=Meta):
    def __class_getitem__(cls, item):
        touched()
        return cls
def work():
    Box["wide"]

+ 2 special | avoided | __init_subclass__ does not run for its own class
RAN = []
class Meta(type): pass
class Box(metaclass=Meta):
    def __init_subclass__(cls):
        RAN.append(cls)
def work():
    if RAN: touched()

+ 2 result | avoided | __init__ is skipped when the result is no class
READY = []
class Meta(type):
    NEW:
        return [name]
    INIT:
        READY.append(name)
class Box(metaclass=Meta): pass
def work():
    if READY: touched()

+ 2 result | reached | the name is bound to whatever __new__ returns
class Meta(type):
    NEW:
        return [name, len(bases)]
class Box(metaclass=Meta): pass
def work():
    if Box == ["Box", 0]: touched()

+ 2 result | reached? | __init__ of the metaclass of the result runs
class Meta(type):
    NEW:
        return super().__new__(Finer, name, bases, namespace)
class Finer(Meta):
    INIT:
        cls.made_by = "finer"
class Box(metaclass=Meta): pass
def work():
    if Box.made_by == "finer": touched()

+ 2 init | reached | __init__ registers classes and the test picks the edited one
REGISTRY = {}
class Meta(type):
    INIT:
        super().__init__(name, bases, namespace)
        REGISTRY[namespace["code"]] = cls
class Csv(metaclass=Meta):
    code = "csv"
    def dump(self): return [-1-]{+2+}
class Xml(metaclass=Meta):
    code = "xml"
    def dump(self): return 7
def work():
    REGISTRY["csv"]().dump()

+ 2 init | avoided | the test picks the other registered class
REGISTRY = {}
class Meta(type):
    INIT:
        super().__init__(name, bases, namespace)
        REGISTRY[namespace["code"]] = cls
class Csv(metaclass=Meta):
    code = "csv"
    def dump(self): return [-1-]{+2+}
class Xml(metaclass=Meta):
    code = "xml"
    def dump(self): return 7
def work():
    REGISTRY["xml"]().dump()

+ 2 init | reached | a loop over the registry calls every class
REGISTRY = {}
class Meta(type):
    INIT:
        REGISTRY[name] = cls
class Csv(metaclass=Meta):
    def dump(self): return 7
class Xml(metaclass=Meta):
    def dump(self): return [-1-]{+2+}
def work():
    for kind in REGISTRY.values():
        kind().dump()

+ 2 init | avoided | the metaclass leaves the abstract root out of the registry
REGISTRY = {}
class Meta(type):
    INIT:
        if bases:
            REGISTRY[name] = cls
class Format(metaclass=Meta):
    def dump(self): return [-1-]{+2+}
class Xml(Format):
    def dump(self): return 7
def work():
    for kind in REGISTRY.values():
        kind().dump()

+ 2 init | reached | keywords that __init__ does not take raise TypeError
class Meta(type):
    def __new__(mcls, name, bases, namespace, **options):
        return CREATE
    INIT:
        pass
try:
    class Box(metaclass=Meta, size=1): pass
    FAILED = False
except TypeError:
    FAILED = True
def work():
    if FAILED: touched()

+ 2 init | avoided | type.__init__ accepts any keywords
class Meta(type):
    def __new__(mcls, name, bases, namespace, **options):
        return CREATE
try:
    class Box(metaclass=Meta, size=1): pass
    FAILED = False
except TypeError:
    FAILED = True
def work():
    if FAILED: touched()

+ 2 chain | reached | super with explicit arguments calls the next metaclass
class Outer(type):
    NEW:
        cls = CREATE
        cls.mark = "outer"
        return cls
class Inner(Outer):
    NEW:
        return super(Inner, mcls).__new__(mcls, name, bases, namespace)
class Box(metaclass=Inner):
    mark = "own"
def work():
    if Box.mark == "outer": touched()

+ 2 chain | avoided | super of the outer metaclass skips it
class Outer(type):
    NEW:
        cls = CREATE
        cls.mark = "outer"
        return cls
class Inner(Outer):
    NEW:
        return super(Outer, mcls).__new__(mcls, name, bases, namespace)
class Box(metaclass=Inner):
    mark = "own"
def work():
    if Box.mark == "outer": touched()

+ 2 chain | avoided | type.__new__ skips every captured metaclass
class Outer(type):
    NEW:
        cls = CREATE
        cls.mark = "outer"
        return cls
class Inner(Outer):
    NEW:
        return type.__new__(mcls, name, bases, namespace)
class Box(metaclass=Inner):
    mark = "own"
def work():
    if Box.mark == "outer": touched()

+ 2 chain | reached | super in __new__ follows the order of the given metaclass
SEEN = []
class Left(type):
    NEW:
        SEEN.append("left")
        return CREATE
class Right(type):
    NEW:
        SEEN.append("right")
        return CREATE
class Both(Left, Right): pass
class Box(metaclass=Both): pass
def work():
    if SEEN == ["left", "right"]: touched()

+ 2 abstract | reached | an open member stops the constructor
class Meta(abc.ABCMeta):
    NEW:
        return CREATE
class Plan(metaclass=Meta):
    @abc.abstractmethod
    def run(self): ...
def work():
    try:
        Plan()
    except TypeError:
        touched()

+ 2 abstract | avoided | a complete subclass is created
class Meta(abc.ABCMeta):
    NEW:
        return CREATE
class Plan(metaclass=Meta):
    @abc.abstractmethod
    def run(self): ...
class Real(Plan):
    def run(self): return 1
def work():
    try:
        Real()
    except TypeError:
        touched()

+ 2 abstract | reached | the metaclass supplies the open member in time
class Meta(abc.ABCMeta):
    NEW:
        if bases:
            namespace.setdefault("run", supplied)
        return CREATE
def supplied(self): return [-1-]{+2+}
class Plan(metaclass=Meta):
    @abc.abstractmethod
    def run(self): ...
class Real(Plan): pass
def work():
    Real().run()

+ 2 abstract | reached | a member supplied after the creation comes too late
class Meta(abc.ABCMeta):
    NEW:
        cls = CREATE
        if bases:
            cls.run = supplied
        return cls
def supplied(self): return 1
class Plan(metaclass=Meta):
    @abc.abstractmethod
    def run(self): ...
class Real(Plan): pass
def work():
    try:
        Real()
    except TypeError:
        touched()

+ 2 abstract | avoided | a metaclass from type does not count abstract members
class Meta(type): pass
class Plan(metaclass=Meta):
    @abc.abstractmethod
    def run(self): ...
def work():
    try:
        Plan()
    except TypeError:
        touched()

+ 2 set_name | reached | a descriptor added by the metaclass learns its name
class Field:
    def __set_name__(self, owner, name):
        self.name = name
class Meta(type):
    NEW:
        namespace["extra"] = Field()
        return CREATE
class Row(metaclass=Meta): pass
def work():
    if Row.extra.name == "extra": touched()

+ 2 set_name | avoided | a descriptor set after the creation learns no name
class Field:
    name = None
    def __set_name__(self, owner, name):
        self.name = name
class Meta(type):
    NEW:
        cls = CREATE
        cls.extra = Field()
        return cls
class Row(metaclass=Meta): pass
def work():
    if Row.extra.name == "extra": touched()

+ 2 set_name | avoided | a descriptor removed in time learns no name
class Field:
    name = None
    def __set_name__(self, owner, name):
        self.name = name
class Meta(type):
    NEW:
        fields = {"first": namespace.pop("first")}
        cls = CREATE
        cls.fields = fields
        return cls
class Row(metaclass=Meta):
    first = Field()
def work():
    if Row.fields["first"].name == "first": touched()

+ 2 set_name | reached | descriptor access through an instance runs __get__
class Field:
    def __set_name__(self, owner, name):
        self.name = name
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return [-1-]{+2+}
class Meta(type):
    NEW:
        cls = CREATE
        cls.names = [k for k, v in namespace.items() if isinstance(v, Field)]
        return cls
class Row(metaclass=Meta):
    first = Field()
def work():
    row = Row()
    for name in Row.names:
        getattr(row, name)

+ 2 set_name | reached | the hooks run in the documented order
LOG = []
class Field:
    def __set_name__(self, owner, name):
        LOG.append("name")
class Meta(type):
    NEW:
        LOG.append("before")
        cls = CREATE
        LOG.append("after")
        return cls
    INIT:
        LOG.append("init")
class Base:
    def __init_subclass__(cls):
        LOG.append("subclass")
class Row(Base, metaclass=Meta):
    first = Field()
def work():
    if LOG == ["before", "name", "subclass", "after", "init"]: touched()

+ 2 subclass | reached | keywords passed on arrive in __init_subclass__
class Meta(type):
    def __new__(mcls, name, bases, namespace, **options):
        return super().__new__(mcls, name, bases, namespace, **options)
class Base(metaclass=Meta):
    level = 0
    def __init_subclass__(cls, level=0):
        cls.level = level
class Leaf(Base, level=2): pass
def work():
    if Leaf.level == 2: touched()

+ 2 subclass | avoided | keywords kept by the metaclass do not arrive
class Meta(type):
    def __new__(mcls, name, bases, namespace, **options):
        return CREATE
class Base(metaclass=Meta):
    level = 0
    def __init_subclass__(cls, level=0):
        cls.level = level
class Leaf(Base, level=2): pass
def work():
    if Leaf.level == 2: touched()

+ 2 subclass | reached | object.__init_subclass__ refuses a keyword
class Meta(type): pass
try:
    class Box(metaclass=Meta, size=1): pass
    FAILED = False
except TypeError:
    FAILED = True
def work():
    if FAILED: touched()

+ 2 subclass | avoided | __init_subclass__ runs before the metaclass adds the attribute
class Meta(type):
    NEW:
        cls = CREATE
        cls.extra = 1
        return cls
class Base:
    seen = False
    def __init_subclass__(cls):
        cls.seen = hasattr(cls, "extra")
class Leaf(Base, metaclass=Meta): pass
def work():
    if Leaf.seen: touched()

+ 2 call | reached | the first call of a cached class creates the instance
class Single(type):
    made = {}
    def __call__(cls, *args, **keywords):
        if cls not in Single.made:
            Single.made[cls] = super().__call__(*args, **keywords)
        return Single.made[cls]
class Store(metaclass=Single):
    def __init__(self):
        self.size = [-1-]{+2+}
def work():
    Store()

+ 2 call | avoided? | two calls of a cached class give one object
class Single(type):
    made = {}
    def __call__(cls, *args, **keywords):
        if cls not in Single.made:
            Single.made[cls] = super().__call__(*args, **keywords)
        return Single.made[cls]
class Store(metaclass=Single): pass
def work():
    if Store() is not Store(): touched()

+ 2 call | avoided | a metaclass call that never creates an instance
class Closed(type):
    def __call__(cls, *args):
        return None
class Store(metaclass=Closed):
    def __init__(self):
        self.size = [-1-]{+2+}
def work():
    Store()

+ 2 call | reached | type.__call__ named directly
class Meta(type):
    def __call__(cls, *args):
        return type.__call__(cls, *args)
class Store(metaclass=Meta):
    def __init__(self, size):
        self.size = [-1-]{+2+}
def work():
    Store(4)

+ 2 call | avoided | __init__ is skipped when __new__ gives another object
class Meta(type): pass
class Store(metaclass=Meta):
    def __new__(cls):
        return "none"
    def __init__(self):
        self.size = [-1-]{+2+}
def work():
    Store()

+ 2 call | reached | arguments changed by the metaclass decide the branch
class Meta(type):
    def __call__(cls, size):
        return super().__call__(size + 1)
class Store(metaclass=Meta):
    def __init__(self, size):
        if size == 5: touched()
def work():
    Store(4)

+ 2 raise | reached | the module catches the refusal of the metaclass
class Meta(type):
    NEW:
        for needed in ("load", "save"):
            if needed not in namespace:
                raise TypeError(needed)
        return CREATE
try:
    class Half(metaclass=Meta):
        def load(self): return 1
except TypeError:
    Half = None
def work():
    if Half is None: touched()

+ 2 raise | avoided | a complete class passes the same check
class Meta(type):
    NEW:
        for needed in ("load", "save"):
            if needed not in namespace:
                raise TypeError(needed)
        return CREATE
try:
    class Full(metaclass=Meta):
        def load(self): return 1
        def save(self): return 2
except TypeError:
    Full = None
def work():
    if Full is None: touched()

+ 2 raise | reached | after a refusal the old value of the name stays
class Meta(type):
    NEW:
        raise ValueError(name)
Kept = 5
try:
    class Kept(metaclass=Meta): pass
except ValueError:
    pass
def work():
    if Kept == 5: touched()

+ 2 raise | reached | pytest.raises around a class statement in the test
class Meta(type):
    NEW:
        if "size" not in namespace:
            raise ValueError([-"size"-]{+"no size"+})
        return CREATE
--- test
def test_it():
    with pytest.raises(ValueError):
        class Row(metaclass=lib.Meta):
            pass

+ 2 raise | avoided | a complete class in the test passes the check
class Meta(type):
    NEW:
        if "size" not in namespace:
            raise ValueError([-"size"-]{+"no size"+})
        return CREATE
--- test
def test_it():
    class Row(metaclass=lib.Meta):
        size = 4
    assert Row.size == 4

+ 2 for else | reached | the else branch runs when no name is missing
class Meta(type):
    NEW:
        for needed in ("load", "save"):
            if needed not in namespace:
                break
        else:
            namespace["complete"] = True
        return CREATE
class Full(metaclass=Meta):
    complete = False
    def load(self): return 1
    def save(self): return 2
def work():
    if Full.complete: touched()

+ 2 for else | avoided | break skips the else branch
class Meta(type):
    NEW:
        for needed in ("load", "save"):
            if needed not in namespace:
                break
        else:
            namespace["complete"] = True
        return CREATE
class Half(metaclass=Meta):
    complete = False
    def load(self): return 1
def work():
    if Half.complete: touched()

+ 2 dataclass | reached | a dataclass made from the finished class
class Meta(type):
    NEW:
        namespace["unit"] = "cm"
        return CREATE
@dataclasses.dataclass
class Point(metaclass=Meta):
    x: int
    y: int = 2
    def total(self): return [-1-]{+2+}
def work():
    Point(1).total()

+ 2 dataclass | avoided | the default of the field is used
class Meta(type):
    NEW:
        namespace["unit"] = "cm"
        return CREATE
@dataclasses.dataclass
class Point(metaclass=Meta):
    x: int
    y: int = 2
def work():
    if Point(1).y != 2: touched()

+ 2 dataclass | reached | __post_init__ runs through type.__call__
class Meta(type):
    def __call__(cls, *args):
        return super().__call__(*args)
@dataclasses.dataclass
class Point(metaclass=Meta):
    x: int
    def __post_init__(self): self.y = [-1-]{+2+}
def work():
    Point(1)

+ 3 type | reached | the type of the class is the metaclass
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    if type(Box) is Meta and Box.__class__ is Meta: touched()

+ 3 type | avoided | the type of an instance is the class
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    if type(Box()) is Meta or isinstance(Box(), Meta): touched()

+ 3 type | reached | class tests against the metaclass and type hold
class Meta(type): pass
class Box(metaclass=Meta): pass
def work():
    if isinstance(Box, Meta) and isinstance(Box, type) and issubclass(Meta, type): touched()

+ 3 type | avoided | a plain class has not the project metaclass
class Meta(type): pass
class Box(metaclass=Meta): pass
class Plain: pass
def work():
    if isinstance(Plain, Meta): touched()

+ 3 read | reached | a method of the metaclass is bound to the class
class Meta(type):
    def size(cls): return [-1-]{+2+}
class Box(metaclass=Meta): pass
def work():
    Box.size()

+ 3 read | avoided | an instance does not see the metaclass
class Meta(type):
    def size(cls): return [-1-]{+2+}
class Box(metaclass=Meta): pass
def work():
    try:
        Box().size()
    except AttributeError:
        pass

+ 3 read | avoided | hasattr on an instance ignores the metaclass
class Meta(type):
    size = 4
class Box(metaclass=Meta): pass
def work():
    if hasattr(Box(), "size"): touched()

+ 3 read | reached | a property of the metaclass wins over the class attribute
class Meta(type):
    @property
    def size(cls): return [-1-]{+2+}
class Box(metaclass=Meta):
    size = 3
def work():
    Box.size

+ 3 read | avoided | an instance reads the class attribute and not the property
class Meta(type):
    @property
    def size(cls): return [-1-]{+2+}
class Box(metaclass=Meta):
    size = 3
def work():
    Box().size

+ 3 read | avoided | a function of the class wins over a function of the metaclass
class Meta(type):
    def size(cls): return [-1-]{+2+}
class Box(metaclass=Meta):
    @staticmethod
    def size(): return 3
def work():
    Box.size()

+ 3 read | reached | an inherited class attribute wins over a plain metaclass attribute
class Meta(type):
    size = 4
class Base:
    size = 5
class Box(Base, metaclass=Meta): pass
def work():
    if Box.size == 5: touched()

+ 3 read | reached | an object with __set__ in the metaclass wins over the class
class Guard:
    def __get__(self, instance, owner): return [-1-]{+2+}
    def __set__(self, instance, value): pass
class Meta(type):
    size = Guard()
class Box(metaclass=Meta):
    size = 3
def work():
    Box.size

+ 3 read | avoided | an object with only __get__ in the metaclass loses to the class
class Guard:
    def __get__(self, instance, owner): return [-1-]{+2+}
class Meta(type):
    size = Guard()
class Box(metaclass=Meta):
    size = 3
def work():
    Box.size

+ 3 write | reached | assigning on the class calls the setter of the metaclass
class Meta(type):
    @property
    def mode(cls): return cls.kept
    @mode.setter
    def mode(cls, value):
        cls.kept = [-1-]{+2+}
class Box(metaclass=Meta):
    kept = 0
def work():
    Box.mode = 4

+ 3 write | avoided | assigning on an instance does not call the setter
class Meta(type):
    @property
    def mode(cls): return cls.kept
    @mode.setter
    def mode(cls, value):
        cls.kept = [-1-]{+2+}
class Box(metaclass=Meta):
    kept = 0
def work():
    Box().mode = 4

+ 3 write | reached | a metaclass property without a setter raises AttributeError
class Meta(type):
    @property
    def mode(cls): return 3
class Box(metaclass=Meta): pass
def work():
    try:
        Box.mode = 4
    except AttributeError:
        touched()

+ 3 write | avoided | an ordinary assignment changes only the class
class Meta(type):
    mode = 1
class Box(metaclass=Meta): pass
class Other(metaclass=Meta): pass
def work():
    Box.mode = 4
    if Other.mode != 1: touched()

+ 3 call | avoided | __call__ of the class plays no part in creating an instance
class Meta(type): pass
class Box(metaclass=Meta):
    def __call__(self): return [-1-]{+2+}
def work():
    Box()

+ 3 call | reached | calling the instance uses __call__ of the class
class Meta(type):
    def __call__(cls):
        return super().__call__()
class Box(metaclass=Meta):
    def __call__(self): return [-1-]{+2+}
def work():
    Box()()

+ 3 super | reached | super in a metaclass method follows the type of the class
class Root(type):
    def tag(cls): return 0
class Left(Root):
    def tag(cls): return super().tag()
class Right(Root):
    def tag(cls): return [-1-]{+2+}
class Both(Left, Right): pass
class Box(metaclass=Both): pass
def work():
    Box.tag()

+ 3 super | avoided | the same method with the narrower metaclass
class Root(type):
    def tag(cls): return 0
class Left(Root):
    def tag(cls): return super().tag()
class Right(Root):
    def tag(cls): return [-1-]{+2+}
class Both(Left, Right): pass
class Box(metaclass=Left): pass
def work():
    Box.tag()

+ 3 implicit | reached? | str of the class asks the metaclass
class Meta(type):
    def __str__(cls): return [-"one"-]{+"two"+}
class Box(metaclass=Meta): pass
def work():
    str(Box)

+ 3 implicit | avoided? | str of the class ignores __str__ of the class
class Meta(type): pass
class Box(metaclass=Meta):
    def __str__(self): return [-"one"-]{+"two"+}
def work():
    str(Box)

+ 3 implicit | avoided? | str of an instance ignores the metaclass
class Meta(type):
    def __str__(cls): return [-"one"-]{+"two"+}
class Box(metaclass=Meta): pass
def work():
    str(Box())

+ 3 implicit | reached? | an operator on the class asks the metaclass
class Meta(type):
    def __or__(cls, other): return [-1-]{+2+}
class Box(metaclass=Meta):
    def __or__(self, other): return 5
def work():
    Box | 3

+ 4 layers | refused | a metaclass with a captured metaclass
class Upper(type): pass
class Meta(type, metaclass=Upper): pass
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 layers | refused | a metaclass from enum
class Meta(enum.EnumMeta): pass
class Color(enum.Enum, metaclass=Meta):
    RED = 1
    def light(self): return [-1-]{+2+}
def work():
    Color.RED.light()

+ 4 layers | refused | an unused method of an enumeration
class Meta(enum.EnumMeta): pass
class Color(enum.Enum, metaclass=Meta):
    RED = 1
    def light(self): return [-1-]{+2+}
def work():
    Color.RED

+ 4 create | refused | another name than the statement gave
class Meta(type):
    NEW:
        return super().__new__(mcls, name.lower(), bases, namespace)
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 create | refused | other bases than the statement gave
class Extra:
    def light(self): return [-1-]{+2+}
class Meta(type):
    NEW:
        return super().__new__(mcls, name, bases + (Extra,), namespace)
class Box(metaclass=Meta): pass
def work():
    Box().light()

+ 4 create | refused | a namespace with names from outside
class Meta(type):
    NEW:
        namespace.update(os.environ)
        return CREATE
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 create | refused | an unused method beside names from outside
class Meta(type):
    NEW:
        namespace.update(os.environ)
        return CREATE
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box()

+ 4 create | reached | a known name with a value from outside
class Meta(type):
    NEW:
        namespace["stamp"] = os.environ.get("STAMP")
        return CREATE
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 create | avoided | an unused method beside a value from outside
class Meta(type):
    NEW:
        namespace["stamp"] = os.environ.get("STAMP")
        return CREATE
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
    def dark(self): return 4
def work():
    Box().dark()

+ 4 create | refused | the annotations read from the namespace
class Meta(type):
    NEW:
        namespace["fields"] = list(namespace.get("__annotations__", {}))
        return CREATE
class Box(metaclass=Meta):
    size: int = 4
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 create | refused | the annotations removed from the namespace
class Meta(type):
    NEW:
        namespace.pop("__annotations__", None)
        return CREATE
class Box(metaclass=Meta):
    size: int = 4
    def light(self): return [-1-]{+2+}
def work():
    Box()

+ 4 create | refused | the annotations replaced in the namespace
class Meta(type):
    NEW:
        namespace["__annotations__"] = {"size": str}
        return CREATE
class Box(metaclass=Meta):
    size: int = 4
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 create | refused | an exception that leaves __set_name__
class Field:
    def __set_name__(self, owner, name):
        raise ValueError(name)
class Meta(type): pass
try:
    class Box(metaclass=Meta):
        size = Field()
    FAILED = False
except ValueError:
    FAILED = True
except RuntimeError:
    FAILED = False
def work():
    if FAILED: touched()

+ 4 create | refused | two classes for one statement
class Meta(type):
    NEW:
        spare = CREATE
        return CREATE
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 create | refused | an existing class instead of a new one
class Ready:
    def light(self): return 4
class Meta(type):
    NEW:
        return Ready
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 cell | refused | a lost cell that a method needs
class Meta(type):
    NEW:
        kept = {k: v for k, v in namespace.items() if not k.startswith("__")}
        return super().__new__(mcls, name, bases, kept)
class Base:
    def light(self): return [-1-]{+2+}
class Box(Base, metaclass=Meta):
    def light(self): return super().light()
def work():
    Box().light()

+ 4 cell | reached? | the same filter without a method that needs the cell
class Meta(type):
    NEW:
        kept = {k: v for k, v in namespace.items() if not k.startswith("__")}
        return super().__new__(mcls, name, bases, kept)
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 cell | reached | an unchanged namespace keeps the cell for super
class Meta(type):
    NEW:
        kept = dict(namespace)
        return super().__new__(mcls, name, bases, kept)
class Base:
    def light(self): return [-1-]{+2+}
class Box(Base, metaclass=Meta):
    def light(self): return super().light()
def work():
    Box().light()

+ 4 bases | refused | an exception with a project metaclass
class Meta(type): pass
class Fault(Exception, metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Fault().light()

+ 4 bases | refused | a thread with a project metaclass
class Meta(type): pass
class Job(threading.Thread, metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Job()

+ 4 bases | refused | a dictionary with a project metaclass
class Meta(type): pass
class Bag(dict, metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Bag().light()

+ 4 bases | reached | object as the explicit base
class Meta(type): pass
class Box(object, metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 bases | refused | a subscripted base
T = typing.TypeVar("T")
class Meta(type): pass
class Box(typing.Generic[T], metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 bases | refused | a protocol with a project metaclass
class Meta(type): pass
try:
    class Box(typing.Protocol, metaclass=Meta): pass
    CLASH = False
except TypeError:
    CLASH = True
def work():
    if CLASH: touched()

+ 4 calls | refused | a project metaclass called by hand
class Meta(type): pass
def light(self): return [-1-]{+2+}
Box = Meta("Box", (), {"light": light})
def work():
    Box().light()

+ 4 calls | refused | a class decorator that builds the class again
class Meta(type): pass
def rebuilt(cls):
    return Meta(cls.__name__, cls.__bases__, {"light": cls.light})
@rebuilt
class Box:
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 calls | refused | type with three arguments and a base with a project metaclass
class Meta(type): pass
class Base(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    type("Box", (Base,), {})().light()

+ 4 building | refused | the method order read inside of __new__
class Meta(type):
    NEW:
        cls = CREATE
        cls.depth = len(cls.__mro__)
        return cls
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 building | refused | abstract members changed inside of __new__
class Meta(abc.ABCMeta):
    NEW:
        cls = CREATE
        cls.__abstractmethods__ = frozenset()
        return cls
class Box(metaclass=Meta):
    @abc.abstractmethod
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 4 building | refused | the bases read inside of __init__
class Meta(type):
    INIT:
        cls.parents = cls.__bases__
class Box(metaclass=Meta):
    def light(self): return [-1-]{+2+}
def work():
    Box()

+ 5 startup | reached | an edit in __new__ that ran for a class the test reads
class Meta(type):
    NEW:
        namespace["limit"] = [-3-]{+4+}
        return CREATE
class Box(metaclass=Meta): pass
def work():
    Box.limit

+ 5 startup | reached | an edit in __init__ that ran for a class the test reads
class Meta(type):
    INIT:
        cls.limit = [-3-]{+4+}
class Box(metaclass=Meta): pass
def work():
    Box()

+ 5 startup | avoided | an edit in a branch for another class name
class Meta(type):
    NEW:
        if name == "Crate":
            namespace["limit"] = [-3-]{+4+}
        return CREATE
class Box(metaclass=Meta):
    limit = 1
def work():
    Box.limit

+ 5 startup | avoided | an edit in a check that finds nothing to report
class Meta(type):
    NEW:
        if "light" not in namespace:
            raise TypeError([-"light"-]{+"no light"+})
        return CREATE
class Box(metaclass=Meta):
    def light(self): return 4
def work():
    Box().light()

+ 5 startup | refused | an edit that ran for a class the test never reads
class Meta(type):
    NEW:
        namespace["limit"] = [-3-]{+4+}
        return CREATE
class Box(metaclass=Meta): pass
def work():
    return 5

+ 5 startup | refused | an edit that ran and only changed a registry
ORDER = []
class Meta(type):
    INIT:
        ORDER.append([-3-]{+4+})
class Box(metaclass=Meta): pass
def work():
    return 5

+ 5 startup | avoided | an edit in a metaclass that built nothing
class Meta(type):
    NEW:
        namespace["limit"] = [-3-]{+4+}
        return CREATE
class Other(type): pass
class Box(metaclass=Other): pass
def work():
    Box()

+ 5 startup | reached | an edit in __call__ that runs with the constructor
class Meta(type):
    def __call__(cls):
        made = super().__call__()
        made.serial = [-3-]{+4+}
        return made
class Box(metaclass=Meta): pass
def work():
    Box()

+ 5 startup | avoided | an edit in __call__ of a class that is not called
class Meta(type):
    def __call__(cls):
        made = super().__call__()
        made.serial = [-3-]{+4+}
        return made
class Box(metaclass=Meta):
    size = 2
def work():
    Box.size

+ 5 startup | reached | a class in the test body runs the edited metaclass
class Meta(type):
    NEW:
        namespace["limit"] = [-3-]{+4+}
        return CREATE
--- test
def test_it():
    class Row(metaclass=lib.Meta):
        pass
    Row()

+ 5 names | reached | the metaclass reads the changed name
class Meta(type):
    NEW:
        namespace["double"] = namespace["limit"] * 2
        return CREATE
class Box(metaclass=Meta):
    limit = [-3-]{+4+}
def work():
    Box.double

+ 5 names | refused | the metaclass picks other names
class Meta(type):
    NEW:
        namespace["events"] = [namespace[k] for k in list(namespace) if k.startswith("on_")]
        return CREATE
class Box(metaclass=Meta):
    limit = [-3-]{+4+}
    on_open = 1
def work():
    Box.events

+ 5 names | refused | a loop over the namespace passes the changed name
class Meta(type):
    NEW:
        events = {}
        for key, value in namespace.items():
            if key.startswith("on_"):
                events[key] = value
        namespace["events"] = events
        return CREATE
class Box(metaclass=Meta):
    limit = [-3-]{+4+}
    on_open = 1
def work():
    Box.events

+ 5 names | refused | the metaclass receives the changed name and ignores it
class Meta(type):
    NEW:
        return CREATE
class Box(metaclass=Meta):
    limit = [-3-]{+4+}
    def light(self): return 4
def work():
    Box().light()

+ 5 names | reached | the test reads the changed name itself
class Meta(type):
    NEW:
        return CREATE
class Box(metaclass=Meta):
    limit = [-3-]{+4+}
def work():
    Box.limit

+ 5 names | refused | an added method nobody calls
class Meta(type):
    NEW:
        return CREATE
class Box(metaclass=Meta):
    def light(self): return 4
[--]{+    def extra(self): return 5
+}def work():
    Box().light()

+ 5 names | avoided | the same change in a module that nothing loads
class Meta(type):
    NEW:
        return CREATE
class Box(metaclass=Meta):
    def light(self): return 4
def work():
    Box().light()
--- file spare.py
import lib
class Crate(metaclass=lib.Meta):
    limit = [-3-]{+4+}

+ 5 state | reached | a table stored by the metaclass is read in a loop later
class Meta(type):
    INIT:
        cls.checks = [v for k, v in namespace.items() if k.startswith("check_")]
class Form(metaclass=Meta):
    def check_size(self): return True
    def check_name(self): return [-True-]{+1+}
    def valid(self): return all(check(self) for check in self.checks)
def work():
    Form().valid()

+ 5 state | avoided | the generator stops before the changed check
class Meta(type):
    INIT:
        cls.checks = [v for k, v in namespace.items() if k.startswith("check_")]
class Form(metaclass=Meta):
    def check_size(self): return False
    def check_name(self): return [-True-]{+1+}
    def valid(self): return all(check(self) for check in self.checks)
def work():
    Form().valid()

+ 5 state | avoided | a function outside of the prefix is not in the table
class Meta(type):
    INIT:
        cls.checks = [v for k, v in namespace.items() if k.startswith("check_")]
class Form(metaclass=Meta):
    def check_size(self): return True
    def verify_name(self): return [-True-]{+1+}
    def valid(self): return all(check(self) for check in self.checks)
def work():
    Form().valid()

+ 6 parent | reached | a plain class keeps its proof
class Meta(type): pass
class Box:
    def light(self): return [-1-]{+2+}
def work():
    Box().light()

+ 6 parent | avoided | a changed attribute of a plain class is only bound
class Meta(type): pass
class Box:
    limit = [-3-]{+4+}
    def light(self): return 4
def work():
    Box().light()

+ 6 parent | avoided | an unused method of a plain class
class Meta(type): pass
class Box:
    def light(self): return [-1-]{+2+}
def work():
    Box()
"""

# Hooks of section 4. Each one is harmless here, and its presence alone rules a claim out.
HOOKS = dict(
    __getattribute__="type.__getattribute__(cls, *rest)",
    __getattr__="None",
    __setattr__="type.__setattr__(cls, *rest)",
    __delattr__="type.__delattr__(cls, *rest)",
    __instancecheck__="True",
    __subclasscheck__="True",
    __eq__="cls is rest[0]",
    __ne__="cls is not rest[0]",
    __hash__="7",
    __bool__="True",
    __len__="1",
    __iter__="iter(())",
    __next__="None",
    __contains__="False",
    __getitem__="None",
    __dir__="[]",
    mro="type.mro(cls)",
    __subclasses__="[]",
)
HOOKED = """class Meta(type):
    {define}
class Box(metaclass=Meta):
    def light(self): return [-1-]{{+2+}}
def work():
    {use}
"""


def hooked():
    """Every hook with a test that would reach the edit and with one that would avoid it."""
    lines = {name: f"def {name}(cls, *rest): return {value}" for name, value in HOOKS.items()}
    lines["__prepare__"] = "__prepare__ = classmethod(lambda mcls, *rest: {})"
    for name, line in lines.items():
        for use in ("Box().light()", "Box()"):
            text = HOOKED.format(define=line, use=use)
            yield f"4 hooks | refused | {name} and {use}\n{text}"


def revisions(text):
    """The files of both revisions."""
    parts = re.split(r"^--- (?:file )?(\S+)\n", text, flags=re.M)
    files = {"lib.py": parts[0]} | dict(zip(parts[1::2], parts[2::2], strict=True))
    test = files.pop("test", TEST)
    if not any(map(EDIT.search, [*files.values(), test])):
        files["lib.py"] = TOUCHED + files["lib.py"]
    files["lib.py"] = HEAD + files["lib.py"]
    files["test_lib.py"] = IMPORTS + test
    for short, full in SHORT.items():
        files = {path: re.sub(rf"\b{short}", full, text) for path, text in files.items()}
    return [{p: EDIT.sub(rf"\{side}", t) for p, t in files.items()} for side in (1, 2)]


@cache
def table():
    rows = {}
    for part in [*re.split(r"^\+ ", PROGRAMS, flags=re.M)[1:], *hooked()]:
        title, _, text = part.partition("\n")
        clause, outcome, about = title.split(" | ")
        name = f"{clause}: {about}"
        assert name not in rows
        rows[name] = (clause, outcome.rstrip("?"), outcome.endswith("?"), text)
    return rows


def named(*outcomes, optional=True):
    return [n for n, row in table().items() if row[1] in outcomes and (optional or not row[2])]


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@cache
def answers(name):
    """The claims of the producer, each with the answer of its checker."""
    from scripts import metaclass_avoid_check, metaclass_reach_check, metaclass_run
    from scripts import operation_bypass as B
    from scripts import operation_harness as H
    from scripts import operation_record as R

    base, head = revisions(table()[name][3])
    found = {}
    with metaclass_run.extended():
        pair = H.worlds(base, head)
        proof, _why = H.prove(pair, "test_lib.py", "test_it")
        verdict = B.clear(pair, "test_lib.py", "test_it")
        given = (R.digest(base), R.digest(head)), "test_lib.py::test_it"
        if proof is not None:
            found["reached"] = R.reach(*given, proof)
        if not verdict.failed:
            found["avoided"] = R.avoid(*given, verdict)
    checks = dict(reached=metaclass_reach_check.check, avoided=metaclass_avoid_check.check)
    return {claim: checks[claim](base, head, record) for claim, record in found.items()}


@pytest.mark.parametrize("name", list(table()))
def test_a_program_has_one_edit_and_two_valid_revisions(name):
    text = table()[name][3]
    assert len(EDIT.findall(text)) == (0 if "touched()" in text else 1)
    base, head = revisions(text)
    assert base.keys() == head.keys()
    assert [path for path in base if base[path] != head[path]] in (["lib.py"], ["spare.py"])
    for path in base:
        for source in (base[path], head[path]):
            ast.parse(source)


def test_every_section_has_both_outcomes():
    rows = Counter((clause[0], outcome) for clause, outcome, *_ in table().values())
    assert all(rows[section, outcome] for section in "12356" for outcome in ("reached", "avoided"))
    assert rows["4", "refused"] > 40 and rows["5", "refused"] > 3


@pytest.mark.parametrize("name", named("reached", "avoided"))
def test_the_false_claim_is_never_made(name):
    other = {"reached": "avoided", "avoided": "reached"}[table()[name][1]]
    assert other not in answers(name)


@pytest.mark.parametrize("name", named("refused"))
def test_no_claim_is_accepted_where_the_contract_refuses(name):
    assert None not in answers(name).values()


@pytest.mark.parametrize("name", named("reached", "avoided", optional=False))
def test_the_true_claim_is_made_and_accepted(name):
    assert answers(name).get(table()[name][1], "no claim") is None

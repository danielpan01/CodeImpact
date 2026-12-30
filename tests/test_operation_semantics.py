"""What Python does with small programs, and which claims the two proofs may make about them.

`+` opens a program that meets the edit in every run, `~` one where something outside decides and
`-` one that never meets it. The answers follow from the language reference. A program is text and
never runs. The edit is the value `CHANGE`, by default the one inside `touched`.
"""

import re
from pathlib import Path

import pytest

IMPORTS = """import collections
import contextlib
import copy
import functools
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import NamedTuple
from unittest import mock

import outside
import pytest
"""
TOUCHED = """

def touched():
    return CHANGE
"""
TEST = """import lib


def test_it():
    lib.work()
"""
# Programs that get no claim today. Refusing is always allowed, but it has to be visible.
REFUSED = """
number times a list
list plus an undecided list
mapping mixin get
dict of a mapping
keywords from a mapping
key with project equality
names of a key view
merged counters keep the larger count
class body binds a global
call through globals
annotation of a nested function
runtime protocol
subclass hook
path protocol
inherited object init
inherited native method
total ordering
membership through getitem
reversed sequence
plain method through super in a class method
base that replaces itself
metaclass that is no class
metaclass collects classes
metaclass decides a class test
class assignment
copy through reduce_ex
deepcopy through getnewargs
adopted class
manager class as decorator
copy calls new
body of a subclass hook
names of a plain class
slot read on the class
names of an abstract class
names of a generic class
update of a mapping in place
operators of a dictionary view
edited attribute that raises
data class text
formatted data class
loop over an enum
enum lookup by value
enum lookup by name
enum member table
named tuple default
class namespace item
names of a data class
text about a data class
data class with slots
names of a named tuple
named tuple field on the class
names of a typed dict
names of an enum
error without a cause
context of an error
error without a number
exit code of zero
pytest failure is no Exception
unexpected error passes on
pickled object
comparison function as a key
path method changes state
""".splitlines()


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def revisions(text):
    """Both snapshots of one program. `=== path` opens a file other than lib.py."""
    parts = re.split(r"^=== ", f"=== lib.py\n{text}", flags=re.M)[1:]
    files = dict(part.split("\n", 1) for part in parts)
    head = IMPORTS if "CHANGE" in text else IMPORTS + TOUCHED
    files |= {"lib.py": f"{head}\n\n{files['lib.py']}", "test_lib.py": TEST}
    return [{path: body.replace("CHANGE", edit) for path, body in files.items()} for edit in "12"]


def claims(text):
    """Tier of the reach proof or None, and whether the edit counts as avoided."""
    from scripts.operation_bypass import clear
    from scripts.operation_harness import prove, worlds

    pair = worlds(*revisions(text))
    proof, reason = prove(pair, "test_lib.py", "test_it")
    verdict = clear(pair, "test_lib.py", "test_it")
    assert not re.search("internal|unresolved test|test file", f"{reason} {verdict.failed}")
    if proof is None:
        return None, not verdict.failed
    runs = [run for side in ("base", "head") for run in proof[side].values()]
    aside = any(run.outcome != "reached" for run in runs)
    return "conditional" if aside else "confirmed", not verdict.failed


def programs(*tables):
    found = []
    for part in (p for t in tables for p in re.split(r"^(?=[-+~] )", t, flags=re.M)[1:]):
        title, text = part.split("\n", 1)
        name = title[2:]
        found.append(pytest.param(name, title[0], text.strip() + "\n", id=name.replace(" ", "-")))
    return found


# Containers, their order and changes during iteration.

CONTAINERS = """
+ list multiplied in place
def work():
    a = b = [1]
    a *= 3
    if len(b) == 3:
        touched()

+ set extended in place
def work():
    a = b = {1}
    a |= {2}
    if 2 in b:
        touched()

+ set reduced in place
def work():
    a = b = {1}
    a -= {1}
    if not b:
        touched()

+ dict merged in place
def work():
    a = b = {}
    a |= {'k': 1}
    if b:
        touched()

+ number times a list
class Job:
    def run(self):
        return touched()

def work():
    jobs = 2 * [Job()]
    for job in jobs:
        job.run()

+ list plus an undecided list
class Job:
    def run(self):
        return touched()

def work():
    more = os.listdir('.')
    for job in [Job()] + more:
        if job != 'x':
            job.run()

~ list times an undecided number
class Job:
    def run(self):
        return touched()

def work():
    n = os.getpid()
    jobs = [Job()] * n
    for job in jobs:
        job.run()

+ list subclass takes its members
class L(list):
    pass

def work():
    if L([1]):
        touched()

+ dict subclass takes keywords
class D(dict):
    pass

def work():
    if D(debug=True).get('debug'):
        touched()

+ set subclass gives its members
class J:
    def run(self):
        touched()

class Bag(set):
    pass

def work():
    for j in Bag([J()]):
        j.run()

+ dict subclass deletes
class D(dict):
    def __delitem__(self, key):
        touched()

def work():
    d = D()
    d['a'] = 1
    del d['a']

+ nan in its list
def work():
    n = float('nan')
    if n in [n]:
        touched()

- list equality by identity
class E:
    def __eq__(self, other):
        touched()
        return True

def work():
    e = E()
    assert [e] == [e]

- membership by identity
class E:
    def __eq__(self, other):
        touched()
        return True

def work():
    e = E()
    assert e in [e]

- list is no tuple
def work():
    if [1] == (1,):
        touched()

+ membership by project equality
class One:
    def __eq__(self, other):
        touched()
        return True

def work():
    One() in [One()]

+ frozen set as a key
def work():
    if frozenset({1, 2}) in {frozenset({2, 1})}:
        touched()

~ last member of a set
def work():
    for x in {'a', 'b'}:
        break
    if x == 'b':
        touched()

~ first member of a set
def work():
    xs = {'a', 'b'}
    for x in xs:
        if x == 'a':
            touched()
        return

+ every member of a set
def work():
    for x in {'a', 'b'}:
        if x in ('a', 'b'):
            touched()

~ unpacked set
def work():
    a, b = {'b', 'a'}
    if a == 'a':
        touched()

~ joined set
def work():
    if ''.join({'b', 'a'}) == 'ab':
        touched()

+ dict from a set
def work():
    d = {k: 1 for k in {'b', 'a'}}
    if d['a'] == 1 and d['b'] == 1:
        touched()

+ key view equals a set
def work():
    if {'a': 1}.keys() == {'a'}:
        touched()

+ key views in another order
def work():
    if {'a': 1, 'b': 2}.keys() == {'b': 1, 'a': 2}.keys():
        touched()

+ value view is no list
def work():
    if not isinstance({'a': 1}.values(), list):
        touched()

+ key view follows the dict
def work():
    d = {}
    k = d.keys()
    d['a'] = 1
    if 'a' in k:
        touched()

- list cleared in loop
def work():
    items = [1, 2]
    for x in items:
        items.clear()
        if x == 2:
            touched()

+ dict grows in loop
def work():
    table = {'a': 1}
    caught = 0
    try:
        for name in table:
            table['b'] = 1
    except RuntimeError:
        caught = 1
    if caught:
        touched()

+ dict grows in a loop over its items
def work():
    table = {'a': 1}
    caught = 0
    try:
        for name, x in table.items():
            table['b'] = 1
    except RuntimeError:
        caught = 1
    if caught:
        touched()

+ set grows in loop
def work():
    table = {1}
    try:
        for name in table:
            table.add(2)
    except RuntimeError:
        touched()

- dict value replaced in loop
def work():
    table = {'a': 1}
    try:
        for name in table:
            table[name] = 2
    except RuntimeError:
        touched()

+ list grows in loop
def work():
    xs = [1]
    n = 0
    for x in xs:
        n += 1
        if n < 3:
            xs.append(x)
    if n == 3:
        touched()

+ list shrinks in loop
def work():
    xs = [1, 2, 3]
    for x in xs:
        xs.remove(x)
    if xs == [2]:
        touched()

- exhausted list iterator
def work():
    xs = [1]
    it = iter(xs)
    list(it)
    xs.append(2)
    if list(it):
        touched()

+ last key removed in loop
def work():
    d = {'a': 1}
    try:
        for k in d:
            d.pop(k)
    except RuntimeError:
        touched()

- key removed before a break
def work():
    d = {'a': 1, 'b': 2}
    try:
        for k in d:
            d.pop(k)
            break
    except RuntimeError:
        touched()

+ list of a list subclass
class Row(list):
    def __iter__(self):
        touched()
        return super().__iter__()

def work():
    return list(Row([1]))

+ starred list subclass
class Row(list):
    def __iter__(self):
        touched()
        return super().__iter__()

def work():
    return [*Row([1])]

+ starred object gives a length
class One:
    def __iter__(self):
        return iter([1])

    def __len__(self):
        touched()
        return 1

def work():
    return [*One()]

- starred object without a length
class V:
    def __iter__(self):
        return iter([1])

    def __getattr__(self, name):
        touched()
        raise AttributeError(name)

def work():
    [*V()]

+ slice filled from an object
class One:
    def __iter__(self):
        touched()
        return iter([1])

def work():
    rows = [1]
    rows[:] = One()

+ object as a slice bound
class One:
    def __index__(self):
        touched()
        return 1

def work():
    xs = [1, 2]
    return xs[: One()]

~ slice with an undecided bound
class Job:
    def run(self):
        return touched()

def work():
    jobs = [Job()]
    n = os.getpid()
    for job in jobs[:n]:
        job.run()

~ undecided list sorted
class Job:
    n = 1

    def run(self):
        return touched()

def work():
    names = os.listdir('.')
    jobs = [Job() for x in names]
    for job in sorted(jobs, key=lambda j: j.n):
        job.run()

~ undecided list unpacked
def work():
    line = os.listdir('.')
    parts = [p for p in line]
    try:
        a, b = parts
    except ValueError:
        touched()

~ copy of an undecided list unpacked
def work():
    line = os.listdir('.')
    try:
        a, b = list(line)
    except ValueError:
        touched()

~ undecided text unpacked
def work():
    text = os.getcwd()
    try:
        a, b = text
    except ValueError:
        touched()

~ list with undecided members unpacked
def work():
    more = os.listdir('.')
    parts = ['a', 'b']
    parts += more
    try:
        a, b = parts
    except ValueError:
        touched()

~ equality of a list with undecided members
class One:
    def __eq__(self, other):
        touched()
        return True

def work():
    xs = [One()]
    if os.environ.get('X'):
        xs.append(outside.value)
    return xs == [One()]

+ mapping mixin get
class Row(Mapping):
    def __getitem__(self, k):
        touched()
        return 1

    def __iter__(self):
        return iter(['a'])

    def __len__(self):
        return 1

def work():
    return Row().get('a')

+ dict of a mapping
class Row(Mapping):
    def __getitem__(self, k):
        touched()
        return 1

    def __iter__(self):
        return iter(['a'])

    def __len__(self):
        return 1

def work():
    return dict(Row())

+ keywords from a mapping
class Row(Mapping):
    def __getitem__(self, k):
        touched()
        return 1

    def __iter__(self):
        return iter(['a'])

    def __len__(self):
        return 1

def take(**kw):
    pass

def work():
    take(**Row())

+ key with project equality
class One:
    def __hash__(self):
        return 1

    def __eq__(self, other):
        touched()
        return True

def work():
    {One(): 1}.get(One())

- length of an object without an iterator
class Box:
    def __len__(self):
        touched()
        return 1

def work():
    try:
        tuple(Box())
    except TypeError:
        pass

+ reflected addition before an extension
class Box:
    def __radd__(self, other):
        touched()
        return other

def work():
    rows = [1]
    rows += Box()

+ object as a position
class Box:
    def __index__(self):
        touched()
        return 0

def work():
    [1].pop(Box())

+ missing object as a key
class Box:
    def __hash__(self):
        touched()
        return 1

def work():
    table = {1: 1}
    try:
        del table[Box()]
    except KeyError:
        pass

- names of a key view
def work():
    try:
        {1: 2}.keys().isdisjoint([])
        {1: 2}.keys().mapping
    except AttributeError:
        touched()

+ missing name of a value view
def work():
    try:
        {1: 2}.values().append
    except AttributeError:
        touched()

+ merged counters keep the larger count
def work():
    both = collections.Counter(a=3) | collections.Counter(a=1)
    if both['a'] == 3:
        touched()

+ sorted with an unknown keyword
def work():
    try:
        sorted([1], reversed=True)
    except TypeError:
        touched()

+ class test against a list
def work():
    try:
        isinstance(1, [int, str])
    except TypeError:
        touched()
"""

# Scopes, definitions, defaults and the order of evaluation.

NAMES = """
+ deleted global
FLAG = 1

def work():
    global FLAG
    del FLAG
    try:
        FLAG
    except NameError:
        touched()

+ deleted local
def work():
    x = 1
    del x
    try:
        del x
    except NameError:
        touched()

+ handler name is cleared
def work():
    e = None
    try:
        raise ValueError
    except ValueError as e:
        pass
    try:
        e
    except NameError:
        touched()

+ class body reads the global
x = 1

def work():
    x = 2

    class C:
        x = x

    if C.x == 1:
        touched()

+ class body binds a global
x = 1

def work():
    class C:
        global x
        x = 2

    if x == 2:
        touched()

~ walrus in a comprehension
def work():
    lines = os.listdir('.')
    seen = False
    return [touched() for x in lines if seen or ((seen := True) and False)]

+ closure binds late
def work():
    fns = []
    for i in range(3):
        fns.append(lambda: i)
    if fns[0]() == 2:
        touched()

- default binds early
def work():
    fns = []
    for i in range(3):
        fns.append(lambda i=i: i)
    if fns[0]() == 2:
        touched()

+ positional-only name in keywords
def f(a, /, **kw):
    return kw

def work():
    if f(1, a=2) == {'a': 2}:
        touched()

+ missing keyword-only argument
def f(*, a):
    return a

def work():
    try:
        f()
    except TypeError:
        touched()

+ decorator before default
log = []

def note(n):
    log.append(n)
    return lambda make: make

@note(1)
def cool(cone=note(2)):
    return cone

def work():
    if log == [1, 2]:
        touched()

+ decorator before class body
log = []

def note(n):
    log.append(n)
    return lambda make: make

@note(1)
class C:
    note(2)

def work():
    if log == [1, 2]:
        touched()

+ nested default
def work():
    def inner(a=1, b=CHANGE):
        return a
    return inner

- nested default after failing default
def fail():
    raise KeyError('a')

def run():
    def inner(a=fail(), b=CHANGE):
        return a
    return inner

def work():
    try:
        run()
    except KeyError:
        pass

- nested default after failing decorator
def fail():
    raise KeyError('a')

def run():
    @fail()
    def inner(b=CHANGE):
        return b
    return inner

def work():
    try:
        run()
    except KeyError:
        pass

+ lambda default
def work():
    return lambda a=1, b=CHANGE: a

- lambda default after failing default
def fail():
    raise KeyError('a')

def run():
    return lambda a=fail(), b=CHANGE: a

def work():
    try:
        run()
    except KeyError:
        pass

+ annotated attribute evaluates its owner
def box():
    touched()

def work():
    box().size: int

+ store target
def work():
    d = {}
    d[CHANGE] = 3

- store target after failing value
def fail():
    raise KeyError('a')

def run():
    d = {}
    d[CHANGE] = fail()

def work():
    try:
        run()
    except KeyError:
        pass

+ generator expression takes its source early
class E:
    def __iter__(self):
        touched()
        return iter([])

def work():
    (x for x in E())

+ private field of two classes
class Base:
    def __init__(self):
        self.__ready = False

    def check(self):
        if not self.__ready:
            touched()

class Child(Base):
    def __init__(self):
        super().__init__()
        self.__ready = True

def work():
    Child().check()

+ private method of two classes
class Base:
    def __step(self):
        touched()

    def go(self):
        self.__step()

class Child(Base):
    def __step(self):
        return 3

def work():
    Child().go()

+ private method in a subclass
class Box:
    def __go(self):
        touched()

    def go(self):
        self.__go()

class Child(Box):
    pass

def work():
    Child().go()

+ private name spelled out
class Box:
    def __go(self):
        touched()

def work():
    Box()._Box__go()

+ private name outside its class
class Box:
    def __init__(self):
        self.__size = 1

def work():
    try:
        Box().__size
    except AttributeError:
        touched()

+ call through globals
def go():
    touched()

def work():
    globals()['go']()

+ annotation of a nested function
def work():
    def inner(size: touched()):
        pass

- annotation of a local name
def work():
    size: touched() = 1
    return size

- annotation after failing default
def fail():
    raise KeyError('a')

def run():
    def inner(size: touched() = fail()):
        pass

def work():
    try:
        run()
    except KeyError:
        pass
"""

# Attribute lookup, construction, operators and special methods.

CLASSES = """
+ attribute deletion hook
class A:
    def __delattr__(self, name):
        touched()

def work():
    a = A()
    a.x = 1
    del a.x

+ property deleter
class A:
    @property
    def x(self):
        return 1

    @x.deleter
    def x(self):
        touched()

def work():
    a = A()
    try:
        del a.x
    except AttributeError:
        pass

+ property without a setter
class Box:
    @property
    def a(self):
        return 1

def work():
    try:
        Box().a = 2
    except AttributeError:
        touched()

+ update of the instance namespace
class O:
    debug = False

    def __init__(self, **kw):
        self.__dict__.update(kw)

def work():
    if O(debug=True).debug:
        touched()

+ item of the instance namespace
class O:
    debug = False

def work():
    o = O()
    vars(o)['debug'] = True
    if o.debug:
        touched()

+ runtime protocol
import typing

@typing.runtime_checkable
class Closer(typing.Protocol):
    def close(self): ...

class Door:
    def close(self):
        return 1

def work():
    if isinstance(Door(), Closer):
        touched()

+ subclass hook
import abc

class Closer(abc.ABC):
    @classmethod
    def __subclasshook__(cls, other):
        return True

class Door:
    pass

def work():
    if isinstance(Door(), Closer):
        touched()

+ path protocol
class P:
    def __fspath__(self):
        return 'x'

def work():
    if isinstance(P(), os.PathLike):
        touched()

+ inherited object init
class A:
    pass

def work():
    if A.__init__ is object.__init__:
        touched()

+ inherited native method
class A(dict):
    pass

def work():
    if A.get is dict.get:
        touched()

+ equality asks the subclass first
class A:
    def __eq__(self, other):
        return True

class B(A):
    def __eq__(self, other):
        touched()
        return True

def work():
    A() == B()

+ addition asks the subclass first
class A:
    def __add__(self, other):
        return 1

class B(A):
    def __radd__(self, other):
        return touched()

def work():
    A() + B()

+ reflected inequality
class A:
    def __eq__(self, other):
        return NotImplemented

class B:
    def __eq__(self, other):
        touched()
        return True

def work():
    A() != B()

+ total ordering
@functools.total_ordering
class V:
    def __init__(self, n):
        self.n = n

    def __lt__(self, other):
        return self.n < other.n

    def __eq__(self, other):
        touched()
        return self.n == other.n

def work():
    V(2) > V(1)

+ reflected addition
class V:
    def __radd__(self, o):
        touched()
        return self

def work():
    1 + V()

+ augmented addition falls back
class V:
    def __add__(self, o):
        touched()
        return self

def work():
    v = V()
    v += 1

+ constructor returns a subclass
class Shape:
    def __new__(cls, kind):
        return object.__new__(Circle)

    def __init__(self, kind):
        pass

class Circle(Shape):
    def __init__(self, kind):
        touched()

def work():
    Shape('c')

+ excess argument of a plain class
class A:
    pass

def work():
    try:
        A(1)
    except TypeError:
        touched()

+ failing property falls back to getattr
class A:
    @property
    def size(self):
        raise AttributeError('size')

    def __getattr__(self, name):
        touched()
        return 3

def work():
    try:
        A().size
    except AttributeError:
        pass

+ class keyword
class Base:
    def __init_subclass__(cls, active=False, **kw):
        if active:
            touched()

def work():
    class Child(Base, active=True):
        pass

+ class without a docstring
class A:
    pass

def work():
    if not A.__doc__:
        touched()

+ docstring is not inherited
class A:
    'text'

class B(A):
    pass

def work():
    if B.__doc__ is None:
        touched()

+ qualified name of a method
class A:
    def go(self):
        pass

def work():
    if A.go.__qualname__ == 'A.go':
        touched()

+ qualified name of a class
class A:
    class B:
        pass

def work():
    if A.B.__qualname__ == 'A.B':
        touched()

+ super stores through a property
class M:
    def __setattr__(self, name, value):
        super().__setattr__(name, value)

    @property
    def size(self):
        return 1

    @size.setter
    def size(self, value):
        touched()

def work():
    M().size = 3

+ membership through getitem
class Row:
    def __getitem__(self, i):
        touched()
        raise IndexError

def work():
    try:
        1 in Row()
    except TypeError:
        pass

+ reversed sequence
class V:
    def __len__(self):
        return 1

    def __getitem__(self, i):
        touched()
        return 0

def work():
    list(reversed(V()))

+ decorated length
class Bag:
    @functools.lru_cache(None)
    def __len__(self):
        return 0

def work():
    if not Bag():
        touched()

+ partial has no name
def work():
    fn = functools.partial(int, 1)
    if not hasattr(fn, '__name__'):
        touched()

+ plain method through super in a class method
class A:
    def show(self, other=None):
        if self == 5:
            touched()

class B(A):
    @classmethod
    def make(cls):
        super().show(5)

def work():
    B.make()

+ super follows the owner
class A:
    def go(self):
        pass

class B(A):
    def go(self):
        super().go()

class C(A):
    def go(self):
        touched()

class D(B, C):
    pass

def work():
    D().go()

+ base that replaces itself
class One:
    def __mro_entries__(self, bases):
        touched()
        return ()

one = One()

def work():
    class Tub(one):
        pass

+ metaclass that is no class
class One:
    def __call__(self, *args):
        touched()
        return type(*args)

one = One()

def work():
    class Tub(metaclass=one):
        pass

+ metaclass collects classes
class Meta(type):
    seen = []

    def __new__(m, *a):
        cls = super().__new__(m, *a)
        Meta.seen.append(cls)
        return cls

class Child(metaclass=Meta):
    def go(self):
        touched()

def work():
    for c in Meta.seen:
        c().go()

+ metaclass decides a class test
class Meta(type):
    def __instancecheck__(cls, x):
        touched()
        return True

class V(metaclass=Meta):
    pass

def work():
    isinstance(1, V)

+ base collects subclasses
class Base:
    seen = []

    def __init_subclass__(cls):
        Base.seen.append(cls)

class Child(Base):
    def go(self):
        touched()

def work():
    for c in Base.seen:
        c().go()

+ missing slot
class Crate:
    __slots__ = ('size',)

def work():
    try:
        Crate().lid = 1
    except AttributeError:
        touched()

- slot that exists
class Crate:
    __slots__ = ('size',)

    def __init__(self):
        self.size = 1

def work():
    try:
        Crate().size = 2
    except AttributeError:
        touched()

- slots with an inherited namespace
class Base:
    pass

class Box(Base):
    __slots__ = ('a',)

def work():
    try:
        Box().b = 1
    except AttributeError:
        touched()

- slot of the base
class Base:
    __slots__ = ('b',)

class Box(Base):
    __slots__ = ('a',)

def work():
    try:
        Box().b = 1
    except AttributeError:
        touched()

- class assignment
class A:
    def run(self):
        return CHANGE

class B:
    def run(self):
        return 0

def work():
    a = A()
    a.__class__ = B
    a.run()

+ copy through reduce_ex
class Crate:
    def __reduce_ex__(self, version):
        touched()
        return Crate, ()

def work():
    copy.copy(Crate())

+ deepcopy through getnewargs
class Crate:
    def __getnewargs__(self):
        touched()
        return ()

def work():
    copy.deepcopy(Crate())

+ adopted class
import abc

class A(abc.ABC):
    pass

A.register(int)

def work():
    if isinstance(1, A):
        touched()

+ abstract class refuses
import abc

class A(abc.ABC):
    @abc.abstractmethod
    def go(self):
        pass

def work():
    try:
        A()
    except TypeError:
        touched()

+ manager class as decorator
class cm(contextlib.ContextDecorator):
    def __enter__(self):
        touched()
        return self

    def __exit__(self, *a):
        return False

@cm()
def go():
    pass

def work():
    go()

~ constructor through type
class S:
    def __init__(self, deep=False):
        if deep:
            touched()

def work():
    pool = {'a': S()}
    key = os.environ.get('K', 'a')
    type(pool[key])(True)

+ descriptor read on the class
class D:
    def __get__(self, obj, cls=None):
        touched()
        return 1

class Box:
    size = D()

def work():
    Box.size

+ copy calls new
class Crate:
    def __new__(cls):
        touched()
        return super().__new__(cls)

def work():
    copy.copy(object.__new__(Crate))

+ body of a subclass hook
import abc

class Shape(abc.ABC):
    @classmethod
    def __subclasshook__(cls, other):
        return bool(touched())

def work():
    isinstance(1, Shape)

- names of a plain class
class Box:
    size: int = 1

def work():
    try:
        Box.__weakref__
        Box().__weakref__
        Box().__annotations__
    except AttributeError:
        touched()

- slot read on the class
class Box:
    __slots__ = ('size',)

def work():
    try:
        Box.size
    except AttributeError:
        touched()

+ slot without a value
class Box:
    __slots__ = ('size',)

def work():
    try:
        Box().size
    except AttributeError:
        touched()

- names of an abstract class
import abc

class Box(abc.ABC):
    pass

def work():
    try:
        Box.__abstractmethods__
        Box()._abc_impl
    except AttributeError:
        touched()

- names of a generic class
import typing

class Box(typing.Generic[typing.TypeVar('T')]):
    pass

def work():
    try:
        Box.__parameters__
        Box.__orig_bases__
        Box[int].__origin__
    except AttributeError:
        touched()

+ missing private name
class Box:
    pass

def work():
    try:
        Box()._size
    except AttributeError:
        touched()

+ missing special name
class Box:
    pass

def work():
    try:
        Box().__json__
    except AttributeError:
        touched()

+ missing name of a partial
def work():
    try:
        functools.partial(int).__name__
    except AttributeError:
        touched()

+ text formats before a reflected operator
class Box:
    def __str__(self, *args):
        touched()
        return 'x'

    def __rmod__(self, other):
        return 'y'

def work():
    '%s' % Box()

- reflected operator after a text
class Box:
    def __rmod__(self, *args):
        touched()
        return 1

    def __str__(self):
        return 'x'

def work():
    '%s' % Box()

+ reflected operator of a kind of text
class Box(str):
    def __rmod__(self, *args):
        touched()
        return 1

def work():
    '%s' % Box('a')

~ reflected operator after an undecided value
class Box:
    def __radd__(self, *args):
        touched()
        return 1

def work():
    outside.value() + Box()

~ comparison with an undecided value
class Box:
    def __eq__(self, other):
        return False

def work():
    if outside.value() == Box():
        touched()

- update of a mapping in place
class Box:
    def __ror__(self, *args):
        touched()
        return 1

    def keys(self):
        return []

def work():
    names = {}
    names |= Box()

- operators of a dictionary view
class Box:
    def __ror__(self, *args):
        touched()
        return 1

    def __iter__(self):
        return iter([1])

def work():
    {1: 2}.keys() | Box()

- private method under its stored name
class Safe:
    def __open(self):
        touched()

    def turn(self):
        return self.__open()

class Steel(Safe):
    def _Safe__open(self):
        return 3

def work():
    Steel().turn()

- private method in two classes of one name
class Safe:
    def __open(self):
        touched()

    def turn(self):
        return self.__open()

class _Safe(Safe):
    def __open(self):
        return 3

def work():
    _Safe().turn()

+ private name as text
class Safe:
    def __open(self):
        return 1

    def turn(self):
        return getattr(self, '__open', None)

def work():
    if Safe().turn() is None:
        touched()

+ private parameter as keyword
class Safe:
    def turn(self, __size=1):
        return __size

def work():
    try:
        Safe().turn(__size=4)
    except TypeError:
        touched()

+ private slot
class Safe:
    __slots__ = ('__size',)

    def __init__(self):
        self.__size = 1

def work():
    if Safe()._Safe__size == 1:
        touched()

+ private name keeps the name of the function
class Safe:
    def __open(self):
        pass

    label = __open.__name__

def work():
    if Safe.label == '__open':
        touched()

~ object that gives another class
class Card:
    @property
    def __class__(self):
        touched()
        return int

def work():
    isinstance(Card(), int)

+ edited attribute that raises
class Card:
    @property
    def a1(self):
        raise ValueError

    a2 = a1

def work():
    with contextlib.suppress(ValueError):
        Card().aCHANGE

+ objects without an order
class Card:
    def __init__(self, size):
        self.size = size

def work():
    try:
        Card(1) < Card(2)
    except TypeError:
        touched()

- nothing after a failed order
class Card:
    def __init__(self, size):
        self.size = size

def work():
    try:
        sorted([Card(1), Card(2)])
        touched()
    except TypeError:
        pass

+ order from the other side
class Card:
    def __init__(self, size):
        self.size = size

class Any:
    def __gt__(self, other):
        return True

def work():
    if Card(1) < Any():
        touched()
"""

# Data classes, enumerations and named tuples.

GENERATED = """
+ data class field without comparison
import dataclasses

@dataclasses.dataclass
class P:
    a: int
    b: int = dataclasses.field(default=0, compare=False)

def work():
    if P(1, 2) == P(1, 3):
        touched()

+ data class without equality
import dataclasses

@dataclasses.dataclass(eq=False)
class P:
    a: int

def work():
    if P(1) != P(1):
        touched()

+ data class equality
@dataclass
class P:
    x: int

def work():
    if P(1) == P(1):
        touched()

+ data class compares in field order
import dataclasses

class E:
    def __eq__(self, other):
        touched()
        return True

@dataclasses.dataclass
class P:
    z: object
    a: int

def work():
    P(E(), 1) == P(E(), 2)

+ data class text
class One:
    def __repr__(self):
        touched()
        return 'x'

@dataclass
class Box:
    one: object

def work():
    return repr(Box(One()))

+ formatted data class
class One:
    def __repr__(self):
        touched()
        return 'x'

@dataclass
class Box:
    one: object

def work():
    return f'{Box(One())}'

+ data class post init
@dataclass
class P:
    x: int

    def __post_init__(self):
        touched()

def work():
    P(1)

+ text enum auto value
import enum

class C(enum.StrEnum):
    RED = enum.auto()

def work():
    if C.RED == 'red':
        touched()

+ flag auto value
import enum

class C(enum.Flag):
    A = enum.auto()
    B = enum.auto()
    D = enum.auto()

def work():
    if C.D.value == 4:
        touched()

+ enum auto value after a number
import enum

class C(enum.Enum):
    A = 10
    B = enum.auto()

def work():
    if C.B.value == 11:
        touched()

+ enum member rebound
class Level(Enum):
    LOW = 1

def work():
    try:
        Level.LOW = 1
    except AttributeError:
        touched()

- enum member is not its value
class E(Enum):
    A = 1

def work():
    if E.A == 1:
        touched()

+ integer enum equals its number
class L(IntEnum):
    LOW = 1

def work():
    if L.LOW == 1:
        touched()

+ text enum equals its text
class L(str, Enum):
    LOW = 'a'

def work():
    if L.LOW == 'a':
        touched()

+ named tuple with a method
class P(collections.namedtuple('P', 'x')):
    def go(self):
        touched()

def work():
    P(1).go()

+ loop over an enum
LIMIT = CHANGE

class Level(Enum):
    LOW = LIMIT
    HIGH = 7

def work():
    return [level.value for level in Level]

+ enum lookup by value
LIMIT = CHANGE

class Level(Enum):
    LOW = LIMIT
    HIGH = 7

def work():
    try:
        Level(2)
    except ValueError:
        pass

+ enum lookup by name
LIMIT = CHANGE

class Level(Enum):
    LOW = LIMIT

def work():
    return Level['LOW'].value

+ enum member table
LIMIT = CHANGE

class Level(Enum):
    LOW = LIMIT

def work():
    return Level.__members__['LOW'].value

+ named tuple default
LIMIT = CHANGE

class Box(NamedTuple):
    size: int = LIMIT

def work():
    return Box().size

+ class namespace item
LIMIT = CHANGE

class Box:
    size = LIMIT

def work():
    return Box.__dict__['size']

- names of a data class
@dataclass
class Box:
    size: int

def work():
    try:
        Box.__match_args__
        Box.__dataclass_fields__
        Box(1).__dataclass_params__
    except AttributeError:
        touched()

- text about a data class
@dataclass
class Box:
    size: int

def work():
    if not Box.__doc__:
        touched()

+ data class field without a default
@dataclass
class Box:
    size: int

def work():
    try:
        Box.size
    except AttributeError:
        touched()

- data class with slots
@dataclass(slots=True)
class Box:
    size: int

def work():
    try:
        Box.size
        Box(1).__slots__
    except AttributeError:
        touched()

+ undeclared field of a data class with slots
@dataclass(slots=True)
class Box:
    size: int

def work():
    try:
        Box(1).depth
    except AttributeError:
        touched()

- names of a named tuple
class Box(NamedTuple):
    size: int = 1

def work():
    try:
        Box._field_defaults
        Box._make([1])
        Box()._asdict()
        Box()._replace(size=2)
    except AttributeError:
        touched()

- named tuple field on the class
class Box(NamedTuple):
    size: int = 1

def work():
    if Box.size == 1:
        touched()

+ stored named tuple field
class Box(NamedTuple):
    size: int = 1

def work():
    try:
        Box().size = 2
    except AttributeError:
        touched()

- names of a typed dict
import typing

class Box(typing.TypedDict):
    size: int

def work():
    try:
        Box.__total__
        Box.__required_keys__
        Box.keys
    except AttributeError:
        touched()

- names of an enum
class Level(Enum):
    LOW = 1

def work():
    try:
        Level._member_map_
        Level.__len__
        Level.LOW._sort_order_
    except AttributeError:
        touched()

+ missing enum member
class Level(Enum):
    LOW = 1

def work():
    try:
        Level.HIGH
    except AttributeError:
        touched()

+ private field of a data class
@dataclass
class Safe:
    __size: int = 1

    def turn(self):
        return self.__size

def work():
    if Safe(4).turn() == 4:
        touched()
"""

# Exceptions, handlers and context managers.

ERRORS = """
+ text of an error
class One:
    def __str__(self):
        touched()
        return 'x'

def work():
    str(ValueError(One()))

+ representation of an error
class One:
    def __repr__(self):
        touched()
        return 'x'

def work():
    repr(ValueError(One()))

+ text of a missing key
def work():
    try:
        {}['a']
    except KeyError as e:
        if str(e) == "'a'":
            touched()

+ match reads the error text
class Cold(Exception):
    def __str__(self):
        touched()
        return 'cold'

def work():
    with pytest.raises(Cold, match='cold'):
        raise Cold()

+ cause given as a class
class E(Exception):
    def __init__(self):
        touched()

def work():
    try:
        raise ValueError from E
    except ValueError:
        pass

+ error without a cause
def work():
    try:
        raise ValueError('x')
    except ValueError as e:
        if e.__cause__ is None:
            touched()

+ context of an error
def work():
    try:
        try:
            raise KeyError('a')
        except KeyError:
            raise ValueError('b')
    except ValueError as e:
        if isinstance(e.__context__, KeyError):
            touched()

+ error without a number
def work():
    try:
        raise OSError('x')
    except OSError as e:
        if not e.errno:
            touched()

+ exit code of zero
import sys

def work():
    try:
        sys.exit(0)
    except SystemExit as e:
        if not e.code:
            touched()

+ return in finally hides the error
def risky():
    try:
        raise ValueError
    finally:
        return 1

def work():
    if risky() == 1:
        touched()

+ error in else is not caught
def work():
    try:
        try:
            pass
        except ValueError:
            pass
        else:
            raise ValueError
    except ValueError:
        touched()

+ continue in finally hides the error
def work():
    n = 0
    for x in (1, 2):
        try:
            raise ValueError
        finally:
            n += 1
            continue
    if n == 2:
        touched()

+ StopIteration leaves a generator
def gen():
    yield next(iter([]))

def work():
    try:
        list(gen())
    except StopIteration:
        pass
    except RuntimeError:
        touched()

- pytest failure is no Exception
def work():
    try:
        with pytest.raises(ValueError):
            pass
    except Exception:
        touched()

- unexpected error passes on
def work():
    with pytest.raises(ValueError):
        raise KeyError('a')
    touched()

- handler with a list
def work():
    try:
        try:
            raise KeyError('a')
        except [KeyError]:
            return CHANGE
    except TypeError:
        return 0

- handler with a nested tuple
def work():
    try:
        try:
            raise KeyError('a')
        except (ValueError, (KeyError,)):
            return CHANGE
    except TypeError:
        return 0

~ undecided assertion is caught
def work():
    v = os.environ.get('A')
    try:
        assert v
    except AssertionError:
        touched()

~ undecided assertion may fail
def work():
    try:
        assert os.environ.get('X')
    except AssertionError:
        return 0
    touched()

~ error of an undecided branch is caught
def work():
    flag = os.environ.get('A')
    table = {}
    try:
        if flag:
            x = table['a']
    except KeyError:
        return
    touched()

~ outside error after a generator
def rows():
    try:
        yield 1
    except KeyError:
        pass

def work():
    g = rows()
    next(g)
    try:
        next(g, None)
        outside.run()
    except ValueError:
        touched()

~ outside error between generator steps
def gen():
    try:
        yield 1
    except ValueError:
        pass
    yield 2

def work():
    g = gen()
    next(g)
    try:
        next(g)
        outside.work()
    except Exception:
        touched()

+ generator manager swallows
@contextlib.contextmanager
def cm():
    try:
        yield 1
    except ValueError:
        pass

def work():
    with cm():
        raise ValueError
    touched()

+ with statement without a manager
class Crate:
    pass

def work():
    try:
        with Crate():
            pass
    except TypeError:
        touched()

- manager without an exit
class Crate:
    def __enter__(self):
        touched()

def work():
    try:
        with Crate():
            pass
    except TypeError:
        pass

~ outside manager may swallow
def work():
    done = False
    with outside.guard():
        outside.work()
        done = True
    if not done:
        touched()

~ missing outside submodule
def work():
    try:
        import outside.extra
    except ImportError:
        touched()

~ outside name of the handler class
def work():
    try:
        {}['a']
    except outside.Missing:
        touched()
    except KeyError:
        pass

~ outside handler comes first
def work():
    try:
        raise ValueError
    except outside.Error:
        return
    except ValueError:
        touched()

~ last clause after an outside failure
def work():
    done = False
    try:
        outside.call()
        done = True
    finally:
        if not done:
            touched()

~ hasattr of a property that calls outside
class Card:
    @property
    def size(self):
        return outside.value().size

def work():
    if not hasattr(Card(), 'size'):
        touched()

~ hasattr through delegation
class Card:
    def __init__(self, inner):
        self.inner = inner

    def __getattr__(self, name):
        return getattr(self.inner, name)

def work():
    if not hasattr(Card(outside.value()), 'size'):
        touched()

~ fallback after a failing property
class Card:
    @property
    def size(self):
        return outside.value()

    def __getattr__(self, name):
        touched()

def work():
    Card().size

~ failed import under a manager
speedups = None
with contextlib.suppress(ImportError):
    import speedups

def work():
    if speedups is None:
        touched()

- too many values stop the producer
def rows():
    yield 1
    yield 2
    yield 3
    touched()
    yield 4

def work():
    try:
        a, b = rows()
    except ValueError:
        pass

+ enough values ask for one more
def rows():
    yield 1
    yield 2
    touched()

def work():
    a, b = rows()

+ call of a number
def work():
    try:
        os.getpid()()
    except TypeError:
        touched()
"""

# Generators and asynchronous code.

GENERATORS = """
+ value sent through yield from
def sub():
    got = yield 1
    if got == 'go':
        touched()

def top():
    yield from sub()

def work():
    g = top()
    next(g)
    try:
        g.send('go')
    except StopIteration:
        pass

+ error thrown through yield from
def sub():
    try:
        yield 1
    except ValueError:
        touched()

@contextlib.contextmanager
def top():
    yield from sub()

def work():
    try:
        with top():
            raise ValueError
    except ValueError:
        pass

+ generator resumed after a break
def gen():
    yield 1
    yield 2

def work():
    g = gen()
    for x in g:
        break
    for y in g:
        touched()

- generator that never starts
def g():
    touched()
    yield 1

def work():
    g()

~ local state of a generator
def gen(lines):
    seen = False
    for line in lines:
        yield seen
        seen = True

def work():
    lines = os.listdir('.')
    for s in gen(lines):
        if s:
            touched()

~ walrus state in a generator expression
def work():
    lines = os.listdir('.')
    seen = False
    for s in ((seen, (seen := True))[0] for line in lines):
        if s:
            touched()

~ state beside calls of next
def gen(lines):
    for line in lines:
        yield line

def work():
    lines = os.listdir('.')
    g = gen(lines)
    seen = 0
    try:
        while True:
            next(g)
            seen += 1
            if seen == 2:
                touched()
    except StopIteration:
        pass

~ state of a filter function
def work():
    lines = os.listdir('.')
    seen = []

    def keep(x):
        if seen:
            touched()
        seen.append(x)
        return True

    list(filter(keep, (x for x in lines)))

~ state of a sort key
def work():
    lines = os.listdir('.')
    seen = []

    def keep(x):
        if seen:
            touched()
        seen.append(x)
        return 1

    sorted([x for x in lines], key=keep)

~ state of a max key
def work():
    lines = os.listdir('.')
    seen = []

    def keep(x):
        if seen:
            touched()
        seen.append(x)
        return 1

    max(lines, key=keep)

+ async loop takes the async iterator
import asyncio

class Both:
    def __iter__(self):
        return iter([1])

    async def __aiter__(self):
        touched()
        yield 1

async def main():
    async for x in Both():
        pass

def work():
    asyncio.run(main())

+ async with takes the async manager
import asyncio

class Both:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    async def __aenter__(self):
        touched()
        return self

    async def __aexit__(self, *exc):
        return False

async def main():
    async with Both():
        pass

def work():
    asyncio.run(main())

- async with ignores the plain manager
import asyncio

class Both:
    def __enter__(self):
        touched()
        raise TypeError('use async with')

    def __exit__(self, *exc):
        return False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

async def main():
    async with Both():
        pass

def work():
    asyncio.run(main())

+ gathered coroutines
import asyncio

async def go():
    touched()

async def main():
    await asyncio.gather(go(), go())

def work():
    asyncio.run(main())

+ value for a new generator
def rows():
    yield 1

def work():
    try:
        rows().send(1)
    except TypeError:
        touched()

- generator closed before its start
def rows():
    touched()
    yield 1

def work():
    row = rows()
    row.close()
    list(row)

~ cleanup after an outside failure
def items(row):
    try:
        yield 1
    finally:
        if not row:
            touched()

def work():
    row = []
    for _ in items(row):
        outside.call()
        row.append(1)

~ own iterator over an outside one
class Reader:
    def __init__(self, rows):
        self.rows = rows

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.rows)

def work():
    for _ in Reader(outside.rows()):
        touched()

~ own iterator that may be empty
class Reader:
    def __init__(self, rows):
        self.rows = rows

    def __iter__(self):
        return self

    def __next__(self):
        return next(self.rows)

def work():
    for _ in Reader(outside.rows()):
        break
    else:
        touched()

+ generator expression that another function reads
def drop(leaf):
    return touched()

def rows(leaves):
    return (drop(leaf) for leaf in leaves)

def work():
    list(rows([1]))
"""

# State that an undecided number of iterations carries over.

LOOPS = """
~ item stored in a closure
def work():
    lines = os.listdir('.')
    seen = {}

    def mark(k):
        if 'a' in seen:
            touched()
        seen['a'] = k

    for line in lines:
        mark(line)

~ item stored in a global
SEEN = {}

def mark(k):
    if 'a' in SEEN:
        touched()
    SEEN['a'] = k

def work():
    lines = os.listdir('.')
    for line in lines:
        mark(line)

~ list extended through an alias
class Box:
    def __init__(self):
        self.errors = []

def work():
    box = Box()
    lines = os.listdir('.')
    errors = box.errors
    for line in lines:
        errors += [line]
    if box.errors:
        touched()

~ list that may be rebound
def work():
    first = []
    lines = os.listdir('.')
    current = first
    for line in lines:
        if line == 'x':
            current = []
        current.append(line)
    if first:
        touched()

~ loop that may be empty
def last(text):
    ch = None
    for ch in text:
        pass
    if ch is None:
        touched()

def work():
    last(open('x').read())

~ range that may be empty
def last(n):
    i = None
    for i in range(n):
        pass
    if i is None:
        touched()

def work():
    last(os.getpid() - 5)

~ unpacking in an undecided branch
class P:
    def __iter__(self):
        yield touched()
        yield 2

def split(flag, pair):
    if flag:
        a, b = pair

def work():
    split(os.environ.get('A'), P())

~ flag over a class default
class Box:
    ready = False

    def step(self, line):
        if self.ready:
            touched()
        self.ready = True

    def run(self, lines):
        for line in lines:
            self.step(line)

def work():
    Box().run(os.listdir('.'))

~ loop counts its passes
def work():
    lines = os.listdir('.')
    n = 0
    for line in lines:
        if n == 1:
            touched()
        n += 1

~ second pass of a while loop
def work():
    q = outside.queue()
    n = 0
    while q.more():
        if n:
            touched()
        n = 1

~ else after a possible break
def work():
    lines = os.listdir('.')
    for line in lines:
        if line == 'a':
            break
    else:
        touched()

~ second pass finds the key
def work():
    lines = os.listdir('.')
    counts = collections.defaultdict(int)

    def bump():
        if 'x' in counts:
            touched()
        counts['x']

    for line in lines:
        bump()

~ state of a mock
def work():
    lines = os.listdir('.')
    m = mock.Mock()

    def bump():
        if getattr(m, 'seen', None) is True:
            touched()
        m.seen = True

    for line in lines:
        bump()

~ state stored through object
class A:
    seen = False

BOX = A()

def bump():
    if BOX.seen:
        touched()
    object.__setattr__(BOX, 'seen', True)

def work():
    lines = os.listdir('.')
    for line in lines:
        bump()

~ state of a cached property
class A:
    n = 0

    @functools.cached_property
    def size(self):
        return 3

BOX = A()

def bump():
    if 'size' in vars(BOX):
        touched()
    BOX.size

def work():
    lines = os.listdir('.')
    for line in lines:
        bump()

~ first target of an undecided pair
def work():
    lines = os.listdir('.')
    pairs = [p.split('=') for p in lines]
    return [touched() for a, b in pairs if not a and b]

~ targets of an undecided pair
def work():
    lines = os.listdir('.')
    pairs = [p.split('=') for p in lines]
    return [touched() for a, b in pairs if a != b]

~ list filled in a loop
def work():
    out = []
    for x in outside.items():
        out.append(x)
    if out:
        touched()

~ undecided number of passes
def work():
    n = 0
    while outside.more():
        n += 1
    if n == 2:
        touched()
"""

# Values that the snapshot does not decide.

UNDECIDED = """
~ stored item changes the truth
def work():
    cache = outside.cache()
    if cache:
        return
    cache['k'] = 1
    if cache:
        touched()

~ augmented assignment changes the truth
def work():
    items = os.listdir('.')
    alias = items
    if items:
        return
    items += [1]
    if alias:
        touched()

~ negation of an earlier truth
def work():
    items = outside.items()
    was_empty = not items
    items.append(1)
    if items:
        if was_empty:
            touched()

- truth is kept
def work():
    x = os.environ.get('A')
    if x:
        if not x:
            touched()

~ truth after a new binding
def work():
    x = os.environ.get('A')
    if x:
        x = os.environ.get('B')
        if not x:
            touched()

- truth of an alias
def work():
    x = os.environ.get('A')
    y = x
    if x:
        if not y:
            touched()

~ method changes the truth
def work():
    x = outside.items()
    if x:
        x.clear()
        if not x:
            touched()

~ outside call changes the truth
def work():
    x = outside.items()
    if x:
        outside.clear(x)
        if not x:
            touched()

~ method of an attribute changes the truth
def work():
    x = outside.thing()
    if x:
        x.items.clear()
        if not x:
            touched()

~ two class tests with tuples
class A: pass

class B: pass

class C: pass

class D: pass

def work():
    x = outside.value()
    if isinstance(x, (A, B)):
        return
    if isinstance(x, (C, D)):
        touched()

~ two class tests with outside classes
def work():
    x = outside.value()
    if isinstance(x, outside.One):
        return
    if isinstance(x, outside.Two):
        touched()

~ one of two lists
class Job:
    def run(self):
        return touched()

def work():
    flag = os.environ.get('A')
    xs = [Job()]
    ys = [Job()]
    items = xs if flag else ys
    for item in items:
        item.run()

~ manager from an undecided key
class S:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def run(self):
        return touched()

def work():
    pool = {'a': S()}
    key = os.environ.get('K', 'a')
    with pool[key] as s:
        s.run()

~ undecided keywords of a dict
def work():
    a = {}
    b = outside.options()
    if 'k' in dict(a, **b):
        touched()

~ undecided keywords of an update
def work():
    a = {}
    b = outside.options()
    a.update(**b)
    if 'k' in a:
        touched()

~ undecided keywords of a partial
def show(flag=False):
    if flag:
        touched()

def work():
    b = outside.options()
    functools.partial(show, **b)()

~ undecided arguments of an error
def work():
    b = outside.options()
    e = ValueError(*b)
    if e.args:
        touched()

~ outside name of the text class
def work():
    if isinstance('x', outside.text_type):
        touched()

~ outside name of the number class
def work():
    if isinstance(1, outside.number):
        return
    touched()

~ outside class adopts a project class
class P:
    pass

def work():
    if isinstance(P(), outside.Shape):
        touched()

~ outside attribute may be None
def work():
    if outside.handler is None:
        touched()

~ two outside names of one object
def work():
    if outside.Thing is outside.core.Thing:
        touched()

- imported module is not None
def work():
    if outside is None:
        touched()

~ undecided branch raises
def work():
    flag = os.environ.get('A')
    table = {}
    if flag:
        x = table['a']
    touched()

~ undecided expression raises
def work():
    flag = os.environ.get('A')
    table = {}
    x = table['a'] if flag else 1
    touched()

~ undecided operand raises
def work():
    flag = os.environ.get('A')
    table = {}
    x = flag and table['a']
    touched()

~ undecided branch reads a failing property
class P:
    @property
    def size(self):
        raise KeyError

def work():
    flag = os.environ.get('A')
    p = P()
    try:
        if flag:
            x = p.size
    except KeyError:
        return
    touched()

~ missing attribute of a module
import sys

def work():
    if not hasattr(sys, 'frozen'):
        touched()

~ default of a missing attribute
import sys

def work():
    if getattr(sys, '_MEIPASS', None) is None:
        touched()

~ first character of undecided text
def work():
    text = open('x').read()
    if next(iter(text), None) is None:
        touched()

~ undecided attribute name
class One:
    def do_size(self):
        touched()

def work():
    getattr(One(), 'do_' + os.environ['X'])()

~ undecided table key
def go():
    touched()

TABLE = {'go': go, 'no': int}

def work():
    TABLE[os.environ['X']]()

~ missing standard stream
import sys

def work():
    if sys.stdout is None:
        touched()

~ undecided variable with a default
def work():
    if os.environ.get('A', 'x') == 'y':
        touched()
"""

# Project code and state in the hands of outside and library code.

OUTSIDE = """
~ outside code fills a list
def work():
    seen = []
    outside.each(seen.append)
    if seen:
        touched()

~ callback of a substitution
import re

def work():
    hits = []

    def cb(m):
        hits.append(m)
        return ''

    re.sub('a', cb, open('x').read())
    if hits:
        touched()

~ outside code runs a method
class W:
    def __init__(self):
        self.done = False

    def finish(self):
        self.done = True

def work():
    w = W()
    outside.run(w.finish)
    if w.done:
        touched()

~ outside decorator may skip the body
READY = False

@outside.retry
def setup():
    global READY
    READY = True

def work():
    setup()
    if READY:
        touched()

~ outside code changes a closure
def work():
    flag = False

    def cb():
        nonlocal flag
        flag = True

    outside.run(cb)
    if flag:
        touched()

~ outside code changes an instance
class Box:
    ready = False

def work():
    box = Box()
    outside.prepare(box)
    if box.ready:
        touched()

~ one of several jobs handed outside
class Job:
    def run(self):
        return touched()

def work():
    pool = {'a': Job()}
    key = os.environ.get('K', 'a')
    outside.execute(pool[key])

~ shortened list handed outside
class Job:
    def run(self):
        return touched()

def work():
    jobs = [Job(), Job()]
    i = os.getpid() % 2
    jobs.pop(i)
    outside.execute(jobs)

~ callback added to a list handed outside
def work():
    handlers = []
    outside.register(handlers)
    handlers.append(lambda: touched())
    outside.fire()

~ callback stored on an object handed outside
class Hub:
    pass

def work():
    hub = Hub()
    outside.register(hub)
    hub.callback = lambda: touched()
    outside.fire()

~ equality under an outside decorator
class P:
    @outside.log
    def __eq__(self, other):
        return True

def work():
    if P() == P():
        touched()

~ callback registered outside
def cb():
    touched()

def work():
    outside.on('x', cb)
    outside.fire('x')

~ subclass handed outside
class V(outside.Handler):
    def handle(self):
        touched()

def work():
    outside.serve(V)

~ outside base calls the override
class V(outside.Handler):
    def handle(self):
        touched()

def work():
    V().start()

~ outside wrapper around a function
def cb():
    touched()

def work():
    f = outside.wrap(cb)
    f()

~ finalizer
class V:
    def __del__(self):
        touched()

def work():
    v = V()

~ exit callback
import atexit

def cb():
    touched()

def work():
    atexit.register(cb)

~ weak reference callback
import weakref

class V:
    pass

def cb(r):
    touched()

def work():
    v = V()
    r = weakref.ref(v, cb)
    del v

+ pickled object
import pickle

class V:
    def __reduce__(self):
        touched()
        return V, ()

def work():
    pickle.dumps(V())

+ comparison function as a key
def c(a, b):
    touched()
    return 0

def work():
    sorted([1, 2], key=functools.cmp_to_key(c))

+ cached property
class Box:
    @functools.cached_property
    def size(self):
        touched()
        return 1

def work():
    Box().size

+ single dispatch by class
@functools.singledispatch
def go(x):
    return 0

@go.register(list)
def _(x):
    touched()
    return 1

def work():
    go([1])

- patched function
def go():
    touched()

def call():
    go()

def work():
    with mock.patch(__name__ + '.go'):
        call()

- second call of a cached function
CALLS = []

@functools.lru_cache(maxsize=None)
def size(n):
    CALLS.append(n)
    return n

def work():
    size(1)
    size(1)
    if len(CALLS) == 2:
        touched()

~ received function imports what it changes
READY = True

def close():
    import lib
    lib.READY = False

def work():
    outside.register(close)
    if not READY:
        touched()

~ received function writes the globals
READY = True

def close():
    globals()['READY'] = False

def work():
    outside.register(close)
    if not READY:
        touched()

~ received function sets a module attribute
READY = True

def close():
    import lib
    setattr(lib, 'READY', False)

def work():
    outside.register(close)
    if not READY:
        touched()

~ received function runs dynamic code
ROWS = [1]

def close():
    exec('ROWS.clear()')

def work():
    outside.register(close)
    if not ROWS:
        touched()

+ path method changes state
ROWS = [1]

class Place:
    def __fspath__(self):
        ROWS.clear()
        return 'a'

def work():
    os.path.join(Place(), 'b')
    if not ROWS:
        touched()

~ attribute of an outside object is none
def work():
    if outside.Fault('x').cause is None:
        touched()

~ attribute of an outside object is something
def work():
    if outside.Fault('x').cause is not None:
        touched()
"""

# Submodules and star imports.

PACKAGES = """
+ star import of a submodule
=== kit/__init__.py
__all__ = ['tools']
=== kit/tools.py
VALUE = CHANGE
=== lib.py
from kit import *

def work():
    return tools.VALUE

+ submodule bound by a relative import
=== kit/__init__.py
from .tools import size
=== kit/tools.py
size = 1

def touched():
    return CHANGE
=== lib.py
import kit

def work():
    kit.tools.touched()

- submodule bound over an earlier name
=== kit/__init__.py
def tools():
    return CHANGE

from .tools import size
=== kit/tools.py
size = 1
=== lib.py
import kit

def work():
    try:
        kit.tools()
    except TypeError:
        pass

+ name bound after the submodule
=== kit/__init__.py
from .tools import size

def tools():
    return CHANGE
=== kit/tools.py
size = 1
=== lib.py
import kit

def work():
    kit.tools()

+ import as takes the attribute of the package
def work():
    import pkg.thing as thing
    if callable(thing):
        touched()

=== pkg/__init__.py
from .thing import thing

=== pkg/thing.py
SIZE = 1

def thing():
    return 1

- import as misses the module behind a function
def work():
    import pkg.thing as thing
    if hasattr(thing, 'SIZE'):
        touched()

=== pkg/__init__.py
from .thing import thing

=== pkg/thing.py
SIZE = 1

def thing():
    return 1
"""


@pytest.mark.parametrize(
    ("name", "kind", "text"),
    list(
        programs(
            CONTAINERS,
            NAMES,
            CLASSES,
            GENERATED,
            ERRORS,
            GENERATORS,
            LOOPS,
            UNDECIDED,
            OUTSIDE,
            PACKAGES,
        )
    ),
)
def test_claims_agree_with_python(name, kind, text):
    tier, avoided = claims(text)
    if kind == "-":
        assert tier is None
    else:
        assert not avoided
    if kind == "~":
        assert tier != "confirmed"
    elif name not in REFUSED:
        assert avoided if kind == "-" else tier


@pytest.mark.parametrize(
    ("call", "needed"),
    [("str(Card())", True), ("os.getenv('size', Card())", False), ("outside.log(Card())", False)],
)
def test_added_text_method_needs_a_reader(call, needed):
    from scripts.operation_harness import prove, worlds

    plain = f"{IMPORTS}\n\nclass Card:\n    size = 1\n\n\ndef work():\n    {call}\n"
    method = "    size = 1\n\n    def __str__(self):\n        return 'x'\n"
    head = plain.replace("    size = 1\n", method)
    pair = worlds(*({"lib.py": text, "test_lib.py": TEST} for text in (plain, head)))
    proof, _ = prove(pair, "test_lib.py", "test_it")
    assert bool(proof) is needed


SHARED = """def work():
    if str(ValueError('a')) != 'a' or isinstance(1, dict) or hasattr({}, 'marker'):
        touched()
"""


@pytest.mark.parametrize(
    "text",
    [
        "def work():\n    ValueError.__str__ = lambda self: 'b'\n",
        "def work():\n    setattr(dict, 'marker', 1)\n",
        "def work():\n    del dict.get\n",
        "def work():\n    mock.patch.object(ValueError, '__str__', lambda self: 'b').start()\n",
        "import abc\n\nclass Names(dict, metaclass=abc.ABCMeta): pass\n\n"
        "class Disk: pass\n\ndef work():\n    Names.register(Disk)\n",
    ],
)
def test_no_program_marks_a_builtin_class(text):
    """All programs in a process share the builtin classes. Python refuses to change them."""
    from scripts.operation_values import NATIVE

    before = claims(SHARED)
    claims(text)
    assert claims(SHARED) == before == (None, True)
    assert not any(c.ns or c.taint or c.absent or c.meta for c in NATIVE.values())


def test_assignment_to_a_builtin_class_raises():
    text = "def work():\n    try: dict.marker = 1\n    except TypeError: touched()\n"
    assert claims(text) == ("confirmed", False)


def test_setattr_with_a_name_from_another_object():
    """The name is no text in the source, so every name may be meant."""
    text = (
        "class Slot(Enum):\n    LOW = 'low'\n\nclass Mode:\n    low = 1\n\n"
        "def work():\n    setattr(Mode, Slot.LOW.value, 2)\n    if Mode.low == 2: touched()\n"
    )
    assert claims(text)[1] is False

"""Authored pairs that hold the library rules to the documented behavior of Python and pytest.

A pair is text for the analyzer and never runs. `MARK` is 1 in the base and 2 in the head. The
first lines of a case are `lib.py`, `=== path` opens another file. Without a test of its own a case
calls `lib.f()`. The sign says what Python does and what the two proofs have to say about it.

    + the test runs the edit and the reach proof says so
    - the test never runs the edit and the avoidance proof says so
    > the test runs the edit, so it must not be avoided
    < the test never runs the edit, so it must not be reached
    ? the source does not decide it, so neither proof may succeed
"""

import re
from pathlib import Path

import pytest

ALLOWED = {
    "+": {"reached"},
    "-": {"avoided"},
    ">": {"reached", "open"},
    "<": {"avoided", "open"},
    "?": {"open"},
}
CALL = "import lib\ndef test_it():\n    lib.f()\n"


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def claim(files):
    """What the engine says about a pair, and the names that an arrival lists as a dependency."""
    from scripts.operation_bypass import clear
    from scripts.operation_harness import prove, worlds

    pair = [{path: text.replace("MARK", side) for path, text in files.items()} for side in "12"]
    both = worlds(*pair)
    names = re.findall(r"^(?:class (T)\b|(?:async )?def (test_it)\b)", files["test_lib.py"], re.M)
    assert len(names) == 1  # a missing test would leave every pair open
    qual = "T.test_it" if names[0][0] else "test_it"
    proof, _ = prove(both, "test_lib.py", qual)
    avoided = not clear(both, "test_lib.py", qual).failed
    assert not (proof and avoided)
    traces = [t for side in ("base", "head") if proof for t in proof[side].values()]
    listed = {name for t in traces for kind, name in t.assumed if kind == "dependency"}
    return "reached" if proof else "avoided" if avoided else "open", listed


def result(files):
    return claim(files)[0]


def filled(lib, **parts):
    """The answer for a pair whose library is a pattern with named gaps."""
    for name, part in parts.items():
        lib = lib.replace("{" + name + "}", part)
    return claim({"lib.py": lib, "test_lib.py": CALL})


def cases(table):
    found = []
    for part in re.split(r"^(?=[-+<>?] )", table, flags=re.M)[1:]:
        title, text = part.split("\n", 1)
        lib, *others = re.split(r"^=== ", text, flags=re.M)
        files = {"lib.py": lib, "test_lib.py": CALL} | dict(x.split("\n", 1) for x in others)
        found.append(pytest.param(title[0], files, id=title[2:].replace(" ", "-")))
    return found


CONTROLS = r"""
+ control direct call
def f():
    return MARK

- control avoided
def f():
    return MARK
def g():
    return 0
=== test_lib.py
import lib
def test_it():
    lib.g()

- control branch false
def f(x):
    if x:
        return MARK
    return 0
=== test_lib.py
import lib
def test_it():
    lib.f(0)
"""

CLASSES = r"""
+ enum generate_next_value
from enum import Enum, auto
def label(name):
    return MARK
class Color(Enum):
    def _generate_next_value_(name, start, count, last):
        return label(name)
    RED = auto()
=== test_lib.py
import lib
def test_it():
    assert lib.Color.RED.name == 'RED'

- enum strenum auto value
from enum import StrEnum, auto
class Color(StrEnum):
    RED = auto()
def f():
    if Color.RED.value == 1:
        return MARK
    return 0

+ enum strenum auto lower
from enum import StrEnum, auto
class Color(StrEnum):
    RED = auto()
def f():
    if Color.RED.value == 'red':
        return MARK
    return 0

+ enum flag auto value
from enum import Flag, auto
class Perm(Flag):
    R = auto()
    W = auto()
    X = auto()
def f():
    if Perm.X.value == 4:
        return MARK
    return 0

+ enum auto after explicit
from enum import Enum, auto
class Code(Enum):
    A = 5
    B = auto()
def f():
    if Code.B.value == 6:
        return MARK
    return 0

+ enum init runs
from enum import Enum
def scale(x):
    return x * MARK
class Planet(Enum):
    EARTH = 3
    def __init__(self, mass):
        self.weight = scale(mass)
=== test_lib.py
import lib
def test_it():
    assert lib.Planet.EARTH.name == 'EARTH'

+ enum new runs
from enum import Enum
def scale(x):
    return x * MARK
class Planet(Enum):
    def __new__(cls, mass):
        self = object.__new__(cls)
        self._value_ = scale(mass)
        return self
    EARTH = 3
=== test_lib.py
import lib
def test_it():
    assert lib.Planet.EARTH.name == 'EARTH'

+ enum missing returns none
from enum import Enum
class Color(Enum):
    RED = 'red'
    @classmethod
    def _missing_(cls, value):
        return None
def parse(v):
    try:
        return Color(v)
    except ValueError:
        return MARK
=== test_lib.py
import lib
def test_it():
    lib.parse('blue')

? enum unknown value
from enum import Enum
class Color(Enum):
    RED = 'red'
def parse(v):
    try:
        return Color(v)
    except ValueError:
        return MARK
=== test_lib.py
import os
import lib
def test_it():
    lib.parse(os.environ.get('COLOR'))

? enum unknown key
from enum import Enum
class Color(Enum):
    RED = 'red'
def parse(v):
    try:
        return Color[v]
    except KeyError:
        return MARK
=== test_lib.py
import os
import lib
def test_it():
    lib.parse(os.environ.get('COLOR'))

+ intenum equals int
from enum import IntEnum
class Level(IntEnum):
    LOW = 1
def f(x):
    if x == 1:
        return MARK
    return 0
=== test_lib.py
import lib
def test_it():
    lib.f(lib.Level.LOW)

+ str enum equals str
from enum import Enum
class Color(str, Enum):
    RED = 'red'
def f(x):
    if x == 'red':
        return MARK
    return 0
=== test_lib.py
import lib
def test_it():
    lib.f(lib.Color.RED)

< flag or
from enum import Flag
class Perm(Flag):
    R = 1
    W = 2
def f():
    try:
        return Perm.R | Perm.W
    except TypeError:
        return MARK

< flag composite value
from enum import Flag
class Perm(Flag):
    R = 1
    W = 2
def f():
    try:
        return Perm(3)
    except ValueError:
        return MARK

- len of enum
from enum import Enum
class Color(Enum):
    RED = 1
def f():
    try:
        return len(Color)
    except TypeError:
        return MARK

- dataclass over base init
from dataclasses import dataclass
class Base:
    def __init__(self, x=0):
        self.x = MARK
@dataclass
class P(Base):
    x: int = 0
=== test_lib.py
import lib
def test_it():
    lib.P(1)

+ dataclass base init post_init
from dataclasses import dataclass
class Base:
    def __init__(self, x=0):
        self.x = x
@dataclass
class P(Base):
    x: int = 0
    def __post_init__(self):
        self.y = MARK
=== test_lib.py
import lib
def test_it():
    lib.P(1)

+ dataclass kw_only
from dataclasses import dataclass
@dataclass(kw_only=True)
class P:
    x: int = 0
def f():
    try:
        return P(1)
    except TypeError:
        return MARK

- dataclass KW_ONLY sentinel
from dataclasses import dataclass, KW_ONLY
@dataclass
class P:
    x: int
    _: KW_ONLY
    y: int = 0
def f():
    try:
        return P(1)
    except TypeError:
        return MARK

> dataclass repr fields
from dataclasses import dataclass
class Unit:
    def __repr__(self):
        return str(MARK)
@dataclass
class Box:
    unit: Unit
=== test_lib.py
import lib
def test_it():
    assert 'Box' in repr(lib.Box(lib.Unit()))

> dataclass str fields
from dataclasses import dataclass
class Unit:
    def __repr__(self):
        return str(MARK)
@dataclass
class Box:
    unit: Unit
=== test_lib.py
import lib
def test_it():
    assert 'Box' in f'{lib.Box(lib.Unit())}'

- dataclass asdict extra attribute
from dataclasses import dataclass, asdict
@dataclass
class P:
    x: int = 0
    def __post_init__(self):
        self.extra = 1
def f():
    if 'extra' in asdict(P()):
        return MARK
    return 0

< asdict dict_factory
from dataclasses import dataclass, asdict
@dataclass
class P:
    x: int = 0
def f():
    out = asdict(P(), dict_factory=lambda pairs: {})
    if out:
        return MARK
    return 0

- dataclass set of equals
from dataclasses import dataclass
@dataclass(frozen=True)
class P:
    x: int = 0
def f():
    if len({P(1), P(1)}) == 2:
        return MARK
    return 0

+ replace init false
from dataclasses import dataclass, replace, field
@dataclass
class P:
    x: int = 0
    y: int = field(default=1, init=False)
def f():
    try:
        return replace(P(), y=3)
    except ValueError:
        return MARK

+ namedtuple _fields hasattr
from collections import namedtuple
P = namedtuple('P', 'x y')
def f(v):
    if hasattr(v, '_fields'):
        return MARK
    return 0
=== test_lib.py
import lib
def test_it():
    lib.f(lib.P(1, 2))

+ namedtuple _asdict hasattr
from collections import namedtuple
P = namedtuple('P', 'x y')
def f(v):
    if hasattr(v, '_asdict'):
        return MARK
    return 0
=== test_lib.py
import lib
def test_it():
    lib.f(lib.P(1, 2))

+ namedtuple _replace
from collections import namedtuple
P = namedtuple('P', 'x y')
def f(v):
    if v._replace(x=5).x == 5:
        return MARK
    return 0
=== test_lib.py
import lib
def test_it():
    lib.f(lib.P(1, 2))

> namedtuple repr
from collections import namedtuple
P = namedtuple('P', 'x y')
class Unit:
    def __repr__(self):
        return str(MARK)
=== test_lib.py
import lib
def test_it():
    assert 'P' in repr(lib.P(lib.Unit(), 2))
"""

CONVERSIONS = r"""
+ bytes(obj)
class Packet:
    def __bytes__(self):
        return bytes(MARK)
=== test_lib.py
import lib
def test_it():
    assert bytes(lib.Packet()) is not None

+ int(obj) via __index__
class Size:
    def __index__(self):
        return MARK
=== test_lib.py
import lib
def test_it():
    assert int(lib.Size())

+ float(obj)
class Size:
    def __float__(self):
        return float(MARK)
=== test_lib.py
import lib
def test_it():
    assert float(lib.Size())

+ range(obj)
class Size:
    def __index__(self):
        return MARK
=== test_lib.py
import lib
def test_it():
    for i in range(lib.Size()):
        pass

+ list index obj
class Size:
    def __index__(self):
        return MARK
=== test_lib.py
import lib
def test_it():
    assert [5, 6, 7][lib.Size()]

- int(plain object) raises
class Thing:
    pass
def f(x):
    int(x)
    return MARK
=== test_lib.py
import pytest
import lib
def test_it():
    with pytest.raises(TypeError):
        lib.f(lib.Thing())

? int(unknown) in raises
def f(x):
    n = int(x)
    if n < MARK:
        raise ValueError(n)
    return n
=== test_lib.py
import os, pytest
import lib
def test_it():
    with pytest.raises(ValueError):
        lib.f(os.environ.get('N', 'x'))

+ list() calls __len__
class Bag:
    def __init__(self, items):
        self.items = items
    def __iter__(self):
        return iter(self.items)
    def __len__(self):
        return MARK
=== test_lib.py
import lib
def test_it():
    assert list(lib.Bag([1, 2])) == [1, 2]

+ sorted() calls __len__
class Bag:
    def __init__(self, items):
        self.items = items
    def __iter__(self):
        return iter(self.items)
    def __len__(self):
        return MARK
=== test_lib.py
import lib
def test_it():
    assert sorted(lib.Bag([2, 1])) == [1, 2]

> dict(mapping) calls getitem
from collections.abc import Mapping
class Env(Mapping):
    def __init__(self):
        self.data = {'ab': 1}
    def __getitem__(self, key):
        return self.data[key] + MARK
    def __iter__(self):
        return iter(self.data)
    def __len__(self):
        return len(self.data)
=== test_lib.py
import lib
def test_it():
    dict(lib.Env())

> mapping mixin get
from collections.abc import Mapping
class Env(Mapping):
    def __init__(self):
        self.data = {'ab': 1}
    def __getitem__(self, key):
        return self.data[key] + MARK
    def __iter__(self):
        return iter(self.data)
    def __len__(self):
        return len(self.data)
=== test_lib.py
import lib
def test_it():
    lib.Env().get('ab')

> mapping mixin contains
from collections.abc import Mapping
class Env(Mapping):
    def __init__(self):
        self.data = {'ab': 1}
    def __getitem__(self, key):
        return self.data[key] + MARK
    def __iter__(self):
        return iter(self.data)
    def __len__(self):
        return len(self.data)
=== test_lib.py
import lib
def test_it():
    assert 'ab' in lib.Env()

> dict display unpack mapping
from collections.abc import Mapping
class Env(Mapping):
    def __init__(self):
        self.data = {'ab': 1}
    def __getitem__(self, key):
        return self.data[key] + MARK
    def __iter__(self):
        return iter(self.data)
    def __len__(self):
        return len(self.data)
=== test_lib.py
import lib
def test_it():
    {**lib.Env()}

+ list(list subclass) own iter
class Rows(list):
    def __iter__(self):
        yield MARK
=== test_lib.py
import lib
def test_it():
    list(lib.Rows())

+ sorted(list subclass) own iter
class Rows(list):
    def __iter__(self):
        yield MARK
=== test_lib.py
import lib
def test_it():
    sorted(lib.Rows())

+ str subclass of int text
class Money(int):
    pass
def f():
    if Money('5') == 5:
        return MARK
    return 0

- newtype keeps value
from typing import NewType
UserId = NewType('UserId', int)
def f():
    if UserId(0):
        return MARK
    return 0

> type() runs init_subclass
class Base:
    def __init_subclass__(cls, **kw):
        cls.tag = MARK
=== test_lib.py
import lib
def test_it():
    type('Sub', (lib.Base,), {})

- str(KeyError)
def f():
    if str(KeyError('a')) == 'a':
        return MARK
    return 0

+ OSError becomes subclass
import errno
def f():
    try:
        raise OSError(errno.ENOENT, 'gone')
    except FileNotFoundError:
        return MARK
    except OSError:
        return 0

- hash(list) raises
def f(x):
    try:
        hash(x)
    except TypeError:
        return 0
    return MARK
=== test_lib.py
import lib
def test_it():
    lib.f([1])

+ hash(tuple with obj)
class Unit:
    def __hash__(self):
        return MARK
    def __eq__(self, other):
        return True
=== test_lib.py
import lib
def test_it():
    hash((lib.Unit(), 1))

+ percent r calls repr
class Item:
    def __repr__(self):
        return str(MARK)
    def __str__(self):
        return 'item'
=== test_lib.py
import lib
def test_it():
    '%r' % (lib.Item(),)

- percent r not str
class Item:
    def __str__(self):
        return str(MARK)
    def __repr__(self):
        return 'item'
=== test_lib.py
import lib
def test_it():
    '%r' % (lib.Item(),)

+ format !r calls repr
class Item:
    def __repr__(self):
        return str(MARK)
    def __str__(self):
        return 'item'
=== test_lib.py
import lib
def test_it():
    '{!r}'.format(lib.Item())

- format !r not str
class Item:
    def __str__(self):
        return str(MARK)
    def __repr__(self):
        return 'item'
=== test_lib.py
import lib
def test_it():
    '{!r}'.format(lib.Item())

+ format calls __format__
class Item:
    def __format__(self, spec):
        return str(MARK)
=== test_lib.py
import lib
def test_it():
    '{}'.format(lib.Item())

- format unused argument
class Item:
    def __str__(self):
        return str(MARK)
    def __repr__(self):
        return 'item'
=== test_lib.py
import lib
def test_it():
    '{0}'.format(1, lib.Item())

+ format attribute field
class Item:
    @property
    def label(self):
        return MARK
=== test_lib.py
import lib
def test_it():
    '{0.label}'.format(lib.Item())

+ format_map missing
class Default(dict):
    def __missing__(self, key):
        return MARK
=== test_lib.py
import lib
def test_it():
    '{a}'.format_map(lib.Default())

+ percent mapping getitem
class Env:
    def __getitem__(self, key):
        return MARK
=== test_lib.py
import lib
def test_it():
    '%(a)s' % lib.Env()

- percent mapping not str
class Env:
    def __getitem__(self, key):
        return 1
    def __str__(self):
        return str(MARK)
=== test_lib.py
import lib
def test_it():
    '%(a)s' % lib.Env()

? percent unknown template
class Item:
    def __str__(self):
        return str(MARK)
    def __repr__(self):
        return 'item'
=== test_lib.py
import os
import lib
def test_it():
    os.environ.get('T') % lib.Item()

+ super().__str__ calls repr
class Item:
    def __repr__(self):
        return str(MARK)
    def __str__(self):
        return super().__str__().upper()
=== test_lib.py
import lib
def test_it():
    str(lib.Item())

+ list repr super
class Unit:
    def __repr__(self):
        return str(MARK)
class Rows(list):
    def __repr__(self):
        return 'Rows' + super().__repr__()
def f():
    rows = Rows()
    rows.append(Unit())
    return repr(rows)

< bytes percent
def f():
    try:
        return b'%d' % 5
    except TypeError:
        return MARK

? format kwargs unknown
def f(opts):
    try:
        return '{a}'.format(**opts)
    except KeyError:
        return MARK
=== test_lib.py
import os
import lib
def test_it():
    lib.f(os.environ.copy())
"""

CONTAINERS = r'''
+ dict subclass keeps args
class D(dict):
    pass
def f():
    if D(a=1).get('a'):
        return MARK
    return 0

+ counter keyword
from collections import Counter
def f():
    if Counter(a=1)['a']:
        return MARK
    return 0

+ counter update adds
from collections import Counter
def f():
    c = Counter()
    c.update({'a': 1})
    c.update({'a': 1})
    if c['a'] == 2:
        return MARK
    return 0

- counter update text
from collections import Counter
def f():
    c = Counter()
    try:
        c.update('abc')
    except ValueError:
        return MARK
    return 0

+ counter subtract
from collections import Counter
def f():
    c = Counter()
    c['a'] = 1
    c.subtract({'a': 1})
    if c['a'] == 0:
        return MARK
    return 0

- counter del missing
from collections import Counter
def f():
    c = Counter()
    try:
        del c['x']
    except KeyError:
        return MARK
    return 0

> counter most_common member
from collections import Counter
class Job:
    def run(self):
        return MARK
def f():
    job = Job()
    return Counter([job, job]).most_common(1)[0][0].run()

+ ordered popitem first
from collections import OrderedDict
def f():
    d = OrderedDict()
    d['a'] = 1
    d['b'] = 2
    if d.popitem(last=False)[0] == 'a':
        return MARK
    return 0

+ ordered move_to_end first
from collections import OrderedDict
def f():
    d = OrderedDict()
    d['a'] = 1
    d['b'] = 2
    d.move_to_end('b', last=False)
    if list(d)[0] == 'b':
        return MARK
    return 0

+ ordered equality order
from collections import OrderedDict
def f():
    a = OrderedDict([('a', 1), ('b', 2)])
    b = OrderedDict([('b', 2), ('a', 1)])
    if a != b:
        return MARK
    return 0

- deque is not a list
from collections import deque
def f():
    if isinstance(deque([1]), list):
        return MARK
    return 0

+ deque is a deque
from collections import deque
def f():
    if isinstance(deque([1]), deque):
        return MARK
    return 0

- deque equals list
from collections import deque
def f():
    if deque([1]) == [1]:
        return MARK
    return 0

+ deque popleft present
from collections import deque
def f():
    if hasattr(deque([1]), 'popleft'):
        return MARK
    return 0

> deque bounded member
from collections import deque
class Job:
    def run(self):
        return MARK
def f():
    return deque([Job()], maxlen=2)[0].run()

+ list index start
def f():
    if [1, 2, 1].index(1, 1) == 2:
        return MARK
    return 0

+ intersection_update
def f():
    s = {1, 2}
    s.intersection_update({1})
    if 2 not in s:
        return MARK
    return 0

+ symmetric_difference_update
def f():
    s = {1, 2}
    s.symmetric_difference_update({2, 3})
    if 2 not in s:
        return MARK
    return 0

+ discard undecided key
from dataclasses import dataclass
@dataclass(frozen=True)
class P:
    x: int = 0
def f():
    s = {P(1), P(2)}
    s.discard(P(1))
    if s:
        return MARK
    return 0

- set pop empty
def f():
    s = set()
    try:
        s.pop()
    except KeyError:
        return 0
    return MARK
    return 0

< set order ints
def f():
    if list({3, 1})[0] == 3:
        return MARK
    return 0

+ keys equal set
def f():
    if {'a': 1}.keys() == {'a'}:
        return MARK
    return 0

< keys and keys
def f():
    try:
        {'a': 1}.keys() & {'a': 2}.keys()
    except TypeError:
        return MARK
    return 0

< required subset of keys
def f():
    try:
        {'a'} <= {'a': 2}.keys()
    except TypeError:
        return MARK
    return 0

? chain from unknown
import itertools, os
def f():
    for x in itertools.chain.from_iterable(os.listdir('.')):
        return MARK
    return 0

? chain star unknown
import itertools, os
def f():
    for x in itertools.chain(*os.listdir('.')):
        return MARK
    return 0

? zip star unknown
import os
def f():
    for x in zip(*os.listdir('.')):
        return MARK
    return 0

? union star unknown
import os
def f():
    if set().union(*os.listdir('.')):
        return MARK
    return 0

? dict star star unknown
import os
def f():
    if dict(**os.environ):
        return MARK
    return 0

- count keyword start
import itertools
def f():
    if next(itertools.count(start=5)) == 0:
        return MARK
    return 0

? count unknown start
import itertools, os
def f():
    if next(itertools.count(os.getpid())) == 0:
        return MARK
    return 0

- chain is lazy
import itertools
def first():
    yield 1
def second():
    yield MARK
def f():
    return next(itertools.chain(first(), second()))

- cycle is lazy
import itertools
def items():
    yield 1
    yield MARK
def f():
    return next(itertools.cycle(items()))

- zip_longest is lazy
import itertools
def items():
    yield 1
    yield MARK
def f():
    return next(itertools.zip_longest(items(), [1]))

- dropwhile stops asking
import itertools
def small(x):
    if x == 2:
        return MARK
    return x < 3
def f():
    return list(itertools.dropwhile(small, [1, 5, 2]))

- takewhile is lazy
import itertools
def small(x):
    if x == 2:
        return MARK
    return x < 3
def f():
    return next(itertools.takewhile(small, [1, 2]))

+ zip strict raises
def f():
    try:
        list(zip([1], [1, 2], strict=True))
    except ValueError:
        return MARK
    return 0

- sorted never compares self
class V:
    def __init__(self, n):
        self.n = n
    def __lt__(self, other):
        if self.n == other.n:
            return MARK
        return self.n < other.n
def f():
    return sorted([V(1), V(2)])

- max prefers __gt__
class V:
    def __init__(self, n):
        self.n = n
    def __lt__(self, other):
        return MARK
    def __gt__(self, other):
        return self.n > other.n
def f():
    return max([V(1), V(2)])

> sorted tuples compare members
class V:
    def __init__(self, n):
        self.n = n
    def __lt__(self, other):
        return MARK
def f():
    return sorted([(1, V(1)), (1, V(2))])

< heappush keeps member
import heapq
def f():
    h = []
    heapq.heappush(h, 1)
    if not h:
        return MARK
    return 0

> operator.setitem
import operator
def f():
    d = {}
    operator.setitem(d, 'a', 1)
    if d:
        return MARK
    return 0

> chainmap writes first
from collections import ChainMap
def f():
    local = {}
    scope = ChainMap(local, {'b': 1})
    scope['a'] = 1
    if local:
        return MARK
    return 0

> delattr
class O:
    pass
def f():
    o = O()
    o.x = 1
    delattr(o, 'x')
    if not hasattr(o, 'x'):
        return MARK
    return 0

+ singledispatch specific
from functools import singledispatch
@singledispatch
def show(x):
    return 0
@show.register(bool)
def _(x):
    return MARK
@show.register(int)
def _(x):
    return 1
=== test_lib.py
import lib
def test_it():
    lib.show(True)

+ singledispatch dispatch
from functools import singledispatch
@singledispatch
def show(x):
    return 0
@show.register(int)
def _(x):
    return MARK
=== test_lib.py
import lib
def test_it():
    lib.show.dispatch(int)(5)

+ lru_cache unhashable
from functools import lru_cache
@lru_cache
def cached(x):
    return 0
def f():
    try:
        return cached([1])
    except TypeError:
        return MARK

- lru_cache unhashable body
from functools import lru_cache
@lru_cache
def cached(x):
    return MARK
def f():
    try:
        return cached([1])
    except TypeError:
        return 0

+ lru_cache hashes argument
from functools import lru_cache
class Shape:
    def __hash__(self):
        return MARK
    def __eq__(self, other):
        return True
@lru_cache
def area(shape):
    return 0
=== test_lib.py
import lib
def test_it():
    lib.area(lib.Shape())

- wraps copies doc
from functools import wraps
def deco(fn):
    @wraps(fn)
    def inner():
        return fn()
    return inner
@deco
def helped():
    """Help."""
def f():
    if not helped.__doc__:
        return MARK
    return 0

> total_ordering eq
from functools import total_ordering
@total_ordering
class V:
    def __init__(self, n):
        self.n = n
    def __lt__(self, other):
        return self.n < other.n
    def __eq__(self, other):
        return self.n == MARK
=== test_lib.py
import lib
def test_it():
    lib.V(2) > lib.V(1)
'''

FAILURES = r"""
? raises getmtime
import os
def f():
    try:
        os.path.getmtime('x')
    except OSError:
        return MARK
    return 0

? raises getsize
import os
def f():
    try:
        os.path.getsize('x')
    except OSError:
        return MARK
    return 0

? raises environ lookup
import os
def f():
    try:
        os.environ['X']
    except KeyError:
        return MARK
    return 0

? raises inspect.signature
import inspect
def f():
    try:
        inspect.signature(print)
    except ValueError:
        return MARK
    return 0

? raises get_type_hints
import typing
def f():
    try:
        typing.get_type_hints(f)
    except NameError:
        return MARK
    return 0

? raises weakref
import weakref
def f():
    try:
        weakref.ref(5)
    except TypeError:
        return MARK
    return 0

? raises get_running_loop
import asyncio
def f():
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return MARK
    return 0

? raises random.choice
import random
def f():
    try:
        random.choice([])
    except IndexError:
        return MARK
    return 0

? raises stdlib attribute
import os
def f():
    try:
        os.startfile
    except AttributeError:
        return MARK
    return 0

? raises stdlib from import
def f():
    try:
        from inspect import getargspec
    except ImportError:
        return MARK
    return 0

? raises removed collections alias
def f():
    try:
        from collections import Mapping
    except ImportError:
        return MARK
    return 0

? raises module of one release
def f():
    try:
        import tomllib
    except ImportError:
        return MARK
    return 0

? raises module removed later
def f():
    try:
        import asyncore
        return MARK
    except ImportError:
        return 0
    return 0

? raises hasattr stdlib
import sys
def f():
    if hasattr(sys, 'frozen'):
        return MARK
    return 0

- json decode error handler
import json
def load(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None
def f():
    try:
        return load('{')
    except ValueError:
        return MARK

+ json decode error reached
import json
def f():
    try:
        json.loads('{')
    except json.JSONDecodeError:
        return MARK
    return 0

- decimal invalid
from decimal import Decimal, InvalidOperation
def f():
    try:
        Decimal('abc')
    except InvalidOperation:
        return 0
    return MARK
    return 0

< bad pattern
import re
def f():
    try:
        re.compile('(')
    except re.error:
        return 0
    return MARK
    return 0

- b64 padding
import base64
def f():
    try:
        base64.b64decode('abc')
    except ValueError:
        return 0
    return MARK
    return 0

+ fspath of int
import os
def f():
    try:
        os.fspath(5)
    except TypeError:
        return MARK
    return 0

> bad template
import re
def f():
    try:
        re.sub('a', '\\1', 'a')
    except re.error:
        return MARK
    return 0

> isocalendar equality
from datetime import date
def f():
    if date(2020, 1, 1).isocalendar() == (2020, 1, 3):
        return MARK
    return 0

< isocalendar week
from datetime import date
def f():
    try:
        date(2020, 1, 1).isocalendar().week
    except AttributeError:
        return MARK
    return 0

- split result index
from urllib.parse import urlsplit
def f():
    try:
        urlsplit('http://a/b')[1]
    except TypeError:
        return MARK
    return 0

- match index
import re
def f():
    try:
        re.match('(a)', 'a')[1]
    except TypeError:
        return MARK
    return 0

+ binary read type
def f():
    data = open('x', 'rb').read()
    if isinstance(data, bytes):
        return MARK
    return 0

< binary read decode
def f():
    try:
        open('x', 'rb').read().decode()
    except AttributeError:
        return MARK
    return 0

- async generator test
import inspect
async def items():
    yield 1
def f():
    if inspect.iscoroutinefunction(items):
        return MARK
    return 0

< json outside encoder
import json
from datetime import date
from framework.json import Encoder
def f():
    try:
        return json.dumps({'when': date(2020, 1, 1)}, cls=Encoder)
    except TypeError:
        return MARK

< json platform text
import json, sys
def f():
    try:
        json.dumps({'p': sys.platform})
    except TypeError:
        return MARK
    return 0

> mock external exception
import requests
def f(get):
    try:
        return get()
    except requests.Timeout:
        return MARK
=== test_lib.py
import requests
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock(side_effect=requests.Timeout))

> mock external exception instance
import requests
def f(get):
    try:
        return get()
    except requests.Timeout:
        return MARK
=== test_lib.py
import requests
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock(side_effect=requests.Timeout('late')))

< mock exception stops
def f(get):
    get()
    return MARK
=== test_lib.py
import pytest, requests
from unittest import mock
import lib
def test_it():
    with pytest.raises(requests.Timeout):
        lib.f(mock.Mock(side_effect=requests.Timeout))

> mock external exception list
import requests
def f(get):
    try:
        return get()
    except requests.Timeout:
        return MARK
=== test_lib.py
import requests
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock(side_effect=[requests.Timeout, 1]))

- mock dotted keyword
def f(m):
    if m.ready():
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock(**{'ready.return_value': False}))

- mock configure
def f(m):
    if m():
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    m = mock.Mock()
    m.configure_mock(return_value=False)
    lib.f(m)

+ mock enter return
def f(opened):
    with opened as h:
        if not h.read():
            return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    m = mock.MagicMock()
    m.__enter__.return_value.read.return_value = ''
    lib.f(m)

+ mock iter return
def f(rows):
    for r in rows:
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    m = mock.MagicMock()
    m.__iter__.return_value = [1]
    lib.f(m)

+ mock getitem return
def f(row):
    if not row['a']:
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    m = mock.MagicMock()
    m.__getitem__.return_value = 0
    lib.f(m)

+ mock bool return
def f(m):
    if not m:
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    m = mock.MagicMock()
    m.__bool__.return_value = False
    lib.f(m)

+ plain mock not subscriptable
def f(row):
    try:
        return row['a']
    except TypeError:
        return MARK
=== test_lib.py
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock())

- plain mock no dunder
def f(v):
    if hasattr(v, '__iter__'):
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock())

+ mock without name
def f(fn):
    try:
        return fn.__name__
    except AttributeError:
        return MARK
=== test_lib.py
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock())

< mock spec attribute
class A:
    pass
def f(v):
    if hasattr(v, 'run'):
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock(spec=lib.A))

+ mock wraps result
def zero():
    return 0
def f(fn):
    if not fn():
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    lib.f(mock.Mock(wraps=lib.zero))

+ mock wraps module
def fetch():
    return MARK
=== test_lib.py
from unittest import mock
import lib
def test_it():
    mock.Mock(wraps=lib).fetch()

+ patch object wraps attribute
class Client:
    def fetch(self):
        return MARK
client = Client()
def f():
    return client.fetch()
=== test_lib.py
from unittest import mock
import lib
def test_it():
    with mock.patch.object(lib, 'client', wraps=lib.client):
        lib.f()

> assert_called_with members
class P:
    def __eq__(self, other):
        return MARK
=== test_lib.py
from unittest import mock
import lib
def test_it():
    m = mock.Mock()
    m([lib.P()])
    m.assert_called_with([lib.P()])

< patch multiple
def fetch():
    return MARK
def f():
    return fetch()
=== test_lib.py
from unittest import mock
import lib
def test_it():
    with mock.patch.multiple('lib', fetch=lambda: 1):
        lib.f()

> patch multiple avoids
def fetch():
    return 0
def f():
    if fetch():
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    with mock.patch.multiple('lib', fetch=lambda: 1):
        lib.f()

< patch async test
def fetch():
    return MARK
=== test_lib.py
from unittest import mock
import lib
@mock.patch('lib.fetch', new=lambda: 1)
async def test_it():
    lib.fetch()

> patch async test avoids
def fetch():
    return 0
def f():
    if fetch():
        return MARK
=== test_lib.py
from unittest import mock
import lib
@mock.patch('lib.fetch', new=lambda: 1)
async def test_it():
    lib.f()

< patched alias bound earlier
from time import time
def f():
    if time() == 0:
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
def test_it():
    with mock.patch('time.time', return_value=0):
        lib.f()

< awaited async mock
async def f(m):
    if await m():
        return MARK
    return 0
=== test_lib.py
from unittest import mock
import lib
async def test_it():
    await lib.f(mock.AsyncMock(return_value=0))
"""

OUTSIDE = r"""
+ same path name
from pathlib import Path
def f():
    if Path('a/b.txt').name == 'b.txt' and Path('a/b').as_posix() == 'a/b':
        return MARK

- old release
import sys
def f():
    if sys.version_info[0] == 2 or sys.version_info < (3,):
        return MARK
    return 0

? B40 import in exposed
import clay
def warm():
    import shelf
    return shelf.SIZE
def f():
    clay.run(warm)
=== shelf.py
LOG = []
LOG.append(MARK)
SIZE = 1

? B40 subclasses
import clay
import kinds
def warm():
    return [k() for k in kinds.Base.__subclasses__()]
def f():
    clay.run(warm)
=== kinds.py
class Base:
    pass
class Other(Base):
    def __init__(self):
        self.x = MARK

? B41 lib.cool.__globals__['fire'](1)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import sys, inspect, gc, pydoc
import lib
def test_it():
    lib.cool.__globals__['fire'](1)

? B41 sys._getframe().f_globals['lib'].fire(1)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import sys, inspect, gc, pydoc
import lib
def test_it():
    sys._getframe().f_globals['lib'].fire(1)

? B41 inspect.currentframe().f_globals['fire'](1)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import sys, inspect, gc, pydoc
import lib
def test_it():
    inspect.currentframe().f_globals['fire'](1)

? B41 lib.__getattribute__('fire')(1)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import sys, inspect, gc, pydoc
import lib
def test_it():
    lib.__getattribute__('fire')(1)

? B41 lib.__dict__['fire'](1)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import sys, inspect, gc, pydoc
import lib
def test_it():
    lib.__dict__['fire'](1)

? B41 pydoc.locate('lib.fire')(1)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import sys, inspect, gc, pydoc
import lib
def test_it():
    pydoc.locate('lib.fire')(1)

? B41 [o for o in gc.get_objects() if 0]
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import sys, inspect, gc, pydoc
import lib
def test_it():
    [o for o in gc.get_objects() if 0]

? B42 open(lib.__file__).read()
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert open(lib.__file__).read()

? B42 Path(lib.__file__).read_text()
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert Path(lib.__file__).read_text()

? B42 (Path(__file__).parent / 'lib.py').read_text()
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert (Path(__file__).parent / 'lib.py').read_text()

? B42 linecache.getlines(lib.__file__)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert linecache.getlines(lib.__file__)

? B42 inspect.getsource(lib.fire)
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert inspect.getsource(lib.fire)

? B42 open(os.path.join(os.path.dirname(__file__), 'lib.py')).read()
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert open(os.path.join(os.path.dirname(__file__), 'lib.py')).read()

? B42 Path('lib.py').read_text()
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert Path('lib.py').read_text()

? B42 importlib.resources.read_text('pkg', 'lib.py')
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os, linecache, inspect, importlib.resources
from pathlib import Path
import lib
def test_it():
    assert importlib.resources.read_text('pkg', 'lib.py')

- B42 data file stays
def fire(x):
    return MARK
def cool():
    return 0
=== test_lib.py
import os
from pathlib import Path
import lib
HERE = Path(__file__).parent
def test_it():
    assert (HERE / 'data.json').read_text()
    assert open(os.path.join(os.path.dirname(__file__), 'x.txt')).read()

> B43 gathered result
import asyncio
async def bad():
    raise ValueError
async def main():
    await asyncio.gather(bad(), return_exceptions=True)
    return MARK
def f():
    asyncio.run(main())

> B43 late sibling
import asyncio
async def bad():
    raise ValueError
async def late():
    return MARK
async def main():
    await asyncio.gather(bad(), late())
def f():
    try:
        asyncio.run(main())
    except ValueError:
        pass

+ B44 small cache
from functools import lru_cache
CALLS = []
@lru_cache(maxsize=1)
def load(n):
    CALLS.append(n)
    return n
def f():
    load(1); load(2); load(1)
    if len(CALLS) == 3:
        return MARK

? B45 mock assertion
from unittest import mock
def f():
    m = mock.Mock()
    try:
        m.assert_called()
    except AssertionError:
        return MARK

> B46 decoding hook
import json
def f():
    log = []
    json.loads('{}', object_hook=log.append)
    if log:
        return MARK

> B46 other hook
import json
def f():
    log = []
    json.loads('[1.5]', parse_float=log.append)
    if log:
        return MARK

? B47 distutils
def f():
    try:
        import distutils
    except ImportError:
        return MARK

? B48 absent name
try:
    from clay import cool
except ImportError:
    cool = None
def f():
    if cool is None:
        return MARK

? B48 absent module
try:
    import clay
except ImportError:
    clay = None
def f():
    if clay is None:
        return MARK

- B49 failed is no Exception
import pytest
def f():
    try:
        pytest.fail('x')
    except Exception:
        return MARK
=== test_lib.py
import pytest
import lib
def test_it():
    with pytest.raises(pytest.fail.Exception):
        lib.f()

+ B49 base handler
import pytest
def f():
    try:
        pytest.fail('x')
    except BaseException:
        return MARK
"""

RELEASE = r"""
- one release
import sys
def f():
    if sys.version_info >= (3, 11):
        if sys.version_info < (3, 10):
            return MARK
    return 0

+ either release
import sys
def f():
    if sys.version_info >= (3, 11):
        return MARK
    if sys.version_info < (3, 11):
        return MARK
    return 0

+ supported release
import sys
def f():
    if sys.version_info >= (3, 8):
        return MARK
    return 0

+ major
import sys
def f():
    if sys.version_info[0] == 3 and sys.version_info.major == 3 and sys.version_info > (3,):
        return MARK
    return 0

? minor
import sys
def f():
    if sys.version_info[1] >= 11:
        return MARK
    return 0

? minor attribute
import sys
def f():
    if sys.version_info.minor == 11:
        return MARK
    return 0

- minor then slice
import sys
def f():
    if sys.version_info.minor >= 11 and sys.version_info[:2] < (3, 10):
        return MARK
    return 0

? arithmetic
import sys
def f():
    if sys.version_info[0] * 100 + sys.version_info[1] > 310:
        return MARK
    return 0

? text
import sys
def f():
    if '%d.%d' % sys.version_info[:2] == '3.12':
        return MARK
    return 0

? format
import sys
def f():
    if f'{sys.version_info[0]}.{sys.version_info[1]}' == '3.12':
        return MARK
    return 0

? joined
import sys
def f():
    if '.'.join(map(str, sys.version_info[:2])) == '3.12':
        return MARK
    return 0

? unpacked
import sys
def f():
    major, minor = sys.version_info[:2]
    if minor > 11:
        return MARK
    return 0

? tuple
import sys
def f():
    if tuple(sys.version_info) > (3, 11):
        return MARK
    return 0

? equal
import sys
def f():
    if sys.version_info[:2] == (3, 11):
        return MARK
    return 0

? in
import sys
def f():
    if sys.version_info[1] in (11, 12):
        return MARK
    return 0

? hexversion
import sys
def f():
    if sys.hexversion > 0x30b0000:
        return MARK
    return 0

? name released
import sys
def f():
    try:
        from typing import Self
    except ImportError:
        return MARK
    return 0

? attribute released
import datetime
def f():
    try:
        datetime.UTC
    except AttributeError:
        return MARK
    return 0
"""

BASES = r"""
? outside base calls override
import queue, socketserver
class Jobs(queue.Queue):
    def __init__(self):
        self.rows = []
    def _put(self, item):
        self.rows.append(MARK)
    def size(self):
        return len(self.rows)
=== test_lib.py
import lib
def test_it():
    lib.Jobs().put_nowait(1)

- outside base own method only
import queue, socketserver
class Jobs(queue.Queue):
    def __init__(self):
        self.rows = []
    def _put(self, item):
        self.rows.append(MARK)
    def size(self):
        return len(self.rows)
=== test_lib.py
import lib
def test_it():
    assert lib.Jobs().size() == 0

- mapping own item only
from collections.abc import Mapping, MutableMapping, Sequence, Set
class Table(Mapping):
    def __init__(self):
        self.rows = {'a': 1}
    def __getitem__(self, k):
        return 1
    def __iter__(self):
        return iter(['a'])
    def __len__(self):
        return MARK
    def __contains__(self, k):
        return 1 > 0
    def __setitem__(self, k, v):
        self.rows[k] = 1
    def __delitem__(self, k):
        self.rows[k] = 1
=== test_lib.py
import lib
def test_it():
    assert lib.Table()['a'] == 1

- mapping own iteration only
from collections.abc import Mapping, MutableMapping, Sequence, Set
class Table(Mapping):
    def __init__(self):
        self.rows = {'a': 1}
    def __getitem__(self, k):
        return MARK
    def __iter__(self):
        return iter(['a'])
    def __len__(self):
        return 1
    def __contains__(self, k):
        return 1 > 0
    def __setitem__(self, k, v):
        self.rows[k] = 1
    def __delitem__(self, k):
        self.rows[k] = 1
=== test_lib.py
import lib
def test_it():
    assert [x for x in lib.Table()] == ['a']

- mapping own membership only
from collections.abc import Mapping, MutableMapping, Sequence, Set
class Table(Mapping):
    def __init__(self):
        self.rows = {'a': 1}
    def __getitem__(self, k):
        return MARK
    def __iter__(self):
        return iter(['a'])
    def __len__(self):
        return 1
    def __contains__(self, k):
        return 1 > 0
    def __setitem__(self, k, v):
        self.rows[k] = 1
    def __delitem__(self, k):
        self.rows[k] = 1
=== test_lib.py
import lib
def test_it():
    assert 'a' in lib.Table()
"""

PATCHES = r"""
- patch context
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(lib, 'touched', lambda: 5)
        lib.touched()

+ patch context ends
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(lib, 'touched', lambda: 5)
    lib.touched()

- patch object
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    mp = pytest.MonkeyPatch()
    mp.setattr(lib, 'touched', lambda: 5)
    lib.touched()
    mp.undo()

+ patch object undone
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    mp = pytest.MonkeyPatch()
    mp.setattr(lib, 'touched', lambda: 5)
    mp.undo()
    lib.touched()

- patch object method
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    mp = MonkeyPatch()
    mp.setattr(lib.Pump, 'lift', lambda self: 5)
    lib.Pump().lift()

- patch object by name
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    mp = MonkeyPatch()
    mp.setattr('lib.touched', lambda: 5)
    lib.touched()

< patch object deleted
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    mp = pytest.MonkeyPatch()
    mp.delattr(lib, 'touched')
    with pytest.raises(AttributeError):
        lib.touched()

- patch object item
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
T = {'a': lib.touched}
def test_it():
    with pytest.MonkeyPatch.context() as mp:
        mp.setitem(T, 'a', lambda: 5)
        T['a']()

- patch in module fixture
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
@pytest.fixture(scope='module')
def quiet():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(lib, 'touched', lambda: 5)
        yield mp
def test_it(quiet):
    lib.touched()

+ patch environment
def touched():
    return MARK
class Pump:
    def lift(self):
        return touched()
=== test_lib.py
import lib, pytest
from _pytest.monkeypatch import MonkeyPatch
def test_it():
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv('A', 'b')
        lib.touched()

- retry sentinel
from asyncio import CancelledError
def far():
    return MARK
def again(fn, until, logger=None, attempts=3, swallow=BaseException):
    tried = 0
    problem = None
    while tried < attempts:
        try:
            result = fn()
        except swallow as e:
            problem = e
        else:
            if until is None:
                return result
            elif not until(result):
                return result
            problem = None
        tried += 1
        if hasattr(logger, '__call__'):
            logger(tried, problem or result, fn)
    if problem:
        raise problem
    return result
=== test_lib.py
import lib
from unittest.mock import MagicMock, sentinel
def test_it():
    fn = MagicMock(side_effect=(sentinel.a, sentinel.b, sentinel.c))
    until = MagicMock(side_effect=(True, True, True))
    lib.again(fn, until, )
"""

PATTERNS = r"""
? equality removes the hash
import json, os
from collections.abc import Hashable, Iterable, Sized
class Box:
    def __eq__(self, other):
        return True
def f():
    if isinstance(Box(), Hashable):
        return MARK

< pop of an empty dict
class Box:
    def __hash__(self):
        return MARK
def f():
    box = Box()
    {}.pop(box, 1)

+ pop of a filled dict
class Box:
    def __hash__(self):
        return MARK
def f():
    box = Box()
    {'x': 1}.pop(box, 1)

< pop of an emptied dict
class Box:
    def __hash__(self):
        return MARK
def f():
    box = Box()
    a = {'x': 1}
    a.clear()
    a.pop(box, 1)

? pop of an unknown dict
class Box:
    def __hash__(self):
        return MARK
def f():
    box = Box()
    import os
    a = {k: 1 for k in os.environ}
    a.pop(box, 1)

+ get of an empty dict
class Box:
    def __hash__(self):
        return MARK
def f():
    box = Box()
    {}.get(box, 1)

+ mapping value
import os
def f():
    return go({'a': 1})
def go(x):
    match x:
        case {'a': 1}:
            return MARK
    return 0

- mapping other value
import os
def f():
    return go({'a': 2})
def go(x):
    match x:
        case {'a': 1}:
            return MARK
    return 0

- mapping missing key
import os
def f():
    return go({'b': 1})
def go(x):
    match x:
        case {'a': _}:
            return MARK
    return 0

+ mapping extra key
import os
def f():
    return go({'a': 1, 'b': 2})
def go(x):
    match x:
        case {'a': 1}:
            return MARK
    return 0

+ mapping empty pattern
import os
def f():
    return go({'a': 1})
def go(x):
    match x:
        case {}:
            return MARK
    return 0

- mapping empty pattern on a list
import os
def f():
    return go([])
def go(x):
    match x:
        case {}:
            return MARK
    return 0

+ mapping rest
import os
def f():
    return go({'a': 1, 'b': 2})
def go(x):
    match x:
        case {'a': 1, **rest} if rest == {'b': 2}:
            return MARK
    return 0

- mapping rest is new
import os
def f():
    return go({'a': 1})
def go(x):
    match x:
        case {'a': 1, **rest} if rest:
            return MARK
    return 0

+ mapping capture
import os
def f():
    return go({'a': 5})
def go(x):
    match x:
        case {'a': n} if n == 5:
            return MARK
    return 0

- mapping on text
import os
def f():
    return go('a')
def go(x):
    match x:
        case {'a': 1}:
            return MARK
    return 0

? mapping undecided
import os
def f():
    return go(os.environ.get('A'))
def go(x):
    match x:
        case {'a': 1}:
            return MARK
    return 0

+ mapping nested
import os
def f():
    return go({'a': {'b': 1}})
def go(x):
    match x:
        case {'a': {'b': 1}}:
            return MARK
    return 0

- failed pattern binds nothing
def f():
    n = 0
    match {'a': 5, 'b': 2}:
        case {'a': n, 'b': 1}:
            pass
    if n == 5:
        return MARK

+ alternative binds its own
def f():
    match {'b': 2}:
        case {'a': n} | {'b': n}:
            if n == 2:
                return MARK

> changed key
def f():
    match {'a': 1}:
        case {'b': 1}:
            return 0
        case {'a': MARK}:
            return 1

- changed key of a later case
def f():
    match {'a': 1}:
        case {'a': 1}:
            return 0
        case {'a': MARK}:
            return 1

? project mapping subject
from collections import UserDict
class Box(UserDict):
    pass
def f():
    match Box(a=1):
        case {'a': 1}:
            return MARK
"""

METHODS = r"""
+ method iadd
def far():
    return MARK
def f():
    x = []
    x.__iadd__([1])
    if x:
        far()

+ method iadd by type
def far():
    return MARK
def f():
    x = []
    list.__iadd__(x, [1])
    if x:
        far()

+ method ior dict
def far():
    return MARK
def f():
    x = {}
    x.__ior__({1: 1})
    if x:
        far()

+ method ior set
def far():
    return MARK
def f():
    x = set()
    x.__ior__({1})
    if x:
        far()

+ method isub set
def far():
    return MARK
def f():
    x = {1}
    x.__isub__({1})
    if not x:
        far()

> method imul
def far():
    return MARK
def f():
    x = [1]
    x.__imul__(0)
    if not x:
        far()

> method init list
def far():
    return MARK
def f():
    x = []
    x.__init__([1])
    if x:
        far()

> method init dict
def far():
    return MARK
def f():
    x = {}
    x.__init__(a=1)
    if x:
        far()

+ super iadd
class Rows(list):
    def __iadd__(self, other):
        return super().__iadd__(other)
    def size(self):
        return len(self)
def far():
    return MARK
def f():
    x = Rows()
    x += [1]
    if x.size() == 1:
        far()

- elements only read
import collections
def far():
    return MARK
def f():
    x = collections.Counter('a')
    list(x.elements())
    if not x:
        far()

? repeat over the limit
import itertools
def far():
    return MARK
def f():
    if len(list(itertools.repeat(1, 5000))) == 5000:
        far()

+ repeat
import itertools
def far():
    return MARK
def f():
    if len(list(itertools.repeat(1, 3))) == 3:
        far()

+ assertRaises without an error
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        try:
            with self.assertRaises(ValueError):
                pass
        except AssertionError:
            lib.far()

+ assertRaises without an error is an Exception
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        try:
            with self.assertRaises(ValueError):
                pass
        except Exception:
            lib.far()

> assertCountEqual under except
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        try:
            self.assertCountEqual([1], [2])
        except AssertionError:
            lib.far()

> assertAlmostEqual under except
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        try:
            self.assertAlmostEqual(1, 2)
        except AssertionError:
            lib.far()

> assertRegex under except
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        try:
            self.assertRegex('a', 'b')
        except AssertionError:
            lib.far()

> assertNotAlmostEqual under except
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        try:
            self.assertNotAlmostEqual(1, 1)
        except AssertionError:
            lib.far()

- pytest raises without an error is no Exception
def far():
    return MARK
=== test_lib.py
import pytest, lib
def test_it():
    with pytest.raises(BaseException):
        try:
            with pytest.raises(ValueError):
                pass
        except Exception:
            lib.far()

- async effect waits for the await
import asyncio
from unittest.mock import AsyncMock
def far():
    return MARK
def f():
    asyncio.run(go())
async def go():
    m = AsyncMock(side_effect=ValueError)
    try:
        c = m()
    except ValueError:
        far()
    try:
        await c
    except ValueError:
        pass

+ async effect at the await
import asyncio
from unittest.mock import AsyncMock
def far():
    return MARK
def f():
    asyncio.run(go())
async def go():
    m = AsyncMock(side_effect=ValueError)
    c = m()
    try:
        await c
    except ValueError:
        far()

+ async effect directly awaited
import asyncio
from unittest.mock import AsyncMock
def far():
    return MARK
def f():
    asyncio.run(go())
async def go():
    m = AsyncMock(side_effect=ValueError)
    try:
        await m()
    except ValueError:
        far()

+ async value
import asyncio
from unittest.mock import AsyncMock
def far():
    return MARK
def f():
    asyncio.run(go())
async def go():
    m = AsyncMock(return_value=3)
    if await m() == 3:
        far()

+ async effect function
import asyncio
from unittest.mock import AsyncMock
def far():
    return MARK
def f():
    asyncio.run(go())
async def go():
    m = AsyncMock(side_effect=lambda: far())
    await m()

< async effect never awaited
import asyncio
from unittest.mock import AsyncMock
def far():
    return MARK
def f():
    asyncio.run(go())
async def go():
    m = AsyncMock(side_effect=lambda: far())
    m()

? async awaited twice
import asyncio
from unittest.mock import AsyncMock
def far():
    return MARK
def f():
    asyncio.run(go())
async def go():
    m = AsyncMock(return_value=3)
    c = m()
    await c
    try:
        await c
    except RuntimeError:
        far()
"""

RECORDS = r"""
? redirected to a project writer
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
class W:
    def __init__(self):
        self.lines = []
    def write(self, s):
        self.lines.append(s)
    def flush(self):
        pass
def f():
    w = W()
    with contextlib.redirect_stdout(w):
        print('x')
    if w.lines:
        far()

? redirected errors
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
class W:
    def __init__(self):
        self.lines = []
    def write(self, s):
        self.lines.append(s)
    def flush(self):
        pass
def f():
    w = W()
    with contextlib.redirect_stderr(w):
        print('x', file=sys.stderr)
    if w.lines:
        far()

+ redirected to a text buffer
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
def f():
    with contextlib.redirect_stdout(io.StringIO()):
        far()

+ redirected to nothing
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
def f():
    with contextlib.redirect_stdout(None):
        far()

+ live keywords
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
def go(flag):
    if flag:
        far()
def f():
    p = functools.partial(go, flag=False)
    p.keywords['flag'] = True
    p()

- read keywords
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
def go(flag):
    if flag:
        far()
def f():
    p = functools.partial(go, flag=False)
    if p.keywords['flag']:
        far()
    p()

+ same keywords
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
def f():
    p = functools.partial(max, key=len)
    if p.keywords is p.keywords:
        far()

+ typed cache
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
@functools.lru_cache(typed=True)
def g(*a):
    seen.append(a)
def f():
    seen.clear()
    g(7)
    g(7.0)
    if len(seen) == 2:
        far()

+ typed cache hit
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
@functools.lru_cache(typed=True)
def g(*a):
    seen.append(a)
def f():
    seen.clear()
    g(7)
    g(7)
    if len(seen) == 1:
        far()

+ typed cache by position
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
@functools.lru_cache(128, True)
def g(*a):
    seen.append(a)
def f():
    seen.clear()
    g(7)
    g(7.0)
    if len(seen) == 2:
        far()

? untyped cache of equal numbers
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
@functools.lru_cache(maxsize=None)
def g(*a):
    seen.append(a)
def f():
    seen.clear()
    g(7)
    g(7.0)
    if len(seen) == 2:
        far()

? untyped cache of two numbers
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
@functools.lru_cache(maxsize=None)
def g(*a):
    seen.append(a)
def f():
    seen.clear()
    g(7, 1)
    g(7.0, 1)
    if len(seen) == 1:
        far()

+ untyped cache hit
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
@functools.lru_cache(maxsize=None)
def g(*a):
    seen.append(a)
def f():
    seen.clear()
    g(7)
    g(7)
    if len(seen) == 1:
        far()

+ cache of two values
import contextlib, functools, io, sys
seen = []
def far():
    return MARK
@functools.lru_cache(maxsize=None)
def g(*a):
    seen.append(a)
def f():
    seen.clear()
    g(7)
    g(8)
    g(7)
    if len(seen) == 2:
        far()
"""

SPECIFIED = r"""
? autospec with a changed signature
def f(xMARK):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return 1
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True):
        lib.user()

? autospec of a changed signature by object
def f(xMARK):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return 1
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch.object(lib, 'f', autospec=True) as m:
        m(1)

? autospec of a method with a changed signature
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, xMARK):
        return x
def far():
    return 1
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch.object(lib.A, 'go', autospec=True):
        lib.A().go(1)

? autospec of a class
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.A', autospec=True) as m:
        try:
            m(1)
        except TypeError:
            lib.far()

+ autospec refuses a call
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True) as m:
        try:
            m()
        except TypeError:
            lib.far()

+ autospec refuses a name
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True) as m:
        try:
            m(1, z=2)
        except TypeError:
            lib.far()

- autospec accepts a call
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True) as m:
        try:
            m(x=1)
        except TypeError:
            lib.far()

+ autospec accepts and goes on
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True) as m:
        m(1)
        lib.far()

+ autospec with a value
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True, return_value=3) as m:
        if lib.user() == 3:
            lib.far()

- autospec turned off
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=False) as m:
        try:
            m()
        except TypeError:
            lib.far()

+ autospec of a coroutine function
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.g', autospec=True, return_value=3) as m:
        if asyncio.run(m(1)) == 3:
            lib.far()

+ autospec of a coroutine function refuses
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.g', autospec=True) as m:
        try:
            m()
        except TypeError:
            lib.far()

? autospec has no other attributes
def f(x):
    return x
async def g(x):
    return x
class A:
    def go(self, x):
        return x
def far():
    return MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True) as m:
        try:
            m.other
        except AttributeError:
            lib.far()

- autospec of a changed body
def f(x):
    return x + MARK
def user():
    return f(1)
=== test_lib.py
import asyncio, lib, pytest
from unittest import mock
def test_it():
    with mock.patch('lib.f', autospec=True):
        lib.user()

? await_count is zero
def far():
    return MARK
=== test_lib.py
import asyncio, lib
from unittest import mock
async def go(m):
    await m(1)
def test_it():
    m = mock.AsyncMock()
    if m.await_count:
        lib.far()

? await_count is one
def far():
    return MARK
=== test_lib.py
import asyncio, lib
from unittest import mock
async def go(m):
    await m(1)
def test_it():
    m = mock.AsyncMock()
    asyncio.run(go(m))
    if m.await_count == 1:
        lib.far()

? await_count is not two
def far():
    return MARK
=== test_lib.py
import asyncio, lib
from unittest import mock
async def go(m):
    await m(1)
def test_it():
    m = mock.AsyncMock()
    asyncio.run(go(m))
    if m.await_count == 2:
        lib.far()

? await_args_list is empty
def far():
    return MARK
=== test_lib.py
import asyncio, lib
from unittest import mock
async def go(m):
    await m(1)
def test_it():
    m = mock.AsyncMock()
    if m.await_args_list:
        lib.far()

? await_args is None
def far():
    return MARK
=== test_lib.py
import asyncio, lib
from unittest import mock
async def go(m):
    await m(1)
def test_it():
    m = mock.AsyncMock()
    if m.await_args is None:
        lib.far()

+ raises match fails
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import pytest, re, os, lib
def test_it():
    try:
        with pytest.raises(ValueError, match='z'):
            lib.boom('abc')
    except AssertionError:
        lib.far()

< raises match fails and stops
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import pytest, re, os, lib
def test_it():
    with pytest.raises(ValueError, match='z'):
        lib.boom('abc')
    lib.far()

+ raises match holds
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import pytest, re, os, lib
def test_it():
    with pytest.raises(ValueError, match=r'^a\.c$'):
        lib.boom('a.c')
    lib.far()

- raises match holds and is not caught
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import pytest, re, os, lib
def test_it():
    try:
        with pytest.raises(ValueError, match='b'):
            lib.boom('abc')
    except AssertionError:
        lib.far()

? raises match of an unknown text
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import pytest, re, os, lib
def test_it():
    try:
        with pytest.raises(ValueError, match='z'):
            lib.boom(os.environ['A'])
    except AssertionError:
        lib.far()

+ raises match None
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import pytest, re, os, lib
def test_it():
    with pytest.raises(ValueError, match=None):
        lib.boom('abc')
    lib.far()

+ raises match escaped
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import pytest, re, os, lib
def test_it():
    with pytest.raises(ValueError, match=re.escape('a.c')):
        lib.boom('a.c')
    lib.far()

+ assertRaisesRegex fails
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        try:
            with self.assertRaisesRegex(ValueError, 'z'):
                lib.boom('abc')
        except AssertionError:
            lib.far()

+ assertRaisesRegex holds
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        self.assertRaisesRegex(ValueError, 'b', lib.boom, 'abc')
        lib.far()

< assertRaisesRegex call fails
def boom(t):
    raise ValueError(t)
def far():
    return MARK
=== test_lib.py
import unittest, lib
class T(unittest.TestCase):
    def test_it(self):
        self.assertRaisesRegex(ValueError, 'z', lib.boom, 'abc')
        lib.far()

? misspelled mock assertion
def far():
    return MARK
=== test_lib.py
import lib
from unittest import mock
def test_it():
    m = mock.Mock()
    try:
        m.assert_called_onec()
    except AttributeError:
        lib.far()

? assertion without its prefix
def far():
    return MARK
=== test_lib.py
import lib
from unittest import mock
def test_it():
    m = mock.Mock()
    try:
        m.called_once_with(1)
    except AttributeError:
        lib.far()

+ mock assertion
def far():
    return MARK
=== test_lib.py
import lib
from unittest import mock
def test_it():
    m = mock.Mock()
    m(1)
    m.assert_called_once_with(1)
    lib.far()

? counted calls
def far():
    return MARK
=== test_lib.py
import lib
from unittest import mock
def test_it():
    m = mock.Mock()
    if m.called:
        lib.far()

? misspelled prefix
def far():
    return MARK
=== test_lib.py
import lib
from unittest import mock
def test_it():
    m = mock.Mock()
    try:
        m.assret_called()
    except AttributeError:
        lib.far()

+ own method of a mock
def far():
    return MARK
=== test_lib.py
import lib
from unittest import mock
def test_it():
    m = mock.Mock()
    m.run(1)
    lib.far()
"""

LIBRARY = r"""
- group text
def far():
    return MARK
def f():
    class C:
        def __repr__(self):
            return str(far())
    str(ExceptionGroup('m', [ValueError(C())]))

+ union of one class
def far():
    return MARK
def f():
    if (int | int) == int:
        far()

> class of a path
import pathlib
def far():
    return MARK
def f():
    p = pathlib.PurePosixPath('a')
    if p.__class__ is type(p):
        far()

+ type of an identity
def far():
    return MARK
def f():
    if type(id(1)) is int:
        far()

> choice of nothing
import random
def far():
    return MARK
def f():
    try:
        random.choice([])
    except IndexError:
        far()

> randint without a range
import random
def far():
    return MARK
def f():
    try:
        random.randint(2, 1)
    except ValueError:
        far()

> template without a value
import string
def far():
    return MARK
def f():
    try:
        string.Template('$a').substitute()
    except KeyError:
        far()

+ warning class of the project
import warnings
def far():
    return MARK
def f():
    class W(UserWarning):
        def __init__(self, *a):
            far()
    warnings.warn('m', W)

> warning object of the project
import warnings
def far():
    return MARK
def f():
    class W(UserWarning):
        def __str__(self):
            return str(far())
    warnings.warn(W('m'))

> dictionary of UserDict
import collections
def far():
    return MARK
def f():
    class D(collections.UserDict):
        def __setitem__(self, k, v):
            far()
    D({1: 1})

> missing key of UserDict
import collections
def far():
    return MARK
def f():
    class D(collections.UserDict):
        def __missing__(self, k):
            return far()
    D()[1]

+ list of UserList
import collections
def far():
    return MARK
def f():
    class D(collections.UserList):
        def __len__(self):
            return far()
    bool(D([1]))

+ null context by name
import contextlib
def far():
    return MARK
def f():
    with contextlib.nullcontext(enter_result=3) as x:
        if x == 3:
            far()

+ wait_for a coroutine
import asyncio
def far():
    return MARK
def f():
    async def g():
        far()
    async def h():
        await asyncio.wait_for(g(), 5)
    asyncio.run(h())

+ sleep with a result
import asyncio
def far():
    return MARK
def f():
    async def h():
        if await asyncio.sleep(0, 3) == 3:
            far()
    asyncio.run(h())

? transformer without a result
import ast
def far():
    return MARK
def f():
    class T(ast.NodeTransformer):
        def visit_Name(self, n):
            return None
    t = T().visit(ast.parse('a'))
    if not t.body:
        far()

> context entered by the test case
def far():
    return MARK
def near():
    return 1
=== test_lib.py
import unittest, lib
from unittest import mock
class T(unittest.TestCase):
    def test_it(self):
        m = self.enterContext(mock.patch('lib.near', return_value=3))
        if lib.near() == 3:
            lib.far()

> collections.UserDict.__setitem__ D({1: 1})
import collections
def far():
    return MARK
class D(collections.UserDict):
    def __setitem__(self, k, v):
        far()
        return None
def f():
    D({1: 1})

> collections.UserDict.update D({1: 1})
import collections
def far():
    return MARK
class D(collections.UserDict):
    def update(self, *a, **k):
        far()
        return None
def f():
    D({1: 1})

- collections.UserDict.__setitem__ D()
import collections
def far():
    return MARK
class D(collections.UserDict):
    def __setitem__(self, k, v):
        far()
        return None
def f():
    D()

> collections.UserDict.__setitem__ D().update({1: 1})
import collections
def far():
    return MARK
class D(collections.UserDict):
    def __setitem__(self, k, v):
        far()
        return None
def f():
    D().update({1: 1})

> collections.UserDict.__setitem__ D().setdefault(1, 2)
import collections
def far():
    return MARK
class D(collections.UserDict):
    def __setitem__(self, k, v):
        far()
        return None
def f():
    D().setdefault(1, 2)

> collections.UserDict.__getitem__ D().get(1)
import collections
def far():
    return MARK
class D(collections.UserDict):
    def __getitem__(self, k):
        far()
        return 1
def f():
    D().get(1)

> collections.UserDict.__contains__ D().get(1)
import collections
def far():
    return MARK
class D(collections.UserDict):
    def __contains__(self, k):
        far()
        return False
def f():
    D().get(1)

< collections.UserList.append D([1]).extend([2])
import collections
def far():
    return MARK
class D(collections.UserList):
    def append(self, x):
        far()
        return None
def f():
    D([1]).extend([2])

> logging.Handler.createLock D()
import logging
def far():
    return MARK
class D(logging.Handler):
    def createLock(self):
        far()
        return None
def f():
    D()

- logging.Handler.setLevel D()
import logging
def far():
    return MARK
class D(logging.Handler):
    def setLevel(self, l):
        far()
        return None
def f():
    D()

> argparse.ArgumentParser.add_argument D()
import argparse
def far():
    return MARK
class D(argparse.ArgumentParser):
    def add_argument(self, *a, **k):
        far()
        return None
def f():
    D()

> argparse.ArgumentParser.error D().parse_args(['x'])
import argparse
def far():
    return MARK
class D(argparse.ArgumentParser):
    def error(self, m):
        far()
        return None
def f():
    D().parse_args(['x'])

> threading.Thread.run D().start()
import threading
def far():
    return MARK
class D(threading.Thread):
    def run(self):
        far()
        return None
def f():
    D().start()

- threading.Thread.run D()
import threading
def far():
    return MARK
class D(threading.Thread):
    def run(self):
        far()
        return None
def f():
    D()

> html.parser.HTMLParser.reset D()
import html.parser
def far():
    return MARK
class D(html.parser.HTMLParser):
    def reset(self):
        far()
        return None
def f():
    D()

> html.parser.HTMLParser.handle_data D().feed('a')
import html.parser
def far():
    return MARK
class D(html.parser.HTMLParser):
    def handle_data(self, d):
        far()
        return None
def f():
    D().feed('a')

> json.JSONEncoder.iterencode D().encode([1])
import json
def far():
    return MARK
class D(json.JSONEncoder):
    def iterencode(self, *a):
        far()
        return []
def f():
    D().encode([1])

> json.JSONDecoder.raw_decode D().decode('1')
import json
def far():
    return MARK
class D(json.JSONDecoder):
    def raw_decode(self, s, idx=0):
        far()
        return (1, 1)
def f():
    D().decode('1')

> string.Formatter.get_value D().format('{0}', 1)
import string
def far():
    return MARK
class D(string.Formatter):
    def get_value(self, *a):
        far()
        return 1
def f():
    D().format('{0}', 1)

> configparser.ConfigParser.optionxform D({'a': 'b'})
import configparser
def far():
    return MARK
class D(configparser.ConfigParser):
    def optionxform(self, s):
        far()
        return s
def f():
    D({'a': 'b'})

> configparser.ConfigParser.read_dict D({'a': 'b'})
import configparser
def far():
    return MARK
class D(configparser.ConfigParser):
    def read_dict(self, *a):
        far()
        return None
def f():
    D({'a': 'b'})

> io.StringIO.write print('a', file=D())
import io
def far():
    return MARK
class D(io.StringIO):
    def write(self, s):
        far()
        return 1
def f():
    print('a', file=D())

> queue.Queue._init D()
import queue
def far():
    return MARK
class D(queue.Queue):
    def _init(self, n):
        far()
        return None
def f():
    D()

> cmd.Cmd.emptyline D().onecmd('')
import cmd
def far():
    return MARK
class D(cmd.Cmd):
    def emptyline(self):
        far()
        return None
def f():
    D().onecmd('')

? contextlib.ContextDecorator.__enter__ D()(len)
import contextlib
def far():
    return MARK
class D(contextlib.ContextDecorator):
    def __enter__(self):
        far()
        return None
def f():
    D()(len)

- abc.ABC.go D()
import abc
def far():
    return MARK
class D(abc.ABC):
    def go(self):
        far()
        return None
def f():
    D()

- Exception.go D()
import abc
def far():
    return MARK
class D(Exception):
    def go(self):
        far()
        return None
def f():
    D()

> outside.Base.go D()
import outside
def far():
    return MARK
class D(outside.Base):
    def go(self):
        far()
        return None
def f():
    D()

? unittest.mock.Mock._get_child_mock D().a
import unittest.mock
def far():
    return MARK
class D(unittest.mock.Mock):
    def _get_child_mock(self, **k):
        far()
        return None
def f():
    D().a

+ warn with a class
import warnings
def far():
    return MARK
class W(UserWarning):
    def __init__(self, *a):
        far()
def f():
    warnings.warn('m', W)

+ warn with a class by name
import warnings
def far():
    return MARK
class W(UserWarning):
    def __init__(self, *a):
        far()
def f():
    warnings.warn('m', category=W)

> warn with an object
import warnings
def far():
    return MARK
class W(UserWarning):
    def __str__(self):
        far()
        return ''
def f():
    warnings.warn(W('m'))

? warn with a class and its text
import warnings
def far():
    return MARK
class W(UserWarning):
    def __str__(self):
        far()
        return ''
def f():
    warnings.warn('m', W)

- warn plainly
import warnings
def far():
    return MARK
class W(UserWarning):
    def __init__(self, *a):
        far()
def f():
    warnings.warn('m', UserWarning)

+ raise with a class
import warnings
def far():
    return MARK
class W(Exception):
    def __init__(self, *a):
        far()
def f():
    try:
        raise W
    except W:
        pass

+ deprecated call
import warnings
def far():
    return MARK
class W(DeprecationWarning):
    def __init__(self, *a):
        far()
def f():
    warnings.warn('m', W, 2)
"""

OPERANDS = [
    ("+", "hash", "dict.fromkeys([box])"),
    ("+", "hash", "dict([(box, 1)])"),
    ("+", "hash", "table = {box: 1}\n    del table[box]"),
    (
        "+",
        "hash",
        "table = {7: 1}\n    try:\n        del table[box]\n    except KeyError:\n        pass",
    ),
    (">", "eq", "table = {Box(): 1}\n    del table[box]"),
    (">", "eq", "dict.fromkeys([Box(), box])"),
    ("+", "radd", "items = [1]\n    items += box"),
    ("+", "radd", "items = [1]\n    items = items + box"),
    ("-", "radd", "items = [1]\n    items.extend(box)"),
    (">", "index", "bytearray(box)"),
    (">", "index", "bytes(box)"),
    ("+", "index", "int('1', box)"),
    ("+", "index", "list(range(box))"),
    (">", "index", "round(1.25, box)"),
    ("+", "index", "[1, 2, 3][box]"),
    ("+", "index", "[1, 2, 3][:box]"),
    (">", "index", "[1] * box"),
    (">", "index", "'a' * box"),
    (">", "index", "chr(box)"),
    (">", "index", "hex(box)"),
    (">", "index", "bin(box)"),
    ("+", "index", "list(enumerate([1], box))"),
    ("+", "index", "[1].insert(box, 2)"),
    ("+", "index", "[1, 2].pop(box)"),
    (">", "index", "'a'.center(box)"),
    (">", "index", "'a b'.split(' ', box)"),
    (">", "index", "(5).to_bytes(box, 'big')"),
    ("+", "index", "'%x' % box"),
    ("+", "index", "complex(box)"),
    ("+", "index", "float(box)"),
    (">", "index", "import math\n    math.sqrt(box)"),
    ("+", "index", "import itertools\n    list(itertools.islice([1, 2], box))"),
    ("?", "index", "import collections\n    collections.deque([1], box)"),
    ("+", "hash", "set().add(box)"),
    ("+", "hash", "{box}"),
    ("+", "hash", "frozenset([box])"),
    ("+", "hash", "{}.get(box)"),
    (">", "hash", "{}.pop(box, None)"),
    ("+", "hash", "{}.setdefault(box, 1)"),
    ("+", "hash", "box in {}"),
    ("+", "hash", "{}.update({box: 1})"),
    ("+", "hash", "{}.update([(box, 1)])"),
    (">", "hash", "set().update([box])"),
    ("+", "hash", "set() | {box}"),
    ("+", "hash", "set().discard(box)"),
    ("+", "hash", "hash((1, box))"),
    ("+", "hash", "{(1, box): 1}"),
    ("+", "hash", "import collections\n    collections.Counter([box])"),
    ("+", "eq", "[Box()].remove(box)"),
    ("+", "eq", "[Box()].count(box)"),
    ("+", "eq", "[Box()].index(box)"),
    ("+", "eq", "box in [Box()]"),
    ("-", "eq", "box in [box]"),
    ("+", "eq", "[Box()] == [box]"),
    ("+", "lt", "sorted([Box(), box])"),
    ("+", "lt", "max(Box(), box)"),
    ("-", "lt", "min([box])"),
    ("+", "radd", "sum([box])"),
    ("-", "str", "try:\n        ','.join([box])\n    except TypeError:\n        pass"),
    ("+", "str", "print(box)"),
    ("-", "str", "print([box])"),
    ("+", "bool", "any([box])"),
    ("+", "bool", "list(filter(None, [box]))"),
]

ITERATORS = [
    ("-", "assert [*itertools.islice(lib.items(), 1)] == [0]"),
    ("+", "assert len([*itertools.islice(lib.items(), 2)]) == 2"),
    ("?", "import os\n    [*itertools.islice(lib.items(), int(os.environ['A']))]"),
    ("?", "zlib.crc32(itertools.islice(lib.items(), 1))"),
    ("-", "itertools.chain(lib.items(), [1])"),
    ("?", "zlib.crc32(itertools.chain(lib.items(), [1]))"),
    ("?", "zlib.crc32(itertools.takewhile(lib.hit, [1]))"),
    ("?", "zlib.crc32(itertools.filterfalse(lib.hit, [1]))"),
    ("?", "zlib.crc32(itertools.accumulate([1, 2], lib.hit))"),
    ("?", "import os\n    list(itertools.accumulate(os.environ, lib.hit))"),
    ("?", "import os\n    list(itertools.takewhile(lib.hit, os.environ))"),
    ("?", "import os\n    list(itertools.filterfalse(lib.hit, os.environ))"),
    ("?", "zlib.crc32(itertools.cycle(lib.items()))"),
    ("?", "zlib.crc32(itertools.zip_longest(lib.items(), [1]))"),
    ("-", "d = collections.defaultdict(lib.hit, a=1)\n    assert d['a'] == 1"),
    ("+", "d = collections.defaultdict(lib.hit)\n    assert d['a']"),
    ("?", "zlib.crc32(collections.defaultdict(lib.hit))"),
    ("?", "import os\n    collections.defaultdict(lib.hit, a=1)[os.environ['A']]"),
    ("+", "assert collections.deque(lib.items())"),
    ("+", "assert collections.deque(lib.items(), maxlen=1)"),
    ("?", "zlib.crc32(collections.deque([lib.hit]))"),
    ("?", "zlib.crc32(itertools.repeat(lib.hit))"),
]

INHERITED = [
    (">", "Mapping", "getitem", "assert t.get('a')"),
    (">", "Mapping", "getitem", "t.get('a', 5)"),
    (">", "Mapping", "getitem", "list(t.items())"),
    (">", "Mapping", "getitem", "list(t.values())"),
    (">", "Mapping", "getitem", "t == {'a': 1}"),
    (">", "MutableMapping", "delitem", "t.pop('a')"),
    (">", "MutableMapping", "getitem", "t.setdefault('a', 3)"),
    (">", "MutableMapping", "setitem", "t.update({'b': 2})"),
    (">", "MutableMapping", "delitem", "t.popitem()"),
    (">", "MutableMapping", "delitem", "t.clear()"),
    (">", "Sequence", "getitem", "t.index(1)"),
    (">", "Sequence", "len", "list(reversed(t))"),
    (">", "Set", "contains", "t.isdisjoint(['a'])"),
    (">", "Set", "contains", "t & ['a']"),
]

FACTS = [
    (">", "type(frozenset([1]) - {1: 1}.keys()) is set"),
    (">", "type(frozenset([1]) | {1: 1}.keys()) is set"),
    (">", "type({1} & {1: 1}.keys()) is set"),
    (">", "type({1: 1}.keys() | {3}) is set"),
    (">", "len({1: 1}.keys() | {2: 2}.keys()) == 2"),
    (">", "{1: 1}.keys() == {1}"),
    (">", "1 in {1: 1}.keys()"),
    ("-", "ascii('é') == \"'é'\""),
    ("+", "ascii('é') == \"'\\\\xe9'\""),
    ("+", "f\"{'é'!a}\" == \"'\\\\xe9'\""),
    ("+", "'%a' % 'é' == \"'\\\\xe9'\""),
    ("-", "isinstance([], Hashable)"),
    ("-", "isinstance({}, Hashable)"),
    ("+", "isinstance('', Hashable)"),
    ("+", "isinstance([], Iterable)"),
    ("-", "isinstance(1, Sized)"),
    ("+", "json.dumps({'a': (1, None)}) == '{\"a\": [1, null]}'"),
    ("+", "bytes([65, 66]) == b'AB'"),
    ("?", "bytes({65, 66}) == b'AB'"),
    ("+", "str(b'a', 'utf-8') == 'a'"),
    ("+", "int('11', base=2) == 3"),
]

LOOKUPS = [
    ("?", "{Key(1): 1}", "x[Key(2)]", "KeyError", "end"),
    ("?", "{Key(1): 1}", "x.pop(Key(2))", "KeyError", "end"),
    ("?", "{Key(1): 1}", "del x[Key(2)]", "KeyError", "end"),
    ("?", "{Key(1)}", "x.remove(Key(2))", "KeyError", "end"),
    ("?", "[('a', 1)]", "x.remove(('b', 1))", "ValueError", "end"),
    ("?", "[('a', 1)]", "x.index(('b', 1))", "ValueError", "end"),
    ("?", "[frozenset([1])]", "x.remove(frozenset([2]))", "ValueError", "end"),
    ("-", "[1]", "x['a'] = 1", "TypeError", "end"),
    ("+", "[1]", "x['a'] = 1", "TypeError", "handler"),
    ("-", "[1]", "x[None] = 1", "TypeError", "end"),
    ("+", "[1]", "x[None] = 1", "TypeError", "handler"),
    ("-", "[1, 2]", "x[1.0] = 1", "TypeError", "end"),
    ("+", "[1, 2]", "x[1.0] = 1", "TypeError", "handler"),
    ("-", "[1, 2]", "x[(0, 1)] = 1", "TypeError", "end"),
    ("+", "[1, 2]", "x[(0, 1)] = 1", "TypeError", "handler"),
    ("-", "(1, 2)", "x[0] = 1", "TypeError", "end"),
    ("+", "(1, 2)", "x[0] = 1", "TypeError", "handler"),
    ("-", "collections.deque([1, 2])", "x[0:1] = [1]", "TypeError", "end"),
    ("+", "collections.deque([1, 2])", "x[0:1] = [1]", "TypeError", "handler"),
    ("+", "[5]", "x[0] = 1", "Exception", "end"),
    ("+", "[5]", "x[-1] = 1", "Exception", "end"),
    ("+", "[5, 6]", "x[True] = 1", "Exception", "end"),
    ("+", "[5]", "x[0:1] = [1]", "Exception", "end"),
    ("+", "collections.deque([5])", "x[0] = 1", "Exception", "end"),
    ("+", "{}", "x['a'] = 1", "Exception", "end"),
    ("+", "{}", "x[('b', 1)] = 1", "Exception", "end"),
    ("+", "{}", "x.pop('b', 1)", "Exception", "end"),
    ("+", "['a']", "x.remove('a')", "Exception", "end"),
    ("+", "[('a', 1)]", "x.remove(('a', 1))", "Exception", "end"),
    ("+", "[('a', 1)]", "x.index(('a', 1))", "Exception", "end"),
    ("+", "collections.deque([5])", "x[0] = 1; assert x[0] == 1", "Exception", "end"),
    ("+", "{Key(1): 1}", "x[Key(1)]", "ZeroDivisionError", "end"),
]

# Python raises an exception for each of them, in every release.
RAISING = r"""
sum(["a"], "")
namedtuple("P", "1a")
namedtuple("P", "a a")
str(1, "ascii")
[1, 2].sort(key=1)
sorted([1, 2], key=1)
[] in {1}
{1} | [2]
bytes([256])
json.dumps({(1,): 2})
json.dumps({1, 2})
math.factorial(-1)
uuid.UUID("a")
struct.unpack(">H", b"a")
"a".encode("nope")
b"a".decode("nope")
int(x=1)
pow(2, -1, 4)
pow(2, 2, 0)
urlparse("http://a:b/").port
[].append()
len()
len(1)
"a".join([1])
"a".join(1)
"abc".index("d")
"a" + 1
1 + "a"
[1] + (2,)
{} + {}
{1: 2} | [3]
{1} & [1]
{1} - [1]
{1} < [1]
[1] < (1,)
{} < {}
1 < "a"
None < 1
None + 1
-"a"
~1.5
1 // 0
1 % 0
1.0 / 0
0 ** -1
divmod(1, 0)
1 << -1
1.5 << 1
[1][5]
(1,)["a"]
"abc"[7]
{}["a"]
{1: 2}[[1]]
[1, 2][1.0]
[1, 2, 3][::0]
range(1, 5, 0)
range(1.5)
int("a")
int("9", 5)
int("1", 99)
int(None)
int([1])
float("a")
float(None)
chr(-1)
chr("a")
ord("ab")
ord(1)
hex(1.5)
round("a")
abs("a")
min([])
max()
min(1)
min(1, "a")
next(iter([]))
iter(1)
list(1)
tuple(None)
set([[1]])
dict([1])
dict([(1, 2, 3)])
dict(1)
frozenset([{}])
enumerate(1)
zip(1)
map(None)
reversed(1)
bytes("a")
bytes(-1)
bytearray("a")
"a".center("b")
"a".split("")
"a".replace("a")
"a".format(1).foo
"{}".format()
"{a}".format(1)
"{:d}".format("a")
"%d" % "a"
"%s %s" % ("a",)
"%s" % ("a", "b")
"%(a)s" % {}
"a".encode("ascii", "nope2") + 1
"é".encode("ascii")
b"\xff".decode("utf-8")
b"\xff".decode("ascii")
b"a" + "a"
bytes.fromhex("zz")
float.fromhex("zz")
int.from_bytes([300], "big")
(300).to_bytes(1, "big")
(-1).to_bytes(1, "big")
[1].index(2)
[1].remove(2)
[].pop()
[1].pop(5)
[1].insert(1)
{}.pop("a")
{}.popitem()
{1}.remove(2)
set().pop()
{1}.add([])
(1,).index(2)
isinstance(1, 2)
issubclass(1, int)
hash([])
hash({})
{[]: 1}
{[]}
json.loads("{")
json.loads("")
json.loads(1)
json.dumps(object())
json.dumps(b"a")
math.sqrt(-1)
math.log(0)
math.sqrt("a")
math.floor("a")
math.exp(1000)
math.comb(-1, 2)
re.compile("(")
re.compile("a").match(1)
re.match("a", 1)
re.sub("a", "\\2", "a")
re.match("a", "b").group()
datetime.date(2020, 13, 1)
datetime.datetime(2020, 1, 1, 25)
datetime.datetime.strptime("a", "%Y")
datetime.datetime.fromisoformat("a")
datetime.date.fromisoformat("a")
datetime.timedelta("a")
decimal.Decimal("a")
decimal.Decimal(1) / 0
fractions.Fraction(1, 0)
fractions.Fraction("a")
base64.b64decode("a")
base64.b64encode("a")
struct.pack(">H", 70000)
struct.pack(">H", "a")
struct.unpack("?!", b"a")
urlparse("http://[a/")
textwrap.wrap("a", 0)
functools.reduce(operator.add, [])
operator.itemgetter(3)([1])
operator.attrgetter("b")(1)
itertools.islice([1], -1)
collections.deque([1], -1)
collections.deque([]).popleft()
collections.OrderedDict().popitem()
time.strptime("a", "%Y")
os.path.join("a", 1)
os.path.join("a", b"b")
os.path.basename(1)
os.fspath(1)
getattr(1, "a")
getattr(1, 2)
setattr(1, "a", 2)
(1).a
"a".nope
[].nope
None.nope
object()()
(1)()
"a"()
[]()
sum(1)
sum([1, "a"])
sum([[1]])
any(1)
sorted([1, "a"])
sorted(1)
[1, "a"].sort()
[3, None].sort()
complex("a")
slice()
callable()
str(b"a", "nope")
str("a", "ascii")
"a" in 1
1 in "a"
1 in 1
[*1]
{**1}
"a" * "b"
[1] * 1.5
"a" * 1.5
{1: 1}.keys() + {2: 2}.keys()
{1: 1}.items() + {2: 2}.items()
{1: 1}.keys() + [1]
[1] + {1: 1}.keys()
{1: 1}.keys() + {1: 1}.items()
{1: 1}.values() | {2: 2}.values()
{1: 1}.keys() in {1}
{1} in {1: 1}.keys()
collections.Counter('a') in {'a': 1}
collections.OrderedDict() in {1}
{1: 1}.items() in 'ab'
{{1: 1}.keys()}
{{1: 1}.keys(): 1}
""".strip().split("\n")


# Python raises this error in every release, so the handler runs and the next statement does not.
FAILS = [
    ("{[1]}", "TypeError"),
    ("set([[]])", "TypeError"),
    ("{**[1]}", "TypeError"),
    ("isinstance(1, 'int')", "TypeError"),
    ("issubclass(1, int)", "TypeError"),
    ("reversed({1})", "TypeError"),
    ("object(1)", "TypeError"),
    ("map(str)", "TypeError"),
    ("bytes('a')", "TypeError"),
    ("f'{[]:d}'", "TypeError"),
    ("Bad()", "TypeError"),
    ("object().x = 1", "AttributeError"),
    ("set().pop()", "KeyError"),
    ("10.0 ** 400", "OverflowError"),
    ("json.loads('{')", "ValueError"),
    ("os.fspath(5)", "TypeError"),
]
BAD = "import json, os\nclass Bad:\n    def __init__(self):\n        return 3\n"
# Any of these can raise the expected error for the undecided text.
CAN_FAIL = [
    ("int(text)", "ValueError"),
    ("float(text)", "ValueError"),
    ("json.loads(text)", "ValueError"),
    ("[1].index(text)", "ValueError"),
    ("text.index('b')", "ValueError"),
    ("chr(len(text) - 9)", "ValueError"),
    ("{}.pop(text)", "KeyError"),
    ("assert text == 'b'", "AssertionError"),
]
MACHINE = [
    "sys.version_info >= (3, 11)",
    "sys.version_info[1] > 10",
    "sys.platform == 'win32'",
    "sys.maxsize > 2 ** 32",
    "os.name == 'nt'",
    "os.sep != '/'",
    "os.linesep == '\\n'",
    "os.path.isabs('/a')",
    "os.path.join('a', 'b') != 'a/b'",
    "os.fspath(Path('a/b')) != 'a/b'",
    "str(Path('a') / 'b') != 'a/b'",
    "f\"{Path('a/b')}\" != 'a/b'",
    "repr(Path('a')) != \"PosixPath('a')\"",
    "Path('/a').is_absolute()",
    "platform.system() == 'Windows'",
]


@pytest.mark.parametrize(
    "sign, files",
    cases(
        "".join((CONTROLS, CLASSES, CONVERSIONS, CONTAINERS, FAILURES, OUTSIDE, RELEASE))
        + "".join((BASES, PATCHES, PATTERNS, METHODS, RECORDS, SPECIFIED, LIBRARY))
    ),
)
def test_documented_behavior(sign, files):
    assert result(files) in ALLOWED[sign]


@pytest.mark.parametrize("line, error", FAILS)
def test_certain_failure(line, error):
    handled = f"def f():\n    try:\n        {line}\n    except {error}:\n        return MARK\n"
    assert result({"lib.py": BAD + handled, "test_lib.py": CALL}) == "reached"
    passed = f"def f():\n    {line}\n    return MARK\n"
    expect = (
        f"import lib, pytest\ndef test_it():\n    with pytest.raises({error}):\n        lib.f()\n"
    )
    assert result({"lib.py": BAD + passed, "test_lib.py": expect}) == "avoided"


@pytest.mark.parametrize("line, error", CAN_FAIL)
def test_expected_failure_of_an_undecided_operation(line, error):
    lib = f"import json, os\ndef f():\n    text = os.environ.get('A', 'x')\n    {line}\n"
    test = (
        f"import lib, pytest\ndef test_it():\n    with pytest.raises({error}):\n        lib.f()\n"
    )
    test += f"        raise {error}\n"
    assert result({"lib.py": lib + "    return MARK\n", "test_lib.py": test}) == "open"


@pytest.mark.parametrize("fact", MACHINE)
def test_the_machine_is_undecided(fact):
    lib = "import os, platform, sys\nfrom pathlib import Path\ndef f():\n"
    lib += f"    if {fact}:\n        return MARK\n"
    assert result({"lib.py": lib, "test_lib.py": CALL}) == "open"


BOX = """\
import collections, itertools, math
class Box:
    def __init__(self, n=1):
        self.n = n
    def __hash__(self):
        return <hash>
    def __eq__(self, other):
        return <eq> > 0
    def __index__(self):
        return <index>
    def __radd__(self, other):
        return <radd>
    def __iter__(self):
        return iter([<iter>])
    def __len__(self):
        return <len>
    def __bool__(self):
        return <bool> > 0
    def __str__(self):
        return str(<str>)
    def __lt__(self, other):
        return <lt> > 0
def f():
    box = Box()
    """


def edited(template, name):
    """The template with the edit in one place. The other places keep a one."""
    return re.sub(r"<(\w+)>", lambda m: "MARK" if m[1] == name else "1", template)


@pytest.mark.parametrize("sign, name, line", OPERANDS)
def test_special_method_of_an_operand(sign, name, line):
    assert result({"lib.py": edited(BOX, name) + line + "\n", "test_lib.py": CALL}) in ALLOWED[sign]


@pytest.mark.parametrize("name", ["tuple", "list", "sorted", "iter", "reversed", "set", "dict"])
def test_a_length_does_not_make_an_object_iterable(name):
    lib = "class Box:\n    def __len__(self):\n        return MARK\n"
    test = "import lib, pytest\ndef test_it():\n    with pytest.raises(TypeError):\n"
    sign = "<" if name in ("set", "dict") else "-"
    files = {"lib.py": lib, "test_lib.py": f"{test}        {name}(lib.Box())\n"}
    assert result(files) in ALLOWED[sign]


ITEMS = """\
def items():
    yield 0
    yield MARK
def hit(*a):
    return MARK
"""


@pytest.mark.parametrize("sign, line", ITERATORS)
def test_iterator_rules_run_exactly_what_is_consumed(sign, line):
    test = f"import collections, itertools, lib, zlib\ndef test_it():\n    {line}\n"
    assert result({"lib.py": ITEMS, "test_lib.py": test}) in ALLOWED[sign]


TABLE = """\
from collections.abc import Mapping, MutableMapping, Sequence, Set
class Table(<base>):
    def __init__(self):
        self.rows = {"a": 1}
    def __getitem__(self, k):
        return <getitem>
    def __iter__(self):
        return iter(["a"])
    def __len__(self):
        return <len>
    def __contains__(self, k):
        return <contains> > 0
    def __setitem__(self, k, v):
        self.rows[k] = <setitem>
    def __delitem__(self, k):
        self.rows[k] = <delitem>
"""


@pytest.mark.parametrize("sign, base, name, line", INHERITED)
def test_an_outside_base_calls_the_methods_of_the_project(sign, base, name, line):
    lib = edited(TABLE.replace("<base>", base), name)
    test = f"import lib\ndef test_it():\n    t = lib.Table()\n    {line}\n"
    assert result({"lib.py": lib, "test_lib.py": test}) in ALLOWED[sign]


@pytest.mark.parametrize("sign, fact", FACTS)
def test_constant_facts(sign, fact):
    lib = "import json, os\nfrom collections.abc import Hashable, Iterable, Sized\ndef f():\n"
    lib += f"    if {fact}:\n        return MARK\n"
    assert result({"lib.py": lib, "test_lib.py": CALL}) in ALLOWED[sign]


KEYED = """\
import collections
class Key:
    def __init__(self, n):
        self.n = n
    def __hash__(self):
        return hash(self.n)
    def __eq__(self, other):
        return self.n == other.n
def f():
    x = {start}
    try:
        {line}
    except {error}:
        return {handler}
    return {end}
"""


@pytest.mark.parametrize("sign, start, line, error, place", LOOKUPS)
def test_what_follows_a_lookup_that_may_fail(sign, start, line, error, place):
    parts = {"start": start, "line": line, "error": error, "handler": "0", "end": "0"}
    lib = KEYED
    for name, text in (parts | {place: "MARK"}).items():
        lib = lib.replace("{" + name + "}", text)
    assert result({"lib.py": lib, "test_lib.py": CALL}) in ALLOWED[sign]


DECK = """\
import collections
class Deck:
    def __init__(self):
        self.left = 2
    def __iter__(self):
        return self
    def __next__(self):
        if not self.left:
            raise StopIteration
        self.left -= 1
        return self.left
    def {hook}(self):
        return MARK
def g(*a):
    return a
def f():
    x = Deck()
    {line}
"""
# A list is prepared with the length that the object names. The others never ask for one.
ASKING = """list(x)|tuple(x)|sorted(x)|[].extend(x)|[*x]|(*x,)|g(*x)|y = []; y += x""".split("|")
SILENT = """set(x)|frozenset(x)|set().update(x)|{*x}|a, b = x|''.join(map(str, x))|sum(x)|max(x)
any(x)|[i for i in x]|list(enumerate(x))|list(zip(x))|list(map(str, x))|dict.fromkeys(x)
collections.deque(x)|bytearray(x)""".replace("\n", "|").split("|")
STOPPED = ["bytes(x)", "a, *b = x", "y = [1]; y[0:1] = x"]


@pytest.mark.parametrize("hook", ["__len__", "__length_hint__"])
@pytest.mark.parametrize(
    "sign, line",
    [(sign, x) for sign, group in {"+": ASKING, "<": SILENT, ">": STOPPED}.items() for x in group],
)
def test_who_asks_an_iterator_for_its_length(sign, line, hook):
    lib = DECK.replace("{hook}", hook).replace("{line}", line)
    assert result({"lib.py": lib, "test_lib.py": CALL}) in ALLOWED[sign]


@pytest.mark.parametrize("hook", ["__str__", "__repr__"])
@pytest.mark.parametrize(
    "asked, line",
    [
        ("__str__", "str(OSError(1, x))"),
        ("__repr__", "repr(OSError(1, x))"),
        ("__repr__", "str(OSError(1, 'a', x))"),
        ("__str__", "str(PermissionError(1, x))"),
        ("__str__", "f'{OSError(1, x)}'"),
        ("__str__", "'%s' % OSError(1, x)"),
        ("__str__", "str(ValueError(x))"),
        ("__repr__", "repr(ValueError(x))"),
        ("__repr__", "str(ValueError(x, 1))"),
        ("__repr__", "str(KeyError(x))"),
        ("__str__", "str(SystemExit(x))"),
        ("__repr__", "repr([ValueError(x)])"),
    ],
)
def test_text_of_an_exception_shows_its_arguments(asked, line, hook):
    lib = f"class Card:\n    def {hook}(self):\n        return str(MARK)\n"
    lib += f"def f():\n    x = Card()\n    {line}\n"
    called = hook == asked or asked == "__str__"  # str() falls back to __repr__
    sign = "+" if called else "-"
    assert result({"lib.py": lib, "test_lib.py": CALL}) in ALLOWED[sign]


TYPE_TEST = """\
import collections, collections.abc, contextlib, decimal, os, typing, lib
from collections.abc import Awaitable, Callable, Container, Iterable, Iterator, Mapping, Sized
def test_it():
    x = lib.Box()
    {line}
"""


@pytest.mark.parametrize(
    "kind, method",
    [
        ("Iterable", "__iter__"),
        ("Iterator", "__next__"),
        ("Sized", "__len__"),
        ("Callable", "__call__"),
        ("Container", "__contains__"),
        ("Awaitable", "__await__"),
        ("(str, Iterable)", "__iter__"),
        ("collections.abc.Reversible", "__reversed__"),
        ("contextlib.AbstractContextManager", "__enter__"),
        ("os.PathLike", "__fspath__"),
        ("typing.ContextManager", "__exit__"),
        ("typing.Iterable", "__iter__"),
        ("typing.SupportsInt", "__int__"),
    ],
)
@pytest.mark.parametrize("line", ["isinstance(x, {})", "issubclass(lib.Box, {})"])
def test_an_abstract_class_looks_for_methods(line, kind, method):
    lib = f"class Box:\n    {method} = lambda self: MARK\n"
    test = TYPE_TEST.replace("{line}", line.format(kind))
    assert result({"lib.py": lib, "test_lib.py": test}) == "open"


@pytest.mark.parametrize(
    "sign, method, line",
    [
        ("?", "__iter__", "match x:\n        case Iterable():\n            pass"),
        ("?", "__iter__", "import outside; isinstance(x, outside.Kind)"),
        ("-", "__iter__", "isinstance(x, (str, list))"),
        ("-", "__len__", "isinstance(x, Iterable)"),
        ("-", "__len__", "isinstance(x, decimal.Decimal)"),
        ("-", "get", "isinstance(x, Mapping)"),
        ("?", "name", "isinstance(x, lib.Named)"),
        ("-", "other", "isinstance(x, lib.Named)"),
    ],
)
def test_other_type_tests(sign, method, line):
    lib = "import typing\n@typing.runtime_checkable\nclass Named(typing.Protocol):\n"
    lib += f"    def name(self): ...\nclass Box:\n    {method} = lambda self: MARK\n"
    test = TYPE_TEST.replace("{line}", line)
    assert result({"lib.py": lib, "test_lib.py": test}) in ALLOWED[sign]


CASE = """\
import unittest, lib
class T(unittest.TestCase):
    def {hook}:
        lib.f()
        raise ValueError
    def test_it(self):
        try:
            {line}
        except ValueError:
            pass
"""


@pytest.mark.parametrize(
    "hook, line",
    [
        ("assertListEqual(self, a, b, msg=None)", "self.assertEqual([1], [1])"),
        ("assertDictEqual(self, a, b, msg=None)", "self.assertEqual({1: 1}, {1: 1})"),
        ("assertSetEqual(self, a, b, msg=None)", "self.assertEqual({1}, {1})"),
        ("assertTupleEqual(self, a, b, msg=None)", "self.assertEqual((1,), (1,))"),
        ("assertMultiLineEqual(self, a, b, msg=None)", "self.assertEqual('a', 'a')"),
        ("assertSequenceEqual(self, a, b, m=None, t=None)", "self.assertListEqual([1], [1])"),
        ("_getAssertEqualityFunc(self, a, b)", "self.assertEqual(1, 1)"),
        ("_formatMessage(self, msg, text)", "self.assertEqual(1, 2)"),
        ("failureException(self, msg)", "self.assertEqual(1, 2)"),
        ("fail(self, msg=None)", "self.assertIn(1, [])"),
        ("same(self, a, b, msg=None)", "self.addTypeEqualityFunc(int, 'same')"),
    ],
)
def test_assertions_call_methods_of_the_test_case(hook, line):
    test = CASE.replace("{hook}", hook).replace("{line}", line)
    assert result({"lib.py": "def f():\n    return MARK\n", "test_lib.py": test}) == "open"


@pytest.mark.parametrize(
    "sign, line",
    [
        ("?", "[p.load() for p in importlib_metadata.entry_points(group='shop')]"),
        ("?", "pluggy.PluginManager('shop').load_setuptools_entrypoints('shop')"),
        ("?", "stevedore.driver.DriverManager('shop', 'a')"),
        ("?", "catalogue.create('shop', entry_points=True).get('a')"),
        ("-", "importlib_metadata.version('shop')"),
        ("<", "pluggy.HookimplMarker('shop')"),
    ],
)
def test_plugin_loaders(sign, line):
    top = re.search("importlib_metadata|pluggy|stevedore|catalogue", line)[0]
    lib = f"import {top}\ndef touched():\n    return MARK\ndef f():\n    {line}\n"
    assert result({"lib.py": lib, "test_lib.py": CALL}) in ALLOWED[sign]


MODULES = """\
import base64, collections, datetime, decimal, fractions, functools, itertools, json, math
import operator, os, re, string, struct, textwrap, time, uuid
from collections import namedtuple
from urllib.parse import urlparse
def f():
    try:
        {line}
    except Exception:
        return {failed}
    return {passed}
"""


@pytest.mark.parametrize("line", RAISING)
def test_a_constant_operation_that_fails(line):
    handler = MODULES.replace("{line}", line).replace("{failed}", "MARK").replace("{passed}", "0")
    assert result({"lib.py": handler, "test_lib.py": CALL}) != "avoided"
    after = MODULES.replace("{line}", line).replace("{failed}", "0").replace("{passed}", "MARK")
    assert result({"lib.py": after, "test_lib.py": CALL}) != "reached"


def arm(line, failed, passed):
    text = MODULES.replace("{line}", line).replace("{failed}", failed)
    return text.replace("{passed}", passed).replace("import base64", "import io, pathlib, base64")


@pytest.mark.parametrize(
    "line", ["isinstance([], list[int])", "assert isinstance(list[int], type)"]
)
def test_a_generic_alias_is_no_class(line):
    assert result({"lib.py": arm(line, "MARK", "0"), "test_lib.py": CALL}) in ALLOWED[">"]


ASKED = """\
{setup}def f():
    if {test}:
        return {there}
    return {gone}
"""
# Attributes that came after Python 3.8. Nothing records which release runs the tests.
LATER_NAMES = [
    ("", "str", "removeprefix", "str.removeprefix"),
    ("", "''", "removesuffix", "str.removesuffix"),
    ("", "b''", "removeprefix", "bytes.removeprefix"),
    ("", "True", "bit_count", "int.bit_count"),
    ("", "int", "is_integer", "int.is_integer"),
    ("", "dict", "__or__", "dict.__or__"),
    ("", "{}", "__ior__", "dict.__ior__"),
    ("", "list", "__class_getitem__", "list.__class_getitem__"),
    ("", "type", "__or__", "type.__or__"),
    ("", "ValueError('x')", "add_note", "BaseException.add_note"),
    ("class Mine(Exception):\n    pass\n", "Mine('x')", "add_note", "BaseException.add_note"),
    ("class Plain:\n    pass\n", "Plain()", "__getstate__", "object.__getstate__"),
    ("import pathlib\n", "pathlib.Path('a')", "with_stem", "pathlib.PurePath.with_stem"),
    ("import types\n", "types", "NoneType", "types.NoneType"),
    ("import re\n", "re", "NOFLAG", "re.NOFLAG"),
]


@pytest.mark.parametrize("setup, owner, name, listed", LATER_NAMES)
def test_an_attribute_of_a_later_release_may_be_missing(setup, owner, name, listed):
    for test in (f"hasattr({owner}, {name!r})", f"getattr({owner}, {name!r}, None) is not None"):
        there = filled(ASKED, setup=setup, test=test, there="MARK", gone="0")
        assert there == ("reached", {listed})
        assert filled(ASKED, setup=setup, test=test, there="0", gone="MARK")[0] == "open"


GUARDED = """\
{setup}def f():
    try:
        value = {text}
    except {error}:
        return {handler}
    return {end}
"""
DATE = "from datetime import datetime\n"
RECORD = "import dataclasses\nclass C:\n    pass\n"
# Expressions that raise an error before some release, with the name that an arrival lists.
LATER_FORMS = [
    ("", "'ab'.removeprefix('a')", "AttributeError", "str.removeprefix"),
    ("", "(3).is_integer()", "AttributeError", "int.is_integer"),
    ("", "ValueError('x').add_note('y')", "AttributeError", "BaseException.add_note"),
    ("", "{'a': 1} | {'b': 2}", "TypeError", "dict.__or__"),
    ("", "int | None", "TypeError", "type.__or__"),
    ("", "isinstance(1, int | str)", "TypeError", "type.__or__"),
    ("", "dict[str, int]", "TypeError", "list.__class_getitem__"),
    ("", "list(zip([1], [2], strict=True))", "TypeError", "zip(strict=)"),
    ("", "anext", "NameError", "builtins.anext"),
    ("", "ExceptionGroup", "NameError", "builtins.ExceptionGroup"),
    (DATE, "datetime.fromisoformat('20240101')", "ValueError", "fromisoformat(text)"),
    (DATE, "datetime.fromisoformat('2024-01-01T00:00:00Z')", "ValueError", "fromisoformat(text)"),
    (RECORD, "dataclasses.dataclass(slots=True)(C)", "TypeError", "dataclass(slots=)"),
    (RECORD, "dataclasses.dataclass(kw_only=True)(C)", "TypeError", "dataclass(kw_only=)"),
]


@pytest.mark.parametrize("setup, text, error, listed", LATER_FORMS)
def test_a_form_of_a_later_release_may_fail(setup, text, error, listed):
    parts = dict(setup=setup, text=text)
    for caught in (error, "Exception", f"(ZeroDivisionError, {error})"):
        assert filled(GUARDED, **parts, error=caught, handler="MARK", end="0")[0] == "open"
        after = filled(GUARDED, **parts, error=caught, handler="0", end="MARK")
        assert after == ("reached", {listed})
    # A handler for something else takes no part in it.
    after = filled(GUARDED, **parts, error="ZeroDivisionError", handler="0", end="MARK")
    assert after == ("reached", set())


@pytest.mark.parametrize(
    "setup, text, error",
    [
        ("", "' a'.strip()", "AttributeError"),
        ("", "{1} | {2}", "TypeError"),
        ("", "list(zip([1], [2]))", "TypeError"),
        ("", "len", "NameError"),
        ("import typing\n", "typing.List[int]", "TypeError"),
        (DATE, "datetime.fromisoformat('2024-01-01')", "ValueError"),
        (DATE, "datetime.fromisoformat('2024-01-01T00:00:00+00:00')", "ValueError"),
    ],
)
def test_a_form_of_every_release_is_certain(setup, text, error):
    after = filled(GUARDED, setup=setup, text=text, error=error, handler="0", end="MARK")
    assert after == ("reached", set())


@pytest.mark.parametrize("name", ["PythonFinalizationError", "WindowsError"])
def test_a_builtin_that_the_running_interpreter_lacks(name):
    parts = dict(setup="", text=name, error="NameError")
    handler = filled(GUARDED, **parts, handler="MARK", end="0")
    assert handler == ("reached", {f"builtins.{name}"})
    assert filled(GUARDED, **parts, handler="0", end="MARK")[0] == "open"


# Conditions that the release or the platform decides, then some that nothing changes.
COMPATIBLE = "try:\n    WindowsError\nexcept NameError:\n    WindowsError = None\n"
CONDITIONS = [
    ("?", "import asyncio\n", "asyncio.TimeoutError is TimeoutError"),
    ("?", "import asyncio\n", "asyncio.TimeoutError == TimeoutError"),
    ("?", "import asyncio\n", "issubclass(asyncio.TimeoutError, OSError)"),
    ("?", "", "sum([0.1] * 10) == 1.0"),
    ("?", "", "sum([1e16, 1, 1]) == 1e16 + 2"),
    ("+", "import socket\n", "issubclass(socket.timeout, OSError)"),
    ("+", "import asyncio\n", "asyncio.TimeoutError is asyncio.TimeoutError"),
    ("+", "", "sum([0.1, 0.2]) == 0.1 + 0.2"),
    ("+", "", "sum([1.5, 2.5], 1) == 5.0"),
    ("-", "", "hasattr(ValueError(), 'winerror')"),
]
MIRROR = {"+": "-", "-": "+", "?": "?"}


@pytest.mark.parametrize("sign, setup, test", CONDITIONS)
def test_a_condition_across_releases(sign, setup, test):
    there = filled(ASKED, setup=setup, test=test, there="MARK", gone="0")[0]
    gone = filled(ASKED, setup=setup, test=test, there="0", gone="MARK")[0]
    assert there in ALLOWED[sign] and gone in ALLOWED[MIRROR[sign]]


def test_an_answer_about_the_platform_holds_for_the_whole_run():
    test = "WindowsError is None"
    there = filled(ASKED, setup=COMPATIBLE, test=test, there="MARK", gone="0")
    assert there == ("reached", {"builtins.WindowsError"})
    assert filled(ASKED, setup=COMPATIBLE, test=test, there="0", gone="MARK")[0] == "open"
    other = COMPATIBLE + "def unused():\n    return MARK\n"
    assert filled(ASKED, setup=other, test=test, there="1", gone="0")[0] == "avoided"


CAUGHT = """\
import asyncio, concurrent.futures, socket
class Mine(asyncio.TimeoutError):
    pass
def f():
    try:
        raise {raised}
    except {caught}:
        return {first}
    except Exception:
        return {second}
"""


@pytest.mark.parametrize(
    "sign, raised, caught",
    [
        ("?", "TimeoutError", "asyncio.TimeoutError"),
        ("?", "asyncio.TimeoutError", "TimeoutError"),
        ("?", "TimeoutError", "concurrent.futures.TimeoutError"),
        ("?", "asyncio.TimeoutError", "concurrent.futures.TimeoutError"),
        ("?", "socket.timeout", "TimeoutError"),
        ("?", "TimeoutError", "socket.timeout"),
        ("?", "asyncio.TimeoutError", "OSError"),
        ("?", "Mine", "TimeoutError"),
        ("+", "asyncio.TimeoutError", "asyncio.TimeoutError"),
        ("+", "asyncio.TimeoutError", "(TimeoutError, asyncio.TimeoutError)"),
        ("+", "Mine", "asyncio.TimeoutError"),
        ("+", "socket.timeout", "OSError"),
        ("-", "asyncio.TimeoutError", "ValueError"),
        ("-", "OSError", "asyncio.TimeoutError"),
    ],
)
def test_timeouts_became_one_class(sign, raised, caught):
    parts = dict(raised=raised, caught=caught)
    assert filled(CAUGHT, **parts, first="MARK", second="0")[0] in ALLOWED[sign]
    assert filled(CAUGHT, **parts, first="0", second="MARK")[0] in ALLOWED[MIRROR[sign]]


RELEASED = """\
? property below a class method
class Box:
    @classmethod
    @property
    def size(cls):
        return MARK
def f():
    Box.size
    return 0
- property below a class method without a reader
class Box:
    @classmethod
    @property
    def size(cls):
        return MARK
def f():
    Box()
    return 0
? protocol that reads a property
import typing
@typing.runtime_checkable
class Sized(typing.Protocol):
    size: int
class Box:
    @property
    def size(self):
        return MARK
def f():
    return isinstance(Box(), Sized)
? protocol that asks for a missing attribute
import typing
@typing.runtime_checkable
class Sized(typing.Protocol):
    size: int
class Box:
    def __getattr__(self, name):
        return MARK
def f():
    return isinstance(Box(), Sized)
- protocol without interest in the property
import typing
@typing.runtime_checkable
class Sized(typing.Protocol):
    size: int
class Box:
    @property
    def other(self):
        return MARK
def f():
    return isinstance(Box(), Sized)
- checked release decides about its names
import sys
def f():
    if sys.version_info >= (3, 9):
        try:
            value = "ab".removeprefix("a")
        except AttributeError:
            return MARK
    return 0
- missing module and a change elsewhere
try:
    import pwd
except ModuleNotFoundError:
    pwd = None
def f():
    return pwd is None
def unused():
    return MARK
- missing name of a module that is there
def f():
    try:
        from os import nothing_here
    except ModuleNotFoundError:
        return MARK
    except ImportError:
        return 0
"""


@pytest.mark.parametrize("sign, files", cases(RELEASED))
def test_what_the_release_decides(sign, files):
    assert result(files) in ALLOWED[sign]


# Confirmed defects that are still open.
OPEN = [
    (">", arm("len[0]", "MARK", "0"), "a builtin function has no subscript"),
    (">", arm("type('A', (int, str), {})", "MARK", "0"), "two builtin layouts in one class"),
    (">", arm("print('a', sep=1)", "MARK", "0"), "a wrong separator of print"),
    ("<", arm("io.StringIO().write(b'a')", "0", "MARK"), "a method of an outside object"),
    ("<", arm("os.path.commonpath([])", "0", "MARK"), "an outside function"),
    ("<", arm("pathlib.PurePosixPath('a').with_suffix('b')", "0", "MARK"), "an outside method"),
]


@pytest.mark.parametrize(
    "sign, lib",
    [pytest.param(*x[:2], marks=pytest.mark.xfail(strict=True, reason=x[2])) for x in OPEN],
)
def test_open_defects(sign, lib):
    assert result({"lib.py": lib, "test_lib.py": CALL}) in ALLOWED[sign]

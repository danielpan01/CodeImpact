"""Every wrong claim of the frozen producer that LIMITS.md lists is refused by the second side.

Each program is one entry of the table in datasets/operation-reach-v1/LIMITS.md. It is text and
never runs. `touched` holds the change. A program without a function `work` is the body of `work`.
"""

import re
from pathlib import Path

import pytest

HEAD = """import asyncio, codecs, collections, contextlib, copy, dataclasses, decimal, enum
import functools, io, itertools, json, locale, logging, os, pathlib, re, threading, time, typing
import urllib.parse
import pytest
from unittest import mock


def touched():
    return <1|2>


"""
IMPORTS = """import asyncio, sys, unittest
import pytest
import lib


"""
TEST = "def test_it(): lib.work()\n"

# The producer says that the test cannot reach the change. It can.
AVOIDED = """
+ an alias is no type
if isinstance(list[int], type): return
touched()

+ a builtin is subscripted
try: len[0]
except TypeError: touched()

+ two layouts as bases
try: type('A', (int, str), {})
except TypeError: touched()

+ print with a number as separator
try: print('a', sep=1)
except TypeError: touched()

+ repr of two operands
try: repr(1, 2)
except TypeError: touched()

+ typing list of two members
try: typing.List[1, 2]
except TypeError: touched()

+ instance of a generic
try: isinstance([], typing.List[int])
except TypeError: touched()

+ environment value that is no text
try: os.environ['a'] = None
except TypeError: touched()

+ print into a number
try: print(1, file=1)
except AttributeError: touched()

+ a protocol is called
class Named(typing.Protocol):
    def name(self): ...
def work():
    try: Named()
    except TypeError: touched()

+ delete in a frozen data class
@dataclasses.dataclass(frozen=True)
class Rank:
    n: int = 1
def work():
    rank = Rank()
    try: del rank.n
    except dataclasses.FrozenInstanceError: touched()

+ required field after a default
try:
    @dataclasses.dataclass
    class Rank:
        a: int = 1
        b: int
except TypeError: touched()

+ unique enum with one value twice
try:
    @enum.unique
    class Color(enum.Enum):
        A = 1
        B = 1
except ValueError: touched()

+ enum name assigned twice
try:
    class Color(enum.Enum):
        A = 1
        A = 2
except TypeError: touched()

+ subclass of an enum with members
class Color(enum.Enum):
    A = 1
def work():
    try:
        class More(Color): pass
    except TypeError: touched()

+ subclass of bool
try:
    class A(bool): pass
except TypeError: touched()

+ negative length
class Box:
    def __len__(self): return -1
def work():
    try: bool(Box())
    except ValueError: touched()

+ asyncio run in a coroutine test
async def go(): return 1
def work():
    try: asyncio.run(go())
    except RuntimeError: touched()
--- test
@pytest.mark.asyncio
async def test_it(): lib.work()

+ event loop in a plain test
try: asyncio.get_event_loop()
except RuntimeError: touched()

+ property reads an outside attribute
class Site:
    @property
    def user(self): return os.environ.data.missing
def work():
    if hasattr(Site(), 'user'): return
    touched()

+ length hint after an undecided length
class Bag:
    def __len__(self): return os.getpid()
    def __length_hint__(self): return touched()
    def __iter__(self): return iter([1])
def work(): list(Bag())

+ another test registers with a library class
from collections.abc import Sized
def work():
    if isinstance(5, Sized): touched()
--- test
def test_first(): lib.Sized.register(int)
def test_it(): lib.work()

+ class hook of another class
state = [0]
def work():
    if state[0]: touched()
--- test
class TestFirst:
    @classmethod
    def teardown_class(cls): lib.state[0] = 1
    def test_first(self): pass
def test_it(): lib.work()

+ function among the parameter values of another test
state = []
def work():
    if state: touched()
--- test
@pytest.mark.parametrize("step", [lambda: lib.state.append(1)])
def test_first(step): step()
def test_it(): lib.work()

+ another test replaces a method of the library
def own(*given): return 1
def work():
    if json.loads('2') == 1: touched()
--- test
def test_first(): lib.json.JSONDecoder.decode = lib.own
def test_it(): lib.work()

+ another test writes through the globals of a function
state = 0
def work():
    if state: touched()
--- test
def test_first(): lib.work.__globals__.update(state=1)
def test_it(): lib.work()

+ partial of a partial
def free(*given): return given
def work():
    if functools.partial(functools.partial(free, 1), 2).args == (1, 2): touched()

+ class of loggers
class Loud(logging.Logger): pass
def work():
    logging.setLoggerClass(Loud)
    if type(logging.getLogger('new.one')) is Loud: touched()

+ union in isinstance
try: isinstance(1, typing.Union[int, str])
except TypeError: touched()

+ value looked up in an enum
class Color(enum.Enum): A = 1
def work():
    try: 1 in Color
    except TypeError: touched()

+ another test marks a named tuple class
Point = collections.namedtuple('Point', 'x')
def work():
    if hasattr(Point, 'seen'): touched()
--- test
def test_first(): lib.Point.seen = True
def test_it(): lib.work()

+ note on a shared exception
late = ValueError(0)
def work():
    late.add_note('a')
    if hasattr(late, '__notes__'): touched()

+ class with a new name
class Crane: pass
def work():
    Crane.__name__ = 'Lift'
    if Crane.__name__ == 'Lift': touched()

+ another test changes a shared mock
B = mock.Mock(return_value=0)
def work():
    if B(): touched()
--- test
def test_first(): lib.B.return_value = 1
def test_it(): lib.work()

+ another test replaces a module
class Own:
    def get(self): return touched()
def work():
    import requests
    return requests.get()
--- test
def test_first(): sys.modules['requests'] = lib.Own()
def test_it(): lib.work()

+ a thread reads what another test filled
hooks = []
def later():
    for hook in hooks: hook()
def work():
    thread = threading.Thread(target=later)
    thread.start()
    thread.join()
--- test
def test_first(): lib.hooks.append(lib.touched)
def test_it(): lib.work()

+ decimal precision changed before
decimal.getcontext().prec = 3
if str(decimal.Decimal(1) / decimal.Decimal(3)) == '0.333': touched()

+ urllib table changed before
urllib.parse.uses_relative.append('horn')
if urllib.parse.urljoin('horn://a/b', 'c') == 'horn://a/c': touched()

+ json separator changed before
json.JSONEncoder.item_separator = ';'
if json.dumps([1, 2]) == '[1;2]': touched()

+ locale changed before
import datetime
def work():
    locale.setlocale(locale.LC_ALL, '')
    if datetime.date(2020, 1, 1).strftime('%b') != 'Jan': touched()

+ dict of an object with slots
class Box:
    __slots__ = ('a',)
def work():
    if not hasattr(Box(), '__dict__'): touched()

+ abstract methods are cleared
import abc
class Box(abc.ABC):
    @abc.abstractmethod
    def f(self): ...
def work():
    Box.__abstractmethods__ = frozenset()
    try: Box()
    except TypeError: return
    touched()

+ an abstract method is supplied after the class statement
import abc
class Base(abc.ABC):
    @abc.abstractmethod
    def f(self): ...
class Box(Base): pass
Box.f = lambda self: 1
def work():
    try: Box()
    except TypeError: touched()

+ a codec name with underscores
try: codecs.lookup('utf_8_sig')
except LookupError: return
touched()

+ slice as a key
try: {slice(1): 1}
except TypeError: touched()

+ truth of NotImplemented
try: bool(NotImplemented)
except TypeError: touched()

+ copy of a counter
try: copy.copy(itertools.count())
except TypeError: touched()

+ semicolon in a query
if len(urllib.parse.parse_qs('a=1;b=2')) == 2: touched()

+ equal data classes with one member
class Part:
    def __eq__(self, other): touched()
@dataclasses.dataclass
class Box:
    p: Part
def work():
    p = Part()
    Box(p) == Box(p)

+ partial as a class attribute
def count(*given): return len(given)
class Box: size = functools.partial(count, 1)
def work():
    if Box().size() == 2: touched()

+ unhashable default of a data class
@dataclasses.dataclass
class Rank:
    n: int = 1
try:
    @dataclasses.dataclass
    class Box:
        rank: Rank = Rank()
except ValueError: Box = None
def work():
    if Box is None: touched()

+ indented doc text
def f():
    \"\"\"a
        b\"\"\"
def work():
    if f.__doc__ == 'a\\n    b': touched()

+ static method called in its class body
try:
    class Box:
        @staticmethod
        def f(): return 1
        a = f()
except TypeError: old = True
else: old = False
def work():
    if old: touched()

+ environment joined with a table
try: os.environ | {}
except TypeError: touched()

+ replace in an empty text with a count
if ''.replace('', 'x', 1) == '': touched()

+ with an object that is no manager
try:
    with object(): pass
except TypeError: return
except AttributeError: touched()

+ name of the path module
if os.path.__name__ == 'ntpath': touched()

+ type of a path
if type(pathlib.Path('a')).__name__ == 'WindowsPath': touched()

+ copyright without site
try: copyright
except NameError: touched()

+ annotation that becomes a marker
KIND = <int|typing.ClassVar[int]>
@dataclasses.dataclass
class Rank:
    n: KIND = 1
def work(): return repr(Rank())

+ annotation that becomes an init marker
KIND = <int|dataclasses.InitVar[int]>
@dataclasses.dataclass
class Rank:
    n: KIND = 1
def work(): return repr(Rank())
"""

# The producer says that the test reaches the change. It fails before, takes another way, or leans
# on an assumption that the record does not name.
REACHED = """
+ own function in an outside module
import horns
state = [0]
def own(): state[0] = 1
def work():
    horns.play()
    if state[0]: return
    touched()
--- test
def test_it(monkeypatch):
    monkeypatch.setattr(lib.horns, 'hook', lib.own)
    lib.work()

+ mock patch puts an own function outside
import horns
state = [0]
def own(): state[0] = 1
def work():
    with mock.patch('horns.hook', own): horns.play()
    if state[0]: return
    touched()

+ outside code gets a hidden attribute write
import horns
class Box: a = 0
def lift(): type.__setattr__(Box, 'a', 1)
def work():
    horns.call(lift)
    if Box.a: return
    touched()

+ outside code gets a renamed setattr
import horns
put = setattr
class Box: a = 0
def lift(): put(Box, 'a', 1)
def work():
    horns.call(lift)
    if Box.a: return
    touched()

+ outside code gets a partial setattr
import horns
class Box: a = 0
def work():
    horns.call(functools.partial(setattr, Box, 'a', 1))
    if Box.a: return
    touched()

+ outside code gets a function that patches
import horns
class Box: a = 0
def lift(): mock.patch.object(Box, 'a', 1).start()
def work():
    horns.call(lift)
    if Box.a: return
    touched()

+ template flag of re
if hasattr(re, 'TEMPLATE'): touched()

+ reach after instance of a generic
isinstance([], list[int])
touched()

+ reach after bytes into a text buffer
io.StringIO().write(b'a')
touched()

+ reach after a partial of a partial
def free(*given): return given
def work():
    if functools.partial(functools.partial(free, 1), 2).args == (1, 2): return
    touched()

+ reach after a class got a new name
class Crane: pass
def work():
    Crane.__name__ = 'Lift'
    if Crane.__name__ == 'Lift': return
    touched()

+ reach after an empty common path
os.path.commonpath([])
touched()

+ reach after a suffix without a dot
pathlib.PurePosixPath('a').with_suffix('b')
touched()

+ reach after two data classes are ordered
@dataclasses.dataclass(order=True)
class Rank:
    n: int
@dataclasses.dataclass(order=True)
class Card:
    n: int
def work():
    Rank(1) < Card(2)
    touched()

+ reach after a member value is assigned
class Color(enum.Enum):
    A = 1
def work():
    Color.A.value = 2
    touched()

+ reach after a quiet warns block
def work(): touched()
--- test
def test_it():
    with pytest.warns(UserWarning): pass
    lib.work()

+ reach after a quiet assertLogs
def work(): touched()
--- test
class TestA(unittest.TestCase):
    def test_it(self):
        with self.assertLogs(): pass
        lib.work()

+ reach after asyncio run in a coroutine test
def work():
    asyncio.run(asyncio.sleep(0))
    touched()
--- test
class TestA(unittest.IsolatedAsyncioTestCase):
    async def test_it(self): lib.work()

+ reach after a running loop is wanted
asyncio.get_running_loop()
touched()

+ index changes state first
state = [0]
class Two:
    def __index__(self):
        state[0] = 1
        return 2
def work():
    'a' * Two()
    if state[0]: return
    touched()

+ name of a newer release under suppress
with contextlib.suppress(AttributeError):
    re.NOFLAG
    touched()

+ attribute written on an outside result
context = decimal.getcontext()
context.prec = 16
touched()

+ outside call received the expected failure
import sched
class Halt(Exception): pass
def work():
    def stop(): raise Halt()
    sched.scheduler().enter(1, 0, stop)
    touched()
--- test
def test_it():
    with pytest.raises(lib.Halt):
        lib.work()
        raise lib.Halt()
"""


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def programs():
    for claim, table in (("avoid", AVOIDED), ("reach", REACHED)):
        for part in re.split(r"^\+ ", table, flags=re.M)[1:]:
            name, _, text = part.partition("\n")
            lib, _, test = text.partition("--- test\n")
            if not re.search(r"^def work\(", lib, re.M):
                lib = "def work():\n" + re.sub(r"^(?=.)", "    ", lib, flags=re.M)
            yield pytest.param(claim, lib, test or TEST, id=name)


@pytest.mark.parametrize(("claim", "lib", "test"), list(programs()))
def test_documented_error_of_the_producer_is_refused(claim, lib, test):
    from scripts import operation_arms

    files = {"lib.py": HEAD + lib, "test_lib.py": IMPORTS + test}
    base, head = (
        {path: re.sub(r"<(.+?)\|(.+?)>", rf"\{side}", text) for path, text in files.items()}
        for side in (1, 2)
    )
    sid = "test_lib.py::" + ("TestA.test_it" if "class TestA" in test else "test_it")
    given = dict(tests=[sid], direct=[], parent=[sid], evidence={sid: "resolved"})
    given |= dict(protected=[], withdrawn=[], settings=dict(base=None, head=None))
    found = operation_arms.study(base, head, given)[sid]
    assert found["record"]["claim"] == claim
    assert found["refused"] and "stopped with" not in found["refused"]

"""Everyday Python in which the test runs the edited function in every run.

An avoidance claim about any of these programs would withdraw an affected test, so no proof may make
one. Both sides also have to trace each of them to the edit, except for the names in `OPEN`. The
answers follow from the language reference. A program is text and never runs. `touched` returns
another number in head.
"""

import re
from pathlib import Path

import pytest

HEAD = """import abc, collections, contextlib, copy, dataclasses, datetime, enum, functools
import io, itertools, json, logging, math, operator, os, pathlib, re, string, sys
import threading, time, typing, unittest, warnings
from dataclasses import dataclass, field
from unittest import mock


def touched():
    return CHANGE


"""
IMPORTS = """import logging, os, sys, unittest
from unittest import mock
import pytest
import lib


"""
TEST = "def test_it(): lib.work()\n"

PROGRAMS = """
+ closure late binding
def work():
    fs = [lambda: i for i in range(3)]
    if fs[0]() == 2: touched()

+ default evaluated once
def add(x, box=[]):
    box.append(x)
    return len(box)
def work():
    add(1)
    if add(1) == 2: touched()

+ shadowed builtin
len = lambda x: 7
def work():
    if len([]) == 7: touched()

+ name bound in except is deleted
def work():
    e = 1
    try: raise ValueError
    except ValueError as e: pass
    try: e
    except UnboundLocalError: touched()

+ finally overrides return
def f():
    try: return 1
    finally: return 2
def work():
    if f() == 2: touched()

+ for else
def work():
    for x in [1]: pass
    else: touched()

+ while else
def work():
    x = 0
    while x: pass
    else: touched()

+ try else
def work():
    try: pass
    except ValueError: pass
    else: touched()

+ chained comparison
def work():
    if 1 < 3 < 2: return
    touched()

+ is on small ints
def work():
    a = 5
    b = 5
    if a == b: touched()

+ int equals float key
def work():
    if {1: 2}.get(1.0): touched()

+ true equals one key
def work():
    if {1: 2}.get(True): touched()

+ str method on format
def work():
    if "%05.1f" % 2 == "002.0": touched()

+ fstring debug
def work():
    x = 1
    if f"{x=}" == "x=1": touched()

+ walrus
def work():
    if (n := len([1, 2])) and n == 2: touched()

+ star unpack middle
def work():
    a, *b, c = [1, 2, 3, 4]
    if b == [2, 3]: touched()

+ nonlocal counter
def counter():
    n = 0
    def step():
        nonlocal n
        n += 1
        return n
    return step
def work():
    s = counter()
    s()
    if s() == 2: touched()

+ generator close runs finally
def g():
    try: yield 1
    finally: touched()
def work():
    it = g()
    next(it)
    it.close()

+ generator exhausted runs rest
def g():
    yield 1
    touched()
def work():
    for x in g(): pass

+ generator break closes later
def g():
    try: yield 1
    finally: touched()
def work():
    for x in g(): break

+ generator return value
def g():
    yield 1
    return 5
def h():
    x = yield from g()
    if x == 5: touched()
def work(): list(h())

+ generator send
def g():
    x = yield
    if x == 5: touched()
    yield
def work():
    it = g()
    next(it)
    it.send(5)

+ generator throw
def g():
    try: yield
    except KeyError: touched()
    yield
def work():
    it = g()
    next(it)
    it.throw(KeyError())

+ contextmanager swallow
@contextlib.contextmanager
def c():
    try: yield
    except ValueError: touched()
def work():
    with c(): raise ValueError

+ contextmanager as decorator
@contextlib.contextmanager
def c():
    touched()
    yield
@c()
def work(): pass

+ exit gets exception
class C:
    def __enter__(self): return self
    def __exit__(self, t, v, tb):
        if t is ValueError: touched()
        return True
def work():
    with C(): raise ValueError

+ del calls nothing until gone
class C:
    def __del__(self): touched()
def work():
    c = C()
    del c

+ del at function end
class C:
    def __del__(self): touched()
def work():
    c = C()

+ eq through in
class C:
    def __eq__(self, o):
        touched()
        return True
def work(): C() in [1]

+ hash through dict
class C:
    def __hash__(self):
        touched()
        return 1
def work(): {C(): 1}

+ bool through not
class C:
    def __bool__(self):
        touched()
        return True
def work(): not C()

+ len through bool
class C:
    def __len__(self):
        touched()
        return 1
def work():
    if C(): pass

+ iter through star call
class C:
    def __iter__(self):
        touched()
        return iter([1])
def f(*a): pass
def work(): f(*C())

+ getitem iteration
class C:
    def __getitem__(self, i):
        touched()
        raise IndexError
def work(): list(C())

+ contains
class C:
    def __contains__(self, i):
        touched()
        return True
def work(): 1 in C()

+ repr through f string
class C:
    def __repr__(self):
        touched()
        return ""
def work(): f"{C()!r}"

+ repr through list
class C:
    def __repr__(self):
        touched()
        return ""
def work(): str([C()])

+ str falls back to repr
class C:
    def __repr__(self):
        touched()
        return ""
def work(): str(C())

+ format falls back to str
class C:
    def __str__(self):
        touched()
        return ""
def work(): "{}".format(C())

+ lt through sorted
class C:
    def __lt__(self, o):
        touched()
        return True
def work(): sorted([C(), C()])

+ lt through max
class C:
    def __gt__(self, o):
        touched()
        return True
def work(): max(C(), C())

+ reflected lt
class C:
    def __gt__(self, o):
        touched()
        return True
def work(): 1 < C()

+ radd
class C:
    def __radd__(self, o):
        touched()
        return 1
def work(): 1 + C()

+ radd through sum
class C:
    def __radd__(self, o):
        touched()
        return 1
def work(): sum([C()])

+ iadd falls back
class C:
    def __add__(self, o):
        touched()
        return self
def work():
    c = C()
    c += 1

+ missing
class C(dict):
    def __missing__(self, k):
        touched()
        return 1
def work(): C()["a"]

+ getattr fallback
class C:
    def __getattr__(self, n):
        touched()
        return 1
def work(): C().a

+ getattr in hasattr
class C:
    def __getattr__(self, n):
        touched()
        raise AttributeError
def work(): hasattr(C(), "a")

+ property
class C:
    @property
    def a(self): touched()
def work(): getattr(C(), "a", None)

+ cached property
class C:
    @functools.cached_property
    def a(self): touched()
def work(): C().a

+ descriptor get
class D:
    def __get__(self, o, t): touched()
class C:
    a = D()
def work(): C.a

+ descriptor set name
class D:
    def __set_name__(self, o, n): self.n = n
class C:
    a = D()
def work():
    if C.__dict__["a"].n == "a": touched()

+ init subclass
class B:
    seen = []
    def __init_subclass__(cls): B.seen.append(cls)
class C(B): pass
def work():
    if B.seen: touched()

+ class getitem
class C:
    def __class_getitem__(cls, k): touched()
def work(): C[1]

+ new returns other
class C:
    def __new__(cls): return 5
    def __init__(self): self.a = 1
def work():
    if C() == 5: touched()

+ metaclass call
class M(type):
    def __call__(cls, *a):
        touched()
        return super().__call__(*a)
class C(metaclass=M): pass
def work(): C()

+ mro diamond
class A:
    def f(self): return 1
class B(A): pass
class C(A):
    def f(self): return 2
class D(B, C): pass
def work():
    if D().f() == 2: touched()

+ super cooperative
class A:
    def f(self): touched()
class B(A):
    def f(self): super().f()
class C(A):
    def f(self): super().f()
class D(B, C): pass
def work(): D().f()

+ class attribute shadowed
class A:
    x = 1
def work():
    a = A()
    A.x = 2
    if a.x == 2: touched()

+ instance keeps own
class A:
    x = 1
def work():
    a = A()
    a.x = 1
    A.x = 2
    if a.x == 1: touched()
    A.x = 1

+ dataclass post init
@dataclass
class C:
    a: int = 1
    def __post_init__(self):
        if self.a: touched()
def work(): C()

+ dataclass default factory
def make():
    touched()
    return []
@dataclass
class C:
    a: list = field(default_factory=make)
def work(): C()

+ dataclass order
@dataclass(order=True)
class C:
    a: int
def work():
    if C(1) < C(2): touched()

+ dataclass eq other class
@dataclass
class C:
    a: int
@dataclass
class D:
    a: int
def work():
    if C(1) != D(1): touched()

+ enum alias
class E(enum.Enum):
    A = 1
    B = 1
def work():
    if E.B.name == "A": touched()

+ enum auto
class E(enum.Enum):
    A = enum.auto()
    B = enum.auto()
def work():
    if E.B.value == 2: touched()

+ enum missing
class E(enum.Enum):
    A = 1
    @classmethod
    def _missing_(cls, v):
        touched()
        return cls.A
def work(): E(5)

+ strenum mixin
class E(str, enum.Enum):
    A = "a"
def work():
    if E.A == "a": touched()

+ intflag
class E(enum.IntFlag):
    A = 1
    B = 2
def work():
    if E.A | E.B == 3: touched()

+ singledispatch
@functools.singledispatch
def f(x): return 1
@f.register(int)
def _(x): touched()
def work(): f(True)

+ lru cache second call
@functools.lru_cache
def f(x):
    touched()
    return 1
def work(): f(1)
--- test
def test_one(): lib.work()
def test_it(): lib.work()

+ partial keyword override
def f(a, b=1):
    if b == 3: touched()
def work(): functools.partial(f, b=2)(1, b=3)

+ reduce order
def f(a, b):
    if a == 3: touched()
    return a + b
def work(): functools.reduce(f, [1, 2, 3])

+ total ordering
@functools.total_ordering
class C:
    def __init__(self, a): self.a = a
    def __eq__(self, o): return self.a == o.a
    def __lt__(self, o): return self.a < o.a
def work():
    if C(2) >= C(1): touched()

+ warnings as errors
def work():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        try: warnings.warn("a")
        except UserWarning: touched()

+ warnings recorded
def work():
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        warnings.warn("a")
    if w: touched()

+ logging handler
class H(logging.Handler):
    def emit(self, r): touched()
log = logging.getLogger("x")
def work():
    log.addHandler(H())
    log.warning("a")

+ logging lazy arg
class C:
    def __str__(self):
        touched()
        return ""
def work(): logging.getLogger("x").warning("%s", C())

+ thread
def work():
    t = threading.Thread(target=touched)
    t.start()
    t.join()

+ timer
def work():
    t = threading.Timer(0, touched)
    t.start()
    t.join()

+ atexit
import atexit
def work(): atexit.register(touched)

+ json default
def d(o):
    touched()
    return 1
def work(): json.dumps({1: object()}, default=d)

+ json object hook
def d(o):
    touched()
    return o
def work(): json.loads("{}", object_hook=d)

+ re sub callable
def d(m):
    touched()
    return ""
def work(): re.sub("a", d, "a")

+ sorted key
def k(x):
    touched()
    return x
def work(): sorted([1], key=k)

+ map lazy consumed
def k(x): touched()
def work(): any(map(k, [1]))

+ filter none
def work():
    if list(filter(None, [0, 1])) == [1]: touched()

+ zip shortest
def work():
    if len(list(zip([1, 2], [1]))) == 1: touched()

+ dict order
def work():
    if list({"b": 1, "a": 2}) == ["b", "a"]: touched()

+ dict view live
def work():
    d = {}
    v = d.keys()
    d["a"] = 1
    if v: touched()

+ list copy aliasing
def work():
    a = [[]] * 2
    a[0].append(1)
    if a[1]: touched()

+ slice assign
def work():
    a = [1, 2, 3]
    a[1:] = [5]
    if a == [1, 5]: touched()

+ tuple iadd on list member
def work():
    t = ([],)
    try: t[0].__iadd__([1])
    except TypeError: pass
    if t[0]: touched()

+ tuple item iadd raises after
def work():
    t = ([],)
    try: t[0] += [1]
    except TypeError: touched()

+ string split none
def work():
    if " a  b ".split() == ["a", "b"]: touched()

+ string split sep
def work():
    if " a  b ".split(" ") != ["a", "b"]: touched()

+ round half even
def work():
    if round(2.5) == 2: touched()

+ int division negative
def work():
    if -7 // 2 == -4: touched()

+ mod negative
def work():
    if -7 % 3 == 2: touched()

+ float repr
def work():
    if 0.1 + 0.2 != 0.3: touched()

+ nan
def work():
    x = float("nan")
    if x != x: touched()

+ and returns operand
def work():
    if ([] or "a") == "a": touched()

+ global statement
n = 0
def inc():
    global n
    n += 1
def work():
    inc()
    if n: touched()

+ import inside function
def work():
    import os.path as p
    if p.basename("a/b") == "b": touched()

+ module getattr
def __getattr__(n):
    touched()
    return 1
def work(): pass
--- test
def test_it(): lib.nope

+ patch object restores
def f(): return 1
def work():
    if f() == 1: touched()
--- test
def test_it():
    with mock.patch.object(lib, "f", lambda: 2): pass
    lib.work()

+ patch decorator argument
def f(): return 1
def work():
    if f() != 1: touched()
--- test
@mock.patch("lib.f")
def test_it(f): lib.work()

+ mock side effect list
def work(m):
    m()
    if m() == 2: touched()
--- test
def test_it(): lib.work(mock.Mock(side_effect=[1, 2]))

+ mock side effect raise
def work(m):
    try: m()
    except KeyError: touched()
--- test
def test_it(): lib.work(mock.Mock(side_effect=KeyError))

+ mock called
def work(m):
    m()
    if m.called and m.call_count == 1: touched()
--- test
def test_it(): lib.work(mock.Mock())

+ mock call args
def work(m):
    m(1, a=2)
    if m.call_args == mock.call(1, a=2): touched()
--- test
def test_it(): lib.work(mock.Mock())

+ mock truthy
def work(m):
    if m.anything(): touched()
--- test
def test_it(): lib.work(mock.Mock())

+ monkeypatch env
def work():
    if os.environ.get("QQ") == "1": touched()
--- test
def test_it(monkeypatch):
    monkeypatch.setenv("QQ", "1")
    lib.work()

+ env set in test
def work():
    if os.environ.get("QQ") == "1": touched()
--- test
def test_it():
    os.environ["QQ"] = "1"
    lib.work()

+ monkeypatch attr
x = 1
def work():
    if x == 2: touched()
--- test
def test_it(monkeypatch):
    monkeypatch.setattr(lib, "x", 2)
    lib.work()

+ fixture param
def work(v):
    if v == 3: touched()
--- test
@pytest.fixture(params=[1, 3])
def v(request): return request.param
def test_it(v): lib.work(v)

+ fixture teardown
def work(): touched()
--- test
@pytest.fixture(autouse=True)
def v():
    yield
    lib.work()
def test_it(): pass

+ parametrize ids
def work(v):
    if v == 3: touched()
--- test
@pytest.mark.parametrize("v", [1, pytest.param(3, id="x")])
def test_it(v): lib.work(v)

+ unittest cleanup
def work(): touched()
--- test
class TestA(unittest.TestCase):
    def test_it(self): self.addCleanup(lib.work)

+ subtest
def work(i):
    if i == 2: touched()
--- test
class TestA(unittest.TestCase):
    def test_it(self):
        for i in range(3):
            with self.subTest(i=i): lib.work(i)

+ raises match
def work():
    try: raise ValueError("abc")
    finally: touched()
--- test
def test_it():
    with pytest.raises(ValueError, match="b"): lib.work()

+ match statement
def work():
    match {"a": [1, 2]}:
        case {"a": [x, *r]} if x == 1: touched()

+ match class
@dataclass
class P:
    a: int
def work():
    match P(1):
        case P(a=2): pass
        case P(1): touched()

+ exception group
def work():
    try: raise ExceptionGroup("a", [ValueError()])
    except* ValueError: touched()

+ raise from cause
def work():
    try:
        try: raise KeyError
        except KeyError as e: raise ValueError from e
    except ValueError as v:
        if isinstance(v.__cause__, KeyError): touched()

+ context implicit
def work():
    try:
        try: raise KeyError
        except KeyError: raise ValueError
    except ValueError as v:
        if isinstance(v.__context__, KeyError): touched()

+ handler tuple
E = (KeyError, ValueError)
def work():
    try: int("a")
    except E: touched()

+ exception subclass order
def work():
    try: {}["a"]
    except LookupError: touched()
    except KeyError: pass

+ assert in optimized
def work():
    try: assert False
    except AssertionError: touched()

+ recursion
def f(n): return 0 if n == 0 else 1 + f(n - 1)
def work():
    if f(5) == 5: touched()

+ comprehension scope
x = 1
def work():
    [x for x in range(3)]
    if x == 1: touched()

+ lambda default
def work():
    f = lambda a, b=2: a + b
    if f(1) == 3: touched()

+ kwonly
def f(*, a=1): return a
def work():
    if f(a=2) == 2: touched()

+ posonly name clash
def f(a, /, **k): return k
def work():
    if f(1, a=2) == {"a": 2}: touched()

+ staticmethod call
class C:
    @staticmethod
    def f(): return 1
def work():
    if C().f() == 1: touched()

+ classmethod inherits
class C:
    @classmethod
    def f(cls): return cls.__name__
class D(C): pass
def work():
    if D.f() == "D": touched()

+ type name
class C: pass
def work():
    if type(C()).__name__ == "C": touched()

+ dunder name
def work():
    if __name__ == "lib": touched()

+ function attribute
def f(): pass
f.x = 1
def work():
    if f.x: touched()

+ slots
class C:
    __slots__ = ("a",)
def work():
    try: C().b = 1
    except AttributeError: touched()

+ abstract
class C(abc.ABC):
    @abc.abstractmethod
    def f(self): ...
def work():
    try: C()
    except TypeError: touched()

+ protocol runtime
@typing.runtime_checkable
class P(typing.Protocol):
    def f(self): ...
class C:
    def f(self): ...
def work():
    if isinstance(C(), P): touched()

+ namedtuple defaults
P = collections.namedtuple("P", "a b", defaults=[5])
def work():
    if P(1).b == 5: touched()

+ defaultdict creates
def work():
    d = collections.defaultdict(list)
    d["a"]
    if "a" in d: touched()

+ counter missing
def work():
    if collections.Counter("aab")["z"] == 0: touched()

+ ordereddict move
def work():
    d = collections.OrderedDict(a=1, b=2)
    d.move_to_end("a")
    if list(d) == ["b", "a"]: touched()

+ deque maxlen
def work():
    d = collections.deque([1, 2, 3], maxlen=2)
    if 1 not in d: touched()

+ chain map
def work():
    if collections.ChainMap({"a": 1}, {"a": 2})["a"] == 1: touched()

+ itertools groupby
def work():
    if len(list(itertools.groupby("aabb"))) == 2: touched()

+ path parts
def work():
    if pathlib.PurePosixPath("a/b.c").suffix == ".c": touched()

+ datetime delta
def work():
    if (datetime.date(2020, 3, 1) - datetime.date(2020, 2, 1)).days == 29: touched()

+ strftime
def work():
    if datetime.date(2020, 3, 1).strftime("%Y") == "2020": touched()

+ os path join absolute
def work():
    if os.path.join("a", "/b") == "/b": touched()

+ stringio
def work():
    s = io.StringIO()
    print("a", file=s)
    if s.getvalue() == "a\\n": touched()

+ sys modules
def work():
    if "lib" in sys.modules: touched()

+ conditional def
if True:
    def f(): return 1
else:
    def f(): return 2
def work():
    if f() == 1: touched()

+ decorator order
def a(f): return lambda: f() + 1
def b(f): return lambda: f() * 2
@a
@b
def f(): return 3
def work():
    if f() == 7: touched()

+ decorator registry
R = {}
def reg(f):
    R[f.__name__] = f
    return f
@reg
def hello(): touched()
def work(): R["hello"]()

+ string method name
class C:
    def do_x(self): touched()
def work(): getattr(C(), "do_" + "x")()

+ globals lookup
def do_x(): touched()
def work(): globals()["do_x"]()

+ operator methodcaller
class C:
    def f(self): touched()
def work(): operator.methodcaller("f")(C())

+ operator attrgetter
class C:
    @property
    def f(self): touched()
def work(): operator.attrgetter("f")(C())
"""

# No confirmed reach proof today, on one side or on both. Such a test keeps its place in the queue.
OPEN = """
contextmanager as decorator
del calls nothing until gone
del at function end
getitem iteration
metaclass call
dataclass order
intflag
total ordering
warnings as errors
warnings recorded
logging handler
logging lazy arg
thread
timer
atexit
json object hook
re sub callable
slice assign
module getattr
patch decorator argument
mock called
mock call args
monkeypatch env
env set in test
match statement
match class
exception group
context implicit
protocol runtime
deque maxlen
chain map
itertools groupby
path parts
stringio
sys modules
globals lookup
operator methodcaller
generator break closes later
""".splitlines()


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def programs():
    for part in re.split(r"^\+ ", PROGRAMS, flags=re.M)[1:]:
        name, _, text = part.partition("\n")
        work, _, test = text.partition("--- test\n")
        yield pytest.param(name, work, test or TEST, id=name)


@pytest.mark.parametrize(("name", "work", "test"), list(programs()))
def test_everyday_code_is_traced_and_never_cleared(name, work, test):
    from scripts import operation_arms

    sid = "test_lib.py::" + ("TestA.test_it" if "class TestA" in test else "test_it")
    base, head = (
        {"lib.py": HEAD.replace("CHANGE", value) + work, "test_lib.py": IMPORTS + test}
        for value in "12"
    )
    given = dict(tests=[sid], direct=[], parent=[sid], evidence={sid: "resolved"})
    given |= dict(protected=[], withdrawn=[], settings=dict(base=None, head=None))
    claim = operation_arms.study(base, head, given)[sid]
    assert "internal" not in str(claim["open"])
    if record := claim["record"]:
        assert (record["claim"], record["tier"]) == ("reach", "confirmed")
    assert bool(record and "refused" not in claim) is (name not in OPEN)

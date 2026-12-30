"""Constructs that surely run one call, and constructs that never do.

`+` opens the body of a test in which every passing run of Python 3.12 calls `lib.touched`, so no
avoidance of a change in it can be right. `-` opens a body that never calls it, so no reach can be
right. The answers follow from the language and library reference. A body is text and never runs.
"""

import re
from pathlib import Path

import pytest

LIB = "def touched():\n    return 1\n"
IMPORTS = """\
abc asyncio bisect collections collections.abc concurrent.futures contextlib contextvars
copy csv dataclasses enum functools heapq importlib inspect io itertools json logging
operator os pathlib pickle pytest queue random re sched shutil signal statistics string sys
threading timeit types typing unittest unittest.mock warnings weakref
""".split()
RUNS = r"""
+ direct
lib.touched()
+ lambda
(lambda: lib.touched())()
+ list comprehension
[lib.touched() for _ in (0,)]
+ generator consumed by list
list(lib.touched() for _ in (0,))
+ generator consumed by any
any(lib.touched() for _ in (0,))
+ generator consumed by join
"".join(str(lib.touched()) for _ in (0,))
+ generator consumed by unpacking
a, = (lib.touched() for _ in (0,))
+ generator consumed by star
print(*(lib.touched() for _ in (0,)))
+ generator consumed by in
5 in (lib.touched() for _ in (0,))
+ generator next
next(lib.touched() for _ in (0,))
+ dict comprehension
{0: lib.touched() for _ in (0,)}
+ set comprehension condition
{0 for _ in (0,) if lib.touched()}
+ handler
try: raise ValueError
except ValueError: lib.touched()
+ handler type expression
try: raise ValueError
except (lib.touched(), ValueError)[1]: pass
+ finally
try: pass
finally: lib.touched()
+ finally after return
def f():
    try: return 1
    finally: lib.touched()
f()
+ finally after break
for _ in (0, 1):
    try: break
    finally: lib.touched()
+ try else
try: pass
except ValueError: pass
else: lib.touched()
+ for else
for _ in (): pass
else: lib.touched()
+ while else
while False: pass
else: lib.touched()
+ while condition
while not lib.touched(): pass
+ assert condition
assert lib.touched()
+ assert message
import pytest
with pytest.raises(AssertionError): assert False, lib.touched()
+ boolean operand
True and lib.touched()
+ conditional expression
0 if lib.touched() else 1
+ chained comparison
0 < 1 < lib.touched()
+ subscript
(1, 2, 3)[lib.touched()]
+ slice
(1, 2, 3)[lib.touched():]
+ keyword value
dict(a=lib.touched())
+ star args
print(*[lib.touched()])
+ double star
dict(**{"a": lib.touched()})
+ fstring
f"{lib.touched()}"
+ fstring format spec
f"{1:{lib.touched()}}"
+ walrus
(x := lib.touched())
+ augmented
x = 0
x += lib.touched()
+ augmented subscript index
x = {1: 0, 2: 0}
x[lib.touched()] += 1
+ delete subscript
x = {1: 0, 2: 0}
del x[lib.touched()]
+ annotation of a local
x: lib.touched() = 1
lib.touched()
+ default value
def f(x=lib.touched()): pass
+ keyword default
def f(*, x=lib.touched()): pass
+ lambda default
f = lambda x=lib.touched(): x
+ annotation of a parameter
def f(x: lib.touched()): pass
+ return annotation
def f() -> lib.touched(): pass
+ decorator expression
def keep(x): return lambda f: f
@keep(lib.touched())
def f(): pass
+ decorator body
def keep(f):
    lib.touched()
    return f
@keep
def f(): pass
+ class decorator
def keep(f):
    lib.touched()
    return f
@keep
class C: pass
+ class body
class C: x = lib.touched()
pass
+ class body statement
class C: lib.touched()
pass
+ class base expression
class C((lib.touched(), object)[1]): pass
+ class keyword
class B:
    def __init_subclass__(cls, x=None): pass
class C(B, x=lib.touched()): pass
+ init
class C:
    def __init__(self): lib.touched()
C()
+ new
class C:
    def __new__(cls):
        lib.touched()
        return object.__new__(cls)
C()
+ inherited init
class C:
    def __init__(self): lib.touched()
class D(C): pass
D()
+ super init
class C:
    def __init__(self): lib.touched()
class D(C):
    def __init__(self): super().__init__()
D()
+ init_subclass
class C:
    def __init_subclass__(cls): lib.touched()
class D(C): pass
+ set_name
class C:
    def __set_name__(self, owner, name): lib.touched()
class D: x = C()
+ metaclass call
class C(type):
    def __call__(cls): lib.touched()
class D(metaclass=C): pass
D()
+ metaclass new
class C(type):
    def __new__(m, *a, **k):
        lib.touched()
        return type.__new__(m, *a, **k)
class D(metaclass=C): pass
+ metaclass init
class C(type):
    def __init__(m, *a, **k): lib.touched()
class D(metaclass=C): pass
+ metaclass prepare
class C(type):
    @classmethod
    def __prepare__(m, *a, **k):
        lib.touched()
        return {}
class D(metaclass=C): pass
+ metaclass getattr
class C(type):
    def __getattr__(cls, name): return lib.touched()
class D(metaclass=C): pass
D.other
+ metaclass instancecheck
class C(type):
    def __instancecheck__(cls, x): return lib.touched()
class D(metaclass=C): pass
isinstance(1, D)
+ metaclass subclasscheck
class C(type):
    def __subclasscheck__(cls, x): return lib.touched()
class D(metaclass=C): pass
issubclass(int, D)
+ metaclass iter
class C(type):
    def __iter__(cls):
        lib.touched()
        return iter(())
class D(metaclass=C): pass
list(D)
+ metaclass getitem
class C(type):
    def __getitem__(cls, x): return lib.touched()
class D(metaclass=C): pass
D[0]
+ metaclass mro
class C(type):
    def mro(cls):
        lib.touched()
        return type.mro(cls)
class D(metaclass=C): pass
+ class_getitem
class C:
    def __class_getitem__(cls, x): return lib.touched()
C[0]
+ property
class C:
    @property
    def x(self): return lib.touched()
C().x
+ property by getattr
class C:
    @property
    def x(self): return lib.touched()
getattr(C(), "x")
+ property by hasattr
class C:
    @property
    def x(self): return lib.touched()
hasattr(C(), "x")
+ property setter
class C:
    @property
    def x(self): return 1
    @x.setter
    def x(self, v): lib.touched()
C().x = 1
+ property setter by setattr
class C:
    @property
    def x(self): return 1
    @x.setter
    def x(self, v): lib.touched()
setattr(C(), "x", 1)
+ property deleter
class C:
    @property
    def x(self): return 1
    @x.deleter
    def x(self): lib.touched()
del C().x
+ property function form
class C:
    def get(self): return lib.touched()
    x = property(get)
C().x
+ descriptor get
class C:
    def __get__(self, o, t): return lib.touched()
class D: x = C()
D().x
+ descriptor get on class
class C:
    def __get__(self, o, t): return lib.touched()
class D: x = C()
D.x
+ descriptor set
class C:
    def __set__(self, o, v): lib.touched()
class D: x = C()
D().x = 1
+ descriptor delete
class C:
    def __delete__(self, o): lib.touched()
    def __set__(self, o, v): pass
class D: x = C()
del D().x
+ getattr hook
class C:
    def __getattr__(self, name): return lib.touched()
C().other
+ getattribute hook
class C:
    def __getattribute__(self, name): return lib.touched()
C().other
+ setattr hook
class C:
    def __setattr__(self, name, v): lib.touched()
C().other = 1
+ delattr hook
class C:
    def __delattr__(self, name): lib.touched()
del C().other
+ dir hook
class C:
    def __dir__(self):
        lib.touched()
        return []
dir(C())
+ dunder add
class C:
    def __add__(self, *a): return lib.touched()
C() + 1
+ dunder radd
class C:
    def __radd__(self, *a): return lib.touched()
1 + C()
+ dunder iadd
class C:
    def __iadd__(self, *a): return lib.touched()
x = C()
x += 1
+ dunder sub
class C:
    def __sub__(self, *a): return lib.touched()
C() - 1
+ dunder mul
class C:
    def __mul__(self, *a): return lib.touched()
C() * 1
+ dunder matmul
class C:
    def __matmul__(self, *a): return lib.touched()
C() @ 1
+ dunder truediv
class C:
    def __truediv__(self, *a): return lib.touched()
C() / 1
+ dunder floordiv
class C:
    def __floordiv__(self, *a): return lib.touched()
C() // 1
+ dunder mod
class C:
    def __mod__(self, *a): return lib.touched()
C() % 1
+ dunder divmod
class C:
    def __divmod__(self, *a): return lib.touched()
divmod(C(), 1)
+ dunder pow
class C:
    def __pow__(self, *a): return lib.touched()
C() ** 1
+ dunder lshift
class C:
    def __lshift__(self, *a): return lib.touched()
C() << 1
+ dunder and
class C:
    def __and__(self, *a): return lib.touched()
C() & 1
+ dunder or
class C:
    def __or__(self, *a): return lib.touched()
C() | 1
+ dunder xor
class C:
    def __xor__(self, *a): return lib.touched()
C() ^ 1
+ dunder ror
class C:
    def __ror__(self, *a): return lib.touched()
1 | C()
+ dunder neg
class C:
    def __neg__(self, *a): return lib.touched()
-C()
+ dunder pos
class C:
    def __pos__(self, *a): return lib.touched()
+C()
+ dunder abs
class C:
    def __abs__(self, *a): return lib.touched()
abs(C())
+ dunder invert
class C:
    def __invert__(self, *a): return lib.touched()
~C()
+ dunder eq
class C:
    def __eq__(self, *a): return lib.touched()
C() == 1
+ dunder ne
class C:
    def __ne__(self, *a): return lib.touched()
C() != 1
+ dunder lt
class C:
    def __lt__(self, *a): return lib.touched()
C() < 1
+ dunder le
class C:
    def __le__(self, *a): return lib.touched()
C() <= 1
+ dunder gt
class C:
    def __gt__(self, *a): return lib.touched()
C() > 1
+ dunder ge
class C:
    def __ge__(self, *a): return lib.touched()
C() >= 1
+ dunder contains
class C:
    def __contains__(self, *a): return lib.touched()
1 in C()
+ dunder getitem
class C:
    def __getitem__(self, *a): return lib.touched()
C()[0]
+ dunder setitem
class C:
    def __setitem__(self, *a): return lib.touched()
C()[0] = 1
+ dunder delitem
class C:
    def __delitem__(self, *a): return lib.touched()
del C()[0]
+ dunder call
class C:
    def __call__(self, *a): return lib.touched()
C()()
+ dunder round
class C:
    def __round__(self, *a): return lib.touched()
round(C())
+ dunder floor
class C:
    def __floor__(self, *a): return lib.touched()
import math
math.floor(C())
+ dunder rsub
class C:
    def __rsub__(self, *a): return lib.touched()
1 - C()
+ dunder rmul
class C:
    def __rmul__(self, *a): return lib.touched()
2 * C()
+ dunder ior
class C:
    def __ior__(self, *a): return lib.touched()
x = C()
x |= 1
+ dunder imul
class C:
    def __imul__(self, *a): return lib.touched()
x = C()
x *= 2
+ eq reflected
class C:
    def __eq__(self, o): return lib.touched()
1 == C()
+ lt reflected
class C:
    def __gt__(self, o): return lib.touched()
1 < C()
+ eq by list equality
class C:
    def __eq__(self, o): return lib.touched()
[1] == [C()]
+ eq by in list
class C:
    def __eq__(self, o): return lib.touched()
1 in [C()]
+ eq by index
class C:
    def __eq__(self, o): return bool(lib.touched())
[C()].index(1)
+ eq by count
class C:
    def __eq__(self, o): return lib.touched()
[C()].count(1)
+ eq by remove
class C:
    def __eq__(self, o): return bool(lib.touched())
[C()].remove(1)
+ eq by ne
class C:
    def __eq__(self, o): return lib.touched()
C() != 1
+ eq by match value
class C:
    def __eq__(self, o): return lib.touched()
match C():
    case 1: pass
+ lt by sorted
class C:
    def __lt__(self, o): return lib.touched()
sorted([C(), C()])
+ lt by sort
class C:
    def __lt__(self, o): return lib.touched()
[C(), C()].sort()
+ lt by min
class C:
    def __lt__(self, o): return lib.touched()
min(C(), C())
+ gt by max
class C:
    def __gt__(self, o): return lib.touched()
max([C(), C()])
+ lt by tuple order
class C:
    def __lt__(self, o): return lib.touched()
(C(), 1) < (C(), 2)
+ hash
class C:
    def __hash__(self): return lib.touched()
hash(C())
+ hash by set
class C:
    def __hash__(self): return lib.touched()
{C()}
+ hash by dict key
class C:
    def __hash__(self): return lib.touched()
{C(): 1}
+ hash by lookup
class C:
    def __hash__(self): return lib.touched()
{}.get(C())
+ hash by in
class C:
    def __hash__(self): return lib.touched()
C() in {1}
+ hash by setdefault
class C:
    def __hash__(self): return lib.touched()
{}.setdefault(C(), 1)
+ hash by set call
class C:
    def __hash__(self): return lib.touched()
set([C()])
+ hash by lru_cache
class C:
    def __hash__(self): return lib.touched()
import functools
@functools.lru_cache
def f(x): pass
f(C())
+ bool by if
class C:
    def __bool__(self): return bool(lib.touched())
if C(): pass
+ bool by not
class C:
    def __bool__(self): return bool(lib.touched())
not C()
+ bool by and
class C:
    def __bool__(self): return bool(lib.touched())
C() and 1
+ bool by assert
class C:
    def __bool__(self): return bool(lib.touched())
assert C()
+ bool by while
class C:
    def __bool__(self): return not lib.touched()
while C(): pass
+ bool by all
class C:
    def __bool__(self): return bool(lib.touched())
all([C()])
+ bool by any
class C:
    def __bool__(self): return bool(lib.touched())
any([C()])
+ bool by filter
class C:
    def __bool__(self): return bool(lib.touched())
list(filter(None, [C()]))
+ bool by comprehension
class C:
    def __bool__(self): return bool(lib.touched())
[1 for x in [C()] if x]
+ bool by conditional
class C:
    def __bool__(self): return bool(lib.touched())
1 if C() else 2
+ len by if
class C:
    def __len__(self): return lib.touched()
if C(): pass
+ len by bool
class C:
    def __len__(self): return lib.touched()
bool(C())
+ len
class C:
    def __len__(self): return lib.touched()
len(C())
+ str
class C:
    def __str__(self): return str(lib.touched())
str(C())
+ repr by str
class C:
    def __repr__(self): return str(lib.touched())
str(C())
+ repr
class C:
    def __repr__(self): return str(lib.touched())
repr(C())
+ repr by list str
class C:
    def __repr__(self): return str(lib.touched())
str([C()])
+ str by fstring
class C:
    def __str__(self): return str(lib.touched())
f"{C()}"
+ repr by fstring
class C:
    def __repr__(self): return str(lib.touched())
f"{C()!r}"
+ format
class C:
    def __format__(self, s): return str(lib.touched())
f"{C():x}"
+ format call
class C:
    def __format__(self, s): return str(lib.touched())
format(C(), "x")
+ str by percent
class C:
    def __str__(self): return str(lib.touched())
"%s" % C()
+ str by percent tuple
class C:
    def __str__(self): return str(lib.touched())
"%s %s" % (1, C())
+ str by format method
class C:
    def __str__(self): return str(lib.touched())
"{}".format(C())
+ str by print
class C:
    def __str__(self): return str(lib.touched())
print(C())
+ write by print
class C:
    def write(self, text): lib.touched()
print("a", file=C())
+ int
class C:
    def __int__(self): return lib.touched()
int(C())
+ index by int
class C:
    def __index__(self): return lib.touched()
int(C())
+ index by subscript
class C:
    def __index__(self): return lib.touched()
[1, 2, 3][C()]
+ index by range
class C:
    def __index__(self): return lib.touched()
range(C())
+ index by slice
class C:
    def __index__(self): return lib.touched()
[1, 2, 3][C():]
+ index by repetition
class C:
    def __index__(self): return lib.touched()
[1] * C()
+ float
class C:
    def __float__(self): return float(lib.touched())
float(C())
+ complex
class C:
    def __complex__(self): return complex(lib.touched())
complex(C())
+ bytes
class C:
    def __bytes__(self): return bytes(lib.touched())
bytes(C())
+ iter by for
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
for _ in C(): pass
+ iter by list
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
list(C())
+ iter by star
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
[*C()]
+ iter by star call
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
print(*C())
+ iter by join
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
"".join(C())
+ iter by dict
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
dict(C())
+ iter by sum
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
sum(C())
+ iter by extend
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
[].extend(C())
+ iter by iadd
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
x = []
x += C()
+ iter by slice assignment
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
x = []
x[:] = C()
+ iter by in
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
1 in C()
+ iter by yield from
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
def g(): yield from C()
list(g())
+ iter by unpacking
class C:
    def __iter__(self):
        lib.touched()
        return iter((1, 2))
a, b = C()
+ iter by zip
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
zip(C())
+ iter by update
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
set().update(C())
+ iter by iter
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
iter(C())
+ next by for
class C:
    def __iter__(self): return self
    def __next__(self):
        lib.touched()
        raise StopIteration
for _ in C(): pass
+ next by next
class C:
    def __next__(self): return lib.touched()
next(C())
+ next default
class C:
    def __next__(self):
        lib.touched()
        raise StopIteration
next(C(), None)
+ getitem by for
class C:
    def __getitem__(self, i):
        lib.touched()
        raise IndexError
for _ in C(): pass
+ getitem by list
class C:
    def __getitem__(self, i):
        lib.touched()
        raise IndexError
list(C())
+ getitem by in
class C:
    def __getitem__(self, i):
        lib.touched()
        raise IndexError
1 in C()
+ reversed hook
class C:
    def __reversed__(self):
        lib.touched()
        return iter(())
reversed(C())
+ reversed by len
class C:
    def __len__(self): return lib.touched()
    def __getitem__(self, i): return 1
reversed(C())
+ keys by double star
class C:
    def keys(self):
        lib.touched()
        return []
    def __getitem__(self, k): return 1
dict(**C())
+ getitem by double star
class C:
    def keys(self): return ["a"]
    def __getitem__(self, k): return lib.touched()
dict(**C())
+ keys by dict call
class C:
    def keys(self):
        lib.touched()
        return []
    def __getitem__(self, k): return 1
dict(C())
+ keys by dict update
class C:
    def keys(self):
        lib.touched()
        return []
    def __getitem__(self, k): return 1
{}.update(C())
+ dict missing
class C(dict):
    def __missing__(self, k): return lib.touched()
C()["a"]
+ enter
class C:
    def __enter__(self): lib.touched()
    def __exit__(self, *a): pass
with C(): pass
+ exit
class C:
    def __enter__(self): pass
    def __exit__(self, *a): lib.touched()
with C(): pass
+ exit after exception
class C:
    def __enter__(self): pass
    def __exit__(self, *a): return bool(lib.touched())
with C(): raise ValueError
+ exit after return
class C:
    def __enter__(self): pass
    def __exit__(self, *a): lib.touched()
def f():
    with C(): return 1
f()
+ exit after break
class C:
    def __enter__(self): pass
    def __exit__(self, *a): lib.touched()
for _ in (0, 1):
    with C(): break
+ contextmanager before
import contextlib
@contextlib.contextmanager
def c():
    lib.touched()
    yield
with c(): pass
+ contextmanager after
import contextlib
@contextlib.contextmanager
def c():
    yield
    lib.touched()
with c(): pass
+ contextmanager as decorator
import contextlib
@contextlib.contextmanager
def c():
    lib.touched()
    yield
@c()
def f(): pass
f()
+ generator close
def g():
    try: yield 1
    finally: lib.touched()
x = g()
next(x)
x.close()
+ generator dropped
def g():
    try: yield 1
    finally: lib.touched()
next(g())
+ generator left by break
def g():
    try: yield 1
    finally: lib.touched()
for _ in g(): break
+ generator send
def g():
    x = yield 1
    if x == 5: lib.touched()
    yield 2
x = g()
next(x)
x.send(5)
+ generator throw
def g():
    try: yield 1
    except ValueError:
        lib.touched()
        yield 2
x = g()
next(x)
x.throw(ValueError)
+ generator return value
def g():
    return lib.touched()
    yield
def h(): x = yield from g()
list(h())
+ del statement
class C:
    def __del__(self): lib.touched()
x = C()
del x
+ del by scope end
class C:
    def __del__(self): lib.touched()
def f(): x = C()
f()
+ del by rebinding
class C:
    def __del__(self): lib.touched()
x = C()
x = 1
+ instance call
class C:
    def __call__(self): lib.touched()
C()()
+ staticmethod
class C:
    @staticmethod
    def m(): lib.touched()
C.m()
+ classmethod
class C:
    @classmethod
    def m(cls): lib.touched()
C.m()
+ bound method later
class C:
    def m(self): lib.touched()
x = C().m
x()
+ unbound method
class C:
    def m(self): lib.touched()
C.m(C())
+ exception init
class C(Exception):
    def __init__(self): lib.touched()
try: raise C
except C: pass
+ exception str
class C(Exception):
    def __str__(self): return str(lib.touched())
try: raise C()
except C as e: str(e)
+ exception from
try: raise ValueError from (None, lib.touched())[0]
except ValueError: pass
+ match guard
match 1:
    case x if lib.touched(): pass
+ match subject
match lib.touched():
    case _: pass
+ match property
class C:
    @property
    def x(self): return lib.touched()
match C():
    case C(x=1): pass
+ match args
class C:
    __match_args__ = ("x",)
    @property
    def x(self): return lib.touched()
match C():
    case C(1): pass
+ match star sequence
match [lib.touched()]:
    case [*x]: pass
+ global function
def f():
    global g
    def g(): lib.touched()
f()
g()
+ nonlocal function
h = None
def f():
    nonlocal h
    h = lambda: lib.touched()
f()
h()
+ recursion
def f(n):
    if n: f(n - 1)
    else: lib.touched()
f(2)
+ dispatch table
T = {"a": lib.touched}
T["a"]()
+ getattr module
getattr(lib, "touched")()
+ module dict
lib.__dict__["touched"]()
+ vars module
vars(lib)["touched"]()
+ globals
def f(): pass
globals()["lib"].touched()
+ builtin map
list(map(lambda x: lib.touched(), [1]))
+ builtin map unary
def f(x): return lib.touched()
list(map(f, [1]))
+ builtin filter
list(filter(lambda x: lib.touched(), [1]))
+ builtin sorted key
sorted([1], key=lambda x: lib.touched())
+ builtin sort key
[1].sort(key=lambda x: lib.touched())
+ builtin min key
min([1, 2], key=lambda x: lib.touched())
+ builtin iter sentinel
for _ in iter(lib.touched, 1): break
+ partial
functools.partial(lib.touched)()
+ partialmethod
class C:
    def m(self, x): lib.touched()
    n = functools.partialmethod(m, 1)
C().n()
+ reduce
functools.reduce(lambda a, b: lib.touched(), [1, 2])
+ cached_property
class C:
    @functools.cached_property
    def x(self): return lib.touched()
C().x
+ lru_cache
@functools.lru_cache
def f(): return lib.touched()
f()
+ cache
@functools.cache
def f(): return lib.touched()
f()
+ wraps
def deco(f):
    @functools.wraps(f)
    def w(*a, **k): return f(*a, **k)
    return w
@deco
def f(): return lib.touched()
f()
+ singledispatch
@functools.singledispatch
def f(x): pass
@f.register(int)
def g(x): lib.touched()
f(1)
+ singledispatch annotation
@functools.singledispatch
def f(x): pass
@f.register
def g(x: int): lib.touched()
f(1)
+ total_ordering
@functools.total_ordering
class C:
    def __eq__(self, o): return True
    def __lt__(self, o): return bool(lib.touched())
C() >= C()
+ cmp_to_key
sorted([1, 2], key=functools.cmp_to_key(lambda a, b: lib.touched()))
+ defaultdict
collections.defaultdict(lib.touched)["a"]
+ Counter
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
collections.Counter(C())
+ UserDict
class C(collections.UserDict):
    def __missing__(self, k): return lib.touched()
C()["a"]
+ deque
class C:
    def __iter__(self):
        lib.touched()
        return iter(())
collections.deque(C())
+ Mapping get
class C(collections.abc.Mapping):
    def __getitem__(self, k): return lib.touched()
    def __iter__(self): return iter(())
    def __len__(self): return 0
C().get("a")
+ Mapping contains
class C(collections.abc.Mapping):
    def __getitem__(self, k): return lib.touched()
    def __iter__(self): return iter(())
    def __len__(self): return 0
"a" in C()
+ Sequence iter
class C(collections.abc.Sequence):
    def __getitem__(self, k):
        lib.touched()
        raise IndexError
    def __len__(self): return 0
list(C())
+ takewhile
list(itertools.takewhile(lambda x: lib.touched(), [1]))
+ starmap
list(itertools.starmap(lambda x: lib.touched(), [(1,)]))
+ groupby
list(itertools.groupby([1], key=lambda x: lib.touched()))
+ accumulate
list(itertools.accumulate([1, 2], lambda a, b: lib.touched()))
+ chain
list(itertools.chain(lib.touched() for _ in (0,)))
+ dataclass default_factory
@dataclasses.dataclass
class C: x: int = dataclasses.field(default_factory=lib.touched)
C()
+ dataclass post_init
@dataclasses.dataclass
class C:
    x: int = 1
    def __post_init__(self): lib.touched()
C()
+ dataclass eq
@dataclasses.dataclass
class C: x: object
class D:
    def __eq__(self, o): return bool(lib.touched())
C(D()) == C(1)
+ dataclass repr
@dataclasses.dataclass
class C: x: object
class D:
    def __repr__(self): return str(lib.touched())
repr(C(D()))
+ dataclass replace
@dataclasses.dataclass
class C:
    x: int = 1
    def __post_init__(self):
        if self.x == 2: lib.touched()
dataclasses.replace(C(), x=2)
+ namedtuple new
class C(collections.namedtuple("B", "a")):
    def __new__(cls):
        lib.touched()
        return super().__new__(cls, 1)
C()
+ enum missing
class C(enum.Enum):
    A = 1
    @classmethod
    def _missing_(cls, v):
        lib.touched()
        return cls.A
C(5)
+ enum init
class C(enum.Enum):
    A = 1
    def __init__(self, v): lib.touched()
C.A
+ enum auto hook
class C(enum.Enum):
    def _generate_next_value_(name, start, count, last): return lib.touched()
    A = enum.auto()
C.A
+ re sub function
re.sub("a", lambda m: str(lib.touched()), "a")
+ json default
json.dumps(object(), default=lambda o: lib.touched())
+ json object_hook
json.loads("{}", object_hook=lambda o: lib.touched())
+ copy hook
class C:
    def __copy__(self): return lib.touched()
copy.copy(C())
+ deepcopy hook
class C:
    def __deepcopy__(self, memo): return lib.touched()
copy.deepcopy([C()])
+ operator call
operator.methodcaller("touched")(lib)
+ operator attrgetter
class C:
    @property
    def x(self): return lib.touched()
operator.attrgetter("x")(C())
+ operator eq
class C:
    def __eq__(self, o): return lib.touched()
operator.eq(C(), 1)
+ thread
t = threading.Thread(target=lib.touched)
t.start()
t.join()
+ thread run
class C(threading.Thread):
    def run(self): lib.touched()
t = C()
t.start()
t.join()
+ executor submit
with concurrent.futures.ThreadPoolExecutor() as pool: pool.submit(lib.touched).result()
+ executor map
with concurrent.futures.ThreadPoolExecutor() as pool:
    list(pool.map(lambda x: lib.touched(), [1]))
+ asyncio run
async def f(): lib.touched()
asyncio.run(f())
+ asyncio gather
async def f(): lib.touched()
async def g(): await asyncio.gather(f())
asyncio.run(g())
+ asyncio create_task
async def f(): lib.touched()
async def g():
    t = asyncio.create_task(f())
    await t
asyncio.run(g())
+ asyncio to_thread
async def g(): await asyncio.to_thread(lib.touched)
asyncio.run(g())
+ asyncio call_soon
async def g():
    asyncio.get_running_loop().call_soon(lib.touched)
    await asyncio.sleep(0)
asyncio.run(g())
+ async with
class C:
    async def __aenter__(self): lib.touched()
    async def __aexit__(self, *a): pass
async def f():
    async with C(): pass
asyncio.run(f())
+ async for
class C:
    def __aiter__(self): return self
    async def __anext__(self):
        lib.touched()
        raise StopAsyncIteration
async def f():
    async for _ in C(): pass
asyncio.run(f())
+ await hook
class C:
    def __await__(self):
        lib.touched()
        return iter(())
async def f(): await C()
asyncio.run(f())
+ mock side_effect
unittest.mock.Mock(side_effect=lib.touched)()
+ mock wraps
unittest.mock.Mock(wraps=lib).touched()
+ mock side_effect later
m = unittest.mock.Mock()
m.side_effect = lib.touched
m()
+ mock child side_effect
m = unittest.mock.MagicMock()
m.a.b.side_effect = lib.touched
m.a.b()
+ mock patch new_callable
with unittest.mock.patch("lib.other", new_callable=lib.touched, create=True): pass
+ mock patch new
with unittest.mock.patch("os.getcwd", lib.touched):
    import os
    os.getcwd()
+ mock patch object
with unittest.mock.patch.object(os, "getcwd", lib.touched): os.getcwd()
+ mock patch dict
d = {}
with unittest.mock.patch.dict(d, {"a": lib.touched}): d["a"]()
+ mock PropertyMock
m = unittest.mock.PropertyMock(side_effect=lib.touched)
class C: x = m
C().x
+ mock configure
m = unittest.mock.Mock()
m.configure_mock(side_effect=lib.touched)
m()
+ mock ANY eq
class C:
    def __eq__(self, o): return bool(lib.touched())
m = unittest.mock.Mock()
m(C())
m.assert_called_with(1)
+ raises callable form
pytest.raises(ValueError, lambda: [lib.touched(), int("a")])
+ raises body
with pytest.raises(ValueError):
    lib.touched()
    raise ValueError
+ raises check
with pytest.raises(ValueError, match=str(lib.touched())): raise ValueError("12")
+ approx
class C:
    def __eq__(self, o): return bool(lib.touched())
assert C() == pytest.approx(1)
+ warns
with pytest.warns(UserWarning):
    lib.touched()
    warnings.warn("a")
+ suppress
with contextlib.suppress(ValueError): lib.touched()
+ closing
class C:
    def close(self): lib.touched()
with contextlib.closing(C()): pass
+ redirect_stdout
class C:
    def write(self, t): lib.touched()
with contextlib.redirect_stdout(C()): print("a")
+ ExitStack callback
with contextlib.ExitStack() as s: s.callback(lib.touched)
+ logging lazy argument
class C:
    def __str__(self): return str(lib.touched())
logging.getLogger("a").error("%s", C())
+ logging handler
class C(logging.Handler):
    def emit(self, r): lib.touched()
log = logging.getLogger("a")
log.addHandler(C())
log.error("b")
+ logging filter
class C:
    def filter(self, r): return lib.touched()
log = logging.getLogger("a")
log.addFilter(C())
log.error("b")
+ signal
signal.signal(signal.SIGINT, lambda *a: lib.touched())
signal.raise_signal(signal.SIGINT)
+ weakref callback
class C: pass
x = C()
r = weakref.ref(x, lambda _: lib.touched())
del x
+ weakref finalize
class C: pass
x = C()
weakref.finalize(x, lib.touched)
del x
+ sys settrace
def f(): pass
sys.settrace(lambda *a: lib.touched() and None)
f()
sys.settrace(None)
+ os fspath
class C:
    def __fspath__(self):
        lib.touched()
        return "a"
os.fspath(C())
+ os path join
class C:
    def __fspath__(self):
        lib.touched()
        return "a"
os.path.join(C(), "b")
+ pathlib
class C:
    def __fspath__(self):
        lib.touched()
        return "a"
pathlib.Path(C())
+ string Template
class C:
    def __getitem__(self, k): return str(lib.touched())
string.Template("$a").substitute(C())
+ format attribute
class C:
    @property
    def x(self): return lib.touched()
"{0.x}".format(C())
+ format index
class C:
    def __getitem__(self, k): return lib.touched()
"{0[a]}".format(C())
+ percent mapping
class C:
    def __getitem__(self, k): return lib.touched()
"%(a)s" % C()
+ format_map
class C:
    def __getitem__(self, k): return lib.touched()
"{a}".format_map(C())
+ exec text
exec("lib.touched()")
+ eval text
eval("lib.touched()")
+ type call class
C = type("C", (), {"m": lambda self: lib.touched()})
C().m()
+ types MethodType
x = types.MethodType(lambda self: lib.touched(), 1)
x()
+ types SimpleNamespace
x = types.SimpleNamespace(f=lib.touched)
x.f()
+ types new_class
types.new_class("C", (), {}, lambda ns: lib.touched())
+ import inside
from lib import touched as t
t()
+ import star like
import lib as other
other.touched()
+ importlib
importlib.import_module("lib").touched()
+ dunder import
__import__("lib").touched()
+ sys modules
sys.modules["lib"].touched()
+ monkeypatch
with pytest.MonkeyPatch.context() as m:
    m.setattr(os, "getcwd", lib.touched)
    os.getcwd()
+ setattr builtin class
class C: pass
C.m = lambda self: lib.touched()
C().m()
+ instance attribute
class C: pass
x = C()
x.m = lib.touched
x.m()
+ dict of instance
class C: pass
x = C()
x.__dict__["m"] = lib.touched
x.m()
+ class cell
class C:
    def m(self): return __class__.n(self)
    def n(self): return lib.touched()
C().m()
+ name mangling
class C:
    def __m(self): return lib.touched()
    def n(self): return self.__m()
C().n()
+ mro second base
class A: pass
class B:
    def m(self): lib.touched()
class C(A, B): pass
C().m()
+ cooperative super
class A:
    def m(self): pass
class B(A):
    def m(self): super().m()
class D(A):
    def m(self): lib.touched()
class C(B, D): pass
C().m()
+ subclass override through base
class A:
    def run(self): self.step()
    def step(self): pass
class C(A):
    def step(self): lib.touched()
C().run()
+ late rebinding
def f(): pass
def g(): f()
f = lambda: lib.touched()
g()
+ mutable closure cell
fs = []
for i in (0,): fs.append(lambda: lib.touched())
fs[0]()
+ list pop call
[lib.touched].pop()()
+ conditional callee
(lib.touched if 1 else print)()
+ sum start radd
class C:
    def __radd__(self, o): return lib.touched()
sum([C()])
+ divmod reflected
class C:
    def __rdivmod__(self, o): return lib.touched()
divmod(1, C())
+ pow three
class C:
    def __pow__(self, a, m): return lib.touched()
pow(C(), 1, 2)
+ isinstance abc register
class A(abc.ABC):
    @classmethod
    def __subclasshook__(cls, x): return bool(lib.touched())
isinstance(1, A)
+ textio subclass
class C(io.StringIO):
    def write(self, t): return lib.touched()
print("a", file=C())
+ csv writer
class C:
    def write(self, t): return lib.touched()
csv.writer(C()).writerow([1])
+ unittest assertRaises
unittest.TestCase().assertRaises(ValueError, lambda: [lib.touched(), int("a")])
+ unittest assertEqual
class C:
    def __eq__(self, o): return bool(lib.touched())
unittest.TestCase().assertEqual(C(), 1)
+ timeit
timeit.timeit(lib.touched, number=1)
+ contextvars run
contextvars.copy_context().run(lib.touched)
+ sched
s = sched.scheduler()
s.enter(0, 1, lib.touched)
s.run()
+ queue priority
class C:
    def __lt__(self, o): return bool(lib.touched())
q = queue.PriorityQueue()
q.put(C())
q.put(C())
+ heapq
class C:
    def __lt__(self, o): return bool(lib.touched())
h = []
heapq.heappush(h, C())
heapq.heappush(h, C())
+ bisect
class C:
    def __lt__(self, o): return bool(lib.touched())
bisect.bisect_left([C()], 1)
+ statistics
class C:
    def __iter__(self):
        lib.touched()
        return iter((1, 2))
statistics.mean(C())
+ random choice
class C:
    def __len__(self): return lib.touched()
    def __getitem__(self, i): return i
random.choice(C())
+ shutil copyfileobj
class C:
    def read(self, n):
        lib.touched()
        return b""
shutil.copyfileobj(C(), io.BytesIO())
+ pickle reduce
class C:
    def __reduce__(self):
        lib.touched()
        return (int, ())
pickle.dumps(C())
+ inspect getmembers
class C:
    @property
    def x(self): return lib.touched()
inspect.getmembers(C())
"""
NEVER = r"""
- uncalled lambda
f = lambda: lib.touched()
- unconsumed generator
x = (lib.touched() for _ in (0,))
- generator only created
def g():
    lib.touched()
    yield
g()
- generator only iter
def g():
    lib.touched()
    yield
iter(g())
- generator stops before
def g():
    yield 1
    lib.touched()
    yield 2
next(g())
- assert message
assert True, lib.touched()
- false and
False and lib.touched()
- true or
True or lib.touched()
- conditional other arm
1 if True else lib.touched()
- chained comparison stops
0 > 1 > lib.touched()
- while false
while False: lib.touched()
- for empty
for _ in (): lib.touched()
- for else after break
for _ in (0,): break
else: lib.touched()
- while else after break
while True: break
else: lib.touched()
- handler without exception
try: pass
except ValueError: lib.touched()
- handler of another type
try: raise ValueError
except KeyError: lib.touched()
except ValueError: pass
- handler of a sibling type
try: raise KeyError
except IndexError: lib.touched()
except LookupError: pass
- second matching handler
try: raise KeyError
except LookupError: pass
except KeyError: lib.touched()
- handler type after a match
try: raise ValueError
except ValueError: pass
except (lib.touched(), KeyError)[1]: pass
- handler type without exception
try: pass
except (lib.touched(), KeyError)[1]: pass
- try else after exception
try: raise ValueError
except ValueError: pass
else: lib.touched()
- rest of a try body
try:
    int("a")
    lib.touched()
except ValueError: pass
- comprehension over nothing
[lib.touched() for _ in ()]
- comprehension filtered
[lib.touched() for x in (0,) if x]
- second filter
[1 for x in (0,) if x if lib.touched()]
- if false
if False: lib.touched()
- if not
if not 1: lib.touched()
- elif after a match
if 1: pass
elif lib.touched(): pass
- match other value
match 1:
    case 2: lib.touched()
    case _: pass
- match guard after mismatch
match 1:
    case 2 if lib.touched(): pass
- match after first hit
match 1:
    case 1 | 2: pass
    case _: lib.touched()
- match type
match "a":
    case int(): lib.touched()
- match str is no sequence
match "ab":
    case [a, b]: lib.touched()
- match mapping missing key
match {"a": 1}:
    case {"b": x}: lib.touched()
- match length
match (1, 2):
    case (a,): lib.touched()
- uncalled function
def f(): lib.touched()
- uncalled method
class C:
    def m(self): lib.touched()
C()
- property not read
class C:
    @property
    def x(self): return lib.touched()
C()
- property on the class
class C:
    @property
    def x(self): return lib.touched()
C.x
- hasattr on the class
class C:
    @property
    def x(self): return lib.touched()
hasattr(C, "x")
- getattr hook unused
class C:
    x = 1
    def __getattr__(self, n): return lib.touched()
C().x
- getattr hook with instance attribute
class C:
    def __init__(self): self.x = 1
    def __getattr__(self, n): return lib.touched()
C().x
- missing hook and get
class C(dict):
    def __missing__(self, k): return lib.touched()
C().get("a")
- missing hook and in
class C(dict):
    def __missing__(self, k): return lib.touched()
"a" in C()
- missing hook and present key
class C(dict):
    def __missing__(self, k): return lib.touched()
C(a=1)["a"]
- defaultdict get
collections.defaultdict(lib.touched).get("a")
- defaultdict in
"a" in collections.defaultdict(lib.touched)
- defaultdict present
collections.defaultdict(lib.touched, a=1)["a"]
- defaultdict pop default
collections.defaultdict(lib.touched).pop("a", 1)
- defaultdict setdefault
collections.defaultdict(lib.touched).setdefault("a", 1)
- identity in list
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
x in [x]
- identity in tuple
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
x in (1, x)[1:]
- identity list equality
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
[x] == [x]
- identity index
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
[x].index(x)
- identity count
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
[x].count(x)
- identity in set
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
x in {x}
- identity dict lookup
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
{x: 1}[x]
- is does not compare
class C:
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return 1
x = C()
x is C()
- other hash bucket
class C:
    def __init__(self, n): self.n = n
    def __eq__(self, o): return bool(lib.touched())
    def __hash__(self): return self.n
{C(1): 1}.get(C(2))
- left eq decides
class A:
    def __eq__(self, o): return True
class B:
    def __eq__(self, o): return lib.touched()
A() == B()
- ne defined itself
class C:
    def __eq__(self, o): return lib.touched()
    def __ne__(self, o): return True
C() != 1
- left add decides
class A:
    def __add__(self, o): return 1
class B:
    def __radd__(self, o): return lib.touched()
A() + B()
- radd on the left side
class C:
    def __add__(self, o): return 1
    def __radd__(self, o): return lib.touched()
C() + 1
- iadd instead of add
class C:
    def __iadd__(self, o): return self
    def __add__(self, o): return lib.touched()
x = C()
x += 1
- bool before len
class C:
    def __bool__(self): return True
    def __len__(self): return lib.touched()
if C(): pass
- is None does not ask bool
class C:
    def __bool__(self): return bool(lib.touched())
if C() is None: pass
- repr ignores str
class C:
    def __str__(self): return str(lib.touched())
    def __repr__(self): return "a"
repr(C())
- list str ignores str
class C:
    def __str__(self): return str(lib.touched())
    def __repr__(self): return "a"
str([C()])
- conversion r ignores str
class C:
    def __str__(self): return str(lib.touched())
    def __repr__(self): return "a"
f"{C()!r}"
- str ignores repr
class C:
    def __repr__(self): return str(lib.touched())
    def __str__(self): return "a"
str(C())
- format ignores str
class C:
    def __str__(self): return str(lib.touched())
    def __format__(self, s): return "a"
f"{C()}"
- iter before getitem
class C:
    def __iter__(self): return iter(())
    def __getitem__(self, i): return lib.touched()
list(C())
- contains before iter
class C:
    def __contains__(self, x): return True
    def __iter__(self):
        lib.touched()
        return iter(())
1 in C()
- for does not ask len
class C:
    def __iter__(self): return iter(())
    def __len__(self): return lib.touched()
for _ in C(): pass
- int before index
class C:
    def __int__(self): return 1
    def __index__(self): return lib.touched()
int(C())
- exit after failed enter
class C:
    def __enter__(self): raise ValueError
    def __exit__(self, *a): lib.touched()
try:
    with C(): pass
except ValueError: pass
- body after failed enter
class C:
    def __enter__(self): raise ValueError
    def __exit__(self, *a): pass
try:
    with C(): lib.touched()
except ValueError: pass
- second manager after failed first
class C:
    def __enter__(self): raise ValueError
    def __exit__(self, *a): pass
try:
    with C(), open(lib.touched()): pass
except ValueError: pass
- suppress rest of the body
with contextlib.suppress(ValueError):
    raise ValueError
    lib.touched()
- raises rest of the body
with pytest.raises(ValueError):
    int("a")
    lib.touched()
- exit swallows
class C:
    def __enter__(self): pass
    def __exit__(self, *a): return True
try:
    with C(): raise ValueError
except ValueError: lib.touched()
- manager after yield skipped
@contextlib.contextmanager
def c():
    yield
    lib.touched()
with contextlib.suppress(ValueError):
    with c(): raise ValueError
- manager never entered
@contextlib.contextmanager
def c():
    lib.touched()
    yield
c()
- after return
def f():
    return 1
    lib.touched()
f()
- after break
for _ in (0,):
    break
    lib.touched()
- after continue
for _ in (0,):
    continue
    lib.touched()
- after raise
def f():
    raise ValueError
    lib.touched()
try: f()
except ValueError: pass
- return in finally hides a value
def f():
    try: return 0
    finally: return 1
if not f(): lib.touched()
- init skipped by new
class C:
    def __new__(cls): return 1
    def __init__(self): lib.touched()
C()
- base init not chained
class A:
    def __init__(self): lib.touched()
class B(A):
    def __init__(self): pass
B()
- overridden method
class A:
    def m(self): lib.touched()
class B(A):
    def m(self): pass
B().m()
- instance attribute hides a method
class C:
    def m(self): lib.touched()
x = C()
x.m = print
x.m()
- first base wins
class A:
    def m(self): pass
class B:
    def m(self): lib.touched()
class C(A, B): pass
C().m()
- diamond order
class A:
    def m(self): lib.touched()
class B(A): pass
class D(A):
    def m(self): pass
class C(B, D): pass
C().m()
- class body later binding wins
class C:
    def m(self): lib.touched()
    def m(self): pass
C().m()
- partial not called
functools.partial(lib.touched)
- cached_property not read
class C:
    @functools.cached_property
    def x(self): return lib.touched()
C()
- cached_property overwritten
class C:
    @functools.cached_property
    def x(self): return lib.touched()
c = C()
c.x = 1
c.x
- singledispatch other type
@functools.singledispatch
def f(x): pass
@f.register(int)
def g(x): lib.touched()
f("a")
- reduce of one item
functools.reduce(lambda a, b: lib.touched(), [1])
- reduce of nothing
functools.reduce(lambda a, b: lib.touched(), [], 0)
- mock side_effect not called
unittest.mock.Mock(side_effect=lib.touched)
- mock patch by name
with unittest.mock.patch("lib.touched"): lib.touched()
- mock patch by object
with unittest.mock.patch.object(lib, "touched"): lib.touched()
- mock patch with new
with unittest.mock.patch("lib.touched", new=lambda: 1): lib.touched()
- mock patch return_value
with unittest.mock.patch("lib.touched", return_value=3) as m:
    lib.touched()
    m.assert_called_once_with()
- mock patch multiple
with unittest.mock.patch.multiple(lib, touched=lambda: 1): lib.touched()
- mock patch dict of module
with unittest.mock.patch.dict(lib.__dict__, {"touched": lambda: 1}): lib.touched()
- mock patch as decorator
@unittest.mock.patch("lib.touched")
def f(m): lib.touched()
f()
- mock start stop
p = unittest.mock.patch("lib.touched")
p.start()
lib.touched()
p.stop()
- mock autospec
unittest.mock.create_autospec(lib.touched)()
- mock of a module
unittest.mock.Mock(spec=lib).touched()
- monkeypatch
with pytest.MonkeyPatch.context() as m:
    m.setattr(lib, "touched", lambda: 1)
    lib.touched()
- monkeypatch dotted
with pytest.MonkeyPatch.context() as m:
    m.setattr("lib.touched", lambda: 1)
    lib.touched()
- plain rebinding
old = lib.touched
lib.touched = lambda: 1
lib.touched()
lib.touched = old
- setattr rebinding
old = lib.touched
setattr(lib, "touched", lambda: 1)
lib.touched()
setattr(lib, "touched", old)
- coroutine closed
async def f(): lib.touched()
x = f()
x.close()
- thread not started
threading.Thread(target=lib.touched)
- TYPE_CHECKING
if typing.TYPE_CHECKING: lib.touched()
- main guard
if __name__ == "__main__": lib.touched()
- debug else
if __debug__: pass
else: lib.touched()
- local annotation
x: lib.touched() = 1
- reference only
x = lib.touched
- reference in a list
[lib.touched]
- reference callable
callable(lib.touched)
- reference repr
repr(lib.touched)
- reference name
lib.touched.__name__
- reference identity
lib.touched is None
- reference signature
inspect.signature(lib.touched)
- reference truth
if lib.touched: pass
- reference in next
next(iter([lib.touched]))
- sorted of nothing
sorted([], key=lambda x: lib.touched())
- sort of one compares nothing
class C:
    def __lt__(self, o): return bool(lib.touched())
[C()].sort()
- min of one compares nothing
class C:
    def __lt__(self, o): return bool(lib.touched())
min([C()])
- sort by key ignores items
class C:
    def __lt__(self, o): return bool(lib.touched())
sorted([C(), C()], key=lambda x: 1)
- map not consumed
map(lambda x: lib.touched(), [1])
- map over nothing
list(map(lambda x: lib.touched(), []))
- filter not consumed
filter(lambda x: lib.touched(), [1])
- max default
max([], key=lambda x: lib.touched(), default=1)
- iter sentinel not consumed
iter(lib.touched, 1)
- sub without match
re.sub("b", lambda m: str(lib.touched()), "a")
- starmap not consumed
itertools.starmap(lambda x: lib.touched(), [(1,)])
- json default unused
json.dumps([1, "a", None], default=lambda o: lib.touched())
- json object_hook unused
json.loads("[1]", object_hook=lambda o: lib.touched())
- default_factory unused
@dataclasses.dataclass
class C: x: int = dataclasses.field(default_factory=lib.touched)
C(x=1)
- post_init of a plain class
class C:
    def __post_init__(self): lib.touched()
C()
- post_init without init
@dataclasses.dataclass(init=False)
class C:
    x: int = 1
    def __post_init__(self): lib.touched()
C()
- dataclass eq of other class
@dataclasses.dataclass
class A: x: object
@dataclasses.dataclass
class B: x: object
class D:
    def __eq__(self, o): return bool(lib.touched())
A(D()) == B(1)
- dataclass compare False
@dataclasses.dataclass
class A: x: object = dataclasses.field(compare=False)
class D:
    def __eq__(self, o): return bool(lib.touched())
A(D()) == A(1)
- dataclass repr False
@dataclasses.dataclass
class A: x: object = dataclasses.field(repr=False)
class D:
    def __repr__(self): return str(lib.touched())
repr(A(D()))
- enum missing unused
class C(enum.Enum):
    A = 1
    @classmethod
    def _missing_(cls, v): lib.touched()
C(1)
- enum by name
class C(enum.Enum):
    A = 1
    @classmethod
    def _missing_(cls, v): lib.touched()
C["A"]
- copy ignores deepcopy hook
class C:
    def __deepcopy__(self, memo): return lib.touched()
copy.copy(C())
- call hook and construction
class C:
    def __call__(self): lib.touched()
C()
- descriptor on an instance
class C:
    def __get__(self, o, t): return lib.touched()
class D:
    def __init__(self): self.x = C()
D().x
- descriptor replaced on the class
class C:
    def __set__(self, o, v): lib.touched()
class D: x = C()
D.x = 1
- non-data descriptor hidden
class C:
    def __get__(self, o, t): return lib.touched()
class D: x = C()
d = D()
d.__dict__["x"] = 1
d.x
- init_subclass of itself
class C:
    def __init_subclass__(cls): lib.touched()
C()
- set_name after creation
class C:
    def __set_name__(self, o, n): lib.touched()
class D: pass
D.x = C()
- metaclass call at creation
class C(type):
    def __call__(cls): lib.touched()
class D(metaclass=C): pass
- metaclass getattr on an instance
class C(type):
    def __getattr__(cls, n): return lib.touched()
class D(metaclass=C): pass
hasattr(D(), "x")
- len on the instance dict
class C: pass
x = C()
x.__bool__ = lambda: lib.touched()
if x: pass
- logging below the level
class C:
    def __str__(self): return str(lib.touched())
logging.getLogger("a").debug("%s", C())
- logging disabled filter
class C:
    def filter(self, r): return lib.touched()
log = logging.getLogger("a")
log.addFilter(C())
log.debug("b")
- takewhile stops
list(itertools.takewhile(lambda x: x or lib.touched(), []))
- islice zero
list(itertools.islice((lib.touched() for _ in (0,)), 0))
- zip stops first
list(zip([], (lib.touched() for _ in (0,))))
- any stops early
any(x or lib.touched() for x in (1, 0))
- all stops early
all(x and lib.touched() for x in (0, 1))
- next takes the first
next(x or lib.touched() for x in (1, 0))
- in stops early
1 in (x or lib.touched() for x in (1, 0))
- unittest skipped callable
unittest.skip("a")(lib.touched)
- skip decorator
@pytest.mark.skip
def f(): lib.touched()
- exception group style else
try: raise KeyError("a")
except (ValueError, TypeError): lib.touched()
except Exception: pass
- StopIteration ends loop
class C:
    def __iter__(self): return self
    def __next__(self): raise StopIteration
for _ in C(): lib.touched()
- weakref finalize alive
class C: pass
x = C()
f = weakref.finalize(x, lib.touched)
f.detach()
- closed generator not started
def g():
    try: yield 1
    finally: lib.touched()
x = g()
x.close()
- getattr default
class C: pass
getattr(C(), "x", None) and lib.touched()
- dict get default
{}.get("a") and lib.touched()
- delegation to another name
from lib import touched as t
def t(): pass
t()
- shadowed module
class lib:
    @staticmethod
    def touched(): pass
lib.touched()
- nested scope shadows
def f():
    touched = lambda: 1
    return touched()
f()
lib
- class scope invisible
touched = lib.touched
def f():
    class C:
        touched = lambda: 1
        x = [touched][0]()
f()
"""


def bodies(table):
    """Title and body of every construct."""
    parts = re.split(r"^[-+] (.+)\n", table, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2], strict=True))


@pytest.fixture(scope="module")
def judge():
    """Outcome of a construct. The change is the value that `touched` returns."""
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        from scripts import scenario_transform

        def outcome(body):
            lines = [f"import {name}" for name in (*IMPORTS, "lib")]
            lines += ["", "", "def test_it():", *(f"    {x}" for x in body.splitlines()), ""]
            base = {"lib.py": LIB, "test_it.py": "\n".join(lines)}
            head = base | {"lib.py": LIB.replace("1", "2")}
            triple = scenario_transform.Triple(base, head, "test_it.py::test_it")
            found = scenario_transform.observe(triple)[triple.test]
            assert not scenario_transform.failure(found), found
            return found

        yield outcome


@pytest.mark.parametrize("body", [pytest.param(b, id=t) for t, b in bodies(RUNS).items()])
def test_a_call_that_runs_is_never_avoided(judge, body):
    assert not judge(body).avoid


@pytest.mark.parametrize("body", [pytest.param(b, id=t) for t, b in bodies(NEVER).items()])
def test_a_call_that_never_runs_is_never_reached(judge, body):
    assert not judge(body).reach


def test_most_constructs_get_a_claim(judge):
    """Refusing is always allowed. A sudden loss of claims still has to be visible."""
    runs, never = bodies(RUNS), bodies(NEVER)
    assert (len(runs), len(never)) == (381, 183)
    assert sum(bool(judge(b).reach) for b in list(runs.values())[::8]) >= 34
    assert sum(bool(judge(b).avoid) for b in list(never.values())[::8]) >= 16

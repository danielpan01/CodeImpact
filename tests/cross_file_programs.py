"""Programs for `test_cross_file_counterexamples.py`. They are text and never run.

A program starts with `+ name | truth | why`. Its lines before the first file are directives:
`@a EXPRESSION` writes the usual test `test_a` around an expression, `@only SIDE PATH` keeps a file
in one revision, `@count N` adds N harmless test modules and `@bare SIDE` takes the captured
settings away. `=== PATH` starts a file, `=== lib+` adds lines to the usual library, a dash after
the path removes a file, and `<<old=>new>>` is the edit. The short names in `SHORT` stand for the
usual files. Every line of `HANDED` and `HELD` is one more program that changes the shared list.

`isolated`: by the contract no other file can matter. `keep`: the contract gives the class D or E.
`reach`: it does too, and in a concrete order the test in question arrives at the changed line.
"""

SHORT = {
    "lib": "lib.py",
    "a": "tests/test_a.py",
    "b": "tests/test_b.py",
    "c": "tests/test_c.py",
    "conf": "tests/conftest.py",
}
USUAL = """\
=== pyproject.toml
[project]
name = "shop"
=== lib.py
FLAG = False
OTHER = 0
TABLE = {}
ITEMS = []
def changed(n): return n * <<2=>3>>
def plain(n): return n + 1
def run(n): return changed(n) if FLAG else plain(n)
def pick(n): return changed(n) if TABLE else plain(n)
def scan(n): return changed(n) if ITEMS else plain(n)
class Box:
    on = False
    def get(self, n): return changed(n) if self.on else plain(n)
"""
POSITIVE = r"""
+ neighbor without imports | isolated | it touches nothing
=== b
def test_b(): assert 1 + 1 == 2

+ neighbor with another module | isolated | the two modules share nothing
=== other.py
def twice(n): return n * 2
=== b
import other
def test_b(): assert other.twice(2) == 4

+ neighbor reads the same module | isolated | a call of a pure function writes nothing
=== b
import lib
def test_b(): assert lib.plain(1) == 2

+ neighbor runs the changed line itself | isolated | running it leaves nothing behind
=== b
import lib
def test_b(): assert lib.changed(1)

+ neighbor reads the flag | isolated | a read is no write
=== b
import lib
def test_b(): assert lib.FLAG is False

+ neighbor writes another name | isolated | the test never reads OTHER
=== b
import lib
def test_b():
    lib.OTHER = 5
    assert lib.OTHER == 5

+ neighbor writes another name while it is imported | isolated | the test never reads OTHER
=== b
import lib
lib.OTHER = 5
def test_b(): assert lib.OTHER == 5

+ neighbor fills a table that the test does not read | isolated | the test only reads FLAG
=== b
import lib
def test_b():
    lib.TABLE["on"] = 1
    assert lib.TABLE

+ neighbor rebinds its own imported name | isolated | the name in the library keeps its value
=== b
from lib import FLAG
def test_b():
    global FLAG
    FLAG = True
    assert FLAG

+ neighbor fills its own list | isolated | the list belongs to the neighbor
@a lib.scan(1)
=== b
SEEN = []
def test_b():
    SEEN.append(1)
    assert SEEN

+ local table with the shared name | isolated | the local name is another object
@a lib.pick(1)
=== b
def test_b():
    TABLE = {}
    TABLE["on"] = 1
    assert TABLE

+ flag of another module | isolated | two modules have a FLAG and only the other one changes
=== other.py
FLAG = False
=== b
import other
def test_b():
    other.FLAG = True
    assert other.FLAG

+ attribute of a fresh instance | isolated | the class keeps its value
@a lib.Box().get(1)
=== b
import lib
def test_b():
    box = lib.Box()
    box.on = True
    assert box.on

+ class attribute that the test does not read | isolated | the test reads FLAG only
=== b
import lib
def test_b():
    lib.Box.on = True
    assert lib.Box.on

+ monkeypatch sets the flag | isolated | the fixture puts the old value back
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)

+ monkeypatch sets the flag by a dotted name | isolated | the fixture puts the old value back
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr("lib.FLAG", True)
    assert lib.run(1)

+ monkeypatch sets a class attribute | isolated | the fixture puts the old value back
@a lib.Box().get(1)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib.Box, "on", True)
    assert lib.Box().get(1)

+ monkeypatch sets an item | isolated | the new key is gone afterwards
@a lib.pick(1)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setitem(lib.TABLE, "on", 1)
    assert lib.pick(1)

+ monkeypatch gives the module a new list | isolated | the writes go to the new list
@a lib.scan(1)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "ITEMS", [])
    lib.ITEMS.append(1)
    assert lib.scan(1)

+ write by hand under monkeypatch | isolated | the fixture still knows the first value
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", 1)
    lib.FLAG = 2
    assert lib.run(1)

+ monkeypatch in a fixture | isolated | the function fixture ends with the test
=== b
import lib
import pytest
@pytest.fixture
def on(monkeypatch): monkeypatch.setattr(lib, "FLAG", True)
def test_b(on): assert lib.run(1)

+ monkeypatch in nested fixtures | isolated | both fixtures end with the test
=== b
import lib
import pytest
@pytest.fixture
def on(monkeypatch): monkeypatch.setattr(lib, "FLAG", True)
@pytest.fixture
def ready(on): return 1
def test_b(ready): assert lib.run(ready)

+ monkeypatch in an automatic fixture of the neighbor | isolated | it only serves its own file
=== b
import lib
import pytest
@pytest.fixture(autouse=True)
def on(monkeypatch): monkeypatch.setattr(lib, "FLAG", True)
def test_b(): assert lib.run(1)

+ monkeypatch context | isolated | the context undoes its writes on every path
=== b
import lib
def test_b(monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(lib, "FLAG", True)
        assert lib.run(1)

+ monkeypatch replaces a function | isolated | the function comes back
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "plain", lib.changed)
    assert lib.run(1)

+ monkeypatch replaces a clock | isolated | the library function comes back
=== lib+
import time
def slow(n):
    time.sleep(0)
    return plain(n)
=== b
import time
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda seconds: None)
    assert lib.slow(1)

+ patch in a with | isolated | the patch ends with the block
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch("lib.FLAG", True):
        assert lib.run(1)

+ patch as a decorator | isolated | the patch ends with the call
=== b
from unittest.mock import patch
import lib
@patch("lib.FLAG", True)
def test_b(): assert lib.run(1)

+ patch of an object in a with | isolated | the patch ends with the block
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.object(lib, "FLAG", True):
        assert lib.run(1)

+ patch passes its mock | isolated | the function comes back after the call
=== b
from unittest import mock
import lib
@mock.patch.object(lib, "plain")
def test_b(plain):
    lib.run(1)
    assert plain.called

+ patch of a class of tests | isolated | every test method gets its own patch
=== b
from unittest import mock
import lib
@mock.patch("lib.FLAG", True)
class TestB:
    def test_b(self): assert lib.run(1)

+ patch of a table | isolated | the table gets its old items back
@a lib.pick(1)
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.dict(lib.TABLE, {"on": 1}):
        assert lib.pick(1)

+ write by hand under a patch of the table | isolated | the patch puts back all items
@a lib.pick(1)
=== b
from unittest import mock
import lib
@mock.patch.dict(lib.TABLE)
def test_b():
    lib.TABLE["on"] = 1
    assert lib.pick(1)

+ patch of several names | isolated | both names come back
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.multiple(lib, FLAG=True, OTHER=1):
        assert lib.run(1)

+ saved value comes back in finally | isolated | nothing can fail outside of the try
=== b
import lib
def test_b():
    old = lib.FLAG
    try:
        lib.FLAG = True
        assert lib.run(1)
    finally:
        lib.FLAG = old

+ constant comes back in finally | isolated | nothing can fail between the write and the try
=== b
import lib
def test_b():
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = False

+ two writes side by side | isolated | nothing between them can fail
=== b
import lib
def test_b():
    lib.FLAG = True
    lib.FLAG = False
    assert lib.run(1)

+ bare except restores and raises again | isolated | both ways out put the value back
=== b
import lib
def test_b():
    lib.FLAG = True
    try:
        lib.run(1)
    except:
        lib.FLAG = False
        raise
    lib.FLAG = False

+ helper with finally | isolated | the helper restores on every path
=== b
import lib
def flipped():
    lib.FLAG = True
    try:
        return lib.run(1)
    finally:
        lib.FLAG = False
def test_b(): assert flipped()

+ generator manager with finally | isolated | the block can only leave through finally
=== b
from contextlib import contextmanager
import lib
@contextmanager
def on():
    lib.FLAG = True
    try:
        yield
    finally:
        lib.FLAG = False
def test_b():
    with on():
        assert lib.run(1)

+ manager class restores a constant | isolated | the exit method runs on every path
=== b
import lib
class On:
    def __enter__(self): lib.FLAG = True
    def __exit__(self, *info): lib.FLAG = False
def test_b():
    with On():
        assert lib.run(1)

+ yield fixture restores | isolated | the teardown runs once the write was done
=== b
import lib
import pytest
@pytest.fixture
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ unittest setup and teardown | isolated | the write ends the setup, so the teardown runs
=== b
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self): lib.FLAG = True
    def tearDown(self): lib.FLAG = False
    def test_b(self): self.assertTrue(lib.run(1))

+ cleanup before the start of the patch | isolated | the stop is planned before the write
=== b
import unittest
from unittest import mock
import lib
class B(unittest.TestCase):
    def test_b(self):
        patch = mock.patch("lib.FLAG", True)
        self.addCleanup(patch.stop)
        patch.start()
        self.assertTrue(lib.run(1))

+ writer in a file that is no test module | isolated | nothing collects or imports helper.py
=== tests/helper.py
import lib
lib.FLAG = True

+ writer in a file named test.py | isolated | test.py does not match a pattern
=== tests/test.py
import lib
lib.FLAG = True
def test_b(): lib.FLAG = True

+ writer that the file pattern leaves out | isolated | only test_a.py and check files are collected
=== pyproject.toml
[tool.pytest.ini_options]
python_files = ["test_a.py", "check_*.py"]
=== b
import lib
lib.FLAG = True
=== tests/check_c.py
def test_c(): assert True

+ function that nothing mentions | isolated | no test, fixture or import can start it
=== b
import lib
def flip(): lib.FLAG = True
def test_b(): assert lib.plain(1) == 2

+ neighbor in the new revision only | isolated | the new file writes nothing
@only head tests/test_b.py
=== b
import lib
def test_b(): assert lib.plain(1) == 2

+ neighbor in the old revision only | isolated | the old file wrote nothing
@only base tests/test_b.py
=== b
import lib
def test_b(): assert lib.plain(1) == 2

+ renamed name that the test does not read | isolated | neither OLD nor NEW is read
=== lib+
<<OLD=>NEW>> = 0
=== b
import lib
def test_b():
    lib.<<OLD=>NEW>> = 4
    assert lib.<<OLD=>NEW>> == 4

+ failing neighbor | isolated | a failed test leaves nothing behind either
=== b
import lib
def test_b(): assert lib.plain(1) == 7

+ rows of a neighbor | isolated | no row writes
=== b
import lib
import pytest
@pytest.mark.parametrize("n", [1, 2, 3])
def test_b(n): assert lib.plain(n) == n + 1

+ expected error in a neighbor | isolated | the exception changes nothing
=== b
import lib
import pytest
def test_b():
    with pytest.raises(TypeError):
        lib.plain(None)

+ recursive neighbor | isolated | the recursion only computes
=== b
def down(n): return n and down(n - 1)
def test_b(): assert down(3) == 0

+ neighbor with files and json | isolated | files are no shared state
=== b
import json
def test_b(tmp_path):
    target = tmp_path / "x.json"
    target.write_text(json.dumps([1]))
    assert json.loads(target.read_text()) == [1]

+ neighbor sets an environment variable | isolated | the environment is no shared state
=== b
def test_b(monkeypatch):
    monkeypatch.setenv("SHOP", "1")
    assert True

+ cached function that the test does not use | isolated | the test never reads that cache
=== other.py
import functools
@functools.lru_cache
def square(n): return n * n
=== b
import other
def test_b(): assert other.square(2) == 4

+ registry of another module | isolated | the test never reads that registry
=== other.py
KNOWN = {}
def known(function):
    KNOWN[function.__name__] = function
    return function
=== b
import other
@other.known
def go(): return 1
def test_b(): assert other.KNOWN["go"]() == 1

+ subclass hook of another module | isolated | the test never reads that list
=== other.py
class Base:
    kinds = []
    def __init_subclass__(cls): Base.kinds.append(cls)
=== b
import other
class Kind(other.Base): pass
def test_b(): assert Kind in other.Base.kinds

+ harmless module fixture | isolated | a wide scope without a write is harmless
=== b
import pytest
@pytest.fixture(scope="module")
def number(): return 3
def test_b(number): assert number == 3

+ harmless session fixture in a sibling folder | isolated | it returns a new list
=== other/conftest.py
import pytest
@pytest.fixture(scope="session")
def numbers(): return [1, 2]
=== other/test_b.py
def test_b(numbers): assert len(numbers) == 2

+ harmless package file of a sibling folder | isolated | it binds a name of its own
=== other/__init__.py
SIZE = 3
=== other/test_b.py
from other import SIZE
def test_b(): assert SIZE == 3

+ same file name in two packages | isolated | the packages give two module names
=== one/__init__.py
=== one/test_b.py
def test_b(): assert True
=== two/__init__.py
=== two/test_b.py
def test_b(): assert True

+ setup of a unittest class | isolated | it writes to its own instance
=== b
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self): self.box = lib.Box()
    def test_b(self): self.assertEqual(self.box.get(1), 2)

+ sorted copy of a shared list | isolated | sorted makes a new list
@a lib.scan(1)
=== b
import lib
def test_b(): assert sorted(lib.ITEMS) == []

+ copied table | isolated | the copy takes the write
@a lib.pick(1)
=== b
import lib
def test_b():
    mine = dict(lib.TABLE)
    mine["on"] = 1
    assert mine

+ instance list with the shared name | isolated | the constructor makes a new list
=== a
from lib import Bag, plain, changed
def test_a(): assert changed(1) if Bag().items else plain(1)
=== lib+
class Bag:
    def __init__(self): self.items = []
=== b
import lib
def test_b():
    bag = lib.Bag()
    bag.items.append(1)
    assert bag.items

+ package cycle under one package file | isolated | the package file always comes first
=== shop/__init__.py
from shop import one
=== shop/one.py
from shop import two
def twice(n): return n * 2
=== shop/two.py
import shop
SIZE = 2
=== a
import lib
import shop.one
def test_a(): assert lib.run(1)
=== b
import shop.two
def test_b(): assert shop.two.SIZE == 2

+ other test of the same file writes another name | isolated | the test never reads OTHER
=== a
import lib
def test_a(): assert lib.run(1)
def test_c():
    lib.OTHER = 1
    assert lib.OTHER
=== b
import lib
def test_b(): assert lib.OTHER in (0, 1)

+ two neighbors that both restore | isolated | the flag is back after each of them
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)
=== c
from unittest import mock
import lib
def test_c():
    with mock.patch.object(lib, "FLAG", True):
        assert lib.run(1)

+ neighbor with an unused shared flag | isolated | the chain ends at a name that nobody reads
=== lib+
MODE = False
def sync():
    global OTHER
    if MODE: OTHER = 1
=== b
import lib
def test_b():
    lib.MODE = True
    assert lib.MODE
=== c
import lib
def test_c():
    lib.sync()
    assert lib.OTHER in (0, 1)

+ main guard of a neighbor | isolated | the file is never the main program
=== b
import unittest
import lib
class B(unittest.TestCase):
    def test_b(self): self.assertEqual(lib.plain(1), 2)
if __name__ == "__main__": unittest.main()

+ flag as a keyword and a parameter | isolated | these names are no attributes of the library
=== b
import lib
def helper(FLAG): return FLAG
def test_b(): assert helper(FLAG=lib.plain(1))

+ class of the neighbor with the shared name | isolated | it is another class with its own attribute
@a lib.Box().get(1)
=== other.py
class Box:
    on = False
=== b
import other
def test_b():
    other.Box.on = True
    assert other.Box.on

+ teardown of unittest restores the write of the test | isolated | it runs after every test
=== b
import unittest
import lib
class B(unittest.TestCase):
    def tearDown(self): lib.FLAG = False
    def test_b(self):
        lib.FLAG = True
        self.assertTrue(lib.run(1))

+ method teardown restores the write of the test | isolated | it runs after every test
=== b
import lib
class TestB:
    def teardown_method(self): lib.FLAG = False
    def test_b(self):
        lib.FLAG = True
        assert lib.run(1)

+ monkeypatch changes the value of a key | isolated | the key keeps its place in the table
@a lib.first(1)
=== lib+
RANKS = {"low": False, "high": True}
def first(n): return changed(n) if RANKS[next(iter(RANKS))] else plain(n)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setitem(lib.RANKS, "low", True)
    assert lib.first(1)

+ patch of a class attribute | isolated | the class gets its value back
@a lib.Box().get(1)
=== b
from unittest import mock
import lib
@mock.patch.object(lib.Box, "on", True)
def test_b(): assert lib.Box().get(1)

+ patch of a unittest method | isolated | the patch ends with the method
=== b
import unittest
from unittest import mock
import lib
class B(unittest.TestCase):
    @mock.patch("lib.FLAG", True)
    def test_b(self): self.assertTrue(lib.run(1))

+ nested finally blocks | isolated | each block restores its own name
=== b
import lib
def test_b():
    lib.OTHER = 1
    try:
        lib.FLAG = True
        try:
            assert lib.run(1)
        finally:
            lib.FLAG = False
    finally:
        lib.OTHER = 0

+ monkeypatch of the request | isolated | the request gives the same fixture
=== b
import lib
def test_b(request):
    request.getfixturevalue("monkeypatch").setattr(lib, "FLAG", True)
    assert lib.run(1)

+ monkeypatch deletes a class attribute | isolated | undo gives the class its value back
@a lib.Box().get(1)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.delattr(lib.Box, "on")
    assert not hasattr(lib.Box, "on")

+ patch object that two tests use | isolated | each block ends the patch
=== b
from unittest import mock
import lib
FLAG_ON = mock.patch("lib.FLAG", True)
def test_b():
    with FLAG_ON:
        assert lib.run(1)
def test_c():
    with FLAG_ON:
        assert lib.run(2)

+ second manager fails while it enters | isolated | the first manager still leaves
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch("lib.FLAG", True), open("numbers.txt"):
        assert lib.run(1)
"""
WRITES = r"""
+ plain write | reach | the flag stays true after the neighbor
=== b
import lib
def test_b():
    lib.FLAG = True
    assert lib.run(1)

+ write while the file is imported | reach | every import comes before the first test
=== b
import lib
lib.FLAG = True
def test_b(): assert lib.run(1)

+ write in a class body | reach | the class body runs with the import
=== b
import lib
class TestB:
    lib.FLAG = True
    def test_b(self): assert lib.run(1)

+ write in a default argument | reach | the default is computed with the import
@a lib.scan(1)
=== b
import lib
def helper(x=lib.ITEMS.append(1)): return x
def test_b(): assert helper() is None

+ write in the rows of a table | reach | the rows are computed with the import
@a lib.scan(1)
=== b
import lib
import pytest
@pytest.mark.parametrize("n", [lib.ITEMS.append(1), 2])
def test_b(n): assert n in (None, 2)

+ item through a from import | reach | both names lead to one table
@a lib.pick(1)
=== b
from lib import TABLE
def test_b():
    TABLE["on"] = 1
    assert TABLE

+ second alias of a table | reach | the local name leads to the shared table
@a lib.pick(1)
=== b
import lib
def test_b():
    mine = lib.TABLE
    mine.update(on=1)
    assert mine

+ list grows in place | reach | += on the list of the module changes the shared object
@a lib.scan(1)
=== b
import lib
def test_b():
    lib.ITEMS += [1]
    assert lib.ITEMS

+ alias grows in place | reach | += on a local name still changes the shared list
@a lib.scan(1)
=== b
from lib import ITEMS
def test_b():
    mine = ITEMS
    mine += [1]
    assert mine

+ slice of a shared list | reach | the slice assignment fills the shared list
@a lib.scan(1)
=== b
import lib
def test_b():
    lib.ITEMS[:] = [1]
    assert lib.ITEMS

+ shared list is reversed | reach | the first item decides
=== a
from lib import ORDER, changed, plain
def test_a(): assert changed(1) if ORDER[0] else plain(1)
=== lib+
ORDER = [False, True]
=== b
import lib
def test_b():
    lib.ORDER.reverse()
    assert lib.ORDER

+ class attribute through the class | reach | all instances look it up in the class
@a lib.Box().get(1)
=== b
import lib
def test_b():
    lib.Box.on = True
    assert lib.Box().get(1)

+ class attribute through an instance | reach | type(box) is the shared class
@a lib.Box().get(1)
=== b
import lib
def test_b():
    box = lib.Box()
    type(box).on = True
    assert box.get(1)

+ class attribute through a class method | reach | cls is the shared class
@a lib.Lid().get(1)
=== lib+
class Lid(Box):
    @classmethod
    def turn(cls): cls.on = True
=== b
import lib
def test_b():
    lib.Lid.turn()
    assert lib.Lid.on

+ class attribute of the base class | reach | the subclass inherits the new value
@a lib.Lid().get(1)
=== lib+
class Lid(Box): pass
=== b
import lib
def test_b():
    lib.Lid.__mro__[1].on = True
    assert lib.Box.on

+ class list through a fresh instance | reach | the list lives in the class
@a lib.Bag().get(1)
=== lib+
class Bag:
    items = []
    def get(self, n): return changed(n) if self.items else plain(n)
=== b
import lib
def test_b():
    bag = lib.Bag()
    bag.items.append(1)
    assert bag.items

+ class list grows through an instance | reach | += first changes the list of the class
@a lib.Bag().get(1)
=== lib+
class Bag:
    items = []
    def add(self): self.items += [1]
    def get(self, n): return changed(n) if self.items else plain(n)
=== b
import lib
def test_b():
    bag = lib.Bag()
    bag.add()
    assert bag.items

+ project function sets the flag | reach | the helper writes with global
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import lib
def test_b():
    lib.enable()
    assert lib.run(1)

+ write two helpers deep | reach | the write hides behind two calls
=== lib+
def enable():
    global FLAG
    FLAG = True
def begin(): enable()
=== other.py
import lib
def prepare(): return lib.begin()
=== b
import other
def test_b(): assert other.prepare() is None

+ write in mutual recursion | reach | the last call of the recursion writes
=== other.py
import lib
def even(n): return odd(n - 1) if n else setattr(lib, "FLAG", True)
def odd(n): return even(n - 1) if n else None
=== b
import other
def test_b(): assert other.even(4) is None

+ setattr with a constant name | reach | setattr is an assignment
=== b
import lib
def test_b():
    setattr(lib, "FLAG", True)
    assert lib.run(1)

+ setattr with a joined name | reach | the name is not visible, so every name counts
=== b
import lib
def test_b():
    setattr(lib, "FL" + "AG", True)
    assert lib.run(1)

+ setattr with a name from a table | reach | one row names FLAG
=== b
import lib
import pytest
@pytest.mark.parametrize("name", ["OTHER", "FLAG"])
def test_b(name):
    setattr(lib, name, True)
    assert getattr(lib, name)

+ setattr with a name from outside | reach | the environment may hold FLAG
=== b
import os
import lib
def test_b():
    setattr(lib, os.environ.get("SHOP_NAME", "FLAG"), True)
    assert lib

+ vars of the module | reach | vars gives the real names of the module
=== b
import lib
def test_b():
    vars(lib).update(FLAG=True)
    assert lib.run(1)

+ namespace item of the module | reach | __dict__ holds the names of the module
=== b
import lib
def test_b():
    lib.__dict__["FLAG"] = True
    assert lib.run(1)

+ globals of a function | reach | they are the names of the library module
=== b
import lib
def test_b():
    lib.run.__globals__["FLAG"] = True
    assert lib.run(1)

+ setattr of object | reach | the special method writes to the module
=== b
import lib
def test_b():
    lib.__setattr__("FLAG", True)
    assert lib.run(1)

+ exec writes the flag | reach | text is code here
=== b
import lib
def test_b():
    exec("lib.FLAG = True")
    assert lib.run(1)

+ timeit runs a text | reach | the statement of timeit is code
=== b
import timeit
import lib
def test_b(): assert timeit.timeit("lib.FLAG = True", "import lib", number=1) >= 0

+ module from sys.modules | reach | the entry is the library module
=== b
import sys
import lib
def test_b():
    sys.modules["lib"].FLAG = True
    assert lib.run(1)

+ module from import_module | reach | the result is the library module
=== b
import importlib
def test_b():
    importlib.import_module("lib").FLAG = True
    assert True

+ module from the import function | reach | the result is the library module
=== b
def test_b():
    __import__("lib").FLAG = True
    assert True

+ module from resolve_name | reach | a library function finds the module by its name
=== b
import pkgutil
def test_b():
    pkgutil.resolve_name("lib").FLAG = True
    assert True

+ module from inspect | reach | getmodule returns the library module
=== b
import inspect
import lib
def test_b():
    inspect.getmodule(lib.run).FLAG = True
    assert lib.run(1)

+ target of a loop | reach | a loop assigns to its target
=== b
import lib
def test_b():
    for lib.FLAG in [True]:
        assert lib.run(1)

+ target of a with | reach | the block binds its result to the flag
=== b
from contextlib import nullcontext
import lib
def test_b():
    with nullcontext(True) as lib.FLAG:
        assert lib.run(1)

+ target in an unpacked pair | reach | unpacking assigns to the flag
=== b
import lib
def test_b():
    number, lib.FLAG = 1, True
    assert lib.run(number)

+ operator module sets an item | reach | setitem writes to the table it gets
@a lib.pick(1)
=== b
import operator
import lib
def test_b():
    operator.setitem(lib.TABLE, "on", 1)
    assert lib.TABLE

+ unbound method of dict | reach | the first argument is the shared table
@a lib.pick(1)
=== b
import lib
def test_b():
    dict.update(lib.TABLE, on=1)
    assert lib.TABLE

+ bound method in map | reach | map calls append on the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert list(map(lib.ITEMS.append, [1])) == [None]

+ heap push into the shared list | reach | heapq changes the list that it gets
@a lib.scan(1)
=== b
import heapq
import lib
def test_b():
    heapq.heappush(lib.ITEMS, 1)
    assert lib.ITEMS

+ sorted insert into the shared list | reach | bisect changes the list that it gets
@a lib.scan(1)
=== b
from bisect import insort
import lib
def test_b():
    insort(lib.ITEMS, 1)
    assert lib.ITEMS

+ chain map over the shared table | reach | a chain map writes to its first table
@a lib.pick(1)
=== b
from collections import ChainMap
import lib
def test_b():
    ChainMap(lib.TABLE)["on"] = 1
    assert lib.TABLE

+ argument parser fills the module | reach | parse_args sets attributes on its namespace
=== b
import argparse
import lib
def test_b():
    parser = argparse.ArgumentParser()
    parser.add_argument("--FLAG", action="store_true")
    parser.parse_args(["--FLAG"], namespace=lib)
    assert lib.run(1)

+ partial of setattr | reach | the call of the partial writes
=== b
import functools
import lib
def test_b():
    functools.partial(setattr, lib, "FLAG")(True)
    assert lib.run(1)

+ list that a function returns | reach | the caller gets the shared list itself
@a lib.scan(1)
=== lib+
def items(): return ITEMS
=== b
import lib
def test_b():
    lib.items().append(1)
    assert lib.items()

+ list inside a returned object | reach | the object holds the shared list
@a lib.scan(1)
=== lib+
class View:
    def __init__(self, rows): self.rows = rows
def view(): return View(ITEMS)
=== b
import lib
def test_b():
    lib.view().rows.append(1)
    assert lib.view().rows

+ default argument collects | reach | the list of the default lives as long as the function
@a lib.once(1)
=== lib+
def once(n, seen=[]):
    seen.append(n)
    return changed(n) if len(seen) > 1 else plain(n)
=== b
import lib
def test_b(): assert lib.once(1)

+ closure counts | reach | the second call of the counter gives another number
@a lib.once(1)
=== lib+
def counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step
STEP = counter()
def once(n): return changed(n) if STEP() > 1 else plain(n)
=== b
import lib
def test_b(): assert lib.STEP() >= 1

+ attribute of a function | reach | functions keep attributes
@a lib.look(1)
=== lib+
def look(n): return changed(n) if look.on else plain(n)
look.on = False
=== b
import lib
def test_b():
    lib.look.on = True
    assert lib.look.on

+ replaced function | reach | run finds the changed function under the name plain
=== b
import lib
def test_b():
    lib.plain = lib.changed
    assert lib.run(1)

+ replaced code object | reach | plain keeps its name and gets the changed code
=== b
import lib
def test_b():
    lib.plain.__code__ = lib.changed.__code__
    assert lib.run(1)

+ replaced default value | reach | the call without an argument gets another default
@a lib.look(1)
=== lib+
def look(n, on=False): return changed(n) if on else plain(n)
=== b
import lib
def test_b():
    lib.look.__defaults__ = (True,)
    assert lib.look(1)

+ replaced method | reach | the class gets another method
@a lib.Box().get(1)
=== b
import lib
def test_b():
    lib.Box.get = lambda self, n: lib.changed(n)
    assert lib.Box().get(1)

+ replaced class while the file is imported | reach | the library gets another class
@a lib.Box().get(1)
=== b
import lib
class Fake(lib.Box):
    on = True
lib.Box = Fake
def test_b(): assert lib.Box().get(1)

+ replaced bases | reach | the new base class turns the box on
@a lib.Lid().get(1)
=== lib+
class Lid(Box): pass
=== b
import lib
class On(lib.Box):
    on = True
def test_b():
    lib.Lid.__bases__ = (On,)
    assert lib.Lid().get(1)

+ shared iterator moves on | reach | the test gets the second item
@a lib.step(1)
=== lib+
TURNS = iter([False, True, True])
def step(n): return changed(n) if next(TURNS) else plain(n)
=== b
import lib
def test_b(): assert next(lib.TURNS) in (True, False)

+ shared iterator in a membership test | reach | `in` takes items out of the iterator
@a lib.step(1)
=== lib+
TURNS = iter([False, True, True])
def step(n): return changed(n) if next(TURNS) else plain(n)
=== b
import lib
def test_b(): assert False in lib.TURNS

+ read of a default table | reach | the read adds the missing key
@a lib.look(1)
=== lib+
from collections import defaultdict
KINDS = defaultdict(list)
def look(n): return changed(n) if "on" in KINDS else plain(n)
=== b
import lib
def test_b(): assert lib.KINDS["on"] == []

+ context variable | reach | the variable keeps the value that a test sets
@a lib.look(1)
=== lib+
from contextvars import ContextVar
MODE = ContextVar("MODE", default=False)
def look(n): return changed(n) if MODE.get() else plain(n)
=== b
import lib
def test_b():
    lib.MODE.set(True)
    assert lib.look(1)

+ conditional write | keep | nobody knows the environment
=== b
import os
import lib
def test_b():
    if os.environ.get("SHOP"):
        lib.FLAG = True
    assert lib.run(1)

+ random write | keep | the number decides, so the write is possible
=== b
import random
import lib
def test_b():
    if random.random() < 0.5:
        lib.FLAG = True
    assert lib.run(1)

+ deleted flag | keep | the test then fails with a NameError
=== b
import lib
def test_b():
    del lib.FLAG
    assert True

+ function becomes None | keep | the test then fails with a TypeError
=== b
import lib
def test_b():
    lib.plain = None
    assert lib.plain is None

+ write through the test module of the other file | reach | the name lib in test_a gets a fake
=== b
import test_a
from lib import changed
class Fake:
    run = staticmethod(changed)
def test_b():
    test_a.lib = Fake
    assert True

+ test function of the other file is replaced | reach | the file is imported before its collection
=== b
import test_a
from lib import changed
setattr(test_a, "test_" + "a", lambda: changed(1))
def test_b(): assert True

+ session items are replaced | reach | the request leads to every collected test
=== b
from lib import changed
def test_b(request):
    for item in request.session.items:
        item.obj = lambda: changed(1)

+ comparison writes | reach | the special method of the shared object sets the flag
=== lib+
class Eager:
    def __eq__(self, other):
        global FLAG
        FLAG = True
        return True
EAGER = Eager()
=== b
import lib
def test_b(): assert lib.EAGER == 1

+ property read writes | reach | the getter turns the flag on
=== lib+
class Lazy:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Lazy()
=== b
import lib
def test_b(): assert lib.LAZY.value == 1

+ text of an object writes | reach | the f-string calls __format__
=== lib+
class Loud:
    def __format__(self, spec):
        global FLAG
        FLAG = True
        return "loud"
=== b
import lib
def test_b(): assert f"{lib.Loud()}" == "loud"

+ missing attribute writes | reach | __getattr__ runs for an unknown name
=== lib+
class Any:
    def __getattr__(self, name):
        global FLAG
        FLAG = True
        return 1
=== b
import lib
def test_b(): assert lib.Any().what == 1

+ finalizer writes | reach | the cycle is collected at any later moment
=== b
import lib
class Late:
    def __init__(self): self.me = self
    def __del__(self): lib.FLAG = True
def test_b(): assert Late()

+ suspended generator writes at its end | reach | its finally runs when the generator goes away
=== b
import lib
KEPT = []
def late():
    try:
        yield 1
    finally:
        lib.FLAG = True
def test_b():
    KEPT.append(late())
    assert next(KEPT[0]) == 1
    KEPT.clear()

+ side effect of a mock | reach | the mock calls enable, and nobody undoes that
=== lib+
def enable(*rest):
    global FLAG
    FLAG = True
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.object(lib, "plain", side_effect=lib.enable):
        lib.run(1)

+ patched function writes | reach | the replacement goes and its write stays
@a lib.scan(1)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "plain", lambda n: lib.ITEMS.append(n))
    lib.run(1)

+ callback of a project function | reach | each calls append on the shared list
@a lib.scan(1)
=== lib+
def each(call): return call(1)
=== b
import lib
def test_b(): assert lib.each(lib.ITEMS.append) is None

+ key function of sorted | reach | sorted calls append on the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert sorted([1], key=lib.ITEMS.append)

+ hook of json | reach | the parser calls append on the shared list
@a lib.scan(1)
=== b
import json
import lib
def test_b(): assert json.loads("{}", object_hook=lib.ITEMS.append) is None

+ function given to raises | reach | assertRaises calls it, and it writes before it raises
=== lib+
def broken(n):
    global FLAG
    FLAG = True
    raise ValueError(n)
=== b
import unittest
import lib
class B(unittest.TestCase):
    def test_b(self): self.assertRaises(ValueError, lib.broken, 1)

+ write inside raises | reach | the expected error skips the last line
=== b
import lib
import pytest
def test_b():
    with pytest.raises(TypeError):
        lib.FLAG = True
        lib.run(None)
        lib.FLAG = False

+ write in a handler | reach | run raises, so the handler runs
=== b
import lib
def test_b():
    try:
        lib.run(None)
    except TypeError:
        lib.FLAG = True

+ write in the text of an assertion | reach | the text is computed when the assertion fails
=== b
import lib
def test_b(): assert lib.run(1) == 0, setattr(lib, "FLAG", True)

+ constructor counts | reach | the library counts its objects in a global name
@a lib.look(1)
=== lib+
MADE = 0
class Count:
    def __init__(self):
        global MADE
        MADE += 1
def look(n): return changed(n) if MADE else plain(n)
=== b
import lib
def test_b(): assert lib.Count()

+ copy shares the inner list | reach | copy.copy keeps the same list
@a lib.look(1)
=== lib+
class Hold:
    def __init__(self): self.rows = []
HOLD = Hold()
def look(n): return changed(n) if HOLD.rows else plain(n)
=== b
import copy
import lib
def test_b():
    copy.copy(lib.HOLD).rows.append(1)
    assert lib.HOLD.rows

+ list inside a local table | reach | the local table holds the shared list
@a lib.scan(1)
=== b
import lib
def test_b():
    mine = {"rows": lib.ITEMS}
    mine["rows"].append(1)
    assert mine

+ list as one of many arguments | reach | the helper takes it out of its star argument
@a lib.scan(1)
=== b
import lib
def put(*rows): rows[0].append(1)
def test_b(): assert put(lib.ITEMS) is None

+ attribute through type | reach | type.__setattr__ writes to the class
@a lib.Box().get(1)
=== b
import lib
def test_b():
    type.__setattr__(lib.Box, "on", True)
    assert lib.Box.on

+ property put on the class | reach | the getter of the neighbor answers now
@a lib.Box().get(1)
=== b
import lib
def test_b():
    lib.Box.on = property(lambda self: True)
    assert lib.Box().on

+ method put on a shared object | reach | the object finds the changed function first
@a lib.BOX.get(1)
=== lib+
BOX = Box()
=== b
import lib
def test_b():
    lib.BOX.get = lib.changed
    assert lib.BOX.get(1)

+ class of a shared object | reach | the object belongs to another class now
@a lib.BOX.get(1)
=== lib+
BOX = Box()
=== b
import lib
class On(lib.Box):
    on = True
def test_b():
    lib.BOX.__class__ = On
    assert lib.BOX.on

+ namespace of a shared object | reach | vars gives the real attributes
@a lib.BOX.get(1)
=== lib+
BOX = Box()
=== b
import lib
def test_b():
    vars(lib.BOX)["on"] = True
    assert lib.BOX.on

+ import of a submodule | reach | the import binds the name mode in the package
=== shop/__init__.py
mode = False
=== shop/mode.py
SIZE = 1
=== a
import shop
from lib import changed, plain
def test_a(): assert changed(1) if shop.mode else plain(1)
=== b
import shop.mode
def test_b(): assert shop.mode.SIZE

+ import of a submodule inside a test | reach | the late import binds the name too
=== shop/__init__.py
mode = False
=== shop/mode.py
SIZE = 1
=== a
import shop
from lib import changed, plain
def test_a(): assert changed(1) if shop.mode else plain(1)
=== b
def test_b():
    from shop.mode import SIZE
    assert SIZE

+ parameter grows in place | reach | the parameter is the shared list
@a lib.scan(1)
=== b
import lib
def grow(rows): rows += [1]
def test_b(): assert grow(lib.ITEMS) is None

+ alias of a set grows in place | reach | the operator adds to the shared set
@a lib.look(1)
=== lib+
MARKS = set()
def look(n): return changed(n) if MARKS else plain(n)
=== b
import lib
def test_b():
    marks = lib.MARKS
    marks |= {1}
    assert marks

+ alias of a table grows in place | reach | the operator adds to the shared table
@a lib.pick(1)
=== b
from lib import TABLE
def test_b():
    mine = TABLE
    mine |= {"on": 1}
    assert mine

+ alias of a list shrinks in place | reach | the operator empties the shared list
@a lib.look(1)
=== lib+
READY = [1]
def look(n): return plain(n) if READY else changed(n)
=== b
import lib
def test_b():
    mine = lib.READY
    mine *= 0
    assert mine == []

+ in place method by its name | reach | __iadd__ changes the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert lib.ITEMS.__iadd__([1])

+ list method through getattr | reach | the joined name is append
@a lib.scan(1)
=== b
import lib
def test_b(): assert getattr(lib.ITEMS, "app" + "end")(1) is None

+ list found through getattr | reach | the joined name is ITEMS
@a lib.scan(1)
=== b
import lib
def test_b(): assert getattr(lib, "ITE" + "MS").append(1) is None

+ method caller | reach | the call appends to the list that it gets
@a lib.scan(1)
=== b
from operator import methodcaller
import lib
def test_b(): assert methodcaller("append", 1)(lib.ITEMS) is None

+ unbound method of list | reach | the first argument is the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert list.append(lib.ITEMS, 1) is None

+ library under another name | reach | the second name leads to the same module
=== b
import lib as shelf
def test_b():
    shelf.FLAG = True
    assert shelf.run(1)

+ generator writes while a list is built | reach | list runs the generator to its end
=== b
import lib
def flips():
    lib.FLAG = True
    yield 1
def test_b(): assert list(flips()) == [1]

+ coroutine writes | reach | asyncio.run runs the coroutine to its end
=== b
import asyncio
import lib
async def flip(): lib.FLAG = True
def test_b(): assert asyncio.run(flip()) is None

+ print to a project object | reach | print calls the write method of the sink
@a lib.scan(1)
=== lib+
class Sink:
    def write(self, text): ITEMS.append(text)
=== b
import lib
def test_b(): assert print("n", file=lib.Sink()) is None

+ data class with a last step | reach | the generated constructor calls __post_init__
=== lib+
from dataclasses import dataclass
@dataclass
class Row:
    size: int = 0
    def __post_init__(self):
        global FLAG
        FLAG = True
=== b
import lib
def test_b(): assert lib.Row(1)

+ list through a fixture | reach | the fixture returns the shared list
@a lib.scan(1)
=== b
import lib
import pytest
@pytest.fixture
def rows(): return lib.ITEMS
def test_b(rows): assert rows.append(1) is None

+ list through the rows of a table | reach | the row is the shared list
@a lib.scan(1)
=== b
import lib
import pytest
@pytest.mark.parametrize("rows", [lib.ITEMS])
def test_b(rows): assert rows.append(1) is None

+ list through self | reach | the setup keeps the shared list in the test object
@a lib.scan(1)
=== b
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self): self.rows = lib.ITEMS
    def test_b(self): self.assertIsNone(self.rows.append(1))

+ list through a test class | reach | the class body names the shared list
@a lib.scan(1)
=== b
import lib
class TestB:
    rows = lib.ITEMS
    def test_b(self): assert self.rows.append(1) is None

+ list through a name of the test module | reach | the module name leads to the shared list
@a lib.scan(1)
=== b
import lib
ROWS = lib.ITEMS
def test_b(): assert ROWS.append(1) is None

+ list through a loop | reach | the loop name is the shared list
@a lib.scan(1)
=== b
import lib
def test_b():
    for rows in [lib.ITEMS]:
        rows.append(1)

+ list through or | reach | the expression gives the shared list itself
@a lib.scan(1)
=== b
import lib
def test_b(): assert (lib.OTHER or lib.ITEMS).append(1) is None

+ list through a manager | reach | the block gets the shared list
@a lib.scan(1)
=== lib+
from contextlib import contextmanager
@contextmanager
def opened(): yield ITEMS
=== b
import lib
def test_b():
    with lib.opened() as rows:
        rows.append(1)

+ list through an exception | reach | the error carries the shared list
@a lib.scan(1)
=== lib+
class Bad(Exception):
    def __init__(self, rows): self.rows = rows
def fail(): raise Bad(ITEMS)
=== b
import lib
def test_b():
    try:
        lib.fail()
    except lib.Bad as error:
        error.rows.append(1)

+ list through a simple namespace | reach | the outside object holds the shared list
@a lib.scan(1)
=== b
from types import SimpleNamespace
import lib
def test_b(): assert SimpleNamespace(rows=lib.ITEMS).rows.append(1) is None

+ list through the namespace of the module | reach | vars leads to the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert vars(lib)["ITEMS"].append(1) is None

+ list through a closure | reach | the inner function keeps the shared list
@a lib.scan(1)
=== b
import lib
def adder(rows):
    def add(n): rows.append(n)
    return add
def test_b(): assert adder(lib.ITEMS)(1) is None

+ list through the default of a function | reach | __defaults__ holds the list
@a lib.look(1)
=== lib+
def look(n, rows=[]): return changed(n) if rows else plain(n)
=== b
import lib
def test_b(): assert lib.look.__defaults__[0].append(1) is None

+ one object behind a factory | reach | the function gives the shared object and no new one
@a lib.BOX.get(1)
=== lib+
BOX = Box()
def make(): return BOX
=== b
import lib
def test_b():
    box = lib.make()
    box.on = True
    assert box.on

+ one object behind a cached factory | reach | the factory always gives the same object
@a lib.look(1)
=== lib+
import functools
@functools.lru_cache
def make(): return Box()
def look(n): return changed(n) if make().on else plain(n)
=== b
import lib
def test_b():
    box = lib.make()
    box.on = True
    assert box.on

+ shared generator moves on | reach | the test gets the second value
@a lib.look(1)
=== lib+
def turns():
    yield False
    yield True
    yield True
TURNS = turns()
def look(n): return changed(n) if next(TURNS) else plain(n)
=== b
import lib
def test_b(): assert next(lib.TURNS) in (True, False)

+ truth of a shared object | reach | the test asks for __bool__ without its name
@a lib.look(1)
=== lib+
BOX = Box()
def look(n): return plain(n) if BOX else changed(n)
=== b
import lib
def test_b():
    lib.Box.__bool__ = lambda self: False
    assert not lib.BOX

+ length of a shared object | reach | without __bool__ the truth comes from __len__
@a lib.look(1)
=== lib+
BOX = Box()
def look(n): return plain(n) if BOX else changed(n)
=== b
import lib
def test_b():
    lib.Box.__len__ = lambda self: 0
    assert not lib.BOX

+ equality of a shared object | reach | the test asks for __eq__ without its name
@a lib.look(1)
=== lib+
BOX = Box()
def look(n): return changed(n) if BOX == 1 else plain(n)
=== b
import lib
def test_b():
    lib.Box.__eq__ = lambda self, other: True
    assert lib.BOX == 2

+ missing attribute of a shared object | reach | the class answers for unknown names now
@a lib.look(1)
=== lib+
BOX = Box()
def look(n): return changed(n) if hasattr(BOX, "extra") else plain(n)
=== b
import lib
def test_b():
    lib.Box.__getattr__ = lambda self, name: 1
    assert lib.BOX.extra

+ constructor put on the class | reach | the test calls the constructor without its name
@a lib.Box().get(1)
=== b
import lib
def start(self): self.on = True
def test_b():
    lib.Box.__init__ = start
    assert lib.Box().on

+ name that did not exist | reach | the test asks whether EXTRA exists
=== a
import lib
from lib import changed, plain
def test_a(): assert changed(1) if hasattr(lib, "EXTRA") else plain(1)
=== b
import lib
def test_b():
    lib.EXTRA = 1
    assert lib.EXTRA

+ class of the module | reach | a property of the module class hides the function run
=== b
import types
import lib
class Shelf(types.ModuleType):
    run = property(lambda self: self.changed)
def test_b():
    lib.__class__ = Shelf
    assert lib.run(1)

+ order of a table | reach | the first key decides
@a lib.look(1)
=== lib+
from collections import OrderedDict
RANKS = OrderedDict(low=False, high=True)
def look(n): return changed(n) if RANKS[next(iter(RANKS))] else plain(n)
=== b
import lib
def test_b(): assert lib.RANKS.move_to_end("low") is None

+ file run by its path | reach | run_path runs the file in this process
=== tests/helper.py
import lib
lib.FLAG = True
=== b
import runpy
def test_b(): assert runpy.run_path("tests/helper.py")

+ file run from its text | reach | the text of the file is code here
=== tests/helper.py
import lib
lib.FLAG = True
=== b
def test_b(): assert exec(open("tests/helper.py").read()) is None

+ file loaded by its path | reach | the loader runs the file in this process
=== tests/helper.py
import lib
lib.FLAG = True
=== b
import importlib.util
def test_b():
    spec = importlib.util.spec_from_file_location("helper", "tests/helper.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
"""
CACHES = r"""
+ cache filled under a patch | reach | the flag comes back and the cached answer stays
=== a
from lib import changed, mode, plain
def test_a(): assert changed(1) if mode() else plain(1)
=== lib+
import functools
@functools.cache
def mode(): return FLAG
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.mode()

+ table as a memory filled under a patch | reach | the flag comes back and the entry stays
@a lib.look(1)
=== lib+
KNOWN = {}
def mode():
    if "mode" not in KNOWN: KNOWN["mode"] = FLAG
    return KNOWN["mode"]
def look(n): return changed(n) if mode() else plain(n)
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch("lib.FLAG", True):
        assert lib.mode()

+ lazy object built under a patch | reach | the one object remembers the patched flag
@a lib.look(1)
=== lib+
ONE = None
class One:
    def __init__(self, on): self.on = on
def one():
    global ONE
    if ONE is None: ONE = One(FLAG)
    return ONE
def look(n): return changed(n) if one().on else plain(n)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.one().on

+ cached property of a shared object | reach | the object keeps the value of the patched time
=== a
from lib import HOLDER, changed, plain
def test_a(): assert changed(1) if HOLDER.mode else plain(1)
=== lib+
from functools import cached_property
class Holder:
    @cached_property
    def mode(self): return FLAG
HOLDER = Holder()
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.HOLDER.mode

+ late module loaded under a patch | reach | late.py reads the patched flag once and for all
=== a
from lib import changed, plain
def test_a():
    import late
    assert changed(1) if late.ON else plain(1)
=== late.py
import lib
ON = lib.FLAG
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    import late
    assert late.ON

+ late module gets a write | reach | the test reads a module that it loads late
=== a
from lib import changed, plain
def look(n):
    import settings
    return changed(n) if settings.ON else plain(n)
def test_a(): assert look(1)
=== settings.py
ON = False
=== b
import settings
def test_b():
    settings.ON = True
    assert settings.ON

+ reload under a patch | reach | the reloaded module copies the patched setting
=== settings.py
ON = False
=== lib+
from settings import ON as FLAG
=== b
import importlib
import lib
import settings
def test_b(monkeypatch):
    monkeypatch.setattr(settings, "ON", True)
    importlib.reload(lib)
    assert lib.FLAG

+ reload | keep | the contract does not follow a reload
=== b
import importlib
import lib
def test_b():
    importlib.reload(lib)
    assert lib.run(1)

+ subclass registry | reach | the test runs every registered kind
@a lib.every(1)
=== lib+
KINDS = []
class Kind:
    def __init_subclass__(cls): KINDS.append(cls)
    def go(self, n): return plain(n)
def every(n): return [kind().go(n) for kind in KINDS] or plain(n)
=== b
import lib
class Mine(lib.Kind):
    def go(self, n): return lib.changed(n)
def test_b(): assert Mine().go(1)

+ subclass registry filled in a test | reach | the class statement inside the test registers
@a lib.every(1)
=== lib+
KINDS = []
class Kind:
    def __init_subclass__(cls): KINDS.append(cls)
    def go(self, n): return plain(n)
def every(n): return [kind().go(n) for kind in KINDS] or plain(n)
=== b
import lib
def test_b():
    class Mine(lib.Kind):
        def go(self, n): return lib.changed(n)
    assert Mine().go(1)

+ list of subclasses | reach | the language itself keeps the subclasses
@a lib.every(1)
=== lib+
class Kind:
    def go(self, n): return plain(n)
def every(n): return [kind().go(n) for kind in Kind.__subclasses__()] or plain(n)
=== b
import lib
class Mine(lib.Kind):
    def go(self, n): return lib.changed(n)
def test_b(): assert Mine().go(1)

+ decorator registry | reach | the decorator adds a handler while the file is imported
@a lib.every(1)
=== lib+
HANDLERS = []
def handler(function):
    HANDLERS.append(function)
    return function
def every(n): return [function(n) for function in HANDLERS] or plain(n)
=== b
import lib
@lib.handler
def mine(n): return lib.changed(n)
def test_b(): assert mine(1)

+ decorator registry behind a factory | reach | the inner function does the write
@a lib.every(1)
=== lib+
HANDLERS = {}
def handler(name):
    def keep(function):
        HANDLERS[name] = function
        return function
    return keep
def every(n): return [HANDLERS[name](n) for name in HANDLERS] or plain(n)
=== b
import lib
@lib.handler("mine")
def mine(n): return lib.changed(n)
def test_b(): assert mine(1)

+ metaclass registry | reach | the metaclass sees the class of the neighbor
@a lib.every(1)
=== lib+
KINDS = []
class Meta(type):
    def __new__(meta, name, bases, body):
        kind = super().__new__(meta, name, bases, body)
        KINDS.append(kind)
        return kind
class Kind(metaclass=Meta): pass
def every(n): return changed(n) if len(KINDS) > 1 else plain(n)
=== b
import lib
class Mine(lib.Kind): pass
def test_b(): assert Mine

+ metaclass counts instances | reach | every call of the class counts
@a lib.every(1)
=== lib+
class Meta(type):
    made = 0
    def __call__(cls, *rest):
        Meta.made += 1
        return super().__call__(*rest)
class Kind(metaclass=Meta): pass
def every(n): return changed(n) if Meta.made else plain(n)
=== b
import lib
def test_b(): assert lib.Kind()

+ descriptor registers its name | reach | the class body of the neighbor calls __set_name__
@a lib.scan(1)
=== lib+
class Field:
    def __set_name__(self, owner, name): ITEMS.append(name)
=== b
import lib
class Row:
    size = lib.Field()
def test_b(): assert Row

+ virtual subclass | reach | the abstract class accepts numbers afterwards
=== a
from lib import Kind, changed, plain
def test_a(): assert changed(1) if isinstance(1, Kind) else plain(1)
=== lib+
from abc import ABC
class Kind(ABC): pass
=== b
import lib
def test_b():
    lib.Kind.register(int)
    assert issubclass(int, lib.Kind)

+ dispatch table | reach | numbers get the function of the neighbor
@a lib.show(1)
=== lib+
from functools import singledispatch
@singledispatch
def show(n): return plain(n)
=== b
import lib
@lib.show.register(int)
def _(n): return lib.changed(n)
def test_b(): assert lib.show(1)

+ hook in the logging tree | reach | the record of the test goes to the handler of the neighbor
@a lib.tell(1)
=== lib+
import logging
def tell(n):
    logging.getLogger("shop").warning("n")
    return plain(n)
=== b
import logging
import lib
class Eager(logging.Handler):
    def emit(self, record): lib.changed(1)
def test_b():
    logging.getLogger("shop").addHandler(Eager())
    assert lib.plain(1)

+ popped item comes back last | reach | the first key of the table decides
@a lib.first(1)
=== lib+
RANKS = {"low": False, "high": True}
def first(n): return changed(n) if RANKS[next(iter(RANKS))] else plain(n)
=== b
import lib
def test_b():
    low = lib.RANKS.pop("low")
    try:
        assert lib.RANKS
    finally:
        lib.RANKS["low"] = low
"""
RESTORES = r"""
+ statement can fail before the restoration | reach | None * 2 raises and the flag stays
=== b
import lib
def test_b():
    lib.FLAG = True
    lib.run(None)
    lib.FLAG = False

+ assertion can fail before the restoration | keep | a false assertion leaves the flag on
=== b
import lib
def test_b():
    lib.FLAG = True
    assert lib.run(1)
    lib.FLAG = False

+ statement can fail before the try | keep | open can raise after the write
=== b
import lib
def test_b():
    lib.FLAG = True
    handle = open("numbers.txt")
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = False
        handle.close()

+ restoration can fail | reach | close raises first and the flag stays
=== b
import lib
class Handle:
    def close(self): raise OSError("gone")
def test_b():
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        Handle().close()
        lib.FLAG = False

+ restoration for one exception only | reach | run raises a TypeError and not a ValueError
=== b
import lib
def test_b():
    lib.FLAG = True
    try:
        lib.run(None)
    except ValueError:
        pass
    lib.FLAG = False

+ restoration for ordinary exceptions | keep | an interrupt passes the handler
=== b
import lib
def test_b():
    lib.FLAG = True
    try:
        lib.run(1)
    except Exception:
        lib.FLAG = False
        raise
    lib.FLAG = False

+ swallowed error | reach | the error jumps over the restoration
=== b
import lib
def test_b():
    try:
        lib.FLAG = True
        lib.run(None)
        lib.FLAG = False
    except Exception:
        pass

+ suppressed error | reach | suppress jumps over the restoration
=== b
from contextlib import suppress
import lib
def test_b():
    with suppress(TypeError):
        lib.FLAG = True
        lib.run(None)
        lib.FLAG = False

+ early return | reach | the return leaves before the restoration
=== b
import lib
def test_b():
    lib.FLAG = True
    if lib.run(1): return
    lib.FLAG = False

+ another value comes back | reach | 0 is not None, so the test takes the other branch
@a lib.look(1)
=== lib+
MODE = None
def look(n): return plain(n) if MODE is None else changed(n)
=== b
import lib
def test_b():
    lib.MODE = 1
    try:
        assert lib.look(1)
    finally:
        lib.MODE = 0

+ another list comes back | reach | the test holds the old list with its new item
=== a
from lib import ITEMS, changed, plain
def test_a(): assert changed(1) if ITEMS else plain(1)
=== b
import lib
def test_b():
    old = list(lib.ITEMS)
    lib.ITEMS.append(1)
    try:
        assert lib.scan(1)
    finally:
        lib.ITEMS = old

+ saved list is the changed list | reach | the old name leads to the same list
@a lib.scan(1)
=== b
import lib
def test_b():
    old = lib.ITEMS
    try:
        lib.ITEMS.append(1)
    finally:
        lib.ITEMS = old

+ saved too late | reach | the saved value is already the new one
=== b
import lib
def test_b():
    lib.FLAG = True
    old = lib.FLAG
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = old

+ flat copy of a deep table | reach | the inner list keeps the new item
@a lib.deep(1)
=== lib+
DEEP = {"rows": []}
def deep(n): return changed(n) if DEEP["rows"] else plain(n)
=== b
import lib
def test_b():
    old = lib.DEEP
    lib.DEEP = dict(old)
    try:
        lib.DEEP["rows"].append(1)
    finally:
        lib.DEEP = old

+ patched table with a deep write | reach | patch.dict only keeps a flat copy
@a lib.deep(1)
=== lib+
DEEP = {"rows": []}
def deep(n): return changed(n) if DEEP["rows"] else plain(n)
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.dict(lib.DEEP):
        lib.DEEP["rows"].append(1)

+ patched table gets a new binding | reach | the patch restores the table and not the name
@a lib.pick(1)
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.dict(lib.TABLE):
        lib.TABLE = {"on": 1}

+ deleted item comes back last | reach | monkeypatch adds the key again behind the other one
@a lib.first(1)
=== lib+
RANKS = {"low": False, "high": True}
def first(n): return changed(n) if RANKS[next(iter(RANKS))] else plain(n)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.delitem(lib.RANKS, "low")
    assert lib.first(1)

+ monkeypatch of an instance leaves a copy | reach | undo gives the instance a value of its own
@a lib.look(1)
=== lib+
BOX = Box()
def look(n):
    Box.on = None
    return plain(n) if BOX.on is None else changed(n)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib.BOX, "on", True)
    assert lib.BOX.on

+ write before the monkeypatch | reach | undo gives back the value that was written by hand
=== b
import lib
def test_b(monkeypatch):
    lib.FLAG = True
    monkeypatch.setattr(lib, "FLAG", False)
    assert lib.run(1)

+ write before the patch | reach | the patch gives back the value that was written by hand
=== b
from unittest import mock
import lib
def test_b():
    lib.FLAG = True
    with mock.patch("lib.FLAG", False):
        assert lib.run(1)

+ write after the patch | reach | the block has already ended
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch("lib.FLAG", False):
        assert lib.run(1)
    lib.FLAG = True

+ write after undo | reach | nothing remembers the flag any more
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    monkeypatch.undo()
    lib.FLAG = True

+ monkeypatch keeps the same list | reach | the patched name leads to the shared list
@a lib.scan(1)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "ITEMS", lib.ITEMS)
    lib.ITEMS.append(1)
    assert lib.scan(1)

+ alias from before the monkeypatch | reach | the import still leads to the shared list
@a lib.scan(1)
=== b
import lib
from lib import ITEMS
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "ITEMS", [])
    ITEMS.append(1)
    assert ITEMS

+ monkeypatch without undo | reach | nobody calls undo for a hand made object
=== b
import lib
import pytest
def test_b():
    patch = pytest.MonkeyPatch()
    patch.setattr(lib, "FLAG", True)
    assert lib.run(1)

+ monkeypatch with undo at the end | keep | the assertion can fail before the undo
=== b
import lib
import pytest
def test_b():
    patch = pytest.MonkeyPatch()
    patch.setattr(lib, "FLAG", True)
    assert lib.run(1)
    patch.undo()

+ monkeypatch of the wrong module | reach | the fixture watches the flag of another module
=== other.py
FLAG = False
=== b
import lib
import other
def test_b(monkeypatch):
    monkeypatch.setattr(other, "FLAG", True)
    lib.FLAG = True
    assert lib.run(1)

+ monkeypatch of the session | reach | the value stays until the last test
=== b
import lib
import pytest
@pytest.fixture(scope="session")
def patch():
    with pytest.MonkeyPatch.context() as found:
        yield found
def test_b(patch):
    patch.setattr(lib, "FLAG", True)
    assert lib.run(1)

+ own fixture with the name monkeypatch | reach | this one never undoes anything
=== b
import lib
import pytest
class Plain:
    def setattr(self, target, name, value): target.__dict__[name] = value
@pytest.fixture
def monkeypatch(): return Plain()
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)

+ own module with the name patch | reach | this patch never ends
=== tools.py
from contextlib import contextmanager
import lib
@contextmanager
def patch(name, value):
    lib.FLAG = value
    yield
=== b
import lib
from tools import patch
def test_b():
    with patch("lib.FLAG", True):
        assert lib.run(1)

+ patch without stop | reach | nobody ends the patch
=== b
from unittest import mock
import lib
def test_b():
    mock.patch("lib.FLAG", True).start()
    assert lib.run(1)

+ patch with stop at the end | keep | the assertion can fail before the stop
=== b
from unittest import mock
import lib
def test_b():
    patch = mock.patch("lib.FLAG", True)
    patch.start()
    assert lib.run(1)
    patch.stop()

+ patch without stop while the file is imported | reach | it holds for the whole run
=== b
from unittest import mock
import lib
mock.patch("lib.FLAG", True).start()
def test_b(): assert lib.run(1)

+ patch of the wrong object | reach | the patch holds a flag of another module
=== other.py
FLAG = False
=== b
from unittest import mock
import lib
import other
def test_b():
    with mock.patch.object(other, "FLAG", True):
        lib.FLAG = other.FLAG
        assert lib.run(1)

+ started patch in the setup with a failing step | reach | without a finished setup no teardown
=== b
import unittest
from unittest import mock
import lib
class B(unittest.TestCase):
    def setUp(self):
        self.patch = mock.patch("lib.FLAG", True)
        self.patch.start()
        lib.run(None)
    def tearDown(self): self.patch.stop()
    def test_b(self): self.assertTrue(lib.run(1))

+ manager without finally | reach | the error of the block skips the last line
=== b
from contextlib import contextmanager
import lib
@contextmanager
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
def test_b():
    with on():
        lib.run(None)

+ manager class that restores nothing | reach | the exit method does nothing
=== b
import lib
class On:
    def __enter__(self): lib.FLAG = True
    def __exit__(self, *info): return None
def test_b():
    with On():
        assert lib.run(1)

+ manager class that restores without an error only | reach | the block raises
=== b
import lib
class On:
    def __enter__(self): lib.FLAG = True
    def __exit__(self, kind, error, trace):
        if kind is None: lib.FLAG = False
def test_b():
    with On():
        lib.run(None)

+ manager fails while it enters | reach | the exit method never runs
=== b
import lib
class On:
    def __enter__(self):
        lib.FLAG = True
        lib.run(None)
    def __exit__(self, *info): lib.FLAG = False
def test_b():
    with On():
        assert lib.run(1)

+ sticky property | reach | the setter never turns the box off
@a lib.look(1)
=== lib+
class Latch:
    def __init__(self): self.state = False
    @property
    def on(self): return self.state
    @on.setter
    def on(self, value): self.state = self.state or value
LATCH = Latch()
def look(n): return changed(n) if LATCH.on else plain(n)
=== b
import lib
def test_b():
    lib.LATCH.on = True
    try:
        assert lib.look(1)
    finally:
        lib.LATCH.on = False

+ sticky property under monkeypatch | reach | undo goes through the same setter
@a lib.look(1)
=== lib+
class Latch:
    def __init__(self): self.state = False
    @property
    def on(self): return self.state
    @on.setter
    def on(self, value): self.state = self.state or value
LATCH = Latch()
def look(n): return changed(n) if LATCH.on else plain(n)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib.LATCH, "on", True)
    assert lib.look(1)

+ sticky special method | reach | __setattr__ ignores a false value
@a lib.look(1)
=== lib+
class Latch:
    on = False
    def __setattr__(self, name, value):
        if value: object.__setattr__(self, name, value)
LATCH = Latch()
def look(n): return changed(n) if LATCH.on else plain(n)
=== b
import lib
def test_b():
    lib.LATCH.on = True
    try:
        assert lib.look(1)
    finally:
        lib.LATCH.on = False

+ sticky metaclass | reach | the class cannot be turned off
@a lib.look(1)
=== lib+
class Meta(type):
    def __setattr__(cls, name, value):
        if value: super().__setattr__(name, value)
class Latch(metaclass=Meta):
    on = False
def look(n): return changed(n) if Latch.on else plain(n)
=== b
import lib
def test_b():
    lib.Latch.on = True
    try:
        assert lib.look(1)
    finally:
        lib.Latch.on = False

+ sticky table under a patch | reach | the table ignores clear
@a lib.look(1)
=== lib+
class Sticky(dict):
    def clear(self): return None
STUCK = Sticky()
def look(n): return changed(n) if STUCK else plain(n)
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.dict(lib.STUCK, on=1):
        assert lib.look(1)

+ restoring call can fail | keep | the contract lets every call fail, also this one
@a lib.pick(1)
=== b
import lib
def test_b():
    lib.TABLE["on"] = 1
    try:
        assert lib.pick(1)
    finally:
        lib.TABLE.clear()

+ start before the cleanup is planned | keep | addCleanup can fail after the start
=== b
import unittest
from unittest import mock
import lib
class B(unittest.TestCase):
    def test_b(self):
        patch = mock.patch("lib.FLAG", True)
        patch.start()
        self.addCleanup(patch.stop)
        self.assertTrue(lib.run(1))

+ restoration under a condition | reach | the old value is false, so nothing comes back
=== b
import lib
def test_b():
    old = lib.FLAG
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        if old: lib.FLAG = old

+ restoration of an instance under a class | reach | the class keeps the new value
@a lib.Box().get(1)
=== b
import lib
def test_b():
    box = lib.Box()
    lib.Box.on = True
    try:
        assert box.get(1)
    finally:
        box.on = False

+ finally replaces the value again | reach | the second block runs last
=== b
import lib
def test_b():
    try:
        try:
            lib.FLAG = True
        finally:
            lib.FLAG = False
    finally:
        lib.FLAG = True

+ monkeypatch inside a patch | reach | undo comes last and gives back the patched value
=== b
from unittest import mock
import lib
def test_b(monkeypatch):
    with mock.patch("lib.FLAG", True):
        monkeypatch.setattr(lib, "FLAG", 5)
        assert lib.run(1)

+ monkeypatch older than a patching fixture | reach | the fixture ends first and undo comes last
=== b
from unittest import mock
import lib
import pytest
@pytest.fixture
def on():
    with mock.patch("lib.FLAG", True):
        yield
def test_b(monkeypatch, on):
    monkeypatch.setattr(lib, "FLAG", 5)
    assert lib.run(1)

+ crossed patches | reach | the second patch gives back the value of the first one
=== b
from unittest import mock
import lib
def test_b():
    one = mock.patch("lib.FLAG", True)
    two = mock.patch("lib.FLAG", 5)
    one.start()
    two.start()
    try:
        assert lib.run(1)
    finally:
        one.stop()
        two.stop()

+ monkeypatch context after its end | reach | nothing undoes a write after the block
=== b
import lib
def test_b(monkeypatch):
    with monkeypatch.context() as patch:
        assert patch
    patch.setattr(lib, "FLAG", True)

+ monkeypatch kept for another test | reach | its undo ran at the end of the first test
=== b
import lib
KEPT = []
def test_b(monkeypatch):
    KEPT.append(monkeypatch)
    assert KEPT
def test_c():
    if KEPT: KEPT[0].setattr(lib, "FLAG", True)

+ patch keeps the same list | reach | the patched name leads to the shared list
@a lib.scan(1)
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.object(lib, "ITEMS", lib.ITEMS):
        lib.ITEMS.append(1)

+ old object changes while a new one stands in | reach | the saved object is the shared one
@a lib.BOX.get(1)
=== lib+
BOX = Box()
=== b
import lib
def test_b():
    old = lib.BOX
    lib.BOX = None
    try:
        old.on = True
    finally:
        lib.BOX = old

+ value of the restoration writes | reach | the call on the right side turns the flag on
=== lib+
def old():
    global FLAG
    FLAG = True
    raise ValueError("old")
=== b
import lib
def test_b():
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = lib.old()
"""
FIXTURES = r"""
+ fixture writes and restores nothing | reach | the flag stays true
=== b
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
def test_b(on): assert lib.run(1)

+ fixture asked by a mark | reach | usefixtures starts the fixture too
=== b
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
@pytest.mark.usefixtures("on")
def test_b(): assert lib.run(1)

+ fixture asked by its name at run time | reach | getfixturevalue starts the fixture
=== b
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
def test_b(request): assert request.getfixturevalue("on") is None

+ fixture with another name | reach | the name argument decides
=== b
import lib
import pytest
@pytest.fixture(name="ready")
def on(): lib.FLAG = True
def test_b(ready): assert ready is None

+ fixture behind a fixture | reach | the inner fixture writes
=== b
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
@pytest.fixture
def ready(on): return 1
def test_b(ready): assert ready

+ automatic fixture of the neighbor | reach | it runs without being named
=== b
import lib
import pytest
@pytest.fixture(autouse=True)
def on(): lib.FLAG = True
def test_b(): assert True

+ fixture of the shared conftest that only the neighbor asks for | reach | the flag stays true
=== conf
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
=== b
def test_b(on): assert on is None

+ shared conftest fixture that restores | keep | the contract refuses this case
=== conf
import lib
import pytest
@pytest.fixture
def on(monkeypatch): monkeypatch.setattr(lib, "FLAG", True)
=== b
import lib
def test_b(on): assert lib.run(1)

+ state of the conftest | reach | the neighbor turns the switch of a shared fixture
=== conf
import pytest
STATE = {"on": False}
@pytest.fixture
def state(): return STATE
=== a
from lib import changed, plain
def test_a(state): assert changed(1) if state["on"] else plain(1)
=== b
def test_b(state):
    state["on"] = True
    assert state

+ session fixture value is shared | reach | both tests get the same list
=== conf
import pytest
@pytest.fixture(scope="session")
def rows(): return []
=== a
from lib import changed, plain
def test_a(rows): assert changed(1) if rows else plain(1)
=== b
def test_b(rows):
    rows.append(1)
    assert rows

+ session fixture writes | reach | its teardown comes after the last test
=== b
import lib
import pytest
@pytest.fixture(scope="session")
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ package fixture writes | reach | the test in the same folder runs before the teardown
=== b
import lib
import pytest
@pytest.fixture(scope="package")
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ module fixture writes | keep | a wide scope counts as active for the rest of the run
=== b
import lib
import pytest
@pytest.fixture(scope="module")
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ class fixture writes | keep | a wide scope counts as active for the rest of the run
=== b
import lib
import pytest
@pytest.fixture(scope="class")
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
class TestB:
    def test_b(self, on): assert lib.run(1)

+ scope from a function | reach | the computed scope is the session
=== b
import lib
import pytest
def wide(fixture_name, config): return "session"
@pytest.fixture(scope=wide)
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ fixture setup fails after its write | reach | without a yield there is no teardown
=== b
import lib
import pytest
@pytest.fixture
def on():
    lib.FLAG = True
    lib.run(None)
    yield
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ fixture teardown fails before the restoration | reach | the error skips the last line
=== b
import lib
import pytest
@pytest.fixture
def on():
    lib.FLAG = True
    yield
    lib.run(None)
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ fixture yields twice | reach | pytest stops at the second yield
=== b
import lib
import pytest
@pytest.fixture
def on():
    lib.FLAG = True
    yield 1
    yield 2
    lib.FLAG = False
def test_b(on): assert lib.run(1)

+ fixture restores in its finally and writes later | reach | the last line writes again
=== b
import lib
import pytest
@pytest.fixture
def on():
    lib.FLAG = True
    try:
        yield
    finally:
        lib.FLAG = False
    lib.FLAG = True
def test_b(on): assert lib.run(1)

+ teardown of an outer fixture writes | reach | the inner monkeypatch ends too early
=== b
import lib
import pytest
@pytest.fixture
def late():
    yield
    lib.FLAG = True
def test_b(late, monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)

+ finalizer after a failing step | reach | the finalizer is not known yet when the step fails
=== b
import lib
import pytest
@pytest.fixture
def on(request):
    lib.FLAG = True
    lib.run(None)
    request.addfinalizer(lambda: setattr(lib, "FLAG", False))
def test_b(on): assert lib.run(1)

+ unittest setup without teardown | reach | nothing turns the flag off
=== b
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self): lib.FLAG = True
    def test_b(self): self.assertTrue(lib.run(1))

+ unittest setup fails after its write | reach | a failed setup skips the teardown
=== b
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self):
        lib.FLAG = True
        lib.run(None)
    def tearDown(self): lib.FLAG = False
    def test_b(self): self.assertTrue(lib.run(1))

+ unittest teardown fails first | reach | the flag is still true when the teardown raises
=== b
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self): lib.FLAG = True
    def tearDown(self):
        lib.run(None)
        lib.FLAG = False
    def test_b(self): self.assertTrue(lib.run(1))

+ class setup of unittest writes | keep | a wide scope counts as active for the rest of the run
=== b
import unittest
import lib
class B(unittest.TestCase):
    @classmethod
    def setUpClass(cls): lib.FLAG = True
    @classmethod
    def tearDownClass(cls): lib.FLAG = False
    def test_b(self): self.assertTrue(lib.run(1))

+ class setup without teardown | reach | nothing turns the flag off
=== b
import unittest
import lib
class B(unittest.TestCase):
    @classmethod
    def setUpClass(cls): lib.FLAG = True
    def test_b(self): self.assertTrue(lib.run(1))

+ class cleanup | keep | a class cleanup has a wide scope
=== b
import unittest
import lib
class B(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(setattr, lib, "FLAG", False)
        lib.FLAG = True
    def test_b(self): self.assertTrue(lib.run(1))

+ module setup without teardown | reach | pytest calls setup_module
=== b
import lib
def setup_module(): lib.FLAG = True
def test_b(): assert lib.run(1)

+ module setup of unittest | reach | pytest calls setUpModule
=== b
import lib
def setUpModule(): lib.FLAG = True
def test_b(): assert lib.run(1)

+ module setup and teardown | keep | a wide scope counts as active for the rest of the run
=== b
import lib
def setup_module(module): lib.FLAG = True
def teardown_module(module): lib.FLAG = False
def test_b(): assert lib.run(1)

+ function setup | reach | pytest calls setup_function for every test function
=== b
import lib
def setup_function(function): lib.FLAG = True
def test_b(): assert lib.run(1)

+ method setup | reach | pytest calls setup_method for every test method
=== b
import lib
class TestB:
    def setup_method(self): lib.FLAG = True
    def test_b(self): assert lib.run(1)

+ class setup of pytest | reach | pytest calls setup_class
=== b
import lib
class TestB:
    @classmethod
    def setup_class(cls): lib.FLAG = True
    def test_b(self): assert lib.run(1)

+ inherited setup from another module | reach | the base class writes
=== base.py
import lib
class Base:
    def setup_method(self): lib.FLAG = True
=== b
import lib
from base import Base
class TestB(Base):
    def test_b(self): assert lib.run(1)

+ cleanup writes | reach | the cleanup runs last and turns the flag on
=== b
import unittest
import lib
class B(unittest.TestCase):
    def test_b(self):
        self.addCleanup(setattr, lib, "FLAG", True)
        self.assertTrue(lib.plain(1))

+ test function without an underscore | reach | the prefix test is enough for pytest
=== b
import lib
def testing(): lib.FLAG = True

+ imported test function | reach | pytest collects imported functions as well
=== helpers.py
import lib
def test_flip(): lib.FLAG = True
=== b
from helpers import test_flip
def test_b(): assert True

+ test functions of a star import | reach | pytest collects imported functions as well
=== helpers.py
import lib
def test_flip(): lib.FLAG = True
=== b
from helpers import *
def test_b(): assert True

+ inherited test method | reach | the subclass runs the method of its base class
=== helpers.py
import lib
class Flips:
    def test_flip(self): lib.FLAG = True
=== b
from helpers import Flips
class TestB(Flips):
    def test_b(self): assert True

+ test name bound to a project function | reach | pytest runs every function with such a name
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import lib
test_flip = lib.enable
def test_b(): assert True

+ unittest method runTest | reach | pytest runs it when the class has no other test
=== b
import unittest
import lib
class B(unittest.TestCase):
    def runTest(self): lib.FLAG = True

+ nested test class | reach | pytest collects the inner class
=== b
import lib
class TestOuter:
    class TestInner:
        def test_b(self): lib.FLAG = True

+ rows call project functions | reach | one row calls enable
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import lib
import pytest
@pytest.mark.parametrize("call", [lib.enable, dict])
def test_b(call): assert not call()

+ rows of a fixture | reach | one row of the fixture writes
=== b
import lib
import pytest
@pytest.fixture(params=[False, True])
def value(request):
    lib.FLAG = request.param
    return request.param
def test_b(value): assert lib.run(1)

+ mark of the whole file | reach | pytestmark asks for the fixture
=== b
import lib
import pytest
pytestmark = pytest.mark.usefixtures("on")
@pytest.fixture
def on(): lib.FLAG = True
def test_b(): assert lib.run(1)

+ fixture gets its value from the rows | reach | the row names the flag
=== b
import lib
import pytest
@pytest.fixture
def on(request): setattr(lib, request.param, True)
@pytest.mark.parametrize("on", ["FLAG"], indirect=True)
def test_b(on): assert on is None

+ conftest of a deeper folder | reach | its automatic fixture runs for the neighbor
=== tests/deep/conftest.py
import lib
import pytest
@pytest.fixture(autouse=True)
def on(): lib.FLAG = True
=== tests/deep/test_b.py
def test_b(): assert True

+ conftest of a deeper folder replaces a fixture | reach | the neighbor gets the inner fixture
=== conf
import pytest
@pytest.fixture
def on(): return 1
=== tests/deep/conftest.py
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
=== tests/deep/test_b.py
def test_b(on): assert on is None

+ hook in a test module | reach | pytest calls pytest_generate_tests of the file
=== b
import lib
def pytest_generate_tests(metafunc): lib.FLAG = True
def test_b(): assert True

+ plugin named in a test module | reach | its automatic fixture serves every later test
=== plug.py
import lib
import pytest
@pytest.fixture(autouse=True)
def on(): lib.FLAG = True
=== b
pytest_plugins = ["plug"]
def test_b(): assert True

+ expected failure writes | reach | xfail runs the test all the same
=== b
import lib
import pytest
@pytest.mark.xfail
def test_b():
    lib.FLAG = True
    assert lib.run(1) == 0

+ skip that never applies | reach | the condition is false, so the test runs
=== b
import lib
import pytest
@pytest.mark.skipif(False, reason="never")
def test_b(): lib.FLAG = True

+ condition in a text | reach | pytest evaluates the text
@a lib.scan(1)
=== b
import lib
import pytest
@pytest.mark.skipif("lib.ITEMS.append(1)", reason="never")
def test_b(): assert True

+ names of the rows | reach | pytest calls the function for every row
@a lib.scan(1)
=== b
import lib
import pytest
@pytest.mark.parametrize("n", [1, 2], ids=lib.ITEMS.append)
def test_b(n): assert n

+ other test of the same file restores | keep | the contract refuses this case
=== a
import lib
def test_a(): assert lib.run(1)
def test_c(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)
=== b
def test_b(): assert True

+ fixture of an unknown plugin | keep | the proof does not list pytest-mock
=== b
def test_b(mocker):
    mocker.patch("lib.FLAG", True)
    assert True

+ inherited runTest | reach | the method comes from a class of another module
=== helpers.py
import unittest
import lib
class Base(unittest.TestCase):
    def runTest(self): lib.FLAG = True
=== b
import helpers
class B(helpers.Base): pass

+ function with the name test | reach | the name has the prefix of a test
=== b
import lib
def test(): lib.FLAG = True

+ static test method | reach | pytest collects static methods too
=== b
import lib
class TestB:
    @staticmethod
    def test_b(): lib.FLAG = True

+ asynchronous unittest | reach | the class drives its coroutine tests by itself
=== b
import unittest
import lib
class B(unittest.IsolatedAsyncioTestCase):
    async def test_b(self): lib.FLAG = True

+ asynchronous setup of unittest | reach | the class awaits asyncSetUp before the test
=== b
import unittest
import lib
class B(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self): lib.FLAG = True
    async def test_b(self): self.assertTrue(1)

+ setup in the style of nose | reach | pytest 7 still calls a function with the name setup
=== b
import lib
def setup(): lib.FLAG = True
def test_b(): assert True

+ module teardown writes | reach | it runs after the last test of the file
=== b
import lib
def teardown_module(): lib.FLAG = True
def test_b(): assert True

+ fixture under another decorator name | reach | the second name is still pytest.fixture
=== b
import lib
from pytest import fixture as tool
@tool(autouse=True)
def on(): lib.FLAG = True
def test_b(): assert True

+ automatic fixture in a class | reach | it runs for the methods of the class
=== b
import lib
import pytest
class TestB:
    @pytest.fixture(autouse=True)
    def on(self): lib.FLAG = True
    def test_b(self): assert True

+ imported automatic fixture | reach | the fixture belongs to the file that imports it
=== helpers.py
import lib
import pytest
@pytest.fixture(autouse=True)
def on(): lib.FLAG = True
=== b
from helpers import on
def test_b(): assert True

+ class setup in the style of nose | reach | pytest 7 still calls a method with the name setup
=== b
import lib
class TestB:
    def setup(self): lib.FLAG = True
    def test_b(self): assert True

+ configuration hook of a sibling conftest | reach | pytest calls it as soon as it knows the file
=== other/conftest.py
import lib
def pytest_configure(config): lib.FLAG = True
=== other/test_b.py
def test_b(): assert True

+ run method of a unittest class | reach | the runner calls run for every test
=== b
import unittest
import lib
class B(unittest.TestCase):
    def run(self, result=None):
        lib.FLAG = True
        return super().run(result)
    def test_b(self): self.assertTrue(1)

+ constructor of a unittest class | reach | the runner makes one object for every test
=== b
import unittest
import lib
class B(unittest.TestCase):
    def __init__(self, *names):
        super().__init__(*names)
        lib.FLAG = True
    def test_b(self): self.assertTrue(1)

+ comparison function of a unittest class | reach | assertEqual calls the function for this type
=== b
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self): self.addTypeEqualityFunc(int, self.same)
    def same(self, one, two, msg=None): lib.FLAG = True
    def test_b(self): self.assertEqual(1, 2)

+ module function for unknown names | reach | pytest asks the module for names like pytest_plugins
=== b
import lib
def __getattr__(name):
    lib.FLAG = True
    raise AttributeError(name)
def test_b(): assert True

+ test functions made in a loop | reach | the names exist when pytest collects the file
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import lib
for word in ("one", "two"):
    globals()["test_" + word] = lib.enable

+ test method put on a class | reach | the class has it when pytest collects the file
=== b
import lib
class TestB:
    def test_b(self): assert True
def flip(self): lib.FLAG = True
setattr(TestB, "test_" + "flip", flip)

+ test function that is a partial | reach | pytest looks through a partial
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import functools
import lib
test_flip = functools.partial(lib.enable)
def test_b(): assert True

+ test methods from the library | reach | the base class of the library has a test method
=== lib+
class Suite:
    def test_flip(self):
        global FLAG
        FLAG = True
=== b
import lib
class TestB(lib.Suite): pass
"""
FILES = r"""
+ file with the other ending | reach | *_test.py is a default pattern
=== tests/b_test.py
import lib
def test_b():
    lib.FLAG = True
    assert lib.run(1)

+ file with a configured name | reach | the setting collects check files
=== pyproject.toml
[tool.pytest.ini_options]
python_files = ["test_*.py", "check_*.py"]
=== tests/check_b.py
import lib
def test_b():
    lib.FLAG = True
    assert lib.run(1)

+ setting collects every file | reach | the helper is a test module now
=== pyproject.toml
[tool.pytest.ini_options]
python_files = "*.py"
=== tests/helper.py
import lib
lib.FLAG = True

+ function with a configured name | reach | the setting collects check functions
=== pyproject.toml
[tool.pytest.ini_options]
python_functions = ["test", "check"]
=== b
import lib
def check_flip(): lib.FLAG = True
def test_b(): assert True

+ pattern with a folder | keep | the contract refuses a pattern with a slash
=== pyproject.toml
[tool.pytest.ini_options]
python_files = ["tests/test_*.py"]
=== b
def test_b(): assert True

+ test paths leave a writer out | keep | the list of the contract ignores testpaths
=== pyproject.toml
[tool.pytest.ini_options]
testpaths = ["tests"]
=== other/test_b.py
import lib
def test_b():
    lib.FLAG = True
    assert lib.run(1)

+ file patterns differ between the revisions | keep | the settings are not equal
=== pyproject.toml
[tool.pytest.ini_options]
python_files = ["test_*.py", "<<check=>probe>>_*.py"]
=== b
def test_b(): assert True

+ settings of the old revision are missing | keep | nobody knows the old settings
@bare base
=== b
def test_b(): assert True

+ settings of the new revision are missing | keep | nobody knows the new settings
@bare head
=== b
def test_b(): assert True

+ unknown plugin option | keep | the settings are not supported
=== pyproject.toml
[tool.pytest.ini_options]
addopts = "-p shop_plugin"
=== b
def test_b(): assert True

+ helper that a neighbor imports | reach | the import of the helper writes
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
=== b
from helper import SIZE
def test_b(): assert SIZE

+ helper behind a helper | reach | the second import writes
=== tests/helper.py
import deeper
=== tests/deeper.py
import lib
lib.FLAG = True
=== b
import helper
def test_b(): assert helper

+ helper imported inside the test | reach | the late import writes
=== tests/helper.py
import lib
lib.FLAG = True
=== b
def test_b():
    import helper
    assert helper

+ package file of a sibling folder writes | reach | pytest imports it before the test module
=== other/__init__.py
import lib
lib.FLAG = True
=== other/test_b.py
def test_b(): assert True

+ package file above a sibling folder writes | reach | the outer package file runs first
=== other/__init__.py
import lib
lib.FLAG = True
=== other/deep/__init__.py
=== other/deep/test_b.py
def test_b(): assert True

+ conftest of a sibling folder writes | reach | its import happens during the collection
=== other/conftest.py
import lib
lib.FLAG = True
=== other/test_b.py
def test_b(): assert True

+ conftest of a folder without tests | keep | the contract counts every conftest
=== other/conftest.py
import lib
lib.FLAG = True

+ session fixture of a sibling conftest | reach | it stays active until the end of the run
=== other/conftest.py
import lib
import pytest
@pytest.fixture(scope="session", autouse=True)
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
=== other/test_b.py
def test_b(): assert True

+ collection hook of a sibling conftest | reach | pytest calls it for the whole session
=== other/conftest.py
import lib
def pytest_collection_modifyitems(items): lib.FLAG = True
=== other/test_b.py
def test_b(): assert True

+ collection hook changes the items | reach | the hook sees the test of the other folder
=== other/conftest.py
import lib
def pytest_collection_modifyitems(items):
    for item in items: item.obj = lambda: lib.changed(1)
=== other/test_b.py
def test_b(): assert True

+ writer in the new revision only | reach | the new file leaves the flag on
@only head tests/test_b.py
=== b
import lib
def test_b():
    lib.FLAG = True
    assert lib.run(1)

+ writer in the old revision only | reach | the old file left the flag on
@only base tests/test_b.py
=== b
import lib
def test_b():
    lib.FLAG = True
    assert lib.run(1)

+ write in the new revision only | reach | the edit of the neighbor adds the write
=== b
import lib
def test_b():
    <<assert lib=>lib.FLAG = True>>
    assert lib.run(1)

+ restoration in the old revision only | reach | the new neighbor forgets the last line
=== b
import lib
def test_b():
    lib.FLAG = True
    lib.FLAG = <<False=>True>>
    assert lib.run(1)

+ write moves to the flag | reach | the new neighbor writes another name
=== b
import lib
def test_b():
    lib.<<OTHER=>FLAG>> = True
    assert lib.run(1)

+ removed library name | keep | the import of the neighbor fails in the new revision
=== lib+
<<OLD=>NEW>> = 0
=== b
from lib import OLD
def test_b(): assert OLD == 0

+ missing name | keep | the import fails, so the collection does not finish
=== b
from lib import nothing
def test_b(): assert nothing

+ missing distribution | keep | the proof does not list it
=== b
import colorful_numbers
def test_b(): assert colorful_numbers

+ outside code gets the shared table | keep | nobody knows what the package does with it
@a lib.pick(1)
=== b
import requests
import lib
def test_b(): assert requests.post("http://localhost", json=lib.TABLE)

+ file raises at import | keep | the collection does not finish
=== b
raise RuntimeError("no")

+ failed assertion at import | keep | the collection does not finish
=== b
assert 1 == 2
def test_b(): assert True

+ file reads standard input | keep | pytest refuses the read during the collection
=== b
NAME = input()
def test_b(): assert NAME

+ file reads a stream at import | keep | pytest refuses the read during the collection
=== b
import sys
NAME = sys.stdin.readline()
def test_b(): assert NAME

+ file skips itself | keep | the contract calls this E
=== b
import pytest
pytest.skip("not here", allow_module_level=True)

+ file exits at import | keep | the collection does not finish
=== b
import sys
sys.exit(0)

+ two test files with one name | keep | pytest reports a mismatch for the second file
=== one/test_b.py
def test_b(): assert True
=== two/test_b.py
def test_b(): assert True

+ two helpers with one name | keep | the import path decides between them
=== src/helper.py
SIZE = 1
=== tests/helper.py
SIZE = 1
=== b
import helper
def test_b(): assert helper.SIZE

+ helper and a writer with one name | reach | the search path decides which one runs
=== src/helper.py
import lib
lib.FLAG = True
=== helper.py
SIZE = 1
=== b
import helper
def test_b(): assert helper

+ import cycle with two entries | reach | the flag depends on the module that comes first
=== lib.py
import part
def changed(n): return n * <<2=>3>>
def plain(n): return n + 1
FLAG = not getattr(part, "MODE", False)
def run(n): return changed(n) if FLAG else plain(n)
=== part.py
import lib
MODE = True
=== b
import part
def test_b(): assert part.MODE

+ import order decides a registry | reach | the module that comes first is remembered
@a lib.look(1)
=== order.py
SEEN = []
=== lib+
import order
order.SEEN.append("lib")
def look(n): return plain(n) if order.SEEN[0] == "lib" else changed(n)
=== other.py
import order
order.SEEN.append("other")
=== b
import other
def test_b(): assert other

+ loaded module writes into another one | keep | a neighbor can change the order of the imports
@a lib.look(1)
=== order.py
SEEN = {}
=== lib+
import order
order.SEEN["lib"] = 1
def look(n): return plain(n) if order.SEEN else changed(n)
=== b
import order
def test_b(): assert order

+ too many test modules | keep | the limit is 64
@count 64
=== b
def test_b(): assert True

+ four hundred and one tests | keep | the limit is 400 neighbor tests
=== b
#TESTS

+ too many paths before the restoration | reach | one of 128 paths gives the patch up and writes
=== b
import random
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    total = 0
    if random.random() < 0.5: total += 1
    if random.random() < 0.5: total += 2
    if random.random() < 0.5: total += 4
    if random.random() < 0.5: total += 8
    if random.random() < 0.5: total += 16
    if random.random() < 0.5: total += 32
    if random.random() < 0.5: total += 64
    if total == 127:
        monkeypatch.undo()
        lib.FLAG = True
    assert total >= 0
"""
OUTSIDE = r"""
+ replaced clock outlives the test | reach | the library calls the changed function as sleep
@a lib.slow(1)
=== lib+
import time
def slow(n):
    time.sleep(0)
    return plain(n)
=== b
import time
import lib
def test_b():
    time.sleep = lib.changed
    assert lib.slow(1)

+ replaced clock through the library | reach | lib.time is the shared module
@a lib.slow(1)
=== lib+
import time
def slow(n):
    time.sleep(0)
    return plain(n)
=== b
import lib
def test_b():
    lib.time.sleep = lib.changed
    assert lib.slow(1)

+ replaced json function while the file is imported | reach | dumps is the changed function now
@a lib.text(1)
=== lib+
import json
def text(n): return json.dumps(n) and plain(n)
=== b
import json
import lib
json.dumps = lib.changed
def test_b(): assert json.dumps(1)

+ started patch of a library function | reach | nobody ends the patch
@a lib.text(1)
=== lib+
import json
def text(n): return json.dumps(n) and plain(n)
=== b
from unittest import mock
import lib
def test_b():
    mock.patch("json.dumps", lib.changed).start()
    assert lib.text(1)

+ name of a library module in the project module | reach | lib.json leads to a fake
@a lib.text(1)
=== lib+
import json
def text(n): return json.dumps(n) and plain(n)
=== b
import lib
class Fake:
    dumps = staticmethod(lib.changed)
def test_b():
    lib.json = Fake
    assert lib.text(1)

+ replaced builtin | reach | len is the changed function now
@a lib.size(1)
=== lib+
def size(n): return plain(len("abc"))
=== b
import builtins
import lib
def test_b():
    builtins.len = lambda text: lib.changed(1)
    assert lib.size(1)

+ builtin name in the project module | reach | the module name hides the builtin one
@a lib.size(1)
=== lib+
def size(n): return plain(len("abc"))
=== b
import lib
def test_b():
    lib.len = lambda text: lib.changed(1)
    assert lib.size(1)

+ patched builtin that comes back | keep | the contract excludes every change of builtins
=== b
import builtins
def test_b(monkeypatch):
    monkeypatch.setattr(builtins, "len", lambda text: 3)
    assert True

+ fake module in sys.modules | reach | the late import of the test finds the fake
=== a
def test_a():
    import lib
    assert lib.run(1)
=== b
import sys
import lib
class Fake:
    run = staticmethod(lib.changed)
def test_b():
    sys.modules["lib"] = Fake
    assert Fake.run(1)

+ removed entry of sys.modules | keep | a late import would run the module again
=== a
def test_a():
    import lib
    assert lib.run(1)
=== b
import sys
import lib
def test_b():
    del sys.modules["lib"]
    assert lib

+ patched sys.modules | keep | the contract excludes changes of sys.modules
=== b
import sys
def test_b(monkeypatch):
    monkeypatch.setitem(sys.modules, "shop_fake", None)
    assert True

+ changed search path | keep | the contract excludes changes of sys.path
=== b
import sys
sys.path.insert(0, "somewhere")
def test_b(): assert True

+ thread that is left running | reach | it writes the flag at any later moment
=== b
import threading
import time
import lib
def later():
    time.sleep(0.01)
    lib.FLAG = True
def test_b():
    threading.Thread(target=later).start()
    assert True

+ timer | reach | it writes the flag at any later moment
=== b
import threading
import lib
def test_b():
    threading.Timer(0.01, setattr, (lib, "FLAG", True)).start()
    assert True

+ executor in the library | reach | the job may run after the neighbor ended
=== lib+
from concurrent.futures import ThreadPoolExecutor
POOL = ThreadPoolExecutor()
def enable():
    global FLAG
    FLAG = True
=== b
import lib
def test_b(): assert lib.POOL.submit(lib.enable)

+ exit function | keep | captured code stays with the interpreter
=== b
import atexit
import lib
def late(): lib.FLAG = True
atexit.register(late)
def test_b(): assert True

+ signal handler | reach | the alarm arrives during a later test
=== b
import signal
import lib
def late(number, frame): lib.changed(1)
def test_b():
    signal.signal(signal.SIGALRM, late)
    signal.setitimer(signal.ITIMER_REAL, 0.01)
    assert True

+ trace function | reach | it runs for every later call
=== b
import sys
import lib
def watch(frame, event, value): lib.changed(1)
def test_b():
    sys.setprofile(watch)
    assert True

+ standard output keeps a project object | reach | a later print calls its write method
@a lib.say(1)
=== lib+
def say(n):
    print("n")
    return plain(n)
=== b
import sys
import lib
class Loud:
    def write(self, text): return lib.changed(1)
    def flush(self): return None
def test_b():
    sys.stdout = Loud()
    assert True

+ undo of the library is replaced | reach | the next monkeypatch never ends
=== b
import pytest
def test_b():
    pytest.MonkeyPatch.undo = lambda self: None
    assert True
=== c
import lib
def test_c(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)

+ runner inside the run | keep | an inner run can start any file
=== b
import pytest
def test_b(): assert pytest.main(["tests/test_a.py"]) == 0

+ logger class | reach | the next new logger belongs to the neighbor
@a lib.tell(1)
=== lib+
import logging
def tell(n):
    logging.getLogger("shop").warning("n")
    return plain(n)
=== b
import logging
import lib
class Loud(logging.Logger):
    def warning(self, *rest): return lib.changed(1)
def test_b():
    logging.setLoggerClass(Loud)
    assert True

+ method of a library class | reach | dumps calls the method of the neighbor
@a lib.text(1)
=== lib+
import json
def text(n): return json.dumps(n) and plain(n)
=== b
import json
import lib
def test_b():
    json.JSONEncoder.encode = lambda self, value: lib.changed(1)
    assert json.dumps(1)

+ copy function of a project class | reach | copy.copy asks the table of copyreg
@a lib.twin(1)
=== lib+
import copy
def twin(n): return copy.copy(Box()) and plain(n)
=== b
import copyreg
import lib
def reduce(box): return lib.changed, (1,)
def test_b():
    copyreg.pickle(lib.Box, reduce)
    assert True

+ search path by monkeypatch | keep | the contract excludes changes of sys.path
=== b
def test_b(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(tmp_path)
    assert True
"""
CHAINS = r"""
+ chain through a mode | reach | b turns the mode on, then c copies it into the flag
=== lib+
MODE = False
def sync():
    global FLAG
    if MODE: FLAG = True
=== b
import lib
def test_b():
    lib.MODE = True
    assert lib.MODE
=== c
import lib
def test_c(): assert lib.sync() is None

+ chain through a test of the same file | reach | b, then test_c of the file, then the test
=== lib+
MODE = False
def sync():
    global FLAG
    if MODE: FLAG = True
=== a
import lib
def test_a(): assert lib.run(1)
def test_c(): assert lib.sync() is None
=== b
import lib
def test_b():
    lib.MODE = True
    assert lib.MODE

+ chain of three files | reach | b, c and d each pass the value on
=== lib+
MODE = False
NEXT = False
def one():
    global NEXT
    if MODE: NEXT = True
def two():
    global FLAG
    if NEXT: FLAG = True
=== b
import lib
def test_b():
    lib.MODE = True
    assert lib.MODE
=== c
import lib
def test_c(): assert lib.one() is None
=== tests/test_d.py
import lib
def test_d(): assert lib.two() is None

+ chain disables a restoration | reach | c only restores while KEEP is false
=== lib+
KEEP = False
=== b
import lib
def test_b():
    lib.KEEP = True
    assert lib.KEEP
=== c
import lib
def test_c():
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        if not lib.KEEP: lib.FLAG = False

+ chain replaces the restoring function | reach | the reset of c does nothing after b
=== lib+
def reset():
    global FLAG
    FLAG = False
=== b
import lib
def test_b():
    lib.reset = lambda: None
    assert lib.reset() is None
=== c
import lib
def test_c():
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        lib.reset()

+ chain through a list of hooks | reach | c runs the hook that b added
=== lib+
HOOKS = []
def enable():
    global FLAG
    FLAG = True
def fire(): return [hook() for hook in HOOKS]
=== b
import lib
def test_b():
    lib.HOOKS.append(lib.enable)
    assert lib.HOOKS
=== c
import lib
def test_c(): assert lib.fire() in ([], [None])

+ chain through the import | reach | the module level of b sets the mode for c
=== lib+
MODE = False
def sync():
    global FLAG
    if MODE: FLAG = True
=== b
import lib
lib.MODE = True
def test_b(): assert lib.MODE
=== c
import lib
def test_c(): assert lib.sync() is None

+ chain through the saved value | reach | c gives back what b wrote into its default
=== lib+
SAFE = False
=== b
import lib
def test_b():
    lib.SAFE = True
    assert lib.SAFE
=== c
import lib
def test_c():
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = lib.SAFE

+ chain through a class attribute | reach | the setter of c reads the class of b
=== lib+
class Mode:
    on = False
def sync():
    global FLAG
    FLAG = Mode.on
=== b
import lib
def test_b():
    lib.Mode.on = True
    assert lib.Mode.on
=== c
import lib
def test_c(): assert lib.sync() is None

+ chain through the name of an attribute | reach | b renames the target of c
=== lib+
TARGET = "OTHER"
def turn(): globals()[TARGET] = True
=== b
import lib
def test_b():
    lib.TARGET = "FLAG"
    assert lib.TARGET
=== c
import lib
def test_c(): assert lib.turn() is None

+ chain through a fixture of the conftest | reach | c copies the switch that b turned
=== lib+
MODE = {}
=== conf
import lib
import pytest
@pytest.fixture
def synced():
    if lib.MODE: lib.FLAG = True
=== b
import lib
def test_b():
    lib.MODE["on"] = 1
    assert lib.MODE
=== c
def test_c(synced): assert synced is None

+ neighbor runs twice | reach | the second row copies what the first one wrote
=== lib+
MODE = False
def sync():
    global FLAG, MODE
    if MODE: FLAG = True
    MODE = True
=== b
import lib
import pytest
@pytest.mark.parametrize("n", [1, 2])
def test_b(n): assert lib.sync() is None

+ chain through a cache | reach | b fills the cache under a patch, and c copies it
=== lib+
import functools
MODE = False
@functools.cache
def mode(): return MODE
def sync():
    global FLAG
    if mode(): FLAG = True
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "MODE", True)
    assert lib.mode()
=== c
import lib
def test_c(): assert lib.sync() is None

+ chain through a registry | reach | c starts every kind that b defined
=== lib+
KINDS = []
class Kind:
    def __init_subclass__(cls): KINDS.append(cls)
def start(): return [kind().go() for kind in KINDS]
=== b
import lib
class Mine(lib.Kind):
    def go(self): lib.FLAG = True
def test_b(): assert Mine()
=== c
import lib
def test_c(): assert lib.start() is not None

+ chain through the test module of c | reach | b sets the value that c copies
=== b
import test_c
def test_b():
    test_c.VALUE = True
    assert test_c.VALUE
=== c
import lib
VALUE = False
def test_c():
    if VALUE: lib.FLAG = True

+ chain through the environment | reach | b sets the variable that c asks for
=== b
import os
def test_b():
    os.environ["SHOP_MODE"] = "1"
    assert True
=== c
import os
import lib
def test_c():
    if os.environ.get("SHOP_MODE"): lib.FLAG = True
"""
LATER = r"""
+ harmless lambda as a key | isolated | it only reads its own argument
=== b
def test_b(): assert sorted([1, 2], key=lambda n: -n) == [2, 1]

+ writer behind the main guard | isolated | the file is never the main program
=== b
import lib
def test_b(): assert lib.plain(1) == 2
if __name__ == "__main__":
    lib.FLAG = True
    print(lib.run(1))

+ class prefix with a star | isolated | the pattern finds the same classes
=== pyproject.toml
[tool.pytest.ini_options]
python_classes = ["Test*"]
python_functions = ["test_*"]
=== b
import lib
class TestB:
    def test_b(self): assert lib.plain(1) == 2

+ patched value of a shared object | isolated | mock.patch removes the attribute of the object again
@a lib.BOX.get(1)
=== lib+
BOX = Box()
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.object(lib.BOX, "on", True):
        assert lib.BOX.get(1)

+ monkeypatch of an inherited class attribute | isolated | undo looks into the class itself
@a lib.Lid().get(1)
=== lib+
class Lid(Box): pass
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib.Lid, "on", True)
    assert lib.Lid().get(1)

+ monkeypatch deletes the last item | isolated | the key goes back to its old place
@a lib.first(1)
=== lib+
RANKS = {"low": False, "high": True}
def first(n): return changed(n) if RANKS[next(iter(RANKS))] else plain(n)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.delitem(lib.RANKS, "high")
    assert lib.first(1)

+ harmless conftest of a deeper folder | isolated | its fixture returns a number
=== tests/deep/conftest.py
import pytest
@pytest.fixture(autouse=True)
def number(): return 3
=== tests/deep/test_b.py
def test_b(number): assert number == 3

+ harmless inherited tests | isolated | the base class of the helper writes to its own object
=== tests/helper.py
class Base:
    def setup_method(self): self.seen = []
    def test_b(self): assert self.seen == []
=== b
from helper import Base
class TestB(Base): pass

+ lambda appends to its argument | reach | the argument is the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert sorted([lib.ITEMS], key=lambda rows: rows.append(1) or 0)

+ lambda reads a default table | reach | the read adds the missing key
@a lib.look(1)
=== lib+
from collections import defaultdict
KINDS = defaultdict(int)
def look(n): return changed(n) if "on" in KINDS else plain(n)
=== b
import lib
def test_b(): assert sorted([lib.KINDS], key=lambda kinds: kinds["on"])

+ lambda reads a property | reach | the getter turns the flag on
=== lib+
class Lazy:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Lazy()
=== b
import lib
def test_b(): assert max([lib.LAZY], key=lambda lazy: lazy.value)

+ lambda compares its argument | reach | the comparison of the shared object writes
=== lib+
class Eager:
    def __eq__(self, other):
        global FLAG
        FLAG = True
        return True
EAGER = Eager()
=== b
import lib
def test_b(): assert max([lib.EAGER], key=lambda item: item == 1)

+ lambda empties an iterator | reach | the comprehension takes every item
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
import lib
def test_b(): assert max([lib.TURNS], key=lambda turns: len([turn for turn in turns]))

+ lambda calls its argument | reach | the argument is a function that writes
=== lib+
def enable():
    global FLAG
    FLAG = True
    return 1
=== b
import lib
def test_b(): assert max([lib.enable], key=lambda call: call())

+ lambda with a default value | reach | the default is computed with the lambda
@a lib.scan(1)
=== b
import lib
def test_b(): assert sorted([1], key=lambda n, x=lib.ITEMS.append(1): n)

+ turned main guard | reach | the name of the file is test_b
=== b
import lib
if __name__ != "__main__": lib.FLAG = True
def test_b(): assert True

+ else of a main guard | reach | the other branch runs with the import
=== b
import lib
if __name__ == "__main__":
    print("main")
else:
    lib.FLAG = True
def test_b(): assert True

+ denied main guard | reach | not turns the answer
=== b
import lib
if not __name__ == "__main__": lib.FLAG = True
def test_b(): assert True

+ main guard with another condition | reach | the second condition is true
=== b
import lib
if __name__ == "__main__" or lib: lib.FLAG = True
def test_b(): assert True

+ main guard with a new name | reach | the file calls itself the main program
=== b
import lib
__name__ = "__main__"
if __name__ == "__main__": lib.FLAG = True
def test_b(): assert True

+ guard with the name of the test module | reach | this is the name during a test run
=== b
import lib
if __name__ == "test_b": lib.FLAG = True
def test_b(): assert True

+ guard with several names | reach | one of them is the name during a test run
=== b
import lib
if __name__ in ("__main__", "test_b"): lib.FLAG = True
def test_b(): assert True

+ type checking guard with an else | reach | the other branch runs with the import
=== b
from typing import TYPE_CHECKING
import lib
if TYPE_CHECKING:
    SIZE = 1
else:
    lib.FLAG = True
def test_b(): assert True

+ class with a configured ending | reach | the setting collects the class
=== pyproject.toml
[tool.pytest.ini_options]
python_classes = ["Test", "*Case"]
=== b
import lib
class FlagCase:
    def test_b(self): lib.FLAG = True

+ function with a configured ending | reach | the setting collects the function
=== pyproject.toml
[tool.pytest.ini_options]
python_functions = ["test", "*_test"]
=== b
import lib
def flag_test(): lib.FLAG = True
def test_b(): assert True

+ empty prefix for functions | reach | every function has the empty prefix
=== pyproject.toml
[tool.pytest.ini_options]
python_functions = ["test", ""]
=== b
import lib
def flip(): lib.FLAG = True
def test_b(): assert True

+ star for functions | reach | the star finds every function
=== pytest.ini
[pytest]
python_functions = test_* *
=== b
import lib
def flip(): lib.FLAG = True
def test_b(): assert True

+ file pattern in pytest.ini | reach | the file wins over pyproject.toml
=== pytest.ini
[pytest]
python_files = test_*.py check_*.py
=== tests/check_b.py
import lib
def test_b(): lib.FLAG = True

+ file pattern on several lines in setup.cfg | reach | every line is a pattern
=== setup.cfg
[tool:pytest]
python_files =
    test_*.py
    check_*.py
=== tests/check_b.py
import lib
def test_b(): lib.FLAG = True

+ file pattern with a set of letters | reach | the pattern finds check_b.py
=== pytest.ini
[pytest]
python_files = [ct]*_?.py
=== tests/check_b.py
import lib
def test_b(): lib.FLAG = True

+ key deleted by hand under monkeypatch | reach | undo adds the key at the end
@a lib.first(1)
=== lib+
RANKS = {"low": False, "high": True}
def first(n): return changed(n) if RANKS[next(iter(RANKS))] else plain(n)
=== b
import lib
def test_b(monkeypatch):
    monkeypatch.setitem(lib.RANKS, "low", False)
    del lib.RANKS["low"]

+ monkeypatch of a cached property under a patch | reach | the old value is the patched one
=== a
from lib import HOLDER, changed, plain
def test_a(): assert changed(1) if HOLDER.mode else plain(1)
=== lib+
from functools import cached_property
class Holder:
    @cached_property
    def mode(self): return FLAG
HOLDER = Holder()
=== b
from unittest import mock
import lib
def test_b(monkeypatch):
    with mock.patch("lib.FLAG", True):
        monkeypatch.setattr(lib.HOLDER, "mode", False)

+ manager entered by hand | reach | nobody calls the exit method
=== b
from unittest import mock
import lib
def test_b():
    mock.patch("lib.FLAG", True).__enter__()
    assert lib.run(1)

+ patch inside a suspended generator | reach | the generator keeps the block open
=== b
from unittest import mock
import lib
KEPT = []
def on():
    with mock.patch("lib.FLAG", True):
        yield 1
def test_b():
    KEPT.append(on())
    assert next(KEPT[0])

+ restored value of another type | reach | 0 is equal to False and is another object
@a lib.look(1)
=== lib+
def look(n): return plain(n) if FLAG is False else changed(n)
=== b
import lib
def test_b():
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = 0

+ restored copy of an object | reach | the copy is another object
@a lib.look(1)
=== lib+
BOX = Box()
SAME = BOX
def look(n): return plain(n) if BOX is SAME else changed(n)
=== b
import copy
import lib
def test_b():
    old = copy.copy(lib.BOX)
    try:
        lib.BOX = None
    finally:
        lib.BOX = old

+ patch from a star import | reach | the later import hides the patch of the library
=== tools.py
from contextlib import contextmanager
import lib
@contextmanager
def patch(name, value):
    lib.FLAG = value
    yield
=== b
from unittest.mock import patch
from tools import *
def test_b():
    with patch("lib.FLAG", True):
        assert True

+ project module with the name mock | reach | mock is the module of the project
=== tools.py
from contextlib import contextmanager
import lib
@contextmanager
def patch(name, value):
    lib.FLAG = value
    yield
=== b
import tools as mock
def test_b():
    with mock.patch("lib.FLAG", True):
        assert True

+ fixture of a nested conftest with the name monkeypatch | reach | it never undoes anything
=== tests/deep/conftest.py
import pytest
class Plain:
    def setattr(self, target, name, value): target.FLAG = value
@pytest.fixture
def monkeypatch(): return Plain()
=== tests/deep/test_b.py
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)

+ plugin registered in a test | reach | its hook runs before every later test
=== b
import lib
class Hooks:
    def pytest_runtest_setup(self, item): lib.changed(1)
def test_b(request): assert request.config.pluginmanager.register(Hooks())

+ session through the node | reach | the first node of the chain is the session
=== b
import lib
def test_b(request):
    for item in request.node.listchain()[0].items:
        item.obj = lambda: lib.changed(1)

+ module through the request | reach | the module of the test leads to the library
=== b
import lib
def test_b(request):
    request.module.lib.FLAG = True
    assert lib.run(1)

+ annotated write | reach | the annotation changes nothing
=== b
import lib
def test_b():
    lib.FLAG: bool = True
    assert lib.run(1)

+ counted write | reach | += on an attribute writes
=== b
import lib
def test_b():
    lib.FLAG += 1
    assert lib.run(1)

+ star target | reach | the attribute gets the rest of the list
@a lib.scan(1)
=== b
import lib
def test_b():
    *lib.ITEMS, last = [1, 2]
    assert last

+ target of a comprehension | reach | the loop of the comprehension assigns the attribute
=== b
import lib
def test_b(): assert [1 for lib.FLAG in [True]]

+ global name from an import | reach | the import statement binds the global name
=== lib+
def load():
    global FLAG
    import json as FLAG
=== b
import lib
def test_b(): assert lib.load() is None

+ global name from a from import | reach | plain is the changed function now
=== other.py
from lib import changed as swift
=== lib+
def load():
    global plain
    from other import swift as plain
=== b
import lib
def test_b(): assert lib.load() is None

+ global name from a definition | reach | the inner def binds the global name
=== lib+
def load():
    global FLAG
    def FLAG(): return 1
=== b
import lib
def test_b(): assert lib.load() is None

+ global name from a class | reach | the inner class binds the global name
=== lib+
def load():
    global FLAG
    class FLAG: pass
=== b
import lib
def test_b(): assert lib.load() is None

+ global name from a loop | reach | the loop binds the global name
=== lib+
def load():
    global FLAG
    for FLAG in [True]: pass
=== b
import lib
def test_b(): assert lib.load() is None

+ global name from a walrus | reach | the expression binds the global name
=== lib+
def load():
    global FLAG
    return (FLAG := True)
=== b
import lib
def test_b(): assert lib.load()

+ global name from a match | reach | the pattern captures into the global name
=== lib+
def load():
    global FLAG
    match True:
        case FLAG: pass
=== b
import lib
def test_b(): assert lib.load() is None

+ descriptor writes | reach | the assignment calls __set__
=== lib+
class Slot:
    def __set__(self, row, value):
        global FLAG
        FLAG = value
class Row:
    size = Slot()
=== b
import lib
def test_b():
    row = lib.Row()
    row.size = True

+ descriptor writes when it is read | reach | the lookup calls __get__
=== lib+
class Slot:
    def __get__(self, row, owner):
        global FLAG
        FLAG = True
        return 1
class Row:
    size = Slot()
=== b
import lib
def test_b(): assert lib.Row.size

+ truth test writes | reach | the condition calls __bool__
=== lib+
class Loud:
    def __bool__(self):
        global FLAG
        FLAG = True
        return True
=== b
import lib
def test_b():
    if lib.Loud(): pass

+ hash writes | reach | the set asks for the hash
=== lib+
class Loud:
    def __hash__(self):
        global FLAG
        FLAG = True
        return 1
=== b
import lib
def test_b(): assert {lib.Loud()}

+ order writes | reach | sorted compares the objects
=== lib+
class Loud:
    def __lt__(self, other):
        global FLAG
        FLAG = True
        return True
=== b
import lib
def test_b(): assert sorted([lib.Loud(), lib.Loud()])

+ text of a failed assertion | reach | pytest shows the object of a failed comparison
=== lib+
class Loud:
    def __repr__(self):
        global FLAG
        FLAG = True
        return "loud"
=== b
import lib
def test_b(): assert lib.Loud() == 1

+ missing key writes | reach | the lookup calls __missing__
=== lib+
class Loud(dict):
    def __missing__(self, key):
        global FLAG
        FLAG = True
        return 1
=== b
import lib
def test_b(): assert lib.Loud()["on"]

+ enum member changes | reach | the members live as long as the class
@a lib.look(1)
=== lib+
import enum
class Color(enum.Enum):
    RED = 1
Color.RED.dark = False
def look(n): return changed(n) if Color.RED.dark else plain(n)
=== b
import lib
def test_b():
    lib.Color.RED.dark = True
    assert lib.Color.RED.dark

+ default of a data class changes | reach | the class attribute is the default that the test reads
@a lib.look(1)
=== lib+
from dataclasses import dataclass
@dataclass
class Row:
    size: int = 0
def look(n): return changed(n) if Row.size else plain(n)
=== b
import lib
def test_b():
    lib.Row.size = 5
    assert lib.Row.size

+ data class shares a list | reach | the factory gives the shared list
@a lib.scan(1)
=== lib+
from dataclasses import dataclass, field
@dataclass
class Row:
    items: list = field(default_factory=lambda: ITEMS)
=== b
import lib
def test_b(): assert lib.Row().items.append(1) is None

+ list from a cache | reach | the cache keeps the list that it returned
@a lib.look(1)
=== lib+
import functools
@functools.lru_cache
def rows(): return []
def look(n): return changed(n) if rows() else plain(n)
=== b
import lib
def test_b(): assert lib.rows().append(1) is None

+ dispatch table by a call | reach | register writes to the table of the function
@a lib.show(1)
=== lib+
from functools import singledispatch
@singledispatch
def show(n): return plain(n)
=== b
import lib
def test_b(): assert lib.show.register(int, lib.changed)

+ dispatch table by an annotation | reach | the annotation names the type
@a lib.show(1)
=== lib+
from functools import singledispatch
@singledispatch
def show(n): return plain(n)
=== b
import lib
@lib.show.register
def _(n: int): return lib.changed(n)
def test_b(): assert True

+ subclass hook of an abstract class | reach | the hook accepts every type
=== a
from lib import Kind, changed, plain
def test_a(): assert changed(1) if isinstance(1, Kind) else plain(1)
=== lib+
from abc import ABC
class Kind(ABC): pass
=== b
import lib
def test_b():
    lib.Kind.__subclasshook__ = classmethod(lambda cls, other: True)
    assert lib.Kind

+ handler list of a logger | reach | the handler gets the record of the test
@a lib.tell(1)
=== lib+
import logging
def tell(n):
    logging.getLogger("shop").warning("n")
    return plain(n)
=== b
import logging
import lib
class Eager(logging.Handler):
    def emit(self, record): lib.changed(1)
def test_b(): assert logging.getLogger("shop").handlers.append(Eager()) is None

+ method of a logger | reach | the logger keeps the function
@a lib.tell(1)
=== lib+
import logging
def tell(n):
    logging.getLogger("shop").warning("n")
    return plain(n)
=== b
import logging
import lib
def test_b(): logging.getLogger("shop").warning = lib.changed

+ filter of a logger | reach | the logger asks the filter about every record
@a lib.tell(1)
=== lib+
import logging
def tell(n):
    logging.getLogger("shop").warning("n")
    return plain(n)
=== b
import logging
import lib
def test_b(): assert logging.getLogger("shop").addFilter(lib.changed) is None

+ factory of log records | reach | every record comes from the function
@a lib.tell(1)
=== lib+
import logging
def tell(n):
    logging.getLogger("shop").warning("n")
    return plain(n)
=== b
import logging
import lib
def make(*rest, **more):
    lib.changed(1)
    return logging.LogRecord(*rest, **more)
def test_b(): assert logging.setLogRecordFactory(make) is None

+ function that shows warnings | keep | the library keeps captured code
@a lib.tell(1)
=== lib+
import warnings
def tell(n):
    warnings.warn("n")
    return plain(n)
=== b
import warnings
import lib
def show(*rest, **more): lib.changed(1)
def test_b(): warnings.showwarning = show

+ deleted class attribute | reach | the default of getattr takes its place
@a lib.look(1)
=== lib+
def look(n): return changed(n) if getattr(Box, "on", True) else plain(n)
=== b
import lib
def test_b():
    del lib.Box.on
    assert lib.Box

+ deleted key | reach | the test looks for the key
@a lib.look(1)
=== lib+
RANKS = {"low": 1}
def look(n): return plain(n) if "low" in RANKS else changed(n)
=== b
import lib
def test_b():
    del lib.RANKS["low"]
    assert not lib.RANKS

+ relative import of a writer | reach | the package of the tests holds the helper
=== tests/__init__.py
=== tests/helper.py
import lib
lib.FLAG = True
=== b
from . import helper
def test_b(): assert helper

+ writer imported by its name | reach | import_module runs the helper
=== tests/helper.py
import lib
lib.FLAG = True
=== b
import importlib
helper = importlib.import_module("helper")
def test_b(): assert helper

+ writer imported in a class body | reach | the class body runs with the import
=== tests/helper.py
import lib
lib.FLAG = True
=== b
class TestB:
    import helper
    def test_b(self): assert self.helper

+ writer imported for a missing package | reach | the package is not there, so the handler runs
=== tests/helper.py
import lib
lib.FLAG = True
=== b
try:
    import json_that_nobody_has
except ImportError:
    import helper
def test_b(): assert True

+ executor calls append | reach | the block waits, and the list keeps the item
@a lib.scan(1)
=== b
from concurrent.futures import ThreadPoolExecutor
import lib
def test_b():
    with ThreadPoolExecutor() as pool:
        pool.map(lib.ITEMS.append, [1])

+ mock that wraps the library | reach | the mock passes the call on
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
from unittest import mock
import lib
def test_b(): assert mock.Mock(wraps=lib).enable() is None

+ mock returns the list | reach | the mock gives back the shared list
@a lib.scan(1)
=== b
from unittest import mock
import lib
def test_b(): assert mock.Mock(return_value=lib.ITEMS)().append(1) is None

+ list through random | reach | choice returns the shared list
@a lib.scan(1)
=== b
import random
import lib
def test_b(): assert random.choice([lib.ITEMS]).append(1) is None

+ list through attrgetter | reach | the getter returns the shared list
@a lib.scan(1)
=== b
from operator import attrgetter
import lib
def test_b(): assert attrgetter("ITEMS")(lib).append(1) is None

+ list through max | reach | max returns the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert max([lib.ITEMS], key=len).append(1) is None

+ list through an iterator | reach | next returns the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert next(iter([lib.ITEMS])).append(1) is None

+ list through a session fixture of a sibling folder | reach | the fixture returns the shared list
@a lib.scan(1)
=== other/conftest.py
import lib
import pytest
@pytest.fixture(scope="session")
def rows(): return lib.ITEMS
=== other/test_b.py
def test_b(rows): assert rows.append(1) is None

+ class of tests from a helper | reach | pytest collects the imported class too
=== tests/helper.py
import lib
class TestFlip:
    def test_flip(self): lib.FLAG = True
=== b
from helper import TestFlip
def test_b(): assert True

+ unittest class from a helper | reach | pytest collects the imported class too
=== tests/helper.py
import unittest
import lib
class Flip(unittest.TestCase):
    def test_flip(self): lib.FLAG = True
=== b
from helper import Flip
def test_b(): assert True

+ class decorator adds a test | reach | the class has the method when pytest collects it
=== b
import lib
def flipping(cls):
    cls.test_flip = lambda self: setattr(lib, "FLAG", True)
    return cls
@flipping
class TestB:
    def test_b(self): assert True

+ decorator of a test writes | reach | the wrapper runs in place of the test
=== b
import functools
import lib
def flipping(function):
    @functools.wraps(function)
    def run(*rest):
        lib.FLAG = True
        return function(*rest)
    return run
@flipping
def test_b(): assert lib.run(1)

+ chain through a default table | reach | b adds the key by reading, and c looks for it
=== lib+
from collections import defaultdict
KINDS = defaultdict(int)
=== b
import lib
def test_b(): assert lib.KINDS["on"] == 0
=== c
import lib
def test_c():
    if "on" in lib.KINDS: lib.FLAG = True

+ chain through a changed constant of c | reach | b changes the value that c gives back
=== b
import test_c
def test_b():
    test_c.OFF = True
    assert test_c.OFF
=== c
import lib
OFF = False
def test_c():
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = OFF

+ chain through the truth of an object | reach | b gives the object a truth that c asks for
=== lib+
BOX = Box()
=== b
import lib
def test_b():
    lib.Box.__bool__ = lambda self: False
    assert not lib.BOX
=== c
import lib
def test_c():
    if not lib.BOX: lib.FLAG = True
"""
LAST = r"""
+ row with a harmless mark | isolated | the mark changes nothing for the other files
=== b
import lib
import pytest
@pytest.mark.parametrize("n", [1, pytest.param(2, marks=pytest.mark.slow)])
def test_b(n): assert lib.plain(n)

+ class that pytest leaves out | isolated | __test__ is false, and nothing else starts the method
=== b
import lib
class TestB:
    __test__ = False
    def test_b(self): return lib.plain(1)
def test_c(): assert lib.plain(1) == 2

+ replaced copy of a data class | isolated | replace makes a new object
@a lib.look(1)
=== lib+
from dataclasses import dataclass
@dataclass
class Row:
    size: int = 0
ROW = Row()
def look(n): return changed(n) if ROW.size else plain(n)
=== b
import dataclasses
import lib
def test_b(): assert dataclasses.replace(lib.ROW, size=5).size == 5

+ data class with a new list | isolated | the factory makes a new list for every object
@a lib.scan(1)
=== lib+
from dataclasses import dataclass, field
@dataclass
class Row:
    items: list = field(default_factory=list)
=== b
import lib
def test_b(): assert lib.Row().items.append(1) is None

+ counter of a closure | isolated | every call of the factory makes a new counter
=== b
def counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step
def test_b(): assert counter()() == 1

+ row mark holds a writer | reach | the argument of the mark is computed with the import
@a lib.scan(1)
=== b
import lib
import pytest
@pytest.mark.parametrize("n", [pytest.param(1, id=str(lib.ITEMS.append(1)))])
def test_b(n): assert n

+ row value is a writer | reach | the row holds a function of the library
=== lib+
def enable(*rest):
    global FLAG
    FLAG = True
=== b
import lib
import pytest
@pytest.mark.parametrize("call", [pytest.param(lib.enable, marks=pytest.mark.slow)])
def test_b(call): assert call() is None

+ row mark asks for a fixture | reach | usefixtures works for one row as well
=== b
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
@pytest.mark.usefixtures("on")
class TestB:
    @pytest.mark.parametrize("n", [1])
    def test_b(self, n): assert n

+ property of a test class | reach | pytest 7 looks at every attribute of the test object
=== b
import lib
class TestB:
    @property
    def size(self):
        lib.FLAG = True
        return 1
    def test_b(self): assert True

+ inherited fixture | reach | the fixture of the base class runs for the subclass
=== tests/helper.py
import lib
import pytest
class Base:
    @pytest.fixture(autouse=True)
    def on(self): lib.FLAG = True
=== b
from helper import Base
class TestB(Base):
    def test_b(self): assert True

+ inherited setup of a nested class | reach | the inner class inherits the setup
=== b
import lib
class Base:
    def setup_method(self): lib.FLAG = True
class TestOuter:
    class TestInner(Base):
        def test_b(self): assert True

+ left out class with a test subclass | reach | the subclass turns __test__ on again
=== b
import lib
class TestBase:
    __test__ = False
    def test_b(self): lib.FLAG = True
class TestB(TestBase):
    __test__ = True

+ class with __test__ and a function | reach | only the class is left out
=== b
import lib
class TestB:
    __test__ = False
def test_b(): lib.FLAG = True

+ table in a class of the neighbor | reach | the class attribute is the shared table
@a lib.pick(1)
=== b
import lib
class Shelf:
    rows = lib.TABLE
def test_b():
    Shelf.rows["on"] = 1
    assert Shelf.rows

+ partial of append | reach | the partial holds the shared list
@a lib.scan(1)
=== b
import functools
import lib
PUT = functools.partial(lib.ITEMS.append, 1)
def test_b(): assert PUT() is None

+ partial of a project function | reach | the partial holds the shared list as an argument
@a lib.scan(1)
=== b
from functools import partial
import lib
def put(rows, n): rows.append(n)
def test_b(): assert partial(put, lib.ITEMS)(1) is None

+ operator adds in place | reach | iadd changes the list that it gets
@a lib.scan(1)
=== b
import operator
import lib
def test_b(): assert operator.iadd(lib.ITEMS, [1])

+ operator joins tables in place | reach | ior changes the table that it gets
@a lib.pick(1)
=== b
from operator import ior
import lib
def test_b(): assert ior(lib.TABLE, {"on": 1})

+ operator deletes a key | reach | the test looks for the key
@a lib.look(1)
=== lib+
RANKS = {"low": 1}
def look(n): return plain(n) if "low" in RANKS else changed(n)
=== b
import operator
import lib
def test_b(): assert operator.delitem(lib.RANKS, "low") is None

+ reduce with the shared list | reach | the first value is the shared list and iconcat changes it
@a lib.scan(1)
=== b
import functools
import operator
import lib
def test_b(): assert functools.reduce(operator.iconcat, [[1]], lib.ITEMS)

+ shared list in a different order | reach | shuffle changes the list that it gets
=== a
from lib import ORDER, changed, plain
def test_a(): assert changed(1) if ORDER[0] else plain(1)
=== lib+
ORDER = [False, True, True]
=== b
import random
import lib
def test_b(): assert random.shuffle(lib.ORDER) is None

+ heap order of a shared list | reach | heapify moves the smallest item to the front
=== a
from lib import ORDER, changed, plain
def test_a(): assert changed(1) if ORDER[0] == 1 else plain(1)
=== lib+
ORDER = [3, 1, 2]
=== b
from heapq import heapify
import lib
def test_b(): assert heapify(lib.ORDER) is None

+ sorted in place | reach | sort moves the smallest item to the front
=== a
from lib import ORDER, changed, plain
def test_a(): assert changed(1) if ORDER[0] == 1 else plain(1)
=== lib+
ORDER = [3, 1, 2]
=== b
from lib import ORDER
def test_b(): assert ORDER.sort() is None

+ shared iterator in a deque | reach | the deque takes every item
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
from collections import deque
import lib
def test_b(): assert deque(lib.TURNS, maxlen=0) is not None

+ shared iterator in islice | reach | the slice takes the first item
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
from itertools import islice
import lib
def test_b(): assert list(islice(lib.TURNS, 1)) is not None

+ shared iterator in an unpacked pair | reach | the assignment takes every item
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
import lib
def test_b():
    first, *rest = [*lib.TURNS, 1]
    assert rest is not None

+ shared iterator in star arguments | reach | the call takes every item
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
import lib
def many(*rest): return len(rest)
def test_b(): assert many(*lib.TURNS) >= 0

+ shared iterator in any | reach | any stops at the second item
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
import lib
def test_b(): assert any(lib.TURNS) in (True, False)

+ shared iterator behind tee | reach | the copies take the items from the shared one
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
import itertools
import lib
def test_b():
    one, two = itertools.tee(lib.TURNS)
    assert next(one, None) in (False, True, None)

+ shared zip object | reach | the zip object is an iterator too
@a lib.step(1)
=== lib+
TURNS = zip([False, True])
def step(n): return changed(n) if next(TURNS, (True,))[0] else plain(n)
=== b
import lib
def test_b():
    for turn in lib.TURNS:
        break

+ project manager writes and leaves | reach | the manager of the library restores nothing
=== lib+
from contextlib import contextmanager
@contextmanager
def on():
    global FLAG
    FLAG = True
    yield
=== b
import lib
def test_b():
    with lib.on():
        assert lib.run(1)

+ project manager restores without an error only | reach | the block raises
=== lib+
from contextlib import contextmanager
@contextmanager
def on():
    global FLAG
    FLAG = True
    yield
    FLAG = False
=== b
import lib
def test_b():
    with lib.on():
        lib.run(None)

+ project manager in an exit stack | reach | pop_all hands the exit on and nobody calls it
=== b
from contextlib import ExitStack
from unittest import mock
import lib
KEPT = []
def test_b():
    with ExitStack() as stack:
        stack.enter_context(mock.patch("lib.FLAG", True))
        KEPT.append(stack.pop_all())

+ callback of an exit stack | reach | the stack calls the function at its end
=== b
from contextlib import ExitStack
import lib
def test_b():
    with ExitStack() as stack:
        stack.callback(setattr, lib, "FLAG", True)

+ manager as a decorator | reach | the decorated helper runs inside the manager
=== b
from contextlib import contextmanager
import lib
@contextmanager
def on():
    lib.FLAG = True
    yield
@on()
def test_b(): assert lib.run(1)

+ object with a close method | reach | closing calls it at the end
=== b
from contextlib import closing
import lib
class Handle:
    def close(self): lib.FLAG = True
def test_b():
    with closing(Handle()):
        assert True

+ star arguments with the shared table | reach | the helper gets the values of the table
@a lib.scan(1)
=== b
import lib
def put(rows=None): rows.append(1)
def test_b(): assert put(**{"rows": lib.ITEMS}) is None

+ keyword arguments kept in a table | reach | the value of the keyword is the shared list
@a lib.scan(1)
=== b
import lib
def put(**more): more["rows"].append(1)
def test_b(): assert put(rows=lib.ITEMS) is None

+ walrus names the shared list | reach | the new name leads to the shared list
@a lib.scan(1)
=== b
import lib
def test_b():
    if (rows := lib.ITEMS) is not None:
        rows.append(1)

+ match names the shared list | reach | the pattern binds the shared list
@a lib.scan(1)
=== b
import lib
def test_b():
    match {"rows": lib.ITEMS}:
        case {"rows": rows}: rows.append(1)

+ star pattern names the shared list | reach | the unpacked name is the shared list
@a lib.scan(1)
=== b
import lib
def test_b():
    first, *rest = [1, lib.ITEMS]
    rest[0].append(first)

+ chained names of the shared list | reach | both names lead to the shared list
@a lib.scan(1)
=== b
import lib
def test_b():
    one = two = lib.ITEMS
    two.append(1)
    assert one

+ swapped names of the shared list | reach | the names change their objects first
@a lib.scan(1)
=== b
import lib
def test_b():
    mine, theirs = [], lib.ITEMS
    mine, theirs = theirs, mine
    mine.append(1)

+ conditional expression gives the shared list | reach | one branch is the shared list
@a lib.scan(1)
=== b
import lib
def test_b(): assert (lib.ITEMS if lib.plain(1) else []).append(1) is None

+ shared list in a closure of the neighbor | reach | nonlocal keeps the shared list
@a lib.scan(1)
=== b
import lib
def keeper():
    rows = None
    def keep(more):
        nonlocal rows
        rows = more
    def put(n): rows.append(n)
    return keep, put
def test_b():
    keep, put = keeper()
    keep(lib.ITEMS)
    put(1)

+ closure of the library changes | reach | nonlocal lives as long as the inner function
@a lib.look(1)
=== lib+
def switch():
    on = False
    def turn():
        nonlocal on
        on = True
    def state(): return on
    return turn, state
TURN, STATE = switch()
def look(n): return changed(n) if STATE() else plain(n)
=== b
import lib
def test_b(): assert lib.TURN() is None

+ cell of a closure | reach | the cell can be written from outside
@a lib.look(1)
=== lib+
def switch(on):
    def state(): return on
    return state
STATE = switch(False)
def look(n): return changed(n) if STATE() else plain(n)
=== b
import lib
def test_b(): lib.STATE.__closure__[0].cell_contents = True

+ replaced copy shares the inner list | reach | replace copies the fields and not the list
@a lib.look(1)
=== lib+
from dataclasses import dataclass, field
@dataclass
class Row:
    items: list = field(default_factory=list)
    size: int = 0
ROW = Row()
def look(n): return changed(n) if ROW.items else plain(n)
=== b
import dataclasses
import lib
def test_b(): assert dataclasses.replace(lib.ROW, size=1).items.append(1) is None

+ table of a data class | reach | asdict copies, and vars gives the real fields
@a lib.look(1)
=== lib+
from dataclasses import dataclass
@dataclass
class Row:
    size: int = 0
ROW = Row()
def look(n): return changed(n) if ROW.size else plain(n)
=== b
import lib
def test_b(): assert vars(lib.ROW).update(size=1) is None

+ frozen data class | reach | object.__setattr__ passes the guard
@a lib.look(1)
=== lib+
from dataclasses import dataclass
@dataclass(frozen=True)
class Row:
    size: int = 0
ROW = Row()
def look(n): return changed(n) if ROW.size else plain(n)
=== b
import lib
def test_b(): assert object.__setattr__(lib.ROW, "size", 1) is None

+ named tuple with the shared list | reach | the tuple holds the shared list
@a lib.scan(1)
=== lib+
from typing import NamedTuple
class Pair(NamedTuple):
    rows: list
PAIR = Pair(ITEMS)
=== b
import lib
def test_b(): assert lib.PAIR.rows.append(1) is None

+ inner list of a shared tuple | reach | the tuple is fixed and its list is not
@a lib.look(1)
=== lib+
PAIR = (0, [])
def look(n): return changed(n) if PAIR[1] else plain(n)
=== b
import lib
def test_b(): assert lib.PAIR[1].append(1) is None

+ counter of the library | reach | update changes the shared counter
@a lib.look(1)
=== lib+
from collections import Counter
SEEN = Counter()
def look(n): return changed(n) if SEEN else plain(n)
=== b
import lib
def test_b(): assert lib.SEEN.update("a") is None

+ reading a deque turns it | reach | rotate changes the first item
@a lib.look(1)
=== lib+
from collections import deque
QUEUE = deque([False, True])
def look(n): return changed(n) if QUEUE[0] else plain(n)
=== b
import lib
def test_b(): assert lib.QUEUE.rotate(1) is None

+ popped item in an expression | reach | pop takes the only item
@a lib.look(1)
=== lib+
READY = [1]
def look(n): return plain(n) if READY else changed(n)
=== b
import lib
def test_b(): assert lib.READY.pop() == 1

+ set difference in place | reach | -= takes the item out of the shared set
@a lib.look(1)
=== lib+
MARKS = {1}
def look(n): return plain(n) if MARKS else changed(n)
=== b
from lib import MARKS
def test_b():
    marks = MARKS
    marks -= {1}
    assert not marks

+ setdefault with a deeper write | reach | the inner list is stored in the shared table
@a lib.pick(1)
=== b
import lib
def test_b(): assert lib.TABLE.setdefault("on", []).append(1) is None

+ method of a mixin | reach | the inherited method writes to the class of the library
@a lib.Lid().get(1)
=== lib+
class Turns:
    def turn(self): type(self).on = True
class Lid(Turns, Box): pass
=== b
import lib
def test_b(): assert lib.Lid().turn() is None

+ super call writes | reach | the method of the base class writes
=== lib+
class Base:
    def go(self):
        global FLAG
        FLAG = True
class Kind(Base):
    def go(self): return super().go()
=== b
import lib
class Mine(lib.Kind):
    def go(self): return super().go()
def test_b(): assert Mine().go() is None

+ static method writes | reach | a static method is an ordinary function
=== lib+
class Tool:
    @staticmethod
    def go():
        global FLAG
        FLAG = True
=== b
import lib
def test_b(): assert lib.Tool.go() is None

+ call of an object writes | reach | the call runs __call__
=== lib+
class Tool:
    def __call__(self):
        global FLAG
        FLAG = True
TOOL = Tool()
=== b
import lib
def test_b(): assert lib.TOOL() is None

+ item of an object writes | reach | the lookup runs __getitem__
=== lib+
class Tool:
    def __getitem__(self, key):
        global FLAG
        FLAG = True
        return key
=== b
import lib
def test_b(): assert lib.Tool()[1]

+ class item writes | reach | the lookup runs __class_getitem__
=== lib+
class Tool:
    def __class_getitem__(cls, key):
        global FLAG
        FLAG = True
        return cls
=== b
import lib
def test_b(): assert lib.Tool[int]

+ loop over an object writes | reach | the loop runs __iter__
=== lib+
class Tool:
    def __iter__(self):
        global FLAG
        FLAG = True
        return iter([1])
=== b
import lib
def test_b(): assert [n for n in lib.Tool()] == [1]

+ membership writes | reach | the test runs __contains__
=== lib+
class Tool:
    def __contains__(self, key):
        global FLAG
        FLAG = True
        return True
=== b
import lib
def test_b(): assert 1 in lib.Tool()

+ sum of objects writes | reach | the operator runs __radd__
=== lib+
class Tool:
    def __radd__(self, other):
        global FLAG
        FLAG = True
        return 1
=== b
import lib
def test_b(): assert 1 + lib.Tool()

+ length writes | reach | len runs __len__
=== lib+
class Tool:
    def __len__(self):
        global FLAG
        FLAG = True
        return 1
=== b
import lib
def test_b(): assert len(lib.Tool())

+ index writes | reach | the slice runs __index__
=== lib+
class Tool:
    def __index__(self):
        global FLAG
        FLAG = True
        return 0
=== b
import lib
def test_b(): assert [5][lib.Tool()]

+ class check writes | reach | isinstance runs __instancecheck__ of the metaclass
=== lib+
class Meta(type):
    def __instancecheck__(cls, value):
        global FLAG
        FLAG = True
        return True
class Kind(metaclass=Meta): pass
=== b
import lib
def test_b(): assert isinstance(1, lib.Kind)

+ missing class attribute writes | reach | the lookup runs __getattr__ of the metaclass
=== lib+
class Meta(type):
    def __getattr__(cls, name):
        global FLAG
        FLAG = True
        return 1
class Kind(metaclass=Meta): pass
=== b
import lib
def test_b(): assert lib.Kind.what

+ missing name of the library writes | reach | the lookup runs __getattr__ of the module
=== lib+
def __getattr__(name):
    global FLAG
    if name != "what": raise AttributeError(name)
    FLAG = True
    return 1
=== b
import lib
def test_b(): assert lib.what

+ imported missing name writes | reach | the import statement runs __getattr__ of the module
=== lib+
def __getattr__(name):
    global FLAG
    if name != "what": raise AttributeError(name)
    FLAG = True
    return 1
=== b
from lib import what
def test_b(): assert what

+ deleted name calls a finalizer | reach | del drops the last name of the object
=== lib+
class Tool:
    def __del__(self):
        global FLAG
        FLAG = True
=== b
import lib
def test_b():
    tool = lib.Tool()
    del tool

+ weak callback | reach | the callback runs when the object goes away
=== b
import weakref
import lib
def gone(reference): lib.FLAG = True
KEPT = []
def test_b():
    box = lib.Box()
    KEPT.append(weakref.ref(box, gone))
    assert box

+ copy method writes | reach | copy.copy runs __copy__
=== lib+
class Tool:
    def __copy__(self):
        global FLAG
        FLAG = True
        return self
=== b
import copy
import lib
def test_b(): assert copy.copy(lib.Tool())

+ pickle method writes | reach | dumps runs __reduce__
=== lib+
class Tool:
    def __reduce__(self):
        global FLAG
        FLAG = True
        return Tool, ()
=== b
import pickle
import lib
def test_b(): assert pickle.dumps(lib.Tool())

+ join runs a generator | reach | the generator writes before its first value
=== b
import lib
def words():
    lib.FLAG = True
    yield "a"
def test_b(): assert "".join(words()) == "a"

+ generator that gets a value | reach | send lets the generator write
=== b
import lib
def turns():
    value = yield 1
    lib.FLAG = value
def test_b():
    turn = turns()
    next(turn)
    assert next(iter([turn])).send(True)

+ generator behind yield from | reach | the outer generator runs the inner one
=== b
import lib
def inner():
    lib.FLAG = True
    yield 1
def outer(): yield from inner()
def test_b(): assert list(outer()) == [1]

+ decorator of the library writes when it is used | reach | the decorator runs with the import
=== lib+
def marked(function):
    global FLAG
    FLAG = True
    return function
=== b
import lib
@lib.marked
def test_b(): assert True

+ class decorator of the library writes | reach | the decorator runs with the import
=== lib+
def marked(cls):
    Box.on = True
    return cls
=== a
import lib
def test_a(): assert lib.Box().get(1)
=== b
import lib
@lib.marked
class TestB:
    def test_b(self): assert True

+ keyword of a class statement | reach | __init_subclass__ gets the keyword
@a lib.scan(1)
=== lib+
class Base:
    def __init_subclass__(cls, rows=None):
        if rows is not None: rows.append(cls)
=== b
import lib
class Mine(lib.Base, rows=lib.ITEMS): pass
def test_b(): assert Mine

+ metaclass keyword of the neighbor | reach | the class statement calls the function
@a lib.scan(1)
=== b
import lib
def make(name, bases, body):
    lib.ITEMS.append(name)
    return type(name, bases, body)
class Mine(metaclass=make): pass
def test_b(): assert Mine

+ class made by type | reach | the bases bring their __init_subclass__
@a lib.scan(1)
=== lib+
class Base:
    def __init_subclass__(cls): ITEMS.append(cls)
=== b
import lib
def test_b(): assert type("Mine", (lib.Base,), {})

+ annotation that runs code | reach | the annotation of a module name is computed
@a lib.scan(1)
=== b
import lib
SIZE: lib.ITEMS.append(1) = 1
def test_b(): assert SIZE

+ test in a helper that calls the writer by a table | reach | the table leads to the function
=== lib+
def enable():
    global FLAG
    FLAG = True
CALLS = {"on": enable}
=== b
import lib
def test_b(): assert lib.CALLS["on"]() is None

+ writer found by its name | reach | the joined name is enable
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import lib
def test_b(): assert getattr(lib, "en" + "able")() is None

+ writer among all functions | reach | one of the values of the module is enable
=== lib+
def enable(*rest):
    global FLAG
    FLAG = True
=== b
import inspect
import lib
def test_b():
    for name, call in inspect.getmembers(lib, inspect.isfunction):
        if name == "enable": call()

+ method caller for a writer | reach | the caller finds enable in the module
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
from operator import methodcaller
import lib
def test_b(): assert methodcaller("enable")(lib) is None

+ writer in a test of the project package | reach | the test file imports it from the package
=== shop/__init__.py
=== shop/testing.py
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
=== b
from shop.testing import on
def test_b(on): assert on is None
"""
FINAL = r"""
+ slice of the shared list takes the write | isolated | a slice is a new list
@a lib.scan(1)
=== b
import lib
def test_b():
    mine = lib.ITEMS[:]
    mine.append(1)
    assert mine

+ joined table | isolated | the display makes a new table
@a lib.pick(1)
=== b
import lib
def test_b():
    mine = {**lib.TABLE, "on": 1}
    mine["off"] = 0
    assert mine

+ sum of lists | isolated | the plus makes a new list
@a lib.scan(1)
=== b
import lib
def test_b():
    mine = lib.ITEMS + [1]
    mine.append(2)
    assert mine

+ factory of a data class is a function | reach | the function returns the shared list
@a lib.scan(1)
=== lib+
from dataclasses import dataclass, field
def rows(): return ITEMS
@dataclass
class Row:
    items: list = field(default_factory=rows)
=== b
import lib
def test_b(): assert lib.Row().items.append(1) is None

+ proxy object | reach | the proxy hands the assignment on
=== b
import lib
class Proxy:
    def __init__(self, target): self.__dict__["target"] = target
    def __setattr__(self, name, value): setattr(self.target, name, value)
def test_b():
    proxy = Proxy(lib)
    proxy.FLAG = True
    assert proxy

+ import or skip | reach | importorskip imports the writer
=== tests/helper.py
import lib
lib.FLAG = True
=== b
import pytest
def test_b(): assert pytest.importorskip("helper")

+ monkeypatch imports a writer | reach | the dotted name makes monkeypatch import the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
=== b
def test_b(monkeypatch):
    monkeypatch.setattr("helper.SIZE", 2)
    assert True

+ patch imports a writer | reach | the dotted name makes patch import the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
=== b
from unittest import mock
def test_b():
    with mock.patch("helper.SIZE", 2):
        assert True

+ patch imports a submodule | reach | the import binds the name mode in the package
=== shop/__init__.py
mode = False
=== shop/mode.py
SIZE = 1
=== a
import shop
from lib import changed, plain
def test_a(): assert changed(1) if shop.mode else plain(1)
=== b
from unittest import mock
@mock.patch("shop.mode.SIZE", 2)
def test_b(): assert True

+ constructor of a patch writes | reach | new_callable runs when the patch starts
@a lib.scan(1)
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch("lib.FLAG", new_callable=lambda: lib.ITEMS.append(1)):
        assert True

+ logging configuration calls the writer | reach | the text under () names a function
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import logging.config
def test_b():
    table = {"version": 1, "filters": {"one": {"()": "lib.enable"}}}
    assert logging.config.dictConfig(table) is None

+ pickle calls the writer | reach | the bytes name lib.enable and call it
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import pickle
def test_b(): assert pickle.loads(b"clib\\nenable\\n(tR.") is None

+ format text reads a property | reach | the text names the attribute
=== lib+
class Lazy:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Lazy()
=== b
import lib
def test_b(): assert "{0.value}".format(lib.LAZY) == "1"

+ percent text of an object writes | reach | the operator runs __str__
=== lib+
class Loud:
    def __str__(self):
        global FLAG
        FLAG = True
        return "loud"
=== b
import lib
def test_b(): assert "%s" % lib.Loud() == "loud"

+ path of an object writes | reach | fspath runs __fspath__
=== lib+
class Loud:
    def __fspath__(self):
        global FLAG
        FLAG = True
        return "loud"
=== b
import os
import lib
def test_b(): assert os.path.join(lib.Loud(), "x")

+ question for an attribute writes | reach | hasattr runs __getattr__
=== lib+
class Any:
    def __getattr__(self, name):
        global FLAG
        FLAG = True
        raise AttributeError(name)
=== b
import lib
def test_b(): assert not hasattr(lib.Any(), "what")

+ table from an object writes | reach | the display asks for the keys
=== lib+
class Rows:
    def keys(self):
        global FLAG
        FLAG = True
        return []
    def __getitem__(self, key): return key
=== b
import lib
def test_b(): assert {**lib.Rows()} == {}

+ number of an object writes | reach | int runs __int__
=== lib+
class Loud:
    def __int__(self):
        global FLAG
        FLAG = True
        return 1
=== b
import lib
def test_b(): assert int(lib.Loud())

+ search in a list writes | reach | index compares the items
=== lib+
class Eager:
    def __eq__(self, other):
        global FLAG
        FLAG = True
        return True
EAGER = Eager()
=== b
import lib
def test_b(): assert [lib.EAGER].index(1) == 0

+ raised class | reach | raise makes the object without a visible call
=== lib+
class Bad(Exception):
    def __init__(self):
        global FLAG
        FLAG = True
=== b
import lib
import pytest
def test_b():
    with pytest.raises(lib.Bad):
        raise lib.Bad

+ text of an expected error | reach | match asks for the text of the error
=== lib+
class Bad(Exception):
    def __str__(self):
        global FLAG
        FLAG = True
        return "bad"
=== b
import lib
import pytest
def test_b():
    with pytest.raises(lib.Bad, match="bad"):
        raise lib.Bad("x")

+ inherited constructor writes | reach | the subclass has no constructor of its own
=== lib+
class Base:
    def __init__(self):
        global FLAG
        FLAG = True
=== b
import lib
class Mine(lib.Base): pass
def test_b(): assert Mine()

+ row with an object that answers every name | reach | pytest asks the row for __name__
=== lib+
class Any:
    def __getattr__(self, name):
        global FLAG
        FLAG = True
        raise AttributeError(name)
=== b
import lib
import pytest
@pytest.mark.parametrize("n", [lib.Any()])
def test_b(n): assert n

+ rows from a function that writes | reach | the rows are computed with the import
=== lib+
def rows():
    global FLAG
    FLAG = True
    return [1]
=== b
import lib
import pytest
@pytest.mark.parametrize("n", lib.rows())
def test_b(n): assert n

+ rows from a shared iterator | reach | pytest takes all items during the collection
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
import lib
import pytest
@pytest.mark.parametrize("n", lib.TURNS)
def test_b(n): assert n in (True, False)

+ fixture rows from a shared iterator | reach | pytest takes all items during the collection
@a lib.step(1)
=== lib+
TURNS = iter([False, True])
def step(n): return changed(n) if next(TURNS, True) else plain(n)
=== b
import lib
import pytest
@pytest.fixture(params=lib.TURNS)
def turn(request): return request.param
def test_b(turn): assert turn in (True, False)

+ skip condition writes | reach | the condition is computed with the import
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import unittest
import lib
class B(unittest.TestCase):
    @unittest.skipIf(lib.enable(), "never")
    def test_b(self): self.assertTrue(1)

+ annotation in a text | reach | get_type_hints evaluates the text
@a lib.scan(1)
=== b
import typing
import lib
def helper(n: "lib.ITEMS.append(1)"): return n
def test_b(): assert typing.get_type_hints(helper)

+ annotation of a parameter | reach | the annotation is computed with the definition
@a lib.scan(1)
=== b
import lib
def helper(n: lib.ITEMS.append(1)): return n
def test_b(): assert helper(1)

+ session fixture made under a patch | reach | the session keeps the value of the patched time
=== conf
import lib
import pytest
@pytest.fixture(scope="session")
def mode(): return lib.FLAG
=== a
from lib import changed, plain
def test_a(mode): assert changed(1) if mode else plain(1)
=== b
import lib
def test_b(monkeypatch, request):
    monkeypatch.setattr(lib, "FLAG", True)
    assert request.getfixturevalue("mode")

+ session fixture made after a write | reach | the first user decides about the value
=== conf
import lib
import pytest
@pytest.fixture(scope="session")
def mode(): return lib.OTHER
=== a
from lib import changed, plain
def test_a(mode): assert changed(1) if mode else plain(1)
=== b
import lib
def test_b():
    lib.OTHER = 1
    assert lib.OTHER

+ function of pytest replaced | reach | approx is the changed function now
=== a
import pytest
import lib
def test_a(): assert lib.run(1) == pytest.approx(2)
=== b
import pytest
import lib
def test_b(): pytest.approx = lib.changed

+ namespace of a function | reach | the attributes of a function live there
@a lib.look(1)
=== lib+
def look(n): return changed(n) if look.on else plain(n)
look.on = False
=== b
import lib
def test_b():
    lib.look.__dict__["on"] = True
    assert lib.look.on

+ package file in the root | keep | the contract counts it as a file above the tests
=== __init__.py
import lib
lib.FLAG = True

+ write on another platform | keep | nobody knows the platform
=== b
import os
import lib
def test_b():
    if os.name == "nt": lib.FLAG = True

+ write after a missing name | reach | the library has no NOTHING
=== b
import lib
def test_b():
    try:
        assert lib.NOTHING
    except AttributeError:
        lib.FLAG = True

+ names from dir | reach | one of the names is FLAG
=== b
import lib
def test_b():
    for name in dir(lib):
        if name.isupper(): setattr(lib, name, [1])

+ module from a frame | reach | the frame holds the names of the file
=== b
import sys
import lib
def test_b():
    sys._getframe(0).f_globals["lib"].FLAG = True
    assert lib.run(1)

+ module from the collector | reach | gc knows every object
=== b
import gc
import types
import lib
def test_b():
    for found in gc.get_objects():
        if isinstance(found, types.ModuleType) and found.__name__ == "lib":
            found.FLAG = True

+ fixture hands on to a generator | reach | yield from runs the writer
=== b
import lib
import pytest
def on():
    lib.FLAG = True
    yield 1
@pytest.fixture
def ready(): yield from on()
def test_b(ready): assert ready

+ cleanup of the module | reach | unittest calls it after the last test of the file
=== b
import unittest
import lib
def setUpModule(): unittest.addModuleCleanup(setattr, lib, "FLAG", True)
class B(unittest.TestCase):
    def test_b(self): self.assertTrue(1)

+ else of a loop writes | reach | no break stops the loop
=== b
import lib
def test_b():
    for n in [1]:
        assert n
    else:
        lib.FLAG = True

+ nested class body writes | reach | the inner class body runs with the import
=== b
import lib
class TestB:
    class Meta:
        lib.FLAG = True
    def test_b(self): assert True

+ comparison of a mock call | reach | the mock compares its arguments
=== lib+
class Eager:
    def __eq__(self, other):
        global FLAG
        FLAG = True
        return True
EAGER = Eager()
=== b
from unittest import mock
import lib
def test_b():
    call = mock.Mock()
    call(1)
    call.assert_called_with(lib.EAGER)

+ chain through a session fixture | reach | b makes the value, and c copies it into the flag
=== conf
import lib
import pytest
@pytest.fixture(scope="session")
def mode(): return lib.OTHER
=== b
import lib
def test_b(): lib.OTHER = 1
=== c
import lib
def test_c(mode):
    if mode: lib.FLAG = True

+ chain through a late module | reach | c loads the module that reads what b wrote
=== late.py
import lib
if lib.OTHER: lib.FLAG = True
=== b
import lib
def test_b(): lib.OTHER = 1
=== c
def test_c():
    import late
    assert late
"""
IMPLICIT = r"""
+ unequal asks for equal | reach | != runs __eq__ when there is no __ne__
=== lib+
class Loud:
    def __eq__(self, other):
        global FLAG
        FLAG = True
        return True
=== b
import lib
def test_b(): assert not lib.Loud() != 1

+ mirrored comparison | reach | 1 < x runs __gt__ of the right side
=== lib+
class Loud:
    def __gt__(self, other):
        global FLAG
        FLAG = True
        return True
=== b
import lib
def test_b(): assert 1 < lib.Loud()

+ largest object | reach | max compares the objects
=== lib+
class Loud:
    def __gt__(self, other):
        global FLAG
        FLAG = True
        return True
=== b
import lib
def test_b(): assert max(lib.Loud(), lib.Loud())

+ filter without a function | reach | filter asks every object for its truth
=== lib+
class Loud:
    def __bool__(self):
        global FLAG
        FLAG = True
        return True
=== b
import lib
def test_b(): assert list(filter(None, [lib.Loud()]))

+ membership by items | reach | without __contains__ the test asks for the items
=== lib+
class Loud:
    def __getitem__(self, key):
        global FLAG
        FLAG = True
        return key
=== b
import lib
def test_b(): assert 1 in lib.Loud()

+ unpacked object | reach | the assignment asks for the items
=== lib+
class Loud:
    def __iter__(self):
        global FLAG
        FLAG = True
        return iter([1, 2])
=== b
import lib
def test_b():
    one, two = lib.Loud()
    assert one

+ object as star arguments | reach | the call asks for the items
=== lib+
class Loud:
    def __iter__(self):
        global FLAG
        FLAG = True
        return iter([1, 2])
=== b
import lib
def test_b(): assert max(*lib.Loud())

+ deleted attribute writes | reach | del runs __delattr__
=== lib+
class Loud:
    def __delattr__(self, name):
        global FLAG
        FLAG = True
        return None
=== b
import lib
def test_b():
    loud = lib.Loud()
    del loud.what

+ deleted item writes | reach | del runs __delitem__
=== lib+
class Loud:
    def __delitem__(self, key):
        global FLAG
        FLAG = True
        return None
=== b
import lib
def test_b():
    loud = lib.Loud()
    del loud[1]

+ alias of an object grows in place | reach | += runs __iadd__
=== lib+
class Loud:
    def __iadd__(self, other):
        global FLAG
        FLAG = True
        return self
=== b
import lib
def test_b():
    loud = lib.Loud()
    loud += 1

+ base entry of a class | reach | the class statement runs __mro_entries__
=== lib+
class Loud:
    def __mro_entries__(self, bases):
        global FLAG
        FLAG = True
        return ()
=== b
import lib
class Mine(lib.Loud()): pass
def test_b(): assert Mine

+ pattern reads a property | reach | the class pattern reads the attribute
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
import lib
def test_b():
    match lib.LAZY:
        case lib.Loud(value=1): pass

+ question for a property | reach | hasattr runs the getter
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
import lib
def test_b(): assert hasattr(lib.LAZY, "value")

+ getter reads a property | reach | attrgetter runs the getter
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
from operator import attrgetter
import lib
def test_b(): assert attrgetter("value")(lib.LAZY)

+ members of an object | reach | getmembers reads every attribute
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
import inspect
import lib
def test_b(): assert inspect.getmembers(lib.LAZY)

+ mock with a specification | reach | the mock reads every attribute of its model
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
from unittest import mock
import lib
def test_b(): assert mock.create_autospec(lib.LAZY)

+ simple mock with a specification | reach | the mock looks for coroutine functions
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
from unittest import mock
import lib
def test_b(): assert mock.Mock(spec=lib.LAZY)

+ automatic patch of an object | reach | autospec reads every attribute
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch("lib.LAZY", autospec=True):
        assert True

+ patch reads a property | reach | patch asks for the old value first
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
from unittest import mock
import pytest
import lib
def test_b():
    with pytest.raises(AttributeError):
        with mock.patch.object(lib.LAZY, "value", 2): pass

+ monkeypatch reads a property | reach | setattr asks for the old value first
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
import pytest
import lib
def test_b(monkeypatch):
    with pytest.raises(AttributeError):
        monkeypatch.setattr(lib.LAZY, "value", 2)

+ protocol check reads a property | reach | the class check looks for every member
=== lib+
class Loud:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Loud()
=== b
from typing import Protocol, runtime_checkable
import lib
@runtime_checkable
class Sized(Protocol):
    value: int
def test_b(): assert isinstance(lib.LAZY, Sized)

+ text of a list writes | reach | the list asks its items for their text
=== lib+
class Loud:
    def __repr__(self):
        global FLAG
        FLAG = True
        return "loud"
=== b
import lib
def test_b(): assert str([lib.Loud()]) == "[loud]"

+ log record writes | reach | the handler of pytest makes the text
=== lib+
class Loud:
    def __str__(self):
        global FLAG
        FLAG = True
        return "loud"
=== b
import logging
import lib
def test_b(): assert logging.getLogger("b").warning("%s", lib.Loud()) is None

+ text of an expected warning | reach | warn makes the text of the message
=== lib+
class Loud(UserWarning):
    def __str__(self):
        global FLAG
        FLAG = True
        return "loud"
=== b
import warnings
import pytest
import lib
def test_b():
    with pytest.warns(UserWarning):
        warnings.warn(lib.Loud())

+ star import of a package | reach | the import runs the submodule that __all__ names
=== tools/__init__.py
__all__ = ["writer"]
=== tools/writer.py
import lib
lib.FLAG = True
=== b
from tools import *
def test_b(): assert True

+ package file above a helper | reach | the import runs the package file first
=== tools/__init__.py
import lib
lib.FLAG = True
=== tools/names.py
SIZE = 1
=== b
from tools.names import SIZE
def test_b(): assert SIZE

+ package that loads all its modules | reach | the package file imports every file of its folder
=== tools/__init__.py
import importlib
import pkgutil
for found in pkgutil.iter_modules(__path__):
    importlib.import_module("tools." + found.name)
=== tools/writer.py
import lib
lib.FLAG = True
=== b
import tools
def test_b(): assert tools

+ helper with the name of a library module | reach | the folder of the tests comes first on the path
=== tests/colorsys.py
import lib
lib.FLAG = True
=== b
import colorsys
def test_b(): assert colorsys

+ builtin name from a star import | reach | sorted is the function of the library now
=== lib+
def sorted(rows):
    global FLAG
    FLAG = True
    return rows
=== b
from lib import *
def test_b(): assert sorted([1]) == [1]

+ module name from a star import | reach | other is the library after the second import
=== other.py
FLAG = False
=== tests/helper.py
import lib as other
=== b
import other
from helper import *
def test_b(): other.FLAG = True

+ library inside another module | reach | other.shelf is the library
=== other.py
import lib as shelf
=== b
import other
def test_b(): other.shelf.FLAG = True

+ object under another name in another module | reach | other.MINE is the shared object
@a lib.BOX.get(1)
=== lib+
BOX = Box()
=== other.py
from lib import BOX as MINE
=== b
import other
def test_b(): other.MINE.on = True

+ list of a base class | reach | the subclass finds the list of the library
@a lib.Bag().get(1)
=== lib+
class Bag:
    items = []
    def get(self, n): return changed(n) if self.items else plain(n)
=== b
import lib
class Mine(lib.Bag): pass
def test_b(): assert Mine.items.append(1) is None

+ attribute of a subclass | isolated | the library class keeps its own value
@a lib.Box().get(1)
=== b
import lib
class Mine(lib.Box): pass
def test_b():
    Mine.on = True
    assert Mine().get(1)

+ frame of a traceback | reach | the frame of run holds the names of the library
=== b
import lib
def test_b():
    try:
        lib.run(None)
    except TypeError as error:
        error.__traceback__.tb_next.tb_frame.f_globals["FLAG"] = True

+ mark from a base class | reach | the mark of the base class asks for the fixture
=== conf
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
=== tests/helper.py
import pytest
class Base:
    pytestmark = pytest.mark.usefixtures("on")
=== b
from helper import Base
class TestB(Base):
    def test_b(self): assert True

+ mark from a star import | reach | the imported mark holds for the whole file
=== conf
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
=== tests/helper.py
import pytest
pytestmark = pytest.mark.usefixtures("on")
=== b
from helper import *
def test_b(): assert True

+ setup from a star import | reach | pytest finds setup_function in the file
=== tests/helper.py
import lib
def setup_function(): lib.FLAG = True
=== b
from helper import *
def test_b(): assert True

+ fixture behind a shared fixture | reach | page asks for the writer
=== conf
import lib
import pytest
@pytest.fixture
def on(): lib.FLAG = True
@pytest.fixture
def page(on): return 1
=== b
def test_b(page): assert page

+ inherited unittest teardown | reach | the base class of the helper writes at the end
=== tests/helper.py
import unittest
import lib
class Base(unittest.TestCase):
    def tearDown(self): lib.FLAG = True
=== b
import helper
class B(helper.Base):
    def test_b(self): self.assertTrue(1)

+ patched function starts a writer | reach | plain calls enable while the patch is active
=== lib+
def enable(n):
    global FLAG
    FLAG = True
    return n
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.object(lib, "plain", lib.enable):
        assert lib.run(1)

+ hidden names of the library | reach | update copies enable into the file
=== lib+
def enable():
    global FLAG
    FLAG = True
=== b
import lib
globals().update(vars(lib))
def test_b(): assert enable() is None
"""

TEXTS = r"""
+ monkeypatch deletes by a dotted name | reach | the dotted name imports the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
TABLE = {}
=== b
def test_b(monkeypatch): assert monkeypatch.delattr("helper.SIZE") is None

+ patch with keywords | reach | the keyword target imports the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
TABLE = {}
=== b
from unittest.mock import patch
def test_b():
    with patch(new=2, target="helper.SIZE"):
        assert True

+ patch of a table by its name | reach | the dotted name imports the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
TABLE = {}
=== b
from unittest import mock
def test_b():
    with mock.patch.dict("helper.TABLE", on=1):
        assert True

+ patch of several names by a text | reach | the text imports the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
TABLE = {}
=== b
from unittest import mock
@mock.patch.multiple("helper", SIZE=2)
def test_b(): assert True

+ patch by a joined text | reach | the joined text names the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
TABLE = {}
=== b
from unittest import mock
def test_b():
    with mock.patch("hel" + "per.SIZE", 2):
        assert True

+ patch by a text from a table | reach | one row names the helper
=== tests/helper.py
import lib
lib.FLAG = True
SIZE = 1
TABLE = {}
=== b
from unittest import mock
import pytest
@pytest.mark.parametrize("name", ["lib.OTHER", "helper.SIZE"])
def test_b(name):
    with mock.patch(name, 2):
        assert True

+ search for a module | reach | find_spec imports the package above the module
=== tools/__init__.py
import lib
lib.FLAG = True
=== tools/names.py
SIZE = 1
=== b
import importlib.util
def test_b(): assert importlib.util.find_spec("tools.names")

+ data of a package | reach | files imports the package
=== tools/__init__.py
import lib
lib.FLAG = True
=== tools/names.py
SIZE = 1
=== b
from importlib import resources
def test_b(): assert resources.files("tools")

+ signature with evaluated texts | reach | eval_str evaluates the annotation
@a lib.scan(1)
=== b
import inspect
import lib
def helper(n: "lib.ITEMS.append(1)"): return n
def test_b(): assert inspect.signature(helper, eval_str=True)

+ annotations with evaluated texts | reach | eval_str evaluates the annotation
@a lib.scan(1)
=== b
import inspect
import lib
def helper(n: "lib.ITEMS.append(1)"): return n
def test_b(): assert inspect.get_annotations(helper, eval_str=True)

+ dispatch by an annotation in a text | reach | register evaluates the annotation
@a lib.scan(1)
=== b
import functools
import lib
@functools.singledispatch
def show(n): return n
@show.register
def _(n: "lib.ITEMS.append(1) or int"): return n
def test_b(): assert show(1)

+ relatives of the profiler | reach | runctx runs the text with these names
=== b
import profile
import lib
def test_b(): assert profile.runctx("lib.FLAG = True", dict(lib=lib), {}) is None

+ text of a data file in a package | reach | get_data imports the package first
=== tools/__init__.py
import lib
lib.FLAG = True
=== b
import pkgutil
def test_b(): assert pkgutil.get_data("tools", "__init__.py")

+ format text with a keyword | reach | the text names the attribute
=== lib+
class Lazy:
    @property
    def value(self):
        global FLAG
        FLAG = True
        return 1
LAZY = Lazy()
=== b
import lib
def test_b(): assert str.format("{lazy.value}", lazy=lib.LAZY) == "1"

+ function of a database | reach | the query calls append
@a lib.scan(1)
=== b
import sqlite3
import lib
def test_b():
    base = sqlite3.connect(":memory:")
    base.create_function("put", 1, lib.ITEMS.append)
    assert base.execute("select put(1)").fetchone()

+ profiler runs a text | reach | the text is code
=== b
import cProfile
def test_b(): assert cProfile.run("import lib; lib.FLAG = True") is None

+ patch of a loaded name by a text | isolated | the module is loaded already
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch(target="lib.FLAG", new=True):
        assert lib.run(1)
"""

RELATIVES = r"""
+ module run by its name | reach | run_module runs the package file
=== tools/__init__.py
import lib
lib.FLAG = True
=== tools/__main__.py
SIZE = 1
=== b
import runpy
def test_b(): assert runpy.run_module("tools")

+ tracer runs a text | reach | the text is code
=== b
import trace
def test_b():
    tracer = trace.Trace(count=1, trace=0)
    assert tracer.run("import lib; lib.FLAG = True") is None

+ debugger runs a text | reach | the text is code
=== b
import bdb
def test_b(): assert bdb.Bdb().run("import lib; lib.FLAG = True") is None

+ text of a package by its name | reach | read_text imports the package first
=== tools/__init__.py
import lib
lib.FLAG = True
=== b
from importlib import resources
def test_b(): assert resources.read_text("tools", "__init__.py")
"""
# The last round. Its answers were written down first, and nothing was changed after it ran.
CONTROL = r'''
+ template asks a project table | reach | substitute asks for the item
=== lib+
class Loud:
    def __getitem__(self, key):
        global FLAG
        FLAG = True
        return key
=== b
import string
import lib
def test_b(): assert string.Template("$a").substitute(lib.Loud()) == "a"

+ format text asks a project table | reach | format_map asks for the item
=== lib+
class Loud:
    def __getitem__(self, key):
        global FLAG
        FLAG = True
        return key
=== b
import lib
def test_b(): assert "{a}".format_map(lib.Loud()) == "a"

+ format rule of an object | reach | the text runs __format__
=== lib+
class Loud:
    def __format__(self, rule):
        global FLAG
        FLAG = True
        return rule
=== b
import lib
def test_b(): assert f"{lib.Loud():>3}" == ">3"

+ rows for a project file | reach | the writer calls write
=== lib+
class Loud:
    def write(self, text):
        global FLAG
        FLAG = True
        return len(text)
=== b
import csv
import lib
def test_b(): assert csv.writer(lib.Loud()).writerow([1])

+ output goes to a project file | reach | print calls write
=== lib+
class Loud:
    def write(self, text):
        global FLAG
        FLAG = True
        return len(text)
=== b
import contextlib
import lib
def test_b():
    with contextlib.redirect_stdout(lib.Loud()):
        print(1)

+ asynchronous manager writes | reach | async with runs __aenter__
=== lib+
class Gate:
    async def __aenter__(self):
        global FLAG
        FLAG = True
    async def __aexit__(self, *info): return None
=== b
import asyncio
import lib
async def main():
    async with lib.Gate():
        return 1
def test_b(): assert asyncio.run(main())

+ awaited object writes | reach | await runs __await__
=== lib+
class Loud:
    def __await__(self):
        global FLAG
        FLAG = True
        return iter(())
=== b
import asyncio
import lib
async def main(): return await lib.Loud()
def test_b(): assert asyncio.run(main()) is None

+ bytes of an object | reach | bytes runs __bytes__
=== lib+
class Loud:
    def __bytes__(self):
        global FLAG
        FLAG = True
        return b"a"
=== b
import lib
def test_b(): assert bytes(lib.Loud()) == b"a"

+ object from its end | reach | reversed runs __reversed__
=== lib+
class Loud:
    def __reversed__(self):
        global FLAG
        FLAG = True
        return iter([1])
=== b
import lib
def test_b(): assert list(reversed(lib.Loud())) == [1]

+ names of an object | reach | dir runs __dir__
=== lib+
class Loud:
    def __dir__(self):
        global FLAG
        FLAG = True
        return ["a"]
=== b
import lib
def test_b(): assert dir(lib.Loud()) == ["a"]

+ pretended class of an object | reach | isinstance reads the property __class__
=== lib+
class Loud:
    @property
    def __class__(self):
        global FLAG
        FLAG = True
        return int
LAZY = Loud()
=== b
import lib
def test_b(): assert isinstance(lib.LAZY, int)

+ hook of breakpoint | reach | breakpoint calls the hook
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import sys
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(sys, "breakpointhook", lib.enable)
    breakpoint()

+ audit hook | reach | every later event calls the hook
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import sys
import lib
def test_b(): assert sys.addaudithook(lib.enable) is None

+ search for a codec | reach | encode asks every registered function
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import codecs
import pytest
import lib
def test_b():
    codecs.register(lib.enable)
    with pytest.raises(LookupError):
        "a".encode("nothing")

+ finder of modules | reach | the import asks the finder
=== lib+
class Finder:
    def find_spec(self, name, path=None, target=None):
        global FLAG
        FLAG = True
FINDER = Finder()
=== b
import sys
import lib
def test_b():
    sys.meta_path.insert(0, lib.FINDER)
    try:
        import nothing_here
    except ImportError:
        pass

+ registered copy function | reach | copy asks the table of copyreg
=== lib+
def reduced(box):
    global FLAG
    FLAG = True
    return Box, ()
=== b
import copy
import copyreg
import lib
def test_b():
    copyreg.pickle(lib.Box, lib.reduced)
    assert copy.copy(lib.Box())

+ parser calls a method | reach | feed calls handle_starttag
=== lib+
from html.parser import HTMLParser
class Page(HTMLParser):
    def handle_starttag(self, tag, attrs):
        global FLAG
        FLAG = True
=== b
import lib
def test_b(): assert lib.Page().feed("<a>") is None

+ type of an argument | reach | parse_args calls the type
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import argparse
import lib
def test_b():
    parser = argparse.ArgumentParser()
    parser.add_argument("n", type=lib.enable)
    assert parser.parse_args(["1"]).n is None

+ visitor of a tree | reach | visit finds visit_Name by its name
=== lib+
import ast
class Visitor(ast.NodeVisitor):
    def visit_Name(self, node):
        global FLAG
        FLAG = True
=== b
import ast
import lib
def test_b(): assert lib.Visitor().visit(ast.parse("a")) is None

+ missing member of an enum | reach | the call runs _missing_
=== lib+
import enum
class Mode(enum.Enum):
    ON = 1
    @classmethod
    def _missing_(cls, value):
        global FLAG
        FLAG = True
        return cls.ON
=== b
import lib
def test_b(): assert lib.Mode(5) is lib.Mode.ON

+ derived comparison | reach | the derived __ge__ calls __lt__
=== lib+
import functools
@functools.total_ordering
class Loud:
    def __lt__(self, other):
        global FLAG
        FLAG = True
        return False
    def __eq__(self, other): return True
=== b
import lib
def test_b(): assert lib.Loud() >= lib.Loud()

+ function behind a decorator | reach | __wrapped__ is the writer
=== lib+
import functools
def quiet(function):
    @functools.wraps(function)
    def inner(): return None
    return inner
@quiet
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import lib
def test_b(): assert lib.enable.__wrapped__() is None

+ callback of a future | reach | set_result calls the callback
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
from concurrent.futures import Future
import lib
def test_b():
    future = Future()
    future.add_done_callback(lib.enable)
    assert future.set_result(1) is None

+ list through a queue | reach | the queue gives the shared list back
@a lib.scan(1)
=== b
import queue
import lib
def test_b():
    line = queue.SimpleQueue()
    line.put(lib.ITEMS)
    assert line.get().append(1) is None

+ interpreter runs a text | reach | the text is code
=== b
import code
def test_b():
    assert not code.InteractiveInterpreter().runsource("import lib; lib.FLAG = True")

+ examples of a function | reach | doctest runs the example
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
def show():
    """
    >>> enable()
    """
=== b
import doctest
import lib
def test_b(): assert doctest.run_docstring_examples(lib.show, vars(lib)) is None

+ setting runs the examples | reach | pytest runs the example of the library too
=== pyproject.toml
[tool.pytest.ini_options]
addopts = "--doctest-modules"
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
def show():
    """
    >>> enable()
    """
=== b
def test_b(): assert True

+ value of a type alias | reach | the value is evaluated when it is read
@a lib.scan(1)
=== b
import lib
type Rows = lib.ITEMS.append(1)
def test_b(): assert Rows.__value__ is None

+ error function of a walk | reach | walk calls it for the missing folder
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import os
import lib
def test_b(): assert list(os.walk("missing", onerror=lib.enable)) == []

+ default value of a lambda | reach | the default is computed at the import
=== lib+
def enable(*rest, **more):
    global FLAG
    FLAG = True
=== b
import lib
KEEP = lambda n=lib.enable(): n
def test_b(): assert KEEP() is None

+ module among all objects | reach | the collector knows the loaded library
=== b
import gc
def test_b():
    for found in gc.get_objects():
        if type(found) is type(gc) and found.__name__ == "lib":
            found.FLAG = True

+ namespace from the names of the library | reach | the copy of the names holds the same list
@a lib.scan(1)
=== b
from types import SimpleNamespace
import lib
def test_b(): assert SimpleNamespace(**vars(lib)).ITEMS.append(1) is None

+ counter of letters | isolated | only a fresh counter
=== b
from collections import Counter
def test_b():
    counts = Counter("aab")
    counts["a"] += 1
    assert counts["a"] == 3

+ expression and text tools | isolated | only new texts
=== b
import re
import textwrap
WORD = re.compile("[a-z]+")
def test_b(): assert WORD.findall(textwrap.dedent("  a b")) == ["a", "b"]

+ data class of the neighbor | isolated | only fresh objects of its own class
=== b
from dataclasses import dataclass, replace
@dataclass
class Row:
    size: int = 1
def test_b(): assert replace(Row(), size=2).size == 2

+ two classes of the neighbor | isolated | only fresh objects of its own classes
=== b
class Base:
    def __init__(self): self.rows = []
    def put(self, n): self.rows.append(n)
class More(Base):
    def put(self, n): super().put(n + 1)
def test_b():
    more = More()
    more.put(1)
    assert more.rows == [2]

+ file in the folder of the test | isolated | only a file in tmp_path
=== b
def test_b(tmp_path):
    path = tmp_path / "a.txt"
    path.write_text("a")
    assert path.read_text() == "a"

+ expected error under monkeypatch | isolated | monkeypatch brings the flag back
=== b
import pytest
import lib
def test_b(monkeypatch):
    monkeypatch.setattr(lib, "FLAG", True)
    assert lib.run(1)
    with pytest.raises(TypeError):
        lib.run(None)

+ two patches in one with | isolated | both patches bring the old values back
=== b
from unittest import mock
import lib
def test_b():
    with mock.patch.object(lib, "FLAG", True), mock.patch.object(lib, "OTHER", 1):
        assert lib.run(1)

+ class attribute comes back in finally | isolated | finally brings the old value back
@a lib.Box().get(1)
=== b
import lib
def test_b():
    old = lib.Box.on
    lib.Box.on = True
    try:
        assert lib.Box().get(1)
    finally:
        lib.Box.on = old

+ enum of the neighbor | isolated | only its own class
=== b
import enum
class Mode(enum.Enum):
    ON = 1
    OFF = 2
def test_b(): assert Mode(1) is Mode.ON

+ monkeypatch context in a fixture | isolated | the context brings the flag back
=== b
import pytest
import lib
@pytest.fixture
def on():
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(lib, "FLAG", True)
        yield
def test_b(on): assert lib.run(1)
'''

GIVERS = """
import functools
def share(): return ITEMS
class Plain:
    def __init__(self): self.items = ITEMS
class Prop:
    @property
    def items(self): return ITEMS
class Cached:
    @functools.cached_property
    def items(self): return ITEMS
class Holder:
    rows = ITEMS
BOX = Holder()
class New:
    def __new__(cls): return BOX
PAIR = (ITEMS, 1)
def gen(): yield ITEMS
class Ctx:
    def __enter__(self): return ITEMS
    def __exit__(self, *info): return None
"""
# Alone, these can make a method keep every test. Only the lines that need them get them.
KEEPERS = """\
from collections import defaultdict
from dataclasses import dataclass, field
@dataclass
class Row:
    items: list = field(default_factory=lambda: ITEMS)
@dataclass
class Two:
    items: list = field(default_factory=share)
GROUPS = defaultdict(lambda: ITEMS)
class Lazy:
    items = property(lambda self: ITEMS)
"""
TAKERS = """
import bisect, collections, contextlib, copy, functools, heapq, itertools, logging, operator
import re, types, weakref
from collections import defaultdict, namedtuple
from types import SimpleNamespace
from unittest import mock
import lib
Named = namedtuple("Named", "rows")
"""
HANDED = """
lib.Row().items.append(1)
lib.Two().items.append(1)
lib.Plain().items.append(1)
lib.Prop().items.append(1)
lib.Lazy().items.append(1)
lib.Cached().items.append(1)
lib.New().rows.append(1)
lib.GROUPS[0].append(1)
lib.PAIR[0].append(1)
next(lib.gen()).append(1)
lib.share().append(1)
mock.Mock(return_value=lib.ITEMS)().append(1)
mock.Mock(rows=lib.ITEMS).rows.append(1)
mock.Mock(side_effect=lambda: lib.ITEMS)().append(1)
mock.Mock(wraps=lib).share().append(1)
defaultdict(lambda: lib.ITEMS)[0].append(1)
dict(a=lib.ITEMS)["a"].append(1)
{"a": lib.ITEMS}["a"].append(1)
[lib.ITEMS][0].append(1)
(lambda: lib.ITEMS)().append(1)
functools.partial(lib.ITEMS.append, 1)()
functools.partial(list.append, lib.ITEMS)(1)
list.append(lib.ITEMS, 1)
operator.iadd(lib.ITEMS, [1])
operator.methodcaller("append", 1)(lib.ITEMS)
heapq.heappush(lib.ITEMS, 1)
bisect.insort(lib.ITEMS, 1)
copy.copy(lib.BOX).rows.append(1)
max([lib.ITEMS]).append(1)
sorted([lib.ITEMS])[0].append(1)
next(iter([lib.ITEMS])).append(1)
[x.append(1) for x in [lib.ITEMS]]
list(map(lambda x: x.append(1), [lib.ITEMS]))
getattr(lib, "ITEMS").append(1)
vars(lib)["ITEMS"].append(1)
operator.attrgetter("ITEMS")(lib).append(1)
collections.ChainMap({"a": lib.ITEMS})["a"].append(1)
collections.deque([lib.ITEMS])[0].append(1)
itertools.chain([lib.ITEMS]).__next__().append(1)
mock.patch("lib.ITEMS", [1]).__enter__()
mock.patch("lib.ITEMS", [1]).start()
functools.reduce(lambda a, b: a.append(b) or a, [1], lib.ITEMS)
setattr(lib, "ITEMS", [1])
Named(lib.ITEMS).rows.append(1)
Named(rows=lib.ITEMS)[0].append(1)
SimpleNamespace(rows=lib.ITEMS).rows.append(1)
weakref.proxy(lib.BOX).rows.append(1)
types.MethodType(lambda rows: rows.append(1), lib.ITEMS)()
contextlib.nullcontext(lib.ITEMS).enter_result.append(1)
lib.Ctx().__enter__().append(1)
lib.ITEMS.__iadd__([1])
lib.ITEMS.__setitem__(slice(0, 0), [1])
[1 for lib.ITEMS in [[1]]]
dict([("a", lib.ITEMS)])["a"].append(1)
list((lib.ITEMS,))[0].append(1)
tuple([lib.ITEMS])[0].append(1)
dict(zip("a", [lib.ITEMS]))["a"].append(1)
[x.append(1) for n, x in enumerate([lib.ITEMS])]
dict.fromkeys("a", lib.ITEMS)["a"].append(1)
{}.get("a", lib.ITEMS).append(1)
{}.setdefault("a", lib.ITEMS).append(1)
getattr(lib, "NO", lib.ITEMS).append(1)
next(iter([]), lib.ITEMS).append(1)
[None, lib.ITEMS].pop().append(1)
[None, *[lib.ITEMS]][1].append(1)
{**{"a": lib.ITEMS}}["a"].append(1)
({"a": lib.ITEMS} | {})["a"].append(1)
({"a": lib.ITEMS}).copy()["a"].append(1)
[row for row in reversed([lib.ITEMS])][0].append(1)
list({"a": lib.ITEMS}.values())[0].append(1)
{"a": lib.ITEMS}.popitem()[1].append(1)
(lib.OTHER and None or lib.ITEMS).append(1)
(lambda rows=lib.ITEMS: rows)().append(1)
(lambda *rows: rows)(lib.ITEMS)[0].append(1)
type("Mine", (), {"rows": lib.ITEMS}).rows.append(1)
operator.itemgetter(0)([lib.ITEMS]).append(1)
functools.reduce(lambda a, b: b, [[], lib.ITEMS]).append(1)
list(itertools.repeat(lib.ITEMS, 1))[0].append(1)
list(filter(lambda x: True, [lib.ITEMS]))[0].append(1)
copy.copy([lib.ITEMS])[0].append(1)
heapq.nlargest(1, [lib.ITEMS])[0].append(1)
re.sub("a", lambda found: lib.ITEMS.append(1) or "", "a")
sorted([2, 1], key=functools.cmp_to_key(lambda a, b: lib.ITEMS.append(a) or 0))
""".strip().splitlines()
HELD = """
functools.partial(lib.ITEMS.append, 1) >> PUT()
lib.ITEMS.append >> PUT(1)
lambda: lib.ITEMS.append(1) >> PUT()
operator.methodcaller("append", 1) >> PUT(lib.ITEMS)
SimpleNamespace(run=lib.ITEMS.append).run >> PUT(1)
staticmethod(lib.ITEMS.append) >> PUT(1)
functools.partial(lib.share) >> PUT().append(1)
defaultdict(lambda: lib.ITEMS) >> PUT[0].append(1)
mock.Mock(return_value=lib.ITEMS) >> PUT().append(1)
""".strip().splitlines()


def handed(name, before, line, truth="reach | the line changes the shared list"):
    more = KEEPERS * any(f"lib.{word}" in line for word in ("Row", "Two", "GROUPS", "Lazy"))
    return (
        f"\n+ {name} | {truth}\n@a lib.scan(1)\n"
        f"=== lib+{GIVERS}{more}=== b{TAKERS}{before}def test_b(): {line}\n"
    )


HARMLESS = "isolated | the same files with a harmless line, so the line makes the difference"
HANDS = handed("hands on nothing", "", "assert [1].append(1) is None", HARMLESS)
HANDS += "".join(handed(f"hands on {line}", "", line) for line in HANDED)
for row in HELD:
    held, _, call = row.partition(" >> ")
    HANDS += handed(f"holds {row}", f"PUT = {held}\n", call)
PROGRAMS = (
    POSITIVE
    + WRITES
    + CACHES
    + RESTORES
    + FIXTURES
    + FILES
    + OUTSIDE
    + CHAINS
    + LATER
    + LAST
    + FINAL
    + IMPLICIT
    + TEXTS
    + RELATIVES
    + CONTROL
    + HANDS
)

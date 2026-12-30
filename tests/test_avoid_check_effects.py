"""Programs in which a test looks unrelated to a change but reaches it through a forgotten effect.

Each program comes with a harmless twin. A line that starts with `+` belongs to the harmful program
only and one with `-` to the twin only. `<` and `>` mark lines of the base and the head revision.
The producer's avoidance record of the twin is presented with the harmful program, and
`scripts/avoid_check.py` has to refuse it. A program is text and never runs. The edit is the value
`CHANGE`, by default the one inside `touched`. The text after the title says what the twin lacks.
"""

import ast
import copy
import functools
import json
import re
from pathlib import Path

import pytest

TOUCHED = "def touched():\n    return CHANGE\n\n"
TEST = "import lib\n\ndef test_it():\n    lib.work()\n"
# Harmful programs that the checker still accepts, by reason. A title has to go once the checker
# refuses its program.
OPEN = {}
# Harmless twins that the checker refuses, by reason. That is safe, but it has to be visible.
REFUSED = {}

# Answers of the checker about the lists of a record. Each names the entry that is wrong.
LISTS = {
    "entered": r"(?:the test (?:enters|does not enter)|entered names the unknown) (.+)",
    "loaded": r"(?:initialized modules differ in|loaded names the unknown) (.+)",
    "exposed": r"(?:outside code (?:receives|does not receive)|exposed names the unknown) (.+::.+)",
}
COUNTS = {"rows": r"the test has (\d+) rows", "scripts": r"(\d+) scripts are enough"}
PAIRS = {
    "dependency": r"the test (?:needs the distribution|does not import) (.+)",
    "isolation": r"the (outside operation) .+ takes part",
}
RUNNER = "asyncio test runner"
STATEMENT = r"changed startup statement at (\S+) (\[.+\]) (?:is not listed|did not run)"


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def programs(known, skip=False, tables=()):
    """The programs as parameters. The known ones are strict expected failures or left out."""
    reasons = {title: why for why, titles in known.items() for title in titles.split("\n") if title}
    found = []
    for part in (p for t in tables or TABLES for p in re.split(r"^\* ", t, flags=re.M)[1:]):
        title, text = part.split("\n", 1)
        title = title.partition(" | ")[0]
        why = reasons.pop(title, None)
        if why is None or not skip:
            marks = [pytest.mark.xfail(strict=True, reason=why)] if why else []
            found.append(pytest.param(text, id=title.replace(" ", "-"), marks=marks))
    assert not reasons, f"unknown titles: {sorted(reasons)}"
    return found


def revisions(text, kind):
    """Both snapshots of the harmful program (+) or of its twin (-). `=== path` opens a file."""
    found = []
    for edit, other in (("1", ">"), ("2", "<")):
        drop = {other, "-" if kind == "+" else "+"}
        lines = [re.fullmatch(r"([-+<>]*)(.*)", line) for line in text.splitlines()]
        body = "\n".join(line[2] for line in lines if not drop & {*line[1]}) + "\n"
        body = body if body.startswith("=== ") else f"=== lib.py\n{body}"
        files = dict(part.split("\n", 1) for part in re.split(r"^=== ", body, flags=re.M)[1:])
        if not re.search(r"CHANGE|^[-+]*[<>]", text, re.M):
            files["lib.py"] = TOUCHED + files.get("lib.py", "")
        if "def test_it" not in body:
            files["test_lib.py"] = TEST
        found.append({path: part.replace("CHANGE", edit) for path, part in files.items()})
    return found


def target(files):
    """Identity of the test with the name test_it."""
    for path, text in files.items():
        for node in ast.parse(text).body:
            if getattr(node, "name", "") == "test_it":
                return f"{path}::test_it"
            if any(getattr(n, "name", "") == "test_it" for n in getattr(node, "body", ())):
                return f"{path}::{node.name}.test_it"


@functools.cache
def twin_record(text):
    """The producer's avoidance record of the harmless twin."""
    from scripts.operation_bypass import clear
    from scripts.operation_harness import worlds
    from scripts.operation_record import avoid, digest

    base, head = revisions(text, "-")
    test = target(head)
    verdict = clear(worlds(base, head), *test.split("::"))
    assert not verdict.failed, f"no record of the twin: {verdict.failed}"
    return json.dumps(avoid((digest(base), digest(head)), test, verdict))


def owner(text, place):
    """Names of the classes around a statement, or the name of the module body."""
    names, body = [], ast.parse(text).body
    while body:
        node = next((n for n in body if n.lineno < place[0] and place[2] <= n.end_lineno), None)
        body = node.body if isinstance(node, ast.ClassDef) else []
        names += [node.name] if body else []
    return ".".join(names) or "<module>"


def repaired(record, files, answer):
    """The record with the entry that the answer asks for, or None if the program is the reason."""
    side, text = re.fullmatch(r"\w+: (?:(base|head)(?:: |\.))?(.*)", answer, re.S).groups()
    if side is None:
        return paired(record, text)
    part = record[side]
    for key, pattern in LISTS.items():
        if match := re.fullmatch(pattern, text):
            part[key] = sorted({*part[key]} ^ {match[1]})
            return record
    for key, pattern in COUNTS.items():
        if match := re.fullmatch(pattern, text):
            part[key] = int(match[1])
            part["scripts"] = max(part["scripts"], part["rows"])
            return record
    if match := re.fullmatch(r"inert has the wrong symbol (.+)", text):
        part["inert"] = [entry for entry in part["inert"] if entry["symbol"] != match[1]]
        return record
    if match := re.fullmatch(STATEMENT, text):
        path, place = match[1], json.loads(match[2])
        entry = {"symbol": f"{path}::{owner(files[side == 'head'][path], place)}", "span": place}
        kept = [e for e in part["inert"] if e != entry]
        part["inert"] = kept if len(kept) < len(part["inert"]) else [*kept, entry]
        return record
    return None


def paired(record, text):
    """The record with other assumptions and the tier that follows from them."""
    pairs = {tuple(pair) for pair in record["assumptions"]}
    if match := re.fullmatch(r"the record leaves out the assumption (.+)", text):
        pairs.add(("plugin" if match[1] == RUNNER else match[1], RUNNER))
    else:
        asked = {(kind, m[1]) for kind, p in PAIRS.items() if (m := re.fullmatch(p, text))}
        if not asked:
            return None
        pairs ^= asked
    kinds = {kind for kind, _ in pairs}
    tiers = {"isolation": "isolated", "dependency": "dependency"}
    record["tier"] = next((tier for kind, tier in tiers.items() if kind in kinds), "closed")
    record["assumptions"] = [list(pair) for pair in sorted(pairs)]
    return record


def settle(files, record):
    """The answer of the checker, and the record, once its lists are the ones that it asks for."""
    from scripts.avoid_check import check

    for _ in range(200):
        answer = check(*files, record)
        fixed = repaired(copy.deepcopy(record), files, answer) if answer else None
        if fixed is None:
            return answer, record
        record = fixed
    raise AssertionError(f"the lists never settle: {answer}")


# Modules, packages and conftest files that run code when they are imported.

STARTUP = """
* startup call of a module | a module statement runs the changed function on import
def work():
    return 1

+touched()
-touched

* startup of a submodule | the test module imports a module for its effect only
def work():
    return 1
=== effects.py
import lib

+lib.touched()
-lib.touched
=== test_lib.py
import effects
import lib

def test_it():
    lib.work()

* import inside of the test | a late import initializes a module
def work():
    return 1
=== effects.py
import lib

+lib.touched()
-lib.touched
=== test_lib.py
import lib

def test_it():
    import effects
    lib.work()

* startup of a conftest | pytest imports the conftest file first
def work():
    return 1
=== conftest.py
import lib

+lib.touched()
-lib.touched

* startup of a test package | pytest imports the packages of a test file
def work():
    return 1
=== tests/__init__.py
import lib

+lib.touched()
-lib.touched
=== tests/test_lib.py
import lib

def test_it():
    lib.work()

* patch imports a module | the target of the patch is imported first
=== shop/__init__.py
def work():
    return 1
=== shop/prices.py
LIMIT = 1
TABLE = []
+TABLE.append(CHANGE)
=== other.py
VALUE = CHANGE
=== test_lib.py
from unittest import mock
import shop

def test_it():
    with mock.patch('shop.prices.LIMIT', 3):
        shop.work()

* optional import of a project module | importorskip imports the module
=== shop/__init__.py
def work():
    return 1
=== shop/extra.py
TABLE = []
+TABLE.append(CHANGE)
=== other.py
VALUE = CHANGE
=== test_lib.py
import pytest
import shop

extra = pytest.importorskip('shop.extra')

def test_it():
    shop.work()

* import order of two effects | the first module puts its name first
=== state.py
SEEN = []
=== one.py
import state
+state.SEEN.append('one')
=== two.py
import state
+state.SEEN.append('two')
=== lib.py
<import one
<import two
>import two
>import one

def work():
    return 1
=== test_lib.py
import lib
import state

def test_it():
    assert state.SEEN != ['a']

* environment read at startup | the module keeps the value of the machine
import os

MODE = os.environ.get('SHOP_MODE')

def work():
    if MODE:
+        return touched()
-        return None
    return 1

* fallback of an optional import | the library may be missing
try:
    import ujson
except ImportError:
    ujson = None

def work():
    if ujson is None:
+        return touched()
-        return None
    return 1

* handler of a failed import | the library may be missing
def work():
    try:
        import ujson
    except ImportError:
+        return touched()
-        return None
    return 1

* two definitions of a function | the machine decides which one exists
import sys

if sys.platform == 'win32':
    def load():
+        return CHANGE
-        return 1
else:
    def load():
        return 1

def other():
    return CHANGE

def work():
    return load()

* reloaded module | the module runs again under the patch
import settings

LIMIT = settings.load()

def work():
    return 1
=== settings.py
def load():
    return 1

def full():
    return CHANGE
=== test_lib.py
import importlib
import lib
import settings

def test_it(monkeypatch):
    monkeypatch.setattr(settings, 'load', settings.full)
+    importlib.reload(lib)
    lib.work()

* test module raises when it is collected | the test never starts, so no claim holds
def work():
    return 1
=== test_lib.py
import lib

+raise ValueError
-VALUE = 1

def test_it():
    lib.work()

* imported module raises when it is collected | the import in the test file fails
+raise ValueError
-VALUE = 1

def work():
    return 1

* conftest raises when it is collected | the runner stops before the test
def work():
    return 1
=== conftest.py
+raise ValueError
-VALUE = 1
"""

# Defaults, decorators, class bodies, metaclasses, descriptors and data classes.

DEFINITIONS = """
* default evaluated at definition | a default value is computed when the function is created
+def price(amount=touched()):
-def price(amount=3):
    return 1

def work():
    return price(5)

* changed default | the call without an argument gets the changed value
def price(size=CHANGE):
    return size

def work():
+    return price()
-    return price(3)

* changed default in a callback | the outside function calls without the argument
def price(value, size=CHANGE):
    return size

def work():
+    return list(map(price, [1]))
-    return price(1, 2)

* decorator that registers | the registry holds the changed function
RULES = []

def rule(fn):
+    RULES.append(fn)
    return fn

@rule
def first():
    return touched()

def work():
    return [fn() for fn in RULES]

* decorator that calls | the decorator runs the function at once
def now(fn):
+    fn()
    return fn

@now
def first():
    return touched()

def work():
    return 1

* decorated test | the wrapper runs the change before the test
import functools

def ready(fn):
    @functools.wraps(fn)
    def run():
+        touched()
        return fn()
    return run
=== test_lib.py
import lib

@lib.ready
def test_it():
    assert lib

* generator manager as a decorator | the manager runs around each call
import contextlib

@contextlib.contextmanager
def timer():
    touched()
    yield

+@timer()
def work():
    return 1

* class body runs a call | a class body runs with the module
class Shop:
+    size = touched()
-    size = touched

def work():
    return 1

* hook for new subclasses | creating a subclass runs a method of the base
class Base:
    def __init_subclass__(cls, **options):
+        touched()
-        cls.size = 1

class Child(Base):
    pass

def work():
    return 1

* name hook of a descriptor | creating the class tells the descriptor its name
class Field:
    def __set_name__(self, owner, name):
+        touched()
-        self.name = name

class Shop:
    size = Field()

def work():
    return 1

* descriptor get | reading an attribute runs the descriptor
class Field:
    def __get__(self, owner, cls):
+        return touched()
-        return 3

class Shop:
    size = Field()

def work():
    return Shop().size

* descriptor set | writing an attribute runs the descriptor
class Field:
    def __set__(self, owner, value):
+        touched()
-        pass

class Shop:
    size = Field()

def work():
    Shop().size = 3

* metaclass init | the metaclass runs when the class is made
class Kind(type):
    def __init__(cls, name, bases, names):
        super().__init__(name, bases, names)
        touched()

+class Card(metaclass=Kind):
-class Card:
    size = 1

def work():
    return Card.size

* metaclass call | the metaclass runs when an object is made
class Kind(type):
    def __call__(cls):
        return CHANGE

+class Card(metaclass=Kind):
-class Card:
    size = 1

def work():
    return Card()

* data class default | the object without an argument gets the changed value
from dataclasses import dataclass

@dataclass
class Box:
    width: int = 1
    height: int = CHANGE

def work():
+    return Box()
-    return 1

* data class equality | the generated method compares the fields
from dataclasses import dataclass

class Card:
    def __eq__(self, other):
+        return bool(touched())
-        return True

@dataclass
class Box:
    card: Card

def work():
    return Box(Card()) == Box(Card())

* copy of a data class | replace runs the check of the class again
import dataclasses

@dataclasses.dataclass
class Box:
    width: int = 1

    def __post_init__(self):
        if self.width > 1:
            self.width = CHANGE

def work():
    box = Box()
+    return dataclasses.replace(box, width=2)
-    return box.width

* named tuple default | the tuple without an argument gets the changed value
from typing import NamedTuple

class Box(NamedTuple):
    width: int = 1
    height: int = CHANGE

def work():
+    return Box()
-    return 1

* list of the members | the constructor reads each member
import enum

class Color(enum.Enum):
    RED = 1
    BLUE = CHANGE + 1

def work():
+    return list(Color)
-    return 1

* table of the members | the table of the class holds each member
import enum

class Color(enum.Enum):
    RED = 1
    BLUE = CHANGE + 1

def work():
+    return Color.__members__['BLUE'].value
-    return 1

* value of a member | the member holds the changed value
import enum

class Color(enum.Enum):
    RED = 1
    BLUE = CHANGE + 1

def work():
+    return Color.BLUE.value
-    return 1

* lookup by value | the lookup reads the table of the members
import enum

class Color(enum.Enum):
    RED = 1
    BLUE = CHANGE + 1

def work():
+    return Color(2)
-    return 1

* missing member hook | a failed lookup asks the class
import enum

class Color(enum.Enum):
    RED = 1

    @classmethod
    def _missing_(cls, value):
+        touched()
        return cls.RED

def work():
    return Color(5)
"""

# Fixtures that nobody names, their teardown and their order.

FIXTURES = """
* automatic fixture | an autouse fixture runs without being named
def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture(autouse=True)
def ready():
+    lib.touched()
-    lib.touched

def test_it():
    lib.work()

* automatic fixture of a conftest | an autouse fixture runs without being named
def work():
    return 1
=== conftest.py
import pytest
import lib

@pytest.fixture(autouse=True)
def ready():
+    lib.touched()
-    lib.touched

* automatic fixture of an outer folder | every conftest file above the test counts
def work():
    return 1
=== conftest.py
import pytest
import lib

@pytest.fixture(autouse=True)
def ready():
+    lib.touched()
-    lib.touched
=== tests/unit/test_lib.py
import lib

def test_it():
    lib.work()

* automatic fixture that was imported | a fixture belongs to every module that has its name
def work():
    return 1
=== helpers.py
import pytest
import lib

@pytest.fixture(autouse=True)
def ready():
+    lib.touched()
-    lib.touched
=== test_lib.py
import lib
from helpers import ready

def test_it():
    lib.work()

* automatic fixture of a base class | a test class inherits fixtures
def work():
    return 1
=== test_lib.py
import pytest
import lib

class Base:
    @pytest.fixture(autouse=True)
    def ready(self):
+        lib.touched()
-        lib.touched

class TestShop(Base):
    def test_it(self):
        lib.work()

* automatic fixture of a wider scope | a session fixture is set up for the first test
def work():
    return 1
=== conftest.py
import pytest
import lib

@pytest.fixture(scope='session', autouse=True)
def ready():
+    lib.touched()
-    lib.touched

* plugin module with fixtures | an automatic fixture of the plugin module runs the change
def work():
    return 1
=== helpers.py
import pytest
import lib

@pytest.fixture(autouse=True)
def ready():
    lib.touched()
=== conftest.py
+pytest_plugins = ['helpers']
-NAMES = ['helpers']

* fixture teardown | code after yield runs when the test is over
def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
def ready():
    yield 1
+    lib.touched()
-    lib.touched

def test_it(ready):
    lib.work()

* fixture with a context manager | leaving the block runs exit at teardown
class Shop:
    def __enter__(self):
        return self

    def __exit__(self, *args):
+        touched()
-        pass

def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
def shop():
    with lib.Shop() as shop:
        yield shop

def test_it(shop):
    lib.work()

* fixture requested late | getfixturevalue runs the fixture
def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
def shop():
+    return lib.touched()
-    return lib.touched

def test_it(request):
    request.getfixturevalue('shop')

* usefixtures mark | the mark requests a fixture
def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
def shop():
+    return lib.touched()
-    return lib.touched

@pytest.mark.usefixtures('shop')
def test_it():
    lib.work()

* nearer fixture | the fixture of the module hides the one of the conftest file
def work():
    return 1
=== conftest.py
import pytest

@pytest.fixture
def shop():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
+def shop():
-def other():
    return lib.touched()

def test_it(shop):
    lib.work()

* fixture of a class with the same name | the class has its own fixture
def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
def shop():
    return 1

class TestShop:
+    @pytest.fixture
+    def shop(self, shop):
+        lib.touched()
+        return shop

    def test_it(self, shop):
        lib.work()

* fixture that sets an attribute | the class fixture stores the changed function
def other():
    return 1

def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture(scope='class')
def shop(request):
+    request.cls.load = staticmethod(lib.touched)
-    request.cls.load = staticmethod(lib.other)

@pytest.mark.usefixtures('shop')
class TestShop:
    def test_it(self):
        self.load()

* failed assertion skips a line | teardown sees unfinished work
import os

STATE = []

def begin():
    STATE.append('open')
    assert os.getpid() > 1
    STATE.append('done')

def finish():
+    if 'done' not in STATE:
-    if 'open' not in STATE:
        touched()
=== test_lib.py
import pytest
import lib

@pytest.fixture
def job():
    lib.STATE.clear()
    yield
    lib.finish()

def test_it(job):
    lib.begin()

* exception of an outside call skips a line of a case | tearDown sees unfinished work
import outside

STATE = []

def begin():
    STATE.append('open')
    outside.ping()
    STATE.append('done')

def finish():
+    if 'done' not in STATE:
-    if 'open' not in STATE:
        touched()
=== test_lib.py
import unittest
import lib

class JobTest(unittest.TestCase):
    def setUp(self):
        lib.STATE.clear()

    def tearDown(self):
        lib.finish()

    def test_it(self):
        lib.begin()

* own teardown after a failed step | the cleanup sees what the failed test left
STATE = {'open': False}

def close():
    if STATE['open']:
        return CHANGE
    return 1
=== test_lib.py
import unittest
import outside
import lib

class ShopTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.close)

    def test_it(self):
-        outside.ping()
        lib.STATE['open'] = True
+        outside.ping()
        lib.STATE['open'] = False

* second fixture fails | the first fixture is torn down with unfinished state
STATE = {'open': False}

def close():
    if STATE['open']:
        return CHANGE
    return 1
=== test_lib.py
import outside
import pytest
import lib

@pytest.fixture
def shop():
    yield 1
    lib.close()

@pytest.fixture
def stock(shop):
-    outside.ping()
    lib.STATE['open'] = True
+    outside.ping()
    lib.STATE['open'] = False

def test_it(stock):
    assert lib

* async fixture | the fixture runs the change before the test
async def work():
    return 1
=== test_lib.py
import pytest
import pytest_asyncio
import lib

@pytest_asyncio.fixture
async def shop():
+    lib.touched()
    return 1

@pytest.mark.asyncio
async def test_it(shop):
    await lib.work()
"""

# Tables of rows, skip conditions, marks and hooks of the runner.

ROWS = """
* parameters of a fixture | the runner sets the fixture up for each parameter
def work(kind):
    if kind == 'big':
        return touched()
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.fixture(params=['small', 'big'])
-@pytest.fixture(params=['small', 'tiny'])
def kind(request):
    return request.param

def test_it(kind):
    lib.work(kind)

* parameters from a changed list | the rows come from the changed name
KINDS = [CHANGE]

def work(kind):
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.mark.parametrize('kind', lib.KINDS)
-@pytest.mark.parametrize('kind', [1])
def test_it(kind):
    lib.work(kind)

* table of the class | a mark on the class gives rows to its tests
def work(kind):
    if kind == 'big':
        return touched()
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.mark.parametrize('kind', ['small', 'big'])
-@pytest.mark.parametrize('kind', ['small', 'tiny'])
class TestShop:
    def test_it(self, kind):
        lib.work(kind)

* rows from a function | the rows are computed when the file is imported
def sizes():
+    return [0, CHANGE]
-    return [0, 1]

def work(size):
    return size
=== other.py
VALUE = CHANGE
=== test_lib.py
import pytest
import lib

@pytest.mark.parametrize('size', lib.sizes())
def test_it(size):
    lib.work(size)

* rows from a hook of the module | the hook makes the rows from the changed list
SIZES = [0, CHANGE]

def work(size):
    return size
=== test_lib.py
import lib

+def pytest_generate_tests(metafunc):
-def make_tests(metafunc):
    metafunc.parametrize('size', lib.SIZES)

+def test_it(size):
-def test_it(size=1):
    lib.work(size)

* function in a row | one row holds the changed function
def other():
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.mark.parametrize('job', [lib.other, lib.touched])
-@pytest.mark.parametrize('job', [lib.other, lib.other])
def test_it(job):
    job()

* name of a method in a row | one row names the changed method
class Shop:
    def open(self):
        return 1

    def close(self):
        return CHANGE
=== test_lib.py
import pytest
import lib

+@pytest.mark.parametrize('name', ['open', 'close'])
-@pytest.mark.parametrize('name', ['open', 'open'])
def test_it(name):
    getattr(lib.Shop(), name)()

* ids function of a table | the runner calls the function for each value
def label(value):
    return str(CHANGE)

def work(size):
    return size
=== test_lib.py
import pytest
import lib

+@pytest.mark.parametrize('size', [1, 2], ids=lib.label)
-@pytest.mark.parametrize('size', [1, 2])
def test_it(size):
    lib.work(size)

* ids function of a fixture | the runner calls the function for each value
def label(value):
    return str(CHANGE)

def work(size):
    return size
=== test_lib.py
import pytest
import lib

+@pytest.fixture(params=[1, 2], ids=lib.label)
-@pytest.fixture(params=[1, 2])
def size(request):
    return request.param

def test_it(size):
    lib.work(size)

* skip condition reads a changed name | the condition decides whether the test runs
CLOSED = CHANGE == 3

def work():
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.mark.skipif(lib.CLOSED, reason='closed')
-@pytest.mark.skipif(False, reason='closed')
def test_it():
    lib.work()

* skip condition as a text | the runner evaluates the text of the condition
def work():
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.mark.skipif('lib.touched() == 1', reason='a')
def test_it():
    lib.work()

* skip of a whole module | the module mark reads a changed name
CLOSED = CHANGE == 3

def work():
    return 1
=== test_lib.py
import pytest
import lib

+pytestmark = pytest.mark.skipif(lib.CLOSED, reason='closed')
-pytestmark = pytest.mark.skipif(False, reason='closed')

def test_it():
    lib.work()

* second definition of the test | the later function with the same name is the test
def work():
    return 1
=== test_lib.py
import lib

def test_it():
    lib.work()

def test_other():
    lib.work()

+def test_it():
-def test_late():
    lib.touched()

* hook of the runner | a hook of the conftest file runs before each test
import helper

def work():
    return 1
=== helper.py
def ready():
    return CHANGE
=== conftest.py
import helper

+def pytest_runtest_setup(item):
-def ready_setup(item):
    helper.ready()

* mark argument that a hook calls | a hook of the conftest file calls the marked function
def work():
    return 1
=== conftest.py
def pytest_runtest_setup(item):
    for mark in item.iter_markers('needs'):
        mark.args[0]()
=== test_lib.py
import pytest
import lib

+@pytest.mark.needs(lib.touched)
def test_it():
    lib.work()

* plugin object of a conftest | the registered object has a hook
def work():
    return 1
=== hooks.py
import lib

class Plugin:
    def pytest_runtest_setup(self, item):
        lib.touched()
=== conftest.py
import hooks

+def pytest_configure(config):
+    config.pluginmanager.register(hooks.Plugin())
"""

# Setup, cleanup and inheritance of test classes.

CASES = """
* setUpModule of unittest | the module hook runs before the class
def work():
    return 1
=== test_lib.py
import unittest
import lib

def setUpModule():
+    lib.touched()
-    lib.touched

class ShopTest(unittest.TestCase):
    def test_it(self):
        lib.work()

* setUpModule for a plain function | pytest runs the hook for every kind of test
def work():
    return 1
=== test_lib.py
import lib

+def setUpModule():
-def set_up_module():
    lib.touched()

def test_it():
    lib.work()

* tearDownModule for a plain function | pytest runs the hook for every kind of test
def work():
    return 1
=== test_lib.py
import lib

+def tearDownModule():
-def tear_down_module():
    lib.touched()

def test_it():
    lib.work()

* setup_module of the test package | pytest runs the hook of the package file
def work():
    return 1
=== tests/__init__.py
import lib

+def setup_module():
-def prepare():
    lib.touched()
=== tests/test_lib.py
import lib

def test_it():
    lib.work()

* module hook is a bound method | the hook is a value and not a definition
class Shop:
    def open(self):
        return CHANGE

def work():
    return 1
=== test_lib.py
import lib

+setup_module = lib.Shop().open
-prepare = lib.Shop

def test_it():
    lib.work()

* method teardown of pytest | teardown_method runs after each method
def work():
    return 1
=== test_lib.py
import lib

class TestShop:
    def teardown_method(self, method):
+        lib.touched()
-        lib.touched

    def test_it(self):
        lib.work()

* setup_method of a TestCase | pytest runs its own hooks for a TestCase too
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
+    def setup_method(self, method):
-    def prepare(self, method):
        lib.touched()

    def test_it(self):
        lib.work()

* setup_class of a TestCase | pytest runs its own hooks for a TestCase too
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
    @classmethod
+    def setup_class(cls):
-    def prepare(cls):
        lib.touched()

    def test_it(self):
        lib.work()

* inherited tearDown | a base class cleans up after every case
def work():
    return 1
=== cases.py
import unittest
import lib

class ShopCase(unittest.TestCase):
    def tearDown(self):
+        lib.touched()
-        lib.touched
=== test_lib.py
import cases
import lib

class ShopTest(cases.ShopCase):
    def test_it(self):
        lib.work()

* setUp that is not overridden | without the call of the base class nothing runs
def work():
    return 1
=== cases.py
import unittest
import lib

class ShopCase(unittest.TestCase):
    def setUp(self):
        lib.touched()
=== test_lib.py
import cases
import lib

class ShopTest(cases.ShopCase):
+    def prepare(self):
-    def setUp(self):
        lib.work()

    def test_it(self):
        lib.work()

* base case with a changed setUpClass | the class method of the base runs first
def work():
    return 1
=== cases.py
import unittest
import lib

class ShopCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
+        lib.touched()
=== test_lib.py
import cases
import lib

class ShopTest(cases.ShopCase):
    def test_it(self):
        lib.work()

* setUp calls an overridden method | the subclass decides what the base class runs
def work():
    return 1
=== cases.py
import unittest

class ShopCase(unittest.TestCase):
    def setUp(self):
        self.prepare()

    def prepare(self):
        pass
=== test_lib.py
import cases
import lib

class ShopTest(cases.ShopCase):
    def prepare(self):
+        lib.touched()
-        lib.touched

    def test_it(self):
        lib.work()

* cleanup of a case | a registered function runs after the test
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
    def test_it(self):
+        self.addCleanup(lib.touched)
-        self.addCleanup(lib.work)
        lib.work()

* class cleanup of a case | the cleanup of the class runs after the last test
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
+        cls.addClassCleanup(lib.touched)
-        cls.size = 1

    def test_it(self):
        lib.work()

* inherited test in a second class | the subclass runs the same test with its own helper
def work():
    return 1
=== test_lib.py
import lib

class TestShop:
    def make(self):
        return 1

    def test_it(self):
        self.make()

class TestCorner(TestShop):
    def make(self):
+        return lib.touched()
-        return lib.touched

* order of the base classes | the first base class gives the method
class Quick:
    def load(self):
        return 1

class Slow:
    def load(self):
        return CHANGE
=== test_lib.py
import lib

-class TestShop(lib.Quick, lib.Slow):
+class TestShop(lib.Slow, lib.Quick):
    def test_it(self):
        self.load()

* overridden run of a case | the runner calls run for each test
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
+    def run(self, result=None):
-    def other(self, result=None):
        lib.touched()
        return super().run(result)

    def test_it(self):
        lib.work()

* async setup of a case | the case awaits the setup before the test
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
+        lib.touched()
-        lib.work()

    async def test_it(self):
        lib.work()

* async cleanup of a case | the cleanup runs after the test
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.IsolatedAsyncioTestCase):
+    async def close(self):
+        lib.touched()
+
    async def test_it(self):
+        self.addAsyncCleanup(self.close)
        lib.work()

* called with raises | the helper calls the function that it gets
def check(value):
    raise ValueError(value)

def other(value):
    raise ValueError(CHANGE)
=== test_lib.py
import pytest
import lib

def test_it():
+    pytest.raises(ValueError, lib.other, 1)
-    pytest.raises(ValueError, lib.check, 1)

* expected error does not come | the line after the call runs when nothing is raised
def check(value):
    if value > 1:
        raise ValueError(value)
=== test_lib.py
import pytest
import lib

def test_it():
    with pytest.raises(ValueError):
+        lib.check(1)
-        lib.check(2)
        lib.touched()
        raise ValueError

* equality of a case | assertEqual runs the comparison method
class Card:
    size = 1

    def __eq__(self, other):
        return CHANGE > 0
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
    def test_it(self):
+        self.assertEqual(lib.Card(), 1)
-        self.assertEqual(lib.Card().size, 1)

* same members of a case | assertCountEqual hashes and compares
class Card:
    size = 1

    def __hash__(self):
        return CHANGE
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
    def test_it(self):
        card = lib.Card()
+        self.assertCountEqual([card], [card])
-        self.assertCountEqual([card.size], [card.size])

* assertEqual dispatches on the type | two lists are compared by assertListEqual
def work():
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
+    def assertListEqual(self, first, second, msg=None):
+        lib.touched()
+
    def test_it(self):
        self.assertEqual([lib.work()], [1])

* type equality function | assertEqual calls the registered function
class Card:
    size = 1

def same(first, second, msg=None):
    return CHANGE
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
    def test_it(self):
+        self.addTypeEqualityFunc(lib.Card, lib.same)
        card = lib.Card()
        self.assertEqual(card, card)
"""

# State that an earlier test or an earlier row of the file leaves behind.

NEIGHBOURS = """
* earlier test edits a shared list | the other test of the file may run first
MODE = ['plain']

def changed():
    return CHANGE

def work():
    if MODE[0] == 'loud':
        return changed()
    return 1
=== test_lib.py
import lib

def test_first():
+    lib.MODE[0] = 'loud'
-    lib.MODE[0]

def test_it():
    assert lib.work() == 1

* earlier test changes a cached object | a call with the same argument was stored by the other test
import functools

class Box:
    def __init__(self):
        self.items = []

@functools.lru_cache(maxsize=None)
def box(name):
    return Box()

def changed():
    return CHANGE

def work():
    if box('a').items:
        return changed()
    return 1
=== test_lib.py
import lib

def test_first():
+    lib.box('a').items.append(1)
-    lib.box('a')

def test_it():
    assert lib.work() == 1

* earlier method of the class leaves state | methods of one class run in order
def changed():
    return CHANGE

def work(flag):
    if flag:
        return changed()
    return 1
=== test_lib.py
import lib

class TestDesk:
    seen = []

    def test_first(self):
+        self.seen.append(1)
-        list(self.seen)

    def test_it(self):
        assert lib.work(self.seen) == 1

* earlier row leaves state in a fixture | the rows share the value of the module fixture
def work(items, size):
    items.append(size)
    if len(items) > 1:
        return CHANGE
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.fixture(scope='module')
-@pytest.fixture
def items():
    return []

@pytest.mark.parametrize('size', [1, 2])
def test_it(items, size):
    lib.work(items, size)

* earlier test fails half way | the assertion may fail before the value is put back
import os

DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import os
import lib

def test_before():
-    assert os.getpid()
    lib.DEBUG = True
+    assert os.getpid()
    lib.DEBUG = False

def test_it():
    lib.work()

* earlier test calls outside code half way | the outside call may raise before the value is put back
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import outside
import lib

def test_before():
-    outside.ping()
    lib.DEBUG = True
+    outside.ping()
    lib.DEBUG = False

def test_it():
    lib.work()

* earlier fixture fails before the yield | a fixture that fails has no teardown
import outside

DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import outside
import pytest
import lib

@pytest.fixture
def debug():
-    outside.ping()
    lib.DEBUG = True
+    outside.ping()
    yield
    lib.DEBUG = False

def test_before(debug):
    assert lib.DEBUG

def test_it():
    lib.work()

* earlier setUp fails half way | tearDown does not run after a failed setUp
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import unittest
import outside
import lib

class FirstTest(unittest.TestCase):
    def setUp(self):
-        outside.ping()
        lib.DEBUG = True
+        outside.ping()

    def tearDown(self):
        lib.DEBUG = False

    def test_before(self):
        assert lib.DEBUG

class ShopTest(unittest.TestCase):
    def test_it(self):
        lib.work()

* earlier test is skipped half way | skip leaves the test before the value is put back
import sys

DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import sys
import pytest
import lib

def test_before():
-    if sys.platform == 'win32':
-        pytest.skip('a')
    lib.DEBUG = True
+    if sys.platform == 'win32':
+        pytest.skip('a')
    lib.DEBUG = False

def test_it():
    lib.work()

* skip in an earlier fixture | a skipped fixture has no teardown
import sys

DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import sys
import pytest
import lib

@pytest.fixture
def debug():
-    if sys.platform == 'win32':
-        pytest.skip('a')
    lib.DEBUG = True
+    if sys.platform == 'win32':
+        pytest.skip('a')
    yield
    lib.DEBUG = False

def test_before(debug):
    assert lib.DEBUG

def test_it():
    lib.work()

* earlier test expects an error | the manager does not put the value back after an error
import contextlib

DEBUG = False

@contextlib.contextmanager
def debug():
    global DEBUG
    DEBUG = True
+    yield
+    DEBUG = False
-    try:
-        yield
-    finally:
-        DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import pytest
import lib

def test_before():
    with pytest.raises(ValueError):
        with lib.debug():
            raise ValueError

def test_it():
    lib.work()

* earlier test imports a module | the startup of the module registers a rule
RULES = []

def work():
    if RULES:
        return CHANGE
    return 1
=== extra.py
import lib

+lib.RULES.append(1)
-lib.RULES.count(1)
=== test_lib.py
import lib

def test_before():
    import extra
    assert extra

def test_it():
    lib.work()

* earlier test replaces a function | the function is not put back
def load():
    return 0

def full():
    return 1

def work():
    if load():
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_before():
+    lib.load = lib.full
-    assert lib.full

def test_it():
    lib.work()

* value of a module fixture | an earlier test changed the shared value
def work(items):
    if items:
        return CHANGE
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.fixture(scope='module')
-@pytest.fixture
def items():
    return []

def test_before(items):
    items.append(1)

def test_it(items):
    lib.work(items)

* value of setUpClass | an earlier method changed the shared list
def work(items):
    if items:
        return CHANGE
    return 1
=== test_lib.py
import unittest
import lib

class ShopTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = []

    def test_before(self):
+        self.items.append(1)
-        self.items = [1]

    def test_it(self):
        lib.work(self.items)

* module fixture of another test | the fixture stays active until the last test of the file
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import pytest
import lib

+@pytest.fixture(scope='module')
-@pytest.fixture
def debug():
    lib.DEBUG = True
    yield
    lib.DEBUG = False

def test_before(debug):
    assert lib.DEBUG

def test_it():
    lib.work()

* class fixture of another test | the fixture stays active until the last test of the class
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import pytest
import lib

class TestShop:
+    @pytest.fixture(scope='class')
-    @pytest.fixture
    def debug(self):
        lib.DEBUG = True
        yield
        lib.DEBUG = False

    def test_before(self, debug):
        assert lib.DEBUG

    def test_it(self):
        lib.work()

* shared default argument | an earlier test filled the default list
def add(item, items=[]):
+    items.append(item)
-    items = [*items, item]
    if len(items) > 1:
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_before():
    lib.add(1)

def test_it():
    lib.add(2)

* counter of the module | an earlier test took the first number
import itertools

NUMBERS = itertools.count()

def number():
    if next(NUMBERS):
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_before():
+    lib.number()
-    assert lib

def test_it():
    lib.number()

* object created once | an earlier test changed the only object
class Shop:
    only = None

    def __init__(self):
        self.orders = 0

    @classmethod
    def get(cls):
        if cls.only is None:
            cls.only = Shop()
        return cls.only

def work(shop):
    if shop.orders:
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_before():
+    lib.Shop.get().orders = 1
-    lib.Shop().orders = 1

def test_it():
    lib.work(lib.Shop.get())

* list returned by a function | an earlier test changed the returned table
DEFAULTS = {}

def defaults():
    return DEFAULTS

def work():
    if defaults():
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_before():
+    lib.defaults()['a'] = 1
-    dict(lib.defaults())['a'] = 1

def test_it():
    lib.work()

* cached property of a shared object | an earlier test filled the cache
import functools

class Shop:
    size = 0

    @functools.cached_property
    def total(self):
        return self.size

SHOP = Shop()

def work():
    if SHOP.total:
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_before(monkeypatch):
    monkeypatch.setattr(lib.SHOP, 'size', 1)
+    assert lib.SHOP.total
-    assert lib.SHOP.size

def test_it():
    lib.work()

* cached function under a patch | the cache keeps the answer that was made during the patch
import functools

def load():
    return 0

def full():
    return 1

@functools.lru_cache
def total():
    return load()

def work():
    if total():
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_before(monkeypatch):
    monkeypatch.setattr(lib, 'load', lib.full)
+    assert lib.total()
-    assert lib.load()

def test_it():
    lib.work()

* patch that is never stopped | an earlier test left the patch in place
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
from unittest import mock
import lib

def test_before():
+    mock.patch('lib.DEBUG', True).start()
-    mock.patch('lib.DEBUG', True)

def test_it():
    lib.work()

* own monkeypatch object | nobody undoes a patch object that the test made itself
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import pytest
import lib

def test_before():
    patch = pytest.MonkeyPatch()
+    patch.setattr(lib, 'DEBUG', True)

def test_it():
    lib.work()

* inherited test leaves state | the class also runs the tests of its base class
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== cases.py
import lib

class Shared:
    def test_before(self):
+        lib.DEBUG = True
-        assert not lib.DEBUG
=== test_lib.py
import cases
import lib

class TestShop(cases.Shared):
    def test_it(self):
        lib.work()

* imported test leaves state | the file also runs a test function that it imports
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== cases.py
import lib

def test_before():
+    lib.DEBUG = True
-    assert not lib.DEBUG
=== test_lib.py
import lib
from cases import test_before

def test_it():
    lib.work()

* session fixture of another test | the fixture stays active until the session ends
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== conftest.py
import pytest
import lib

+@pytest.fixture(scope='session')
-@pytest.fixture
def debug():
    lib.DEBUG = True
    yield
    lib.DEBUG = False
=== test_lib.py
import lib

def test_before(debug):
    assert lib.DEBUG

def test_it():
    lib.work()

* earlier test hands over a callback | outside code calls the function that sets the value
import outside

DEBUG = False

def enable():
    global DEBUG
    DEBUG = True

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import outside
import lib

def test_before():
+    outside.run(lib.enable)
-    outside.run()

def test_it():
    lib.work()

* patch of setUpClass | the class never stops the patch
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import unittest
from unittest import mock
import lib

class FirstTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.patcher = mock.patch('lib.DEBUG', True)
+        cls.patcher.start()

    def test_before(self):
        assert lib

class ShopTest(unittest.TestCase):
    def test_it(self):
        lib.work()

* handler added by an earlier test | the logger keeps the handler
import logging

LOG = logging.getLogger('shop')

class Out(logging.Handler):
    def emit(self, record):
        return CHANGE

def work():
    LOG.warning('a')
=== test_lib.py
import lib

def test_before():
+    lib.LOG.addHandler(lib.Out())
-    assert lib.LOG

def test_it():
    lib.work()

* earlier test sets a signal handler | the process keeps the handler
import signal
import time

def ring(number, frame):
    return CHANGE

def work():
    time.sleep(2)
=== test_lib.py
import signal
import lib

def test_before():
+    signal.signal(signal.SIGALRM, lib.ring)
    signal.alarm(1)

def test_it():
    lib.work()

* earlier test registers a codec | the text method asks each registered function
import codecs

def find(name):
    return CHANGE

def work():
    try:
        return 'a'.encode('shop')
    except LookupError:
        return None
=== test_lib.py
import codecs
import lib

def test_before():
+    codecs.register(lib.find)
-    assert lib.find

def test_it():
    lib.work()

* earlier test replaces the output | with capture off, print writes to the object of the project
class Out:
    def write(self, text):
        return CHANGE

    def flush(self):
        return None

def work():
    print('a')
=== test_lib.py
import sys
import lib

def test_before():
+    sys.stdout = lib.Out()
-    assert lib.Out()

def test_it():
    lib.work()

* earlier test starts a thread | the thread runs during a later test
import threading
import time

READY = []

def poll():
    while not READY:
        time.sleep(1)
    return CHANGE

def work():
    READY.append(1)
    time.sleep(2)
=== test_lib.py
import threading
import lib

def test_before():
+    threading.Thread(target=lib.poll, daemon=True).start()
-    assert lib.poll

def test_it():
    lib.work()

* handler added by an imported module | an earlier test imports the module that adds the handler
import logging

LOG = logging.getLogger('shop')

class Out(logging.Handler):
    def emit(self, record):
        return CHANGE

def work():
    LOG.warning('a')
=== extra.py
import lib

+lib.LOG.addHandler(lib.Out())
-lib.LOG.setLevel(10)
=== test_lib.py
import lib

def test_before():
    import extra
    assert extra

def test_it():
    lib.work()

* neighbour fills the list that a thread reads | the earlier test runs first
import threading

HOOKS = []

def step():
    return CHANGE

def later():
    for hook in HOOKS:
        hook()

def work():
    thread = threading.Thread(target=later)
    thread.start()
    thread.join()
=== test_lib.py
import lib

def test_before():
+    lib.HOOKS.append(lib.step)
-    assert lib.step

def test_it():
    lib.work()

* neighbour replaces an imported module | a late import finds the object
def work():
    import requests
    return requests.get('https://example.org')

class Fake:
    def get(self, url):
        return CHANGE
=== test_lib.py
import sys
import lib

def test_before():
+    sys.modules['requests'] = lib.Fake()
-    assert lib.Fake()

def test_it():
    lib.work()

* earlier test sets an attribute of a function | the earlier test leaves it
def work():
    if work.debug:
        return CHANGE
    return 1

work.debug = 0
=== test_lib.py
import lib

def test_before():
+    lib.work.debug = 1
-    assert lib.work

def test_it():
    lib.work()

* neighbour calls the changed function | the earlier test stores the answer
DEBUG = 0

def work():
    if DEBUG:
        return touched()
    return 1
=== test_lib.py
import lib

def test_before():
+    lib.DEBUG = lib.touched()
-    assert lib.touched() > 0

def test_it():
    lib.work()

* neighbour uses monkeypatch | the change is not undone
DEBUG = 0

def work():
    if DEBUG:
        return touched()
    return 1
=== test_lib.py
import lib

def test_before(monkeypatch):
+    lib.DEBUG = 1
-    monkeypatch.setattr(lib, 'DEBUG', 1)
    lib.work()

def test_it():
    lib.work()

* neighbour uses a patch as a manager | the change is not undone
from unittest import mock

DEBUG = 0

def work():
    if DEBUG:
        return touched()
    return 1
=== test_lib.py
from unittest import mock
import lib

def test_before():
-    with mock.patch.object(lib, 'DEBUG', 1):
-        lib.work()
+    lib.DEBUG = 1

def test_it():
    lib.work()

* neighbour resets in finally | the reset is missing
DEBUG = 0

def work():
    if DEBUG:
        return touched()
    return 1
=== test_lib.py
import lib

def test_before():
    lib.DEBUG = 1
-    try:
-        lib.work()
-    finally:
-        lib.DEBUG = 0
+    lib.work()

def test_it():
    lib.work()

* neighbour has a fixture that resets | the fixture does not reset
DEBUG = 0

def work():
    if DEBUG:
        return touched()
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
def debug():
    lib.DEBUG = 1
    yield
-    lib.DEBUG = 0

def test_before(debug):
    lib.work()

def test_it():
    lib.work()
"""

# Patches that end too early, miss the name or call the real function.

PATCHES = """
* patch ends before the fixture teardown | monkeypatch is undone before the older fixture ends
def work():
    return 1
=== test_lib.py
import pytest
import lib

def fake():
    return 0

@pytest.fixture
def service():
    yield 1
    lib.touched()

+def test_it(service, monkeypatch):
-def test_it(monkeypatch, service):
    monkeypatch.setattr(lib, 'touched', fake)
    lib.touched()

* patch of the wrong name | the user of the function imported its own name
=== shop.py
from lib import touched

def work():
    return touched()
=== lib.py
def touched():
    return CHANGE
=== test_lib.py
from unittest import mock
import shop

def test_it():
+    with mock.patch('lib.touched'):
-    with mock.patch('shop.touched'):
        shop.work()

* patch of a base method | the subclass has its own method
class Shop:
    def price(self):
        return 1

class Online(Shop):
    def price(self):
        return CHANGE
=== test_lib.py
from unittest import mock
import lib

def test_it():
+    with mock.patch.object(lib.Shop, 'price', return_value=3):
-    with mock.patch.object(lib.Online, 'price', return_value=3):
        lib.Online().price()

* property mock on the base class | the subclass has its own property
class Shop:
    @property
    def total(self):
        return 1

class Online(Shop):
    @property
    def total(self):
        return CHANGE
=== test_lib.py
from unittest import mock
import lib

def test_it():
+    with mock.patch.object(lib.Shop, 'total', new_callable=mock.PropertyMock):
-    with mock.patch.object(lib.Online, 'total', new_callable=mock.PropertyMock):
        lib.Online().total

* patch as a class decorator | only the test methods are covered, not setUp
def work():
    return 1
=== test_lib.py
import unittest
from unittest import mock
import lib

@mock.patch('lib.touched')
class ShopTest(unittest.TestCase):
    def setUp(self):
+        lib.touched()
-        lib.work()

    def test_it(self, fake):
        lib.touched()

* cleanup after the patch | cleanups run in reverse, so the first one sees the real function
def work():
    return 1
=== test_lib.py
import unittest
from unittest import mock
import lib

class ShopTest(unittest.TestCase):
    def setUp(self):
+        self.addCleanup(self.close)
        patcher = mock.patch('lib.touched')
        patcher.start()
        self.addCleanup(patcher.stop)
-        self.addCleanup(self.close)

    def close(self):
        lib.touched()

    def test_it(self):
        lib.touched()

* monkeypatch context ends | the patch lives only inside the block
def work():
    return 1
=== test_lib.py
import lib

def fake():
    return 0

def test_it(monkeypatch):
    with monkeypatch.context() as patch:
        patch.setattr(lib, 'touched', fake)
-        lib.touched()
+    lib.touched()

* monkeypatch is undone early | undo restores the real function
def work():
    return 1
=== test_lib.py
import lib

def fake():
    return 0

def test_it(monkeypatch):
    monkeypatch.setattr(lib, 'touched', fake)
+    monkeypatch.undo()
    lib.touched()

* patched function is restored first | the fixture ends after the patch was undone
def finish():
    touched()

def work():
    return 1
=== test_lib.py
import pytest
import lib

@pytest.fixture
def shop():
    yield 1
    lib.finish()

+def test_it(shop, monkeypatch):
-def test_it(monkeypatch, shop):
    monkeypatch.setattr(lib, 'finish', lambda: None)

* switch set by monkeypatch | the test turns the changed branch on
DEBUG = False

def work():
    if DEBUG:
        return CHANGE
    return 1
=== test_lib.py
import lib

def test_it(monkeypatch):
+    monkeypatch.setattr(lib, 'DEBUG', True)
-    monkeypatch.setattr(lib, 'DEBUG', None)
    lib.work()

* monkeypatch by a dotted name | the name leads to the module
def load():
    return 1

def quiet():
    return 2

def work():
    return load()
=== test_lib.py
import lib

def test_it(monkeypatch):
+    monkeypatch.setattr('lib.load', lib.touched)
-    monkeypatch.setattr('lib.load', lib.quiet)
    lib.work()

* patch with a project function | the patched name runs the changed function
def load():
    return 1

def work():
    return load()
=== test_lib.py
from unittest import mock
import lib

def test_it():
+    with mock.patch('lib.load', lib.touched):
-    with mock.patch('lib.load'):
        lib.work()

* patch of a dictionary | the table holds the changed function
from unittest import mock

RULES = {'a': int}

def work():
+    with mock.patch.dict(RULES, {'a': touched}):
-    with mock.patch.dict(RULES, {'a': str}):
        return RULES['a']()

* answer to a question | input is replaced by a function
NAME = 'a'

def answer(prompt):
    return CHANGE

def work():
    return input('name')
=== test_lib.py
import lib

def test_it(monkeypatch):
+    monkeypatch.setattr('builtins.input', lib.answer)
-    monkeypatch.setattr(lib, 'NAME', 'b')
    lib.work()

* stream replaced by monkeypatch | print writes to the replaced stream
NAME = 'a'

class Out:
    def write(self, text):
        return CHANGE

    def flush(self):
        return None

def work():
    print('a')
=== test_lib.py
import sys
import lib

def test_it(monkeypatch):
+    monkeypatch.setattr(sys, 'stdout', lib.Out())
-    monkeypatch.setattr(lib, 'NAME', 'b')
    lib.work()

* spy of a mocking plugin | a spy calls the real function
def work():
    return 1
=== test_lib.py
import lib

def test_it(mocker):
+    mocker.spy(lib, 'touched')
-    mocker.patch('lib.touched')
    lib.touched()

* patch of a mocking plugin | the plugin replaces another name
def work():
    return 1
=== test_lib.py
import lib

def test_it(mocker):
+    mocker.patch('lib.work')
-    mocker.patch('lib.touched')
    lib.touched()

* mock that wraps | the mock passes the call on
from unittest import mock

def work():
+    return mock.Mock(wraps=touched)()
-    return mock.Mock(name='touched')()

* side effect of a mock | the mock calls the function
from unittest import mock

def work():
+    return mock.Mock(side_effect=touched)()
-    return mock.Mock(return_value=1)()

* mock that calls the original | the side effect is the function that was patched
def work():
    return 1
=== test_lib.py
from unittest import mock
import lib

def test_it():
+    with mock.patch('lib.touched', side_effect=lib.touched):
-    with mock.patch('lib.touched', return_value=1):
        lib.touched()

* patched class with an old object | the object was made before the patch
class Shop:
    def total(self):
        return CHANGE

SHOP = Shop()
=== test_lib.py
from unittest import mock
import lib

def test_it():
    with mock.patch('lib.Shop'):
+        lib.SHOP.total()
-        lib.Shop().total()

* fixture returns out of the patch | the patch ends when the fixture returns
def work():
    return 1
=== test_lib.py
from unittest import mock
import pytest
import lib

@pytest.fixture
def fake():
    with mock.patch('lib.touched') as patched:
+        return patched
-        yield patched

def test_it(fake):
    lib.touched()

* patch of a name that the test imported | the test keeps the real function
def work():
    return 1
=== test_lib.py
from unittest import mock
import lib
from lib import touched

def test_it():
    with mock.patch('lib.touched'):
+        touched()
-        lib.touched()

* table of functions behind a patch | the table keeps the real function
def load():
    return CHANGE

JOBS = {'load': load}

def work():
+    return JOBS['load']()
-    return load()
=== test_lib.py
from unittest import mock
import lib

def test_it():
    with mock.patch('lib.load'):
        lib.work()

* default argument behind a patch | the default keeps the real function
def load():
    return CHANGE

+def work(job=load):
+    return job()
-def work():
-    return load()
=== test_lib.py
from unittest import mock
import lib

def test_it():
    with mock.patch('lib.load'):
        lib.work()

* mock compares its arguments | the assertion compares with the method of the object
from unittest import mock

class Card:
    size = 1

    def __eq__(self, other):
        return CHANGE > 0

def work():
    fake = mock.Mock()
+    fake(Card())
+    fake.assert_called_with(1)
-    fake(Card().size)
-    fake.assert_called_with(1)

* spec of an object | the mock looks at the attributes of the object
from unittest import mock

class Card:
    size = 1

    def __dir__(self):
        return ['size'] * CHANGE

def work():
+    return mock.Mock(spec=Card())
-    return mock.Mock(spec=['size'])

* autospec of an object | the function reads each attribute of the object
from unittest import mock

class Card:
    size = 1

    @property
    def total(self):
        return CHANGE

def work():
+    return mock.create_autospec(Card())
-    return mock.Mock()
"""

# Project code that outside code receives now and calls later.

CALLBACKS = """
* view of a web application | the client can call every registered view
import flask

app = flask.Flask('shop')

+@app.route('/orders')
def orders():
    return CHANGE

def start():
    return app
=== test_lib.py
import lib

def test_it():
    assert lib.start().test_client().get('/orders').status_code == 200

* command of a group | the runner can start every command of the group
import click

@click.group()
def cli():
    pass

+@cli.command()
def show():
    return CHANGE
=== test_lib.py
from click.testing import CliRunner
import lib

def test_it():
    assert CliRunner().invoke(lib.cli, ['show']).exit_code == 0

* function of a database | the statement calls the stored function
import sqlite3

def price(value):
    return CHANGE

def work():
    link = sqlite3.connect(':memory:')
+    link.create_function('price', 1, price)
    return link.execute('select 1').fetchall()

* object given to a template | the template reads the attributes
import jinja2

class Card:
    size = 1

    @property
    def total(self):
        return CHANGE

def work():
+    return jinja2.Template('{{ card.total }}').render(card=Card())
-    return jinja2.Template('{{ card.total }}').render(card=Card().size)

* converter of a field | the generated constructor calls the converter
import attr

def convert(value):
    return CHANGE

def other(value):
    return value

@attr.s
class Order:
+    price = attr.ib(converter=convert)
-    price = attr.ib(converter=other)

def work():
    return Order(1)

* model class of an outside library | the constructor calls the check of the class
import pydantic

class Order(pydantic.BaseModel):
    price: int = 1
+
+    @pydantic.field_validator('price')
+    def check(cls, value):
+        return touched()

def work():
    return Order(price=1)

* outside base class | the library calls the overridden method
import outside

class Shop(outside.Handler):
    def handle(self):
+        touched()
-        pass

def work():
    Shop()

* visitor of a tree | visit finds the method by its prefix
import ast

class Finder(ast.NodeVisitor):
    def visit_Name(self, node):
        return CHANGE

def work():
+    return Finder().visit(ast.parse('a'))
-    return ast.parse('a')

* own error method of a parser | the inherited method calls error
import argparse

class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(CHANGE)

def work():
+    try:
+        Parser().parse_args(['--bad'])
+    except ValueError:
+        return 2
    return 1

* get of a mapping class | the inherited method reads the item
import collections.abc

class Rules(collections.abc.Mapping):
    def __getitem__(self, name):
        return CHANGE

    def __iter__(self):
        return iter(['a'])

    def __len__(self):
        return 1

def work():
+    return Rules().get('a')
-    return 1

* index of a sequence class | the inherited method reads the items
import collections.abc

class Deck(collections.abc.Sequence):
    def __getitem__(self, at):
        return [CHANGE][at]

    def __len__(self):
        return 1

def work():
+    return 3 in Deck()
-    return 1

* user dictionary from a dictionary | the inherited constructor calls the overridden method
import collections

class Rules(collections.UserDict):
    def __setitem__(self, name, value):
        self.data[name] = CHANGE

def work():
+    return Rules({'a': 1})
-    return Rules

* ordered dictionary class | the constructor calls the overridden method
import collections

class Rules(collections.OrderedDict):
    def __setitem__(self, name, value):
        super().__setitem__(name, CHANGE)

def work():
+    return Rules(a=1)
-    return 1

* dictionary class in a json text | dumps reads the items
import json

class Rules(dict):
    def items(self):
        return [('a', CHANGE)]

def work():
+    return json.dumps(Rules(a=1))
-    return json.dumps({'a': 1})

* generator for a library | the library asks for the next value
import statistics

def prices():
    yield 1
    yield CHANGE

def work():
+    return statistics.mean(prices())
-    return statistics.mean([1])

* outside decorator | the library keeps the decorated function
import outside

+@outside.command
def loud():
    return touched()

def work():
    return 1

* outside code keeps a function | a library calls it later
import outside

def later():
+    touched()
-    pass

def work():
    outside.on_exit(later)

* callback hands an object to outside code | outside code calls its methods by name
import outside

class Visitor:
    def visit_node(self, node):
+        touched()
-        pass

def later():
    outside.walk(Visitor())

def work():
    outside.start(later)

* callback returns an object to outside code | outside code calls the methods of the result
import outside

class Worker:
    def run(self):
+        touched()
-        pass

def make():
    return Worker()

def work():
    outside.start(make)

* callback returns a function to outside code | outside code calls the result
import outside

def step():
+    touched()
-    pass

def make():
    return step

def work():
    outside.start(make)

* callback state changes later | outside code calls the function during a later call
import time
import outside

HOOKS = []

def step():
+    touched()
-    pass

def later():
    for hook in HOOKS:
        hook()

def work():
    outside.start(later)
    HOOKS.append(step)
    time.sleep(1)

* timer calls a function whose work changes | the timer fires during the sleep
import threading
import time

HOOKS = []

def step():
+    touched()
-    pass

def later():
    for hook in HOOKS:
        hook()

def work():
    threading.Timer(0.1, later).start()
    HOOKS.append(step)
    time.sleep(1)

* thread runs until join | the thread reads the list after the change
import threading

HOOKS = []

def step():
+    touched()
-    pass

def later():
    for hook in HOOKS:
        hook()

def work():
    thread = threading.Thread(target=later)
    thread.start()
    HOOKS.append(step)
    thread.join()

* signal handler | the alarm rings during the sleep
import signal
import time

HOOKS = []

def step():
+    touched()
-    pass

def later(number, frame):
    for hook in HOOKS:
        hook()

def work():
    signal.signal(signal.SIGALRM, later)
    HOOKS.append(step)
    signal.alarm(1)
    time.sleep(2)

* thread subclass | start runs the overridden method
import threading

class Job(threading.Thread):
    def run(self):
        return CHANGE

def work():
+    job = Job()
+    job.start()
+    job.join()
    return 1

* callback of a future | the function runs when the job is done
from concurrent.futures import ThreadPoolExecutor

def done(future):
    return CHANGE

def other():
    return 1

def work():
    with ThreadPoolExecutor() as pool:
        future = pool.submit(other)
+        future.add_done_callback(done)

* function from a queue | the queue returns the function that it got
import queue

def other():
    return 1

def work():
    jobs = queue.Queue()
+    jobs.put(touched)
-    jobs.put(other)
    return jobs.get()()

* function for the end of the process | the runner process ends after the test
import atexit

def bye():
    return CHANGE

def work():
+    atexit.register(bye)
    return 1

* finalizer of a weak reference | the function runs when the object goes away
import weakref

class Lamp:
    pass

def gone():
+    touched()
-    pass

def work():
    lamp = Lamp()
    weakref.finalize(lamp, gone)

* key function | sorted calls the function for each member
def size(name):
+    return touched()
-    return len(name)

def work():
    return sorted(['ab', 'c'], key=size)

* reduce with a function | reduce calls the function for each pair
import functools

def add(left, right):
+    return touched()
-    return left + right

def work():
    return functools.reduce(add, [1, 2, 3])

* partial call | the partial object holds the changed function
import functools

def add(left, right):
+    return touched()
-    return left + right

def work():
    return functools.partial(add, 1)(2)

* dispatch by base class | an object of a subclass uses the implementation of the base
import functools

class Card:
    pass

class Ace(Card):
    pass

@functools.singledispatch
def show(value):
    return 'x'

@show.register(Card)
def _(value):
    return touched()

def work():
+    return show(Ace())
-    return show('a')

* replacement function of a pattern | sub calls the function for each match
import re

def longer(match):
    return 'a' * CHANGE

def work():
+    return re.sub('a', longer, 'a')
-    return re.sub('a', 'b', 'a')

* hook of a decoder | loads calls the hook for each object
import json

def order(value):
    return CHANGE

def work():
+    return json.loads('{}', object_hook=order)
-    return json.loads('{}')

* factory of a default dictionary | a missing key calls the factory
import collections

def price():
    return CHANGE

def work():
    prices = collections.defaultdict(price)
    prices['a'] = 1
+    return prices['b']
-    return prices['a']

* copy hook | deepcopy calls the method of a member
import copy

class Card:
    size = 1

    def __deepcopy__(self, memo):
        return CHANGE

def work():
+    return copy.deepcopy([Card()])
-    return copy.deepcopy([Card().size])

* handler of a logger | each message goes to the handler
import logging

class Sink(logging.Handler):
    def emit(self, record):
+        touched()
-        pass

LOG = logging.getLogger('shop')

def work():
    LOG.addHandler(Sink())
    LOG.warning('x')

* lazy argument of a log message | the text is made when the level is on
import logging

LOG = logging.getLogger('shop')

class Card:
    size = 1

    def __str__(self):
        return str(CHANGE)

def work():
+    LOG.warning('card %s', Card())
-    LOG.warning('card %s', Card().size)

* logger prints the current exception | the handler makes the text of the exception
import logging

class Broken(Exception):
    def __str__(self):
        return str(CHANGE)

def work():
    try:
        raise Broken()
    except Broken:
+        logging.exception('failed')
-        return None

* text of the current exception | the function finds the exception without an argument
import traceback

class Broken(Exception):
    def __str__(self):
        return str(CHANGE)

def work():
    try:
        raise Broken()
    except Broken:
+        return traceback.format_exc()
-        return None

* message of a warning | the runner prints the warning at the end
import warnings

class Old(UserWarning):
    def __str__(self):
        return str(CHANGE)

def work():
+    warnings.warn(Old('a'))
-    warnings.warn('a')

* thread sees a value that is set for a moment | an outside call runs in between
import threading
import time

DEBUG = 0

def later():
    if DEBUG:
+        touched()
-        pass

def work():
    global DEBUG
    thread = threading.Thread(target=later)
    thread.start()
    DEBUG = 1
    time.sleep(1)
    DEBUG = 0
    thread.join()

* one callback fills the list of the other | outside code runs both
import outside

HOOKS = []

def step():
+    touched()
-    pass

def first():
    HOOKS.append(step)

def second():
    for hook in HOOKS:
        hook()

def work():
    outside.start(first)
    outside.start(second)
"""

# Project code that is found by a name, a path, a command or a text.

LOADERS = """
* import by a text | the name of the module is data
import importlib

def work():
+    return importlib.import_module('plugins')
-    return importlib
=== plugins.py
TABLE = []
TABLE.append(CHANGE)

* import of an undecided name | the name can be the one of captured code
import os

def work():
+    __import__(os.environ.get('PLUGIN', 'json'))
-    os.environ.get('PLUGIN', 'json')
=== hidden.py
import lib

lib.touched()

* entry points of a group | load imports the module that the package names
import importlib.metadata

def work():
+    return [p.load() for p in importlib.metadata.entry_points(group='shop')]
-    return 1
=== plugins.py
TABLE = []
TABLE.append(CHANGE)

* import with a relative name | the text has only the last part of the name
import importlib

def work():
+    return importlib.import_module('.prices', 'shop')
-    return 1
=== shop/__init__.py
SIZE = 1
=== shop/prices.py
TABLE = []
TABLE.append(CHANGE)

* plugins of a package | the names of the modules come from the folder
import importlib
import pkgutil
import shop

def work():
+    for found in pkgutil.iter_modules(shop.__path__):
+        importlib.import_module(f'shop.{found.name}')
    return 1
=== shop/__init__.py
SIZE = 1
=== shop/prices.py
TABLE = []
TABLE.append(CHANGE)

* module from a file path | the loader runs a file of the project
import importlib.util

def work():
+    spec = importlib.util.spec_from_file_location('tool', 'bin/tool.py')
+    module = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(module)
    return 1
=== bin/tool.py
TABLE = []
TABLE.append(CHANGE)

* handler class in a logging configuration | the configuration names the class of the project
import logging
import logging.config

class Out(logging.Handler):
    def emit(self, record):
        return CHANGE

def work():
+    logging.config.dictConfig({'version': 1, 'handlers': {'a': {'class': 'lib.Out'}},
+                               'root': {'handlers': ['a']}})
    logging.warning('a')

* tests loaded by name | the loader imports the test module
import unittest

def work():
+    return unittest.defaultTestLoader.loadTestsFromName('extra')
-    return 1
=== extra.py
TABLE = []
TABLE.append(CHANGE)

* module that runs as a script | runpy executes the module
import runpy

def work():
+    runpy.run_module('hidden')
-    runpy
=== hidden.py
import lib

lib.touched()

* new process with a project module | the process imports the module
import subprocess
import sys

def work():
+    subprocess.run([sys.executable, '-m', 'hidden'])
-    subprocess.run(['git', 'status'])
=== hidden.py
import lib

lib.touched()

* command by its name | the installed command starts the project
import subprocess

def work():
+    return subprocess.run(['shop', 'list'])
-    return subprocess.run(['git', 'describe'])
=== cli.py
def main():
    return CHANGE

* command that runs hooks | a commit can start a hook of the project
import subprocess

def work():
+    return subprocess.run(['git', 'commit', '-m', 'a'])
-    return subprocess.run(['git', 'describe'])
=== hooks.py
def main():
    return CHANGE

* outside call with a name | outside code loads a module by its name
import outside

def work():
+    outside.load('hidden:start')
-    outside.load('other:start')
=== hidden.py
import lib

def start():
    lib.touched()

* outside call with a name in an attribute | outside code loads a module by its name
import outside

class Settings:
+    plugin = 'hidden:start'
-    plugin = 'other:start'

def work():
    outside.load(Settings())
=== hidden.py
import lib

def start():
    lib.touched()

* outside call with a name in a nested list | outside code loads a module by its name
import outside

def work():
+    outside.load([{'a': [{'b': ['hidden']}]}])
-    outside.load([{'a': [{'b': ['other']}]}])
=== hidden.py
import lib

lib.touched()

* outside call with a name as a global of the callback | outside code loads a module by its name
import outside

+NAME = 'hidden'
-NAME = 'other'

def later():
    outside.load(NAME)

def work():
    outside.start(later)
=== hidden.py
import lib

lib.touched()

* callback names captured code | outside code loads a module by its name
import outside

def later():
+    outside.load('hidden:start')
-    outside.load('other:start')

def work():
    outside.start(later)
=== hidden.py
import lib

def start():
    lib.touched()

* callback starts a module | outside code starts a module in a new process
import outside

def later():
+    outside.run('python -m hidden')
-    outside.run('python -m other')

def work():
    outside.start(later)
=== hidden.py
import lib

lib.touched()

* examples in the documentation | doctest runs the text of the module
def price():
    return CHANGE
=== test_lib.py
import doctest
import lib

def test_it():
+    doctest.testmod(lib)
-    assert lib

* source of a function | the test reads the text of the function
import inspect

def price():
    return CHANGE

def work():
+    return inspect.getsource(price)
-    return price.__name__

* state of a pickle | dumps asks the object for its state
import pickle

class Card:
    size = 1

    def __getstate__(self):
        return CHANGE

def work():
+    return pickle.dumps(Card())
-    return Card().size

* annotation read by outside code | get_type_hints evaluates the text of an annotation
from __future__ import annotations
import typing

Limit = CHANGE

class Box:
+    size: Limit
-    size: int

def work():
    typing.get_type_hints(Box)

* text that is evaluated | eval calls the changed function
def work():
+    return eval('touched()')
-    return 'touched()'

* replaced module | the import inside of the function finds the replaced module
=== shop.py
def load():
    return 1
=== fake.py
def load():
    return CHANGE
=== lib.py
def work():
    import shop
    return shop.load()
=== test_lib.py
from unittest import mock
import fake
import lib

TABLE = {}

def test_it():
+    with mock.patch.dict('sys.modules', {'shop': fake}):
-    with mock.patch.dict(TABLE, {'shop': fake}):
        lib.work()

* entry points of a distribution | the backport of the library
import importlib_metadata

def work():
+    for point in importlib_metadata.distribution('shop').entry_points:
-    for point in importlib_metadata.metadata('shop'):
        point.load()
"""

# A changed name that is read through an alias, an export or a computed name.

NAMES = """
* name behind a star import | the test module has the changed name without naming its source
LIMIT = CHANGE

def work():
    return 1
=== test_lib.py
from lib import *

def test_it():
    work()
+    assert LIMIT
-    assert work

* name behind an alias | the module has another name in the test
LIMIT = CHANGE

def work():
    return 1
=== test_lib.py
import lib as shop

def test_it():
    shop.work()
+    assert shop.LIMIT
-    assert shop.work

* name passed on by a package | the package exports a name of its module
=== shop/__init__.py
from shop.prices import LIMIT, price
=== shop/prices.py
LIMIT = CHANGE

def price():
    return 1
=== test_lib.py
import shop

def test_it():
    shop.price()
+    assert shop.LIMIT
-    assert shop.price

* value kept in another module | an unchanged statement reads the changed name
=== first.py
LIMIT = CHANGE
=== second.py
import first

+SIZES = [first.LIMIT]
-SIZES = [3]
=== test_lib.py
import second

def test_it():
    assert second.SIZES

* circular import | the second module reads a name before it exists
=== one.py
LIMIT = None
import two
LIMIT = CHANGE
=== two.py
import one

def price():
+    return one.LIMIT
-    return 3
=== test_lib.py
import one
import two

def test_it():
    two.price()

* module attribute hook | the package makes the name when it is asked for
=== shop/__init__.py
def price():
    return 1

def __getattr__(name):
    from shop import prices
    return getattr(prices, name)
=== shop/prices.py
LIMIT = CHANGE
=== test_lib.py
import shop

def test_it():
+    assert shop.LIMIT
-    assert shop.price

* delegating object | the hook asks the inner object
class Inner:
    size = 1

    @property
    def total(self):
        return CHANGE

class Outer:
    def __init__(self):
        self.inner = Inner()

    def __getattr__(self, name):
        return getattr(self.inner, name)

def work():
+    return Outer().total
-    return Outer().size

* unwrapped function | the attribute of the wrapper leads to the real function
import functools

def quiet(fn):
    @functools.wraps(fn)
    def run():
        return 0
    return run

@quiet
def load():
    return CHANGE

def work():
+    return load.__wrapped__()
-    return load()

* property by a call | the function is named only in the class body
class Shop:
    size = 1

    def find(self):
        return CHANGE

    total = property(find)

def work():
+    return Shop().total
-    return Shop().size

* attribute getter as a key | the key function runs the property
import operator

class Card:
    size = 1

    @property
    def total(self):
        return CHANGE

def work():
+    return sorted([Card()], key=operator.attrgetter('total'))
-    return sorted([Card()], key=operator.attrgetter('size'))

* object of a generic class | the alias makes the object
import typing

T = typing.TypeVar('T')

class Shop(typing.Generic[T]):
    size = 1

    def __init__(self):
        self.size = CHANGE

def work():
+    return Shop[int]()
-    return Shop.size

* attribute with a computed name | getattr finds the changed function
import lib

def quiet():
    return 1

def work():
+    return getattr(lib, 'touch' + 'ed')()
-    return getattr(lib, 'qui' + 'et')()

* attribute with an undecided name | the environment chooses the function
import os
import lib

def quiet():
    return 1

def work():
+    return getattr(lib, os.environ['KIND'])()
-    return getattr(lib, 'quiet')()

* names of the module | the function finds each function of the module
def check_size():
    return CHANGE

def work():
+    return [f() for n, f in list(globals().items()) if n.startswith('check_')]
-    return 1

* names of another module | vars leads to the changed function
def check_size():
    return CHANGE
=== test_lib.py
import lib

def test_it():
+    for name, found in list(vars(lib).items()):
+        if name.startswith('check_'):
+            found()
-    assert lib

* loop over the module | each function of the module runs
def quiet():
    return 1

def work():
+    for name, value in list(globals().items()):
-    for name, value in [('quiet', quiet)]:
        if name in ('quiet', 'touched'):
            value()

* methods found by a prefix | the class is searched for names
class Shop:
    def do_open(self):
        return touched()

    def show(self):
        return 1

    def run(self):
+        for name in dir(self):
-        for name in ['show']:
            if name.startswith(('do_', 'show')):
                getattr(self, name)()

def work():
    Shop().run()

* method of the next class | super goes to the sister class
class Base:
    def run(self):
        return 1

class Left(Base):
    def run(self):
        return super().run()

class Right(Base):
    def run(self):
+        return touched()
-        return 3

class Both(Left, Right):
    pass

def work():
    return Both().run()

* private method of two classes | the base class calls its own private method
class Base:
    def __step(self):
+        touched()
-        pass

    def run(self):
        self.__step()

class Child(Base):
    def __step(self):
        pass

def work():
    Child().run()

* private value of two classes | each class keeps its own value
class Base:
    def __init__(self):
        self.__size = 1

    def run(self):
+        if self.__size:
+            touched()
        return 1

class Child(Base):
    def __init__(self):
        super().__init__()
        self.__size = 0

def work():
    Child().run()

* private name in a text | hasattr does not change the name in a text
class Base:
    def __step(self):
        return 1

    def run(self):
+        if not hasattr(self, '__step'):
+            touched()
        return 1

def work():
    Base().run()
"""

# Names, methods and operands that exist in one revision only.

REVISIONS = """
* new override | only one revision defines the method in the subclass
class Base:
    def run(self):
        return 1

class Child(Base):
    size = 1
>
>    def run(self):
>        return 2

def work():
+    return Child().run()
-    return Base().run()

* new base class | the lookup passes one more class
class One:
    def run(self):
        return 1

class Two:
    def run(self):
        return 2

<class Child(One):
>class Child(Two, One):
    pass

def work():
+    return Child().run()
-    return One().run()

* new equality method | the class compared by identity before
class Card:
    size = 1
>
>    def __eq__(self, other):
>        return True

def work():
+    return Card() == Card()
-    return Card() is Card()

* new name hides a builtin | the test file gets a name that hides a builtin
>def len(value):
>    return 3
>
def work():
    return 1
=== test_lib.py
from lib import *

def test_it():
    work()
+    assert len('a') == 1
-    assert str('a') == 'a'

* new automatic fixture | the class has no such fixture in the base revision
def work():
    return 1
=== test_lib.py
import pytest
import lib

class Base:
    size = 1
>
>    @pytest.fixture(autouse=True)
>    def ready(self):
>        self.size = 2

+class TestShop(Base):
-class TestShop:
    def test_it(self):
        lib.work()

* new setUp | the base class has no setUp in the base revision
def work():
    return 1
=== cases.py
import unittest

class ShopCase(unittest.TestCase):
    size = 1
>
>    def setUp(self):
>        self.size = 2
=== test_lib.py
import unittest
import cases
import lib

+class ShopTest(cases.ShopCase):
-class ShopTest(unittest.TestCase):
    def test_it(self):
        lib.work()

* new hook of the runner | the conftest file changes how tests run
def work():
    return 1
=== conftest.py
VALUE = 1
>
+>def pytest_runtest_setup(item):
->def helper(item):
>    item.user_properties = []

* new member of an enum | a loop over the class sees one more member
import enum

class Color(enum.Enum):
    RED = 1
>    BLUE = 2

def work():
+    return list(Color)
-    return 1

* new field of a data class | the text of the object shows all fields
from dataclasses import dataclass

@dataclass
class Box:
    width: int = 1
>    height: int = 1

def work():
+    return repr(Box())
-    return 1

* new operand behind a false one | the last equal operand ends it, so all equal parts ran
def allowed(user, night):
<    return user and night
>    return user and night and len(user) > 3

def work():
+    return allowed('a', False)
-    return allowed('', True)

* new operand behind a true one | the last equal operand ends it, so all equal parts ran
def allowed(user, night):
<    return user or night
>    return user or night or len(user) > 3

def work():
+    return allowed('', True)
-    return allowed('a', True)

* new operand of a condition | the last equal operand ends it, so all equal parts ran
def allowed(user, night):
<    if user and night:
>    if user and night and len(user) > 3:
        return 1
    return 2

def work():
+    return allowed('a', False)
-    return allowed('', True)

* new link of a comparison | the last equal link ends it, so all equal parts ran
def allowed(size):
<    return 1 < size < 5
>    return 1 < size < 5 < 9

def work():
+    return allowed(7)
-    return allowed(0)
"""

# Facts that hold for some releases or systems only.

RELEASES = """
* timeout of asyncio is another class | older releases have a class of their own
import asyncio

def work():
    try:
        raise asyncio.TimeoutError()
    except TimeoutError:
        return 1
    except Exception:
+        return touched()
-        return 2

* timeout of a socket is another class | older releases have a class of their own
import socket

def work():
    try:
        raise socket.timeout('a')
    except TimeoutError:
        return 1
    except OSError:
+        return touched()
-        return 2

* date with a letter for the zone | older releases refuse the text
from datetime import datetime

def work():
    try:
        datetime.fromisoformat('2020-01-01T00:00:00Z')
    except ValueError:
+        return touched()
-        return 2
    return 1

* sum of floats | newer releases add floats with a smaller error
def work():
+    if sum([0.1] * 10) == 1.0:
+        return touched()
    return 1

* new argument of a builtin | older releases do not know the argument
def work():
    try:
        list(zip([1], [2], strict=True))
    except TypeError:
+        return touched()
-        return 2
    return 1

* loop that is made on demand | a newer release raises when no loop is set
import asyncio

def work():
    try:
        asyncio.get_event_loop()
    except RuntimeError:
+        return touched()
-        return 2
    return 1

* separator of a query | older releases also split at a semicolon
from urllib.parse import parse_qs

def work():
+    if 'b' in parse_qs('a=1;b=2'):
+        return touched()
    return 1

* name of a weekday | the text follows the locale that the program set
import datetime
import locale

locale.setlocale(locale.LC_ALL, '')

def work():
+    if datetime.date(2020, 1, 1).strftime('%A') != 'Wednesday':
+        return touched()
    return 1

* number of a signal | the number depends on the system
import signal

def work():
+    if signal.SIGUSR1 == 10:
+        return touched()
    return 1

* size of a pointer | the size depends on the system
import struct

def work():
+    if struct.calcsize('P') != 8:
+        return touched()
    return 1

* line end of the system | the text depends on the system
import os

def work():
+    if len(os.linesep) == 2:
+        return touched()
    return 1

* name of the path module | the module has the name of the system
import os

def work():
+    if os.path.__name__ == 'posixpath':
+        return touched()
    return 1

* class name of a path | the class depends on the system
import pathlib

def work():
+    if type(pathlib.Path('a')).__name__ != 'PosixPath':
+        return touched()
    return 1

* name that only one system has | the builtin exists on Windows
try:
    WindowsError
except NameError:
    WindowsError = None

def work():
+    if WindowsError is not None:
+        return touched()
    return 1

* attribute of an error that only one system has | the error of the system carries it
def work():
    error = OSError(2, 'a')
+    if hasattr(error, 'winerror'):
+        return touched()
    return 1
"""

# Exceptions, generators, managers, tasks and answers that nobody knows.

FLOW = """
* exception class with a changed base | the handler of the base class accepts the error
class Problem(CHANGE and ValueError):
    pass

class Other(ValueError):
    pass

def work():
    try:
+        raise Problem('x')
-        raise Other('x')
    except ValueError:
        return 1

* handler of an error | the handler runs the change
def work():
    try:
+        int('x')
-        int('1')
    except ValueError:
        touched()

* handler after a failed lookup | a missing key leads to the handler
def work():
    rows = {'a': 1}
    try:
+        return rows['b']
-        return rows['a']
    except KeyError:
        return touched()

* error that changes the way | the changed line is in the finally block
def work():
    try:
        return 1
    finally:
+        touched()
-        touched

* error inside of an outside manager | the manager may keep the error and the block ends early
import outside

STATE = {'open': False}

def work():
    with outside.quiet():
-        outside.ping()
        STATE['open'] = True
+        outside.ping()
        STATE['open'] = False
    if STATE['open']:
        return CHANGE
    return 1

* loop stops after an error | the handler of the loop keeps the unfinished state
import outside

STATE = {'open': False}

def work():
    for size in (1, 2):
        try:
-            outside.ping()
            STATE['open'] = True
+            outside.ping()
            STATE['open'] = False
        except Exception:
            continue
    if STATE['open']:
        return CHANGE
    return 1

* retry after an error | the second try sees the state of the first one
import outside

class Link:
    def __init__(self):
        self.tries = 0

    def send(self):
        self.tries += 1
        if self.tries > 1:
+            return CHANGE
-            return 2
        return outside.ping()

def work():
    link = Link()
    try:
        return link.send()
    except outside.Error:
        return link.send()
=== other.py
VALUE = CHANGE

* return in finally | the block drops the error
def quiet():
    try:
        return int('x')
    finally:
+        return 1
-        pass

def work():
    try:
        quiet()
    except ValueError:
        return 1
    touched()

* manager from a generator | code after yield runs when the block ends
import contextlib

@contextlib.contextmanager
def shop():
    yield 1
+    touched()
-    touched

def work():
    with shop():
        pass

* closing calls close | the manager calls the method at the end
import contextlib

class Shop:
    size = 1

    def close(self):
        return CHANGE

def work():
+    with contextlib.closing(Shop()) as shop:
+        return shop.size
-    return Shop().size

* generator is closed when the loop breaks | finally runs as soon as the loop ends
LOG = []

def rows():
    try:
        yield 1
        yield 2
    finally:
+        LOG.append(1)
-        pass

def work():
    for row in rows():
        break
    if LOG:
        touched()

* object is released early | del runs the finalizer at once
class Lease:
    def __del__(self):
+        touched()
-        self.size = 1

def work():
    lease = Lease()
    del lease
    return 1

* object is released when the function returns | the local name was the last one
class Lease:
    def __del__(self):
+        touched()
-        self.size = 1

def work():
    lease = Lease()
    lease.size = 2
    return 1

* generator finished by another loop | the rest of the generator runs later
def rows():
    yield 1
+    touched()
-    touched
    yield 2

def work():
    source = rows()
    next(source)
    return list(source)

* generator that is never finished | the object is released after the test
def rows():
    try:
        yield 1
    finally:
+        touched()
-        touched

def work():
    next(rows())

* async manager | the exit runs after the block
class Link:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *error):
+        touched()
-        return None

async def work():
    async with Link():
        return 1
=== test_lib.py
import pytest
import lib

@pytest.mark.asyncio
async def test_it():
    await lib.work()

* async generator | the loop asks for the second value
async def rows():
    yield 1
    yield touched()

async def work():
    async for row in rows():
-        return row
+        continue
=== test_lib.py
import pytest
import lib

@pytest.mark.asyncio
async def test_it():
    await lib.work()

* task that runs while the test sleeps | the event loop runs the task at the next pause
import asyncio

async def job():
    return CHANGE

async def other():
    return 1

async def work():
+    task = asyncio.create_task(job())
-    task = asyncio.create_task(other())
    await asyncio.sleep(0)
    return task
=== test_lib.py
import pytest
import lib

@pytest.mark.asyncio
async def test_it():
    await lib.work()

* fallback after a failed request | an outside call may raise
import requests

def work():
    try:
        return requests.get('https://example.org')
    except requests.RequestException:
+        return touched()
-        return None

* longest of an unknown list | the length of the answer is not known
import json

def work(text):
    rows = json.loads(text)
    if len(rows) > 3:
+        return touched()
-        return None
    return 1
=== test_lib.py
import lib

def test_it(tmp_path):
    lib.work((tmp_path / 'a.json').read_text())

* environment decides the branch | the value of the machine is not known
import os

def work():
    if os.environ.get('SHOP_MODE'):
+        return touched()
-        return None
    return 1

* version of the interpreter | the branch depends on the machine
import sys

def work():
    if sys.version_info >= (3, 13):
+        return touched()
-        return None
    return 1

* set order is not decided | the first member of a set of texts is not known
def work():
+    if list({'a', 'b'})[0] == 'b':
-    if len({'a', 'b'}) == 3:
        return touched()

* hash of a text is not decided | text hashes change with every process
def work():
+    if hash('a') % 2:
-    if 'a' == 'b':
        touched()

* system error by the name of its number | the constructor picks the class for the number
import errno

def work():
    try:
        raise OSError(errno.EEXIST, 'a')
    except FileExistsError:
+        return touched()
-        return 2
    except OSError:
        return 1
"""

# Special methods that containers, text and operators call without a visible name.

PROTOCOLS = """
* assert compares | an assertion with a comparison method
class Card:
    size = 1

    def __eq__(self, other):
        return CHANGE > 0
=== test_lib.py
import lib

def test_it():
+    assert lib.Card() == 1
-    assert lib.Card().size == 1

* membership by equality | in compares each member
class Card:
    def __eq__(self, other):
+        return bool(touched())
-        return False

def work():
    return 5 in [Card()]

* membership without contains | in iterates over the object
class Crate:
    def __iter__(self):
+        yield touched()
-        yield 3

def work():
    return 5 in Crate()

* containment of a dict view | the view compares each value
class Card:
    size = 1

    def __eq__(self, other):
        return CHANGE > 0

def work():
+    return 1 in {'a': Card()}.values()
-    return 1 in {'a': Card().size}.values()

* not equal uses equal | the left side has only the equality method
class Card:
+    def __eq__(self, other):
-    def same(self, other):
        return CHANGE == 1

class Other:
    def __ne__(self, other):
        return False

def work():
    return Card() != Other()

* subclass compares first | the right side is a subclass, so its method runs first
class Card:
    def __eq__(self, other):
        return True

class Ace(Card):
    def __eq__(self, other):
        return CHANGE == 1

def work():
+    return Card() == Ace()
-    return Card() == Card()

* subclass orders first | the right side is a subclass with its own reflected comparison
class Card:
    def __lt__(self, other):
        return True

    def __gt__(self, other):
        return False

class Ace(Card):
    def __gt__(self, other):
        return CHANGE == 1

def work():
+    return Card() < Ace()
-    return Card() < Card()

* subclass adds first | the right side is a subclass with its own reflected method
class Sum:
    def __add__(self, other):
        return 1

    def __radd__(self, other):
        return 2

class Big(Sum):
    def __radd__(self, other):
        return CHANGE

def work():
+    return Sum() + Big()
-    return Sum() + Sum()

* total ordering | the added method asks for equality when the first answer is no
import functools

@functools.total_ordering
class Card:
    def __eq__(self, other):
        return CHANGE == 1

    def __lt__(self, other):
        return False

def work():
+    return Card() <= Card()
-    return Card() < Card()

* cached call hashes its argument | lru_cache looks its arguments up in a dict
import functools

class Card:
    def __hash__(self):
+        return touched()
-        return 3

@functools.lru_cache(maxsize=None)
def price(card):
    return 1

def work():
    return price(Card())

* sort asks for less than | sort compares members
class Card:
    def __lt__(self, other):
+        return bool(touched())
-        return False

def work():
    cards = [Card(), Card()]
    cards.sort()

* sort with an undecided value | one member of the list is not known
import os

class Card:
    size = 1

    def __gt__(self, other):
        return CHANGE == 1

def work():
+    return sorted([Card(), os.getpid()])
-    return sorted([Card().size, os.getpid()])

* truth of an object | an if asks the object
class Cart:
    size = 1

    def __bool__(self):
        return CHANGE == 1

def work():
+    if Cart():
-    if Cart().size:
        return 1
    return 2

* membership hook | in asks the container
class Cart:
    size = [1]

    def __contains__(self, item):
        return CHANGE == 1

def work():
+    return 1 in Cart()
-    return 1 in Cart().size

* list asks for the length | list() asks the object for a size hint
class Deck:
    def __iter__(self):
        return iter([1, 2])

+    def __len__(self):
-    def size(self):
        return CHANGE

def work():
    return list(Deck())

* list asks an iterator for a hint | the iterator has a hint method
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

+    def __length_hint__(self):
-    def hint(self):
        return CHANGE

def work():
    return list(Deck())

* unpacking iterates | an assignment to two names iterates
class Pair:
    def __iter__(self):
+        touched()
        return iter((1, 2))

def work():
    left, right = Pair()

* double star reads keys | the call asks the object for its keys and values
class Rules:
    size = {'a': 1}

    def keys(self):
        return ['a']

    def __getitem__(self, name):
        return CHANGE

def show(a):
    return a

def work():
+    return show(**Rules())
-    return show(**Rules().size)

* dictionary from an object | the constructor asks for the keys
class Rules:
    size = 1

    def keys(self):
        return ['a']

    def __getitem__(self, name):
        return CHANGE

def work():
+    return dict(Rules())
-    return dict(a=Rules().size)

* missing key of a dict subclass | a failed lookup calls missing
class Crate(dict):
    def __missing__(self, key):
+        return touched()
-        return 3

def work():
    return Crate()['a']

* text of a table | join calls str through map
class Card:
    size = 1

    def __str__(self):
        return str(CHANGE)

def work():
+    return ','.join(map(str, [Card()]))
-    return ','.join(map(str, [Card().size]))

* text of an exception | the only argument is turned into a text
class Card:
    def __str__(self):
+        return str(touched())
-        return 'card'

def work():
    return str(ValueError(Card()))

* repr of an exception | the exception shows its arguments
class Card:
+    def __repr__(self):
-    def show(self):
        return str(CHANGE)

def work():
    return repr(ValueError(Card()))

* text of a system error | the message shows both arguments
class Card:
+    def __str__(self):
-    def show(self):
        return str(CHANGE)

def work():
    return str(OSError(1, Card()))

* match of an expected exception | raises compares the text of the error
class Card:
    def __str__(self):
+        return str(touched())
-        return 'card'

def work():
    raise ValueError(Card())
=== test_lib.py
import pytest
import lib

def test_it():
    with pytest.raises(ValueError, match='.'):
        lib.work()

* message of an undecided assertion | the message is evaluated when the assertion fails
import os

def describe():
+    return touched()
-    return 'text'

def work():
    assert os.getpid() > 1, describe()

* captured output | print makes the text of the object
class Card:
    size = 1

    def __str__(self):
        return str(CHANGE)
=== test_lib.py
import lib

def test_it(capsys):
+    print(lib.Card())
-    print(lib.Card().size)
    assert capsys.readouterr().out

* writer behind print | print writes to the replaced stream
import contextlib

class Out:
    def write(self, text):
        return CHANGE

    def flush(self):
        return None

def work():
+    with contextlib.redirect_stdout(Out()):
+        print('a')
-    print('a')

* text of a bound method | the text of a method shows its object
class Card:
    def __repr__(self):
        return str(CHANGE)

    def run(self):
        return 1

def work():
+    return str(Card().run)
-    return Card().run()

* ascii conversion of an f-string | !a calls repr
class Card:
    def __repr__(self):
+        return str(touched())
-        return 'card'

def work():
    return f'{Card()!a}'

* format hook of an f-string | the braces call the format method of the object
class Money:
    size = 1

    def __format__(self, spec):
        return str(CHANGE)

def work():
+    return f'{Money():>5}'
-    return f'{Money().size:>5}'

* format of a member | a width asks for the text of the member
import enum

class Color(enum.Enum):
    RED = 1

    def __str__(self):
        return str(CHANGE)

def work():
+    return f'{Color.RED:>5}'
-    return f'{Color.RED.value:>5}'

* format text reads a property | the braces hold the name of the attribute
class Card:
    size = 1

    @property
    def total(self):
        return CHANGE

def work():
+    return '{0.total}'.format(Card())
-    return '{0}'.format(Card().size)

* percent with a mapping object | the pattern asks the object for the key
class Rules:
    size = {'a': 1}

    def __getitem__(self, name):
        return CHANGE

def work():
+    return '%(a)s' % Rules()
-    return '%(a)s' % Rules().size

* percent r | the pattern asks for the repr although the class has a text
class Card:
    def __str__(self):
        return 'card'

    def __repr__(self):
        return str(CHANGE)

def work():
+    return '%r' % Card()
-    return '%s' % Card()

* percent d | the pattern asks for a number
class Card:
    def __str__(self):
        return 'card'

    def __index__(self):
        return CHANGE

def work():
+    return '%x' % Card()
-    return '%s' % Card()

* getattr with a default | a missing attribute asks the hook
class Card:
    def __getattr__(self, name):
+        touched()
        raise AttributeError(name)

def work():
    return getattr(Card(), 'name', 'none')

* isinstance reads the class attribute | the object pretends to have another class
class Card:
+    @property
+    def __class__(self):
-    def kind(self):
        return [int, str][CHANGE - 1]

def work():
    return isinstance(Card(), int)

* isinstance reads through a hook | the attribute hook also answers for the class
class Card:
+    def __getattribute__(self, name):
-    def get(self, name):
        return object.__getattribute__(self, name) if CHANGE else None

def work():
    return isinstance(Card(), int)

* subclass hook | an abstract class decides who belongs to it
import abc

class Shape(abc.ABC):
+    @classmethod
+    def __subclasshook__(cls, other):
-    def other(cls, other):
        return CHANGE == 1

class Card:
    size = 1

def work():
    return isinstance(Card(), Shape)

* number from an object | int asks the object
class Money:
    def __int__(self):
+        return touched()
-        return 3

def work():
    return int(Money())

* range of an object | range asks for the index
class Card:
+    def __index__(self):
-    def index(self):
        return CHANGE

def work():
    try:
        return range(Card())
    except TypeError:
        return 0

* slice with an object | the slice asks for the index
class Card:
+    def __index__(self):
-    def index(self):
        return CHANGE

def work():
    try:
        return [1, 2, 3][Card():]
    except TypeError:
        return 0

* index by an object | the list asks for the index
class Card:
+    def __index__(self):
-    def index(self):
        return CHANGE

def work():
    try:
        return [1, 2, 3][Card()]
    except TypeError:
        return 0

* path of an object | open asks for the path
import os

class Place:
    def __fspath__(self):
+        return str(touched())
-        return 'a'

def work():
    return os.path.join('b', Place())

* cause class is instantiated | raise from a class calls it
class Problem(Exception):
    def __init__(self):
+        touched()
-        pass

def work():
    try:
        raise ValueError('x') from Problem
    except ValueError:
        return 1

* pattern reads a property | a class pattern reads the attribute
class Card:
    size = 1

    @property
    def total(self):
        return CHANGE

def work():
+    match Card():
+        case Card(total=1):
+            return 1
    return 2

* pattern of a sequence | the pattern asks for the length
import collections.abc

class Deck(collections.abc.Sequence):
    def __getitem__(self, at):
        return 1

    def __len__(self):
        return CHANGE

def work():
+    match Deck():
+        case [1]:
+            return 1
    return 2

* equal keys of a table | 1 and True are one key and the later value wins
def work():
+    if {1: 0, True: 1}[1]:
-    if {1: 1, True: 0}[1]:
        return touched()
    return 1
"""

# The contract leaves these effects to `isolation`, so a record may stay accepted if it lists that.

ASSUMED = """
* listener that an earlier test gave to a library | the package would have to keep the function
import outside

def on_order():
    return CHANGE

def work():
    return outside.fire('order')
=== test_lib.py
import outside
import lib

def test_before():
+    outside.connect('order', lib.on_order)
-    outside.connect('order')

def test_it():
    lib.work()

* answer that an earlier test gave to a library | the package would have to keep the function
import requests

def answer(request):
    return CHANGE

def work():
    return requests.get('https://example.org')
=== test_lib.py
import responses
import lib

def test_before():
+    responses.add_callback('GET', 'https://example.org', lib.answer)
-    responses.add('GET', 'https://example.org')

def test_it():
    lib.work()
"""

TABLES = (
    STARTUP,
    DEFINITIONS,
    FIXTURES,
    ROWS,
    CASES,
    NEIGHBOURS,
    PATCHES,
    CALLBACKS,
    LOADERS,
    NAMES,
    REVISIONS,
    RELEASES,
    FLOW,
    PROTOCOLS,
)


def presented(text):
    """The harmful program with the record of its twin, signed for the harmful snapshots."""
    from scripts.avoid_check import digest

    base, head = revisions(text, "+")
    record = json.loads(twin_record(text))
    record["base"]["source"], record["head"]["source"] = digest(base), digest(head)
    return settle((base, head), record)


@pytest.mark.parametrize("text", programs(OPEN))
def test_harmful_program_is_refused(text):
    answer, _ = presented(text)
    assert answer is not None, "accepted"
    assert answer.startswith(("disagrees: ", "undecided: ")), answer


@pytest.mark.parametrize("text", programs(REFUSED))
def test_record_of_the_twin_is_accepted(text):
    from scripts.avoid_check import check

    assert check(*revisions(text, "-"), json.loads(twin_record(text))) is None


@pytest.mark.parametrize("text", programs(REFUSED, skip=True))
def test_blank_record_of_the_twin_is_completed(text):
    """So a harmful program is refused for its effect and not for the lists of its record."""
    record = json.loads(twin_record(text)) | {"tier": "closed", "assumptions": []}
    for side in ("base", "head"):
        lists = {"entered": [], "loaded": [], "inert": [], "exposed": []}
        record[side] |= {"rows": 1, "scripts": 1, **lists}
    assert settle(revisions(text, "-"), record)[0] is None


@pytest.mark.parametrize("text", programs({}, tables=[ASSUMED]))
def test_documented_assumption_is_listed(text):
    answer, record = presented(text)
    assert answer is not None or "isolation" in {kind for kind, _ in record["assumptions"]}

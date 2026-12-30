"""Authored suites whose edit is only met when a test is delivered as pytest and unittest do it.

Every source is text and never runs. `«old|new»` is the edit. A definition noted `# yes` evaluates
it in both revisions, one noted `# no` does not. The producer never sees the notes. The order rules
are those of pytest 9. A known defect keeps its place and has to keep failing until it is fixed.
"""

import ast
import re
from functools import cache
from pathlib import Path

import pytest

EDIT = re.compile(r"«(.*?)\|(.*?)»")
NOTE = re.compile(r"  # (yes|no)$", re.M)
# `pick(7)` and `check(7)` meet the edit. Any other number passes it by.
APP = """
import os

table = {'n': 8}
limit = 8


def pick(n):
    if n == 7:
        return '«old|new»'
    return 'none'


def check(n):
    if n == 7:
        raise ValueError('«old|new»')
    return n


def fetch():
    return 8


def other():
    return 8


def fetched():
    return pick(fetch())


def limited():
    return pick(limit)


def listed():
    return pick(table['n'])


def exported():
    return pick(int(os.environ.get('SHELF_SIZE', '8')))


def oven():
    return os.environ.get('SHELF_OVEN')


async def later(n):
    return pick(n)


def seven():
    return pick(7)


class Shelf:
    size = 8

    def load(self):
        return 8

    def loaded(self):
        return pick(self.load())
"""
HEAD = """
import abc
import asyncio
import sys
import unittest
from unittest import mock

import pytest

import app
from app import check, later, pick
"""

SUITES = {}
SUITES["names"] = """
def test_plain():  # yes
    pick(7)

def testless():  # yes
    pick(7)

def _test_hidden():  # no
    pick(7)

def test_default(n=7):  # yes
    pick(n)

def test_default_miss(n=8):  # no
    pick(n)

class TestShelf:
    def test_in(self):  # yes
        pick(7)

    def helper(self):  # no
        pick(7)

    @staticmethod
    def test_static():  # yes
        pick(7)

    @classmethod
    def test_class(cls):  # yes
        pick(7)

    class TestInner:
        def test_deep(self):  # yes
            pick(7)

    class Inner:
        def test_deep(self):  # no
            pick(7)

class Shelf:
    def test_in(self):  # no
        pick(7)

class TestMade:
    def __init__(self):
        self.n = 7

    def test_in(self):  # no
        pick(7)

class TestNew:
    def __new__(cls):
        return super().__new__(cls)

    def test_in(self):  # no
        pick(7)

class Making:
    def __init__(self):
        self.n = 7

class TestHeir(Making):
    def test_in(self):  # no
        pick(7)

class TestOff:
    __test__ = False

    def test_in(self):  # no
        pick(7)

class ShelfCase(unittest.TestCase):
    def test_in(self):  # yes
        pick(7)
"""
SUITES["replaced names"] = """
def test_twice():
    pick(7)

def test_twice():  # no
    pick(8)

def test_again():
    pick(8)

def test_again():  # yes
    pick(7)

def test_gone():  # no
    pick(7)

del test_gone

def test_blank():  # no
    pick(7)

test_blank = None

if app.limit == 8:

    def test_kept():  # yes
        pick(7)

if app.limit == 7:

    def test_dropped():  # no
        pick(7)
"""
SUITES["owners"] = """
class Rows:
    n = 8

    def test_row(self):  # yes
        pick(self.n)

class TestLow(Rows):
    n = 6

class TestHigh(Rows):
    n = 7

class Cells:
    n = 7

    def test_cell(self):  # no
        pick(self.n)

class TestLeft(Cells):
    n = 6

class TestRight(Cells):
    n = 8

class Masked:
    n = 7

    def test_mask(self):  # no
        pick(self.n)

    def test_open(self):  # yes
        pick(self.n)

class TestMasked(Masked):
    test_mask = None

class Replaced:
    def test_swap(self):  # no
        pick(7)

class TestReplaced(Replaced):
    def test_swap(self):  # no
        pick(8)

class Deep:
    def test_call(self):
        pick(self.n)

class TestDeep(Deep):
    n = 7

    def test_call(self):  # yes
        super().test_call()

class TestDeepMiss(Deep):
    n = 8

    def test_call(self):  # no
        super().test_call()

class Seven:
    n = 7

class Eight:
    n = 8

class TestSevenFirst(Seven, Eight):
    def test_order(self):  # yes
        pick(self.n)

class TestEightFirst(Eight, Seven):
    def test_order(self):  # no
        pick(self.n)

class Mixin:
    def test_mixed(self):  # yes
        pick(self.n)

    def test_mixed_miss(self):  # no
        pick(self.n + 1)

class MixedCase(Mixin, unittest.TestCase):
    def setUp(self):
        self.n = 7

class Uncollected(Mixin):
    n = 6
"""
# Every collected class is prepared with its own marks, fixtures, hooks and values.
SUITES["several owners"] = """
@pytest.fixture
def warm():
    pick(7)

class Skipped:
    n = 8

    def test_skipped(self):  # no
        pick(self.n)

class TestKept(Skipped):
    pass

@pytest.mark.skip
class TestSkipped(Skipped):
    n = 7

class Marked:
    def test_marked(self):  # yes
        pass

class TestUnmarked(Marked):
    pass

@pytest.mark.usefixtures('warm')
class TestMarked(Marked):
    pass

class Primed:
    def test_primed(self):  # yes
        pass

class TestCold(Primed):
    pass

class TestPrimed(Primed):
    @pytest.fixture(autouse=True)
    def prime(self):
        pick(7)

class Reset:
    n = 8

    def test_reset(self):  # no
        pick(self.n)

class TestEight(Reset):
    pass

class TestReset(Reset):
    n = 7

    @pytest.fixture(autouse=True)
    def prime(self):
        self.n = 8

class Rows:
    def test_rows(self, n):  # yes
        pick(n)

@pytest.mark.parametrize('n', [8])
class TestLowRows(Rows):
    pass

@pytest.mark.parametrize('n', [7])
class TestHighRows(Rows):
    pass

class Sums:
    def test_sums(self, n):  # no
        pick(n + self.k)

@pytest.mark.parametrize('n', [7])
class TestLowSums(Sums):
    k = 1

@pytest.mark.parametrize('n', [8])
class TestHighSums(Sums):
    k = 0

class Mixed:
    n = 8

    def test_mixed(self):  # yes
        pick(self.n)

class TestPlainMixed(Mixed):
    pass

class MixedCase(Mixed, unittest.TestCase):
    def setUp(self):
        self.n = 7

class Other:
    n = 8

    def test_other(self):  # no
        pick(self.n)

class TestPlainOther(Other):
    pass

class OtherCase(Other, unittest.TestCase):
    n = 7

    def setUp(self):
        self.n = 8

class Outer:
    class TestInner:
        def test_inner(self):  # no
            pick(7)

class TestShape(abc.ABC):
    n = 7

    @abc.abstractmethod
    def make(self):
        pass

    def test_shape(self):  # no
        pick(self.n)

class TestRound(TestShape):
    n = 8

    def make(self):
        return 1
"""
SUITES["owner in another file"] = {
    "shared.py": """
from app import pick

class Shared:
    def test_size(self):  # yes
        pick(self.n)

    def test_size_miss(self):  # no
        pick(self.n + 1)
""",
    "test_app.py": """
from shared import Shared

class TestOne(Shared):
    n = 7
""",
}
SUITES["rows"] = """
@pytest.mark.parametrize('n', [5, 6, 7])
def test_last_row(n):  # yes
    pick(n)

@pytest.mark.parametrize('n', [5, 6, 8])
def test_no_row(n):  # no
    pick(n)

@pytest.mark.parametrize('n', range(5, 7))
def test_short_range(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [])
def test_empty(n):  # no
    pick(7)

@pytest.mark.parametrize('low, high', [(9, 2), (4, 4)])
def test_pair(low, high):  # yes
    pick(low - high)

@pytest.mark.parametrize('high, low', [(9, 2), (4, 4)])
def test_pair_swapped(low, high):  # no
    pick(low - high)

@pytest.mark.parametrize('low', [1, 2])
@pytest.mark.parametrize('high', [5, 9])
def test_product(low, high):  # yes
    pick(low + high)

@pytest.mark.parametrize('low, high', [(1, 5), (2, 9)])
def test_not_a_product(low, high):  # no
    pick(low + high)

@pytest.mark.parametrize('n', [(7,)])
def test_tuple(n):  # no
    pick(n)

@pytest.mark.parametrize(['n'], [(7,)])
def test_listed_name(n):  # yes
    pick(n)

@pytest.mark.parametrize('n,', [(7,)])
def test_comma_keeps_the_tuple(n):  # no
    pick(n)

@pytest.mark.parametrize('n,', [(7,)])
def test_comma(n):  # yes
    pick(n[0])

@pytest.mark.parametrize(('n',), [(7,)])
def test_tuple_of_names(n):  # yes
    pick(n)

@pytest.mark.parametrize(argnames='n', argvalues=(7, 8), ids=['a', 'b'])
def test_keywords(n):  # yes
    pick(n)

@pytest.mark.parametrize('low, high', [pytest.param(3, 4, id='sum')])
def test_param(low, high):  # yes
    pick(low + high)

@pytest.mark.parametrize('n', [pytest.param(7, marks=pytest.mark.skip), 8])
def test_param_skipped(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [pytest.param(7, marks=pytest.mark.skipif(True, reason='off'))])
def test_param_skipped_if(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [pytest.param(7, marks=[pytest.mark.skipif(False, reason='on')])])
def test_param_kept(n):  # yes
    pick(n)

@pytest.mark.parametrize('n', [pytest.param(7, marks=pytest.mark.xfail(run=False)), 8])
def test_param_not_run(n):  # no
    pick(n)

class RowCase(unittest.TestCase):
    @pytest.mark.parametrize('n', [7])
    def test_case(self, n=8):  # no
        pick(n)
"""
SUITES["rows"] = (
    SUITES["rows"].rstrip()
    + """

def sizes():
    yield 6
    yield 7

@pytest.mark.parametrize('n', sizes())
def test_generated(n):  # yes
    pick(n)

@pytest.mark.parametrize('n', [pytest.param(7, marks=[pytest.mark.skip(reason='off')]), 8])
def test_param_skipped_call(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [pytest.param(7, marks=pytest.mark.skipif(sys.platform == 'win32'))])
def test_param_host(n):  # yes
    pick(n)
"""
)
SUITES["class rows"] = """
@pytest.mark.parametrize('n', [7])
class TestRows:
    def test_row(self, n):  # yes
        pick(n)

    def test_next(self, n):  # no
        pick(n + 1)

    @pytest.mark.parametrize('k', [1, 0])
    def test_both(self, n, k):  # yes
        pick(n + k)

    @pytest.mark.parametrize('k', [1, 2])
    def test_both_miss(self, n, k):  # no
        pick(n + k)

class TestMarked:
    pytestmark = pytest.mark.parametrize('n', [7])

    def test_marked(self, n):  # yes
        pick(n)

@pytest.mark.parametrize('n', [7])
class Base:
    def test_passed_on(self, n):  # yes
        pick(n)

class TestHeir(Base):
    pass
"""
SUITES["module rows"] = """
pytestmark = [pytest.mark.parametrize('n', [6, 7])]

def test_module(n):  # yes
    pick(n)

def test_module_miss(n):  # no
    pick(n + 2)

class TestIn:
    def test_in(self, n):  # yes
        pick(n)
"""
SUITES["indirect rows"] = """
@pytest.fixture
def n(request):
    return request.param + 1

@pytest.fixture
def box(n):
    return n

@pytest.mark.parametrize('n', [6], indirect=True)
def test_through(n):  # yes
    pick(n)

@pytest.mark.parametrize('n', [7], indirect=True)
def test_through_miss(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [7])
def test_direct(n):  # yes
    pick(n)

@pytest.mark.parametrize('n', [6])
def test_direct_miss(n):  # no
    pick(n)

@pytest.mark.parametrize('n, k', [(5, 1)], indirect=['n'])
def test_part(n, k):  # yes
    pick(n + k)

@pytest.mark.parametrize('n, k', [(6, 1)], indirect=['n'])
def test_part_miss(n, k):  # no
    pick(n + k)

@pytest.mark.parametrize('n', [7])
def test_inside(box):  # yes
    pick(box)

@pytest.mark.parametrize('n', [6])
def test_inside_miss(box):  # no
    pick(box)
"""
SUITES["fixture rows"] = """
@pytest.fixture(params=[6, 7])
def n(request):
    return request.param

@pytest.fixture(params=[5, 6])
def m(request):
    return request.param

@pytest.fixture(params=[pytest.param(7, marks=pytest.mark.skip), 8])
def kept(request):
    return request.param

@pytest.fixture
def raised(m):
    return m + 2

def test_row(n):  # yes
    pick(n)

def test_row_miss(m):  # no
    pick(m)

def test_product(n, m):  # yes
    pick(n + m - 6)

def test_product_miss(n, m):  # no
    pick(n + m)

def test_skipped_row(kept):  # no
    pick(kept)

def test_needed_row(raised):  # yes
    pick(raised)

@pytest.mark.parametrize('n', [8])
def test_direct_row(n):  # no
    pick(n)
"""
SUITES["folders"] = {
    "conftest.py": """
@pytest.fixture
def n():
    return 8

@pytest.fixture
def start():
    return 1

@pytest.fixture
def raised(start):
    return start + 1
""",
    "low/conftest.py": """
@pytest.fixture
def n(n):
    return n - 1
""",
    "low/test_low.py": """
def test_low(n):  # yes
    pick(n)

@pytest.fixture
def start():
    return 6

def test_raised(raised):  # yes
    pick(raised)
""",
    "low/deep/test_deep.py": """
def test_deep(n):  # yes
    pick(n)

def test_raised(raised):  # no
    pick(raised + 4)
""",
    "high/conftest.py": """
@pytest.fixture
def n(n):
    return n + 1
""",
    "high/test_high.py": """
def test_high(n):  # no
    pick(n)
""",
    "test_top.py": """
def test_top(n):  # no
    pick(n)
""",
}
SUITES["class fixtures"] = """
@pytest.fixture
def n():
    return 8

@pytest.fixture
def seven():
    return 7

class TestOwn:
    @pytest.fixture
    def n(self):
        return 7

    def test_own(self, n):  # yes
        pick(n)

class TestChained:
    @pytest.fixture
    def n(self, n):
        return n - 1

    def test_chained(self, n):  # yes
        pick(n)

class TestPlain:
    def test_plain(self, n):  # no
        pick(n)

class Shared:
    size = 8

    @pytest.fixture
    def kept(self):
        return self.size

class TestShared(Shared):
    size = 7

    def test_shared(self, kept):  # yes
        pick(kept)

class TestSharedMiss(Shared):
    def test_shared(self, kept):  # no
        pick(kept)
"""
# The fixture of a class runs on the instance of the test, unless its scope is wider.
SUITES["class fixtures"] = (
    SUITES["class fixtures"].rstrip()
    + """

class TestWide:
    n = 8

    @pytest.fixture(scope='class')
    def prime(self):
        self.n = 7

    def test_wide(self, prime):  # no
        pick(self.n)

class TestWideKept:
    n = 7

    @pytest.fixture(scope='class', autouse=True)
    def prime(self):
        self.n = 8

    def test_wide(self):  # yes
        pick(self.n)

class TestNamed:
    @pytest.fixture(name='n')
    def made(self):
        return 7

    def test_named(self, n):  # yes
        pick(n)

class TestNamedMiss:
    @pytest.fixture(name='seven')
    def made(self):
        return 8

    def test_named(self, seven):  # no
        pick(seven)
"""
)
SUITES["fixture names"] = {
    "conftest.py": """
@pytest.fixture
def hidden():
    return 8

@pytest.fixture
def seven():
    return 7
""",
    "store.py": """
import pytest

@pytest.fixture
def stored():
    return 7
""",
    "test_app.py": """
from store import stored, stored as alias

@pytest.fixture(name='n')
def made():
    return 7

@pytest.fixture(name='shown')
def hidden():
    return 7

def test_named(n):  # yes
    pick(n)

def test_hidden(hidden):  # no
    pick(hidden)

def test_function_name(made):  # no
    pick(7)

def test_nowhere(nowhere):  # no
    pick(7)

def test_called():  # no
    pick(made())

def test_imported(stored):  # yes
    pick(stored)

def test_alias(alias):  # yes
    pick(alias)
""",
}
SUITES["edited fixture"] = {
    "app.py": APP.replace("«old|new»", "old"),
    "conftest.py": """
@pytest.fixture
def n():
    return «7|8»
""",
    "test_app.py": """
def test_asked(n):  # yes
    pass

def test_idle():  # no
    pass

class TestOwn:
    @pytest.fixture
    def n(self):
        return 1

    def test_own(self, n):  # no
        pass

class TestChained:
    @pytest.fixture
    def n(self, n):
        return n

    def test_chained(self, n):  # yes
        pass

@pytest.mark.parametrize('n', [1])
def test_direct(n):  # no
    pass

@pytest.mark.parametrize('n', [1], indirect=True)
def test_through(n):  # yes
    pass

@pytest.mark.skip
def test_skipped(n):  # no
    pass
""",
}
SUITES["autouse"] = {
    "low/conftest.py": """
@pytest.fixture(autouse=True)
def lower(monkeypatch):
    monkeypatch.setattr(app, 'limit', 7)
""",
    "low/test_low.py": """
def test_limit():  # yes
    app.limited()
""",
    "test_top.py": """
def test_limit():  # no
    app.limited()
""",
    "test_warm.py": """
@pytest.fixture(autouse=True)
def warm():
    pick(7)

def test_warm():  # yes
    pass
""",
    "test_cold.py": """
@pytest.fixture
def warm():
    pick(7)

def test_cold():  # no
    pass
""",
    "test_class.py": """
class TestOn:
    @pytest.fixture(autouse=True)
    def prime(self):
        self.n = 7

    def test_on(self):  # yes
        pick(self.n)

class TestOff:
    n = 8

    @pytest.fixture
    def prime(self):
        self.n = 7

    def test_off(self):  # no
        pick(self.n)

    def test_asked(self, prime):  # yes
        pick(self.n)
""",
    # Several of one scope run in the order of their names, not of their definitions.
    "test_sorted.py": """
kept = {'n': 0}

@pytest.fixture(autouse=True)
def second():
    kept['n'] = 7

@pytest.fixture(autouse=True)
def first():
    kept['n'] = 8

def test_sorted():  # yes
    pick(kept['n'])
""",
    "test_sorted_miss.py": """
kept = {'n': 0}

@pytest.fixture(autouse=True)
def second():
    kept['n'] = 8

@pytest.fixture(autouse=True)
def first():
    kept['n'] = 7

def test_sorted():  # no
    pick(kept['n'])
""",
}
SUITES["autouse"]["test_class.py"] += """
class TestSorted:
    @pytest.fixture(autouse=True)
    def second(self):
        self.n = 7

    @pytest.fixture(autouse=True)
    def first(self):
        self.n = 8

    def test_sorted(self):  # yes
        pick(self.n)

class Automatic:
    @pytest.fixture(autouse=True)
    def prime(self):
        self.n = 7

class TestReplaced(Automatic):
    n = 8

    @pytest.fixture
    def prime(self):
        self.n = 7

    def test_replaced(self):  # no
        pick(self.n)
"""
KEPT = """
kept = {'n': 8}

@pytest.fixture
def n():
    return kept['n']

@pytest.fixture(SCOPE)
def prime():
    kept['n'] = 7

@pytest.fixture
def late(prime):
    return None
"""
SUITES["order"] = {
    "test_arguments.py": KEPT.replace("(SCOPE)", "")
    + """

def test_reader_first(n, prime):  # no
    pick(n)
""",
    "test_arguments_swapped.py": KEPT.replace("(SCOPE)", "")
    + """

def test_reader_last(prime, n):  # yes
    pick(n)
""",
    "test_scope.py": KEPT.replace("SCOPE", "scope='module'")
    + """

def test_wider_scope_first(n, prime):  # yes
    pick(n)
""",
    "test_scope_needed.py": KEPT.replace("SCOPE", "scope='module'")
    + """

def test_wider_scope_first(n, late):  # yes
    pick(n)
""",
    "test_marked.py": KEPT.replace("(SCOPE)", "")
    + """

@pytest.mark.usefixtures('prime')
def test_marked_first(n):  # yes
    pick(n)
""",
    "test_automatic.py": KEPT.replace("SCOPE", "scope='module'")
    + """

@pytest.fixture(autouse=True)
def reset():
    kept['n'] = 8

def test_narrow_scope_last(prime):  # no
    pick(kept['n'])
""",
    "test_shared.py": """
@pytest.fixture
def box():
    return []

@pytest.fixture
def filled(box):
    box.append(7)

def test_same_object(box, filled):  # yes
    pick(box[0])

def test_no_second_object(filled, box):  # no
    if not box:
        pick(7)
""",
}
# A hook of pytest is an automatic fixture of its scope. `setUp` runs inside the test instead.
SUITES["hook order"] = {
    "test_method.py": """
class TestFixtureLast:
    def setup_method(self):
        self.n = 8

    @pytest.fixture
    def prime(self):
        self.n = 7

    def test_order(self, prime):  # yes
        pick(self.n)

class TestFixtureLastMiss:
    def setup_method(self):
        self.n = 7

    @pytest.fixture(autouse=True)
    def prime(self):
        self.n = 8

    def test_order(self):  # no
        pick(self.n)

class SetupLastCase(unittest.TestCase):
    @pytest.fixture(autouse=True)
    def prime(self):
        self.n = 8

    def setUp(self):
        self.n = 7

    def test_order(self):  # yes
        pick(self.n)

class SetupLastMissCase(unittest.TestCase):
    @pytest.fixture(autouse=True)
    def prime(self):
        self.n = 7

    def setUp(self):
        self.n = 8

    def test_order(self):  # no
        pick(self.n)
""",
    "test_function.py": """
kept = {'n': 0}

def setup_function():
    kept['n'] = 7

@pytest.fixture
def prime():
    kept['n'] = 8

def test_order(prime):  # no
    pick(kept['n'])
""",
    "test_class.py": """
kept = {'n': 0}

@pytest.fixture(scope='module', autouse=True)
def start():
    kept['n'] = 7

class TestHook:
    @classmethod
    def setup_class(cls):
        kept['n'] = 8

    def test_order(self):  # no
        pick(kept['n'])
""",
    "test_module.py": """
kept = {'n': 0}

@pytest.fixture(scope='session', autouse=True)
def start():
    kept['n'] = 7

def setup_module():
    kept['n'] = 8

def test_order():  # no
    pick(kept['n'])
""",
}
SUITES["teardown"] = {
    "test_app.py": """
@pytest.fixture
def given():
    yield 7

@pytest.fixture
def after():
    yield 8
    pick(7)

@pytest.fixture
def closing():
    try:
        yield
    finally:
        pick(7)

@pytest.fixture
def guarded():
    try:
        yield
    except ValueError:
        pick(7)

@pytest.fixture
def registered(request):
    request.addfinalizer(lambda: pick(7))

@pytest.fixture
def returned(request):
    return lambda: pick(7)

def test_given(given):  # yes
    pick(given)

def test_after(after):  # yes
    pick(after)

def test_alone():  # no
    pass

def test_closing(closing):  # yes
    pass

def test_left_early(closing):  # yes
    pytest.skip('later')

def test_guarded(guarded):  # no
    with pytest.raises(ValueError):
        raise ValueError

def test_registered(registered):  # yes
    pass

def test_returned(returned):  # no
    pass

@pytest.fixture
def gate(after):
    pytest.skip('closed')

def test_gate(gate):  # yes
    pass

# What a test replaced is restored before the fixtures that are older end.
@pytest.fixture
def last():
    yield
    app.seven()

def test_restored(last, monkeypatch):  # yes
    monkeypatch.setattr(app, 'pick', lambda n: None)

@mock.patch('app.pick', lambda n: None)
def test_unpatched(last):  # yes
    pass

class TestPair:
    n = 8

    @pytest.fixture
    def prime(self):
        yield
        self.n = 7

    def teardown_method(self):
        pick(self.n)

    def test_fixture_first(self, prime):  # yes
        pass

    def test_unchanged(self):  # no
        pass
""",
}
UNWIND = """
kept = {'n': 8}

@pytest.fixture
def reader():
    yield
    pick(kept['n'])

@pytest.fixture
def writer():
    yield
    kept['n'] = 7
"""
REGISTERED = UNWIND.replace(
    "reader():\n    yield\n    pick",
    "reader(request):\n    @request.addfinalizer\n    def end():\n        pick",
)
SUITES["teardown"] |= {
    "test_registered.py": REGISTERED + "\n\ndef test_one_stack(reader, writer):  # yes\n    pass\n",
    "test_registered_miss.py": REGISTERED
    + "\n\ndef test_one_stack(writer, reader):  # no\n    pass\n",
    "test_unwind.py": UNWIND + "\n\ndef test_last_in_first_out(reader, writer):  # yes\n    pass\n",
    "test_unwind_miss.py": UNWIND
    + "\n\ndef test_last_in_first_out(writer, reader):  # no\n    pass\n",
}
SUITES["usefixtures"] = {
    "test_app.py": """
@pytest.fixture
def warm():
    pick(7)

@pytest.mark.usefixtures('warm')
def test_marked():  # yes
    pass

def test_unmarked():  # no
    pass

@pytest.mark.usefixtures('warm')
class TestMarked:
    def test_in(self):  # yes
        pass

@pytest.mark.usefixtures('warm')
class MarkedCase(unittest.TestCase):
    def test_in(self):  # yes
        pass
""",
    "test_module.py": """
pytestmark = pytest.mark.usefixtures('warm')

@pytest.fixture
def warm():
    pick(7)

def test_in_module():  # yes
    pass
""",
    # A mark on a fixture never requested anything and is an error today.
    "test_marked_fixture.py": """
@pytest.fixture
def warm():
    pick(7)

@pytest.mark.usefixtures('warm')
@pytest.fixture
def cold():
    return 8

def test_marked_fixture(cold):  # no
    pick(cold)
""",
}
SUITES["request"] = """
@pytest.fixture
def seven():
    return 7

@pytest.fixture
def eight():
    return 8

@pytest.fixture
def chosen(request):
    return request.getfixturevalue('seven')

@pytest.fixture
def optional(request):
    return getattr(request, 'param', 7)

@pytest.fixture(scope='class')
def stored(request):
    request.cls.n = 7

def test_value(request):  # yes
    pick(request.getfixturevalue('seven'))

def test_value_miss(request):  # no
    pick(request.getfixturevalue('eight'))

@pytest.mark.parametrize('name', ['eight', 'seven'])
def test_each(request, name):  # yes
    pick(request.getfixturevalue(name))

@pytest.mark.parametrize('name', ['eight'])
def test_each_miss(request, name):  # no
    pick(request.getfixturevalue(name))

def test_chosen(chosen):  # yes
    pick(chosen)

def test_optional(optional):  # yes
    pick(optional)

@pytest.mark.parametrize('optional', [8], indirect=True)
def test_optional_miss(optional):  # no
    pick(optional)

def test_option(request):  # no
    pick(request.config.getoption('size'))

class TestAttached:
    size = 7

    @pytest.fixture
    def attached(self, request):
        return request.cls.size

    def test_attached(self, attached):  # yes
        pick(attached)

@pytest.mark.usefixtures('stored')
class StoredCase(unittest.TestCase):
    def test_stored(self):  # yes
        pick(self.n)
"""
SUITES["monkeypatch"] = """
def test_attribute(monkeypatch):  # yes
    monkeypatch.setattr(app, 'limit', 7)
    app.limited()

def test_attribute_miss(monkeypatch):  # no
    monkeypatch.setattr(app, 'other', lambda: 7)
    app.fetched()

def test_dotted(monkeypatch):  # yes
    monkeypatch.setattr('app.fetch', lambda: 7)
    app.fetched()

def test_target(monkeypatch):  # no
    monkeypatch.setattr(app, 'limit', 7)
    monkeypatch.setattr(app, 'pick', lambda n: None)
    app.limited()

def test_imported_before(monkeypatch):  # yes
    monkeypatch.setattr(app, 'pick', lambda n: None)
    pick(7)

def test_method(monkeypatch):  # yes
    monkeypatch.setattr(app.Shelf, 'load', lambda self: 7)
    app.Shelf().loaded()

def test_other_instance(monkeypatch):  # no
    shelf = app.Shelf()
    monkeypatch.setattr(app.Shelf(), 'load', lambda: 7)
    shelf.loaded()

def test_item(monkeypatch):  # yes
    monkeypatch.setitem(app.table, 'n', 7)
    app.listed()

def test_environment(monkeypatch):  # yes
    monkeypatch.setenv('SHELF_SIZE', '7')
    app.exported()

def test_environment_miss(monkeypatch):  # no
    monkeypatch.setenv('SHELF_SIZE', '9')
    app.exported()

def test_context(monkeypatch):  # yes
    with monkeypatch.context() as patch:
        patch.setattr(app, 'limit', 7)
        app.limited()

def test_context_left(monkeypatch):  # no
    with monkeypatch.context() as patch:
        patch.setattr(app, 'limit', 7)
    app.limited()

def test_undone(monkeypatch):  # no
    monkeypatch.setattr(app, 'limit', 7)
    monkeypatch.undo()
    app.limited()

def test_context_restored(monkeypatch):  # yes
    with monkeypatch.context() as patch:
        patch.setattr(app, 'pick', lambda n: None)
    app.seven()

def test_undo_restored(monkeypatch):  # yes
    monkeypatch.setattr(app, 'pick', lambda n: None)
    monkeypatch.undo()
    app.seven()
"""
SUITES["temporary folder"] = """
def test_written(tmp_path):  # yes
    (tmp_path / 'size').write_text('7')
    pick(7)

def test_not_text(tmp_path):  # no
    if isinstance(tmp_path, str):
        pick(7)

def test_name(tmp_path):  # no
    if tmp_path.name == 'shelf':
        pick(7)

def test_empty(tmp_path):  # no
    if (tmp_path / 'size').exists():
        pick(7)

def test_written_miss(tmp_path):  # no
    (tmp_path / 'size').write_text('8')
    pick(int((tmp_path / 'size').read_text()))
"""
SUITES["patches"] = """
@mock.patch('app.fetch')
def test_argument(fetch):  # yes
    fetch.return_value = 7
    app.fetched()

@mock.patch('app.fetch')
def test_argument_miss(fetch):  # no
    fetch.return_value = 9
    app.fetched()

@mock.patch('app.fetch')
def test_unconfigured(fetch):  # no
    app.fetched()

@mock.patch('app.fetch', return_value=7)
def test_configured(fetch):  # yes
    app.fetched()

@mock.patch('app.fetch', new=lambda: 7)
def test_new():  # yes
    app.fetched()

@mock.patch('app.fetch', lambda: 9)
def test_new_miss():  # no
    app.fetched()

@mock.patch('app.other')
@mock.patch('app.fetch')
def test_inner_first(fetch, other):  # yes
    fetch.return_value = 7
    other.return_value = 9
    app.fetched()

@mock.patch('app.fetch')
@mock.patch('app.other')
def test_inner_first_miss(fetch, other):  # no
    fetch.return_value = 7
    other.return_value = 9
    app.fetched()

@pytest.fixture
def seven():
    return 7

@mock.patch('app.fetch')
def test_mock_before_fixture(fetch, seven):  # yes
    fetch.return_value = seven
    app.fetched()

@mock.patch('app.fetch')
def test_fixture_before_mock(seven, fetch):  # no
    fetch.return_value = seven
    app.fetched()

@mock.patch('app.fetch', lambda: 7)
@mock.patch('app.pick')
def test_target(target):  # no
    app.fetched()

def test_manager():  # yes
    with mock.patch('app.fetch', return_value=7):
        app.fetched()

def test_manager_left():  # no
    with mock.patch('app.fetch', return_value=7):
        pass
    app.fetched()

def test_mapping():  # yes
    with mock.patch.dict(app.table, {'n': 7}):
        app.listed()

def test_mapping_left():  # no
    with mock.patch.dict(app.table, {'n': 7}):
        pass
    app.listed()

@mock.patch('app.fetch', side_effect=[6, 7])
def test_second_effect(fetch):  # yes
    app.fetched()
    app.fetched()

@mock.patch('app.fetch', side_effect=[6, 7])
def test_first_effect(fetch):  # no
    app.fetched()

@mock.patch('app.fetch', return_value=7)
class PatchedCase(unittest.TestCase):
    def test_patched(self, fetch):  # yes
        app.fetched()

class StartedCase(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch('app.fetch', return_value=7)
        self.fetch = patcher.start()
        self.addCleanup(patcher.stop)

    def test_started(self):  # yes
        app.fetched()

    def test_started_miss(self):  # no
        self.fetch.return_value = 9
        app.fetched()

def test_plugin(mocker):  # yes
    mocker.patch('app.fetch', return_value=7)
    app.fetched()
"""
SUITES["unittest hooks"] = {
    "test_app.py": """
class FreshCase(unittest.TestCase):
    n = 8

    def setUp(self):
        self.n = 7

    def test_method(self):  # yes
        pick(self.n)

class SpelledCase(unittest.TestCase):
    n = 8

    def setup(self):
        self.n = 7

    def test_spelled(self):  # no
        pick(self.n)

class ParentCase(unittest.TestCase):
    def setUp(self):
        self.n = 7

class CallingCase(ParentCase):
    def setUp(self):
        super().setUp()

    def test_parent(self):  # yes
        pick(self.n)

class HidingCase(ParentCase):
    n = 8

    def setUp(self):
        pass

    def test_parent(self):  # no
        pick(self.n)

class ClassCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = 7

    def test_class(self):  # yes
        pick(self.n)

class LaterCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.n = 7

    def setUp(self):
        self.n = 8

    def test_later(self):  # no
        pick(self.n)

class DownCase(unittest.TestCase):
    def tearDown(self):
        pick(self.n)

    def test_down(self):  # yes
        self.n = 7

    def test_down_miss(self):  # no
        self.n = 8

    def test_down_after_skip(self):  # yes
        self.n = 7
        self.skipTest('later')

class CleanCase(unittest.TestCase):
    def test_registered(self):  # yes
        self.addCleanup(pick, 7)

    def test_registered_miss(self):  # no
        self.addCleanup(pick, 8)

    def test_value_now(self):  # no
        self.n = 8
        self.addCleanup(pick, self.n)
        self.n = 7

    def test_value_later(self):  # yes
        self.n = 8
        self.addCleanup(lambda: pick(self.n))
        self.n = 7

    def test_last_first(self):  # yes
        seen = [8]
        self.addCleanup(lambda: pick(seen[0]))
        self.addCleanup(seen.insert, 0, 7)

    def test_last_first_miss(self):  # no
        seen = [8]
        self.addCleanup(seen.insert, 0, 7)
        self.addCleanup(lambda: pick(seen[0]))

class OnceCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(pick, 7)

    def test_once(self):  # yes
        pass

class LeavingCase(unittest.TestCase):
    def setUp(self):
        self.addCleanup(pick, 7)
        self.skipTest('closed')

    def test_leaving(self):  # yes
        pass

class LeavingDownCase(unittest.TestCase):
    def setUp(self):
        self.skipTest('closed')

    def tearDown(self):
        pick(7)

    def test_leaving(self):  # no
        pass

class PartCase(unittest.TestCase):
    def test_parts(self):  # yes
        for n in (5, 7):
            with self.subTest(n=n):
                pick(n)

    def test_parts_miss(self):  # no
        for n in (5, 6):
            with self.subTest(n=n):
                pick(n)
""",
    "test_module.py": """
n = 8

def setUpModule():
    global n
    n = 7

class ModuleCase(unittest.TestCase):
    def test_module(self):  # yes
        pick(n)

    def test_module_miss(self):  # no
        pick(n + 1)
""",
}
SUITES["raises"] = """
class RaisesCase(unittest.TestCase):
    def test_call(self):  # yes
        self.assertRaises(ValueError, check, 7)

    def test_call_miss(self):  # no
        self.assertRaises(ValueError, check, 8)

    def test_block(self):  # yes
        with self.assertRaises(ValueError):
            check(7)

    def test_behind(self):  # no
        with self.assertRaises(ValueError):
            raise ValueError
            pick(7)

    def test_below(self):  # yes
        with self.assertRaises(LookupError):
            raise KeyError('x')
        pick(7)

    def test_other_type(self):  # no
        with self.assertRaises(KeyError):
            raise ValueError
        pick(7)

    def test_nothing_raised(self):  # no
        with self.assertRaises(ValueError):
            pick(8)
        pick(7)

    def test_caught(self):  # yes
        with self.assertRaises(ValueError) as caught:
            raise ValueError(7)
        pick(caught.exception.args[0])

def test_call():  # yes
    pytest.raises(ValueError, check, 7)

def test_block():  # yes
    with pytest.raises((KeyError, ValueError)):
        check(7)

def test_behind():  # no
    with pytest.raises(ValueError):
        raise ValueError
        pick(7)

def test_other_type():  # no
    with pytest.raises(KeyError):
        raise ValueError
    pick(7)

def test_nothing_raised():  # no
    with pytest.raises(ValueError):
        pick(8)
    pick(7)

def test_caught():  # yes
    with pytest.raises(ValueError) as caught:
        raise ValueError(7)
    pick(caught.value.args[0])
"""
SUITES["async"] = {
    "test_app.py": """
@pytest.mark.asyncio
async def test_marked():  # yes
    await later(7)

@pytest.mark.asyncio
async def test_marked_miss():  # no
    await later(8)

async def test_unmarked():  # no
    await later(7)

def test_started():  # yes
    asyncio.run(later(7))

def test_forgotten():  # no
    later(7)

class LoopCase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.n = 7

    async def test_loop(self):  # yes
        await later(self.n)

    async def test_loop_miss(self):  # no
        await later(self.n + 1)

class PlainCase(unittest.TestCase):
    async def test_plain(self):  # no
        await later(7)

class DownCase(unittest.IsolatedAsyncioTestCase):
    async def asyncTearDown(self):
        await later(7)

    async def test_down(self):  # yes
        pass

class CleanCase(unittest.IsolatedAsyncioTestCase):
    async def test_clean(self):  # yes
        self.addAsyncCleanup(later, 7)

@pytest.fixture
async def made():
    return 7

def test_not_awaited(made):  # no
    pick(made)
""",
    "test_module.py": """
pytestmark = pytest.mark.asyncio

async def test_marked_module():  # yes
    await later(7)
""",
}
SUITES["skips"] = {
    "test_app.py": """
@pytest.mark.skip
def test_mark():  # no
    pick(7)

@pytest.mark.skipif(True, reason='off')
def test_condition():  # no
    pick(7)

@pytest.mark.skipif(app.limit == 7, reason='off')
def test_condition_kept():  # yes
    pick(7)

@pytest.mark.skipif('True')
def test_text_condition():  # no
    pick(7)

@pytest.mark.skipif(False, True, reason='off')
def test_second_condition():  # no
    pick(7)

@pytest.mark.skipif(sys.platform == 'win32', reason='host')
def test_host():  # yes
    pick(7)

@pytest.mark.xfail
def test_expected():  # yes
    pick(7)

@pytest.mark.xfail(run=False)
def test_not_run():  # no
    pick(7)

def test_leaves():  # no
    pytest.skip('later')
    pick(7)

def test_leaves_late():  # yes
    pick(7)
    pytest.skip('later')

@pytest.fixture
def gate():
    pytest.skip('closed')

def test_gate(gate):  # no
    pick(7)

@unittest.skip('off')
def test_wrapped():  # no
    pick(7)

@pytest.mark.skip
class TestMarked:
    def test_in(self):  # no
        pick(7)

class PickyCase(unittest.TestCase):
    @unittest.skip('off')
    def test_skip(self):  # no
        pick(7)

    @unittest.skipIf(False, 'on')
    def test_skip_if(self):  # yes
        pick(7)

    @unittest.skipUnless(False, 'off')
    def test_skip_unless(self):  # no
        pick(7)

    @unittest.expectedFailure
    def test_expected(self):  # yes
        pick(7)
        self.fail()

    def test_leaves(self):  # no
        self.skipTest('later')
        pick(7)

    def test_raises(self):  # no
        raise unittest.SkipTest('later')
        pick(7)

class ClosedCase(unittest.TestCase):
    def setUp(self):
        self.skipTest('closed')

    def test_closed(self):  # no
        pick(7)

class SetupCase(unittest.TestCase):
    def setUp(self):
        pick(7)

    def test_open(self):  # yes
        pass

    @unittest.skip('off')
    def test_skipped(self):  # no
        pass

    @pytest.mark.skip
    def test_marked(self):  # no
        pass

@unittest.skip('off')
class OffCase(unittest.TestCase):
    def test_in(self):  # no
        pick(7)
""",
    "test_module.py": """
pytestmark = pytest.mark.skip

def test_in_module():  # no
    pick(7)
""",
    "test_left.py": """
pytest.skip('later', allow_module_level=True)

def test_in_left_module():  # no
    pick(7)
""",
}
SUITES["pytest hooks"] = {
    "test_app.py": """
class TestMethod:
    def setup_method(self):
        self.n = 7

    def test_method(self):  # yes
        pick(self.n)

class TestArgument:
    def setup_method(self, method):
        self.n = 7

    def test_argument(self):  # yes
        pick(self.n)

class TestClass:
    @classmethod
    def setup_class(cls):
        cls.n = 7

    def test_class(self):  # yes
        pick(self.n)

class TestLater:
    @classmethod
    def setup_class(cls):
        cls.n = 7

    def setup_method(self):
        self.n = 8

    def test_later(self):  # no
        pick(self.n)

class TestFresh:
    n = 8

    def test_first(self):
        self.n = 7

    def test_second(self):  # no
        pick(self.n)

class TestCamel:
    n = 8

    def setUp(self):
        self.n = 7

    def test_camel(self):  # no
        pick(self.n)

class TestBoth:
    def setup_method(self):
        self.n = 8

    def setup(self):
        self.n = 7

    def test_both(self):  # no
        pick(self.n)

class TestDown:
    def teardown_method(self):
        pick(7)

    def test_down(self):  # yes
        pass
""",
    "test_function.py": """
kept = {'n': 8}

def setup_function():
    kept['n'] = 7

def test_function():  # yes
    pick(kept['n'])
""",
    # The function hook is not used for methods.
    "test_function_miss.py": """
kept = {'n': 8}

def setup_function():
    kept['n'] = 7

class TestBound:
    def test_bound(self):  # no
        pick(kept['n'])
""",
    "test_module.py": """
def setup_module(module):
    module.n = 7

class TestBound:
    def test_bound(self):  # yes
        pick(n)
""",
    # Of the two spellings only the first one found is used.
    "test_camel.py": """
kept = {'n': 8}

def setUpModule():
    kept['n'] = 7

def test_camel():  # yes
    pick(kept['n'])
""",
    "test_camel_miss.py": """
kept = {'n': 8}

def setUpModule():
    pass

def setup_module():
    kept['n'] = 7

def test_camel():  # no
    pick(kept['n'])
""",
}
SUITES["runner hooks"] = {
    "conftest.py": """
collect_ignore = ['test_ignored.py']
pytest_plugins = ['store']

def pytest_addoption(parser):
    parser.addoption('--slow', action='store_true', default=False)

def pytest_collection_modifyitems(config, items):
    if not config.getoption('--slow'):
        for item in items:
            if 'slow' in item.keywords:
                item.add_marker(pytest.mark.skip(reason='slow'))
""",
    "store.py": """
import pytest

@pytest.fixture
def stored():
    return 7
""",
    "test_app.py": """
@pytest.mark.slow
def test_slow():  # no
    pick(7)

def test_quick():  # yes
    pick(7)

def test_plugin(stored):  # yes
    pick(stored)
""",
    "test_ignored.py": """
def test_ignored():  # no
    pick(7)
""",
    "test_rows.py": """
def pytest_generate_tests(metafunc):
    if 'n' in metafunc.fixturenames:
        metafunc.parametrize('n', [7])

def test_rows(n):  # yes
    pick(n)

def test_rows_miss(n):  # no
    pick(n + 1)
""",
    "test_replaced.py": """
@pytest.fixture
def n():
    return 7

def pytest_generate_tests(metafunc):
    if 'n' in metafunc.fixturenames:
        metafunc.parametrize('n', [8])

def test_replaced_value(n):  # no
    pick(n)

def test_another_fixture():  # yes
    pick(7)

class TestOwnRows:
    def pytest_generate_tests(self, metafunc):
        metafunc.parametrize('n', [8])

    def test_own_rows(self, n):  # no
        pick(n)
""",
}
SUITES["ignored files"] = {
    "conftest.py": """
collect_ignore_glob = ['*_old.py', 'kept/*']
""",
    "test_old.py": """
def test_old():  # no
    pick(7)
""",
    "kept/test_kept.py": """
def test_kept():  # no
    pick(7)
""",
    "test_new.py": """
def test_new():  # yes
    pick(7)
""",
}

SUITES["row marks"] = """
@pytest.fixture(params=[8, pytest.param(7, marks=[pytest.mark.skip(reason='later')])])
def listed(request):
    return request.param

@pytest.fixture(params=[8, pytest.param(7, marks=pytest.mark.skipif(True, reason='off'))])
def decided(request):
    return request.param

@pytest.fixture(params=[pytest.param(7, marks=pytest.mark.skipif(app.limit == 7, reason='off'))])
def allowed(request):
    return request.param

@pytest.fixture(params=[8, pytest.param(7, marks=pytest.mark.xfail(run=False))])
def never(request):
    return request.param

@pytest.fixture(params=[8, pytest.param(7, marks=pytest.mark.xfail)])
def expected(request):
    return request.param

@pytest.fixture(params=[pytest.param(7, marks=pytest.mark.skipif(sys.platform == 'win32'))])
def host(request):
    return request.param

def test_listed(listed):  # no
    pick(listed)

def test_decided(decided):  # no
    pick(decided)

def test_allowed(allowed):  # yes
    pick(allowed)

def test_never(never):  # no
    pick(never)

def test_expected(expected):  # yes
    pick(expected)

def test_host(host):  # yes
    pick(host)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=[pytest.mark.slow, pytest.mark.skip])])
def test_second_mark(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=(pytest.mark.skip(reason='later'),))])
def test_tuple_of_marks(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=pytest.mark.skipif(condition=True))])
def test_condition_by_name(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=pytest.mark.skipif(False, True))])
def test_second_condition(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=pytest.mark.skipif)])
def test_without_condition(n):  # no
    pick(n)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=pytest.mark.xfail(False, run=False))])
def test_other_condition(n):  # yes
    pick(n)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=pytest.mark.slow)])
def test_own_mark(n):  # yes
    pick(n)

@pytest.mark.parametrize('m', [pytest.param(1, marks=pytest.mark.skip), 0])
@pytest.mark.parametrize('n', [7, 8])
def test_skip_in_one_of_two_tables(m, n):  # yes
    pick(n + m)

@pytest.mark.parametrize('m', [pytest.param(1, marks=pytest.mark.skip), 0])
@pytest.mark.parametrize('n', [6, 8])
def test_sum_only_in_a_skipped_row(m, n):  # no
    pick(n + m)
"""
SUITES["expected failures"] = """
def test_must_pass():  # yes
    if app.oven():
        raise KeyError('oven')
    pick(7)

@pytest.mark.xfail(raises=KeyError)
def test_may_fail():  # no
    if app.oven():
        raise KeyError('oven')
    pick(7)

@pytest.mark.xfail(False, reason='off')
def test_condition_is_false():  # yes
    if app.oven():
        raise KeyError('oven')
    pick(7)

@pytest.mark.parametrize('n', [8, pytest.param(7, marks=pytest.mark.xfail)])
def test_row_may_fail(n):  # no
    if app.oven():
        raise KeyError('oven')
    pick(n)

class FailingCase(unittest.TestCase):
    @unittest.expectedFailure
    def test_failure(self):  # no
        if app.oven():
            raise KeyError('oven')
        pick(7)
"""
SUITES["collection"] = {
    "test_app.py": """
class ClosedCase(unittest.TestCase):
    __test__ = False

    def test_closed(self):  # no
        pick(7)

class OffCase(unittest.TestCase):
    __test__ = False

    def test_off(self):  # yes
        pick(7)

class HeirCase(OffCase):
    def test_heir(self):  # no
        pick(7)

class AgainCase(OffCase):
    __test__ = True

    def test_again(self):  # yes
        pick(7)

class Shelf:
    def test_shelf(self):  # yes
        pick(7)

TestShelf = Shelf

class Crate:
    def test_crate(self):  # no
        pick(7)

class TestOuter:
    class TestInner:
        def test_inner(self):  # yes
            pick(7)

    class Inner:
        def test_hidden(self):  # no
            pick(7)

class OuterCase(unittest.TestCase):
    class TestInner:
        def test_nested(self):  # no
            pick(7)

def test_flag():  # no
    pick(7)

test_flag.__test__ = False

@pytest.fixture
def test_value():  # no
    pick(7)
""",
    "test_module.py": """
__test__ = False

def test_in():  # no
    pick(7)
""",
}
SUITES["request members"] = """
@pytest.fixture
def raised(request):
    request.cls.n = 7

@pytest.fixture
def lowered(request):
    request.instance.n = 8

@pytest.fixture(scope='class')
def raised_once(request):
    request.cls.n = 7

@pytest.fixture
def near(request):
    return request.module.size

size = 7

def test_module(near):  # yes
    pick(near)

@pytest.mark.usefixtures('raised')
class TestRaised:
    n = 8

    def test_raised(self):  # yes
        pick(self.n)

@pytest.mark.usefixtures('lowered')
class TestLowered:
    n = 7

    def test_lowered(self):  # no
        pick(self.n)

@pytest.mark.usefixtures('raised_once')
class OnceCase(unittest.TestCase):
    n = 8

    def test_raised_once(self):  # yes
        pick(self.n)

@pytest.fixture
def owner(request):
    return 8 if request.cls is None else 7

def test_without_class(owner):  # no
    pick(owner)

class TestWith:
    def test_with_class(self, owner):  # yes
        pick(owner)
"""

# Tests that arrive while the producer abstains, and tests that arrive and are cleared all the same.
PROOF_DEFECTS = {
    "a definition is only followed in its own file": [
        "owner in another file: shared.py::Shared.test_size"
    ],
    "a skip inside the program ends the trace before teardown": [
        "teardown: test_app.py::test_left_early",
        "teardown: test_app.py::test_gate",
        "unittest hooks: test_app.py::DownCase.test_down_after_skip",
        "unittest hooks: test_app.py::LeavingCase.test_leaving",
    ],
    "a stored environment variable is not tracked": ["monkeypatch: test_app.py::test_environment"],
    "cleanups of a unittest class are not followed": [
        "unittest hooks: test_app.py::OnceCase.test_once"
    ],
    "rows made by a runner hook are not followed": ["runner hooks: test_rows.py::test_rows"],
}
AVOIDANCE_DEFECTS = {}


def files(suite):
    """The marked sources of a suite by path, the shared program included."""
    parts = SUITES[suite]
    parts = {"test_app.py": parts} if isinstance(parts, str) else parts
    out = {"app.py": APP} | parts
    for path in out:
        name = path.rpartition("/")[2]
        if name.startswith("test_"):
            out[path] = HEAD + "\n" + out[path]
        elif name == "conftest.py":
            out[path] = "import pytest\n\nimport app\n\n" + out[path]
    return out


def noted(text):
    """Qualified name and expectation of every noted definition."""
    lines = {i: line for i, line in enumerate(text.split("\n"), 1) if NOTE.search(line)}

    def visit(body, prefix):
        for node in body:
            if isinstance(node, ast.If):
                yield from visit(node.body, prefix)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if node.lineno in lines:
                    yield prefix + node.name, lines.pop(node.lineno).endswith("yes")
                if isinstance(node, ast.ClassDef):
                    yield from visit(node.body, f"{prefix}{node.name}.")

    yield from visit(ast.parse(EDIT.sub(r"\1", text)).body, "")
    assert not lines


def cases(known, wanted):
    """One case for the definitions of a suite that hold and one for every known defect."""
    out, left = [], {name: reason for reason, names in known.items() for name in names}
    for suite in SUITES:
        sound = []
        for path, text in files(suite).items():
            for qual, expected in noted(text):
                name = f"{suite}: {path}::{qual}"
                if name in left:
                    flaw = pytest.mark.xfail(strict=True, reason=left.pop(name))
                    out.append(pytest.param(suite, [(path, qual, expected)], id=name, marks=flaw))
                elif expected in wanted:
                    sound.append((path, qual, expected))
        out.append(pytest.param(suite, sound, id=suite))
    assert not left
    return out


@pytest.fixture(scope="module")
def prepare():
    """Both revisions of a suite, parsed once, and the lines that hold its edit."""
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        from scripts.operation_harness import worlds

        @cache
        def run(suite):
            marked = {path: NOTE.sub("", text) for path, text in files(suite).items()}
            lines = {
                (path, i)
                for path, text in marked.items()
                for i, line in enumerate(text.split("\n"), 1)
                if EDIT.search(line)
            }
            sides = [{p: EDIT.sub(rf"\{i}", text) for p, text in marked.items()} for i in (1, 2)]
            return worlds(*sides), lines

        yield run


@pytest.mark.parametrize(("suite", "rows"), cases(PROOF_DEFECTS, (True, False)))
def test_a_proof_needs_the_delivery_of_the_runner(prepare, suite, rows):
    from scripts.operation_harness import prove

    pair, lines = prepare(suite)
    wrong = {}
    for path, qual, expected in rows:
        proof, reason = prove(pair, path, qual)
        if expected != (proof is not None):
            wrong[path, qual] = reason or "proved"
        for side in ("base", "head") if proof else ():
            ends = [end.mark for end in proof[side].values() if end.outcome == "reached"]
            if not ends or not {(mark.path, mark.span[0]) for mark in ends} <= lines:
                wrong[path, qual] = f"{side} arrives somewhere else"
    assert not wrong


@pytest.mark.parametrize(("suite", "rows"), cases(AVOIDANCE_DEFECTS, (True,)))
def test_a_test_that_meets_the_edit_is_never_cleared(prepare, suite, rows):
    from scripts.operation_bypass import clear

    pair, _ = prepare(suite)
    cleared = [f"{path}::{qual}" for path, qual, _ in rows if not clear(pair, path, qual).failed]
    assert not cleared


# The number of tests that the runner creates from one definition.
COUNTS = {
    "names: test_app.py::test_plain": 1,
    "owners: test_app.py::Rows.test_row": 2,
    "rows: test_app.py::test_last_row": 3,
    "rows: test_app.py::test_product": 4,
    "class rows: test_app.py::TestRows.test_both": 2,
    "module rows: test_app.py::TestIn.test_in": 2,
    "fixture rows: test_app.py::test_row": 2,
    "fixture rows: test_app.py::test_product": 4,
    "fixture rows: test_app.py::test_needed_row": 2,
    "fixture rows: test_app.py::test_direct_row": 1,
}


def test_every_row_of_a_definition_is_counted(prepare):
    from scripts.operation_harness import trace

    found = {}
    for name in COUNTS:
        suite, target = name.split(": ")
        found[name] = [trace(world, *target.split("::")).rows for world in prepare(suite)[0]]
    assert found == {name: [count, count] for name, count in COUNTS.items()}


HELD = "collection", "undecided skip condition is false"


@pytest.mark.parametrize(
    ("name", "held"),
    [
        ("skips: test_app.py::test_host", True),
        ("rows: test_app.py::test_param_host", True),
        ("row marks: test_app.py::test_host", True),
        ("skips: test_app.py::test_condition_kept", False),
        ("row marks: test_app.py::test_allowed", False),
    ],
)
def test_an_undecided_skip_condition_is_an_assumption(prepare, name, held):
    from scripts.operation_harness import prove

    suite, target = name.split(": ")
    proof, reason = prove(prepare(suite)[0], *target.split("::"))
    assert proof, reason
    assert {HELD in end.assumed for side in ("base", "head") for end in proof[side].values()} == {
        held
    }


ROWS = "@pytest.mark.parametrize('n', SIZES)\ndef test_it(n):\n    pick(n)\n"
PLAIN = "def test_it():\n    pick(8)\n"
# pytest reads the edit while it collects the file, before it knows the rows and the marks. The
# row of the proof and the number of rows in each revision, or nothing when one of them leaves
# the test out.
EARLY = {
    "value in a table": ("SIZES = [5, «7|6»]\n\n" + ROWS, (0, 2, 2)),
    "longer table": ("SIZES = [5, 6«|, 7»]\n\n" + ROWS, (0, 2, 3)),
    "last row skipped": (
        "SIZES = [5, pytest.param(7«|, marks=pytest.mark.skip»)]\n\n" + ROWS,
        (0, 2, 2),
    ),
    "first row skipped": (
        "SIZES = [pytest.param(5«|, marks=pytest.mark.skip»), 7]\n\n" + ROWS,
        (1, 2, 2),
    ),
    "every row skipped": (
        "SIZES = [pytest.param(5«|, marks=pytest.mark.skip»)]\n\n" + ROWS,
        None,
    ),
    "empty table": ("SIZES = [«5|»]\n\n" + ROWS, None),
    "mark of the file": ("pytestmark = «pytest.mark.slow|pytest.mark.skip»\n\n" + PLAIN, None),
    "one of two marks": ("pytestmark = [pytest.mark.slow«|, pytest.mark.skip»]\n\n" + PLAIN, None),
    "mark with a reason": ("@pytest.mark.«slow|skip»(reason='off')\n" + PLAIN, None),
    "mark by name": (
        "closed = pytest.mark.«slow|skip»(reason='off')\n\n@closed\n" + PLAIN,
        None,
    ),
    "mark that does not run": ("@pytest.mark.xfail(run=«True|False»)\n" + PLAIN, None),
    "true condition": (
        "size = «1|2»\n\n@pytest.mark.skipif(size > 1, reason='off')\n" + PLAIN,
        None,
    ),
    "false condition": (
        "size = «1|2»\n\n@pytest.mark.skipif(size > 2, reason='off')\n" + PLAIN,
        (0, 1, 1),
    ),
    "coroutine without a runner": (
        "pytestmark = pytest.mark.«asyncio|slow»\n\nasync " + PLAIN,
        None,
    ),
    "coroutine with another runner": (
        "pytestmark = pytest.mark.«asyncio|anyio»\n\nasync " + PLAIN,
        (0, 1, 1),
    ),
}


EARLY_DEFECTS = {"first row skipped": "no later row is tried once the first one is skipped"}


@pytest.mark.parametrize(
    "name",
    [
        pytest.param(name, marks=pytest.mark.xfail(strict=True, reason=EARLY_DEFECTS[name]))
        if name in EARLY_DEFECTS
        else name
        for name in EARLY
    ],
)
@pytest.mark.parametrize("way", [(1, 2), (2, 1)], ids=["forward", "backward"])
def test_an_edit_read_at_collection_needs_a_row_that_runs(prepare, name, way):
    from scripts.operation_harness import prove, worlds
    from scripts.operation_record import digest, reach

    text, wanted = EARLY[name]
    app = EDIT.sub(r"\1", APP)
    pair = [{"app.py": app, "test_app.py": HEAD + "\n" + EDIT.sub(rf"\{i}", text)} for i in way]
    proof, reason = prove(worlds(*pair), "test_app.py", "test_it")
    if wanted is None:
        assert proof is None
    else:
        assert proof, reason
        record = reach([*map(digest, pair)], "test_app.py::test_it", proof)
        assert (record["row"], record["rows"]) == (wanted[0], wanted[way[0]])

"""Source-only controls for the extra exclusion gate. The target files are inert."""

import sys
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import (  # noqa: E402
    check_prism,
    cross_file_check,
    cross_file_state,
    evaluate_metaclass_flow,
    metaclass_avoid_check,
)

MODULE = "tests/test_shelf.py"
SID = MODULE + "::test_shelf"
APP = """BOOKS = ['atlas']
def cost(n): return n * {}
def charge(n): return n if BOOKS else cost(n)
"""
TEST = """import archive
def test_shelf(): assert archive.charge(1)
"""
SAME = [
    "import unittest\nclass Cart(unittest.TestCase):\n    def runTest(self): archive.BOOKS.clear()",
    "def setup(): archive.BOOKS.clear()\ndef test_other(): pass",
    "def __getattr__(name):\n    archive.BOOKS.clear()\n    raise AttributeError(name)",
    "def test_peer():\n    rows = archive.BOOKS\n    rows *= 0",
]
OTHER = [
    "def test_peer():\n    rows=archive.BOOKS\n    tab=rows\n    tab += [1]",
    "type Maybe = archive.BOOKS.clear()",
    "def register(fn): archive.BOOKS.clear(); return fn\n@register\ndef hidden(): pass",
    "def test_peer():\n    refs=[archive.BOOKS]\n    refs[0].clear()",
    "def test_peer():\n    refs={'k':archive.BOOKS}\n    saved=refs['k']\n    saved.pop()",
    "def test_peer():\n    from abc import Sized\n    Sized.register(int)",
    "import pytest\n@pytest.fixture(scope='session')\ndef rest(): return archive.BOOKS",
    "def waiting():\n    saved=archive.BOOKS\n    yield 3\n    saved.clear()",
    "class Model:\n    def __getattribute__(self, name): archive.BOOKS.clear()",
    "class Base:\n    def __init_subclass__(cls): archive.BOOKS.clear()\nclass Child(Base): pass",
    "class T:\n    def __init__(self): archive.BOOKS.clear()\nclass C(T):pass\nC()",
    "def test_peer():\n    refs=(archive.BOOKS,)\n    x,=refs\n    x *= 0",
    "def test_peer():\n    rows=archive.BOOKS\n    yield 0; rows.clear()",
    "def test_peer():\n    write=archive.BOOKS.clear\n    write()",
    "from builtins import setattr as write\nwrite(archive, 'BOOKS', [])",
    "from atexit import register as at_end\nat_end(print, 'done')",
    "from abc import Sized\nbook=Sized.register\nbook(int)",
    "def test_peer():\n    mutate=setattr\n    mutate(archive,'BOOKS',[])",
    "def test_peer():\n    archive.BOOKS.clear()",
    "def test_peer():\n    rows=archive.BOOKS\n    rows[0]='x'",
    "class Vault:\n    def __get__(self,obj,owner): archive.BOOKS.clear()",
    "def staticmethod(fn): archive.BOOKS.clear(); return fn\n@staticmethod\ndef stub(): pass",
    "def test_peer():\n    yield from archive.BOOKS",
    "def test_peer():\n    rows=[]\n    from archive import BOOKS as rows\n    rows *= 0",
    "def test_peer():\n    rows=[]\n    match archive.BOOKS:\n        case rows: rows.clear()",
    "pytest_plugins=['danger']",
    (
        "def test_peer():\n    if False: return\n"
        "    try: q=archive.BOOKS\n    except Exception: return\n    q *= 0"
    ),
    (
        "def test_peer():\n    def nested():\n"
        "        local=archive.BOOKS\n        local.clear()\n    nested()"
    ),
]


def inputs(tail="", side=None, add=None):
    files = {}
    for phase, edit in (("base", 2), ("head", 3)):
        use = side is None or phase == side
        parts = {
            "archive.py": APP.format(edit),
            MODULE: TEST + (tail if use else "") + "\n",
            "pyproject.toml": '[project]\nname = "archive"\n',
        }
        if use and add:
            parts.update(add)
        files[phase] = parts
    runner = check_prism.authored_runner(
        SimpleNamespace(**{k: SimpleNamespace(files=v) for k, v in files.items()})
    )
    capture = {}
    for phase, items in files.items():
        capture[phase] = dict(
            tree=runner["revisions"][phase]["receipt"]["tree"],
            texts={p: v for p, v in items.items() if "/" not in p},
        )
        files[phase] = {p: v for p, v in items.items() if p.endswith(".py")}
    return files["base"], files["head"], capture, SID


@pytest.mark.parametrize("tail", SAME)
def test_confirmed_parent_gap(tail):
    base, head, config, sid = inputs(tail)
    row = dict(
        tests=[sid],
        direct=[],
        parent=[sid],
        evidence={sid: "conservative"},
        protected=[sid],
        withdrawn=[],
        settings=config,
    )
    record = evaluate_metaclass_flow.ask((base, head, row, (sid,)))[sid]["record"]
    assert record["claim"] == "avoid"
    assert metaclass_avoid_check.check(base, head, record) is None
    isolation = cross_file_state.Session(base, head, config).study(record)["record"]
    assert isolation is not None
    assert cross_file_check.check(base, head, config, record, isolation) is None
    from scripts.isolation_guard import review

    assert not review(base, head, config, sid)["accepted"]


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize("tail", SAME + OTHER)
def test_bilateral_veto(tail, side):
    from scripts import isolation_guard as g
    from scripts import isolation_guard_check as checker

    given = inputs(tail, side)
    answer = g.review(*given)
    assert answer["accepted"] is False and answer["record"] is None
    assert side in answer["reason"]
    with pytest.raises(ValueError):
        checker.reconstruct(*given)


@pytest.mark.parametrize(
    "tail",
    [
        "",
        "class Plain: pass",
        (
            "import pytest\n@pytest.mark.parametrize('arg',['(' + ','.join(['a','b']) + ')'])"
            "\ndef test_more(arg): pass"
        ),
        "def test_other():\n    local=[1]\n    local*=0",
        "def test_other():\n    local=[]\n    local.append(1)",
        "def test_other():\n    count=3\n    count+=1",
        "class Form:\n    def setup_label(self): pass",
        "import pytest\n@pytest.fixture\ndef resource():\n    yield 2",
        "def test_other():\n    message = 'setup() and runTest'\n    assert message",
        "def test_other():\n    def own(): return 3\n    return own()",
    ],
)
def test_safe_scope(tail):
    from scripts import isolation_guard as g
    from scripts import isolation_guard_check as checker

    given = inputs(tail)
    answer = g.review(*given)
    assert answer["accepted"], answer
    assert answer["record"] == checker.reconstruct(*given)
    assert answer == g.review(dict(reversed(given[0].items())), *given[1:])


@pytest.mark.parametrize(
    "add",
    [
        {
            "tests/conftest.py": (
                "import pytest, archive\n@pytest.fixture(autouse=True)\n"
                "def broad(): archive.BOOKS.clear()"
            )
        },
        {"tests/conftest.py": "import archive\narchive.BOOKS=['overridden']"},
        {"setup.py": "from setuptools import setup\nsetup(package_dir={'':'other'})"},
        {"setup.py": "from setuptools import setup\nsetup(entry_points={'pytest11':['x=m']})"},
        {"tests/test_b.py": "import archive\n" + SAME[-1]},
        {"tests/test_b.py": "from mod import *"},
        {"another/archive.py": "BOOKS=[]"},
        {"pytest.ini": "[pytest]\naddopts = --cov=archive"},
        {"setup.cfg": "[coverage:run]\nplugins = hidden"},
        {"pyproject.toml": '[tool.coverage.run]\nplugins=["unknown"]'},
        {"pyproject.toml": '[tool.setuptools]\npackage-dir={""="another"}'},
        {"pyproject.toml": '[project.entry-points.pytest11]\nrunner="danger"'},
        {".coveragerc": "[run]\nplugins=other"},
        {"tox.ini": "[tox]\nenvlist=py312\n[testenv]\ncommands=pytest"},
        {"extra.py": "def test_shelf(): pass\n" + "x=1\n" * 100000},
    ],
)
def test_settings_and_scope(add):
    from scripts import isolation_guard as g

    assert not g.review(*inputs(add=add))["accepted"]


@pytest.mark.parametrize(
    "name", ["root", "tree", "missing", "bytes", "settings", "unknown", "truncated"]
)
def test_detached(name):
    from scripts import isolation_guard as g

    base, head, capture, sid = inputs()
    if name == "root":
        capture["head"]["tree"]["sha"] = "0" * 40
    if name == "tree":
        capture["head"]["tree"]["tree"].pop()
    if name == "missing":
        del base["archive.py"]
    if name == "bytes":
        head[MODULE] += "# changed\n"
    if name == "settings":
        capture["base"]["texts"].pop("pyproject.toml")
    if name == "unknown":
        sid += "x"
    if name == "truncated":
        capture["base"]["tree"]["truncated"] = True
    assert not g.review(base, head, capture, sid)["accepted"]


def test_forgery_and_check_failure(monkeypatch):
    from scripts import isolation_guard as g
    from scripts import isolation_guard_check as checker

    given = inputs()
    original = g.propose(*given)
    assert g.review(*given)["accepted"]
    for mode in ("extra", "omit", "wrong", "mixed", "span", "test", "bool"):
        bad = deepcopy(original)
        if mode == "extra":
            bad["forged"] = 1
        if mode == "omit":
            del bad["head"]
        if mode == "wrong":
            bad["head"]["source"] = "x"
        if mode == "mixed":
            bad["base"] = bad["head"]
        if mode == "span":
            bad["base"]["site"][0] += 1
        if mode == "test":
            bad["test"] = "forged"
        if mode == "bool":
            bad["head"]["site"][1] = False
        with pytest.raises(ValueError):
            checker.confirm(*given, bad)
        with monkeypatch.context() as ctx:
            ctx.setattr(g, "propose", lambda *a, bad=bad: bad)
            assert not g.review(*given)["accepted"]

    def fail(*a):
        raise TimeoutError("budget")

    for reply in (None, True, False, "", {}, [], 1):
        monkeypatch.setattr(checker, "confirm", lambda *a, reply=reply: reply)
        assert not g.review(*given)["accepted"]
    monkeypatch.setattr(checker, "confirm", fail)
    assert not g.review(*given)["accepted"]


def test_only_plain_assignment_in_sibling_can_defer_to_prior_disjointness():
    from scripts import isolation_guard as g

    target = "import archive\ndef test_peer():\n    archive.flag = []"
    given = inputs(add={"tests/test_peer.py": target})
    expected = [["tests/test_peer.py", 3, "flag"]]
    review = g.review(*given)
    assert review["accepted"]
    assert review["record"]["base"]["deferred"] == expected
    assert review["record"]["head"]["deferred"] == expected
    assert not g.review(*inputs(target))["accepted"]
    assert not g.review(*inputs(add={"tests/test_peer.py": target.replace("[]", "archive.BOOKS")}))[
        "accepted"
    ]
    assert not g.review(*inputs(add={"tests/test_peer.py": target.replace("test_peer", "helper")}))[
        "accepted"
    ]


@pytest.mark.parametrize(
    "add",
    [
        {"one.py": "import two", "two.py": "import one"},
        {"tests/test_b.py": "import archive\ngetattr(archive.BOOKS,'clear')()"},
        {"tests/test_b.py": "import archive\nrun=vars(archive)['BOOKS'].clear"},
        {
            "tests/test_b.py": (
                "import archive\nfrom builtins import getattr as x\nx(archive.BOOKS, 'clear')()"
            )
        },
        {"tests/test_b.py": "import archive\nfrom decimal import *"},
    ],
)
def test_ambiguous_lookup_and_import(add):
    from scripts import isolation_guard as g
    from scripts import isolation_guard_check as checker

    given = inputs(add=add)
    assert not g.review(*given)["accepted"]
    with pytest.raises(ValueError):
        checker.reconstruct(*given)


def test_campaign_smoke():
    from scripts import isolation_guard_campaign as c

    seen = set()
    for sample in c.examples("development", minimal=True):
        assert sample.family not in seen
        seen.add(sample.family)
        given = sample.capture()
        assert c.measure(given) == (sample.safe,) * 3, sample.family
    assert len(seen) >= 20
    with pytest.raises(ValueError):
        c.examples("unregistered")


@pytest.mark.parametrize(
    "trigger",
    [
        "def test_peer(): del archive.BOOKS[0]",
        "def test_peer(): archive.BOOKS[0] = 1",
        "def test_peer():\n    rows: list=archive.BOOKS\n    rows[0] = 1",
        "def test_peer():\n    source=archive\n    source.BOOKS = []",
        "class TestWorker:\n    @property\n    def __test__(self): return archive.charge(1)",
        "class TestWorker:\n    def teardown_class(cls): reset()",
        "class TestWorker:\n    def setup_method(self): reset()",
        "import unittest\nclass Cart(unittest.TestCase):\n    def run(self,result): reset()",
        "from runner import pytest_plugins",
        "from runner import pytest_runtest_setup",
        "from pytest import mark\n@mark.parametrize('f', [reset])\ndef test_more(f): f()",
        "from pytest import mark\n@mark.parametrize('n',[1],ids=reset)\ndef test_more(n): pass",
        "import archive\nclass Box:\n    def __init__(self): archive.charge(1)",
        "import atexit\nregister=atexit.register",
        (
            "import pytest\n@pytest.fixture\ndef shared():\n"
            "    saved=archive.BOOKS\n    yield 0; assert saved"
        ),
    ],
)
def test_implicit_effects(trigger):
    from scripts import isolation_guard as g
    from scripts import isolation_guard_check as checker

    given = inputs("def reset(): return 1\n" + trigger)
    assert g.review(*given)["accepted"] is False
    with pytest.raises(ValueError):
        checker.reconstruct(*given)


def test_parameter_reference_requires_plain_enum_data():
    from scripts import isolation_guard as guard

    decorator = "import pytest\n@pytest.mark.parametrize('elem',[{}])\ndef test_other(elem): pass"
    assert not guard.review(*inputs(decorator.format("archive.charge")))["accepted"]
    module = "from enum import Enum\nclass Kind(Enum):\n    BOOK=1"
    given = inputs(
        "from catalog import Kind\n" + decorator.format("Kind.BOOK"), add={"catalog.py": module}
    )
    assert guard.review(*given)["accepted"]

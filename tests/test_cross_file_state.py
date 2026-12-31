"""The producer of milestone 100. Every project here is text that never runs."""

import ast
import copy
import re
import sys
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "tests"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from test_protection_counterexamples import KEPT, listing  # noqa: E402

from scripts import cross_file_state as state  # noqa: E402
from scripts import metaclass_avoid_check  # noqa: E402
from scripts.cross_file_faults import Growing  # noqa: E402
from scripts.cross_file_refusals import Refusals, outside  # noqa: E402
from scripts.evaluate_metaclass_flow import ask  # noqa: E402

TEST = "tests/test_a.py::test_a"
LIB = """\
FLAG = False
ITEMS = []
def changed(n): return n * {}
def run(n): return changed(n) if FLAG else n
def scan(n): return changed(n) if ITEMS else n
"""
TESTED = "import lib\ndef test_a(): assert lib.run(1)\n"
SCANNED = "import lib\ndef test_a(): assert lib.scan(1)\n"
RESTORING = """\
import lib
def test_b():
    old = lib.FLAG
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = old
"""
CATCHING = """\
def test_b():
    lib.FLAG = True
    try: lib.run(1)
    except {}: pass
    lib.FLAG = False
"""
QUIET = "def test_b(): assert True\n"


def freeze(files):
    return tuple(sorted(files.items()))


@cache
def change(files):
    """Both revisions, their capture and the confirmed proof of the test."""
    given = dict(capture={})
    for side, number in (("base", 2), ("head", 3)):
        whole = {"pyproject.toml": '[project]\nname = "shop"\n', "lib.py": LIB} | dict(files)
        whole["lib.py"] = whole["lib.py"].format(number)
        given[side] = {p: t for p, t in whole.items() if p.endswith(".py")}
        texts = {p: t for p, t in whole.items() if p in KEPT or "/" not in p and p[-3:] == ".py"}
        given["capture"][side] = dict(texts=texts, tree=listing(whole, {}))
    inputs = dict(tests=[TEST], direct=[], parent=[TEST], evidence={TEST: "conservative"})
    inputs |= dict(protected=[TEST], withdrawn=[], settings=given["capture"])
    record = ask((given["base"], given["head"], inputs, (TEST,)))[TEST]["record"]
    assert record["claim"] == "avoid"
    assert metaclass_avoid_check.check(given["base"], given["head"], record) is None
    return given, record


def prepared(a=TESTED, **files):
    names = dict(b="tests/test_b.py", c="tests/test_c.py", conf="tests/conftest.py")
    files = {names.get(k, k if "/" in k else f"{k}.py"): text for k, text in files.items()}
    given, record = change(freeze({"tests/test_a.py": a} | files))
    return copy.deepcopy(given), copy.deepcopy(record)


def answer(a=TESTED, **files):
    given, record = prepared(a, **files)
    return state.Session(**given).study(record)


def reasons(found):
    assert found["record"] is None
    return " / ".join(row[3] for row in found["open"])


# The record


def test_a_record_names_every_file_and_both_revisions():
    given, proof = prepared(b=RESTORING, conf="")
    session = state.Session(**given)
    found = session.study(proof)
    record = found["record"]
    assert found["open"] == []
    assert found["effects"]["head"] == {"tests/test_b.py": "restored"}
    assert record.keys() == {"version", "test", "proof", "base", "head"}
    assert (record["version"], record["test"]) == (state.VERSION, TEST)
    assert record["proof"] == state.canonical(proof)
    for side in state.SIDES:
        assert record[side]["source"] == proof[side]["source"]
        assert record[side]["patterns"] == ["*_test.py", "test_*.py"]
        assert record[side]["collected"] == [
            "tests/conftest.py",
            "tests/test_a.py",
            "tests/test_b.py",
        ]
        assert record[side]["collection"] == ["lib.py", *record[side]["collected"]]
        assert record[side]["neighbors"] == [
            dict(path="tests/test_b.py", effect="restored", restored=["FLAG"])
        ]
    assert record["base"]["source"] != record["head"]["source"]
    assert session.modules()["head"] == dict(tests=2, collected=3, collection=4)
    counts = session.counts()
    assert (
        list(counts) == "summaries hits relevant unrelated restorations faults steps limits".split()
    )
    assert all(type(n) is int for n in counts.values())
    assert counts["restorations"] >= 2 and counts["faults"] >= 2


@pytest.mark.parametrize(
    "text, effect",
    [
        (QUIET, "none"),
        ("import lib\ndef test_b(): assert lib.run(2)\n", "none"),
        ("SEEN = []\ndef test_b(): SEEN.append(1)\n", "unrelated"),
    ],
)
def test_a_neighbor_that_leaves_the_places_alone(text, effect):
    found = answer(b=text)
    assert found["record"] is not None
    assert found["effects"]["base"] == {"tests/test_b.py": effect}


def test_a_test_without_neighbors_needs_nothing_else():
    given, proof = prepared()
    session = state.Session(**given)
    record = session.study(proof)["record"]
    assert record["head"]["neighbors"] == []
    assert session.counts()["steps"] == 0


def test_the_same_inputs_give_the_same_record_in_any_order():
    given, proof = prepared(b=RESTORING, c=QUIET)
    first = state.Session(**given)
    one = [first.study(proof), first.study(proof)]
    mixed = {side: dict(reversed(given[side].items())) for side in state.SIDES}
    two = state.Session(capture=given["capture"], **mixed).study(proof)
    assert one[0] == one[1] == two
    assert first.counts()["hits"] == first.counts()["summaries"] > 0


def test_no_answer_is_kept_for_another_proof():
    """The caches have to hold what their keys name. An address alone can be used again."""
    side = state.Session(**prepared(b=RESTORING)[0]).sides["base"]
    names, asked = side.names("tests/test_b.py"), []
    names.search = lambda company, roots: asked.append(1) or (str(len(asked)), False)
    for number in range(1, 200):  # each company is gone before the next one is made
        assert names.touches([type("Company", (), {})()], "test_b", []) == (str(number), False)


def test_no_answer_is_kept_for_another_project():
    assert answer(b=RESTORING)["record"] is not None
    assert "changes" in reasons(answer(b="import lib\nlib.FLAG = True\n" + QUIET))
    assert answer(b=RESTORING)["record"] is not None


# Damaged inputs


def test_another_snapshot_is_an_error():
    given, proof = prepared(b=QUIET)
    given["head"]["tests/test_b.py"] += "\n"
    session = state.Session(**given)
    assert "is not the file of the tree" in reasons_of(session, proof)
    proof["head"]["source"] = "0" * 64
    with pytest.raises(ValueError):
        state.Session(**prepared(b=QUIET)[0]).study(proof)


def reasons_of(session, proof):
    proof = proof | {"head": proof["head"] | {"source": state.digest(dict(session.files["head"]))}}
    return reasons(session.study(proof))


def test_the_tree_has_to_be_complete():
    given, proof = prepared(b=QUIET)
    given["capture"]["head"]["tree"]["truncated"] = True
    assert reasons(state.Session(**given).study(proof))


def test_a_test_file_that_only_the_tree_has():
    given, proof = prepared(b=QUIET, c=QUIET)
    for side in state.SIDES:
        del given[side]["tests/test_c.py"]
        proof[side]["source"] = state.digest(given[side])
    assert "tests/test_c.py is not captured" in reasons(state.Session(**given).study(proof))


@pytest.mark.parametrize("side", state.SIDES)
def test_missing_settings(side):
    given, proof = prepared(b=QUIET)
    given["capture"][side] = None
    found = state.Session(**given)
    assert "settings" in reasons(found.study(proof))
    assert found.modules() is None


@pytest.mark.parametrize(
    "line, good",
    [
        ('python_classes = "Test* Test"', True),
        ('python_functions = "test_*"', True),
        ('python_functions = "test check"', False),
        ('python_files = "check_*.py"', None),
    ],
)
def test_settings_of_the_collection(line, good):
    given, proof = prepared(b=QUIET)
    for side in state.SIDES:
        whole = dict(given[side])
        text = f'[project]\nname = "shop"\n[tool.pytest.ini_options]\n{line}\n'
        whole["pyproject.toml"] = text
        kept = {p: t for p, t in whole.items() if p in KEPT or "/" not in p and p[-3:] == ".py"}
        given["capture"][side] = dict(texts=kept, tree=listing(whole, {}))
    found = state.Session(**given).study(proof)
    if good is False:
        assert "another setting" in reasons(found)
    else:
        assert found["record"] is not None
        count = len(found["record"]["base"]["collected"])
        assert count == (2 if good else 0)


# Imports


def test_an_import_cycle_needs_a_package_above_it():
    ring = dict(one="import two\nA = 1\n", two="import one\nB = 1\n")
    assert "import cycle" in reasons(
        answer(a="import lib, one\n" + TESTED, b="import two\n" + QUIET, **ring)
    )
    package = {"shop/__init__.py": "from shop import one\n"}
    package |= {
        "shop/one.py": "from shop import two\nA = 1\n",
        "shop/two.py": "import shop.one\nB = 1\n",
    }
    found = answer(a="import lib, shop\n" + TESTED, b="import shop.two\n" + QUIET, **package)
    assert found["record"] is not None


def test_members_of_a_package_that_only_the_neighbor_loads():
    package = {"shop/__init__.py": "", "shop/mode.py": "A = 1\n"}
    good = answer(a="import lib, shop\n" + TESTED, b="import shop.mode\n" + QUIET, **package)
    assert good["record"] is not None
    seen = "import lib, shop\ndef test_a(): assert lib.run(1) and not hasattr(shop, 'mode')\n"
    assert reasons(answer(a=seen, b="import shop.mode\n" + QUIET, **package))


@pytest.mark.parametrize(
    "text",
    [
        "raise RuntimeError\n",
        "import pytest\npytest.skip('no', allow_module_level=True)\n",
        "NAME = input()\n",
        "import sys\nNAME = sys.stdin.readline()\n",
        "import sys\nsys.path.insert(0, 'x')\n",
        "import missing_distribution\n",
    ],
)
def test_an_import_that_nobody_can_answer_for(text):
    assert reasons(answer(b=text + QUIET))


# Tests


@pytest.mark.parametrize(
    "text",
    [
        "def test_b(): lib.FLAG = True",
        "def test_b():\n    lib.FLAG = True\n    assert lib.run(1)\n    lib.FLAG = False",
        CATCHING.format("ValueError"),
        CATCHING.format("Exception"),
        "def setup(): lib.FLAG = True\ndef test_b(): pass",
        "def setup_module(): lib.FLAG = True\n"
        "def teardown_module(): lib.FLAG = False\ndef test_b(): pass",
        "import unittest\nclass B(unittest.TestCase):\n    def runTest(self): lib.FLAG = True",
        "def test_b(monkeypatch): monkeypatch.setattr(lib, 'FLAG', True); monkeypatch.undo = None",
    ],
)
def test_a_write_that_can_stay(text):
    assert reasons(answer(b=f"import lib\n{text}\n"))


@pytest.mark.parametrize(
    "text",
    [
        "def test_b(monkeypatch):\n    monkeypatch.setattr(lib, 'FLAG', True)\n    lib.run(1)",
        "from unittest import mock\n@mock.patch('lib.FLAG', True)\ndef test_b(): assert lib.run(1)",
        "from unittest import mock\ndef test_b():\n"
        "    with mock.patch.object(lib, 'FLAG', True):\n        lib.run(1)",
    ],
)
def test_a_tool_that_restores(text):
    found = answer(b=f"import lib\n{text}\n")
    assert found["record"]["head"]["neighbors"][0]["restored"] == ["FLAG"]


def test_a_test_of_the_same_file_may_not_need_a_restoration():
    other = RESTORING.replace("import lib\n", "").replace("test_b", "test_other")
    assert "restoration" in reasons(answer(a=TESTED + other, b=QUIET))
    shared = "import lib, pytest\n@pytest.fixture\n"
    shared += "def on(monkeypatch): monkeypatch.setattr(lib, 'FLAG', True)\n"
    assert "restoration" in reasons(answer(b="def test_b(on): pass\n", conf=shared))


@pytest.mark.parametrize(
    "text",
    [
        "import unittest\nclass B(unittest.TestCase):\n    def runTest(self): lib.FLAG = True\n",
        "def __getattr__(name):\n    lib.FLAG = True\n    raise AttributeError(name)\n",
        "def setup(): lib.FLAG = True\ndef test_other(): pass\n",
    ],
)
def test_a_form_that_the_older_proof_misses_in_its_own_file(text):
    """Both sides of milestone 98 accept these. With another file the new rules see them.

    Without another file the older answer stands. None of the 23 withdrawals has such a form.
    """
    assert answer(a=TESTED + text)["record"] is not None
    assert reasons(answer(a=TESTED + text, b=QUIET))


def test_an_in_place_operator_that_the_older_proof_misses_in_its_own_file():
    """The older method takes `*=` on a shared list for a new list. No withdrawal has it."""
    lib = "ITEMS = [1]\ndef changed(n): return n * {}\n"
    lib += "def scan(n): return n if ITEMS else changed(n)\n"
    text = "def test_other():\n    mine = lib.ITEMS\n    mine *= 0\n"
    assert answer(a=SCANNED + text, lib=lib)["record"] is not None
    assert reasons(answer(a=SCANNED + text, lib=lib, b=QUIET))
    assert reasons(answer(a=SCANNED, lib=lib, b="import lib\n" + text))
    assert answer(a=SCANNED, lib=lib, b=QUIET)["record"] is not None


def test_a_chain_of_neighbors():
    """One neighbor puts the place back unless another one leaves a switch on."""
    lib = LIB + "SWITCH = False\n"
    b = """\
import lib
def test_b():
    old = lib.FLAG
    lib.FLAG = True
    try: assert lib.run(1)
    finally:
        if not lib.SWITCH: lib.FLAG = old
"""
    given = {"lib": lib, "b": b}
    turn = "import lib\ndef test_c(): lib.SWITCH = True\n"
    good = answer(b=b.replace("if not lib.SWITCH: ", ""), c=turn, lib=lib)
    assert good["effects"]["head"] == {
        "tests/test_b.py": "restored",
        "tests/test_c.py": "unrelated",
    }
    assert good["record"] is not None
    assert "FLAG can stay changed" in reasons(answer(**given, c=turn))


TEXTS = """
import cProfile, importlib, importlib.resources, inspect, logging.config, pickle, pkgutil
import pytest, typing
from importlib import resources
from unittest import mock
import lib
def test_b(monkeypatch, request):
    {}
"""


@pytest.mark.parametrize(
    "line",
    [
        "import helper",
        "pytest.importorskip('helper')",
        "importlib.import_module('hel' + 'per')",
        "monkeypatch.setattr('helper.SIZE', 2)",
        "mock.patch('helper.SIZE', 2).start()",
        "logging.config.dictConfig({'version': 1, 'filters': {'a': {'()': 'lib.run'}}})",
        "typing.get_type_hints(lib.run)",
        "inspect.signature(lib.run, eval_str=True)",
        "inspect.signature(lib.run, **{'eval_str': True})",
        "importlib.resources.files('tools')",
        "resources.files('tools')",
        "pkgutil.get_data('tools', 'a.txt')",
        "cProfile.run('import lib; lib.FLAG = True')",
        "pickle.loads(b'data')",
        "request.getfixturevalue('mode')",
    ],
)
def test_a_text_that_imports_or_starts_code(line):
    helper = "import lib\nlib.FLAG = True\nSIZE = 1\n"
    given, proof = prepared(b=TEXTS.replace("{}", line), helper=helper)
    assert reasons(state.Session(**given).study(proof))


@pytest.mark.parametrize(
    "line",
    [
        "pytest.importorskip('json')",
        "monkeypatch.setattr('os.sep', '/')",
        "assert pickle.loads(pickle.dumps([1])) == [1]",
        "request.getfixturevalue('monkeypatch')",
        "assert inspect.signature(lib.run, eval_str=False)",
        "assert 'helper.SIZE' != 'helper'",
    ],
)
def test_a_text_that_loads_nothing_new(line):
    helper = "import lib\nlib.FLAG = True\nSIZE = 1\n"
    given, proof = prepared(b=TEXTS.replace("{}", line), helper=helper)
    assert state.Session(**given).study(proof)["record"] is not None


def test_in_place_operators_on_a_shared_list():
    text = "from lib import ITEMS\ndef test_b():\n    mine = ITEMS\n    mine += [1]\n"
    assert reasons(answer(a=SCANNED, b=text))
    text = "from lib import ITEMS\ndef test_b():\n    mine = list(ITEMS)\n    mine += [1]\n"
    assert answer(a=SCANNED, b=text)["record"] is not None


@pytest.mark.parametrize(
    "text",
    [
        "def __getattr__(name): lib.ITEMS.append(1)\ndef test_b(): pass",
        "class TestB:\n    @property\n    def size(self): lib.ITEMS.append(1)\n"
        "    def test_b(self): pass",
        "import unittest\nclass B(unittest.TestCase):\n"
        "    def run(self, result=None): lib.ITEMS.append(1)\n    def test_b(self): pass",
        "@pytest.mark.parametrize('rows', [lib.ITEMS])\ndef test_b(rows): rows.append(1)",
        "from types import SimpleNamespace as N\ndef test_b(): N(rows=lib.ITEMS).rows.append(1)",
        "class Marked: pytestmark = pytest.mark.usefixtures('on')\n"
        "@pytest.fixture\ndef on(): lib.ITEMS.append(1)\n"
        "class TestB(Marked):\n    def test_b(self): pass",
        "PUT = lib.ITEMS.append\ndef test_b(): PUT(1)",
        "PUT = lambda: lib.ITEMS.append(1)\ndef test_b(): PUT()",
        "from types import SimpleNamespace as N\nPUT = N(run=lib.ITEMS.append).run\n"
        "def test_b(): PUT(1)",
        "from collections import defaultdict\nROWS = defaultdict(lambda: lib.ITEMS)\n"
        "def test_b(): ROWS[0].append(1)",
        "from unittest import mock\ndef test_b(): mock.patch('lib.ITEMS', [1]).__enter__()",
        "import logging\nclass Eager(logging.Handler):\n    def emit(self, row): lib.scan(1)\n"
        "def test_b(): logging.getLogger('a').handlers.append(Eager())",
        "import logging\ndef test_b(): logging.getLogger('a').warning = lib.changed",
    ],
)
def test_code_that_the_runner_or_a_library_starts(text):
    assert reasons(answer(a=SCANNED, b=f"import lib, pytest\n{text}\n"))


@pytest.mark.parametrize(
    "text",
    [
        "class Late:\n    def __getattr__(self, name): raise AttributeError(name)\n"
        "def test_b(): assert not hasattr(Late(), 'x')",
        "class TestB:\n    @property\n    def size(self): return 1\n"
        "    def test_b(self): assert self.size",
        "import unittest\nclass B(unittest.TestCase):\n"
        "    def shortDescription(self): return 'b'\n    def test_b(self): pass",
        "@pytest.mark.parametrize('rows', [[1], [2]])\ndef test_b(rows): rows.append(1)",
        "from types import SimpleNamespace as N\ndef test_b(): N(rows=[]).rows.append(1)",
        "def test_b(): assert len(lib.ITEMS) == 0 and sorted(lib.ITEMS) == []",
        "PUT = [].append\ndef test_b(): PUT(1)",
        "GET = lib.ITEMS.count\ndef test_b(): assert GET(1) == 0",
        "from collections import defaultdict\nROWS = defaultdict(lambda: [])\n"
        "def test_b(): ROWS[0].append(1)",
        "import logging\ndef test_b(): logging.getLogger('a').warning('text')",
    ],
)
def test_the_same_code_without_a_shared_place(text):
    assert answer(a=SCANNED, b=f"import lib, pytest\n{text}\n")["record"] is not None


# Limits


@pytest.mark.parametrize(
    "limit, value", [("files", 1), ("tests", 1), ("modules", 2), ("points", 0), ("steps", 5)]
)
def test_every_limit_keeps_the_test(monkeypatch, limit, value):
    monkeypatch.setitem(state.LIMITS, limit, value)
    found = answer(b=RESTORING)
    assert "limit" in reasons(found)


# Syntax


def names_of(text, startup=False, files=None, path="b.py"):
    from scripts.operation_harness import worlds

    files = {"b.py": text, "lib.py": "def one(): pass\n"} | (files or {})
    world = worlds(files, files)[1]
    run = type("Run", (), dict(bases=frozenset({""}), moved=False))()
    node = world.side.trees[path]
    return Refusals(world, run).of(node if startup else node.body[-1], path, startup, {"known"})


@pytest.mark.parametrize(
    "body",
    """exec(x)|eval(x)|threading.Thread(target=x).start()|importlib.reload(x)|sys.path.append(x)
    sys.modules['a'] = x|lib.one.__globals__['a'] = x|x.__setattr__('a', 1)|call(setattr, x)
    vars(x).__setitem__('a', 1)|signal.signal(1, x)|gc.collect()|inspect.getmodule(x)
    pkgutil.resolve_name('lib')|timeit.timeit('x')|pytest.main([])|logging.setLoggerClass(lib.one)
    request.session.items|import other_package|client.on(lib.one)|sys._getframe()
    patch.dict('sys.modules', {})|monkeypatch.setattr('builtins.len', x)|loop.create_task(x)
    atexit.register(x)|ctypes.pythonapi""".replace("\n", "|").split("|"),
)
def test_code_that_no_comparison_covers(body):
    head = (
        "import threading, importlib, sys, signal, gc, inspect, pkgutil, timeit, pytest, logging\n"
    )
    head += "import atexit, ctypes, known, lib\n"
    assert names_of(f"{head}def test(x):\n    {body.strip()}\n")


@pytest.mark.parametrize(
    "body",
    """x.__name__|sys.modules['a']|'a' in sys.modules|request.param|import known|x.append(lib.one)
    re.compile('a')|self.assertRaises(lib.one)|super().__setattr__('a', 1)|x.apply(lambda y: str(y))
    logging.getLogger('a').info(x)|x.exec('a')""".replace("\n", "|").split("|"),
)
def test_ordinary_code(body):
    head = "import sys, re, logging, known, lib\n"
    assert not names_of(f"{head}def test(self, x, request):\n    {body.strip()}\n")


def test_the_part_of_a_module_that_an_import_runs():
    tree = ast.parse(
        "def f():\n    one\nclass C:\n    two\nif __name__ == '__main__':\n    three\nfour"
    )
    assert {x.id for x in outside(tree) if isinstance(x, ast.Name)} == {"two", "four"}


def test_an_operator_is_spelled_as_a_call():
    tree = Growing().visit(ast.parse("x += y\na.b += 1"))
    assert ast.unparse(tree) == "x.__iadd__(y)\nx += y\na.b += 1"


def test_no_label_reaches_the_method():
    for name in ("state", "faults", "names", "refusals"):
        text = (ROOT / f"scripts/cross_file_{name}.py").read_text()
        assert not re.search(
            r"labels?\b(?=\.json|\[)|meridian_\d|prism_\d|vantage_\d|life_\w", text
        )
        modules = re.findall(r"^(?:from|import) (\S+)", text, re.M)
        assert not [m for m in modules if "evaluate_" in m or "recount" in m or "_check" in m]

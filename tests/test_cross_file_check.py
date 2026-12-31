"""The checker of milestone 100 on small authored projects with true records.

Every project is text that never runs. Records are written by hand from the contract. Each rule has
projects that the checker confirms and controls that it must not confirm.
"""

import copy
import hashlib
import json
import random
import sys
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for folder in (ROOT, ROOT / "tests"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from test_protection_check import capture, python  # noqa: E402

from scripts import cross_file_check  # noqa: E402
from scripts.avoid_check import digest  # noqa: E402
from scripts.cross_file_check import check  # noqa: E402

SIDES = ("base", "head")
A, B, C = (f"tests/test_{name}.py" for name in "abc")
CONF = "tests/conftest.py"
TEST = f"{A}::test_a"
DEFAULT = ["*_test.py", "test_*.py"]
LIB = """\
FLAG = False
OTHER = 0
MODE = False
TABLE = {}
ITEMS = []
FULL = [1]
def changed(n): return n * 2
def plain(n): return n + 1
def run(n): return changed(n) if FLAG else plain(n)
def scan(n): return changed(n) if ITEMS else plain(n)
def full(n): return plain(n) if FULL else changed(n)
def enable():
    global FLAG
    FLAG = True
def sync():
    global FLAG
    if MODE: FLAG = True
class Box:
    on = False
    def get(self, n): return changed(n) if self.on else plain(n)
BOX = Box()
"""


def project(neighbor=None, call="lib.run(1)", **files):
    """The files of the base revision. Other files come as `path=text` pairs."""
    found = {
        "pyproject.toml": '[project]\nname = "shop"\n',
        "lib.py": LIB,
        A: f"import lib\ndef test_a(): assert {call}\n",
        B: neighbor,
        **files,
    }
    return {path: text for path, text in found.items() if text is not None}


def edited(files):
    return files | {"lib.py": files["lib.py"].replace("return n * 2", "return n * 3")}


@cache
def proved(base, head, test):
    from scripts.evaluate_metaclass_flow import ask as study

    base, head = json.loads(base), json.loads(head)
    settings = dict(base=capture(base), head=capture(head))
    inputs = dict(tests=[test], direct=[], parent=[test], evidence={test: "possible"})
    inputs |= dict(protected=[], withdrawn=[], settings=settings)
    return json.dumps(study((python(base), python(head), inputs, (test,)))[test])


def proof_of(base, head, test=TEST):
    claim = json.loads(proved(json.dumps(base), json.dumps(head), test))
    assert claim["record"] is not None and "refused" not in claim, claim
    assert claim["record"]["claim"] == "avoid"
    return claim["record"]


def collected(files, patterns):
    """Section 3 in other words than the checker uses."""
    last = {path: path.rsplit("/", 1)[-1] for path in files if path.endswith(".py")}
    found = {p for p, name in last.items() if name.startswith("test_") or name == "conftest.py"}
    if DEFAULT[0] in patterns:
        found |= {path for path in last if path.endswith("_test.py")}
    folders = {p: p.removesuffix("__init__.py") for p in last if last[p] == "__init__.py"}
    return sorted(found | {p for p, f in folders.items() if any(x.startswith(f) for x in found)})


def record_of(base, head, proof, restored=None, imports=(), patterns=DEFAULT):
    """A record by hand. `restored` maps files to words, `imports` names other loaded modules."""
    whole = json.dumps(proof, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    found = dict(version="cross-file-state-v1", test=proof["test"])
    found["proof"] = hashlib.sha256(whole.encode()).hexdigest()
    for side, files in zip(SIDES, (base, head), strict=True):
        mine, loaded = collected(files, patterns), set(proof[side]["loaded"])
        rows = []
        for path in (p for p in mine if p not in loaded):
            words = sorted((restored or {}).get(path, []))
            rows.append(dict(path=path, effect="restored" if words else "none", restored=words))
        part = dict(source=digest(python(files)), patterns=list(patterns), collected=mine)
        part["collection"] = sorted({*mine, *loaded, *(p for p in imports if p in files)})
        found[side] = part | dict(neighbors=rows)
    return found


def arguments(base, head=None, restored=None, **more):
    """Everything that the checker gets, with a true proof."""
    head = edited(base) if head is None else head
    proof = proof_of(base, head)
    found = dict(base=python(base), head=python(head), proof=proof)
    found["capture"] = dict(base=capture(base), head=capture(head))
    return found | dict(record=record_of(base, head, proof, restored, **more))


def ask(*args, **more):
    return check(**arguments(*args, **more))


def declined(answer):
    """An answer that keeps the test for a reason, and not because of an error in the checker."""
    assert isinstance(answer, str) and answer.startswith(("undecided: ", "refused: ")), answer
    assert "the check stopped with" not in answer, answer
    return answer


# Rules ------------------------------------------------------------------------------------------

FLAG = {B: ["FLAG"]}
WRITER = "import lib\ndef test_b(): lib.FLAG = True\n"
PATCH = "import lib\nfrom unittest.mock import patch\n"
FINALLY = """\
import lib
def test_b():
    old = lib.FLAG
    lib.FLAG = True
    try:
        assert lib.run(1)
    finally:
        lib.FLAG = old
"""
FIXTURE = """\
import lib
import pytest
@pytest.fixture
def on():
    lib.FLAG = True
    yield
    lib.FLAG = False
def test_b(on): assert lib.run(1)
"""
CASE = """\
import unittest
import lib
class B(unittest.TestCase):
    def setUp(self): lib.FLAG = True
    def tearDown(self): lib.FLAG = False
    def test_b(self): assert lib.run(1)
"""
ALIAS_CASE = """\
import unittest
import lib
def test_a(): assert lib.full(1)
class O(unittest.TestCase):
    def test_o(self):
        mine = lib.FULL
        mine *= 0
"""
SCAN, BOX = "lib.scan(1)", "lib.Box().get(1)"
OWN = "import lib\ndef test_a(): assert lib.run(1)\n"
CALM = "def test_b(): assert True\n"
# The older proof does not notice this write of a second test in its own file.
ALIAS = """\
import lib
def test_a(): assert lib.full(1)
def test_o():
    mine = lib.FULL
    mine *= 0
"""
MODE = "import lib\ndef test_b(monkeypatch): monkeypatch.setattr(lib, 'MODE', True)\n"
SYNC = "import lib\ndef test_c(monkeypatch): monkeypatch.setattr(lib, 'FLAG', lib.MODE)\n"

# (rule, name): the project and the words of its true record
CONFIRMED = {
    ("names", "nothing"): (project(CALM), None),
    ("names", "read"): (project("import lib\ndef test_b(): assert not lib.FLAG\n"), None),
    ("names", "other name"): (project("import lib\ndef test_b(): lib.OTHER = 1\n"), None),
    ("names", "own list"): (project("ITEMS = []\ndef test_b(): ITEMS.append(1)\n", SCAN), None),
    ("names", "new object"): (
        project("import lib\ndef test_b():\n    box = lib.Box()\n    box.on = True\n", BOX),
        None,
    ),
    ("in place", "own list"): (
        project("def test_b():\n    mine = []\n    mine += [1]\n    assert mine\n", SCAN),
        None,
    ),
    ("monkeypatch", "object"): (
        project("import lib\ndef test_b(monkeypatch): monkeypatch.setattr(lib, 'FLAG', 1)\n"),
        FLAG,
    ),
    ("monkeypatch", "text"): (
        project("import lib\ndef test_b(monkeypatch): monkeypatch.setattr('lib.FLAG', 1)\n"),
        FLAG,
    ),
    ("patch", "with"): (
        project(PATCH + "def test_b():\n    with patch('lib.FLAG', True): assert lib.run(1)\n"),
        FLAG,
    ),
    ("patch", "decorator"): (
        project(PATCH + "@patch('lib.FLAG', True)\ndef test_b(): assert lib.run(1)\n"),
        FLAG,
    ),
    ("patch", "decorator with an object"): (
        project(PATCH + "@patch.object(lib, 'FLAG', True)\ndef test_b(): assert lib.run(1)\n"),
        FLAG,
    ),
    ("by hand", "finally"): (project(FINALLY), FLAG),
    ("by hand", "yield fixture"): (project(FIXTURE), FLAG),
    ("by hand", "teardown"): (project(CASE), FLAG),
    ("own file", "other name"): (project(CALM, **{A: OWN + "def test_o(): lib.OTHER = 1\n"}), None),
    ("chain", "both restore"): (project(MODE, **{C: SYNC}), {B: ["MODE"], C: ["FLAG"]}),
    ("wide fixture", "own value"): (
        project(
            "import pytest\n@pytest.fixture(scope='module')\ndef rows(): return [1]\n"
            "def test_b(rows): assert rows\n"
        ),
        None,
    ),
    ("import", "own state"): (
        project("import lib\nSEEN = [lib.FLAG]\ndef test_b(): assert SEEN\n"),
        None,
    ),
    ("cycle", "below its package"): (
        project(
            "import shop.one\ndef test_b(): assert shop.one\n",
            **{"shop/__init__.py": "from shop import one\n", "shop/one.py": "import shop\n"},
        ),
        None,
    ),
    ("two files", "in packages"): (
        project(
            **{"one/__init__.py": "", "one/test_b.py": CALM},
            **{"two/__init__.py": "", "two/test_b.py": CALM},
        ),
        None,
    ),
    ("outside", "standard library"): (
        project("import json\ndef test_b(): assert json.dumps([1])\n"),
        None,
    ),
    ("stop", "reads the output stream"): (
        project("import sys\ndef test_b(): assert sys.stdout\n"),
        None,
    ),
    ("late module", "of its file"): (
        project(
            "import helper\ndef test_b():\n    import helper\n    assert helper\n",
            **{"helper.py": "X = 1\n"},
        ),
        None,
    ),
    ("hidden", "harmless text"): (
        project("class R:\n    def __repr__(self): return 'r'\ndef test_b(): assert R()\n"),
        None,
    ),
    ("settings", "names with the default prefix"): (
        project(
            CALM,
            **{
                "pyproject.toml": "[tool.pytest.ini_options]\n"
                'python_classes = ["Test*"]\npython_functions = ["test_*"]\n'
            },
        ),
        None,
    ),
}


def settings(line):
    return {"pyproject.toml": f"[tool.pytest.ini_options]\n{line}\n"}


# (rule, name): the project and a word for a record that lies
DECLINED = {
    ("names", "plain write"): (project(WRITER), "FLAG"),
    ("names", "helper"): (project("import lib\ndef test_b(): lib.enable()\n"), "FLAG"),
    ("names", "older object"): (
        project("import lib\ndef test_b(): lib.BOX.on = True\n", "lib.BOX.get(1)"),
        "on",
    ),
    ("names", "first parameter"): (
        project("import lib\ndef on(thing): thing.FLAG = True\ndef test_b(): on(lib)\n"),
        "FLAG",
    ),
    ("names", "local alias"): (
        project("import lib\ndef test_b():\n    x = lib\n    x.FLAG = True\n"),
        "FLAG",
    ),
    ("names", "new object or class"): (
        project(
            "import lib\ndef test_b():\n    box = lib.Box()\n    box = lib.Box\n    box.on = 1\n",
            BOX,
        ),
        "on",
    ),
    ("in place", "sum"): (
        project("import lib\ndef test_b():\n    mine = lib.ITEMS\n    mine += [1]\n", SCAN),
        "ITEMS",
    ),
    ("in place", "product"): (
        project("import lib\ndef test_b():\n    mine = lib.FULL\n    mine *= 0\n", "lib.full(1)"),
        "FULL",
    ),
    ("monkeypatch", "by hand"): (
        project(
            "import lib\nimport pytest\n"
            "def test_b(): pytest.MonkeyPatch().setattr(lib, 'FLAG', 1)\n"
        ),
        "FLAG",
    ),
    ("monkeypatch", "other write"): (
        project(
            "import lib\ndef test_b(monkeypatch):\n"
            "    monkeypatch.setattr(lib, 'OTHER', 1)\n    lib.FLAG = 1\n"
        ),
        "FLAG",
    ),
    ("monkeypatch", "imports a writer"): (
        project(
            "def test_b(monkeypatch): monkeypatch.setattr('helper.X', 1)\n",
            **{"helper.py": "import lib\nlib.FLAG = 1\nX = 0\n"},
        ),
        "FLAG",
    ),
    ("patch", "started by hand"): (
        project(PATCH + "def test_b(): patch('lib.FLAG', True).start()\n"),
        "FLAG",
    ),
    ("patch", "write after the block"): (
        project(
            PATCH + "def test_b():\n    with patch('lib.FLAG', True): pass\n    lib.FLAG = True\n"
        ),
        "FLAG",
    ),
    ("patch", "shared list as the new value"): (
        project(
            PATCH + "def test_b():\n"
            "    with patch.object(lib, 'OTHER', lib.ITEMS): lib.OTHER.append(1)\n",
            SCAN,
        ),
        "ITEMS",
    ),
    ("by hand", "no finally"): (
        project(
            "import lib\ndef test_b():\n"
            "    lib.FLAG = True\n    assert lib.run(1)\n    lib.FLAG = False\n"
        ),
        "FLAG",
    ),
    ("by hand", "call before the try"): (
        project(FINALLY.replace("    try:", "    lib.plain(1)\n    try:")),
        "FLAG",
    ),
    ("by hand", "only ordinary errors"): (
        project(
            "import lib\ndef test_b():\n    lib.FLAG = True\n    try:\n        assert lib.run(1)\n"
            "    except Exception:\n        lib.FLAG = False\n        raise\n    lib.FLAG = False\n"
        ),
        "FLAG",
    ),
    ("by hand", "fixture fails before its yield"): (
        project(FIXTURE.replace("    yield", "    lib.plain(1)\n    yield")),
        "FLAG",
    ),
    ("by hand", "teardown with another name"): (project(CASE.replace("tearDown", "tidy")), "FLAG"),
    ("own file", "empties an alias"): (project(CALM, **{A: ALIAS}), "FULL"),
    ("own file", "empties an alias in a class"): (project(CALM, **{A: ALIAS_CASE}), "FULL"),
    ("chain", "switch stays"): (
        project(
            "import lib\ndef test_b(): lib.MODE = 1\n",
            **{C: "import lib\ndef test_c(): lib.sync()\n"},
        ),
        "FLAG",
    ),
    ("chain", "copy of a switch"): (
        project("import lib\ndef test_b(): lib.MODE = 1\n", **{C: SYNC}),
        "FLAG",
    ),
    ("wide fixture", "module"): (
        project(FIXTURE.replace("fixture", "fixture(scope='module')")),
        "FLAG",
    ),
    ("wide fixture", "shared value"): (
        project(
            "def test_b(rows): rows.append(1)\n",
            **{
                CONF: "import pytest\n@pytest.fixture(scope='session')\ndef rows(): return []\n",
                A: "import lib\n"
                "def test_a(rows): assert lib.changed(1) if rows else lib.plain(1)\n",
            },
        ),
        "rows",
    ),
    ("import", "flag"): (project("import lib\nlib.FLAG = True\n" + CALM), "FLAG"),
    ("import", "other name"): (project("import lib\nlib.OTHER = 1\n" + CALM), "OTHER"),
    ("import", "fails"): (project("raise ValueError\n" + CALM), "FLAG"),
    ("import", "reads the input"): (project("X = input()\n" + CALM), "X"),
    ("import", "answers the runner"): (
        project("import lib\ndef __getattr__(name): lib.FLAG = True\n" + CALM),
        "FLAG",
    ),
    ("cycle", "two modules"): (
        project(
            "import one\ndef test_b(): assert one\n",
            **{"one.py": "import two\nX = 1\n", "two.py": "import one\nY = 2\n"},
        ),
        "X",
    ),
    ("cycle", "two test files"): (
        project("import test_c\n" + CALM, **{C: "import test_b\ndef test_c(): pass\n"}),
        "X",
    ),
    ("two files", "tests with one name"): (
        project(**{"one/test_b.py": CALM, "two/test_b.py": CALM}),
        "X",
    ),
    ("two files", "helpers with one name"): (
        project(
            "import helper\ndef test_b(): assert helper\n",
            **{"helper.py": "X = 1\n", "tests/helper.py": "X = 2\n"},
        ),
        "X",
    ),
    ("outside", "distribution"): (project("import yaml\ndef test_b(): yaml.dump(1)\n"), "X"),
    ("outside", "fixture"): (
        project("def test_b(mocker): mocker.patch('lib.FLAG', 1)\n"),
        "FLAG",
    ),
    ("stop", "thread"): (
        project(
            "import threading\nimport lib\n"
            "def test_b(): threading.Thread(target=lib.enable).start()\n"
        ),
        "FLAG",
    ),
    ("stop", "exec"): (project("def test_b(): exec('import lib; lib.FLAG = 1')\n"), "FLAG"),
    ("stop", "timeit"): (
        project("import timeit\ndef test_b(): timeit.timeit('lib.FLAG = 1', 'import lib')\n"),
        "FLAG",
    ),
    ("stop", "search path"): (project("import sys\nsys.path.insert(0, 'x')\n" + CALM), "X"),
    ("stop", "reload"): (
        project("import importlib\nimport lib\ndef test_b(): importlib.reload(lib)\n"),
        "FLAG",
    ),
    ("stop", "runner"): (project("import pytest\ndef test_b(): pytest.main([])\n"), "FLAG"),
    ("stop", "annotation"): (
        project(
            "import inspect\nimport lib\ndef f(x: 'lib.enable()'): pass\n"
            "def test_b(): inspect.signature(f, eval_str=True)\n"
        ),
        "FLAG",
    ),
    ("late module", "writes"): (
        project(
            "def test_b():\n    import helper\n    assert helper\n",
            **{"helper.py": "import lib\nlib.FLAG = 1\n"},
        ),
        "FLAG",
    ),
    ("late module", "of the proof"): (
        project(
            "import mode\ndef test_b(): mode.ON = True\n",
            **{
                "mode.py": "ON = False\n",
                A: "import lib\ndef look():\n    import mode\n"
                "    return lib.changed(1) if mode.ON else lib.plain(1)\n"
                "def test_a(): assert look()\n",
            },
        ),
        "ON",
    ),
    ("hidden", "text of an object"): (
        project(
            "import lib\nclass R:\n    def __repr__(self):\n"
            "        lib.enable()\n        return 'r'\ndef test_b(): assert R() == 1\n"
        ),
        "FLAG",
    ),
    ("hidden", "runTest"): (
        project(
            "import unittest\nimport lib\n"
            "class B(unittest.TestCase):\n    def runTest(self): lib.enable()\n"
        ),
        "FLAG",
    ),
    ("hidden", "names of rows"): (
        project(
            "import lib\nimport pytest\n"
            "@pytest.mark.parametrize('n', [1], ids=lib.ITEMS.append)\ndef test_b(n): assert n\n",
            SCAN,
        ),
        "ITEMS",
    ),
    ("settings", "classes"): (project(CALM, **settings('python_classes = ["Check*"]')), "X"),
    ("settings", "functions"): (project(CALM, **settings('python_functions = ["check_*"]')), "X"),
    ("settings", "import mode"): (
        project(CALM, **settings('addopts = "--import-mode=importlib"')),
        "X",
    ),
}
IMPORTS = ["shop/__init__.py", "shop/one.py", "one.py", "two.py", "helper.py", "mode.py"]
LATE = {("late module", "writes"), ("monkeypatch", "imports a writer")}


def label(key):
    return ": ".join(key)


@pytest.mark.parametrize("key", CONFIRMED, ids=label)
def test_an_isolated_project_is_confirmed(key):
    files, restored = CONFIRMED[key]
    assert ask(files, restored=restored, imports=IMPORTS) is None


@pytest.mark.parametrize("key", DECLINED, ids=label)
def test_no_record_covers_a_project_that_is_not_isolated(key):
    """Neither a record without the write nor one that calls it restored is confirmed."""
    files, word = DECLINED[key]
    imports = () if key in LATE else IMPORTS
    paths = [p for p in collected(files, DEFAULT) if p not in (A, CONF)]
    for restored in (None, {paths[0]: [word]}, dict.fromkeys(paths, [word])):
        answer = declined(ask(files, restored=restored, imports=imports))
        assert "`collection` differs" not in answer, "the record itself is wrong"


def test_every_rule_has_one_project_and_two_controls():
    for rule in {key[0] for key in [*CONFIRMED, *DECLINED]}:
        assert any(key[0] == rule for key in CONFIRMED), rule
        assert sum(key[0] == rule for key in DECLINED) >= 2, rule


@pytest.mark.parametrize("bad", SIDES)
def test_a_neighbor_counts_in_both_revisions(bad):
    base = project("import lib\ndef test_b(): assert not lib.FLAG\n")
    sides = dict(base=base, head=edited(base))
    assert ask(**sides) is None
    sides[bad] = sides[bad] | {B: WRITER}
    assert f"{bad}: {B}::test_b" in declined(ask(**sides))


def test_a_neighbor_of_one_revision():
    base = project()
    head = edited(base) | {B: CALM}
    assert ask(base, head) is None
    declined(ask(base, head | {B: WRITER}))


def test_without_a_neighbor_the_older_proof_has_compared_its_own_file():
    """Section 15. So a write that the older proof misses is confirmed here as well.

    This is a known limit and not a wish. With another test file the own file is judged again.
    """
    own = {A: ALIAS}
    assert ask(project(**own)) is None
    declined(ask(project(CALM, **own)))


def test_the_patterns_decide_which_files_count():
    short = settings('python_files = ["test_*.py"]')
    files = project(CALM, **short, **{"tests/b_test.py": WRITER})
    assert ask(files, patterns=["test_*.py"]) is None
    assert declined(ask(files)).startswith("refused: ")
    declined(ask(project(CALM, **{"tests/b_test.py": WRITER})))


def test_limits_of_tests_and_modules():
    def files(count):
        return project("".join(f"def test_{i}(): pass\n" for i in range(count)))

    assert ask(files(400)) is None
    assert "limit of neighbor tests" in declined(ask(files(401)))
    many = {f"tests/test_n{i}.py": "def test_n(): pass\n" for i in range(64)}
    assert "limit of test modules" in declined(ask(project(**many)))


# Damaged records ----------------------------------------------------------------------------------

GOOD = project(FINALLY, **{C: "def test_c(): assert True\n"})
DAMAGE = []


@pytest.fixture
def given():
    """Every argument of the checker for a project that it confirms."""
    found = copy.deepcopy(arguments(GOOD, restored=FLAG))
    assert check(**found) is None
    return found


def damage(change):
    DAMAGE.append(change)
    return change


def row(given, side, path=B):
    return next(r for r in given["record"][side]["neighbors"] if r["path"] == path)


@damage
def missing_neighbor(given, side):
    given["record"][side]["neighbors"].pop()


@damage
def additional_neighbor(given, side):
    more = dict(path="tests/test_z.py", effect="none", restored=[])
    given["record"][side]["neighbors"].append(more)


@damage
def loaded_file_as_a_neighbor(given, side):
    given["record"][side]["neighbors"].insert(0, dict(path=A, effect="none", restored=[]))


@damage
def turned_neighbors(given, side):
    given["record"][side]["neighbors"].reverse()


@damage
def wrong_source(given, side):
    given["record"][side]["source"] = "0" * 64


@damage
def wrong_digest_of_the_proof(given, side):
    given["record"]["proof"] = "0" * 64


@damage
def changed_proof(given, side):
    given["proof"][side]["loaded"].pop()


@damage
def removed_word(given, side):
    row(given, side).update(effect="none", restored=[])


@damage
def unrelated_for_a_restored_write(given, side):
    row(given, side).update(effect="unrelated", restored=[])


@damage
def fabricated_word(given, side):
    row(given, side)["restored"] = ["FLAG", "MODE"]


@damage
def fabricated_restoration(given, side):
    row(given, side, C).update(effect="restored", restored=["FLAG"])


@damage
def restored_without_a_word(given, side):
    row(given, side)["restored"] = []


@damage
def word_without_a_restoration(given, side):
    row(given, side)["effect"] = "none"


@damage
def unknown_effect(given, side):
    row(given, side)["effect"] = "changed"


@damage
def truncated_tree(given, side):
    given["capture"][side]["tree"]["truncated"] = True


@damage
def shorter_tree(given, side):
    given["capture"][side]["tree"]["tree"].pop()


@damage
def missing_capture(given, side):
    given["capture"][side] = None


@damage
def invented_test(given, side):
    given["record"]["test"] = f"{A}::test_none"


@damage
def additional_key(given, side):
    given["record"]["note"] = ""


@damage
def additional_key_of_a_revision(given, side):
    given["record"][side]["note"] = ""


@damage
def additional_key_of_a_neighbor(given, side):
    row(given, side)["note"] = ""


@damage
def missing_key(given, side):
    del given["record"][side]["collection"]


@damage
def shorter_collection(given, side):
    given["record"][side]["collection"].pop()


@damage
def shorter_list_of_files(given, side):
    given["record"][side]["collected"].pop()


@damage
def other_patterns(given, side):
    given["record"][side]["patterns"] = ["test_*.py"]


@damage
def other_version(given, side):
    given["record"]["version"] = "cross-file-state-v2"


@damage
def changed_snapshot(given, side):
    given[side][C] += "\n"


@damage
def shorter_snapshot(given, side):
    del given[side][C]


@pytest.mark.parametrize("side", SIDES)
@pytest.mark.parametrize("change", DAMAGE, ids=lambda f: f.__name__)
def test_a_damaged_record_is_refused(given, change, side):
    change(given, side)
    answer = declined(check(**given))
    # The contract calls a tree unknown, and not wrong, when it says itself that it is not whole.
    assert answer.startswith("undecided" if change is truncated_tree else "refused"), answer


def test_an_invented_test_with_a_matching_digest_is_not_confirmed():
    head = edited(GOOD)
    proof = proof_of(GOOD, head) | dict(test=f"{A}::test_none")
    job = arguments(GOOD, restored=FLAG)
    declined(check(**job | dict(proof=proof, record=record_of(GOOD, head, proof, FLAG))))


def test_a_written_name_that_stays_is_not_restored():
    """OTHER is not relevant, so `none` is right. The claim that it comes back is wrong."""
    files, _ = CONFIRMED["names", "other name"]
    assert ask(files) is None
    assert declined(ask(files, restored={B: ["OTHER"]})).startswith("refused: ")


def test_none_and_unrelated_may_be_exchanged(given):
    for side in SIDES:
        row(given, side, C)["effect"] = "unrelated"
    assert check(**given) is None


def test_swapped_revisions_are_refused(given):
    record, captures = given["record"], given["capture"]
    record = record | dict(base=record["head"], head=record["base"])
    files = dict(base=given["head"], head=given["base"])
    captures = dict(base=captures["head"], head=captures["base"])
    for change in (
        dict(record=record),
        files,
        files | dict(capture=captures),
        files | dict(capture=captures, record=record),
    ):
        assert declined(check(**given | change)).startswith("refused: ")


@pytest.mark.parametrize("name", ["base", "head", "capture", "proof", "record"])
@pytest.mark.parametrize("value", [None, {}, [], "", 0, {"base": 1, "head": []}], ids=repr)
def test_an_argument_of_another_type_gets_a_text(given, name, value):
    declined(check(**given | {name: value}))


@pytest.mark.parametrize("key", ["source", "patterns", "collected", "collection", "neighbors"])
@pytest.mark.parametrize("value", [None, {}, "", 0, [None], [[]], ["b", "a"], ["a", "a"]], ids=repr)
def test_a_field_of_another_type_gets_a_text(given, key, value):
    given["record"]["head"][key] = value
    declined(check(**given))


def test_the_arguments_stay_as_they_are(given):
    before = copy.deepcopy(given)
    assert check(**given) is None
    assert given == before


# The cache ----------------------------------------------------------------------------------------


def test_no_answer_is_used_for_another_change_or_revision():
    """The four changes have the same paths, names and test IDs. Only one file differs."""
    calm = project("import lib\ndef test_b(): assert not lib.FLAG\n")
    writer = calm | {B: WRITER}
    jobs = [
        (arguments(calm, edited(calm)), True),
        (arguments(writer, edited(writer)), False),
        (arguments(calm, edited(writer)), False),
        (arguments(writer, edited(calm)), False),
    ]
    for seed in range(4):
        order = jobs * 2
        random.Random(seed).shuffle(order)
        for job, good in order:
            assert (check(**job) is None) is good
            key = tuple(digest(job[side]) for side in SIDES)
            assert list(cross_file_check.WORLDS) == [key]


def test_a_confirmed_answer_does_not_cover_another_capture():
    """The sources and the record stay the same. Only the settings of the runner change."""
    files = project(CALM)
    other = files | settings('python_functions = ["check_*"]')
    job = arguments(files)
    assert check(**job) is None
    captures = dict(base=capture(other), head=capture(edited(other)))
    declined(check(**job | dict(capture=captures)))
    assert check(**job) is None


class Counted(cross_file_check.Meter):
    made = []

    def __init__(self, *args):
        super().__init__(*args)
        self.made.append(self)


def test_a_repeated_question_costs_the_same(monkeypatch):
    """The budget of a decision does not depend on what the cache already holds."""
    job, spent = arguments(GOOD, restored=FLAG), []
    monkeypatch.setattr(cross_file_check, "Meter", Counted)
    for clear in (True, False, True):
        if clear:
            cross_file_check.WORLDS.clear()
        Counted.made.clear()
        assert check(**job) is None
        spent.append(Counted.made[0].steps)
    assert spent[0] == spent[1] == spent[2] > 0


def test_a_spent_budget_ends_the_decision(monkeypatch):
    job = arguments(GOOD, restored=FLAG)
    whole = cross_file_check.Meter
    monkeypatch.setattr(cross_file_check, "Meter", lambda most=50: whole(most))
    cross_file_check.WORLDS.clear()
    assert "step limit" in declined(check(**job))
    cross_file_check.WORLDS.clear()  # nothing of the short run stays


def test_the_checker_takes_nothing_from_the_producer():
    banned = ("cross_file_state", "cross_file_names", "cross_file_faults", "operation_")
    for path in sorted((ROOT / "scripts").glob("cross_file_check*.py")):
        lines = [x.strip() for x in path.read_text().splitlines()]
        lines = [x for x in lines if x.startswith(("from ", "import "))]
        found = [x for x in lines if any(w in x for w in (*banned, "metaclass_run", "evaluate_"))]
        assert not found, path

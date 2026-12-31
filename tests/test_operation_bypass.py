"""Red and green controls for withdrawing a recommendation.

One text holds both revisions, `[-base-]{+head+}` marks the edit. It is data for the analyzer and
never runs. A quiet example finishes without the edit, so its recommendation may go. Every group of
quiet examples has minimal mutations after which some execution touches the edit, and those stay.
All expectations follow from CPython 3.12 and pytest 9. They were written before the producer ran.
"""

import re
import textwrap
from pathlib import Path

import pytest

OLD = re.compile(r"\[-((?:(?!\[-).)*?)-\]", re.S)
NEW = re.compile(r"\{\+(.*?)\+\}", re.S)

# Cases that the producer still gets wrong. Delete an entry as soon as its case passes.
WRONG = {}
REFUSED = {}

# name: module, test body, mutations that each touch the edit
EXITS = {
    "early return": (
        """\
def fire(cone):
    if cone < 0:
        return None
    return cone * [-2-]{+3+}
""",
        "assert kiln.fire(-1) is None",
        [("kiln.fire(-1) is None", "kiln.fire(0) == 0"), ("return None", "cone = 1")],
    ),
    "early raise": (
        """\
def fire(cone):
    if cone < 0:
        raise ValueError("cold")
    return cone * [-2-]{+3+}
""",
        """\
with pytest.raises(ValueError):
    kiln.fire(-1)
    kiln.fire(2)
""",
        [("        kiln.fire(2)", "    kiln.fire(2)"), ("raise ValueError", "ValueError")],
    ),
    "handler without its else": (
        """\
def fire(cone):
    if cone < 0:
        raise ValueError("cold")
    return cone * [-2-]{+3+}
""",
        """\
try:
    kiln.fire(-1)
except ValueError:
    caught = True
else:
    caught = kiln.fire(2)
assert caught
""",
        [("caught = True", "caught = kiln.fire(1)"), ("else:", "finally:")],
    ),
    "callee raises first": (
        """\
def check(cone):
    if cone > 9:
        raise ValueError(cone)
def fire(cone):
    check(cone)
    return cone * [-2-]{+3+}
""",
        "with pytest.raises(ValueError):\n    kiln.fire(10)",
        [("cone > 9", "cone > 10")],
    ),
    "handler for another error": (
        """\
def look(rows):
    try:
        return rows["ash"]
    except IndexError:
        return [-0-]{+1+}
""",
        "with pytest.raises(KeyError):\n    kiln.look({})",
        [("except IndexError", "except LookupError")],
    ),
    "handler type is not needed": (
        """\
def kinds():
    return [-ValueError-]{+KeyError+}
def run(cone):
    try:
        return 5 // cone
    except kinds():
        return 0
""",
        "assert kiln.run(5)",
        [("kiln.run(5)", "kiln.run(0)")],
    ),
    "return with a finally": (
        """\
def run(cone):
    try:
        return cone
    finally:
        cone = 0
    return [-1-]{+2+}
""",
        "assert kiln.run(5) == 5",
        [("return cone\n", "cone += 1\n"), ("        cone = 0\n", "        cone = [-0-]{+1+}\n")],
    ),
    "present key": (
        """\
CODES = {"ash": 1, "salt": 2}
def code(name):
    if name in CODES:
        return CODES[name]
    return len(name) * [-10-]{+11+}
""",
        'assert kiln.code("ash") == 1',
        [
            ('kiln.code("ash") == 1', 'kiln.code("oak") > 1'),
            ('{"ash": 1, ', "{"),
            ('assert kiln.code("ash") == 1', 'kiln.CODES.clear()\n    kiln.code("ash")'),
        ],
    ),
    "missing key": (
        """\
CODES = {"ash": 1, "salt": 2}
def code(name):
    try:
        number = CODES[name]
    except KeyError:
        return None
    return number * [-10-]{+11+}
""",
        'assert kiln.code("oak") is None',
        [
            ('kiln.code("oak") is None', 'kiln.code("salt")'),
            ('assert kiln.code("oak") is None', 'kiln.CODES["oak"] = 3\n    kiln.code("oak")'),
        ],
    ),
    "break before the edit": (
        """\
def climb(steps):
    total = 0
    for step in steps:
        if step < 0:
            break
        total += step
        if total > 10:
            total -= [-1-]{+2+}
    return total
""",
        "assert kiln.climb([3, 4, -1, 50]) == 7",
        [("[3, 4, -1, 50]", "[3, 8, -1]"), ("break", "continue")],
    ),
    "loop leaves its else out": (
        """\
def find(rows, wanted):
    for row in rows:
        if row == wanted:
            break
    else:
        return [-None-]{+"nothing"+}
    return row
""",
        'assert kiln.find(["oak", "ash"], "ash") == "ash"',
        [('"ash") == "ash"', '"elm") != "ash"')],
    ),
    "loop over nothing": (
        """\
def total(rows):
    amount = 0
    for row in rows:
        amount += row * [-2-]{+3+}
    return amount
""",
        "assert kiln.total([]) == 0",
        [("total([])", "total([0])")],
    ),
    "first matching case": (
        """\
def route(order):
    match order:
        case {"kind": "cup"}:
            return 1
        case {"kind": kind} if kind != [-"jar"-]{+"pot"+}:
            return 2
    return 3
""",
        'assert kiln.route({"kind": "cup"}) == 1',
        [('route({"kind": "cup"}) == 1', 'route({"kind": "bowl"}) == 2')],
    ),
    "argument instead of a default": (
        """\
def cool(cone, step=[-1-]{+2+}):
    return cone - step
""",
        "assert kiln.cool(3, 1) == 2",
        [("kiln.cool(3, 1)", "kiln.cool(3)")],
    ),
    "value instead of a factory": (
        """\
from dataclasses import dataclass, field
def make():
    return [[-1-]{+2+}]
@dataclass
class Order:
    rows: list = field(default_factory=make)
""",
        "assert kiln.Order([3]).rows == [3]",
        [("kiln.Order([3]).rows == [3]", "kiln.Order().rows")],
    ),
    "key instead of a factory": (
        """\
from collections import defaultdict
def make():
    return [-0-]{+1+}
def count(name):
    table = defaultdict(make, ash=5)
    return table[name]
""",
        'assert kiln.count("ash") == 5',
        [('kiln.count("ash") == 5', 'kiln.count("oak") < 5')],
    ),
}

# calls of `def fire(cone, *, hold)`, whose body holds the edit
REJECTED = dict(
    quiet="""\
kiln.fire(4)
kiln.fire(4, 5, hold=1)
kiln.fire(4, cone=4, hold=1)
kiln.fire(4, hold=1, door=2)
kiln.fire(*[4, 5], hold=1)
kiln.fire(**{'cone': 4})
kiln.fire('ash', hold=None)""",
    touched="""\
kiln.fire('ash', hold=3) + 1
kiln.fire(4, 5, hold=kiln.fire(1, hold=1))""",
)

# expression with the edit, argument that stops before it, argument that arrives
SHORT = [
    ("cone and cone == [-5-]{+6+}", "0", "5"),
    ("cone or [-5-]{+6+}", "1", "0"),
    ("0 if cone else [-5-]{+6+}", "1", "0"),
    ("0 < cone < [-5-]{+6+}", "-1", "1"),
    ("any(row > [-5-]{+6+} for row in cone)", "[]", "[0]"),
    ("all(row and row > [-5-]{+6+} for row in cone)", "[0, 9]", "[9, 0]"),
    ("[row * [-5-]{+6+} for row in cone if row > 4]", "[1, 4]", "[1, 5]"),
]

# `levels()` yields 1 and then the edited value
LAZY = dict(
    quiet="""\
levels()
assert next(levels()) == 1
assert list(zip([1], levels()))
assert 1 in levels()
assert any(levels())
assert [*itertools.islice(levels(), 1)]
for level in levels(): break""",
    touched="""\
assert list(zip(levels(), [1]))
first, = levels()
first, *rest = levels()
assert 0 not in levels()
assert all(levels())
print(*levels())""",
)


def snapshots(text):
    """Base files, head files and the target. A header `--- path::name` names the target."""
    sides = OLD.sub(r"\1", NEW.sub("", text)), NEW.sub(r"\1", OLD.sub("", text))
    pair, target = [], None
    for side in sides:
        files = {}
        parts = re.split(r"^--- (\S+)\n", side, flags=re.M)
        for header, body in zip(parts[1::2], parts[2::2], strict=True):
            path, _, name = header.partition("::")
            target = (path, name) if name else target
            files[path] = files.get(path, "") + body
        pair.append(files)
    return *pair, target


def scene(module, body, head="import pytest\nimport kiln\n"):
    """One module `kiln` and one test function around the given body."""
    body = textwrap.indent(body.rstrip("\n") + "\n", "    ")
    return f"--- kiln.py\n{module}--- test_kiln.py::test_use\n{head}def test_use():\n{body}"


def mutated(name, text, changes):
    """The quiet text and its touched mutations."""
    yield name, text, False
    for i, (old, new) in enumerate(changes, 1):
        assert text.count(old) == 1, (name, old)
        yield f"{name}, mutation {i}", text.replace(old, new), True


def lines(table):
    for answer in ("quiet", "touched"):
        for line in table[answer].split("\n"):
            yield line, answer == "touched"


def examples():
    for name, (module, body, changes) in EXITS.items():
        yield from mutated(name, scene(module, body), changes)
    module = "def fire(cone, *, hold):\n    return cone * hold * [-2-]{+3+}\n"
    for call, touched in lines(REJECTED):
        yield call, scene(module, f"with pytest.raises(TypeError):\n    {call}"), touched
    for value, quiet, touching in SHORT:
        for given in (quiet, touching):
            text = scene(f"def run(cone):\n    return {value}\n", f"kiln.run({given})")
            yield f"{value} of {given}", text, given == touching
    module = "def levels():\n    yield 1\n    yield [-2-]{+3+}\n"
    for body, touched in lines(LAZY):
        yield body, scene(module, body, "import itertools\nfrom kiln import levels\n"), touched


def listed():
    """Every example once, with its open defect if it has one."""
    out = {}
    for name, text, touched in examples():
        assert name not in out, name
        reason = (WRONG if touched else REFUSED).get(name)
        marks = [pytest.mark.xfail(strict=True, reason=reason)] if reason else []
        out[name] = pytest.param(text, touched, id=name, marks=marks)
    assert out.keys() >= WRONG.keys() | REFUSED.keys()
    return out.values()


def obstacles(text):
    """Open obligations of the withdrawal. Nothing left means that the edit is avoided."""
    from scripts.operation_bypass import clear
    from scripts.operation_harness import worlds
    from scripts.operation_values import Stop

    base, head, target = snapshots(text)
    try:
        pair = worlds(base, head)
    except Stop as stop:
        return {"source": str(stop)}
    return clear(pair, *target).failed


@pytest.fixture(autouse=True)
def local_scripts(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@pytest.mark.parametrize("text, touched", listed())
def test_withdrawal(text, touched):
    left = obstacles(text)
    assert bool(left) is touched, left

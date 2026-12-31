"""Hand-marked edits for the revision aligner. Every source is text and never runs.

In a marked source `«text»` is an operation that differs from the other revision and an empty
`«»` is a gap where the other revision has an extra statement. Nothing else may carry a mark.
"""

import sys
from ast import walk
from itertools import product
from os import environ
from pathlib import Path
from subprocess import run
from textwrap import indent

import pytest

P = "shelf.py"
NAMED = ("bindings", "absent", "defaults")
NOTES = "startup shaped signed described partial others ordered files modes".split()
KINDS = dict(nodes="operation", after="operation", gaps="gap")
KINDS |= dict(bindings="binding", absent="absent", defaults="default")


@pytest.fixture(scope="module")
def align():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        from scripts import operation_targets

        # The order of imports counts for modules that the snapshot holds.
        near = {"first.py": "", "second.py": ""}
        yield lambda base, head: operation_targets.align({P: base} | near, {P: head} | near)


def cases(table):
    """One case for every row."""
    return [pytest.param([name], id=name) for name in table]


def read(text):
    """The plain source and its marked spans, with one-based lines and UTF-8 byte columns."""
    plain, spans, opened, line, col = [], [], [], 1, 0
    for char in text:
        if char == "«":
            opened.append((line, col))
        elif char == "»":
            spans.append((*opened.pop(), line, col))
        else:
            plain.append(char)
            line, col = (line + 1, 0) if char == "\n" else (line, col + len(char.encode()))
    assert not opened
    return "".join(plain), sorted(spans)


def cut(text, span):
    line, col, stop, end = span
    lines = text.encode().split(b"\n")[line - 1 : stop]
    lines[-1] = lines[-1][:end]
    lines[0] = lines[0][col:]
    return b"\n".join(lines).decode()


def show(text, spans):
    return [(span, cut(text, span)) for span in spans]


def marks(side, *groups):
    return [mark for group in groups for mark in getattr(side, group).values()]


def operations(side):
    return sorted({mark.span for mark in marks(side, "nodes", "after", "gaps")})


def names(table):
    """Bindings as dotted names, whatever scope they belong to."""
    return {f"{scope}.{name}".lstrip(".") for (_, scope), row in table.items() for name in row}


def filled(side, groups=(*NAMED, *NOTES)):
    return {group for group in groups if getattr(side, group)}


def body(text):
    return "def arrange(a, b, c):\n" + indent(text, "    ") + "\n"


def both(table, picks):
    """Every picked edit and its exact reversal."""
    for name in picks:
        old, new = table[name][:2]
        yield name, old, new
        yield f"{name}, reversed", new, old


# One function body per revision.
BODIES = {
    # Formatted text.
    "f-string text": ("return f'{a}«: x»'", "return f'{a}«: y»'"),
    "f-string width": ("return f'{a:«>10»}'", "return f'{a:«>12»}'"),
    "f-string conversion": ("return f'<«{a!r}»>'", "return f'<«{a!s}»>'"),
    "f-string field added": ("return «f'{a}'»", "return «f'{a}{b}'»"),
    # Calls.
    "keyword added": ("return «send(a)»", "return «send(a, to=1)»"),
    "argument added": ("return «send(a)»", "return «send(a, b)»"),
    "arguments swapped": ("return send(«a», «b»)", "return send(«b», «a»)"),
    "callee replaced": ("return «send»(a)", "return «post»(a)"),
    "method replaced": ("return «a.send»(b)", "return «a.post»(b)"),
    # Operators and constants.
    "comparator": ("if «a < b»:\n    send(c)", "if «a <= b»:\n    send(c)"),
    "membership": ("return «a in b»", "return «a not in b»"),
    "identity": ("return «a is None»", "return «a == None»"),
    "comparison chained": ("return «a < b»", "return «a < b < c»"),
    "operand added": ("if «a»:\n    send(c)", "if «a and b»:\n    send(c)"),
    "third operand added": ("if «a and b»:\n    send(a)", "if «a and b and c»:\n    send(a)"),
    "operand put first": ("return «a or b»", "return «c or a or b»"),
    "conditional arms": ("return «a» if b else «c»", "return «c» if b else «a»"),
    "text and bytes": ("return «'1'»", "return «b'1'»"),
    "display kind": ("return «[a, b]»", "return «(a, b)»"),
    "mapping entry added": ("return «{'x': a}»", "return «{'x': a, 'y': b}»"),
    "comprehension clause added": (
        "return «[x for x in a]»",
        "return «[x for x in a for y in b]»",
    ),
    "comprehension kind": ("return «[x for x in a]»", "return «{x for x in a}»"),
    "two added": ("send(a)\n«»return b", "send(a)\n«post(a)»\n«post(b)»\nreturn b"),
    "added at two places": (
        "«»send(a)\nsend(b)«»",
        "«post(a)»\nsend(a)\nsend(b)\n«post(b)»",
    ),
    "repeated statement": ("send(a)\nsend(b)«»", "send(a)\nsend(b)\n«send(a)»"),
    "moved to the end": (
        "«send(a)»\nsend(b)\nsend(c)«»",
        "«»send(b)\nsend(c)\n«send(a)»",
    ),
    "else added": (
        "if a:\n    send(b)«»\nreturn c",
        "if a:\n    send(b)\nelse:\n    «post(b)»\nreturn c",
    ),
    "elif added": (
        "if a:\n    send(a)«»\nreturn c",
        "if a:\n    send(a)\n«elif b:\n    send(b)»\nreturn c",
    ),
    "loop else added": (
        "for x in a:\n    send(x)«»\nreturn b",
        "for x in a:\n    send(x)\nelse:\n    «post(a)»\nreturn b",
    ),
    "finally added": (
        "try:\n    send(a)\nexcept KeyError:\n    send(b)«»",
        "try:\n    send(a)\nexcept KeyError:\n    send(b)\nfinally:\n    «post(a)»",
    ),
    "moved out of a loop": (
        "for x in a:\n    send(x)\n    «post(x)»\n«»return b",
        "for x in a:\n    send(x)«»\n«post(x)»\nreturn b",
    ),
    # Statements changed in place.
    "statement kind": ("«return a»", "«raise a»"),
    "return value added": ("«return»", "«return a»"),
    "result bound": ("«send(a)»\nreturn b", "«x = send(a)»\nreturn b"),
    "augmented": ("x = 0\n«x = a»\nreturn x", "x = 0\n«x += a»\nreturn x"),
    "wrapped in a test": ("«send(a)»\nreturn c", "«if b:\n    send(a)»\nreturn c"),
    "second target": ("«x = a»\nreturn x", "«x = y = a»\nreturn x"),
    "assigned index": ("«a[0] = b»", "«a[1] = b»"),
    "deleted attribute": ("del «a.x»", "del «a.y»"),
    "local import": ("«import json»\nreturn a", "«import re»\nreturn a"),
    "local import name": ("«from json import load»\nreturn a", "«from json import dump»\nreturn a"),
    "nested method body": (
        "class Inner:\n    def size(self):\n        return «1»\nreturn Inner",
        "class Inner:\n    def size(self):\n        return «2»\nreturn Inner",
    ),
    # Columns count UTF-8 bytes, not characters.
    "accent before the edit": ("return 'é' + send(«1»)", "return 'é' + send(«2»)"),
    "wide text before the edit": ("return ['漢字', '🧭', «a»]", "return ['漢字', '🧭', «b»]"),
    "accented name": ("return «größe»(a)", "return «höhe»(a)"),
    "accent changed": ("return send(«'né'»)", "return send(«'ne'»)"),
    "composed accent": ("return «'\u00e9'»", "return «'e\u0301'»"),
    "accent in an f-string": ("return f'é{«a»}ü'", "return f'é{«b»}ü'"),
    "text over several lines": (
        'return """é\nü""" + send(«1»)',
        'return """é\nü""" + send(«2»)',
    ),
    "renamed variable": ("«x = send(a)»\nreturn «x»", "«y = send(a)»\nreturn «y»"),
    "assigned attribute": ("«a.x = b»", "«a.y = b»"),
    "pattern value": (
        "match a:\n    case 0:\n        send(a)\n    case «1»:\n        send(b)\nreturn c",
        "match a:\n    case 0:\n        send(a)\n    case «2»:\n        send(b)\nreturn c",
    ),
    "pattern type of a value": (
        "match a:\n    case «1»:\n        send(b)\nreturn c",
        "match a:\n    case «True»:\n        send(b)\nreturn c",
    ),
    "body of a case": (
        "match a:\n    case 1:\n        send(«b»)\n    case _:\n        send(c)",
        "match a:\n    case 1:\n        send(«a»)\n    case _:\n        send(c)",
    ),
    "case added": (
        "match a:\n    case 1:\n        send(b)«»\nreturn c",
        "match a:\n    case 1:\n        send(b)\n    case «_»:\n        send(c)\nreturn c",
    ),
    "case added in front": (
        "match a:\n    case «»1:\n        send(b)\nreturn c",
        "match a:\n    case «2»:\n        send(c)\n    case 1:\n        send(b)\nreturn c",
    ),
    "guard": (
        "match a:\n    case x if «x»:\n        send(b)\nreturn c",
        "match a:\n    case x if «not x»:\n        send(b)\nreturn c",
    ),
    "guard added": (
        "match a:\n    case x:\n        «»send(b)\nreturn c",
        "match a:\n    case x if «x»:\n        send(b)\nreturn c",
    ),
    "matched value": (
        "match «a»:\n    case 1:\n        send(b)\nreturn c",
        "match «b»:\n    case 1:\n        send(b)\nreturn c",
    ),
}


# One revision has more operands. An arrival waits for those that both have, and `partial` may
# note an earlier place where the revisions part.
COUNTED = {
    "f-string field added",
    "keyword added",
    "argument added",
    "operand put first",
    "comparison chained",
    "mapping entry added",
    "argument",
    "length",
}


@pytest.mark.parametrize("picks", cases(BODIES))
def test_only_the_smallest_operation_is_marked(align, picks):
    noted = {"partial"} if COUNTED.issuperset(picks) else set()
    for _, old, new in both(BODIES, picks):
        (base, left), (head, right) = read(body(old)), read(body(new))
        sides = align(base, head)
        assert show(base, operations(sides[0])) == show(base, left)
        assert show(head, operations(sides[1])) == show(head, right)
        assert all(filled(side) <= noted for side in sides)


# Whole files, with the same strict reading.
FILES = {
    "conditional definition": (
        "if first:\n    def load():\n        return «1»\nelse:\n    def load():\n"
        "        return 2\n",
        "if first:\n    def load():\n        return «3»\nelse:\n    def load():\n"
        "        return 2\n",
    ),
    "fallback definition": (
        "try:\n    from fast import load\nexcept ImportError:\n    def load():\n"
        "        return «1»\n",
        "try:\n    from fast import load\nexcept ImportError:\n    def load():\n"
        "        return «2»\n",
    ),
    "first of two definitions": (
        "def load():\n    return «1»\n\n\ndef load():\n    return 2\n",
        "def load():\n    return «3»\n\n\ndef load():\n    return 2\n",
    ),
    "second of two definitions": (
        "def load():\n    return 1\n\n\ndef load():\n    return «2»\n",
        "def load():\n    return 1\n\n\ndef load():\n    return «3»\n",
    ),
    "getter beside its setter": (
        "class Box:\n    @property\n    def size(self):\n        return «1»\n\n"
        "    @size.setter\n    def size(self, new):\n        self.kept = new\n",
        "class Box:\n    @property\n    def size(self):\n        return «2»\n\n"
        "    @size.setter\n    def size(self, new):\n        self.kept = new\n",
    ),
    "setter beside its getter": (
        "class Box:\n    @property\n    def size(self):\n        return self.kept\n\n"
        "    @size.setter\n    def size(self, new):\n        self.kept = «new»\n",
        "class Box:\n    @property\n    def size(self):\n        return self.kept\n\n"
        "    @size.setter\n    def size(self, new):\n        self.kept = «1»\n",
    ),
    "static and async methods": (
        "class Box:\n    @staticmethod\n    def low():\n        return «1»\n\n"
        "    async def high(self):\n        return await «self.low»()\n",
        "class Box:\n    @staticmethod\n    def low():\n        return «2»\n\n"
        "    async def high(self):\n        return await «self.top»()\n",
    ),
    "same method in two classes": (
        "class A:\n    def size(self):\n        return 1\n\n\n"
        "class B:\n    def size(self):\n        return «1»\n",
        "class A:\n    def size(self):\n        return 1\n\n\n"
        "class B:\n    def size(self):\n        return «2»\n",
    ),
    "edit in a moved function": (
        "def low():\n    return «1»\n\n\ndef high():\n    return 3\n",
        "def high():\n    return 3\n\n\ndef low():\n    return «2»\n",
    ),
    "edit beside a comment": (
        "def low():\n    return «1»\n",
        "# A note.\n\n\ndef low():  # Another note.\n    return «2»\n",
    ),
}


@pytest.mark.parametrize("picks", cases(FILES))
def test_an_edit_stays_with_its_definition(align, picks):
    for _, old, new in both(FILES, picks):
        (base, left), (head, right) = read(old), read(new)
        sides = align(base, head)
        assert show(base, operations(sides[0])) == show(base, left)
        assert show(head, operations(sides[1])) == show(head, right)
        assert [filled(side, NAMED) for side in sides] == [set(), set()]


# Every block that can hold statements. The dot stands for them.
BLOCKS = """
.
if a:|    .
if a:|    pass|else:|    .
if a:|    pass|elif b:|    .
for x in a:|    .
for x in a:|    pass|else:|    .
while a:|    .
with a:|    .
try:|    .|except KeyError:|    pass
try:|    pass|except KeyError:|    .
try:|    pass|except KeyError:|    pass|else:|    .
try:|    pass|finally:|    .
match a:|    case 1:|        .
def inner():|    .
async def inner():|    .
"""
INSERTED = {
    "start": ("«»send(1)\nsend(2)", "«post(3)»\nsend(1)\nsend(2)"),
    "middle": ("send(1)\n«»send(2)", "send(1)\n«post(3)»\nsend(2)"),
    "end": ("send(1)\nsend(2)«»", "send(1)\nsend(2)\n«post(3)»"),
}


@pytest.mark.parametrize("place", INSERTED)
def test_an_extra_statement_faces_a_gap_in_every_block(align, place):
    wrong = []
    for block in BLOCKS.strip().split("\n"):
        lines = block.replace("|", "\n").split("\n")
        at = next(line for line in lines if line.strip() == ".")
        texts = [
            "\n".join(indent(part, at[:-1]) if line is at else line for line in lines)
            for part in INSERTED[place]
        ]
        for old, new in (texts, texts[::-1]):
            sources = [read(body(text)) for text in (old, new)]
            sides = align(*(text for text, _ in sources))
            if [operations(side) for side in sides] != [spans for _, spans in sources]:
                wrong.append((block, *map(operations, sides)))
            assert [filled(side) for side in sides] == [set(), set()]
    assert not wrong


# The differing part has no node of its own. A mark may cover any part of the region.
REGIONS = {
    "argument unpacked": ("return «send(a)»", "return «send(*a)»"),
    "slice side": ("return «a[1:]»", "return «a[:1]»"),
    "operand grouping": ("return «a + b * c»", "return «(a + b) * c»"),
    "longer sum": ("return «a + b»", "return «a + b + c»"),
    "lambda parameter": ("return «lambda x: a»", "return «lambda x, y: a»"),
    "lambda default": ("return «lambda x=1: x»", "return «lambda x=2: x»"),
    "comprehension target": ("return «[a for x in b]»", "return «[a for y in b]»"),
    "comprehension filter added": ("return [x for «x in a»]", "return [x for «x in a if x»]"),
    "walrus target": ("if («x := send(a)»):\n    return b", "if («y := send(a)»):\n    return b"),
    "loop target": ("«for x in a:\n    send(b)»\nreturn c", "«for y in a:\n    send(b)»\nreturn c"),
    "with target": (
        "«with a as x:\n    send(b)»\nreturn c",
        "«with a as y:\n    send(b)»\nreturn c",
    ),
    "with item added": ("«with a:\n    send(b)»\nreturn c", "«with a, c:\n    send(b)»\nreturn c"),
    "handler name": (
        "«try:\n    send(a)\nexcept KeyError as x:\n    send(b)»\nreturn c",
        "«try:\n    send(a)\nexcept KeyError as y:\n    send(b)»\nreturn c",
    ),
    "handler added": (
        "«try:\n    send(a)\nexcept KeyError:\n    send(b)»\nreturn c",
        "«try:\n    send(a)\nexcept KeyError:\n    send(b)\nexcept TypeError:\n"
        "    send(c)»\nreturn c",
    ),
    "handler left open": (
        "«try:\n    send(a)\nexcept KeyError:\n    send(b)»\nreturn c",
        "«try:\n    send(a)\nexcept:\n    send(b)»\nreturn c",
    ),
    "handlers swapped": (
        "«try:\n    send(a)\nexcept KeyError:\n    send(b)\nexcept LookupError:\n    send(c)»",
        "«try:\n    send(a)\nexcept LookupError:\n    send(c)\nexcept KeyError:\n    send(b)»",
    ),
    "cause added": ("«raise KeyError(a)»", "«raise KeyError(a) from b»"),
    "message added": ("«assert a»\nreturn b", "«assert a, 'x'»\nreturn b"),
    "async loop": (
        "async def inner():\n    «for x in a:\n        send(x)»\nreturn inner",
        "async def inner():\n    «async for x in a:\n        send(x)»\nreturn inner",
    ),
    "targets reordered": ("«x = a.y = b»\nreturn c", "«a.y = x = b»\nreturn c"),
    "branches swapped": (
        "«if a:\n    send(b)\nelse:\n    post(b)»\nreturn c",
        "«if a:\n    post(b)\nelse:\n    send(b)»\nreturn c",
    ),
    "global declared": (
        "«size = a»\nreturn b",
        "«global size\nsize = a»\nreturn b",
    ),
    "nested parameter": (
        "«def inner(x):\n    return a»\nreturn inner",
        "«def inner(x, y):\n    return a»\nreturn inner",
    ),
    "nested default": (
        "«def inner(x=1):\n    return x»\nreturn inner",
        "«def inner(x=2):\n    return x»\nreturn inner",
    ),
    "nested decorator added": (
        "«def inner():\n    return a»\nreturn inner",
        "«@b\ndef inner():\n    return a»\nreturn inner",
    ),
    "nested base": (
        "«class Inner(a):\n    size = 1»\nreturn Inner",
        "«class Inner(b):\n    size = 1»\nreturn Inner",
    ),
    "nested function renamed": (
        "«def inner():\n    return a\nreturn inner»",
        "«def other():\n    return a\nreturn other»",
    ),
    "pattern alternative": (
        "match a:\n    case «1 | 2»:\n        send(b)\nreturn c",
        "match a:\n    case «1 | 3»:\n        send(b)\nreturn c",
    ),
    "pattern capture": (
        "match a:\n    case «[1, *x]»:\n        send(b)\nreturn c",
        "match a:\n    case «[1, x]»:\n        send(b)\nreturn c",
    ),
    "pattern attribute": (
        "match a:\n    case «Box(size=1)»:\n        send(b)\nreturn c",
        "match a:\n    case «Box(kept=1)»:\n        send(b)\nreturn c",
    ),
    "pattern class": (
        "match a:\n    case «Box()»:\n        send(b)\nreturn c",
        "match a:\n    case «Bin()»:\n        send(b)\nreturn c",
    ),
    "pattern mapping key": (
        "match a:\n    case «{'x': 1}»:\n        send(b)\nreturn c",
        "match a:\n    case «{'y': 1}»:\n        send(b)\nreturn c",
    ),
    "cases swapped": (
        "«match a:\n    case [x]:\n        send(b)\n    case list():\n        send(c)»",
        "«match a:\n    case list():\n        send(c)\n    case [x]:\n        send(b)»",
    ),
    "statements swapped": ("«send(a)\npost(b)\nreturn c»", "«post(b)\nsend(a)\nreturn c»"),
    "keyword renamed": ("return «send(a, to=b)»", "return «send(a, by=b)»"),
    "keyword order": ("return «send(x=a(), y=b())»", "return «send(y=b(), x=a())»"),
    "keyword unpacked": ("return «send(a, b=b)»", "return «send(a, **b)»"),
    "local annotation": ("x: «int» = a\nreturn x", "x: «str» = a\nreturn x"),
    "handler type": (
        "try:\n    send(a)\n«except KeyError:\n    send(b)»",
        "try:\n    send(a)\n«except ValueError:\n    send(b)»",
    ),
    "handler type in a tuple": (
        "try:\n    send(a)\n«except (KeyError, TypeError):\n    send(b)»",
        "try:\n    send(a)\n«except (KeyError, ValueError):\n    send(b)»",
    ),
    "handler type widened": (
        "try:\n    send(a)\n«except KeyError as x:\n    send(x)»",
        "try:\n    send(a)\n«except (KeyError, ValueError) as x:\n    send(x)»",
    ),
    "nested decorator": (
        "«@a\ndef inner():\n    pass»\nreturn inner",
        "«@b\ndef inner():\n    pass»\nreturn inner",
    ),
}


def within(inner, outer):
    return outer[:2] <= inner[:2] and inner[2:] <= outer[2:]


def test_a_change_without_its_own_node_is_marked_in_its_region(align):
    wrong = []
    for name, *pair in both(REGIONS, REGIONS):
        sources = [read(body(text)) for text in pair]
        sides = align(*(text for text, _ in sources))
        for side, (text, (region,)) in zip(sides, sources, strict=True):
            seen = operations(side)
            outside = [part for part in show(text, seen) if not within(part[0], region)]
            if outside or not seen and not filled(side, ("defaults", "signed")):
                wrong.append((name, outside))
    assert not wrong


# The names whose value differs, then those that only the base or only the head defines.
BINDINGS = {
    "constant": ("size = 3\n", "size = 4\n", "size", "", ""),
    "number and truth": ("size = 1\n", "size = True\n", "size", "", ""),
    "annotated constant": ("size: int = 1\n", "size: int = 2\n", "size", "", ""),
    "constant updated later": ("size = 1\nsize += 1\n", "size = 1\nsize += 2\n", "size", "", ""),
    "loop variable": ("for size in a:\n    pass\n", "for size in b:\n    pass\n", "size", "", ""),
    "walrus": ("send(size := 1)\n", "send(size := 2)\n", "size", "", ""),
    "type alias": ("type Size = int\n", "type Size = str\n", "Size", "", ""),
    "export list": ("__all__ = ['a']\n", "__all__ = ['a', 'b']\n", "__all__", "", ""),
    "function renamed": (
        "def old():\n    return 1\n",
        "def new():\n    return 1\n",
        "",
        "old",
        "new",
    ),
    "function removed": (
        "def low():\n    return 1\n\n\ndef high():\n    return 2\n",
        "def low():\n    return 1\n",
        "",
        "high",
        "",
    ),
    "function became async": (
        "def load():\n    return 1\n",
        "async def load():\n    return 1\n",
        "load",
        "",
        "",
    ),
    "function became a class": (
        "def load():\n    return 1\n",
        "class load:\n    size = 1\n",
        "load",
        "",
        "",
    ),
    "decorator": (
        "@first\ndef load():\n    return 1\n",
        "@second\ndef load():\n    return 1\n",
        "load",
        "",
        "",
    ),
    "decorator added": (
        "def load():\n    return 1\n",
        "@first\ndef load():\n    return 1\n",
        "load",
        "",
        "",
    ),
    "decorator order": (
        "@first\n@second\ndef load():\n    return 1\n",
        "@second\n@first\ndef load():\n    return 1\n",
        "load",
        "",
        "",
    ),
    "method decorator": (
        "class Box:\n    @first\n    def size(self):\n        return 1\n",
        "class Box:\n    @second\n    def size(self):\n        return 1\n",
        "Box.size",
        "",
        "",
    ),
    "base replaced": (
        "class Box(list):\n    size = 1\n",
        "class Box(dict):\n    size = 1\n",
        "Box",
        "",
        "",
    ),
    "metaclass": (
        "class Box(metaclass=First):\n    size = 1\n",
        "class Box(metaclass=Second):\n    size = 1\n",
        "Box",
        "",
        "",
    ),
    "class attribute": (
        "class Box:\n    low = 1\n    size = 1\n",
        "class Box:\n    low = 1\n    size = 2\n",
        "Box.size",
        "",
        "",
    ),
    "method renamed": (
        "class Box:\n    def old(self):\n        return 1\n",
        "class Box:\n    def new(self):\n        return 1\n",
        "",
        "Box.old",
        "Box.new",
    ),
    "method moved to another class": (
        "class A:\n    low = 1\n\n    def size(self):\n        return 1\n\n\nclass B:\n"
        "    low = 1\n",
        "class A:\n    low = 1\n\n\nclass B:\n    low = 1\n\n    def size(self):\n"
        "        return 1\n",
        "",
        "A.size",
        "B.size",
    ),
    "override added": (
        "class A:\n    def size(self):\n        return 1\n\n\nclass B(A):\n    pass\n",
        "class A:\n    def size(self):\n        return 1\n\n\n"
        "class B(A):\n    def size(self):\n        return 2\n",
        "",
        "",
        "B.size",
    ),
    "import source": ("from first import load\n", "from second import load\n", "load", "", ""),
    "import level": ("from .first import load\n", "from ..first import load\n", "load", "", ""),
    "import alias": ("import first as store\n", "import second as store\n", "store", "", ""),
    "import renamed": (
        "from first import load\n",
        "from first import load as read\n",
        "",
        "load",
        "read",
    ),
    "module replaced": ("import json\n", "import re\n", "", "json", "re"),
    "guarded import": (
        "try:\n    import fast as store\nexcept ImportError:\n    import slow as store\n",
        "try:\n    import fast as store\nexcept ImportError:\n    import steady as store\n",
        "store",
        "",
        "",
    ),
    "condition of a definition": (
        "if first:\n    def load():\n        return 1\nelse:\n    def load():\n        return 2\n",
        "if second:\n    def load():\n        return 1\nelse:\n    def load():\n        return 2\n",
        "load",
        "",
        "",
    ),
    "definition became conditional": (
        "def load():\n    return 1\n",
        "if first:\n    def load():\n        return 1\n",
        "load",
        "",
        "",
    ),
    "accented name": ("größe = 1\n", "größe = 2\n", "größe", "", ""),
    "walrus in a test": (
        "if (size := 3) > 1:\n    low = 1\n",
        "if (size := 4) > 1:\n    low = 1\n",
        "size low",
        "",
        "",
    ),
    "name bound in a case": (
        "match first:\n    case 1:\n        size = 3\n",
        "match first:\n    case 1:\n        size = 4\n",
        "size",
        "",
        "",
    ),
}


@pytest.mark.parametrize("picks", cases(BINDINGS))
def test_only_names_with_another_value_are_marked(align, picks):
    ((_, old, new), _) = both(BINDINGS, picks)
    changed, lost, gained = (set(text.split()) for text in BINDINGS[picks[0]][2:])
    for pair, left, right in (((old, new), lost, gained), ((new, old), gained, lost)):
        base, head = align(*pair)
        assert names(base.bindings) == changed | left
        assert names(head.bindings) == changed | right
        assert (names(base.absent), names(head.absent)) == (right, left)
        assert not base.defaults and not head.defaults


# The parameters whose default differs. Reading the function itself is not a change.
DEFAULTS = {
    "positional": ("def load(a, b=1):\n    return a\n", "def load(a, b=2):\n    return a\n", "b"),
    "one of two": ("def load(a=1, b=1):\n    pass\n", "def load(a=1, b=2):\n    pass\n", "b"),
    "keyword only": ("def load(a, *, b=1):\n    pass\n", "def load(a, *, b=2):\n    pass\n", "b"),
    "name": ("def load(a=first):\n    pass\n", "def load(a=second):\n    pass\n", "a"),
    "number and truth": ("def load(a=0):\n    pass\n", "def load(a=False):\n    pass\n", "a"),
    "async function": ("async def load(a=1):\n    pass\n", "async def load(a=2):\n    pass\n", "a"),
    "method": (
        "class Box:\n    def load(self, a=1):\n        pass\n",
        "class Box:\n    def load(self, a=[]):\n        pass\n",
        "a",
    ),
}


def test_only_the_changed_default_is_marked(align):
    for name, old, new in both(DEFAULTS, DEFAULTS):
        wanted = {DEFAULTS[name.removesuffix(", reversed")][2]}
        for side in align(old, new):
            assert {parameter for _, parameter in side.defaults} == wanted, name
            assert not operations(side) and not filled(side, ("bindings", "absent")), name


# No operation differs. The second table may still note documentation, order or annotations.
SAME = {
    "comment": ("def load():\n    return 1\n", "# Why.\ndef load():  # How.\n    return 1\n"),
    "blank lines": ("a = 1\nb = 2\n", "\n\na = 1\n\n\nb = 2\n\n"),
    "indentation": ("def load():\n  return 1\n", "def load():\n\treturn 1\n"),
    "line breaks": ("a = send(1, 2)\n", "a = send(\n    1,\n    2,\n)\n"),
    "continuation": ("a = 1 + 2\n", "a = 1 + \\\n    2\n"),
    "line endings": ("a = '''x\ny'''\nb = 1\n", "a = '''x\r\ny'''\r\nb = 1\r\n"),
    "semicolon": ("a()\nb()\n", "a(); b()\n"),
    "parentheses": ("a = b\nc = 1 + 2 + 3\n", "a = (b)\nc = ((1 + 2) + 3)\n"),
    "quotes": ("a = 'x' + f'{b}'\n", 'a = "x" + f"{b}"\n'),
    "joined text": ("a = 'xy'\n", "a = 'x' 'y'\n"),
    "raw prefix": ("a = 'xy'\n", "a = r'xy'\n"),
    "text prefix": ("a = 'xy'\n", "a = u'xy'\n"),
    "escape": ("a = 'A'\n", "a = '\\x41'\n"),
    "number spelling": ("a = 1000\nb = 0.5\n", "a = 0x3e8\nb = 5e-1\n"),
    "normalized name": ("fine = 1\nsend(fine)\n", "\ufb01ne = 1\nsend(\ufb01ne)\n"),
    "same file": ("def load(a: int = 1):\n    'Doc.'\n    return a\n",) * 2,
}
QUIET = {
    "function documentation": (
        "def load():\n    'Old.'\n    return 1\n",
        "def load():\n    'New.'\n    return 1\n",
    ),
    "documentation added": (
        "def load():\n    return 1\n",
        "def load():\n    'New.'\n    return 1\n",
    ),
    "class documentation": ("class Box:\n    'Old.'\n", "class Box:\n    'New.'\n"),
    "module documentation": ("'Old.'\na = 1\n", "'New.'\na = 1\n"),
    "functions reordered": (
        "def low():\n    return 1\n\n\ndef high():\n    return 2\n",
        "def high():\n    return 2\n\n\ndef low():\n    return 1\n",
    ),
    "methods reordered": (
        "class Box:\n    def low(self):\n        return 1\n\n    def high(self):\n"
        "        return 2\n",
        "class Box:\n    def high(self):\n        return 2\n\n    def low(self):\n"
        "        return 1\n",
    ),
    "imports reordered": ("import json\nimport re\n", "import re\nimport json\n"),
    "parameter annotation": ("def load(a: int):\n    pass\n", "def load(a: str):\n    pass\n"),
    "annotation added": ("def load(a):\n    pass\n", "def load(a: str) -> str:\n    pass\n"),
}


def test_text_without_another_operation_has_no_mark(align):
    wrong = []
    for name, old, new in both(SAME | QUIET, SAME | QUIET):
        for side in align(old, new):
            noted = filled(
                side, NAMED if name.removesuffix(", reversed") in QUIET else (*NAMED, *NOTES)
            )
            if operations(side) or noted:
                wrong.append((name, operations(side), noted))
    assert not wrong


# Behavior can differ although no expression inside a function does. One entry is enough.
NOTED = {
    "documentation": ("def load():\n    'Old.'\n", "def load():\n    'New.'\n"),
    "module documentation": ("'Old.'\nsend(__doc__)\n", "'New.'\nsend(__doc__)\n"),
    "parameter annotation": ("def load(a: int):\n    pass\n", "def load(a: str):\n    pass\n"),
    "return annotation": ("def load() -> int:\n    pass\n", "def load() -> str:\n    pass\n"),
    "field annotation": ("class Box:\n    size: int\n", "class Box:\n    size: str\n"),
    "field became shared": (
        "class Box:\n    size: int = 1\n",
        "class Box:\n    size: ClassVar[int] = 1\n",
    ),
    "field order": (
        "@dataclass\nclass Box:\n    low: int\n    high: int\n",
        "@dataclass\nclass Box:\n    high: int\n    low: int\n",
    ),
    "member order": (
        "class Color(Enum):\n    RED = auto()\n    BLUE = auto()\n",
        "class Color(Enum):\n    BLUE = auto()\n    RED = auto()\n",
    ),
    "registration order": (
        "@register\ndef low():\n    pass\n\n\n@register\ndef high():\n    pass\n",
        "@register\ndef high():\n    pass\n\n\n@register\ndef low():\n    pass\n",
    ),
    "call order": ("send(1)\nsend(2)\n", "send(2)\nsend(1)\n"),
    "definition used before": ("size = 1\nkept = size\n", "kept = size\nsize = 1\n"),
    "call": ("send(1)\n", "send(2)\n"),
    "call added": ("a = 1\n", "a = 1\nsend(a)\n"),
    "name deleted": ("size = 1\n", "size = 1\ndel size\n"),
    "comment became code": ("# size = 1\nlow = 1\n", "size = 1\nlow = 1\n"),
    "parameter renamed": ("def load(a):\n    pass\n", "def load(b):\n    pass\n"),
    "parameter added": ("def load(a):\n    pass\n", "def load(a, b):\n    pass\n"),
    "parameter order": ("def load(a, b):\n    pass\n", "def load(b, a):\n    pass\n"),
    "default added": ("def load(a):\n    pass\n", "def load(a=1):\n    pass\n"),
    "keyword only": ("def load(a, b):\n    pass\n", "def load(a, *, b):\n    pass\n"),
    "positional only": ("def load(a, b):\n    pass\n", "def load(a, /, b):\n    pass\n"),
    "star parameter": ("def load(*a):\n    pass\n", "def load(**a):\n    pass\n"),
    "type parameter": ("def load[T]():\n    pass\n", "def load[T: int]():\n    pass\n"),
    "slots": ("class Box:\n    __slots__ = ('a',)\n", "class Box:\n    __slots__ = ('a', 'b')\n"),
    "class keyword": ("class Box(A, x=1):\n    pass\n", "class Box(A, x=2):\n    pass\n"),
    "type checking import": (
        "if TYPE_CHECKING:\n    from first import Box\n",
        "if TYPE_CHECKING:\n    from second import Box\n",
    ),
    "side effect import": ("a = 1\n", "import signals.handlers\na = 1\n"),
    "star import": ("from first import *\n", "from second import *\n"),
    "star import replaced": ("from first import *\n", "from first import load\n"),
    "assignments swapped": ("size = 1\nsize = 2\n", "size = 2\nsize = 1\n"),
    "definitions swapped": (
        "def load():\n    return 1\n\n\ndef load():\n    return 2\n",
        "def load():\n    return 2\n\n\ndef load():\n    return 1\n",
    ),
    "import order": ("import first\nimport second\n", "import second\nimport first\n"),
    "import behind a call": ("import first\nsend(1)\n", "send(1)\nimport first\n"),
    "import below a definition": (
        "from first import load\n\n\ndef load():\n    pass\n",
        "def load():\n    pass\n\n\nfrom first import load\n",
    ),
}


def test_an_edit_with_a_possible_effect_leaves_a_trace(align):
    silent = []
    for name, old, new in both(NOTED, NOTED):
        if not any(operations(side) or filled(side) for side in align(old, new)):
            silent.append(name)
    assert not silent


# Every pair is its own smallest operation, wherever it stands.
SWAPS = {
    "number": ("1", "2"),
    "text": ("'x'", "'y'"),
    "nothing and zero": ("None", "0"),
    "one and true": ("1", "True"),
    "whole and real": ("1", "1.0"),
    "name": ("u", "v"),
    "call": ("u", "u()"),
    "argument": ("u()", "u(1)"),
    "attribute": ("u.x", "u.y"),
    "access": ("u[0]", "u.x"),
    "operator": ("u + 1", "u - 1"),
    "comparator": ("u < 1", "u <= 1"),
    "connective": ("u and v", "u or v"),
    "negation": ("u", "not u"),
    "length": ("[u]", "[u, v]"),
}
# The dot stands for the changed expression.
PLACES = """
return (.)
x = (.)
x, y = p, (.)
p.x = (.)
x: int = (.)
p.x += (.)
del p[(.)]
assert (.)
assert p, (.)
raise (.)
raise p from (.)
yield (.)
yield from (.)
if (.):|    pass
if p:|    pass|elif (.):|    pass
if p:|    pass|else:|    send((.))
while (.):|    pass
for x in (.):|    pass
for x in p:|    send((.))
for x in p:|    pass|else:|    send((.))
with (.):|    pass
with p as x, (.) as y:|    pass
with p:|    send((.))
try:|    send((.))|except p:|    pass
try:|    pass|except p:|    send((.))
try:|    pass|except p:|    pass|else:|    send((.))
try:|    pass|finally:|    send((.))
match (.):|    case 1:|        pass
match p:|    case 1:|        send((.))
def inner():|    return (.)
async def inner():|    await (.)
async def inner():|    async for x in (.):|        pass
async def inner():|    async with (.):|        pass
(.)[p]
send(p, (.), q)
send(p, k=(.))
send(p, *(.))
send(p, **(.))
p[(.):q]
p[q:(.)]
p[::(.)]
[p, (.)]
{p, (.)}
{(.): p}
{p: (.)}
{**(.)}
[(.) for x in p]
[x for x in (.)]
[x for x in p if (.)]
{x: (.) for x in p}
send((.) for x in p)
[y for x in p for y in (.)]
lambda: (.)
(.) if p else q
p if (.) else q
p if q else (.)
p and (.)
(.) or p
not (.)
-(.)
p @ (.)
(.) * p
p < (.)
p < (.) < q
f'{(.)}'
f'{p:{(.)}}'
send(x := (.))
"""
# The operation stands inside a unit that is marked as a whole.
COARSE = """
p[(.)] = q
try:|    pass|except (.):|    pass
try:|    pass|except* (.):|    pass
match p:|    case 1 if (.):|        pass
@(.)|def inner():|    pass
class Inner:|    x = (.)
class Inner:|    def low(self):|        return (.)
(.)(p)
(.).x(p)
"""


def swapped(place, name):
    """Both revisions of one swap. A leading call keeps a text from being documentation."""
    text = body("start(a)\n" + place.replace("|", "\n"))
    return [read(text.replace("(.)", f"(«{part}»)")) for part in SWAPS[name]]


def test_no_place_hides_an_edit(align):
    silent = []
    for place in filter(None, (PLACES + COARSE).split("\n")):
        for name in SWAPS:
            sides = align(*(source for source, _ in swapped(place, name)))
            if not all(operations(side) or filled(side) for side in sides):
                silent.append((place, name))
    assert not silent


@pytest.mark.parametrize("picks", cases(SWAPS))
def test_the_mark_does_not_depend_on_the_place(align, picks):
    wrong, noted = [], {"partial"} if COUNTED.issuperset(picks) else set()
    for place in PLACES.strip().split("\n"):
        sources = swapped(place, *picks)
        sides = align(*(source for source, _ in sources))
        for side, (_, expected) in zip(sides, sources, strict=True):
            if operations(side) != expected or filled(side) - noted:
                wrong.append((place, operations(side), filled(side)))
    assert not wrong


@pytest.mark.parametrize("table", [BODIES, FILES], ids=["bodies", "files"])
def test_both_revisions_name_the_same_edits(align, table):
    wrap = body if table is BODIES else str
    for name in table:
        base, head = align(*(read(wrap(text))[0] for text in table[name]))
        left, right = (
            {m.hunk for m in marks(side, "nodes", "after", "gaps")} for side in (base, head)
        )
        assert left == right, name


def test_separate_edits_keep_separate_hunks(align):
    old = body("send(1)\nif a:\n    send(2)\nreturn send(3)")
    new = body("send(4)\nif a:\n    send(5)\nreturn send(6)")
    for side, text in zip(align(old, new), (old, new), strict=True):
        found = {cut(text, mark.span): mark.hunk for mark in marks(side, "nodes", "after")}
        assert len(found) == len(set(found.values())) == 3


def test_a_gap_belongs_to_its_own_block(align):
    """The end of a test, of its branch and of its missing alternative share one position."""
    old = body("if a:\n    send(b)\nreturn c")
    for new, field in (
        (body("if a:\n    send(b)\n    post(b)\nreturn c"), "body"),
        (body("if a:\n    send(b)\nelse:\n    post(b)\nreturn c"), "orelse"),
    ):
        base, _ = align(old, new)
        lists = {
            id(value): key
            for node in walk(base.trees[P])
            for key, value in vars(node).items()
            if isinstance(value, list)
        }
        assert [lists[key] for key, _ in base.gaps] == [field]


def test_marks_name_their_kind_and_file(align):
    old = (
        body("send(a)\nreturn 1")
        + "size = 1\n\n\ndef low(x=1):\n    pass\n\n\ndef gone():\n    pass\n"
    )
    new = body("send(a)\npost(a)\nreturn 2") + "size = 2\n\n\ndef low(x=2):\n    pass\n"
    for side in align(old, new):
        for group, kind in KINDS.items():
            rows = getattr(side, group).values()
            flat = [m for row in rows for m in (row.values() if isinstance(row, dict) else [row])]
            assert {(m.kind, m.path) for m in flat} <= {(kind, P)}, group


# The definition that holds the changed number.
OWNERS = {
    "def run():\n    return 1\n": "run",
    "def run():\n    return [1 for x in a]\n": "run",
    "def run():\n    return lambda: 1\n": "run.<lambda>",
    "def run():\n    return lambda: lambda: 1\n": "run.<lambda>.<lambda>",
    "def run():\n    return [lambda: 1 for x in a]\n": "run.<lambda>",
    "def run():\n    def low():\n        return 1\n\n    return low\n": "run.low",
    "def run():\n    def low():\n        return lambda: 1\n\n    return low\n": "run.low.<lambda>",
    "class Box:\n    def run(self):\n        return 1\n": "Box.run",
    "class Box:\n    def run(self):\n        return lambda: 1\n": "Box.run.<lambda>",
    "def run():\n    class Box:\n        def low(self):\n            return 1\n": "run.Box.low",
}


def test_a_mark_names_the_definition_around_it(align):
    for text, owner in OWNERS.items():
        for side in align(text, text.replace("1", "2")):
            found = {mark.symbol for mark in marks(side, "nodes", "after", "gaps")}
            assert found == {f"{P}::{owner}"}, text


# A name that one revision lacks. Its place is the next statement of the block, else its end.
PLACED = {
    "in front": ("«»low = 1\n", "size = 1\nlow = 1\n"),
    "between": ("low = 1\n«»high = 2\n", "low = 1\nsize = 1\nhigh = 2\n"),
    "at the end": ("low = 1«»\n", "low = 1\nsize = 1\n"),
    "at the end of a class": (
        "class Box:\n    low = 1«»\n\n\nhigh = 2\n",
        "class Box:\n    low = 1\n    size = 1\n\n\nhigh = 2\n",
    ),
    "function": (
        "def low():\n    pass\n\n\n«»def high():\n    pass\n",
        "def low():\n    pass\n\n\ndef size():\n    pass\n\n\ndef high():\n    pass\n",
    ),
    "method": (
        "class Box:\n    def low(self):\n        pass\n\n    «»def high(self):\n        pass\n",
        "class Box:\n    def low(self):\n        pass\n\n    def size(self):\n        pass\n\n"
        "    def high(self):\n        pass\n",
    ),
}


def test_a_missing_name_has_the_place_of_its_statement(align):
    for name, (short, long) in PLACED.items():
        plain, spans = read(short)
        for side in (align(plain, long)[0], align(long, plain)[1]):
            assert [mark.span for row in side.absent.values() for mark in row.values()] == spans, (
                name
            )


# A statement that runs while its module or class starts, and the scope that lists it.
STARTED = {
    "constant": ("«size = 1»\n", "«size = 2»\n", "<module>"),
    "default": ("«def low(n=1):\n    pass»\n", "«def low(n=2):\n    pass»\n", "<module>"),
    "annotation": ("«def low(n: int):\n    pass»\n", "«def low(n: str):\n    pass»\n", "<module>"),
    "result": ("«def low() -> int:\n    pass»\n", "«def low() -> str:\n    pass»\n", "<module>"),
    "decorator": ("@a\n«def low():\n    pass»\n", "@b\n«def low():\n    pass»\n", "<module>"),
    "default of a method": (
        "class Box:\n    «def low(self, n=1):\n        pass»\n",
        "class Box:\n    «def low(self, n=2):\n        pass»\n",
        "Box",
    ),
    "body": ("def low():\n    return 1\n", "def low():\n    return 2\n", ""),
    "postponed annotation": (
        "from __future__ import annotations\n\n\ndef low(n: int):\n    pass\n",
        "from __future__ import annotations\n\n\ndef low(n: str):\n    pass\n",
        "",
    ),
}


def test_a_changed_statement_at_startup_is_listed_as_a_whole(align):
    for name, (old, new, scope) in STARTED.items():
        sources = read(old), read(new)
        sides = align(*(text for text, _ in sources))
        for side, (_, spans) in zip(sides, sources, strict=True):
            found = {(mark.symbol, mark.span) for mark in marks(side, "startup")}
            assert found == {(f"{P}::{scope}", span) for span in spans}, name


# An operation that ran at startup. The test reads what it left, so the record says `binding`.
LEFT = {
    "called function": "def make():\n    return «1»\n\n\nsize = make()\n",
    "initializer": (
        "class Box:\n    def __init__(self):\n        self.low = «1»\n\n\nsize = Box()\n"
    ),
    "first of two": (
        "def low(n):\n    return n + «1»\n\n\ndef make():\n    return low(1) + 1\n\n\n"
        "size = make()\n"
    ),
    "derived": "def make():\n    return «1»\n\n\nlow = make()\nsize = [low]\n",
}


@pytest.mark.parametrize("name", LEFT)
def test_an_operation_at_startup_counts_through_the_name_it_filled(align, name):
    from scripts.operation_harness import prove, worlds
    from scripts.operation_record import digest, reach

    test = "import app\n\n\ndef test_it():\n    assert app.size\n"
    text, (span,) = read(LEFT[name])
    lines = text.split("\n")
    row, start, _, end = span
    lines[row - 1] = f"{lines[row - 1][:start]}2{lines[row - 1][end:]}"
    pair = [{"app.py": x, "test_app.py": test} for x in (text, "\n".join(lines))]
    proof, reason = prove(worlds(*pair), "test_app.py", "test_it")
    assert proof is not None, reason
    record = reach([*map(digest, pair)], "test_app.py::test_it", proof)
    for side in ("base", "head"):
        found = [(x["kind"], x["span"]) for x in record[side]["arrivals"]]
        assert found == [("binding", list(span))]


def test_a_file_in_one_revision_is_listed_there(align):
    from scripts import operation_targets

    kept = {P: "def load():\n    return 1\n"}
    base, head = operation_targets.align(kept, kept | {"extra.py": "size = 1\n"})
    assert (base.files, head.files) == (set(), {"extra.py"})
    base, head = operation_targets.align(kept | {"extra.py": "size = 1\n"}, kept)
    assert (base.files, head.files) == ({"extra.py"}, set())
    assert not operations(base) and not operations(head)


def test_deferred_annotations_only_change_the_mode(align):
    text = "def load(a: Box) -> Box:\n    return a\n"
    later = "from __future__ import annotations\n" + text
    for base, head in ((text, later), (later, text)):
        sides = align(base, head)
        assert any(side.modes == {P} for side in sides)
        assert not any(operations(side) or side.defaults for side in sides)
        assert not any(names(side.bindings) - {"annotations"} for side in sides)


def test_other_files_do_not_receive_marks(align):
    from scripts import operation_targets

    text = "def load():\n    return 1\n"
    sides = operation_targets.align(
        {P: text, "b.py": text}, {P: text, "b.py": text.replace("1", "2")}
    )
    for side in sides:
        assert {mark.path for mark in marks(side, "nodes", "after", "gaps")} == {"b.py"}


def test_alignment_repeats(align):
    old, new = (read(body(text))[0] for text in BODIES["added at two places"])
    first, second = align(old, new), align(old, new)
    for left, right in zip(first, second, strict=True):
        assert marks(left, "nodes", "after", "gaps") == marks(right, "nodes", "after", "gaps")


def test_marks_do_not_depend_on_the_order_of_a_set(align):
    """Python gives text another hash in every process."""
    names = "low high size kept shut near wide deep".split()
    old = f"def run({', '.join(f'{name}: int = 1' for name in names)}):\n    pass\n"
    code = "import sys; from scripts.operation_targets import align\n"
    code += "sides = align({'a.py': sys.argv[1]}, {'a.py': sys.argv[2]})\n"
    code += "tables = 'defaults startup signed others described'.split()\n"
    code += "print([list(getattr(side, name).values()) for side in sides for name in tables])"
    root = Path(__file__).resolve().parents[1]
    seen = {
        run(
            [sys.executable, "-B", "-c", code, old, old.replace("int = 1", "str = 2")],
            env=environ | {"PYTHONHASHSEED": seed},
            cwd=root,
            check=True,
            capture_output=True,
        ).stdout
        for seed in "123"
    }
    assert len(seen) == 1 and b"Mark" in seen.pop()


@pytest.mark.parametrize("text", ["def load(:\n", "return\n x", "a = '\x00'\n"])
def test_text_that_does_not_parse_is_refused(align, text):
    with pytest.raises((SyntaxError, ValueError)):
        align("a = 1\n", text)


RAISES = "def low(n=0):\n    raise ValueError(n)\n\n\n"
FAILING = "with pytest.raises(ValueError): "
SYSTEM = "import sys\n\n"
SUPPRESS = "from contextlib import suppress\n\n"
BRANCH = "def run(n):\n        if n:\n            return 1\n        return 2\n"
BOX = """class Box:
    kept = 1

    @property
    def size(self):
        if self.kept > 5:
            return 0
        return self.kept

    @size.setter
    def size(self, new):
        self.kept = new
"""
CHOICE = """def run(n):
    match n:
        case 1:
            return 'one'
        case 2:
            return 'two'
"""
LOADS = {"one.py": "def load():\n    return 1\n", "two.py": "def load():\n    return 2\n"}
FILLS = {"shared.py": "kept = []\n"}
FILLS |= {
    f"{name}.py": f"import shared\n\nshared.kept.append('{name}')\n" for name in ("one", "two")
}
# A program in both revisions and statements of a test. `met` evaluates the edit in both, `idle`
# in neither, and `felt` may notice it in another way, which rules out a proof of avoidance.
PROGRAMS = {
    "conditional arm": (
        "def run(n):\n    return 0 if n else n\n",
        "def run(n):\n    return 0 if n else n + 1\n",
        {"app.run(0)": "met", "app.run(5)": "idle"},
    ),
    "lambda body": (
        "def run(n):\n    return lambda: n\n",
        "def run(n):\n    return lambda: n + 1\n",
        {"app.run(1)()": "met", "app.run(1)": "idle"},
    ),
    "comprehension element": (
        "def run(a):\n    return [n for n in a]\n",
        "def run(a):\n    return [n + 1 for n in a]\n",
        {"app.run([1])": "met", "app.run([])": "idle"},
    ),
    "operand behind a call": (
        RAISES + "def run(n):\n    return low(n) + n\n",
        RAISES + "def run(n):\n    return low(n) + n.real\n",
        {FAILING + "app.run(5)": "idle"},
    ),
    "index of a target": (
        RAISES + "def run(a):\n    a[0] = low()\n",
        RAISES + "def run(a):\n    a[1] = low()\n",
        {FAILING + "app.run([1, 2])": "idle"},
    ),
    "method of a local class": (
        "def run():\n    class Box:\n        def size(self):\n            return 1\n"
        "    return Box\n",
        "def run():\n    class Box:\n        def size(self):\n            return 2\n"
        "    return Box\n",
        {"app.run()().size()": "met", "app.run()": "idle"},
    ),
    "definition under a condition": (
        "if True:\n    " + BRANCH,
        "if True:\n    " + BRANCH.replace("1", "3"),
        {"app.run(1)": "met", "app.run(0)": "idle"},
    ),
    "fallback definition": (
        "try:\n    from missing import run\nexcept ImportError:\n    " + BRANCH,
        "try:\n    from missing import run\nexcept ImportError:\n    " + BRANCH.replace("1", "3"),
        {"app.run(1)": "felt", "app.run(0)": "idle"},
    ),
    "last of two definitions removed": (
        "def run():\n    return 1\n\n\ndef run():\n    return 2\n",
        "def run():\n    return 1\n",
        {"app.run()": "met", "app": "idle"},
    ),
    "hidden definition removed": (
        "def run():\n    return 1\n\n\ndef run():\n    return 2\n",
        "def run():\n    return 2\n",
        {"app.run()": "idle"},
    ),
    "hidden definition": (
        "def run():\n    return 1\n\n\ndef run():\n    return 2\n",
        "def run():\n    return 3\n\n\ndef run():\n    return 2\n",
        {"app.run()": "idle"},
    ),
    "overload stub": (
        "from typing import overload\n\n\n@overload\ndef run(n: int) -> int: ...\n\n\n"
        "def run(n):\n    return n\n",
        "from typing import overload\n\n\n@overload\ndef run(n: int) -> str: ...\n\n\n"
        "def run(n):\n    return n\n",
        {"app.run(1)": "idle"},
    ),
    "getter branch": (
        BOX,
        BOX.replace("return 0", "return 9"),
        {
            "box = app.Box(); box.size = 9; box.size": "met",
            "box = app.Box(); box.size = 9": "idle",
            "app.Box().size": "idle",
        },
    ),
    "setter body": (
        BOX,
        BOX.replace("= new", "= new + 1"),
        {"box = app.Box(); box.size = 3": "met", "app.Box().size": "idle"},
    ),
    "block for direct use": (
        "size = 1\nif __name__ == '__main__':\n    size = 2\n",
        "size = 1\nif __name__ == '__main__':\n    size = 3\n",
        {"app.size": "idle"},
    ),
    "text prefix": (
        "def run():\n    return u'x'\n",
        "def run():\n    return 'x'\n",
        {"app.run()": "idle"},
    ),
    "default value": (
        "def run(n=1):\n    return n\n",
        "def run(n=2):\n    return n\n",
        {"app.run()": "met", "app.run(5)": "idle", "app.run(n=5)": "idle"},
    ),
    "override in a subclass": (
        "class A:\n    def size(self):\n        return 1\n\n\nclass B(A):\n    pass\n",
        "class A:\n    def size(self):\n        return 1\n\n\n"
        "class B(A):\n    def size(self):\n        return 2\n",
        {"app.B().size()": "met", "app.A().size()": "idle", "app.B()": "idle"},
    ),
    "base replaced": (
        "class A:\n    size = 1\n\n\nclass B:\n    size = 2\n\n\nclass C(A):\n    pass\n",
        "class A:\n    size = 1\n\n\nclass B:\n    size = 2\n\n\nclass C(B):\n    pass\n",
        {"app.C().size": "met", "app.A().size": "idle"},
    ),
    "statement added": (
        "def run(n):\n    if n:\n        return 1\n    return 2\n",
        "def run(n):\n    if n:\n        return 1\n    n = 3\n    return 2\n",
        {"app.run(0)": "met", "app.run(1)": "idle"},
    ),
    "statement behind a return": (
        RAISES + "def run():\n    return 1\n    low(1)\n",
        RAISES + "def run():\n    return 1\n    low(2)\n",
        {"app.run()": "idle"},
    ),
    "handler type": (
        RAISES
        + "def run(n):\n    try:\n        n and low(n)\n    except KeyError:\n        pass\n",
        RAISES
        + "def run(n):\n    try:\n        n and low(n)\n    except IndexError:\n        pass\n",
        {FAILING + "app.run(1)": "met", "app.run(0)": "idle"},
    ),
    "second pattern": (
        CHOICE,
        CHOICE.replace("case 2", "case 3"),
        {"app.run(1)": "idle", "app.run(2)": "met", "app.run(5)": "met"},
    ),
    "second body": (
        CHOICE,
        CHOICE.replace("'two'", "'2'"),
        {"app.run(1)": "idle", "app.run(2)": "met", "app.run(5)": "idle"},
    ),
    "case at the end": (
        CHOICE,
        CHOICE + "        case 3:\n            return 'three'\n",
        {"app.run(1)": "idle", "app.run(2)": "idle", "app.run(3)": "met", "app.run(5)": "met"},
    ),
    "guard of the second case": (
        CHOICE,
        CHOICE.replace("case 2", "case 2 if n"),
        {"app.run(1)": "idle", "app.run(2)": "met", "app.run(5)": "idle"},
    ),
    "second alternative": (
        CHOICE.replace("case 1", "case 1 | 2"),
        CHOICE.replace("case 1", "case 1 | 3"),
        {"app.run(1)": "idle", "app.run(3)": "felt"},
    ),
    "second element of a pattern": (
        CHOICE.replace("case 1", "case [1, 2]"),
        CHOICE.replace("case 1", "case [1, 3]"),
        {"app.run([5, 6])": "idle", "app.run([1, 3])": "felt"},
    ),
    "constant": (
        "size = 1\nlow = 1\n",
        "size = 2\nlow = 1\n",
        {"app.size": "met", "app.low": "idle"},
    ),
    "import source": (
        "from one import load\n",
        "from two import load\n",
        {"app.load()": "met"},
        LOADS,
    ),
    "star import source": (
        "from one import *\n",
        "from two import *\n",
        {"app.load()": "felt"},
        LOADS,
    ),
    "import below a definition": (
        "from one import load\n\n\ndef load():\n    return 3\n",
        "def load():\n    return 3\n\n\nfrom one import load\n",
        {"app.load()": "felt"},
        LOADS,
    ),
    "imports with effects": (
        "import one\nimport two\n",
        "import two\nimport one\n",
        {"shared.kept[0]": "felt"},
        FILLS,
    ),
    "import behind a call": (
        "import one\nimport shared\n\nshared.kept.append('app')\n",
        "import shared\n\nshared.kept.append('app')\nimport one\n",
        {"shared.kept[0]": "felt"},
        FILLS,
    ),
    "walrus at startup": (
        "if (size := 3) > 1:\n    low = 1\n",
        "if (size := 4) > 1:\n    low = 1\n",
        {"app.size": "felt"},
    ),
    "case at startup": (
        "match 1:\n    case 1:\n        size = 3\n",
        "match 1:\n    case 1:\n        size = 4\n",
        {"app.size": "felt"},
    ),
    "module documentation": (
        "'Old.'\ntext = __doc__\n",
        "'New.'\ntext = __doc__\n",
        {"app.__doc__": "felt", "app.text": "felt"},
    ),
    "class documentation": (
        "class Box:\n    'Old.'\n",
        "class Box:\n    'New.'\n",
        {"app.Box.__doc__": "felt", "app.Box()": "idle"},
    ),
    "function documentation": (
        "def run():\n    'Old.'\n",
        "def run():\n    'New.'\n",
        {"app.run.__doc__": "felt", "app.run()": "idle"},
    ),
    "module annotation": (
        "size: int = 1\n",
        "size: str = 1\n",
        {"app.__annotations__['size']": "felt", "app.size": "idle"},
    ),
    "function annotation": (
        "def run(n: int):\n    return n\n",
        "def run(n: str):\n    return n\n",
        {"app.run.__annotations__['n']": "felt", "app.run(1)": "idle"},
    ),
    "assignments swapped": ("size = 1\nsize = 2\n", "size = 2\nsize = 1\n", {"app.size": "felt"}),
    "definitions swapped": (
        "def run():\n    return 1\n\n\ndef run():\n    return 2\n",
        "def run():\n    return 2\n\n\ndef run():\n    return 1\n",
        {"app.run()": "felt"},
    ),
    "field order": (
        "from dataclasses import dataclass\n\n\n@dataclass\nclass Box:\n    low: int\n"
        "    high: int\n",
        "from dataclasses import dataclass\n\n\n@dataclass\nclass Box:\n    high: int\n"
        "    low: int\n",
        {"app.Box(1, 2)": "felt"},
    ),
    "name deleted": ("size = 1\n", "size = 1\ndel size\n", {"getattr(app, 'size', 0)": "felt"}),
    "other arm of an if": (
        "if 1:\n    size = 1\nelse:\n    size = 2\n",
        "if 1:\n    size = 1\nelse:\n    size = 3\n",
        {"app.size": "idle"},
    ),
    "arm of an if": (
        "if 1:\n    size = 1\nelse:\n    size = 2\n",
        "if 1:\n    size = 3\nelse:\n    size = 2\n",
        {"app.size": "met"},
    ),
    "arm of a nested if": (
        "if 1:\n    if 0:\n        size = 1\n    else:\n        size = 2\n    low = 1\n",
        "if 1:\n    if 0:\n        size = 3\n    else:\n        size = 2\n    low = 1\n",
        {"app.size": "idle", "app.low": "idle"},
    ),
    "undecided condition": (
        SYSTEM + "if sys.platform == 'win32':\n    size = 1\nelse:\n    size = 2\n",
        SYSTEM + "if sys.platform == 'win32':\n    size = 3\nelse:\n    size = 2\n",
        {"app.size": "open"},
    ),
    "handler that never runs": (
        "try:\n    size = 1\nexcept KeyError:\n    size = 2\n",
        "try:\n    size = 1\nexcept KeyError:\n    size = 3\n",
        {"app.size": "idle"},
    ),
    "handler that runs": (
        "try:\n    {}['low']\n    size = 1\nexcept KeyError:\n    size = 2\n",
        "try:\n    {}['low']\n    size = 1\nexcept KeyError:\n    size = 3\n",
        {"app.size": "met"},
    ),
    "fallback of an outside import": (
        "try:\n    from missing import size\nexcept ImportError:\n    size = 2\n",
        "try:\n    from missing import size\nexcept ImportError:\n    size = 3\n",
        {"app.size": "open"},
    ),
    "body of a with": (
        SUPPRESS + "with suppress(KeyError):\n    size = 1\n    low = 1\n",
        SUPPRESS + "with suppress(KeyError):\n    size = 2\n    low = 1\n",
        {"app.size": "met", "app.low": "idle"},
    ),
    "arm in a class body": (
        "class Box:\n    if 1:\n        size = 1\n    else:\n        size = 2\n",
        "class Box:\n    if 1:\n        size = 1\n    else:\n        size = 3\n",
        {"app.Box.size": "idle", "app.Box().size": "idle"},
    ),
    "case that never runs": (
        "match 1:\n    case 1:\n        size = 1\n    case _:\n        size = 2\n",
        "match 1:\n    case 1:\n        size = 1\n    case _:\n        size = 3\n",
        {"app.size": "idle"},
    ),
    "other handler that never runs": (
        "try:\n    size = 1\nexcept KeyError:\n    size = 2\n",
        "try:\n    size = 1\nexcept IndexError:\n    size = 2\n",
        {"app.size": "idle"},
    ),
    "case added that never runs": (
        "match 1:\n    case 1:\n        size = 1\n",
        "match 1:\n    case 1:\n        size = 1\n    case 2:\n        size = 2\n",
        {"app.size": "idle"},
    ),
    "changed condition": (
        "low = 4\nsize = 1\nif low > 2:\n    size = 2\n",
        "low = 1\nsize = 1\nif low > 2:\n    size = 2\n",
        {"app.low": "met", "app.size": "felt"},
    ),
    "condition with a name bound again": (
        "low = 4\nsize = 1\nif low > 2:\n    size = 2\n",
        "low = 4\nsize = 1\nlow = 1\nif low > 2:\n    size = 2\n",
        {"app.low": "felt", "app.size": "felt"},
    ),
    "condition with a name bound again in an inner block": (
        "size = 1\ntry:\n    low = 1\n    if 1:\n        high = low\nexcept KeyError:\n    pass\n"
        "if low > 2:\n    pass\nelse:\n    size = 2\n",
        "size = 1\ntry:\n    low = 1\n    if 1:\n        low = 4\n        high = low\n"
        "except KeyError:\n    pass\nif low > 2:\n    pass\nelse:\n    size = 2\n",
        {"app.size": "felt", "app.low": "felt"},
    ),
    "error under a changed name": (
        "low = 1\nsize = 1\ntry:\n    [5, 6][low]\n    size = 2\nexcept IndexError:\n    pass\n",
        "low = 2\nsize = 1\ntry:\n    [5, 6][low]\n    size = 2\nexcept IndexError:\n    pass\n",
        {"app.size": "felt"},
    ),
    "error without a handler that changes a name": (
        "low = 1\ntry:\n    [5, 6][low]\nexcept IndexError:\n    pass\nsize = 2\n",
        "low = 2\ntry:\n    [5, 6][low]\nexcept IndexError:\n    pass\nsize = 2\n",
        {"app.size": "idle"},
    ),
    "raise added": (
        "size = 1\ntry:\n    low = 1\n    size = 2\nexcept KeyError:\n    pass\n",
        "size = 1\ntry:\n    low = 1\n    raise KeyError\n    size = 2\n"
        "except KeyError:\n    pass\n",
        {"app.size": "felt", "app.low": "idle"},
    ),
    "break under a changed name": (
        "low = 1\nfor n in (1, 2, 3):\n    size = n\n    if n > low:\n        break\n",
        "low = 2\nfor n in (1, 2, 3):\n    size = n\n    if n > low:\n        break\n",
        {"app.size": "felt", "app.n": "felt"},
    ),
    "break added": (
        "for n in (1, 2, 3):\n    size = n\n",
        "for n in (1, 2, 3):\n    size = n\n    if n > 1:\n        break\n",
        {"app.size": "felt"},
    ),
    "else added": (
        "size = 1\nfor n in (1, 2):\n    low = n\n",
        "size = 1\nfor n in (1, 2):\n    low = n\nelse:\n    size = 2\n",
        {"app.size": "felt"},
    ),
    "other annotation behind a rebinding": (
        "size: int = 1\nsize = 2\n",
        "size = 2\nsize: str = 1\n",
        {"app.size": "felt"},
    ),
    "same assignment once more": (
        "size = 1\nsize = 2\n",
        "size = 1\nsize = 2\nsize = 1\n",
        {"app.size": "felt"},
    ),
    "name that becomes local": (
        "low = 1\n\n\ndef run(n):\n    if n:\n        return low\n    return 2\n",
        "low = 1\n\n\ndef run(n):\n    if n:\n        return low\n    low = 3\n    return 2\n",
        {"app.run(1)": "felt", "app.run(0)": "met"},
    ),
    "name that becomes global": (
        "low = 1\n\n\ndef run(n):\n    if n > 5:\n        pass\n    low = n\n    return low\n",
        "low = 1\n\n\ndef run(n):\n    if n > 5:\n        global low\n    low = n\n"
        "    return low\n",
        {"app.run(3)": "felt", "app.low": "idle"},
    ),
    "function that becomes a generator": (
        "def run(n):\n    if n:\n        return 1\n    return 2\n",
        "def run(n):\n    if n:\n        return 1\n    yield 2\n    return 2\n",
        {"app.run(1)": "felt", "app.run": "idle"},
    ),
    "nested function that becomes a generator": (
        "def run(n):\n    def low(n):\n        if n:\n            return 1\n        return 2\n\n"
        "    return low(n)\n",
        "def run(n):\n    def low(n):\n        if n:\n            return 1\n        yield 2\n\n"
        "    return low(n)\n",
        {"app.run(1)": "felt"},
    ),
    "name in a lambda that becomes local": (
        "low = 1\n\n\ndef run():\n    return lambda n: n or low or low\n",
        "low = 1\n\n\ndef run():\n    return lambda n: n or low or (low := 2)\n",
        {"app.run()(0)": "felt", "app.run()": "idle"},
    ),
    "positional parameter": (
        "def run(n):\n    return n\n",
        "def run(n, /):\n    return n\n",
        {"app.run(n=1)": "felt", "app.run": "idle"},
    ),
    "annotation of a nested function": (
        "def run():\n    def low(n: int):\n        return n\n\n    return low(1)\n",
        "def run():\n    def low(n: str):\n        return n\n\n    return low(1)\n",
        {"app.run()": "open"},
    ),
    "annotation in a local class": (
        "def run():\n    class Box:\n        size: int = 1\n\n    return Box.size\n",
        "def run():\n    class Box:\n        size: str = 1\n\n    return Box.size\n",
        {"app.run()": "open"},
    ),
    "annotation of a local name": (
        "def run():\n    size: int = 1\n    return size\n",
        "def run():\n    size: str = 1\n    return size\n",
        {"app.run()": "idle"},
    ),
    "target of a loop that is left early": (
        "def run(a):\n    for low, high in a:\n        yield low\n",
        "def run(a):\n    for high, low in a:\n        yield low\n",
        {"next(app.run([(1, 2)]))": "met", "app.run([(1, 2)])": "idle"},
    ),
    "call at startup": (
        "kept = []\nkept.append(1)\n",
        "kept = []\nkept.append(2)\n",
        {"app.kept[0]": "felt"},
    ),
}


def asked():
    rows = []
    for name, (base, head, statements, *more) in PROGRAMS.items():
        for statement, verdict in statements.items():
            case = f"{name}: {statement}"
            row = (base, head, statement, verdict, *(more or [{}]))
            rows.append(pytest.param(*row, id=case))
    return rows


@pytest.mark.parametrize(("base", "head", "statement", "verdict", "more"), asked())
def test_a_proof_follows_the_edit_and_not_its_surroundings(
    align, base, head, statement, verdict, more
):
    from scripts.operation_bypass import clear
    from scripts.operation_harness import prove, worlds

    imports = "".join(f"import {path[:-3]}\n" for path in ("app.py", *more))
    test = f"import pytest\n\n{imports}\n\ndef test_it():\n    {statement}\n"
    pair = worlds(*({"app.py": text, "test_app.py": test} | more for text in (base, head)))
    proof, reason = prove(pair, "test_app.py", "test_it")
    assert verdict != "met" or proof is not None, reason
    assert verdict not in ("idle", "open") or proof is None
    assert verdict == "idle" or clear(pair, "test_app.py", "test_it").failed


HELPERS = (
    RAISES
    + """def high(*a, **k):
    return a


class Gate:
    def __init__(self, shut):
        self.shut = shut

    def __enter__(self):
        if self.shut:
            raise ValueError
        return self

    def __exit__(self, *rest):
        return False


def run(n):
    box = [1, 2, 3]
"""
)
# The last statement of `run` in both revisions. In the first table `low(n)` and `Gate(n)` raise or
# an equal part is left out, so nothing that differs runs. A question mark tells that a proof of
# avoidance would hold too, but that the engine is allowed to refuse it.
BEHIND = """
low(n) + n -> low(n) - n ?
low(n) < 1 -> low(n) <= 1
low(n) < 1 -> low(n) < 1 < 5
n < 0 < 5 -> n < 0 <= 5
n < 0 < 5 -> n < 0 < 5 < 6
n - 1 and 5 -> n - 1 and 6
n - 1 and 5 -> n - 1 and 5 and 6
n or 5 -> n or 5 or 6
low(n) and 1 -> low(n) and 1 and 2
low(n) or 5 -> 0 or low(n) or 5 ?
[low(n)] -> [low(n), 1]
(low(n), 1) -> (low(n), 2)
{low(n)} -> {low(n), 1}
{1: low(n)} -> {1: low(n), 2: 1}
{low(n): 1} -> {low(n): 2}
f'{low(n)}' -> f'{low(n)}{n}'
f'{low(n)!r}' -> f'{low(n)!s}' ?
f'{low(n)}' -> f'{low(n):>5}' ?
high(low(n)) -> high(low(n), 1)
high(low(n)) -> high(low(n), a=1)
high(low(n), a=1) -> high(low(n), 2, a=1)
high(1, a=low(n)) -> high(1, 2, a=low(n)) ?
high(a=low(n)) -> high(a=low(n), b=1)
high(a=low(n)) -> high(b=low(n))
high(a=n, b=low(n)) -> high(c=n, b=low(n))
high(*low(n)) -> high(*low(n), 1)
high(**low(n)) -> high(**low(n), a=1)
box[low(n):] -> box[low(n):5] ?
box[low(n):5] -> box[low(n):6]
box[low(n), 1] -> box[low(n), 1, 2]
low(n)[0] -> low(n)[1]
low(n).real -> low(n).imag ?
low(n)(1) -> low(n)(2)
x = low(n) -> x = y = low(n)
x = low(n) -> y = low(n)
x, y = low(n) -> y, x = low(n)
x = high(low(n), 1) -> x = y = high(low(n), 2)
box[0] = low(n) -> box[1] = low(n)
n += low(n) -> n -= low(n) ?
del low(n)[0] -> del low(n)[1]
del low(n)[0] -> del low(n)[0], box[0]
raise low(n) -> raise low(n) from n
raise KeyError(low(n)) -> raise KeyError(low(n), 1)
assert low(n) -> assert low(n), 'x' ?
with low(n): pass -> with low(n) as x: pass
with Gate(n): pass -> with Gate(n) as x: pass
with Gate(n) as x: pass -> with Gate(n) as y: pass
with Gate(n): pass -> with Gate(n), Gate(0): pass
for x in low(n): pass -> for y in low(n): pass
for x in (): pass -> for y in (): pass ?
[x for x in low(n)] -> [x for x in low(n) if x]
[x for x in ()] -> [x for x in () if x]
[x for x in ()] -> [y for y in ()]
[x for x in low(n)] -> [x + 1 for x in low(n)]
(x := low(n)) -> (y := low(n)) ?
n if n else 2 -> n if n else 3
lambda: 1 -> lambda: 2
"""
# Every part that both revisions have is evaluated, also when the last one ends the expression.
BEYOND = """
high(n) -> high(n, 1)
high(n) -> high(2, n)
high(n) -> high(n, a=1)
high(a=n) -> high(b=n)
high(n, a=1) -> high(n, 2, a=1)
[n] -> [n, 1]
(1, n) -> (1, 2, n)
{n} -> {n, 5}
{1: n} -> {1: n, 2: 1}
{1: n} -> {**{}, 1: n}
f'{n}' -> f'{n}{n}'
f'{n}' -> f'{n:>5}'
n < 5 < 9 -> n < 5 <= 9
n < 5 -> n < 5 < 9
n < 0 -> n < 0 < 5
n and 5 -> n and 5 and 6
n and 0 -> n and 0 and 5
0 or n -> 0 or n or 5
n and 5 -> n or 5
box[n:] -> box[n:5]
x = n -> x = y = n
n += 1 -> n -= 1
raise ValueError(n) -> raise ValueError(n) from None
with Gate(0): pass -> with Gate(0) as x: pass
with Gate(0) as x: pass -> with Gate(0) as y: pass
with Gate(0): pass -> with Gate(0), Gate(0): pass
for x in box: raise ValueError(n) -> for y in box: raise ValueError(n)
del box[0] -> del box[1]
del box[0] -> del box[0], box[1]
[x for x in box] -> [x for x in box if x]
[x for x in box] -> [y for y in box]
(x := n) -> (y := n)
"""


def parts(table):
    for row in table.strip().split("\n"):
        yield pytest.param(*row.removesuffix(" ?").split(" -> "), not row.endswith("?"), id=row)


def judged(old, new):
    """Is there a proof of arrival, and is there one of avoidance?"""
    from scripts.operation_bypass import clear
    from scripts.operation_harness import prove, worlds

    test = "import app\n\n\ndef test_it():\n    try:\n        app.run(1)\n"
    test += "    except ValueError:\n        pass\n"
    pair = worlds(*({"app.py": f"{HELPERS}    {x}\n", "test_app.py": test} for x in (old, new)))
    proof, _ = prove(pair, "test_app.py", "test_it")
    return proof is not None, not clear(pair, "test_app.py", "test_it").failed


@pytest.mark.parametrize(("old", "new", "decided"), parts(BEHIND))
def test_a_part_that_never_runs_supports_no_arrival(align, old, new, decided):
    for pair in ((old, new), (new, old)):
        reached, cleared = judged(*pair)
        assert not reached
        assert cleared or not decided


@pytest.mark.parametrize(("old", "new", "decided"), parts(BEYOND))
def test_another_number_of_parts_counts_once_the_equal_ones_are_there(align, old, new, decided):
    assert [judged(old, new), judged(new, old)] == [(True, False)] * 2


@pytest.mark.parametrize("path", ["low.py", "low/__init__.py"])
@pytest.mark.parametrize(("base", "head"), [("", "size = 1\n"), ("size = 1\n", ""), ("", "")])
def test_an_empty_file_is_a_revision_like_any_other(align, path, base, head):
    from scripts.operation_bypass import clear
    from scripts.operation_harness import prove, worlds

    test = "import low\n\n\ndef test_it():\n    getattr(low, 'size', 0)\n"
    pair = worlds({path: base, "test_low.py": test}, {path: head, "test_low.py": test})
    proof, _ = prove(pair, "test_low.py", "test_it")
    cleared = not clear(pair, "test_low.py", "test_it").failed
    assert cleared is (base == head)
    assert proof is None or base != head


def test_unmarked_statements_are_a_common_sequence_that_cannot_grow(align):
    """Several alignments can be right. Each of them leaves no equal pair out."""
    lists = [part for size in range(4) for part in product("abc", repeat=size)]
    wrong = []
    for pair in product(lists, lists):
        texts = ["".join(f"    {name}()\n" for name in part) for part in pair]
        sides = align(*(f"def arrange():\n    first()\n{text}    last()\n" for text in texts))
        changed = [{mark.span[0] - 3 for mark in marks(side, "nodes")} for side in sides]
        kept = [
            [i for i in range(len(part)) if i not in lines]
            for part, lines in zip(pair, changed, strict=True)
        ]
        same = [[part[i] for i in line] for part, line in zip(pair, kept, strict=True)]
        gaps = [
            [set(part[a + 1 : b]) for a, b in zip([-1, *line], [*line, len(part)], strict=True)]
            for part, line in zip(pair, kept, strict=True)
        ]
        if same[0] != same[1] or any(a & b for a, b in zip(*gaps, strict=True)):
            wrong.append(pair)
    assert not wrong

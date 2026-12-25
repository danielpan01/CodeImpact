"""The receiver, loop and byte comparison all have to be proved."""

import ast
import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

CALLER = "tests/test_headers.py"
TEST = CALLER + "::Checks.test_sample"
RULES = "scanner/rules/checks.py"
REGISTRY = "scanner/rules/__init__.py"
ENTRY = "scanner/api.py"
LOOP = "scanner/runner.py"
UTIL = "scanner/stream.py"
FILES = {
    "scanner/__init__.py": "from .api import *\n",
    ENTRY: """from .runner import run

def identify(data):
    return run(data) if data else None

def description(obj):
    result = identify(obj)
    return result
""",
    LOOP: """from .rules import ORDER
from .stream import read

def run(data, table=ORDER):
    block = read(data)
    for row in table:
        if row.accept(block):
            return row
    return None
""",
    REGISTRY: """from . import checks
FIRST = (checks.Photo(), checks.Container())
SECOND = (checks.RawOrBoxed(),)
ORDER = list(FIRST + SECOND)
""",
    RULES: """class Photo:
    def accept(self, buf):
        return buf[:3] == bytearray([255, 216, 255])

class Container:
    def accept(self, buf):
        return len(buf) > 50 and buf[3] == 99

class RawOrBoxed:
    def accept(self, buf):
        return ((len(buf) > 1 and buf[0] == 255 and buf[1] == 10)
                or (len(buf) > 11 and buf[0] == 0 and buf[1] == 0 and buf[2] == 0
                    and buf[3] == 0 and buf[4] == 70))
""",
    UTIL: """N = 64

def prefix(buf):
    length = len(buf)
    index = N if length > N else length
    return buf[:index]

def get(path):
    with open(path, 'rb') as fp:
        return bytearray(fp.read(N))

def read(obj):
    if isinstance(obj, bytearray):
        return prefix(obj)
    if isinstance(obj, str):
        return get(obj)
    if isinstance(obj, bytes):
        return prefix(obj)
""",
    "tests/__init__.py": "",
    CALLER: """import os
import unittest
import scanner
DATA = os.path.dirname(os.path.abspath(__file__)) + '/samples'
class Checks(unittest.TestCase):
    def test_sample(self):
        data = bytearray([0, 0, 0, 32, 70, 1, 2, 3, 4, 5, 6, 7])
        result = scanner.description(data)
        self.assertTrue(result is None)
""",
}


@pytest.fixture
def decide(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.package_registry import decide

    return decide


def public_call(path, text, target):
    node = next(
        n
        for n in ast.walk(ast.parse(text))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == target.split("::")[-1]
    )
    return dict(
        target=target,
        before=[path, node.lineno, node.end_lineno],
        after=[path, node.lineno, node.end_lineno],
    )


def run(decide, *edits, head_only=None, signatures=None):
    before = FILES.copy()
    for path, old, new in edits:
        assert old in before[path]
        before[path] = before[path].replace(old, new)
    after = before | {RULES: before[RULES].replace("buf[3] == 0", "buf[3] == 12")}
    if head_only:
        path, old, new = head_only
        after[path] = after[path].replace(old, new)
    pair = AnalysisRequest(base={"files": before}, head={"files": after})
    report = analyze(pair)
    saved = report.model_dump()
    call = public_call(CALLER, before[CALLER], ENTRY + "::description")
    rows = decide(pair, report, {TEST: [call]}, signatures or {})
    assert report.model_dump() == saved
    assert json.loads(json.dumps(rows)) == rows
    return rows[TEST]


def test_literal_and_ordered_receivers(decide):
    row = run(decide)
    assert row["reach"]
    assert [hop[:2] for hop in row["hops"]] == [
        [ENTRY + "::description", ENTRY + "::identify"],
        [ENTRY + "::identify", LOOP + "::run"],
        [LOOP + "::run", RULES + "::RawOrBoxed.accept"],
    ]
    for side, value in (("before", 0), ("after", 12)):
        trace = row[side]
        assert trace["predicate"]["expected"] == value
        assert trace["predicate"]["index"] == 3
        assert trace["predicate"]["actual"] == 32
        assert [step["outcome"] for step in trace["iterations"]] == [
            "continue",
            "continue",
            "reach",
        ]


def test_earlier_jpeg_match(decide):
    row = run(decide, (CALLER, "[0, 0, 0,", "[255, 216, 255,"))
    assert not row["reach"]
    for side in ("before", "after"):
        assert row[side]["iterations"][-1]["outcome"] == "matched"


def test_raw_codestream_enters_method_but_skips_edit(decide):
    row = run(decide, (CALLER, "[0, 0, 0,", "[255, 10, 0,"))
    assert not row["reach"]
    for side in ("before", "after"):
        assert row[side]["iterations"][-1]["outcome"] == "short-circuit"


PATH_INPUT = (CALLER, "scanner.description(data)", "scanner.description(DATA + '/fixture.bin')")
PREFIX = {"tests/samples/fixture.bin": "00000020" + "00" * 20}


@pytest.mark.parametrize(
    "signatures",
    [
        {},
        {"base": PREFIX},
        {"head": PREFIX},
        {"base": PREFIX, "head": {"tests/samples/fixture.bin": "00ff"}},
        {"base": PREFIX, "head": {"tests/samples/fixture.bin": "oops"}},
    ],
)
def test_uncertain_fixture_retained(decide, signatures):
    row = run(decide, PATH_INPUT, signatures=signatures)
    assert not row["reach"]
    for side in ("before", "after"):
        assert row[side]["input"]["fixture"] == "tests/samples/fixture.bin"


def test_length_lower_bound_not_exact(decide):
    both = {"base": PREFIX, "head": PREFIX}
    assert run(decide, PATH_INPUT, signatures=both)["reach"]
    assert not run(decide, PATH_INPUT, (RULES, "buf[3] == 99", "buf[3] == 32"), signatures=both)[
        "reach"
    ]


def test_different_registry_order_in_one_revision(decide):
    assert not run(decide, head_only=(REGISTRY, "FIRST + SECOND", "SECOND + FIRST"))["reach"]


def test_actual_order_follows_concatenation(decide):
    moved = (REGISTRY, "FIRST + SECOND", "SECOND + FIRST")
    row = run(decide, moved)
    assert row["reach"]
    assert len(row["before"]["iterations"]) == 1


def test_unknown_expression_only_blocks_when_evaluated(decide):
    unreachable = (RULES, "buf[3] == 99", "custom(buf)")
    assert run(decide, unreachable)["reach"]
    assert not run(decide, unreachable, (RULES, "len(buf) > 50", "len(buf) > 1"))["reach"]


def test_signature_on_each_side_needed(decide):
    starts_raw = {"tests/samples/fixture.bin": "ff0a" + "00" * 22}
    row = run(decide, PATH_INPUT, signatures={"base": PREFIX, "head": starts_raw})
    assert not row["reach"]
    assert row["before"]["predicate"]["actual"] == 32
    assert row["after"]["iterations"][-1]["outcome"] == "short-circuit"
    missing = run(decide, PATH_INPUT, signatures={"head": PREFIX})
    assert not missing["reach"]
    assert missing["before"]["blocker"] == "missing pinned fixture prefix"
    assert missing["after"]["predicate"]["actual"] == 32


def test_unknown_guard_does_not_prove_edit(decide):
    assert not run(
        decide,
        PATH_INPUT,
        (RULES, "len(buf) > 11", "len(buf) > 50"),
        signatures={"base": PREFIX, "head": PREFIX},
    )["reach"]


def test_unrelated_same_module_change_rejected(decide):
    assert not run(decide, head_only=(RULES, "buf[3] == 99", "buf[3] == 98"))["reach"]
    assert not run(decide, head_only=(RULES, "class Photo:", "N = 4\nclass Photo:"))["reach"]


def test_generic_inert_initializer(decide):
    replacement = """class Base:
    def __init__(self, label, title):
        self.__label = label
        self.__title = title

class Photo(Base):
    KIND = 'photo'
    TITLE = 'photograph'
    def __init__(self):
        super(Photo, self).__init__(label=Photo.KIND, title=Photo.TITLE)
"""
    row = run(decide, (RULES, "class Photo:", replacement))
    assert row["reach"]
    assert len(row["before"]["iterations"][0]["initializers"]) == 2


def test_registry_bound_and_uncaptured_index(decide):
    assert not run(decide, (REGISTRY, "FIRST + SECOND", "FIRST + " * 65 + "SECOND"))["reach"]
    assert not run(
        decide,
        PATH_INPUT,
        (RULES, "buf[3] == 99", "buf[26] == 99"),
        signatures={"base": PREFIX, "head": PREFIX},
    )["reach"]


@pytest.mark.parametrize(
    ("path", "old", "new"),
    [
        (RULES, "class Photo:", "class Hidden(flip()): pass\nclass Photo:"),
        (RULES, "class Photo:", "class Hidden(flip()):\n    def do(self): pass\nclass Photo:"),
        (RULES, "class Photo:", "class Photo:\n    def __new__(cls): return other"),
        (RULES, "len(buf) > 50", "check(buf)"),
        (RULES, "class Photo:", "class Photo:\n    def __init__(self): self.accept = fake"),
        (RULES, "class Photo:", "class Photo:\n    def __getattribute__(self, key): return fake"),
        (RULES, "class Photo:", "len = lambda _: 0\nclass Photo:"),
        (REGISTRY, "ORDER =", "checks.Photo = fake\nORDER ="),
        (REGISTRY, "FIRST + SECOND)", "FIRST + SECOND)\nORDER.reverse()"),
        (REGISTRY, "FIRST + SECOND)", "FIRST + SECOND)\ncache = ORDER\ncache.clear()"),
        (REGISTRY, "FIRST + SECOND)", "FIRST + SECOND)\nORDER = []"),
        (REGISTRY, "FIRST =", "list = sorted\nFIRST ="),
        (LOOP, "def run", "ORDER.insert(0, unknown)\ndef run"),
        (LOOP, "from .rules import ORDER", ""),
        (LOOP, "for row in table", "for row in reversed(table)"),
        (LOOP, "row.accept(block)", "row.accept(block[::-1])"),
        (LOOP, "return row", "continue"),
        (ENTRY, "def identify", "run = fake\ndef identify"),
        (ENTRY, "run(data)", "run(data[1:])"),
        (UTIL, "buf[:index]", "buf[1:index]"),
        (UTIL, "N = 64", "N = 3"),
        (UTIL, "return get(obj)", "return get(obj)\n        import os as isinstance"),
        (CALLER, "data = bytearray", "scanner.types.clear()\n        data = bytearray"),
        (CALLER, "data = bytearray", "bytearray = list\n        data = bytearray"),
        (CALLER, "self.assertTrue", "bytearray = list\n        self.assertTrue"),
        (CALLER, "self.assertTrue", "scanner = None\n        self.assertTrue"),
        (CALLER, "self.assertTrue", "open('sample','wb')\n        self.assertTrue"),
        (CALLER, "data = bytearray", "if False: return\n        data = bytearray"),
        (
            CALLER,
            "def test_sample",
            "def setUp(self): scanner.types.reverse()\n    def test_sample",
        ),
        ("scanner/__init__.py", "import *", "import *\napi.run = other"),
        ("tests/__init__.py", "", "import scanner\nscanner.types.reverse()\n"),
    ],
)
def test_unsupported_or_mutable(decide, path, old, new):
    assert not run(decide, (path, old, new))["reach"]


def test_default_argument_requires_prior_binding(decide):
    late_default = (
        FILES[LOOP].replace("from .rules import ORDER", "") + "\nfrom .rules import ORDER\n"
    )
    assert not run(decide, (LOOP, FILES[LOOP], late_default))["reach"]


def test_pinned_development_capture(decide):
    path = Path(__file__).resolve().parents[1] / "datasets/module-scope-v1/screen/scope_image.json"
    capture = json.loads(path.read_text())
    pair = AnalysisRequest(**capture["inputs"])
    report = analyze(pair)
    public = {}
    for path, name, line, entry in [
        ("test_filetype", "TestFileTypeMIME.test_guess_video_invalid", 90, "guess_mime"),
        ("test_types", "TestFileType.test_guess_avif", 54, "guess"),
        ("test_types", "TestFileType.test_guess_heic", 48, "guess"),
        ("test_types", "TestFileType.test_guess_jxl", 36, "guess"),
        ("test_filetype", "TestFileType.test_guess_buffer", 23, "guess"),
        ("test_types", "TestFileType.test_guess_mp4", 72, "guess"),
    ]:
        test_path = f"tests/{path}.py"
        site = [test_path, line, line]
        public[test_path + "::" + name] = [
            dict(target="filetype/filetype.py::" + entry, before=site, after=site)
        ]
    rows = decide(pair, report, public, capture["fixture_signatures"])
    assert [sid for sid in public if rows[sid]["reach"]] == list(public)[:3]
    for sid in list(public)[:3]:
        for side in ("before", "after"):
            trace = rows[sid][side]
            assert trace["predicate"]["site"] == ["filetype/types/image.py", 71, 71]
            assert [it["receiver"].split("::")[-1] for it in trace["iterations"]] == [
                "Dwg",
                "Xcf",
                "Jpeg",
                "Jpx",
                "Jxl",
            ]

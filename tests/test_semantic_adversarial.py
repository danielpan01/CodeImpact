"""Challenge the offline proofs by editing snapshot text only."""

import pytest
import test_semantic_isolation as isolation
import test_semantic_prerequisite as http
import test_semantic_receiver as receiver
from test_semantic_parser import KEY, NUMBER, ROOT, sample

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest


@pytest.fixture(autouse=True)
def project_path(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    ("old", "new"),
    [
        # Annotation-only targets still evaluate subscript expressions.
        ("node: Json5Primitive", "self.source[self.parse_number()]: Json5Primitive"),
        (
            "Json5Null(trailing_trivia_nodes=[])",
            "Json5Null(trailing_trivia_nodes=[self.parse_number()])",
        ),
        # A second edit to a reached constructor voids a numeric-only exclusion.
        ("Json5Null(trailing_trivia_nodes=[])", "Json5Boolean(trailing_trivia_nodes=[])"),
    ],
)
def test_edited_scalar_must_stay_isolated(side, old, new):
    from scripts.semantic_parser import prove

    pair, review = sample(NUMBER)
    path = "src/json5kit/__init__.py"
    files = getattr(pair, side).files
    assert old in files[path]
    files[path] = files[path].replace(old, new)
    assert prove(pair, NUMBER, review)["action"] == "retain"


@pytest.mark.parametrize(
    ("sid", "old", "new"),
    [
        (NUMBER, "import pytest", "import math as pytest"),
        (NUMBER, "import string", "import sys as string"),
        (NUMBER, "def parse(source:", "def parse(extra, /, source:"),
        (KEY, "keys = self.split_key(key)", "keys = self.split_key(key)\n            yield keys"),
        (KEY, "ctx", "Exception"),
        (
            KEY,
            "except Exception as err:\n            self.errors = err",
            "except Exception as Exception:\n            self.errors = Exception",
        ),
    ],
)
def test_unchanged_unsupported_environment(sid, old, new):
    from scripts.semantic_parser import prove

    pair, review = sample(sid)
    for snapshot in (pair.base, pair.head):
        assert any(old in text for text in snapshot.files.values())
        snapshot.files = {p: text.replace(old, new) for p, text in snapshot.files.items()}
    assert prove(pair, sid, review)["action"] == "retain"


def test_ascii_separator_is_not_parser_trivia():
    from scripts.semantic_parser import prove, scan

    # str.isspace() admits four controls outside the provider's string.whitespace.
    for code in range(0x1C, 0x20):
        assert scan(chr(code) + "null")["result"] == "unknown"
    pair, review = sample(NUMBER)
    path = NUMBER.partition("::")[0]
    for snapshot in (pair.base, pair.head):
        snapshot.files[path] = snapshot.files[path].replace("null, // heh", r"\x1cnull, // heh")
    assert prove(pair, NUMBER, review)["action"] == "retain"


@pytest.mark.parametrize(
    ("signature", "private", "call", "replacement"),
    [
        ("make(cls, text)", "make(cls, __text)", "get('x')", "get(__text='x')"),
        ("emit(self)", "emit(self, __text)", "other.emit()", "other.emit(__text='x')"),
    ],
)
def test_private_keyword_cannot_bind_from_outside_class(signature, private, call, replacement):
    from scripts.semantic_receiver import returned

    pair = receiver.program(
        receiver.MODULE.replace(signature, private), receiver.APP.replace(call, replacement)
    )
    assert not returned(pair, receiver.SID, receiver.TARGET)


def test_stored_receiver_entry_shadowed_after_name_mangling():
    from scripts.semantic_receiver import safe

    pair = receiver.stored()
    for snapshot in (pair.base, pair.head):
        snapshot.files = {
            p: text.replace("read", "_Reader__read") for p, text in snapshot.files.items()
        }
    pair.head.files["pkg/lib.py"] += " @classmethod\n def __read(cls,x):return None\n"
    assert not safe(pair, receiver.SID, receiver.TARGET)


def test_cursor_method_shadowed_after_name_mangling():
    from scripts.semantic_parser import prove

    pair, review = sample(NUMBER)
    path = "src/json5kit/__init__.py"
    for snapshot in (pair.base, pair.head):
        text = snapshot.files[path].replace("parse_identifier", "_Json5Parser__parse_identifier")
        snapshot.files[path] = text.replace(
            "def parse_string(",
            "def __parse_identifier(self): self.parse_number()\n\n    def parse_string(",
        )
    assert prove(pair, NUMBER, review)["action"] == "retain"


def test_node_constructor_reenters_parser_through_local_package_alias():
    from scripts.semantic_parser import prove

    pair, review = sample(NUMBER)
    path = "src/json5kit/nodes.py"
    call = '        super().__init__(\n            source="null"'
    for snapshot in (pair.base, pair.head):
        assert call in snapshot.files[path]
        snapshot.files[path] = snapshot.files[path].replace(
            call, "        from . import parse as parse_more\n        parse_more('2')\n" + call
        )
    assert prove(pair, NUMBER, review)["action"] == "retain"


def test_exception_field_shadowed_after_name_mangling():
    from scripts.semantic_parser import prove

    pair, review = sample(KEY)
    path = "nested_multipart_parser/parser.py"
    for snapshot in (pair.base, pair.head):
        text = snapshot.files[path].replace("_reg", "__reg")
        snapshot.files[path] = text.replace("self.data", "self._NestedParser__reg")
    assert prove(pair, KEY, review)["action"] == "retain"


@pytest.mark.parametrize(
    ("side", "file", "text"),
    [
        ("base", "pytest.ini", "[pytest]\nasyncio_mode=strict\n"),
        (
            "head",
            "pyproject.toml",
            '[tool.pytest.ini_options]\nasyncio_mode="auto"\naddopts="-p no:asyncio"\n',
        ),
        ("base", "requirements_ci.txt", "pytest-aiohttp==1.0.5\npytest==3.0\n"),
    ],
)
def test_conflicting_async_driver(side, file, text):
    from scripts.semantic_prerequisites import AUDITED, prove

    pair, metadata = http.example()
    metadata[side][file] = text
    assert not prove(pair, metadata, http.TRACE, http.TARGET, scenario=AUDITED)


def assert_retained(base, head, sid):
    from scripts.semantic_isolation import inspect

    pair = AnalysisRequest(base={"files": base}, head={"files": head})
    rows = inspect(pair, analyze(pair), None, cold=False)
    assert rows[sid]["action"] == "retain"


@pytest.mark.parametrize(
    ("build", "before", "after"),
    [
        (
            isolation.flags,
            "Live()",
            'from pkg import settings\n    print("{0.FRESH}".format(settings))',
        ),
        (
            isolation.annotations,
            "assert pkg.sibling()",
            'print("{0.IO}".format(pkg.worker))',
        ),
        (
            isolation.annotations,
            "assert pkg.sibling()",
            "\n    from types import ModuleType\n    match pkg.worker:\n"
            "        case ModuleType(IO=value): print(value)",
        ),
    ],
)
def test_indirect_attribute_read_observes_changed_import(build, before, after):
    base, head = build()
    for files in (base, head):
        assert before in files[isolation.TEST]
        files[isolation.TEST] = files[isolation.TEST].replace(before, after)
    assert_retained(base, head, isolation.SIBLING)


def test_format_field_enters_property_that_calls_decoder():
    base, head = isolation.sources(isolation.example(isolation.BENCODE))
    path = "torrentool/torrent.py"
    for files in (base, head):
        files[path] = (
            files[path]
            .replace(
                "return self._struct.get('comment')",
                "'{0.extra}'.format(self)\n        return self._struct.get('comment')",
            )
            .replace(
                "    @comment.setter",
                "    @property\n    def extra(self): return Bencode.decode(b'le')\n\n"
                "    @comment.setter",
            )
        )
    assert_retained(base, head, "tests/test_torrent.py::test_setters")


def test_receiver_escapes_to_helper_that_calls_decoder():
    base, head = isolation.sources(isolation.example(isolation.BENCODE))
    path = "torrentool/torrent.py"
    for files in (base, head):
        files[path] = (
            files[path]
            .replace(
                "from .utils import get_app_version", "from .utils import get_app_version, trigger"
            )
            .replace(
                "return self._struct.get('comment')",
                "trigger(self)\n        return self._struct.get('comment')",
            )
        )
        files["torrentool/utils.py"] += "\ndef trigger(item): return item.from_string('le')\n"
    assert_retained(base, head, "tests/test_torrent.py::test_setters")


def test_type_checking_only_import_cannot_support_eager_hint():
    base, head = isolation.events()
    path = "pkg/errors.py"
    for files in (base, head):
        files[path] = files[path].replace(
            "from __future__ import annotations",
            "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from typing import List",
        )
    head[path] = head[path].replace("def __init__(self)", "def __init__(self, arg: List[str])")
    assert_retained(base, head, isolation.EVENT_CASE)


def test_invalid_eager_forward_reference_retains_sibling():
    base, head = isolation.events()
    path = "pkg/net.py"
    head[path] = head[path].replace("List[Handler]", "List['Bad[']")
    assert_retained(base, head, isolation.EVENT_CASE)

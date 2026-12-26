import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
NUMBER = "tests/json5kit_test.py::test_json5_to_json"
KEY = "tests/test_parser.py::TestParser.test_is_valid_wrong"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import semantic_parser

    return semantic_parser


def sample(sid):
    slug = "number" if sid == NUMBER else "nested"
    data = json.loads(
        (ROOT / f"datasets/receiver-dispatch-v1/screen/recv_{slug}.json").read_bytes()
    )
    return AnalysisRequest.model_validate(data["inputs"]), data["review_data"]


@pytest.mark.parametrize(
    ("literal", "result"),
    [
        ('{"01":"123",identifier2:[null,"+1"]}', "bypass"),
        ("[true, // 5\n {x:'it\\'s -5'}]", "bypass"),
        ("['a\\\\',null,false]", "bypass"),
        ("[1]", "number"),
        ("{x:[{k:-2}]}", "number"),
        ("+3", "number"),
        ("[.1]", "unknown"),
        ("{1:null}", "unknown"),
        ("'{", "unknown"),
        ("null{", "unknown"),
        ("[[]", "unknown"),
        ("?", "unknown"),
        (None, "unknown"),
        ("[" * 20 + "null" + "]" * 20, "unknown"),
        (" " * 5000 + "null", "unknown"),
        ('["bad\\x"]', "unknown"),
    ],
)
def test_state(api, literal, result):
    assert api.scan(literal)["result"] == result


@pytest.mark.parametrize("sid", [KEY, NUMBER])
def test_bilateral(api, sid):
    pair, review = sample(sid)
    row = api.prove(pair, sid, review)
    assert row["action"] == "remove"
    for key in ("before", "after"):
        if sid == NUMBER:
            assert row[key]["invocations"] == 2
            assert row[key]["rows"][0]["values"] == ["string", "string", "string", "null"]
        else:
            assert row[key]["first"] == "key[]]]"
            assert row[key]["check"] == 3
            assert row[key]["failure"][1] == 26
            assert row[key]["handler"][1] == (65 if key == "before" else 69)
    review["head"]["conftest.py"] = "def pytest_configure(): pass"
    assert api.prove(pair, sid, review)["action"] == "retain"


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("key[]]]", "key[id]"),
        ('"key[]]]":', '"ok":"first","key[]]]":'),
        ('{"key[]]]": "value"}', "unknown()"),
        ("raise Exception(f", "raise KeyError(f"),
        ("except Exception", "except KeyError"),
        ("self.errors = err", "self.errors = err\n            self.construct(self.data)"),
        ("self.errors = err", "self.errors = err\n        finally:\n            cleanup()"),
        ("k = key.replace", "self.set_type({},key,None,key)\n        k = key.replace"),
        ("check = -2", "check = -3"),
        ('r"\\[|\\]"', 'r".+"'),
        ("parser.is_valid())", "parser.is_valid())\n        parser.is_valid()"),
        ("class NestedParser:", "class NestedParser(Base):"),
        ('self.parser = NestedParser("")', "self.parser = other()"),
        ("@property", "@decorator"),
        ("def setUp(self):", "def setUp(self):\n        side_effect()"),
    ],
)
def test_exception_exits(api, old, new):
    assert_veto(api, KEY, old, new)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("'other stuff'", "-1"),
        ('foo: "bar"', "foo: [1]"),
        ("null, // heh", "null, z:1, // heh"),
        ("null, // heh", "oops, // heh"),
        ('("source", "json")', '("other", "json")'),
        (
            '        (\n            """\n            {\n                foo:',
            "        ("
            "unknown, '{}'),\n"
            '        (\n            """\n            {\n                foo:',
        ),
        (
            "def test_json5_visitor_transformer",
            "@pytest.fixture(autouse=True)\ndef test_json5_visitor_transformer",
        ),
        ("return self.parse_object()", "return self.parse_number()"),
        ("self.current += 1", "self.current += 2"),
        ("return Json5Parser(source).parse()", "return Json5Parser('2').parse()"),
        ("return identifier", "self.parse_number()\n        return identifier"),
        ("def parse(source:", "def parse(source:"),
        ('"+32",', "alter(),"),
        ("import string", "import string\nstring.digits='abc'"),
        ("self.source = source", "self.source = '1'"),
        ("node = Json5Null", "self.parse_number()\n            node = Json5Null"),
    ],
)
def test_cursor_veto(api, old, new):
    if old == new:
        new = "attack()\n" + new
    assert_veto(api, NUMBER, old, new)


def assert_veto(api, sid, old, new):
    pair, review = sample(sid)
    assert any(old in t for t in pair.head.files.values())
    pair.head.files = {p: t.replace(old, new) for p, t in pair.head.files.items()}
    assert api.prove(pair, sid, review)["action"] == "retain"


@pytest.mark.parametrize("sid", [KEY, NUMBER])
def test_renamed_and_reversed(api, sid):
    pair, review = sample(sid)

    def replace(s):
        for k, v in (
            ("NestedParser", "Tree"),
            ("Json5Parser", "Reader"),
            ("split_key", "parts"),
            ("set_type", "assign"),
            ("parse_number", "digits"),
            ("parse_primitive", "scalar"),
            ("test_is_valid_wrong", "test_failure"),
            ("test_json5_to_json", "test_convert"),
            ("json5kit", "syntax"),
            ("nested_multipart_parser", "tree"),
        ):
            s = s.replace(k, v)
        return s

    for snapshot in (pair.base, pair.head):
        snapshot.files = {
            replace(p): "\n" + replace(t) for p, t in reversed(snapshot.files.items())
        }
    assert api.prove(pair, replace(sid), review)["action"] == "remove"


@pytest.mark.parametrize("sid", [KEY, NUMBER])
def test_new_dependency(api, sid):
    pair, review = sample(sid)
    for s in (pair.base, pair.head):
        s.files["tests/conftest.py"] = (
            "import pytest\n@pytest.fixture(autouse=True)\ndef setup():do_something()"
        )
    assert api.prove(pair, sid, review)["action"] == "retain"

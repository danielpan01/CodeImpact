"""Ordered parser diagnostics must remain independent of test collection evidence."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "valideer/__init__.py"
BASE = "valideer/base.py"
V = "valideer/validators.py"
TEST = "valideer/tests/test_validators.py"
PREFIX = TEST + "::TestValidator."
FUNCTION = PREFIX + "test_condition"
CLASS = PREFIX + "test_int"
FLOAT = PREFIX + "test_float"
ADDED = PREFIX + "test_condition_partial"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import helper_factory

    return helper_factory


@pytest.fixture
def pair():
    capture = ROOT / "datasets/batch-pipeline-v1/screen/batch_factory.json"
    return AnalysisRequest.model_validate(json.loads(capture.read_bytes())["inputs"])


def test_registration_and_first_match_are_separate_from_selection(api, pair):
    old = pair.model_dump()
    ids = [CLASS, ADDED, PREFIX + "test_object", FUNCTION, FLOAT]
    rows = api.inspect(pair, ids)
    assert pair.model_dump() == old
    assert list(rows) == sorted([CLASS, FUNCTION, FLOAT])
    assert json.loads(json.dumps(rows)) == rows
    for row in rows.values():
        assert set(row) == {"before", "after", "reason"}
        assert "registration" in row["reason"]
    for side, line in (("before", 960), ("after", 971)):
        fn = rows[FUNCTION][side]
        assert fn["argument"] == "function" and fn["value"] == "is_odd"
        assert fn["call"] == [TEST, 534, 536]
        assert fn["helper"] == PREFIX + "_testValidation"
        assert fn["parse_call"] == [TEST, line, line]
        assert fn["binding"] == [TEST, 28, 28]
        assert fn["parser"] == BASE + "::parse"
        assert fn["stars"] == [[PACKAGE, 1, 1], [PACKAGE, 2, 2]]
        assert fn["exports"] == [[BASE, 7, 11], [V, 9, 15]]
        assert fn["insertion"] == [BASE, 205, 205]
        assert fn["loop"] == [BASE, 154, 157]
        assert fn["dispatch"] == [BASE, 155, 155]
        assert [r["site"][1] for r in fn["registrations"]] == [
            129,
            160,
            232,
            315,
            459,
            509,
            551,
            712,
        ]
        assert [a["guard"][1] for a in fn["attempts"]] == [721, 557, 515, 462, 318, 235]
        assert [a["accepted"] for a in fn["attempts"]] == [False] * 5 + [True]
        assert fn["winner"] == V + "::_ConditionFactory"
        assert fn["constructor"] == V + "::Condition.__init__"
        assert fn["constructor_guard"] == [V, 205, 205]
        for sid, value in ((CLASS, "int"), (FLOAT, "float")):
            ty = rows[sid][side]
            assert ty["argument"] == "class" and ty["value"] == value
            assert ty["winner"] == V + "::_TypeFactory"
            assert ty["constructor"] == V + "::Type.__init__"
            assert ty["attempts"][:-1] == fn["attempts"][:4]
            assert ty["attempts"][-1]["accepted"] and len(ty["attempts"]) == 5
    assert "isroutine" in rows[FUNCTION]["before"]["attempts"][-1]["predicate"]
    assert "callable" in rows[FUNCTION]["after"]["attempts"][-1]["predicate"]


def test_renaming_and_reversing_inputs(api, pair):
    def rename(text):
        return (
            text.replace("valideer", "sample")
            .replace("_testValidation", "_via")
            .replace("Condition", "Predicate")
            .replace("TestValidator", "TestSubject")
            .replace("test_condition", "test_odd")
            .replace("is_odd", "odd")
            .replace("register_factory", "push")
        )

    for revision in (pair.base, pair.head):
        revision.files = {rename(p): rename(s) for p, s in reversed(revision.files.items())}
    row = api.inspect(pair, [rename(FUNCTION)])[rename(FUNCTION)]
    for side in ("before", "after"):
        assert row[side]["winner"] == rename(V + "::_ConditionFactory")
        assert row[side]["helper"] == rename(PREFIX + "_testValidation")


def test_order_follows_registration_even_for_unchanged_guards(api, pair):
    # Move the type registration past the pattern registration. The class now
    # stops one step sooner, while the callable still visits both.
    for revision in (pair.base, pair.head):
        source = revision.files[V]
        start, end = source.index("@Type.register_factory"), source.index("class Boolean(")
        block = source[start:end]
        revision.files[V] = source.replace(block, "").replace(
            "class HomogeneousSequence(", block + "class HomogeneousSequence("
        )
    rows = api.inspect(pair, [FUNCTION, CLASS])
    assert len(rows[CLASS]["after"]["attempts"]) == 4
    assert len(rows[FUNCTION]["before"]["attempts"]) == 6


def test_earlier_callable_check_no_longer_proves_a_type_bypass(api, pair):
    source = pair.head.files[V]
    block = source[source.index("@Condition.register_factory") : source.index("class AdaptBy(")]
    pair.head.files[V] = source.replace(block, "").replace(
        "class Boolean(", block + "class Boolean("
    )
    assert not api.inspect(pair, [CLASS])


@pytest.mark.parametrize(
    "path,old,new",
    [
        (TEST, "import valideer as V", "import valideer as V\nV = other"),
        (TEST, "parse = staticmethod(V.parse)", "parse = V.parse"),
        (TEST, "parse = staticmethod(V.parse)", "parse = staticmethod(V.other)"),
        (TEST, "def setUp(self):", "def setUp(self):\n        self.parse = other"),
        (TEST, "validator = self.parse(obj)", "validator = self.parse(int)"),
        (
            TEST,
            "validator = self.parse(obj)",
            "if flag: return\n        validator = self.parse(obj)",
        ),
        (TEST, "validator = self.parse(obj)", "validator = self.parse(*obj)"),
        (TEST, "from valideer.compat import long", "from other import long"),
        (TEST, "def _testValidation(", "@staticmethod\n    def _testValidation("),
        (TEST, "class TestValidator(unittest.TestCase):", "class TestValidator(Another):"),
        (
            TEST,
            "def setUp(self):",
            "def __getattribute__(self, key): return other\n    def setUp(self):",
        ),
        (TEST, 'register("to_int",', "register(int,"),
        (TEST, "def setUp(self):", "def setUp(self):\n        V.register(int, foo)"),
        (PACKAGE, "from .base import *", "from .base import Validator"),
        (PACKAGE, "from .base import *", "from .base import *\nparse = other"),
        (BASE, '"parse", "parsing"', '"parsing"'),
        (V, '"AnyOf", "AllOf"', '"parse", "AnyOf", "AllOf"'),
        (V, "import inspect", "import inspect\ninspect = fake"),
        (V, "import re", "import re\nValidator = fake"),
        (V, "import inspect", "import inspect\ncallable = fake"),
        (
            BASE,
            "for factory in _VALIDATOR_FACTORIES:",
            "for factory in reversed(_VALIDATOR_FACTORIES):",
        ),
        (BASE, "validator = factory(obj)", "validator = factory(other)"),
        (BASE, "if validator is not None:", "if validator:"),
        (BASE, ".insert(0, func)", ".append(func)"),
        (BASE, ".insert(0, func)", ".insert(1, func)"),
        (BASE, "_VALIDATOR_FACTORIES = []", "_VALIDATOR_FACTORIES = [early]"),
        (
            BASE,
            "_VALIDATOR_FACTORIES = []",
            "_VALIDATOR_FACTORIES = []\nqueue = _VALIDATOR_FACTORIES",
        ),
        (BASE, "_NAMED_VALIDATORS = {}", "_NAMED_VALIDATORS = {int: other}"),
        (BASE, "register_factory = staticmethod(register_factory)", "register_factory = other"),
        (BASE, "_NAMED_VALIDATORS[name] = validator", "_NAMED_VALIDATORS[int] = validator"),
        (BASE, "return validator_type", "return other"),
        (BASE, "if validator_name is not None:", "if validator_name is None:"),
        ("valideer/compat.py", "return decorator", "return other"),
        ("valideer/compat.py", "long = int", "long = spy"),
        (V, "@Object.register_factory", "@other.register_factory"),
        (V, "if isinstance(obj, dict):", "if unknown(obj):"),
        (V, "if isinstance(obj, dict):", "if isinstance(obj, dict) or other(obj):"),
        (V, "return Object(optional, required)", "yield Object(optional, required)"),
        (V, "if inspect.isclass(obj):", "if callable(obj):"),
        (V, "return Type(obj)", "return None"),
        (V, "class Type(Validator):", "class Type(Validator):\n    register_factory = other"),
        (V, "class Type(Validator):", "class Type(Unknown):"),
        (V, "import re", "import re\nValidator.register_factory(unknown)"),
        (V, "import re", "import re\nfrom builtins import setattr as write"),
        (V, "import re", "import re\nfrom .base import register_factory as add\nadd(early)"),
        (V, "import re", "import re\nfrom .base import _VALIDATOR_FACTORIES as q\nq.clear()"),
        (
            V,
            "import re",
            "import re\nfrom .base import _NAMED_VALIDATORS as names\nnames[int] = other",
        ),
    ],
)
def test_one_ambiguous_revision_prevents_a_bilateral_claim(api, pair, path, old, new):
    assert old in pair.head.files[path]
    pair.head.files[path] = pair.head.files[path].replace(old, new, 1)
    assert api.inspect(pair, [FUNCTION, CLASS]) == {}


@pytest.mark.parametrize(
    "old,new",
    [
        ("def is_odd(n):", "@other\n        def is_odd(n):"),
        ("for obj in is_odd,", "for obj in unknown,"),
        ("for obj in is_odd,", "is_odd = other\n        for obj in is_odd,"),
        ("for obj in is_odd,", "for obj in alternate(), is_odd,"),
        ("for obj in is_odd,", "for obj in is_odd, mutate(),"),
        ("long(3), -11", "unknown_input, -11"),
        (
            "self._testValidation(obj,\n                                 valid=[1, long",
            "self._testValidation(other,\n                                 valid=[1, long",
        ),
    ],
)
def test_changed_or_unsupported_test_cannot_borrow_peer_path(api, pair, old, new):
    assert old in pair.base.files[TEST]
    for rev in (pair.base, pair.head):
        rev.files[TEST] = rev.files[TEST].replace(old, new, 1)
    assert list(api.inspect(pair, [FUNCTION, CLASS])) == [CLASS]


def test_constructor_mutation_and_direct_edits_do_not_share_a_peer_trace(api, pair):
    pair.head.files[V] = pair.head.files[V].replace(
        "self._predicate = predicate", "raise RuntimeError()"
    )
    assert list(api.inspect(pair, [CLASS, FUNCTION])) == [CLASS]
    pair.head.files[TEST] = pair.head.files[TEST].replace("valid=[1, True, False]", "valid=[1]")
    assert not api.inspect(pair, [CLASS, FUNCTION])


def test_source_bounds_and_cheap_bailout(api, pair, monkeypatch):
    pair.head.files["bad.py"] = "invalid ("
    assert not api.inspect(pair, [FUNCTION])
    pair.head.files["bad.py"] = "#" * 150_000
    assert not api.inspect(pair, [FUNCTION])
    pair.head.files.pop("bad.py")
    pair.base.files.pop(PACKAGE)
    monkeypatch.setattr(api, "syntax", lambda *_: pytest.fail("parsed ineligible input"))
    assert not api.inspect(pair, [FUNCTION])

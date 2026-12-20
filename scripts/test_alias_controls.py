"""Small independent source fixtures for the four-hop proof."""

from codeimpact.models import AnalysisRequest

PROVIDER = "src/ink/reader.py"
PACKAGE = "src/ink/__init__.py"
BRIDGE = "spec/__init__.py"
CLIENT = "spec/test_reads.py"
SIBLING = "src/ink/rules.py"
LEAF = "src/ink/forms.py"
BASE = """from __future__ import annotations
from typing import BinaryIO, Any
from .rules import mark
from .forms import Shape
class Problem(ValueError): pass
def read(stream: BinaryIO, parse=float): return parse(stream.read())
def parse(text: str): return mark(text)
"""
HEAD = BASE.replace("BinaryIO, Any", "IO, Any").replace(": BinaryIO", ": IO[bytes]")
EXPORT = """__all__ = ("read", "parse", "Problem")
from .reader import Problem, read, parse
Problem.__module__ = __name__
"""
ALIAS = '__all__ = ("api",)\nimport ink as api\n'
TESTS = """import unittest
from io import BytesIO
from . import api
class TestReading(unittest.TestCase):
    def test_read(self): return api.read(BytesIO(b"2"))
    def test_parse(self): return api.parse("1")
    def test_module_name(self): self.assertEqual(api.Problem().__module__, api.__name__)
"""
RULES = """from __future__ import annotations
from .forms import Shape
def mark(value: Shape): return value
"""
FORMS = "from typing import Tuple\nShape = Tuple[str, ...]\n"
EXAMPLES = {
    BRIDGE: ALIAS,
    CLIENT: TESTS,
    PACKAGE: EXPORT,
    PROVIDER: BASE,
    SIBLING: RULES,
    LEAF: FORMS,
}


def examples():
    result = {}
    ordinary = ("read", "parse", "module_name")

    def add(name, common=None, *, before=None, after=None, clear=(), affected=(), extra=()):
        left = EXAMPLES | (common or {}) | (before or {})
        right = EXAMPLES | (common or {}) | {PROVIDER: HEAD} | (after or {})
        pair = AnalysisRequest(label=name, base={"files": left}, head={"files": right})
        labels = {
            f"{CLIENT}::TestReading.test_{key}": (
                "unaffected" if key in clear else "affected" if key in affected else "uncertain"
            )
            for key in ordinary + extra
        }
        result[name] = pair, labels

    add("ordinary", clear=ordinary)
    add(
        "alias",
        {CLIENT: TESTS.replace("import api", "import api as lib").replace("api.", "lib.")},
        clear=ordinary,
    )
    add(
        "renamed",
        {
            PACKAGE: EXPORT.replace("Problem, read", "Problem, read as fetch").replace(
                '"read"', '"fetch"'
            ),
            CLIENT: TESTS.replace("api.read(", "api.fetch("),
        },
        clear=ordinary,
    )
    add("different_type", before={PROVIDER: BASE.replace("BinaryIO", "TextIO")}, clear=ordinary)
    readers = {
        "mapping": "api.read.__annotations__",
        "hints": "resolve(api.read)",
        "signature": "sig(api.read)",
        "both": "api.read(BytesIO(b'0')); return sig(api.read)",
        "escape": "fn = api.read; return resolve(fn)",
    }
    mixed = (
        "from inspect import signature as sig\nfrom typing import get_type_hints as resolve\n"
        + TESTS
    )
    for name, body in readers.items():
        mixed += f"    def test_{name}(self): " + ("" if ";" in body else "return ") + body + "\n"
    add("readers", {CLIENT: mixed}, clear=ordinary, affected=tuple(readers), extra=tuple(readers))
    add(
        "method_shadow",
        {CLIENT: TESTS.replace("return api.parse", "api = unknown; return api.parse")},
        clear=("read", "module_name"),
    )
    for name, patch in {
        "shadow_typing": {"src/typing.py": ""},
        "shadow_base": {"unittest.py": ""},
        "shadow_package": {"vendor/ink.py": ""},
        "alias_module": {"spec/api.py": "unknown = 1\n"},
        "alias_again": {BRIDGE: ALIAS + "api = unknown\n"},
        "bridge_reader": {BRIDGE: ALIAS + "seen = api.read.__annotations__\n"},
        "other_origin": {BRIDGE: "from ink import reader as api\n"},
        "star": {CLIENT: "from other import *\n" + TESTS},
        "class_alias": {
            CLIENT: TESTS.replace("    def test_read", "    api = 1\n    def test_read")
        },
        "test_hook": {CLIENT: TESTS + "    def setUp(self): return api.read.__annotations__\n"},
        "rebind": {CLIENT: TESTS.replace("class TestReading", "api = other\nclass TestReading")},
        "mixed_helper": {CLIENT: TESTS + "def helper(): return api.read.__annotations__\n"},
        "opaque": {CLIENT: TESTS + "def helper(): return globals()\n"},
        "plugin": {"spec/conftest.py": "import ink\n"},
        "package_reader": {PACKAGE: EXPORT + "seen = read.__annotations__\n"},
        "undeclared": {PACKAGE: EXPORT.replace('"read"', '"missing"')},
        "early_module": {PACKAGE: "Problem.__module__ = __name__\n" + EXPORT},
        "wrong_target": {PACKAGE: EXPORT.replace("Problem.__module__", "read.__module__")},
        "wrong_value": {PACKAGE: EXPORT.replace("__name__", '"elsewhere"')},
        "name_shadow": {PACKAGE: "__name__ = 'other'\n" + EXPORT},
        "target_shadow": {
            PACKAGE: EXPORT.replace("Problem.__module__", "Problem = read\nProblem.__module__")
        },
        "duplicate_write": {PACKAGE: EXPORT + "Problem.__module__ = __name__\n"},
        "cycle": {LEAF: FORMS + "from .reader import read\n"},
        "leaf_init": {LEAF: FORMS + "notice = observe()\n"},
        "indirect_init": {
            SIBLING: RULES + "from . import reader\nprobe = reader.read.__annotations__\n"
        },
        "star_leaf": {SIBLING: RULES + "from .forms import *\n"},
        "missing_binding": {LEAF: "Value = str\n"},
        "sibling_shadow": {SIBLING: RULES + "mark = another\n"},
        "sibling_decorator": {SIBLING: RULES.replace("def mark", "@spy\ndef mark")},
        "sibling_global": {SIBLING: RULES + "def observe(): return globals()\n"},
        "missing_sibling": {SIBLING: ""},
        "wrong_relative": {SIBLING: RULES.replace(".forms", "..forms")},
        "syntax_error": {LEAF: "def "},
        "duplicate_source": {"elsewhere/ink/rules.py": RULES},
        "arbitrary_program": {"consumer.py": "from ink.reader import BinaryIO as data\n"},
    }.items():
        add(name, patch)
    for name, code in {
        "unbound_default": "float = other\n",
        "binding_use": "def consult(): return IO\n",
        "reflect": "def meta(): return read.__annotations__\n",
        "class_effect": "class Observer:\n    value = read.__annotations__\n",
        "import_star": "from typing import *\n",
        "leak": "__all__ = ('IO',)\n",
    }.items():
        add(name, before={PROVIDER: BASE + code}, after={PROVIDER: HEAD + code})
    for key, old, new in [
        ("decorated", "def read", "@validate\ndef read"),
        (
            "exception_hook",
            "Problem(ValueError): pass",
            "Problem(ValueError):\n    def __init__(self): pass",
        ),
        ("metaclass", "Problem(ValueError)", "Problem(ValueError, metaclass=Meta)"),
        ("shadow_value_error", "class Problem", "ValueError = make()\nclass Problem"),
        ("dynamic_default", "parse=float", "parse=build()"),
    ]:
        add(
            key, before={PROVIDER: BASE.replace(old, new)}, after={PROVIDER: HEAD.replace(old, new)}
        )
    add(
        "changed_assignment",
        after={PACKAGE: EXPORT.replace("__name__", '"elsewhere"')},
        affected=("module_name",),
    )
    add(
        "only_assignment",
        after={PACKAGE: EXPORT.replace("__name__", '"elsewhere"'), PROVIDER: BASE},
        affected=("module_name",),
    )
    add(
        "changed_sibling",
        after={SIBLING: RULES.replace("return value", "return 1")},
        affected=("parse",),
    )
    add(
        "changed_body",
        after={PROVIDER: HEAD.replace("return mark(text)", "return 2")},
        affected=("parse",),
    )
    add("mode", after={PROVIDER: HEAD.split("\n", 1)[1]})
    add("old_rebind", before={PROVIDER: BASE + "BinaryIO = object()\n"})
    add("new_rebind", after={PROVIDER: HEAD + "IO = object()\n"})
    add("old_bridge", before={BRIDGE: ALIAS + "api = object()\n"})
    add("new_bridge", after={BRIDGE: ALIAS + "api = object()\n"})
    add(
        "annotation_string",
        {
            CLIENT: "from typing import get_type_hints as hints\n"
            + TESTS
            + "    def test_late(self):\n"
            "        def sample(x: 'api.read.__annotations__[\\'stream\\']'): pass\n"
            "        api.parse('1')\n"
            "        return hints(sample)\n"
        },
        clear=ordinary,
        affected=("late",),
        extra=("late",),
    )
    add("test_alias_exports", {CLIENT: TESTS + "__all__ = ['api']\n"})
    add("sibling_ancestor", {LEAF: FORMS + "from .rules import mark\n"})
    add("sibling_builder", {LEAF: FORMS + "range = object\n"})
    add(
        "module_mutation",
        before={PROVIDER: BASE + "def mutate(): Problem.__module__ = 'elsewhere'\n"},
        after={PROVIDER: HEAD + "def mutate(): Problem.__module__ = 'elsewhere'\n"},
    )
    add("extra_import", {CLIENT: TESTS + "from ink.reader import read as g\n"})
    add(
        "helper_touches",
        {
            CLIENT: TESTS.replace("import api", "import extra, api"),
            "spec/extra.py": "from . import api\nmetadata = api.read.__annotations__\n",
        },
    )
    add("alias_dunder", {BRIDGE: "import ink as __name__\n"})
    add("external_reader", {"runner.py": "import ink\ndata = ink.read.__annotations__\n"})
    add("hook_shadow", {CLIENT: TESTS + "__builtins__ = unknown\n"})
    add("sibling_default", {SIBLING: RULES.replace("value: Shape", "value: Shape = initialize()")})
    add(
        "string_reader",
        {
            CLIENT: "from typing import get_type_hints as h\n"
            + TESTS
            + "def read_meta(a: 'api.read.__annotations__'): pass\n"
            "seen = h(read_meta)\n"
        },
    )
    return result

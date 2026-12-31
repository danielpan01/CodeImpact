import ast
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

PRICES = """\
CEILING = 90
FLOOR = 4


def clipped(amount, top=None):
    if amount in (0, 5):
        return CEILING
    return amount


def doubled(amount):
    outcome = clipped(amount * 2)
    label = "plain"
    return outcome if label else FLOOR


class Till:
    def __init__(self, drawer):
        self.drawer = drawer

    def counted(self, extra):
        return self.drawer + extra
"""
USES = """\
from orchard.prices import Till, doubled
from orchard import prices as module


def test_doubled():
    total = doubled(amount=4)
    assert total == 8


def test_counted():
    box = Till(3)
    assert box.counted(2) == 5
"""
FRONT = "from .prices import Till\n"
FILES = {
    "orchard/__init__.py": FRONT,
    "orchard/prices.py": PRICES,
    "tests/test_prices.py": USES,
}
TEST = "tests/test_prices.py::test_doubled"


@pytest.fixture(scope="module")
def scenario():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        patch.setenv("PYTHONHASHSEED", "11")
        from scripts import scenario_transform

        yield scenario_transform


def pair(scenario, files=None, old="amount * 2", new="amount * 3", test=TEST, more=()):
    files = files or FILES
    head = {p: t.replace(old, new) for p, t in files.items()}
    return scenario.Triple(files, head, test, tuple(more))


def one(scenario, text, test="test_it.py::test_it"):
    """The same single test file in both revisions."""
    return scenario.Triple({"test_it.py": text}, {"test_it.py": text}, test)


# Equivalent rewrites

EXAMPLES = {
    "rename_functions": (
        "orchard/prices.py",
        ["def zq0(amount, top=None):", "outcome = zq0(amount * 3)", "def zq1(self, extra):"],
    ),
    "rename_classes": ("tests/test_prices.py", ["import Zq0, doubled", "box = Zq0(3)"]),
    "rename_variables": (
        "orchard/prices.py",
        ["ZQ0 = 90", "return ZQ0", "zq6 = clipped(zq2 * 3)", "self.zq4 = zq4"],
    ),
    "rename_modules": ("tests/test_zq1.py", ["from orchard.zq0 import", "import zq0 as module"]),
    "rename_packages": ("tests/test_prices.py", ["from zq0.prices import", "from zq0 import"]),
    "rename_locals": (
        "orchard/prices.py",
        ["zqé3n1 = clipped(amount * 3)", "return zqé3n1 if zqé3n0"],
    ),
    "respell_imports": ("orchard/__init__.py", ["from orchard.prices import Till"]),
    "split_imports": (
        "tests/test_prices.py",
        ["from orchard.prices import Till\nfrom orchard.prices import doubled\n"],
    ),
    "alias_imports": (
        "tests/test_prices.py",
        ["import Till as zq0, doubled as zq1", "total = zq1(amount=4)", "box = zq0(3)"],
    ),
    "qualify_imports": (
        "tests/test_prices.py",
        ["import orchard.prices as zq1\n", "zq1.doubled(amount=4)", "zq1.Till(3)"],
    ),
    "swap_module_alias": ("tests/test_prices.py", ["import orchard.prices as module\n"]),
    "inert_reexport": ("orchard/__init__.py", ["\nfrom .prices import Till as zq0\n"]),
    "change_root": ("src/orchard/prices.py", ["amount * 3"]),
    "insert_helpers": ("orchard/prices.py", ["def zq_same(zq_value=None):", "ZQ_LIMIT = 3"]),
    "insert_statements": ("orchard/prices.py", ["    zq_seen = 0\n    outcome = clipped("]),
    "reorder_definitions": ("orchard/prices.py", ["def clipped(amount, top=None):"]),
    "equivalent_literals": (
        "orchard/prices.py",
        ["CEILING = (+90)", "in [(+0), (+5)]", 'label = f"plain"'],
    ),
    "pass_by_keyword": ("tests/test_prices.py", ["Till(drawer=3)", "box.counted(extra=2)"]),
    "pass_by_position": ("tests/test_prices.py", ["total = doubled(4)"]),
    "outline_test": (
        "tests/test_prices.py",
        ["def test_doubled():\n    return zq_body()\n\ndef zq_body():\n    total = doubled("],
    ),
    "wrap_bodies": (
        "orchard/prices.py",
        ["    try:\n        outcome = clipped(amount * 3)\n", "    finally:\n        pass"],
    ),
    "swap_branches": (
        "orchard/prices.py",
        ["    if not amount in (0, 5):\n        pass\n    else:\n        return CEILING"],
    ),
    "normal_layout": ("orchard/prices.py", ["label = 'plain'"]),
    "add_comments": ("orchard/prices.py", ["    # note\n\n    label = "]),
    "break_lines": ("orchard/prices.py", ["clipped(\n    amount * 3)"]),
    "shift_columns": ("orchard/prices.py", ['    "é→𝛑"; label = "plain"']),
}


@pytest.mark.parametrize("family", EXAMPLES)
def test_family_edits_both_revisions_and_keeps_the_verdicts(scenario, family):
    before = pair(scenario, more=["tests/test_prices.py::test_counted"])
    after = scenario.FAMILIES[family](before)
    path, pieces = EXAMPLES[family]
    for piece in pieces:
        assert piece in after.head[path]
        assert piece.replace(" * 3", " * 2") in after.base[path]
    assert [p for p in after.base if after.base[p] != after.head[p]] == [
        p for p in after.base if p.endswith(("prices.py", "zq0.py")) and "test" not in p
    ]
    old, new = scenario.observe(before), scenario.observe(after)
    assert [o.verdict for o in old.values()] == [("confirmed", ""), ("", "avoided")]
    assert [o.verdict for o in new.values()] == [o.verdict for o in old.values()]


def test_every_family_has_an_example(scenario):
    assert scenario.FAMILIES.keys() == EXAMPLES.keys()
    assert all(f.__doc__ for f in scenario.FAMILIES.values())


def test_rewrites_are_repeatable_and_leave_the_input_alone(scenario):
    before = pair(scenario)
    copy = dict(before.base), dict(before.head)
    for family in scenario.FAMILIES.values():
        assert family(before) == family(pair(scenario))
    assert (before.base, before.head) == copy


def test_reordering_needs_the_same_run_in_both_revisions(scenario):
    one, two = "def one():\n    return 1\n", "def two():\n    return 2\n"
    three = "def three():\n    return 3\n"
    rows = {"a.py": f"{one}\n\n{two}\n\n{three}"}
    after = scenario.reorder_definitions(pair(scenario, rows, "return 2", "return 4", "a.py::t"))
    for side in after.sides:
        assert [n.name for n in ast.parse(side["a.py"]).body] == ["three", "two", "one"]
    other = {"a.py": f"{two}\n\n{one}"}
    with pytest.raises(scenario.Refused, match="no two adjacent"):
        scenario.reorder_definitions(scenario.Triple(rows, other, "a.py::t"))


def test_alias_of_an_added_import_stays_alike(scenario):
    base = "from helper import low\n\nlow()\n"
    head = "from helper import high, low\n\nlow()\nhigh()\n"
    helper = "def low():\n    pass\n\n\ndef high():\n    pass\n"
    before = scenario.Triple(
        {"m.py": base, "helper.py": helper}, {"m.py": head, "helper.py": helper}, "t"
    )
    after = scenario.alias_imports(before)
    assert after.base["m.py"] == "from helper import low as zq1\n\nzq1()\n"
    assert after.head["m.py"] == "from helper import high as zq0, low as zq1\n\nzq1()\nzq0()\n"


def test_columns_are_counted_in_bytes(scenario):
    file = scenario.parsed('name = "é𝛑"; other = call(name)\n')
    call = file.tree.body[1].value
    assert file.text(call) == "call(name)"
    assert [w for w, _ in file.names] == ["name", "other", "call", "name"]
    assert file.splice([(at, at + 4, "x") for w, at in file.names if w == "name"]) == (
        'x = "é𝛑"; other = call(x)\n'
    )
    with pytest.raises(scenario.Refused, match="overlapping"):
        file.splice([(0, 4, "a"), (2, 6, "b")])


# Refusals


@pytest.mark.parametrize(
    "text, name, kind, reason",
    [
        ("def make():\n    return make.__name__\n", "make", "function", "read as text"),
        ("def make(o, n):\n    return getattr(o, n)\n", "make", "function", "computed name"),
        ("def make():\n    return globals()\n", "make", "function", "read as data by globals"),
        ("def make():\n    return 'make it'\n", "make", "function", "spelled in text"),
        ("def make():\n    return b'make'\n", "make", "function", "spelled in text"),
        ("import make\n", "make", "variable", "imported from outside"),
        ("from other import make\nmake = 1\n", "make", "variable", "imported from outside"),
        ("import other\nother.make = 1\n", "make", "variable", "attribute of an outside object"),
        (
            "import other\n\n\ndef f(o):\n    o.make = 1\n",
            "make",
            "variable",
            "may be an attribute",
        ),
        ("def setup_module():\n    pass\n", "setup_module", "function", "read by the runner"),
        ("import web\n\n\n@web.route\ndef make():\n    pass\n", "make", "function", "decorator"),
        (
            "import web\n\n\nclass Make(web.View):\n    pass\n",
            "Make",
            "class",
            "outside base class",
        ),
        ("from enum import Enum\n\n\nclass E(Enum):\n    MAKE = 1\n", "MAKE", "variable", "base"),
        ("def test_a(make):\n    pass\n", "make", "variable", "outside fixture"),
        ("def f(**k):\n    pass\n\n\nmake = 1\nf(make=2)\n", "make", "variable", "open signature"),
        ("match 1:\n    case int(make=2):\n        make = 2\n", "make", "variable", "pattern"),
        ("def encode():\n    pass\n", "encode", "function", "shared with an outside object"),
        ("def __make():\n    pass\n", "__make", "function", "reserved spelling"),
        ("type make = int\n", "make", "variable", "type parameters"),
        ("from here import make\n", "make", "variable", "without a captured definition"),
    ],
)
def test_a_name_that_matters_outside_keeps_its_spelling(scenario, text, name, kind, reason):
    files = {"m.py": text, "here.py": "", "test_it.py": ""}
    words = scenario.Triple(files, files, "test_it.py::test_it").words
    assert reason in words.why(name, kind)


def test_paths_with_a_special_meaning_keep_their_spelling(scenario):
    files = {"conftest.py": "", "parts/cog.py": "", "gear/__init__.py": "", "gear/__main__.py": ""}
    words = scenario.Triple(files, files, "parts/cog.py::test_it").words
    assert words.why("conftest", "module") == "names a special file"
    assert words.why("parts", "package") == "names a layout folder"
    assert words.why("__main__", "module") == "reserved spelling"
    assert words.why("cog", "module") is words.why("gear", "package") is None


@pytest.mark.parametrize(
    "family, files, reason",
    [
        ("rename_functions", {"a.py": "x = 1\n"}, "no function is defined"),
        ("rename_classes", {"a.py": "x = 1\n"}, "no class is defined"),
        ("rename_variables", {"a.py": "pass\n"}, "no variable is defined"),
        ("rename_modules", {"conftest.py": ""}, "no module is defined"),
        ("rename_packages", {"a.py": ""}, "no package is defined"),
        ("rename_locals", {"a.py": "def f(x):\n    x = 1\n"}, "no function has a private local"),
        ("rename_locals", {"a.py": "def f():\n    x = 1\n    return locals()\n"}, "private local"),
        ("rename_locals", {"a.py": "def f():\n    x = 1\n    return f'{x=}'\n"}, "formatted text"),
        ("respell_imports", {"a.py": "from b import c\n", "b.py": "c = 1\n"}, "regular package"),
        ("split_imports", {"a.py": "import b\n"}, "imports two names"),
        ("alias_imports", {"a.py": "from b import c\n", "z.py": "import a\na.c\n"}, "elsewhere"),
        ("alias_imports", {"a.py": "from b import c\nc = 1\n"}, "elsewhere"),
        ("alias_imports", {"conftest.py": "from b import c\n"}, "elsewhere"),
        ("qualify_imports", {"a.py": "from b import c\n", "b.py": "c = 1\nc = 2\n"}, "unchanging"),
        ("swap_module_alias", {"a.py": "from b import c as d\n", "b.py": "c = 1\n"}, "submodule"),
        ("inert_reexport", {"a.py": "from b import c\n"}, "no unconditional project import"),
        ("inert_reexport", {"a.py": "vars()\n"}, "read as data by vars"),
        ("inert_reexport", {"a.py": "from b import *\n", "b.py": "from c import *\n"}, "no unc"),
        ("change_root", {"a.py": "x = __file__\n"}, "its own location"),
        ("change_root", {"a.py": "x = 'data/a.txt'\n"}, "may spell a path"),
        ("change_root", {"__init__.py": "", "a.py": ""}, "itself a package"),
        ("change_root", {"src/a.py": "", "a.py": ""}, "hides another file"),
        ("change_root", {"src/__init__.py": ""}, "source folder is a package"),
        ("change_root", {"tests/test_a.py": ""}, "no importable top-level"),
        ("insert_helpers", {"a.py": "dir()\n"}, "read as data by dir"),
        ("insert_statements", {"a.py": "def f():\n    return locals()\n"}, "namespace read"),
        ("reorder_definitions", {"a.py": "def f():\n    pass\n"}, "no two adjacent"),
        ("equivalent_literals", {"a.py": "'''Text.'''\nx: 'int' = None\n"}, "ordinary literal"),
        ("pass_by_keyword", {"a.py": "def f(*x):\n    pass\n\n\nf(1)\n"}, "known signature"),
        ("pass_by_position", {"a.py": "def f(x):\n    pass\n\n\nf(1)\n"}, "known signature"),
        ("wrap_bodies", {"a.py": "x = 1\n"}, "no function is defined"),
        ("swap_branches", {"a.py": "x = 1 if y else 2\n"}, "no if statement"),
        ("normal_layout", {"a.py": "x = 1\n"}, "already in normal form"),
        ("add_comments", {"a.py": ""}, "no statement starts a line"),
        ("break_lines", {"a.py": "f()\n"}, "no call has an argument"),
        ("shift_columns", {"a.py": "x = 1\n"}, "no simple statement after"),
        ("normal_layout", {"a.py": "x = (\n"}, "source does not parse: SyntaxError"),
    ],
)
def test_family_refuses_without_its_precondition(scenario, family, files, reason):
    with pytest.raises(scenario.Refused, match=reason):
        scenario.FAMILIES[family](scenario.Triple(files, files, "a.py::test_it"))


def test_arguments_keep_their_own_parentheses(scenario):
    head = "def f(a, b=1):\n    return a\n\n\n"
    named = "f(a=((+3)), b=(\n    4))\nf(a=(x := 1))\n"
    plain = "f(((+3)), (\n    4))\nf((x := 1))\n"
    fixed = "f(y := 1)\nf(  # (\n    2)\nf(z for z in y)\n"
    files = {"a.py": head + plain + fixed}
    triple = scenario.Triple(files, files, "a.py::test_it")
    after = scenario.pass_by_keyword(triple)
    assert after.head == {"a.py": head + named + fixed}
    assert scenario.pass_by_position(after).head == files


def test_an_undone_rewrite_is_still_judged(scenario, monkeypatch):
    before, seen = pair(scenario), []

    def observe(triple):
        seen.append(triple.head)
        return {triple.test: scenario.Outcome("confirmed", "")}

    monkeypatch.setattr(scenario, "observe", observe)
    study = scenario.Study("row")
    study.joined(before, observe(before), ["pass_by_keyword", "pass_by_position"])
    named = scenario.pass_by_keyword(before)
    assert seen[1:] == [named.head, scenario.pass_by_position(named).head]
    assert study.counts == {(f, "same"): 1 for f in ("pass_by_keyword", "pass_by_position")}


@pytest.mark.parametrize(
    "family, line, after",
    [
        ("respell_imports", "from .part import cut", "from tool.box.part import cut"),
        ("qualify_imports", "from .part import cut", "import tool.box.part as zq0"),
        ("swap_module_alias", "from . import part", "import tool.box.part as part"),
    ],
)
def test_a_package_below_the_import_path_keeps_its_relative_imports(scenario, family, line, after):
    files = {
        "tool/__init__.py": "",
        "tool/box/__init__.py": "",
        "tool/box/part.py": "import json\n\n\ndef cut():\n    return json\n",
        "tool/box/work.py": f"{line}\n",
        "tool/json/__init__.py": "",
        "test_a.py": "from tool.box import work\n",
    }
    new = scenario.FAMILIES[family](scenario.Triple(files, files, "test_a.py::test_it")).head
    assert new["tool/box/work.py"] == f"{after}\n"
    files["test_a.py"] = "from box import work\n"
    with pytest.raises(scenario.Refused):
        scenario.FAMILIES[family](scenario.Triple(files, files, "test_a.py::test_it"))


def test_an_import_circle_keeps_its_early_lookup(scenario):
    files = {
        "a/__init__.py": "from a.top import run\n",
        "a/top.py": "from a.low import cut\n\n\ndef run():\n    return cut()\n",
        "a/low.py": "from a.side import end\n\n\ndef cut():\n    return end()\n",
        "a/side.py": "def end():\n    from a.low import cut\n    return cut\n",
    }
    after = scenario.qualify_imports(scenario.Triple(files, files, "a.py::test_it")).head
    assert after["a/top.py"].startswith("import a.low as zq0\n")
    assert [after[p] == files[p] for p in ("a/low.py", "a/side.py")] == [True, True]


@pytest.mark.parametrize(
    "family, base, head",
    [
        ("equivalent_literals", "x = 3\ny = f'a'\n", "x = 3\ny = 'a'\n"),
        ("equivalent_literals", "x = 3\ny = x in [1]\n", "x = 3\ny = x in (1,)\n"),
        ("pass_by_keyword", "f(1)\n", "f(x=1)\n"),
        ("pass_by_position", "f(1)\n", "f(x=1)\n"),
    ],
)
def test_no_rewrite_removes_a_difference(scenario, family, base, head):
    base, head = ("def f(x):\n    pass\n\n\n" + text for text in (base, head))
    triple = scenario.Triple({"a.py": base}, {"a.py": head}, "a.py::test_it")
    with pytest.raises(scenario.Refused, match="difference between the revisions would vanish"):
        scenario.FAMILIES[family](triple)
    if family == "equivalent_literals":
        only = scenario.FAMILIES[family](scenario.Triple({"a.py": base}, {"a.py": base}, "a.py"))
        assert "x = (+3)" in only.base["a.py"]


def test_layout_and_grouping_are_no_differences(scenario):
    base = {"a.py": "import b, c\nx = [1,2]  # note\nprint(x)\n"}
    head = {"a.py": "import b\nimport c\nx = [1, 2]\nprint(x + x)\n"}
    triple = scenario.Triple(base, head, "a.py::test_it")
    assert scenario.apart(triple) == 2  # both prints
    for family in ("normal_layout", "split_imports"):
        scenario.FAMILIES[family](triple)


@pytest.mark.parametrize(
    "text, reason",
    [
        ("async def test_it():\n    pass\n", "not one plain function"),
        ("def test_it():\n    pass\n\n\ndef test_it():\n    pass\n", "not one plain function"),
        ("def test_it(x=1):\n    pass\n", "special parameters"),
        ("def test_it():\n    yield 1\n", "its own frame or yields"),
        ("def test_it(): pass\n", "shares a line with its header"),
    ],
)
def test_outline_refuses_unusual_tests(scenario, text, reason):
    with pytest.raises(scenario.Refused, match=reason):
        scenario.outline_test(one(scenario, text))


def test_outline_needs_the_receiver(scenario):
    text = "class TestIt:\n    def test_it(this):\n        pass\n"
    with pytest.raises(scenario.Refused, match="no receiver"):
        scenario.outline_test(one(scenario, text, "test_it.py::TestIt.test_it"))


def test_local_names_in_a_header_belong_to_the_outer_scope(scenario):
    text = "rows = [1]\n\n\n@mark(rows)\ndef test_it(x=rows):\n    rows = 2\n    assert rows\n"
    after = scenario.rename_locals(one(scenario, text)).head["test_it.py"]
    assert after == text.replace(
        "    rows = 2\n    assert rows", "    zqé0n0 = 2\n    assert zqé0n0"
    )


def test_two_functions_never_share_a_renamed_local(scenario):
    text = "def one():\n    value = 1\n\n\ndef two():\n    value = 2\n    other = 3\n"
    base = {"a.py": text}
    head = {"a.py": text.replace("value = 1", "value = 1\n    added = 4")}
    after = scenario.rename_locals(scenario.Triple(base, head, "a.py::t"))
    assert after.base["a.py"].count("zqé0n1 = 1") == after.head["a.py"].count("zqé0n1 = 1") == 1
    assert "zqé0n0 = 4" in after.head["a.py"]
    assert "zqé1n1 = 2" in after.base["a.py"] and "zqé1n0 = 3" in after.base["a.py"]


def test_a_local_name_that_turns_global_keeps_its_spelling(scenario):
    base = "limit = 1\n\n\ndef f():\n    limit = 2\n    return limit\n"
    head = base.replace("    limit = 2\n", "")
    with pytest.raises(scenario.Refused, match="no function has a private local name"):
        scenario.rename_locals(scenario.Triple({"a.py": base}, {"a.py": head}, "a.py::t"))


def test_wrapped_function_keeps_its_documentation(scenario):
    text = 'def f():\n    """Text."""\n    return 1\n\n\ndef g():\n    """Only text."""\n'
    after = scenario.wrap_bodies(one(scenario, text)).head["test_it.py"]
    first, second = ast.parse(after).body
    assert ast.get_docstring(first) == "Text." and isinstance(first.body[1], ast.Try)
    assert ast.get_docstring(second) == "Only text." and len(second.body) == 1


def test_an_imported_fixture_keeps_its_name(scenario):
    files = {
        "parts.py": "import pytest\n\n\n@pytest.fixture\ndef box():\n    return 1\n",
        "test_it.py": "from parts import box\n",
    }
    for family in ("alias_imports", "inert_reexport"):
        with pytest.raises(scenario.Refused):
            scenario.FAMILIES[family](scenario.Triple(files, files, "test_it.py::test_it"))


def test_a_module_named_like_a_standard_one_is_not_that_module(scenario):
    files = {
        "kit/__init__.py": "from .csv import load\n",
        "kit/csv.py": "from csv import reader\nfrom kit.other import low\n",
        "kit/other.py": "low = 1\n",
        "tests/test_kit.py": "from helper import low\n",
        "tests/helper.py": "low = 1\n",
    }
    assert scenario.locate(files, "kit/csv.py", "csv") is None
    assert scenario.locate(files, "tests/test_kit.py", "helper") == "tests/helper.py"
    after = scenario.respell_imports(scenario.Triple(files, files, "tests/test_kit.py::t")).head
    assert after["kit/csv.py"] == "from csv import reader\nfrom .other import low\n"
    assert after["kit/__init__.py"] == "from kit.csv import load\n"
    assert after["tests/test_kit.py"] == files["tests/test_kit.py"]


def test_a_method_call_needs_a_closed_world(scenario):
    text = (
        "class Box:\n    def stuffed(self, size):\n        pass\n\n\ndef f(b):\n    b.stuffed(1)\n"
    )
    files = {"a.py": text}
    triple = scenario.Triple(files, files, "a.py::t")
    assert "b.stuffed(size=1)" in scenario.pass_by_keyword(triple).head["a.py"]
    files = {"a.py": "import remote\n" + text}
    with pytest.raises(scenario.Refused, match="known signature"):
        scenario.pass_by_keyword(scenario.Triple(files, files, "a.py::t"))


# Seeds and broken premises


def test_seed_proves_what_it_states_and_each_premise_is_needed(scenario):
    for seed in scenario.SEEDS:
        whole = seed.triple()
        outcome = scenario.observe(whole)[whole.test]
        assert getattr(outcome, seed.holds), seed.name
        for premise in seed.breaks:
            broken = seed.triple(premise)
            assert not getattr(scenario.observe(broken)[broken.test], seed.holds), premise


def test_seeds_cover_every_required_premise(scenario):
    premises = " / ".join(p for s in scenario.SEEDS for p in s.breaks)
    for part in (
        "between capture and use",
        "the handler matches",
        "no second call",
        "no nearer configuration",
        "no default evaluates",
        "before the patch is active",
        "sibling reads the changed name",
        "no automatic fixture",
    ):
        assert part in premises


def test_a_seed_with_two_places_is_a_mistake(scenario):
    seed = scenario.Seed("s", "reach", "a.py::t", "## a.py\nx = 1\nx = 1\n", ("x = 1", "x = 2"), {})
    with pytest.raises(ValueError, match="no single place"):
        seed.triple()


BENCH_CODE = "RATE = 3\n\n\ndef touched():\n    return 1\n\n\ndef quiet():\n    return 5\n"
BENCH = {
    "bench.py": BENCH_CODE,
    "test_bench.py": """\
import bench


def test_touched():
    assert bench.touched()


def test_quiet():
    assert bench.quiet() == 5
""",
}


@pytest.mark.parametrize("name", ["hidden_call", "added_autouse", "eager_default"])
def test_breaker_brings_the_change_into_a_cleared_test(scenario, name):
    before = pair(scenario, BENCH, "return 1", "return 2", "test_bench.py::test_quiet")
    assert scenario.observe(before)[before.test].avoid
    after = scenario.BREAKERS[name](before, "test_bench.py::test_touched")
    assert after.test == before.test
    assert "test_touched()" in after.base["test_bench.py"].replace("def test_touched()", "")
    assert not scenario.observe(after)[after.test].avoid


def test_reading_a_changed_name_ends_the_avoidance(scenario):
    before = pair(scenario, BENCH, "RATE = 3", "RATE = 4", "test_bench.py::test_quiet")
    assert list(scenario.changed_names(before)) == [("bench.py", "RATE")]
    assert scenario.observe(before)[before.test].avoid
    after = scenario.read_changed_name(before, "bench.py", "RATE")
    assert "from bench import RATE as zq_read; zq_read" in after.head["test_bench.py"]
    outcome = scenario.observe(after)[after.test]
    assert outcome.reach and not outcome.avoid
    with pytest.raises(scenario.Refused, match="no plain import"):
        scenario.read_changed_name(before, "bench.py", "SPEED")


def test_leaving_early_ends_the_reach(scenario):
    before = pair(scenario, BENCH, "return 1", "return 2", "test_bench.py::test_touched")
    outcome = scenario.observe(before)[before.test]
    assert outcome.reach and outcome.starts == ("test_touched",)
    after = scenario.early_return(before)
    assert not scenario.observe(after)[after.test].reach


def test_replacing_every_project_name_ends_the_reach(scenario):
    before = pair(scenario, BENCH, "return 1", "return 2", "test_bench.py::test_touched")
    after = scenario.replaced_names(before)
    source = after.head["test_bench.py"]
    assert "def test_touched():\n    bench = zq_inert\n    assert bench.touched()" in source
    assert not scenario.observe(after)[after.test].reach


@pytest.mark.parametrize(
    "text, reason",
    [
        ("def test_it(box):\n    pass\n", "receives objects"),
        ("import kit\n\n\ndef test_it():\n    import kit\n    kit.a()\n", "imports or rebinds"),
        ("kit = 1\n\n\ndef test_it():\n    global kit\n    kit = 2\n", "imports or rebinds"),
        ("import os\n\n\ndef test_it():\n    kit = os.sep\n    assert kit\n", "no project name"),
    ],
)
def test_replacement_needs_a_plain_test(scenario, text, reason):
    with pytest.raises(scenario.Refused, match=reason):
        scenario.replaced_names(one(scenario, text))


def test_replacement_refuses_an_edited_test(scenario):
    text = "import kit\n\n\ndef test_it():\n    assert kit.a(1)\n"
    head = {"test_it.py": text.replace("1", "2")}
    with pytest.raises(scenario.Refused, match="part of the change"):
        scenario.replaced_names(scenario.Triple({"test_it.py": text}, head, "test_it.py::test_it"))


OWNER = {
    "conftest.py": "import pytest\n\n\n@pytest.fixture\ndef mode():\n    return 'a'\n",
    "bench.py": BENCH_CODE,
    "test_bench.py": """\
import bench


def test_touched():
    assert bench.touched()


def test_quiet(mode):
    assert mode
""",
}


def test_a_nearer_fixture_ends_the_avoidance(scenario):
    before = pair(scenario, OWNER, "return 1", "return 2", "test_bench.py::test_quiet")
    assert scenario.observe(before)[before.test].avoid
    after = scenario.nearer_fixture(before, "test_bench.py::test_touched")
    assert "@zq_runner.fixture\ndef mode():\n    test_touched()" in after.base["test_bench.py"]
    assert not scenario.observe(after)[after.test].avoid


@pytest.mark.parametrize(
    "head, reason",
    [
        ("def test_it():", "no fixture of another owner"),
        ("def test_it(request):", "no fixture of another owner"),
        ("@pytest.mark.parametrize('box', [1])\ndef test_it(box):", "no fixture of another owner"),
        ("@patch('a.b')\ndef test_it(box):", "a decorator may fill"),
        ("@pytest.fixture\ndef box():\n    pass\n\n\ndef test_it(box):", "no fixture of another"),
    ],
)
def test_nearer_fixture_needs_a_requested_name(scenario, head, reason):
    text = f"def test_a():\n    pass\n\n\n{head}\n    pass\n"
    with pytest.raises(scenario.Refused, match=reason):
        scenario.nearer_fixture(one(scenario, text), "test_it.py::test_a")


def test_a_surviving_reach_must_begin_in_the_test(scenario):
    late = scenario.Outcome("confirmed", "", starts=("cleanup",))
    assert late.holds("reach", "a.py::test_it") and not late.holds("entry", "a.py::test_it")
    assert scenario.Outcome("confirmed", "", starts=("A.test_it",)).holds(
        "entry", "a.py::A.test_it"
    )


@pytest.mark.parametrize(
    "text, other, reason",
    [
        ("def test_it():\n    pass\n", "other.py::test_a", "another owner"),
        ("def test_it():\n    pass\n", "test_it.py::test_a", "needs its runner"),
        (
            "def test_a(x):\n    pass\n\n\ndef test_it():\n    pass\n",
            "test_it.py::test_a",
            "runner",
        ),
        (
            "def test_a():\n    yield\n\n\ndef test_it():\n    pass\n",
            "test_it.py::test_a",
            "runner",
        ),
        ("def test_a():\n    pass\n\n\ndef test_it(): '''Doc.'''\n", "test_it.py::test_a", "no st"),
        (
            "def test_a():\n    pass\n\n\ndef test_it(): return [\n    1]\n",
            "test_it.py::test_a",
            None,
        ),
    ],
)
def test_breaker_refuses_without_a_direct_call(scenario, text, other, reason):
    triple = one(scenario, text)
    if reason is None:
        assert (
            "def test_it(): test_a(); return ["
            in (scenario.hidden_call(triple, other).head["test_it.py"])
        )
        return
    with pytest.raises(scenario.Refused, match=reason):
        scenario.hidden_call(triple, other)


def test_breaker_of_a_method_uses_the_receiver(scenario):
    text = """\
class TestIt:
    def test_a(self):
        pass

    def test_it(self):
        pass
"""
    triple = one(scenario, text, "test_it.py::TestIt.test_it")
    after = scenario.hidden_call(triple, "test_it.py::TestIt.test_a")
    assert "def test_it(self):\n        self.test_a()\n        pass" in after.head["test_it.py"]
    for name in ("added_autouse", "eager_default"):
        with pytest.raises(scenario.Refused, match="needs its owner"):
            scenario.BREAKERS[name](triple, "test_it.py::TestIt.test_a")


LAST = """\
import unittest


def test_plain():
    total = [
        1,
    ]  # note
    for x in total: print(x)  # é


class TestBox(unittest.TestCase):
\tdef test_tab(self):
\t\twith self.subTest():
\t\t\tpass
\t\tdef inner():
\t\t\treturn 1
"""


def test_final_call_is_the_only_change_and_comes_last(scenario):
    tests = ("a.py::test_plain", "a.py::TestBox.test_tab", "a.py::Gone.test_it")
    after = scenario.final_call(scenario.Triple({"a.py": LAST}, {"a.py": LAST}, tests[2], tests))
    assert (after.test, *after.more) == tests[:2]
    text = after.head["a.py"]
    assert "    for x in total: print(x)\n    zq_probe()  # é\n" in text
    assert text.endswith("\t\t\treturn 1\n\t\tzq_probe()\n\n\ndef zq_probe():\n    return 2\n")
    assert after.base["a.py"] == text.replace("return 2", "return 1")
    changed = scenario.Triple({"a.py": LAST}, {"a.py": LAST + "x = 1\n"}, tests[0])
    with pytest.raises(scenario.Refused, match="the revisions differ already"):
        scenario.final_call(changed)


@pytest.mark.parametrize(
    "text",
    [
        "def test_it(): pass\n",
        "def test_it():\n    if limit:\n        return\n    pass\n",
        "def test_it():\n    raise ValueError\n",
        "def test_it():\n    x = yield\n    assert x\n",
        "import pytest\n\n\ndef test_it():\n    pytest.importorskip('left')\n    pass\n",
        "import pytest\n\n\n@pytest.mark.skipif(late, reason='')\ndef test_it():\n    pass\n",
        "import pytest\n\npytestmark = pytest.mark.xfail\n\n\ndef test_it():\n    pass\n",
        "if late:\n    def test_it():\n        pass\n",
        "def test_it():\n    pass\n\n\ndef test_it():\n    pass\n",
    ],
)
def test_final_call_leaves_out_a_test_that_may_end_early(scenario, text):
    with pytest.raises(scenario.Refused, match="every test may end early"):
        scenario.final_call(scenario.Triple({"a.py": text}, {"a.py": text}, "a.py::test_it"))


def test_final_call_reads_the_marks_of_the_class(scenario):
    text = "import unittest\n\n\n@unittest.skipIf(late, '')\nclass T:\n    def test_it(self):\n"
    text += "        pass\n"
    with pytest.raises(scenario.Refused, match="every test may end early"):
        scenario.final_call(scenario.Triple({"a.py": text}, {"a.py": text}, "a.py::T.test_it"))


BLOCKS = """\
import pytest
from pytest import raises


def test_two():
    with pytest.raises(ValueError):
        int("a")  # note
    with open("a") as file, raises(KeyError) as info: {}[file]
    with open("a"):
        pass


class TestBox:
    def test_nested(self):
        for x in (1,):
            with self.assertRaises(ValueError):
                if x:
                    raise ValueError
        with self.assertRaises(KeyError):
            with self.assertRaises(ValueError):
                int("b")


def test_none():
    pass
"""


def test_blocked_call_ends_each_block_that_has_to_raise(scenario):
    tests = ("a.py::test_none", "a.py::test_two", "a.py::TestBox.test_nested")
    after = scenario.blocked_call(
        scenario.Triple({"a.py": BLOCKS}, {"a.py": BLOCKS}, "a.py", tests)
    )
    assert (after.test, *after.more) == tests[1:]
    text = after.head["a.py"]
    assert '        int("a")\n        zq_probe()  # note\n' in text
    assert "as info: {}[file]; zq_probe()\n" in text
    assert "                    raise ValueError\n                zq_probe()\n" in text
    assert 'int("b")\n                zq_probe()\n            zq_probe()\n' in text
    assert text.count("zq_probe()") == 6 and "return 2" in text
    with pytest.raises(scenario.Refused, match="no test expects a failure"):
        scenario.blocked_call(scenario.Triple({"a.py": BLOCKS}, {"a.py": BLOCKS}, tests[0]))


FIXTURES = """\
import pytest


@pytest.fixture
def box():
    '''A box.'''
    return 1


@pytest.fixture(params=[1, 2])
def many(request): yield request.param


@pytest.fixture(name="other")
def renamed():
    return 1


@pytest.fixture
def given():
    return 2


def test_one(box, many):
    pass


@pytest.mark.parametrize("given", [1])
def test_two(given):
    pass


@pytest.mark.skip
def test_three(given):
    pass


class TestIt:
    def test_four(self, box, renamed):
        pass
"""


def test_fixture_call_starts_each_fixture_that_surely_runs(scenario):
    tests = [f"a.py::{t}" for t in ("test_two", "test_one", "test_three", "TestIt.test_four")]
    files = {"a.py": FIXTURES}
    after = scenario.fixture_call(scenario.Triple(files, files, tests[0], tuple(tests[1:])))
    assert (after.test, *after.more) == (tests[1], tests[3])
    text = after.head["a.py"]
    assert "    '''A box.'''\n    zq_probe()\n    return 1\n" in text
    assert "def many(request): zq_probe(); yield request.param\n" in text
    assert text.count("zq_probe()") == 3
    with pytest.raises(scenario.Refused, match="no test names a fixture of its file"):
        scenario.fixture_call(scenario.Triple(files, files, tests[2]))


def test_a_test_cannot_avoid_its_own_fixture(scenario, monkeypatch):
    outcome = scenario.Outcome("", "avoided")
    monkeypatch.setattr(scenario, "observe", lambda t: dict.fromkeys((t.test, *t.more), outcome))
    study = scenario.Study("probe")
    study.probes({"a.py": FIXTURES}, ["a.py::test_one"])
    assert [f["step"] for f in study.findings] == ["final_call", "fixture_call"]
    assert {f["grade"] for f in study.findings} == {"wrong claim"}


@pytest.mark.parametrize("wrong, name", [("avoided", "final_call"), ("", "blocked_call")])
def test_a_wrong_answer_to_a_probe_is_a_wrong_claim(scenario, monkeypatch, wrong, name):
    outcome = scenario.Outcome("" if wrong else "confirmed", wrong)
    monkeypatch.setattr(scenario, "observe", lambda t: dict.fromkeys((t.test, *t.more), outcome))
    study = scenario.Study("probe")
    study.probes({"a.py": BLOCKS}, ["a.py::test_two"])
    [finding] = study.findings
    assert (finding["kind"], finding["step"], finding["grade"]) == ("survives", name, "wrong claim")
    other = ({"final_call", "blocked_call"} - {name}).pop()
    assert study.counts[name, "survives"] == 1
    assert study.counts[other, "avoided" if wrong else "reached"] == 1


def test_an_outside_operation_may_be_what_raises(scenario, monkeypatch):
    outcome = scenario.Outcome("confirmed", "", assumed=("opaque subscript",))
    monkeypatch.setattr(scenario, "observe", lambda t: dict.fromkeys((t.test, *t.more), outcome))
    study = scenario.Study("probe")
    study.probes({"a.py": BLOCKS}, ["a.py::test_two"])
    assert not study.findings and study.counts["blocked_call", "assumed"] == 1


def test_an_outcome_names_the_outside_operations_it_relies_on(scenario):
    test = "import lib\nimport outside\n\n\ndef test_two():\n    {}lib.touched()\n"
    for line, assumed in (("", ()), ("outside.start()\n    ", ("external outside.start",))):
        base = {"lib.py": "def touched():\n    return 1\n", "test_a.py": test.format(line)}
        head = base | {"lib.py": base["lib.py"].replace("1", "2")}
        triple = scenario.Triple(base, head, "test_a.py::test_two")
        outcome = scenario.observe(triple)[triple.test]
        assert (outcome.reach, outcome.assumed) == ("confirmed", assumed)


# Comparison and report


def test_comparison_separates_limits_from_differences(scenario):
    done = scenario.Outcome("confirmed", "")
    assert scenario.compare(done, scenario.Outcome("confirmed", "", "", "other reason")) == "same"
    assert scenario.compare(done, scenario.Outcome("", "", "step limit")) == "limit"
    assert scenario.compare(done, scenario.Outcome("", "", "call depth at a.py:3")) == "limit"
    assert scenario.compare(done, scenario.Outcome("", "", "opaque limit in a.py")) == "differs"
    assert scenario.compare(done, scenario.Outcome("conditional", "")) == "differs"
    clear = scenario.Outcome("", "avoided", "finished")
    gap = scenario.Outcome("", "", "finished", "paths: branch limit")
    assert scenario.compare(clear, gap) == "limit"
    assert scenario.compare(done, clear) == "differs"


def test_only_a_missing_proof_leaves_the_claims_intact(scenario):
    reach, avoid = scenario.Outcome("confirmed", ""), scenario.Outcome("", "avoided")
    nothing = scenario.Outcome("", "")
    assert scenario.grade("differs", reach, nothing) == "lost proof"
    assert scenario.grade("differs", nothing, avoid) == "lost proof"
    assert scenario.grade("differs", reach, avoid) == "wrong claim"
    assert scenario.grade("differs", avoid, reach) == "wrong claim"
    assert scenario.grade("survives", avoid, avoid) == "wrong claim"
    assert scenario.grade("both proofs", reach, reach) == "wrong claim"
    assert scenario.grade("failure", nothing, nothing) == "error"


def test_a_seed_without_its_certain_proof_is_a_finding(scenario, monkeypatch):
    seed = next(s for s in scenario.SEEDS if s.holds == "reach")
    for found, grade in (("", "lost proof"), ("avoided", "wrong claim")):
        outcome = scenario.Outcome("", found)
        monkeypatch.setattr(scenario, "observe", lambda t, ids=None, o=outcome: {t.test: o})
        study = scenario.run_seed((seed, []))
        assert [(f["kind"], f["grade"]) for f in study.findings] == [("seed", grade)]


def test_selection_keeps_rare_verdicts(scenario):
    rows = {f"a.py::test_{i:02}": scenario.Outcome("", "", "opaque") for i in range(20)}
    rows["a.py::test_z"] = scenario.Outcome("", "avoided")
    rows["a.py::test_y"] = scenario.Outcome("confirmed", "")
    picked = scenario.chosen(rows, 4)
    assert picked == ["a.py::test_00", "a.py::test_01", "a.py::test_y", "a.py::test_z"]
    assert scenario.chosen({}, 4) == []


def case(tmp_path, base, head, tests):
    data = dict(id="own/one", base=base, head=head, labels=dict.fromkeys(tests, "hidden"))
    (tmp_path / "index.json").write_text(json.dumps(["own/one"]))
    (tmp_path / "own_one.json").write_text(json.dumps(data))
    return tmp_path


def test_cached_case_gives_identifiers_without_labels(scenario, tmp_path):
    folder = case(tmp_path, {"a.py": ""}, {"a.py": ""}, ["b", "a"])
    assert list(scenario.cached(folder)) == [("own/one", {"a.py": ""}, {"a.py": ""}, ["a", "b"])]
    assert list(scenario.jobs(folder, True, ["add_comments"], False)) == [
        ("own/one", {"a.py": ""}, {"a.py": ""}, ["a", "b"], ["add_comments"], False)
    ]


def test_a_sample_takes_every_nth_case(scenario, tmp_path):
    names = [f"own/n{i:02}" for i in range(15)]
    for name in names:
        data = dict(base={}, head={}, labels={} if name == names[4] else {"a.py::t": "hidden"})
        (tmp_path / f"{name.replace('/', '_')}.json").write_text(json.dumps(data))
    (tmp_path / "index.json").write_text(json.dumps(names))
    picked = [j[0] for j in scenario.jobs(tmp_path, False, [], False, 7)]
    assert picked == [names[0], names[7], names[14]]
    smoke = [j[0] for j in scenario.jobs(tmp_path, True, [], False)]
    assert smoke == [n for n in names[:12] if n != names[4]]


@pytest.mark.parametrize("each", [False, True])
def test_case_study_counts_every_family(scenario, each):
    triple = pair(scenario, BENCH, "return 1", "return 2")
    tests = ["test_bench.py::test_quiet", "test_bench.py::test_touched"]
    study = scenario.run_case(
        ("bench", triple.base, triple.head, tests, list(scenario.FAMILIES), each)
    )
    assert study.findings == []
    assert study.counts["normal_layout", "same"] == 2
    assert study.counts["rename_packages", "refused: no package is defined"] == 1
    for name in ("hidden_call", "added_autouse", "eager_default", *scenario.LEAVERS):
        assert study.counts[name, "gone"] == 1
    assert study.counts["baseline", "avoided"] == study.counts["baseline", "confirmed"] == 1
    assert study.counts["final_call", "reached"] == 2


def test_a_breaker_takes_a_test_that_can_be_called(scenario):
    rows = """

@pytest.mark.parametrize("n", [1])
def test_each(n):
    assert bench.touched() == n
"""
    code = BENCH | {"test_bench.py": "import pytest\n" + BENCH["test_bench.py"] + rows}
    triple = pair(scenario, code, "return 1", "return 2")
    tests = [f"test_bench.py::test_{name}" for name in ("each", "quiet", "touched")]
    study = scenario.run_case(("bench", *triple.sides, tests, [], False))
    assert study.counts["baseline", "confirmed"] == 2
    assert study.counts["hidden_call", "gone"] == 1
    assert "refused: the other test needs its runner" not in {k[1] for k in study.counts}


def test_unsound_producer_is_caught(scenario, monkeypatch):
    from scripts import operation_bypass

    class Verdict:
        failed = {}
        assumed = ()
        rows = scripts = (1, 1)
        entered = loaded = inert = exposed = ((), ())

    monkeypatch.setattr(operation_bypass, "clear", lambda *a: Verdict)
    triple = pair(scenario, BENCH, "return 1", "return 2")
    tests = ["test_bench.py::test_quiet", "test_bench.py::test_touched"]
    study = scenario.run_case(("bench", triple.base, triple.head, tests, [], False))
    kinds = [(f["kind"], f["step"]) for f in study.findings]
    assert kinds[0] == ("both proofs", "")
    assert ("survives", "hidden_call") in kinds
    assert ("survives", "added_autouse") in kinds
    assert kinds.count(("survives", "final_call")) == 2
    row = study.findings[0]["before"]
    assert study.texts[row["head"]["bench.py"]] == triple.head["bench.py"]


def test_an_outcome_covers_the_records_of_its_proofs(scenario):
    tests = ("test_bench.py::test_quiet", "test_bench.py::test_touched")
    triple = pair(scenario, BENCH, "return 1", "return 2", tests[0])
    seen = scenario.observe(triple, tests)
    assert len({seen[t].proof for t in tests}) == 2 and all(seen[t].proof for t in tests)
    assert seen == scenario.observe(triple, tests)
    # The record names its sources, so another comment gives the same verdict in another record.
    after = scenario.observe(scenario.add_comments(triple), tests)
    assert [o.verdict for o in after.values()] == [o.verdict for o in seen.values()]
    assert not {o.proof for o in after.values()} & {o.proof for o in seen.values()}
    absent = scenario.observe(triple, ["test_bench.py::test_absent"])
    assert [o.proof for o in absent.values()] == [""]


def test_a_change_gives_the_same_records_in_another_order(scenario, monkeypatch):
    monkeypatch.setattr(scenario, "SHARED", {"int": "real", "os.path": "join"})
    tests = ["test_bench.py::test_quiet", "test_bench.py::test_touched"]
    mine = ("bench", *pair(scenario, BENCH, "return 1", "return 2").sides, tests)
    changes = [*scenario.meddlers(), mine]
    study = scenario.run_order(changes)
    assert study.findings == [] and study.evidence
    assert study.counts == {("another_order", "same"): 2 * sum(len(c[3]) for c in changes)}


def test_the_shared_programs_tell_a_marked_class_from_a_clean_one(scenario):
    marks, reads = scenario.meddlers()
    [tried], [clean] = scenario.proofs([marks]), scenario.proofs([reads])
    assert not any(map(scenario.failure, [*tried.values(), *clean.values()]))
    assert sum(o.reach == "confirmed" for o in tried.values()) > len(tried) / 2
    assert sum(o.avoid == "avoided" for o in clean.values()) > len(clean) / 3
    int_mark = clean["test_shared.py::test_0_0"]
    assert reads[1]["test_shared.py"].count("if hasattr(int, 'mark'):") == 1
    assert int_mark.verdict == ("", "avoided")


def test_state_that_is_left_for_the_next_change_is_an_error(scenario, monkeypatch):
    used = []

    def leaky(changes):
        used.append([name for name, *_ in changes])
        return [{c[3][0]: scenario.Outcome("", "", f"after {i}")} for i, c in enumerate(changes)]

    monkeypatch.setattr(scenario, "fresh", leaky)
    changes = [(name, {}, {}, [f"{name}.py::test_it"]) for name in "abc"]
    study = scenario.run_order(changes)
    assert used == [["a"], ["b"], ["c"], ["a", "b", "c"], ["c", "b", "a"]]
    assert study.counts == {("another_order", "same"): 2, ("another_order", "differs"): 4}
    assert [(f["case"], f["grade"]) for f in study.findings] == [(c, "error") for c in "bcab"]


def test_spelling_dependent_producer_is_traced_to_one_step(scenario, monkeypatch):
    from scripts import operation_harness

    prove = operation_harness.prove

    def picky(pair, path, qual):
        named = "touched" in pair[0].side.trees["bench.py"].body[1].name
        return prove(pair, path, qual) if named else (None, "unknown name")

    monkeypatch.setattr(operation_harness, "prove", picky)
    triple = pair(scenario, BENCH, "return 1", "return 2")
    families = ["add_comments", "rename_functions", "normal_layout"]
    study = scenario.run_case(
        ("bench", triple.base, triple.head, ["test_bench.py::test_touched"], families, False)
    )
    [finding] = [f for f in study.findings if f["kind"] == "differs"]
    assert finding["step"] == "rename_functions"
    assert finding["before"]["outcome"]["reach"] == "confirmed"
    assert finding["after"]["outcome"]["why"] == "unknown name"
    assert "def touched" in study.texts[finding["before"]["base"]["bench.py"]]
    assert "def touched" not in study.texts[finding["after"]["base"]["bench.py"]]


def test_every_changing_step_of_a_row_is_found_by_halving(scenario, monkeypatch):
    judged = []

    def outcome(triple, tests=None):
        judged.append(triple)
        text = triple.head["a.py"]
        verdict = ("", "avoided") if "g" in text else ("confirmed" if "b" in text else "", "")
        return {t: scenario.Outcome(*verdict) for t in (triple.test, *triple.more)}

    monkeypatch.setattr(scenario, "observe", outcome)
    letters = "abcdefghijklmnop"
    for letter in letters:
        monkeypatch.setitem(
            scenario.FAMILIES, letter, lambda t, x=letter: t.each(lambda p, text: text + f"#{x}\n")
        )
    triple = scenario.Triple({"a.py": ""}, {"a.py": ""}, "a.py::t", ("a.py::u",))
    study = scenario.Study("row")
    study.joined(triple, outcome(triple), list(letters))
    assert [(f["step"], f["before"]["test"]) for f in study.findings] == [
        (step, test) for step in "bg" for test in ("a.py::t", "a.py::u")
    ]
    assert all(study.counts[x, "same"] == 2 for x in letters if x not in "bg")
    assert study.counts["b", "differs"] == study.counts["g", "differs"] == 2
    assert len(judged) < 10


@pytest.mark.parametrize("name", ["worlds", "prove"])
def test_an_error_of_the_producer_is_a_finding(scenario, monkeypatch, name):
    from scripts import operation_harness

    def broken(*args):
        raise LookupError("lost")

    monkeypatch.setattr(operation_harness, name, broken)
    triple = pair(scenario, BENCH, "return 1", "return 2", "test_bench.py::test_quiet")
    assert scenario.failure(scenario.observe(triple)[triple.test]) == (
        "evaluator failure LookupError"
    )
    study = scenario.run_case(("bench", *triple.sides, [triple.test], ["add_comments"], False))
    assert [(f["kind"], f["step"]) for f in study.findings] == [
        ("failure", "evaluator failure LookupError")
    ]


def test_a_reasoned_abstention_is_no_error(scenario):
    assert not scenario.failure(scenario.Outcome("", "", "opaque internal name", "paths: opaque"))
    inner = scenario.Outcome("", "", "finished", "paths: internal KeyError at engine:3")
    assert scenario.failure(inner) == "internal KeyError at engine:3"


def test_unparsable_case_is_counted(scenario):
    study = scenario.run_case(("broken", {"a.py": "("}, {"a.py": "x"}, ["a.py::t"], [], False))
    assert study.counts["case", "refused: source does not parse: SyntaxError"] == 1


def test_command_writes_a_repeatable_report(scenario, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(scenario, "SHARED", {"int": "real"})
    triple = pair(scenario, BENCH, "return 1", "return 2")
    folder = case(tmp_path, triple.base, triple.head, ["test_bench.py::test_quiet"])
    reports = []
    for name in ("one.json", "two.json"):
        args = ["--full", "--cases", str(folder), "--family", "add_comments"]
        assert not scenario.main([*args, "--output", str(tmp_path / name)])
        reports.append((tmp_path / name).read_bytes())
        monkeypatch.delenv("PYTHONHASHSEED")  # the command picks the same seed by itself
    assert reports[0] == reports[1]
    report = json.loads(reports[0])
    assert report["cases"] == len(scenario.SEEDS) + 1
    assert (report["mode"], report["each"], report["every"]) == ("full", False, 1)
    assert (report["seed"], report["reordered"]) == ("11", 1)
    assert report["findings"] == []
    assert report["steps"]["add_comments"]["same"] > len(scenario.SEEDS)
    assert report["steps"]["another_order"].keys() == {"same"} and report["evidence"]
    assert "operation_harness.py" in report["code"]
    assert "hidden" not in reports[0].decode()
    assert "no findings in 16 changes" in capsys.readouterr().out


@pytest.mark.parametrize("grade, status", [("lost proof", False), ("wrong claim", True)])
def test_a_lost_proof_alone_does_not_fail_the_run(scenario, tmp_path, monkeypatch, grade, status):
    report = dict(findings=[dict(grade=grade)], cases=1, changed=[], steps={}, refusals={})
    monkeypatch.setattr(scenario, "study_all", lambda args: report)
    monkeypatch.setattr(scenario, "SMOKE", tmp_path / "smoke.json")
    monkeypatch.setattr(scenario, "REPORT", tmp_path / "full.json")
    command = ["--smoke"]
    assert scenario.main(command) is status
    report |= dict(findings=[], changed=["operation_engine.py"])
    assert scenario.main(command) is True
    why = {f"{scenario.NO_SYNTAX}: SyntaxError": 1}
    report |= dict(changed=[], refusals=dict(case=why))
    assert scenario.main(command) is False
    report |= dict(refusals=dict(break_lines=why))
    assert scenario.main(command) is True
    assert [p.name for p in tmp_path.iterdir()] == ["smoke.json"]  # a full report stays
    scenario.main(["--full"])
    assert (tmp_path / "full.json").exists()


def test_an_interrupted_run_resumes_from_its_parts(scenario, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(scenario, "SHARED", {"int": "real"})
    triple = pair(scenario, BENCH, "return 1", "return 2")
    folder = case(tmp_path, triple.base, triple.head, ["test_bench.py::test_quiet"])
    parts, out = tmp_path / "parts", tmp_path / "report.json"
    args = ["--full", "--cases", str(folder), "--family", "add_comments", "--output", str(out)]
    assert not scenario.main(args)
    whole = out.read_bytes()
    assert not scenario.main([*args, "--parts", str(parts)])
    kept = sorted(parts.iterdir())
    assert len(kept) == len(scenario.SEEDS) + 2 and {p.suffix for p in kept} == {".json"}
    kept[0].unlink()
    times = {p: p.stat().st_mtime_ns for p in kept[1:]}
    assert not scenario.main([*args, "--parts", str(parts)])
    assert kept[0].exists() and times == {p: p.stat().st_mtime_ns for p in kept[1:]}
    assert out.read_bytes() == whole
    code = scenario.digests()
    cancelled = []
    shutdown = scenario.ProcessPoolExecutor.shutdown

    def watched(pool, wait=True, *, cancel_futures=False):
        cancelled.append((wait, cancel_futures))
        shutdown(pool, wait, cancel_futures=cancel_futures)

    monkeypatch.setattr(scenario.ProcessPoolExecutor, "shutdown", watched)
    monkeypatch.setattr(scenario, "digests", lambda: code | {"operation_harness.py": "new"})
    with pytest.raises(SystemExit, match="the code changed during the run"):
        scenario.main([*args, "--parts", str(parts)])
    assert sorted(parts.iterdir()) == kept
    assert cancelled == [(True, True)]


def test_a_part_never_mixes_two_versions_of_the_code(scenario, tmp_path):
    triple = pair(scenario, BENCH, "return 1", "return 2")
    job = ("bench", *triple.sides, ["test_bench.py::test_quiet"], ["add_comments"], False)
    part = tmp_path / "part.json"
    with pytest.raises(SystemExit, match="the code changed"):
        scenario.finish(scenario.run_case, job, part, {"operation_harness.py": "old"})
    assert not list(tmp_path.iterdir())
    row = scenario.finish(scenario.run_case, job, part, scenario.digests())
    assert json.loads(part.read_text()) == row


def test_a_change_of_the_code_is_reported(scenario):
    code = scenario.digests()
    assert scenario.summary([], {}, code)["changed"] == []
    old = code | {"operation_harness.py": "old", "operation_gone.py": "old"}
    assert scenario.summary([], {}, old)["changed"] == [
        "operation_gone.py",
        "operation_harness.py",
    ]

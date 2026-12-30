import ast
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def scenario():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import scenario_reduce

        yield scenario_reduce


def pair(scenario, text, old="", new="", test="test_it.py::test_it"):
    return scenario.Triple({"test_it.py": text}, {"test_it.py": text.replace(old, new)}, test)


def text_of(triple):
    return next(iter(triple.head.values()))


def after(scenario, stage, text, pick=lambda units: units):
    """The head text once one stage has removed the picked units."""
    listed, remove = {name: (a, b) for name, a, b in scenario.STAGES}[stage]
    triple = pair(scenario, text)
    return text_of(remove(triple, pick(listed(triple))))


# Units that both revisions share


def test_equal_statements_of_one_scope_are_counted(scenario):
    tree = ast.parse("a()\na()\n\n\ndef f():\n    a()\n")
    keys = [key for key, *_ in scenario.statements(tree)]
    assert [(scope, n) for scope, _, n in keys] == [("", 0), ("", 1), ("", 0), (".f", 0)]
    assert keys[0][1] == keys[1][1] == keys[3][1]


def test_a_block_owner_keeps_its_key_when_the_block_differs(scenario):
    one, two = (ast.parse(f"if a:\n    x = {n}\nelse:\n    y()\n") for n in (1, 2))
    keys = [{key for key, *_ in scenario.statements(t)} for t in (one, two)]
    assert len(keys[0] & keys[1]) == 2


@pytest.mark.parametrize(
    "text", ["try:\n    a()\nexcept {}:\n    b()\n", "match a:\n    case {}:\n        b()\n"]
)
def test_what_selects_a_block_is_part_of_the_key(scenario, text):
    one, two = (scenario.header(ast.parse(text.format(n)).body[0]) for n in ("k.One", "k.Two"))
    assert one != two


def test_a_statement_is_removed_from_both_revisions(scenario):
    triple = pair(scenario, "def test_it():\n    a()\n    b(1)\n", "b(1)", "b(2)")
    units = [u for u in scenario.every_statement(triple) if '"a"' in u[1][1]]
    new = scenario.drop_statements(triple, units)
    assert len(units) == 1
    assert new.base["test_it.py"] == "def test_it():\n    b(1)"
    assert new.head["test_it.py"] == "def test_it():\n    b(2)"


# Stages


def test_file_stage_keeps_the_files_of_the_tests(scenario):
    files = {"a.py": "", "b.py": "", "test_it.py": ""}
    triple = scenario.Triple(files, files, "test_it.py::test_it", ("b.py::test_b",))
    assert scenario.files(triple) == [("a.py",)]
    assert scenario.drop_files(triple, [("a.py",)]).base == {"b.py": "", "test_it.py": ""}


def test_definition_stage_leaves_valid_bodies(scenario):
    text = "class A:\n\n    def f(self):\n        pass\n\n\nx = 1\n"
    inner = after(scenario, "definitions", text, lambda units: units[1:])
    assert inner == "class A:\n    pass\nx = 1"
    assert after(scenario, "definitions", text) == "x = 1"


@pytest.mark.parametrize(
    "text, block, expected",
    [
        ("if a:\n    b()\nelse:\n    c()\n", "body", "b()"),
        ("if a:\n    b()\nelse:\n    c()\n", "orelse", "c()"),
        ("for a in b:\n    c()\n    d()\n", "body", "c()\nd()"),
        ("with a:\n    with b:\n        c()\n", "body", "c()"),
        ("try:\n    a()\nfinally:\n    b()\n", "finalbody", "b()"),
    ],
)
def test_block_stage_unwraps(scenario, text, block, expected):
    picked = after(scenario, "blocks", text, lambda units: [u for u in units if u[-1] == block])
    assert picked == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("f(1, *a, b=2, **c)\n", "f()"),
        ("x = {5: 6, 7: 8}\n", "x = {}"),
        ("def f(a, /, b, c=1, *d, e, g=2, **h) -> int:\n    pass\n", "def f():\n    pass"),
        ("@a\n@b\nclass A(B, m=C):\n    pass\n", "class A:\n    pass"),
        ("def f(a: int):\n    pass\n", "def f():\n    pass"),
        ("x: int = 1\n", "x: int = 1"),
    ],
)
def test_element_stage_removes_members(scenario, text, expected):
    assert after(scenario, "elements", text).strip() == expected


def test_element_stage_keeps_defaults_with_their_parameters(scenario):
    text = "def f(a, b=1, c=2):\n    pass\n"

    def named(position):
        return lambda units: [u for u in units if u[3:] == ("drop", "args", position)]

    assert after(scenario, "elements", text, named(0)) == "def f(b=1, c=2):\n    pass"
    assert after(scenario, "elements", text, named(1)) == "def f(a, c=2):\n    pass"


def test_expression_stage_offers_smaller_expressions(scenario):
    text = "x = f(a.b, c)\n"
    whole = [u for u in scenario.expressions(pair(scenario, text)) if u[2] == 0 and u[4] == "value"]
    results = {after(scenario, "expressions", text, lambda _, u=u: [u]) for u in whole}
    assert results == {"x = f", "x = a.b", "x = c", "x = None"}


def test_literal_stage_shrinks_equal_values_together(scenario):
    text = "a = 'word'\nb = 'word'\nc = 400\nd = 2.5\ne = b'xyz'\nf = '--'\ng = 1\nh = True\n"
    assert after(scenario, "literals", text).split("\n") == [
        *("a = 'w'", "b = 'w'", "c = 2", "d = 2", "e = b'a'", "f = 'a'", "g = 1", "h = True")
    ]


def test_folder_stage_follows_imports(scenario):
    files = {
        "deep/__init__.py": "",
        "deep/core.py": "from . import low\nfrom .low import cut\nimport deep.low as other\n",
        "deep/low.py": "def cut():\n    pass\n",
        "checks/test_core.py": "from deep.core import cut\nimport os.path\n",
    }
    triple = scenario.Triple(files, files, "checks/test_core.py::test_it")
    assert scenario.folders(triple) == [("checks",), ("deep",)]
    new = scenario.drop_folders(triple, scenario.folders(triple))
    assert new.test == "test_core.py::test_it"
    assert new.base == new.head
    assert sorted(new.base) == ["core.py", "low.py", "test_core.py"]
    assert new.base["core.py"] == "import low\nfrom low import cut\nimport low as other"
    assert new.base["test_core.py"] == "from core import cut\nimport os.path"
    files["low.py"] = ""
    with pytest.raises(scenario.Refused, match="share one path"):
        scenario.drop_folders(triple, [("deep",)])


def test_name_stage_keeps_what_the_runner_reads(scenario):
    text = "class TestLong:\n\n    def test_longer(self, amount):\n        self.amount = amount\n"
    triple = pair(scenario, text, test="test_it.py::TestLong.test_longer")
    names = scenario.long_names(triple)
    assert names == [("TestLong",), ("amount",), ("test_it",), ("test_longer",)]
    new = scenario.shorten_names(triple, names)
    path, _, qual = new.test.partition("::")
    owner, _, name = qual.partition(".")
    assert path.startswith("test_") and owner.startswith("Test") and name.startswith("test_")
    assert f"class {owner}:" in new.head[path] and f"def {name}(self, " in new.head[path]
    assert scenario.long_names(new) == []


# The search


def test_reduction_reaches_a_minimal_pair(scenario):
    text = """\
import os


class Unused:
    value = [1, 2, 3]


def test_it():
    first = os.sep
    if first:
        target(alpha, beta, 50)
"""
    triple = pair(scenario, text, "50", "70")

    def holds(t):
        return t.base != t.head and all("target(" in next(iter(s.values())) for s in t.sides)

    small, log = scenario.reduce(triple, holds)
    for side in small.sides:
        [test] = ast.parse(next(iter(side.values()))).body
        [call] = test.body
        assert test.name == small.test.partition("::")[2]
        assert ast.unparse(call).startswith("target(")
    assert small.base != small.head
    assert log[0]["stage"] == "original" and log[0]["evaluations"] == 1
    assert log[-1]["bytes"] < log[0]["bytes"]
    assert text_of(triple) == text.replace("50", "70")


def test_reduction_is_repeatable(scenario):
    seed = scenario.SEEDS[0].triple()
    holds = scenario.PREDICATES["reach"](seed)
    assert scenario.reduce(seed, holds) == scenario.reduce(seed, holds)


def test_reduction_needs_the_property_first(scenario):
    with pytest.raises(scenario.Refused, match="does not hold"):
        scenario.reduce(pair(scenario, "x = 1\n"), lambda t: False)


def test_a_spent_budget_returns_the_smallest_pair_so_far(scenario):
    text = "".join(f"x{i} = {i}\n" for i in range(30))
    good = []

    def holds(t):
        good.extend([t] if "x7 = " in text_of(t) else [])
        return "x7 = " in text_of(t)

    small, log = scenario.reduce(pair(scenario, text), holds, steps=6)
    assert log[-1]["stage"] == "budget" and log[-1]["evaluations"] == 6
    assert small == good[-1]
    assert len(text_of(small)) < len(text)


def test_invalid_candidates_are_skipped(scenario):
    triple = pair(scenario, "try:\n    a()\nexcept OSError:\n    b()\n")
    small, _ = scenario.reduce(triple, lambda t: "try" in text_of(t))
    assert isinstance(ast.parse(text_of(small)).body[0], ast.Try)


# Named properties


@pytest.mark.parametrize("name", ["captured_callable", "matching_handler", "reaching_row"])
def test_a_reach_proof_shrinks(scenario, name):
    [seed] = [s for s in scenario.SEEDS if s.name == name]
    whole = seed.triple()
    small, log = scenario.reduce(whole, scenario.PREDICATES["reach"](whole))
    assert scenario.observe(small)[small.test].reach
    assert log[-1]["bytes"] < log[0]["bytes"]
    assert small.base != small.head


def engine(scenario, monkeypatch, judge):
    """Replace the proof engine by a rule over the base text of the file that holds the test."""

    def observe(triple, tests=None):
        rows = {}
        for test in tests or (triple.test, *triple.more):
            path, _, name = test.partition("::")
            rows[test] = scenario_outcome(*judge(triple.base[path], name), starts=(name,))
        return rows

    from scripts.scenario_transform import Outcome as scenario_outcome

    monkeypatch.setattr(scenario, "observe", observe)


def test_a_contradiction_shrinks(scenario, monkeypatch):
    def judge(text, name):
        return ("confirmed" if "first" in text else ""), ("avoided" if "second" in text else "")

    engine(scenario, monkeypatch, judge)
    text = "import os\nfirst = 1\nsecond = [1, 2]\n\n\ndef test_it():\n    return first, second\n"
    small, _ = scenario.reduce(pair(scenario, text), scenario.PREDICATES["contradiction"](None))
    assert scenario.contradiction(small)
    assert len(next(iter(small.base.values()))) < len(text) / 2


def test_a_difference_keeps_its_direction(scenario, monkeypatch):
    def judge(text, name):
        return ("confirmed" if "chosen" in text else ""), ("avoided" if "lost" in text else "")

    engine(scenario, monkeypatch, judge)
    text = "import os\n\n\ndef test_it():\n    chosen = os.sep\n    return chosen\n"
    whole = pair(scenario, text)
    holds = scenario.PREDICATES["differs:rename_locals"](whole)
    small, _ = scenario.reduce(whole, holds)
    assert holds(small)
    source = next(iter(small.base.values()))
    assert "chosen" in source and "import" not in source
    assert not holds(pair(scenario, "lost = 1\n\n\ndef test_it():\n    chosen = 1\n"))


def test_a_surviving_proof_follows_the_second_test(scenario, monkeypatch):
    def judge(text, name):
        return ("", "avoided") if name == "test_it" else ("confirmed" if "Rare" in text else "", "")

    engine(scenario, monkeypatch, judge)
    text = "def test_other():\n    a = Rare\n\n\ndef test_it():\n    b = 1\n"
    whole = scenario.Triple(
        *pair(scenario, text).sides, "test_it.py::test_it", ("test_it.py::test_other",)
    )
    small, _ = scenario.reduce(whole, scenario.PREDICATES["survives:hidden_call"](whole))
    assert len(small.more) == 1 and "Rare" in text_of(small)
    for test in (small.test, *small.more):
        assert f"def {test.partition('::')[2]}()" in text_of(small)


def test_a_wrong_answer_to_a_known_call_shrinks(scenario, monkeypatch):
    engine(scenario, monkeypatch, lambda text, name: ("", "avoided" if "Rare" in text else ""))
    text = "import os\n\n\ndef test_it():\n    a = os.sep\n    b = Rare\n    return_ = a + b\n"
    whole = pair(scenario, text)
    small, _ = scenario.reduce(whole, scenario.PREDICATES["survives:final_call"](whole))
    assert "Rare" in text_of(small) and "os" not in text_of(small)
    early = pair(scenario, "def test_it():\n    if Rare:\n        return\n    a = 1\n")
    with pytest.raises(scenario.Refused, match="may end early"):
        scenario.reduce(early, scenario.PREDICATES["survives:final_call"](early))


def test_an_evaluator_failure_shrinks(scenario, monkeypatch):
    def judge(text, name):
        kind = "KeyError" if "Rare" in text else "ValueError" if "Other" in text else ""
        return "", "", f"evaluator failure {kind}" if kind else "finished"

    engine(scenario, monkeypatch, judge)
    whole = pair(scenario, "Other = 1\n\n\ndef test_it():\n    return Rare + 1\n")
    small, _ = scenario.reduce(whole, scenario.PREDICATES["failure"](whole))
    assert "Rare" in text_of(small) and "Other" not in text_of(small)
    quiet = pair(scenario, "x = 1\n")
    assert not scenario.PREDICATES["failure"](quiet)(quiet)


def test_every_family_and_breaker_has_a_property(scenario):
    names = scenario.PREDICATES.keys()
    assert {f"differs:{f}" for f in scenario.FAMILIES} <= names
    assert {f"survives:{b}" for b in (*scenario.BREAKERS, *scenario.LEAVERS)} <= names
    assert {f"survives:{p.__name__}" for p in scenario.PROBES} <= names


# Command


def test_command_prints_the_pair_and_its_log(scenario, tmp_path, capsys):
    out = tmp_path / "small.json"
    seed = scenario.SEEDS[0]
    scenario.main([seed.name, seed.test, "--predicate", "reach", "--output", str(out)])
    shown = capsys.readouterr().out
    assert shown.startswith("stage original evaluations 1 files 6")
    data = json.loads(out.read_text())
    assert data["test"] in shown and "+++ head/" in shown
    small = scenario.Triple(data["base"], data["head"], data["test"])
    assert scenario.observe(small)[small.test].reach


def test_command_reads_a_cached_case(scenario, tmp_path, capsys):
    text = "def test_it():\n    x = 1\n"
    data = dict(id="own/one", base={"test_it.py": text}, labels={"test_it.py::test_it": "hidden"})
    data["head"] = {"test_it.py": text.replace("1", "2")}
    (tmp_path / "index.json").write_text(json.dumps(["own/one"]))
    (tmp_path / "own_one.json").write_text(json.dumps(data))
    test, folder = "test_it.py::test_it", str(tmp_path)
    scenario.main(["own/one", test, "--predicate", "reach", "--cases", folder])
    assert "+++ head/test_" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="unknown case"):
        scenario.main(["own/two", test, "--predicate", "reach", "--cases", folder])
    with pytest.raises(SystemExit, match="does not hold"):
        scenario.main(["own/one", test, "--predicate", "avoid", "--cases", folder])


def test_command_starts_from_a_finding_of_the_study(scenario, tmp_path, capsys):
    text = "def test_it():\n    x = 1\n"
    side = {"test_it.py": "key"}
    before = dict(test="test_it.py::test_it", base=side, head={"test_it.py": "new"})
    texts = {"key": text, "new": text.replace("1", "2")}
    report = tmp_path / "study.json"
    report.write_text(json.dumps(dict(findings=[dict(case="own", before=before)], texts=texts)))
    args = ["--predicate", "reach", "--report", str(report)]
    scenario.main(["own", "test_it.py::test_it", *args])
    assert "+++ head/test_" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="no finding"):
        scenario.main(["own", "test_it.py::test_other", *args])

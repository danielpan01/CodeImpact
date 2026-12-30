"""The generator of metaclass programs decides by itself, and its answers were checked by hand."""

import ast
import json
import subprocess
import sys
from collections import Counter
from dataclasses import replace
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def module(monkeypatch):
    global study
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import metaclass_scenarios as study


@cache
def chosen():
    return study.selected()


def scenario(form="super", base="alone", ops=(), use="act", edit="act", **more):
    return study.Scenario(form=form, base=base, ops=tuple(ops), use=use, edit=edit, **more)


# Each expectation follows from the program by hand. (choice, outcome)
BY_HAND = [
    (dict(), "reached"),
    (dict(use="rest"), "avoided"),
    (dict(use="unbound"), "reached"),
    # A replacement before the creation counts, one in the namespace afterwards does not.
    (dict(ops=["swap before"]), "avoided"),
    (dict(ops=["swap before"], edit="swap"), "reached"),
    (dict(ops=["swap late"]), "reached"),
    (dict(ops=["swap late"], edit="swap"), "avoided"),
    (dict(ops=["swap class"]), "avoided"),
    (dict(ops=["wrap before"], edit="wrapper"), "reached"),
    (dict(ops=["wrap before"]), "reached"),
    (dict(ops=["wrap late"], edit="wrapper"), "avoided"),
    # A deleted name falls back to the base, or is missing.
    (dict(base="plain", ops=["drop before"], edit="base"), "reached"),
    (dict(base="plain", ops=["drop before"]), "avoided"),
    (dict(base="plain", ops=["drop late"]), "reached"),
    (dict(ops=["drop before"], use="missing", edit="caught"), "reached"),
    (dict(ops=["drop before"], use="has", edit="flag"), "avoided"),
    (dict(base="plain", ops=["drop before"], use="has", edit="flag"), "reached"),
    (dict(ops=["drop before"]), None),
    # An inherited metaclass also builds the base.
    (dict(base="inherited", ops=["drop before"], use="has", edit="flag"), "avoided"),
    (dict(base="second", ops=["drop before"], edit="plain"), "reached"),
    (dict(base="second", ops=["drop before"], edit="base"), "avoided"),
    # Tables. A plain wrapper loses the mark of its function, functools.wraps keeps it.
    (dict(ops=["marked before"], use="table"), "reached"),
    (dict(ops=["marked before"], use="table", edit="rest"), "avoided"),
    (dict(ops=["every before"], use="table", edit="rest"), "reached"),
    (dict(ops=["every before"], use="first", edit="rest"), "avoided"),
    (dict(ops=["wrap before", "marked before"], use="table"), "avoided"),
    (dict(ops=["wraps before", "marked before"], use="table"), "reached"),
    (dict(ops=["marked before", "wrap before"], use="table", edit="wrapper"), "avoided"),
    (dict(ops=["marked late"], use="table"), None),
    (dict(ops=["wraps before", "wrap before"], edit="keeper"), "reached"),
    (dict(ops=["wraps late", "wrap class"], edit="keeper"), "reached"),
    (dict(ops=["rename before"], use="moved"), "reached"),
    # Every name is there, or `break` skips the else branch.
    (dict(ops=["total before"], use="complete", edit="flag"), "reached"),
    (dict(ops=["drop before", "total before"], use="complete", edit="flag"), "avoided"),
    (dict(ops=["total late"], use="complete", edit="flag"), "avoided"),
    # Registries.
    (dict(base="inherited", ops=["register class"], use="loop", edit="base"), "reached"),
    (dict(base="inherited", ops=["based class"], use="loop", edit="base"), "avoided"),
    (dict(ops=["based class"], use="loop"), "avoided"),
    (dict(ops=["based class"], use="pick"), None),
    (dict(ops=["register class"], use="pick"), "reached"),
    # Which code creates the class.
    (dict(form="cut", ops=["swap before"]), "reached"),
    (dict(form="diamond", ops=["swap before"]), "avoided"),
    (dict(form="skipped", ops=["swap before"]), "reached"),
    (dict(form="derived", edit="root"), "reached"),
    (dict(form="skipped", edit="startup"), "avoided"),
    # Hooks and decorators around the creation.
    (dict(base="hooked"), "avoided"),
    (dict(base="hooked", ops=["wrap class"]), "reached"),
    (dict(base="hooked", ops=["wrap before"]), "avoided"),
    (dict(base="patched", ops=["wrap class"]), "avoided"),
    (dict(ops=["field before"], use="field", edit="named"), "reached"),
    (dict(ops=["field class"], use="field", edit="named"), "avoided"),
    (dict(ops=["field class"], use="field", edit="got"), "reached"),
    # Abstract members are counted once, when ABCMeta creates the class.
    (dict(form="abc", base="abstract"), "reached"),
    (dict(form="abc", base="abstract", ops=["drop before"], use="open"), "avoided"),
    (dict(form="super", base="abstract", use="open", edit="caught"), "avoided"),
    # Creating an instance.
    (dict(edit="setup"), "reached"),
    (dict(call="blocked", use="create", edit="setup"), "avoided"),
    (dict(call="blocked", use="missing", edit="caught"), "reached"),
    (dict(call="blocked"), None),
    (dict(call="cached", use="create", edit="enter"), "reached"),
    (dict(call="pass", use="unbound", edit="enter"), "reached"),
    (dict(call="pass", use="describe", edit="enter"), "avoided"),
    # The metaclass is visible from the class and not from an instance.
    (dict(use="describe", edit="describe"), "reached"),
    (dict(use="hidden", edit="describe"), "avoided"),
    # Edits that run or are read while the class is made.
    (dict(edit="startup"), "reached"),
    (dict(use="nothing", edit="startup"), "refused"),
    (dict(use="nothing", edit="dormant"), "avoided"),
    (dict(ops=["register class"], use="pick", edit="startup"), "unsettled"),
    (dict(edit="limit"), "refused"),
    (dict(use="limit", edit="limit"), "reached"),
    (dict(ops=["double before"], edit="limit"), "reached"),
    (dict(ops=["every before"], use="table", edit="limit"), "refused"),
    (dict(edit="spare"), "refused"),
    # Conditions around the use, and section 4.
    (dict(guard="undecided"), "refused"),
    (dict(guard="undecided", edit="rest"), "avoided"),
    (dict(guard="false"), "avoided"),
    (dict(flaw="twice"), "refused"),
    (dict(flaw="hash", use="rest"), "refused"),
]


@pytest.mark.parametrize(("choice", "outcome"), BY_HAND, ids=str)
def test_the_model_agrees_with_answers_written_by_hand(choice, outcome):
    s = scenario(**choice)
    assert s.edit in study.sites(s)
    record = study.modeled(s)
    assert (record and record.outcome) == outcome


def test_the_selection_is_large_varied_and_without_repetition():
    found = [pair for family in chosen().values() for pair in family]
    assert len(found) > 3000
    assert len({s.key for s, _ in found}) == len(found)
    assert len({study.normalized(s, record) for s, record in found}) == len(found)
    outcomes = Counter(record.outcome for _, record in found)
    assert all(outcomes[name] > 100 for name in study.FORBIDDEN)
    for part, values in dict(form=study.FORMS, base=study.BASES, use=study.USES).items():
        assert {getattr(s, part) for s, _ in found} == set(values)
    assert {op for s, _ in found for op in s.ops} == set(study.operations())
    assert {s.flaw for s, _ in found} == {"", *study.FLAWS}


def test_the_selection_is_the_same_in_another_process():
    code = (
        "import hashlib; from scripts import metaclass_scenarios as m;"
        "print(hashlib.sha256('\\n'.join(s.key for s in m.everything()).encode()).hexdigest())"
    )
    runs = [
        subprocess.run(
            [sys.executable, "-c", code],
            cwd=ROOT,
            env={"PYTHONHASHSEED": seed},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2")
    ]
    assert runs[0] == runs[1] and len(runs[0]) == 65


def test_every_program_parses_and_has_one_edit():
    for s in study.shuffled(study.everything(), "sample")[:600]:
        base, head = study.written(s)
        assert base["test_lib.py"] == head["test_lib.py"]
        old, new = (ast.parse(side["lib.py"]) for side in (base, head))
        old, new = ([ast.dump(n) for n in ast.walk(tree)] for tree in (old, new))
        changed = Counter(new) - Counter(old)
        assert changed
        if s.edit != "spare" and s.how == "constant":  # `place` fails unless there is exactly one
            number = study.Writer.NUMBERS[s.edit]
            first = study.place(base["lib.py"], number)
            assert first[0] == study.place(head["lib.py"], number + 100)[0]
        assert study.named(s.key) == s


def test_the_model_knows_no_analyzer():
    tree = ast.parse((ROOT / "scripts/metaclass_scenarios.py").read_text())
    top = [n for n in tree.body if isinstance(n, ast.Import | ast.ImportFrom)]
    names = [a.name for n in top if isinstance(n, ast.Import) for a in n.names]
    names += [n.module for n in top if isinstance(n, ast.ImportFrom)]
    assert not [name for name in names if name.startswith(("scripts", "codeimpact"))]
    calls = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and hasattr(n.func, "id")}
    assert not calls & {"exec", "eval", "compile", "__import__"}


def test_the_reducer_keeps_the_violation_and_drops_the_rest():
    start = scenario(
        *("both", "inherited", ["add before", "wrap class", "prefix late"]),
        call="pass",
        guard="undecided",
        edit="wrapper",
        how="statement",
    )
    assert study.modeled(start).outcome == "refused"

    def holds(s):
        return "wrap class" in s.ops and study.modeled(s).outcome != "avoided"

    small = study.reduced(start, holds)
    assert small == replace(
        scenario(ops=["wrap class"], edit="wrapper"),
        without=("describe", "dormant", "limit", "rest", "setup", "startup"),
    )
    assert holds(small)
    assert len(study.written(small)[0]["lib.py"]) < len(study.written(start)[0]["lib.py"]) / 1.5


def test_the_reducer_never_leaves_what_the_model_can_replay():
    asked = []
    start = scenario(ops=["drop before", "add class"], use="missing", edit="caught", call="pass")
    small = study.reduced(start, lambda s: asked.append(s) or True)
    assert all(study.modeled(s) and s.edit in study.sites(s) for s in asked)
    assert study.modeled(small) and small.use == "missing"


@pytest.mark.parametrize(
    ("outcome", "answers", "status", "wrong", "accepted"),
    [
        ("avoided", {"reach": None}, "supported", ["reach"], ["reach"]),
        ("avoided", {"reach": "disagrees"}, "unverified", ["reach"], []),
        ("avoided", {"avoid": None}, "supported", [], []),
        ("avoided", {}, "refused", [], []),
        ("reached", {"avoid": None}, "supported", ["avoid"], ["avoid"]),
        ("refused", {"reach": None, "avoid": "no"}, "supported", ["avoid", "reach"], ["reach"]),
    ],
)
def test_a_line_names_forbidden_claims(monkeypatch, outcome, answers, status, wrong, accepted):
    choice = dict(avoided=dict(use="rest"), refused=dict(use="nothing", edit="startup"), reached={})
    monkeypatch.setattr(study, "asked", lambda base, head, checkers: answers)
    monkeypatch.setattr(study, "forged", lambda s: {})
    line = study.judged(scenario(**choice[outcome]))
    assert (line["outcome"], line["status"]) == (outcome, status)
    assert (line["wrong"], line["accepted"]) == (wrong, accepted)


def test_a_false_record_differs_from_a_true_one_only_in_the_edit(monkeypatch):
    seen = []

    def noted(base, head, claim, record):
        seen.append((claim, record))
        return "disagrees"

    monkeypatch.setattr(study, "answered", noted)
    assert study.forged(scenario()) == {"avoid": "disagrees"}
    assert study.forged(scenario(use="rest")) == {"reach": "disagrees"}
    (_, avoid), (_, reach) = seen
    base, head = study.written(scenario(use="rest"))
    true = study.claimed(*study.written(scenario()))
    assert avoid.keys() == study.claimed(base, head)["avoid"].keys()
    assert reach.keys() == true["reach"].keys()
    from scripts.operation_record import digest

    assert reach["base"]["source"] == digest(base) and reach["head"]["source"] == digest(head)
    (arrival,) = reach["head"]["arrivals"]
    line = head["lib.py"].split("\n")[arrival["span"][0] - 1]
    assert (arrival["symbol"], line.strip()) == ("lib.py::Box.act", "return 112")


def test_a_crash_and_a_timeout_are_counted(monkeypatch):
    def broken(base, head, checkers):
        raise KeyError("x")

    def endless(base, head, checkers):
        while True:
            pass

    monkeypatch.setattr(study, "asked", broken)
    lines = [study.judged(scenario())]
    monkeypatch.setattr(study, "asked", endless)
    monkeypatch.setattr(study, "SECONDS", 1)
    lines += [study.judged(scenario())]
    assert study.summary(lines)["status"] == dict(crash=1, timeout=1)
    assert lines[0]["error"] == "KeyError: 'x'"


def test_a_stopped_run_keeps_its_finished_lines(tmp_path):
    out = tmp_path / "lines.jsonl"
    done = dict(key=scenario().key, outcome="reached", status="supported")
    out.write_text(json.dumps(done) + "\n" + json.dumps(dict(done, key="gone")) + '\n{"key": "cut')
    assert study.saved(out, {scenario().key}) == [done]
    assert study.saved(tmp_path / "none", set()) == study.saved(None, set()) == []

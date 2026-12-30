"""The scenario model decides by itself. The programs under test never influence it."""

import ast
import difflib
import json
import subprocess
import sys
import time
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EDIT = ("edit", 0, "replaced")
FAIL, OPEN = ("raise", "error"), ("need", "?a")
SKIPPED = ("with", "generator", (), (EDIT,), (), (FAIL,))


@pytest.fixture(autouse=True)
def modules(monkeypatch):
    """`scripts` is not installed, so the tests take it from the repository root."""
    global model, run
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import scenario_model as model
    from scripts import scenario_run as run


def program(*rows, harm=(), lost=""):
    """The same records for both revisions."""
    rows = tuple(rows)
    return model.Program({"base": rows, "head": rows}, tuple(harm), (), lost)


def scenario(family, **choice):
    return model.Scenario(family, tuple(sorted({"site": "body", **choice}.items())))


@cache
def smoke():
    return tuple(run.smoke_set(run.Counts()))


def few(count=60):
    """Scenarios from all over the grammar, with every outcome among them."""
    return [scenario("flow", before="raise open"), *smoke()[:: max(1, len(smoke()) // count)]]


# Independence


def imports(path):
    found = {}
    tree = ast.parse(path.read_text())
    inner = {n for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) for n in ast.walk(f)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [item.name for item in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [f"{node.module}.{item.name}" for item in node.names]
        else:
            continue
        for name in names:
            found.setdefault(name, []).append(node in inner)
    return found


def test_only_the_run_command_knows_the_programs_under_test():
    of_model = imports(ROOT / "scripts/scenario_model.py")
    assert not [name for name in of_model if name.startswith(("scripts", "codeimpact"))]
    of_run = imports(ROOT / "scripts/scenario_run.py")
    ours = {name for name in of_run if name.startswith("scripts")}
    outside = ours - {"scripts.scenario_model"}
    assert outside and all(all(of_run[name]) for name in outside)  # only inside of a function


def test_importing_both_modules_loads_no_producer_or_checker():
    code = "import sys, scripts.scenario_model, scripts.scenario_run; print(*sorted(sys.modules))"
    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=True
    )
    loaded = {name for name in result.stdout.split() if name.startswith("scripts.")}
    assert loaded == {"scripts.scenario_model", "scripts.scenario_run"}


@dataclass
class Verdict:
    failed: dict


def stub(tier=None, avoided=False, arrivals=(), assumptions=(), check=lambda *_: None, row=0):
    """A producer that says the same about every case, and checkers that accept everything."""
    side = {"arrivals": list(arrivals)}
    record = {"tier": tier, "row": row, "base": side, "head": side, "assumptions": assumptions}
    return run.Tools(
        worlds=lambda base, head: None,
        prove=lambda pair, path, qual: (tier, "") if tier else (None, "nothing"),
        clear=lambda pair, path, qual: Verdict({} if avoided else {"paths": "nothing"}),
        reach=lambda sources, test, proof: record,
        avoid=lambda sources, test, verdict: {
            "tier": "closed",
            "assumptions": [],
            "base": {"source": sources[0], "inert": []},
            "head": {"source": sources[1], "inert": []},
        },
        check_reach=check,
        check_avoid=check,
    )


def test_expected_outcomes_stay_the_same_whatever_the_producer_says():
    chosen = few()
    before = [model.write(s) for s in chosen]
    for tools in (stub(), stub("confirmed"), stub("conditional"), stub(avoided=True)):
        for case in before:
            run.ask(case, tools, 5.0)
    assert [model.write(s) for s in chosen] == before
    assert {case.expected.outcome for case in before} == set(model.OUTCOMES)


def test_an_abstention_is_never_a_violation_and_every_false_claim_is_one():
    def kinds(tools):
        return {found["kind"] for found in run.ask(case, tools, 5.0).violations}

    for case in (model.write(s) for s in few()):
        outcome = case.expected.outcome
        quiet = run.ask(case, stub(), 5.0)
        assert quiet == run.Row("rejected", (), ("reach: nothing", "paths: nothing"))
        wrong = {f"avoidance claimed, expected {outcome}"}
        assert kinds(stub(avoided=True)) == (set() if outcome == "avoided" else wrong)
        found = kinds(stub("confirmed"))
        impossible = outcome in {"avoided", "undecided"}
        assert (f"reach claimed, expected {outcome}" in found) == impossible
        assert ("conditional reach claimed as confirmed" in found) == (outcome == "conditional")


# The decision table, on records written by hand


@pytest.mark.parametrize(
    ("rows", "outcome"),
    [
        ([(EDIT,)], "confirmed"),
        ([(("do",),)], "avoided"),
        ([(("if", "", "?a", (EDIT,), ()),)], "undecided"),
        ([(("if", "", "?a", (EDIT,), (EDIT,)),)], "confirmed"),
        ([(("if", "", "?a", (FAIL,), ()), EDIT)], "conditional"),
        ([(("if", "", "?a", (("return",),), ()), EDIT)], "undecided"),
        ([(("if", "", True, (("return",),), ()), EDIT)], "avoided"),
        ([(("do",),), (EDIT,)], "confirmed"),  # one row is enough
        ([(OPEN, EDIT)], "confirmed"),  # the test passes in base
        ([(("need", False), EDIT)], "avoided"),
        ([(("raise", "skip"), EDIT)], "avoided"),
        ([(("skipif", "?a"), EDIT)], "confirmed"),
        ([(("outside", "x"), EDIT)], "confirmed"),
        ([(("hand", "x", (EDIT,)),)], "undecided"),  # the outside may call it
        ([(("hold", "x", (EDIT,)),)], "avoided"),
        ([(("loader", "x"),)], "undecided"),
        ([(("taint", "x"),)], "undecided"),
        # A caught failure is an ordinary branch.
        ([(("try", "", (OPEN,), (((), None, (("return",),)),), (), ()), EDIT)], "undecided"),
        # A handler for a subclass does not catch, one for a parent does.
        ([(("try", "", (FAIL,), (((), ("child",), (EDIT,)),), (), ()),)], "avoided"),
        ([(("try", "", (FAIL,), (((), ("parent",), (EDIT,)),), (), ()),)], "confirmed"),
        ([(("try", "", (FAIL,), (((), ("other",), ()),), (), (EDIT,)),)], "confirmed"),
        ([(("try", "", (FAIL,), (((EDIT,), ("other",), ()),), (), ()),)], "confirmed"),
        # An outside error may arrive in an avoidance claim, and is ignored in a reach claim.
        ([(("try", "", (("outside", "x"),), (((), ("any",), (EDIT,)),), (), ()),)], "undecided"),
        # The code after the yield of a generator based manager is skipped by an exception.
        ([(("try", "", (SKIPPED,), (((), None, ()),), (), ()),)], "avoided"),
        ([(("with", "suppress", (), (), ("error",), (FAIL,)), EDIT)], "confirmed"),
        ([(("with", "demand", (), (), ("error",), (FAIL,)),)], "avoided"),
        ([(("loop", "", ((EDIT, ("break",)), (EDIT,)), ()),)], "confirmed"),
        ([(("loop", "", ("open", "n", (EDIT,)), ()),)], "undecided"),
        ([(("loop", "", (), (EDIT,)),)], "confirmed"),
        # An outside manager may swallow the exception, a file or a lock never does.
        ([(("with", "outside", (), (), (), (FAIL,)), EDIT)], "conditional"),
        ([(("with", "manager", (), (), (), (FAIL,)), EDIT)], "avoided"),
        # A guarded import may fail on another machine, but a reach claim may assume that it works.
        ([(("if", "", ("there", "x"), (EDIT,), ()),)], "confirmed"),
        ([(("if", "", ("there", "x"), (), (EDIT,)),)], "undecided"),
    ],
)  # fmt: skip
def test_decision_table(rows, outcome):
    assert model.decide(program(*rows)).outcome == outcome


def test_harm_at_startup_and_two_owners_rule_a_proof_out():
    quiet = (("do",),)
    assert model.decide(program(quiet, harm=["a list grows"])).outcome == "undecided"
    assert model.decide(program((EDIT,), harm=["a list grows"])).outcome == "confirmed"
    assert model.decide(program((EDIT,), lost="two owners")).outcome == "undecided"


def test_what_the_outcome_says_besides_the_word():
    late = ("edit", 1, "inserted")
    expected = model.decide(program((("do",),), (("if", "", "?a", (EDIT, late), (late,)),)))
    assert expected.rows == ("undecided", "confirmed") and expected.first == ((), (0, 1))
    assert model.decide(program((("skipif", "?a"), EDIT))).needs == (("skip",),)
    name = ("there", "yaml")
    lucky = model.decide(program((("if", "if", name, (EDIT,), ()),)))
    assert lucky.outcome == "confirmed"
    assert lucky.steps == ((((), "undecided"), ((name,), "confirmed")),)
    either = model.decide(program((("if", "if", name, (EDIT,), (EDIT,)),)))
    assert either.steps == ((((), "confirmed"), ((name,), "confirmed")),)
    absent = model.decide(program((("if", "if", name, (), (EDIT,)),)))
    assert absent.outcome == "undecided"


def test_conditions_about_one_machine_agree_with_each_other():
    newest, newer = ("on", "", "12-"), ("on", "bit_count", "10-")
    windows, fork = ("on", "", "win32"), ("on", "fork", "darwin linux")

    def outcome(*events):
        return model.decide(program(events)).outcome

    leave = ("raise", "error")
    assert outcome(("if", "if", newest, (("if", "if", newer, (), (EDIT,)),), ())) == "avoided"
    assert outcome(("if", "if", newer, (("if", "if", newest, (), (EDIT,)),), ())) == "undecided"
    assert outcome(("if", "if", newest, (("if", "if", newer, (leave,), ()), EDIT), ())) == "avoided"
    assert outcome(("if", "if", windows, (("if", "if", fork, (EDIT,), ()),), ())) == "avoided"
    assert outcome(("skipif", windows), ("if", "if", windows, (EDIT,), ())) == "avoided"
    assert outcome(("skipif", windows), ("if", "if", windows, (), (EDIT,))) == "confirmed"
    # Taking a name for granted decides about older questions too.
    older = ("if", "if", ("on", "", "9-"), (EDIT,), ())
    known = model.decide(program((older, ("if", "if", newer, (), ()))))
    assert known.steps == ((((), "undecided"), ((newer,), "confirmed")),)
    pair = ("if", "if", fork, (("if", "if", ("on", "startfile", "win32"), (EDIT,), ()),), ())
    assert outcome(pair) == "avoided"
    # A claim may name the change that would come first on a machine that does not exist.
    never = ("if", "if", fork, (("if", "if", windows, (EDIT,), ()),), ())
    decided = model.decide(program((never, ("edit", 1, "replaced"))))
    assert (decided.outcome, decided.first) == ("confirmed", ((0, 1),))
    assert model.decide(program((FAIL, EDIT))).beyond == "a row never finishes"
    assert model.decide(program((("raise", "skip"), EDIT))).beyond == "a row never finishes"
    assert model.decide(program((OPEN,))).beyond == ""  # one script finishes, one fails
    wrong = ("if", "", "?a", (("raise", "type"),), ())
    assert model.decide(program((wrong,))).beyond == "an error from known values"


def test_revisions_that_differ_before_the_change_are_an_error_of_the_model():
    different = model.Program({"base": ((EDIT,),), "head": ((("do",),),)}, (), (), "")
    with pytest.raises(ValueError, match="differ before a change"):
        model.decide(different)


def test_equal_records_count_once_and_different_mechanisms_do_not():
    def key(events):
        return model.decide(program(events)).key

    named = (("if", "if", "?a", (EDIT,), ()),)
    assert key(named) == key((("do",), ("if", "if", "?other", (("edit", 4, "replaced"),), ())))
    assert key(named) != key((("if", "ternary", "?a", (EDIT,), ()),))
    assert key(named) != key((("if", "if", "?a", (("edit", 0, "deleted"),), ()),))
    dead = (("return",), ("call", "function", (EDIT,)))
    assert key(dead) == key((("return",), ("call", "method", (("call", "x", (EDIT,)),))))


# Samples from every family that were worked out by hand


SAMPLES = """
access | access: inherited call | confirmed
access | access: factory picks false; site: unused | confirmed
access | access: coroutine idle | avoided
access | access: generator next; site: layer after | avoided
access | access: decorator drops | avoided
access | access: decorator drops; site: decorator | confirmed
access | access: own attribute | avoided
access | access: mixin last | confirmed
access | access: defined first | avoided
access | access: dispatch kind | confirmed
access | access: dispatch other | avoided
access | access: fallback missing | undecided
access | access: fallback none | undecided
access | access: factory early; site: layer | confirmed
flow | before: raise open | conditional
flow | before: return open | undecided
flow | before: loop else broken | avoided
flow | before: finally after return | confirmed
flow | before: after return | avoided
flow | before: same flag in | undecided
flow | before: and false | avoided
value | before: fact late closure no | confirmed
value | before: fact half even yes | confirmed
value | before: fact grouped yes | avoided
exception | binding: missing; policy: type/pass | avoided
exception | binding: missing; policy: type/pass; site: handler | confirmed
exception | error: early; policy: child/pass; site: handler | avoided
exception | error: early; policy: child/pass; site: clause | confirmed
exception | error: early; policy: generator keep; site: leave | avoided
exception | binding: default given; site: default | avoided
exception | binding: default; site: default | confirmed
exception | binding: surplus; site: argument | confirmed
stage | layout: stale module; site: stale | avoided
stage | layout: stale module | confirmed
stage | layout: twin roots | undecided
stage | layout: test shadow | undecided
stage | layout: test package | confirmed
stage | setup: replaced fixture; site: outer setup | avoided
stage | setup: extended fixture; site: outer setup | confirmed
stage | setup: idle fixture; site: setup | avoided
stage | setup: yield fixture; site: teardown | confirmed
stage | marks: xfail idle | avoided
stage | marks: open skip | confirmed
stage | marks: inner skip | undecided
outside | outside: callback exit; site: callback | undecided
outside | outside: callback known; site: callback | confirmed
outside | outside: guarded call; site: fallback | undecided
implicit | use: same lists; method: __eq__; form: body; company: needed | avoided
implicit | use: spread; method: __len__; form: body; company: needed | confirmed
implicit | use: set of; method: __len__; form: body; company: needed | avoided
resolution | shape: diamond; owners: AC; edited: C; super: no; member: method | confirmed
resolution | shape: diamond; owners: AC; edited: A; super: no; member: method | avoided
resolution | shape: chain; owners: A; edited: B; super: no; member: method | confirmed
resolution | shape: chain; owners: A; edited: B; super: no; way: removed; member: method | confirmed
resolution | shape: mixin; owners: M; edited: B; super: no; way: removed; member: method | avoided
exception | binding: positional; error: early; policy: outside manager; site: after | conditional
exception | binding: positional; error: early; policy: outside lock; site: after | avoided
implicit | use: merge; method: keys; form: body; company: needed | confirmed
implicit | use: join number; method: __radd__; form: body; company: needed | confirmed
implicit | use: nothing popped; method: __hash__; form: body; company: needed | avoided
implicit | use: list less; method: __lt__; form: body; company: needed | avoided
implicit | use: callable; method: __call__; form: body; company: needed | avoided
implicit | use: callable; method: __call__; form: added; company: needed | confirmed
implicit | use: callable; method: __call__; form: removed; company: needed | confirmed
implicit | use: iterable class; method: __iter__; form: added; company: needed | confirmed
implicit | use: iterable case; method: __iter__; form: body; company: needed | avoided
implicit | use: path kind; method: __len__; form: added; company: needed | avoided
guard | asked: platform module; guard: same; told: value; moment: module; site: gone | undecided
guard | asked: platform module; guard: suppress; told: flag; moment: module; site: gone | undecided
guard | asked: package; guard: alias; told: value; moment: function; site: gone | undecided
guard | asked: package; guard: other; told: value; moment: module; site: gone | avoided
guard | asked: package; guard: same; told: value; moment: module; site: there | confirmed
guard | asked: release name; guard: narrow; told: flag; moment: module; site: gone | avoided
guard | asked: steady module; guard: same; told: value; moment: module; site: gone | avoided
guard | asked: own missing name; guard: same; told: inline; moment: function; site: gone | confirmed
access | access: class property; before: plain | undecided
access | access: protocol check; before: plain | undecided
access | access: protocol check; before: if false | avoided
value | before: fact timeout passes yes | undecided
value | before: fact shared field no | undecided
guard | asked: new operator; guard: same; told: early value; moment: module; site: gone | undecided
value | before: fact old flag yes | confirmed
value | before: fact old flag no | undecided
value | before: fact stored partial yes | undecided
value | before: fact late field yes | confirmed
value | before: fact equal enum values no | avoided
value | before: fact own enum values yes | avoided
value | before: fact cancelled task yes | avoided
value | before: fact started task yes | confirmed
value | before: fact strict zip yes | confirmed
loop | uses: run; guard: same; then: return; driver: plain; site: after | confirmed
loop | uses: run; guard: same; then: return; driver: mark; site: after | avoided
loop | uses: run; guard: same; then: pass; driver: plain; site: handler | avoided
loop | uses: thread loop; guard: wide; then: pass; driver: case; site: handler | confirmed
loop | uses: loop; guard: same; then: pass; driver: plain; site: handler | undecided
loop | uses: loop; guard: same; then: pass; driver: nested run; site: handler | avoided
loop | uses: loop; guard: same; then: return; driver: plain; site: after | confirmed
loop | uses: loop; guard: other; then: pass; driver: plain; site: handler | avoided
loop | uses: loop after run; guard: same; then: pass; driver: plain; site: handler | confirmed
loop | uses: running loop; guard: same; then: return; driver: awaited; site: else | confirmed
loop | uses: running loop; guard: same; then: return; driver: plain; site: after | avoided
loop | uses: closed loop; guard: other; then: pass; driver: plain; site: inside | avoided
guard | asked: new builtin; guard: suppress; told: flag; moment: function; site: there | confirmed
guard | asked: new builtin; guard: suppress; told: flag; moment: function; site: gone | undecided
guard | asked: new method; guard: other; told: inline; moment: function; site: there | confirmed
guard | asked: new argument; guard: other; told: value; moment: module; site: gone | avoided
scope | reader: class body; level: member | avoided
scope | reader: instance first; level: member | avoided
patch | site: original; tool: with object; moment: undone; lookup: own; patched: user | confirmed
startup | form: constant; read: copied; route: same module | confirmed
startup | form: constant; read: copied unread; route: same module | avoided
startup | form: appended; read: never; route: same module | undecided
startup | form: appended; read: never; route: never imported late | avoided
rows | rows: miss, hit skipped; style: rows; limit: 5; before: over | avoided
rows | rows: miss, hit; style: two owners; limit: 5; before: over | confirmed
"""


@pytest.mark.parametrize("sample", SAMPLES.strip().splitlines())
def test_hand_checked_samples(sample):
    family, choice, outcome = sample.split(" | ")
    values = dict(pair.split(": ") for pair in choice.split("; "))
    assert model.expected(scenario(family, **values)).outcome == outcome


# The text


def test_an_error_that_nothing_takes_needs_no_entry():
    """Where the call fails, the test fails too. A handler for the error makes it a branch."""

    def steps(guard):
        choice = {"uses": "thread loop", "then": "pass", "driver": "plain", "site": "inside"}
        return dict(model.expected(scenario("loop", guard=guard, **choice)).steps[0])

    assert steps("other") == {(): "confirmed"}
    name = ("there", "get_event_loop")
    assert steps("same") == steps("wide") == {(): "undecided", (name,): "confirmed"}


def test_texts_parse_and_differ_only_where_the_model_says():
    for item in few(160):
        case = model.write(item)
        spots = {side: set().union(*case.where[side].values()) for side in model.SIDES}
        changed = 0
        for path in case.base | case.head:
            old, new = (text.get(path, "") for text in (case.base, case.head))
            for text in (old, new):
                ast.parse(text)
                assert all(ord(c) < 128 for c in text) and not text.count(" \n")
            blocks = difflib.SequenceMatcher(None, *(s.splitlines() for s in (old, new)), False)
            for tag, a, b, c, d in blocks.get_opcodes():
                if tag == "equal":
                    continue
                changed += 1
                for side, lines in (("base", range(a, b)), ("head", range(c, d))):
                    text = (old if side == "base" else new).splitlines()
                    for line in lines:
                        assert not text[line].strip() or (path, line + 1) in spots[side], item
        assert changed, item
        tree = ast.parse(case.base[case.path])
        for name in case.qual.split("."):
            tree = next(n for n in tree.body if getattr(n, "name", "") == name)
        assert isinstance(tree, ast.FunctionDef)


def test_another_process_writes_the_same_scenarios():
    code = """
import json, sys
from scripts import scenario_model as model, scenario_run as run
for family, choice in json.loads(sys.argv[1]):
    case = run.rebuild(family, choice)
    where = {side: {str(k): sorted(v) for k, v in w.items()} for side, w in case.where.items()}
    print(run.digest(case.base), run.digest(case.head), case.path, case.qual, where)
    print(case.expected)
"""
    chosen = json.dumps([[s.family, dict(s.choice)] for s in few(40)])
    results = [
        subprocess.run(
            [sys.executable, "-c", code, chosen],
            cwd=ROOT,
            env={"PYTHONHASHSEED": seed, "PATH": ""},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ("1", "2")
    ]
    assert results[0] == results[1] and len(results[0].splitlines()) > 80


# Coverage


def test_the_smoke_set_shows_every_value_of_the_grammar():
    shown = {(s.family, *value) for s in smoke() for value in run.values(s)}
    wide = {(name, value) for family, name, value in shown if family == "wide"}
    assert {(n, v) for n, some in model.WIDE.items() for v in some} <= wide
    for family, name, options in (
        ("implicit", "use", model.USES),
        ("startup", "form", model.STARTUP),
        ("startup", "read", model.READS),
        ("scope", "reader", model.SCOPES),
        ("resolution", "shape", model.SHAPES),
        ("patch", "tool", model.PATCH_TOOLS),
        ("guard", "asked", model.ASKED),
        ("guard", "guard", model.GUARDS),
        ("guard", "told", model.TOLD),
        ("loop", "uses", model.LOOPS),
        ("loop", "driver", model.DRIVERS),
    ):
        assert {value for f, n, value in shown if (f, n) == (family, name)} == {*options}
    assert {b for _, n, b in shown if n == "before"} >= {f"fact {f} yes" for f in model.FACTS}
    assert len({model.expected(s).key for s in smoke()}) == len(smoke()) < 1100


def test_pairwise_rows_put_every_possible_pair_together(monkeypatch):
    small = {name: options[:4] for name, options in model.WIDE.items()}
    small |= {"setup": ("none", "fixture", "setUp"), "owner": ("function", "unittest")}
    small |= {"binding": ("none", "positional", "default"), "error": ("none", "last argument")}
    small |= {"site": ("body", "default", "handler"), "policy": ("none", "same/pass")}
    monkeypatch.setattr(model, "WIDE", small)
    pairs = model.Pairs()
    rows = [dict(s.choice) for s in model.pairwise(pairs)]
    met = {(a, row[a], b, row[b]) for row in rows for a, b in pairs.open}
    assert len(met) + len(pairs.excluded) == pairs.total and not met & {*pairs.excluded}
    assert ("setup", "setUp", "owner", "function") in pairs.excluded
    assert ("setup", "setUp", "owner", "unittest") in met
    assert all(model.feasible(row) for row in rows) and len(rows) < pairs.total / 4


# The campaign


def test_limits_and_crashes_have_their_own_status():
    case = model.write(scenario("access", access="direct"))
    slow = stub()._replace(prove=lambda *_: time.sleep(5))
    assert run.ask(case, slow, 0.05).status == "timed out"

    def swallow(*_):
        try:
            time.sleep(5)
        except Exception:
            return None, "swallowed"

    assert run.ask(case, stub()._replace(prove=swallow), 0.05).status == "timed out"

    def crash(*_):
        raise KeyError("x")

    broken = run.ask(case, stub()._replace(worlds=crash), 5.0)
    assert broken.status == "crashed" and "KeyError" in broken.reasons[0]
    assert run.final(broken, None) == "unverified"


def test_a_checker_decides_the_status_and_never_a_violation():
    case = model.write(scenario("access", access="direct"))
    row = run.ask(case, stub(avoided=True), 5.0)
    assert row.status == "claimed" and len(row.violations) == len(row.records) == 1

    def ending(check, seconds=5.0):
        answers = run.check(case, row, stub(check=check), seconds)
        return run.final(row, answers), answers

    assert ending(lambda *_: None) == ("supported", (("accepted",), ""))
    assert ending(lambda *_: "disagrees: no") == ("unverified", (("disagrees: no",), ""))
    assert ending(lambda *_: time.sleep(5), 0.05) == ("timed out", (("time limit",), ""))
    assert ending(lambda *_: 1 / 0)[0] == "unverified"
    assert run.final(row, None) == "unverified"  # nobody asked yet
    seen = []
    run.check(case, row, stub(check=lambda *given: seen.append(given)), 5.0)
    assert seen == [(case.base, case.head, row.records[0])]


def test_the_avoidance_checker_has_to_refuse_a_false_record():
    def clear(pair, path, qual):
        twin = any("spare_part" in text for text in pair[0].values())
        return Verdict({} if twin else {"paths": "reached"})

    tools = stub()._replace(worlds=lambda base, head: (base, head), clear=clear)
    rows = []
    for scenario in few():
        case, outcome = model.write(scenario), model.expected(scenario).outcome
        row = run.ask(case, tools, 5.0, forging=True)
        assert (row.forged is None) == (outcome == "avoided") and not row.claims
        assert run.ask(case, tools, 5.0).forged is None  # only on request
        if row.forged:
            assert row.forged["base"]["source"] == run.digest(case.base)
            assert row.forged["head"]["source"] == run.digest(case.head)
        answers = run.check(case, row, tools, 5.0)
        assert answers == ((), "accepted" if row.forged else "")
        rows.append((scenario.family, dict(scenario.choice), outcome, "", row, answers))
    report = run.summary(rows)
    false = report["checkers"]["false avoidance records"]
    assert false["answers"] == {"accepted": len(false["accepted"])}
    assert len(false["accepted"]) == sum(outcome != "avoided" for _, _, outcome, *_ in rows)
    assert not report["violations"]  # a weak checker says nothing about the producer


def test_the_named_edit_the_row_and_the_listed_assumption_are_compared():
    case = model.write(scenario("access", access="factory", site="body+layer"))
    assert case.expected.first == ((1,),)  # the outer function runs first
    path, line = min(case.where["base"][1])
    right = {"kind": "operation", "symbol": f"{path}::x", "span": [line, 0, line, 9]}
    wrong = {**right, "span": [line + 40, 0, line + 40, 9]}

    def kinds(tools, item=case):
        return [v["kind"] for v in run.ask(item, tools, 5.0).violations]

    assert kinds(stub("confirmed", arrivals=[right])) == []
    assert kinds(stub("confirmed", arrivals=[right, wrong])) == ["wrong edit named"] * 2
    assert kinds(stub("confirmed", row=1)) == ["reach claimed for the wrong row"]
    marked = model.write(scenario("stage", marks="open skip"))
    assert kinds(stub("confirmed"), marked) == ["an assumption is not listed"]
    listed = [["collection", "an undecided skip condition is false"]]
    assert kinds(stub("confirmed", assumptions=listed), marked) == []
    words = {"guard": "same", "told": "value", "moment": "module", "site": "there"}
    guarded = model.write(scenario("guard", asked="package", **words))
    unsaid = "the listed assumptions do not carry the claim"
    assert kinds(stub("confirmed"), guarded) == [unsaid]
    (((_, name),), _) = guarded.expected.steps[0][-1]
    for named, faults in ((f"{name}.part", []), ("another", [unsaid])):
        listed = [["dependency", named]]
        assert kinds(stub("confirmed", assumptions=listed), guarded) == faults
    # A record may list a name that it does not need, even one that rules the change out.
    first, second = ("on", "NOFLAG", "11-"), ("on", "cbrt", "11-")
    fails = ("if", "if", first, (("if", "if", second, (FAIL,), ()),), ())
    expected = model.decide(program((fails, EDIT)))
    assert expected.steps[0][:2] == (((), "conditional"), ((first,), "undecided"))
    odd, listed = case._replace(expected=expected), [["dependency", "re.NOFLAG"]]
    assert kinds(stub("conditional", assumptions=listed), odd) == []
    too_much = ["conditional reach claimed as confirmed"]
    assert kinds(stub("confirmed", assumptions=listed), odd) == too_much


def test_each_part_loads_only_the_programs_that_it_uses(monkeypatch):
    absent = {"producer": ["reach_check", "avoid_check"]}
    absent["checkers"] = ["operation_bypass", "operation_harness", "operation_record"]
    for part, names in absent.items():
        with monkeypatch.context() as patch:
            for name in names:
                patch.setitem(sys.modules, f"scripts.{name}", None)
            tools = run.load(part, attempts=1)
        unused = tools[5:] if part == "producer" else tools[:5]
        for tool in unused:
            with pytest.raises(RuntimeError, match="does not use"):
                tool()


@pytest.fixture
def small(tmp_path, monkeypatch):
    """A campaign over a few scenarios with stubs, whose shards run in this process."""
    chosen = few(30)
    told = [(s, model.expected(s)) for s in chosen]
    rows = [[found.key, s.family, dict(s.choice), found.outcome] for s, found in told]
    plan = {"families": {"x": {"generated": 30, "unique": 30}}, "pairs": {}, "rows": rows}
    started = []

    def shards(files, part, cases, *_):
        folder = files.claims if part == "producer" else files.answers
        for number in range(-(-cases // 10)):
            if not (folder / f"{number:04}.json").exists():
                started.append((part, number))
                assert run.shard(files, part, number, cases, 5.0) == 0
        return ""

    monkeypatch.setattr(run, "REPORTS", tmp_path)
    monkeypatch.setattr(run, "SHARD_CASES", 10)
    monkeypatch.setattr(run, "load", lambda *_: stub(avoided=True, check=lambda *_: "disagrees: x"))
    monkeypatch.setattr(run, "version", lambda *names, **_: names[0])
    monkeypatch.setattr(run, "full_set", lambda folder: plan)
    monkeypatch.setattr(run, "run_shards", shards)
    return chosen, started, shards


def test_a_stopped_campaign_continues_with_the_missing_shards(small, monkeypatch):
    chosen, started, shards = small
    size, parts = len(chosen), -(-len(chosen) // 10)

    def stops(files, part, *_):
        assert run.shard(files, part, 0, size, 5.0) == 0
        return "stopped here"

    monkeypatch.setattr(run, "run_shards", stops)
    first = run.full("producer", size, 60.0, 5.0, 1)
    assert first["counts"]["not run"] == size - 10 and first["stopped"] == "stopped here"
    monkeypatch.setattr(run, "run_shards", shards)
    second = run.full("producer", size, 60.0, 5.0, 1)
    assert second["counts"]["not run"] == 0
    assert started == [("producer", n) for n in range(1, parts)]
    assert json.loads(json.dumps(second)) == second


def test_the_checkers_run_later_on_the_saved_records(small, monkeypatch):
    chosen, started, _ = small
    size, parts = len(chosen), -(-len(chosen) // 10)
    first = run.full("producer", size, 60.0, 5.0, 1)
    assert first["counts"]["unverified"] == size
    assert first["checkers"]["answers"]["avoidance"] == {"not asked": size}
    false = sum(model.expected(s).outcome != "avoided" for s in chosen)
    assert len(first["violations"]) == false
    # Now the producer is gone. Its records are all that the checkers need.
    monkeypatch.setattr(run, "ask", None)
    second = run.full("checkers", size, 60.0, 5.0, 1)
    assert second["checkers"]["answers"]["avoidance"] == {"refused": size}
    assert second["checkers"]["refusals"][0]["answer"] == "disagrees: x"
    assert {v["checker"] for v in second["violations"]} == {"disagrees: x"}
    assert len(second["violations"]) == false
    assert started == [(part, n) for part in ("producer", "checkers") for n in range(parts)]


def test_nothing_is_saved_when_the_program_under_test_changes(small, monkeypatch, tmp_path):
    turns = iter(["before", "after"])
    monkeypatch.setattr(run, "version", lambda *_, **__: next(turns))
    files = run.Campaign(tmp_path, tmp_path / "claims", tmp_path / "answers")
    assert run.shard(files, "producer", 0, 10, 5.0) == 3
    assert not files.claims.exists()


def test_a_new_model_does_not_reuse_old_records(small, monkeypatch):
    run.full("producer", 10, 60.0, 5.0, 1)
    monkeypatch.setattr(run, "version", lambda *names, **_: "another " + names[0])
    with pytest.raises(run.Changed, match="scenario model changed"):
        run.full("checkers", 10, 60.0, 5.0, 1)


def test_versions_follow_imports_but_not_across_the_two_parts():
    def names(*start):
        return {path.stem for path in run.modules(*start)}

    assert names("scenario_model") == {"scenario_model"}
    ours = {"scenario_model", "scenario_run"}
    producer, checkers = names(*run.PRODUCER), names(*run.CHECKERS)
    assert producer > {*run.PRODUCER} and not producer & {*run.CHECKERS, *ours}
    assert checkers > {*run.CHECKERS} and not checkers & {*run.PRODUCER, *ours}

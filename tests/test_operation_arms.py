"""The adapter: which facts may enter, what a test is told, and what each arm does with it."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from codeimpact.real_evaluate import blob_hash

ROOT = Path(__file__).resolve().parents[1]
EDIT = re.compile(r"<<(.*?)=>(.*?)>>", re.S)
SHOP = """\
=== shop/till.py
def total(items, rate=1):
    if not items: return 0
    return sum(items) * <<rate=>(rate + 1)>>
def bill(items): return total(items)
def greet(name): return "hello " + name
=== shop/desk.py
import os
import scales
from shop.till import total
def strict(items):
    if os.environ.get("SHOP_SHUT"): raise RuntimeError("shut")
    return total(items)
def weigh(name):
    scales.tare()
    return name
def label(name): return name + "!"
def count(limit):
    for step in range(limit): limit = step
    return limit
def pick(name): return globals()[name]
=== tests/test_till.py
from shop.till import bill, greet, total
def test_total(): assert total([2]) >= 2
def test_bill(): assert bill([1]) >= 1
def test_empty(): assert total([]) == 0
def test_greet(): assert greet("ana") == "hello ana"
def test_name(): assert greet("") == "hello "
def test_edit(): assert total([3]) == <<3=>6>>
=== tests/test_desk.py
from shop.desk import count, label, pick, strict, weigh
def test_strict(): assert strict([1]) >= 1
def test_weigh(): assert weigh("tea") == "tea"
def test_label(): assert label("tea") == "tea!"
def test_count(): assert count(LOOPS) > 1
def test_pick(): assert pick("label")("a") == "a!"
"""
TILL, DESK = "tests/test_till.py::test_", "tests/test_desk.py::test_"
AGREE = dict(reach=lambda *given: None, avoid=lambda *given: None)
SIDES = ("base", "head")


@pytest.fixture(scope="module", autouse=True)
def arms():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import operation_arms

        yield operation_arms


def revisions(text):
    from scripts.operation_contract import LIMITS

    text = text.replace("LOOPS", str(LIMITS["loop"] + 1))
    files = [part.split("\n", 1) for part in re.split(r"^=== ", text, flags=re.M)[1:]]
    return [{path: EDIT.sub(rf"\{side}", body) for path, body in files} for side in (1, 2)]


def capture(files, texts=None):
    """One captured revision. `texts` are the files whose text was kept."""
    rows = [
        dict(path=p, type="blob", mode="100644", size=len(t.encode()), sha=blob_hash(t.encode()))
        for p, t in files.items()
    ]
    return dict(texts=files if texts is None else texts, tree=dict(truncated=False, tree=rows))


PLAIN = dict(base=capture({"tide.py": ""}), head=capture({"tide.py": ""}))


def inputs(parent, tests=(), settings=PLAIN, **more):
    """Inputs with `parent` as {id: category}."""
    given = dict(direct=[], protected=[], withdrawn=[]) | more
    known = {*parent, *tests, *given["direct"], *given["protected"], *given["withdrawn"]}
    whole = dict(given, tests=sorted(known), parent=list(parent), evidence=dict(parent))
    return json.loads(json.dumps(dict(whole, settings=settings)))


PARENT = {
    TILL + "edit": "edited",
    DESK + "weigh": "conservative",
    TILL + "greet": "mixed",
    TILL + "empty": "resolved",
    DESK + "label": "conservative",
    DESK + "pick": "resolved",
    TILL + "bill": "conservative",
    DESK + "count": "conservative",
}
OTHERS = [TILL + "total", TILL + "name", DESK + "strict"]


def shop(**more):
    return inputs(PARENT, OTHERS, direct=[TILL + "edit"], **more)


@pytest.fixture(scope="module")
def answer(arms):
    return arms.decide(*revisions(SHOP), shop(protected=[TILL + "greet"]), AGREE)


def without(*gone):
    return [test for test in PARENT if test not in gone]


# What may enter


@pytest.mark.parametrize("name", ["labels", "id", "repository", "population"])
def test_an_unknown_input_is_refused(arms, name):
    given = shop() | {name: {TILL + "bill": "affected"}}
    with pytest.raises(ValueError, match=f"Inputs differ: .*{name}"):
        arms.decide(*revisions(SHOP), given, AGREE)


@pytest.mark.parametrize(
    "change",
    [
        lambda g: g.pop("protected"),
        lambda g: g["parent"].append(g["parent"][0]),
        lambda g: g["parent"].append("tests/test_till.py::test_missing"),
        lambda g: g["withdrawn"].append(TILL + "bill"),
        lambda g: g["evidence"].pop(TILL + "bill"),
        lambda g: g["evidence"].update({TILL + "total": "resolved"}),
        lambda g: g["direct"].append("tests/test_till.py::test_missing"),
        lambda g: g["settings"].pop("base"),
        lambda g: g["settings"].update(base={"tox.ini": "[tox]\n"}),
    ],
)
def test_inputs_that_do_not_fit_together_are_refused(arms, change):
    given = shop()
    change(given)
    with pytest.raises(ValueError):
        arms.decide(*revisions(SHOP), given, AGREE)


@pytest.mark.parametrize("name", ["reach_check", "avoid_check"])
def test_a_missing_checker_is_an_error(arms, monkeypatch, name):
    import scripts

    monkeypatch.delattr(scripts, name, raising=False)
    monkeypatch.setitem(sys.modules, f"scripts.{name}", None)
    with pytest.raises(RuntimeError, match="blind checker is missing"):
        arms.decide(*revisions(SHOP), shop())


# Runner settings


def status(arms, **sides):
    given = json.loads(json.dumps(dict(settings=sides)))
    return arms.configuration(given).status


def test_settings_survive_json_and_keep_the_three_kinds_of_absence_apart(arms):
    listed = capture({"setup.py": "setup()\n", "tide.py": ""}, texts={})
    assert status(arms, base=listed, head=listed) == "missing"  # A file that nobody read.
    assert status(arms, **PLAIN) == "supported"  # A complete tree without any runner file.
    assert status(arms, base=None, head=None) == "missing"  # Nothing was captured.
    old, new = (capture({"tox.ini": f"[pytest]\naddopts = {a}\n"}) for a in ("-q", "--runxfail"))
    assert status(arms, base=old, head=old) == "supported"
    assert status(arms, base=old, head=new) != "supported"


def test_a_text_that_its_tree_does_not_hold_is_an_error(arms):
    broken = capture({"tox.ini": "[tox]\n"}, texts={"tox.ini": "[pytest]\n"})
    with pytest.raises(ValueError, match="Detached configuration text"):
        status(arms, base=broken, head=broken)


def test_captured_joins_the_configuration_and_the_python_files_of_the_root(arms):
    files = {"setup.py": "setup()\n", "shop/till.py": "", "tide.py": ""}
    listing = capture({**files, "tox.ini": "[tox]\n"})["tree"]
    revision = dict(receipt=dict(tree=listing))
    saved = dict(review_data=dict(head={"tox.ini": "[tox]\n"}), revisions=dict(head=revision))
    found = arms.captured(files, saved, "head")
    assert found["texts"] == {"setup.py": "setup()\n", "tide.py": "", "tox.ini": "[tox]\n"}
    assert status(arms, base=found, head=found) == "supported"
    assert arms.captured(files, saved, "base") is None
    assert arms.captured(files, None, "head") is None


# What a test is told


def test_every_test_gets_one_typed_outcome(arms, answer):
    told = {s: (row["outcome"], row.get("tier")) for s, row in answer["outcomes"].items()}
    assert told == {
        TILL + "edit": ("edited", None),
        TILL + "total": ("reached", "confirmed"),
        TILL + "bill": ("reached", "confirmed"),
        DESK + "strict": ("reached", "conditional"),
        TILL + "empty": ("avoided", "closed"),
        DESK + "label": ("avoided", "dependency"),
        DESK + "weigh": ("avoided", "isolated"),
        TILL + "greet": ("protected", "closed"),
        TILL + "name": ("unproved", None),  # Nobody selected it, so nobody asked for avoidance.
        DESK + "pick": ("unproved", None),
        DESK + "count": ("exhausted", None),
    }
    assert {row["outcome"] for row in answer["outcomes"].values()} <= arms.OUTCOMES.keys()
    first = answer["outcomes"][DESK + "pick"]
    assert [first["obligation"], first["reason"]] == first["open"][0] and first["reason"]


def test_every_arm_makes_its_own_change_and_no_other(arms, answer):
    new = [DESK + "strict", TILL + "total"]
    cut = without(TILL + "empty", DESK + "label", DESK + "weigh")
    assert answer["orders"] == {
        "additions": [*PARENT, *new],
        "cuts": cut,
        "combined": [*cut, *new],
        "closed-cuts": without(TILL + "empty"),
        "ranking": [
            TILL + "edit",
            TILL + "bill",
            TILL + "empty",
            DESK + "pick",
            DESK + "weigh",
            TILL + "greet",
            DESK + "label",
            DESK + "count",
        ],
        "uncaptured-cuts": cut,
        "protected-cuts": without(TILL + "empty", DESK + "label", DESK + "weigh", TILL + "greet"),
    }
    assert answer["orders"].keys() == arms.ARMS.keys()


def test_records_and_facts_tell_the_same_story(answer):
    from scripts.operation_contract import OBLIGATIONS

    facts = answer["facts"]
    held = {(r["claim"], r["test"]): r["tier"] for r in answer["records"]}
    assert held == {("reach", s): t for s, t in facts["reach"].items()} | {
        ("avoid", s): t for s, t in facts["avoid"].items()
    }
    assert [r["test"] for r in answer["records"]] == sorted(test for _, test in held)
    assert facts["avoid"][TILL + "greet"] == "closed"  # The proof is complete. The test is kept.
    assert facts["protected"] == [TILL + "greet"]
    assert facts["mechanism"].keys() == facts["reach"].keys()
    assert {name for name, _ in facts["open"].values()} <= OBLIGATIONS.keys() | {"reach"}
    groups = [facts["reach"].keys(), facts["avoid"].keys(), facts["open"].keys()]
    assert sorted(s for group in groups for s in group) == sorted(
        {*PARENT, *OTHERS} - {TILL + "edit"}
    )


@pytest.mark.parametrize("protected", [[], [TILL + "greet"], [TILL + "empty", DESK + "weigh"]])
def test_the_shared_arms_equal_the_policy_module(arms, protected):
    from scripts import policy_study

    given = shop(protected=protected)
    told = arms.decide(*revisions(SHOP), given, AGREE)
    source = dict(
        tests=given["tests"],
        direct=given["direct"],
        order=given["parent"],
        kinds=given["evidence"],
        protected=given["protected"],
        configured=True,
    )
    raw = json.dumps(dict(version=1, cases=dict(change=told["facts"]))).encode()
    fact = policy_study.read_facts(raw, dict(change=source))["change"]
    for name in ("additions", "cuts", "combined", "ranking"):
        assert told["orders"][name] == policy_study.arrange(
            source, fact, policy_study.POLICIES[name]
        )


# What keeps a proof from acting


def test_a_cut_needs_supported_and_equal_settings(arms):
    old, new = (capture({"tox.ini": f"[pytest]\naddopts = {a}\n"}) for a in ("-q", "--runxfail"))
    cuts = without(TILL + "empty", TILL + "greet", DESK + "label", DESK + "weigh")
    for settings, bare in (
        (dict(base=None, head=None), cuts),
        (dict(base=PLAIN["base"], head=None), cuts),
        (dict(base=old, head=new), list(PARENT)),
    ):
        told = arms.decide(*revisions(SHOP), shop(settings=settings), AGREE)
        assert told["outcomes"][TILL + "empty"]["outcome"] == "settings"
        assert told["orders"]["cuts"] == told["orders"]["closed-cuts"] == list(PARENT)
        assert told["orders"]["additions"] == told["orders"]["combined"] != list(PARENT)
        assert told["orders"]["uncaptured-cuts"] == bare  # Only absence is dropped, no conflict.
        assert told["facts"]["avoid"] == {}
        assert told["facts"]["open"][TILL + "empty"][0] == "settings"


def test_a_project_that_may_provide_an_assumed_distribution_keeps_the_test(arms):
    own = capture({"setup.cfg": "[options]\npackages = scales\n"})
    told = arms.decide(*revisions(SHOP), shop(settings=dict(base=own, head=own)), AGREE)
    kept = told["outcomes"][DESK + "label"]
    assert kept["outcome"] == "settings" and "scales" in json.dumps(kept["holds"])


def test_an_earlier_decision_wins_over_every_new_proof(arms):
    given = shop(withdrawn=[TILL + "total"], protected=[TILL + "empty", TILL + "greet"])
    told = arms.decide(*revisions(SHOP), given, AGREE)
    assert told["outcomes"][TILL + "total"]["outcome"] == "withdrawn"
    assert TILL + "total" not in told["orders"]["additions"]
    assert told["facts"]["open"][TILL + "total"][0] == "reach"
    assert {TILL + "empty", TILL + "greet"} <= {*told["orders"]["cuts"]}
    assert {TILL + "empty", TILL + "greet"}.isdisjoint(told["orders"]["protected-cuts"])


@pytest.mark.parametrize("claim", ["reach", "avoid"])
def test_a_refused_proof_changes_nothing(arms, claim):
    seen = []

    def refuse(base, head, record):
        seen.append(record["test"])
        return "disagrees: another result"

    told = arms.decide(*revisions(SHOP), shop(), AGREE | {claim: refuse})
    assert seen and all(told["outcomes"][s]["outcome"] == "rejected" for s in seen)
    assert told["refused"] == [[claim, s, "disagrees: another result"] for s in sorted(seen)]
    assert {r["claim"] for r in told["records"]}.isdisjoint({claim})
    assert told["facts"][claim] == {}
    same = told["orders"]["additions" if claim == "reach" else "cuts"]
    assert same == list(PARENT)


# Defects


def test_a_crash_of_the_checker_is_a_refusal(arms):
    def broken(base, head, record):
        raise KeyError("span")

    told = arms.decide(*revisions(SHOP), shop(), dict(reach=broken, avoid=broken))
    assert told["records"] == []
    assert {text for *_, text in told["refused"]} == {
        "undecided: the checker stopped with KeyError"
    }
    ranking = told["orders"].pop("ranking")  # It sorts by the inherited evidence alone.
    assert sorted(ranking) == sorted(PARENT)
    assert all(order == list(PARENT) for order in told["orders"].values())


def test_an_exhausted_clock_of_a_checker_ends_the_run(arms):
    """The clock depends on the machine, so it must not turn into an answer about a record."""
    from scripts import reach_check

    def slow(base, head, record):
        raise reach_check.Slow("more than 600 seconds")

    with pytest.raises(reach_check.Slow, match="more than 600 seconds"):
        arms.decide(*revisions(SHOP), shop(), dict(reach=slow, avoid=slow))


def test_a_crash_of_either_producer_step_leaves_no_evidence(arms, monkeypatch):
    """A crash can hide a contradiction, so the proof of the other step is not used either."""

    def broken(*given):
        raise TypeError("defect")

    before = arms.decide(*revisions(SHOP), shop(), AGREE)["outcomes"]
    assert before[TILL + "bill"]["outcome"] == "reached"
    monkeypatch.setattr(arms, "clear", broken)
    told = arms.decide(*revisions(SHOP), shop(), AGREE)
    for name in ("bill", "empty"):
        assert told["outcomes"][TILL + name]["outcome"] == "unproved"
        assert told["outcomes"][TILL + name]["reason"] == "internal TypeError"
    assert {row["test"] for row in told["records"]}.isdisjoint(PARENT)
    assert told["orders"]["cuts"] == list(PARENT)
    monkeypatch.setattr(arms, "prove", broken)
    told = arms.decide(*revisions(SHOP), shop(), AGREE)
    assert told["records"] == [] and told["orders"]["combined"] == list(PARENT)


def test_a_crashed_reach_search_leaves_no_test_to_an_avoidance_proof(arms, monkeypatch):
    """Nobody then knows whether a second proof would contradict the first one."""

    def broken(*given):
        raise RecursionError("defect")

    before = arms.decide(*revisions(SHOP), shop(), AGREE)["orders"]["cuts"]
    assert TILL + "empty" not in before
    monkeypatch.setattr(arms, "prove", broken)
    told = arms.decide(*revisions(SHOP), shop(), AGREE)
    assert told["outcomes"][TILL + "empty"]["reason"] == "internal RecursionError"
    assert told["records"] == [] and told["orders"]["cuts"] == list(PARENT)


def test_two_proofs_that_contradict_each_other_are_both_dropped(arms, monkeypatch):
    from scripts.operation_contract import CONFLICT

    clear = arms.clear
    monkeypatch.setattr(arms, "clear", lambda pair, path, name: clear(pair, path, "test_greet"))
    told = arms.decide(*revisions(SHOP), shop(), AGREE)["outcomes"][TILL + "bill"]
    assert told["outcome"] == "unproved" and CONFLICT in told["reason"]


def test_a_snapshot_that_cannot_be_read_is_unavailable_and_not_unproved(arms):
    base, head = revisions(SHOP)
    late = "tests/test_late.py::test_late"
    given = inputs({TILL + "bill": "resolved", late: "resolved"})
    new = {"tests/test_late.py": "def test_late(): assert 1\n"}
    told = arms.decide(base, head | new, given, AGREE)
    assert told["outcomes"][late]["outcome"] == "unavailable"
    assert told["outcomes"][late]["reason"] == "the test file is not in base"
    assert told["outcomes"][TILL + "bill"]["outcome"] == "reached"
    broken = new | {"shop/till.py": "def total(:\n"}
    told = arms.decide(base, head | broken, given, AGREE)
    assert {row["outcome"] for row in told["outcomes"].values()} == {"unavailable"}
    assert told["orders"]["combined"] == given["parent"]


# The same answer every time


def test_parts_of_the_work_join_to_the_whole(arms, answer):
    given = shop(protected=[TILL + "greet"])
    base, head = revisions(SHOP)
    todo = sorted({*given["tests"]} - {*given["direct"]})
    parts = {}
    for i in (2, 0, 1):
        parts |= arms.study(base, head, given, tests=todo[i::3], checks=AGREE)
    assert json.dumps(arms.settle(given, parts)) == json.dumps(answer)
    with pytest.raises(ValueError, match="Claims and tests differ"):
        arms.settle(given, dict(list(parts.items())[1:]))
    with pytest.raises(ValueError, match="edited or unknown"):
        arms.study(base, head, given, tests=given["direct"], checks=AGREE)


CHILD = """
import json, sys
from scripts import operation_arms
from tests import test_operation_arms as t
base, head = t.revisions(t.SHOP)
if sys.argv[1] == "turned":
    base, head = (dict(reversed(files.items())) for files in (base, head))
given = t.shop(protected=[t.TILL + "greet"])
print(json.dumps(operation_arms.decide(base, head, given, t.AGREE)))
"""


def test_the_bytes_do_not_depend_on_hash_seed_file_order_or_process(answer):
    for seed, order in (("11", "plain"), ("73", "turned")):
        env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": os.pathsep.join(("src", "."))}
        run = [sys.executable, "-c", CHILD, order]
        found = subprocess.run(run, cwd=ROOT, env=env, capture_output=True, text=True, check=True)
        assert found.stdout.strip() == json.dumps(answer)

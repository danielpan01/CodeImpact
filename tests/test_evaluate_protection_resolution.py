"""The milestone 99 evaluator on authored changes. No label or project may reach a decision."""

import copy
import inspect
import json
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_protection_resolution import BARRIER, SID, claims, levels, project

OTHER = "test_lib.py::test_other"
DIRECT = "test_lib.py::test_new"


@pytest.fixture
def e(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import evaluate_protection_resolution

    return evaluate_protection_resolution


def nested(given):
    """Saved levels in the form of the older reports, each one inside its successor."""
    case = None
    for name in ("lifecycle", "safe-runner", "atlas", "horizon", "prism", "meridian"):
        level = copy.deepcopy(given.get(name, {}))
        for key in ("decisions", "lifecycle"):
            for row in level.get(key, {}).values():
                row["evidence"] = ["not read"]
        case = level | dict(reference=case, labels={SID: "affected"})
    return case


def world(e, extra=(), **more):
    """One change with a protected test that can leave, one that cannot and an edited one."""
    sides = project(extra=extra)
    said = claims(sides)
    old = dict(action="retain", kind="fields", reason="Unmatched executable change")
    given = levels(sides) | dict(prism=dict(decisions={OTHER: old}))
    given["lifecycle"]["lifecycle"][DIRECT] = dict(
        action="retain", kind="dependencies", reason=BARRIER
    )
    order = [DIRECT, OTHER, SID]
    inputs = dict(tests=[SID, OTHER, DIRECT], direct=[DIRECT], parent=order)
    inputs |= dict(evidence=dict.fromkeys(order, "conservative"), protected=[SID, OTHER])
    inputs |= dict(withdrawn=[], settings={side: sides[side][1] for side in ("base", "head")})
    former = {SID: said["sealed"], OTHER: dict(record=None, open=[["paths", "x"]])}
    change = SimpleNamespace(
        base=sides["base"][0], head=sides["head"][0], inputs=inputs, former=former
    )
    orders = dict(parent=order, combined=order)
    parent = dict(population="history", direct=[DIRECT], kinds=inputs["evidence"], orders=orders)
    parent |= dict(sealed=dict(orders=orders))
    return (
        dict(
            parent=dict(change=parent),
            shipped=dict(change=order),
            changes=dict(change=change),
            saved=dict(change=e.levels(nested(given))),
        )
        | more
    )


def known(affected=(), uncertain=()):
    labels = dict.fromkeys((SID, OTHER, DIRECT), "unaffected")
    labels |= dict.fromkeys(affected, "affected") | dict.fromkeys(uncertain, "uncertain")
    drafts = dict(first=labels)
    return dict(change=dict(family="one", stratum="lifecycle-development", labels=drafts))


def test_only_the_resolved_protection_leaves_and_nothing_else_moves(e):
    case = e.predict(**world(e))["change"]
    assert case["orders"]["resolved"] == [DIRECT, OTHER]
    assert case["orders"]["metaclass"] == [DIRECT, OTHER, SID]
    assert set(case["tests"]) == {SID, OTHER}
    assert case["tests"][SID]["withdrawn"] and case["tests"][SID]["check"] == "confirmed"
    assert case["tests"][SID]["rank"] == 3
    row = case["tests"][OTHER]
    assert not row["withdrawn"] and not row["attempted"] and row["check"] is None
    assert "unmatched change" in row["reason"]


def test_the_checker_has_the_last_word(e, monkeypatch):
    def broken(*_, **_2):
        raise MemoryError

    for answer in (lambda *_, **_2: "undecided: no", lambda *_, **_2: "refused: no", broken):
        monkeypatch.setattr(e.protection_check, "check", answer)
        case = e.predict(**world(e))["change"]
        assert case["orders"]["resolved"] == case["orders"]["metaclass"]
        assert case["tests"][SID]["check"] not in (None, "confirmed")


def test_a_second_test_module_leaves_only_in_the_diagnosis(e):
    case = e.predict(**world(e, extra={"test_more.py": "def test_x():\n    pass\n"}))["change"]
    assert case["orders"]["resolved"] == case["orders"]["metaclass"]
    assert case["orders"]["assumed"] == [DIRECT, OTHER]
    row = case["tests"][SID]
    assert not row["eligible"] and row["assumed"] == "confirmed"
    assert row["check"].startswith("undecided: ") and "test_more.py" in row["check"]
    assert row["reason"].startswith("other test modules: ")


def test_a_crash_of_any_part_keeps_the_test_and_is_counted(e, monkeypatch):
    def broken(*_):
        raise KeyError("x")

    given = world(e)
    for owner, name in ((e.operation_arms, "study"), (e.metaclass, "ask")):
        with monkeypatch.context() as patch:
            patch.setattr(owner, name, broken)
            cases = e.predict(**given)
            assert cases["change"]["orders"]["resolved"] == [DIRECT, OTHER, SID]
            assert e.effort(cases)["crashes"] == 1


def test_an_internal_stop_or_a_drifted_answer_of_the_sealed_method_keeps_the_test(e, monkeypatch):
    study, given = e.operation_arms.study, world(e)
    for change in (
        dict(open=[["reach", "internal KeyError"]]),
        dict(record=None, open=[["paths", "internal KeyError"]]),
        dict(mechanism="other"),
    ):

        def altered(*args, change=change):
            return {sid: claim | change for sid, claim in study(*args).items()}

        with monkeypatch.context() as patch:
            patch.setattr(e.operation_arms, "study", altered)
            case = e.predict(**given)["change"]
            assert case["orders"]["resolved"] == [DIRECT, OTHER, SID], change


def test_decisions_receive_no_label_project_or_case(e):
    seen = []

    def spread(work, jobs):
        for job in jobs:
            seen.append(repr(job))
            yield work(job)

    e.predict(**world(e), spread=spread)
    assert seen and "affected" not in seen[0] and "'change'" not in seen[0]
    for name in ("ask", "predict", "picked", "levels"):
        assert not {"labels", "family", "known"} & set(
            inspect.signature(getattr(e, name)).parameters
        )


def test_the_study_levels_have_to_be_complete(e):
    case = nested(levels(project()))
    given = e.levels(case)
    assert set(given) == set(e.resolution.STUDIES)
    assert set(given["safe-runner"]["decisions"][SID]) == {"action", "kind", "reason"}
    case["reference"]["reference"]["reference"]["reference"]["reference"]["reference"] = dict(x=1)
    with pytest.raises(ValueError, match="study level"):
        e.levels(case)


@pytest.mark.parametrize("label", ["affected", "uncertain"])
def test_harm_is_counted_and_never_prevented_by_a_label(e, label):
    cases = e.predict(**world(e))
    good = e.assemble(copy.deepcopy(cases), known(), {})
    bad = e.assemble(copy.deepcopy(cases), known(**{label: [SID]}), {})
    assert good["predictions"] == bad["predictions"]
    assert not any(good["faults"].values())
    assert bad["faults"]["withdrawn, not unaffected"] == [f"change {SID}"]
    assert bool(bad["faults"]["budgets"]) == (label == "affected")


def test_counts_follow_the_orders(e):
    report = e.assemble(e.predict(**world(e)), known(), {})
    totals = report["populations"]["history"]["totals"]["unchanged"]["all"]
    assert [totals[arm]["fp"] for arm in e.ARMS] == [2, 2, 2, 2, 1, 1]
    assert report["effort"] == dict(
        changes=1, tests=2, attempts=1, eligible=1, checks=1, confirmed=1, refused=0, limits=0,
        crashes=0, withdrawn=1, diagnostic_checks=1, diagnostic_confirmed=1,
    )  # fmt: skip


@pytest.mark.parametrize(
    "answer", ["confirmed", "", False, 1, "undecided: the check stopped with KeyError"]
)
def test_only_none_can_confirm_a_withdrawal(e, monkeypatch, answer):
    monkeypatch.setattr(e.protection_check, "check", lambda *args, **kwargs: answer)
    cases = e.predict(**world(e))
    case = cases["change"]
    assert case["orders"]["resolved"] == case["orders"]["metaclass"]
    assert case["tests"][SID]["check"].startswith("undecided:")
    assert e.effort(cases)["crashes"] == 1


@pytest.mark.parametrize("crash", [True, False])
def test_diagnostic_check_failure_keeps_a_strict_candidate(e, monkeypatch, crash):
    def check(*args, quiet=False):
        if quiet:
            if crash:
                raise RuntimeError
            return "refused: no agreement"
        return None

    monkeypatch.setattr(e.protection_check, "check", check)
    cases = e.predict(**world(e))
    case = cases["change"]
    assert case["orders"]["resolved"] == case["orders"]["metaclass"]
    assert not case["tests"][SID]["withdrawn"]
    assert "diagnostic" in case["tests"][SID]["reason"]
    assert e.effort(cases)["crashes"] == int(crash)


def test_original_measurement_is_preserved(e):
    raw = (e.DATA / "first-receipt.json").read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "9bbedffa21dd79273f07fe47e4d10b8fa4b9160d480f886860c326f994959e1c"
    )
    original = json.loads(raw)
    name = "scripts/evaluate_protection_resolution.py"
    original["program"]["files"][name] = sha256((e.ROOT / name).read_bytes()).hexdigest()
    assert json.loads((e.DATA / "pre-31216-receipt.json").read_bytes()) == original


def test_inherited_slot_repair_preserves_the_measurement(e):
    raw = (e.DATA / "pre-31216-receipt.json").read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "dbffde1c8fe92f13e3e5adc5e16c1ab400528e19d6b31b692bf6e5ff98afbcf0"
    )
    prior = json.loads(raw)
    code = e.program()
    prior["program"]["method"] = code["method"]
    assert json.loads((e.DATA / "receipt.json").read_bytes()) == prior

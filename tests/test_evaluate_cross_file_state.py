"""The milestone 100 evaluator with authored answers. Only the value None may confirm a proof."""

import copy
import inspect
import json
import sys
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from test_protection_resolution import SID, claims, levels, project  # noqa: E402

DIRECT = "test_lib.py::test_new"
GONE = "test_lib.py::test_gone"
PLAIN = "test_lib.py::test_plain"
ADDED = "test_lib.py::test_added"
NEVER = "test_lib.py::test_never"
BEFORE = [DIRECT, GONE, PLAIN, SID]
NOW = [DIRECT, PLAIN, SID, ADDED]
SIDES = ("base", "head")
UNUSABLE = "undecided: the checker gave no usable answer"


class Producer:
    """A session that isolates every proof. A test replaces what it wants to break."""

    seen: list = []

    def __init__(self, base, head, capture):
        self.asked = 0
        assert set(capture) == set(SIDES)

    def study(self, proof):
        self.asked += 1
        self.seen.append(proof["test"])
        effects = {side: {"test_more.py": "none"} for side in SIDES}
        return dict(record=dict(test=proof["test"]), effects=effects, open=[])

    def modules(self):
        return {side: dict(tests=2, collected=2, collection=3) for side in SIDES}

    def counts(self):
        names = ("summaries", "hits", "relevant", "unrelated", "restorations", "faults")
        return dict.fromkeys(names, 1) | dict(steps=self.asked, limits=0)


@pytest.fixture
def e(monkeypatch):
    from scripts import evaluate_cross_file_state as module

    monkeypatch.setattr(Producer, "seen", [])
    monkeypatch.setattr(module.cross_file_state, "Session", Producer)
    monkeypatch.setattr(module.cross_file_check, "check", lambda *_: None)
    return module


def renamed(claim, sid):
    return dict(record=claim["record"] | dict(test=sid), open=[])


def world(e, monkeypatch, extended=(), saved=None):
    """One change with a protected, a withdrawn and an unselected proof, and three other tests."""
    sides = project(extra={"test_more.py": "def test_x():\n    pass\n"})
    said = claims(sides)
    former = {sid: renamed(said["sealed"], sid) for sid in (SID, GONE, NEVER)}
    former |= {sid: dict(record=None, open=[["paths", "x"]]) for sid in (PLAIN, ADDED)}
    fresh = {sid: renamed(said["extended"], sid) for sid in (SID, GONE, NEVER)} | dict(extended)
    asked = lambda job: {sid: copy.deepcopy(fresh[sid]) for sid in job[3]}  # noqa: E731
    monkeypatch.setattr(e.metaclass, "ask", asked)
    inputs = dict(settings={side: sides[side][1] for side in SIDES})
    change = SimpleNamespace(
        base=sides["base"][0], head=sides["head"][0], inputs=inputs, former=former
    )
    proved = dict.fromkeys((SID, GONE), "confirmed")
    orders = dict(parent=BEFORE, combined=NOW)
    case = dict(population="history", direct=[DIRECT], kinds={SID: "conservative"}, orders=orders)
    case |= dict(avoid=proved, sealed=dict(avoid=proved, orders=orders), protected=[SID, PLAIN])
    return dict(
        parent=dict(change=case),
        shipped=dict(change=BEFORE),
        resolved=dict(change=NOW),
        changes=dict(change=change),
        saved=dict(change=e.levels(saved) if saved else levels_of(e, sides)),
    )


def levels_of(e, sides):
    return {name: {} for name in e.resolution.STUDIES} | levels(sides)


def decide(e, monkeypatch, **more):
    cases, counts = e.predict(**world(e, monkeypatch, **more))
    return cases["change"], e.effort(cases, counts)


def known(**labels):
    first = dict.fromkeys((*BEFORE, ADDED, NEVER), "unaffected") | labels.pop("first", {})
    frame = dict(family="one", stratum="lifecycle-development", labels=dict(first=first))
    return dict(change=frame)


def test_an_isolated_proof_resolves_a_protection_and_keeps_an_older_withdrawal(e, monkeypatch):
    case, amounts = decide(e, monkeypatch)
    assert case["orders"]["audited"] == case["orders"]["metaclass"] == NOW
    assert case["orders"]["isolated"] == [DIRECT, PLAIN, ADDED]
    assert set(case["tests"]) == {SID, GONE, NEVER}
    row = case["tests"][SID]
    assert (row["role"], row["rank"], row["place"]) == ("protected", 3, 4)
    assert row["withdrawn"] and row["trust"] == "confirmed" and not row["late"]
    assert "other test modules" in [
        name for name, state, _ in row["obligations"] if state != "settled"
    ]
    row = case["tests"][GONE]
    assert (row["role"], row["rank"], row["place"]) == ("withdrawn", None, 2)
    assert row["isolated"] and not row["restored"] and row["trust"] is None
    row = case["tests"][NEVER]
    assert (row["role"], row["rank"], row["place"]) == ("unselected", None, None)
    assert amounts["withdrawn"] == 1 and amounts["restored"] == amounts["crashes"] == 0


ANSWERS = [
    ("", UNUSABLE),
    (True, UNUSABLE),
    (False, UNUSABLE),
    (0, UNUSABLE),
    ([], UNUSABLE),
    ("confirmed", UNUSABLE),
    ("fine", UNUSABLE),
    ("refused: no", "refused: no"),
    ("undecided: no", "undecided: no"),
]


@pytest.mark.parametrize("answer,word", ANSWERS)
def test_only_none_confirms(e, monkeypatch, answer, word):
    monkeypatch.setattr(e.cross_file_check, "check", lambda *_: answer)
    case, amounts = decide(e, monkeypatch)
    assert case["orders"]["audited"] == case["orders"]["isolated"] == [*BEFORE, ADDED]
    for row in case["tests"].values():
        assert {found["check"] for found in row["answers"].values()} == {word}
        assert not row["isolated"] and word in row["reason"] and row["trust"] is None
    assert amounts["confirmed"] == amounts["crashes"] == 0


@pytest.mark.parametrize("answer", ["", True, 0, [], "confirmed", "refused: no"])
def test_only_none_confirms_the_older_obligations(e, monkeypatch, answer):
    monkeypatch.setattr(e.protection_check, "check", lambda *_, **_2: answer)
    case, _ = decide(e, monkeypatch)
    row = case["tests"][SID]
    assert case["orders"]["isolated"] == case["orders"]["audited"] == NOW
    assert row["isolated"] and not row["withdrawn"] and row["trust"] != "confirmed"
    assert row["reason"].startswith("the checker of milestone 99 does not agree: ")


def broken(*_, **_2):
    raise MemoryError


@pytest.mark.parametrize("part", ["Session", "study", "modules", "counts", "check"])
def test_a_crash_restores_keeps_and_is_counted(e, monkeypatch, part):
    owner = {"Session": e.cross_file_state, "check": e.cross_file_check}.get(part, Producer)
    monkeypatch.setattr(owner, part, broken)
    case, amounts = decide(e, monkeypatch)
    assert case["orders"]["isolated"] == [*BEFORE, ADDED]
    assert amounts["crashes"] == 3 and amounts["withdrawn"] == 0 and amounts["restored"] == 1
    assert "MemoryError" in case["tests"][SID]["reason"]


def test_a_crash_of_an_older_part_is_counted_too(e, monkeypatch):
    with monkeypatch.context() as patch:
        given = world(e, monkeypatch)
        patch.setattr(e.metaclass, "ask", broken)
        cases, counts = e.predict(**given)
        assert cases["change"]["orders"]["isolated"] == [*BEFORE, ADDED]
        assert e.effort(cases, counts)["crashes"] == 3
    for owner, name in ((e.resolution.Screen, "decide"), (e.protection_check, "check")):
        with monkeypatch.context() as patch:
            patch.setattr(owner, name, broken)
            case, amounts = decide(e, monkeypatch)
            assert case["orders"]["isolated"] == NOW and amounts["crashes"] == 1


@pytest.mark.parametrize(
    "found",
    [
        None,
        dict(record=None),
        dict(record="yes", effects={}, open=[]),
        dict(record=["x"], effects={}, open=[]),
        dict(record=True, effects={}, open=[]),
        dict(record=dict(x={1}), effects={}, open=[]),
        dict(record=dict(x=1), effects=dict(base={"a.py": "good"}), open=[]),
        dict(record=dict(x=1), effects=dict(other={}), open=[]),
    ],
)
def test_an_answer_of_another_form_is_a_defect(e, monkeypatch, found):
    monkeypatch.setattr(Producer, "study", lambda *_: found)
    case, amounts = decide(e, monkeypatch)
    assert case["orders"]["isolated"] == [*BEFORE, ADDED]
    assert amounts["checks"] == 0 and amounts["crashes"] == 3


def test_an_open_obligation_keeps_the_test_even_beside_a_record(e, monkeypatch):
    still = [["head", "test_more.py", "changed", "it sets lib.FLAG"]]
    found = dict(record=dict(x=1), effects=dict(head={"test_more.py": "changed"}), open=still)
    monkeypatch.setattr(Producer, "study", lambda *_: found)
    case, amounts = decide(e, monkeypatch)
    assert case["orders"]["isolated"] == [*BEFORE, ADDED]
    assert amounts["records"] == amounts["crashes"] == 0 and amounts["effects"]["changed"] == 3
    assert case["tests"][SID]["reason"] == "changed in head test_more.py: it sets lib.FLAG"


def test_a_protected_test_with_another_open_obligation_is_never_asked(e, monkeypatch):
    given = world(e, monkeypatch)
    row = dict(action="retain", kind="fields", reason="Unmatched executable change")
    given["saved"]["change"]["prism"] = dict(decisions={SID: row})
    monkeypatch.setattr(e.protection_check, "check", lambda *_, **_2: pytest.fail("was asked"))
    case = e.predict(**given)[0]["change"]
    row = case["tests"][SID]
    assert row["isolated"] and row["late"] == ["protection reasons"] and row["trust"] is None
    assert not row["withdrawn"] and case["orders"]["isolated"] == NOW
    assert row["reason"].startswith("protection reasons: ")


@pytest.mark.parametrize(
    "claim",
    [
        dict(record=None, open=[["paths", "limit"]]),
        dict(record=dict(claim="reach", tier="confirmed", assumptions=[]), open=[]),
        "refused",
    ],
)
def test_the_extended_method_has_to_prove_it_too(e, monkeypatch, claim):
    if claim == "refused":
        claim = renamed(claims(project())["extended"], GONE) | dict(refused="refused: no")
    case, amounts = decide(e, monkeypatch, extended={GONE: claim})
    row = case["tests"][GONE]
    assert row["answers"]["sealed"]["isolated"] and not row["isolated"] and row["restored"]
    assert row["answers"]["extended"]["proof"] == "" and amounts["crashes"] == 0
    assert row["reason"].startswith("the extended method gives no proof: ")
    assert case["orders"]["audited"] == [DIRECT, GONE, PLAIN, SID, ADDED]


def test_two_different_proofs_are_both_asked(e, monkeypatch):
    other = renamed(claims(project())["extended"], GONE)
    other["record"]["tier"] = "another"
    monkeypatch.setattr(
        e.cross_file_check,
        "check",
        lambda *given: "refused: no" if given[3]["tier"] == "another" else None,
    )
    case, amounts = decide(e, monkeypatch, extended={GONE: other})
    row = case["tests"][GONE]
    assert row["answers"]["sealed"]["isolated"] and not row["answers"]["extended"]["isolated"]
    assert row["restored"] and amounts["disagreements"] == 1
    assert amounts["proofs"] == len(Producer.seen) == amounts["records"]


PLACES = [
    ("acd", "abcd", "b", "abcd"),
    ("bcd", "abcd", "a", "abcd"),
    ("abc", "abcd", "d", "abcd"),
    ("ad", "abcd", "bc", "abcd"),
    ("ad", "abcd", "c", "acd"),
    ("ax", "abc", "bc", "abcx"),
    ("xa", "ba", "b", "bxa"),
    ("", "abc", "ca", "ac"),
    ("ab", "ab", "", "ab"),
]


@pytest.mark.parametrize("order,parent,tests,expected", PLACES)
def test_a_restored_test_follows_the_nearest_one_before_it(e, order, parent, tests, expected):
    given = list(order)
    assert e.returned(given, list(parent), set(tests)) == list(expected)
    assert given == list(order)


@pytest.mark.parametrize("order,parent,tests", [("ab", "ab", "a"), ("ab", "ab", "x")])
def test_a_selected_or_unknown_test_cannot_return(e, order, parent, tests):
    with pytest.raises(ValueError, match="A test returns"):
        e.returned(list(order), list(parent), set(tests))


@pytest.mark.parametrize(
    "rows",
    [
        {},
        {GONE: dict(role="unselected", restored=False, withdrawn=False)},
        {
            GONE: dict(role="withdrawn", restored=True, withdrawn=False),
            DIRECT: dict(role="protected", restored=False, withdrawn=True),
        },
        {
            GONE: dict(role="withdrawn", restored=True, withdrawn=False),
            NEVER: dict(role="unselected", restored=False, withdrawn=True),
        },
        {
            GONE: dict(role="withdrawn", restored=False, withdrawn=False),
            NEVER: dict(role="unselected", restored=True, withdrawn=False),
        },
    ],
)
def test_the_orders_refuse_any_other_move(e, monkeypatch, rows):
    case = world(e, monkeypatch)["parent"]["change"]
    with pytest.raises(ValueError):
        e.arrange(case, rows)


def test_an_order_with_a_repeated_test_is_refused(e, monkeypatch):
    case = world(e, monkeypatch)["parent"]["change"]
    case["orders"] = dict(parent=BEFORE, combined=[*NOW, SID])
    rows = {GONE: dict(role="withdrawn", restored=False, withdrawn=False)}
    with pytest.raises(ValueError, match="twice"):
        e.arrange(case, rows)


def test_an_older_proof_without_an_answer_stops_the_run(e, monkeypatch):
    given = world(e, monkeypatch)
    given["parent"]["change"]["avoid"] = {PLAIN: "confirmed"}
    with pytest.raises(ValueError, match="nobody asked"):
        e.predict(**given)
    with pytest.raises(ValueError):
        e.predict(**world(e, monkeypatch) | dict(changes={}))


def test_decisions_receive_no_label_project_or_case(e, monkeypatch):
    seen = []

    def spread(work, jobs):
        for job in jobs:
            seen.append(repr(job))
            yield work(job)

    e.predict(**world(e, monkeypatch), spread=spread)
    assert len(seen) == 1 and "affected" not in seen[0] and "'change'" not in seen[0]
    for name in ("ask", "predict", "known", "roles", "resolve", "isolate", "arrange", "sentence"):
        given = set(inspect.signature(getattr(e, name)).parameters)
        assert not {"labels", "family", "known", "frames", "cid"} & given, name


def test_neither_part_can_change_what_the_other_one_reads(e, monkeypatch):
    def study(self, proof):
        name = proof["test"]
        proof.clear()
        return dict(record=dict(test=name, rows=(1, 2)), effects={}, open=[])

    def check(base, head, capture, proof, record):
        assert proof["claim"] == "avoid" and record["rows"] == [1, 2]
        proof.clear()
        record.clear()

    monkeypatch.setattr(Producer, "study", study)
    monkeypatch.setattr(e.cross_file_check, "check", check)
    case, amounts = decide(e, monkeypatch)
    assert amounts["crashes"] == 0 and case["orders"]["isolated"] == [DIRECT, PLAIN, ADDED]
    assert case["tests"][SID]["answers"]["sealed"]["record"] == dict(test=SID, rows=[1, 2])


@pytest.mark.parametrize("sid", [SID, GONE])
@pytest.mark.parametrize("label", ["affected", "uncertain"])
def test_harm_is_counted_and_never_prevented_by_a_label(e, monkeypatch, sid, label):
    cases, counts = e.predict(**world(e, monkeypatch))
    good = e.assemble(copy.deepcopy(cases), counts, known(), {})
    bad = e.assemble(copy.deepcopy(cases), counts, known(first={sid: label}), {})
    assert good["predictions"] == bad["predictions"]
    assert not any(good["faults"].values())
    assert bad["faults"]["withdrawn, not unaffected"] == [f"change {sid}"]
    # A test that milestone 98 withdrew is no new loss.
    assert bool(bad["faults"]["budgets"]) == (sid == SID and label == "affected")


def test_both_drafts_of_the_labels_count(e, monkeypatch):
    given = world(e, monkeypatch)
    given["parent"]["change"]["population"] = "vantage"
    cases, counts = e.predict(**given)
    frames = known()
    first = frames["change"]["labels"]["first"]
    frames["change"]["labels"]["second"] = first | {SID: "affected"}
    report = e.assemble(cases, counts, frames, {})
    assert report["faults"]["withdrawn, not unaffected"] == [f"change {SID}"]
    assert "vantage, second draft unchanged all change" in report["faults"]["budgets"]
    assert not [name for name in report["faults"]["budgets"] if "second" not in name]
    assert set(e.receipt(report, {})["totals"]) == {"vantage", "vantage, second draft"}


def test_a_withdrawal_without_its_evidence_is_a_fault(e, monkeypatch):
    cases, counts = e.predict(**world(e, monkeypatch))
    for sid, change in (
        (SID, dict(trust=None)),
        (SID, dict(obligations=[["settings", "open", "x"]])),
        (SID, dict(crash="internal KeyError")),
        (GONE, dict(role="selected", withdrawn=True)),
    ):
        report = copy.deepcopy(cases)
        report["change"]["tests"][sid] |= change
        found = e.assemble(report, counts, known(), {})["faults"]
        assert found["unsupported"] == [f"change {sid}"], change
    for name in e.CLAIMS:
        report = copy.deepcopy(cases)
        report["change"]["tests"][GONE]["answers"][name] |= dict(check="undecided: no")
        found = e.assemble(report, counts, known(), {})["faults"]
        assert found["unsupported"] == [f"change {GONE}"]


def test_counts_follow_the_orders(e, monkeypatch):
    cases, counts = e.predict(**world(e, monkeypatch))
    report = e.assemble(cases, counts, known(), {})
    totals = report["populations"]["history"]["totals"]["unchanged"]["all"]
    assert [totals[arm]["fp"] for arm in e.ARMS] == [3, 3, 3, 3, 3, 2]
    assert report["multi"]["change"]["isolated"]["fp"] == 2
    assert report["cases"]["change"]["discovered"] == sorted({*BEFORE, ADDED, NEVER})
    amounts = report["effort"]
    assert amounts["roles"] == dict(withdrawn=1, protected=1, selected=0, unselected=1)
    assert amounts["changes"] == amounts["multi"] == amounts["withdrawn"] == 1
    assert amounts["proofs"] == amounts["steps"] == amounts["confirmed"] == len(Producer.seen)
    assert amounts["neighbors"] == amounts["effects"]["none"] == 2 * amounts["proofs"]
    code = dict(files={}, method="")
    kept = e.receipt(report, code)
    assert kept["withdrawn"] == {"change": [SID]} and kept["restored"] == {}
    assert kept["program"] == code and kept["effort"] == amounts


def test_inherited_slot_repair_preserves_the_measurement(e):
    raw = (e.DATA / "pre-31216-receipt.json").read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "20fb21ef69bdb3aa161b9c4e63f5275c819f60b8da1a08e0c614ac76ac06248f"
    )
    prior = json.loads(raw)
    code = e.program()
    prior["program"]["method"] = code["method"]
    assert json.loads((e.DATA / "receipt.json").read_bytes()) == prior

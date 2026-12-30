"""Small authored changes, a stub checker and forged reports. No analyzed project is involved."""

import ast
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from copy import deepcopy
from multiprocessing import get_context
from pathlib import Path
from types import SimpleNamespace

import pytest

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash

ROOT = Path(__file__).resolve().parents[1]
CHECK = "tests/test_prices.py::"
WAIT = "test_clock.py::"
RATE, LABEL, TOTAL = (CHECK + name for name in ("test_rate", "test_label", "test_total"))
NOT_ASKED = "A direct edit is not a candidate"
OVERRUN = "undecided: the checker stopped with Slow"
PRICES = """def total(items, rate=0):
    amount = sum(items)
    return amount + rate


def label(name):
    return name.title()
"""
TESTS = """from shop.prices import label, total


def test_label():
    assert label("tea") == "Tea"


def test_new():
    assert total([1]) == 1


def test_old_total():
    assert total([7]) == 7


def test_rate():
    assert total([2], 1) == 3


def test_sum():
    assert total([4]) == 4


def test_total():
    assert total([2, 3]) == 5
"""
CLOCK = "def late(minutes):\n    return minutes > 5\n\n\ndef face():\n    return 12\n"
WAITS = """from clock import face, late


def test_face():
    assert face() == 12


def test_late():
    assert late(9)
"""


# Stub checkers. A worker process imports them from this file by name.


def accept(base, head, record):
    return None


def refuse(base, head, record):
    return "disagrees: the second operand is never evaluated"


def crash(base, head, record):
    raise KeyError("lost frame")


def meddle(base, head, record):
    record["tier"] = "conditional"


AGREE = dict(reach=accept)


@pytest.fixture(scope="module", autouse=True)
def local_scripts():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        yield


@pytest.fixture
def e():
    from scripts import evaluate_operation_reach

    return evaluate_operation_reach


@pytest.fixture
def r():
    from scripts import recount_operation_reach

    return recount_operation_reach


# One authored history


def captured(cid, base, change, labels, direct=()):
    """A source item in the form that the older studies yield."""
    pair = AnalysisRequest(base=dict(files=base), head=dict(files=base | change))
    notes = {s: dict(label=v, direct_edit=s in direct) for s, v in labels.items()}
    return (cid, "fresh", pair, notes, {}), dict(population="general", labels=notes), {}


def saved(entry, order, repository, population, vetoed=()):
    """The nested record that the Meridian report would hold for this item."""
    from scripts import horizon_engine, prism_engine

    _, _, pair, notes, _ = entry[0]
    labels = {s: note["label"] or "unclassified" for s, note in notes.items()}
    kinds = {s: "direct" if notes[s]["direct_edit"] else "conservative" for s in order}

    def level(names, options=(), **more):
        arms = dict(orders={a: [] for a in options}, categories={a: {} for a in options})
        return dict.fromkeys(names.split(), {}) | arms | more

    safe = level("edges decisions lifecycle witnesses", changes=[], prior_exclusions=[])
    safe |= dict(orders=dict(combined=order), categories=dict(combined=kinds))
    atlas = level("decisions invalid identities", reference=safe)
    names = "decisions audits coverage assistance diagnostics identities"
    horizon = level(names, horizon_engine.OPTIONS, labels=labels, reference=atlas)
    names = "decisions graphs safety unsupported limit vetoes identities"
    prism = level(names, prism_engine.OPTIONS, labels=labels, reference=horizon)
    return dict(
        orders=dict(combined=order),
        categories=dict(combined=kinds),
        decisions={},
        safety={},
        vetoes=dict.fromkeys(vetoed, {}),
        labels=labels,
        direct=sorted(s for s, note in notes.items() if note["direct_edit"]),
        inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
        repository=repository,
        population=population,
        reference=prism,
    )


def total(frozen, orders):
    """What the parent study saved for its final arm."""
    from scripts.saferunner_metrics import score
    from scripts.semantic_metrics import aggregate
    from scripts.transfer_scores import LIMITS, POOLS

    groups = dict(history=sorted(orders), previous_panel=frozen["fresh"])
    for cid in sorted(orders):
        groups.setdefault("project/" + frozen["cases"][cid]["repository"], []).append(cid)

    def row(cid, pool, cut):
        case, (order, kinds) = frozen["cases"][cid], orders[cid]
        data = dict(labels=case["labels"], direct=case["direct"])
        data |= dict(orders=dict(after=order), categories=dict(after=kinds))
        return score(data, "after", pool, cut)

    return {
        name: {
            pool: {cut: dict(after=aggregate([row(c, pool, cut) for c in ids])) for cut in LIMITS}
            for pool in POOLS
        }
        for name, ids in groups.items()
    }


def history(relabel=lambda label: label):
    """Three changes: a panel project, an authored example and a layout with two owners."""
    shop = {"shop/__init__.py": "", "shop/prices.py": PRICES, "tests/test_prices.py": TESTS}
    minus = {"shop/prices.py": PRICES.replace("amount + rate", "amount - rate")}
    labels = dict(test_label="unaffected", test_old_total="unaffected", test_rate="affected")
    labels |= dict(test_sum="affected", test_total="affected", test_new="affected")
    labels = {CHECK + s: relabel(v) for s, v in labels.items()}
    cart = captured("cart", shop, minus, labels, [CHECK + "test_new", CHECK + "test_sum"])
    clock = {"clock.py": CLOCK, "test_clock.py": WAITS}
    labels = {WAIT + "test_face": relabel("affected"), WAIT + "test_late": relabel("uncertain")}
    hour = captured("hour", clock, {"clock.py": CLOCK.replace("> 5", ">= 5")}, labels)
    twice = {"twin.py": "x = 1\n", "twin/__init__.py": "x = 1\n"}
    twin = captured("twin", twice, {"twin.py": "x = 2\n"}, {"twin.py::test_x": relabel("affected")})
    frozen = dict(
        cases=dict(
            cart=saved(
                cart,
                [CHECK + "test_sum"],
                "one/cart",
                "meridian-general",
                [CHECK + "test_old_total"],
            ),
            hour=saved(hour, [], "historical examples", "authored"),
        ),
        unavailable=dict(twin=dict(labels={"twin.py::test_x": relabel("affected")})),
        fresh=["cart"],
    )
    versions = ("constructor-flow-v1", "logging-delivery-v1", "fixture-runner-v1")
    orders = {cid: list(case["orders"]["combined"]) for cid, case in frozen["cases"].items()}
    kinds = {cid: dict(case["categories"]["combined"]) for cid, case in frozen["cases"].items()}
    steps = {}
    for version in versions:
        found = {CHECK + "test_total": {}} if version == versions[1] else {}
        rows = {
            cid: dict(
                retained=list(orders[cid]), withdrawn=[], claims=found if cid == "cart" else {}
            )
            for cid in orders
        }
        steps[version] = dict(version=version, cases=rows, unavailable=["twin"])
        orders["cart"] = orders["cart"] + sorted(found)
        kinds["cart"] |= dict.fromkeys(found, version)
    last = {cid: (orders[cid], kinds[cid]) for cid in orders}
    steps[versions[-1]]["totals"] = total(frozen, last)
    return SimpleNamespace(items=[cart, hour, twin], frozen=frozen, steps=steps)


@pytest.fixture
def install(e, monkeypatch):
    """Put an authored history in place of the authenticated one."""

    def use(past):
        monkeypatch.setattr(e, "STREAMS", (lambda: iter(deepcopy(past.items)),))
        monkeypatch.setattr(e.evaluate_meridian, "load", lambda: past.frozen)
        monkeypatch.setattr(e, "baseline", lambda: (past.steps, "a" * 64))
        return past

    return use


@pytest.fixture
def past(install):
    return install(history())


# The arm


def test_only_agreed_claims_follow_the_parent_order(e, past):
    report = e.replay(AGREE)
    cart, hour = report["cases"]["cart"], report["cases"]["hour"]
    assert cart["retained"] == [CHECK + "test_sum", CHECK + "test_total"]
    assert cart["added"] == [CHECK + "test_rate"] and cart["withdrawn"] == []
    assert list(cart["claims"]) == [CHECK + "test_rate", CHECK + "test_total"]
    assert cart["claims"].keys() == cart["mechanism"].keys() == cart["digests"].keys()
    assert cart["proposed"] == cart["mechanism"]
    assert {c["test"]: c["tier"] for c in cart["claims"].values()} == dict.fromkeys(
        cart["claims"], "confirmed"
    )
    assert cart["outcomes"] == {CHECK + "test_label": dict(state="unsupported", reason="finished")}
    assert cart["ineligible"] == [CHECK + "test_old_total"]
    assert hour["added"] == [WAIT + "test_late"]
    assert report["unavailable"] == ["twin"]
    assert report["changes"] == dict(
        recovered=dict(cart=[CHECK + "test_rate"]),
        unwanted=dict(hour={WAIT + "test_late": "uncertain"}),
        missed=dict(
            cart={CHECK + "test_new": dict(state="edited", reason=NOT_ASKED)},
            hour={WAIT + "test_face": dict(state="unsupported", reason="finished")},
        ),
        disputed={},
    )
    ends = dict.fromkeys((*e.TIERS, *e.STATES), 0)
    assert report["asked"]["history"] == dict(
        eligible=ends | dict(confirmed=2, unsupported=2), selected=ends | dict(confirmed=1)
    )
    rows = report["totals"]["previous_panel"]["unchanged"]["all"]
    assert [rows[arm]["tp"] for arm in ("before", "after")] == [1, 2]
    assert report["totals"]["authored"]["unchanged"]["all"]["after"]["uncertain_selected"] == 1


@pytest.mark.parametrize("word", ["malformed", "disagrees", "undecided"])
def test_rejected_claim_changes_nothing(e, past, word):
    answer = word + ": the second operand is never evaluated"
    report = e.replay(dict(reach=lambda base, head, record: answer))
    cart = report["cases"]["cart"]
    assert cart["added"] == [] and cart["claims"] == cart["mechanism"] == {}
    assert cart["outcomes"][CHECK + "test_rate"] == dict(state="rejected", reason=answer)
    assert cart["rejected"].keys() == {CHECK + "test_rate", CHECK + "test_total"}
    assert cart["proposed"] == dict.fromkeys(cart["rejected"], "entry")
    assert report["totals"]["history"]["whole_head"]["all"]["after"]["selected"] == 2


def record(tier, base, head):
    """The part of a record that says how both revisions arrive."""
    sides = dict(base=base, head=head)
    return dict(tier=tier) | {s: dict(arrivals=[dict(kind=k) for k in v]) for s, v in sides.items()}


def test_forms_count_proposals_answers_and_places(e):
    cart = dict(
        claims=dict(
            a=record("confirmed", ["gap"], ["operation"]),
            b=record("conditional", ["operation"], ["operation", "operation"]),
        ),
        rejected=dict(c=record("confirmed", ["absent"], ["binding"])),
        proposed=dict(a="application", b="entry", c="entry"),
    )
    lamp = dict(
        claims=dict(a=record("confirmed", ["operation"], ["operation"])),
        rejected={},
        proposed=dict(a="entry"),
    )
    found = e.forms(
        dict(
            one=dict(repository="one/cart", population="general") | cart,
            two=dict(repository="one/cart", population="general") | lamp,
            three=dict(repository="historical examples", population="control") | lamp,
            four=dict(repository="historical examples", population="authored") | lamp,
        )
    )
    names = ("proposed", "confirmed", "conditional", "refused", "projects", "authored")
    assert {form: tuple(row[name] for name in names) for form, row in found.items()} == dict(
        entry=(5, 3, 1, 1, 1, 2),
        application=(1, 1, 0, 0, 1, 0),
        operation=(5, 4, 1, 0, 1, 2),
        gap=(1, 1, 0, 0, 1, 0),
        binding=(1, 0, 0, 1, 0, 0),
        absent=(1, 0, 0, 1, 0, 0),
        default=(0, 0, 0, 0, 0, 0),
    )
    cart["proposed"]["a"] = "luck"
    with pytest.raises(ValueError, match="form"):
        e.forms(dict(one=dict(repository="one/cart", population="general") | cart))


# One change for each form, and the bodies of three tests. Only the first one arrives.
CONTROLS = dict(
    entry=(
        """def shape(clay):
    return clay * 2


def fire(clay):
    if not clay:
        raise ValueError(clay)
    return shape(clay)
""",
        ("* 2", "* 3"),
        "assert kiln.fire(1)",
        "assert kiln.fire",
        "with pytest.raises(ValueError):\n        kiln.fire(0)",
    ),
    application=(
        """def glaze(run):
    def inner(clay):
        done = run(clay)
        return done + 1

    return inner


@glaze
def fire(clay):
    return 6 // clay
""",
        ("+ 1", "+ 2"),
        "assert kiln.fire(2)",
        "assert kiln.fire",
        "with pytest.raises(ZeroDivisionError):\n        kiln.fire(0)",
    ),
    operation=(
        """def fire(clay):
    if clay > 9:
        return 0
    return clay and clay + 1
""",
        ("+ 1", "+ 2"),
        "assert kiln.fire(1)",
        "assert kiln.fire(10) == 0",
        "assert kiln.fire(0) == 0",
    ),
    gap=(
        """def fire(clay, hot):
    if hot:
        clay = 6 // clay
    return clay
""",
        ("// clay\n", "// clay\n        clay += 1\n"),
        "assert kiln.fire(2, True)",
        "assert kiln.fire(2, False)",
        "with pytest.raises(ZeroDivisionError):\n        kiln.fire(0, True)",
    ),
    binding=(
        """HEAT = 1


def fire():
    return HEAT


def cool(HEAT):
    return HEAT


def glow():
    HEAT = 5
    return HEAT
""",
        ("HEAT = 1", "HEAT = 2"),
        "assert kiln.fire()",
        "assert kiln.cool(3)",
        "assert kiln.glow()",
    ),
    absent=(
        """class Oven:
    heat = 1


class Kiln(Oven):
    name = "kiln"
""",
        ('"kiln"\n', '"kiln"\n    heat = 2\n'),
        "assert kiln.Kiln.heat",
        "assert kiln.Oven.heat",
        "assert kiln.Kiln.name",
    ),
    default=(
        """def fire(clay, heat=1):
    return clay + heat
""",
        ("heat=1", "heat=2"),
        "assert kiln.fire(1)",
        "assert kiln.fire(1, 5)",
        "assert kiln.fire(1, heat=5)",
    ),
)


def test_additions_follow_in_stable_order(e, past):
    _, _, pair, *_ = past.items[0][0]
    question = e.Question(pair.base.files, pair.head.files, [], [], [TOTAL, RATE], [])
    claims = e.search((question.base, question.head, question.tests))
    assert e.settle(question, {}, claims)["added"] == [RATE, TOTAL]


def test_claims_of_an_older_study_follow_in_stable_order(e):
    case = dict(orders=dict(combined=["c"]), categories=dict(combined=dict(c="direct")))
    rows = dict(older=dict(retained=["c"], withdrawn=[], claims=dict(b={}, a={})))
    assert e.inherited(case, rows) == (["c", "a", "b"], dict(c="direct", a="older", b="older"))


def test_every_form_has_controls(e):
    assert CONTROLS.keys() == set(e.FORMS)


@pytest.mark.parametrize("form", CONTROLS)
def test_a_form_holds_for_one_program_and_not_for_two_near_misses(e, form):
    from scripts import operation_arms

    text, (old, new), *bodies = CONTROLS[form]
    assert text.count(old) == 1
    tests = "\n\n".join(f"def test_{n}():\n    {body}\n" for n, body in enumerate(bodies))
    base = {"kiln.py": text, "test_kiln.py": "import kiln\nimport pytest\n\n\n" + tests}
    head = base | {"kiln.py": text.replace(old, new)}
    yes, *no = names = [f"test_kiln.py::test_{n}" for n in range(3)]
    claims = e.search((base, head, names))
    found = claims[yes]["record"]
    kinds = {a["kind"] for side in ("base", "head") for a in found[side]["arrivals"]}
    assert form in {claims[yes]["mechanism"], *kinds}
    checked = e.review((base, head, {yes: found}), dict(reach=operation_arms.checkers()["reach"]))
    assert checked == {yes: None}
    for name in no:
        assert claims[name] == dict(record=None, open=[["reach", "finished"]])


@pytest.mark.parametrize("answer", ["", False, True, 0, "ok", "accepted", "disagrees"])
def test_an_unknown_answer_is_never_agreement(e, past, answer):
    with pytest.raises(ValueError, match="Unknown answer"):
        e.replay(dict(reach=lambda base, head, record: answer))


def test_a_claim_needs_a_checker(e, past, monkeypatch):
    monkeypatch.delattr("scripts.reach_check", raising=False)
    monkeypatch.setitem(sys.modules, "scripts.reach_check", None)
    with pytest.raises(RuntimeError, match="checker"):
        e.replay(None)
    monkeypatch.setattr(e, "replay", lambda *_, **__: pytest.fail("evaluated without a checker"))
    with pytest.raises(RuntimeError, match="checker"):
        e.main(["--cases"])


@pytest.mark.parametrize(
    ("reason", "state"),
    [
        ("loop limit", "exhausted"),
        ("definition step limit", "exhausted"),
        ("unresolved test class", "unsupported"),
        ("revisions reach different edits", "unsupported"),
    ],
)
def test_a_limit_is_not_a_missing_feature(e, past, monkeypatch, reason, state):
    monkeypatch.setattr(e.operation_arms, "prove", lambda *_: (None, reason))
    report = e.replay(AGREE)
    row = report["cases"]["cart"]
    assert row["added"] == []
    assert set(map(tuple, (o.values() for o in row["outcomes"].values()))) == {(state, reason)}
    assert report["changes"]["missed"]["cart"] == {
        CHECK + "test_new": dict(state="edited", reason=NOT_ASKED),
        CHECK + "test_rate": dict(state=state, reason=reason),
    }


@pytest.mark.parametrize(
    ("change", "word"), [({"shop.py": "price = (\n"}, "parse"), ({"test_shop.py": None}, "head")]
)
def test_unreadable_source_is_unavailable(e, change, word):
    base = {"shop.py": "price = 1\n", "test_shop.py": "def test_price():\n    assert True\n"}
    head = {path: text for path, text in (base | change).items() if text is not None}
    sid = "test_shop.py::test_price"
    fields = dict(retained=[], direct=[], eligible=[sid], ineligible=[])
    row = e.settle(e.Question(base, head, **fields), {}, e.search((base, head, [sid])))
    assert row["added"] == [] and row["outcomes"][sid]["state"] == "unavailable"
    assert word in row["outcomes"][sid]["reason"]


def test_a_defect_supports_nothing_and_stays_visible(e, past, monkeypatch, capsys):
    report = e.replay(dict(reach=crash))
    row, refused = report["cases"]["cart"], "undecided: the checker stopped with KeyError"
    assert row["added"] == [] and row["claims"] == {}
    assert row["outcomes"][CHECK + "test_rate"] == dict(state="rejected", reason=refused)

    def broken(*_):
        raise ZeroDivisionError("engine")

    monkeypatch.setattr(e.operation_arms, "prove", broken)
    report = e.replay(AGREE)
    row, stopped = report["cases"]["cart"], "internal ZeroDivisionError"
    assert row["added"] == [] and row["claims"] == {}
    assert row["outcomes"][CHECK + "test_rate"] == dict(state="unsupported", reason=stopped)
    capsys.readouterr()
    e.show(report, e.receipt(report))
    assert stopped in capsys.readouterr().out


def test_an_overrun_of_the_checker_is_no_answer(e, past):
    from scripts import reach_check

    def late(base, head, record):
        raise reach_check.Slow("took more than 600 seconds")

    with pytest.raises(reach_check.Slow):
        e.replay(dict(reach=late))


def test_a_checker_cannot_repair_a_record(e, past):
    report = e.replay(dict(reach=meddle))
    assert report["cases"]["cart"]["claims"][CHECK + "test_rate"]["tier"] == "confirmed"


# Refusals


def asked(e, **change):
    fields = dict(
        base={"a.py": "x = 1\n"},
        head={"a.py": "x = 2\n"},
        retained=["t::picked", "t::edited"],
        direct=["t::edited"],
        eligible=["t::other"],
        ineligible=[],
    )
    return e.Question(**fields | change)


KINDS = {"t::picked": "conservative", "t::edited": "direct"}


def silent(*names):
    return {name: dict(record=None, open=[["reach", "finished"]]) for name in names}


def proved(question, name, **change):
    from scripts.operation_record import digest

    sides = {s: dict(source=digest(getattr(question, s)), arrivals=[]) for s in ("base", "head")}
    record = dict(version="operation-reach-v1", claim="reach", test=name, tier="confirmed", **sides)
    return {name: dict(record=record | change, open=[], mechanism="entry")}


@pytest.mark.parametrize(
    "names",
    [
        ["t::picked"],
        ["t::picked", "t::other", "t::edited"],
        ["t::picked", "t::other", "t::stranger"],
        [],
    ],
    ids=["missing", "edited", "unknown", "nothing"],
)
def test_each_candidate_has_an_answer(e, names):
    with pytest.raises(ValueError, match="answer"):
        e.settle(asked(e), KINDS, silent(*names))


def test_no_candidate_has_two_answers(e):
    jobs = [("one", 1), ("two", 1), ("one", 2)]
    assert e.share(map, lambda job: {job[0]: "x"}, jobs) == dict(one={1: "x", 2: "x"}, two={1: "x"})
    with pytest.raises(ValueError, match="two answers"):
        e.share(map, lambda job: {"same": "x"}, jobs)


@pytest.mark.parametrize(
    "eligible", [["t::other", "t::other"], ["t::other", "t::picked"], ["t::other", "t::edited"]]
)
def test_a_candidate_is_new_and_unique(e, eligible):
    question = asked(e, eligible=eligible)
    with pytest.raises(ValueError, match="candidate"):
        e.settle(question, KINDS, silent("t::picked", "t::other"))


@pytest.mark.parametrize(
    "change",
    [
        dict(test="t::picked"),
        dict(claim="avoid"),
        dict(version="operation-reach-v0"),
        dict(tier="certain"),
        dict(head=dict(source="0" * 64, arrivals=[])),
    ],
)
def test_a_record_belongs_to_its_test_and_sources(e, change):
    question = asked(e)
    good = silent("t::picked") | proved(question, "t::other")
    assert e.settle(question, KINDS, good)["added"] == ["t::other"]
    with pytest.raises(ValueError, match="record"):
        e.settle(question, KINDS, silent("t::picked") | proved(question, "t::other", **change))


def test_an_old_withdrawal_outlives_the_parent_filter(e, past):
    """The filter does not read the first study. Its removals still hold."""
    safe = past.frozen["cases"]["cart"]["reference"]["reference"]["reference"]["reference"]
    safe["lifecycle"] = {CHECK + "test_rate": dict(action="remove")}
    row = e.replay(AGREE)["cases"]["cart"]
    assert row["added"] == [] and row["claims"].keys() == {CHECK + "test_total"}
    assert row["ineligible"] == [CHECK + "test_old_total", CHECK + "test_rate"]


@pytest.mark.parametrize(
    "change",
    [
        dict(added=[CHECK + "test_total"]),
        dict(added=[CHECK + "test_sum"]),
        dict(added=[CHECK + "test_label"]),
        dict(added=[CHECK + "test_rate", CHECK + "test_rate"]),
        dict(retained=[CHECK + "test_total", CHECK + "test_sum"]),
        dict(retained=[CHECK + "test_sum"]),
    ],
    ids=["selected", "edited", "unproved", "twice", "moved", "dropped"],
)
def test_inherited_order_cannot_change(e, past, change):
    case = past.frozen["cases"]["cart"]
    order, kinds = e.inherited(case, {v: s["cases"]["cart"] for v, s in past.steps.items()})
    row = e.replay(AGREE)["cases"]["cart"]
    judged, _ = e.judge(case, order, kinds, row)
    assert judged["added"] == {CHECK + "test_rate": "affected"}
    with pytest.raises(ValueError, match="order"):
        e.judge(case, order, kinds, row | change)


def test_an_adapter_that_moves_a_pick_is_refused(e, past, monkeypatch):
    settle = e.operation_arms.settle

    def moved(inputs, claims):
        found = settle(inputs, claims)
        found["orders"]["additions"][: len(inputs["parent"])] = inputs["parent"][::-1]
        return found

    monkeypatch.setattr(e.operation_arms, "settle", moved)
    with pytest.raises(ValueError, match="parent order"):
        e.replay(AGREE)


def test_a_displaced_pick_is_refused(e, past, monkeypatch):
    score = e.score

    def late(case, arm, pool, cut):
        found = score(case, arm, pool, cut)
        return found | dict(picks=found["picks"][::-1]) if arm == "after" else found

    monkeypatch.setattr(e, "score", late)
    with pytest.raises(ValueError, match="displaced"):
        e.replay(AGREE)


def test_a_detached_step_is_refused(e, past):
    past.steps["fixture-runner-v1"]["cases"]["cart"]["retained"].pop()
    with pytest.raises(ValueError, match="parent order"):
        e.replay(AGREE)


@pytest.mark.parametrize("kind", ["count", "evidence"])
def test_parent_totals_have_to_reappear(e, past, kind):
    cell = past.steps["fixture-runner-v1"]["totals"]["history"]["whole_head"]["3"]["after"]
    if kind == "count":
        cell["selected"] += 1
    else:
        cell["evidence"] = {"direct": 2}
    with pytest.raises(ValueError, match="history whole_head 3"):
        e.replay(AGREE)


@pytest.mark.parametrize("change", ["lost", "twice", "recorded", "source", "available"])
def test_sources_have_to_match_the_parent(e, install, change):
    past = history()
    if change == "lost":
        past.items.pop(1)
    elif change == "twice":
        past.items.append(deepcopy(past.items[0]))
    elif change == "recorded":
        past.steps["fixture-runner-v1"]["unavailable"] = []
    elif change == "source":
        past.items[0][0][2].head.files["shop/prices.py"] += "\n"
    else:
        past.items[2][0][2].head.files.pop("twin.py")
        past.items[2][0][2].base.files.pop("twin.py")
    install(past)
    with pytest.raises((ValueError, KeyError)):
        e.replay(AGREE)


def test_a_repeated_source_is_refused(e, install):
    past = history()
    past.items.insert(1, deepcopy(past.items[0]))
    install(past)
    with pytest.raises(ValueError, match="Duplicate"):
        e.replay(AGREE)


# Parent files


@pytest.fixture
def files(e, tmp_path, monkeypatch):
    """A pinned parent receipt and report on disk."""
    report = dict(version="fixture-runner-v1", parent="b" * 64, cases={})
    raw = json.dumps(report).encode()
    pin = dict(sha256=hashlib.sha256(raw).hexdigest())
    (tmp_path / "study").mkdir()
    (tmp_path / "report.json").write_bytes(raw)
    receipt = json.dumps(pin).encode()
    (tmp_path / "study/receipt.json").write_bytes(receipt)
    older = [dict(version=v, cases={}) for v in ("logging-delivery-v1", "constructor-flow-v1")]
    monkeypatch.setattr(e, "PARENT_PIN", hashlib.sha256(receipt).hexdigest())
    monkeypatch.setattr(e.parent, "DATA", tmp_path / "study")
    monkeypatch.setattr(e.parent, "OUTPUT", tmp_path / "report.json")
    monkeypatch.setattr(e.parent, "receipt", lambda found: pin)
    monkeypatch.setattr(e.parent, "baseline", lambda: (*older, "b" * 64))
    return tmp_path


def test_parent_is_read_through_its_receipt(e, files):
    steps, digest = e.baseline()
    assert list(steps) == ["constructor-flow-v1", "logging-delivery-v1", "fixture-runner-v1"]
    assert digest == hashlib.sha256((files / "report.json").read_bytes()).hexdigest()


@pytest.mark.parametrize("name", ["report.json", "study/receipt.json"])
@pytest.mark.parametrize("action", ["edit", "delete"])
def test_tampered_or_missing_parent(e, files, name, action):
    if action == "edit":
        (files / name).write_bytes((files / name).read_bytes() + b" ")
    else:
        (files / name).unlink()
    with pytest.raises((ValueError, OSError)):
        e.baseline()


@pytest.mark.parametrize("change", ["digest", "receipt", "twice"])
def test_a_parent_of_another_line_is_refused(e, files, monkeypatch, change):
    older, logging, digest = e.parent.baseline()
    if change == "receipt":
        monkeypatch.setattr(e.parent, "receipt", lambda found: dict(sha256="d" * 64))
    elif change == "digest":
        monkeypatch.setattr(e.parent, "baseline", lambda: (older, logging, "c" * 64))
    else:
        monkeypatch.setattr(e.parent, "baseline", lambda: (logging, logging, digest))
    with pytest.raises(ValueError, match="Parent"):
        e.baseline()


# Independence of labels, workers and order


def decisions(report):
    judged = ("judged", "repository", "population")
    rows = {
        c: {k: v for k, v in row.items() if k not in judged} for c, row in report["cases"].items()
    }
    return (json.dumps(rows, sort_keys=True, separators=(",", ":")) + "\n").encode()


def test_labels_never_reach_a_decision(e, install):
    install(history())
    first = e.replay(AGREE)
    turn = dict(affected="unaffected", unaffected="uncertain", uncertain="affected")
    seen = []
    for relabel in (turn.get, lambda label: None, lambda label: "affected"):
        install(history(relabel))
        other = e.replay(AGREE)
        assert decisions(other) == decisions(first)
        assert other["predictions"] == first["predictions"]
        seen.append(other["changes"])
    assert first["changes"] not in seen


def test_inference_sees_no_judgment(e, past, monkeypatch):
    """Only identifiers are left in the record that the candidate filter reads."""
    seen, jobs = [], []
    search, review, filtered = e.search, e.review, e.constructor.candidates

    def candidates(old, tests, atlas, args, case):
        seen.append(case)
        return filtered(old, tests, atlas, args, case)

    monkeypatch.setattr(e.constructor, "candidates", candidates)
    monkeypatch.setattr(e, "search", lambda job: jobs.append(job) or search(job))
    monkeypatch.setattr(e, "review", lambda job, checks: jobs.append(job) or review(job, checks))
    e.replay(AGREE)
    text = json.dumps([seen, jobs])
    assert len(seen) == 2 and len(jobs) == 4
    assert not any(json.dumps(word) in text for word in ("affected", "unaffected", "uncertain"))
    assert not any(json.dumps(name) in json.dumps(jobs) for name in ("cart", "hour", "one/cart"))


def test_workers_and_file_order_change_nothing(e, past, monkeypatch):
    monkeypatch.setattr(e, "PART", 2)
    first = e.serialize(e.replay(AGREE))
    assert e.serialize(e.replay(AGREE, reverse=True)) == first
    for workers in (1, 2):
        with ProcessPoolExecutor(workers, mp_context=get_context("spawn")) as pool:
            assert e.serialize(e.replay(AGREE, spread=pool.map)) == first


# Saved proofs


@pytest.mark.parametrize("check", [accept, refuse, crash], ids=lambda f: f.__name__)
def test_saved_proofs_give_the_same_report(e, past, monkeypatch, check):
    monkeypatch.setattr(e, "code", lambda *_, **__: "1" * 64)
    first = e.serialize(e.replay(dict(reach=check)))
    kept = json.loads(e.serialize(e.prove()))
    monkeypatch.setattr(e.operation_arms, "study", lambda *_, **__: pytest.fail("asked again"))
    assert e.serialize(e.replay(dict(reach=check), saved=kept)) == first


def renew(kept):
    kept["sha256"] = canonical_hash(kept["claims"])


STALE = {
    "engine": lambda k: k.update(engine="0" * 64),
    "parent": lambda k: k.update(parent="0" * 64),
    "version": lambda k: k.update(version="operation-reach-v0"),
    "content": lambda k: k["claims"]["cart"][LABEL].update(open=[["reach", "loop limit"]]),
    "source": lambda k: k["sources"]["cart"].update(head="0" * 64),
    "lost change": lambda k: (k["claims"].pop("hour"), renew(k)),
    "lost test": lambda k: (k["claims"]["cart"].pop(LABEL), renew(k)),
    "other test": lambda k: (k["claims"]["cart"].update({CHECK + "test_new": {}}), renew(k)),
}


@pytest.mark.parametrize("name", STALE)
def test_stale_proofs_are_refused(e, past, monkeypatch, name):
    monkeypatch.setattr(e, "code", lambda *_, **__: "1" * 64)
    kept = json.loads(e.serialize(e.prove()))
    e.replay(AGREE, saved=deepcopy(kept))
    STALE[name](kept)
    with pytest.raises((ValueError, KeyError)):
        e.replay(AGREE, saved=kept)


def test_the_engine_digest_covers_everything_the_producer_loads(e, monkeypatch):
    seen = {}
    monkeypatch.setattr(e, "canonical_hash", lambda value: seen.update(value) or "x")
    e.engine()
    code = "import sys, scripts.operation_harness, scripts.operation_record; "
    code += "print(*(m for m in sys.modules if m.startswith('scripts.')))"
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    names = {name.replace(".", "/") + ".py" for name in out.stdout.split()}
    assert len(names) > 5 and names | {"scripts/operation_arms.py"} == seen["files"].keys()


def test_another_python_is_another_engine(e, monkeypatch):
    before = e.engine()
    assert e.engine() == before
    monkeypatch.setattr(e.platform, "python_version", lambda: "3.99.0")
    assert e.engine() != before


# Command line


@pytest.fixture
def desk(e, past, tmp_path, monkeypatch):
    for name in ("OUTPUT", "DRAFT", "PROOFS"):
        monkeypatch.setattr(e, name, tmp_path / (name.lower() + ".json"))
    monkeypatch.setattr(e, "DATA", tmp_path)
    monkeypatch.setattr(e.operation_arms, "checkers", lambda: AGREE)
    monkeypatch.setattr(e, "code", lambda *_, **__: "0" * 64)
    monkeypatch.setattr(e, "helpers", lambda workers: nullcontext(SimpleNamespace(map=map)))
    return tmp_path


def test_a_draft_names_every_crash_of_the_checker(e, desk, monkeypatch, capsys):
    monkeypatch.setattr(e.operation_arms, "checkers", lambda: dict(reach=crash))
    e.main(["--cases", "cart"])
    stops = capsys.readouterr().out.partition("internal stops:")[2].partition("accepted against")[0]
    assert len(json.loads(stops)) == 2 and "KeyError" in stops


def test_a_draft_never_touches_the_sealed_files(e, desk, capsys):
    e.main(["--cases", "cart"])
    assert [p.name for p in desk.iterdir()] == ["draft.json"]
    report = json.loads((desk / "draft.json").read_bytes())
    assert list(report["cases"]) == ["cart"]
    assert "test_rate" in capsys.readouterr().out
    e.main(["--cases"])
    assert json.loads((desk / "draft.json").read_bytes())["cases"].keys() == {"cart", "hour"}
    assert [p.name for p in desk.iterdir()] == ["draft.json"]
    with pytest.raises(ValueError, match="nowhere"):
        e.main(["--cases", "cart", "nowhere"])
    for flag in ("--receipt", "--verify"):
        with pytest.raises(SystemExit):
            e.main(["--cases", "cart", flag])


def test_proofs_are_collected_without_a_checker(e, desk, monkeypatch):
    def missing():
        raise RuntimeError("A blind checker is missing")

    with pytest.raises(OSError):
        e.main(["--receipt", "--proofs"])
    with monkeypatch.context() as patch:
        patch.setattr(e.operation_arms, "checkers", missing)
        e.main(["--prove"])
        assert [p.name for p in desk.iterdir()] == ["proofs.json"]
        with pytest.raises(RuntimeError):
            e.main(["--receipt", "--proofs"])
    monkeypatch.setattr(e, "search", lambda job: pytest.fail("asked again"))
    e.main(["--cases", "cart", "--proofs"])
    e.main(["--receipt", "--proofs"])
    e.main(["--proofs"])
    for flags in (["--verify", "--proofs"], ["--prove", "--proofs"], ["--prove", "--receipt"]):
        with pytest.raises(SystemExit):
            e.main(flags)


def test_mixed_code_is_never_sealed(e, desk, monkeypatch, capsys):
    versions = iter("abcdef")
    monkeypatch.setattr(e, "code", lambda *_, **__: next(versions))
    for flags in (["--receipt"], ["--prove"]):
        with pytest.raises(ValueError, match="changed while"):
            e.main(flags)
    assert not list(desk.iterdir())
    e.main(["--cases"])
    assert "draft of mixed code" in capsys.readouterr().out


def test_a_result_is_sealed_once_and_then_compared(e, desk):
    for flags in ([], ["--verify"]):
        with pytest.raises(ValueError, match="receipt"):
            e.main(flags)
    assert not list(desk.iterdir())
    e.main(["--receipt"])
    raw, seal = (desk / "output.json").read_bytes(), (desk / "receipt.json").read_bytes()
    record = json.loads(seal)
    assert record["sha256"] == hashlib.sha256(raw).hexdigest() and record["parent"] == "a" * 64
    assert record["changes"]["cart"] == {CHECK + "test_rate": "affected"}
    with pytest.raises(ValueError, match="receipt"):
        e.main(["--receipt"])
    (desk / "output.json").unlink()
    e.main(["--verify", "--reverse"])
    assert not (desk / "output.json").exists()
    e.main([])
    assert (desk / "output.json").read_bytes() == raw
    (desk / "receipt.json").write_text(json.dumps(record | dict(cases=3)))
    (desk / "output.json").unlink()
    with pytest.raises(ValueError, match="cases"):
        e.main([])
    assert not (desk / "output.json").exists()


# Recount


@pytest.fixture
def finished(e, past):
    """A saved report with its parents, exactly as they come back from disk."""
    report = json.loads(e.serialize(e.replay(AGREE)))
    return report, json.loads(json.dumps(past.frozen)), json.loads(json.dumps(past.steps))


def test_recount_agrees_without_any_shared_scorer(r, finished, monkeypatch):
    from scripts import operation_arms, saferunner_metrics, semantic_metrics

    for module, name in (
        (operation_arms, "study"),
        (operation_arms, "settle"),
        (saferunner_metrics, "score"),
        (semantic_metrics, "aggregate"),
    ):
        monkeypatch.setattr(module, name, lambda *_, **__: pytest.fail("borrowed a result"))
    checked = r.audit(*finished)
    # Two cases and five groups with two pools, five cutoffs and two arms, and three records.
    assert checked == dict(cases=40, totals=100, records=3)


def test_recount_keeps_the_form_of_a_refused_record(e, r, past):
    report = json.loads(e.serialize(e.replay(dict(reach=refuse))))
    assert r.audit(report, past.frozen, past.steps)["records"] == 3
    counts = dict(proposed=3, confirmed=0, conditional=0, refused=3, projects=0, authored=0)
    assert report["forms"]["entry"] == report["forms"]["operation"] == counts


def loosen(row):
    row["claims"][RATE]["tier"] = "conditional"
    row["digests"][RATE] = canonical_hash(row["claims"][RATE])


FAULTS = {
    "claim that is not added": lambda row: row["added"].clear(),
    "test without an outcome": lambda row: row["outcomes"].pop(LABEL),
    "refusal without a record": lambda row: row["outcomes"][LABEL].update(state="rejected"),
    "tier without a script aside": loosen,
}


@pytest.mark.parametrize("name", FAULTS)
def test_recount_refuses_a_faulty_decision(e, r, past, monkeypatch, name):
    """Every score, count and table of the report follows from the wrong decision."""
    settle = e.settle

    def faulty(question, kinds, claims):
        row = settle(question, kinds, claims)
        if RATE in row["claims"]:
            FAULTS[name](row)
        return row

    monkeypatch.setattr(e, "settle", faulty)
    report = json.loads(e.serialize(e.replay(AGREE)))
    with pytest.raises(ValueError):
        r.audit(report, past.frozen, past.steps)


def test_recount_imports_nothing_from_the_study():
    tree = ast.parse((ROOT / "scripts/recount_operation_reach.py").read_text())
    named = [n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    named += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert named and not [n for n in named if n.split(".")[0] in ("scripts", "codeimpact")]


def cart(report):
    return report["cases"]["cart"]


def cell(report, group="history", pool="unchanged", cut="all", arm="after"):
    return report["totals"][group][pool][cut][arm]


def sign(change):
    """Change a claim and give it a fresh digest."""

    def damage(report):
        row = cart(report)
        change(row["claims"][RATE])
        row["digests"][RATE] = canonical_hash(row["claims"][RATE])

    return damage


def all_aside(claim):
    """No script is left that arrives in the head."""
    claim["head"]["aside"] = claim["head"]["scripts"]
    claim["assumptions"].append(["baseline", "KeyError at a.py:3"])
    claim["tier"] = "conditional"


def renamed(mechanism, *links):
    """Another mechanism in every place that repeats it, for a chain with other callees."""

    def damage(report):
        from scripts import evaluate_operation_reach as evaluator

        row = cart(report)
        for link in links:
            for side in ("base", "head"):
                row["claims"][RATE][side]["arrivals"][0]["chain"].append(link)
        row["digests"][RATE] = canonical_hash(row["claims"][RATE])
        row["mechanism"][RATE] = row["proposed"][RATE] = mechanism
        report["forms"] = evaluator.forms(report["cases"])

    return damage


def unlisted(form):
    """A record leaves the row of this form for a form that nobody defined."""

    def damage(report):
        row = cart(report)
        for side in ("base", "head"):
            for arrival in row["claims"][RATE][side]["arrivals"]:
                if form == "operation":
                    arrival["kind"] = "luck"
                else:
                    arrival["chain"].append(["a.py::f", [1, 0, 1, 1], "a.py::f.g"])
        row["digests"][RATE] = canonical_hash(row["claims"][RATE])
        if form == "entry":
            row["mechanism"][RATE] = row["proposed"][RATE] = "luck"
        report["forms"][form].update(proposed=2, confirmed=2)

    return damage


def moved(report):
    """An authored change becomes a project, also in the table that depends on it."""
    from scripts import evaluate_operation_reach as evaluator

    cart(report).update(population="authored")
    report["forms"] = evaluator.forms(report["cases"])


def excused(cid, sid, why):
    """Another reason for a miss in both places that name it."""

    def damage(report):
        report["cases"][cid]["judged"]["missed"][sid] = why
        report["changes"]["missed"][cid][sid] = why

    return damage


FINISHED = dict(state="unsupported", reason="finished")
DAMAGE = {
    "other version": lambda r: r.update(version="operation-reach-v0"),
    "other columns": lambda r: r["columns"].reverse(),
    "lost change": lambda r: r["cases"].pop("hour"),
    "lost layout": lambda r: r["unavailable"].clear(),
    "moved pick": lambda r: cart(r)["retained"].reverse(),
    "withdrawn pick": lambda r: cart(r)["withdrawn"].append(TOTAL),
    "lost outcome": lambda r: cart(r)["outcomes"].pop(LABEL),
    "second outcome": lambda r: cart(r)["outcomes"].update({RATE: FINISHED}),
    "unknown outcome": lambda r: cart(r)["outcomes"][LABEL].update(state="fine"),
    "outcome without reason": lambda r: cart(r)["outcomes"][LABEL].update(reason=""),
    "overrun as a reason": lambda r: cart(r)["outcomes"][LABEL].update(reason=OVERRUN),
    "refusal without record": lambda r: cart(r)["outcomes"][LABEL].update(state="rejected"),
    "lost exclusion": lambda r: cart(r)["ineligible"].clear(),
    "excluded addition": lambda r: cart(r)["added"].insert(0, CHECK + "test_old_total"),
    "lost addition": lambda r: cart(r)["added"].clear(),
    "forged record": lambda r: cart(r)["claims"][RATE].update(row=4),
    "digest without record": lambda r: cart(r)["digests"].update({LABEL: "0" * 64}),
    "other test": sign(lambda c: c.update(test=LABEL)),
    "other claim": sign(lambda c: c.update(claim="avoid")),
    "other source": sign(lambda c: c["head"].update(source=c["base"]["source"])),
    "assumption without script": sign(lambda c: c["assumptions"].append(["baseline", "KeyError"])),
    "script without assumption": sign(lambda c: c["base"].update(scripts=2, aside=1)),
    "other tier": sign(lambda c: c.update(tier="conditional")),
    "no arrival": sign(lambda c: c["head"]["arrivals"].clear()),
    "every script aside": sign(all_aside),
    "chain without runner": sign(lambda c: c["base"]["arrivals"][0]["chain"].pop(0)),
    "lost mechanism": lambda r: cart(r)["mechanism"].pop(RATE),
    "unknown mechanism": lambda r: cart(r)["mechanism"].update({RATE: "luck"}),
    "unlisted mechanism": unlisted("entry"),
    "unlisted arrival": unlisted("operation"),
    "lost proposal": lambda r: cart(r)["proposed"].pop(RATE),
    "proposal without record": lambda r: cart(r)["proposed"].update({LABEL: "entry"}),
    "two mechanisms": lambda r: cart(r)["proposed"].update({RATE: "application"}),
    "application of plain functions": renamed("application"),
    "entry through a call method": renamed("entry", ["a.py::f", [1, 0, 1, 1], "a.py::A.__call__"]),
    "lost form": lambda r: r["forms"].pop("gap"),
    "changed form count": lambda r: r["forms"]["entry"].update(refused=1),
    "changed project count": lambda r: r["forms"]["operation"].update(projects=2),
    "other project": lambda r: cart(r).update(repository="one/other"),
    "other population": moved,
    "changed label": lambda r: cart(r)["judged"]["added"].update({RATE: "uncertain"}),
    "changed score": lambda r: cart(r)["judged"]["scores"]["unchanged"]["1"]["after"].reverse(),
    "lost remainder": lambda r: cart(r)["judged"]["remaining"]["whole_head"].clear(),
    "lost miss": lambda r: r["cases"]["hour"]["judged"]["missed"].clear(),
    "other miss reason": lambda r: r["cases"]["hour"]["judged"]["missed"].update(
        {WAIT + "test_face": dict(state="unsupported", reason="no reason")}
    ),
    "edited test as a candidate": excused(
        "cart", CHECK + "test_new", dict(state="ineligible", reason=NOT_ASKED)
    ),
    "other reason everywhere": excused(
        "hour", WAIT + "test_face", dict(state="unsupported", reason="no reason")
    ),
    "lost unchanged remainder": lambda r: r["cases"]["hour"]["judged"]["remaining"][
        "unchanged"
    ].clear(),
    "invented dispute": lambda r: cart(r)["judged"]["disputed"].update({TOTAL: "confirmed"}),
    "changed total": lambda r: cell(r).update(tp=9),
    "changed average": lambda r: cell(r)["macro"]["recall"].update(value=0.25),
    "changed evidence": lambda r: cell(r, "project/one/cart", arm="before").update(evidence={}),
    "lost group": lambda r: r["totals"].pop("authored"),
    "lost pick list": lambda r: r["changes"]["unwanted"].clear(),
    "changed outcome count": lambda r: r["asked"]["history"]["eligible"].update(unsupported=1),
}


@pytest.mark.parametrize("name", DAMAGE)
def test_recount_refuses_a_consistent_forgery(r, finished, name):
    """The digest of the decisions is renewed, as a faulty evaluator would do it."""
    report, *parents = finished
    r.audit(report, *parents)
    before = json.dumps(report)
    DAMAGE[name](report)
    assert json.dumps(report) != before
    report["predictions"] = hashlib.sha256(decisions(report)).hexdigest()
    with pytest.raises(ValueError):
        r.audit(report, *parents)


def test_recount_renews_the_digest_of_the_decisions(r, finished):
    report, *parents = finished
    assert report["predictions"] == hashlib.sha256(decisions(report)).hexdigest()
    cart(report)["outcomes"][LABEL]["reason"] = "unresolved call"
    with pytest.raises(ValueError, match="digest"):
        r.audit(report, *parents)


def step(steps, name="fixture-runner-v1"):
    return steps[name]


ANCESTRY = {
    "moved pick": lambda m, s: step(s)["cases"]["cart"]["retained"].reverse(),
    "withdrawn pick": lambda m, s: step(s)["cases"]["cart"]["withdrawn"].append(TOTAL),
    "unknown pick": lambda m, s: m["cases"]["cart"]["labels"].pop(TOTAL),
    "lost change": lambda m, s: step(s, "constructor-flow-v1")["cases"].pop("hour"),
    "lost layout": lambda m, s: step(s, "logging-delivery-v1")["unavailable"].clear(),
    "found layout": lambda m, s: m["unavailable"].clear(),
    "changed total": lambda m, s: step(s)["totals"]["history"]["unchanged"]["3"]["after"].update(
        tp=9
    ),
}


@pytest.mark.parametrize("name", ANCESTRY)
def test_recount_refuses_a_changed_parent(r, finished, name):
    report, meridian, steps = finished
    ANCESTRY[name](meridian, steps)
    with pytest.raises(ValueError):
        r.audit(report, meridian, steps)


@pytest.fixture
def shelf(e, r, finished, tmp_path, monkeypatch):
    """A sealed report with its receipt and a page that has one empty table."""
    report, meridian, steps = finished
    for name in ("output.json", "draft.json"):
        (tmp_path / name).write_bytes(e.serialize(report))
    (tmp_path / "receipt.json").write_text(json.dumps(e.receipt(report)))
    (tmp_path / "PAGE.md").write_text("<!-- table totals -->\n<!-- end totals -->\n")
    monkeypatch.setattr(r, "OUTPUT", tmp_path / "output.json")
    monkeypatch.setattr(r, "DRAFT", tmp_path / "draft.json")
    monkeypatch.setattr(r, "DATA", tmp_path)
    monkeypatch.setattr(r, "DOCUMENTS", ("PAGE.md",))
    monkeypatch.setattr(r, "lineage", lambda: (meridian, steps, "a" * 64))
    return tmp_path


def test_recount_command_fails_on_a_stale_table(r, shelf, capsys):
    page = shelf / "PAGE.md"
    empty = page.read_text()
    with pytest.raises(ValueError, match="PAGE.md"):
        r.main([])
    assert page.read_text() == empty
    r.main(["--write"])
    filled = page.read_text()
    assert "Meridian 24, unchanged" in filled
    capsys.readouterr()
    r.main([])
    assert page.read_text() == filled
    counts = "Recounted 100 totals, 40 case rows and 3 record digests for 2 changes"
    assert counts in capsys.readouterr().out


def test_recount_command_reads_a_draft_without_writing(r, shelf):
    empty = (shelf / "PAGE.md").read_text()
    (shelf / "receipt.json").unlink()
    r.main(["--draft"])
    assert (shelf / "PAGE.md").read_text() == empty
    with pytest.raises(SystemExit):
        r.main(["--draft", "--write"])


@pytest.mark.parametrize("change", ["report", "receipt", "parent"])
def test_recount_command_authenticates_the_report(e, r, shelf, change):
    seal, output = shelf / "receipt.json", shelf / "output.json"
    r.main(["--write"])
    if change == "report":
        output.write_bytes(output.read_bytes() + b" ")
    elif change == "receipt":
        seal.unlink()
    else:
        report = json.loads(output.read_bytes()) | dict(parent="b" * 64)
        output.write_bytes(e.serialize(report))
        seal.write_text(json.dumps(e.receipt(report)))
    with pytest.raises((ValueError, OSError)):
        r.main([])


RECEIPT = {
    "parent": lambda s: s.update(parent="b" * 64),
    "version": lambda s: s.update(version="operation-reach-v0"),
    "predictions": lambda s: s.update(predictions="0" * 64),
    "count of changes": lambda s: s.update(cases=3),
    "unavailable": lambda s: s["unavailable"].clear(),
    "added label": lambda s: s["changes"]["cart"].update({RATE: "uncertain"}),
    "outcomes": lambda s: s["asked"]["history"]["selected"].update(confirmed=2),
    "total": lambda s: s["totals"]["previous_panel"]["unchanged"]["after"].update(tp=3),
    "extra field": lambda s: s.update(note="reviewed"),
}


@pytest.mark.parametrize("name", RECEIPT)
def test_recount_command_compares_the_whole_receipt(r, shelf, name):
    r.main(["--write"])
    seal = json.loads((shelf / "receipt.json").read_text())
    RECEIPT[name](seal)
    (shelf / "receipt.json").write_text(json.dumps(seal))
    with pytest.raises(ValueError, match="receipt"):
        r.main([])


def test_both_readers_use_the_same_parent(e, r):
    assert (r.PARENT_PIN, r.DATA, r.OUTPUT, r.DRAFT) == (e.PARENT_PIN, e.DATA, e.OUTPUT, e.DRAFT)


def test_recount_authenticates_each_ancestor(r, tmp_path, monkeypatch):
    names = ("fixture-runner-v1", "logging-delivery-v1", "constructor-flow-v1")
    pin, raws = None, {}
    for name in ("meridian-v1/report", *reversed(names)):
        link = "meridian" if name == names[-1] else "parent"
        # The first change needs its oldest decisions from the sealed study, the second has them.
        cases = dict(life_cascade=dict(reference={}), own=dict(lifecycle={}))
        raws[name] = json.dumps({"version": name, link: pin, "cases": cases}).encode()
        pin = hashlib.sha256(raws[name]).hexdigest()
    (tmp_path / "meridian-v1").mkdir()
    for name, raw in raws.items():
        (tmp_path / (name + ".json")).write_bytes(raw)
    receipt = json.dumps(dict(sha256=pin)).encode()
    (tmp_path / "receipt.json").write_bytes(receipt)
    monkeypatch.setattr(r, "PARENT", tmp_path / "receipt.json")
    monkeypatch.setattr(r, "PARENT_PIN", hashlib.sha256(receipt).hexdigest())
    monkeypatch.setattr(r, "REPORTS", tmp_path)
    meridian, steps, digest = r.lineage()
    assert meridian["version"] == "meridian-v1/report" and digest == pin
    assert (
        meridian["cases"]["life_cascade"]["lifecycle"] and not meridian["cases"]["own"]["lifecycle"]
    )
    assert list(steps) == list(reversed(names))
    for name in raws:
        path = tmp_path / (name + ".json")
        path.write_bytes(raws[name] + b" ")
        with pytest.raises(ValueError, match="digest"):
            r.lineage()
        path.unlink()
        with pytest.raises(OSError):
            r.lineage()
        path.write_bytes(raws[name])


# Documents


def test_tables_fill_only_their_marked_places(r, finished):
    report, frozen, steps = finished
    tables = r.tables(report, frozen)
    page = "Text\n\n<!-- table totals -->\nstale\n<!-- end totals -->\n\nMore\n"
    done = r.fill(page, tables)
    assert done.startswith("Text\n\n<!-- table totals -->\n") and done.endswith("\n\nMore\n")
    assert "stale" not in done and "| Meridian 24, unchanged | 1 → 2 | 0 | 1 → 0 |" in done
    assert r.fill(done, tables) == done
    with pytest.raises(ValueError, match="nothing"):
        r.fill("<!-- table nothing -->\n<!-- end nothing -->\n", tables)
    with pytest.raises(ValueError, match="totals"):
        r.fill("<!-- table totals -->\n", tables)


def test_tables_name_every_miss_and_addition(r, finished):
    tables = {name: "\n".join(lines) for name, lines in r.tables(*finished[:2]).items()}
    assert f"| `cart` | `{RATE}` | affected | confirmed | entry | 2 / 3 |" in tables["added"]
    assert (
        f"| `hour` | `{WAIT}test_late` | uncertain | confirmed | entry | 1 / 1 |" in tables["added"]
    )
    assert tables["headline"] == (
        "Added tests: 2 in 2 changes. Draft labels: 1 affected, 0 unaffected, 1 uncertain, "
        "0 unclassified.\nMeridian panel: 1. Authored examples: 1."
    )
    assert f"| `hour` | `{WAIT}test_face` | unsupported | finished |" in tables["missed-earlier"]
    assert tables["missed-panel"] == "None."
    assert f"| `cart` | `{CHECK}test_new` | edited | {NOT_ASKED} |" in tables["missed-edited"]
    assert f"| `hour` | `{WAIT}test_late` | uncertain | `clock.py::late` |" in tables["unwanted"]
    assert tables["defects"] == tables["disputed"] == "None."
    assert "| Mechanism `entry` | 3 | 3 | 0 | 0 | 1 | 1 |" in tables["forms"]
    assert "| Arrival `gap` | 0 | 0 | 0 | 0 | 0 | 0 |" in tables["forms"]


def test_a_disputed_claim_names_the_changed_definition(r, finished):
    report, frozen, _ = finished
    report["changes"]["disputed"] = {"cart": {TOTAL: "confirmed"}}
    last = r.tables(report, frozen)["disputed"][-1]
    assert last == f"| `cart` | `{TOTAL}` | confirmed | `shop/prices.py::total` |"


def test_tables_count_what_the_claims_lean_on(r, finished):
    report, frozen, _ = finished
    cart(report)["claims"][TOTAL]["assumptions"] = [["external", "a"], ["external", "b"]]
    found = r.tables(report, frozen)["assumptions"]
    assert found[2:] == ["| external | 0 | 1 |", "| none | 2 | 0 |"]


def test_tables_name_every_internal_error(e, r, past):
    tables = r.tables(json.loads(e.serialize(e.replay(dict(reach=crash)))), past.frozen)
    assert len(tables["defects"]) == 5  # a header and three rejected proofs
    why = "undecided: the checker stopped with KeyError"
    assert f"| `cart` | `{RATE}` | rejected | {why} |" in tables["defects"]


def test_study_documents_have_every_table_and_no_unknown_one(r, finished):
    tables = r.tables(*finished[:2])
    used = set()
    for name in r.DOCUMENTS:
        text = (r.DATA / name).read_text()
        r.fill(text, tables)
        used |= {line[11:-4] for line in text.splitlines() if line.startswith("<!-- table ")}
    assert used == tables.keys()

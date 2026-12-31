"""Authored changes with stand-in answers of the extended producer. No project text is used."""

import json
import random
import sys
from copy import deepcopy
from hashlib import sha1, sha256
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
T = "test_kiln.py"
META = """class Shelf(type):
    def __new__(mcs, name, bases, space):
        space["heat"] = 900
        return super().__new__(mcs, name, bases, space)


class Pot(metaclass=Shelf):
    def fire(self):
        return self.heat + RISE
"""
PLAIN = "class Pot:\n    heat = 900\n\n    def fire(self):\n        return self.heat + RISE\n"


@pytest.fixture(scope="module", autouse=True)
def local_scripts():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        yield


@pytest.fixture
def e():
    from scripts import evaluate_metaclass_flow

    return evaluate_metaclass_flow


@pytest.fixture
def recount():
    from scripts import recount_metaclass_flow

    return recount_metaclass_flow


# Authored changes


def ids(*names):
    return [f"{T}::test_{name}" for name in names]


def names(order):
    return [sid.partition("::test_")[2] for sid in order]


def proof(kind, name, tier=None, **more):
    tier = tier or dict(reach="confirmed", avoid="closed")[kind]
    record = dict(version="v", claim=kind, test=ids(name)[0], tier=tier, assumptions=[])
    claim = dict(record=record, open=[])
    return claim | (dict(mechanism="entry") if kind == "reach" else {}) | more


def still(reason="project metaclass", obligation="reach"):
    return dict(record=None, open=[[obligation, reason]])


def settings():
    text = "[pytest]\n"
    blob = sha1(b"blob %d\0" % len(text) + text.encode()).hexdigest()
    entry = dict(path="pytest.ini", type="blob", mode="100644", size=len(text), sha=blob)
    return dict(texts={"pytest.ini": text}, tree=dict(truncated=False, tree=[entry]))


def change(e, selected, former, *, code=META, direct=(), held=(), population="history"):
    """`former` holds the claim of the parents about every test that was not edited."""
    order, claims = ids(*selected), {ids(name)[0]: claim for name, claim in former.items()}
    text = "from kiln import Pot\n" + "".join(
        f"\n\ndef {name}():\n    assert Pot().fire()\n"
        for name in sorted(sid.partition("::")[2] for sid in {*order, *claims})
    )
    base, head = ({"kiln.py": code.replace("RISE", rise), T: text} for rise in "12")
    source = dict(
        tests=sorted({*order, *claims, *ids(*direct)}),
        direct=ids(*direct),
        order=order,
        kinds=dict.fromkeys(order, "conservative"),
        protected=ids(*held),
        configured=True,
    )
    inputs = dict(
        tests=source["tests"],
        direct=source["direct"],
        parent=order,
        evidence=source["kinds"],
        protected=source["protected"],
        withdrawn=[],
        settings=dict(base=settings(), head=settings()),
    )
    made = e.Change(population, base, head, inputs, source, claims, {})
    return made._replace(orders=e.arrange(made, claims)[2])


def answers(*given):
    """A stand-in for the extended producer. It knows the answers by test name."""
    known = {ids(name)[0]: claim for part in given for name, claim in part.items()}

    def ask(job):
        assert set(job[2]["settings"].values()) == {None}
        return {sid: deepcopy(known[sid]) for sid in job[3]}

    return ask


def one(e, former, fresh, **how):
    selected = how.pop("selected", list(former))
    made = change(e, selected, former, **how)
    cases, compared = e.predict(dict(change=made), answers(former, fresh))
    return cases["change"], compared


def study(e):
    """Two historical changes and two of the later panel, with one new proof of each kind."""
    old = dict(arrives=proof("reach", "arrives"), quiet=still(), kept=still(), far=still())
    plain = dict(arrives=proof("reach", "arrives"), quiet=still("no arrival"))
    changes = dict(
        glaze=change(e, ["quiet", "arrives", "kept"], old, held=["kept"]),
        wheel=change(e, ["quiet", "arrives"], plain, code=PLAIN),
        clay=change(e, ["quiet", "arrives", "kept"], old, held=["kept"], population="vantage"),
        slip=change(e, ["quiet"], plain, code=PLAIN, population="vantage"),
    )
    fresh = dict(
        quiet=proof("avoid", "quiet"), kept=proof("avoid", "kept"), far=proof("reach", "far")
    )
    labels = dict.fromkeys(ids("arrives", "far"), "affected")
    labels |= dict.fromkeys(ids("quiet", "kept"), "unaffected")
    drafts = dict(history=["first"], vantage=["first", "second", "adjudicated"])
    strata = dict(glaze="meridian-general", wheel="general", clay="general", slip="enriched")
    known = {
        cid: dict(
            family="studio/" + cid,
            stratum=strata[cid],
            labels={
                draft: {sid: labels[sid] for sid in made.source["tests"]}
                for draft in drafts[made.population]
            },
        )
        for cid, made in changes.items()
    }
    parent, extended = answers(plain), answers(old, fresh)
    return changes, lambda job: (extended if "Shelf" in job[0]["kiln.py"] else parent)(job), known


def archive(changes, known):
    """What the recount reads from the sealed files about the same changes."""
    return {
        cid: known[cid]
        | dict(
            population=made.population,
            labels={d: v for d, v in known[cid]["labels"].items() if d != "adjudicated"},
            direct=set(made.source["direct"]),
            kinds=made.source["kinds"],
            held=set(made.source["protected"]),
            gone=set(made.inputs["withdrawn"]),
            facts=facts(made),
            orders=made.orders,
        )
        for cid, made in changes.items()
    }


def facts(made):
    found = dict(reach={}, avoid={})
    for sid, claim in made.former.items():
        if claim["record"]:
            found[claim["record"]["claim"]][sid] = claim["record"]["tier"]
    return found


# Scope


@pytest.mark.parametrize(
    "text, found",
    [
        ("class A(type): ...", ["A"]),
        ("import abc\nclass A(abc.ABCMeta): ...", ["A"]),
        ("from abc import ABCMeta as Root\nclass A(Root): ...", ["A"]),
        ("class A(B, metaclass=C): ...", ["A"]),
        ("def f():\n    class A(metaclass=C): ...", ["A"]),
        ("class A(type(b)): ...", []),
        ("class A(ABC): ...\nmetaclass = type", []),
        ("class A(type:", []),
    ],
)
def test_the_scope_is_a_feature_of_the_source(e, text, found):
    assert e.metaclasses({"a.py": text, "notes.txt": "class A(type): ..."}) == [
        f"a.py::{name}" for name in found
    ]


# Decisions


def test_new_proofs_add_and_withdraw_tests(e):
    former = dict(quiet=still(), stays=still(), far=still(), away=still())
    fresh = dict(quiet=proof("avoid", "quiet"), far=proof("reach", "far", "conditional"))
    fresh["away"] = proof("reach", "away")
    found, compared = one(e, former, fresh, selected=["quiet", "stays"])
    orders = {arm: names(order) for arm, order in found["orders"].items()}
    assert orders["parent"] == ["quiet", "stays"]
    assert orders["additions"] == ["quiet", "stays", "away", "far"]
    assert orders["cuts"] == ["stays"]
    assert orders["combined"] == ["stays", "away", "far"]
    assert orders["combined-ranking"] == ["away", "far", "stays"]
    assert orders["unconditional"] == ["stays", "away"]
    assert found["sealed"]["orders"]["combined"] == ids("quiet", "stays")
    assert compared["rows"] == [] and compared["proofs"] == 0


def test_a_parent_proof_survives_and_the_comparison_names_it(e):
    former = dict(arrives=proof("reach", "arrives"), quiet=proof("avoid", "quiet"), open=still())
    fresh = dict(arrives=still("step limit"), quiet=still("step limit", "paths"))
    found, compared = one(e, former, fresh)
    assert found["orders"] == found["sealed"]["orders"]
    assert names(found["orders"]["cuts"]) == ["arrives", "open"]
    assert found["claims"] == {}
    assert [[row[key] for key in ("what", "claim", "reason")] for row in compared["rows"]] == [
        ["lost", "reach", "reach: step limit"],
        ["lost", "avoid", "paths: step limit"],
    ]
    assert e.checks(dict(change=found))["lost proofs"] == []
    fresh["quiet"] = proof("avoid", "quiet", refused="disagrees: x")
    fresh["arrives"] = proof("reach", "arrives", "conditional")
    again, compared = one(e, former, fresh)
    assert again["orders"] == found["orders"]
    assert [[row[key] for key in ("what", "claim", "reason")] for row in compared["rows"]] == [
        ["record", "reach", "confirmed to conditional, other tier"],
        ["lost", "avoid", "disagrees: x"],
    ]


@pytest.mark.parametrize(
    "former, fresh",
    [
        (proof("reach", "pot"), proof("avoid", "pot")),
        (proof("avoid", "pot"), proof("reach", "pot")),
        (proof("reach", "pot", refused="disagrees: x"), proof("avoid", "pot")),
        (proof("avoid", "pot"), proof("reach", "pot", refused="disagrees: x")),
        (still("a reach proof and an avoidance proof both hold", "paths"), proof("avoid", "pot")),
    ],
)
def test_two_proofs_that_contradict_each_other_are_both_unused(e, former, fresh):
    found, _ = one(e, dict(pot=former, open=still()), dict(pot=fresh))
    assert all(sorted(names(order)) == ["open", "pot"] for order in found["orders"].values())
    assert found["reach"] == found["avoid"] == {} and found["claims"] == {}
    assert found["outcomes"][ids("pot")[0]]["now"]["open"] == e.BOTH
    # That is a rule of the contract. It is counted as a conflict and not as a lost proof.
    result = e.checks(dict(change=found))
    assert result["lost proofs"] == [] and bool(result["conflicts"]) == (former["open"] != e.BOTH)


def test_a_protected_test_stays_despite_a_new_proof(e):
    former = dict(kept=still(), quiet=still())
    fresh = dict(kept=proof("avoid", "kept"), quiet=proof("avoid", "quiet"))
    found, _ = one(e, former, fresh, held=["kept"])
    assert names(found["orders"]["cuts"]) == ["kept"]
    assert found["outcomes"][ids("kept")[0]]["now"]["outcome"] == "protected"
    assert e.checks(dict(change=found))["protected"] == []
    found["orders"]["cuts"] = []
    assert e.checks(dict(change=found))["protected"] == [["change", "cuts", ids("kept")[0]]]


def test_a_refused_proof_changes_no_order(e):
    fresh = dict(quiet=proof("avoid", "quiet", refused="disagrees: another route"))
    found, _ = one(e, dict(quiet=still()), fresh)
    assert found["orders"] == found["sealed"]["orders"] and found["claims"] == {}
    row = ["change", "avoid", ids("quiet")[0], "disagrees: another route"]
    assert e.checks(dict(change=found))["refused"] == [row]


def test_a_change_without_a_metaclass_keeps_every_answer(e):
    made = change(e, ["quiet"], dict(quiet=still("no arrival")), code=PLAIN)

    def never(job):
        raise AssertionError("Nobody has to ask")

    cases, compared = e.predict(dict(change=made), never)
    assert cases["change"]["orders"] == made.orders and "claims" not in cases["change"]
    assert compared == dict(changes=0, metaclass=0, tests=0, proofs=0, reasons=0, rows=[])
    other = answers(dict(quiet=still("another reason")))
    assert e.predict(dict(change=made), other, everything=True)[1]["reasons"] == 1
    other = answers(dict(quiet=proof("avoid", "quiet")))
    again, compared = e.predict(dict(change=made), other, everything=True)
    assert again == cases
    row = dict(case="change", id=ids("quiet")[0], what="added", claim="avoid")
    assert compared["rows"] == [row | dict(reason="reach: no arrival")]


def test_a_sealed_order_that_cannot_be_rebuilt_stops_the_run(e):
    made = change(e, ["quiet"], dict(quiet=still()))
    made = made._replace(orders=made.orders | dict(cuts=[]))
    with pytest.raises(ValueError, match="sealed cuts order"):
        e.predict(dict(change=made), answers(dict(quiet=still())))


# Parents and runs


@pytest.mark.parametrize("content", [None, b"{}\n"])
def test_a_missing_or_changed_parent_report_fails(e, monkeypatch, tmp_path, content):
    path = tmp_path / "path-closure.json"
    if content is not None:
        path.write_bytes(content)
    monkeypatch.setattr(e.closure, "OUTPUT", path)
    with pytest.raises((OSError, ValueError)):
        e.history(None, False)


def test_a_missing_part_of_the_method_refuses(e, monkeypatch):
    monkeypatch.setitem(sys.modules, "scripts.metaclass_run", None)
    monkeypatch.delattr("scripts.metaclass_run", raising=False)
    with pytest.raises(RuntimeError, match="missing"):
        e.method()


def test_a_receipt_is_never_replaced(e, monkeypatch, tmp_path):
    monkeypatch.setattr(e, "DATA", tmp_path)
    with pytest.raises(ValueError, match="No receipt"):
        e.main(["--verify"])
    (tmp_path / "receipt.json").write_text("{}")
    with pytest.raises(ValueError, match="never replaced"):
        e.main(["--receipt"])
    assert (tmp_path / "receipt.json").read_text() == "{}"


@pytest.fixture
def small(e, monkeypatch, tmp_path):
    """The command over the authored changes, with its files in a temporary folder."""
    changes, ask, known = study(e)
    runs = []

    def replay(wanted, *, spread, everything, reverse):
        runs.append(everything)
        cases, compared = e.predict(changes, ask, everything=everything, reverse=reverse)
        return e.assemble(cases, known, dict(first="a" * 64)), e.labelled(compared, known)

    monkeypatch.setattr(e, "DATA", tmp_path)
    monkeypatch.setattr(e, "OUTPUT", tmp_path / "report.json")
    monkeypatch.setattr(e, "DRAFT", tmp_path / "draft.json")
    monkeypatch.setattr(e, "replay", replay)
    monkeypatch.setattr(e, "method", lambda: None)
    monkeypatch.setattr(e, "program", lambda: dict(files={}, closure="b" * 64))
    return tmp_path, changes, known, runs


def test_integration_only_changes_the_parent_code_digest(e):
    """The original experiment preceded the path-closure crash fix in PR #187."""
    original = (e.DATA / "first-receipt.json").read_bytes()
    assert sha256(original).hexdigest() == (
        "b28a49e869cb3d8dc85578e556d557b86bcbf43092a99ff369db5f0e20792ad5"
    )
    first = json.loads(original)
    integrated = json.loads((e.DATA / "pre-31216-receipt.json").read_bytes())
    first["program"]["closure"] = "99079deabca447fa25687e41be6ab2d2781217d1085b55c408eeb1dee9786635"
    assert integrated == first


def test_a_sealed_result_is_compared_and_a_changed_one_fails(e, small):
    folder, _, known, runs = small
    e.main(["--receipt"])
    seal = json.loads((folder / "receipt.json").read_bytes())
    assert runs == [True] and seal["regression"]["changes"] == 4
    assert seal["regression"]["proofs"] == 4 and seal["regression"]["rows"] == []
    assert seal["checks"]["protected"] == 0 and len(seal["proofs"]) == 6
    raw = (folder / "report.json").read_bytes()
    e.main(["--verify"])
    e.main(["--verify", "--all", "--reverse"])
    assert runs == [True, False, True] and (folder / "report.json").read_bytes() == raw
    sid = ids("far")[0]
    known["clay"]["labels"]["first"][sid] = "unaffected"
    with pytest.raises(ValueError, match="drift in proofs, sha256, totals"):
        e.main(["--verify"])


def test_a_departure_is_sealed_with_its_label_and_a_moving_program_is_not(e, small, monkeypatch):
    folder, changes, *_ = small
    codes = iter("ab")
    monkeypatch.setattr(e, "program", lambda: dict(closure=next(codes)))
    with pytest.raises(ValueError, match="changed while it ran"):
        e.main(["--receipt"])
    assert not (folder / "receipt.json").exists() and not (folder / "report.json").exists()
    monkeypatch.setattr(e, "program", lambda: dict(closure="c"))
    sid = ids("arrives")[0]
    changes["wheel"].former[sid] = other = proof("reach", "arrives")
    other["record"]["assumptions"] = [["dependency", "pytest"]]
    e.main(["--receipt"])
    (row,) = json.loads((folder / "receipt.json").read_bytes())["regression"]["rows"]
    assert (row["case"], row["id"], row["what"]) == ("wheel", sid, "record")
    assert row["label"] == "affected" and row["reason"] == "other assumptions"


def test_labels_change_no_order(e):
    changes, ask, known = study(e)
    cases, _ = e.predict(changes, ask)
    report = e.assemble(cases, known, {})
    other, draw = deepcopy(known), random.Random(5)
    for row in other.values():
        for labels in row["labels"].values():
            values = [*labels.values(), "uncertain"]
            labels |= {sid: draw.choice(values) for sid in labels}
    again = e.assemble(e.predict(changes, ask)[0], other, {})
    assert again["cases"] == report["cases"] and again["predictions"] == report["predictions"]
    assert again["populations"] != report["populations"]


def test_reversed_inputs_give_the_same_bytes(e):
    changes, ask, known = study(e)
    turned = {
        cid: made._replace(
            base=dict(reversed(made.base.items())), head=dict(reversed(made.head.items()))
        )
        for cid, made in reversed(changes.items())
    }
    first = e.predict(changes, ask, everything=True)
    second = e.predict(turned, ask, everything=True, reverse=True)
    left, right = (e.serialize(e.assemble(cases, known, {})) for cases, _ in (first, second))
    assert left == right and first[1] == second[1]


# Judgment


def test_the_report_counts_what_moved(e):
    changes, ask, known = study(e)
    report = e.assemble(e.predict(changes, ask)[0], known, {})
    assert report["populations"].keys() == {"panel", "history", "vantage"}
    totals = report["populations"]["vantage"]["totals"]["unchanged"]["all"]
    old, new = totals["sealed combined"], totals["combined"]
    # The parents already add `arrives` to slip. In clay `far` enters and `quiet` leaves.
    assert [old[key] for key in ("tp", "fp", "fn", "tn")] == [2, 3, 1, 0]
    assert [new[key] for key in ("tp", "fp", "fn", "tn")] == [3, 2, 0, 1]
    move = report["populations"]["vantage"]["moves"]["combined"]["unchanged"]["all"]
    assert move["helped"] == ["studio/clay"] and move["harmed"] == []
    effects = {(row["case"], names([row["id"]])[0]): row["effect"] for row in report["proofs"]}
    assert effects["clay", "far"] == "added" and effects["clay", "quiet"] == "withdrawn"
    assert effects["clay", "kept"] == ""
    (left,) = [row for row in report["remaining"] if row["case"] == "clay"]
    assert names([left["id"]]) == ["kept"] and left["selected"] and not left["metaclass"]
    assert {name: rows for name, rows in report["checks"].items() if rows} == {}


def test_the_recount_agrees_and_finds_changed_reports(e, recount):
    changes, ask, known = study(e)
    raw = e.serialize(e.assemble(e.predict(changes, ask)[0], known, {}))
    counted = recount.audit(json.loads(raw), archive(changes, known))
    assert counted["changes"] == 4 and counted["proofs"] == 6

    def order(report):
        report["cases"]["clay"]["orders"]["combined"].reverse()

    def dropped(report):
        report["cases"]["clay"]["claims"].popitem()

    def amount(report):
        report["populations"]["history"]["totals"]["unchanged"]["3"]["cuts"]["tp"] += 1

    def moved(report):
        report["populations"]["vantage"]["moves"]["cuts"]["unchanged"]["all"]["helped"] = []

    def interval(report):
        row = report["differences"]["cuts"]["unchanged"]["parent"]
        row["bootstrap"]["difference"]["precision"]["high"] = 1.0

    def label(report):
        report["proofs"][0]["labels"]["first"] = "uncertain"

    def excuse(report):
        report["remaining"].pop()

    def protection(report):
        report["cases"]["clay"]["protected"] = []

    for damage in (order, dropped, amount, moved, interval, label, excuse, protection):
        broken = json.loads(raw)
        damage(broken)
        with pytest.raises((KeyError, ValueError)):
            recount.audit(broken, archive(changes, known))


def test_inherited_slot_repair_preserves_the_measurement(e):
    raw = (e.DATA / "pre-31216-receipt.json").read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "0e2d828ef2f11f99217e29e78ed06fc10770827208a8932e3243730e65d40dec"
    )
    prior = json.loads(raw)
    code = e.program()
    name = "scripts/metaclass_avoid_check_machine.py"
    prior["program"]["files"][name] = code["files"][name]
    prior["program"]["closure"] = code["closure"]
    assert json.loads((e.DATA / "receipt.json").read_bytes()) == prior

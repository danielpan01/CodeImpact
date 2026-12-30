"""Authored changes with a stand-in producer and checker. Names say what the stand-ins answer."""

import json
import random
import sys
from copy import deepcopy
from hashlib import sha1, sha256
from itertools import product
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import canonical_hash

ROOT = Path(__file__).resolve().parents[1]
T = "test_harbor.py"
APP = (
    "def toll(boats, night=False):\n    if night:\n        return boats * RATE\n    return boats\n"
)
KEPT = [["meridian", "configuration", "open suite"]]
CUTS = ("1", "3", "5", "10", "all")
POOLS = ("whole_head", "unchanged")
RUNNERS = dict(
    supported=[{}, {}],
    unsupported=[{"pytest.ini": "[pytest]\naddopts = --strange\n"}] * 2,
    changed=[{"pytest.ini": f"[pytest]\npython_files = {n}_*.py\n"} for n in ("check", "spec")],
)


@pytest.fixture(scope="module", autouse=True)
def local_scripts():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        yield


@pytest.fixture
def e():
    from scripts import evaluate_path_closure

    return evaluate_path_closure


@pytest.fixture
def recount():
    from scripts import recount_path_closure

    return recount_path_closure


# Stand-ins. A worker process imports them from this file by name.


def stand_in(pair, path, name):
    """A verdict from the name alone. Without a word about an open obligation it is complete."""
    from scripts.operation_bypass import Verdict

    verdict = Verdict(rows=[1, 1], scripts=[1, 1])
    if "open" in name:
        verdict.fail("callbacks", "changed name RATE through toll via json.dumps")
        verdict.fail("plugins", "tide-watch")
    elif "limit" in name:
        verdict.fail("paths", "script limit")
    elif "arrives" in name or "maybe" in name:
        verdict.fail("paths", "reached harbor.py::toll#1")
    elif "broken" in name:
        raise KeyError(name)
    elif "dependency" in name:
        verdict.assumed["dependency", "attrs"] = None
    elif "isolated" in name:
        verdict.assumed["external", "json.dumps"] = None
    if "enters" in name:
        verdict.entered[1].add(("harbor.py", "toll"))
    if "unloaded" not in name:
        verdict.loaded[0].add("harbor.py")
    return verdict


def refuse_quietly(pair, path, name):
    return stand_in(pair, path, "open" if "refused" in name else name)


def reader(base, head, record):
    assert record["claim"] == "avoid" and record["base"].keys() == record["head"].keys()
    return "disagrees: another route is open" if "refused" in record["test"] else None


def accept(base, head, record):
    return None


# Authored changes


def ids(*names):
    return [f"{T}::test_{name}" for name in names]


def names(order):
    return [sid.partition("::test_")[2] for sid in order]


def listing(texts, extra=()):
    """The complete tree behind these texts."""
    tree = []
    for path, text in texts.items():
        raw = text.encode()
        blob = sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        tree.append(dict(path=path, type="blob", mode="100644", size=len(raw), sha=blob))
    return dict(truncated=False, tree=[*tree, *extra])


def settings(status):
    if status == "missing":
        return dict(base=None, head=None)
    texts = zip(("base", "head"), RUNNERS[status], strict=True)
    return {side: dict(texts=given, tree=listing(given)) for side, given in texts}


def case(
    names, *, kinds=None, direct=(), held=(), status="supported", gone=(), alone=False, **later
):
    """One change: its two snapshots and what inference may know about it."""
    from scripts.operation_record import SIDES, digest

    tests = ids(*names)
    body = "".join(f"\n\ndef test_{name}():\n    assert toll(1) == 1\n" for name in names)
    pair = tuple(
        {"harbor.py": APP.replace("RATE", rate), T: "from harbor import toll\n" + body}
        for rate in "23"
    )
    reach = {ids(name)[0]: tier for name, tier in later.get("reach", {}).items()}
    change = dict(
        order=tests,
        kinds=dict(zip(tests, kinds or ["conservative"] * len(tests), strict=True)),
        direct=ids(*direct),
        held={sid: KEPT for sid in ids(*held)},
        gone=ids(*gone),
        changes=["harbor.py::toll"],
        reach=None,
    )
    if not alone:
        sides = {side: dict(source=digest(files)) for side, files in zip(SIDES, pair, strict=True)}
        change |= dict(
            reach={s: dict(claim="reach", test=s, tier=t, **sides) for s, t in reach.items()},
            mechanism=dict.fromkeys(reach, "entry"),
            added=ids(*later.get("added", ())),
            asked={sid: "no arrival" for sid in ids(*later.get("asked", ()))},
            refused=ids(*later.get("refused", ())),
        )
        change["asked"] |= dict.fromkeys(change["refused"], "disagrees: other callee")
    return pair, change | dict(settings=settings(status))


def frame(change, *, uncertain=(), affected=(), missed=(), **more):
    """What only the scores may know about the same change."""
    given = dict.fromkeys([*change["order"], *change["direct"], *change["gone"]], "unaffected")
    given |= dict.fromkeys(change.get("asked", ()), "unaffected")
    given |= dict.fromkeys([*change.get("added", ()), *ids(*affected, *missed)], "affected")
    given |= dict.fromkeys(ids(*uncertain), "uncertain")
    return dict(
        repository=more.get("repository", "pier/tolls"),
        population=more.get("population", "general"),
        panel=more.get("panel", False),
        labels=given,
        references=more.get("references", {}),
    )


def mixed():
    """Three projects. One is an authored example and one belongs to the panel."""
    one = case(
        "edited open closed limit isolated dependency closed_refused arrives".split(),
        kinds="direct resolved".split() + ["conservative"] * 6,
        direct=["edited"],
        reach=dict(arrives="confirmed", new="confirmed"),
        added=["new"],
    )
    two = case(["closed", "arrives", "closed_kept"], held=["closed_kept"])
    three = case(["closed", "open"], status="missing")
    frames = dict(
        one=frame(one[1], affected=["edited", "arrives"], uncertain=["open"], missed=["lost"]),
        two=frame(two[1], affected=["arrives"], repository="b/b", panel=True),
        three=frame(three[1], affected=["open"], repository="examples", population="authored"),
    )
    return dict(one=one, two=two, three=three), frames


def predict(e, one, **how):
    return e.predict(dict(change=one), **dict(clear=stand_in, check=reader) | how)["change"]


def whole(e, cases, frames, **how):
    found = e.predict(cases, **dict(clear=stand_in, check=reader) | how)
    late = all(change["reach"] is not None for _, change in cases.values())
    parents = dict(runner="a" * 64, reach="b" * 64 if late else None)
    return e.assemble(found, {cid: frames[cid] for cid in found}, parents, ["twin"])


# Outcomes and arms


def test_each_selected_test_gets_one_outcome(e):
    order = "edited arrives open limit closed_refused closed_kept closed broken".split()
    reach = dict(arrives="confirmed")
    found = predict(e, case(order, direct=["edited"], held=["closed_kept"], reach=reach))
    rows = {names([sid])[0]: row for sid, row in found["rows"].items()}
    outcomes = dict(
        edited="edited",
        arrives="reached",
        open="unproved",
        limit="exhausted",
        closed_refused="rejected",
        closed_kept="protected",
        closed="avoided",
        broken="unproved",
    )
    assert {name: row["outcome"] for name, row in rows.items()} == outcomes
    assert {*outcomes.values(), "settings", "unavailable"} == set(e.OUTCOMES)
    assert [row["rank"] for row in rows.values()] == list(range(1, 9))
    assert rows["open"]["open"] == [
        ["callbacks", "changed name RATE through toll via json.dumps"],
        ["plugins", "tide-watch"],
    ]
    assert rows["limit"]["open"] == [["paths", "script limit"]]
    assert rows["broken"]["open"] == [["paths", "internal KeyError"]]
    assert rows["closed"]["tier"] == "closed" and rows["closed"]["open"] == []
    assert rows["edited"]["open"] == [] and "tier" not in rows["edited"]
    assert ids("edited")[0] not in found["records"]


def test_a_protected_test_keeps_its_place_despite_a_valid_proof(e):
    found = predict(e, case(["closed", "closed_kept"], held=["closed_kept"]))
    kept = ids("closed_kept")[0]
    assert found["rows"][kept]["outcome"] == "protected"
    assert found["rows"][kept]["tier"] == "closed" and found["held"] == {kept: KEPT}
    assert {arm for arm in e.ARMS if kept not in found["orders"][arm]} == {"protected-cuts"}
    assert names(found["orders"]["cuts"]) == ["closed_kept"]


@pytest.mark.parametrize(
    "status, arms", [("missing", {"uncaptured-cuts"}), ("unsupported", set()), ("changed", set())]
)
def test_a_cut_needs_supported_and_equal_settings(e, status, arms):
    found = predict(e, case(["isolated", "open"], status=status))
    sid = ids("isolated")[0]
    row, given = found["rows"][sid], found["settings"]
    assert given["status"] == status and row["outcome"] == "settings" and row["tier"] == "isolated"
    assert row["holds"] == [["settings", f"{status}: {given['reason']}"]]
    assert {arm for arm in e.ARMS if sid not in found["orders"][arm]} == arms


def test_a_diagnostic_arm_lifts_one_condition_only(e):
    order = ["closed", "closed_kept"]
    found = predict(e, case(order, held=["closed_kept"], status="missing"))
    assert names(found["orders"]["uncaptured-cuts"]) == ["closed_kept"]
    assert names(found["orders"]["protected-cuts"]) == order
    assert names(found["orders"]["cuts"]) == order


def test_a_rejected_proof_restores_category_and_rank(e):
    order = ["closed", "limit", "closed_refused", "closed_b", "open"]
    one = case(order, kinds="conservative resolved mixed resolved conservative".split())
    found, back = predict(e, one), ids("closed_refused")[0]
    row = found["rows"][back]
    assert row["outcome"] == "rejected" and row["refused"] == "disagrees: another route is open"
    assert (row["category"], row["rank"]) == ("mixed", 3)
    assert names(found["orders"]["cuts"]) == ["limit", "closed_refused", "open"]
    # Without that proposal every arm is the same, byte for byte.
    silent = predict(e, one, clear=refuse_quietly)
    assert silent["orders"] == found["orders"]
    assert back in found["records"] and back not in silent["records"]
    report = whole(e, dict(change=one), dict(change=frame(one[1])))
    assert report["restored"] == {"change": {back: [3, "mixed", row["refused"]]}}


def test_two_proofs_that_contradict_each_other_are_both_dropped(e):
    one = case(["closed", "isolated"], reach=dict(closed="conditional"))
    found, sid = predict(e, one), ids("closed")[0]
    assert found["rows"][sid]["outcome"] == "unproved"
    assert found["rows"][sid]["open"] == [["paths", e.CONFLICT]]
    assert all(sid in order for order in found["orders"].values())
    assert found["facts"]["reach"] == {} and sid in found["records"]
    gate = whole(e, dict(change=one), dict(change=frame(one[1])))["gate"]
    assert gate["cuts"]["consistent"] == dict(status="fail", found=[["change", sid]])


def test_a_refused_reach_proof_still_contradicts_a_cut(e, recount):
    """Two producer proofs disagree here, whichever of them a checker accepts."""
    one = case(["closed", "closed_b", "open"], refused=["closed", "open"], asked=["other"])
    found, (sid, _, still) = predict(e, one), ids("closed", "closed_b", "open")
    assert found["rows"][sid]["outcome"] == "unproved"
    assert found["rows"][sid]["open"] == [["paths", e.CONFLICT]]
    assert found["orders"]["cuts"] == [sid, still] == found["orders"]["uncaptured-cuts"]
    assert found["rows"][still]["open"][0][0] == "callbacks"
    cases, frames = dict(change=one), dict(change=frame(one[1]))
    report = whole(e, cases, frames)
    assert report["gate"]["cuts"]["consistent"]["found"] == [["change", sid]]
    assert recount.audit(report, e.facts(report), *archive(cases, frames))["selected"] == 3
    frozen, steps, later = archive(cases, frames)
    later["change"]["rejected"] = {}
    with pytest.raises(ValueError):
        recount.audit(report, e.facts(report), frozen, steps, later)


def test_a_crashed_avoidance_search_cannot_promote_a_reach_claim(e, recount):
    one = case(["open", "broken", "arrives"], reach=dict(broken="confirmed", arrives="confirmed"))
    cases, frames = dict(change=one), dict(change=frame(one[1]))
    report = whole(e, cases, frames)
    found = report["cases"]["change"]
    first, broken, valid = ids("open", "broken", "arrives")
    assert found["rows"][broken] == dict(
        rank=2, category="conservative", outcome="unproved", open=[["paths", "internal KeyError"]]
    )
    assert found["facts"]["reach"] == {valid: "confirmed"}
    assert found["facts"]["open"][broken] == ["paths", "internal KeyError"]
    assert found["orders"]["combined"] == [first, broken, valid]
    assert found["orders"]["ranking"] == [valid, first, broken]
    assert recount.audit(report, e.facts(report), *archive(cases, frames))["selected"] == 3
    found["rows"][broken].update(outcome="reached", tier="confirmed")
    with pytest.raises(ValueError):
        recount.audit(report, e.facts(report), *archive(cases, frames))


def test_a_crashed_reach_search_keeps_the_test(e, recount):
    """Nobody knows whether a second proof exists. The shared arm builder has the same rule."""
    one = case(["closed", "closed_b", "open"], asked=["closed", "closed_b", "open"])
    sid, other, still = ids("closed", "closed_b", "open")
    one[1]["asked"] |= {sid: "internal KeyError", still: "internal KeyError"}
    cases, frames = dict(change=one), dict(change=frame(one[1]))
    report = whole(e, cases, frames)
    found = report["cases"]["change"]
    assert found["rows"][sid] == dict(
        rank=1, category="conservative", outcome="unproved", open=[["reach", "internal KeyError"]]
    )
    assert found["orders"]["cuts"] == [sid, still] and sid in found["records"]
    # The crash alone would keep this one as well, so it stands before the other open obligations.
    kinds = [name for name, _ in found["rows"][still]["open"]]
    assert kinds == ["reach", "callbacks", "plugins"]
    assert found["facts"]["open"][still] == ["reach", "internal KeyError"]
    # Nothing contradicts anything here. The search only broke off.
    assert report["gate"]["cuts"]["consistent"]["status"] == "pass"
    assert recount.audit(report, e.facts(report), *archive(cases, frames))["selected"] == 3
    for test in (sid, still):
        frozen, steps, later = archive(cases, frames)
        later["change"]["outcomes"][test]["reason"] = "no arrival"
        with pytest.raises(ValueError):
            recount.audit(report, e.facts(report), frozen, steps, later)


@pytest.mark.parametrize("second", ["", "    assert sorted([1], key=lambda n: toll(n, True))\n"])
def test_a_crash_ends_as_in_the_shared_arm_builder(e, monkeypatch, second):
    from scripts import operation_arms
    from scripts.operation_harness import worlds

    def broken(*given):
        raise KeyError("defect")

    monkeypatch.setattr(operation_arms, "prove", broken)
    pair, sid = routes(second), ids("pass")[0]
    record, _, still = operation_arms.attempt(worlds(*pair), ("a", "b"), sid, True)
    assert record is None and still[0] == ["reach", "internal KeyError"]
    change = case(["pass"], asked=["pass"])[1]
    change["asked"][sid] = still[0][1]
    row = e.predict(dict(change=(pair, change)), check=accept)["change"]["rows"][sid]
    assert row["outcome"] == "unproved" and row["open"] == still


def test_order_of_every_arm(e):
    order = "arrives open closed isolated edited limit maybe".split()
    kinds = "conservative resolved conservative conservative direct mixed conservative".split()
    reach = dict(arrives="confirmed", maybe="conditional", x="confirmed", b="conditional")
    found = predict(e, case(order, kinds=kinds, direct=["edited"], reach=reach, added=["b", "x"]))
    rest = "arrives open edited limit maybe".split()
    assert {arm: names(found["orders"][arm]) for arm in e.ARMS} == {
        "parent": order,
        "additions": [*order, "b", "x"],
        "cuts": rest,
        "combined": [*rest, "b", "x"],
        "closed-cuts": "arrives open isolated edited limit maybe".split(),
        "ranking": "edited arrives maybe open closed isolated limit".split(),
        "uncaptured-cuts": rest,
        "protected-cuts": rest,
    }


def test_ranking_moves_tests_but_keeps_membership(e):
    order = "open limit arrives closed edited maybe".split()
    kinds = "unavailable lifecycle mixed resolved conservative conservative".split()
    reach = dict(arrives="confirmed", maybe="conditional")
    found = predict(e, case(order, kinds=kinds, direct=["edited"], reach=reach))
    assert found["orders"]["parent"] == ids(*order)
    assert names(found["orders"]["ranking"]) == "edited arrives maybe limit closed open".split()


def test_arms_without_the_second_base_are_unavailable(e):
    one = case(["closed", "arrives"], alone=True)
    found = predict(e, one)
    assert {arm for arm, order in found["orders"].items() if order is None} == set(e.LATE)
    assert names(found["orders"]["cuts"]) == ["arrives"]
    assert found["rows"][ids("arrives")[0]]["outcome"] == "unproved"
    report = whole(e, dict(change=one), dict(change=frame(one[1])))
    assert report["gate"]["ranking"] is None and report["gate"]["cuts"] is not None
    assert "ranking" not in report["totals"]["history"]["unchanged"]["all"]
    with pytest.raises(ValueError, match="milestone 95"):
        e.receipt(report)


# The real producer on small programs


def routes(second):
    """The first call leaves before the edit. The second line may be another way to it."""
    use = "from harbor import toll\n\n\ndef test_pass():\n    assert toll(2) == 2\n" + second
    return tuple({"harbor.py": APP.replace("RATE", rate), T: use} for rate in "23")


@pytest.mark.parametrize(
    "second, outcome",
    [
        ("", "avoided"),
        ("    assert toll(4) == 4\n", "avoided"),
        ("    assert [toll(2, night=True)]\n", "unproved"),
        ("    assert sorted([1], key=lambda n: toll(n, True))\n", "unproved"),
    ],
)
def test_a_second_route_keeps_the_test(e, second, outcome):
    one, sid = (routes(second), case(["pass"])[1]), ids("pass")[0]
    found = e.predict(dict(change=one), check=accept)["change"]
    assert found["rows"][sid]["outcome"] == outcome
    assert (sid in found["orders"]["cuts"]) == (outcome == "unproved")
    if outcome == "avoided":
        assert found["rows"][sid]["route"] == "early-exit"
        assert found["records"][sid]["tier"] == "closed"


# For each way past the edit: the files, a test that takes it and two near misses that arrive.
CONTROLS = {
    "early-exit": (
        {"harbor.py": APP},
        "from harbor import toll\n",
        "assert toll(2) == 2",
        "assert toll(2, night=True)",
        "assert sorted([1], key=lambda n: toll(n, True))",
    ),
    "uncalled": (
        {
            "harbor.py": APP + "\n\ndef berth(boats):\n    return boats + 1\n"
            "\n\ndef quay(boats):\n    return toll(boats, True)\n\n\nPRICES = {'night': toll}\n"
        },
        "from harbor import PRICES, berth, quay\n",
        "assert berth(1) == 2",
        "assert quay(1)",
        "assert PRICES['night'](1, True)",
    ),
    "unloaded": (
        {
            "harbor.py": APP,
            "pier.py": "def berth(boats):\n    return boats + 1\n"
            "\n\ndef quay(boats):\n    from harbor import toll\n\n    return toll(boats, True)\n",
        },
        "import importlib\n\nfrom pier import berth, quay\n",
        "assert berth(1) == 2",
        "assert quay(1)",
        "assert importlib.import_module('harbor').toll(1, True)",
    ),
}


def test_every_route_has_controls(e):
    assert CONTROLS.keys() == set(e.ROUTES)


@pytest.mark.parametrize("way", CONTROLS)
def test_a_route_holds_for_one_program_and_not_for_two_near_misses(e, way):
    """The real producer and the real checker follow the first test past the edit."""
    files, head, *bodies = CONTROLS[way]
    given = ["past", "near", "nearer"]
    text = head + "".join(
        f"\n\ndef test_{name}():\n    {body}\n" for name, body in zip(given, bodies, strict=True)
    )
    pair = tuple(
        files | {"harbor.py": files["harbor.py"].replace("RATE", rate), T: text} for rate in "23"
    )
    found = e.predict(dict(change=(pair, case(given)[1])))["change"]
    yes, *no = ids(*given)
    assert found["proposed"] == {yes: way} and found["rows"][yes]["outcome"] == "avoided"
    assert found["orders"]["cuts"] == no
    assert [found["rows"][sid]["outcome"] for sid in no] == ["unproved"] * 2


def test_unusable_sources_are_unavailable(e):
    (base, head), change = case(["closed"])
    torn = predict(e, ((base, head | {"harbor.py": "def toll(:\n"}), change))
    moved = predict(e, (({"harbor.py": base["harbor.py"]}, head), change))
    for found, why in ((torn, "source does not parse"), (moved, "absent in one revision")):
        row = found["rows"][ids("closed")[0]]
        assert row["outcome"] == "unavailable" and why in row["open"][0][1]
        assert names(found["orders"]["cuts"]) == ["closed"]


@pytest.mark.parametrize(
    "name, route",
    [("closed_enters", "early-exit"), ("closed", "uncalled"), ("closed_unloaded", "unloaded")],
)
def test_route_of_a_cut(e, name, route):
    found, sid = predict(e, case([name])), ids(name)[0]
    assert found["rows"][sid]["route"] == route == found["facts"]["mechanism"][sid]


def used():
    """A complete proof of every route with every end, in one project and two authored examples."""
    one = case(
        "enters enters_refused closed unloaded_kept open".split(),
        held=["unloaded_kept"],
        reach=dict(closed="confirmed"),
    )
    two = case(["enters", "closed", "closed_refused"], asked=["closed"])
    two[1]["asked"][ids("closed")[0]] = "internal KeyError"
    three = case(["enters", "unloaded"], status="missing")
    four = case(["enters"])
    cases = dict(one=one, two=two, three=three, four=four)
    frames = {
        cid: frame(change, population="authored" if cid in ("three", "four") else "general")
        for cid, (_, change) in cases.items()
    }
    return cases, frames


def test_rules_count_proofs_answers_and_places(e, recount):
    """A refused or a cancelled record names its route as well. An open question has none."""
    cases, frames = used()
    report = json.loads(e.serialize(whole(e, cases, frames)))
    one, sids = report["cases"]["one"], ids("enters", "enters_refused", "closed", "unloaded_kept")
    assert one["proposed"] == dict(
        zip(sids, ["early-exit", "early-exit", "uncalled", "unloaded"], strict=True)
    )
    assert "route" not in one["rows"][sids[1]] and "route" not in one["rows"][sids[2]]
    keys = "proposed accepted refused cancelled kept withdrawn projects authored".split()
    assert report["rules"] == {
        "early-exit": dict(zip(keys, (5, 4, 1, 0, 1, 3, 1, 2), strict=True)),
        "uncalled": dict(zip(keys, (3, 0, 1, 2, 0, 0, 0, 0), strict=True)),
        "unloaded": dict(zip(keys, (2, 2, 0, 0, 2, 0, 1, 1), strict=True)),
    }
    for row in report["rules"].values():
        assert row["proposed"] == row["accepted"] + row["refused"] + row["cancelled"]
        assert row["accepted"] == row["kept"] + row["withdrawn"]
    assert recount.audit(report, e.facts(report), *archive(cases, frames))
    rows = rows_of(recount.tables(report, archive(cases, frames)[0])["rules"])
    assert rows == [
        ["`early-exit`", "5", "4", "1", "0", "1", "3", "1", "2"],
        ["`uncalled`", "3", "0", "1", "2", "0", "0", "0", "0"],
        ["`unloaded`", "2", "2", "0", "0", "2", "0", "1", "1"],
    ]


# The checker


def test_a_missing_checker_stops_the_study(e, monkeypatch):
    import scripts

    monkeypatch.delattr(scripts, "avoid_check", raising=False)
    monkeypatch.setitem(sys.modules, "scripts.avoid_check", None)
    with pytest.raises(RuntimeError, match="checker is missing"):
        predict(e, case(["closed"]), check=None)
    monkeypatch.setattr(e, "replay", lambda *_, **__: pytest.fail("evaluated without a checker"))
    with pytest.raises(RuntimeError, match="checker is missing"):
        e.main(["--cases"])


@pytest.mark.parametrize("answer", ["", False, True, 0, "fine", "accepted"])
def test_only_none_accepts(e, answer):
    found = predict(e, case(["closed"]), check=lambda base, head, record: answer)
    assert found["rows"][ids("closed")[0]]["outcome"] == "rejected"
    assert names(found["orders"]["cuts"]) == ["closed"] and found["facts"]["avoid"] == {}


def test_a_crashing_checker_never_accepts(e):
    def crash(base, head, record):
        raise RecursionError("deep")

    found = predict(e, case(["closed"]), check=crash)
    row = found["rows"][ids("closed")[0]]
    assert row["outcome"] == "rejected" and row["refused"].startswith("undecided:")


def test_the_checker_reads_a_copy_of_the_saved_record(e):
    seen = []

    def keep(base, head, record):
        seen.append(deepcopy(record))
        record.clear()

    found = predict(e, case(["dependency"]), check=keep)
    assert seen == [found["records"][ids("dependency")[0]]] and seen[0]["tier"] == "dependency"


# Scores


def test_counts_reconcile_in_every_change(e):
    cases, frames = mixed()
    report = whole(e, cases, frames)
    sizes = {name: t["unchanged"]["all"]["cuts"]["cases"] for name, t in report["totals"].items()}
    assert sizes == {"history": 3, "previous_panel": 1, "real history": 2, "authored": 1}
    for pool, cut, arm in product(POOLS, CUTS, e.ARMS):
        total = dict.fromkeys(("tp", "fp", "fn", "tn", "uncertain_selected", "selected"), 0)
        for cid, found in report["cases"].items():
            labels = frames[cid]["labels"]
            if pool == "unchanged":
                labels = {s: v for s, v in labels.items() if s not in found["direct"]}
            picks = [s for s in found["orders"][arm] if s in labels]
            picks = picks if cut == "all" else picks[: int(cut)]
            values, every = [labels[s] for s in picks], list(labels.values())
            for label, hit, miss in (("affected", "tp", "fn"), ("unaffected", "fp", "tn")):
                total[hit] += values.count(label)
                total[miss] += every.count(label) - values.count(label)
            total["uncertain_selected"] += values.count("uncertain")
            total["selected"] += len(values)
        row = report["totals"]["history"][pool][cut][arm]
        assert {key: row[key] for key in total} == total
        assert total["tp"] + total["fp"] + total["uncertain_selected"] == total["selected"]
    table = report["accounting"]["history"]
    assert table["selected"] == 13 == sum(sum(v.values()) for v in table["outcomes"].values())
    asked = [v for name, v in table["outcomes"].items() if name not in ("edited", "reached")]
    assert sum(sum(v.values()) for v in table["blockers"].values()) == sum(map(total_of, asked))
    assert table["blockers"]["none"] == dict(unaffected=4)
    assert table["blockers"]["protected"] == table["blockers"]["settings"] == dict(unaffected=1)
    assert table["blockers"]["callbacks + plugins"] == dict(uncertain=1)
    assert table["blockers"]["callbacks + plugins + settings"] == dict(affected=1)
    assert table["open"] == dict(
        callbacks=dict(affected=1, uncertain=1), paths=dict(affected=1, unaffected=1)
    )


def total_of(counts):
    return sum(counts.values())


def test_removed_added_and_moved_ids(e):
    report = whole(e, *mixed())
    one, (a, b, c) = report["moves"]["one"], ids("closed", "isolated", "dependency")
    limit, refused, arrives, new = ids("limit", "closed_refused", "arrives", "new")
    assert one["cuts"]["withdrawn"] == {a: [3, "closed"], b: [5, "isolated"], c: [6, "dependency"]}
    assert one["cuts"]["moved"] == {limit: [4, 3], refused: [7, 4], arrives: [8, 5]}
    assert one["additions"]["added"] == {new: [9, "confirmed"]}
    assert one["combined"]["added"] == {new: [6, "confirmed"]}
    slots = one["cuts"]["slots"]["whole_head"]["3"]
    assert slots == dict(entered=[limit], displaced=[], removed=[a])
    slots = one["ranking"]["slots"]["whole_head"]["3"]
    assert slots == dict(entered=[arrives], displaced=[a], removed=[])
    assert one["ranking"]["withdrawn"] == {} and "parent" not in one
    assert report["moves"]["three"].keys() == {"uncaptured-cuts"}


def test_first_affected_rank(e):
    first = whole(e, *mixed())["first"]
    assert first["one"]["unchanged"] == {
        "parent": 7,
        "additions": 7,
        "cuts": 4,
        "combined": 4,
        "closed-cuts": 6,
        "ranking": 1,
        "uncaptured-cuts": 4,
        "protected-cuts": 4,
    }
    assert first["one"]["whole_head"]["cuts"] == 1
    assert first["three"]["unchanged"]["cuts"] == 2
    assert first["three"]["unchanged"]["uncaptured-cuts"] == 1


# The inherited gate


@pytest.mark.parametrize(
    "label, status", [("unaffected", "pass"), ("uncertain", "fail"), ("affected", "fail")]
)
def test_only_an_unaffected_pick_may_go(e, label, status):
    one, sid = case(["closed", "arrives"]), ids("closed")[0]
    given = frame(one[1], affected=["arrives"])
    given["labels"][sid] = label
    gate = whole(e, dict(change=one), dict(change=given))["gate"]
    lost = [] if status == "pass" else [["change", sid, label, "parent"]]
    assert gate["cuts"]["losses"] == dict(status=status, found=lost)
    assert gate["cuts"]["benefit"]["status"] == status
    assert gate["ranking"]["losses"]["status"] == "pass"


def test_gate_conditions(e):
    gate = whole(e, *mixed())["gate"]
    state = {arm: {name: row["status"] for name, row in rows.items()} for arm, rows in gate.items()}
    assert state.keys() == set(e.ARMS) - {"parent"}
    assert all(row.keys() == {*e.CONDITIONS, *e.ELSEWHERE} for row in state.values())
    assert {row[name] for row in state.values() for name in e.ELSEWHERE} == {"unavailable"}
    assert state["cuts"] == dict.fromkeys(e.CONDITIONS, "pass") | dict(
        dict.fromkeys(e.ELSEWHERE, "unavailable"), assumptions="fail"
    )
    # A diagnostic arm fails exactly where it lifts a condition.
    assert gate["uncaptured-cuts"]["obligations"]["found"] == [["three", ids("closed")[0]]]
    assert state["uncaptured-cuts"]["protected"] == "pass"
    assert gate["protected-cuts"]["protected"]["found"] == [["two", ids("closed_kept")[0]]]
    assert state["protected-cuts"]["obligations"] == "pass"
    assert gate["cuts"]["benefit"]["found"] == dict(affected=[], precision=["b/b", "pier/tolls"])
    assert gate["additions"]["benefit"]["found"] == dict(affected=["pier/tolls"], precision=[])
    assert state["additions"]["breadth"] == state["ranking"]["benefit"] == "fail"


def test_an_older_order_still_counts(e):
    one, (old, arrives, still) = case(["open", "arrives"]), ids("old", "arrives", "open")
    given = frame(one[1], affected=["arrives"], missed=["old"])
    given["references"] = dict(shipped={old: "resolved", arrives: "resolved", still: "mixed"})
    gate = whole(e, dict(change=one), dict(change=given))["gate"]["cuts"]
    assert gate["losses"]["found"] == [["change", old, "affected", "shipped"]]
    assert gate["budgets"]["found"][0] == ["change", "whole_head", "1", "shipped", 1, 0]
    assert gate["evidence"]["found"] == [["change", arrives, "shipped", "resolved", "conservative"]]


def test_a_withdrawn_test_cannot_return(e):
    one = case(["open"], gone=["back"], reach=dict(back="confirmed"))
    found = predict(e, one)
    assert names(found["orders"]["additions"]) == ["open"]
    assert found["facts"]["open"][ids("back")[0]][0] == "reach"


# Labels, processes and order


def words(value):
    if isinstance(value, dict):
        return set(value).union(*map(words, value.values()))
    if isinstance(value, list):
        return set().union(*map(words, value))
    return {value}


def test_no_label_reaches_a_prediction(e):
    cases, frames = mixed()
    plain, shuffled = whole(e, cases, frames), deepcopy(frames)
    for cid, given in shuffled.items():
        values = list(given["labels"].values())
        random.Random(cid).shuffle(values)
        given["labels"] = dict(zip(given["labels"], values, strict=True))
    other = whole(e, cases, shuffled)
    alone = e.predict(cases, clear=stand_in, check=reader)
    assert e.serialize(plain["cases"]) == e.serialize(alone) == e.serialize(other["cases"])
    assert e.serialize(e.facts(plain)) == e.serialize(e.facts(other))
    assert plain["totals"] != other["totals"]
    private = {"affected", "unaffected", "uncertain", "labels", "repository", "population", "panel"}
    assert not private & words(alone) and not private & words(
        [change for _, change in cases.values()]
    )


def test_two_workers_and_reverse_order_give_the_same_bytes(e):
    cases, frames = mixed()
    cases["real"] = routes("    assert toll(5) == 5\n"), case(["pass"])[1]
    frames["real"] = frame(cases["real"][1], repository="c/c")
    first = e.serialize(whole(e, cases, frames))
    with e.reach.helpers(2) as pool:
        assert e.serialize(whole(e, cases, frames, spread=pool.map)) == first
    turned = {
        cid: (tuple(dict(reversed(files.items())) for files in pair), change)
        for cid, (pair, change) in reversed(cases.items())
    }
    assert e.serialize(whole(e, turned, frames, reverse=True)) == first


# Parents


def archive(cases, frames):
    """The frozen reports behind these changes, and the milestone 95 rows."""
    from scripts.meridian_inputs import FROZEN

    panel = [cid for cid, given in frames.items() if given["panel"]]
    frozen = dict(cases={}, fresh=panel, unavailable=dict(twin={}))
    rows, later = {}, {}
    for cid, (_, change) in cases.items():
        given = frames[cid]
        kinds = {name: given["references"].get(name, {}) for name in FROZEN}
        kinds["combined"] = change["kinds"]
        frozen["cases"][cid] = dict(
            {key: given[key] for key in ("repository", "population", "labels")},
            direct=change["direct"],
            changes=[dict(symbol=symbol, status="modified") for symbol in change["changes"]],
            orders={name: list(found) for name, found in kinds.items()},
            categories=kinds,
            decisions={
                sid: dict(action="retain", kind=kind, reason=reason)
                for sid, ((_, kind, reason),) in change["held"].items()
            },
            reference=dict(
                lifecycle={sid: dict(action="remove", kind="", reason="") for sid in change["gone"]}
            ),
        )
        rows[cid] = dict(retained=change["order"], withdrawn=[], claims={})
        later[cid] = dict(
            retained=change["order"],
            added=change["added"],
            claims=change["reach"],
            mechanism=change["mechanism"],
            outcomes={
                sid: dict(state="unsupported", reason=why) for sid, why in change["asked"].items()
            },
            rejected={sid: dict(claim="reach", test=sid) for sid in change["refused"]},
            proposed=change["mechanism"] | dict.fromkeys(change["refused"], "entry"),
        )
    versions = ("constructor-flow-v1", "logging-delivery-v1", "fixture-runner-v1")
    steps = {name: dict(version=name, cases=deepcopy(rows), parent="0" * 64) for name in versions}
    return frozen, steps, later


@pytest.fixture
def disk(e, tmp_path, monkeypatch):
    """Write an authored lineage with valid receipts. The older two steps stay in memory."""
    parent, study = e.reach.parent, e.reach

    def install(frozen, steps, later=None):
        *older, last = steps.values()
        text = e.serialize(last | dict(totals={}))
        pin = e.serialize(dict(sha256=sha256(text).hexdigest()))
        for folder in ("parent", "reach", "reports"):
            (tmp_path / folder).mkdir(exist_ok=True)
        (tmp_path / "reports/parent.json").write_bytes(text)
        (tmp_path / "parent/receipt.json").write_bytes(pin)
        monkeypatch.setattr(study, "PARENT_PIN", sha256(pin).hexdigest())
        monkeypatch.setattr(parent, "DATA", tmp_path / "parent")
        monkeypatch.setattr(parent, "OUTPUT", tmp_path / "reports/parent.json")
        monkeypatch.setattr(parent, "receipt", lambda report: json.loads(pin))
        monkeypatch.setattr(parent, "baseline", lambda: (older[1], older[0], "0" * 64))
        monkeypatch.setattr(study, "DATA", tmp_path / "reach")
        monkeypatch.setattr(study, "OUTPUT", tmp_path / "reports/reach.json")
        if later is not None:
            raw = e.serialize(dict(cases=later))
            study.OUTPUT.write_bytes(raw)
            seal = dict(sha256=sha256(raw).hexdigest(), parent=sha256(text).hexdigest())
            (tmp_path / "reach/receipt.json").write_bytes(e.serialize(seal))
        return frozen

    return install


def test_the_lineage_separates_labels_from_inference(e, disk):
    cases, frames = mixed()
    frozen, steps, later = archive(cases, frames)
    known, parents, _ = e.lineage(disk(frozen, steps, later))
    assert parents["reach"] and known.keys() == cases.keys()
    for cid, (_, change) in cases.items():
        assert known[cid]["change"] | dict(settings=change["settings"]) == change
        got = known[cid]["frame"]
        assert {k: got[k] for k in ("labels", "panel", "population", "repository")} == {
            k: frames[cid][k] for k in ("labels", "panel", "population", "repository")
        }
        assert list(got["references"])[-1] == "fixture-runner-v1"
    known, parents, _ = e.lineage(disk(frozen, steps))
    (e.reach.DATA / "receipt.json").unlink()
    known, parents, _ = e.lineage(frozen)
    assert parents["reach"] is None and known["one"]["change"]["reach"] is None


def test_every_level_can_protect_or_withdraw(e):
    a, b, c, d, f, g = ids("a", "b", "c", "d", "f", "g")
    first = dict(  # This study saved its decisions under its own name.
        {f: dict(action="retain", kind="inputs", reason="source limit")},
        **{g: dict(action="remove", kind="fields", reason="")},
    )
    oldest = dict(prior_exclusions=[["shipped", c]], decisions={}, lifecycle=first, reference=None)
    middle = dict(
        decisions={a: dict(action="retain", kind="isolation", reason="open suite")},
        vetoes={d: {}},
        reference=oldest,
    )
    top = dict(decisions={b: dict(action="exclude", kind="", reason="")}, reference=middle)
    held, gone = e.earlier(top)
    assert held == {
        a: [["prism", "isolation", "open suite"]],
        c: [["horizon", "prior exclusion", "shipped"]],
        d: [["prism", "veto", "withdrawal refused"]],
        f: [["lifecycle", "inputs", "source limit"]],
    }
    assert gone == {b, c, g}


def test_a_missing_or_forged_parent_stops_the_study(e, disk, monkeypatch):
    frozen, steps, _ = archive(*mixed())
    disk(frozen, steps)
    assert e.lineage(frozen)
    report, pin = e.reach.parent.OUTPUT, e.reach.parent.DATA / "receipt.json"
    for path, old, new in ((report, b'"withdrawn":[]', b'"withdrawn":[1]'), (pin, b'"', b' "')):
        saved = path.read_bytes()
        assert old in saved
        path.write_bytes(saved.replace(old, new, 1))
        with pytest.raises(ValueError):
            e.lineage(frozen)
        path.unlink()
        with pytest.raises((ValueError, OSError)):
            e.lineage(frozen)
        path.write_bytes(saved)
    monkeypatch.setattr(e.reach.parent, "receipt", lambda found: {})
    with pytest.raises(ValueError, match="receipt"):
        e.lineage(frozen)


@pytest.mark.parametrize("level", range(3))
@pytest.mark.parametrize("field", ["retained", "withdrawn"])
def test_a_step_that_does_not_extend_its_parent_is_refused(e, disk, level, field):
    frozen, steps, _ = archive(*mixed())
    list(steps.values())[level]["cases"]["two"][field] = ids("other")
    with pytest.raises(ValueError, match="parent order"):
        e.lineage(disk(frozen, steps))


def test_a_forged_second_base_is_refused(e, disk):
    frozen, steps, later = archive(*mixed())
    disk(frozen, steps, later)
    raw, pin = e.reach.OUTPUT.read_bytes(), e.reach.DATA / "receipt.json"
    e.reach.OUTPUT.write_bytes(raw.replace(b"confirmed", b"conditional"))
    with pytest.raises(ValueError):
        e.lineage(frozen)
    e.reach.OUTPUT.unlink()
    with pytest.raises((ValueError, OSError)):
        e.lineage(frozen)
    e.reach.OUTPUT.write_bytes(raw)
    assert e.lineage(frozen)[1]["reach"]
    pin.write_bytes(e.serialize(json.loads(pin.read_bytes()) | dict(parent="2" * 64)))
    with pytest.raises(ValueError, match="another parent"):
        e.lineage(frozen)


NEW, OLD, LOST = ids("new", "open", "lost")


@pytest.mark.parametrize(
    "change, why",
    [
        (lambda row: row["retained"].reverse(), "order"),
        (lambda row: row["added"].append(OLD), "selected"),
        (lambda row: row["added"].append("test_z.py::test_z"), "unknown"),
        (lambda row: row["added"].append(LOST), "record"),
        (lambda row: row["added"].clear(), "record"),
        (lambda row: row["claims"][NEW].update(test=OLD), "record"),
        (lambda row: row["claims"][NEW].update(tier="certain"), "record"),
        (lambda row: row["claims"][NEW].update(claim="avoid"), "record"),
        (lambda row: row["mechanism"].clear(), "mechanism"),
        (lambda row: row["proposed"].update({NEW: "application"}), "mechanism"),
        (lambda row: row["proposed"].pop(NEW), "proposed"),
        (lambda row: row["proposed"].update({OLD: "entry"}), "proposed"),
        (lambda row: row["rejected"].update({NEW: {}}), "refused"),
        (lambda row: row["rejected"].update({OLD: {}}), "refused"),
        (lambda row: row["outcomes"].update({NEW: dict(reason="no arrival")}), "two"),
    ],
)
def test_a_detached_second_base_is_refused(e, disk, change, why):
    frozen, steps, later = archive(*mixed())
    later = deepcopy(later)
    change(later["one"])
    with pytest.raises(ValueError, match=why):
        e.lineage(disk(frozen, steps, later))


def test_a_second_base_never_returns_a_withdrawn_test(e, disk):
    one = case(["open"], gone=["back"], reach=dict(back="confirmed"), added=["back"])
    frozen, steps, later = archive(dict(change=one), dict(change=frame(one[1])))
    with pytest.raises(ValueError, match="withdrew"):
        e.lineage(disk(frozen, steps, later))


# Captured sources and settings

SETUP = "from setuptools import setup\n\nsetup(name='harbor')\n"


@pytest.fixture
def capture(e, monkeypatch):
    """One captured change. Its review texts leave out setup.py, as the saved captures do."""

    def install(base, head, listed=()):
        (one, two), change = case(["closed"])
        files = dict(base=one | base, head=two | head)
        pair = AnalysisRequest(**{side: dict(files=given) for side, given in files.items()})
        notes = {ids("closed")[0]: dict(label="unaffected", direct_edit=False)}
        frozen = dict(cases=dict(change=dict(
            inputs_sha256=canonical_hash(pair.model_dump(mode="json")),
            labels={ids("closed")[0]: "unaffected"},
            direct=[],
        )), unavailable={})  # fmt: skip
        trees = {side: listing(given, listed) for side, given in files.items()}
        extra = dict(capture=dict(
            review_data=dict(base={}, head={}),
            revisions={side: dict(receipt=dict(tree=tree)) for side, tree in trees.items()},
        ))  # fmt: skip
        entry = ("change", "fresh", pair, notes, {}), dict(population="general"), extra
        monkeypatch.setattr(e.reach, "STREAMS", (lambda: iter([deepcopy(entry)]),))
        return frozen, dict(change=dict(change=change))

    return install


def test_setup_text_comes_from_the_sources_of_both_revisions(e, capture):
    def status(base, head):
        cases, _ = e.snapshots(*capture({"setup.py": base}, {"setup.py": head}), None, False)
        found = predict(e, cases["change"])
        return found["settings"], names(found["orders"]["cuts"])

    given, order = status(SETUP, SETUP)
    assert given["status"] == "supported" and order == []
    hook = SETUP.replace("name=", "entry_points={'pytest11': ['tide = tide']}, name=")
    for side, texts in (("base", (hook, SETUP)), ("head", (SETUP, hook))):
        given, order = status(*texts)
        assert given["status"] == "unsupported" and side in given["reason"] and order == ["closed"]


def test_a_listed_file_without_text_is_never_supported(e, capture):
    entry = dict(path="setup.py", type="blob", mode="100644", size=3, sha="0" * 40)
    cases, _ = e.snapshots(*capture({}, {}, [entry]), None, False)
    found = predict(e, cases["change"])
    assert found["settings"]["status"] != "supported" and names(found["orders"]["cuts"]) == [
        "closed"
    ]


def test_sources_are_authenticated(e, capture):
    frozen, known = capture({}, {})
    cases, unavailable = e.snapshots(frozen, known, None, False)
    assert list(cases) == ["change"] and unavailable == []
    frozen["cases"]["change"]["inputs_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="Detached source"):
        e.snapshots(frozen, known, None, False)
    frozen, known = capture({}, {})
    foreign = dict(base=dict(source="0" * 64), head=dict(source="0" * 64))
    known["change"]["change"]["reach"] = {ids("closed")[0]: foreign}
    with pytest.raises(ValueError, match="other files"):
        e.snapshots(frozen, known, None, False)
    frozen, known = capture({}, {})
    with pytest.raises(ValueError, match="Source drift"):
        e.snapshots(frozen, known | dict(second={}), None, False)


# Files


def test_facts_hold_complete_claims_only(e):
    order = "closed closed_kept closed_refused open arrives edited".split()
    held, reach = ["closed_kept", "open"], dict(arrives="confirmed")
    one = case(order, held=held, direct=["edited"], reach=reach, asked=["other"])
    two = case(["isolated"], status="missing")
    frames = dict(one=frame(one[1]), two=frame(two[1]))
    facts = e.facts(whole(e, dict(one=one, two=two), frames))
    a, kept, refused, still, there, other = ids(*order[:5], "other")
    assert facts["version"] == 1 and facts["cases"]["one"] == dict(
        reach={there: "confirmed"},
        avoid={a: "closed", kept: "closed"},
        open={
            refused: ["paths", "disagrees: another route is open"],
            still: ["callbacks", "changed name RATE through toll via json.dumps"],
            other: ["reach", "no arrival"],
        },
        protected=[kept, still],
        mechanism={a: "uncalled", kept: "uncalled", there: "entry"},
    )
    assert facts["cases"]["two"]["avoid"] == {}
    assert facts["cases"]["two"]["open"][ids("isolated")[0]][0] == "settings"


def test_the_policy_study_builds_the_same_arms(e):
    from scripts import policy_study as policy

    cases, frames = mixed()
    report = whole(e, cases, frames)
    sources = {
        cid: dict(
            tests=sorted(frames[cid]["labels"]),
            direct=change["direct"],
            order=change["order"],
            kinds=change["kinds"],
            protected=sorted(change["held"]),
            configured=change["settings"]["base"] is not None,
        )
        for cid, (_, change) in cases.items()
    }
    given = policy.read_facts(e.serialize(e.facts(report)), sources)
    arms = policy.build(sources, given, policy.POLICIES)
    for cid, arm in product(cases, ("parent", "additions", "cuts", "combined", "ranking")):
        assert arms[cid][arm] == report["cases"][cid]["orders"][arm]


def test_the_receipt_is_written_once_and_only_on_request(e, tmp_path, monkeypatch, capsys):
    report = whole(e, *mixed())
    for name in ("DATA", "OUTPUT", "DRAFT", "FACTS"):
        monkeypatch.setattr(e, name, tmp_path / name)
    e.DATA.mkdir()
    monkeypatch.setattr(e, "program", lambda: "one version")
    monkeypatch.setattr(e.operation_arms, "checkers", dict)
    monkeypatch.setattr(e, "replay", lambda *_, **__: report)
    e.main(["--cases", "one"])
    assert e.DRAFT.exists() and not e.OUTPUT.exists() and not e.FACTS.exists()
    for argv in ([], ["--verify"]):
        with pytest.raises(ValueError, match="No receipt"):
            e.main(argv)
    e.main(["--receipt"])
    assert e.OUTPUT.read_bytes() == e.serialize(report)
    seal = json.loads((e.DATA / "receipt.json").read_bytes())
    assert seal["sha256"] == sha256(e.OUTPUT.read_bytes()).hexdigest()
    assert seal["facts"] == sha256(e.FACTS.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="never replaced"):
        e.main(["--receipt"])
    e.OUTPUT.unlink()
    e.main(["--verify"])
    assert not e.OUTPUT.exists()
    e.main([])
    assert e.OUTPUT.exists()
    report["cases"]["one"]["rows"][ids("closed")[0]]["rank"] = 4
    with pytest.raises(ValueError, match="drift in sha256"):
        e.main(["--verify"])


def test_the_account_names_crashes_of_both_sides(e, capsys):
    def crash(base, head, record):
        raise KeyError("span")

    one = case(["closed", "broken", "open"])
    e.show(whole(e, dict(change=one), dict(change=frame(one[1])), check=crash))
    line = capsys.readouterr().out.splitlines()[-1]
    stops = {"internal KeyError": 1, "undecided: the checker stopped with KeyError": 1}
    assert json.loads(line.partition("stops: ")[2]) == stops


def test_mixed_code_is_never_sealed(e, tmp_path, monkeypatch, capsys):
    for name in ("DATA", "OUTPUT", "DRAFT", "FACTS"):
        monkeypatch.setattr(e, name, tmp_path / name)
    e.DATA.mkdir()
    versions = iter("abcd")
    monkeypatch.setattr(e, "program", lambda: next(versions))
    monkeypatch.setattr(e.operation_arms, "checkers", dict)
    monkeypatch.setattr(e, "replay", lambda *_, **__: whole(e, *mixed()))
    with pytest.raises(ValueError, match="changed while"):
        e.main(["--receipt"])
    assert not e.OUTPUT.exists() and not list(e.DATA.iterdir())
    e.main(["--cases"])
    assert " draft of mixed code " in capsys.readouterr().out


# The independent recount


def recounted(e, recount, change=lambda report, facts, sid: None):
    cases, frames = mixed()
    report = json.loads(e.serialize(whole(e, cases, frames)))
    facts = e.facts(json.loads(e.serialize(report)))
    change(report, facts, ids("closed")[0])
    return recount.audit(report, facts, *archive(cases, frames))


def test_the_recount_agrees_and_covers_every_row(e, recount):
    found = recounted(e, recount)
    assert found["selected"] == 13 and found["aggregates"] == 4 * 2 * 5 * 8
    assert found["gate"] == 7 * 16 and found["moves"] > 0


ONE = ("cases", "one")


def put(*path, value):
    """Replace one saved value."""

    def change(report, facts, sid):
        *way, last = [sid if key is None else key for key in path]
        for key in way:
            report = report[key]
        assert report[last] != value
        report[last] = value

    return change


def drop(*path):
    """Remove one saved value."""

    def change(report, facts, sid):
        *way, last = [sid if key is None else key for key in path]
        for key in way:
            report = report[key]
        report.pop(last)

    return change


@pytest.mark.parametrize(
    "change",
    [
        drop(*ONE, "rows", None),
        put(*ONE, "rows", None, "outcome", value="unproved"),
        put(*ONE, "rows", None, "rank", value=2),
        put(*ONE, "rows", None, "category", value="resolved"),
        put(*ONE, "rows", None, "tier", value="isolated"),
        put(*ONE, "rows", None, "route", value="early-exit"),
        drop(*ONE, "records", None),
        put(*ONE, "records", None, "test", value="other"),
        put(*ONE, "records", None, "base", "source", value="0" * 64),
        put(*ONE, "proposed", None, value="early-exit"),
        drop(*ONE, "proposed", None),
        put("rules", "uncalled", "refused", value=9),
        put("rules", "uncalled", "projects", value=9),
        drop("rules", "unloaded"),
        lambda report, facts, sid: report["cases"]["one"]["orders"]["cuts"].append(sid),
        lambda report, facts, sid: report["cases"]["one"]["orders"]["cuts"].reverse(),
        lambda report, facts, sid: report["cases"]["one"]["orders"]["ranking"].pop(),
        lambda report, facts, sid: report["cases"]["two"]["orders"]["cuts"].pop(),
        put("cases", "two", "held", value={}),
        put("cases", "three", "settings", "status", value="supported"),
        drop("cases", "three"),
        put("totals", "history", "unchanged", "3", "cuts", "tp", value=9),
        put("totals", "previous_panel", "unchanged", "all", "parent", "recall", "value", value=0.5),
        put("totals", "history", "unchanged", "all", "cuts", "evidence", value={}),
        put("totals", "history", "unchanged", "5", "cuts", "macro", "recall", "value", value=0.1),
        drop("totals", "authored"),
        drop("moves", "one", "cuts", "withdrawn", None),
        drop("moves", "one", "cuts", "slots", "unchanged", "5"),
        drop("moves", "two"),
        drop("restored", "one"),
        put("first", "one", "unchanged", "cuts", value=1),
        put("accounting", "history", "outcomes", "unproved", "affected", value=9),
        drop("accounting", "history", "blockers", "none"),
        put("gate", "cuts", "losses", "status", value="fail"),
        put("gate", "uncaptured-cuts", "obligations", "found", value=[]),
        put("gate", "cuts", "strict gain", "status", value="pass"),
        lambda report, facts, sid: facts["cases"]["one"]["avoid"].pop(sid),
        lambda report, facts, sid: facts["cases"]["two"]["protected"].clear(),
    ],
)
def test_the_recount_refuses_a_changed_report(e, recount, change):
    with pytest.raises(ValueError):
        recounted(e, recount, change)


def test_the_recount_misses_no_proposal_of_the_second_base(e, recount):
    """A lost proposal could hide a contradiction with an avoidance proof."""
    cases, frames = mixed()
    report = json.loads(e.serialize(whole(e, cases, frames)))
    frozen, steps, later = archive(cases, frames)
    later = deepcopy(later)
    later["one"]["proposed"][ids("closed")[0]] = "entry"
    with pytest.raises(ValueError, match="proposal"):
        recount.audit(report, e.facts(report), frozen, steps, later)


@pytest.mark.parametrize(
    "change",
    [
        lambda seal: seal["totals"]["history"]["unchanged"]["cuts"].update(tp=9),
        lambda seal: seal["totals"]["history"]["unchanged"]["cuts"].pop("fn"),
        lambda seal: seal["totals"].pop("authored"),
        lambda seal: seal["withdrawn"].clear(),
        lambda seal: seal["gate"]["cuts"].update(assumptions="pass"),
        lambda seal: seal["accounting"]["history"]["avoided"].update(unaffected=5),
        lambda seal: seal["unavailable"].clear(),
        lambda seal: seal["rules"]["uncalled"].update(proposed=9),
        lambda seal: seal.update(cases=4),
        lambda seal: seal["parents"].update(runner="0" * 64),
        lambda seal: seal.update(note="more"),
    ],
)
def test_the_receipt_repeats_the_report(e, recount, change):
    report = json.loads(e.serialize(whole(e, *mixed())))
    seal = json.loads(json.dumps(e.receipt(report)))
    recount.sealed(seal, report)
    change(seal)
    with pytest.raises(ValueError, match="receipt"):
        recount.sealed(seal, report)


# Documents


def written(e, recount, **more):
    cases, frames = mixed()
    report = json.loads(e.serialize(whole(e, cases, frames)))
    frozen, *_ = archive(cases, frames)
    return recount.tables(report | more, frozen)


def rows_of(table):
    return [[cell.strip() for cell in line.strip("|").split(" | ")] for line in table[2:]]


def test_tables_show_the_recounted_numbers(e, recount):
    found = written(e, recount)
    text = "\n".join(found["headline"])
    assert "Withdrawn tests: 4 in 2 changes of 2 projects" in text
    assert "0 affected, 4 unaffected, 0 uncertain, 0 unclassified" in text
    assert "Meridian panel: 1. Authored examples: 0." in text
    arms = {row[0].strip("`"): row[1:6] for row in rows_of(found["arms-history-unchanged"])}
    assert arms["parent"] == ["12", "3", "8", "2", "0"]
    assert arms["cuts"] == ["8", "3", "4", "2", "4"]
    assert arms["combined"] == ["9", "4", "4", "1", "4"]
    assert "uncaptured-cuts" not in arms
    assert [row[0] for row in rows_of(found["diagnostic-history-unchanged"])] == [
        *("`cuts`", "`uncaptured-cuts`", "`protected-cuts`")
    ]
    (row,) = [r for r in rows_of(found["history-unchanged-cuts"]) if r[0] == "all"]
    assert row[1:7] == ["3", "8 → 4", "2", "0 → 4", "1", "0"]
    assert row[7:] == ["27.27% → 42.86%", "60.00%", "37.50% → 50.00%"]
    outcomes = {row[0]: row[1:] for row in rows_of(found["outcomes-history"])}
    assert outcomes["avoided"] == ["4", "0", "4", "0", "0"]
    assert outcomes["All"] == ["13", "4", "8", "1", "0"]
    withdrawn = rows_of(found["withdrawn-panel"])
    assert withdrawn == [
        ["`two`", f"`{ids('closed')[0]}`", "unaffected", "closed", "uncalled", "1 / 1"]
    ]
    assert len(rows_of(found["withdrawn-earlier"])) == 3


def test_tables_name_every_remaining_panel_extra(e, recount):
    found = written(e, recount)
    (row,) = rows_of(found["remaining-panel"])
    assert row[:5] == ["`two`", "3", f"`{ids('closed_kept')[0]}`", "unaffected", "protected"]
    assert row[-1] == "protected"
    # A complete proof on a test with another draft label is always listed.
    assert found["disputed"] == found["disputed-authored"] == ["None."]
    cases, frames = mixed()
    frames["one"]["labels"][ids("isolated")[0]] = "uncertain"
    frames["three"]["labels"][ids("closed")[0]] = "affected"
    report = json.loads(e.serialize(whole(e, cases, frames)))
    found = recount.tables(report, archive(cases, frames)[0])
    (row,) = rows_of(found["disputed"])
    assert row == ["`one`", f"`{ids('isolated')[0]}`", "uncertain", "avoided", "isolated"]
    # Authored examples come in large families, so they are counted and not listed.
    assert rows_of(found["disputed-authored"]) == [["settings", "1", "1", "0", "0", "0"]]


def test_tables_split_the_gain_into_its_three_sources(e, recount):
    found = written(e, recount)
    head = [cell.strip() for cell in found["gains-history-unchanged"][0].strip("|").split(" | ")]
    assert head == [
        *("Budget", "Finding tests", "Dropping extras", "Joint", "Combined", "Reordering")
    ]
    gains = {row[0]: row[1:] for row in rows_of(found["gains-history-unchanged"])}
    assert gains["all"] == ["+1 / 0 / 0", "0 / -4 / 0", "0 / 0 / 0", "+1 / -4 / 0", "0 / 0 / 0"]
    # A freed first slot goes to the next inherited test.
    assert rows_of(found["gains-panel-unchanged"])[0][2] == "+1 / -1 / 0"


def test_tables_have_one_line_for_each_inherited_protection(e, recount):
    cases, frames = mixed()
    two = ["open", "closed", "closed_kept", "arrives", "closed_refused"]
    cases["two"] = case(two, held=["closed_kept", "open", "arrives", "closed_refused"])
    frames["two"] = frame(cases["two"][1], affected=["arrives"], uncertain=["open"], panel=True)
    cases["one"][1]["held"] = {ids("open")[0]: [["atlas", "isolation", "own `loader`"]]}
    # Open settings keep this test as well, so the protection alone holds nothing back here.
    cases["three"] = case(["closed", "open"], held=["closed"], status="unsupported")
    report = json.loads(e.serialize(whole(e, cases, frames)))
    found = recount.tables(report, archive(cases, frames)[0])
    # Changes, extras, those that nothing else keeps, uncertain and affected tests.
    assert rows_of(found["protections"]) == [
        ["meridian", "configuration", "open suite", "2", "3", "1", "1", "1"],
        ["atlas", "isolation", "own 'loader'", "1", "0", "0", "1", "0"],
    ]


def crowd():
    """Extras with several blockers in two changes, and a panel change that keeps one of three."""
    two = case(["open", "closed_kept", "limit", "closed"], held=["closed_kept", "limit"])
    three = case(["edited", "open", "closed"], direct=["edited"], status="missing")
    four = case(["closed", "closed_kept", "arrives"], held=["closed_kept"])
    cases = dict(two=two, three=three, four=four)
    frames = {cid: frame(change, repository=f"pier/{cid}") for cid, (_, change) in cases.items()}
    frames["four"] = frame(four[1], affected=["arrives"], missed=["lost"], panel=True)
    return cases, frames


def shown(e, recount, cases, frames):
    report = json.loads(e.serialize(whole(e, cases, frames)))
    return recount.tables(report, archive(cases, frames)[0])


def test_tables_show_how_the_blockers_overlap(e, recount):
    found = shown(e, recount, *crowd())
    table = found["overlap-history"]
    names = ["callbacks", "paths", "plugins", "settings", "protected"]
    head = [cell.strip() for cell in table[0].strip("|").split(" | ")]
    assert head == ["Kept by", "Extras", "Alone", *names]
    assert rows_of(table[:-2]) == [
        ["callbacks", "2", "0", "—", "0", "2", "1", "0"],
        ["paths", "1", "0", "0", "—", "0", "0", "1"],
        ["plugins", "2", "0", "2", "0", "—", "1", "0"],
        ["settings", "2", "1", "1", "0", "1", "—", "0"],
        ["protected", "3", "2", "0", "1", "0", "0", "—"],
    ]
    # Edited and affected tests are no extras. Every extra is counted once in this line.
    assert (
        table[-1] == "8 extras: 2 withdrawn, 0 with a reach proof, 6 kept by at least one of these."
    )
    assert found["overlap-panel"][-1].startswith("2 extras: 1 withdrawn, 0 with a reach proof, 1")


def test_tables_show_where_the_extras_concentrate(e, recount):
    cases, frames = crowd()
    found = shown(e, recount, cases, frames)
    assert rows_of(found["concentration-history"]) == [
        ["pier/two", "callbacks + plugins (1)", "1", "4", "50.00%", "1", "2"],
        ["pier/three", "callbacks + plugins + settings (1)", "1", "2", "25.00%", "0", "0"],
        ["pier/tolls", "protected (1)", "1", "2", "25.00%", "1", "1"],
        ["All 3", "protected (2)", "3", "8", "100.00%", "2", "3"],
    ]
    for n in range(12):
        cases[f"x{n}"] = case(["closed"], status="missing")
        frames[f"x{n}"] = frame(cases[f"x{n}"][1], repository=f"quay/{n:02}")
    rows = rows_of(shown(e, recount, cases, frames)["concentration-history"])
    assert len(rows) == 12 and rows[-2] == [
        "5 others",
        "settings (5)",
        "5",
        "5",
        "25.00%",
        "0",
        "0",
    ]
    assert rows[-1] == ["All 15", "settings (13)", "15", "20", "100.00%", "2", "3"]


def test_tables_group_the_refusals_of_the_checker(e, recount):
    """The same refusal names another test, another place and another number in each project."""

    def careful(base, head, record):
        name = record["test"].partition("::")[2]
        if "refused" in name:
            return f"undecided: base: {name} may change state: a/{name}.py::run, which uses system"
        return f"disagrees: head: statement at b.py::<module> [{len(name)}, 0, 9, 9] is not listed"

    one = case(["closed_refused", "isolated_refused", "closed", "open"])
    cases, frames = dict(one=one), dict(one=frame(one[1], uncertain=["closed"]))
    report = json.loads(e.serialize(whole(e, cases, frames, check=careful)))
    assert rows_of(recount.tables(report, archive(cases, frames)[0])["refusals"]) == [
        ["undecided: … may change state: …, which uses system", "2", "0", "2", "0", "0"],
        ["disagrees: statement at … is not listed", "1", "0", "0", "1", "0"],
    ]
    assert shown(e, recount, *crowd())["refusals"] == ["None."]


def test_tables_name_every_budget_with_fewer_affected_tests(e, recount):
    one = case(["open", "limit"], kinds=["conservative", "resolved"])
    frames = dict(one=frame(one[1], affected=["open"]))
    rows = rows_of(shown(e, recount, dict(one=one), frames)["regressions"])
    # The resolved extra takes the first slot in `ranking`. Diagnostic arms are left out.
    assert rows == [["`ranking`", "`one`", pool, "1", "`parent`", "1", "0"] for pool in POOLS]
    assert shown(e, recount, *crowd())["regressions"] == ["None."]


def test_tables_bound_what_withdrawals_can_reach(e, recount):
    rows = rows_of(shown(e, recount, *crowd())["bounds"])
    assert [row[1:] for row in rows] == [
        ["1", "2", "33.33%"],
        ["2", "2", "50.00%"],
        ["2", "1", "66.67%"],
        ["1", "1", "50.00%"],
        ["1", "1", "50.00%"],
    ]


def test_every_marker_of_the_documents_has_a_table(e, recount):
    found = written(e, recount)
    for name in recount.DOCUMENTS:
        page = (ROOT / "datasets/path-closure-v1" / name).read_text()
        assert "<!-- table " in page and recount.fill(page, found)


def test_a_long_table_ends_with_the_sum_of_its_other_rows(recount):
    table = {f"r{n:02}": dict(affected=1, uncertain=n) for n in range(23)}
    rows = recount.spread(table, most=20)
    assert len(rows) == 21 and rows[0] == ("r22", "23", "1", "0", "22", "0")
    assert rows[-1] == ("3 others", "6", "3", "0", "3", "0")
    assert len(recount.spread(table)) == 23


def test_a_reason_stays_inside_its_cell(recount):
    assert recount.inert("a | b\n`<!-- end x -->`") == "a \\| b '&lt;!-- end x --&gt;'"
    assert len(recount.inert("x" * 500)) == 160


def test_a_stale_document_fails_until_it_is_written(e, recount, tmp_path, monkeypatch):
    found = written(e, recount)
    monkeypatch.setattr(recount, "DATA", tmp_path)
    page = "# Study\n\n<!-- table headline -->\nold\n<!-- end headline -->\n\nText.\n"
    for name in recount.DOCUMENTS:
        (tmp_path / name).write_text(page)
    with pytest.raises(ValueError, match="Stale tables in README.md, BUDGETS.md, REMAINING.md"):
        recount.publish(found, write=False)
    assert (tmp_path / "README.md").read_text() == page
    recount.publish(found, write=True)
    text = (tmp_path / "README.md").read_text()
    assert "old" not in text and found["headline"][0] in text and text.endswith("\nText.\n")
    recount.publish(found, write=False)
    for broken in (page.replace("headline", "headlines"), page.partition("<!-- end")[0]):
        (tmp_path / "README.md").write_text(broken)
        with pytest.raises(ValueError, match="table headline"):
            recount.publish(found, write=True)
        assert (tmp_path / "README.md").read_text() == broken


def test_the_recount_shares_no_code_with_the_study():
    text = (ROOT / "scripts/recount_path_closure.py").read_text()
    for name in ("_metrics", "transfer_scores", "operation_arms", "evaluate_path_closure import"):
        assert name not in text

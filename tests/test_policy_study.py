"""Hand-worked policies on small authored changes, then the published starting point."""

import inspect
import json
import random
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from itertools import product
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
LETTERS = dict(e="direct", r="resolved", c="conservative", m="mixed", l="lifecycle")
ARMS = "parent additions cuts combined ranking combined-ranking unconditional".split()


@pytest.fixture(scope="module")
def p():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import policy_study

        yield policy_study


def source(order, kinds, *, direct="", tests="", protected="", configured=True):
    """One character is one test id. kinds holds one letter for each selected id."""
    picks = dict(zip(order, (LETTERS[k] for k in kinds), strict=True))
    return dict(
        tests=sorted({*order, *tests, *direct}),
        direct=list(direct),
        order=list(order),
        kinds=picks,
        protected=list(protected),
        configured=configured,
    )


def fact(reach="", maybe="", closed="", dependency="", isolated="", protected="", **tags):
    """confirmed and conditional reach, then avoidance by assumption."""
    avoid = dict.fromkeys(closed, "closed") | dict.fromkeys(dependency, "dependency")
    return dict(
        reach=dict.fromkeys(reach, "confirmed") | dict.fromkeys(maybe, "conditional"),
        avoid=avoid | dict.fromkeys(isolated, "isolated"),
        open={},
        protected=list(protected),
        mechanism=tags.get("mechanism", {}),
    )


def frame(affected="", unaffected="", uncertain="", family="one", stratum="stage-a", **more):
    labels = dict.fromkeys(affected, "affected") | dict.fromkeys(unaffected, "unaffected")
    return dict(
        family=family,
        stratum=stratum,
        labels=labels | dict.fromkeys(uncertain, "uncertain"),
        references=more.get("references", {}),
        excluded=list(more.get("excluded", "")),
    )


# e is edited, a has a resolved call and the rest are fallbacks. x and y are not selected.
SOURCE = source("eabcdf", "ercccc", direct="e", tests="xyz")
FACT = fact(reach="yc", maybe="xd", closed="ab", isolated="f", protected="a")


@pytest.mark.parametrize(
    "arm, order",
    [
        ("parent", "eabcdf"),
        ("additions", "eabcdfxy"),  # Stable id order, although y has the stronger proof.
        ("cuts", "eacd"),  # a is protected.
        ("combined", "eacdxy"),
        ("ranking", "ecdabf"),
        ("combined-ranking", "ecydxa"),
        ("unconditional", "eacdfy"),  # The isolated cut of f and the conditional x are left out.
    ],
)
def test_each_policy(p, arm, order):
    assert list(p.POLICIES) == ARMS
    assert "".join(p.arrange(SOURCE, FACT, p.POLICIES[arm])) == order


def test_evidence_tiers(p):
    kinds = source("abcdefg", "crlmcce", direct="g")
    assert p.evidence(kinds, fact(reach="eg", maybe="fb"), p.Rule()) == dict(
        a="conservative",
        b="conditional reach",
        c="resolved",
        d="conservative",
        e="confirmed reach",
        f="conditional reach",
        g="edited",
    )
    firm = p.evidence(kinds, fact(maybe="a"), p.POLICIES["unconditional"])
    assert firm["a"] == "conservative"
    assert list(p.TIERS) == [
        "edited",
        "confirmed reach",
        "conditional reach",
        "resolved",
        "conservative",
    ]


@pytest.mark.parametrize(
    "extra, proofs",
    [
        (dict(), dict(closed="b", protected="b")),
        (dict(protected="b"), dict(closed="b")),
        (dict(configured=False), dict(closed="b")),
        (dict(), dict(closed="b", reach="b")),
        (dict(), dict(closed="b", maybe="b")),  # Also where the arm ignores conditional reach.
        (dict(direct="b"), dict(closed="b")),
    ],
)
def test_no_arm_withdraws_a_guarded_test(p, extra, proofs):
    case = source("abc", "ccc", **extra)
    rules = {**p.POLICIES, **p.CELLS, "no reach": p.Rule(True, True, off=frozenset(["entry"]))}
    for rule in rules.values():
        assert "b" in p.arrange(case, fact(**proofs), rule)
    assert "b" not in p.arrange(source("abc", "ccc"), fact(closed="b"), p.POLICIES["cuts"])


def test_an_edited_test_is_never_a_new_candidate(p):
    case = source("a", "c", direct="x", tests="xy")
    assert p.arrange(case, fact(reach="xy"), p.POLICIES["additions"]) == ["a", "y"]


def randomized(rng):
    ids = "abcdefghij"[: rng.randint(0, 10)]
    order = rng.sample(ids, rng.randint(0, len(ids)))
    some = [[s for s in ids if rng.random() < 0.3] for _ in range(6)]
    case = source(order, "".join(rng.choice("rcml") for _ in order), direct=some[0], tests=ids)
    case["protected"] = [s for s in order if rng.random() < 0.1]
    case["configured"] = rng.random() < 0.8
    proofs = fact(some[1], set(some[2]) - set(some[1]), some[3], isolated=some[4])
    tags = [["application"], ["entry"], ["application", "entry"], ["guard"]]
    known = sorted({*proofs["reach"], *proofs["avoid"]})
    proofs["mechanism"] = {s: rng.choice(tags) for s in known if rng.random() < 0.6}
    proofs["protected"] = some[5]
    return case, proofs


def test_order_rules_on_random_changes(p):
    rng = random.Random(17)
    for _ in range(400):
        case, proofs = randomized(rng)
        parent, direct = case["order"], set(case["direct"])
        arms = {name: p.arrange(case, proofs, rule) for name, rule in p.POLICIES.items()}
        reach, avoid = proofs["reach"].keys(), proofs["avoid"].keys()
        assert arms["parent"] == parent
        assert arms["additions"][: len(parent)] == parent
        new = arms["additions"][len(parent) :]
        assert new == sorted(reach - set(parent) - direct)
        guarded = {*proofs["protected"], *case["protected"], *direct, *reach}
        guarded |= set() if case["configured"] else set(parent)
        assert arms["cuts"] == [s for s in parent if s not in avoid or s in guarded]
        assert arms["combined"] == arms["cuts"] + new
        for before, after in (("parent", "ranking"), ("combined", "combined-ranking")):
            tier = {s: p.TIERS.index(v) for s, v in p.evidence(case, proofs, p.Rule()).items()}
            places = {s: i for i, s in enumerate(arms[before])}
            assert set(arms[after]) == places.keys()
            keys = [(tier[s], places[s]) for s in arms[after]]
            assert keys == sorted(keys)
        for order in arms.values():
            assert len(order) == len(set(order)) and guarded & set(parent) <= set(order)


# Mechanisms


TAGGED = fact(reach="xyc", closed="b", mechanism=dict(x=["application"], c=["guard"]))


def test_components_of_a_proof(p):
    assert p.tags("reach", []) == {"entry"}
    assert p.tags("reach", ["application"]) == {"application"}
    assert p.tags("reach", ["guard"]) == {"guard", "entry"}
    assert p.tags("reach", ["application", "entry"]) == {"application", "entry"}
    assert p.tags("avoid", []) == {"bypass"}
    assert p.tags("avoid", ["application"]) == {"application", "bypass"}


@pytest.mark.parametrize(
    "cell, order",
    [
        ("none", "eabcdf"),
        ("application", "eabcdfx"),
        ("entry", "eabcdfy"),
        ("bypass", "eacdf"),
        ("order", "eabcdf"),
        ("application+entry", "eabcdfxy"),
        ("entry+order", "ecyabdf"),
        ("application+order", "exabcdf"),
        ("application+entry+bypass+order", "ecxyadf"),
    ],
)
def test_factorial_cells(p, cell, order):
    assert len(p.CELLS) == 16
    assert "".join(p.arrange(SOURCE, TAGGED, p.CELLS[cell])) == order


def test_the_outer_cells_are_named_policies(p):
    rng = random.Random(3)
    whole = "+".join(p.COMPONENTS)
    for _ in range(100):
        case, proofs = randomized(rng)
        for cell, arm in (("none", "parent"), (whole, "combined-ranking")):
            assert p.arrange(case, proofs, p.CELLS[cell]) == p.arrange(
                case, proofs, p.POLICIES[arm]
            )


def world():
    """Two real projects and one authored group, with every label kind."""
    sources = dict(
        one=SOURCE,
        two=source("pqrs", "crcc", tests="tu"),
        zed=source("gh", "cc", tests="i"),
    )
    facts = dict(
        one=FACT,
        two=fact(reach="ts", closed="pr", mechanism=dict(t=["application"], p=["guard"])),
        zed=fact(reach="i", closed="g"),
    )
    frames = dict(
        one=frame("eacdy", "bfx", "z", stratum="meridian-general"),
        two=frame("qst", "pru", family="two", stratum="meridian-enriched"),
        zed=frame("i", "gh", family="examples", stratum="authored"),
    )
    return sources, frames, facts


def arms_of(p, sources, facts):
    return p.build(sources, facts, p.POLICIES)


def test_main_effects_by_hand(p):
    sources, frames, facts = world()
    table = p.join(sources, frames, arms_of(p, sources, facts))
    result = p.factorial(sources, frames, facts)
    cells = result["cells"]
    assert cells["none"]["history"]["all"]["tp"] == p.m.totals(table, "parent", *POINT)["tp"]
    whole = cells["+".join(p.COMPONENTS)]["history"]["all"]
    now = p.m.totals(table, "combined-ranking", *POINT)
    assert all(whole[k] == now[k] for k in ("tp", "fp", "uncertain"))
    effects = result["effects"]["history"]["all"]
    # t is the only application proof. Without a cut, i and the affected y enter with x.
    assert effects["application"]["tp"] == 1 and effects["application"]["fp"] == 0
    assert effects["entry"] == dict(tp=2, fp=1, uncertain=0, unclassified=0)
    # b, f, p, r and g leave whenever bypass is on.
    assert effects["bypass"] == dict(tp=0, fp=-5, uncertain=0, unclassified=0)
    assert effects["order"] == dict(tp=0, fp=0, uncertain=0, unclassified=0)
    # Nothing interacts without a cut in the queue.
    assert not any(any(v.values()) for k, v in effects.items() if "+" in k)
    first = result["effects"]["history"]["1"]
    by_hand = []
    for others in product((False, True), repeat=3):
        on = [n for n, used in zip(("application", "entry", "bypass"), others, strict=True) if used]
        pair = ["+".join([*on, *last]) or "none" for last in ((), ("order",))]
        by_hand.append(cells[pair[1]]["history"]["1"]["tp"] - cells[pair[0]]["history"]["1"]["tp"])
    assert first["order"]["tp"] == sum(by_hand) / 8 != 0


def test_leaving_out_one_mechanism(p):
    sources, frames, facts = world()
    rows = p.leave_out(sources, frames, facts)
    assert list(rows) == ["application", "bypass", "entry", "guard"]
    change = {tag: row["combined"]["history"]["all"] for tag, row in rows.items()}
    # Differences are the arm without the mechanism minus the complete arm.
    assert change["application"] == dict(tp=-1, fp=0, uncertain=0, unclassified=0)
    assert change["guard"] == dict(tp=0, fp=1, uncertain=0, unclassified=0)
    assert change["bypass"] == dict(tp=0, fp=5, uncertain=0, unclassified=0)
    assert change["entry"] == dict(tp=-2, fp=-1, uncertain=0, unclassified=0)
    assert rows["bypass"]["projects"] == dict(affected=[], extras=["one", "two"])
    assert rows["entry"]["projects"] == dict(affected=["one"], extras=[])
    assert rows["application"]["projects"] == dict(affected=["two"], extras=[])


# Labels stay outside


def report_case(labels):
    """A saved change in the shape of the Meridian report, with one older level."""
    older = dict(
        decisions=dict(b=dict(action="retain"), k=dict(action="exclude")),
        prior_exclusions=[["shipped", "j"], ["shipped", "a"]],
        vetoes=dict(c=dict(reason="hook")),
        lifecycle=dict(d=dict(action="retain"), a=dict(action="remove")),
        reference={},
    )
    return dict(
        repository="r",
        population="stage-a",
        labels=labels,
        direct=["e"],
        orders=dict(combined=["e", "a", "b"], old=["a", "k"]),
        categories=dict(
            combined=dict(a="resolved", b="conservative", e="direct"),
            old=dict(a="conservative", k="resolved"),
        ),
        decisions=dict(b=dict(action="retain"), w=dict(action="remove")),
        reference=older,
    )


LABELS = dict(
    a="affected", b="unaffected", c="affected", e="affected", j="uncertain", k="unclassified", w="x"
)


def test_split_keeps_labels_and_identity_out_of_the_source(p):
    steps = [("first", {"d": 0, "c": 0}), ("second", {})]
    left, right = p.split(report_case(LABELS), steps, ["old"], True)
    assert left == dict(
        tests=sorted(LABELS),
        direct=["e"],
        order=list("eabcd"),
        kinds=dict(e="direct", a="resolved", b="conservative", c="first", d="first"),
        protected=list("abcdj"),  # Two prior exclusions, two retain decisions and one veto.
        configured=True,
    )
    assert right["excluded"] == ["j", "k", "w"]
    assert "k" not in right["labels"] and right["labels"]["j"] == "uncertain"
    assert (right["family"], right["stratum"]) == ("r", "stage-a")
    orders = {name: "".join(kinds) for name, kinds in right["references"].items()}
    assert orders == dict(old="ak", first="eabcd", second="eabcd") | {"meridian-v1": "eab"}


def test_decisions_that_only_a_live_ladder_can_save(p):
    """No sealed report has them, but the engines of Horizon and Safe Runner can write both."""
    horizon = dict(decisions=dict(a=dict(action="restore", kind="veto")), reference={})
    assert p.inherited(dict(reference=horizon)) == ["a"]
    assert p.excluded(dict(reference=horizon), "") == []
    safe = dict(decisions=dict(b=dict(action="retain")), withdrawn=dict(b={}, c={}), reference={})
    assert p.excluded(dict(reference=safe), "c") == ["b"]
    assert list(inspect.signature(p.build).parameters) == ["sources", "facts", "rules"]


def shuffled(labels, rng):
    values = list(labels.values())
    rng.shuffle(values)
    return dict(zip(labels, values, strict=True))


def test_arms_are_identical_without_labels(p):
    facts = dict(one=fact(reach="cj", closed="b", maybe="w"))
    rules = p.POLICIES | p.CELLS
    seen = set()
    rng = random.Random(8)
    choices = [LABELS, dict.fromkeys(LABELS), *(shuffled(LABELS, rng) for _ in range(20))]
    for labels in choices:
        left, _ = p.split(report_case(labels), [], ["old"], True)
        seen.add(json.dumps(p.build(dict(one=left), facts, rules)))
    assert len(seen) == 1


def test_a_study_seals_the_same_arms_under_other_labels(p):
    sources, frames, facts = world()
    first = p.study(sources, frames, facts, small(p))
    changed = deepcopy(frames)
    rng = random.Random(2)
    for case in changed.values():
        case["labels"] = shuffled(case["labels"], rng)
    second = p.study(sources, changed, facts, small(p))
    assert first["arms"] == second["arms"]
    assert first["populations"] != second["populations"]


# Facts file


def write(tmp_path, cases, **more):
    path = tmp_path / "facts.json"
    path.write_text(json.dumps(dict(version=1, cases=cases) | more))
    return path


def parsed(p, path, sources):
    return p.read_facts(path.read_bytes(), sources)


def test_facts_are_normalized(p, tmp_path):
    sources = dict(one=SOURCE, two=source("a", "c"))
    case = dict(reach=dict(x="confirmed"), mechanism=dict(x="application"))
    facts = parsed(p, write(tmp_path, dict(one=case)), sources)
    assert facts["one"] == fact(reach="x", mechanism=dict(x=["application"]))
    assert facts["two"] == fact()  # Nothing was proved for an absent change.
    case["open"] = dict(a=["paths", "a branch ended"])
    assert parsed(p, write(tmp_path, dict(one=case)), sources)["one"]["open"] == case["open"]


@pytest.mark.parametrize(
    "case, message",
    [
        (dict(reaches={}), "one: unknown .'reaches'"),
        (dict(reach=dict(x="certain")), "one reach: unknown status .'certain'"),
        (dict(avoid=dict(a="confirmed")), "one avoid: unknown status .'confirmed'"),
        (dict(reach=dict(q="confirmed")), "one reach: unknown tests .'q'"),
        (dict(protected=["q"]), "one protected: unknown tests .'q'"),
        (dict(protected=["a", "a"]), "one protected: duplicate"),
        (dict(reach=["x"]), "one reach: expected an object"),
        (dict(open=dict(a="paths")), "one open: expected"),
        (dict(mechanism=dict(a="entry")), "one mechanism: no proof for .'a'"),
        (dict(reach=dict(x="confirmed"), mechanism=dict(x=[])), "one mechanism: blank tag"),
        (dict(reach=dict(x="confirmed"), mechanism=dict(x=["order"])), "one mechanism: .*order"),
    ],
)
def test_malformed_facts_are_refused(p, tmp_path, case, message):
    with pytest.raises(ValueError, match=message):
        parsed(p, write(tmp_path, dict(one=case)), dict(one=SOURCE))


def test_a_malformed_facts_file_is_refused(p, tmp_path):
    for cases, more, message in (
        (dict(other={}), {}, "unknown cases .'other'"),
        ({}, dict(version=2), "unknown version"),
        ({}, dict(notes=1), "unknown .'notes'"),
        ([], {}, "expected an object"),
    ):
        with pytest.raises(ValueError, match=message):
            parsed(p, write(tmp_path, cases, **more), dict(one=SOURCE))
    path = write(tmp_path, dict(one=dict(avoid=dict(a="closed"))))
    path.write_text(path.read_text().replace('"a": ', '"a": "isolated", "a": '))
    with pytest.raises(ValueError, match="duplicate .'a'"):
        parsed(p, path, dict(one=SOURCE))


def test_proof_inventory(p):
    case = source("abcdef", "cccccc", direct="ex", tests="xyz", protected="cd")
    proofs = fact(reach="axyb", maybe="z", closed="abcdef", isolated="y", protected="c")
    proofs["open"] = dict(f=["paths", "one"], z=["paths", "two"])
    row = p.coverage(dict(one=case), dict(one=proofs))
    assert row["reach"] == dict(
        confirmed=dict(edited=1, new=1, selected=2), conditional=dict(new=1)
    )
    assert row["avoid"] == dict(
        closed=dict(edited=1, protected=2, reached=2, withdrawn=1), isolated=dict(unselected=1)
    )
    assert row["both"] == [["one", "a"], ["one", "b"], ["one", "y"]]
    assert row["unlisted"] == [["one", "d"]]  # Protected by the parent, missing in the facts.
    assert row["open"] == dict(paths=2)
    assert row["mechanisms"] == dict(bypass=7, entry=5)
    case["configured"] = False
    fates = p.coverage(dict(one=case), dict(one=proofs))["avoid"]["closed"]
    assert fates == {"edited": 1, "protected": 2, "reached": 2, "without configuration": 1}


# Scores

POINT = ("unchanged", "all")


def small(p):
    return p.Effort(primary=(40, 438), wide=(60, 95970))


def test_who_moved_and_why(p):
    sources, frames, facts = world()
    table = p.join(sources, frames, arms_of(p, sources, facts))
    case = table["cases"]["one"]

    def rows(arm, pool, cut):
        found = p.traffic(sources["one"], facts["one"], case, arm, pool, cut)
        return {r["id"]: (r["why"], r["from"], r["to"], r["crossed"]) for r in found}

    # Unchanged queues: abcdf before, cydxa after both changes and the tiers.
    assert rows("combined-ranking", "unchanged", 3) == dict(
        a=("displaced", 1, 5, {"confirmed reach": 2, "conditional reach": 2}),
        b=("withdrawn", 2, None, {}),
        d=("promoted", 4, 3, {"resolved": 1, "closed": 1}),
        y=("added", None, 2, {}),
    )
    assert rows("cuts", "unchanged", 3) == dict(
        b=("withdrawn", 2, None, {}), d=("refilled", 4, 3, {"closed": 1})
    )
    assert rows("additions", "unchanged", 5) == {}
    assert rows("ranking", "whole_head", 1) == {}
    kept = p.traffic(sources["one"], facts["one"], case, "cuts", "unchanged", "all")
    assert [(r["id"], r["label"], r["evidence"]) for r in kept] == [
        ("b", "unaffected", "closed"),
        ("f", "unaffected", "isolated"),
    ]


def test_equal_budgets(p):
    sources, frames, facts = world()
    table = p.join(sources, frames, arms_of(p, sources, facts))
    # At three slots the cut in one is refilled, two keeps q and s, and zed keeps h.
    assert p.budgets(table, "cuts", "unchanged", 3) == dict(
        before=8,
        after=6,
        saved=2,
        extra=0,
        withdrawn=4,
        displaced=0,
        affected_gained=2,
        affected_withdrawn=0,
        affected_displaced=0,
        extras_dropped=4,
        extras_added=0,
        unknown_gained=0,
        unknown_lost=0,
    )
    row = p.budgets(table, "combined-ranking", "unchanged", 1)
    assert (row["saved"], row["extra"], row["affected_displaced"]) == (0, 0, 1)
    assert p.budgets(table, "additions", "unchanged", 10)["extra"] == 4


def test_the_parts_add_up(p):
    sources, frames, facts = world()
    table = p.join(sources, frames, arms_of(p, sources, facts))
    for pool, cut in product(p.m.POOLS, p.m.CUTS):
        rows = p.parts(table, pool, cut)
        assert list(rows) == ["added", "withdrawn", "reordered", "joint", "total"]
        before, after = (p.m.totals(table, a, pool, cut) for a in ("parent", "combined-ranking"))
        for name in p.m.COUNTS:
            assert rows["total"][name] == after[name] - before[name]
            assert sum(rows[k][name] for k in list(rows)[:4]) == rows["total"][name]
    uncapped = p.parts(table, *POINT)
    assert not any(uncapped["joint"].values()) and not any(uncapped["reordered"].values())
    assert (uncapped["added"]["tp"], uncapped["withdrawn"]["fp"]) == (3, -5)


def test_affected_ranks_and_first_hits(p):
    sources, frames, facts = world()
    table = p.join(sources, frames, arms_of(p, sources, facts))
    before = p.affected_ranks(table, "parent", "unchanged")
    assert before == dict(slots=[[1, 1], [2, 1], [3, 1], [4, 2]], missed=3)
    after = p.affected_ranks(table, "combined-ranking", "unchanged")
    assert after == dict(slots=[[1, 3], [2, 2], [3, 2], [5, 1]], missed=0)
    assert p.first_ranks(table, "unchanged")["two"] == dict(
        zip(ARMS, (2, 2, 1, 1, 1, 1, 1), strict=True)
    )
    assert p.shifts(table, "combined-ranking", "unchanged") == dict(
        earlier=1, same=1, later=0, found=1, lost=0
    )


def test_uncertain_labels_read_one_way_for_every_arm(p):
    case = frame("a", "b", "cd")
    queue = source("bcd", "ccc", tests="a")
    table = p.join(
        dict(x=queue), dict(x=case), arms_of(p, dict(x=queue), dict(x=fact(closed="bc")))
    )
    row = p.readings(table, "cuts", *POINT)
    # As affected: 2 of 3 picks and 2 of 3 tests, then 1 of 1 and 1 of 3.
    assert row["affected"]["precision"] == pytest.approx(1 / 3)
    assert row["affected"]["recall"] == pytest.approx(-1 / 3)
    # As unaffected: 0 of 3 picks, then 0 of 1. Recall stays at 0 of 1 and F1 at 0.
    assert row["unaffected"] == dict(precision=0, recall=0, f1=0)
    assert table["cases"]["x"]["labels"]["c"] == "uncertain"


# Release conditions


def verdicts(p, sources, frames, facts, arm):
    arms = arms_of(p, sources, facts)
    table = p.join(sources, frames, arms)
    found = p.conditions(sources, frames, facts, table)[arm]
    return {name: row["status"] for name, row in found.items()}, found


def one(order, kinds, proofs, labels, **more):
    case = source(order, kinds, **more)
    return dict(x=case), dict(x=labels), dict(x=proofs)


UNKNOWN = "new panel|strict gain|replication|checked proofs|determinism|resources|audits".split("|")


def test_a_clean_cut_passes_what_can_be_checked(p):
    sources, frames, facts = one("ab", "cc", fact(closed="b"), frame("a", "b"))
    status, found = verdicts(p, sources, frames, facts, "cuts")
    assert [k for k, v in status.items() if v == "unavailable"] == UNKNOWN
    assert [k for k, v in status.items() if v == "fail"] == ["breadth", "assumptions"]
    assert found["benefit"]["found"] == dict(affected=[], precision=["one"])
    assert all(row["why"] for row in found.values())


@pytest.mark.parametrize("label", ["affected", "uncertain", "unclassified"])
def test_a_lost_pick_fails(p, label):
    labels = frame("a") | dict(labels=dict(a="affected", b=label))
    if label == "unclassified":
        del labels["labels"]["b"]
    status, found = verdicts(p, *one("ab", "cc", fact(closed="b"), labels), "cuts")
    assert status["losses"] == "fail" and found["losses"]["found"] == [["x", "b", label]]
    assert (status["budgets"] == "fail") == (label == "affected")


def test_a_smaller_budget_can_fail_without_a_lost_pick(p):
    sources, frames, facts = one("ab", "cc", fact(reach="b"), frame("a", "b"))
    status, found = verdicts(p, sources, frames, facts, "ranking")
    assert status["losses"] == "pass" and status["budgets"] == "fail"
    assert found["budgets"]["found"] == [
        ["x", pool, "1", "parent", 1, 0] for pool in ("unchanged", "whole_head")
    ]
    assert status["benefit"] == "fail"  # A reordering changes nothing uncapped.


def test_an_older_reference_counts_too(p):
    labels = frame("ab", references=dict(old=dict(b="resolved", a="resolved")))
    status, found = verdicts(p, *one("a", "c", fact(), labels, tests="b"), "additions")
    assert found["losses"]["found"] == [["x", "b", "affected"]]
    assert found["budgets"]["found"][-1] == ["x", "whole_head", "all", "old", 2, 1]
    assert found["evidence"]["found"] == [["x", "a", "resolved", "conservative"]]
    assert {status[k] for k in ("losses", "budgets", "evidence")} == {"fail"}
    # A reach proof is precise evidence, so it repairs the category.
    status, _ = verdicts(p, *one("a", "c", fact(reach="ab"), labels, tests="b"), "additions")
    assert {status[k] for k in ("losses", "budgets", "evidence")} == {"pass"}


def test_vetoes_and_conflicting_proofs(p):
    proofs = fact(reach="bc", closed="c")
    labels = frame("abc", excluded="b")
    status, found = verdicts(p, *one("ac", "cc", proofs, labels, tests="b"), "additions")
    assert status["vetoes"] == "fail" and found["vetoes"]["found"] == [["x", "b"]]
    assert status["consistent"] == "fail" and found["consistent"]["found"] == [["x", "c"]]
    status, _ = verdicts(p, *one("ac", "cc", proofs, labels, tests="b"), "cuts")
    assert status["vetoes"] == "pass"


def test_a_contradiction_that_the_method_drops_is_still_reported(p, monkeypatch):
    """Both searches hold for one test. The facts then name it under its open obligation only."""
    from scripts import operation_arms
    from scripts.operation_bypass import Verdict

    sid, files = "test_pier.py::test_toll", {"test_pier.py": "def test_toll():\n    assert 1\n"}
    clean = Verdict(rows=[1, 1], scripts=[1, 1])
    monkeypatch.setattr(operation_arms, "prove", lambda *given: ("a proof", None))
    monkeypatch.setattr(operation_arms, "clear", lambda *given: clean)
    inputs = dict(
        tests=[sid],
        direct=[],
        parent=[sid],
        evidence={sid: "conservative"},
        protected=[],
        withdrawn=[],
        settings=dict(base=None, head=None),
    )
    checks = dict.fromkeys(("reach", "avoid"), lambda *given: None)
    answer = operation_arms.decide(files, files, inputs, checks)
    sources, frames = dict(x=source([sid], "c")), dict(x=frame([sid]))
    raw = json.dumps(dict(version=1, cases=dict(x=answer["facts"])))
    facts = p.read_facts(raw.encode(), sources)
    assert facts["x"]["reach"] == facts["x"]["avoid"] == {}
    assert p.coverage(sources, facts)["both"] == [["x", sid]]
    for arm in ARMS[1:]:
        status, found = verdicts(p, sources, frames, facts, arm)
        assert status["consistent"] == "fail" and found["consistent"]["found"] == [["x", sid]]
    text = p.render(p.study(sources, frames, facts, small(p)))
    assert "1 tests have proofs of both kinds." in text


def test_breadth_needs_two_real_projects(p):
    sources, frames, facts = world()
    status, found = verdicts(p, sources, frames, facts, "combined")
    assert status["breadth"] == "pass"
    assert found["breadth"]["found"] == dict(affected=["one", "two"], precision=["one", "two"])
    frames["two"]["stratum"] = "control"
    status, found = verdicts(p, sources, frames, facts, "combined")
    assert status["benefit"] == "pass" and status["breadth"] == "fail"


# The whole study


def test_all_arms_share_each_draw(p):
    """The shared bootstrap is seeded per call. Equal families must give equal draws."""
    sources, frames, facts = world()
    for number in range(4):
        sources[f"extra {number}"] = source("ab", "cc", tests="c")
        frames[f"extra {number}"] = frame("a" if number % 2 else "c", "b", family=f"f{number}")
        facts[f"extra {number}"] = fact(reach="c", closed="b" if number else "")
    table = p.join(sources, frames, arms_of(p, sources, facts))
    names = sorted({c["family"] for c in table["cases"].values()})
    draws = 300
    rows = {arm: p.m.vectors(table, "parent", arm, *POINT) for arm in ("cuts", "combined")}
    rng, joint = random.Random(438), {arm: [] for arm in rows}
    for _ in range(draws):
        drawn = [rng.choice(names) for _ in names]
        for arm, vector in rows.items():
            sums = [sum(column) for column in zip(*(vector[n] for n in drawn), strict=True)]
            joint[arm].append(p.m.gaps(sums)["recall"])
    for arm, values in joint.items():
        known = sorted(v for v in values if v is not None)
        now = p.m.bootstrap(table, "parent", arm, *POINT, draws, 438)["difference"]["recall"]
        assert (now["low"], now["high"]) == (
            known[len(known) * 25 // 1000],
            known[len(known) * 975 // 1000],
        )


def test_study_output(p):
    result = p.study(*world(), small(p))
    assert result["arms"]["names"] == ARMS
    names = ["panel", "panel general", "panel enriched", "history", "real history"]
    assert list(result["populations"]) == names
    history = result["populations"]["history"]
    assert (history["cases"], history["families"]) == (3, 3)
    assert result["populations"]["real history"]["cases"] == 2
    row = history["arms"]["combined"]
    assert row["cuts"]["unchanged"]["all"]["tp"] == 8
    assert row["against"]["unchanged"]["1"]["budget"]["saved"] == 0
    sensitivity = result["sensitivity"]["real history"]["combined"]
    assert sensitivity["primary"]["unchanged"]["all"]["seed"] == 438
    assert sensitivity["primary"]["unchanged"]["all"]["draws"] == 40
    assert sensitivity["exploratory"]["unchanged"]["all"]["seed"] == 95970
    assert set(sensitivity["exploratory"]) == {"unchanged"}
    assert "history" in result["sensitivity"] and "parent" not in result["conditions"]
    assert json.loads(json.dumps(result)) == result


def test_proofs_without_runner_settings_stay_apart(p):
    sources = dict(
        x=source("abcde", "ccccc", protected="c", configured=False),
        y=source("abcd", "cccc", protected="d"),
    )
    facts = dict(x=fact(closed="bc", isolated="d"), y=fact(closed="b"))
    # An evaluator that compares the settings itself leaves the proof open.
    facts["x"]["open"] = dict(e=["settings", "missing: x"], a=["paths", "x"])
    facts["y"]["open"] = {s: ["settings", "changed: x"] for s in "cd"}
    frames = dict(x=frame("a", "be", "c"), y=frame("a", "b", family="two"))
    rows = p.unsettled(sources, frames, facts)
    assert [tuple(row.values()) for row in rows] == [
        ("x", "b", "unaffected", "not captured"),
        ("x", "d", "unclassified", "not captured"),
        ("x", "e", "unaffected", "not captured"),
        ("y", "c", "unclassified", "changed or unsupported"),
    ]
    result = p.study(sources, frames, facts, small(p))
    orders = {cid: case["orders"] for cid, case in result["table"]["cases"].items()}
    assert orders["x"]["cuts"] == list("abcde") and orders["y"]["cuts"] == list("acd")
    assert "| not captured | unaffected | 2 | 1 | 2 |" in p.render(result)


def test_a_capture_needs_every_listed_runner_file(p):
    def capture(*names, texts=("tox.ini",), truncated=False):
        tree = dict(tree=[dict(path=name) for name in names], truncated=truncated)
        return dict(
            revisions={side: dict(receipt=dict(tree=tree)) for side in ("base", "head")},
            review_data={side: dict.fromkeys(texts, "") for side in ("base", "head")},
        )

    assert p.complete(capture("tox.ini", "app.py", "docs/pytest.ini"))
    assert p.complete(capture("app.py", texts=()))
    assert not p.complete(capture("tox.ini", "pytest.ini"))
    assert not p.complete(capture("tox.ini", truncated=True))
    odd = capture("tox.ini")
    odd["review_data"]["head"] = {}
    assert not p.complete(odd)


def test_losses_are_shown_by_origin(p):
    sources = {cid: source("ab", "cc") for cid in "xy"}
    facts = {cid: fact(closed="b") for cid in "xy"}
    frames = dict(
        x=frame("a", "", "b"), y=frame("a", "", "b", family="examples", stratum="control")
    )
    text = p.render(p.study(sources, frames, facts, small(p)))
    assert "| cuts | uncertain | 2 | 2 | 1 |" in text  # Two tests in two changes, one is real.
    assert "| additions | uncertain |" not in text


def reordered(value, arrange):
    if isinstance(value, dict):
        return dict(arrange([(key, reordered(v, arrange)) for key, v in value.items()]))
    return [reordered(v, arrange) for v in value] if isinstance(value, list) else value


def test_key_order_and_processes_never_change_the_bytes(p):
    sources, frames, facts = world()
    first = json.dumps(p.study(sources, frames, facts, small(p)))
    # The order of picks inside a reference is content, so references stay as they are.
    mixed = {cid: dict(reversed(case.items())) for cid, case in reversed(frames.items())}
    turned = [reordered(value, reversed) for value in (sources, facts)]
    with ProcessPoolExecutor(1) as helper:
        again = p.study(turned[0], mixed, turned[1], small(p), helper.map)
    assert json.dumps(again) == first
    assert p.render(again) == p.render(json.loads(first))


def test_the_starting_table_stops_on_any_difference(p):
    sources, frames, facts = world()
    table = p.join(sources, frames, arms_of(p, sources, facts))
    expected = {("history", "all"): (5, 6, 0, 3, 0, 3, 0)}
    rows = p.starting_point(table, expected)
    assert rows == [
        dict(population="history", cut="all", fixed=[0, 3, 0], counts=[5, 6, 0, 3, 0, 3, 0])
    ]
    for place in range(7):
        wrong = list(expected["history", "all"])
        wrong[place] += 1
        with pytest.raises(ValueError, match="history at all"):
            p.starting_point(table, {("history", "all"): tuple(wrong)})


def test_command_line(p, tmp_path, monkeypatch, capsys):
    sources, frames, facts = world()
    monkeypatch.setattr(p, "parents", lambda: (sources, frames, dict(parent="pin")))
    monkeypatch.setattr(p, "STARTING", {("history", "all"): (5, 6, 0, 3, 0, 3, 0)})
    monkeypatch.setattr(p, "REPORTS", tmp_path / "out")
    monkeypatch.setattr(p, "SEALED", tmp_path / "receipt.json")
    path = write(tmp_path, facts)
    p.main(["--facts", str(path), "--smoke", "--processes", "1"])
    shown = capsys.readouterr().out
    names = {f.name for f in (tmp_path / "out").iterdir()}
    assert names == {f"policy_study-smoke{end}" for end in (".json", ".md", "-table.json")}
    text = (tmp_path / "out/policy_study-smoke.md").read_text()
    assert text in shown and "| combined-ranking |" in text
    table = p.m.load(tmp_path / "out/policy_study-smoke-table.json")
    assert table["arms"] == ARMS
    saved = json.loads((tmp_path / "out/policy_study-smoke.json").read_bytes())
    assert saved["parents"] == dict(parent="pin") and saved["smoke"] is True
    assert saved["sealed"] is False and "`, provisional · arms `" in text
    for digest, sealed in ((p.digest(path.read_bytes()), True), ("0" * 64, False)):
        p.SEALED.write_text(json.dumps(dict(facts=digest)))
        p.main(["--facts", str(path), "--smoke", "--processes", "1"])
        assert f"`, {'sealed' if sealed else 'provisional'} · arms `" in capsys.readouterr().out
        again = json.loads((tmp_path / "out/policy_study-smoke.json").read_bytes())
        assert again == saved | dict(sealed=sealed)
    monkeypatch.setattr(p, "STARTING", {("history", "all"): (5, 6, 0, 3, 0, 2, 1)})
    with pytest.raises(ValueError, match="history at all"):
        p.main(["--facts", str(path), "--smoke"])


# Published starting point


@pytest.fixture(scope="module")
def published(p):
    wanted = ("fixture-runner-v1.json", *p.m.ANCESTORS)
    absent = [name for name in wanted if not (REPORTS / name).is_file()]
    if absent:
        pytest.skip(f"reports/ is ignored and lacks {absent}. Run make evaluate-fixture-runner.")
    return p.parents()


def test_published_starting_point(p, published):
    sources, frames, pins = published
    assert len(sources) == 560 and pins["fixture-runner-v1"].startswith("910188cf")
    configured = {cid for cid, case in sources.items() if case["configured"]}
    assert len(configured) == 170
    assert not {frames[cid]["stratum"] for cid in configured} & p.AUTHORED
    assert {cid for cid, case in frames.items() if case["stratum"] in p.PANEL} <= configured
    table = p.join(sources, frames, p.build(sources, p.nothing(sources), p.POLICIES))
    rows = p.starting_point(table)
    assert len(rows) == 10
    for case in table["cases"].values():
        orders = case["orders"]
        for arm in ("additions", "cuts", "combined", "unconditional"):
            assert orders[arm] == orders["parent"]
        assert orders["ranking"] == orders["combined-ranking"]
        assert sorted(orders["ranking"]) == sorted(orders["parent"])


def test_published_arms_ignore_labels(p, published):
    """Invented proofs on the real queues, then every label removed or moved."""
    from scripts import evaluate_fixture_runner as runner

    sources, _, _ = published
    rng = random.Random(4)
    facts = p.nothing(sources)
    for cid, case in sorted(sources.items()):
        facts[cid]["reach"] = {s: "confirmed" for s in case["tests"] if rng.random() < 0.2}
        facts[cid]["avoid"] = {s: "closed" for s in case["tests"] if rng.random() < 0.2}
    expected = p.seal(p.build(sources, facts, p.POLICIES))
    report = json.loads((REPORTS / "meridian-v1/report.json").read_bytes())["cases"]
    p.m.entire(report, ROOT / "datasets/lifecycle-flow-v1")
    steps = [json.loads((REPORTS / f"{name}.json").read_bytes())["cases"] for name in p.STEPS]
    assert runner.VERSION == p.STEPS[-1]
    for change in (dict.fromkeys, lambda labels: shuffled(labels, rng)):
        found = {}
        for cid, case in report.items():
            claims = [(n, s[cid]["claims"]) for n, s in zip(p.STEPS, steps, strict=True)]
            changed = case | dict(labels=change(case["labels"]))
            found[cid], _ = p.split(changed, claims, [], sources[cid]["configured"])
        assert found == sources
        assert p.seal(p.build(found, facts, p.POLICIES)) == expected


def test_groups_match_the_inherited_study(p):
    from scripts import atlas_study

    assert p.AUTHORED == atlas_study.SKIP

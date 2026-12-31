"""Hand-counted tables, brute force checks and the published study numbers."""

import ast
import hashlib
import json
import os
import random
import re
import subprocess
import sys
from copy import deepcopy
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/fixture-runner-v1.json"
PAIR = ("old", "new")
MOVES = "gained lost dropped added unknown_in unknown_out displaced withdrawn protected_withdrawn"


@pytest.fixture(scope="module")
def m():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import review_metrics

        yield review_metrics


def change(old, new=None, *, affected="", unaffected="", uncertain="", **more):
    """One character is one test id. A single order serves both arms."""
    labels = dict.fromkeys(affected, "affected") | dict.fromkeys(unaffected, "unaffected")
    orders = dict(old=list(old), new=list(old if new is None else new))
    lists = {key: list(more.pop(key, "")) for key in ("direct", "protected")}
    labels |= dict.fromkeys(uncertain, "uncertain")
    return dict(family="one", stratum="main", labels=labels, orders=orders) | lists | more


def table(**cases):
    return dict(version=1, arms=list(PAIR), cases=cases)


def amounts(total, old, new, **more):
    """A change with this many affected tests and these (TP, FP) for each arm."""
    ids = [[*(f"a{i}" for i in range(tp)), *(f"u{i}" for i in range(fp))] for tp, fp in (old, new)]
    labels = {f"a{i}": "affected" for i in range(total)} | {f"u{i}": "unaffected" for i in range(9)}
    return change(*ids, **more) | dict(labels=labels)


def exact_rates(tp, fp, fn):
    precision = Fraction(tp, tp + fp) if tp + fp else None
    recall = Fraction(tp, tp + fn) if tp + fn else None
    both = precision is not None and recall is not None
    return precision, recall, Fraction(2 * tp, 2 * tp + fp + fn) if both else None


# Direct edit d leads and x has no label. c, v and w stay outside the order.
SAMPLE = change("dqauxb", affected="dabc", unaffected="uv", uncertain="qw", direct="d")


@pytest.mark.parametrize(
    "pool, cut, expected",
    [
        # Picked, TP, FP, FN, TN, uncertain, unclassified. A cut before the filter would pick d.
        ("unchanged", 1, (1, 0, 0, 3, 2, 1, 0)),
        ("unchanged", 3, (3, 1, 1, 2, 1, 1, 0)),
        ("unchanged", 5, (5, 2, 1, 1, 1, 1, 1)),
        ("unchanged", "all", (5, 2, 1, 1, 1, 1, 1)),
        ("whole_head", 1, (1, 1, 0, 3, 2, 0, 0)),
        ("whole_head", "3", (3, 2, 0, 2, 2, 1, 0)),
        ("whole_head", 10, (6, 3, 1, 1, 1, 1, 1)),
    ],
)
def test_counts(m, pool, cut, expected):
    assert m.counts(SAMPLE, "old", pool, cut) == dict(zip(m.COUNTS, expected, strict=True))


def test_totals_are_exact_and_cut_per_change(m):
    cases = table(
        x=change("aub", affected="abc", unaffected="u"),
        y=change("", affected="e", unaffected="v"),
        z=change("q", uncertain="q"),
    )
    row = m.totals(cases, "old", "unchanged", "all")
    assert [row[key] for key in ("cases", *m.COUNTS)] == [3, 4, 2, 1, 2, 1, 1, 0]
    assert row["precision"] == dict(numerator=2, denominator=3, value=2 / 3)
    assert row["recall"] == dict(numerator=2, denominator=4, value=0.5)
    assert row["f1"] == dict(numerator=4, denominator=7, value=4 / 7)
    # The empty queue of y never lends its slot to x.
    assert m.totals(cases, "old", "unchanged", 1)["selected"] == 2


@pytest.mark.parametrize(
    "case, precision, recall, f1",
    [
        (change(""), None, None, None),
        (change("q", uncertain="q", affected="a"), None, 0, None),
        (change("u", unaffected="u"), 0, None, None),
        (change("u", unaffected="u", affected="a"), 0, 0, 0),
        (change("a", affected="a"), 1, 1, 1),
    ],
)
def test_a_zero_denominator_is_undefined(m, case, precision, recall, f1):
    row = m.totals(table(x=case), "old", "unchanged", "all")
    assert [row[rate]["value"] for rate in m.RATES] == [precision, recall, f1]
    assert all((row[r]["value"] is None) == (row[r]["denominator"] == 0) for r in m.RATES)


# Two direct edits lead: d is affected and r is uncertain. c is never recommended.
LED = change("druab", affected="dabc", unaffected="u", uncertain="r", direct="dr")


@pytest.mark.parametrize(
    "pool, cut, free, fixed",
    [
        ("whole_head", 1, (0, 0, 3), (0, 0, 3)),
        ("whole_head", 3, (2, 0, 1), (1, 0, 2)),  # r keeps slot 2, so one hit is out of reach.
        ("whole_head", 5, (0, 1, 0), (0, 1, 0)),
        ("whole_head", "all", (0, 1, 0), (0, 1, 0)),
        ("unchanged", 1, (1, 0, 2), (1, 0, 2)),
        ("unchanged", "all", (0, 1, 0), (0, 1, 0)),
    ],
)
def test_headroom(m, pool, cut, free, fixed):
    parts = m.headroom(LED, "old", cut, pool)
    assert tuple(parts.values()) == free + fixed
    assert list(parts)[:3] == ["ordering", "membership", "unavoidable"]
    assert sum(free) == sum(fixed) == m.counts(LED, "old", pool, cut)["fn"]


def most_hits(labels, members, slots, held):
    """Best first K over every order that leaves the held ids in their slots."""
    lines = (line for line in permutations(members) if all(line[i] == s for i, s in held))
    return max(sum(labels[s] == "affected" for s in line[:slots]) for line in lines)


def test_headroom_against_every_arrangement(m):
    rng = random.Random(5)
    for _ in range(80):
        ids = "abcde"[: rng.randint(1, 5)]
        labels = {s: rng.choice(m.LABELS) for s in ids}
        order = rng.sample(ids, rng.randint(0, len(ids)))
        case = change(order, direct=[s for s in ids if rng.random() < 0.3]) | dict(labels=labels)
        for pool, cut in product(m.POOLS, m.CUTS):
            out = case["direct"] if pool == "unchanged" else []
            queue = [s for s in order if s not in out]
            slots = len(ids) if cut == "all" else int(cut)
            held = [(i, s) for i, s in enumerate(queue) if s in case["direct"]]
            total = sum(v == "affected" for s, v in labels.items() if s not in out)

            now = sum(labels[s] == "affected" for s in queue[:slots])
            everyone = [s for s in ids if s not in out]
            expected = []
            for kept in ((), held):
                reach, room = (most_hits(labels, ids, slots, kept) for ids in (queue, everyone))
                expected += [reach - now, room - reach, total - room]
            assert list(m.headroom(case, "old", cut, pool).values()) == expected
            assert min(expected) >= 0


def test_direct_edits_can_be_missing_or_behind(m):
    cases = table(
        behind=change("ar", affected="a", uncertain="r", direct="r"),
        front=change("ra", affected="a", uncertain="r", direct="r"),
        missing=change("a", affected="ad", direct="d"),
    )
    assert m.direct_edits(cases, "old") == dict(
        total=3, missing=[["missing", "d"]], behind=["behind"]
    )
    # A direct edit moved to the front by assumption would leave a negative bound here.
    assert m.headroom(cases["cases"]["behind"], "old", 1, "whole_head")["ordering_fixed"] == 0
    assert m.validate(cases) is cases
    with pytest.raises(ValueError, match="missing arm"):
        m.validate(cases, whole_head=["third"])
    with pytest.raises(ValueError, match=r"missing new: the whole head lacks .*'d'"):
        m.validate(cases, whole_head=["new"])
    del cases["cases"]["missing"]
    assert m.validate(cases, whole_head=PAIR) is cases


QUEUES = table(
    clean=change("u", unaffected="u"),
    empty=change("", affected="a"),
    hit=change("au", affected="ab", unaffected="u"),
    late=change("qua", affected="a", unaffected="u", uncertain="q"),
    miss=change("uv", affected="a", unaffected="uv"),
    open=change("a", affected="a", uncertain="w"),
    stray=change("xa", affected="a"),
    tie=change("uab", affected="ab", unaffected="u"),
)


@pytest.mark.parametrize(
    "name, value, eligible",
    [
        ("first_affected_rank", dict(ranks=[[1, 2], [2, 2], [3, 1]], missed=2), 7),
        ("mean_reciprocal_rank", (1 + 1 + 1 / 2 + 1 / 2 + 1 / 3) / 7, 7),
        # hit 1/2, tie (1/2 + 2/3)/2, miss 0, empty 0. Unknown ids omit late, open and stray.
        ("average_precision", (1 / 2 + 7 / 12) / 4, 4),
        ("hitless_queues", 2, 7),
        ("inspections_before_hit", dict(numerator=2, denominator=5, value=0.4), 5),
        ("review_slots", {"1": 7, "3": 14, "5": 14, "10": 14, "all": 14}, 8),
        ("uncertain_first", 1, 7),
    ],
)
def test_order_metrics(m, name, value, eligible):
    row = m.ranking(QUEUES, "old", "unchanged")[name]
    assert row["value"] == (pytest.approx(value) if isinstance(value, float) else value)
    assert (row["eligible"], row["omitted"]) == (eligible, 8 - eligible)
    assert row["unit"] and row["empty_queue"]


def test_order_metrics_at_each_cut(m):
    rows = m.ranking(QUEUES, "old", "unchanged")
    hits, unknown = rows["first_hit"], rows["unknown_exposure"]
    assert [(v["numerator"], v["denominator"]) for v in hits["value"].values()] == [
        (2, 7),
        *[(5, 7)] * 4,
    ]
    assert [(v["numerator"], v["denominator"]) for v in unknown["value"].values()] == [
        (2, 7),
        *[(2, 14)] * 4,
    ]
    assert (hits["omitted"], unknown["omitted"]) == (1, 1)


def test_order_metrics_respect_the_pool_and_undefined_values(m):
    cases = table(x=change("du", affected="d", unaffected="u", direct="d"))
    head, rest = (m.ranking(cases, "old", pool) for pool in ("whole_head", "unchanged"))
    assert head["mean_reciprocal_rank"]["value"] == head["average_precision"]["value"] == 1
    assert rest["mean_reciprocal_rank"]["value"] is rest["average_precision"]["value"] is None
    assert rest["first_hit"]["value"]["1"]["value"] is None
    assert rest["hitless_queues"]["value"] == 1
    nothing = m.ranking(table(x=change("")), "old", "unchanged")
    assert nothing["inspections_before_hit"]["value"]["value"] is None
    assert nothing["unknown_exposure"]["value"]["all"]["value"] is None
    assert nothing["review_slots"]["value"]["all"] == 0


def test_extremes_bound_every_reading_of_the_unknown_ids(m):
    row = m.extremes(table(x=SAMPLE), "old", "unchanged", "all")
    low, high = row["pessimistic"], row["optimistic"]
    assert [low[key] for key in ("tp", "fp", "fn", "tn")] == [2, 3, 2, 1]
    assert [high[key] for key in ("tp", "fp", "fn", "tn")] == [4, 1, 1, 2]
    readings = []
    for q, x, w in product((0, 1), repeat=3):  # q and x are picked and w is omitted.
        readings.append(exact_rates(2 + q + x, 1 + 2 - q - x, 1 + w))
    for rate, values in zip(m.RATES, zip(*readings, strict=True), strict=True):
        ends = [Fraction(v[rate]["numerator"], v[rate]["denominator"]) for v in (low, high)]
        assert ends == [min(values), max(values)]


MOVED = table(
    w1=change("x", "", family="two"),
    x=change("aubv", "caqwb", affected="abc", unaffected="uvw", uncertain="q", protected="bv"),
    y=change("a", affected="a"),
    z=change("au", "u", affected="a", unaffected="u", family="two"),
)


def test_compare_names_every_moved_id(m):
    row = m.compare(MOVED, *PAIR, "unchanged", "all")
    assert row["totals"] == dict(zip(MOVES.split(), (1, 1, 2, 1, 1, 1, 0, 4, 1), strict=True))
    assert list(row["cases"]) == ["w1", "x", "z"] and row["same_picks"] == 1
    assert row["cases"]["x"] == dict(
        family="one",
        gained=["c"],
        lost=[],
        dropped=["u", "v"],
        added=["w"],
        unknown_in=["q"],
        unknown_out=[],
        displaced=[],
        withdrawn=["u", "v"],
        protected_withdrawn=["v"],
    )
    assert list(row["families"]) == ["one", "two"]
    assert row["families"]["one"]["dropped"] == [["x", "u"], ["x", "v"]]
    assert row["families"]["two"]["lost"] == [["z", "a"]]
    assert row["families"]["two"]["unknown_out"] == [["w1", "x"]]
    assert row["first_harmful"]["case"] == "z" and row["first_harmful"]["lost"] == ["a"]
    assert row["first_extra"]["case"] == "x" and row["first_extra"]["added"] == ["w"]


def test_a_cut_displaces_what_it_still_recommends(m):
    row = m.compare(MOVED, *PAIR, "unchanged", 3)
    assert row["first_harmful"]["case"] == "x"
    x = row["cases"]["x"]
    assert (x["lost"], x["displaced"], x["withdrawn"]) == (["b"], ["b"], ["u"])
    assert x["protected_withdrawn"] == []  # b is protected and still recommended at slot 5.
    assert m.compare(MOVED, "old", "old", "unchanged", 3)["first_harmful"] is None


def test_concentration_orders_ties_by_name(m):
    def shares(cases):
        rows = m.concentration(cases, *PAIR, "unchanged", "all")
        return [
            (r["family"], *((r[k]["numerator"], r[k]["denominator"]) for k in m.EFFECTS))
            for r in rows
        ]

    assert shares(MOVED) == [
        ("one", (1, 1), (0, 1), (2, 2), (1, 1)),
        ("two", (0, 1), (1, 1), (0, 2), (0, 1)),
    ]
    gain = [change("", "a", affected="a", family=name) for name in ("beta", "alpha")]
    still = change("a", affected="a", family="aaa")
    unknown = change("", "q", uncertain="q", family="aab")
    assert shares(table(p=gain[0], q=gain[1], r=still, s=unknown)) == [
        ("alpha", (1, 2), (0, 0), (0, 0), (0, 0)),
        ("beta", (1, 2), (0, 0), (0, 0), (0, 0)),
    ]


# Affected tests, then (TP, FP) of each arm. Two families are equal, which leaves tied draws.
FAMILIES = dict(p=(3, (2, 2), (2, 3)), q=(3, (3, 1), (1, 1)), r=(3, (0, 3), (1, 2)))
FAMILIES["s"] = FAMILIES["p"]


def resamples(strata):
    """Exact difference of each rate for every equally likely draw of whole families."""
    urns = (product(names, repeat=len(names)) for names in strata)
    found = []
    for parts in product(*urns):
        drawn = [FAMILIES[name] for part in parts for name in part]
        total = sum(row[0] for row in drawn)
        arms = []
        for arm in (1, 2):
            tp, fp = (sum(row[arm][i] for row in drawn) for i in (0, 1))
            arms.append(exact_rates(tp, fp, total - tp))
        found.append([b - a for a, b in zip(*arms, strict=True)])
    return [sorted(column) for column in zip(*found, strict=True)]


@pytest.mark.parametrize("strata, size", [(["pqrs"], 256), (["pq", "rs"], 16)])
def test_bootstrap_matches_exhaustive_enumeration(m, strata, size):
    cases = table(
        **{
            name: amounts(*row, family=name, stratum="first" if name in strata[0] else "second")
            for name, row in FAMILIES.items()
        }
    )
    drawn = m.bootstrap(cases, *PAIR, "unchanged", "all", 20_000, 7, stratified=len(strata) > 1)
    assert drawn["families"] == 4 and sum(drawn["strata"].values()) == 4
    for rate, values in zip(m.RATES, resamples(strata), strict=True):
        assert len(values) == size
        # The tail values hold for nearby shares too, so sampling noise cannot move them.
        for end, share in (("low", 0.025), ("high", 0.975)):
            near = {values[int(size * (share + slack))] for slack in (-0.008, 0, 0.008)}
            assert len(near) == 1
            assert drawn["difference"][rate][end] == pytest.approx(float(near.pop()), abs=1e-12)
        below = sum(v < 0 for v in values) / size
        assert drawn["difference"][rate]["below_zero"] / 20_000 == pytest.approx(below, abs=0.02)


def test_the_fast_path_equals_scoring_each_resampled_table(m):
    cases = {f"{n} {f}": amounts(*FAMILIES[f], family=f) for f in FAMILIES for n in (1, 2)}
    cases["3 q"] = change("u", "q", uncertain="q", unaffected="u", affected="a", family="q")
    strata = dict(first="qs", second="pr")
    for case in cases.values():
        case["stratum"] = "first" if case["family"] in strata["first"] else "second"
    draws, rng, found = 80, random.Random(9), []
    for _ in range(draws):
        copies = {}
        for names in strata.values():
            for drawn in [rng.choice(names) for _ in names]:
                members = [case for case in cases.values() if case["family"] == drawn]
                copies |= {f"copy {len(copies) + i}": case for i, case in enumerate(members)}
        both = [m.totals(table(**copies), arm, "unchanged", 3) for arm in PAIR]
        found.append([both[1][rate]["value"] - both[0][rate]["value"] for rate in m.RATES])
    fast = m.bootstrap(table(**cases), *PAIR, "unchanged", 3, draws, 9, stratified=True)
    for rate, values in zip(m.RATES, zip(*found, strict=True), strict=True):
        row, values = fast["difference"][rate], sorted(values)
        assert (row["low"], row["high"]) == (values[2], values[78])
        assert row["below_zero"] == sum(v < 0 for v in values)


def test_undefined_draws_are_counted(m):
    cases = table(
        known=change("a", "ab", affected="ab", family="known"),
        unknown=change("q", uncertain="q", family="unknown"),
    )
    row = m.bootstrap(cases, *PAIR, "unchanged", "all", draws=4000, seed=3)["difference"]
    # One draw in four holds only the unknown family and defines no rate.
    assert all(row[rate]["undefined"] == row["recall"]["undefined"] for rate in m.RATES)
    assert row["recall"]["undefined"] / 4000 == pytest.approx(0.25, abs=0.03)
    assert row["recall"]["low"] == row["recall"]["high"] == 0.5
    alone = m.bootstrap(table(x=cases["cases"]["unknown"]), *PAIR, "unchanged", "all", 5)
    assert alone["observed"] == dict.fromkeys(m.RATES)
    assert alone["difference"]["f1"] == dict(
        low=None, high=None, undefined=5, below_zero=0, above_zero=0
    )


def test_a_family_moves_as_one_and_both_arms_share_the_draw(m):
    gain, loss = amounts(2, (1, 0), (2, 0)), amounts(2, (2, 1), (1, 0))
    together = m.bootstrap(table(x=gain, y=loss), *PAIR, "unchanged", "all", 200)
    assert together["cases"] == 2 and together["families"] == 1
    # TP 3, FP 1, FN 1 becomes TP 3, FP 0, FN 1.
    assert together["observed"] == pytest.approx(dict(precision=1 / 4, recall=0, f1=6 / 7 - 6 / 8))
    for rate in m.RATES:
        row = together["difference"][rate]
        assert row["low"] == row["high"] == together["observed"][rate]
    apart = table(
        x=gain | dict(family="g", stratum="first"), y=loss | dict(family="l", stratum="second")
    )
    pooled = m.bootstrap(apart, *PAIR, "unchanged", "all", 200)
    assert pooled["difference"]["recall"]["low"] == -0.5
    assert pooled["difference"]["recall"]["high"] == 0.5
    # One family per stratum always returns the observed sample.
    fixed = m.bootstrap(apart, *PAIR, "unchanged", "all", 200, stratified=True)
    assert fixed["strata"] == dict(first=1, second=1)
    assert fixed["difference"]["recall"]["low"] == fixed["difference"]["recall"]["high"] == 0
    same = m.bootstrap(apart, "old", "old", "unchanged", "all", 200)["difference"]
    assert all(row["low"] == row["high"] == row["above_zero"] == 0 for row in same.values())


def test_seeds_reproduce(m):
    cases = table(**{name: amounts(*row, family=name) for name, row in FAMILIES.items()})
    point = (cases, *PAIR, "unchanged", "all")
    assert m.bootstrap(*point, seed=1) == m.bootstrap(*point, seed=1)
    assert m.bootstrap(*point, seed=1)["difference"] != m.bootstrap(*point, seed=2)["difference"]
    with pytest.raises(ValueError, match="No draws"):
        m.bootstrap(*point, draws=0)


def test_a_family_in_two_strata_cannot_be_resampled_apart(m):
    cases = table(x=change("a", affected="a"), y=change("a", affected="a", stratum="other"))
    assert m.divided(cases) == ["one"]
    with pytest.raises(ValueError, match="two strata"):
        m.bootstrap(cases, *PAIR, "unchanged", "all", 5, stratified=True)
    result = m.evaluate(cases, *PAIR, draws=5)["populations"]
    assert list(result) == ["all", "stratum main", "stratum other"]
    assert result["all"]["comparison"]["unchanged"]["all"]["stratified"] is None


def test_leave_one_family_out(m):
    cases = table(
        a=amounts(1, (1, 0), (1, 1), family="g"),
        b=amounts(2, (1, 1), (2, 1), family="f"),
        c=change("", family="idle"),
    )
    rows = m.leave_one_out(cases, *PAIR, "unchanged", "all")
    # Without f, precision falls from 1/1 to 1/2. Without g, it rises from 1/2 to 2/3.
    assert rows["precision"] == dict(
        low=-0.5, low_family="f", high=2 / 3 - 1 / 2, high_family="g", undefined=0
    )
    assert rows["recall"] == dict(low=0, low_family="f", high=0.5, high_family="g", undefined=0)
    twins = {name: amounts(2, (1, 0), (2, 0), family=name) for name in ("b", "a")}
    tied = m.leave_one_out(table(**twins), *PAIR, "unchanged", "all")["recall"]
    assert (tied["low"], tied["low_family"], tied["high_family"]) == (0.5, "a", "a")
    single = m.leave_one_out(table(x=twins["a"]), *PAIR, "unchanged", "all")["recall"]
    assert single == dict(low=None, low_family=None, high=None, high_family=None, undefined=1)


def reordered(value, arrange):
    """The same table with the keys of every object in another order."""
    if isinstance(value, dict):
        return dict(arrange([(key, reordered(v, arrange)) for key, v in value.items()]))
    return [reordered(v, arrange) for v in value] if isinstance(value, list) else value


def mixed_table():
    """Two strata that change places when the cases are reversed."""
    cases = {name: amounts(*row, family=name) for name, row in FAMILIES.items()}
    cases |= {"m-" + name: case for name, case in deepcopy(MOVED["cases"]).items()}
    cases["m-x"]["stratum"] = cases["m-y"]["stratum"] = "second"
    for name in ("late", "early"):
        cases[name] = change("ar", affected="ae", uncertain="r", direct="re", family=name)
        cases[name]["stratum"] = "second"
    return table(sample=deepcopy(SAMPLE) | dict(family="sample"), **cases)


def test_key_order_never_changes_the_bytes(m):
    cases = mixed_table()
    first = m.evaluate(cases, *PAIR, draws=60)
    edits = first["populations"]["all"]["arms"]["old"]["direct_edits"]
    assert edits["missing"] == [["early", "e"], ["late", "e"]]
    rng = random.Random(4)
    for arrange in (reversed, lambda items: rng.sample(items, len(items))):
        again = m.evaluate(reordered(cases, arrange), *PAIR, draws=60)
        assert json.dumps(again) == json.dumps(first)
        assert m.render(again) == m.render(first)


@pytest.mark.parametrize(
    "path, value, message",
    [
        (("version",), 2, "unknown version"),
        (("version",), True, "unknown version"),
        (("arms",), [], "missing arm"),
        (("arms",), ["old", "old"], "duplicate"),
        (("arms",), ["old"], "x orders: unknown .'new'"),
        (("arms",), ["old", "new", "third"], "x orders: missing .'third'"),
        (("cases",), {}, "no cases"),
        (("notes",), "", "Table: unknown .'notes'"),
        (("cases", "x"), {}, "x: missing"),
        (("cases", "x", "repository"), "r", "x: unknown .'repository'"),
        (("cases", "x", "family"), "", "blank family"),
        (("cases", "x", "stratum"), None, "blank stratum"),
        (("cases", "x", "labels"), ["a"], "expected a label"),
        (("cases", "x", "labels", "a"), "maybe", "unknown labels .'maybe'"),
        (("cases", "x", "labels", "a"), "unclassified", "unknown labels .'unclassified'"),
        (("cases", "x", "labels", "a"), None, "unknown labels .'None'"),
        (("cases", "x", "direct"), ["d", "d"], "x direct: duplicate .'d'"),
        (("cases", "x", "protected"), "d", "x protected: expected a list"),
        (("cases", "x", "orders", "new"), ["a", "b", "a"], "x new: duplicate .'a'"),
        (("cases", "x", "orders", "new"), ["a", 3], "x new: expected a list"),
    ],
)
def test_malformed_tables_are_refused(m, path, value, message):
    cases = table(x=deepcopy(SAMPLE))
    place = cases
    for key in path[:-1]:
        place = place[key]
    place[path[-1]] = value
    for check in (m.validate, m.evaluate):
        with pytest.raises(ValueError, match=message):
            check(cases)


@pytest.mark.parametrize(
    "case, arm, pool, cut, message",
    [
        (SAMPLE, "third", "unchanged", 1, "Missing arm"),
        (SAMPLE, "old", "head", 1, "Unknown pool"),
        (SAMPLE, "old", "unchanged", 2, "Unknown cut"),
        (SAMPLE, "old", "unchanged", True, "Unknown cut"),
        (change("aa", affected="a"), "old", "unchanged", 1, "Duplicate id"),
        (change("a") | dict(labels=dict(a="Affected")), "old", "unchanged", 1, "Unknown label"),
    ],
)
def test_a_single_change_is_checked_too(m, case, arm, pool, cut, message):
    with pytest.raises(ValueError, match=message):
        m.counts(case, arm, pool, cut)


def test_repeated_json_keys_are_refused(m, tmp_path):
    path = tmp_path / "table.json"
    path.write_text(json.dumps(table(x=SAMPLE)))
    assert m.load(path) == table(x=SAMPLE)
    # A plain parser would keep only the second label of a.
    path.write_text(path.read_text().replace('"a": ', '"a": "unaffected", "a": ', 1))
    with pytest.raises(ValueError, match="JSON keys: duplicate .'a'"):
        m.load(path)


def test_command_line(m, tmp_path, capsys):
    cases, path, other = mixed_table(), tmp_path / "table.json", tmp_path / "reversed.json"
    path.write_text(json.dumps(cases))
    other.write_text(json.dumps(reordered(cases, reversed)))
    options = ["--left", "old", "--right", "new", "--draws", "40", "--seed", "5"]
    m.main([str(path), *options])
    assert json.loads(capsys.readouterr().out) == m.evaluate(cases, *PAIR, draws=40, seed=5)
    m.main([str(path), "--stratum", "second"])
    alone = json.loads(capsys.readouterr().out)["populations"]
    assert alone["all"]["cases"] == 4 and "comparison" not in alone["all"]
    for wrong, message in (
        (["--left", "old"], "both arms"),
        (["--left", "old", "--right", "third"], "Unknown arm"),
        (["--stratum", "third"], "Unknown strata"),
    ):
        with pytest.raises(ValueError, match=message):
            m.main([str(path), *wrong])
    # Another hash seed and another key order must print the same bytes.
    for seed, style in (("11", []), ("73", ["--markdown"])):
        m.main([str(path), *options, *style])
        done = subprocess.run(
            [sys.executable, "-m", "scripts.review_metrics", str(other), *options, *style],
            cwd=ROOT,
            env=os.environ | dict(PYTHONHASHSEED=seed, PYTHONIOENCODING="utf-8"),
            capture_output=True,
            check=True,
        )
        assert done.stdout.decode() == capsys.readouterr().out


@pytest.mark.parametrize(
    "row",
    [
        # Picked, TP, FP, FN, TN, uncertain, unclassified, then the three rates.
        "old | unchanged | all | 8 | 4 | 3 | 1 | 1 | 0 | 1 | "
        "57.14% (4/7) | 80.00% (4/5) | 66.67% (8/12)",
        "new | unchanged | all | 7 | 4 | 2 | 1 | 2 | 1 | 0 | "
        "66.67% (4/6) | 80.00% (4/5) | 72.73% (8/11)",
        # FN with its three causes, twice.
        "old | unchanged | all | 1 | 0 | 1 | 0 | 0 | 1 | 0",
        "old | unchanged | all | 50.00% (4/8) to 62.50% (5/8) | 66.67% (4/6) to 83.33% (5/6) | "
        "57.14% (8/14) to 71.43% (10/14)",
        # Every move in the order of the header, then the first harmful change.
        "unchanged | all | 1 | 1 | 2 | 1 | 1 | 1 | 0 | 4 | 1 | z: `a`",
        # Observed, interval, undefined draws, strata apart, one family out. Alone, family one
        # moves from 3/4 to 4/4 recall and family two from 1/1 to 0/1.
        "unchanged | all | recall | +0.00 | -100.00 to +25.00 | 0 | — | -100.00 to +25.00",
        "unchanged | all | precision | +9.52 | -50.00 to +20.00 | 0 | — | -50.00 to +20.00",
        "two | 0.00% (0/1) | 100.00% (1/1) | 0.00% (0/2) | 0.00% (0/1)",
        "x | one | `c` | — | `u`, `v` | `w`",
    ],
)
def test_markdown_rows(m, tmp_path, capsys, row):
    path = tmp_path / "table.json"
    path.write_text(json.dumps(MOVED))
    m.main([str(path), "--left", "old", "--right", "new", "--draws", "200", "--markdown"])
    assert f"| {row} |" in capsys.readouterr().out.splitlines()


def test_names_cannot_break_a_markdown_row(m):
    odd = "tests/a|b.py::test_`x`\n| y"
    case = change("", affected="z", family="a|b") | dict(labels={odd: "affected"})
    case["orders"]["new"] = [odd]
    text = m.render(m.evaluate(table(**{"c|\nd": case}), *PAIR, draws=5))
    rows = [line for line in text.splitlines() if line.startswith("|")]
    assert sum("tests/a\\|b.py::test_'x' \\| y" in row for row in rows) == 1
    for block in re.findall(r"(?:^\|.*\n)+", text + "\n", re.M):
        assert len({len(re.split(r"(?<!\\)\|", line)) for line in block.splitlines()}) == 1


def test_only_the_standard_library_is_imported(m):
    found = set()
    for node in ast.walk(ast.parse(Path(m.__file__).read_text())):
        if isinstance(node, ast.Import):
            found.update(alias.name.partition(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert not node.level
            found.add(node.module.partition(".")[0])
    assert found and found <= sys.stdlib_module_names


def test_existing_scorers_agree(m, monkeypatch):
    from scripts import atlas_metrics, semantic_metrics

    names = dict(uncertain="uncertain_selected", unclassified="unclassified_selected")
    rng = random.Random(29)
    for _ in range(12):
        cases = {}
        for number in range(rng.randint(2, 9)):
            ids = "abcdefghijklmnop"[: rng.randint(1, 16)]
            labels = {s: rng.choices(m.LABELS, (5, 5, 1))[0] for s in ids if rng.random() < 0.95}
            case = change(
                *(rng.sample(ids, rng.randint(0, len(ids))) for _ in PAIR),
                direct=[s for s in ids if s in labels and rng.random() < 0.1],
                family=f"family {rng.randint(0, 4)}",
            )
            cases[f"case {number}"] = case | dict(labels=labels)
        whole = m.validate(table(**cases))
        for arm, pool, cut in product(PAIR, m.POOLS, m.CUTS):
            rows = []
            for case in cases.values():
                # The older scorers want an explicit label for an unclassified pick.
                stray = [s for s in case["orders"][arm] if s not in case["labels"]]
                full = case["labels"] | dict.fromkeys(stray, "unclassified")
                source = case | dict(labels=full, orders=dict(shipped=case["orders"][arm]))
                rows.append(semantic_metrics.score(source, "shipped", pool, cut))
            mine = m.totals(whole, arm, pool, cut)
            theirs = semantic_metrics.aggregate(rows)
            assert all(mine[key] == theirs[names.get(key, key)] for key in m.COUNTS)
            assert [mine["precision"], mine["recall"]] == [theirs["precision"], theirs["recall"]]
            assert mine["f1"]["value"] == theirs["f1"]
            total = {"affected": mine["tp"] + mine["fn"]} | theirs
            for key in names:
                total[key + "_omitted"] = theirs[key] - theirs[key + "_selected"]
            # The older bounds also count omitted ids without a label. A table cannot list those.
            total["unclassified_omitted"] = 0
            limits, ends = atlas_metrics.bounds(total), m.extremes(whole, arm, pool, cut)
            for rate in ("precision", "recall"):
                assert [end[rate] for end in ends.values()] == limits[rate]
            if cut == "all":
                order = m.ranking(whole, arm, pool)
                for key, name in (
                    ("mean_reciprocal_rank", "reciprocal_rank"),
                    ("average_precision", "average_precision"),
                ):
                    saved = theirs["macro"][name]
                    assert order[key]["eligible"] == saved["defined"]
                    assert order[key]["value"] == (
                        None if saved["value"] is None else pytest.approx(saved["value"])
                    )
        point = ("unchanged", "all")
        matrix = {
            cid: {arm: m.counts(case, arm, *point) for arm in PAIR} for cid, case in cases.items()
        }
        monkeypatch.setattr(atlas_metrics, "view", lambda cell, arm: cell[arm])
        named = {cid: dict(population="", repository=c["family"]) for cid, c in cases.items()}
        older = atlas_metrics.paired(named, matrix, *PAIR, draws=150)
        newer = m.bootstrap(whole, *PAIR, *point, draws=150, seed=older["seed"])
        assert older["clusters"] == newer["families"]
        for rate, row in older["difference"].items():
            now = newer["difference"][rate]
            assert (row["low"], row["high"]) == (now["low"], now["high"])
            assert row["defined"] == 150 - now["undefined"]


def write_chain(folder, edit=None):
    """Four small reports, each pinned by its successor, and the tracked receipt."""

    def step(retained, **claims):
        return dict(one=dict(retained=list(retained), withdrawn=[], claims=claims))

    oldest = dict(lifecycle=dict(c=dict(action="retain"), a=dict(action="remove")))
    older = dict(decisions=dict(b=dict(action="retain"), a=dict(action="add")), reference=oldest)
    source = dict(
        repository="r",
        population="p",
        labels=dict(a="affected", b="affected", c="affected", u="unaffected", x="unclassified"),
        direct=["u"],
        orders=dict(combined=["u"]),
        decisions=dict(u=dict(action="retain")),
        reference=older,
    )
    reports = {
        "meridian-v1/report.json": dict(version="meridian-v1", cases=dict(one=source)),
        "constructor-flow-v1.json": dict(version="constructor-flow-v1", cases=step("u", b={})),
        "logging-delivery-v1.json": dict(version="logging-delivery-v1", cases=step("ub")),
        "fixture-runner-v1.json": dict(
            version="fixture-runner-v1", cases=step("ub", c={}, a={}), totals="never read"
        ),
    }
    if edit:
        edit(reports)
    pin = ""
    for name, report in reports.items():
        # The constructor report keeps its real parent under another key.
        parent = dict(meridian=pin, parent="side") if "constructor" in name else dict(parent=pin)
        path = folder / "reports" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report if "meridian" in name else report | parent))
        pin = hashlib.sha256(path.read_bytes()).hexdigest()
    receipt = folder / "datasets/fixture-runner-v1/receipt.json"
    receipt.parent.mkdir(parents=True)
    receipt.write_text(json.dumps(dict(sha256=pin)))
    return folder / "reports/fixture-runner-v1.json"


def test_report_reader_rebuilds_each_order(m, tmp_path, capsys):
    path = write_chain(tmp_path)
    result = m.from_report(path)
    assert result["arms"] == [
        "meridian-v1",
        "constructor-flow-v1",
        "logging-delivery-v1",
        "fixture-runner-v1",
    ]
    case = result["cases"]["one"]
    assert ["".join(order) for order in case["orders"].values()] == ["u", "ub", "ub", "ubac"]
    assert (case["family"], case["stratum"], case["direct"]) == ("r", "p", ["u"])
    assert case["protected"] == ["b", "c", "u"] and "x" not in case["labels"]
    m.main([str(path), "--report"])
    assert json.loads(capsys.readouterr().out) == m.evaluate(result)


def test_the_oldest_decisions_are_complete_and_authentic(m, tmp_path):
    folder = REPORT.parents[1] / "datasets/lifecycle-flow-v1"
    known = m.lifecycle(folder)
    assert len(known) == 454
    actions = {row["action"] for rows in known.values() for row in rows.values()}
    assert actions == {"retain", "add", "remove", "upgrade"}
    name, rows = next((name, rows) for name, rows in known.items() if rows)
    # A change that already has the level keeps it, and only the last level is completed.
    given = {name: dict(reference=dict(decisions={})), "later": dict(lifecycle={}, reference=None)}
    assert m.entire(given, folder) == {
        name: dict(reference=dict(decisions={}, lifecycle=rows)),
        "later": dict(lifecycle={}, reference=None),
    }
    with pytest.raises(ValueError, match="other: no lifecycle decisions"):
        m.entire(dict(other={}), folder)
    for changed in ("pins.json", "first-result.json", "fresh-first.json"):
        for file in ("pins.json", "first-result.json", "fresh-first.json"):
            raw = (folder / file).read_bytes()
            (tmp_path / file).write_bytes(raw + b"\n" if file == changed else raw)
        with pytest.raises(ValueError, match="Another lifecycle study|not the recorded bytes"):
            m.lifecycle(tmp_path)


def detach(reports):
    reports["logging-delivery-v1.json"]["cases"]["one"]["retained"] = ["b", "u"]


def withdraw(reports):
    reports["fixture-runner-v1.json"]["cases"]["one"]["withdrawn"] = ["u"]


def rename(reports):
    cases = reports["logging-delivery-v1.json"]["cases"]
    cases["two"] = cases.pop("one")


@pytest.mark.parametrize(
    "edit, message",
    [
        (detach, "one: logging-delivery-v1 does not extend"),
        (withdraw, "one: fixture-runner-v1 does not extend"),
        (rename, "logging-delivery-v1: other cases"),
    ],
)
def test_report_reader_refuses_drift(m, tmp_path, edit, message):
    with pytest.raises(ValueError, match=message):
        m.from_report(write_chain(tmp_path, edit))


@pytest.mark.parametrize(
    "name", ["fixture-runner-v1.json", "constructor-flow-v1.json", "meridian-v1/report.json"]
)
def test_report_reader_refuses_other_bytes(m, tmp_path, name):
    path = write_chain(tmp_path)
    file = path.parent / name
    file.write_bytes(file.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="not the recorded bytes"):
        m.from_report(path)


@pytest.fixture(scope="module")
def published(m):
    absent = [n for n in (REPORT.name, *m.ANCESTORS) if not (REPORT.parent / n).is_file()]
    if absent:
        pytest.skip(f"reports/ is ignored and lacks {absent}. Run make evaluate-fixture-runner.")
    whole = m.from_report(REPORT)
    panel = {cid: case for cid, case in whole["cases"].items() if cid.startswith("meridian_")}
    assert panel == m.subset(whole, ["meridian-general", "meridian-enriched"])["cases"]
    return dict(history=whole, panel=whole | dict(cases=panel))


@pytest.mark.parametrize(
    "group, cut, expected",
    [
        # TP, FP, uncertain picked, FN, ordering, membership, unavoidable.
        ("panel", 1, (16, 3, 0, 51, 3, 5, 43)),
        ("panel", 3, (33, 11, 0, 34, 3, 12, 19)),
        ("panel", 5, (44, 21, 0, 23, 4, 13, 6)),
        ("panel", 10, (51, 35, 2, 16, 3, 13, 0)),
        ("panel", "all", (54, 47, 2, 13, 0, 13, 0)),
        ("history", 1, (234, 64, 218, 1294, 36, 21, 1237)),
        ("history", 3, (447, 161, 359, 1081, 61, 45, 975)),
        ("history", 5, (607, 244, 371, 921, 75, 60, 786)),
        ("history", 10, (860, 383, 387, 668, 73, 76, 519)),
        ("history", "all", (1447, 770, 413, 81, 0, 81, 0)),
    ],
)
def test_published_headroom(m, published, group, cut, expected):
    arm = published[group]["arms"][-1]
    row = m.totals(published[group], arm, "unchanged", cut)
    room = m.headroom_totals(published[group], arm, "unchanged", cut)
    parts = [room[key] for key in ("ordering", "membership", "unavoidable")]
    assert (row["tp"], row["fp"], row["uncertain"], row["fn"], *parts) == expected
    assert sum(parts) == row["fn"]


@pytest.mark.parametrize(
    "group, arm, pool, expected",
    [
        # Picked, TP, FP, FN, TN, uncertain, without a cut.
        ("panel", "meridian-v1", "unchanged", (77, 28, 47, 39, 112, 2)),
        ("panel", "constructor-flow-v1", "unchanged", (86, 37, 47, 30, 112, 2)),
        ("panel", "logging-delivery-v1", "unchanged", (96, 47, 47, 20, 112, 2)),
        ("panel", "fixture-runner-v1", "unchanged", (103, 54, 47, 13, 112, 2)),
        ("panel", "fixture-runner-v1", "whole_head", (120, 71, 47, 13, 112, 2)),
        ("history", "fixture-runner-v1", "unchanged", (2630, 1447, 770, 81, 1351, 413)),
        ("history", "fixture-runner-v1", "whole_head", (2875, 1691, 770, 84, 1351, 414)),
    ],
)
def test_published_counts(m, published, group, arm, pool, expected):
    row = m.totals(published[group], arm, pool, "all")
    assert tuple(row[key] for key in m.COUNTS[:-1]) == expected
    assert row["unclassified"] == 0


def test_every_saved_total(m, published):
    saved = json.loads(REPORT.read_bytes())["totals"]
    homes = {"project/" + case["family"]: {} for case in published["history"]["cases"].values()}
    for cid, case in published["history"]["cases"].items():
        homes["project/" + case["family"]][cid] = case
    groups = homes | dict(
        history=published["history"]["cases"], previous_panel=published["panel"]["cases"]
    )
    assert saved.keys() == groups.keys()
    seen = 0
    for name, pools in saved.items():
        part = published["history"] | dict(cases=groups[name])
        for pool, cut in product(m.POOLS, m.CUTS):
            for arm, side in zip(part["arms"][-2:], ("before", "after"), strict=True):
                now, old = m.totals(part, arm, pool, cut), pools[pool][cut][side]
                assert [now[key] for key in ("cases", "selected", "tp", "fp", "fn", "tn")] == [
                    old[key] for key in ("cases", "selected", "tp", "fp", "fn", "tn")
                ]
                assert now["uncertain"] == old["uncertain_selected"]
                assert [now["precision"], now["recall"]] == [old["precision"], old["recall"]]
                assert now["f1"]["value"] == old["f1"]
                seen += 1
    assert seen == 3980


def test_direct_edits_in_the_published_history(m, published):
    arm = published["history"]["arms"][-1]
    row = m.direct_edits(published["history"], arm)
    assert (row["total"], len(row["missing"]), len(row["behind"])) == (248, 3, 2)
    with pytest.raises(ValueError, match="whole head lacks"):
        m.validate(published["history"], whole_head=[arm])
    assert m.validate(published["panel"], whole_head=published["panel"]["arms"])


def test_published_intervals(m, published):
    folder, pins = REPORT.parent / "meridian-v1", ROOT / "datasets/meridian-v1/pins.json"
    if not (folder / "summary.json").is_file():
        pytest.skip(
            "reports/ is ignored and lacks the Meridian summary. Run make evaluate-meridian."
        )
    raw = {name: (folder / f"{name}.json").read_bytes() for name in ("summary", "report")}
    for name, value in raw.items():
        assert hashlib.sha256(value).hexdigest() == json.loads(pins.read_bytes())[name]
    group = json.loads(raw["summary"])["groups"]["development"]
    source = json.loads(raw["report"])["cases"]
    arms = ["shipped", "prism", "combined"]
    # The published project clusters leave out four authored and control populations.
    skipped = {"authored", "derived", "control", "response-control"}
    cases = {
        cid: published["history"]["cases"][cid]
        | dict(orders={arm: source[cid]["orders"][arm] for arm in arms})
        for cid in group["ids"]
        if source[cid]["population"] not in skipped
    }
    whole = m.validate(dict(version=1, arms=arms, cases=cases))
    for left in ("shipped", "prism"):
        saved = group["paired"][left + "/combined"]
        row = m.bootstrap(
            whole, left, "combined", "unchanged", "all", saved["draws"], saved["seed"]
        )
        assert row["families"] == saved["clusters"] == 169
        for rate, old in saved["difference"].items():
            now = row["difference"][rate]
            assert (now["low"], now["high"]) == (old["low"], old["high"])
            assert now["undefined"] == saved["draws"] - old["defined"]

"""Development replay only. The archived program stays inert."""

import itertools
import json
from copy import deepcopy
from operator import ge, gt, le, lt
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCREEN = ROOT / "datasets/horizon-v1/screen"
TEST = "test/test_ops.py"
EDGE = TEST + "::test_ineq_join_edges"
DATES = TEST + "::test_fuzzy_join_datetime"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


@pytest.fixture
def pair():
    return json.loads((SCREEN / "horizon_005.json").read_bytes())["inputs"]


def edit(pair, old, new, *, path=TEST, sides=("base", "head")):
    for side in sides:
        files = pair[side]["files"]
        assert old in files[path]
        files[path] = files[path].replace(old, new, 1)


def test_decisions_and_budgets():
    from scripts import evaluate_missed_tests as review

    a = review.replay()
    assert a == review.replay(reverse=True)
    rows = a["cases"]
    assert sum(len(c["claims"]) for c in rows.values()) == 4
    assert sum(len(c["direct"]) for c in rows.values()) == 1
    for c in rows.values():
        previous = []
        for arm in review.ARMS:
            order = c["orders"][arm]
            assert order[: len(previous)] == previous
            previous = order
    assert [a["primary"][name]["all"]["tp"] for name in review.ARMS] == [0, 19, 21, 23, 25]
    for arm, affected, extras in (("literal", 22, 1), ("conditional", 24, 1)):
        assert a["second"][arm]["all"]["tp"] == affected
        assert a["second"][arm]["all"]["fp"] == extras
    assert rows["horizon_005"]["disagreements"][EDGE] == ["affected", "unaffected"]
    for draft in ("primary", "second"):
        for b in ("1", "3", "5", "10", "all"):
            scores = [a[draft][arm][b] for arm in review.ARMS]
            assert all(sum(row.values()) == 51 for row in scores)
            assert all(r["uncertain"] == 0 for r in scores)
            assert [r["tp"] for r in scores] == sorted(r["tp"] for r in scores)
    assert a["primary"]["conditional"]["10"]["tp"] == 24


def test_unequal_zip_and_earlier_join(pair):
    from scripts import join_reach, join_reach_check

    rows = join_reach.propose(pair)
    join_reach_check.check(pair, rows)
    assert rows[EDGE]["inputs"]["rows"] == [3, 3]
    assert rows[EDGE]["inputs"]["guard"] == dict(
        shorter="left", query=[1, 3], lookup=[10, 30], relation="<"
    )
    assert rows[DATES]["inputs"]["matches"] == [[0, 0], [2, 2], [2, 3]]
    assert [x["site"][0] for x in rows[EDGE]["head"]] == [356, 727, 521, 816]
    assert [x["site"][0] for x in rows[DATES]["base"]] == [79, 485, 519, 816]
    for sid, row in rows.items():
        assert row["base"][0]["symbol"] == row["head"][0]["symbol"] == sid
        assert bool(row["inputs"]["example"]) == ("generated-example" in row["assumptions"])
        assert row["base"][-1]["site"] == [816, 4, 816, 94]
        assert row["head"][-1]["site"] == [816, 4, 823, 98]


def test_disjoint_vs_cartesian_truth_table():
    from scripts.join_reach import disjoint

    columns = [list(c) for n in range(4) for c in itertools.product(range(3), repeat=n)]
    for left, right in itertools.product(columns, repeat=2):
        for how, cmp in (("<", lt), ("<=", le), (">", gt), (">=", ge)):
            separate = bool(left and right) and (max(left) < min(right) or max(right) < min(left))
            wanted = separate and all(cmp(x, y) for x in left for y in right)
            assert bool(disjoint(left, right, how)) == wanted


def test_renamed_and_changed_values(pair):
    from scripts import join_reach

    edit(pair, "def test_ineq_join_edges(", "def test_other(")
    edit(pair, "[10, 20, 30], dtype='int'", "[5, 7, 11], dtype='int'")
    rows = join_reach.propose(pair)
    assert EDGE not in rows
    assert rows[TEST + "::test_other"]["inputs"]["guard"]["lookup"] == [5, 11]


@pytest.mark.parametrize(
    "old,new",
    [
        ("[10, 20, 30], dtype='int'", "[3, 7, 11], dtype='int'"),
        ("[10, 20, 30], dtype='int'", "[False, 7, 11], dtype='int'"),
        ("[10, 20, 30], dtype='int'", "[x(), 7, 11], dtype='int'"),
        ("[10, 20, 30], dtype='int'", "[], dtype='int'"),
        ("[10, 20, 30], dtype='int'", str(list(range(17))) + ", dtype='int'"),
        ("# Cartesian join", "raise StopIteration"),
        ("# Empty join", "zip = None"),
        ("# Empty join", "yield 1"),
        ("import pandance as dance", "import unknown as dance"),
        ("def test_ineq_join_edges():", "def test_ineq_join_edges():\n    dance = other"),
    ],
)
def test_decline_unsupported_or_shadowed(pair, old, new):
    from scripts import join_reach

    edit(pair, old, new)
    assert EDGE not in join_reach.propose(pair)


@pytest.mark.parametrize("side", ["base", "head"])
def test_bilateral_identity(pair, side):
    from scripts import join_reach, join_reach_check

    claims = join_reach.propose(pair)
    edit(
        pair,
        "from .pandance import *",
        "from .other import *",
        path="pandance/__init__.py",
        sides=(side,),
    )
    assert not join_reach.propose(pair)
    with pytest.raises(ValueError, match="Unaudited"):
        join_reach_check.check(pair, claims)


def test_changed_test_no_unchanged_claim(pair):
    from scripts import join_reach

    edit(pair, "[10, 20, 30], dtype='int'", "[11, 20, 30], dtype='int'", sides=("head",))
    assert EDGE not in join_reach.propose(pair)


@pytest.mark.parametrize(
    "old,new",
    [
        ("'2021-01-01 10:23',", "'2021-01-01 10:23:35',"),
        ("'2021-01-01 10:23',", "'2021-02-31 10:23',"),
        ("'2021-01-01 10:23',", ""),
        ("'event1', 'event2', 'event3'", "'event1'"),
        ("expected_result['obs_time_x'] =", "raise_error(); expected_result['obs_time_x'] ="),
    ],
)
def test_check_earlier_fuzzy_prerequisites(pair, old, new):
    from scripts import join_reach

    edit(pair, old, new)
    assert DATES not in join_reach.propose(pair)


def test_empty_fuzzy_result(pair):
    from scripts import join_reach

    edit(pair, "'2021-01-01 10:23',", "'2021-01-01 10:33',")
    edit(pair, "'2021-03-01 15:23'", "'2021-03-01 15:33'")
    assert DATES not in join_reach.propose(pair)


@pytest.mark.parametrize(
    "old,new",
    [
        ("len_overlap=st.integers(0, 10)", "len_overlap=st.integers(2, 10)"),
        ("assume(len_overlap <= min(len_a, len_b))", "assume(len_overlap > 0)"),
        ("range(0, len_a)", "range(0, 0)"),
    ],
)
def test_unsupported_generation_or_rejection(pair, old, new):
    from scripts import join_reach

    edit(pair, old, new)
    assert TEST + "::test_ineq_join_overlap" not in join_reach.propose(pair)


def test_altered_receipts(pair):
    from scripts import join_reach, join_reach_check

    good = join_reach.propose(pair)
    for path, value in [
        ((EDGE, "base", 1, "site", 0), 727),
        ((EDGE, "head", 0, "symbol"), DATES),
        ((EDGE, "inputs", "rows", 1), 4),
        ((DATES, "inputs", "matches", 0, 0), False),
        ((DATES, "assumptions"), []),
        ((TEST + "::test_ineq_join_overlap", "inputs", "example", "len_overlap"), 1),
    ]:
        changed = deepcopy(good)
        part = changed
        for k in path[:-1]:
            part = part[k]
        part[path[-1]] = value
        with pytest.raises(ValueError, match="Unsupported join"):
            join_reach_check.check(pair, changed)
    with pytest.raises(ValueError, match="Unsupported join"):
        join_reach_check.check(pair, {})


def test_cannot_promote_prior_veto_or_change_baseline():
    from scripts import evaluate_missed_tests as review

    case = json.loads((review.HORIZON / "fresh-first.json").read_bytes())["cases"]["horizon_005"]
    saved = review.read(review.DATA / "missed-tests-v1" / "orders.json", review.REFERENCE)[
        "horizon_005"
    ]
    case["reference"]["reference"]["prior_exclusions"] = [EDGE]
    with pytest.raises(ValueError, match="Existing decision"):
        review.project(case, saved, {EDGE: {}})
    saved["compass"].reverse()
    with pytest.raises(ValueError, match="Lost parent rank"):
        review.project(case, saved, {})


def test_detached_parent(tmp_path):
    from scripts import evaluate_missed_tests as review

    path = tmp_path / "parent.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="Different input"):
        review.replay(compass=path)

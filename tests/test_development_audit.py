"""Hand-worked secondary tables, then the published constraints on the saved reports."""

import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "datasets/path-closure-v1/SENSITIVITY.md"
JUDGED = dict(a="affected", n="unaffected", u="uncertain")


@pytest.fixture(scope="module")
def a():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        from scripts import development_audit

        yield development_audit


def case(parent, left="", family="one", stratum="meridian-general", direct="", **orders):
    """`a1 n1` are picks. The first letter is the label. Arms not named here keep the parent."""
    old = parent.split()
    known = {*old, *left.split(), *(s for order in orders.values() for s in order.split())}
    arms = dict(parent=old) | {
        arm.replace("_", "-"): order.split() for arm, order in orders.items()
    }
    return dict(
        family=family,
        stratum=stratum,
        labels={s: JUDGED[s[0]] for s in sorted(known)},
        direct=direct.split(),
        orders=arms,
        protected=[],
    )


def table(a, *cases, arms=None):
    arms = list(arms or a.study.POLICIES)
    rows = {f"case_{i}": case for i, case in enumerate(cases)}
    for row in rows.values():
        row["orders"] = {arm: row["orders"].get(arm, row["orders"]["parent"]) for arm in arms}
    return a.m.validate(dict(version=1, arms=arms, cases=rows))


def cells(lines):
    """Rows of a table without its two header lines."""
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines[2:]]


def test_distance_uses_whole_tests(a):
    data = table(a, case("a1 a2 a3 a4 n1 n2 n3", left="a5 a6 a7", combined="a1 a2 a3 a4 a5 a6 n1"))
    rows = cells(a.distance(a.study.populations(data)))
    assert rows[0][3:] == ["57.14% (4/7)", "6", "2", "57.14% (4/7)", "1", "2"]
    assert rows[1][3:] == ["85.71% (6/7)", "6", "0", "85.71% (6/7)", "1", "0"]
    assert len(rows) == 8 and [row[0] for row in rows] == ["Panel"] * 4 + ["History"] * 4


def test_misses_are_split_into_order_connection_and_room(a):
    names = [f"a{i}" for i in range(14)]
    blocked = " ".join([*names[:4], *(f"n{i}" for i in range(6)), *names[4:6]])
    rows = cells(a.capacity(a.study.populations(table(a, case(blocked, left=" ".join(names))))))
    assert rows[0] == ["Panel", "`parent`", "4", "10", "2", "4", "4"]


def test_every_draft_scores_the_same_orders(a):
    found = {name: a.drafted(name) for name in a.SCREENS}
    cases = {}
    for name, drafts in found.items():
        for cid, labels in drafts["first review, used"].items():
            order = sorted(labels)
            arms = dict.fromkeys(a.study.POLICIES, order) | dict(cuts=order[1:])
            cases[cid] = dict(case(""), stratum=name, labels=labels, orders=arms)
    data = dict(version=1, arms=list(a.study.POLICIES), cases=cases)
    rows = cells(a.drafts(data))
    assert [row[:2] for row in rows[:3]] == [
        ["Meridian, 24", title] for title in ("first review, used", "second review", "reconciled")
    ]
    assert [int(row[2]) for row in rows if row[1] == "first review, used"] == [0, 0, 0]
    assert all(int(row[2]) for row in rows if row[1] != "first review, used")
    assert all(row[4].endswith("(0 / 0 / 0)") for row in rows)
    assert not all(row[5].endswith("(0 / 0 / 0)") for row in rows)
    first = next(iter(cases.values()))["labels"]
    first[next(iter(first))] = "uncertain" if "affected" in first.values() else "affected"
    with pytest.raises(ValueError, match="used other labels"):
        a.drafts(data)


def row(end, *, kind="conservative", keep="open test module route", direct=False, routes=()):
    """A selected test whose saved path is one edge. Routes are pairs of a revision and an edge."""
    return dict(
        keep=keep,
        direct=direct,
        category=[kind, kind],
        witness=dict(kind=kind, route=[end]),
        routes=[dict(revision=side, routes=[[edge]]) for side, edge in routes],
    )


def ledger(*tests, panel=True):
    symbols = [["test_x.py::<module>"], ["lib.py::<module>"], ["lib.py::work"]]
    symbols = [[*name, [1, 0, 2, 4], [3, 0, 5, 4]] for name in symbols]
    symbols += [[sid, [7, 0, 9, 4], [8, 0, 9, 4]] for sid, _ in tests]
    edges = [[3, "import", target, [], []] for target in range(3)]
    return dict(panel=panel, symbols=symbols, edges=edges, tests=dict(tests))


def test_no_import_path_can_be_dropped_as_a_whole(a):
    both = [("base", 1), ("head", 1)]
    tests = [
        ("test_x.py::a1", row(0)),
        ("test_x.py::n1", row(0, routes=both)),
        ("test_x.py::n2", row(0, routes=both[:1])),
        ("test_x.py::n3", row(1, routes=both)),
        ("test_x.py::n4", row(2, kind="resolved")),
        ("test_x.py::n5", row(0, direct=True)),
        ("test_x.py::n6", row(0, keep=None)),
    ]
    labels = {sid: JUDGED[sid[-2]] for sid, _ in tests}
    data = dict(cases=dict(one=dict(labels=labels), two=dict(labels=labels)))
    known = dict(one=ledger(*tests), two=ledger(*tests, panel=False))
    assert [r[1] for r in cells(a.constraints(data, known))] == ["2/4", "2/4", "1/2"]


def test_a_pick_with_a_reach_proof_rests_on_more_than_an_import(a):
    data = table(a, case("a1 a2 n1 u1"))
    tests = {s: row(0) for s in ("a1", "a2", "n1", "u1")} | dict(a2=row(0, kind="resolved"))
    fact = a.study.nothing(["case_0"])["case_0"] | dict(
        reach=dict(a1="confirmed", u1="conditional")
    )
    rows = cells(
        a.fallback(a.study.populations(data), dict(case_0=fact), dict(case_0=dict(tests=tests)))
    )
    found = {line[1].strip("`"): line[2:] for line in rows if line[0] == "Panel"}
    assert found["parent"] == found["cuts"] == ["1/2", "1/1", "1/1"]
    assert found["additions"] == found["ranking"] == ["0/2", "1/1", "0/1"]
    assert found["unconditional"] == ["0/2", "1/1", "1/1"]


@pytest.mark.parametrize(
    "order, weaker, stopped, expected",
    [
        ("n1 a1", False, False, "ordering"),
        ("n2 a1 n1", False, False, "admission"),
        ("n1", True, True, "removal"),
        ("n1 a1", True, True, "evidence degradation"),
        ("n1 a1", False, True, "limit"),
    ],
)
def test_each_harm_has_one_cause(a, order, weaker, stopped, expected):
    change = case("a1 n1", ranking=order)
    assert a.cause(change, "ranking", "unchanged", "a1", weaker, stopped)[0] == expected


def test_the_first_harm_names_both_ranges(a):
    swapped = case("a1 a2 n1", ranking="a2 a1 n1", cuts="a1 n1")
    fewer = case("a1 n1", ranking="n1 a1")
    data = table(a, swapped, fewer)
    seen = {s: row(0) for s in ("a1", "a2", "n1")}
    known = {cid: ledger(*seen.items()) for cid in data["cases"]}
    rows = cells(a.harm(data, a.study.nothing(data["cases"]), known))
    assert all(len(line) == 9 for line in rows)
    found = {(line[0].strip("`"), line[1]): line[2:] for line in rows}
    assert found["additions", "never"] == ["—"] * 7
    lines = "7–9 / 8–9"
    assert found["ranking", "one affected test leaves"] == [
        *("unchanged, K=1", "case_0", "`a1`", lines, "1 → 2", "ordering", "1 affected")
    ]
    assert found["ranking", "fewer affected tests"] == [
        *("unchanged, K=1", "case_1", "`a1`", lines, "1 → 2", "ordering", "1 unaffected")
    ]
    assert found["cuts", "fewer affected tests"] == [
        *("unchanged, K=3", "case_0", "`a2`", lines, "2 → out", "removal", "—")
    ]


def test_first_ranks_and_late_queues(a):
    data = table(
        a,
        case("a1 n1"),
        case("n1 n2 a1", ranking="a1 n1 n2", combined_ranking="a1 n1 n2"),
        case("", left="a1", additions="a1", combined="a1", combined_ranking="a1"),
        case("u1 n1"),
    )
    parts = a.study.populations(data)
    rows = {line[1].strip("`"): line[2:] for line in cells(a.order(parts)) if line[0] == "Panel"}
    assert rows["parent"] == ["3", "1", "1", "0", "0", "0", "1", "1/3", "1/3"]
    assert rows["combined-ranking"] == ["3", "3", "0", "0", "0", "0", "0", "1/4", "1/4"]
    assert cells(a.late(parts["panel"])) == [
        ["case_1", "one", "3", "3", "3", "3", "1", "1"],
        ["case_2", "one", "none", "1", "none", "1", "none", "1"],
    ]


def test_a_derived_project_joins_its_origin(a):
    copy, origin = next(iter(a.MERGED.items()))
    data = table(
        a,
        case("a1 n1 n2", cuts="a1 n1", family=copy),
        case("a1 n1", family=origin),
        case("a1 n1", cuts="a1", family="other"),
    )
    apart, merged = cells(a.families(data))[2:4]
    assert (apart[0], apart[1:3], merged[1:3]) == ("`cuts`", ["as recorded", "3"], ["merged", "2"])
    assert apart[5] == "50.00% (2/4) → 66.67% (2/3)"
    assert merged[5] == "50.00% (1/2) → 100.00% (1/1)"
    assert apart[3:5] != merged[3:5]


def test_only_projects_with_other_counts_are_listed(a):
    data = table(
        a,
        case("n1 a1", ranking="a1 n1", family="better"),
        case("a1 a2", ranking="a2 a1", family="swapped"),
        case("a1 n1", family="same"),
        case("u1 a1", ranking="a1 u1", family="old", stratum="stage-a"),
        case("u1 a1", ranking="a1 u1", family="made", stratum="authored"),
    )
    rows = cells(a.slots(a.study.populations(data)))
    assert [line[:4] for line in rows[:-1]] == [
        ["better", "panel", "1", "0 / 1 / 0"],
        ["made", "authored", "1", "0 / 0 / 1"],
        ["old", "history", "1", "0 / 0 / 1"],
    ]
    assert rows[0][4:] == ["0", "0", "0", "+1 / −1 / 0", "0"]
    assert rows[1][7] == rows[2][7] == "+1 / 0 / −1"
    assert rows[-1][4:] == ["0", "0", "0", "1", "0"]


def test_each_projection_changes_one_half(a):
    base = {
        "lib.py": "1",
        "tests/data.py": "1",
        "conftest.py": "1",
        "old.py": "",
        "work_test.py": "1",
    }
    head = {
        "lib.py": "2",
        "tests/data.py": "2",
        "conftest.py": "2",
        "work_test.py": "2",
        "new.py": "",
    }
    found = a.projected(base, head)
    assert found["full"] == head
    tests = {"tests/data.py", "conftest.py", "work_test.py"}
    assert found["production only"] == {p: (base if p in tests else head)[p] for p in head}
    assert found["tests only"] == {p: (head if p in tests else base)[p] for p in base}


def test_projections_compare_the_same_tests(a, monkeypatch):
    from scripts import evaluate_meridian
    from scripts import evaluate_path_closure as closure

    labels = dict(a1="affected", n1="unaffected", n2="unaffected", u1="uncertain")

    def known(panel, order="a1 n1 n2 u1"):
        frame = dict(labels=labels, panel=panel, repository="one")
        return dict(frame=frame, change=dict(order=order.split(), direct=["n2"]))

    base = {"lib.py": "1", "test_lib.py": "1"}
    both, half = {"lib.py": "2", "test_lib.py": "2"}, {"lib.py": "2", "test_lib.py": "1"}
    changes = dict(both=known(True), half=known(True), old=known(False), full=known(True, "a1"))
    asked = []

    def examine(job, clear, check):
        old, new, tests = job
        asked.append(tests)
        refused = {"refused": "no"} if new["lib.py"] == "1" else {}
        return dict(
            n1=dict(record={}, open=[]) | dict(record="proof") | refused, u1=dict(record=None)
        )

    monkeypatch.setattr(evaluate_meridian, "load", dict)
    monkeypatch.setattr(closure, "lineage", lambda frozen: (changes, None, None))
    monkeypatch.setattr(closure, "examine", examine)
    sources = dict(both=((base, both), None), half=((base, half), None))
    monkeypatch.setattr(
        closure, "snapshots", lambda f, k, wanted, r: ({c: sources[c] for c in wanted},)
    )
    assert cells(a.projections()) == [
        ["both", "one", "1/2", "1/2", "0/2", "no"],
        ["half", "one", "1/2", "1/2", "not edited", "yes"],
        ["**Total**", "", "2/4", "2/4", "0/2", "no"],
    ]
    assert asked == [["n1", "u1"]] * 5


def test_a_stale_table_fails_and_writing_fills_it(a, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(a, "DATA", tmp_path)
    page = tmp_path / "PAGE.md"
    page.write_text("# Page\n\n<!-- table one -->\n<!-- end one -->\n")
    empty = page.read_bytes()
    with pytest.raises(ValueError, match="Stale tables in PAGE.md"):
        a.publish("PAGE.md", dict(one=["| x |"]), False)
    with pytest.raises(ValueError, match="no place for two"):
        a.publish("PAGE.md", dict(one=["| x |"], two=[]), True)
    assert page.read_bytes() == empty
    a.publish("PAGE.md", dict(one=["| x |"]), True)
    assert "<!-- table one -->\n\n| x |\n\n<!-- end one -->\n" in page.read_text()
    a.publish("PAGE.md", dict(one=["| x |"]), False)
    assert capsys.readouterr().out.splitlines()[-1] == "Checked the tables of PAGE.md"


def test_facts_without_a_receipt_reach_no_document(a, monkeypatch, capsys):
    monkeypatch.setattr(a, "load", lambda path, facts: (None, None, None, False))
    monkeypatch.setattr(a, "tables", lambda *given: dict(one=["| x |"]))
    monkeypatch.setattr(a, "publish", lambda *given: pytest.fail("a document was opened"))
    a.main([])
    assert "## one\n\n| x |" in capsys.readouterr().out
    with pytest.raises(ValueError, match="No receipt pins these facts"):
        a.main(["--write"])


def test_reports_of_different_runs_are_refused(a, monkeypatch, tmp_path):
    data = table(a, case("a1 n1"))
    facts, path = tmp_path / "facts.json", tmp_path / "study-table.json"
    facts.write_text(json.dumps(dict(version=1, cases={})))
    path.write_text(json.dumps(data))
    orders = {cid: row["orders"] for cid, row in data["cases"].items()}
    good = dict(facts=a.study.digest(facts.read_bytes()), arms=dict(sha256=a.study.seal(orders)))
    known = dict(cases=dict(case_0=dict(tests=dict(a1={}, n1={}))))
    monkeypatch.setattr(a.decision_ledger, "prepared", lambda: (known, None))
    monkeypatch.setattr(a.study, "SEALED", tmp_path / "receipt.json")

    def loaded(**changed):
        (tmp_path / "study.json").write_text(json.dumps(good | changed))
        return a.load(path, facts)

    assert loaded()[3] is False
    a.study.SEALED.write_text(json.dumps(dict(facts=good["facts"])))
    assert loaded()[3] is True
    for changed, message in (
        (dict(facts="0" * 64), "other facts"),
        (dict(arms=dict(sha256="0" * 64)), "other orders"),
    ):
        with pytest.raises(ValueError, match=message):
            loaded(**changed)
    monkeypatch.setattr(a.decision_ledger, "prepared", lambda: (dict(cases={}), None))
    with pytest.raises(ValueError, match="other changes"):
        loaded()
    facts.unlink()
    with pytest.raises(ValueError, match="Run make policy-study first. Missing: facts.json"):
        loaded()


def test_the_page_has_one_place_for_each_table(a, monkeypatch):
    names = re.findall(r"^<!-- table (\S+) -->$", PAGE.read_text(), flags=re.M)
    makers = "distance capacity drafts constraints late order fallback harm families slots".split()
    monkeypatch.setattr(a.study, "populations", lambda table: dict(panel=0, history=0))
    for name in makers:
        monkeypatch.setattr(a, name, lambda *given: [])
    assert sorted(names) == sorted(a.tables(None, None, None)) == sorted(makers)


def test_the_paragraph_repeats_the_published_numbers(a):
    text = " ".join(PAGE.read_text().split())
    missed, ordering, connection, room = a.study.STARTING["history", "10"][3:]
    assert missed == ordering + connection + room
    assert f"misses {missed} affected" in text and f"The other {room} do not fit" in text
    assert f"For {ordering} of them a better order" in text
    assert f"Another {connection} would fit" in text


@pytest.fixture(scope="module")
def saved(a):
    if not all(path.is_file() for path in (a.TABLE, a.FACTS, a.decision_ledger.OUTPUT)):
        pytest.skip("reports/ is ignored. Run make policy-study.")
    try:
        return a.load(a.TABLE, a.FACTS)
    except ValueError as error:
        pytest.skip(f"reports/ has files of different runs: {error}")


def test_saved_reports_show_the_published_constraints(a, saved):
    data, proofs, known, _ = saved
    parts = a.study.populations(data)
    assert [r[1] for r in cells(a.constraints(data, known))] == ["43/47", "23/47", "23/23"]
    late = {line[0]: line[2] for line in cells(a.late(parts["panel"]))}
    assert [late.pop(f"meridian_{n}") for n in (246, 273, 352)] == ["3", "8", "11"]
    assert late == dict.fromkeys((f"meridian_{n}" for n in ("027", "051", 132, 232, 356)), "none")
    rows = {tuple(line[:2]): line[2:] for line in cells(a.fallback(parts, proofs, known))}
    assert rows["Panel", "`parent`"] == ["20/54", "40/47", "2/2"]
    assert rows["History", "`parent`"] == ["860/1447", "704/770", "394/413"]
    rows = {tuple(line[:3]): line[4:] for line in cells(a.distance(parts))}
    assert rows["Panel", "unchanged", "`parent`"] == ["54", "0", "53.47% (54/101)", "13", "34"]


def test_the_page_is_current(a, saved):
    if not saved[3]:
        pytest.skip("No receipt pins these facts.")
    a.main([])

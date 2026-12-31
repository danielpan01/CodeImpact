"""An authored report with three small changes. The other scorer fills in its totals."""

import json
from copy import deepcopy
from hashlib import sha256
from itertools import product
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
T = "test_pier.py::"
RUNNER = "runner configuration"
OLD = ["safe-runner", "configuration", "base: Unverified pyproject settings", "base", RUNNER]
BARRIER = ["lifecycle", "dependencies", "Unverified test runner configuration", "", RUNNER]
LIMIT = ["lifecycle", "dependencies", "Target limit reached.", "", "resource exhaustion"]
DONE = [
    ["settings", "settled", "equal"],
    ["other test modules", "settled", "none"],
    ["extended proof", "settled", "both miss the change"],
    ["collected files", "settled", "both proofs ran every one"],
]
SECOND = ["other test modules", "open", "test_quay.py"]


@pytest.fixture(scope="module", autouse=True)
def local_scripts():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        yield


@pytest.fixture
def r():
    from scripts import recount_protection_resolution

    return recount_protection_resolution


def ids(text):
    return [T + name for name in text.split()]


def change(population, stratum, family, labels, orders, held=(), avoided="", direct="", **more):
    """What the recount reads from the authenticated files about one change."""
    drafts = dict(first=labels) | more
    words = dict(a="affected", u="unaffected", q="uncertain")
    shipped, parent, sealed, metaclass = map(ids, orders)
    return dict(
        population=population,
        stratum=stratum,
        family=family,
        labels={
            draft: {T + name: words[label] for name, label in map(str.split, text.split(","))}
            for draft, text in drafts.items()
        },
        direct=set(ids(direct)),
        tests={T + pair.split()[0] for pair in labels.split(",")},
        kinds=dict.fromkeys(parent, "resolved"),
        held={T + name: rows for name, rows in dict(held).items()},
        avoided=set(ids(avoided)),
        arrived=set(),
        settings="supported",
        orders=dict(shipped=shipped, parent=parent, sealed=sealed, metaclass=metaclass),
    )


def archive():
    return dict(
        harbor=change(
            "history",
            "meridian-general",
            "one/harbor",
            "edit a, calm u, busy a, far u, dim q, lost a",
            ["edit calm", "edit calm busy far dim", "edit calm busy far dim"]
            + ["edit calm busy far"],
            dict(calm=[OLD, BARRIER], far=[OLD, LIMIT], edit=[BARRIER], dim=[BARRIER]),
            avoided="calm far",
            direct="edit",
        ),
        quay=change("history", "authored", "two/quay", "one u, two a", ["", "one", "", ""]),
        lock=change(
            "vantage",
            "vantage-general",
            "three/lock",
            "gate u, sill u, ramp a",
            ["gate sill"] + ["gate sill ramp"] * 3,
            dict(gate=[BARRIER], sill=[BARRIER]),
            avoided="gate sill",
            second="gate u, sill a, ramp a",
        ),
        mole=change(
            "history",
            "meridian-enriched",
            "four/mole",
            "crane u, winch u, boom a",
            ["crane winch boom"] * 4,
            dict(crane=[OLD], winch=[OLD]),
            avoided="crane winch",
        ),
    )


def row(known, cid, name, **more):
    """A protected test that a settled study withdraws, unless `more` says otherwise."""
    order = known[cid]["orders"]["metaclass"]
    found = dict(
        rank=order.index(T + name) + 1,
        evidence="resolved",
        protections=deepcopy(known[cid]["held"][T + name]),
        claims=dict(sealed="avoid", extended="avoid"),
        obligations=deepcopy(DONE),
        eligible=True,
        check="confirmed",
        withdrawn=True,
        assumed="confirmed",
        reason="every doubt is settled",
        attempted=True,
        crash="",
    )
    return found | more


def stopped(known):
    late = [["protection reasons", "open", "also kept for: resource exhaustion"], *DONE]
    none = dict(sealed="avoid", extended="not asked")
    more = dict(claims=none, obligations=late, eligible=False, check=None, withdrawn=False)
    more |= dict(assumed=None, attempted=False)
    return row(known, "harbor", "far", reason="protection reasons: resource exhaustion", **more)


def crowded(known, name, **more):
    """A test that only the assumption about other test files would let go."""
    late = [SECOND if step[0] == SECOND[0] else list(step) for step in DONE]
    kept = dict(eligible=False, withdrawn=False, check="refused: another test module")
    return row(known, "mole", name, obligations=late, reason=": ".join(SECOND[::2]), **kept | more)


def seal(report):
    from scripts.scope_study import serialize

    blind = {c: {k: v for k, v in x.items() if k != "discovered"} for c, x in items(report)}
    report["predictions"] = sha256(serialize(blind)).hexdigest()
    return report


def items(report):
    return report["cases"].items()


def scores(known, cases, draft="first"):
    from scripts import review_metrics as m

    arms = ["shipped", "parent", "sealed", "metaclass", "resolved", "assumed"]
    rows = {
        cid: dict(
            family=known[cid]["family"],
            stratum=known[cid]["stratum"],
            labels=known[cid]["labels"][draft],
            direct=case["direct"],
            orders=case["orders"],
            protected=sorted(case["tests"]),
        )
        for cid, case in cases.items()
    }
    table = m.validate(dict(version=1, arms=arms, cases=rows))
    moves = {}
    pairs = [(left, "resolved") for left in ("metaclass", "sealed", "shipped")]
    for pair, pool, cut in product([*pairs, ("metaclass", "assumed")], m.POOLS, m.CUTS):
        found = m.compare(table, *pair, pool, cut)
        spot = moves.setdefault(" to ".join(pair), {}).setdefault(pool, {})
        spot[cut] = dict(totals=found["totals"], cases=found["cases"])
    totals = {
        pool: {cut: {arm: m.totals(table, arm, pool, cut) for arm in arms} for cut in m.CUTS}
        for pool in m.POOLS
    }
    return dict(cases=len(rows), totals=totals, moves=moves)


def authored(known):
    refusal = dict(check="refused: another first stop", withdrawn=False, reason="no agreement")
    refusal |= dict(assumed="refused: another first stop")
    tests = dict(
        harbor={T + "calm": row(known, "harbor", "calm"), T + "far": stopped(known)},
        quay={},
        lock={
            T + "gate": row(known, "lock", "gate"),
            T + "sill": row(known, "lock", "sill", **refusal),
        },
        mole={
            T + "crane": crowded(known, "crane"),
            T + "winch": crowded(known, "winch", assumed="undecided: a limit"),
        },
    )
    cases = {}
    for cid, change in known.items():
        order, rows = change["orders"]["metaclass"], tests[cid]
        left = [sid for sid in order if sid not in rows or not rows[sid]["withdrawn"]]
        rest = [s for s in order if s not in rows or rows[s]["assumed"] != "confirmed"]
        cases[cid] = dict(
            population=change["population"],
            direct=sorted(change["direct"]),
            settings=dict(status="supported", reason="equal") if tests[cid] else None,
            orders=deepcopy(change["orders"]) | dict(resolved=left, assumed=rest),
            tests=tests[cid],
            discovered=sorted(change["tests"]),
        )
    parts = dict(history=("harbor", "quay", "mole"), panel=("harbor", "mole"), vantage=("lock",))
    effort = dict(tests=6, eligible=3, attempts=5, checks=5, confirmed=2, refused=3, withdrawn=2)
    report = dict(
        version="protection-resolution-v1",
        parents=dict(metaclass="0" * 64),
        cases=cases,
        effort=effort | dict(diagnostic_checks=5, diagnostic_confirmed=3, limits=0),
        populations={
            name: scores(known, {cid: cases[cid] for cid in part}) for name, part in parts.items()
        },
        second=scores(known, dict(lock=cases["lock"]), "second"),
        faults={"withdrawn, not unaffected": [], "unsupported": [], "budgets": []},
    )
    return json.loads(json.dumps(seal(report)))


@pytest.fixture
def known():
    return archive()


@pytest.fixture
def report(known):
    return authored(known)


def test_the_recount_agrees_with_the_other_scorer(r, report, known):
    counted = r.audit(report, known)
    assert (counted["cases"], counted["tests"], counted["withdrawn"]) == (4, 6, 2)
    panel = [known["harbor"] | dict(orders=report["cases"]["harbor"]["orders"])]
    old, new = (r.total(panel, arm, "unchanged", "all") for arm in ("metaclass", "resolved"))
    assert [old[k] for k in ("selected", "tp", "fp", "fn", "tn")] == [3, 1, 2, 1, 0]
    assert [new[k] for k in ("selected", "tp", "fp", "fn", "tn")] == [2, 1, 1, 1, 1]
    assert (new["discovered"], new["omitted"], new["uncertain_left"]) == (5, 3, 1)
    assert r.total(panel, "resolved", "whole_head", "1")["tp"] == 1
    assert r.total(panel, "resolved", "unchanged", "1")["tp"] == 1


def test_an_undefined_rate_is_left_out_of_an_average(r, report, known):
    changes = list(r.grouped(report, known)["history"].values())
    means = r.averages(changes, "resolved", "unchanged", "changes")
    assert means["precision"] == dict(value=(1 / 2 + 1 / 3) / 2, defined=2, units=3)
    assert means["recall"] == dict(value=0.5, defined=3, units=3)
    changes[1]["family"] = changes[0]["family"]
    means = r.averages(changes, "resolved", "unchanged", "repositories")
    assert means["recall"] == dict(value=(1 / 3 + 1) / 2, defined=2, units=2)


# Mutations. The digest over the decisions is renewed, so that the named check has to find each.


def harbor(report):
    return report["cases"]["harbor"]


def wrong_total(report, known):
    report["populations"]["panel"]["totals"]["unchanged"]["all"]["resolved"]["fp"] -= 1


def wrong_budget(report, known):
    report["second"]["totals"]["whole_head"]["3"]["shipped"]["tn"] += 1


def wrong_rate(report, known):
    row = report["populations"]["history"]["totals"]["unchanged"]["all"]["resolved"]
    row["precision"]["value"] = 0.99


def wrong_move(report, known):
    moves = report["populations"]["vantage"]["moves"]["metaclass to resolved"]
    moves["unchanged"]["all"]["cases"] = {}


def hidden_withdrawal(report, known):
    harbor(report)["orders"]["resolved"].remove(T + "far")


def denied_withdrawal(report, known):
    harbor(report)["tests"][T + "calm"]["withdrawn"] = False


def unselected_withdrawal(report, known):
    harbor(report)["tests"][T + "dim"] = row(known, "harbor", "calm")


def edited_withdrawal(report, known):
    harbor(report)["tests"][T + "edit"] = row(known, "harbor", "edit")
    harbor(report)["orders"]["resolved"].remove(T + "edit")


def unprotected_withdrawal(report, known):
    known["harbor"]["held"][T + "busy"] = [BARRIER]
    harbor(report)["tests"][T + "busy"] = row(known, "harbor", "busy")
    harbor(report)["orders"]["resolved"].remove(T + "busy")
    del known["harbor"]["held"][T + "busy"]


def changed_label(report, known):
    known["harbor"]["labels"]["first"][T + "far"] = "affected"


def changed_second_label(report, known):
    known["lock"]["labels"]["second"][T + "sill"] = "unaffected"


def missing_label(report, known):
    del known["harbor"]["labels"]["first"][T + "lost"]


def dropped_protection(report, known):
    harbor(report)["tests"][T + "far"]["protections"].pop()


def dropped_test(report, known):
    del harbor(report)["tests"][T + "far"]


def softened_category(report, known):
    harbor(report)["tests"][T + "far"]["protections"][1][4] = RUNNER


def lifted_limit(report, known):
    harbor(report)["tests"][T + "far"] = row(known, "harbor", "far")
    harbor(report)["orders"]["resolved"].remove(T + "far")


def moved_test(report, known):
    harbor(report)["orders"]["resolved"].reverse()


def moved_older_test(report, known):
    report["cases"]["lock"]["orders"]["metaclass"].reverse()


def moved_shipped_test(report, known):
    harbor(report)["orders"]["shipped"].reverse()


def added_test(report, known):
    harbor(report)["orders"]["resolved"].append(T + "lost")


def other_rank(report, known):
    harbor(report)["tests"][T + "calm"]["rank"] = 1


def other_evidence(report, known):
    harbor(report)["tests"][T + "calm"]["evidence"] = "direct"


def open_obligation(report, known):
    harbor(report)["tests"][T + "calm"]["obligations"][0][1] = "open"


def no_obligation(report, known):
    harbor(report)["tests"][T + "calm"]["obligations"] = []


def refused_check(report, known):
    harbor(report)["tests"][T + "calm"]["check"] = "refused: a changed setting"


def foreign_proof(report, known):
    known["harbor"]["avoided"].remove(T + "calm")


def one_method(report, known):
    harbor(report)["tests"][T + "calm"]["claims"]["extended"] = "open"


def mole(report, name="crane"):
    return report["cases"]["mole"]["tests"][T + name]


def adopted_diagnosis(report, known):
    mole(report)["withdrawn"] = True


def adopted_order(report, known):
    cases = report["cases"]["mole"]["orders"]
    cases["resolved"] = cases["assumed"]


def hidden_diagnosis(report, known):
    mole(report).update(assumed=None)


def early_diagnosis(report, known):
    mole(report)["obligations"][0][1] = "open"


def refused_diagnosis(report, known):
    mole(report)["assumed"] = "refused: a changed setting"


def narrow_diagnosis(report, known):
    harbor(report)["tests"][T + "calm"]["assumed"] = "refused: a changed setting"


def dropped_obligation(report, known):
    mole(report)["obligations"].pop(1)
    mole(report).update(eligible=True, check="confirmed", withdrawn=True)


def unnamed_file(report, known):
    mole(report)["obligations"].pop()


def second_module(report, known):
    known["harbor"]["tests"].add("test_quay.py::one")
    known["harbor"]["labels"]["first"]["test_quay.py::one"] = "unaffected"
    harbor(report)["discovered"].append("test_quay.py::one")


def unattempted(report, known):
    mole(report)["attempted"] = False


def unchecked(report, known):
    harbor(report)["tests"][T + "calm"].update(check=None, assumed=None, withdrawn=False)


def odd_answer(report, known):
    mole(report)["check"] = "fine"


def other_diagnostic_effort(report, known):
    report["effort"]["diagnostic_confirmed"] = 2


def missing_comparison(report, known):
    del report["populations"]["panel"]["moves"]["metaclass to assumed"]


def other_settings(report, known):
    known["harbor"]["settings"] = "changed"


def undiscovered(report, known):
    harbor(report)["discovered"].remove(T + "lost")


def other_effort(report, known):
    report["effort"]["refused"] = 0


def hidden_fault(report, known):
    known["lock"]["labels"]["second"][T + "gate"] = "affected"
    cases = dict(lock=report["cases"]["lock"])
    report["second"] = json.loads(json.dumps(scores(known, cases, "second")))


@pytest.mark.parametrize(
    "mutate, answer",
    [
        (wrong_total, "another total"),
        (wrong_budget, "another total"),
        (wrong_rate, "another total"),
        (wrong_move, "Other moved tests"),
        (hidden_withdrawal, "does not follow"),
        (denied_withdrawal, "a withdrawal without its check"),
        (unselected_withdrawal, "other protected tests"),
        (edited_withdrawal, "other protected tests"),
        (unprotected_withdrawal, "other protected tests"),
        (changed_label, "another total"),
        (changed_second_label, "another total"),
        (missing_label, "a test without a label"),
        (dropped_protection, "other protections"),
        (dropped_test, "other protected tests"),
        (softened_category, "other protections"),
        (lifted_limit, "no rule may lift"),
        (moved_test, "does not follow"),
        (moved_older_test, "another metaclass order"),
        (moved_shipped_test, "another shipped order"),
        (added_test, "does not follow"),
        (other_rank, "another rank"),
        (other_evidence, "another evidence category"),
        (open_obligation, "eligible against its obligations"),
        (no_obligation, "eligible against its obligations"),
        (refused_check, "a withdrawal without its check"),
        (foreign_proof, "another avoidance"),
        (one_method, "no proof of both methods"),
        (other_settings, "unsettled settings"),
        (adopted_diagnosis, "a withdrawal without its check"),
        (adopted_order, "new order does not follow"),
        (hidden_diagnosis, "a diagnosis that does not fit"),
        (early_diagnosis, "a diagnosis that does not fit"),
        (refused_diagnosis, "the diagnosis does not follow"),
        (narrow_diagnosis, "withdraws more than the diagnosis"),
        (dropped_obligation, "a missing obligation"),
        (unnamed_file, "a missing obligation"),
        (second_module, "an overlooked test module"),
        (unattempted, "a check without an attempt"),
        (unchecked, "a settled test that nobody checked"),
        (odd_answer, "an unknown answer"),
        (other_diagnostic_effort, "Other effort: diagnostic_confirmed"),
        (missing_comparison, "Other comparisons"),
        (undiscovered, "other discovered tests"),
        (other_effort, "Other effort: refused"),
        (hidden_fault, "Other faults"),
    ],
    ids=lambda value: getattr(value, "__name__", ""),
)
def test_a_changed_report_or_label_fails(r, report, known, mutate, answer):
    mutate(report, known)
    with pytest.raises(ValueError, match=answer):
        r.audit(seal(report), known)


def test_a_decision_changed_after_the_prediction_fails(r, report, known):
    harbor(report)["tests"][T + "far"]["reason"] = "another sentence"
    with pytest.raises(ValueError, match="changed after the prediction"):
        r.audit(report, known)


# Protections


@pytest.mark.parametrize(
    "study, kind, reason, expected",
    [
        ("safe-runner", "configuration", "base: Unsupported text or size limit", RUNNER),
        ("lifecycle", "dependencies", "Unverified test runner configuration", RUNNER),
        ("lifecycle", "fields", "Unverified test runner configuration", "unclassified"),
        ("atlas", "dependencies", "Unverified test runner configuration", "unclassified"),
        ("lifecycle", "dependencies", "Source Limit", "resource exhaustion"),
        ("lifecycle", "driver", "Missing tox section", "collection"),
        ("lifecycle", "driver", "Path limit", "resource exhaustion"),
        ("lifecycle", "membership", "Monkeypatch Fixture and command delivery", "fixtures"),
        ("lifecycle", "sentinel", "Indirect singleton delivery is unresolved", "callbacks"),
        ("atlas", "generator", "Unavailable import or shadowed binding", "imports"),
        ("lifecycle", "dependencies", "Dynamic binding or patch", "ambiguous binding"),
        ("lifecycle", "fields", "Unverified eager annotation", "dynamic behavior"),
        ("lifecycle", "fields", "Annotated bytes field", "unclassified"),
        ("atlas", "isolation", "Independent source change", "unmatched change"),
        ("lifecycle", "dependencies", "Active class statement", "unclassified"),
    ],
)
def test_the_first_matching_category_counts(r, study, kind, reason, expected):
    assert r.category(study, kind, reason) == expected


def test_every_kind_of_protection_is_found_at_its_level(r):
    def keep(reason, action="retain", kind="configuration"):
        return {T + "one": dict(action=action, kind=kind, reason=reason)}

    level = dict(decisions=keep("pair — Unmatched expression", kind="dependencies"))
    level = dict(lifecycle=keep(BARRIER[2], kind="dependencies"), reference=dict(lifecycle=level))
    level["reference"] = dict(decisions=keep("base: Limit; head: Limit"))
    nested = dict(decisions=keep("any", action="restore"), vetoes=[T + "two"], reference=level)
    top = dict(decisions=keep("gone", action="remove"), reference=dict(reference=nested))
    nested["prior_exclusions"] = [["shipped", T + "two"]]
    found = r.protections(top)
    assert found[T + "one"] == [
        ["horizon", "configuration", "any", "", "withdrawal refused"],
        BARRIER,
        ["safe-runner", "configuration", "base: Limit; head: Limit", "base and head", RUNNER],
    ]
    refused = "withdrawal refused"
    assert found[T + "two"] == [
        ["horizon", "veto", refused, "", refused],
        ["horizon", "prior exclusion", "shipped", "", refused],
    ]
    for _ in range(3):
        top = dict(reference=top)
    with pytest.raises(ValueError, match="below the last known"):
        r.protections(top)


# Documents


def test_the_inventory_joins_the_label_last(r, report, known):
    rows = r.listed(report, known)
    assert [(found["change"], found["test"]) for found in rows] == [
        ("harbor", T + "calm"),
        ("harbor", T + "far"),
        ("lock", T + "gate"),
        ("lock", T + "sill"),
        ("mole", T + "crane"),
        ("mole", T + "winch"),
    ]
    assert (rows[4]["assumed"], rows[4]["withdrawn"]) == ("confirmed", False)
    assert rows[4]["selected"]["assumed"] is None and rows[4]["selected"]["resolved"] == 1
    assert list(rows[0])[-1] == "label" and rows[0]["selected"]["resolved"] is None
    assert rows[1]["open"] == [["protection reasons", "open", "also kept for: resource exhaustion"]]
    assert rows[1]["protections"][1]["category"] == "resource exhaustion"
    known["harbor"]["labels"]["first"][T + "calm"] = "affected"
    again = r.listed(dict(cases=dict(reversed(items(report)))), known)
    assert again[0] == rows[0] | dict(label="affected") and again[1:] == rows[1:]


def test_both_documents_name_tables_that_exist_and_use_all_of_them(r, report, known):
    found, pages = r.tables(report, known), [(r.DATA / name).read_text() for name in r.DOCUMENTS]
    used = {
        line[11:-4]
        for page in pages
        for line in page.splitlines()
        if line.startswith("<!-- table ")
    }
    assert found.keys() - used == {
        f"{name}-whole-head-budgets" for name in ("vantage", "panel", "history", "second")
    } | {"second-unchanged-budgets", "second-unchanged-averages", "second-whole-head-averages"}
    for page in pages:
        r.fill(page, found)


def test_the_tables_name_what_leaves_and_what_stays(r, report, known):
    found = r.tables(report, known)
    assert [line.split(" | ")[1] for line in found["withdrawn"][2:]] == [
        f"`{T}gate`",
        f"`{T}calm`",
    ]
    assert "unaffected / affected" in found["kept"][2] and "another first stop" in found["kept"][2]
    funnel = [int(line.split(" | ")[1]) for line in found["funnel-history"][2:]]
    assert funnel == [4, 3, 3, 3, 3, 3, 2, 1, 1]
    assert [line.split(" | ")[1] for line in found["diagnosis-tests"][2:]] == [
        f"`{T}gate`",
        f"`{T}calm`",
        f"`{T}crane`",
    ]
    assert "other test modules: test_quay.py" in found["diagnosis-tests"][-1]
    named = {name for name, table in found.items() if any("Diagnosis" in line for line in table)}
    assert named == {f"{table}-{name}" for table in ("categories", "funnel") for name in r.TITLES}
    assert found["conditions"][-1].endswith("| 2 | at least 2 | yes |")
    assert "without one/harbor" in found["largest"][-1] and "| 0 |" in found["largest"][-1]
    entered = [line for line in found["recommendations"] if "| enters |" in line]
    assert any(f"| 1 | enters | affected | `{T}busy` |" in line for line in entered)


def test_a_stale_table_or_inventory_fails(r, report, known, tmp_path, monkeypatch):
    monkeypatch.setattr(r, "DATA", tmp_path)
    for name in r.DOCUMENTS:
        (tmp_path / name).write_text("# Page\n\n<!-- table withdrawn -->\n<!-- end withdrawn -->\n")
    found, rows = r.tables(report, known), r.listed(report, known)
    with pytest.raises(ValueError, match="Stale README.md, DETAILS.md, inventory.jsonl"):
        r.publish(found, rows, write=False)
    r.publish(found, rows, write=True)
    r.publish(found, rows, write=False)
    assert T + "calm" in (tmp_path / "README.md").read_text()
    for name in ("README.md", r.INVENTORY):
        path = tmp_path / name
        text = path.read_text()
        path.write_text(text.replace("unaffected", "affected", 1))
        with pytest.raises(ValueError, match=f"Stale {name}"):
            r.publish(found, rows, write=False)
        path.write_text(text)


def receipt(r, report):
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    names = ("version", "parents", "effort", "predictions", "faults")
    return {name: deepcopy(report[name]) for name in names} | dict(
        withdrawn=dict(harbor=[T + "calm"], lock=[T + "gate"]),
        totals={
            name: {pool: deepcopy(cuts["all"]) for pool, cuts in part["totals"].items()}
            for name, part in groups.items()
        },
    )


def test_the_receipt_has_to_repeat_the_report(r, report):
    r.sealed(receipt(r, report), report)
    seals = [receipt(r, report) for _ in range(4)]
    seals[0]["withdrawn"].pop("lock")
    seals[1]["totals"]["panel"]["unchanged"]["resolved"]["tp"] += 1
    seals[2]["effort"]["confirmed"] = 1
    seals[3]["program"] = dict(files={"pyproject.toml": "0" * 64})
    answers = ("Other withdrawals", "another total", "other effort", "Pin drift pyproject.toml")
    for changed, answer in zip(seals, answers, strict=True):
        with pytest.raises(ValueError, match=answer):
            r.sealed(changed, report)


def test_the_recount_does_not_import_what_it_checks():
    text = (ROOT / "scripts/recount_protection_resolution.py").read_text()
    imports = [line for line in text.splitlines() if line.startswith(("import ", "from "))]
    banned = ("evaluate_protection", "review_metrics", "protection_resolution", "protection_check")
    assert not [line for line in imports if any(name in line for name in banned)]


def test_recount_rejects_a_withdrawal_after_an_internal_stop(r, known, report):
    harbor(report)["tests"][T + "calm"]["crash"] = "internal stop of the checker"
    report["effort"]["crashes"] = 1
    with pytest.raises(ValueError, match="internal stop"):
        r.audit(seal(report), known)

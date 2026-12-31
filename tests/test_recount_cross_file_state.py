"""An authored report with four small changes. The other scorer fills in its totals."""

import json
import sys
from copy import deepcopy
from hashlib import sha256
from itertools import product
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import recount_cross_file_state as r  # noqa: E402
from scripts import review_metrics as m  # noqa: E402
from scripts.scope_study import serialize  # noqa: E402

T = "test_pier.py::"
FORMS = ["*_test.py", "test_*.py"]
SIDES = ("base", "head")
DONE = [["settings", "settled", "equal"], ["protection reasons", "settled", "runner only"]]
WAIT = [["extended proof", "settled", "both miss"], ["other test modules", "open", "test_quay.py"]]
NEVER = dict(claim="open", proof="", open=[], record=None, check=None)
NEVER |= dict(effects=dict(base={}, head={}))


def ids(text):
    return [T + name for name in text.split()]


def proof(name, tier="closed"):
    """A sealed avoidance record as far as the recount reads it."""
    part = {side: dict(source=side[0] * 64, loaded=["test_pier.py"]) for side in SIDES}
    return dict(claim="avoid", test=T + name, tier=tier, **part)


def change(population, stratum, family, labels, whole, gone="", held="", proofs="", **more):
    """What the recount reads from the authenticated files about one change."""
    words = dict(a="affected", u="unaffected", q="uncertain")
    drafts = dict(first=labels) | {k: more[k] for k in more if k == "second"}
    order = [sid for sid in ids(whole) if sid not in ids(gone)]
    return dict(
        population=population,
        stratum=stratum,
        family=family,
        labels={
            draft: {T + name: words[label] for name, label in map(str.split, text.split(","))}
            for draft, text in drafts.items()
        },
        direct=set(ids(more.get("direct", ""))),
        tests={T + pair.split()[0] for pair in labels.split(",")},
        kinds=dict.fromkeys(ids(whole), "resolved"),
        held={sid: [["safe-runner", "configuration"]] for sid in ids(held)},
        avoided=set(ids(proofs)),
        proofs={T + name: proof(name) for name in proofs.split()},
        whole=ids(whole),
        orders=dict(
            shipped=ids(more.get("shipped", "")), sealed=order, metaclass=order, resolved=order
        ),
        **{
            "asked before": {
                sid: dict(obligations=deepcopy(DONE + WAIT), assumed="confirmed")
                for sid in ids(held)
            }
        },
    )


def archive():
    return dict(
        harbor=change(
            "history",
            "meridian-general",
            "one/harbor",
            "edit a, calm u, far u, busy a, dim q, lost a",
            "edit calm far busy dim",
            gone="calm far",
            proofs="calm far",
            direct="edit",
            shipped="edit calm",
        ),
        quay=change("history", "authored", "two/quay", "one u, two a", "one"),
        lock=change(
            "vantage",
            "vantage-general",
            "three/lock",
            "gate u, sill u, ramp a, pole u",
            "gate sill ramp",
            gone="gate",
            proofs="gate sill pole",
            second="gate u, sill a, ramp a, pole u",
        ),
        mole=change(
            "history",
            "meridian-enriched",
            "four/mole",
            "crane u, winch u, boom a",
            "crane winch boom",
            held="crane winch",
            proofs="crane winch",
        ),
    )


def answer(known, cid, name, files, saved=True, **effects):
    """A confirmed answer for one proof, or a refusal when a class is not good."""
    record = known[cid]["proofs"][T + name] if saved else proof(name, "extended")
    kinds = {path: effects.get(path[5:-3], "none") for path in files if path != "test_pier.py"}
    found = dict(claim="avoid", proof=r.compact(record), effects={s: dict(kinds) for s in SIDES})
    bad = [
        [s, p, k, f"{p}::one may change FLAG, and lib.py FLAG can stay changed"]
        for s in SIDES
        for p, k in kinds.items()
        if k in "changed"
    ]
    if bad:
        return found | dict(open=bad, record=None, check=None, isolated=False)
    rows = [
        dict(path=path, effect=kind, restored=["FLAG"] if kind == "restored" else [])
        for path, kind in sorted(kinds.items())
    ]
    parts = {
        side: dict(
            source=side[0] * 64,
            patterns=FORMS,
            collected=sorted(files),
            collection=sorted([*files, "lib.py"]),
            neighbors=deepcopy(rows),
        )
        for side in SIDES
    }
    record = dict(version="cross-file-state-v1", test=T + name, proof=found["proof"], **parts)
    return found | dict(open=[], record=record, check="confirmed", isolated=True)


def row(known, cid, name, files, **effects):
    """One asked test with the decision that follows from its answers."""
    change, sid = known[cid], T + name
    order, whole = change["orders"]["metaclass"], change["whole"]
    part = "protected" if sid in change["held"] else "selected"
    if sid not in order:
        part = "withdrawn" if sid in whole else "unselected"
    answers = dict(
        sealed=answer(known, cid, name, files, **effects),
        extended=answer(known, cid, name, files, saved=False, **effects),
    )
    good = answers["sealed"]["isolated"]
    return dict(
        role=part,
        rank=order.index(sid) + 1 if sid in order else None,
        place=whole.index(sid) + 1 if sid in whole else None,
        evidence=change["kinds"].get(sid, ""),
        tier="closed",
        answers=answers,
        isolated=good,
        obligations=deepcopy(DONE + WAIT) if part == "protected" else [],
        late=[],
        trust="confirmed" if part == "protected" and good else None,
        withdrawn=part == "protected" and good,
        restored=part == "withdrawn" and not good,
        crash="",
        reason="every neighbor is good" if good else "test_quay.py can change `lib.FLAG`",
    )


def seal(report):
    blind = {
        cid: {k: v for k, v in case.items() if k != "discovered"}
        for cid, case in report["cases"].items()
    }
    report["predictions"] = sha256(serialize(blind)).hexdigest()
    return report


def table(known, cases, draft="first"):
    rows = {
        cid: dict(
            family=known[cid]["family"],
            stratum=known[cid]["stratum"],
            labels=known[cid]["labels"][draft],
            direct=case["direct"],
            orders=case["orders"],
            protected=sorted(s for s, x in case["tests"].items() if x["role"] == "protected"),
        )
        for cid, case in cases.items()
    }
    return m.validate(dict(version=1, arms=list(r.ARMS), cases=rows))


def scores(known, cases, draft="first"):
    found, moves = table(known, cases, draft), {}
    pairs = [(left, "isolated") for left in ("metaclass", "sealed", "shipped", "audited")]
    for pair, pool, cut in product([*pairs, ("metaclass", "audited")], m.POOLS, m.CUTS):
        both = m.compare(found, *pair, pool, cut)
        spot = moves.setdefault(" to ".join(pair), {}).setdefault(pool, {})
        spot[cut] = dict(totals=both["totals"], cases=both["cases"])
    totals = {
        pool: {cut: {arm: m.totals(found, arm, pool, cut) for arm in r.ARMS} for cut in m.CUTS}
        for pool in m.POOLS
    }
    return dict(cases=len(cases), totals=totals, moves=moves)


def authored(known):
    pair, alone = ["test_pier.py", "test_quay.py"], ["test_conftest.py", "test_pier.py"]
    alone[0] = "conftest.py"
    tests = dict(
        harbor={
            T + "calm": row(known, "harbor", "calm", pair, quay="unrelated"),
            T + "far": row(known, "harbor", "far", pair, quay="changed"),
        },
        quay={},
        lock={
            T + "gate": row(known, "lock", "gate", alone),
            T + "sill": row(known, "lock", "sill", alone),
            T + "pole": row(known, "lock", "pole", alone),
        },
        mole={
            T + "crane": row(known, "mole", "crane", pair, quay="restored"),
            T + "winch": row(known, "mole", "winch", pair, quay="changed"),
        },
    )
    cases = {}
    for cid, change in known.items():
        rows, order = tests[cid], change["orders"]["metaclass"]
        back = {sid for sid, found in rows.items() if found["restored"]}
        audited = [sid for sid in change["whole"] if sid in order or sid in back]
        left = [sid for sid in audited if sid not in rows or not rows[sid]["withdrawn"]]
        size = dict(tests=1 if cid == "lock" else 2, collected=2, collection=3)
        cases[cid] = dict(
            population=change["population"],
            direct=sorted(change["direct"]),
            settings=dict(status="supported", reason="equal") if rows else None,
            modules={side: dict(size) for side in SIDES} if rows else None,
            orders=deepcopy(change["orders"]) | dict(audited=audited, isolated=left),
            tests=rows,
            discovered=sorted(change["tests"]),
        )
    parts = dict(history=("harbor", "quay", "mole"), panel=("harbor", "mole"), vantage=("lock",))
    several = {cid: table(known, {cid: cases[cid]}) for cid in ("harbor", "mole")}
    report = dict(
        version="cross-file-state-v1",
        parents=dict(protection="0" * 64),
        cases=cases,
        effort=dict(changes=3, multi=2, tests=7, proofs=14, records=10, checks=10, confirmed=10)
        | dict(refused=0, undecided=0, crashes=0, withdrawn=1, restored=1, isolated=5, limits=0)
        | dict(disagreements=0, neighbors=28)
        | dict(
            roles=dict(withdrawn=3, protected=2, selected=1, unselected=1),
            effects=dict(none=12, unrelated=4, restored=4, changed=8, unknown=0),
        ),
        populations={
            name: scores(known, {cid: cases[cid] for cid in part}) for name, part in parts.items()
        },
        second=scores(known, dict(lock=cases["lock"]), "second"),
        multi={
            cid: {arm: m.totals(found, arm, "unchanged", "all") for arm in r.ARMS}
            for cid, found in several.items()
        },
        faults={"withdrawn, not unaffected": [], "unsupported": [], "budgets": []},
    )
    return json.loads(json.dumps(seal(report)))


@pytest.fixture
def known():
    return archive()


@pytest.fixture
def report(known):
    found = authored(known)
    # The returned test pushes an affected one below a budget, which the study has to report.
    found["faults"]["budgets"] = ["history unchanged 1 harbor", "panel unchanged 1 harbor"]
    return found


def test_the_recount_agrees_with_the_other_scorer(report, known):
    counted = r.audit(report, known)
    assert (counted["cases"], counted["tests"], counted["restored"]) == (4, 7, 1)
    assert report["cases"]["harbor"]["orders"]["isolated"] == ids("edit far busy dim")
    assert report["cases"]["mole"]["orders"]["isolated"] == ids("winch boom")
    assert report["cases"]["mole"]["orders"]["audited"] == ids("crane winch boom")


# Mutations. The digest over the decisions is renewed, so that the named check has to find each.


def one(report, cid="harbor", name="calm"):
    return report["cases"][cid]["tests"][T + name]


def sealed_answer(report, cid="harbor", name="calm"):
    return one(report, cid, name)["answers"]["sealed"]


def fabricated_answer(report, known):
    sealed_answer(report, name="far").update(check="confirmed", isolated=True)


def ignored_refusal(report, known):
    sealed_answer(report)["check"] = "refused: another effect"


def empty_answer(report, known):
    sealed_answer(report)["check"] = ""


def other_proof(report, known):
    sealed_answer(report)["record"]["proof"] = sealed_answer(report, name="far")["proof"]


def other_digest(report, known):
    answer = sealed_answer(report)
    answer["proof"] = answer["record"]["proof"] = "0" * 64


def changed_parent(report, known):
    known["harbor"]["proofs"][T + "calm"]["tier"] = "dependency"


def other_test(report, known):
    sealed_answer(report)["record"]["test"] = T + "far"


def one_side(report, known):
    del sealed_answer(report)["record"]["base"]


def other_snapshot(report, known):
    record = sealed_answer(report)["record"]
    record["base"], record["head"] = record["head"], record["base"]


def missing_neighbor(report, known):
    answer = sealed_answer(report)
    answer["record"]["base"]["neighbors"] = []
    answer["effects"]["base"] = {}


def hidden_module(report, known):
    known["harbor"]["tests"].add("test_dock.py::one")
    known["harbor"]["labels"]["first"]["test_dock.py::one"] = "unaffected"
    report["cases"]["harbor"]["discovered"].append("test_dock.py::one")


def softened_effect(report, known):
    sealed_answer(report)["effects"]["head"]["test_quay.py"] = "none"


def bad_record(report, known):
    answer = sealed_answer(report)
    answer["record"]["head"]["neighbors"][0]["effect"] = "changed"
    answer["effects"]["head"]["test_quay.py"] = "changed"


def unnamed_restoration(report, known):
    sealed_answer(report, "mole", "crane")["record"]["head"]["neighbors"][0]["restored"] = []


def unsorted_list(report, known):
    sealed_answer(report)["record"]["head"]["collected"].reverse()


def other_modules(report, known):
    report["cases"]["harbor"]["modules"]["base"]["tests"] = 1


def unsettled(report, known):
    report["cases"]["harbor"]["settings"]["status"] = "changed"


def silent_refusal(report, known):
    sealed_answer(report, name="far")["open"] = []


def good_refusal(report, known):
    sealed_answer(report, name="far")["open"][0][2] = "restored"


def hidden_return(report, known):
    one(report, name="far")["restored"] = False


def kept_out(report, known):
    for arm in ("audited", "isolated"):
        report["cases"]["harbor"]["orders"][arm].remove(T + "far")


def other_place(report, known):
    order = report["cases"]["harbor"]["orders"]["audited"]
    order.append(order.pop(1))


def early_withdrawal(report, known):
    one(report, "mole", "winch")["withdrawn"] = True


def left_in(report, known):
    report["cases"]["mole"]["orders"]["isolated"].insert(0, T + "crane")


def added_test(report, known):
    report["cases"]["lock"]["orders"]["isolated"].append(T + "pole")


def one_method(report, known):
    one(report, "mole", "crane")["answers"]["extended"] = NEVER | dict(isolated=False)


def older_method(report, known):
    one(report)["answers"]["extended"] = NEVER | dict(isolated=False)


def untrusted(report, known):
    one(report, "mole", "crane")["trust"] = "refused: a changed setting"


def unasked(report, known):
    one(report, "mole", "crane")["trust"] = None


def split_answers(report, known):
    answers = one(report)["answers"]
    answers["extended"] = answers["sealed"] | dict(check="undecided: a limit", isolated=False)


def late_doubt(report, known):
    one(report, "mole", "crane")["obligations"][0][1] = "open"


def dropped_doubt(report, known):
    one(report, "mole", "crane")["obligations"].pop(0)


def other_role(report, known):
    one(report, "lock", "sill")["role"] = "unselected"


def other_rank(report, known):
    one(report, "mole", "winch")["rank"] = 1


def dropped_test(report, known):
    del report["cases"]["harbor"]["tests"][T + "far"]


def edited_test(report, known):
    known["harbor"]["direct"].add(T + "calm")
    report["cases"]["harbor"]["direct"].append(T + "calm")


def older_order(report, known):
    report["cases"]["lock"]["orders"]["resolved"].reverse()


def wrong_total(report, known):
    report["populations"]["panel"]["totals"]["unchanged"]["all"]["isolated"]["fp"] -= 1


def wrong_budget(report, known):
    report["second"]["totals"]["whole_head"]["3"]["shipped"]["tn"] += 1


def wrong_rate(report, known):
    row = report["populations"]["history"]["totals"]["unchanged"]["all"]["audited"]
    row["precision"]["value"] = 0.99


def wrong_change(report, known):
    report["multi"]["mole"]["isolated"]["tn"] += 1


def missing_change(report, known):
    del report["multi"]["harbor"]


def wrong_move(report, known):
    moves = report["populations"]["history"]["moves"]["metaclass to isolated"]
    moves["unchanged"]["all"]["cases"] = {}


def missing_comparison(report, known):
    del report["populations"]["panel"]["moves"]["metaclass to audited"]


def changed_label(report, known):
    known["lock"]["labels"]["first"][T + "sill"] = "affected"


def missing_label(report, known):
    del known["harbor"]["labels"]["first"][T + "lost"]


def other_neighbors(report, known):
    report["effort"]["effects"]["none"] = 11


def other_effort(report, known):
    report["effort"]["confirmed"] = 8


def hidden_fault(report, known):
    report["faults"]["budgets"].pop()


def crash_behind(report, known):
    one(report)["crash"] = "internal KeyError"


@pytest.mark.parametrize(
    "mutate, answer",
    [
        (fabricated_answer, "a record and an answer that do not fit"),
        (ignored_refusal, "isolated against the checker"),
        (empty_answer, "an unknown answer"),
        (other_proof, "a record of another proof"),
        (other_digest, "the digest of another proof"),
        (changed_parent, "the digest of another proof"),
        (other_test, "a record of another test"),
        (one_side, "a record without both sides"),
        (other_snapshot, "a record of another snapshot"),
        (missing_neighbor, "a missing or an additional neighbor"),
        (hidden_module, "an overlooked test module"),
        (softened_effect, "other effects than in the record"),
        (bad_record, "a record with an open neighbor"),
        (unnamed_restoration, "unfounded restoration"),
        (unsorted_list, "an unsorted or repeated list"),
        (other_modules, "other numbers of modules"),
        (unsettled, "unsettled settings"),
        (silent_refusal, "neither a record nor an open obligation"),
        (good_refusal, "an unfounded refusal"),
        (hidden_return, "a restoration that does not follow"),
        (kept_out, "the audited order does not follow"),
        (other_place, "the audited order does not follow"),
        (early_withdrawal, "a withdrawal that does not follow"),
        (left_in, "the isolated order does not follow"),
        (added_test, "the isolated order does not follow"),
        (one_method, "isolated against its answers"),
        (older_method, "isolated against its answers"),
        (untrusted, "another old answer"),
        (unasked, "a check of milestone 99 that does not fit"),
        (split_answers, "two answers about one proof"),
        (late_doubt, "other open obligations"),
        (dropped_doubt, "other obligations than in milestone 99"),
        (other_role, "another role"),
        (other_rank, "another rank"),
        (dropped_test, "a proof is not asked"),
        (edited_test, "other asked tests"),
        (older_order, "another resolved order"),
        (wrong_total, "another total"),
        (wrong_budget, "another total"),
        (wrong_rate, "another total"),
        (wrong_change, "another total of one change"),
        (missing_change, "Other changes with a second test module"),
        (wrong_move, "Other moved tests"),
        (missing_comparison, "Other comparisons"),
        (changed_label, "another total"),
        (missing_label, "a test without a label"),
        (other_neighbors, "Other effort: effects"),
        (other_effort, "Other effort: confirmed"),
        (hidden_fault, "Other faults"),
        (crash_behind, "a crash behind a decision"),
    ],
    ids=lambda value: getattr(value, "__name__", ""),
)
def test_a_changed_report_or_parent_fails(report, known, mutate, answer):
    mutate(report, known)
    with pytest.raises(ValueError, match=answer):
        r.audit(seal(report), known)


def test_a_decision_changed_after_the_prediction_fails(report, known):
    one(report)["reason"] = "another sentence"
    with pytest.raises(ValueError, match="changed after the prediction"):
        r.audit(report, known)


# Documents


def test_the_inventory_joins_both_labels_last(report, known):
    rows = r.listed(report, known)
    assert [
        found["test"][len(T) :] for found in rows
    ] == "calm far gate pole sill crane winch".split()
    assert [found["decision"] for found in rows] == [
        *("stays out", "returns", "stays out", "not selected", "stays", "leaves", "stays")
    ]
    assert all(list(found)[-1] == "label" for found in rows)
    assert rows[4]["label"] == dict(first="unaffected", second="affected")
    assert rows[1]["neighbors"]["head"] == {"test_quay.py": "changed"}
    assert rows[1]["open"][0] | dict(reason="") == {
        **{"side": "base", "path": "test_quay.py", "class": "changed", "reason": ""},
        "methods": ["sealed", "extended"],
    }
    assert (rows[1]["place"], rows[1]["selected"]["metaclass"]) == (3, None)
    assert rows[1]["selected"]["isolated"] == 2
    known["harbor"]["labels"]["first"][T + "calm"] = "affected"
    again = r.listed(dict(cases=dict(reversed(report["cases"].items()))), known)
    assert again[0] == rows[0] | dict(label=dict(first="affected")) and again[1:] == rows[1:]


def test_both_documents_use_every_table(report, known):
    found, pages = r.tables(report, known), [(r.DATA / name).read_text() for name in r.DOCUMENTS]
    used = {
        row[11:-4] for page in pages for row in page.splitlines() if row.startswith("<!-- table ")
    }
    pools = product((*r.TITLES, "second"), ("unchanged", "whole-head"))
    spare = {f"{name}-{pool}-budgets" for name, pool in pools}
    assert found.keys() - used == spare - {f"{name}-unchanged-budgets" for name in r.TITLES}
    for page in pages:
        r.fill(page, found)


def test_the_tables_name_what_returns_and_what_leaves(report, known):
    found = r.tables(report, known)
    assert [line.split(" | ")[1] for line in found["withdrawals"][2:]] == ids_in_code("calm far")
    assert "| D changed | D changed | no record | returns |" in found["withdrawals"][3]
    assert "| A none | A none | confirmed | stays out |" in found["withdrawals-alone"][2]
    assert [line.split(" | ")[1] for line in found["blocked"][2:]] == ids_in_code("crane winch")
    assert "| C restored | C restored | confirmed | leaves | unaffected |" in found["blocked"][2]
    assert found["audit"][2:] == [
        "| beside a second test module | 2 | 1 | 1 |",
        "| the only test module | 1 | 1 | 0 |",
        "| in a run that is not settled | 0 | 0 | 0 |",
    ]
    assert found["proofs"][-1] == "| All | 4 | 2 | 0 | 0 | 1 | 1 | 2 | 0 |"
    assert found["refusals"][2:] == [
        "| D changed | a test can leave a place changed that the proof reads | 2 | 2 | 2 |"
    ]
    assert found["conditions"][-1].endswith("| 1 | at least 2 | no |")
    assert [row.split(" | ")[1:3] for row in found["changed"][2:]] == [
        [f"`{T}far`", "returns"],
        [f"`{T}crane`", "leaves"],
    ]
    pushed = f"| `harbor` | unchanged | 1 | leaves | place of another test | affected | `{T}busy` |"
    assert pushed in found["recommendations"]
    assert "unaffected / affected" not in "".join(found["withdrawals-alone"])


@pytest.mark.parametrize(
    "reason, kind",
    [
        ("tests/a.py: it uses sys.modules", "it uses …"),
        ("import cycle", "an import cycle without its package above it"),
        ("a/lib.py and lib.py can have one name", "two files can have one name"),
        ("tests/a.py::one may change lib.A, and path limit", "a test that may write such a place"),
        ("decision limit", "decision limit"),
    ],
)
def test_a_mechanism_names_no_project(reason, kind):
    assert r.mechanism(reason).startswith(kind)


def ids_in_code(text):
    return [f"`{sid}`" for sid in ids(text)]


def test_a_stale_table_or_inventory_fails(report, known, tmp_path, monkeypatch):
    monkeypatch.setattr(r, "DATA", tmp_path)
    for name in r.DOCUMENTS:
        (tmp_path / name).write_text("# Page\n\n<!-- table blocked -->\n<!-- end blocked -->\n")
    found, rows = r.tables(report, known), r.listed(report, known)
    with pytest.raises(ValueError, match="Stale README.md, DETAILS.md, inventory.jsonl"):
        r.publish(found, rows, write=False)
    r.publish(found, rows, write=True)
    r.publish(found, rows, write=False)
    for name in ("README.md", r.INVENTORY):
        path = tmp_path / name
        text = path.read_text()
        path.write_text(text.replace("unaffected", "affected", 1))
        with pytest.raises(ValueError, match=f"Stale {name}"):
            r.publish(found, rows, write=False)
        path.write_text(text)


def receipt(report):
    groups = report["populations"] | {"vantage, second draft": report["second"]}
    names = ("version", "parents", "effort", "predictions", "faults")
    return {name: deepcopy(report[name]) for name in names} | dict(
        withdrawn=dict(mole=[T + "crane"]),
        restored=dict(harbor=[T + "far"]),
        totals={
            name: {pool: deepcopy(cuts["all"]) for pool, cuts in part["totals"].items()}
            for name, part in groups.items()
        },
    )


def test_the_receipt_has_to_repeat_the_report(report):
    r.sealed(receipt(report), report)
    seals = [receipt(report) for _ in range(5)]
    seals[0]["withdrawn"].clear()
    seals[1]["restored"].clear()
    seals[2]["totals"]["panel"]["unchanged"]["isolated"]["tp"] += 1
    seals[3]["effort"]["confirmed"] = 1
    seals[4]["program"] = dict(files={"pyproject.toml": "0" * 64})
    answers = ("Other withdrawn", "Other restored", "another total", "other effort", "Pin drift")
    for changed, answer in zip(seals, answers, strict=True):
        with pytest.raises(ValueError, match=answer):
            r.sealed(changed, report)


def test_the_recount_does_not_import_what_it_checks():
    text = (ROOT / "scripts/recount_cross_file_state.py").read_text()
    imports = [line for line in text.splitlines() if line.startswith(("import ", "from "))]
    banned = ("evaluate_cross", "review_metrics", "cross_file_state", "cross_file_check")
    assert not [line for line in imports if any(name in line for name in banned)]

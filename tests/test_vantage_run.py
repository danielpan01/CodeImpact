"""Rehearse the prospective sequence on authored changes. Nothing here opens the sealed panel."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]

TOLLS = """def toll(boats):
    return boats * 2


def depth(level):
    return level + 1


DUTIES = {"toll": toll}


def quote(kind, boats):
    return DUTIES[kind](boats)
"""
TOLL_TESTS = """from harbor import tolls
from harbor.tolls import depth, toll


def test_toll():
    assert toll(2) > 0


def test_depth():
    assert depth(1) == 2


def test_quote():
    assert tolls.quote("toll", 2) > 0
"""
LAMP = """class Lamp:
    brand = "tin"

    def __init__(self, oil):
        self.oil = oil

    def burn(self):
        return self.oil - 1

    def refill(self, amount):
        self.oil = amount
        return self
"""
LAMP_TESTS = """from lantern.lamp import Lamp


def test_action():
    action = getattr(Lamp(4), "burn")
    assert action() < 4


def test_burn():
    assert Lamp(3).burn() < 3


def test_refill():
    assert Lamp(1).refill(5).oil == 5
"""
FRUIT = """def pick(row):
    return row[0]


def count(row):
    return len(row)
"""
FRUIT_TESTS = """import weather

from orchard import count, pick


def test_pick():
    assert pick([1, 1]) == 1


def test_count():
    assert count([1]) == 1


def test_storm():
    assert weather.storm(pick)
"""

SOURCES = {
    "ferry": (
        {"harbor/__init__.py": "", "harbor/tolls.py": TOLLS, "tests/test_tolls.py": TOLL_TESTS},
        {"harbor/tolls.py": TOLLS.replace("boats * 2", "boats * 3")},
    ),
    "lantern": (
        {"lantern/__init__.py": "", "lantern/lamp.py": LAMP, "tests/test_lamp.py": LAMP_TESTS},
        {"lantern/lamp.py": LAMP.replace("oil - 1", "oil - 2").replace("tin", "brass")},
    ),
    "orchard": (
        # Real projects also hold files that this Python version cannot parse.
        {"orchard.py": FRUIT, "test_orchard.py": FRUIT_TESTS, "sketches/crate.py": "def (:\n"},
        {
            "orchard.py": FRUIT.replace("row[0]", "row[-1]"),
            "test_orchard.py": FRUIT_TESTS.replace("[1, 1]", "[2, 1]"),
        },
    ),
}
TOLL, DEPTH, QUOTE = (f"tests/test_tolls.py::test_{name}" for name in ("toll", "depth", "quote"))
ACTION, BURN, REFILL = (f"tests/test_lamp.py::test_{n}" for n in ("action", "burn", "refill"))
PICK, COUNT, STORM = (f"test_orchard.py::test_{name}" for name in ("pick", "count", "storm"))

# Authored proofs: claim, tier, changed operation and its place. The last one is refused.
CLAIMS = {
    QUOTE: ("reach", "confirmed", "harbor/tolls.py::toll", [2, 11, 2, 20]),
    BURN: ("reach", "confirmed", "lantern/lamp.py::Lamp.burn", [8, 15, 8, 27]),
    ACTION: ("reach", "conditional", "lantern/lamp.py::Lamp.burn", [8, 15, 8, 27]),
    REFILL: ("avoid", "dependency", "lantern/lamp.py::Lamp", [2, 4, 2, 17]),
    STORM: ("reach", "confirmed", "orchard.py::pick", [2, 11, 2, 17]),
}
REFUSAL = "undecided: weather is not captured"
CONFIG = {"pytest.ini": "[pytest]\n"}
OPEN = ["callbacks", "An outside call receives the function"]
LABELS = {
    "ferry": {TOLL: "affected", DEPTH: "unaffected", QUOTE: "affected"},
    "lantern": {ACTION: "affected", BURN: "affected", REFILL: "unaffected"},
    "orchard": {PICK: "affected", COUNT: "unaffected", STORM: "uncertain"},
}
REVIEWS = {
    cid: dict(
        family=f"authored/{cid}",
        stratum="deep" if cid == "ferry" else "shore",
        labels=dict(
            first=labels,
            second=labels | dict.fromkeys(labels.keys() & {QUOTE}, "uncertain"),
            adjudicated=labels,
        ),
    )
    for cid, labels in LABELS.items()
}

# The expected orders, worked out by hand from the claims. Every other arm keeps the parent.
PARENT = {"ferry": [TOLL], "lantern": [ACTION, BURN, REFILL], "orchard": [PICK, STORM]}
ORDERS = {
    "additions": {"ferry": [TOLL, QUOTE]},
    "cuts": {"lantern": [ACTION, BURN]},
    "combined": {"ferry": [TOLL, QUOTE], "lantern": [ACTION, BURN]},
    "ranking": {"lantern": [BURN, ACTION, REFILL]},
    "combined-ranking": {"ferry": [QUOTE, TOLL], "lantern": [BURN, ACTION]},
    "unconditional": {"ferry": [TOLL, QUOTE]},
}


def snapshots(cid):
    base, edits = SOURCES[cid]
    return dict(base=dict(base), head=base | edits)


def capture(cid, config=CONFIG, hidden=()):
    """A saved case with a complete authored Git receipt. It holds more than an arm may read.

    The tree also lists the hidden files, but the case has no text for them.
    """
    from scripts import check_prism

    files = snapshots(cid)
    other = config | dict.fromkeys(hidden, "")
    whole = {side: SimpleNamespace(files=texts | other) for side, texts in files.items()}
    revisions = check_prism.authored_runner(SimpleNamespace(**whole))["revisions"]
    for record in revisions.values():
        for path in other:
            del record["receipt"]["source_sha256"][path]
    return dict(
        id=cid,
        repository=f"authored/{cid}",
        labels=LABELS[cid],
        inputs={side: dict(files=texts) for side, texts in files.items()},
        review_data=dict.fromkeys(files, config),
        revisions=revisions,
        license="MIT",
    )


def claims(base, head, inputs, tests=None, checks=None):
    """Authored proofs in the shape of `operation_arms.study`, instead of the real engine."""
    found = {}
    for sid in sorted(set(inputs["tests"]) - set(inputs["direct"])):
        found[sid] = dict(record=None, open=[OPEN])
        if sid not in CLAIMS:
            continue
        claim, tier, symbol, span = CLAIMS[sid]
        chain = [["", [0] * 4, sid], [sid, [6, 4, 6, 9], symbol]]
        reached = dict(kind="operation", symbol=symbol, span=span, chain=chain)
        side = dict(rows=1, scripts=2, entered=[sid], inert=[dict(symbol=symbol, span=span)])
        if claim == "reach":
            side = dict(arrivals=[reached], scripts=1, aside=0)
            found[sid]["mechanism"] = "entry"
        record = dict(claim=claim, test=sid, tier=tier, base=side, head=side)
        found[sid] |= dict(record=record | dict(assumptions=[["dependency", "pytest"]]), open=[])
        if sid == STORM:
            found[sid]["refused"] = REFUSAL
    return found


def accept(base, head, record):
    return None


def checkers():
    return dict(reach=accept, avoid=accept)


@pytest.fixture(scope="module")
def modules():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(ROOT))
        patch.setenv("PYTHONHASHSEED", "11")
        from scripts import operation_arms, vantage_arms, vantage_run

        patch.setattr(operation_arms, "study", claims)
        patch.setattr(operation_arms, "checkers", checkers)
        yield vantage_run, vantage_arms, operation_arms.decide


@pytest.fixture(scope="module")
def run(modules):
    return modules[0]


@pytest.fixture(scope="module")
def arms(modules):
    return modules[1]


@pytest.fixture(scope="module")
def decide(modules):
    return modules[2]


@pytest.fixture(scope="module")
def answers(arms, decide):
    """The real adapter on every authored change, as plain JSON."""
    return {
        cid: json.loads(arms.serialize(arms.apply(arms.source(capture(cid)), decide, accept)))
        for cid in SOURCES
    }


# Arms


def test_the_new_arms_follow_the_fixed_policies(arms, answers):
    for cid, row in answers.items():
        assert not row["unavailable"] and row["audit"] == "passed"
        assert set(row["orders"]) == {*arms.REFERENCES, *ORDERS}
        assert row["orders"][arms.PARENT] == PARENT[cid]
        for arm, changed in ORDERS.items():
            assert row["orders"][arm] == changed.get(cid, PARENT[cid]), (cid, arm)
    assert answers["ferry"]["evidence"]["combined"][QUOTE] == "confirmed reach"
    assert answers["orchard"]["direct"] == [PICK]


def test_a_refused_claim_is_reported_and_not_used(arms, answers):
    step = answers["orchard"]["trail"][arms.OPERATION]
    assert step["refused"] == [["reach", STORM, REFUSAL]]
    assert step["facts"]["reach"] == {} and step["records"] == []


def test_identity_and_labels_of_a_capture_never_reach_an_arm(arms):
    case = capture("lantern")
    other = case | dict(id="else", repository="authored/else", labels={}, population="deep")
    assert arms.source(case) == arms.source(other)
    case["inputs"] |= {"label": "affected"}
    assert arms.source(case) == arms.source(other)
    assert set(arms.source(case)) == {"base", "head", "capture"}
    assert set(arms.source(case)["capture"]) == {"revisions", "review_data", "license"}


@pytest.mark.parametrize(("reverse", "cold"), [(True, False), (False, True), (True, True)])
def test_file_order_and_cold_engines_change_nothing(arms, answers, decide, reverse, cold):
    again = arms.apply(arms.source(capture("lantern")), decide, accept, reverse, cold)
    assert arms.serialize(again) == arms.serialize(answers["lantern"])


def test_the_operation_method_gets_the_agreed_inputs_only(arms, decide):
    seen = []

    def spy(base, head, inputs):
        seen.append((base, head, inputs))
        return decide(base, head, inputs)

    case = capture("lantern")
    arms.apply(arms.source(case), spy, accept)
    ((base, head, inputs),) = seen
    assert dict(base=base, head=head) == snapshots("lantern")
    trees = {side: row["receipt"]["tree"] for side, row in case["revisions"].items()}
    assert inputs == dict(
        tests=[ACTION, BURN, REFILL],
        direct=[],
        parent=PARENT["lantern"],
        evidence=dict.fromkeys(PARENT["lantern"], "resolved"),
        protected=[],
        withdrawn=[],
        settings={side: dict(texts=CONFIG, tree=tree) for side, tree in trees.items()},
    )


@pytest.fixture(scope="module")
def lantern(arms):
    """The inherited arms of one change. The configuration it was captured with comes later."""
    return arms.inherited(arms.source(capture("lantern")))


@pytest.mark.parametrize(
    ("config", "hidden", "status", "reason"),
    [
        (CONFIG, [], "supported", "every relevant setting is understood and equal"),
        ({}, [], "supported", "every relevant setting is understood and equal"),
        ({}, ["setup.py"], "missing", "the text of setup.py was not passed for base and head"),
        ({}, ["tests/pytest.ini"], "unsupported", "can replace the root configuration"),
        ({}, ["tox.ini"], "unsupported", "is in the tree without captured text"),
    ],
)
def test_a_cut_needs_the_text_of_every_listed_configuration(
    arms, decide, lantern, config, hidden, status, reason
):
    _, facts, trail = lantern
    change = arms.source(capture("lantern", config, hidden))
    arms.successors(change, facts, trail, decide, accept, False)
    step, cut = trail.steps[arms.OPERATION], status == "supported"
    assert step["settings"]["status"] == status and reason in step["settings"]["reason"]
    assert step["outcomes"][REFILL]["outcome"] == ("avoided" if cut else "settings")
    assert trail.orders["cuts"] == (ORDERS["cuts"] if cut else PARENT)["lantern"]
    assert trail.orders["additions"] == PARENT["lantern"]


def test_a_test_that_an_earlier_study_decided_is_never_added(arms, decide, monkeypatch):
    change = arms.source(capture("ferry"))
    _, facts, trail = arms.inherited(change)
    arms.successors(change, facts, trail, decide, accept, False)
    assert trail.steps[arms.OPERATION]["withdrawn"] == []
    assert trail.orders["additions"] == [TOLL, QUOTE]
    # The filter of the methods before. Here it has something against one of the two candidates.
    monkeypatch.setattr(arms.evaluate_constructor_flow, "candidates", lambda *_: [DEPTH])
    arms.successors(change, facts, trail, decide, accept, False)
    step = trail.steps[arms.OPERATION]
    assert step["withdrawn"] == [QUOTE] and step["outcomes"][QUOTE]["outcome"] == "withdrawn"
    assert all(trail.orders[arm] == [TOLL] for arm in ORDERS)


def test_no_capture_and_a_damaged_capture_are_different(arms, decide, lantern):
    _, facts, trail = lantern
    case = capture("lantern")
    for change in (dict(snapshots("lantern")), arms.source(case | dict(review_data=None))):
        arms.successors(change, facts, trail, decide, accept, False)
        assert trail.steps[arms.OPERATION]["settings"]["status"] == "missing"
        assert trail.orders["cuts"] == PARENT["lantern"]
    case["review_data"] = dict(case["review_data"], head={"pytest.ini": "[pytest]\naddopts = -q\n"})
    with pytest.raises(ValueError, match="Detached configuration text pytest.ini"):
        arms.successors(arms.source(case), facts, trail, decide, accept, False)


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        (lambda a: a["records"].clear(), "No confirmed reach record for"),
        (lambda a: a["records"].append(a["records"][0]), "Repeated operation record"),
        (lambda a: a["facts"]["reach"].update(other="confirmed"), "unknown tests"),
        (lambda a: a["facts"]["reach"].update({QUOTE: "likely"}), "unknown status"),
        (lambda a: a["orders"]["combined"].reverse(), "Two orders for combined"),
        (lambda a: a.pop("facts"), "facts"),
    ],
)
def test_an_inconsistent_answer_leaves_only_the_new_arms_unavailable(arms, decide, change, reason):
    def bad(base, head, inputs):
        answer = decide(base, head, inputs)
        change(answer)
        return answer

    row = arms.apply(arms.source(capture("ferry")), bad, accept)
    assert set(row["unavailable"]) == set(ORDERS)
    assert all(reason in text for text in row["unavailable"].values())
    assert row["orders"][arms.PARENT] == PARENT["ferry"]
    assert not ORDERS.keys() & row["orders"].keys()


def test_a_record_that_fails_its_second_check_is_not_used(arms, decide):
    row = arms.apply(arms.source(capture("ferry")), decide, lambda *_: "disagrees: other span")
    reason = f"ValueError: The checker refuses {QUOTE}: disagrees: other span"
    assert row["unavailable"] == dict.fromkeys(ORDERS, reason)


def test_two_owners_of_a_module_stop_every_method(arms, decide):
    change = snapshots("orchard")
    for files in change.values():
        files["orchard/__init__.py"] = files["orchard.py"]
    row = arms.apply(change, decide, accept)
    assert row["orders"] == row["evidence"] == {}
    assert set(row["unavailable"]) == {*arms.REFERENCES, *ORDERS}
    assert "Ambiguous module layout" in row["unavailable"]["shipped"]
    assert row["unavailable"]["combined"] == f"{arms.PARENT} is unavailable"
    assert (row["audit"], row["tests"]) == ("unavailable", [COUNT, PICK, STORM])


def test_a_source_with_an_unread_module_stays_with_the_shipped_order(arms, decide):
    row = arms.apply(arms.source(capture("lantern", {}, ["setup.py"])), decide, accept)
    assert list(row["orders"]) == ["shipped"]
    assert "complete supported Python tree" in row["unavailable"]["meridian"]
    assert row["unavailable"]["cuts"] == f"{arms.PARENT} is unavailable"


def test_the_first_difference_to_a_historical_record_is_named(arms):
    same = {"orders": {"a": ["x", "y"]}, "n": 1}
    assert arms.difference(same, json.loads(json.dumps(same))) == ""
    for other, text in (
        ({"orders": {"a": ["y", "x"]}, "n": 1}, "/orders/a/1: 'x' became 'y'"),
        ({"orders": {"a": ["x"]}, "n": 1}, "/orders/a: 2 entries became 1"),
        ({"orders": {}, "n": 1}, "/orders/a: only expected"),
        (same | {"m": 0}, "/m: only found"),
        (same | {"n": 2}, "/n: 1 became 2"),
    ):
        assert arms.difference(same, other) == text


# One sealed phase in this process


@pytest.fixture
def study(run, answers, tmp_path, monkeypatch):
    """A small root with authored captures. The crew repeats the answers of the real adapter."""

    class Crew:
        extra = set()

        def __init__(self, mode, workers):
            assert mode in run.MODES
            self.used = set(self.extra)

        def map(self, changes):
            known = [(snapshots(cid)["head"], cid) for cid in SOURCES]
            for change in changes:
                cid = next((cid for head, cid in known if head == change["head"]), None)
                yield answers[cid] if cid else dict(unavailable={})

    monkeypatch.setattr(run, "Crew", Crew)
    root = tmp_path / "root"
    texts = {f"pack/cases/{cid}.json": json.dumps(capture(cid)) for cid in SOURCES}
    texts |= {name: "Authored.\n" for name in run.DOCUMENTS}
    texts |= {"pack/reviews.json": json.dumps(REVIEWS), "scripts/vantage_run.py": "import json\n"}
    texts["scripts/reach_check_spare.py"] = "SPARE = 1\n"  # No other module imports it.
    for name, text in texts.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    folder = root / "phase"
    run.freeze(folder, run.authored("pack", root), root)
    return root, folder, Crew


@pytest.fixture
def few(run):
    return run.policy.Effort((20, 438), (20, 95970))


def test_the_whole_sequence_on_a_small_root(run, arms, study, few, tmp_path):
    root, folder, _ = study
    status = run.predict(folder, root=root)
    assert (status["state"], status["attempt"], status["recorded"]) == ("complete", 1, 3)
    again, output = tmp_path / "again", tmp_path / "result"
    for mode in run.MODES:
        assert run.replay(folder, again, mode, root=root)["same"]
    result = run.compare(folder, output, again, root, few)

    # Affected, unaffected, missed and uncertain unchanged tests, counted by hand.
    rows = result["scores"]["pooled"]["arms"]
    want = {arms.PARENT: (3, 1, 1, 1), "additions": (4, 1, 0, 1), "cuts": (3, 0, 1, 1)}
    want |= {"combined": (4, 0, 0, 1), "ranking": (3, 1, 1, 1), "unconditional": (4, 1, 0, 1)}
    for arm, expected in want.items():
        row = rows[arm]["cuts"]["unchanged"]["all"]
        assert tuple(row[k] for k in ("tp", "fp", "fn", "uncertain")) == expected, arm
    assert set(result["scores"]) == {"pooled", "deep", "shore"}
    recall = rows[arms.PARENT]["macro"]["unchanged"]["all"]["recall"]
    assert recall == {"value": 0.75, "defined": 2, "undefined": 1}
    drafts = [result["drafts"][d]["combined"]["unchanged"]["all"]["tp"] for d in run.DRAFTS]
    assert drafts == [4, 3, 4]
    assert result["reached"]["combined"]["unchanged"] == {"newly": [], "lost": []}

    verdict = {name: row["status"] for name, row in result["conditions"]["combined"].items()}
    groups = {status: {k for k, v in verdict.items() if v == status} for status in verdict.values()}
    assert groups == {
        "pass": {
            *("losses", "budgets", "evidence", "vetoes", "protected", "consistent", "benefit"),
            *("breadth", "strict gain", "checked proofs", "determinism", "first observation"),
        },
        "fail": {"replication", "new panel", "assumptions"},
        "unavailable": {"resources", "audits", "development", "baseline"},
    }
    gains = result["conditions"]["combined"]["strict gain"]["found"]
    assert [row for row in gains if row[1] == "unchanged"] == [
        ["ferry", "unchanged", cut, 1, 2] for cut in ("3", "5", "10", "all")
    ]
    assert result["conditions"]["ranking"]["strict gain"]["status"] == "fail"

    # The one uncertain pick counts as wrong, then as right.
    for arm, low, high in ((arms.PARENT, (3, 2, 1), (4, 1, 1)), ("combined", (4, 1, 0), (5, 0, 0))):
        row = rows[arm]["cuts"]["unchanged"]["all"]["extremes"]
        for way, expected in (("pessimistic", low), ("optimistic", high)):
            assert tuple(row[way][k] for k in ("tp", "fp", "fn")) == expected, (arm, way)
    text = (output / "comparison.md").read_text()
    assert "Not compared with the historical orders" in text and "Human review is pending" in text
    assert "| combined | 80.00% (4/5) to 100.00% (5/5) | 100.00% (4/4) to 100.00% (5/5) |" in text
    assert f"| {arms.PARENT} | 1×2 | 0 | — | — |" in text
    assert "| combined | 1×2 | 0 | none | none |" in text
    ferry = ("1 / 0 / 0", "1 / 0 / 0", "2 / 0 / 0", "1 / 0 / 0", "2 / 0 / 0")
    assert f"| ferry | deep | 2 | {' | '.join(ferry)} |" in text
    assert json.loads((output / "comparison.json").read_bytes())["manifest"] == status["manifest"]


def place(root, texts, times=()):
    """Write JSON values or texts, and set the age of some files."""
    for name, value in texts.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(value if isinstance(value, str) else json.dumps(value))
    for name, seconds in dict(times).items():
        os.utime(root / name, (seconds, seconds))


BENEFIT = {"status": "pass", "why": "Authored.", "found": []}


def developed(run, smoke=False, facts="one", sealed="one"):
    """A policy study with one arm, and the sealed receipt that names its facts."""
    found = dict(smoke=smoke, facts=facts, conditions={"combined": {"benefit": BENEFIT}})
    return {run.DEVELOPMENT: found, run.SEALED: dict(facts=sealed)}


def test_the_development_result_travels_in_the_manifest(run, study, few, tmp_path):
    root, _, _ = study
    place(root, developed(run))
    folder = root / "later"
    frozen = run.freeze(folder, run.authored("pack", root), root)["development"]
    assert frozen.keys() == {run.DEVELOPMENT, run.SEALED}
    inputs = run.phase.load(folder)[0]["inputs"]["files"]
    assert run.SEALED in inputs and not [name for name in inputs if name.startswith("reports/")]
    run.predict(folder, root=root)
    (root / run.DEVELOPMENT).unlink()  # Reports are not part of a fresh checkout.
    rows = run.compare(folder, tmp_path / "result", root=root, effort=few)["conditions"]
    assert rows["combined"]["development"] == BENEFIT
    assert rows["cuts"]["development"]["status"] == "unavailable"
    rewrite(root / run.SEALED, "one", "two")
    with pytest.raises(ValueError, match="Changed inputs: datasets/path-closure-v1/receipt.json"):
        run.phase.verify(folder, root)


@pytest.mark.parametrize(
    ("given", "times", "message"),
    [
        (dict(smoke=True), {}, "is a short run"),
        (dict(facts="two"), {}, "rests on other facts"),
        (
            {},
            {"scripts/operation_arms.py": 300},
            "path-closure-v1/receipt.json is older than scripts/operation_arms.py",
        ),
        (
            {},
            {"scripts/policy_study.py": 300},
            "reports/policy_study.json is older than scripts/policy_study.py",
        ),
    ],
)
def test_a_stale_development_result_stops_the_freeze(run, study, given, times, message):
    root, _, _ = study
    texts = developed(run, **given)
    code = {
        "scripts/operation_arms.py": "import json\n",
        "scripts/policy_study.py": "import json\n",
    }
    place(root, texts | code, dict.fromkeys(code, 100) | dict.fromkeys(texts, 200) | times)
    with pytest.raises(ValueError, match=message):
        run.freeze(root / "later", run.authored("pack", root), root)
    assert not (root / "later").exists()


def test_the_real_panel_needs_the_adapter_proof_and_the_development_result(run, study, monkeypatch):
    root, _, _ = study
    pack = run.authored("pack", root)._replace(name=run.PANEL)
    with pytest.raises(ValueError, match="Rebuild the historical orders"):
        run.freeze(root / run.PHASE, pack, root)
    place(root, {run.ADAPTER: {}})
    proof = dict(matched=1, refused=[], records="", data={})
    monkeypatch.setattr(run.arms, "proved", lambda path: proof)
    with pytest.raises(ValueError, match="Build datasets/path-closure-v1/receipt.json and"):
        run.freeze(root / run.PHASE, pack, root)


def test_a_change_without_every_arm_is_left_out_and_nothing_passes(
    run, arms, study, few, tmp_path, answers, monkeypatch
):
    root, folder, _ = study
    row, reason = answers["lantern"], "ValueError: Repeated owner"
    less = {key: {k: v for k, v in row[key].items() if k != "meridian"} for key in ("orders",)}
    monkeypatch.setitem(answers, "lantern", row | less | dict(unavailable={"meridian": reason}))
    run.predict(folder, root=root)
    result = run.compare(folder, tmp_path / "result", root=root, effort=few)
    lost = dict(arms={"meridian": reason}, labels={"affected": 2, "unaffected": 1})
    assert result["left_out"] == {"lantern": lost}

    # Ferry and orchard alone, counted by hand. Every arm has the same two changes.
    rows = result["scores"]["pooled"]["arms"]
    want = dict.fromkeys(("meridian", arms.PARENT, "cuts"), (1, 0, 1, 1)) | {
        "combined": (2, 0, 0, 1)
    }
    for arm, expected in want.items():
        counts = rows[arm]["cuts"]["unchanged"]["all"]
        assert tuple(counts[k] for k in ("tp", "fp", "fn", "uncertain")) == expected, arm
    verdict = {name: row["status"] for name, row in result["conditions"]["combined"].items()}
    assert set(verdict.values()) == {"fail", "unavailable"}
    assert verdict["losses"] == "unavailable" and verdict["new panel"] == "fail"
    text = (tmp_path / "result" / "comparison.md").read_text()
    assert f"| lantern | 1 | affected: 2, unaffected: 1 | {reason} |" in text
    assert "no condition can pass" in text


def test_a_panel_without_any_complete_change_is_not_scored(
    run, study, tmp_path, answers, monkeypatch
):
    root, folder, _ = study
    for cid in SOURCES:
        broken = dict(unavailable={"cuts": "ValueError: Detached"})
        monkeypatch.setitem(answers, cid, answers[cid] | broken)
    run.predict(folder, root=root)
    with pytest.raises(ValueError, match="No change has every arm"):
        run.compare(folder, tmp_path / "result", root=root)


def test_two_proofs_that_contradict_each_other_fail_every_new_arm(
    run, arms, study, few, tmp_path, answers, decide, monkeypatch
):
    """The method then uses neither proof, so the comparison sees only the open obligation."""
    from scripts import operation_arms
    from scripts.operation_contract import CONFLICT

    def clash(base, head, inputs, tests=None, checks=None):
        found = claims(base, head, inputs)
        return found | {BURN: dict(record=None, open=[["paths", CONFLICT]])}

    monkeypatch.setattr(operation_arms, "study", clash)
    row = arms.apply(arms.source(capture("lantern")), decide, accept)
    monkeypatch.setitem(answers, "lantern", json.loads(arms.serialize(row)))
    root, folder, _ = study
    run.predict(folder, root=root)
    result = run.compare(folder, tmp_path / "result", root=root, effort=few)
    assert result["coverage"]["both"] == [["lantern", BURN]]
    for arm in run.NEW:
        verdict = result["conditions"][arm]["consistent"]
        assert (verdict["status"], verdict["found"]) == ("fail", [["lantern", BURN]]), arm


@pytest.mark.parametrize("side", ["producer", "checker"])
def test_a_crash_inside_the_method_is_never_a_silent_abstention(
    run, arms, study, few, tmp_path, answers, decide, monkeypatch, side
):
    from scripts import operation_arms

    def crash(base, head, inputs, tests=None, checks=None):
        found = claims(base, head, inputs)
        if side == "producer":
            return found | {BURN: dict(record=None, open=[["reach", "internal KeyError"]])}
        found[BURN]["refused"] = "undecided: the checker stopped with KeyError"
        return found

    monkeypatch.setattr(operation_arms, "study", crash)
    row = arms.apply(arms.source(capture("lantern")), decide, accept)
    monkeypatch.setitem(answers, "lantern", json.loads(arms.serialize(row)))
    root, folder, _ = study
    run.predict(folder, root=root)
    result = run.compare(folder, tmp_path / "result", root=root, effort=few)
    for arm in run.NEW:
        verdict = result["conditions"][arm]["checked proofs"]
        assert verdict["status"] == "fail", arm
        assert [row[0] for row in verdict["found"]] == ["lantern"]
        assert BURN in verdict["found"][0] and "KeyError" in verdict["found"][0][-1]


def test_an_exhausted_clock_ends_the_attempt(run, arms, monkeypatch):
    """The clock depends on the machine, so it must not become part of the first observation."""
    seen, reason = [], "Slow: test_lamp.py::test_burn took more than 600 seconds"
    monkeypatch.setattr(run, "rules", lambda: (None, None))
    monkeypatch.setattr(arms, "serve", seen.append)
    run.serve(False, False)
    for unavailable in ({}, {"cuts": "ValueError: Detached"}):
        monkeypatch.setattr(arms, "apply", lambda *_, u=unavailable, **__: dict(unavailable=u))
        assert seen[0]({}) == dict(unavailable=unavailable)
    monkeypatch.setattr(arms, "apply", lambda *_, **__: dict(unavailable={"cuts": reason}))
    with pytest.raises(ValueError, match="too slow.*test_burn"):
        seen[0]({})


def test_the_sealed_panel_has_one_phase_folder(run, study):
    """In a second folder the first attempt would be a first one again."""
    root, folder, _ = study
    pack = run.authored("pack", root)._replace(name=run.PANEL)
    with pytest.raises(ValueError, match="one phase folder"):
        run.freeze(root / "other", pack, root)
    assert not (root / "other").exists()
    with pytest.raises(ValueError, match="historical orders"):
        run.freeze(root / run.PHASE, pack, root)
    rewrite(folder / "manifest.json", '"pack":"authored"', f'"pack":"{run.PANEL}"')
    with pytest.raises(ValueError, match="one phase folder"):
        run.predict(folder, root=root)
    assert not list(folder.glob("attempt*"))


def test_the_name_of_an_unparsable_source_is_not_a_stray_read(run, study):
    root, folder, crew = study
    crew.extra = {"sketches/crate.py"}
    assert run.predict(folder, root=root)["state"] == "complete"


def test_a_worker_that_opens_a_label_ends_the_attempt(run, study):
    root, folder, crew = study
    crew.extra = {"pack/reviews.json"}
    with pytest.raises(ValueError, match="ferry: read .*reviews.json.*labels or not frozen"):
        run.predict(folder, root=root)
    status = run.phase.status(folder, root)
    assert (status["state"], status["recorded"]) == ("interrupted", 0)


def test_labels_stay_closed_until_the_comparison(run, study, tmp_path, monkeypatch):
    root, folder, _ = study

    def closed(*_):
        raise AssertionError("A label was opened")

    monkeypatch.setattr(run, "reviews", closed)
    run.predict(folder, root=root)
    run.replay(folder, tmp_path / "again", run.FIRST, root=root)
    assert "enters at 2" in run.why(folder, "ferry", QUOTE, root)
    with pytest.raises(AssertionError, match="A label was opened"):
        run.compare(folder, tmp_path / "result", root=root)


def test_a_partial_observation_is_never_scored_or_continued(run, study, few, tmp_path, monkeypatch):
    root, folder, _ = study
    record = run.phase.record

    def stop(attempt, cid, payload, sources):
        if cid == "lantern":
            raise KeyboardInterrupt
        return record(attempt, cid, payload, sources)

    with monkeypatch.context() as patch:
        patch.setattr(run.phase, "record", stop)
        with pytest.raises(KeyboardInterrupt):
            run.predict(folder, root=root)
    for step in (
        lambda: run.compare(folder, tmp_path / "result", root=root),
        lambda: run.replay(folder, tmp_path / "again", run.FIRST, root=root),
        lambda: run.why(folder, "ferry", TOLL, root),
    ):
        with pytest.raises(ValueError, match="Only 1 of 3 cases"):
            step()
    assert not (tmp_path / "result").exists() and not (tmp_path / "again").exists()
    with pytest.raises(ValueError, match="Name the reason"):
        run.predict(folder, root=root)
    assert run.predict(folder, "The power failed", root=root)["attempt"] == 2
    result = run.compare(folder, tmp_path / "result", root=root, effort=few)
    first = result["conditions"]["combined"]["first observation"]
    assert (first["status"], first["found"]) == ("fail", ["The power failed"])
    assert "The power failed" in (tmp_path / "result" / "comparison.md").read_text()


def rewrite(path, old, new):
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new, 1))


def repeat(journal):
    rows = journal.read_bytes().splitlines(keepends=True)
    journal.write_bytes(b"".join([*rows, rows[-1]]))


def shorten(journal):
    rows = journal.read_bytes().splitlines(keepends=True)
    journal.write_bytes(b"".join(rows[:-1]))


def link(path):
    path.rename(path.with_suffix(".moved"))
    path.symlink_to(path.with_suffix(".moved"))


@pytest.mark.parametrize(
    ("tamper", "message"),
    [
        (
            lambda root, _: rewrite(root / "pack/cases/ferry.json", "boats * 3", "boats * 4"),
            "Changed inputs: pack/cases/ferry.json",
        ),
        (
            lambda root, _: rewrite(root / "pack/reviews.json", "unaffected", "affected"),
            "Changed reviews: pack/reviews.json",
        ),
        (
            lambda root, _: rewrite(root / "scripts/vantage_run.py", "json", "json, re"),
            "Changed module: scripts/vantage_run.py",
        ),
        (
            lambda root, _: rewrite(root / "scripts/reach_check_spare.py", "1", "2"),
            "Changed inputs: scripts/reach_check_spare.py",
        ),
        (lambda root, _: link(root / "pack/reviews.json"), "Linked path pack/reviews.json"),
        (lambda _, folder: repeat(folder / "attempt-1.jsonl"), "Unexpected case|Broken chain"),
        (lambda _, folder: shorten(folder / "attempt-1.jsonl"), "Only 2 of 3 cases"),
        (
            lambda _, folder: rewrite(folder / "attempt-1.jsonl", "confirmed", "conditional"),
            "Broken chain",
        ),
        (lambda _, folder: (folder / "note.txt").write_text(""), "Unexpected file note.txt"),
    ],
)
def test_changed_state_is_refused_by_every_later_step(run, study, tmp_path, tamper, message):
    root, folder, _ = study
    run.predict(folder, root=root)
    tamper(root, folder)
    for step in (
        lambda: run.replay(folder, tmp_path / "again", run.FIRST, root=root),
        lambda: run.compare(folder, tmp_path / "result", root=root),
        lambda: run.why(folder, "ferry", TOLL, root),
    ):
        with pytest.raises(ValueError, match=message):
            step()
    assert not (tmp_path / "result").exists() and not (tmp_path / "again").exists()


def test_nothing_is_overwritten(run, study, tmp_path):
    root, folder, _ = study
    with pytest.raises(ValueError, match="phase folder is in use"):
        run.freeze(folder, run.authored("pack", root), root)
    run.predict(folder, root=root)
    with pytest.raises(ValueError, match="observation is complete"):
        run.predict(folder, "Once more", root=root)
    again, output = tmp_path / "again", tmp_path / "result"
    run.replay(folder, again, run.FIRST, root=root)
    with pytest.raises(ValueError, match="exists already"):
        run.replay(folder, again, run.FIRST, root=root)
    output.mkdir()
    (output / "comparison.md").symlink_to(tmp_path / "elsewhere")
    with pytest.raises(ValueError, match="comparison.md exists already"):
        run.compare(folder, output, root=root)
    for inside in (folder, folder / "again"):
        with pytest.raises(ValueError, match="phase folder is sealed"):
            run.replay(folder, inside, run.FIRST, root=root)
    (tmp_path / "link").symlink_to(again)
    with pytest.raises(ValueError, match="Linked output folder"):
        run.replay(folder, tmp_path / "link", "73-forward-cold", root=root)


def test_a_different_replay_is_kept_and_blocks_the_release(
    run, study, few, tmp_path, answers, monkeypatch
):
    root, folder, _ = study
    run.predict(folder, root=root)
    row = answers["lantern"]
    orders = row["orders"] | {"cuts": [BURN, ACTION]}
    monkeypatch.setitem(answers, "lantern", row | dict(orders=orders))
    found = run.replay(folder, tmp_path / "again", "73-reverse-cold", root=root)
    assert not found["same"]
    assert found["problem"] == f"/lantern/orders/cuts/1: '{ACTION}' became '{BURN}'"
    result = run.compare(folder, tmp_path / "result", tmp_path / "again", root, few)
    verdict = result["conditions"]["cuts"]["determinism"]
    assert verdict["status"] == "fail"
    assert sorted(verdict["found"].values()) == ["differs", *["missing"] * 7]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda r: r["ferry"]["labels"]["second"].pop(DEPTH), "ferry: the second draft has other"),
        (
            lambda r: r["ferry"]["labels"]["first"].update(extra="affected"),
            "ferry: the first draft",
        ),
        (lambda r: r["orchard"]["labels"]["adjudicated"].update({PICK: "maybe"}), "unknown labels"),
        (lambda r: r["orchard"].update(stratum=""), "orchard: blank stratum"),
        (lambda r: r.pop("lantern"), "The reviews cover other cases"),
    ],
)
def test_reviews_that_cannot_be_scored_stop_the_freeze(
    run, study, tmp_path, monkeypatch, change, message
):
    root, folder, _ = study
    run.predict(folder, root=root)
    other = json.loads(json.dumps(REVIEWS))
    change(other)
    monkeypatch.setattr(run, "reviews", lambda *_: other)
    with pytest.raises(ValueError, match=message):
        run.freeze(root / "later", run.authored("pack", root), root)
    assert not (root / "later").exists()
    with pytest.raises(ValueError, match=message):
        run.compare(folder, tmp_path / "result", root=root)


def test_the_reader_explains_every_kind_of_change(run, study):
    root, folder, _ = study
    run.predict(folder, root=root)

    def lines(cid, sid):
        return [line.strip() for line in run.why(folder, cid, sid, root).splitlines()]

    text = lines("ferry", QUOTE)
    assert "base  tests/test_tolls.py:13–14  def test_quote():" in text
    assert "combined               rank 2 of 2, confirmed reach, enters at 2" in text
    assert "combined-ranking       rank 1 of 2, confirmed reach, enters at 1" in text
    assert "The operation proof reaches the change (confirmed)" in text
    place = "[operation in harbor/tolls.py::toll]"
    old, new = (text.index(f"harbor/tolls.py:2  return boats * {n}  {place}") for n in (2, 3))
    assert text.index("base", 5) < old < text.index("head", 5) < new
    assert any(line.startswith("dependency: pytest. ") for line in text)
    text = lines("lantern", REFILL)
    assert "cuts                   not selected, leaves from 3" in text
    assert "ranking                rank 3 of 3, resolved, stays at 3" in text
    assert "The operation proof avoids the change (dependency)" in text
    assert 'lantern/lamp.py:2  brand = "brass"  [changed, only binds a name]' in text
    text = lines("lantern", ACTION)
    assert "ranking                rank 2 of 3, conditional reach, moves from 1 to 2" in text
    moved = "ranking: displaced at K=1, unchanged, rank 1 to 2, changing places with "
    assert moved + "1 confirmed reach" in text
    text = lines("ferry", TOLL)
    assert any(line.startswith("Shipped evidence: ") for line in text)
    assert "combined               rank 1 of 2, resolved, stays at 1" in text
    assert "open callbacks: An outside call receives the function" in text
    assert f"Operation method: rejected. {REFUSAL}" in lines("orchard", STORM)
    assert "Edited by the change." in lines("orchard", PICK)
    for cid, sid in (("mill", TOLL), ("ferry", BURN)):
        with pytest.raises(ValueError, match="Unknown case mill|ferry has no test"):
            run.why(folder, cid, sid, root)


# The commands in their own processes and a disposable copy


@pytest.fixture(scope="module")
def copy(run, arms, tmp_path_factory):
    """Every repository file that the commands read, with the real method and both checkers."""
    with arms.Workers(1, "scripts.vantage_arms", "--serve") as pool:
        pool.ask(run.example())
        names = pool.used | run.phase.closure(ROOT, ["scripts.vantage_run"])[0].keys()
    root = tmp_path_factory.mktemp("copy")
    for name in {*names, *run.DOCUMENTS}:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, root / name)
    for cid in SOURCES:
        path = root / f"pack/cases/{cid}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(capture(cid)))
    (root / "pack/reviews.json").write_text(json.dumps(REVIEWS))
    return root


def test_the_commands_survive_a_killed_process(copy):
    env = os.environ | dict(PYTHONHASHSEED="11", PYTHONPATH=str(copy / "src"))
    where = dict(cwd=copy, env=env, text=True)

    def line(*given):
        return [sys.executable, "-m", "scripts.vantage_run", *map(str, given)]

    def call(*given, code=0):
        done = subprocess.run(line(*given), capture_output=True, check=False, **where)
        assert done.returncode == code, done.stderr
        return done.stderr if code else done.stdout

    out = json.loads(call("freeze", "phase", "--pack", "pack"))
    assert (out["state"], out["cases"]) == ("frozen", 3)
    predict = ("predict", "phase", "--workers", 1)
    with subprocess.Popen(line(*predict), stdout=subprocess.PIPE, **where) as first:
        assert first.stdout.readline() == "ferry: recorded\n"
        first.kill()
    kept = (copy / "phase/attempt-1.jsonl").read_bytes()
    assert 1 <= kept.count(b"\n") < 3
    assert "Name the reason" in call(*predict, code=1)
    out = call(*predict, "--reason", "The process was killed")
    status = json.loads(out[out.index("{") :])
    assert (status["state"], status["attempt"]) == ("complete", 2)
    assert (copy / "phase/attempt-1.jsonl").read_bytes() == kept
    out = json.loads(call("replay", "phase", "again", "--mode", "73-reverse-cold"))
    assert out["same"] and out["first"] == out["again"]
    # The real method agrees with the authored claims about one addition and one cut.
    for entry in map(json.loads, (copy / "phase/attempt-2.jsonl").read_bytes().splitlines()):
        cid, row = entry["case"], entry["payload"]
        assert not row["unavailable"] and row["audit"] == "passed"
        for arm in ("additions", "cuts", "combined"):
            assert row["orders"][arm] == ORDERS[arm].get(cid, PARENT[cid]), (cid, arm)
    path = copy / "scripts/review_metrics.py"
    text = path.read_bytes()
    path.write_bytes(text + b"\n")
    # A module that the workers read is pinned as code and as an input.
    refused = call("why", "phase", "ferry", TOLL, code=1)
    assert refused.startswith("Refused: Changed ") and ": scripts/review_metrics.py" in refused
    path.write_bytes(text)
    assert "enters at 2" in call("why", "phase", "ferry", QUOTE)

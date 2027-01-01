"""Source-only transfer checks. Never use unseen cases for development tests."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "datasets"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


def control(order, direct, protected=(), limited=()):
    """Supply the saved pre-product test order, without draft judgments."""
    parent = dict(
        orders=dict(shipped=order, combined=order),
        direct=direct,
        proofs={},
        reach={},
        vetos={},
        kinds={k: "conservative" for k in limited},
    )
    parent["reach"] = dict.fromkeys(protected, "confirmed")
    relay = dict(
        prior=parent,
        orders=dict(shipped=order, compass=order, combined=order),
        delivery={},
        withdrawn=[],
    )
    obstacles = {t: ["paths", "resource ceiling", "call depth limit"] for t in limited}
    return dict(relay=relay, parent=dict(decisions=parent)), obstacles


def test_join_positive_control():
    from scripts.evaluate_product_transfer import extension

    pair = json.loads((DATA / "horizon-v1/screen/horizon_005.json").read_bytes())["inputs"]
    orders = json.loads((DATA / "missed-tests-v1/orders.json").read_bytes())["horizon_005"]
    result = extension(pair, *control(orders["compass"], orders["compass"][:1]))
    assert result["join_claims"] == 4
    counts = [len(result["orders"][arm]) for arm in ("relay", "literal", "conditional", "review")]
    assert counts == [8, 10, 12, 12]
    assert result["orders"]["conditional"] == result["orders"]["review"]


@pytest.mark.parametrize("cid,total", [("meridian_352", 4), ("life_epoch", 1)])
def test_existing_depth_controls_and_source_drift(cid, total):
    from scripts.evaluate_product_transfer import extension

    entry = json.loads((DATA / "depth-review-v1/orders.json").read_bytes())[cid]
    pair = json.loads((DATA / entry["study"] / "screen" / (cid + ".json")).read_bytes())["inputs"]
    frame = entry["frame"]
    args = control(frame["order"], frame["direct"], frame["protected"], frame["stops"])
    result = extension(pair, *args)
    assert result["approved_withdrawals"] == total and result["audited_pair"]
    assert result["orders"]["review"] == [s for s in frame["order"] if s not in frame["stops"]]
    pair["head"]["files"]["other.py"] = "pass\n"
    newer = extension(pair, *args)
    assert not newer["audited_pair"] and not newer["approved_withdrawals"]
    assert newer["orders"]["review"] == frame["order"]


@pytest.mark.parametrize("error", ["parent", "order", "withdrawal"])
def test_previous_decisions_cannot_be_rewritten(error):
    from scripts.evaluate_product_transfer import extension

    answer, obstacles = control(["a::t"], [])
    if error == "parent":
        answer["parent"]["decisions"] = {}
    elif error == "order":
        answer["relay"]["orders"]["combined"] = []
    else:
        answer["relay"]["withdrawn"] = ["a::t"]
    with pytest.raises(ValueError):
        extension({}, answer, obstacles)


def study():
    from scripts.transfer_metrics import ARMS

    truth = {"direct": "affected", "a": "affected", "b": "unaffected", "u": "uncertain"}
    note = dict(population="general", labels={k: dict(label=v) for k, v in truth.items()})
    order = ["direct", "u", "b", "a"]
    row = dict(direct=["direct"], protected=[], orders={arm: order.copy() for arm in ARMS})
    return {"ok": row, "lost": dict(error="worker timeout")}, {"ok": note, "lost": note}


def test_failures_occupy_inventory_without_fabricating_misses():
    from scripts.transfer_metrics import summarize

    rows, notes = study()
    result = summarize(rows, notes)
    group = result["pooled"]
    assert group["admitted"] == 2 and group["completed"] == 1
    assert group["definitions"] == 8 and group["scored_definitions"] == 4
    assert group["failures"] == {"lost": "worker timeout"}
    prefix = group["scores"]["unchanged"]["1"]["review"]
    assert prefix["counts"]["uncertain"] == 1 and prefix["micro"]["precision"] is None
    assert prefix["counts"]["tp"] == 0 and prefix["counts"]["fn"] == 1
    assert group["scores"]["whole"]["1"]["relay"]["counts"]["tp"] == 1
    assert group["scores"]["edited"]["all"]["review"]["counts"]["tp"] == 1
    assert group["leave_one_out"]["ok"]["review"]["rates"]["recall"] is None
    assert result["enriched"]["scores"]["whole"]["1"]["relay"]["macro"]["f1"]["defined"] == 0


def test_real_change_counts_are_paired_per_project():
    from scripts.transfer_metrics import summarize

    rows, notes = study()
    rows["ok"]["orders"]["review"].remove("b")
    rows["lost"] = deepcopy(rows["ok"])
    rows["lost"]["orders"]["review"].insert(2, "b")
    rows["lost"]["orders"]["relay"].remove("a")
    result = summarize(rows, notes)["pooled"]
    assert result["recall_wins"] == ["lost"] and result["precision_wins"] == ["ok"]


@pytest.mark.parametrize(
    "edit", ["uncertain", "affected", "certified", "reordered", "duplicate", "alien"]
)
def test_protected_identity_at_every_budget(edit):
    from scripts.transfer_metrics import summarize

    rows, notes = study()
    row = rows["ok"]
    queue = row["orders"]["review"]
    if edit == "certified":
        row["protected"].append("b")
        queue.remove("b")
    elif edit == "reordered":
        queue[1], queue[2] = queue[2], queue[1]
    elif edit in ("duplicate", "alien"):
        queue.append("a" if edit == "duplicate" else "unknown")
    else:
        queue.remove("a" if edit == "affected" else "u")
    with pytest.raises(ValueError):
        summarize(rows, notes)


def test_resume_marks_interrupted_once_and_hides_labels(tmp_path, monkeypatch):
    from scripts import evaluate_product_transfer as app

    for name, path in (
        ("DATA", tmp_path),
        ("FREEZE", tmp_path / "freeze.json"),
        ("RECEIPT", tmp_path / "receipt.json"),
        ("FIRST", tmp_path / "first"),
    ):
        monkeypatch.setattr(app, name, path)
    case = dict(
        id="x",
        labels={"a": "affected"},
        license="MIT",
        review_data={},
        revisions={},
        inputs={s: dict(files={"a.py": "pass"}) for s in app.SIDES},
    )
    app.exclusive(app.FREEZE, {})
    app.exclusive(tmp_path / "x.json", case)
    seen = []

    def stop(engine, action, files):
        assert files.keys() == {"base", "head", "capture"}
        assert files["capture"].keys() == {"license", "review_data", "revisions"}
        seen.append(action)
        raise InterruptedError

    monkeypatch.setattr(app, "worker", stop)
    with pytest.raises(InterruptedError):
        app.observe(None, ["x"])
    app.observe(None, ["x"], resume=True)
    assert seen == ["first"]
    assert app.read(app.FIRST / "x.json") == {"error": "interrupted after reservation"}
    with pytest.raises(FileExistsError):
        app.exclusive(app.FIRST / "x.json", {})
    app.exclusive(app.RECEIPT, {})
    with pytest.raises(ValueError, match="sealed"):
        app.observe(None, ["x"], resume=True)


def test_reject_foreign_freeze_before_any_import(tmp_path):
    from scripts.transfer_worker import verified_root

    dest = tmp_path / "datasets/relay-fresh-v1"
    dest.mkdir(parents=True)
    (dest / "freeze.json").write_text("{}")
    with pytest.raises(ValueError, match="Different Relay"):
        verified_root(tmp_path)

"""Synthetic sessions only. No automated trial is participant evidence."""

import json
import re
from collections import Counter
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def app():
    from scripts import developer_benefit

    return developer_benefit


@pytest.fixture(scope="module")
def assets():
    from scripts.developer_benefit import materials

    return materials()


def synthetic(app, assets, slot, faster="assisted", wrong="source"):
    study, _, cards = assets
    rows = []
    for name, arm in app.schedule(slot):
        pick = app.developer_tasks.CASES[name]["key"]
        if arm == wrong:
            pick = next(k for k in cards[name]["choices"] if k != pick)
        rows.append(
            dict(
                id=name,
                condition=arm,
                ms=1500 if arm == faster else 2600,
                status="answered",
                pick=pick,
                confidence="high",
                skip_suite=False,
                interrupted=False,
            )
        )
    return dict(slot=slot, consent=True, study=study, trials=rows)


def test_design_balances_tasks_positions_modes_and_order(app):
    positions = Counter()
    transitions = Counter()
    for slot in app.SLOTS:
        plan = app.schedule(slot)
        assert len({k for k, _ in plan}) == 4
        assert Counter(arm for _, arm in plan) == {"source": 2, "assisted": 2}
        positions.update((i, k, arm) for i, (k, arm) in enumerate(plan))
        transitions.update(pairwise(k for k, _ in plan))
    assert len(positions) == 32 and set(positions.values()) == {1}
    assert len(transitions) == 12 and set(transitions.values()) == {2}


def test_materials_are_reproducible_private_and_source_only(app, assets, tmp_path):
    destination = tmp_path / "sessions"
    study, manifest, cards = assets
    assert app.prepare(destination) == study
    assert app.encode(json.loads((destination / "manifest.json").read_bytes())) == app.encode(
        manifest
    )
    with pytest.raises(ValueError):
        app.prepare(destination)
    for name in ("preview", "preview-inverse"):
        text = (destination / f"{name}.html").read_text()
        payload = json.loads(re.search(r'id="data">(.+?)</script>', text, re.S)[1])
        assert payload["slot"] == "preview"
        assert payload["tasks"][0]["condition"] == ("source" if name == "preview" else "assisted")
    for slot in app.SLOTS:
        text = (destination / f"{slot}.html").read_text()
        payload = json.loads(re.search(r'id="data">(.+?)</script>', text, re.S)[1])
        assert payload["study"] == study and payload["slot"] == slot
        for t, (key, arm) in zip(payload["tasks"], app.schedule(slot), strict=True):
            assert t["id"] == key and t["condition"] == arm
            assert {"key", "why"}.isdisjoint(t)
            assert ("advice" in t) == (arm == "assisted")
            assert t["files"] == cards[key]["files"]
            assert app.developer_tasks.CASES[key]["why"] not in text
    assert cards["labels"]["advice"] == []
    assert cards["passes"]["advice"] == [
        dict(
            symbol="test_passes.py::test_display",
            path=["test_passes.py::test_display", "passes.py::remaining", "passes.py::allowance"],
            kinds=["call", "call"],
            revision="both",
        )
    ]
    assert len(cards["rooms"]["advice"]) == 4
    assert app.developer_tasks.CASES["rooms"]["key"] == "none"
    assert app.developer_tasks.CASES["parcel"]["key"] == "test_receipt"
    assert app.developer_tasks.CASES["labels"]["key"] == "test_team"


def test_new_evidence_blocks_issue_but_preserves_returned_sessions(
    app, assets, tmp_path, monkeypatch
):
    old = app.developer_tasks.public_task
    monkeypatch.setattr(
        app.developer_tasks, "public_task", lambda k, mode: dict(old(k, mode), advice=[])
    )
    with pytest.raises(ValueError, match="materials changed"):
        app.prepare(tmp_path / "changed")
    (tmp_path / "one.json").write_text(app.encode(synthetic(app, assets, "P01")))
    assert app.evaluate(tmp_path, True)["participants"] == 1


def test_embedded_task_is_data(app, assets):
    study, _, cards = assets
    page = app.render("P01", study, cards | {"parcel": dict(cards["parcel"], title="</script><b>")})
    assert "</script><b>" not in page


@pytest.mark.parametrize(
    "field,bad",
    [
        ("ms", True),
        ("ms", -2),
        ("ms", 0),
        ("ms", 180000),
        ("ms", 12.7),
        ("interrupted", 0),
        ("status", "timeout"),
        ("status", "pass"),
        ("status", "unrecognized"),
        ("pick", "test_unrelated"),
        ("skip_suite", 0),
        ("confidence", "unknown"),
        ("email", "discard"),
        ("condition", "assisted"),
        ("id", "rooms"),
    ],
)
def test_refuse_invalid_fields(app, assets, field, bad):
    session = synthetic(app, assets, "P01")
    session["trials"][0][field] = bad
    with pytest.raises(ValueError):
        app.validate_session(session, assets[0], assets[2])


@pytest.mark.parametrize("change", ["preview", "reorder", "short", "consent", "digest", "extra"])
def test_refuse_bad_session(app, assets, change):
    session = synthetic(app, assets, "P01")
    if change == "preview":
        session["slot"] = "preview"
    if change == "reorder":
        session["trials"].reverse()
    if change == "short":
        session["trials"].pop()
    if change == "consent":
        session["consent"] = 1
    if change == "digest":
        session["study"] = "superseded"
    if change == "extra":
        session["person"] = "discard"
    with pytest.raises(ValueError):
        app.validate_session(session, assets[0], assets[2])


def test_timeouts_interruptions_passes_and_unsafe_are_retained(app, assets):
    session = synthetic(app, assets, "P01", wrong=None)
    x, y, z, _ = session["trials"]
    x.update(interrupted=True, skip_suite=True)
    y.update(status="timeout", ms=180000, pick=None, confidence=None, skip_suite=None)
    z.update(status="pass", pick=None, confidence=None, skip_suite=None)
    app.validate_session(session, assets[0], assets[2])
    summary = app.summarize([session])
    assert summary["uninterrupted"] is None
    assert summary["totals"]["source"]["safe_correct"] == 1
    assert summary["totals"]["source"]["skip_suite"] == 1
    assert summary["totals"]["assisted"]["penalized_ms"] == 360000
    assert summary["totals"]["assisted"]["timeouts"] == 1
    assert summary["totals"]["assisted"]["passes"] == 1
    assert summary["paired"]["penalized_ms_saved"]["median"] == -88700
    assert summary["tasks"]["parcel"]["source"]["interrupted"] == 1


def test_no_estimate_from_missing_or_unconfirmed_sessions(app, assets, tmp_path):
    raw = app.evaluate(tmp_path)
    assert raw["status"] == "no observations" and raw["participants"] == 0
    assert raw["results"] is raw["decision"] is None
    text = app.encode(synthetic(app, assets, "P01"))
    (tmp_path / "first.json").write_text(text)
    with pytest.raises(ValueError, match="Confirm"):
        app.evaluate(tmp_path)
    partial = app.evaluate(tmp_path, True)
    assert partial["decision"] is None and len(partial["missing"]) == 7
    (tmp_path / "second.json").write_text(text)
    with pytest.raises(ValueError, match="Duplicate"):
        app.evaluate(tmp_path, True)


@pytest.mark.parametrize(
    "wrong,unsafe,signal",
    [
        ("source", False, True),
        ("assisted", False, False),
        (None, False, False),
        ("source", True, False),
    ],
)
def test_joint_signal_needs_speed_quality_and_no_added_risk(
    app, assets, tmp_path, wrong, unsafe, signal
):
    for slot in app.SLOTS:
        session = synthetic(app, assets, slot, wrong=wrong)
        if unsafe and slot == "P01":
            session["trials"][1]["skip_suite"] = True
        (tmp_path / f"{slot}.json").write_text(app.encode(session))
    result = app.evaluate(tmp_path, True)
    assert result["decision"]["joint_signal"] is signal
    assert result["decision"]["no_added_false_assurance"] is (not unsafe and wrong != "assisted")
    assert result["results"]["paired"]["elapsed_ms_saved"]["median"] == 1100
    assert result["results"]["first_condition"]["assisted"]["participants"] == 4
    if wrong == "assisted":
        assert result["results"]["paired"]["penalized_ms_saved"]["median"] < 0


def test_duplicate_keys_symlinks_and_large_responses_refused(app, tmp_path):
    target = tmp_path / "record.json"
    target.write_text('{"consent":false,"consent":true}')
    with pytest.raises(ValueError, match="Duplicate"):
        app.evaluate(tmp_path, True)
    target.write_text(" " * 8193)
    with pytest.raises(ValueError, match="small"):
        app.evaluate(tmp_path, True)
    input_dir = tmp_path / "incoming"
    input_dir.mkdir()
    (input_dir / "slot.json").symlink_to(target)
    with pytest.raises(ValueError, match="small"):
        app.evaluate(input_dir, True)


def test_equal_inspection_baseline_and_no_recommendations():
    from scripts.developer_budget import one

    labels = {"a": "affected", "b": "affected", "c": "uncertain", "d": "unaffected"}
    score = one(labels, ["c", "a", "b"], 2)
    assert score["expected_hits"] == 1 and score["expected_projects_with_hit"] == Fraction(5, 6)
    assert score["hits"] == score["uncertain"] == score["projects_with_miss"] == 1
    empty = one(labels, [], 3)
    assert empty["expected_hits"] == empty["expected_projects_with_hit"] == 0
    assert empty["projects_with_miss"] == empty["empty"] == 1
    for bad in (["a", "a"], ["unknown"]):
        with pytest.raises(ValueError):
            one(labels, bad, 1)


def test_file_order_uses_head_lines_and_fills_unused_places_once():
    from scripts.developer_budget import fixed_budget

    a, b, c = "a.py::z", "a.py::a", "b.py::x"
    labels = {a: "affected", b: "uncertain", c: "unaffected"}
    spans = {a: [4, 6], b: [8, 10], c: [1, 2]}
    loss = fixed_budget(labels, [c], spans, 1)
    assert loss["fewer_hits"] == loss["source_hits"] == 1
    assert loss["guided_hits"] == 0
    filled = fixed_budget(labels, [a], spans, 2)
    assert filled["inspected_per_order"] == 2
    assert filled["source_uncertain"] == filled["guided_uncertain"] == 1
    empty = fixed_budget(labels, [], spans, 5)
    assert empty["same_hits"] == 1 and empty["inspected_per_order"] == 3

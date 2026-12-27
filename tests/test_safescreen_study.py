"""A source screen must be reproducible without invoking a recommendation engine."""

from collections import Counter
from importlib import import_module
from pathlib import Path
from shutil import copytree

import pytest

pytestmark = pytest.mark.filterwarnings("ignore::SyntaxWarning")


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.safescreen_study")


def test_complete_locked_frame_and_control_pairs(screen):
    cases, notes, stats, review = screen.checked()
    assert stats["projects"] == 36
    assert stats["pairs"] == sum(stats["excluded"].values()) + stats["leads"]
    assert stats["selected"] == [cid for cid, _, _ in cases]
    assert stats["eligible"] == 6
    assert stats["independent_review"] == "pending"
    assert not stats["unclassified"]
    labels = Counter()
    for cid, request, records in cases:
        assert cid.startswith("safe_") and request.label == cid
        assert set(review[cid]) == {"base", "head"}
        assert set(records) == notes[cid]["labels"].keys()
        for field, expected in (("reaches", "affected"), ("bypasses", "unaffected")):
            sid = notes[cid]["operation"][field]
            assert records[sid] == expected
            assert not notes[cid]["labels"][sid]["direct_edit"]
        labels.update(records.values())
    assert labels == stats["labels"]


def test_historical_loader_preserves_inputs_and_excludes_judgments_from_capture(screen):
    inputs = import_module("scripts.semantic_inputs")
    bundle = screen.checked()
    for (cid, stage, pair, records, meta), note, kwargs in inputs.screened(screen, bundle):
        raw = screen.read(screen.DATA, cid + ".json")
        assert stage == "fresh" and not meta
        assert records == note["labels"] == bundle[1][cid]["labels"]
        assert pair.model_dump(mode="json", exclude={"label"}) == raw["inputs"]
        assert kwargs == {"capture": {k: raw[k] for k in ("revisions", "review_data", "license")}}
        assert kwargs["capture"]["review_data"] == bundle[3][cid]


def test_rejects_frame_drift_or_shared_history(screen, monkeypatch):
    ledger = screen.read(screen.DATA, "search.json")
    first = ledger["repositories"][0]
    first["overlap"] = not first["overlap"]
    with pytest.raises(ValueError, match="overlap"):
        screen.check_search(ledger)
    first["overlap"] = not first["overlap"]
    monkeypatch.setattr(screen, "previous", lambda: {first["tip"]: "old/study"})
    with pytest.raises(ValueError, match="overlap"):
        screen.check_search(ledger)
    ledger["repositories"].pop()
    with pytest.raises(ValueError, match="frame"):
        screen.check_search(ledger)


def test_rejects_invented_decision_or_bypass(screen):
    ledger = screen.read(screen.DATA, "search.json")
    selected, _ = screen.check_search(ledger)
    cid = ledger["selected"][0]
    pin, row = selected[cid]
    pack = screen.review_pack(cid)
    assert pack["independent_review"] == "pending"
    assert pack["status"] == "draft"
    note = pack["annotations"]
    op = note["operation"]
    op["bypasses"] = op["reaches"]
    with pytest.raises(ValueError, match="unaffected"):
        screen.check_case(cid, pin, row, pack["case"], note)
    row["review"]["decision"] = "skipped"
    with pytest.raises(ValueError, match="decision"):
        screen.check_search(ledger)


def test_rejects_foreign_ids_and_unsealed_inputs(screen, monkeypatch, tmp_path):
    with pytest.raises(ValueError, match="Unknown"):
        screen.review_pack("../annotations")
    copied = copytree(screen.DATA, tmp_path / "screen")
    monkeypatch.setattr(screen, "DATA", copied)
    (copied / "other.json").write_text("{}")
    with pytest.raises(ValueError, match="inventory"):
        screen.checked()
    (copied / "annotations.json").write_text("{}")
    with pytest.raises(ValueError, match="drift"):
        screen.checked()

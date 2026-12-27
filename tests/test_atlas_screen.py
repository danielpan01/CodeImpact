"""Validate source-only framing and labels, without evaluating recommendations."""

from collections import Counter
from importlib import import_module
from pathlib import Path
from shutil import copytree

import pytest

pytestmark = pytest.mark.filterwarnings("ignore::SyntaxWarning")


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.atlas_screen")


def test_two_separate_ordered_populations(screen):
    pins = screen.projects()
    assert [p["focus"] for p in pins] == ["general"] * 100 + [
        "fixtures",
        "receivers",
        "events",
        "arguments",
    ] * 40
    assert not {p["tip"] for p in pins} & set(screen.previous())
    assert len({p["repository"].casefold() for p in pins}) == 260


def test_enriched_category_requires_actual_path_and_respects_cap(screen):
    counts = Counter()
    assert screen.primary(["plugin", "framework"], "enriched", counts) == "plugin"
    counts["plugin"] = 6
    assert screen.primary(["plugin", "framework"], "enriched", counts) == "framework"
    for tags in (["plugin"], ["ordinary"], ["unsupported"], ["receiver"], ["fixture", "fixture"]):
        with pytest.raises(ValueError):
            screen.primary(tags, "enriched", counts)
    assert screen.primary(["ordinary"], "general", counts) == "ordinary"
    assert screen.primary(["plugin"], "general", counts) == "plugin"


def test_coverage_ranges_and_separation_from_capture(screen):
    inputs = import_module("scripts.semantic_inputs")
    bundle = screen.checked()
    _, notes, result, reviews = bundle
    assert result["projects"] == 260
    assert result["pairs"] == result["leads"] + sum(result["excluded"].values())
    assert result["independent_review"] == "pending" and not result["unclassified"]
    counts = Counter()
    labels = Counter()
    for (cid, _, pair, rows, meta), note, kwargs in inputs.screened(screen, bundle):
        counts[note["population"]] += 1
        assert note == notes[cid] and rows == note["labels"] and not meta
        raw = screen.read(screen.DATA, cid + ".json")
        assert pair.model_dump(mode="json", exclude={"label"}) == raw["inputs"]
        assert kwargs["capture"] == {k: raw[k] for k in ("license", "review_data", "revisions")}
        assert kwargs["capture"]["review_data"] == reviews[cid]
        for field, label in (("reaches", "affected"), ("bypasses", "unaffected")):
            row = rows[note["operation"][field]]
            assert not row["direct_edit"] and row["label"] == label and all(row["spans"].values())
        labels.update(row["label"] for row in rows.values())
    assert labels == result["labels"]
    assert counts == {"atlas-" + k: screen.CAP - n for k, n in result["unused"].items()}


def test_rejects_overlap_and_early_stopping(screen, monkeypatch):
    ledger = screen.read(screen.DATA, "search.json")
    first = next(r for r in ledger["repositories"] if r.get("overlap") is False)
    with monkeypatch.context() as m:
        m.setattr(screen, "previous", lambda: {first["tip"]: "earlier/example"})
        with pytest.raises(ValueError, match="overlap"):
            screen.check_search(ledger)
    ledger["repositories"].pop()
    with pytest.raises(ValueError, match="frame"):
        screen.check_search(ledger)


def test_rejects_changing_cohort_or_false_control(screen):
    ledger = screen.read(screen.DATA, "search.json")
    selected, _ = screen.check_search(ledger)
    cid = ledger["selected"][0]
    pin, row = selected[cid]
    pack = screen.review_pack(cid)
    note = pack["annotations"]
    with pytest.raises(ValueError, match="population"):
        screen.check_case(cid, pin, row, pack["case"], dict(note, population="enriched"))
    note["operation"]["bypasses"] = note["operation"]["reaches"]
    with pytest.raises(ValueError, match="unaffected"):
        screen.check_case(cid, pin, row, pack["case"], note)
    row["review"]["decision"] = "skipped"
    with pytest.raises(ValueError, match="decision"):
        screen.check_search(ledger)


def test_rejects_foreign_names_and_tampering(screen, tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="Unknown"):
        screen.review_pack("../annotations")
    copy = copytree(screen.DATA, tmp_path / "screen")
    monkeypatch.setattr(screen, "DATA", copy)
    (copy / "extra.json").write_text("{}")
    with pytest.raises(ValueError, match="inventory"):
        screen.checked()
    (copy / "annotations.json").write_text("{}")
    with pytest.raises(ValueError, match="drift"):
        screen.checked()


def test_rejects_inconsistent_review_semantics(screen):
    for tags, group in (
        (["ordinary", "framework"], "general"),
        (["plugin"], "other"),
        (["companion"], "general"),
        (["unknown"], "enriched"),
    ):
        with pytest.raises(ValueError):
            screen.primary(tags, group, Counter())


def test_exact_source_observation(screen):
    result = screen.verify()
    assert result["decisions"] == {"eligible": 23, "excluded": 237, "skipped": 60}
    assert result["unused"] == {"general": 1, "enriched": 0}
    assert result["labels"] == {"affected": 87, "unaffected": 106, "uncertain": 5}
    assert result["direct_edits"] == 13
    assert result["primary"]["enriched"] == {
        "plugin": 3,
        "registration": 3,
        "framework": 3,
        "proxy": 1,
        "argument": 2,
    }

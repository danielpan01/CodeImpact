"""The prospective sample must be auditable without inference or target execution."""

from collections import Counter
from importlib import import_module
from pathlib import Path
from shutil import copytree

import pytest

# The corpus contains historical Python with literal escapes and identity comparisons.
pytestmark = pytest.mark.filterwarnings("ignore::SyntaxWarning")


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.semantic_screen")


def test_complete_frame_separate_populations_and_bilateral_controls(screen):
    cases, notes, report, review = screen.checked()
    assert (
        report["freeze_sha256"]
        == "8748786a618a4b9b17ed790885f32d54b1f02ebf7452aa7bddf88be3cb8370ed"
    )
    assert report["projects"] == 144
    assert report["all_revisions"] == 8333
    assert report["first_parent_revisions"] == 5647
    assert report["pairs"] == 5065
    assert report["decisions"] == {"eligible": 18, "excluded": 80, "skipped": 105}
    assert report["leads"] + sum(report["excluded"].values()) == 5065
    assert report["populations"] == {"general": 8, "enriched": 10}
    assert report["unused"] == {"general": 0, "enriched": 0}
    assert report["direct_edits"] == 3
    assert report["independent_review"] == "pending"
    assert report["unclassified"] == []
    assert [cid for cid, _, _ in cases] == report["selected"]
    totals = {"general": Counter(), "enriched": Counter()}
    for cid, request, labels in cases:
        note = notes[cid]
        op = note["operation"]
        assert request.label == cid
        assert note["kind"] == note["mechanisms"][0]
        assert set(labels) == set(note["labels"])
        for field, label in [("reaches", "affected"), ("bypasses", "unaffected")]:
            assert labels[op[field]] == label
            assert not note["labels"][op[field]]["direct_edit"]
        totals[note["population"]].update(labels.values())
    assert totals["general"] == {"affected": 33, "unaffected": 173, "uncertain": 6}
    assert totals["enriched"] == {"affected": 119, "unaffected": 127}
    for side in ["base", "head"]:
        assert review["sem_schema"][side]["tests/endpoint.md"].startswith("# Introduction")
        assert "root /usr/bin/script.sh" in review["sem_cron"][side]["examples/system_valid.txt"]


def test_primary_priority_and_quota_are_independent_of_catalog_topic(screen):
    covered = Counter(stored=2, returned=1)
    assert screen.primary(["returned", "stored"], "general", covered) == "stored"
    assert screen.primary(["returned", "stored"], "enriched", covered) == "returned"
    with pytest.raises(ValueError, match="No remaining"):
        screen.primary(["stored"], "enriched", covered)
    with pytest.raises(ValueError, match="mechanism"):
        screen.primary(["ordinary"], "enriched", covered)


def test_ledger_rejects_skips_overlaps_and_reordering(screen):
    ledger = screen.budget.read(screen.DATA, "search.json")
    records = ledger["repositories"]
    records[0], records[1] = records[1], records[0]
    with pytest.raises(ValueError, match="order"):
        screen.check_search(ledger)
    records[0], records[1] = records[1], records[0]
    records[1]["side_history"].append(records[0]["tip"])
    records[1]["side_history"].sort()
    with pytest.raises(ValueError, match="Repeated project or history"):
        screen.check_search(ledger)
    records[1]["side_history"].remove(records[0]["tip"])
    lead = next(row for row in records[0]["pairs"] if "review" in row)
    lead["review"] = {"decision": "skipped", "reason": "early stop"}
    with pytest.raises(ValueError, match="Premature cutoff"):
        screen.check_search(ledger)


@pytest.mark.parametrize(
    "fault",
    [
        "source",
        "fixture",
        "license",
        "span",
        "label",
        "control",
        "population",
        "direct",
        "operation",
    ],
)
def test_rejects_corrupt_receipts_and_detached_annotations(screen, fault):
    cid = "sem_schema"
    case = screen.budget.read(screen.DATA, cid + ".json")
    note = screen.budget.read(screen.DATA, "annotations.json")["cases"][cid]
    record = screen.budget.read(screen.DATA, "search.json")["repositories"][56]
    row = next(row for row in record["pairs"] if row.get("review", {}).get("id") == cid)
    operation = note["operation"]
    labels = note["labels"]
    witness = labels[operation["reaches"]]
    if fault == "source":
        del case["inputs"]["base"]["files"]["tests/test_openapi.py"]
    if fault == "fixture":
        case["review_data"]["head"]["tests/endpoint.md"] += "!"
    if fault == "license":
        case["revisions"]["base"]["receipt"]["license"]["text"] += "!"
    if fault == "span":
        witness["spans"]["head"][0] += 1
    if fault == "label":
        del labels[operation["reaches"]]
    if fault == "control":
        operation["bypasses"] = operation["reaches"]
    if fault == "population":
        note["population"] = "general"
    if fault == "direct":
        witness["direct_edit"] = True
    if fault == "operation":
        operation["head"][1] = 0
    with pytest.raises(ValueError):
        screen.check_case(cid, record, row, case, note)


def test_bad_seal_and_misleading_review_status(screen, monkeypatch, tmp_path):
    root = copytree(screen.DATA, tmp_path / "screen")
    monkeypatch.setattr(screen, "DATA", root)
    seal = root / "freeze.json"
    first = seal.read_bytes()
    seal.write_bytes(first + b" ")
    with pytest.raises(ValueError, match="Freeze drift"):
        screen.verify()
    seal.write_bytes(first)
    notes = root / "annotations.json"
    notes.write_bytes(notes.read_bytes().replace(b'"pending"', b'"approved"'))
    with pytest.raises(ValueError, match="Frozen input drift"):
        screen.load()
    # Even a regenerated byte manifest cannot convert an agent draft into human review.
    seal.write_bytes(
        first.replace(
            screen.budget.read(root, "freeze.json")["files"]["annotations.json"].encode(),
            screen.budget.file_hash(notes).encode(),
        )
    )
    monkeypatch.setattr(screen, "FREEZE", screen.budget.file_hash(seal))
    with pytest.raises(ValueError, match="Annotation drift"):
        screen.load()

"""Prospective data validation stays independent of inference and expected outputs."""

from collections import Counter
from importlib import import_module
from pathlib import Path
from shutil import copytree

import pytest

pytestmark = pytest.mark.filterwarnings("ignore::SyntaxWarning")


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.lifecycle_screen")


def test_strata_and_priority(screen):
    assert screen.stratum(2) == screen.stratum(1)
    assert screen.stratum(3) == screen.stratum(6) != screen.stratum(7)
    used = Counter(stored=3, setup=2)
    assert screen.primary(["setup", "stored"], "general", used) == "stored"
    assert screen.primary(["setup", "stored"], "enriched", used) == "setup"
    with pytest.raises(ValueError, match="remaining"):
        screen.primary(["stored"], "enriched", used)
    for tags in [[], ["fixture", "fixture"], ["ordinary"], ["fixture", "invented"]]:
        with pytest.raises(ValueError, match="mechanism"):
            screen.primary(tags, "enriched", used)


def test_rejects_shared_or_forged_side_history(screen):
    tip, second = "b" * 40, "c" * 40
    record = {"tip": tip, "chain": [tip], "pairs": [], "side_history": [second], "stop": "root"}
    assert screen.history(record) == {tip, second}
    record["side_history"] = [tip]
    with pytest.raises(ValueError, match="side"):
        screen.history(record)
    record["side_history"] = ["bad"]
    with pytest.raises(ValueError, match="side"):
        screen.history(record)


def test_no_trust_in_duplicate_test_names_or_unchecked_fields(screen):
    pin = screen.projects()[0]
    for k, v in [
        ("size", 1800),
        ("repository", "x/.."),
        ("github_id", True),
        ("tip", "0" * 39),
        ("test_files", 0),
        ("commits", 20),
        ("extra", 0),
    ]:
        with pytest.raises(ValueError, match="pin"):
            screen.validate_pin({**pin, k: v})


def test_new_cohorts_and_checked_review(screen):
    cases, notes, summary, review = screen.checked()
    assert summary["projects"] == 256
    assert summary["pairs"] == 8203
    assert summary["leads"] == 367
    assert summary["populations"] == {"general": 12, "enriched": 16}
    assert summary["labels"] == {"affected": 144, "unaffected": 378, "uncertain": 28}
    assert summary["direct_edits"] == 18
    assert summary["coverage"]["stored"] == 1
    assert summary["coverage"]["closure"] == 0
    assert summary["leads"] + sum(summary["excluded"].values()) == summary["pairs"]
    assert summary["unclassified"] == []
    assert summary["independent_review"] == "pending"
    assert summary["selected"] == [cid for cid, _, _ in cases]
    counts = Counter()
    for cid, pair, labels in cases:
        item = notes[cid]
        op = item["operation"]
        assert item["kind"] == item["mechanisms"][0]
        assert pair.label == cid
        assert labels.keys() == item["labels"].keys()
        assert set(review[cid]) == {"base", "head"}
        for field, expected in [("reaches", "affected"), ("bypasses", "unaffected")]:
            sid = op[field]
            assert not item["labels"][sid]["direct_edit"]
            assert labels[sid] == expected
        counts.update(labels.values())
    assert counts == summary["labels"]
    cid, request, _ = cases[0]
    pack = screen.review_pack(cid)
    assert pack["status"] == "draft"
    assert pack["case"]["inputs"]["base"]["files"] == request.base.files
    assert pack["annotations"] == notes[cid]
    with pytest.raises(ValueError, match="Unknown"):
        screen.review_pack("../annotations")


def test_ledger_stopping_order_and_shared_history(screen):
    ledger = screen.budget.read(screen.DATA, "search.json")
    records = ledger["repositories"]
    records[0], records[1] = records[1], records[0]
    with pytest.raises(ValueError, match="order"):
        screen.check_search(ledger)
    records[0], records[1] = records[1], records[0]
    record = next(
        rec for rec in records if any(r.get("review", {}).get("id") for r in rec["pairs"])
    )
    record["side_history"].append(next(iter(screen.previous())))
    record["side_history"].sort()
    with pytest.raises(ValueError, match="overlap"):
        screen.check_search(ledger)
    record["side_history"].remove(next(iter(screen.previous())))
    lead = next(row for row in record["pairs"] if row.get("review", {}).get("id"))
    lead["review"] = {"decision": "skipped", "reason": "stop"}
    with pytest.raises(ValueError, match="cutoff"):
        screen.check_search(ledger)


@pytest.fixture(scope="module")
def source_sample():
    with pytest.MonkeyPatch.context() as mp:
        mp.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        module = import_module("scripts.lifecycle_screen")

    ledger = module.budget.read(module.DATA, "search.json")
    cid = ledger["selected"][0]
    return cid, *module.check_search(ledger)[0][cid]


@pytest.mark.parametrize(
    "fault",
    [
        "source",
        "license",
        "oid",
        "wrong_side",
        "operation",
        "control",
        "edit",
        "blank",
        "attribution",
        "extra",
        "missing",
        "population",
    ],
)
def test_receipts_and_bilateral_annotations(screen, source_sample, fault):
    cid, pin, row = source_sample
    case = screen.budget.read(screen.DATA, cid + ".json")
    note = screen.budget.read(screen.DATA, "annotations.json")["cases"][cid]
    operation = note["operation"]
    caller = operation["reaches"]
    label = note["labels"][caller]
    if fault == "source":
        del case["inputs"]["base"]["files"][operation["base"][0]]
    elif fault == "license":
        case["revisions"]["base"]["receipt"]["license"]["text"] += " !"
    elif fault == "oid":
        case["revisions"]["head"]["receipt"]["commit"]["sha"] = "a" * 40
    elif fault == "wrong_side":
        label["spans"]["base"][0] += 1
    elif fault == "operation":
        operation["head"][1] = 0
    elif fault == "control":
        operation["bypasses"] = caller
    elif fault == "edit":
        label["direct_edit"] = True
    elif fault == "blank":
        label["rationale"] = " "
    elif fault == "attribution":
        note["attribution"] = " "
    elif fault == "extra":
        note["extra"] = "extra"
    elif fault == "missing":
        del note["labels"][caller]
    elif fault == "population":
        note["population"] = "invalid"
    with pytest.raises(ValueError):
        screen.check_case(cid, pin, row, case, note)


def test_seal_and_review_identity(screen, monkeypatch, tmp_path):
    path = copytree(screen.DATA, tmp_path / "screen")
    monkeypatch.setattr(screen, "DATA", path)
    seal = path / "freeze.json"
    raw = seal.read_bytes()
    seal.write_bytes(raw + b" ")
    with pytest.raises(ValueError, match="Freeze"):
        screen.verify()
    seal.write_bytes(raw)
    draft = path / "annotations.json"
    draft.write_bytes(draft.read_bytes().replace(b'"pending"', b'"approved"'))
    with pytest.raises(ValueError, match="Frozen"):
        screen.verify()
    seal.write_bytes(
        raw.replace(
            screen.budget.read(path, "freeze.json")["files"][draft.name].encode(),
            screen.budget.file_hash(draft).encode(),
        )
    )
    monkeypatch.setattr(screen, "FREEZE", screen.budget.file_hash(seal))
    with pytest.raises(ValueError, match="Annotation"):
        screen.verify()

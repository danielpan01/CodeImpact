"""The locked module-scope holdout is data. No analyzer or upstream code runs here."""

from importlib import import_module
from pathlib import Path
from shutil import copytree

import pytest


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.scope_screen")


def test_discovery_and_kind_are_source_only(screen):
    base = {
        "provider.py": b"value = 1\ndef read(): return value\n",
        "test_provider.py": b"def test_read(): pass\ndef test_other(): pass\n",
    }
    body = dict(base, **{"provider.py": b"value = 1\ndef read(): return 2\n"})
    eager = dict(base, **{"provider.py": b"value = 2\ndef read(): return value\n"})
    assert screen.screen(base, body) == {"kind": "body", "path": "provider.py"}
    assert screen.screen(base, eager) == {"kind": "initialization", "path": "provider.py"}
    assert screen.screen(base, {**base, "provider.py": base["provider.py"] + b"# comment"}) == (
        "no_module_edit"
    )
    assert screen.screen(base, {**body, "provider.py": b"def bad("}) == "parse_error"
    assert screen.screen(base, {**body, "new.py": b""}) == "layout"
    assert screen.screen(base, {**body, "test_provider.py": b""}) == "review_size"
    extra = base["test_provider.py"] + b"def test_read(): pass\n"
    assert screen.screen(base, {**body, "test_provider.py": extra}) == "ambiguous"
    tests = base["test_provider.py"].replace(b"other", b"edited")
    assert screen.screen(base, {**body, "test_provider.py": tests}) == "insufficient_unchanged"


def test_pinned_frame_and_full_head_labels(screen):
    summary = screen.verify()
    cases = screen.load()
    assert summary["freeze_sha256"] == (
        "2cd7c3d24c4745e600fe8bfeb11439917952957a4cfa55b51fbd0943ac6e8b6f"
    )
    assert (summary["projects"], summary["pairs"], summary["leads"], summary["reviewed"]) == (
        14,
        495,
        22,
        11,
    )
    assert summary["kinds"] == {"body": 3, "initialization": 2}
    assert summary["labels"] == {"affected": 27, "unaffected": 68, "uncertain": 4}
    assert summary["direct_edits"] == 2
    assert summary["independent_review"] == "pending"
    assert summary["unclassified"] == []
    assert [cid for cid, _, _ in cases] == summary["selected"]
    for cid, request, labels in cases:
        assert request.label == cid
        annotation = screen.annotations(cid)
        assert labels == {k: v["label"] for k, v in annotation["labels"].items()}
        operation = annotation["operation"]
        assert labels[operation["reaches"]] == "affected"
        if annotation["kind"] == "body":
            assert labels[operation["bypasses"]] == "unaffected"


@pytest.mark.parametrize(
    "name", ["freeze.json", "frame.json", "search.json", "annotations.json", "TRACE.md"]
)
def test_frozen_bytes_are_pinned(screen, tmp_path, monkeypatch, name):
    root = copytree(screen.DATA, tmp_path / "screen")
    monkeypatch.setattr(screen, "DATA", root)
    item = root / name
    item.write_bytes(item.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Freeze drift|Frozen input drift"):
        screen.load()


@pytest.mark.parametrize(
    "fault", ["source", "license", "control", "span", "provider", "omission", "edit", "review"]
)
def test_inner_receipts_reject_drift(screen, fault):
    ledger = screen.budget.read(screen.DATA, "search.json")
    chosen, _ = screen.check_search(ledger)
    notes = screen.budget.read(screen.DATA, "annotations.json")["cases"]
    cid = next(k for k in chosen if notes[k]["kind"] == "body")
    case = screen.budget.read(screen.DATA, cid + ".json")
    pin, row = chosen[cid]
    note = notes[cid]
    op = note["operation"]
    records = note["labels"]
    if fault == "source":
        case["inputs"]["head"]["files"][op["head"][0]] += "#"
    elif fault == "license":
        case["revisions"]["head"]["receipt"]["license"]["text"] += "x"
    elif fault == "control":
        op["bypasses"] = op["reaches"]
    elif fault == "span":
        op["base"][1] = 0
    elif fault == "provider":
        op["head"][0] = op["reaches"].split("::")[0]
    elif fault == "omission":
        records.pop(op["bypasses"])
    elif fault == "edit":
        records[op["reaches"]]["direct_edit"] = True
    else:
        records[op["reaches"]]["rationale"] = " "
    with pytest.raises(ValueError):
        screen.check_case(cid, pin, row, case, note)


@pytest.mark.parametrize("fault", ["order", "pin", "cycle", "stop", "skip", "invented"])
def test_incomplete_or_reordered_screen_rejected(screen, fault):
    ledger = screen.budget.read(screen.DATA, "search.json")
    first = ledger["repositories"][0]
    if fault == "order":
        ledger["repositories"].reverse()
    elif fault == "pin":
        first["tip"] = "0" * 40
    elif fault == "cycle":
        first["pairs"][0]["base"] = first["tip"]
    elif fault == "stop":
        first["stop"] = "root"
    elif fault == "skip":
        lead = next(row for row in first["pairs"] if "review" in row)
        lead["review"]["decision"] = "skipped"
    else:
        ledger["selected"].append("scope_extra")
    with pytest.raises(ValueError):
        screen.check_search(ledger)

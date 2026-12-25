"""The locked batch-pipeline holdout is data. No analyzer or upstream code runs here."""

from importlib import import_module
from pathlib import Path
from shutil import copytree

import pytest


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.batch_screen")


def test_independent_bilateral_markers(screen):
    base = {
        "pkg/__init__.py": b"from .provider import *",
        "pkg/provider.py": b"def matches(data): return False",
        "pkg/file.py": b"def read(p):\n    for x in open(p):\n        if matches(x): return True",
        "test_data.py": b"@pytest.fixture\ndef data(): return 'x'\n"
        b"def test_a(data): pass\ndef test_b(): pass",
    }
    head = dict(base)
    head["pkg/provider.py"] = b"def matches(data): return True"
    assert screen.screen(base, head) == {
        "path": "pkg/provider.py",
        "groups": ["batch", "wildcard", "predicate"],
    }
    head["test_data.py"] = b"def test_a(data): pass\ndef test_b(): pass"
    assert screen.screen(base, head)["groups"] == ["wildcard", "predicate"]
    for files in (base, head):
        files["pkg/__init__.py"] = b"from .provider import matches"
        files["pkg/file.py"] = b""
    assert screen.screen(base, head) == "no_marker"
    head["pkg/provider.py"] = b"@changed\ndef matches(data): return True"
    assert screen.screen(base, head) == "other_edit"


def test_pinned_frame_and_full_head_labels(screen):
    summary = screen.verify()
    cases = screen.load()
    assert summary["freeze_sha256"] == (
        "21e25b974235f4d82f50a040892ea42e9fba64af278715eed8c24fe17f1aa050"
    )
    assert (summary["projects"], summary["pairs"], summary["leads"], summary["reviewed"]) == (
        80,
        3580,
        51,
        47,
    )
    assert summary["kinds"] == {"batch": 0, "wildcard": 2, "predicate": 0}
    assert summary["coverage"] == {"batch": 0, "wildcard": 2, "predicate": 1}
    assert summary["labels"] == {"affected": 19, "unaffected": 62}
    assert summary["direct_edits"] == 1
    assert summary["independent_review"] == "pending"
    assert summary["unclassified"] == []
    assert [cid for cid, _, _ in cases] == summary["selected"]
    for cid, request, labels in cases:
        assert request.label == cid
        assert (
            screen.review_data(cid) == screen.budget.read(screen.DATA, cid + ".json")["review_data"]
        )
        annotation = screen.annotations(cid)
        assert labels == {k: v["label"] for k, v in annotation["labels"].items()}
        operation = annotation["operation"]
        assert labels[operation["reaches"]] == "affected"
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
    cid = next(iter(chosen))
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


@pytest.mark.parametrize(
    "fault", ["order", "pin", "cycle", "stop", "skip", "invented", "capacity", "category"]
)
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
    elif fault in {"skip", "capacity", "category"}:
        lead = next(
            row
            for project in ledger["repositories"]
            for row in project["pairs"]
            if row.get("review", {}).get("id")
        )
        if fault == "category":
            lead["review"]["kind"] = "unknown"
        elif fault == "capacity":
            lead["review"]["decision"] = "capacity"
            del lead["review"]["id"]
        else:
            lead["review"]["decision"] = "skipped"
    else:
        ledger["selected"].append("batch_extra")
    with pytest.raises(ValueError):
        screen.check_search(ledger)


def text_entry(screen, path, text="row\n"):
    raw = text.encode()
    return dict(
        path=path, type="blob", mode="100644", size=len(raw), sha=screen.budget.blob_hash(raw)
    )


@pytest.mark.parametrize(
    "bad",
    [
        "../row.txt",
        "/row.txt",
        "file.py",
        "sub//row.txt",
        "row.zip",
        "a\\row.txt",
        "C:/row",
        "row\n.txt",
    ],
)
def test_reject_bad_fixture_path(screen, bad):
    receipt = {"tree": {"tree": [text_entry(screen, bad)]}}
    with pytest.raises(ValueError):
        screen.fixture_entries(receipt, [bad])


@pytest.mark.parametrize(
    "fault", ["missing", "mode", "count", "single", "total", "duplicate", "type"]
)
def test_fixture_bounds_before_read(screen, fault):
    paths = ["test/a.csv"]
    entry = text_entry(screen, paths[0])
    entries = [entry]
    if fault == "missing":
        entries.clear()
    elif fault == "mode":
        entry["mode"] = "120000"
    elif fault == "single":
        entry["size"] = 32769
    elif fault == "duplicate":
        paths *= 2
    elif fault == "type":
        entry["type"] = "tree"
    else:
        paths = [str(i) for i in range(17 if fault == "count" else 5)]
        entries = [dict(entry, path=p, size=1 if fault == "count" else 32768) for p in paths]
    with pytest.raises(ValueError):
        screen.fixture_entries({"tree": {"tree": entries}}, paths)


@pytest.mark.parametrize(
    "fault", ["missing", "text", "nul", "sha256", "bytes", "blob", "config", "empty"]
)
def test_fixture_binding_on_both_sides(screen, fault):
    case = {k: {} for k in ("revisions", "review_data", "supplemental")}
    review = {"kind": "batch", "fixtures": ["data.csv"]}
    path = "data.csv"
    for side in ("base", "head"):
        text = "é\n"
        entry = text_entry(screen, path, text)
        case["revisions"][side] = {"receipt": {"tree": {"tree": [entry]}}}
        case["review_data"][side] = {path: text}
        case["supplemental"][side] = {path: screen.fixture_record(entry, text)}
    screen.check_fixtures(case, review)
    files = case["review_data"]["head"]
    if fault == "missing":
        del files[path]
    elif fault == "text":
        files[path] = "abc"
    elif fault == "nul":
        files[path] = "\x00"
    elif fault == "empty":
        files[path] = ""
        entry.update(text_entry(screen, path, ""))
        case["supplemental"]["head"][path] = screen.fixture_record(entry, "")
    elif fault == "config":
        case["revisions"]["head"]["receipt"]["tree"]["tree"].append(
            text_entry(screen, "tox.ini", "x" * 32769)
        )
        files["tox.ini"] = "x" * 32769
    else:
        case["supplemental"]["head"][path][fault] = 0
    with pytest.raises(ValueError):
        screen.check_fixtures(case, review)

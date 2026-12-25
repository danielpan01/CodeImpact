"""The locked package-dispatch holdout is data. No analyzer or upstream code runs here."""

from importlib import import_module
from pathlib import Path
from shutil import copytree

import pytest

# Parsing the pinned legacy regular expressions on Python 3.12 emits
# the same warning on each inventory pass. Keep syntax errors fatal.
pytestmark = pytest.mark.filterwarnings("ignore:invalid escape sequence:SyntaxWarning")


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.package_screen")


def test_body_edit_and_controls_are_source_only(screen):
    base = {
        "provider.py": b"value = 1\ndef read(): return value\n",
        "test_provider.py": b"def test_read(): pass\ndef test_other(): pass\n",
    }
    body = dict(base, **{"provider.py": b"value = 1\ndef read(): return 2\n"})
    eager = dict(base, **{"provider.py": b"value = 2\ndef read(): return value\n"})
    assert screen.screen(base, body) == {"path": "provider.py"}
    assert screen.screen(base, eager) == "other_edit"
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
        "92feed5178a1c0e3c9b33c570d8ca5b5d33c2158220eb07f7f1b7570d87f564c"
    )
    assert (summary["projects"], summary["pairs"], summary["leads"], summary["reviewed"]) == (
        20,
        704,
        19,
        15,
    )
    assert summary["kinds"] == {"explicit": 2, "registry": 1}
    assert summary["labels"] == {"affected": 16, "unaffected": 45, "uncertain": 2}
    assert summary["direct_edits"] == 0
    assert summary["independent_review"] == "pending"
    assert summary["unclassified"] == []
    assert [cid for cid, _, _ in cases] == summary["selected"]
    for cid, request, labels in cases:
        assert request.label == cid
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
        ledger["selected"].append("pkg_extra")
    with pytest.raises(ValueError):
        screen.check_search(ledger)


def test_only_literal_version_is_tolerated(screen):
    base = {
        "pkg/__init__.py": b"__version__ = '1.0'",
        "pkg/reader.py": b"class C:\n    def read(self): return 1",
        "test_reader.py": b"def test_read(): pass\ndef test_other(): pass",
    }
    head = dict(base)
    head["pkg/__init__.py"] = b"__version__ = '1.1'"
    assert screen.screen(base, head) == "no_module_edit"
    head["pkg/reader.py"] = b"class C:\n    def read(self): return 2"
    assert screen.screen(base, head) == {"path": "pkg/reader.py"}
    head["pkg/__init__.py"] = b"__version__ = version()"
    assert screen.screen(base, head) == "multiple_modules"
    head["pkg/__init__.py"] = base["pkg/__init__.py"]
    head["pkg/reader.py"] = b"class C:\n    @changed\n    def read(self): return 2"
    assert screen.screen(base, head) == "other_edit"


@pytest.mark.parametrize("fault", ["missing", "mutated"])
def test_review_inputs_are_complete_and_bound_to_git(screen, fault):
    chosen, _ = screen.check_search(screen.budget.read(screen.DATA, "search.json"))
    for cid, (pin, row) in chosen.items():
        case = screen.budget.read(screen.DATA, cid + ".json")
        fixtures = screen.review_fixtures(case["revisions"]["base"]["receipt"])
        if fixtures:
            path = next(iter(fixtures))
            review = case["review_data"]["base"]
            if fault == "missing":
                del review[path]
            else:
                review[path] += "!"
            with pytest.raises(ValueError):
                screen.check_case(cid, pin, row, case, screen.annotations(cid))
            return
    pytest.fail("No fixture coverage")

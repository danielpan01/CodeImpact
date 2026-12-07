"""Checks for a source-only search with no admitted ranking universe."""

import hashlib
import json
import re
from importlib import import_module
from itertools import pairwise
from pathlib import Path

import pytest


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.replay_subprocess_search")


def test_review_limit_counts_discovered_definitions(screen):
    files = {"test_cli.py": "".join(f"def test_{i}(): pass\n" for i in range(150))}
    files["tests.py"] = "def test_hidden(): pass\n"
    assert screen.review_status(files) == {"discovered": 150, "reason": "requires source review"}
    files["test_cli.py"] += "def test_extra(): pass\n"
    assert screen.review_status(files) == {"discovered": 151, "reason": "review budget exceeded"}
    files["test_cli.py"] += "def test_extra(): pass\n"
    assert "duplicate head test" in screen.review_status(files)["reason"]


def test_published_search_keeps_order_and_null_measurement(screen):
    ledger = json.loads((screen.DATA / "search.json").read_bytes())
    order = []
    for name in ("PROTOCOL.md", "RESERVE.md"):
        raw = (screen.DATA / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == ledger["protocol_sha256"][name]
        pattern = (
            r"^\d+\. ([\w-]+/[\w-]+)$" if name == "PROTOCOL.md" else r"\*\*([\w-]+/[\w-]+)\*\*"
        )
        order.extend(re.findall(pattern, raw.decode(), re.M))
    rows = ledger["repositories"]
    assert [r["requested_repository"] for r in rows] == order
    assert len(set(order)) == len(rows) == 12
    assert ledger["selected_cases"] == [] and ledger["fresh_measurement"] is None
    for row in rows:
        assert row["finding"] and row["spans"]
        if row["history_scopes"]:
            history = row["history"]
            assert len(history) == 120 and history[0]["head"] == row["tip"]
            assert all(new["base"] == old["head"] for new, old in pairwise(history))
            assert all(r["reason"] != "requires source review" for r in history)
        else:
            assert row["history"] == []


def test_replay_rejects_changed_source_at_cited_lines(screen, tmp_path, monkeypatch):
    raw = b"first\nsecond\n"
    row = {
        "repository": "owner/project",
        "tip": "revision",
        "tree": "tree",
        "spans": [
            {
                "revision": "revision",
                "path": "example.py",
                "lines": [2, 2],
                "blob": "blob",
                "span_sha256": screen.digest(b"second\n"),
            }
        ],
        "history_scopes": [],
        "history": [],
    }
    data = {"protocol_sha256": {}, "repositories": [row]}
    (tmp_path / "search.json").write_text(json.dumps(data))
    monkeypatch.setattr(screen, "DATA", tmp_path)
    monkeypatch.setattr(
        screen, "LEDGER_SHA256", screen.digest((tmp_path / "search.json").read_bytes())
    )
    monkeypatch.setattr(screen, "git", lambda *args: b"tree\n")
    monkeypatch.setattr(screen, "objects", lambda *args: [("blob", raw)])
    screen.verify(tmp_path)
    raw = b"first\nreplacement\n"
    with pytest.raises(ValueError, match="Source evidence drift"):
        screen.verify(tmp_path)
    (tmp_path / "search.json").write_text("{}")
    with pytest.raises(ValueError, match="ledger drift"):
        screen.verify(tmp_path)

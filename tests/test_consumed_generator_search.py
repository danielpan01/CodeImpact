"""Source-only search controls. Synthetic pairs exercise eligibility, never rankings."""

from collections import Counter
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.replay_consumed_generator_search")


def test_raw_diff_recognizes_one_existing_generator(screen, monkeypatch):
    base = b"class Reader:\n def scan(self):\n  yield 1\n"
    blobs = {"a": base, "b": base.replace(b"yield 1", b"yield 2"), "c": b"enabled=True"}
    diff = b":100644 100644 a b M\0reader.py\0"

    def git(repo, command, *args):
        return b"head base" if command == "rev-list" else diff

    monkeypatch.setattr(screen, "git", git)
    monkeypatch.setattr(screen, "objects", lambda repo, oids: [(oid, blobs[oid]) for oid in oids])
    monkeypatch.setattr(screen, "file_entries", lambda repo, rev, reverse: [])
    (row,) = screen.history(None, "head", 1)
    assert row["target"]["method"] == "scan"
    assert row["target"]["base_blob"] == "a"
    assert row["base_inventory"]["discovered"] == 0
    diff += b":000000 100644 0 c A\0settings.py\0"
    (row,) = screen.history(None, "head", 1)
    assert row["screen"] == "generator body with companion production edits"
    assert list(row["other_changes"]) == ["settings.py"]


def test_generator_scope_and_outer_changes(screen):
    ordinary = b"class X:\n def items(self):\n  def inner():\n   yield 1\n  return inner()\n"
    assert not screen.signature(ordinary)[1]
    base = b"class X:\n def items(self):\n  yield from [1]\n"
    outer, methods = screen.signature(base)
    assert list(methods) == [("X", "items")]
    assert outer == screen.signature(base.replace(b"[1]", b"[2]"))[0]
    assert outer != screen.signature(base + b"import other\n")[0]
    assert outer != screen.signature(base.replace(b"(self)", b"(self, n)"))[0]
    assert outer == screen.signature(b'"""Docs."""\n' + base)[0]


def test_search_ledger_and_source_boundaries(screen):
    ledger = screen.load_ledger()
    assert [r["repository"] for r in ledger["repositories"]] == list(screen.ORDER)
    assert ledger["qualified"] == [] and ledger["measurement"] is None
    counts = Counter()
    for repo in ledger["repositories"]:
        pairs = repo["pairs"]
        assert len(pairs) == screen.BUDGET and pairs[0]["head"] == repo["tip"]
        assert all(a["base"] == b["head"] for a, b in zip(pairs, pairs[1:], strict=False))
        counts.update(p["screen"] for p in pairs)
    assert counts["generator body with companion production edits"] == 15
    assert counts["isolated generator body"] == 0
    audit = ledger["repositories"][2]["source_audit"]
    base, head = (audit[side + "_receipt"]["cited_sources"] for side in ("base", "head"))
    assert base["sqlparse/engine/filter_stack.py"] == head["sqlparse/engine/filter_stack.py"]
    for path in ("sqlparse/engine/statement_splitter.py", "sqlparse/keywords.py"):
        assert base[path]["blob"] != head[path]["blob"]
    assert base["LICENSE"] == head["LICENSE"]


def test_modified_ledger_or_protocol_is_rejected(screen, tmp_path):
    (tmp_path / "search.json").write_text("{}")
    with pytest.raises(ValueError, match="ledger drift"):
        screen.load_ledger(tmp_path)
    (tmp_path / "search.json").write_bytes((screen.DATA / "search.json").read_bytes())
    (tmp_path / "PROTOCOL.md").write_text("changed budget")
    with pytest.raises(ValueError, match="protocol drift"):
        screen.load_ledger(tmp_path)

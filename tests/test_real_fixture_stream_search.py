"""The negative search has a reproducible denominator and no measured ranking."""

from importlib import import_module
from itertools import pairwise
from pathlib import Path

import pytest


@pytest.fixture
def search(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.replay_real_fixture_stream_search")


def test_screen_preserves_order_budget_and_source_evidence(search):
    ledger = search.validate()
    assert ledger["eligible_cases"] == []
    assert [(r["repository"], len(r["history"]["pairs"])) for r in ledger["repositories"]] == [
        ("matiasb/python-unidiff", 71),
        ("eyeseast/python-frontmatter", 80),
        ("sciunto-org/python-bibtexparser", 80),
        ("DiffSK/configobj", 80),
        ("wwkimball/yamlpath", 80),
        ("pytest-dev/iniconfig", 72),
    ]
    fresh = [r for r in ledger["repositories"] if not r["previously_measured"]]
    assert len(fresh) == 5 and sum(len(r["history"]["pairs"]) for r in fresh) == 391
    for item in ledger["repositories"]:
        history = item["history"]["pairs"]
        assert history[0]["head"] == item["tip"]
        assert all(later["base"] == earlier["head"] for later, earlier in pairwise(history))
        assert item["history"]["support_blobs"] > 0 and item["exclusion"]
        assert any(s["path"] == "LICENSE" for s in item["sources"])


def test_ledger_rejects_tampering(search, monkeypatch, tmp_path):
    monkeypatch.setattr(search, "DATA", tmp_path)
    (tmp_path / "search.json").write_text("{}")
    with pytest.raises(ValueError, match="ledger drift"):
        search.validate()


def test_git_replay_rejects_different_source(search, monkeypatch, tmp_path):
    ledger = search.validate()
    history = ledger["repositories"][0]["history"]
    monkeypatch.setattr(search, "history", lambda *args: history)
    monkeypatch.setattr(search, "objects", lambda *args: [("unexpected", b"other content")])
    with pytest.raises(ValueError, match="Source identity drift"):
        search.validate(tmp_path)


def test_nonstandard_reader_leads_remain_visible(search):
    assert search.STREAM.search(b"    def readline(self):")
    assert search.STREAM.search(b"def open_buffer(data):")

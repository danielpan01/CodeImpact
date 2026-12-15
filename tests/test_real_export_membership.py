"""The fresh search must separate text hits, data reads and changed answers."""

import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def search(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.search_export_membership")


def test_exhaustion_is_unmeasured(search):
    result = search.replay()
    assert (result["repositories_screened"], result["pairs"]) == (30, 15296)
    assert result["unavailable"] == ["pydantic/annotated-types", "python-dateutil/dateutil"]
    assert result["exclusions"] == {
        "no_initializer": 14304,
        "no_literal_delta": 908,
        "reorder_only": 6,
        "no_reader_file": 76,
        "text_only": 2,
    }
    assert result["literal_changes"] == {"add": 60, "remove": 9, "both": 9}
    assert result["test_file_occurrences"] == 1783
    assert result["status"] == "unmeasured"
    assert not result["engines_run"] and result["selected"] is None
    assert result["full"] is result["production_only"] is result["runtime_outcomes"] is None


@pytest.mark.parametrize("name", ["search.json", "PROTOCOL.md"])
def test_reject_tampered_search(search, tmp_path, name):
    for pin in ["search.json", "PROTOCOL.md"]:
        data = (search.DATA / pin).read_bytes()
        (tmp_path / pin).write_bytes(data + (b" " if pin == name else b""))
    with pytest.raises(ValueError, match="drift"):
        search.replay(tmp_path)


def test_order_and_pending_candidates_are_checked(search):
    ledger = json.loads((search.DATA / "search.json").read_bytes())
    order = search.order()
    with pytest.raises(ValueError, match="protocol"):
        search.summarize(ledger, order[::-1])
    row = ledger["searches"][30]
    for i, name in [("14", "py314"), ("72", "py313")]:
        hit = row["checks"][i]
        assert hit["exports"]["isort/stdlibs/__init__.py"]["added"] == [name]
        assert len(hit["membership_sites"]) == 7
        assert len(hit["common"]) == 5
    hit["reason"] = "inspect"
    with pytest.raises(ValueError, match="Unresolved reader"):
        search.summarize(ledger, order)


def test_comments_and_sorting_samples_are_not_export_reads(search):
    files = {
        "test_sample.py": b"""# __all__ = ["new"]
def test_example():
    sample = "__all__ = ('old',)"
    assert 'old' in sample
"""
    }
    found = search.classify(files, files)
    assert found["reason"] == "text_only"
    assert found["membership_sites"] == [
        {"path": "test_sample.py", "test": "test_example", "base": [4], "head": [4]}
    ]


@pytest.mark.parametrize(
    "source",
    [
        b"import pkg\ndef test_read(): assert 'x' in pkg.__all__",
        b"from pkg import __all__ as exports\ndef test_read(): assert 'x' not in exports",
        b"import pkg\ndef test_read(): assert pkg.__all__[0] == 'x'",
        b"import pkg\ndef test_read(): assert 'x' in pkg.__all__[",
    ],
)
def test_live_reference_or_unsupported_syntax_needs_review(search, source):
    files = {"test_read.py": source}
    assert search.classify(files, files)["reason"] == "inspect"


@pytest.mark.parametrize(
    ("new", "reason"),
    [
        (b"__all__=('y','x')", "reorder_only"),
        (b"__all__=['x','y','z']", "inspect"),
        (b"__all__: tuple = ('y',)", "inspect"),
        (b"__all__=get_exports()", "no_literal_delta"),
        (b"__all__=('x',)\n__all__=('y',)", "no_literal_delta"),
    ],
)
def test_classify_export_delta_before_test_review(search, monkeypatch, new, reason):
    monkeypatch.setattr(search, "git", lambda *_: b"pkg/__init__.py\0")
    monkeypatch.setattr(
        search, "objects", lambda *_: [("base", b"__all__=('x','y')"), ("head", new)]
    )
    test = {"test_api.py": b"import pkg\ndef test_x(): assert 'x' in pkg.__all__"}
    monkeypatch.setattr(search, "test_inventory", lambda *_: (test, {}))
    assert search.screen(None, "a", "b")["reason"] == reason


def test_verify_history_rechecks_every_pair(search, monkeypatch, tmp_path):
    row = {"repository": "org/example", "tip": "head", "chain": ["head", "base"], "checks": {}}
    monkeypatch.setattr(search, "history", lambda *_: row["chain"])

    def changed(repo, base, head):
        assert (base, head) == ("base", "head")
        return {"reason": "inspect"}

    monkeypatch.setattr(search, "screen", changed)
    with pytest.raises(ValueError, match="Screen drift"):
        search.verify_history(row, tmp_path)
    monkeypatch.setattr(search, "history", lambda *_: ["other", "base"])
    with pytest.raises(ValueError, match="First-parent"):
        search.verify_history(row, tmp_path)

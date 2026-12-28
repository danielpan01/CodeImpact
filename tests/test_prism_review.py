"""Reproduction is a successful check. These outcomes must still veto release."""

import json
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def audit():
    with pytest.MonkeyPatch.context() as patch:
        patch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
        from scripts import review_prism

        yield review_prism, review_prism.review()


def test_withdrawals(audit):
    _, report = audit
    assert report["safe"] is False
    rows = report["vetoes"]
    assert rows["cached_path"]["target"] == "src/books/io.py::save"
    assert rows["cached_path"]["kind"] == "bypass"
    assert not rows["cached_path"]["horizon"]
    assert rows["companion"]["target"] == "src/notes/values.py::coupon"
    assert rows["companion"]["kind"] == "closed-call"
    assert rows["companion"]["horizon"]
    for name in ("cached_path", "companion"):
        row = rows[name]
        assert row["veto"] and row["action"] == "remove"
        assert row["prior"] and not row["selected"] and not row["source"]
        assert row["assumptions"] == []
        assert row["witness"]["kind"] == "conservative"
        assert row["witness"]["evidence_path"][0] == row["test"]


def test_added_calls(audit):
    _, report = audit
    rows = report["vetoes"]
    for name in ("metaclass", "instance", "script_import"):
        row = rows[name]
        assert row["veto"] and row["action"] == "add"
        assert not row["prior"] and row["selected"]
        assert row["source"] == (name == "metaclass")
        assert row["witness"] is None
        if name == "metaclass":
            assert row["target"] == "orchard/flowers.py::count"
            assert row["kind"] == "prefix" and row["assumptions"] == []
        else:
            assert row["target"] == "shop/desk.py::console"
            assert row["kind"] == "script" and row["assumptions"] == ["python-script-v1"]


def test_decision_must_match_both_sides(audit):
    tool, report = audit
    for record in report["vetoes"].values():
        assert set(record["sites"]) == {"base", "head"}
        assert all(len(site) == 4 and site[0] > 0 for site in record["sites"].values())
        with pytest.raises(ValueError):
            tool.check(record | {"selected": record["prior"]})
        for side in ("base", "head"):
            with pytest.raises(ValueError, match="Detached operation"):
                tool.check(record | {"sites": record["sites"] | {side: [0, 0, 0, 0]}})


def test_release_rejection_is_separate(audit, tmp_path, monkeypatch, capsys):
    tool, report = audit
    monkeypatch.setattr(tool, "REPORTS", tmp_path)
    monkeypatch.setattr(tool, "review", lambda: report)
    tool.main([])
    assert json.loads(capsys.readouterr().out) == report
    assert json.loads((tmp_path / "prism-veto.json").read_bytes()) == report
    with pytest.raises(SystemExit, match="Release rejected"):
        tool.main(["--require-safe"])
    assert json.loads(capsys.readouterr().out) == report

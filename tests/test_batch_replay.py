"""Comparison receipts fail closed before a new inference can start."""

import hashlib
from pathlib import Path

import pytest


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import batch_study

    return batch_study


@pytest.mark.parametrize(
    "change", ["freeze.json", "sources.json", "screen/fixture.json", "verifier"]
)
def test_seals(study, change, monkeypatch, tmp_path):
    monkeypatch.setattr(study, "ROOT", tmp_path)
    monkeypatch.setattr(study, "DATA", tmp_path)
    monkeypatch.setattr(study, "manifest", lambda: dict(version=1))
    (tmp_path / "screen").mkdir()
    (tmp_path / "screen/fixture.json").write_text("{}")
    (tmp_path / "scripts").mkdir()
    script = tmp_path / "scripts/batch_screen.py"
    script.write_text("# data validation")

    def seal(name, data):
        raw = study.serialize(data)
        (tmp_path / name).write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    pins = seal("freeze.json", study.manifest()), seal("sources.json", study.source_pin())
    study.seals(*pins)
    path = script if change == "verifier" else tmp_path / change
    path.write_text("[]")
    with pytest.raises(ValueError):
        study.seals(*pins)


def test_explain_one_arm_only(study):
    from scripts import compare_batch

    row = dict(
        labels={"x": "affected"},
        direct=[],
        orders={a: [] for a in study.batch_metrics.ARMS},
        ledger={},
        added={},
        prior_added={"x": {"after": {"outcome": "ordered registry dispatch"}}},
        witnesses={},
        edges={},
        changes=[],
        formatter={},
        registry={},
        public={},
    )
    row["orders"]["package"] = ["x"]
    row["orders"]["combined"] = ["x"]
    d = compare_batch.inspect_case(row, "package", "batch", "unchanged", "all", "x")
    assert d["change"]["removed"] == ["x"] and not d["test"]["proof"]
    assert compare_batch.inspect_case(row, "package", "combined", "whole_head", "1", "x")["test"][
        "proof"
    ]


def test_show_reach_and_async_gap(study, capsys):
    from scripts import compare_batch

    # Keep this output check independent from the study's freeze and report.
    loc = ["example.py", 5, 8]
    fixture = dict(
        receiver="example.py::Worker", fixture_site=loc, receiver_construction=loc, storage=loc
    )
    route = dict(
        fixture=fixture,
        pipeline=dict(
            file=dict(path="tests/input", line=1, blob="a" * 40),
            mode="directory",
            recursive=False,
            enumeration=dict(branch=loc, join=loc),
            consume=loc,
            **{"yield": loc},
        ),
        loop=dict(first_rule="clean", dispatch=loc, operation=loc),
    )
    worker = dict(fixture=fixture, pipeline={}, worker=dict(call=loc, starts=[loc]))
    row = dict(
        labels={"x": "affected", "y": "uncertain"},
        direct=[],
        orders={a: ["x"] if a == "combined" else [] for a in study.batch_metrics.ARMS},
        ledger={
            "x": dict(before=route, after=route, reason="pinned line"),
            "y": dict(before=worker, after=worker, reason="no callback guarantee"),
        },
        added={},
        prior_added={},
        witnesses={},
        edges={},
        changes=[],
        formatter={},
        registry={},
        public={},
    )
    for sid in ("x", "y"):
        detail = compare_batch.inspect_case(row, "package", "combined", "unchanged", "all", sid)
        compare_batch.display(dict(case="example", **detail))
        out = capsys.readouterr().out
        assert out.count("stored example.py:5-8") == 2
        if sid == "x":
            assert out.count("recursive False") == 2 and out.count("tests/input line 1") == 2
            assert out.count("rule clean") == 2
        else:
            assert "no callback guarantee" in out and "rule clean" not in out
            assert out.count("start example.py:5-8") == 2

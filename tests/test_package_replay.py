"""Receipt integrity, local replay and inspection boundaries."""

import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import package_study

    return package_study


@pytest.mark.parametrize("file", ["freeze.json", "sources.json", "screen/labels.json"])
def test_reject_tampering_before_measurement(study, monkeypatch, tmp_path, file):
    monkeypatch.setattr(study, "DATA", tmp_path)
    monkeypatch.setattr(study, "ROOT", tmp_path)
    monkeypatch.setattr(study, "manifest", lambda: dict(version=1))
    (tmp_path / "screen").mkdir()
    (tmp_path / "screen/labels.json").write_text("{}")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/package_screen.py").write_text("# verifier")

    def seal(name, content):
        data = study.serialize(content)
        (tmp_path / name).write_bytes(data)
        return hashlib.sha256(data).hexdigest()

    args = seal("freeze.json", study.manifest()), seal("sources.json", study.source_pin())
    study.seals(*args)
    (tmp_path / file).write_bytes(b"[]")
    with pytest.raises(ValueError):
        study.seals(*args)


def test_query_does_not_mix_arms(study):
    from scripts import compare_package

    c = dict(
        orders={a: [] for a in study.package_metrics.ARMS},
        labels={"a": "affected"},
        direct=[],
        added={"a": dict(after=dict(outcome="proof"))},
        public={},
        registry={},
        formatter={},
        witnesses={},
        edges={},
        changes=[],
    )
    c["orders"]["combined"] = ["a"]
    c["orders"]["exports"] = ["a"]
    view = compare_package.inspect_case(c, "scope", "exports", "whole_head", "1", "a")
    assert view["change"]["entered"] == ["a"] and view["test"]["proof"] == c["added"]["a"]
    other = compare_package.inspect_case(c, "scope", "formatter", "whole_head", "all", "a")
    assert not other["test"]["proof"]
    with pytest.raises(ValueError):
        compare_package.inspect_case(c, "scope", "formatter", "unchanged", "2", "a")


def test_control_stays_unselected_with_an_explicit_stop(study):
    from scripts import compare_package

    case = dict(
        orders={a: [] for a in study.package_metrics.ARMS},
        labels={"x": "uncertain"},
        direct=[],
        added={},
        public={},
        registry={"x": {"reach": False, "before": {"iterations": []}, "reason": "unknown length"}},
        formatter={},
        witnesses={},
        edges={},
        changes=[],
    )
    result = compare_package.inspect_case(case, "scope", "combined", "unchanged", "5", "x")
    assert result["test"]["reason"] == "unknown length"
    assert result["test"]["selected"] == [False, False]
    assert result["test"]["label"] == "uncertain"
    with pytest.raises(ValueError):
        compare_package.inspect_case(case, "scope", "exports", "whole_head", "3", "missing")

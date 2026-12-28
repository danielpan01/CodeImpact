"""Refuse to bless a replacement prediction or an incomplete development panel."""

from pathlib import Path

import pytest


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import evaluate_meridian

    return evaluate_meridian


def test_reservation_is_not_reusable_after_failure(study, tmp_path):
    file = tmp_path / "first.json"
    with pytest.raises(ZeroDivisionError):
        study.reserve(file, lambda: 1 / 0)
    assert file.read_bytes() == b""
    with pytest.raises(FileExistsError):
        study.reserve(file, lambda: {"altered": True})


def test_incomplete_join(study):
    with pytest.raises(ValueError, match="Cohort overlap"):
        study.assemble({}, {}, dict(cases={}))


def test_historical_screen_ids(study):
    from scripts import verify_meridian

    assert study.baseline() >= 1884
    assert verify_meridian.inventory() == (49, 38, 7)


def test_predecessor_metrics_stay_distinct(study):
    assert len(study.data.FROZEN) == len(set(study.data.FROZEN)) == 29
    assert len(study.data.ARMS) == len(set(study.data.ARMS))
    assert study.data.PRISM["prism"] == "combined"
    assert study.data.PRISM["prism_source"] == "source"

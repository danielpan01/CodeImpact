"""Prospective study controls. These never open the actual review pack."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import compass_fresh as fresh  # noqa: E402


def test_once(tmp_path):
    p = tmp_path / "report"
    fresh.exclusive(p, b"first")
    with pytest.raises(FileExistsError):
        fresh.exclusive(p, b"replacement")
    assert p.read_bytes() == b"first"


def test_source_blind_draft():
    test = "one.py::test_example"
    label = dict(
        label="unaffected",
        range="one.py:2-3",
        rationale="No call from this file",
        confidence="high",
    )
    source = {test: dict(spans=dict(head=[2, 3]), direct_edit=False)}
    fresh.review(source, {test: label})
    for wrong in [
        {},
        {test: label | dict(range="one.py:2-7")},
        {test: label | dict(label="unclassified")},
        {test: label | dict(rationale="")},
        {test: label | dict(human=True)},
    ]:
        with pytest.raises(ValueError):
            fresh.review(source, wrong)


def test_drift(tmp_path):
    f = tmp_path / "a"
    f.write_bytes(b"first")
    sealed = fresh.pin(tmp_path, ["a"])
    f.write_bytes(b"other")
    assert sealed != fresh.pin(tmp_path, ["a"])
    f.unlink()
    with pytest.raises((FileNotFoundError, ValueError)):
        fresh.pin(tmp_path, ["a"])
    with pytest.raises(ValueError):
        fresh.pin(tmp_path, ["../b"])

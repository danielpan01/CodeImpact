"""Synthetic controls for the post-freeze screen."""

from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))


def project(repo, before, after):
    return dict(
        repository=repo,
        inputs={
            "base": dict(files={"a.py": before, "__init__.py": ""}),
            "head": dict(files={"moved.py": after, "__init__.py": "# empty"}),
        },
    )


def test_owner_and_module_matches_are_separate():
    from scripts.transfer_families import flagged, overlaps

    matches = overlaps(
        {
            "a": project("Org/one", "x=2", "x = 2"),
            "b": project("org/two", "f=4", "def g(): return 5"),
            "c": project("other/three", "def g():\n    return 5", "z=4"),
            "d": project("last/four", "z=3", "z=3"),
        }
    )
    assert matches["owners"] == {"org": ["a", "b"]}
    assert list(matches["shared_modules"].values()) == [{"b": ["moved.py"], "c": ["a.py"]}]
    assert flagged(matches) == ["a", "b", "c"]


def test_both_members_leave_only_the_sensitivity_calculation():
    from scripts.transfer_families import sensitivity

    notes = {k: dict(labels={}, population="general") for k in "abc"}
    rows = {k: dict(error="timeout") for k in notes}
    matches = dict(owners={"org": ["a", "b"]})
    result = sensitivity(rows, notes, matches)
    assert result["pooled"]["admitted"] == 1
    assert result["pooled"]["failures"] == {"c": "timeout"}
    assert set(rows) == set(notes) == set("abc")
    with pytest.raises(ValueError, match="Incomplete"):
        sensitivity({"c": rows["c"]}, notes, matches)
    with pytest.raises(ValueError, match="Foreign"):
        sensitivity(rows, notes, dict(owners={"org": ["c", "d"]}))

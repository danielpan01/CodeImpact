import json
from pathlib import Path

import pytest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import evaluate_horizon

    return evaluate_horizon


def test_first_write_reserves_before_analysis(api, tmp_path):
    path = tmp_path / "new.json"
    attempts = []

    def interrupted():
        attempts.append(1)
        raise ValueError("stopped")

    with pytest.raises(ValueError):
        api.reserve(path, interrupted)
    with pytest.raises(FileExistsError):
        api.reserve(path, interrupted)
    assert attempts == [1]
    other = tmp_path / "again.json"
    api.reserve(other, lambda: {"x": 1})
    assert json.loads(other.read_bytes()) == {"x": 1}
    with pytest.raises(FileExistsError):
        api.reserve(other, lambda: {"x": 2})


def test_guard_materialized_corruption(api, tmp_path):
    p = tmp_path / "case.json"
    p.write_text("{}")
    pin = api.digest(p)
    assert api.authenticated(tmp_path, p.name, pin) == {}
    p.write_text('{"target":"forged"}')
    with pytest.raises(ValueError):
        api.authenticated(tmp_path, p.name, pin)


def test_all_seeds_shapes(api):
    assert len(set(api.MODES)) == 8
    assert {row[0] for row in api.MODES} == {"11", "73"}


def test_audit_cannot_swap_or_omit_frozen_inputs(api):
    from scripts import verify_horizon as v

    cases = {"one": {"reference": {"version": "first"}}, "two": {"version": "new"}}
    prior = {"one": {"version": "first"}}
    first = {"two": {"version": "new"}}
    assert v.development(cases, prior, first, ["two"]) == {"one": cases["one"]}
    for bad in (
        {"two": {}},
        {"one": cases["one"]},
        {**cases, "other": {}},
        {**cases, "one": {"reference": {"version": "different"}}},
    ):
        with pytest.raises(ValueError):
            v.development(bad, prior, first, ["two"])


def test_inventory_shows_unselected_and_displacement(api):
    from scripts import compare_horizon as cli

    old = {"edges": {}, "changes": [], "witnesses": {}, "decisions": {}}
    case = dict(
        labels={"x": "affected", "y": "uncertain", "z": "unaffected"},
        direct=[],
        changes=[],
        diagnostics={},
        decisions={},
        coverage="open",
        assistance=[],
        audits={},
        orders={"atlas": ["x", "y"], "ranking": ["z", "x"]},
        categories={
            "atlas": {"x": "resolved", "y": "conservative"},
            "ranking": {"z": "lookup", "x": "resolved"},
        },
        reference={"reference": old, "invalid": {}, "decisions": {}},
        repository="r",
        population="dev",
    )
    rows = cli.examine(case, "atlas", "ranking", "unchanged", "1")
    assert rows["rows"]["x"]["status"] == "displaced"
    assert rows["rows"]["x"]["after"]["full_rank"] == 2
    assert rows["rows"]["y"]["status"] == "withheld"
    assert rows["rows"]["z"]["status"] == "added"
    assert rows["comparison"]["affected_lost"] == ["x"]


def test_two_incompatible_module_paths_are_unavailable_even_in_one_revision(api):
    from types import SimpleNamespace as Shape

    left = Shape(files={"lib/a.py": "", "lib/a/__init__.py": ""})
    right = Shape(files={"lib/a/__init__.py": ""})
    assert api.inputs.layout(Shape(base=left, head=right)) == {
        "base": [["lib.a", "lib/a.py", "lib/a/__init__.py"]]
    }
    assert api.inputs.layout(Shape(base=right, head=right)) == {}


def test_measurement_failure_is_neither_an_empty_queue_nor_a_replacement(api):
    from scripts import verify_horizon as verifier

    failures = {"k": {"duplicate_modules": {"base": [["pkg", "pkg.py", "pkg/__init__.py"]]}}}
    blob = {"unavailable": failures}
    verifier.check_failures(blob, blob, failures, {"other"})
    for values in (
        (blob, blob, {}, set()),
        (blob, blob, failures, {"k"}),
        (blob, {"unavailable": {}}, failures, set()),
    ):
        with pytest.raises(ValueError):
            verifier.check_failures(*values)


def test_independent_review_detects_in_class_private_alias(api):
    from scripts import review_horizon as review

    assert review.private("class T:\n def f(self): __role = 1") == [[2, "__role"]]
    assert not review.private("class T:\n def __init__(self): self.label = 2")
    result = review.reproduce()
    assert result["veto"] and result["alias"] == "_T__role"
    assert result["target"] == "book.py::edited"


def test_additional_vetoes_cannot_be_hidden_by_replaying_a_shared_assumption(api):
    from scripts import review_horizon as review

    assert review.observer()["decision"]["action"] == "remove"
    assert review.child()["decision"]["action"] == "add"
    assert review.fromlist()["frozen"] != review.fromlist()["required"]


def test_fail_closed_and_missing_receipts_are_separate_outcomes(api):
    from scripts import review_horizon as review
    from scripts import verify_horizon as verifier

    assert review.starred()["rejected"]
    assert review.observer(missing=True)["decision"]["action"] == "remove"
    with pytest.raises(ValueError):
        verifier.require_capture({"base": None, "head": None})

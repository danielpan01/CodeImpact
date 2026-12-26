import copy
from pathlib import Path

import pytest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import lifecycle_receipt

    return lifecycle_receipt


def test_exclusive_preserves_first_bytes(tmp_path, api):
    path = tmp_path / "one.json"
    api.exclusive(path, dict(value=1))
    original = path.read_bytes()
    with pytest.raises(FileExistsError):
        api.exclusive(path, dict(value=2))
    assert path.read_bytes() == original


def test_no_forged_uncertain_removal(api):
    witness = {"kind": "conservative", "path_revision": "both"}
    old = {"witnesses": {"x": witness}}
    case = {
        "orders": {arm: [] for arm in api.m.ARMS},
        "labels": {"x": "uncertain"},
        "direct": [],
        "prior": old,
        "lifecycle": {},
        "witnesses": {},
        "withheld": {"x": witness},
    }
    with pytest.raises(ValueError):
        api.validate_case(copy.deepcopy(case))


@pytest.mark.parametrize("selected", [True, False])
def test_witness_needs_a_record_or_an_unchanged_precise_path(api, selected):
    proof = {"kind": "resolved", "score": 6, "evidence_path": ["x", "f"]}
    case = {
        "orders": {arm: ["x"] for arm in api.m.ARMS},
        "labels": {"x": "affected"},
        "direct": [],
        "prior": {"witnesses": {"x": proof} if selected else {}},
        "lifecycle": {},
        "witnesses": {"x": proof | {"evidence_path": ["x", "g"]}},
        "withheld": {},
    }
    with pytest.raises(ValueError):
        api.validate_case(case)


def test_fan_in_change_alone_preserves_prior_operation_category(api):
    proof = {"kind": "resolved", "path_revision": "both", "score": 6}
    case = dict(
        orders={"combined": ["x"]},
        witnesses={"x": proof | {"score": 7}},
        lifecycle={},
        edges={},
        prior=dict(
            orders={"combined": ["x"]},
            edges={},
            semantic={},
            witnesses={"x": proof},
            inherited_operations=["x"],
        ),
    )
    assert api.m.category(case, "combined", "x") == "prior operation"

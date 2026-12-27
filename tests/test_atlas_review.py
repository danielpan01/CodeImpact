"""Release veto outside the frozen Atlas v1 experiment. No target code runs."""

from pathlib import Path

import pytest


@pytest.fixture
def review(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import review_atlas

    return review_atlas


def test_verified_exclusion_is_unsafe(review):
    # Pin the sealed defect. The supplemental release assessment must reject it.
    finding = review.reproduce()
    assert finding["prior"]["kind"] == "conservative"
    assert finding["prior"]["path_revision"] == "both"
    assert finding["prior"]["evidence_path"][-1] == "market/apps.py::<module>"
    assert finding["accepted_exclusion"] and finding["veto"]
    for side in ("base", "head"):
        assert finding["claimed_bindings"][side] == ["market/compute.py::apps"]
        assert finding["source"][side]["collisions"] == ["apps"]


@pytest.mark.parametrize("unsafe", [set(), {"base"}, {"head"}, {"base", "head"}])
def test_either_side_blocks_release(review, unsafe):
    pair = review.example()
    for side in {"base", "head"} - unsafe:
        files = getattr(pair, side).files
        files["market/compute.py"] = files["market/compute.py"].replace("apps", "size")
        files["tests/test_volume.py"] = (
            files["tests/test_volume.py"]
            .replace("apps as count", "size as count")
            .replace("entry.submit(1)(2), 11", "entry([1]), 1")
        )
    result = review.inspect_pair(pair, review.TEST, review.TARGET)
    assert {side for side, facts in result.items() if facts["collisions"]} == unsafe


def test_missing_and_wildcard_imports_block_audit(review):
    pair = review.example()
    for bad in ("", "from market import *"):
        pair.head.files["tests/test_volume.py"] = bad
        with pytest.raises(ValueError, match="import"):
            review.inspect_pair(pair, review.TEST, review.TARGET)


def test_reject_detached_source(review, monkeypatch):
    from scripts import atlas_inputs

    pair = review.example()
    cases = {
        "example": {
            "decisions": {
                review.TEST: {
                    "action": "exclude",
                    "kind": "isolation",
                    "before": {"target": review.TARGET},
                    "after": {"target": review.TARGET},
                },
            },
            "inputs_sha256": "0" * 64,
        }
    }
    monkeypatch.setattr(atlas_inputs, "iter_pairs", lambda: [("example", pair)])
    with pytest.raises(ValueError, match="source"):
        review.recorded(cases)


def test_read_authenticated_snapshot_without_cohort_replay(review, monkeypatch):
    from scripts import atlas_inputs

    monkeypatch.setattr(atlas_inputs, "iter_pairs", lambda: pytest.fail("unexpected replay"))
    (pair,) = list(review.pairs_for({"life_hashing"}))
    cid, src = pair
    assert cid == "life_hashing"
    assert review.canonical_hash(src.model_dump(mode="json")) == (
        "18c343b348dbe771c6232c4e0fc0664b285268609265dc418b7afdf3aef37e67"
    )
    sid = "tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_catches"
    result = review.inspect_pair(src, sid, "paprika/oo.py::equals_and_hashcode.__hash__")
    for side in ("base", "head"):
        assert result[side]["imported"] == ["catch", "silent_catch"]
        assert result[side]["collisions"] == []

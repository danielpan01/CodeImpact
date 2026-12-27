from pathlib import Path

import pytest


@pytest.fixture
def diagnostic(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import atlas_diagnostic

    return atlas_diagnostic


def test_alternate_path_is_not_erased_by_a_shorter_explanation(diagnostic):
    view = {
        "edges": {
            "a": ["s", "call", "b", [[1]], []],
            "b": ["b", "call", "c", [[1]], [[1]]],
            "c": ["s", "call", "u", [], [[1]]],
        },
        "changes": [{"symbol": "c"}, {"symbol": "u"}],
    }
    result = diagnostic.routes(view, ["s"])["s"]
    assert result["base"]["targets"] == ["c"]
    assert result["head"]["targets"] == ["u"]


def test_separate_populations_and_direct_filter(diagnostic):
    labels = {"a": "affected", "b": "unaffected", "c": "affected"}
    row = dict(
        orders={"combined": ["a", "b"]},
        categories={"combined": {"a": "direct", "b": "conservative"}},
        direct=["a"],
        labels=labels,
    )
    counts = diagnostic.counts({"case": row})
    assert counts["unchanged"]["1"]["fp"] == 1
    assert counts["whole_head"]["1"]["fp"] == 0
    assert counts["whole_head"]["all"]["fn"] == 1

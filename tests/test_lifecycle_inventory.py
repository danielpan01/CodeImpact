from pathlib import Path


def test_overlap_does_not_multiply_observations(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_inventory import inventory

    case = dict(
        repository="team/site",
        labels={"a": "affected", "b": "uncertain", "c": "unaffected"},
        direct=[],
        witnesses={
            s: dict(kind="conservative", reason="module", evidence_path=[s, "m"]) for s in "bc"
        },
        orders={"combined": ["c", "b"]},
        edges={},
        changes=[],
        semantic={},
        revisions={},
    )
    result = inventory({"item": case})
    assert result["total"] == 3
    assert result["counts"]["missing dependency"] == dict(tests=1, repositories=1, cases=1)
    assert result["cases"]["item"]["rows"]["a"]["witness"] is None
    assert result["cases"]["item"]["rows"]["b"]["issue"] == "uncertain"


def test_alternates_preserve_direction_and_independent_sides(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_inventory import alternatives

    edges = {
        "1": ["test", "call", "one", [[1]], [[1]]],
        "2": ["one", "call", "test", [[1]], [[1]]],
        "3": ["test", "import", "two", [], [[2]]],
        "4": ["two", "call", "removed", [[3]], []],
        "5": ["one", "call", "removed", [[3]], []],
    }
    c = {"edges": edges, "changes": [{"symbol": "removed"}]}
    trace = alternatives(c, ["test"])
    assert trace["test"]["base"]["targets"] == ["removed"]
    assert trace["test"]["head"]["targets"] == []
    assert trace["test"]["head"]["edges"] == ["1", "2", "3"]
    assert trace["test"]["base"]["edges"] == ["1", "2", "5"]
    assert not trace["test"]["head"]["incomplete"]

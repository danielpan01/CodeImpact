"""Pin the search and keep a hypothetical query separate from a test assertion."""

import hashlib
import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def screen(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.search_export_readers")


def test_pinned_search_and_unmeasured_result(screen):
    result = screen.replay()
    raw = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
    assert hashlib.sha256(raw).hexdigest() == (
        "6b7d8f975cd7ca646222ed165844618e5045103cbcd5e8e5e3bddb8da47fa0c5"
    )
    assert (result["repositories"], result["test_file_count"], result["first_parent_pairs"]) == (
        32,
        905,
        653,
    )
    assert result["status"] == "unmeasured"
    assert result["selected"] is result["full"] is result["production_only"] is None
    assert result["runtime_outcomes"] is None and result["engines_run"] == []
    assert result["other_assertions"] == {"ordered_equality": 2, "other": 4}
    assert result["exclusions_by_input"] == {
        "no_common_reader": 9,
        "non_package": 1,
        "stable_membership": 2,
    }
    for reader in result["readers"]:
        for item in reader["inputs"]:
            if reader["operator"] == "not in":
                assert item["member_at_start"] is False
                assert item["predicate_at_start"] is True
                assert item["transitions"] == []
            else:
                (transition,) = item["transitions"]
                assert transition["predicate_if_queried"] == [False, True]
                assert transition["reader_present"] == [False, True]
                assert transition["assertion_expression"] == [None, True]


@pytest.mark.parametrize("name", ["PROTOCOL.md", "roster.json", "search.json"])
def test_detect_tampering(screen, tmp_path, name):
    for path in screen.PINS:
        (tmp_path / path).write_bytes(
            (screen.DATA / path).read_bytes() + (b" " if path == name else b"")
        )
    with pytest.raises(ValueError, match="drift"):
        screen.replay(tmp_path)


@pytest.mark.parametrize("operator", ["in", "not in"])
def test_changed_answer_with_common_reader_stops_exhaustion(screen, operator):
    site = {
        "predicate": operator,
        "trace": {
            "predicate": operator,
            "assertion": "direct",
            "package": "package/__init__.py",
            "inputs": ["kept", "changed"],
            "test_history": [{"index": 0, "blob": "unchanged"}],
            "export_history": [
                {"index": 0, "blob": "after", "present": ["kept", "changed"]},
                {"index": 1, "blob": "before", "present": ["kept"]},
            ],
        },
    }
    with pytest.raises(ValueError, match="unchanged reader"):
        screen.outcomes(["head", "base"], site)


def test_literal_loop_and_import_scope(screen):
    data = b"""def test_exports():
    import tools.widgets as w
    for name in ("small","large"):
        assert name in w.__all__, name
"""
    (site,) = screen.sites("test_widgets.py", data)
    reader = screen.literal_reader(data, site)
    assert reader["inputs"] == ["small", "large"]
    assert (reader["import"], reader["import_line"]) == ("tools.widgets", 2)
    assert reader["input_line"] == 3
    with pytest.raises(ValueError, match="Nonliteral"):
        screen.literal_reader(data.replace(b'"large"', b"unknown"), site)


def test_fixture_input_and_alias_survive_first_screen(screen):
    data = b"""from widgets import __all__ as exports
@pytest.fixture(params=("a","b"))
def name(request):
    return request.param

def test_read(name):
    assert name not in exports
    assert exports == ["b","c"]
    assert "in __all__" in output
"""
    membership, ordered = screen.sites("test_reader.py", data)
    assert (membership["line"], membership["operand"], membership["predicate"]) == (
        7,
        "name",
        "not in",
    )
    assert ordered["predicate"] == "ordered_equality"


def test_nested_predicate_is_not_the_enclosing_assertion(screen):
    data = b"""import widgets
def test_read():
    assert ("a" in widgets.__all__) is False
"""
    (site,) = screen.sites("test_reader.py", data)
    assert site["predicate"] == "in"
    with pytest.raises(ValueError, match="Enclosing assertion"):
        screen.literal_reader(data, site)


def test_export_mutation_requires_review(screen, monkeypatch):
    test = b"""import pkg
def test_read():
    assert "x" in pkg.__all__
"""
    (site,) = screen.sites("test_api.py", test)

    def objects(repo, refs):
        if refs[0].endswith("test_api.py"):
            return [("test", test)]
        return [("init", b'__all__=["x"]\n__all__.clear()')]

    monkeypatch.setattr(screen, "objects", objects)
    with pytest.raises(ValueError, match="additional export"):
        screen.trace(None, ["head"], site, "pkg/__init__.py")


@pytest.mark.parametrize("indices", [[1], [0, 0], [0, 3], [0, 2, 1]])
def test_invalid_file_history(screen, indices):
    with pytest.raises(ValueError, match="history"):
        screen.expand([{"index": i} for i in indices], 3)

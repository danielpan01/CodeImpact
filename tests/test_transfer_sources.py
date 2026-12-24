"""Check source-only selection independently from the recommendation replay."""

import copy
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def search(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.transfer_sources")


@pytest.fixture
def example(search):
    root = search.DATA / "group-a"
    key = "aiohttp_methods"
    return (
        search.budget.read(root, key + ".json"),
        search.budget.read(root, "labels.json")["fresh"][key],
    )


def test_labels_and_bypass(search):
    result = search.verify("a")
    assert (result["pairs"], result["leads"], result["reviewed"]) == (298, 11, 9)
    assert result["selected"] == ["aiohttp_methods"]
    assert result["labels"] == {"affected": 34}
    assert not result["unclassified"]
    (item,) = search.inputs("a", {"policy": search.budget.CURRENT_POLICY})
    assert sum(record["direct_edit"] for record in item[3].values()) == 1
    # The invalid URL skips the retry decision, but reaches the changed options constructor.
    assert item[3]["tests/test_client.py::test_pass_bad_urls"]["label"] == "affected"


@pytest.mark.parametrize("group", ["a", "b"])
def test_duplicate_within_or_across_groups(search, group, tmp_path, monkeypatch):
    primary = search.projects("a")[0]["repository"]
    second = search.projects(group)[1]["repository"]
    text = (search.DATA / "PROTOCOL.md").read_text()
    (tmp_path / "PROTOCOL.md").write_text(text.replace(second, primary.upper()))
    monkeypatch.setattr(search, "DATA", tmp_path)
    with pytest.raises(ValueError, match="Duplicate"):
        search.projects("a")


def test_changed_search_order(search):
    ledger = search.budget.read(search.DATA / "group-a", "search.json")
    ledger["repositories"].reverse()
    with pytest.raises(ValueError, match="order"):
        search.check_search("a", ledger)
    ledger["repositories"].reverse()
    ledger["repositories"][0]["pairs"].reverse()
    with pytest.raises(ValueError, match="order"):
        search.check_search("a", ledger)


def test_tampering(search, example):
    case, records = example
    del records[next(iter(records))]
    with pytest.raises(ValueError, match="Incomplete head"):
        search.budget.validate_inputs(case, records, {"policy": search.budget.CURRENT_POLICY})
    case["revisions"]["base"]["receipt"]["commit"]["message"] += "!"
    with pytest.raises(ValueError, match="provenance"):
        search.budget.validate_inputs(case, records, {"policy": search.budget.CURRENT_POLICY})


def test_changed_label_content(search, monkeypatch):
    original = search.budget.file_hash
    monkeypatch.setattr(
        search.budget, "file_hash", lambda p: "0" * 64 if p.name == "labels.json" else original(p)
    )
    with pytest.raises(ValueError, match="freeze drift"):
        search.verify("a")


def test_missing_or_changed_bypass(search, example):
    case, records = example
    trace = case["trace"]
    records[trace["bypass"]["test"]]["direct_edit"] = True
    with pytest.raises(ValueError, match="Changed or missing"):
        search.check_trace(case, records)
    del trace["bypass"]
    with pytest.raises(ValueError, match="Missing separate bypass"):
        search.check_trace(case, records)


@pytest.mark.parametrize("side", ["base", "head"])
def test_invalid_or_unedited_operation(search, example, side):
    case, records = example
    row = case["trace"]["affected"]
    row[side][1:] = [0, 1]
    with pytest.raises(ValueError, match="operation range"):
        search.check_trace(case, records)
    row["head"][1:] = row["base"][1:] = [89, 90]
    with pytest.raises(ValueError, match="Unchanged operation"):
        search.check_trace(case, records)


def test_shared_implementation_with_different_history(search, example):
    case, _ = example
    clone = copy.deepcopy(case)
    for rev in clone["revisions"].values():
        rev["receipt"]["commit"]["sha"] = "0" * 40
    with pytest.raises(ValueError, match="Shared retry implementation"):
        search.distinct_providers([case, clone])

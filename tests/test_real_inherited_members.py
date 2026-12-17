"""Traitlets transfer uses frozen sources, independent revisions and actual graph edges."""

import ast
import shutil
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_real_inherited_members")


def test_reversed_pair_does_not_credit_a_module_import_as_a_member_read(gate):
    result = gate.replay(reverse=True)
    assert result["engines"]["predecessor"] == result["engines"]["merged"]
    (report,) = result["reports"].values()
    assert report["member_reads"] == {"before": [], "after": []}
    assert report["unchanged"]["ranks"] == {gate.READER: 35, gate.SIBLING: 1}
    assert report["whole_head"]["ranks"] == {gate.READER: 36, gate.SIBLING: 2, gate.ADDED: 1}
    for sid, score, kinds, sites in (
        (gate.READER, 40, ["module", "import"], [[340, 33], [340, 33]]),
        (gate.SIBLING, 50, ["module"], [[498], [499]]),
    ):
        row = report["witnesses"][sid]
        assert (row["score"], row["path_revision"], row["kind"]) == (score, "both", "conservative")
        path = [report["evidence_edges"][key] for key in row["evidence_edges"]]
        assert [e["kind"] for e in path] == kinds
        assert [
            [e[rev][0]["location"]["line"] for e in path] for rev in ("before", "after")
        ] == sites
    assert report["witnesses"][gate.ADDED]["kind"] == "direct"
    for scope, total, hits in (("unchanged", 40, [0, 2, 2, 2]), ("whole_head", 41, [1, 2, 3, 3])):
        view = report[scope]
        assert view["uncapped"]["precision"] == gate.budget.ratio(total, total + 76)
        assert view["uncapped"]["recall"] == gate.budget.ratio(total, total)
        assert view["uncapped"]["counts"]["uncertain_selected"] == 8
        for k, n in zip(gate.budget.BUDGETS, hits, strict=True):
            row = view["budgets"][str(k)]
            assert row["precision"] == gate.budget.ratio(n, k)
            assert row["recall"] == gate.budget.ratio(n, total)
            assert gate.READER in row["missed_affected"]
            assert result["changes"][scope][str(k)] == {"entered": [], "displaced": []}


def test_source_screen_distinguishes_member_edits_from_overrides_and_body_changes(gate):
    screen = gate.search

    def tree(method, child="pass", enumerate_call="walk(Leaf)"):
        source = f"""from inspect import getmembers as walk
class Parent:
    {method}
class Branch(Parent): pass
class Leaf(Branch):
    {child}
def test_see(): {enumerate_call}
def test_other(): pass
"""
        return screen.Tree(
            {"test.py": (source, len(source))}, {"test.py": screen.describe(ast.parse(source))}
        )

    a, b = tree("pass"), tree("def extra(self): return 1")
    assert screen.screen(a, b)["head_sites"] == ["test.py:7:getmembers"]
    assert ["test.py::Parent.extra", "added", "test.py::Leaf"] in screen.screen(a, b)["leads"]
    assert ["test.py::Parent.extra", "removed", "test.py::Leaf"] in screen.screen(b, a)["leads"]
    assert screen.screen(b, tree("def extra(self): return 2"))["reason"] == "no_member_delta"
    assert screen.screen(a, tree("extra=1", enumerate_call="pass"))["reason"] == "no_enumeration"
    assert not any(
        row[2].endswith("::Leaf") for row in screen.screen(a, tree("extra=1", "extra=2"))["leads"]
    )


def test_order_first_eligible_stop_and_prior_exclusions(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    selected = gate.check_search(ledger)
    assert sum(len(repo.get("pairs", [])) for repo in ledger["repositories"]) == 1217
    assert selected["head"] == "43f6761f43317c79c5d05a4bfdea0a014d086a36"
    ledger["repositories"][-1]["pairs"] = []
    with pytest.raises(ValueError, match="past selection"):
        gate.check_search(ledger)
    del ledger["repositories"][-1]["pairs"]
    pair = ledger["repositories"][0]["pairs"][2]
    original = pair["head"]
    pair["head"] = selected["head"]
    with pytest.raises(ValueError, match="order drift"):
        gate.check_search(ledger)
    pair["head"] = original
    ledger["exclusions"].popitem()
    with pytest.raises(ValueError, match="earlier lead"):
        gate.check_search(ledger)


@pytest.mark.parametrize(
    "filename",
    ["case.json", "COPYING.md", "labels.json", "search.json", "freeze.json", "first-result.json"],
)
def test_receipt_or_input_tampering_fails_closed(gate, monkeypatch, tmp_path, filename):
    for item in gate.DATA.iterdir():
        if item.is_file():
            shutil.copyfile(item, tmp_path / item.name)
    monkeypatch.setattr(gate, "DATA", tmp_path)
    with (tmp_path / filename).open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="drift"):
        gate.replay()


def test_wrong_engine_and_different_evidence_under_one_digest(gate):
    freeze = gate.budget.read(gate.DATA, "freeze.json")
    freeze["engines"]["predecessor"] = freeze["engines"]["merged"]
    with pytest.raises(ValueError, match="identity drift"):
        gate.check_engines(freeze)
    records = gate.budget.read(gate.DATA, "labels.json")["records"]
    receipt = gate.budget.read(gate.DATA, "first-result.json")
    (old,) = receipt["reports"].values()
    witnesses = old["witnesses"]
    new = old | {"witnesses": witnesses | {gate.READER: witnesses[gate.READER] | {"score": 99}}}
    with pytest.raises(ValueError, match="Conflicting results"):
        gate.comparison({"predecessor": old, "merged": new}, records)

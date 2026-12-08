"""Fresh real source, first-pair selection and the unchanged fixed-budget universe."""

import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def bench(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_real_fresh_method")


def test_first_eligible_pair_and_complete_production_only_capture(bench):
    ledger = bench.budget.read(bench.DATA, "search.json")
    (repo,) = ledger["repositories"]
    assert len(repo["pairs"]) == 32 and repo["repository"] == ledger["repository_order"][0]
    assert all(r["screen"] != "one method body" for r in repo["pairs"][:-1])
    pair = repo["pairs"][-1]
    case = bench.budget.read(bench.DATA, "case.json")
    assert pair["head"] == ledger["selected_head"]
    for side in ("base", "head"):
        assert case["revisions"][side]["receipt"]["commit"]["sha"] == pair[side]
        assert pair[side + "_sites"] == {
            "bracex/__init__.py": [{"receiver": "ExpandBrace", "line": 56, "end": 56}]
        }
        assert len(case["discovery"][side]["discovered_ids"]) == 17
    assert pair["other_python"] == [] and pair["production"] == ["bracex/__init__.py"]


def test_structural_screen_preserves_signatures_and_flags_immediate_receivers(bench):
    screen = import_module("scripts.search_fresh_methods")
    old = b"class A:\n def f(self):\n  return 1\n"
    new = old.replace(b"return 1", b"return 2")
    assert screen.isolated(old, new)[1]["method"] == "f"
    for extra in (b"\ninit()\n", b"\nclass A: pass\n"):
        assert screen.isolated(old, new + extra)[1] is None
    assert screen.isolated(old, new.replace(b"(self)", b"(self, n)"))[1] is None
    assert screen.sites(b"def work(x):\n return model.A(x).f()\n", "f") == [
        {"line": 2, "end": 2, "receiver": "model.A"}
    ]
    assert not screen.sites(b"def work(x): return x.f()", "f")


def test_budget_membership_and_typed_misses(bench):
    result = bench.replay(reverse=True)["engines"]
    assert result["merged"] == result["predecessor"]
    rows = result["merged"]["witnesses"]
    labels = bench.budget.read(bench.DATA, "labels.json")
    assert set(rows) == {sid for sid, r in labels.items() if r["label"] == "affected"}
    assert len(rows) == 13
    for k in bench.budget.BUDGETS:
        lists = result["merged"]["budgets"][str(k)]
        assert lists["combined"]["picks"] == sorted(rows)[:k]
        assert lists["combined"]["missed_affected"] == sorted(rows)[k:]
        assert lists["conservative"] == lists["combined"]
        assert lists["resolved"]["missed_affected"] == sorted(rows)
    assert all(row["score"] == 40 and row["path_revision"] == "both" for row in rows.values())


def test_incomplete_sources_labels_and_tampered_measurement(bench, tmp_path):
    case = bench.budget.read(bench.DATA, "case.json")
    labels = bench.budget.read(bench.DATA, "labels.json")
    settings = bench.budget.read(bench.DATA, "freeze.json")["settings"]
    with pytest.raises(ValueError, match="Incomplete head labels"):
        bench.budget.validate_inputs(case, {}, settings)
    del case["inputs"]["head"]["files"]["tests/test_versions.py"]
    with pytest.raises(ValueError):
        bench.budget.validate_inputs(case, labels, settings)
    (tmp_path / "first-result.json").write_text(json.dumps({}))
    with pytest.raises(ValueError, match="First result drift"):
        bench.replay(tmp_path)

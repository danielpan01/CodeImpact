"""Separate a source trace from a retained inherited-member read in a tie."""

import json
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_inherited_read_ties")


def test_reversed_first_measurement(gate):
    report = gate.replay(reverse=True)
    assert report["independent_review"] == "pending" and report["unreviewed"] == 0
    for scope, offset in [("unchanged", 0), ("whole_head", 25)]:
        view = report[scope]
        assert view["uncapped"]["counts"] == dict(
            tp=135 + offset, fp=2, fn=0, tn=0, uncertain_selected=1, uncertain_unselected=0
        )
        assert view["first_evidence_loss"] is None
        assert view["first_source_loss"] == 39 + offset
        assert sorted(view["bypass_ranks"].values()) == [29 + offset, 37 + offset]
        for sid, r in view["readers"].items():
            rank = (41 if "ancestors" in sid else 61) + offset
            assert r["rank"] == rank and r["score"] == 50
            assert r["cause"] == "missing_read_evidence" and not r["graph_read_sites"]
            assert len(r["higher"]) == 25 + offset
            assert len(r["test_helper_calls_ahead"]) == 23
            assert len(r["direct_edits_ahead"]) == offset
            assert r["source_loss_budgets"] == [rank - 2, rank - 1]
            assert set(r["cutoffs"].values()) == {"higher_scores"}
        for k, stats in view["budgets"].items():
            assert stats["precision"] == gate.budget.ratio(int(k), int(k))
            assert stats["recall"] == gate.budget.ratio(int(k), 135 + offset)
            assert len(stats["missed_affected"]) == 135 + offset - int(k)
            assert not stats["unreviewed_picks"] and not stats["uncertain_picks"]
            assert len(stats["direct_picks"]) == (max(0, min(int(k) - 3, 5)) if offset else 0)


@pytest.fixture
def example():
    spec = dict(target="lib.py::Base.attr", base=8, head=9, operation=5)
    rows, edges = {}, {}
    for name in ["reader", "z_last", "edit", "b_bypass", "a_bypass"]:
        direct = name == "edit"
        sid = "test.py::" + name
        read = name == "reader"
        dst = spec["target"] if read else "lib.py::<module>"
        rows[sid] = dict(
            kind="direct" if direct else "conservative",
            score=90 if direct else 50,
            path_revision="both",
            evidence_path=[sid] if direct else [sid, dst],
            evidence_edges=[] if direct else [name],
        )
        if not direct:
            edges[name] = dict(
                source=sid,
                target=dst,
                kind="import" if name == "a_bypass" else "module",
                revision="both",
            )
            for side, line in [("before", 8), ("after", 9)]:
                edges[name][side] = [
                    dict(
                        location=dict(path="test.py", line=line, end_line=line),
                        target_location=dict(path="lib.py", line=3, end_line=6),
                    )
                ]
    return spec, dict(witnesses=rows, evidence_edges=edges)


def diagnose(gate, example):
    spec, graph = example
    labels = {s: "unaffected" if "bypass" in s else "affected" for s in graph["witnesses"]}
    order = gate.competition(labels, graph["witnesses"])["ranked_ids"]
    bypasses = [s for s in labels if labels[s] == "unaffected"]
    return gate.diagnose("test.py::reader", spec, order, graph, bypasses)


def test_equal_bypasses_only_count_when_decisive(gate, example):
    row = diagnose(gate, example)
    assert row["tied_bypasses"] == ["test.py::a_bypass", "test.py::b_bypass"]
    assert row["first_evidence_loss"] == 2
    assert row["source_loss_budgets"] == [2, 3]
    assert row["graph_read_sites"] == {"reader": ["before", "after"]}
    assert row["cutoffs"] == {
        "1": "higher_scores",
        "3": "equal_bypasses",
        "5": "selected",
        "10": "selected",
    }


@pytest.mark.parametrize("change", ["site", "target", "kind", "not_retained", "range"])
def test_source_proof_cannot_substitute_for_analyzer_evidence(gate, example, change):
    _, graph = example
    edge = graph["evidence_edges"]["reader"]
    if change == "site":
        for rev in ("before", "after"):
            edge[rev][0]["location"]["line"] = 1
    elif change == "target":
        edge["target"] = "lib.py::<module>"
    elif change == "kind":
        edge["kind"] = "call"
    elif change == "range":
        for rev in ("before", "after"):
            edge[rev][0]["target_location"]["end_line"] = 4
    else:
        graph["witnesses"]["test.py::reader"]["evidence_edges"] = ["a_bypass"]
    row = diagnose(gate, example)
    assert row["first_source_loss"] == 2
    assert row["cause"] == "missing_read_evidence" and row["first_evidence_loss"] is None


def test_mixed_path_and_independent_witness_do_not_count(gate, example):
    _, graph = example
    graph["witnesses"]["test.py::a_bypass"]["path_revision"] = "mixed"
    graph["evidence_edges"]["b_bypass"]["kind"] = "call"
    row = diagnose(gate, example)
    assert not row["tied_bypasses"]
    assert row["first_source_loss"] is row["first_evidence_loss"] is None
    assert row["cutoffs"]["3"] == "other_ties"
    del graph["witnesses"]["test.py::reader"]
    assert diagnose(gate, example)["cause"] == "unselected"


@pytest.mark.parametrize(
    "name",
    [
        "first-result.json",
        "freeze.json",
        "case.json",
        "labels.json",
        "search.json",
        "trace.json",
        "LICENSE",
        "PROTOCOL.md",
    ],
)
def test_tampering_fails_closed(gate, tmp_path, name):
    for path in gate.DATA.iterdir():
        if path.is_file():
            (tmp_path / path.name).write_bytes(
                path.read_bytes() + (b" " if path.name == name else b"")
            )
    with pytest.raises(ValueError, match="[Dd]rift"):
        gate.replay(tmp_path)


def test_changed_analysis_fails_even_with_pinned_receipt(gate, monkeypatch):
    result = json.loads((gate.DATA / "first-result.json").read_bytes())
    result["witnesses"]["tests/test_node.py::test_parent"]["score"] += 1
    monkeypatch.setattr(gate, "capture", lambda *_: (None, result))
    with pytest.raises(ValueError, match="ranking or evidence drift"):
        gate.replay()


def test_screen_reports_changed_property_but_skips_ordinary_method(gate):
    import ast

    search = gate.search
    prior = import_module("scripts.search_inherited_members")
    details = {}

    def tree(version, decorator):
        code = f"class A:\n {decorator}\n def attr(self): return {version}\nclass B(A): pass"
        modules = {"lib.py": ast.parse(code), "test_a.py": ast.parse("def test_read(): B().attr")}
        files = {p: (p + str(version), 0) for p in modules}
        details.update({files[p][0]: search.describe(t) for p, t in modules.items()})
        return search.Tree(files, {p: prior.describe(t) for p, t in modules.items()})

    assert search.screen(tree(1, ""), tree(2, ""), details)["reason"] == "no_eligible_member_edit"
    result = search.screen(tree(1, "@property"), tree(2, "@property"), details)
    assert result["leads"] == [["lib.py::A.attr", "lib.py::B"]]

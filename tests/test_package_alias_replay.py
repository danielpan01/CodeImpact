"""Pin source selection, negative controls and the absence of a fresh transfer."""

from collections import Counter
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_package_alias")


def test_no_credit_for_a_rejected_lead_or_projection(gate):
    result = gate.replay(reverse=True)
    cases = result["cases"]
    assert len(cases) == 80 and result["transfer"] == "unmeasured"
    assert result["decision"] == dict(
        fresh_false_positives_removed={},
        resource_failures=[],
        preservation_failures={},
        promotion_supported=False,
    )
    assert len(cases["humanize_private"]["retained"]) == 43
    assert cases["humanize_private"]["population"] == "boundary"
    assert cases["humanize_private"]["whole_head"]["both"]["uncapped"]["tp"] == 12
    assert len(cases["termcolor_rgb"]["whole_head"]["both"]["uncertain_selected"]) == 5
    assert all(not c["lost_protected"] for c in cases.values())
    reader = "tests/test_error.py::TestError.test_module_name"
    assigned = cases["tomli_module"]
    assert assigned["retained"][6] == reader
    assert assigned["witnesses"][reader]["evidence_path"][-1] == "src/tomli/__init__.py::<module>"
    trace = cases["tomli_load"]
    assert not trace["retained"] and len(trace["removed"]) == 13
    assert Counter(x["calls"][0]["member"] for x in trace["proof"].values()) == {
        "loads": 10,
        "load": 2,
        "TOMLDecodeError": 1,
    }
    for sid, p in trace["proof"].items():
        witness = trace["witnesses"][sid]
        assert witness["kind"] == "conservative" and witness["path_revision"] == "both"
        for side, key in [("before", "BinaryIO"), ("after", "IO")]:
            assert p[side]["names"] == [key] and p[side]["assignment"] == [11, 11]
            assert len(p[side]["siblings"]) == 3
            for link in p[side]["siblings"]:
                e = trace["evidence_edges"][link["edge"]]
                assert e[side] and e["source"] == link["source"] + "::<module>"
                assert e["target"] == link["target"] + "::<module>"


def test_no_silent_search_extension(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    ledger["selected"].append("humanize_private")
    with pytest.raises(ValueError, match="Search scope drift"):
        gate.search.verify_search(ledger)
    ledger["selected"].clear()
    ledger["manual_exclusions"].popitem()
    with pytest.raises(ValueError, match="Unreviewed lead"):
        gate.search.verify_search(ledger)


def test_resource_budget_is_recomputed(gate):
    cases = gate.budget.read(gate.DATA, "resources.json")["cases"]
    for sample in cases["tomli_load"]["samples"]["candidate"]:
        sample["ns"] *= 2
    cases["traitlets"]["samples"]["candidate"][0]["peak"] += 50 * 2**20
    assert not any(v["passed"] for v in gate.assess(cases).values())


def test_single_pass_and_no_parse_on_large_input(gate, monkeypatch):
    candidate = gate.candidate
    old = gate.analyzer.analyze
    calls = []

    def count(*args, **kwargs):
        calls.append(1)
        return old(*args, **kwargs)

    monkeypatch.setattr(gate.analyzer, "analyze", count)
    q, _ = gate.examples()["ordinary"]
    assert not candidate.analyze(q).recommendations
    for side in (q.base, q.head):
        side.files.update({f"unrelated{i}.py": "" for i in range(20)})
    monkeypatch.setattr(candidate, "bridge_binding", lambda *args: pytest.fail("Late rejection"))
    assert candidate.analyze(q).recommendations
    assert len(calls) == 2

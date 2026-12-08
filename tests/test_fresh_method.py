"""Revision-local dispatch on an immediately constructed, source-defined receiver."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze, build_index
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

DATA = Path(__file__).resolve().parents[1] / "datasets/fresh-method-budget-v1"
HELPER = "reader.py::read"
CLASS = "reader.py::Reader"
TARGET = CLASS + ".scan"
TEST = "test_reader.py::test_read"


def pair(name):
    return AnalysisRequest.model_validate(json.loads((DATA / "pairs.json").read_bytes())[name])


def test_positive_keeps_construction_and_resolves_outer_call():
    request = pair("plain")
    report = analyze(request)
    validate_report(request, report)
    edges = {(e.source, e.target): e for e in report.edges}
    assert edges[HELPER, CLASS].revision == "both"
    edge = edges[HELPER, TARGET]
    assert edge.kind == "call" and edge.revision == "both"
    for evidence in (edge.before, edge.after):
        assert len(evidence) == 1
        assert evidence[0].location.line == evidence[0].location.end_line == 10
        assert evidence[0].target_location.line == 5
    (rec,) = report.recommendations
    assert rec.evidence_path == [TEST, HELPER, TARGET]
    assert rec.path_revision == "both"


@pytest.mark.parametrize("name", ["instance_shadow", "replacement", "ambiguous", "opaque"])
def test_unsupported_lookup_keeps_fallback(name):
    request = pair(name)
    for side in (request.base, request.head):
        assert (HELPER, TARGET, "call") not in build_index(side).edges
    report = analyze(request)
    assert [r.reason for r in report.recommendations] == ["Conservative module/import dependency"]


@pytest.mark.parametrize("side,revision", [("base", "after"), ("head", "before")])
def test_revision_local_method_path(side, revision):
    request = pair("plain")
    snapshot = getattr(request, side)
    snapshot.files["reader.py"] = "import opaque\n" + snapshot.files["reader.py"]
    report = analyze(request)
    validate_report(request, report)
    rec = next(r for r in report.recommendations if r.symbol == TEST)
    assert rec.evidence_path == [TEST, HELPER, TARGET] and rec.path_revision == revision


def test_split_revisions_cannot_supply_a_call_path():
    request = pair("plain")
    request.head.files["reader.py"] = "import opaque\n" + request.head.files["reader.py"]
    request.base.files["test_reader.py"] = request.base.files["test_reader.py"].replace(
        'assert read() == "record"', 'assert marker() == "ready"'
    )
    report = analyze(request)
    validate_report(request, report)
    assert all(r.evidence_path != [TEST, HELPER, TARGET] for r in report.recommendations)
    assert [(r.reason, r.path_revision) for r in report.recommendations if r.symbol == TEST] == [
        ("Test itself changed", "both")
    ]


def test_renamed_class_and_independent_witness():
    request = pair("plain")
    for side in (request.base, request.head):
        for path, source in side.files.items():
            side.files[path] = source.replace("Reader", "Packet").replace("scan", "decode")
        side.files["test_reader.py"] = side.files["test_reader.py"].replace(
            'assert read() == "record"', 'assert marker() == "ready"\n    assert read() == "record"'
        )
    request.head.files["reader.py"] = request.head.files["reader.py"].replace('"ready"', '"done"')
    report = analyze(request)
    validate_report(request, report)
    assert any(e.source == HELPER and e.target == "reader.py::Packet.decode" for e in report.edges)
    assert all(r.evidence_path[-1] == "reader.py::marker" for r in report.recommendations)


def test_pinned_measurements_change_only_the_plain_witness(monkeypatch):
    from importlib import import_module

    monkeypatch.syspath_prepend(str(DATA.parents[1]))
    bench = import_module("scripts.evaluate_fresh_method_budget")
    old = bench.measure(bench.fixture_stream_analyzer)
    new = bench.measure(bench.analyzer, reverse=True)
    assert old == bench.budget.read(DATA, "first-result.json")
    assert new == bench.budget.read(DATA, "successor.json")
    assert {k for k in old if old[k] != new[k]} == {"plain"}
    old_edges = {edge["id"]: edge for edge in old["plain"]["edges"]}
    new_edges = {edge["id"]: edge for edge in new["plain"]["edges"]}
    assert all(new_edges.get(key) == edge for key, edge in old_edges.items())
    assert len(new_edges) == len(old_edges) + 1
    for k in ("1", "3", "5", "10"):
        before, after = (row["plain"]["budgets"][k] for row in (old, new))
        assert before["combined"] == after["combined"]
        assert before["resolved"]["missed_affected"] == [TEST]
        assert after["resolved"]["picks"] == [TEST]


def test_uncaptured_initialization_of_an_unparseable_module_declines():
    request = pair("plain")
    for side in (request.base, request.head):
        side.files["setup_module.py"] = "broken("
        assert (HELPER, TARGET, "call") not in build_index(side).edges

"""A package fallback needs two independent proofs before exclusion."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact import analyzer
from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return (
        import_module("scripts.postponed_imports"),
        import_module("scripts.postponed_controls").examples(),
    )


def compare(engine, pair):
    old = analyzer.analyze(pair)
    new = engine.analyze(pair)
    validate_report(pair, new)
    assert old.edges == new.edges and old.changes == new.changes
    assert old.removed == new.removed and old.nodes == new.nodes
    assert len(new.impacted) == new.stats["impacted"]
    assert len(new.recommendations) == new.stats["recommended_tests"]
    assert old.recommendations
    return old, new


@pytest.mark.parametrize("case", ["ordinary", "sibling", "renamed", "from_alias", "optional"])
def test_ordinary_caller_with_no_metadata_use(study, case):
    engine, examples = study
    old, new = compare(engine, examples[case][0])
    assert old.recommendations[0].path_revision == "both"
    assert not new.recommendations and "test_api.py::test_call" not in new.impacted


def test_metadata_readers_keep_their_actual_witness(study):
    engine, examples = study
    old, new = compare(engine, examples["mixed"][0])
    readers = [r for r in old.recommendations if not r.symbol.endswith("::test_call")]
    assert len(readers) == 6 and readers == new.recommendations
    assert all(r.path_revision == "both" and r.reason.startswith("Conservative") for r in readers)


@pytest.mark.parametrize(
    "case",
    [
        "independent_reader",
        "client_export",
        "same_line",
        "other_client",
        "alias_shadow",
        "inspect_alias",
        "private_alias",
        "package_shadow",
        "mixed_import",
        "external_alias",
        "internal_alias",
        "wildcard_child",
        "rebound_builtin",
        "shadow_typing",
        "src_shadow",
        "collision",
        "setup",
        "rebound",
        "star",
        "star_typing",
        "dynamic",
        "hook",
        "runtime",
        "self_read",
        "export_binding",
        "alias",
        "direct",
        "wildcard",
        "runtime_use",
        "mode",
        "effect",
        "default",
        "decorator",
        "class_effect",
        "class_reader",
        "string_hint",
        "initializer_consumer",
        "package_alias",
        "changed_export",
        "helper",
        "dynamic_read",
        "opaque",
        "companion",
        "deleted",
        "direct_edit",
        "before_only",
        "after_only",
        "before_rebind",
        "after_rebind",
        "broken",
        "bound",
    ],
)
def test_conservative_boundary_and_independent_paths(study, case):
    engine, examples = study
    old, new = compare(engine, examples[case][0])
    assert old.recommendations == new.recommendations
    row = new.recommendations[0]
    if case == "direct_edit":
        assert row.distance == 0
    if case == "deleted":
        assert "kit/codec.py::other" in new.removed
    if case in {"before_only", "after_only"}:
        assert row.path_revision == ("after" if case == "before_only" else "before")


def test_development_cases(study):
    engine, _ = study
    real = import_module("scripts.search_annotation_impact")
    for pair, _, records in real.inputs():
        old, new = compare(engine, pair)
        if pair.label == "tomli_io":
            assert len(old.recommendations) == 22
            assert all(r.distance == 3 and r.score == 30 for r in old.recommendations)
            assert not new.recommendations
        else:
            assert old.recommendations == new.recommendations
            selected = {r.symbol for r in new.recommendations}
            assert all(s in selected for s, r in records.items() if r["label"] != "unaffected")


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("hop", [0, 1, 2])
def test_no_borrowed_evidence(study, side, hop):
    engine, examples = study
    request = examples["ordinary"][0]
    report = analyzer.analyze(request)
    (row,) = report.recommendations
    edges = {e.id: e for e in report.edges}
    assert row.symbol in engine.exclusions(request, report)
    getattr(edges[row.evidence_edges[hop]], side).clear()
    assert not engine.exclusions(request, report)

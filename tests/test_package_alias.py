"""Both revisions must justify every hop through a test namespace."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact import analyzer
from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return (
        import_module("scripts.package_alias"),
        import_module("scripts.test_alias_controls"),
        import_module("scripts.postponed_holdout"),
    )


def compare(engine, pair, settings):
    old = analyzer.analyze(pair, **settings)
    new = engine.analyze(pair, **settings)
    validate_report(pair, new)
    assert old.edges == new.edges and old.nodes == new.nodes and old.removed == new.removed
    assert old.changes == new.changes
    assert new.stats["impacted"] == len(new.impacted)
    assert new.stats["recommended_tests"] == len(new.recommendations)
    return old, new


@pytest.mark.parametrize(
    "case",
    [
        "ordinary",
        "renamed",
        "alias",
        "different_type",
        "readers",
        "method_shadow",
        "annotation_string",
    ],
)
def test_alias_readers(study, case):
    engine, controls, source = study
    pair, labels = controls.examples()[case]
    old, new = compare(engine, pair, source.settings())
    assert {r.symbol for r in old.recommendations} == labels.keys()
    assert [
        r for r in old.recommendations if labels[r.symbol] != "unaffected"
    ] == new.recommendations


def test_no_uncertain_exclusion(study):
    engine, controls, source = study
    settings = source.settings()
    for key, (pair, labels) in controls.examples().items():
        if "unaffected" in labels.values():
            continue
        old, new = compare(engine, pair, settings)
        assert old.recommendations and new.recommendations == old.recommendations, key
        assert all(
            s in {w.symbol for w in new.recommendations}
            for s, r in labels.items()
            if r == "affected"
        ), key
        if key in {"only_assignment", "changed_assignment"}:
            reader = next(r for r in new.recommendations if r.symbol.endswith(".test_module_name"))
            assert reader.evidence_path[-1] == controls.PACKAGE + "::<module>"


def test_tomli_and_changed_module_name(study):
    engine, _, source = study
    opts = source.settings()
    pair, records = source.fresh(opts)
    old, new = compare(engine, pair, opts)
    assert set(records) == {r.symbol for r in old.recommendations}
    assert len(records) == 13 and all(
        r.distance == 4 and r.score == 20 for r in old.recommendations
    )
    assert not new.recommendations
    path = "src/tomli/__init__.py"
    pair.head.files[path] = pair.head.files[path].replace("= __name__", '= "changed"')
    old, new = compare(engine, pair, opts)
    assert old.recommendations == new.recommendations
    row = next(r for r in new.recommendations if r.symbol.endswith(".test_module_name"))
    assert row.evidence_path[-1] == path + "::<module>"


@pytest.mark.parametrize("side", ["before", "after"])
def test_no_stitching(study, side):
    engine, controls, source = study
    pair = controls.examples()["ordinary"][0]
    report = analyzer.analyze(pair, **source.settings())
    assert len(engine.exclusions(pair, report)) == 3
    for edge in report.edges:
        if edge.kind != "import" and not edge.source.endswith(".test_read"):
            continue
        saved = getattr(edge, side)
        setattr(edge, side, [])
        assert not any(s.endswith(".test_read") for s in engine.exclusions(pair, report)), edge
        setattr(edge, side, saved)


def test_previous_source_protections(study):
    engine, _, _ = study
    for q, opts, records in import_module("scripts.search_annotation_impact").inputs():
        old, new = compare(engine, q, opts)
        assert old.recommendations == new.recommendations
        assert all(
            s in {w.symbol for w in new.recommendations}
            for s, r in records.items()
            if r["label"] != "unaffected"
        )

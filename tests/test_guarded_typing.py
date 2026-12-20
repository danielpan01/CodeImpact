"""Regressions for a private call with a moved typing binding."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact import analyzer
from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return (
        import_module("scripts.guarded_typing"),
        import_module("scripts.guarded_controls"),
        import_module("scripts.search_package_alias"),
    )


def compare(study, pair):
    candidate, _, source = study
    opts = source.settings()
    old = analyzer.analyze(pair, **opts)
    new = candidate.analyze(pair, **opts)
    validate_report(pair, new)
    assert old.edges == new.edges and old.nodes == new.nodes and old.changes == new.changes
    assert old.changed == new.changed and old.removed == new.removed
    assert new.stats["impacted"] == len(new.impacted)
    assert new.stats["recommended_tests"] == len(new.recommendations)
    return old.recommendations, new.recommendations


@pytest.mark.parametrize("case", ["ordinary", "standard", "direct", "readers"])
def test_only_unobserved(study, case):
    q, labels = study[1].examples()[case]
    old, new = compare(study, q)
    assert {r.symbol for r in old} == labels.keys()
    assert new == [r for r in old if labels[r.symbol] != "unaffected"]


def test_real_change_wins(study):
    q, _ = study[1].examples()["mixed"]
    old, new = compare(study, q)
    assert old[0].evidence_path[-1] == "clockwork.py::_step"
    assert new[0].evidence_path[-1] == "clockwork.py::extra"
    assert new[0].path_revision == "both" and new[0].score == old[0].score == 81


def test_no_incomplete_proofs(study):
    for case, (pair, _) in study[1].examples().items():
        if case not in {"ordinary", "standard", "direct", "readers", "mixed"}:
            old, new = compare(study, pair)
            assert old == new and new, case


def test_do_not_borrow_evidence(study):
    engine, controls, _ = study
    q, _ = controls.examples()["ordinary"]
    report = analyzer.analyze(q)
    edge = next(e for e in report.edges if e.id == report.recommendations[0].evidence_edges[0])
    for side in ("before", "after"):
        partial = report.model_copy(deep=True)
        setattr(next(e for e in partial.edges if e.id == edge.id), side, [])
        assert not engine.refinements(q, partial)


def test_humanize_independent_module_path(study):
    s = study[2]
    q, labels = s.boundary(s.settings())
    old, new = compare(study, q)
    first = old[0]
    assert first.symbol == "tests/test_time.py::test_date_and_delta" and first.score == 83
    retained = new[17]
    assert retained.symbol == first.symbol and retained.score == 40
    assert retained.evidence_path == [*first.evidence_path, "src/humanize/time.py::<module>"]
    assert retained.path_revision == "both"
    assert old[1:] == [r for r in new if r.symbol != first.symbol]
    assert sum(labels[r.symbol]["label"] == "affected" for r in new) == 12


@pytest.mark.parametrize(
    "path,edit",
    [
        ("src/humanize/time.py", "from typing import Any\n"),
        ("tests/test_time.py", "import inspect\nsaved = inspect.signature(time._date_and_delta)\n"),
        ("src/humanize/i18n.py", "from .time import _date_and_delta as read\n"),
        ("src/humanize/number.py", "import instrumentation\n"),
        ("src/humanize/__init__.py", "time = object()\n"),
        ("src/humanize/time.py", "def other(): return _date_and_delta.__annotations__\n"),
    ],
)
def test_package_unknowns(study, path, edit):
    engine, _, source = study
    opts = source.settings()
    pair, _ = source.boundary(opts)
    pair.head.files[path] += edit
    if path.startswith("tests"):
        pair.base.files[path] += edit
    report = analyzer.analyze(pair, **opts)
    assert not engine.refinements(pair, report)

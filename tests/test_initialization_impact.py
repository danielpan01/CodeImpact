"""Direct state dependencies and conservative fallback paths in both revisions."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return tuple(
        import_module("scripts." + module)
        for module in [
            "initialization_impact",
            "initialization_controls",
            "guarded_typing",
            "search_package_alias",
        ]
    )


def compare(study, pair):
    new, _, old, source = study
    settings = source.settings()
    before = old.analyze(pair, **settings)
    after = new.analyze(pair, **settings)
    validate_report(pair, after)
    assert before.nodes == after.nodes and before.edges == after.edges
    assert before.changed == after.changed and before.removed == after.removed
    assert len(after.impacted) == after.stats["impacted"]
    return [{r.symbol: r for r in report.recommendations} for report in (before, after)]


@pytest.mark.parametrize("case", ["inert", "reverse", "namespace", "import_cache"])
def test_isolated_call_only(study, case):
    controls = study[1]
    pair, labels = controls.examples()[case]
    before, after = compare(study, pair)
    assert before.keys() == labels.keys()
    assert before[controls.ORDINARY].evidence_path == [
        controls.ORDINARY,
        "labels.py::read",
        "labels.py::<module>",
    ]
    assert after == {s: w for s, w in before.items() if s != controls.ORDINARY}


def test_no_state_or_unknown_effect_lost(study):
    controls = study[1]
    for case, (pair, labels) in controls.examples().items():
        if "unaffected" not in labels.values():
            a, b = compare(study, pair)
            assert a == b and b, case
            if case == "format":
                assert b[controls.ORDINARY].evidence_path[-1] == "labels.py::render"


@pytest.mark.parametrize("side", ["before", "after"])
def test_incomplete_proof(study, side):
    candidate, controls, previous, _ = study
    pair, _ = controls.examples()["inert"]
    report = previous.analyze(pair)
    assert controls.ORDINARY in candidate.refinements(pair, report)
    for eid in report.recommendations[0].evidence_edges:
        broken = report.model_copy(deep=True)
        setattr(next(e for e in broken.edges if e.id == eid), side, [])
        assert not candidate.refinements(pair, broken)


def test_locale_and_formatter_paths(study):
    _, controls, _, source = study
    q, records = source.boundary(source.settings())
    old, new = compare(study, q)
    assert old.keys() == new.keys()
    for sid in controls.LOCALES + controls.FORMATTERS:
        assert old[sid].score == 40 and old[sid].evidence_path[1:] == [
            "src/humanize/i18n.py::activate",
            "src/humanize/i18n.py::<module>",
        ]
    for sid in controls.LOCALES:
        assert new[sid].score == 30 and new[sid].path_revision == "both"
        assert new[sid].evidence_path == [
            sid,
            "tests/test_i18n.py::<module>",
            "src/humanize/__init__.py::<module>",
            "src/humanize/time.py::<module>",
        ]
    affected = {s for s, r in records.items() if r["label"] == "affected"}
    assert len(affected) == 12 and all(new[s] == old[s] for s in affected)


def test_projections(study):
    _, controls, _, source = study
    q, records = source.boundary(source.settings())
    (guard, _), (rest, _) = controls.projections(q, records)
    before, after = compare(study, guard)
    assert before.keys() - after.keys() == set(controls.LOCALES + controls.FORMATTERS)
    a, b = compare(study, rest)
    assert a == b


def test_full_companion_proof_requires_both_imports(study):
    engine, controls, prior, source = study
    opts = source.settings()
    q, _ = source.boundary(opts)
    old = prior.analyze(q, **opts)
    proof = engine.refinements(q, old)
    for side in ("before", "after"):
        evidence = proof[controls.LOCALES[0]][0][side]
        for eid in evidence["imports"] + evidence["postponed_dependencies"]:
            broken = old.model_copy(deep=True)
            setattr(next(e for e in broken.edges if e.id == eid), side, [])
            assert controls.LOCALES[0] not in engine.refinements(q, broken)


@pytest.mark.parametrize(
    "path,change",
    [
        ("src/humanize/number.py", "observe_imports()\n"),
        ("src/humanize/__init__.py", "naturaltime = other\n"),
        ("src/humanize/i18n.py", "_CURRENT = local()\n"),
        ("tests/test_i18n.py", "def setup_module(): pass\n"),
        ("src/humanize/time.py", "import typing\ntyping.TYPE_CHECKING = True\n"),
        ("src/humanize/number.py", "import sys\ncache = sys.modules\n"),
    ],
)
def test_setup_uncertainty(study, path, change):
    engine, _, prior, source = study
    opts = source.settings()
    q, _ = source.boundary(opts)
    for snapshot in (q.base, q.head):
        snapshot.files[path] += change
    old = prior.analyze(q, **opts)
    assert not engine.refinements(q, old)


def test_renamed_package(study):
    _, controls, _, source = study
    q, _ = source.boundary(source.settings())
    for snap in (q.base, q.head):
        snap.files = {
            p.replace("humanize", "words"): t.replace("humanize", "words")
            for p, t in snap.files.items()
        }
    a, b = compare(study, q)
    assert set(a) == set(b)
    assert {sid for sid in a if a[sid] != b[sid]} == set(controls.LOCALES)

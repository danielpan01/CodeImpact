"""One closure per wrapper application and one evaluation per invocation."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return [
        import_module("scripts." + name)
        for name in ("retry_cells", "cell_controls", "retry_wrappers", "retry_validation")
    ]


@pytest.mark.parametrize(
    "name,old,new,lookups",
    [
        ("twice", [2, 3], [2, 2], [True, False]),
        ("sync_isolated", [2, 3], [2, 2], [True, False]),
        ("literal", [3, 3], [3, 3], [False, False]),
        ("once", [2], [2], [True]),
        ("pure", [3, 3], [3, 3], [True, False]),
        ("separate", [2, 3], [2, 3], [True, True]),
        ("time", [2, 3], [2, 2], [True, False]),
    ],
)
def test_instance_history(study, name, old, new, lookups):
    mod, c, _, _ = study
    pair, _ = c.examples()[name]
    engine = mod.Experiment()
    report = engine.analyze(pair)
    rec = next(r for r in report.recommendations if r.symbol == c.TEST)
    assert rec.evidence_path == [c.TEST, c.TARGET]
    edge = next(e for e in report.edges if e.id == rec.evidence_edges[0])
    proof = engine.proof[c.TEST]
    for side, counts in [("before", old), ("after", new)]:
        rows = proof[side]["calls"]
        assert [r["attempts"] for r in rows] == counts
        assert [r["evaluated"] for r in rows] == (
            lookups if side == "after" else [name != "literal"] * len(old)
        )
        assert [r["call"][0] for r in rows] == [e.location.line for e in getattr(edge, side)]
        assert len(set(r["instance"] for r in rows)) == (2 if name == "separate" else 1)
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize(
    "name",
    (
        "clock clock_unknown rebound limit_rebound opaque depleted order escape hook too_many "
        "invalid_0 invalid_1 setup_only independent async async_isolated"
    ).split(),
)
def test_preserve(study, name):
    mod, c, parent, _ = study
    pair, _ = c.examples()[name]
    engine = mod.Experiment()
    old = parent.Experiment().analyze(pair)
    report = engine.analyze(pair)
    assert old.recommendations == report.recommendations and old.edges == report.edges
    assert not engine.proof
    if name.startswith("async"):
        for side in ("before", "after"):
            trace = engine.bypasses[c.TEST][side]
            assert trace["storage"] == "local"
            assert [r["attempts"] for r in trace["calls"]] == [2, 3]
    if name == "independent":
        assert report.recommendations[0].evidence_path[-1] == c.CLIENT + "::marker"


def test_pinned(study):
    mod, _, _, v = study
    _, _, pair, labels, _ = next(v.fresh(v.settings()))
    engine = mod.Experiment()
    report = engine.analyze(pair)
    assert sum(labels[r.symbol]["label"] == "affected" for r in report.recommendations) == 50
    for tail, line, other in [("max_tries", 130, 100), ("callable_max_tries", 541, 564)]:
        suffix = "::test_on_exception_" + tail
        sync = engine.proof["tests/test_backoff.py" + suffix]
        coro = engine.bypasses["tests/python35/test_backoff_async.py" + suffix]
        for side, storage in [("before", "local"), ("after", "cell")]:
            assert sync[side]["storage"] == storage
            assert coro[side]["storage"] == "local"
            for item, site in [(sync, line), (coro, other)]:
                (call,) = item[side]["calls"]
                assert call["attempts"] == 3 and call["call"] == [site, site]
                assert call["evaluated"] == tail.startswith("callable")
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("target", ["dispatch", "supplier", "site", "package"])
def test_no_borrowed_edges(study, side, target):
    mod, c, parent, _ = study
    pair, _ = c.examples()["twice"]
    report = parent.Experiment().analyze(pair)
    src, dst = {
        "dispatch": ("attempts/_decorator.py::<module>", "attempts/_sync.py::<module>"),
        "site": (c.TEST, c.TEST + ".run"),
        "package": (c.CLIENT + "::<module>", "attempts/__init__.py::<module>"),
        "supplier": (c.TARGET, "attempts/_common.py::_maybe_call"),
    }[target]
    edge = next(e for e in report.edges if e.source == src and e.target == dst)
    getattr(edge, side).pop()
    assert mod.bilateral(pair, report) == ({}, {})


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "path,old,new",
    [
        ("_decorator", "def decorate(target):", "def decorate(target):\n        opaque()"),
        ("_common", "if callable(f)", "if opaque(f)"),
        ("_sync", "return retry", "return opaque"),
        ("__init__", "__version__", "on_exception"),
        ("_sync", "tries += 1", "tries += 2"),
    ],
)
def test_opaque_revision(study, side, path, old, new):
    mod, c, _, _ = study
    pair, _ = c.examples()["twice"]
    f = getattr(pair, side).files
    path = "attempts/" + path + ".py"
    assert old in f[path]
    f[path] = f[path].replace(old, new)
    engine = mod.Experiment()
    engine.analyze(pair)
    assert not engine.proof


def test_shifted_sites_and_validation(study, monkeypatch):
    from codeimpact import analyzer

    mod, c, _, _ = study
    pair, _ = c.examples()["twice"]
    for path in [c.CLIENT, "attempts/_sync.py"]:
        pair.head.files[path] = "\n\n" + pair.head.files[path]
    original = analyzer.analyze
    calls = []

    def counted(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(analyzer, "analyze", counted)
    engine = mod.Experiment()
    report = engine.analyze(pair)
    assert calls == [1]
    edge = next(e for e in report.edges if e.target == c.TARGET and e.source == c.TEST)
    assert [e.location.line for e in edge.before] == [15, 17]
    assert [e.location.line for e in edge.after] == [17, 19]
    validate_report(pair, report, indexer=engine.build_index)
    edge.after.pop()
    with pytest.raises(ValueError):
        validate_report(pair, report, indexer=engine.build_index)

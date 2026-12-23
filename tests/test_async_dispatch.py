"""An instance call is evidence only when a proved driver reaches the edit."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return [
        import_module("scripts." + name)
        for name in ("async_dispatch", "dispatch_controls", "retry_cells", "cell_validation")
    ]


@pytest.mark.parametrize("key,arguments,timeout", [("marked", ["7"], None), ("direct", ["5"], 2)])
def test_driven(study, key, arguments, timeout):
    mod, c, _, _ = study
    pair, _ = c.examples()[key]
    engine = mod.Experiment(version=(3, 10))
    report = engine.analyze(pair)
    assert report.recommendations[0].evidence_path == [c.TEST, c.TARGET]
    record = engine.proof[c.TEST]
    for side, keyword, status in [
        ("before", True, "invalid_keyword"),
        ("after", False, "accepted"),
    ]:
        row = record[side]
        assert row["arguments"] == arguments
        assert row["timeout"] == timeout
        assert row["loop_keyword"] is keyword
        assert row["binding"] == status
        assert row["partial"] == (["5"] if key == "marked" else [])
        assert row["inner_started"] == (False if keyword else None)
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize(
    "key",
    "constructor ordinary undriven created receiver conditional partial alias "
    "driver timeout flag import opaque independent missing_0 missing_1".split(),
)
def test_conservative(study, key):
    mod, c, parent, _ = study
    pair, _ = c.examples()[key]
    engine = mod.Experiment(version=(3, 10))
    old = parent.Experiment().analyze(pair)
    report = engine.analyze(pair)
    assert not engine.proof
    assert old.edges == report.edges and old.recommendations == report.recommendations
    if key == "independent":
        assert report.recommendations[0].evidence_path == [c.TEST, c.CLIENT + "::marker"]


@pytest.mark.parametrize("version", [(3, 9), None, (3, 11)])
def test_branch(study, version):
    mod, c, parent, _ = study
    pair, _ = c.examples()["marked"]
    engine = mod.Experiment(version=version)
    report = engine.analyze(pair)
    assert report.recommendations == parent.Experiment().analyze(pair).recommendations
    assert not engine.proof
    if version == (3, 9):
        for side in ("before", "after"):
            row = engine.bypasses[c.TEST][side]
            assert row["loop_keyword"] and row["binding"] == "accepted"
        assert row["operation"] == [277, 281]
    else:
        assert not engine.bypasses


def test_riprova(study):
    mod, _, _, v = study
    _, _, pair, labels, _ = next(v.fresh(v.settings()))
    engine = mod.Experiment(version=(3, 10))
    report = engine.analyze(pair)
    assert set(engine.proof) == {s for s, r in labels.items() if r["label"] == "affected"}
    assert [labels[r.symbol]["label"] for r in report.recommendations[:9]] == ["affected"] * 9
    for sid, proof in engine.proof.items():
        for side, op in [("before", [269, 273]), ("after", [272, 275])]:
            row = proof[side]
            assert row["operation"] == op
            assert row["call"][0] in (14, 76, 83, 95, 114, 137, 158, 175, 192)
            if sid.endswith("::test_retry_async"):
                assert row["partial"] == ["4"] and row["arguments"] == ["2"]
                assert row["timeout"] is None and row["call"] == [76, 76]
            if sid.endswith("run_max_timeout"):
                assert row["timeout"] == 0.25
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "path,old,new",
    [
        ("retry.py", "asyncio.iscoroutinefunction(fn)", "unknown(fn)"),
        ("__init__.py", "import AsyncRetrier", "import AsyncRetrier as Other"),
        ("async_retrier.py", "self.timeout = timeout or None", "self.timeout = mystery()"),
        (
            "strategies/constant.py",
            "def reset(self):",
            "def reset(self):\n        raise RuntimeError()",
        ),
        ("constants.py", "import sys", "import sys\nsys=unknown()"),
    ],
)
def test_each_side_required(study, side, path, old, new):
    mod, c, _, _ = study
    pair, _ = c.examples()["marked"]
    files = getattr(pair, side).files
    path = "attempts/" + path
    assert old in files[path]
    files[path] = files[path].replace(old, new)
    engine = mod.Experiment(version=(3, 10))
    engine.analyze(pair)
    assert not engine.proof


@pytest.mark.parametrize("side", ["before", "after"])
def test_missing_import(study, side):
    mod, c, parent, _ = study
    pair, _ = c.examples()["marked"]
    report = parent.Experiment().analyze(pair)
    edge = next(
        e
        for e in report.edges
        if e.source == "attempts/__init__.py::<module>" and e.target == c.PROVIDER + "::<module>"
    )
    getattr(edge, side).clear()
    assert mod.bilateral(pair, report, (3, 10)) == ({}, {})


def test_shifted_driver_and_rebuilt_index(study, monkeypatch):
    from codeimpact import analyzer

    mod, c, _, _ = study
    pair, _ = c.examples()["marked"]
    for path in (c.CLIENT, c.PROVIDER):
        pair.head.files[path] = "\n\n" + pair.head.files[path]
    engine = mod.Experiment(version=(3, 10))
    calls = []
    original = analyzer.analyze

    def count(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(analyzer, "analyze", count)
    report = engine.analyze(pair)
    assert calls == [1]
    edge = next(e for e in report.edges if e.source == c.TEST and e.target == c.TARGET)
    assert [e.location.line for e in edge.before + edge.after] == [15, 17]
    assert [e.target_location.line for e in edge.before + edge.after] == [240, 244]
    assert not any("Unresolved call wrapped:" in w for w in report.warnings)
    validate_report(pair, report, indexer=engine.build_index)
    edge.after.clear()
    with pytest.raises(ValueError):
        validate_report(pair, report, indexer=engine.build_index)

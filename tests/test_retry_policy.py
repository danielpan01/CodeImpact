"""A policy call can fail before a result exists."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return [
        import_module("scripts." + name)
        for name in ("retry_policy", "policy_controls", "async_dispatch", "dispatch_validation")
    ]


@pytest.mark.parametrize("case", ["tuple", "coroutine", "custom", "raises", "arity"])
def test_outcome(study, case):
    mod, c, _, _ = study
    pair, _ = c.examples()[case]
    engine = mod.Experiment(version=(3, 10))
    report = engine.analyze(pair)
    rec = report.recommendations[0]
    assert rec.evidence_path == [c.TEST, c.WRAPPER, c.TARGET]
    assert rec.score == 71 and rec.path_revision == "both"
    for side, modern in [("before", False), ("after", True)]:
        row = engine.proof[c.TEST][side]
        assert row["outcome"] == case
        ops = row["operations"]
        assert ops["invoke"] == ([122, 122] if modern else [120, 120])
        if case in ("raises", "arity"):
            assert set(ops) == {"invoke"} and row["pair"] is None
            continue
        assert ("inspect" in ops) is modern
        assert ("await" in ops) is (modern and case != "tuple")
        assert ("unpack" in ops) is True
        assert row["unpacked"] is (modern or case == "tuple")
        assert row["pair"] == ([True, 0.5] if row["unpacked"] else None)
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize(
    "case",
    [
        "success",
        "lookup",
        "ambiguous",
        "opaque",
        "unknown_failure",
        "undriven",
        "rebound",
        "ambiguous_await",
        "shadow",
        "context",
        "inspect",
        "independent",
        "direct",
        "missing_0",
        "missing_1",
    ],
)
def test_preserved(study, case):
    mod, c, old, _ = study
    pair, _ = c.examples()[case]
    prior = old.Experiment(version=(3, 10)).analyze(pair)
    engine = mod.Experiment(version=(3, 10))
    report = engine.analyze(pair)
    assert not engine.proof
    assert prior.recommendations == report.recommendations and prior.edges == report.edges
    if case in ("success", "lookup"):
        for side in ("before", "after"):
            row = engine.bypasses[c.TEST][side]
            assert row["outcome"] == case and row["operations"] == {}
    if case == "independent":
        assert report.recommendations[0].evidence_path == [c.TEST, c.CLIENT + "::marker"]
    if case == "direct":
        assert report.recommendations[0].evidence_path == [c.TEST]


def test_source_pair(study):
    mod, _, _, v = study
    opts = v.settings()
    _, _, pair, records, meta = next(v.fresh(opts))
    engine = mod.Experiment(meta, version=(3, 10))
    report = engine.analyze(pair, **opts)
    rows = [r.symbol for r in report.recommendations]
    assert rows[0].endswith("::test_simple") and not report.recommendations[0].evidence_edges
    assert all(records[s]["label"] == "affected" for s in rows[:6])
    prefix = "test/test_aioretry.py::test_"
    for side, line, site in [("before", 120, 203), ("after", 122, 242)]:
        row = engine.proof[prefix + "abandon"][side]
        assert row["call"] == [site, site] and row["pair"] == [False, 0.1]
        assert row["operations"]["invoke"] == [line, line] and "await" not in row["operations"]
        bad = engine.proof[prefix + "retry_policy_raises"][side]
        assert bad["outcome"] == "arity" and bad["operations"] == {"invoke": [line, line]}
        for key in ("error_usage", "success"):
            assert not engine.bypasses[prefix + key][side]["operations"]
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "path,old,new",
    [
        ("retry.py", "return wrapped", "return unknown"),
        ("retry.py", "RetryInfo(1,", "RetryInfo(2,"),
        ("retry.py", "return await fn(", "return await other("),
        ("retry.py", "get_method(retry_policy,", "get_method(unknown,"),
        ("__init__.py", "    retry,", "    retry as other,"),
    ],
)
def test_each_revision(study, side, path, old, new):
    mod, c, _, _ = study
    pair, _ = c.examples()["tuple"]
    files = getattr(pair, side).files
    p = "again/" + path
    assert old in files[p]
    files[p] = files[p].replace(old, new)
    engine = mod.Experiment()
    engine.analyze(pair)
    assert not engine.proof


@pytest.mark.parametrize("side", ["before", "after"])
def test_missing_graph_site(study, side):
    mod, c, old, _ = study
    pair, _ = c.examples()["tuple"]
    report = old.Experiment(version=(3, 10)).analyze(pair)
    edge = next(e for e in report.edges if e.source == c.WRAPPER and e.target == c.TARGET)
    getattr(edge, side).clear()
    assert mod.bilateral(pair, report) == ({}, {})


def test_shadowed_custom_type(study):
    mod, c, _, _ = study
    pair, _ = c.examples()["custom"]
    for snap in (pair.base, pair.head):
        snap.files[c.CLIENT] = snap.files[c.CLIENT].replace("work", "Decision")
    engine = mod.Experiment()
    engine.analyze(pair)
    assert not engine.proof


def test_shifted_and_corrupt_sites(study, monkeypatch):
    from codeimpact import analyzer

    mod, c, _, _ = study
    pair, _ = c.examples()["custom"]
    for path in (c.CLIENT, c.LIB):
        pair.head.files[path] = "\n\n" + pair.head.files[path]
    engine = mod.Experiment()
    original = analyzer.analyze
    calls = []

    def once(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(analyzer, "analyze", once)
    report = engine.analyze(pair)
    assert calls == [1]
    edge = next(e for e in report.edges if e.source == c.TEST and e.target == c.WRAPPER)
    assert edge.before[0].location.line + 2 == edge.after[0].location.line
    assert engine.proof[c.TEST]["after"]["operations"] == {
        "invoke": [124, 124],
        "inspect": [128, 128],
        "await": [127, 127],
        "unpack": [126, 130],
    }
    validate_report(pair, report, indexer=engine.build_index)
    edge.after.clear()
    with pytest.raises(ValueError):
        validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("case", ["custom", "coroutine"])
def test_body_needs_await(study, case):
    mod, c, _, _ = study
    pair, _ = c.examples()[case]
    engine = mod.Experiment()
    engine.analyze(pair)
    result = engine.proof[c.TEST]
    source = "await_return" if case == "custom" else "return"
    assert source not in result["before"]["source"]
    assert source in result["after"]["source"]
    assert result["before"]["pair"] is None
    result["after"]["operations"]["inspect"] = [1, 1]
    from scripts.postponed_imports import Unsupported

    with pytest.raises(Unsupported):
        engine.build_index(pair.head)


@pytest.mark.parametrize("side", ["base", "head"])
def test_uncertain_global_policy(study, side):
    mod, c, _, _ = study
    pair, _ = c.examples()["tuple"]
    for snapshot in (pair.base, pair.head):
        snapshot.files[c.CLIENT] = c.client("", prefix=c.TUPLE + "\n")
    engine = mod.Experiment()
    engine.analyze(pair)
    assert engine.proof[c.TEST]["before"]["binding"] == "module"
    snapshot = getattr(pair, side)
    snapshot.files[c.CLIENT] = snapshot.files[c.CLIENT].replace("True, 0.5", "unknown()")
    engine.analyze(pair)
    assert not engine.proof

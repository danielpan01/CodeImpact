"""Precision must follow the specific returned callable on each side."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return tuple(
        import_module("scripts." + name)
        for name in ("retry_wrappers", "retry_controls", "returned_wrappers", "wrapper_validation")
    )


@pytest.mark.parametrize(
    "case,kind,events",
    [
        ("limit", "sync", ["wait", "wait", "giveup"]),
        ("async", "async", ["wait", "wait", "giveup"]),
        ("early", "setup", ["wait", "success"]),
        ("setup", "setup", []),
        ("bound", "sync", ["wait"] * 7 + ["giveup"]),
        ("decision_only", "sync", ["wait", "wait", "giveup"]),
        ("false", "sync", ["wait", "wait", "giveup"]),
    ],
)
def test_proven(study, case, kind, events):
    candidate, c, _, _ = study
    pair, _ = c.examples()[case]
    engine = candidate.Experiment()
    report = engine.analyze(pair)
    target = {"sync": c.SYNCHRONOUS, "async": c.ASYNCHRONOUS, "setup": c.FACTORY}[kind]
    row = next(r for r in report.recommendations if r.symbol == c.TEST)
    assert row.evidence_path == [c.TEST, target]
    proof = engine.proof[c.TEST]
    for side in ("before", "after"):
        x = proof[side]
        assert [e["action"] for e in x["steps"]] == events
        assert x["stage"] == ("setup" if kind == "setup" else "decision")
        assert x["call"] == (x["factory"] if kind == "setup" else x["invocation"])
        if case == "false":
            assert x["result"] == ("raise" if side == "before" else "return None")
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize(
    "case",
    (
        "unknown opaque unbounded timeout hook choice rebound decorated shadow "
        "wrong_sleep not_awaited skip_decision broken_old broken_new dispatch_old "
        "dispatch_new independent edited"
    ).split(),
)
def test_preserve(study, case):
    candidate, c, parent, _ = study
    pair, _ = c.examples()[case]
    engine = candidate.Experiment()
    old = parent.Experiment().analyze(pair)
    new = engine.analyze(pair)
    assert (
        new.edges == old.edges and new.recommendations == old.recommendations and not engine.proof
    )
    if case == "independent":
        assert (
            next(r for r in new.recommendations if r.symbol == c.TEST).evidence_path[-1]
            == c.CLIENT + "::companion"
        )


def test_regression(study):
    candidate, _, parent, v = study
    _, _, pair, records, _ = next(v.fresh(v.settings()))
    engine = candidate.Experiment()
    report = engine.analyze(pair)
    old = parent.Experiment().analyze(pair)
    picks = {r.symbol: r for r in report.recommendations}
    assert set(picks) == {r.symbol for r in old.recommendations}
    assert sum(records[k]["label"] == "affected" for k in picks) == 32
    for suffix, line, write in (("", 130, 118), ("_async", 100, 162)):
        prefix = f"tests/test_backoff{suffix}.py::test_on_"
        name = prefix + "exception_max_tries"
        assert picks[name].evidence_path == [
            name,
            f"backoff/_{'async' if suffix else 'sync'}.py::retry_exception.retry",
        ]
        for side in ("before", "after"):
            x = engine.proof[name][side]
            assert x["call"] == [line, line]
            assert x["operation"] == [write, write + (2 if side == "after" else 0)]
            assert [s["action"] for s in x["steps"]] == ["wait", "wait", "giveup"]
            assert x["result"] == "raise"
            for label, end in [
                ("exception", "success"),
                ("exception_constant_iterable", "exhausted"),
            ]:
                item = engine.proof[prefix + label][side]
                assert item["stage"] == "setup" and item["steps"][-1]["action"] == end
        assert (
            prefix + "predicate" not in engine.proof
            and prefix + "exception_giveup" not in engine.proof
        )
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("dependency", ["local", "wait", "dispatch", "package", "helper"])
def test_incomplete_revision(study, side, dependency):
    candidate, c, parent, _ = study
    pair, _ = c.examples()["limit"]
    report = parent.Experiment().analyze(pair)
    src, dst = {
        "local": (c.TEST, c.TEST + ".attempt"),
        "wait": ("retrykit/__init__.py::<module>", "retrykit/_wait_gen.py::<module>"),
        "dispatch": ("retrykit/_decorator.py::<module>", "retrykit/_sync.py::<module>"),
        "package": (c.CLIENT + "::<module>", "retrykit/__init__.py::<module>"),
        "helper": (c.SYNCHRONOUS, "retrykit/_common.py::_next_wait"),
    }[dependency]
    edge = next(e for e in report.edges if e.source == src and e.target == dst)
    getattr(edge, side).clear()
    assert not candidate.bilateral(pair, report)


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "file,old,new",
    [
        ("_common", "logger.log(log_level, msg, *log_args)", "opaque()"),
        ("_wait_gen", "yield a", "yield other()"),
        ("_sync", "return retry", "return opaque"),
        ("_decorator", "lambda e: False", "lambda e: True"),
        ("__init__", "__version__", "on_exception"),
    ],
)
def test_partial_binding(study, side, file, old, new):
    candidate, c, _, _ = study
    pair, _ = c.examples()["limit"]
    files = getattr(pair, side).files
    path = "retrykit/" + file + ".py"
    assert old in files[path]
    files[path] = files[path].replace(old, new)
    engine = candidate.Experiment()
    engine.analyze(pair)
    assert not engine.proof


def test_single_run_and_shifted_evidence(study, monkeypatch):
    from codeimpact import analyzer

    candidate, c, _, _ = study
    pair, _ = c.examples()["limit"]
    for path in [c.CLIENT, "retrykit/_sync.py"]:
        pair.head.files[path] = "\n\n" + pair.head.files[path]
    original = analyzer.analyze
    calls = []

    def counted(*args, **kwargs):
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(analyzer, "analyze", counted)
    engine = candidate.Experiment()
    report = engine.analyze(pair)
    assert calls == [1]
    edge = next(e for e in report.edges if e.target == c.SYNCHRONOUS and e.source == c.TEST)
    assert edge.after[0].location.line == edge.before[0].location.line + 2
    assert edge.after[0].target_location.line == edge.before[0].target_location.line + 2
    validate_report(pair, report, indexer=engine.build_index)
    edge.after[0].location.line -= 2
    with pytest.raises(ValueError):
        validate_report(pair, report, indexer=engine.build_index)

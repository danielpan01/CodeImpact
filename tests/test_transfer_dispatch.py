"""The transfer rule adds only revision-backed, driven paths to policy decisions."""

import ast
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return [
        import_module("scripts." + name)
        for name in (
            "policy_transfer",
            "transfer_controls",
            "retry_policy",
            "dispatch_validation",
        )
    ]


A = ["bound", "left", "right", "alias", "partial"]
B = ["delegate", "async", "custom", "arity", "raises", "short", "guard"]


@pytest.mark.parametrize("case", A + B + ["combined"])
def test_reached(study, case):
    mod, c, _, _ = study
    pair, _ = c.examples()[case]
    engine = mod.Experiment()
    report = engine.analyze(pair)
    rec = report.recommendations[0]
    helper = [] if case in A else [c.CLIENT + "::attempt"]
    assert rec.evidence_path == [c.TEST, *helper, c.old.WRAPPER, c.old.TARGET]
    assert rec.score == (61 if helper else 71) and rec.path_revision == "both"
    for side, snap in [("before", pair.base), ("after", pair.head)]:
        row = engine.proof[c.TEST][side]
        assert row["source_id"] == (helper or [c.TEST])[0]
        ops = row["operations"]
        assert ops["invoke"] == ([120, 120] if side == "before" else [122, 122])
        for file, expected, kind in [
            (row["client"], row["call"], ast.Call),
            (row["provider"], ops["invoke"], ast.Call),
        ]:
            assert any(
                [n.lineno, n.end_lineno] == expected
                for n in ast.walk(ast.parse(snap.files[file]))
                if isinstance(n, kind)
            )
        if case in ("arity", "raises"):
            assert list(ops) == ["invoke"] and row["outcome"] == case
            assert ("raise" in row["source"]) == (case == "raises")
            continue
        assert bool("inspect" in ops) is (side == "after")
        special = case in ("async", "custom")
        assert bool("await" in ops) is (special and side == "after")
        assert "unpack" in ops
        assert row["unpacked"] is (case != "short" and (not special or side == "after"))
        if row["unpacked"]:
            assert row["pair"] == {"left": [True, 1], "right": [False, 2]}.get(case, [True, 0.5])
        else:
            assert row["pair"] is None
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("slices", ["", "a", "b", "ab"])
def test_isolated_contributions(study, slices):
    mod, c, _, _ = study
    for case, required in [("bound", "a"), ("delegate", "b"), ("combined", "ab")]:
        pair, _ = c.examples()[case]
        engine = mod.Experiment(slices=slices)
        engine.analyze(pair)
        assert bool(engine.proof) is (required in slices)


def test_ambiguous_undriven_bound_and_independent(study):
    mod, c, frozen, _ = study
    for case, (pair, _) in c.examples().items():
        if case in A + B + ["combined"]:
            continue
        engine = mod.Experiment()
        report = engine.analyze(pair)
        old = frozen.Experiment().analyze(pair)
        assert not engine.proof, case
        assert old.recommendations == report.recommendations and old.edges == report.edges, case
        if case == "independent":
            assert report.recommendations[0].evidence_path == [c.TEST, c.CLIENT + "::marker"]


def test_historical_paths(study):
    mod, _, _, validation = study
    opts = validation.settings()
    _, _, pair, _, meta = next(validation.fresh(opts))
    engine = mod.Experiment(meta)
    report = engine.analyze(pair, **opts)
    prefix = "test/test_aioretry.py::test_"
    expected = {
        "recursive": (65, [False, 0]),
        "retry_policy_on_exceptions": (233, [False, 0.1]),
        "error_normal_before_retry": (116, [False, 0.0]),
        "error_async_before_retry": (116, [False, 0.0]),
        "before_retry_fails": (187, [False, 0.0]),
    }
    assert set(engine.proof) == {prefix + k for k in expected}
    for test, (line, decision) in expected.items():
        for side, shift in [("before", 0), ("after", 39)]:
            row = engine.proof[prefix + test][side]
            assert row["call"] == [line + shift] * 2
            assert row["pair"] == decision
            assert ("hook" in row["operations"]) == test.endswith(("before_retry", "fails"))
    assert (
        len(
            [
                e
                for e in report.edges
                if e.source.endswith("::run_retry") and e.target.endswith("::retry.wrapper.wrapped")
            ]
        )
        == 1
    )
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("case", ["bound", "delegate"])
@pytest.mark.parametrize("side", ["before", "after"])
def test_independent_revision_edges(study, case, side):
    _, c, frozen, _ = study
    pair, _ = c.examples()[case]
    report = frozen.Experiment().analyze(pair)
    edge = next(
        e
        for e in report.edges
        if e.kind == "call"
        and e.source.endswith((".run", ".work"))
        and e.target == c.old.LIB + "::<module>"
    )
    getattr(edge, side)[0].location.line += 1
    from scripts import transfer_dispatch

    assert transfer_dispatch.bilateral(pair, report, "ab", (3, 10)) == ({}, {})


def test_recheck_after_shift(study):
    mod, c, _, _ = study
    pair, _ = c.examples()["delegate"]
    for path in (c.CLIENT, c.old.LIB):
        pair.head.files[path] = "\n\n" + pair.head.files[path]
    engine = mod.Experiment()
    report = engine.analyze(pair)
    proof = engine.proof[c.TEST]
    assert proof["after"]["call"][0] == proof["before"]["call"][0] + 2
    assert proof["after"]["operations"]["invoke"] == [124, 124]
    validate_report(pair, report, indexer=engine.build_index)
    proof["before"]["operations"]["invoke"] = [1, 1]
    from scripts.postponed_imports import Unsupported

    with pytest.raises(Unsupported):
        engine.build_index(pair.base)


@pytest.mark.parametrize("version", [(3, 9), None])
def test_version_bypass_or_unknown(study, version):
    mod, c, _, _ = study
    pair, _ = c.examples()["guard"]
    engine = mod.Experiment(version=version)
    engine.analyze(pair)
    assert not engine.proof


@pytest.mark.parametrize("value", ["True", "False"])
def test_decision_precedes_hook(study, value):
    mod, c, _, _ = study
    pair, _ = c.examples()["delegate"]
    for snap in (pair.base, pair.head):
        snap.files[c.CLIENT] = (
            snap.files[c.CLIENT]
            .replace("True, 0.5", value + ", 0.5")
            .replace(
                "@retry(decide)",
                "def notify(info):\n        raise KeyError()\n    @retry(decide, notify)",
            )
        )
    engine = mod.Experiment()
    engine.analyze(pair)
    for side in ("before", "after"):
        row = engine.proof[c.TEST][side]
        ops = row["operations"]
        assert ("hook" in ops) == (value == "False")
        assert list(ops)[-1] == ("hook" if value == "False" else "unpack")


def test_bypasses_recorded(study):
    mod, c, _, _ = study
    pair, _ = c.examples()["success"]
    engine = mod.Experiment()
    engine.analyze(pair)
    for side in ("before", "after"):
        row = engine.bypasses[c.TEST][side]
        assert row["outcome"] == "success" and row["operations"] == {}


@pytest.mark.parametrize("side", ["base", "head"])
def test_unsupported_helper_scope(study, side):
    mod, _, _, validation = study
    opts = validation.settings()
    _, _, pair, _, meta = next(validation.fresh(opts))
    files = getattr(pair, side).files
    path = "test/test_aioretry.py"
    files[path] = files[path].replace("from time import monotonic", "# from time import monotonic")
    engine = mod.Experiment(meta)
    engine.analyze(pair, **opts)
    assert not any("test_error_" in sid for sid in engine.proof)


def test_shadowed_bound_policy_inside_helper(study):
    mod, c, _, _ = study
    pair, _ = c.examples()["custom"]
    for snapshot in (pair.base, pair.head):
        snapshot.files[c.CLIENT] = snapshot.files[c.CLIENT].replace("work", "Decision")
    engine = mod.Experiment()
    engine.analyze(pair)
    assert not engine.proof

"""Policy bypasses are valuable even when a different edit keeps the test."""

from copy import deepcopy
from importlib import import_module
from pathlib import Path

import pytest

from codeimpact.evaluate import validate_report


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return [
        import_module("scripts." + name)
        for name in ("transfer_exit_controls", "retry_policy", "policy_transfer", "transfer_exits")
    ]


@pytest.mark.parametrize("case", ["success", "lookup", "closed"])
def test_record_then_withhold(study, case):
    controls, frozen, candidate, exits = study
    pair, _ = controls.examples()[case]
    old = frozen.Experiment().analyze(pair)
    assert old.recommendations[0].evidence_path == [
        controls.TEST,
        controls.TEST + ".work",
        controls.LIB + "::<module>",
    ]
    for withhold in (False, True):
        engine = candidate.Experiment(slices="c", withhold=withhold)
        report = engine.analyze(pair)
        proof = engine.exits[controls.TEST]
        assert proof["withheld"] is withhold
        assert report.recommendations == ([] if withhold else old.recommendations)
        assert report.edges == old.edges
        assert (controls.TEST in report.impacted) is not withhold
        for side in ("before", "after"):
            row = proof[side]
            assert row["outcome"] == case
            assert row["client"] == controls.CLIENT and row["provider"] == controls.LIB
            assert row["call"] == [11, 11]
            assert (
                set(row["operations"])
                == {
                    "success": {"lookup", "attempt"},
                    "lookup": {"lookup", "lookup_failure"},
                    "closed": set(),
                }[case]
            )
        exits.validate(pair, old, report, engine.exits)
        validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize(
    "case",
    [
        "aliases",
        "package",
        "version",
        "registration",
        "setup",
        "deleted",
        "direct",
        "companion",
        "independent",
        "second_call",
        "driven",
        "reassigned",
        "unknown",
        "observer",
        "conftest",
        "over_limit",
        "ambiguous_before",
        "ambiguous_after",
        "closed_before",
        "closed_after",
    ],
)
def test_surviving_evidence(study, case):
    controls, frozen, candidate, exits = study
    pair, _ = controls.examples()[case]
    old = frozen.Experiment().analyze(pair)
    engine = candidate.Experiment(slices="c", withhold=True)
    report = engine.analyze(pair)
    assert report.recommendations == old.recommendations and report.recommendations
    assert old.impacted == report.impacted and old.edges == report.edges
    assert not any(record["withheld"] for record in engine.exits.values())
    if case in ("aliases", "version"):
        assert engine.exits[controls.TEST]["before"]["outcome"] == "success"
    if case == "deleted":
        assert report.removed == [controls.CLIENT + "::marker"]
    if case == "independent":
        assert report.recommendations[0].evidence_path == [
            controls.TEST,
            controls.CLIENT + "::marker",
        ]
    if case in ("ambiguous_before", "ambiguous_after", "closed_before", "closed_after"):
        assert not engine.exits
    exits.validate(pair, old, report, engine.exits)
    validate_report(pair, report, indexer=engine.build_index)


@pytest.mark.parametrize("side", ["before", "after"])
def test_invalidated_proof_cannot_drop_a_path(study, side):
    controls, frozen, candidate, exits = study
    pair, _ = controls.examples()["success"]
    old = frozen.Experiment().analyze(pair)
    engine = candidate.Experiment(slices="c")
    report = engine.analyze(pair)
    proof = deepcopy(engine.exits)
    proof[controls.TEST][side]["operations"]["attempt"] = [1, 1]
    with pytest.raises(ValueError):
        exits.validate(pair, old, report, proof)
    dep = next(e for e in report.edges if e.source == controls.TEST and e.kind == "call")
    getattr(dep, side).clear()
    with pytest.raises(ValueError):
        exits.validate(pair, old, report, engine.exits)


def test_historical_setup_keeps_the_test(study):
    _, frozen, candidate, exits = study
    pinned = import_module("scripts.dispatch_validation")
    opts = pinned.settings()
    _, _, pair, _, meta = next(pinned.fresh(opts))
    old = frozen.Experiment(meta).analyze(pair, **opts)
    engine = candidate.Experiment(meta, slices="c")
    report = engine.analyze(pair, **opts)
    assert report.recommendations == old.recommendations
    assert set(engine.exits) == {
        "test/test_aioretry.py::test_" + s for s in ("success", "error_usage")
    }
    for rec in engine.exits.values():
        assert not rec["withheld"] and rec["reason"]
    exits.validate(pair, old, report, engine.exits)


@pytest.mark.parametrize("side", ["before", "after"])
def test_misdirected_job_preserves_recommendation(study, monkeypatch, side):
    controls, _, candidate, _ = study
    pair, _ = controls.examples()["success"]
    engine = candidate.Experiment(slices="c")
    previous = engine.parent.analyze

    def altered(request, **settings):
        report = previous(request, **settings)
        call = next(
            edge for edge in report.edges if edge.source == controls.TEST and edge.kind == "call"
        )
        getattr(call, side)[0].target_location.end_line += 1
        return report

    monkeypatch.setattr(engine.parent, "analyze", altered)
    report = engine.analyze(pair)
    assert [r.symbol for r in report.recommendations] == [controls.TEST]
    assert not engine.exits

"""Regression pins, negative evidence checks and promotion invariants."""

from copy import deepcopy
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return [
        import_module("scripts." + name)
        for name in (
            "evaluate_policy_transfer",
            "transfer_reference",
            "transfer_replay",
            "transfer_scores",
            "transfer_controls",
            "transfer_validation",
            "transfer_decision",
        )
    ]


def test_frozen_baseline(study, monkeypatch):
    gate, ref, *_ = study
    opts, digest = gate.transfer_corpus.frozen(gate.FREEZE)
    assert opts["reexports"] and digest and gate.transfer_inventory.verify()
    monkeypatch.setitem(ref.PINS, "references.json", "0" * 64)
    with pytest.raises(ValueError, match="Pin drift"):
        ref.settings()


def test_reference_key_and_bytes(study):
    _, ref, _, _, examples, *_ = study
    pair, _ = examples.examples()["alias"]
    options, identity = ref.settings()
    cache = ref.References()

    def entry(arm="policy", p=pair, opts=options, metadata=None, impl=identity):
        return cache.get(arm, p, opts, metadata, impl)[1]

    report = entry()
    assert report is entry()
    assert ref.stable_bytes(report) == ref.stable_bytes(
        ref.References(reuse=False).get("policy", pair, options, None, identity)[1]
    )
    copy = deepcopy(pair)
    copy.head.files[examples.CLIENT] += "\n"
    for changed in (
        entry(p=copy),
        entry(arm="async"),
        entry(opts=options | {"reexports": False}),
        entry(metadata={"base": {}, "head": {}}),
        entry(impl="changed"),
    ):
        assert changed is not report
    assert len(cache.rows) == 6


def test_score_order_unknown_and_direct(study):
    scores = study[3].scores
    labels = dict(b="affected", a="unclassified", c="uncertain")
    row = dict(score=40, kind="conservative")
    with pytest.raises(ValueError, match="unordered"):
        scores(labels, [], dict(b=row, a=row))
    pools = scores(labels, ["b"], dict(a=row, b=row, c=row))
    assert pools["whole_head"]["all"]["precision"]["denominator"] == 1
    view = pools["unchanged"]["3"]
    assert view["unclassified_picks"] == ["a"] and view["uncertain_picks"] == ["c"]
    assert view["precision"]["value"] is None and view["recall"]["value"] is None


@pytest.mark.parametrize("side", ["before", "after"])
def test_independent_span_and_direction_checks(study, side):
    _, ref, _, _, examples, validation, _ = study
    opts, impl = ref.settings()
    pair, _ = examples.examples()["custom"]
    _, prior, _ = ref.References().get("policy", pair, opts, {}, impl)
    engine, current, _ = validation.candidate("successor", pair, opts, {}, prior)
    proof = engine.proof[examples.TEST][side]
    previous = deepcopy(proof)
    proof["operations"]["invoke"] = [1, 1]
    with pytest.raises(ValueError, match="operation range"):
        validation.verify(pair, prior, current, engine)
    engine.proof[examples.TEST][side] = previous
    edge = next(e for e in current.edges if e.id not in {k.id for k in prior.edges})
    edge.source, edge.target = edge.target, edge.source
    with pytest.raises(ValueError, match="direction"):
        validation.verify(pair, prior, current, engine)


def test_no_template_credit_or_aggregate_rescue(study):
    _, ref, _, scores, _, _, release = study
    labels = {"x": "affected", "y": "uncertain", "z": "unaffected"}

    def case(old, new):
        outcomes = {}
        for name, order in (("ref", old), ("candidate", new)):
            witnesses = {s: dict(score=80 - i, kind="resolved") for i, s in enumerate(order)}
            outcomes[name] = dict(
                pools=scores.scores(labels, [], witnesses), proof={}, bypasses={}, exits={}
            )
        return dict(
            labels=labels,
            results=outcomes,
            trace={"affected": {"test": "x"}},
            arms=dict.fromkeys(ref.REFERENCES, "ref") | {"successor": "candidate"},
        )

    rows = {"fresh": case("zy", "xyz"), "old": case("xyz", "xyz")}
    groups = {"a": [], "b": ["fresh"]}
    budget = {"sample": {"passed": True}}
    judge = release.decision
    assert judge(rows, groups, budget)["promote"]
    assert not judge(rows, {"a": ["fresh"], "b": []}, budget)["promote"]
    assert not judge(rows, groups, {"sample": {"passed": False}})["promote"]
    rows["old"] = case("xyz", "zx")
    decision = judge(rows, groups, budget)
    assert decision["affected_losses"] and decision["protected_losses"] and not decision["promote"]
    rows["old"] = case("xyz", "xyz")
    rows["fresh"]["arms"]["policy"] = "candidate"
    assert not judge(rows, groups, budget)["promote"]


def test_first_reports_are_partitioned(study):
    gate, ref, replay, _, _, _, _ = study
    result = gate.first()
    assert len(result["cases"]) == 353
    a = result["cases"]["aiohttp_methods"]
    b = result["cases"]["httpx_retry_sleep"]
    assert len(set(b["arms"].values())) == 1 and set(b["arms"]) == {*ref.REFERENCES, "successor"}
    assert set(a["arms"]) == {*ref.REFERENCES, *gate.ENGINES}
    assert not replay.result(a, "policy")["pools"]["unchanged"]["all"]["picks"]
    assert len(replay.result(a, "successor")["pools"]["unchanged"]["all"]["affected_picks"]) == 6
    assert not result["decision"]["promote"]
    assert not result["decision"]["protected_losses"] and not result["decision"]["affected_losses"]
    assert not result["decision"]["fresh_gains"]


def test_reference_drift_in_fresh_measurement(study):
    import json

    gate = study[0]
    a = json.loads(gate.checked(gate.DATA, "group-a-first.json", gate.A_FIRST))
    gate.references_match(a)
    a["cases"]["aiohttp_methods"]["arms"]["shipped"] = "substituted"
    with pytest.raises(ValueError, match="Blind reference changed"):
        gate.references_match(a)

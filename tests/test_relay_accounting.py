"""Independent controls, evidence provenance and protected budget losses."""

import sys
from hashlib import sha256
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import recount_relay, relay_decisions, relay_metrics, relay_release
from scripts import relay_compatibility as compat
from scripts.scope_study import serialize


def example():
    first = dict(
        direct="affected",
        current="affected",
        former="affected",
        old="uncertain",
        omitted="unclassified",
        fallback="unaffected",
        web="affected",
        route="unaffected",
    )
    second = first | {"former": "unaffected", "old": "affected", "fallback": "uncertain"}
    frames = {"change": dict(family="project", labels=dict(first=first, second=second))}
    prior = dict(
        discovered=sorted(first),
        direct=["direct"],
        reach={"current": "conditional"},
        proofs={"web": {}},
        orders=dict(
            shipped=["former", "old", "omitted", "fallback", "web", "direct"],
            isolated=["web", "route", "current", "direct"],
            combined=["current", "direct"],
        ),
        kinds=dict(web="conservative", route="conservative"),
        shipped_kinds=dict(web="conservative"),
        vetos={},
    )
    inputs = dict(tests=list(first), direct=["direct"], parent=[], withdrawn=[])
    delivery = {
        "web": dict(test="web", adapter="django", conditions=["configuration"]),
        "route": dict(test="route", adapter="pyramid", conditions=["configuration"]),
    }
    row = dict(
        prior=prior,
        delivery=delivery,
        orders=relay_decisions.orders(prior, inputs, delivery),
        identities={"current": dict(verified=True)},
        withdrawn=[],
    )
    return {"change": row}, frames


def test_evidence_is_limited_to_the_enabled_adapter_and_deduplicated():
    rows, frames = example()
    result = relay_metrics.compare(rows, frames)
    assert recount_relay.recount(rows, frames, result) == 285
    counts = {a: r["counts"] for a, r in result["tables"]["unchanged"]["all"].items()}
    for arm in ("all", "shipped", "edited", "isolated", "identity", "without_delivery"):
        assert counts[arm]["request"] == 0
    assert counts["all"]["certified"] == counts["shipped"]["conditional"] == 0
    assert counts["isolated"]["fallback"] == 2
    assert counts["shipped"]["fallback"] == 1
    assert counts["combined"]["request"] == 2
    assert counts["combined"]["conditional"] == counts["combined"]["certified"] == 3
    assert counts["combined"]["fallback"] == 0
    for arm in ("django", "pyramid", "without_django", "without_pyramid"):
        assert counts[arm]["request"] == 1
    assert counts["without_identity"]["indexed"] == 0
    assert counts["without_delivery"]["indexed"] == 1
    assert counts["all"]["unclassified"] == counts["all"]["unknown"] == 1
    assert counts["combined"]["unclassified"] == 0


def test_id_level_losses_both_drafts_survive_an_equal_tp_swap():
    rows, frames = example()
    group = {key: relay_metrics.compare(rows, frames, key) for key in ("first", "second")}
    assert recount_relay.recount(rows, frames, group["second"], "second") == 285
    summary = dict(groups={"pooled": group, "family/project": group}, failures={})
    decision = relay_release.review(summary)["combined"]
    losses = decision["budget_losses"]
    assert not decision["enabled"]
    assert {x["cut"] for x in losses} == {"1", "3", "5", "10", "all"}
    assert {x["pool"] for x in losses} == {"whole", "unchanged"}
    assert {x["label"] for x in losses} == {"uncertain", "affected", "unclassified"}
    equal = group["first"]["tables"]["unchanged"]["1"]
    assert equal["shipped"]["counts"]["tp"] == equal["combined"]["counts"]["tp"] == 1
    assert [
        (x["draft"], x["test"], x["label"])
        for x in losses
        if x["reference"] == "shipped" and x["pool"] == "unchanged" and x["cut"] == "1"
    ] == [("first", "former", "affected")]
    assert any(x["draft"] == "second" and x["test"] == "fallback" for x in losses)
    group["first"]["protected_losses"].pop()
    with pytest.raises(ValueError, match="Protected losses drift"):
        recount_relay.recount(rows, frames, group["first"])


def test_mutated_evidence_inventory_or_undefined_rate_is_detected():
    rows, frames = example()
    result = relay_metrics.compare(rows, frames)
    entry = result["tables"]["whole"]["all"]["combined"]
    for key in (
        "request",
        "certified",
        "conditional",
        "indexed",
        "fallback",
        "unknown",
        "disputed",
    ):
        entry["counts"][key] += 1
        with pytest.raises(ValueError, match=key):
            recount_relay.recount(rows, frames, result)
        entry["counts"][key] -= 1
    result["tables"]["unchanged"]["all"]["edited"]["micro"]["coverage"] = 0
    with pytest.raises(ValueError, match="coverage"):
        recount_relay.recount(rows, frames, result)


def test_missing_and_invalid_classifications_are_rejected():
    rows, frames = example()
    labels = frames["change"]["labels"]["first"]
    del labels["omitted"]
    with pytest.raises(ValueError, match="Missing test classification"):
        relay_metrics.compare(rows, frames)
    labels["omitted"] = "unknown"
    with pytest.raises(ValueError, match="Unknown judgment"):
        relay_metrics.compare(rows, frames)


def test_compass_receipt_must_cover_exactly_the_original_ledger(monkeypatch, tmp_path):
    first = tmp_path / "first"
    first.mkdir()
    monkeypatch.setattr(compat.old, "DATA", tmp_path)
    monkeypatch.setattr(compat.old, "FIRST", first)
    monkeypatch.setattr(compat.compass, "OUT", tmp_path)
    order = [str(i) for i in range(12)]
    names = [cid + ".json" for cid in order]
    for name in names:
        (first / name).write_bytes(b"data")
    (tmp_path / "fresh.json").write_bytes(b"data")
    sha = sha256(b"data").hexdigest()
    receipt = serialize(dict(first=dict.fromkeys(names, sha), scores=sha, freeze=sha))
    path = tmp_path / "receipt.json"
    path.write_bytes(receipt)
    monkeypatch.setattr(compat, "COMPASS_RECEIPT", sha256(receipt).hexdigest())
    compat.observations(b"data", order)
    with pytest.raises(ValueError, match="Detached Compass receipt"):
        compat.observations(b"other", order)
    with pytest.raises(ValueError, match="Incomplete first observations"):
        compat.observations(b"data", order[:-1] + ["replacement"])
    (first / "extra").write_bytes(b"data")
    with pytest.raises(ValueError, match="Incomplete first observations"):
        compat.observations(b"data", order)
    path.write_bytes(receipt + b" ")
    with pytest.raises(ValueError, match="Pin drift"):
        compat.observations(b"data", order)

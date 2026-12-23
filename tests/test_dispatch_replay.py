"""Replay the frozen source review, timing gates and two comparisons."""

from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_async_dispatch")


@pytest.mark.parametrize(
    "client,exception", [("direct", "ImportError"), ("marked", "MaxRetriesExceeded")]
)
def test_unbound_context_prevents_driver(gate, client, exception):
    controls = import_module("scripts.dispatch_controls")
    pair, _ = controls.examples()[client]
    for snapshot in (pair.base, pair.head):
        source = snapshot.files[controls.CLIENT]
        snapshot.files[controls.CLIENT] = source.replace(
            "    result =", f"    with pytest.raises({exception}):\n        result ="
        )
    previous = gate.previous.Experiment().analyze(pair)
    engine = gate.Experiment(version=gate.VERSION)
    current = engine.analyze(pair)
    assert not engine.proof
    assert current.recommendations == previous.recommendations
    assert current.edges == previous.edges


def test_search_stops_on_first_eligible(gate):
    ledger = gate.budget.read(gate.DATA, "search.json")
    assert gate.validation.verify(ledger)["id"] == "aioretry_policy"
    assert ledger["unreviewed_leads"] == 15
    ledger["reviewed"][0]["head"] = "0" * 40
    with pytest.raises(ValueError, match="stop drift"):
        gate.validation.verify(ledger)


def test_resource_limits(gate):
    data = gate.budget.read(gate.DATA, "resources.json")["cases"]
    data["traitlets"]["samples"]["candidate"][0]["peak"] += 25 * 2**20
    for name in ("backoff_limits", "riprova_timeout"):
        for row in data[name]["samples"]["candidate"]:
            row["ns"] *= 2
    assert not any(row["passed"] for row in gate.assess(data).values())


def test_dispatch_receipt(gate):
    report = gate.replay(reverse=True)
    cases = report["cases"]
    assert len(cases) == 261
    decision = report["decision"]
    assert not decision["promotion_supported"]
    assert decision["fresh_gains"] == {"aioretry_policy": {"added": [], "budgets": []}}
    for checks in decision["comparisons"].values():
        assert not any(checks.values())
    for key in ("cachetools_locked", "humanize_private", "backoff_giveup", "backoff_limits"):
        hashes = cases[key]["report_sha256"]
        assert hashes["previous"] == hashes["candidate"] != hashes["shipped"]
    full = cases["riprova_timeout"]
    fresh = cases["aioretry_policy"]
    assert full["population"] == "regression" and fresh["population"] == "fresh"
    assert len(set(fresh["report_sha256"].values())) == 1
    assert len(full["proof"]) == len(full["bypasses"]) == 9
    for ref in ("vs_shipped", "vs_previous"):
        assert all(not case[ref]["lost_protected"] for case in cases.values())
        assert set(full[ref]["replacements"]) == set(full["proof"])
        for pool in gate.audit.POOLS:
            scores = fresh[ref][pool]["both"]["budgets"]
            expected = [1, 3, 5, 8] if pool == "whole_head" else [1, 3, 4, 7]
            assert [len(scores[str(k)]["affected_picks"]) for k in (1, 3, 5, 10)] == expected
            x = full[ref][pool]
            first = "tests/async_retrier_test.py::test_async_retrier_assestion_error"
            caller = "tests/retry_test.py::test_retry_async"
            for arm, positions, counts in [
                ("baseline", [1, 15], [0, 2, 2, 6]),
                ("candidate", [10, 8], [1, 3, 5, 9]),
            ]:
                ranked = x[arm]["ranked_ids"]
                assert [ranked.index(s) + 1 for s in (first, caller)] == positions
                assert x[arm]["uncapped"]["tp"] == 9
                for k, count in zip((1, 3, 5, 10), counts, strict=True):
                    row = x[arm]["budgets"][str(k)]
                    assert len(row["affected_picks"]) == count
                    assert len(row["missed_affected"]) == 9 - count
            for k, move in x["displacements"].items():
                assert set(move["entered"]) <= full["proof"].keys()
                assert set(move["exited"]) == set(x["baseline"]["ranked_ids"][: int(k)]) - set(
                    x["candidate"]["ranked_ids"][: int(k)]
                )
    for proof in full["bypasses"].values():
        assert proof["after"]["version"] == [3, 9]
        assert proof["after"]["operation"] == [277, 281]

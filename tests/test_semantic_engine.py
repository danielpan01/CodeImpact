from pathlib import Path

import pytest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import semantic_engine

    return semantic_engine


def test_refuse_unsafe_before_adding(api):
    from test_semantic_receiver import SID, stored

    pair = stored()
    for snapshot in (pair.base, pair.head):
        snapshot.files["pkg/api.py"] = "from .lib import Reader\n"
        for p, t in snapshot.files.items():
            snapshot.files[p] = t.replace("read", "__read").replace("pkg.lib", "pkg.api")
    engine = api.Experiment()
    engine.analyze(pair)
    assert SID in engine.reference.added
    assert SID not in engine.orders["combined"]
    assert not engine.added and SID in engine.rejected
    engine.validate()


def test_positive_and_corruption(api):
    from test_semantic_receiver import SID, program

    pair = program()
    engine = api.Experiment()
    engine.analyze(pair)
    engine.validate()
    assert SID in engine.added
    assert SID in engine.orders["receiver"]
    engine.ledger[SID]["before"]["sites"][0][1] = 80
    with pytest.raises(ValueError):
        engine.validate()


def test_conditions(api):
    from test_semantic_prerequisite import AUTH, TRACE, example

    p, m = example()
    for assumptions in [None, api.AUDITED]:
        engine = api.Experiment(m, scenario=assumptions)
        engine.analyze(p)
        engine.validate()
        assert {TRACE, AUTH}.isdisjoint(engine.orders["ranking"])
        expected = set() if assumptions is None else {TRACE, AUTH}
        assert set(engine.added) == expected
        assert set(engine.orders["combined"]) - set(engine.reference.orders["combined"]) == expected


def test_bilateral_removal(api):
    from test_semantic_parser import NUMBER, sample

    pair, review = sample(NUMBER)
    from scripts import receiver_screen
    from scripts.batch_study import supplemental

    engine = api.Experiment(capture=supplemental(receiver_screen, "recv_number"))
    engine.analyze(pair)
    engine.validate()
    assert NUMBER in engine.orders["ranking"]
    assert NUMBER not in engine.orders["dependencies"]
    assert NUMBER not in engine.orders["parser"]
    assert NUMBER in engine.orders["exception"]
    assert NUMBER not in engine.orders["combined"]
    engine.ledger[NUMBER]["after"]["sites"] = []
    with pytest.raises(ValueError):
        engine.validate()


def test_rank_promotes_proof_retains_stability(api):
    from types import SimpleNamespace

    rows = [
        SimpleNamespace(symbol=s, reason=reason, path_revision="both")
        for s, reason in (
            ("d", "Test itself changed"),
            ("f", api.FALLBACK),
            ("r", "Resolved call path"),
            ("p", "Resolved call path"),
        )
    ]
    assert api.rank(list("dfrp"), SimpleNamespace(recommendations=rows), {"p"}) == list("dpfr")

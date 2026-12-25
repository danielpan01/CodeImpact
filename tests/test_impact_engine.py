from pathlib import Path

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import http_dispatch, http_response_controls, transfer_setup_controls

    return http_dispatch, http_response_controls, transfer_setup_controls


def test_combination_preserves_competing_witness(modules):
    engine, examples, _ = modules
    pair, _, driver = examples.examples()["retry"]
    run = engine.Experiment(driver)
    current = run.analyze(pair)
    run.validate()
    assert run.response[examples.TEST]["before"]["outcome"] == "delay"
    assert current.recommendations[0].path_revision == "both"
    assert run.previous.recommendations[0].reason == "Conservative module/import dependency"
    assert current.recommendations[0].reason == "Resolved call path"
    run.response[examples.TEST]["before"]["operations"]["delay"][1] = 1
    with pytest.raises(ValueError):
        run.validate()


def test_independent_revision_and_source_order(modules):
    engine, _, control = modules
    pair, _ = control.examples()["simple"]
    for snapshot in (pair.base, pair.head):
        snapshot.files[control.TEST.split("::")[0]] = control.CLIENT.replace(
            "opts =", "n = 2\n    opts ="
        )
        snapshot.files["extra.py"] = "flag = None\n"
    results = []
    for _ in range(2):
        run = engine.Experiment({})
        report = run.analyze(pair)
        run.validate()
        assert control.TEST in run.setup
        results.append(engine.budget.stable_digest(report))
        for snap in (pair.base, pair.head):
            snap.files = dict(reversed(snap.files.items()))
    assert results[0] == results[1]
    run.setup[control.TEST]["after"]["hops"][0]["call"][1] = 2
    with pytest.raises(ValueError):
        run.validate()
    pair.head.files.pop(control.POLICY)
    run = engine.Experiment({})
    run.analyze(pair)
    assert not run.setup


def test_no_cross_case_cache(modules):
    engine, examples, _ = modules
    item = examples.examples()["retry"]
    run = engine.Experiment(item[2])
    run.analyze(item[0])
    assert run.response
    run.analyze(examples.examples()["unknown"][0])
    assert not run.response

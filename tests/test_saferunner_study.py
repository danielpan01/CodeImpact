import json
from pathlib import Path

import pytest


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import saferunner_study

    return saferunner_study


def test_live_replay_rejects_ledger_and_path_drift(study):
    from scripts import lifecycle_screen, semantic_inputs

    item, _, extra = next(
        x for x in semantic_inputs.screened(lifecycle_screen) if x[0][0] == "life_collector"
    )
    old = json.loads((lifecycle_screen.DATA.parent / "fresh-first.json").read_bytes())["cases"][
        item[0]
    ]
    result = study.analyze(
        item, old, semantic_inputs.settings()[0], reverse=True, cold=True, **extra
    )
    assert len(result["decisions"]) == 20
    assert len(result["orders"]["combined"]) == len(old["orders"]["combined"]) + 3
    assert not result["withdrawn"]
    for sid, row in result["decisions"].items():
        if row["action"] in ("add", "upgrade"):
            assert row["after"]["expression"][0] == 10
            assert result["witnesses"][sid]["evidence_path"] == [sid, row["after"]["target"]]
            assert result["categories"]["combined"][sid] == "setup argument"
    picked = next(iter(result["orders"]["combined"]))
    result["orders"]["combined"].append(picked)
    with pytest.raises(ValueError):
        study.validate_case(result, old)
    result["orders"]["combined"].pop()
    del result["witnesses"][picked]
    with pytest.raises(ValueError):
        study.validate_case(result, old)


def test_exclusive_receipts(study, tmp_path):
    target = tmp_path / "first.json"
    study.exclusive(target, {"a": "tie"})
    with pytest.raises(FileExistsError):
        study.exclusive(target, {"a": "replacement"})
    assert json.loads(target.read_bytes()) == {"a": "tie"}

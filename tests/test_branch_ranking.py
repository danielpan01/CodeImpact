import shutil
from importlib import import_module
from pathlib import Path

import pytest


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_branch_ranking")


def test_branch_inputs_and_independent_witnesses(gate):
    case = gate.budget.read(gate.DIRECTORY, "case.json")
    result = gate.replay()
    assert result["mapping_write_shape"] == {"base": False, "head": False}
    assert result["engines"]["predecessor"] == result["engines"]["merged"]
    for side in ("base", "head"):
        assert (
            case["review_data"][side]["tests/autoconfig/env/custom-path/.env"] == "KEY=CUSTOMPATH\n"
        )
        assert (
            "RespectSingleQuoteSpace = ' text'"
            in case["inputs"][side]["files"]["tests/test_env.py"]
        )
    data = result["engines"]["merged"]
    assert "tests/test_autoconfig.py::test_autoconfig_search_path" not in data["witnesses"]
    assert data["isolated_edits"]["production_only"]["witnesses"] == {}
    assert data["isolated_edits"]["test_only"]["witnesses"] == data["witnesses"]
    positive = "tests/test_env.py::test_env_support_space"
    assert data["witnesses"][positive]["evidence_path"] == [positive, "tests/test_env.py::<module>"]
    assert data["budgets"]["10"]["combined"]["picks"][-1] == positive
    for budget, methods in data["budgets"].items():
        assert methods["combined"]["recall"]["numerator"] == int(budget)
        assert methods["combined"]["recall"]["denominator"] == 12
        assert methods["resolved"]["unused_slots"] == int(budget)


@pytest.mark.parametrize("filename", ["case.json", "labels.json", "first-result.json"])
def test_changed_receipt_rejected(gate, tmp_path, filename):
    directory = tmp_path / "inputs"
    shutil.copytree(gate.DIRECTORY, directory)
    with (directory / filename).open("a") as stream:
        stream.write("\n")
    with pytest.raises(ValueError, match="(?i)drift"):
        gate.replay(directory)

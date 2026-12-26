import copy
from pathlib import Path

import pytest
from test_lifecycle_flow import SID, TARGET, sample


@pytest.fixture
def engine(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_engine import Experiment

    return Experiment


def test_engine_projects_only_bilateral_source(engine):
    from scripts.lifecycle_evidence import validate_sites

    x = engine()
    pair = sample()
    x.analyze(pair)
    x.validate()
    assert x.ledger[SID]["action"] in {"upgrade", "add"}
    assert SID in x.orders["combined"]
    assert x.added[SID]["before"]["path"] == [SID, TARGET]
    record = copy.deepcopy(x.ledger[SID])
    record["before"]["steps"][-1]["site"][1] += 5
    with pytest.raises(ValueError):
        validate_sites(pair, SID, record)
    x.ledger[SID]["before"]["steps"][1]["detail"] = "invented"
    with pytest.raises(ValueError):
        x.validate()


@pytest.mark.parametrize(
    "hint", ["'class'", "'no-type'", "Missing", "Optional[int]", "Alias[int]", "tick()"]
)
def test_annotation_gate(monkeypatch, hint):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.lifecycle_headers import eligible

    pair = sample(lib=f"from typing import Optional as Alias\ndef f(x:{hint}):return 21\n")
    assert not eligible(pair, ["src/studio.py"])


@pytest.mark.parametrize(
    "name,fragment",
    [
        ("schema", "setup"),
        ("parser", "autouse"),
        ("expand", "terminal"),
    ],
)
def test_no_crossing_unverified_boundaries(monkeypatch, name, fragment):
    import json

    from codeimpact.models import AnalysisRequest

    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root))
    from scripts.lifecycle_ir import Revision
    from scripts.lifecycle_stops import caller_stop, diagnostic

    path = root / "datasets/semantic-flow-v1/screen"
    pair = AnalysisRequest.model_validate(
        json.loads((path / ("sem_" + name + ".json")).read_bytes())["inputs"]
    )
    sid = {
        "schema": "tests/test_openapi.py::TestOpenAPI.test_yaml",
        "parser": "tests/test_join_filter.py::test_fail_relation_filter",
        "expand": "tests/test_example_expand.py::test_with_expand",
    }[name]
    row = caller_stop(pair, sid) or diagnostic([Revision(pair.base), Revision(pair.head)], sid)
    assert row["action"] == "retain" and fragment in row["reason"].lower()
    assert set(row["stops"]) == {"before", "after"}


@pytest.mark.parametrize("side", ["base", "head"])
def test_competing_runner_configuration_stops_setup(engine, side):
    settings = {"base": {}, "head": {}}
    settings[side]["pytest.ini"] = "[pytest]\naddopts=-p other\n"
    x = engine()
    x.extra = settings
    x.analyze(sample())
    assert SID not in x.added and SID not in x.removed

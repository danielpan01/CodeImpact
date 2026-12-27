from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

TEST = """from pytest import fixture
from services import ratio
@fixture
def fn():
 return ratio
def test_supplied(fn):
 fn(True)
def test_bypass(fn):
 fn(False)
"""
SOURCE = "def ratio(enabled):\n return enabled and 25\n"
SID = "test_ratios.py::test_supplied"
BYPASS = "test_ratios.py::test_bypass"


def request(tests=TEST):
    return AnalysisRequest.model_validate(
        {
            side: {"files": {"services.py": SOURCE.replace("25", s), "test_ratios.py": tests}}
            for side, s in (("base", "25"), ("head", "35"))
        }
    )


@pytest.fixture
def engine(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts.saferunner_engine import Experiment

    def run(config=None, tests=TEST, cold=False):
        x = Experiment(cold=cold)
        if config is not None:
            x.parent.extra = {"base": config, "head": config}
        x.analyze(request(tests))
        x.validate()
        return x

    return run


def test_safety_can_retract_only_unsupported_precision(engine):
    x = engine()
    assert SID in x.added
    assert BYPASS in x.withdrawn and BYPASS not in x.added
    assert x.ledger[BYPASS]["reason"].endswith("skipped by guard")
    assert x.ledger[SID]["after"]["expression"] == [2, 20, 2, 22]
    assert x.orders["combined"] == x.orders["safety"]


def test_configuration_is_necessary_but_not_sufficient(engine):
    x = engine({"pytest.ini": "[pytest]\nnorecursedirs = cache*\n"})
    assert SID in x.added and BYPASS not in x.added
    assert x.orders["combined"] == x.orders["configuration"]
    assert x.ledger[BYPASS]["action"] == "retain"
    assert x.ledger[BYPASS]["attempts"]
    assert not x.withdrawn
    assert x.policies["test_ratios.py"]["allowed"]


def test_detached_operand_and_config_cannot_validate(engine):
    for key in ("expr", "policy"):
        x = engine({"pytest.ini": "[pytest]\n"})
        if key == "expr":
            x.ledger[SID]["after"]["expression"][2] += 1
        else:
            x.policies["test_ratios.py"]["allowed"] = False
        with pytest.raises(ValueError):
            x.validate()


@pytest.mark.parametrize("flag", ["-p unsafe", "--unknown", "--ignore=test_ratios.py"])
def test_unknown_activation_denies_additions(engine, flag):
    x = engine({"pytest.ini": "[pytest]\naddopts = " + flag + "\n"})
    assert not x.added and not x.policies["test_ratios.py"]["allowed"]


def test_alternate_operation_survives_invalidated_winner(engine):
    from scripts.saferunner_engine import Experiment

    files = {
        "test_ride.py": """from pytest import fixture
from road import ahead, yield_way
@fixture
def ready():
 return yield_way
@fixture
def guard(ready):
 return ahead
def test_go(ready, guard):
 ready()
 guard(False)
""",
        "road.py": """def ahead(enabled):
 return enabled and 31
def yield_way():
 return 31
""",
    }
    pair = AnalysisRequest.model_validate(
        {
            k: {"files": {p: s.replace("31", v) for p, s in files.items()}}
            for k, v in (("base", "31"), ("head", "41"))
        }
    )
    x = Experiment()
    x.analyze(pair)
    sid = "test_ride.py::test_go"
    assert x.parent.ledger[sid]["after"]["target"] == "road.py::ahead"
    assert sid in x.withdrawn and sid in x.added
    assert x.ledger[sid]["after"]["target"] == "road.py::yield_way"
    assert sid in x.orders["combined"]
    x.validate()


def test_boolean_config_may_not_be_a_number(engine):
    x = engine({"pytest.ini": "[pytest]\n"})
    x.policies["test_ratios.py"]["allowed"] = 1
    with pytest.raises(ValueError):
        x.validate()


def test_review_requires_a_driver_for_async_test_body(engine):
    tests = TEST.replace(
        "from pytest import fixture", "import pytest\nfrom pytest import fixture"
    ).replace("def test_supplied", "@pytest.mark.asyncio\nasync def test_supplied")
    frozen = engine({"pytest.ini": "[pytest]\naddopts = --verbose\n"}, tests)
    assert SID in frozen.added  # Frozen activation is too permissive.
    from scripts.audit_safe_runner import review

    with pytest.raises(ValueError, match="Async driver"):
        review(frozen.pair, SID, frozen.ledger[SID], runner=True)
    plain = engine({"pytest.ini": "[pytest]\naddopts = --verbose\n"})
    review(plain.pair, SID, plain.ledger[SID], runner=True)
    plain.ledger[SID]["before"]["expression"][0] += 1
    with pytest.raises(ValueError, match="Detached"):
        review(plain.pair, SID, plain.ledger[SID], runner=True)

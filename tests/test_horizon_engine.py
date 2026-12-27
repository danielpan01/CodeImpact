import copy
import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import horizon_engine

    return horizon_engine


def test_package_veto_is_applied_before_any_choice(api):
    from scripts import atlas_engine as atlas
    from scripts import review_atlas as old
    from scripts.scope_study import ranges

    pair = old.example()
    inherited = old.saferunner_engine.Experiment()
    report = inherited.analyze(pair, **old.semantic_inputs.settings()[0])
    inherited.validate()
    test = old.TEST
    prior = atlas.Parent(
        (test,),
        {test: "conservative"},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        inherited.ledger,
        (),
        old.http_dispatch.witnesses(report),
    )
    frozen = atlas.infer(pair, prior, (test,))
    result = api.infer(pair, prior, (test,), frozen)
    api.verify(pair, prior, (test,), frozen, result)
    assert all(order == [test] for order in result["orders"].values())
    assert result["decisions"][test]["action"] == "restore"
    tamper = copy.deepcopy(result)
    tamper["decisions"].clear()
    with pytest.raises(ValueError):
        api.verify(pair, prior, (test,), frozen, tamper)


def test_empty_queue_assistance_is_separate(api):
    data = json.loads((ROOT / "datasets/atlas-v1/screen/atlas_inject.json").read_bytes())
    pair = AnalysisRequest.model_validate(data["inputs"])
    tests = data["discovery"]["head"]["discovered_ids"]
    result = api.assist(pair, tests, [], ["diana/injector.py::Injector._decorator._dec._inner"])
    assert 0 < len(result) <= 5
    assert all(row["site"] and row["reason"] and row["test"] in tests for row in result)


def test_wrong_edges_refuse_cuts(api):
    from scripts import atlas_engine as atlas
    from scripts import review_atlas as old
    from scripts.scope_study import ranges

    pair = old.example()
    engine = old.saferunner_engine.Experiment()
    report = engine.analyze(pair, **old.semantic_inputs.settings()[0])
    w = old.http_dispatch.witnesses(report)
    parent = atlas.Parent(
        (old.TEST,),
        {old.TEST: "conservative"},
        tuple(c.model_dump(mode="json") for c in report.changes),
        ranges(report.edges),
        engine.ledger,
        (),
        w,
    )
    assert api.closure(parent, old.TEST)["base"]["targets"] == ["market/apps.py::<module>"]
    edge = next(iter(w[old.TEST]["evidence_edges"]))
    parent.edges.pop(edge)
    with pytest.raises(ValueError):
        api.closure(parent, old.TEST)


@pytest.mark.parametrize(
    "key,targets,count",
    [
        ("preprocess", ["mimicbot/data_preprocessing.py::package_data_for_training"], 2),
        ("forbidden", ["monitus/middleware.py::Error403EmailsMiddleware.__call__"], 1),
    ],
)
def test_only_linked_empty_queue_prompts(api, key, targets, count):
    sample = json.loads((ROOT / f"datasets/atlas-v1/screen/atlas_{key}.json").read_bytes())
    pair = AnalysisRequest.model_validate(sample["inputs"])
    tests = sorted(
        set(sample["discovery"]["head"]["discovered_ids"])
        & set(sample["discovery"]["base"]["discovered_ids"])
    )
    rows = api.assist(pair, tests, [], targets)
    assert len(rows) == count
    assert all(r["site"] and r["reason"] and r["test"] in tests for r in rows)
    assert not api.assist(pair, tests, [tests[0]], targets)


def test_driver_components_do_not_mix(api):
    from types import SimpleNamespace

    atlas = dict(
        orders={"combined": [], "conditional": []}, categories={"combined": {}, "conditional": {}}
    )

    def item(what):
        return dict(
            action="add",
            kind="driver",
            assumptions=["pytest-installed-v1"],
            after=dict(target="x.py::f", steps=[dict(phase=k) for k in what]),
        )

    result = api.project(
        SimpleNamespace(),
        atlas,
        {
            "a": item(["plugin", "activation", "request", "fixture"]),
            "b": item(["plugin", "request", "invocation", "plugin", "activation", "guard"]),
        },
    )["orders"]
    assert result["nested"] == ["b"] and result["session"] == ["a"]
    assert result["driver"] == ["a", "b"] and result["source"] == []


def test_missing_coverage_is_distinct_from_safe_skip(api):
    assert "No tests" in api.coverage([], [], [], False, [], [])
    assert "unchanged" in api.coverage(["a"], [], [], False, [], [])
    assert "limit" in api.coverage(["a"], ["a"], ["f"], True, [], [])


def test_cannot_substitute_unsupported_or_omit_addition(api):
    from scripts import horizon_callable
    from scripts.atlas_engine import Parent

    # The source-only engine supports ordinary local controllers and no test-specific metadata.
    stores = {"base": "0", "head": "1"}
    pair = AnalysisRequest.model_validate(
        {
            k: dict(
                files={
                    "store.py": "class Shelf:\n def connect(self):\n  def save(fn):\n"
                    "   def run(): return " + v + "\n   return run\n  return save\n",
                    "test_storage.py": "from store import Shelf\ndef test_case():\n s=Shelf()\n"
                    " @s.connect()\n def fn(): pass\n fn()\n",
                }
            )
            for k, v in stores.items()
        }
    )
    sid = "test_storage.py::test_case"
    target = "store.py::Shelf.connect.save.run"
    assert horizon_callable.prove(pair, sid, target)
    loc = dict(line=4, end_line=4)
    parent = Parent(
        (),
        {},
        (dict(symbol=target, status="modified", path="store.py", before=loc, after=loc),),
        {},
        {},
        (),
        {},
    )
    prior = dict(
        orders=dict(combined=[], conditional=[]),
        categories=dict(combined={}, conditional={}),
        decisions={},
        invalid={},
    )
    row = api.infer(pair, parent, (sid,), prior)
    api.verify(pair, parent, (sid,), prior, row)
    assert row["orders"]["combined"] == [sid]
    bad = copy.deepcopy(row)
    bad["diagnostics"][sid] = "Invented unsupported prerequisite"
    with pytest.raises(ValueError):
        api.verify(pair, parent, (sid,), prior, bad)
    missing = api.infer(pair, parent, (), prior)
    missing["coverage"] = api.coverage([sid], [sid], [target], False, [], [sid])
    missing["assistance"] = api.assist(pair, [sid], [], [target])
    with pytest.raises(ValueError):
        api.verify(pair, parent, (sid,), prior, missing)

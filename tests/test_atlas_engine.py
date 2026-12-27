import copy
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    from scripts import atlas_engine

    return atlas_engine


def test_rank_stable(api):
    order = ["a", "b", "c", "d", "e", "f"]
    kinds = dict(
        zip(
            order,
            ["conservative", "resolved", "expression", "direct", "resolved", "conditional"],
            strict=True,
        )
    )
    assert api.rank(order, kinds) == ["d", "c", "b", "e", "f", "a"]
    assert order[0] == "a"


def test_conflict_wins_over_suppression(api):
    assert api.choose([{"action": "add"}, {"action": "exclude"}])["action"] == "retain"
    assert api.choose([{"action": "exclude"}, {"action": "retain"}])["action"] == "retain"


def test_veto_independent_route(api):
    base = {"s": ["x", "module", "p::<module>", [[1]], [[1]]]}
    assert api.no_competitor(base, "x", "p", {"p::<module>", "p::f"})
    bad = copy.deepcopy(base) | {"b": ["x", "call", "p::f", [], [[1]]]}
    assert not api.no_competitor(bad, "x", "p", {"p::<module>", "p::f"})
    assert not api.no_competitor(base, "x", "p", {"p::<module>", "q::g"})


def test_forged_path_rejected(api):
    pair = AnalysisRequest.model_validate(
        {
            k: dict(files={"price.py": f"def f(): return {v}", "test_f.py": "def test_f(): pass"})
            for k, v in (("base", 1), ("head", 2))
        }
    )
    old = api.Parent((), {}, (), {}, {}, (), {})
    result = api.infer(pair, old, ("test_f.py::test_f",))
    result["orders"]["combined"].append("test_f.py::test_f")
    with pytest.raises(ValueError):
        api.verify(pair, old, ("test_f.py::test_f",), result)


def projection(api):
    pair = AnalysisRequest.model_validate(
        {
            k: dict(
                files={
                    "series.py": f"def make():\n yield {v}\n",
                    "test_series.py": "from series import make\ndef test_widget(): next(make())\n",
                }
            )
            for k, v in (("base", 1), ("head", 2))
        }
    )
    change = dict(
        status="modified",
        path="series.py",
        symbol="series.py::make",
        before=dict(line=1, end_line=2),
        after=dict(line=1, end_line=2),
    )
    old = api.Parent((), {}, (change,), {}, {}, (), {})
    tests = ("test_series.py::test_widget",)
    result = api.infer(pair, old, tests)
    assert tuple(result["orders"]["positive"]) == tests
    api.verify(pair, old, tests, result)
    return pair, old, tests, result


@pytest.mark.parametrize(
    "mutation",
    [
        "side",
        "phase",
        "binding",
        "missing",
        "range",
        "activation",
        "type",
        "shorten",
        "source",
        "claim",
        "direction",
        "terminal",
        "removed",
        "incomplete",
    ],
)
def test_corruption(api, mutation):
    pair, old, tests, result = projection(api)
    row = result["decisions"][tests[0]]
    steps = row["after"]["steps"]
    match mutation:
        case "side":
            pair.base, pair.head = pair.head, pair.base
        case "phase":
            steps[1]["phase"] = "factory"
        case "binding":
            steps[1]["symbol"] = "series.py::make"
        case "missing":
            del steps[1]
        case "range":
            steps[1]["site"][0] += 1
        case "activation":
            row["assumptions"] = ["fake"]
        case "type":
            steps[0]["site"][1] = False
        case "shorten":
            old.changes[0]["after"]["end_line"] = 1
        case "source":
            pair.base.files["series.py"] += "\n# stale receipt\n"
        case "claim":
            row["action"] = "exclude"
        case "direction":
            steps.reverse()
        case "terminal":
            row["before"]["expression"] = row["before"]["steps"][0]["site"]
        case "removed":
            result["orders"]["combined"] = []
        case "incomplete":
            pair.head.files.clear()
    with pytest.raises(ValueError):
        api.verify(pair, old, tests, result)


def test_explicit_async_driver_is_required(api):
    import json

    from scripts import atlas_verifier

    root = Path(__file__).resolve().parents[1]
    raw = json.loads((root / "datasets/safe-runner-v1/screen/safe_encode.json").read_bytes())
    pair = AnalysisRequest.model_validate(raw["inputs"])
    ctx = api.Context(pair, raw["review_data"], raw["revisions"])
    sid = "tests/test_automock.py::test_simple"
    target = "pytest_automock/mock.py::default_encode"
    row = api.attempt(ctx, sid, "plugin", target)
    assert row["action"] == "add" and row["kind"] == "factory"
    old = api.Parent((), {}, (), {}, {}, (), {})
    atlas_verifier.validate(ctx, sid, row, old)
    for k in (
        1,
        next(
            i
            for i, s in enumerate(row["before"]["steps"])
            if s["phase"] == "prerequisite" and s["symbol"] == sid
        ),
    ):
        changed = copy.deepcopy(row)
        del changed["before"]["steps"][k]
        with pytest.raises(ValueError):
            atlas_verifier.validate(ctx, sid, changed, old)

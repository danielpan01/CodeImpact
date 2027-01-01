"""Regression and failure cases for the offline depth-limit review."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.models import AnalysisRequest

ROOT = Path(__file__).resolve().parents[1]
TEST = "tests/memori_test.py::test_append_suffix"
HELPER = "memori/pathman.py::PathManager.path"
EDIT = "memori/stage.py::Stage.run"


@pytest.fixture(autouse=True)
def local(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))


@pytest.fixture(scope="module")
def sample():
    data = ROOT / "datasets"
    saved = json.loads((data / "depth-review-v1/orders.json").read_bytes())["meridian_352"]
    path = data / saved["study"] / "screen/meridian_352.json"
    pair = json.loads(path.read_bytes())["inputs"]
    return pair, analyze(AnalysisRequest.model_validate(pair)), saved["frame"]


@pytest.fixture
def case(sample):
    return deepcopy(sample)


def test_offline_result_and_order():
    from scripts import evaluate_false_positives as study

    result = study.replay()
    assert study.replay(reverse=True) == result
    assert "Keep required tests" in study.demo(result)
    rows = result["cases"]
    assert {k: len(r["withdrawals"]) for k, r in rows.items()} == {
        "life_epoch": 1,
        "meridian_352": 4,
        "arg_timezone": 0,
        "life_registry": 0,
    }
    assert sum(len(r["retained"]) for r in rows.values()) == 5
    assert all("Handlers.get_type" in v for v in rows["life_registry"]["retained"].values())
    assert "_load_date" in next(iter(rows["arg_timezone"]["retained"].values()))
    assert rows["life_epoch"]["after"] == [
        "olutils/tests/test_conversion/test_temporality.py::test_float2dt"
    ]
    memori = rows["meridian_352"]
    assert memori["before"][0] == memori["after"][0] == "tests/memori_test.py::test_stage"
    assert memori["before"][11] == memori["after"][8] == "tests/memori_test.py::test_pipeline"
    assert len(memori["withdrawals"][TEST]["head"]["changed_modules"]) == 2
    scores = result["scores"]["unchanged"]
    for arm, extras in (("before", 30), ("after", 25)):
        assert scores["all"][arm] == dict(
            tp=8, fp=extras, fn=1, tn=67 - extras, uncertain=6, uncertain_out=0
        )
    assert scores["10"]["after"]["tp"] == scores["10"]["before"]["tp"] + 1
    other = result["second"]["meridian_352"]["unchanged"]["all"]
    assert other["before"]["fp"] - other["after"]["fp"] == 4


def test_scope_is_free_conservative_depth_stops_only():
    from scripts.evaluate_false_positives import stops

    keys = ["a::test_a", "a::Test.test_a", "a::test_b", "a::test_c", "a::test_d"]
    reasons = {t: ["paths", "resource ceiling", "call depth limit"] for t in keys}
    reasons[keys[-2]] = ["paths", "resource ceiling", "script limit"]
    kinds = dict.fromkeys(keys[:-1], "conservative")
    kinds[keys[2]] = "resolved"
    assert stops(dict(orders={"combined": keys}, kinds=kinds, obstacles=reasons)) == keys[:1]


@pytest.mark.parametrize("side", ["before", "after"])
@pytest.mark.parametrize("origin", [HELPER, TEST, "tests/memori_test.py::<module>"])
def test_longer_route_defeats_shortest_fallback(case, side, origin):
    from scripts import depth_review, depth_review_check

    pair, report, frame = case
    proof = depth_review.review(pair, report, frame)[0][TEST]
    original = next(e for e in report.edges if e.source == TEST and e.revision == "both")
    for i, (src, dst) in enumerate([(origin, "a::bridge"), ("a::bridge", EDIT)]):
        extra = original.model_copy(
            update=dict(
                source=src,
                target=dst,
                kind="call",
                id=f"alternative-{i}",
                revision=side,
                **{"after" if side == "before" else "before": []},
            )
        )
        report.edges.append(extra)
    claims, kept = depth_review.review(pair, report, frame)
    assert TEST not in claims and EDIT in kept[TEST]
    with pytest.raises(ValueError, match="Alternative dependency"):
        depth_review_check.check(pair, report, TEST, proof)


@pytest.mark.parametrize("field", ["protected", "direct"])
def test_preserve_prior_decision(case, field):
    from scripts.evaluate_false_positives import project

    pair, report, frame = case
    frame[field].append(TEST)
    row = project(pair, report, frame)
    assert TEST in row["after"] and TEST in row["retained"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("reason", "Resolved call path"),
        ("path_revision", "after"),
        ("path_revision", "before"),
        ("path_revision", "mixed"),
    ],
)
def test_only_bilateral_fallback(case, field, value):
    from scripts import depth_review

    pair, report, frame = case
    pick = next(r for r in report.recommendations if r.symbol == TEST)
    setattr(pick, field, value)
    assert TEST in depth_review.review(pair, report, frame)[1]


@pytest.mark.parametrize("side", ["base", "head"])
@pytest.mark.parametrize(
    "file,text",
    [
        ("tests/conftest.py", "def pytest_runtest_setup(item): Stage.run(item)"),
        ("memori/__init__.py", "from memori.stage import Stage as PathManager"),
        ("memori/pathman.py", "PathManager.path = property(lambda self: Stage.run(self))"),
        ("tests/memori_test.py", "def setup_function(): Stage.run(None)"),
        ("memori/stage.py", "Stage.run(None)"),
    ],
)
def test_change_in_any_module_invalidates_audit(case, side, file, text):
    from scripts import depth_review, depth_review_check

    pair, report, frame = case
    proof = depth_review.review(pair, report, frame)[0][TEST]
    files = pair[side]["files"]
    files[file] = files.get(file, "") + "\n" + text + "\n"
    with pytest.raises(ValueError, match="inventory|outside"):
        depth_review.compare(pair, set(frame["edits"]))
    with pytest.raises(ValueError, match="Unaudited"):
        depth_review_check.check(pair, report, TEST, proof)


@pytest.mark.parametrize("field", ["imports", "fallback", "base", "head"])
def test_incomplete_certificate(case, field):
    from scripts import depth_review, depth_review_check

    pair, report, frame = case
    proof = depth_review.review(pair, report, frame)[0][TEST]
    if field in ("base", "head"):
        proof[field]["definitions"].pop()
    elif field == "imports":
        proof[field]["head"].clear()
    else:
        proof[field]["evidence_edges"].clear()
    with pytest.raises(ValueError, match="altered"):
        depth_review_check.check(pair, report, TEST, proof)


def test_inconsistent_edge_and_deleted_symbol(case):
    from scripts import depth_review, depth_review_check

    pair, report, frame = case
    proof = depth_review.review(pair, report, frame)[0][TEST]
    report.removed.append("other.py::removed")
    with pytest.raises(ValueError, match="Unaccounted"):
        depth_review_check.check(pair, report, TEST, proof)
    report.removed.clear()
    edge = next(e for e in report.edges if e.source == TEST and e.revision == "both")
    edge.before.clear()
    with pytest.raises(ValueError, match="revision"):
        depth_review_check.check(pair, report, TEST, proof)


def test_recursive_shadow_and_property():
    from scripts.depth_review import closure, index

    files = {
        "a.py": "def f(): return f() + obj.prop\n",
        "b.py": "class B:\n @property\n def prop(self): return f()\n",
    }
    assert closure("a.py::f", *index(files)) == {"a.py::f", "b.py::B.prop"}
    files["b.py"] += " @prop.setter\n def prop(self,value): pass\n"
    with pytest.raises(ValueError, match="Repeated reachable"):
        closure("a.py::f", *index(files))


@pytest.mark.parametrize("label", ["uncertain", "affected"])
def test_guard_checks_identity_not_totals(label):
    from scripts.evaluate_false_positives import measure

    row = dict(before=["a", "b"], after=["b"], direct=[], withdrawals={"a": {}})
    with pytest.raises(ValueError, match="protected pick"):
        measure({"change": row}, {"change": {"a": label, "b": label}})


def test_reorder_and_missing_direct_edit():
    from scripts.evaluate_false_positives import measure

    labels = {"p": {"a": "unaffected", "b": "unaffected"}}
    row = dict(before=["a", "b"], after=["b", "a"], direct=["a"], withdrawals={})
    with pytest.raises(ValueError, match="reorder"):
        measure({"p": row}, labels)
    row.update(after=["b"], withdrawals={"a": {}})
    with pytest.raises(ValueError, match="direct edit"):
        measure({"p": row}, labels)


def test_corrupt_parent_refused(tmp_path):
    from scripts.evaluate_false_positives import PIN, REFERENCE, read

    path = tmp_path / "stale.json"
    path.write_bytes(REFERENCE.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Different input"):
        read(path, PIN)

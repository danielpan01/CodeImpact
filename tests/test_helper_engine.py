"""Test-local reach, preserving the old graph and every independent veto."""

import json
from pathlib import Path

import pytest

from codeimpact.models import AnalysisRequest

pytestmark = pytest.mark.filterwarnings("ignore:invalid escape sequence:SyntaxWarning")
ROOT = Path(__file__).resolve().parents[1]
PREFIX = "tests/test_split.py::test_split_fixed"
RECOVER = {
    PREFIX + suffix
    for suffix in (
        "",
        "_simple",
        "_simple_2",
        "_limit_test",
        "_prefix",
        "_oversample",
        "_oversample_unbalanced",
        "_oversample_prefix",
    )
}
MOD = "splitfolders/split.py::"


@pytest.fixture
def api(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    from scripts import helper_engine

    return helper_engine


def raw(name):
    dataset = "batch-pipeline" if name.startswith("batch_") else "package-dispatch"
    return json.loads((ROOT / f"datasets/{dataset}-v1/screen/{name}.json").read_bytes())


def study(api, name, captured=True, **opts):
    data = raw(name)
    pair = AnalysisRequest.model_validate(data["inputs"])
    capture = {k: data[k] for k in ("revisions", "review_data", "license")} if captured else None
    eng = api.Experiment(capture=capture)
    eng.analyze(pair, **opts)
    eng.validate()
    return eng


def test_reaches_guard_only_for_eight(api):
    exp = study(api, "batch_split")
    assert exp.parent.orders["combined"] == exp.orders["factory"] == []
    assert exp.orders["combined"] == exp.orders["helper"] == sorted(RECOVER)
    assert set(exp.added) == RECOVER
    for sid in RECOVER:
        for side in ("before", "after"):
            facts = exp.ledger[sid][side]
            assert facts["guard"] == ["splitfolders/split.py", 249, 249]
            assert exp.added[sid][side]["path"] == [
                sid,
                MOD + "fixed",
                MOD + "split_class_dir_fixed",
            ]
            assert facts["bindings"][1] == ["splitfolders/__init__.py", 3, 3]
    for sid in ("tests/test_split.py::test_wrong_input", "tests/test_split.py::test_split_ratio"):
        assert not exp.ledger[sid]["reach"] and exp.ledger[sid]["reason"]
    old = {e.id: e for e in exp.parent.report.edges}
    assert len(exp.report.edges) == len(old) + 8
    assert all(old[e.id] == e for e in exp.report.edges if e.id in old)
    assert all(r.path_revision == "both" and r.distance == 2 for r in exp.report.recommendations)
    exp.ledger[PREFIX]["after"]["guard"][-1] += 1
    with pytest.raises(ValueError):
        exp.validate()


def test_ineligible_and_disabled(api):
    assert not study(api, "batch_split", False).added
    assert not study(api, "batch_split", reexports=False).added


def test_tree_must_be_authenticated(api):
    data = raw("batch_split")
    pair = AnalysisRequest.model_validate(data["inputs"])
    data["revisions"]["head"]["receipt"]["tree"]["tree"][-1]["mode"] = "120000"
    with pytest.raises(ValueError):
        api.Experiment(capture=data).analyze(pair)


def test_no_bypass_without_independence(api):
    exp = study(api, "batch_factory")
    assert not exp.added
    assert len(exp.orders["combined"]) == 63
    assert all(v == exp.parent.orders["combined"] for v in exp.orders.values())
    for method in ("test_condition", "test_int"):
        sid = "valideer/tests/test_validators.py::TestValidator." + method
        assert all(exp.factory[sid].get(s) for s in ("before", "after"))


def test_cucco_preserved(api):
    exp = study(api, "pkg_cucco")
    assert not exp.added and len(exp.parent.added) == 2
    assert exp.orders["combined"] == exp.parent.orders["combined"]
    assert not any("test_watch" in s for s in exp.orders["combined"])


def test_existing_call_must_agree_on_both_sides(api):
    exp = study(api, "batch_split")
    pair = exp.pair
    report = exp.parent.report.model_copy(deep=True)
    edge = next(
        e
        for e in report.edges
        if e.source == MOD + "fixed" and e.target == MOD + "split_class_dir_fixed"
    )
    edge.after.clear()
    _, proof = api.inspect(pair, report, exp.capture)
    assert not proof


def test_one_sided_bindings(api):
    exp = study(api, "batch_split")
    p = "splitfolders/__init__.py"
    exp.pair.head.files[p] += "\nfixed = ratio\n"
    _, proof = api.inspect(exp.pair, exp.parent.report, exp.capture)
    assert not proof
    with pytest.raises(ValueError):
        exp.validate()


def test_excluded_never_restored(api):
    assert api.proposals({"vetoed": 1, "old": 2, "new": 3}, {"vetoed"}, ["old"]) == {"new": 3}


def test_grouped_and_cold_agree_without_retained_syntax(api, monkeypatch):
    from scripts import helper_guard

    data = raw("batch_split")
    pair = AnalysisRequest.model_validate(data["inputs"])
    rev = []
    real = helper_guard.prepare

    def count(*args):
        rev.append(args[-1])
        return real(*args)

    monkeypatch.setattr(helper_guard, "prepare", count)
    eng = api.Experiment(capture=data)
    eng.analyze(pair)
    assert sorted(rev) == ["base", "head"]
    assert api.inspect(pair, eng.parent.report, data, cold=True) == (eng.ledger, eng.added)
    assert len(rev) > 4
    pair.head.files["splitfolders/split.py"] = pair.head.files["splitfolders/split.py"].replace(
        "check_input_format(input)\n", "return\n"
    )
    assert not api.inspect(pair, eng.parent.report, data)[1]


@pytest.mark.parametrize(
    "case,expected,unknown", [("scope_persian", 5, 0), ("scope_image", 3, 4), ("scope_color", 0, 0)]
)
def test_reference_membership_and_evidence(api, case, expected, unknown):
    prior = ROOT / "datasets/batch-pipeline-v1/first-result.json"
    row = json.loads(prior.read_bytes())["cases"][case]
    data = json.loads((ROOT / "datasets/module-scope-v1/screen" / (case + ".json")).read_bytes())
    exp = api.Experiment(signatures=data.get("fixture_signatures"), cold=True)
    exp.analyze(AnalysisRequest.model_validate(data["inputs"]))
    exp.validate()
    assert not exp.added
    assert len(exp.parent.parent.added) == expected
    assert sum(v == "uncertain" for v in row["labels"].values()) == unknown
    assert exp.orders["combined"] == row["orders"]["combined"]
    assert api.http_dispatch.witnesses(exp.report) == row["witnesses"]

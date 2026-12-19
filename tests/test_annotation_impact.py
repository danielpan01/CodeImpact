"""Annotation-only exclusions require proof in each revision and a surviving path."""

from importlib import import_module
from pathlib import Path

import pytest

from codeimpact import analyzer
from codeimpact.evaluate import validate_report


@pytest.fixture
def experiment(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    candidate = import_module("scripts.annotation_candidate")
    examples = import_module("scripts.annotation_controls").controls()

    def compare(name):
        pair, labels = examples[name]
        baseline = analyzer.analyze(pair)
        result = candidate.analyze(pair)
        validate_report(pair, result)
        assert baseline.edges == result.edges
        assert baseline.changed == result.changed and baseline.removed == result.removed
        assert result.stats["recommended_tests"] == len(result.recommendations)
        assert len(result.impacted) == result.stats["impacted"]
        before, after = [
            {r.symbol.split("::test_")[1]: r for r in rep.recommendations}
            for rep in (baseline, result)
        ]
        assert all(
            s in {r.symbol for r in result.recommendations}
            for s, label in labels.items()
            if label == "affected"
        )
        return before, after

    return compare


@pytest.mark.parametrize("name", ["ordinary", "alias", "qualified", "return"])
def test_plain_execution_is_not_a_metadata_read(experiment, name):
    before, after = experiment(name)
    assert before["call"].path_revision == "both"
    assert before["call"].evidence_path[-1] == "lib.py::f"
    assert not after


@pytest.mark.parametrize("name", ["readers", "postponed"])
def test_only_plain_call_drops_among_readers(experiment, name):
    before, after = experiment(name)
    assert before.pop("call").distance == 1
    assert before == after
    assert set(after) == {"read", "signature", "hints", "mapping", "both"}
    for name, rec in after.items():
        assert rec.path_revision == "both"
        if name != "both":
            assert rec.reason == "Conservative module/import dependency"
            assert rec.evidence_path[1:] == ["test_use.py::<module>", "lib.py::<module>"]


@pytest.mark.parametrize(
    "name",
    [
        "effect",
        "raising",
        "forward",
        "attribute",
        "unresolved",
        "metadata_body",
        "dynamic",
        "reflect",
        "validator",
        "dispatch",
        "shadow",
        "rebound",
        "shadow_import",
        "shadow_alias",
        "body",
        "default",
        "keyword",
        "rename",
        "method",
        "nested",
        "type_parameter",
        "cap",
        "fallback",
        "consumer",
        "import_effect",
        "shadow_builtin",
        "before_shadow",
        "after_shadow",
        "over_limit",
    ],
)
def test_unknown_or_independent_paths_stay(experiment, name):
    before, after = experiment(name)
    assert before == after and after["call"].path_revision == "both"


def test_independent_path_and_unrelated_fallback(experiment):
    before, after = experiment("two_targets")
    assert before["call"].evidence_path[-1] == "lib.py::f"
    assert after["call"].evidence_path[-1] == "lib.py::g"
    assert after["call"].reason == "Resolved call path"
    assert after["call"].score == 81
    _, after = experiment("companion")
    assert after["call"].evidence_path[-1] == "lib.py::<module>"
    assert after["call"].reason == "Conservative module/import dependency"


@pytest.mark.parametrize(
    ("name", "revision"),
    [
        ("deleted", "before"),
        ("added", "after"),
        ("before", "after"),
        ("after", "before"),
        ("import_swap", "before"),
        ("import_swap_back", "after"),
    ],
)
def test_one_side_never_certifies_other_revision(experiment, name, revision):
    before, after = experiment(name)
    assert before == after
    assert after["call"].path_revision == revision
    assert after["call"].reason == "Resolved call path"


def test_direct_edit_takes_precedence(experiment):
    before, after = experiment("direct")
    assert before == after
    assert after["call"].distance == 0 and after["call"].reason == "Test itself changed"


@pytest.fixture
def gate(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]))
    return import_module("scripts.evaluate_annotation_impact")


@pytest.mark.parametrize("name", ["tomli_io.json", "labels.json", "search.json", "tomli-w.LICENSE"])
def test_holdout_tampering_fails_before_analysis(gate, tmp_path, name):
    from shutil import copytree

    root = copytree(gate.fresh.DATA, tmp_path / "holdout")
    file = root / name
    file.write_bytes(file.read_bytes() + b" ")
    with pytest.raises(ValueError, match="Input drift"):
        list(gate.fresh.inputs(directory=root))


def test_false_revision_witness_rejected(gate, monkeypatch):
    pair, labels = gate.controls()["readers"]
    settings = gate.priority.inputs()[1]
    report = gate.candidate.analyze(pair)
    rec = next(r for r in report.recommendations if r.symbol.endswith("test_read"))
    rec.path_revision = "after"
    monkeypatch.setattr(gate.candidate, "analyze", lambda *args, **kwargs: report)
    with pytest.raises(ValueError, match="path revision intersection"):
        gate.compare(pair.label, pair, settings, gate.source_records(pair, labels))


def test_baseline_drift_fails_at_measurement(gate):
    pair, labels = gate.controls()["ordinary"]
    settings = gate.priority.inputs()[1]
    with pytest.raises(ValueError, match="Baseline drift"):
        gate.compare(pair.label, pair, settings, gate.source_records(pair, labels), "0" * 64)


def test_ranking_budget_cannot_hide_individual_loss(gate):
    labels = {"a": "affected", "b": "unaffected", "c": "uncertain"}
    view = gate.score_scope(labels, ["a", "b", "c"], ["b", "a", "c"])
    assert view["lost_affected_slots"] == [1]
    assert view["first_different_k"] == 1
    assert view["candidate"]["budgets"]["1"]["missed_affected"] == ["a"]
    assert view["candidate"]["budgets"]["3"]["precision"]["denominator"] == 2
    assert view["candidate"]["uncertain_selected"] == ["c"]
    assert gate.score_scope({}, [], [])["both"]["recall"]["value"] is None


def test_audited_setup_invalidated_by_unchecked_use(gate):
    old, new, _ = gate.views()["webcolors-annotations"]
    path = "tests/test_normalization.py"
    for files in (old, new):
        files[path] += "\nmetadata = webcolors.normalize_hex.__annotations__\n"
    pair = gate.AnalysisRequest(base={"files": old}, head={"files": new})
    prior = analyzer.analyze(pair)
    assert prior.recommendations
    assert gate.candidate.analyze(pair).recommendations == prior.recommendations


def test_replay_drift(gate, monkeypatch):
    monkeypatch.setattr(gate, "measure", lambda **kwargs: {})
    with pytest.raises(ValueError, match="Annotation impact drift"):
        gate.replay()

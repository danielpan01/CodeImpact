"""Failure-mode coverage for the frozen v7 dataset and replay gate."""

import copy
from pathlib import Path
from shutil import copytree

import pytest
from test_v6_evaluate import load, save

from codeimpact import v7_evaluate as v7
from codeimpact import v7_suite as suite
from codeimpact.fresh_evaluate import file_hash

CASE = "cases/parse_hyphenated_fields.json"


@pytest.fixture
def dataset(tmp_path):
    return copytree(v7.DIRECTORY, tmp_path / "real-v7")


@pytest.fixture(scope="module")
def observed():
    return v7.collect(v7.DIRECTORY)


def rehash(dataset, name):
    manifest = load(dataset / v7.FREEZE)
    manifest["files_sha256"][name] = file_hash(dataset / name)
    save(dataset / v7.FREEZE, manifest)


def test_v7_replays_frozen_measurement(observed, monkeypatch):
    monkeypatch.setattr(v7, "collect", lambda _: copy.deepcopy(observed))
    report = v7.evaluate_v7(v7.DIRECTORY)
    assert report["evaluation"]["regressions"] == []
    assert report["first_regressions"]
    assert report["independent_review"] == "pending"
    assert report["summary"]["test_count"] == 519
    assert report["summary"]["metrics"]["counts"] == {
        "tp": 22,
        "fp": 381,
        "fn": 0,
        "tn": 102,
        "unclassified_recommendations": 14,
    }


def test_v7_rejects_edited_frozen_source(dataset):
    path = dataset / CASE
    case = load(path)
    case["request"]["head"]["files"]["parse.py"] += "\n"
    save(path, case)
    with pytest.raises(ValueError, match="V7 frozen input changed"):
        v7.validate_frozen(dataset)


def test_v7_rejects_missing_source_with_a_matching_local_freeze(dataset):
    path = dataset / CASE
    case = load(path)
    del case["request"]["head"]["files"]["parse.py"]
    save(path, case)
    rehash(dataset, CASE)
    v7.validate_frozen(dataset)
    with pytest.raises(ValueError, match="complete supported Python tree"):
        v7.collect(dataset)


@pytest.mark.parametrize("missing", [True, False])
def test_v7_rejects_missing_or_overlapping_labels(dataset, missing):
    path = dataset / CASE
    case = load(path)
    symbol = next(iter(case["expected_affected"]))
    if missing:
        del case["expected_affected"][symbol]
    else:
        case["expected_unaffected"][symbol] = "Conflicting label"
    save(path, case)
    with pytest.raises(ValueError, match="Every head test needs|labels must be disjoint"):
        v7.collect(dataset)


def test_v7_rejects_engine_settings_drift(dataset):
    path = dataset / "analyzer.json"
    data = load(path)
    data["analysis_settings"]["token_cli"] = False
    save(path, data)
    rehash(dataset, "analyzer.json")
    with pytest.raises(ValueError, match="V7 analyzer identity, settings, or inventory differs"):
        v7.validate_frozen(dataset)


def test_v7_rejects_altered_candidate_order(dataset):
    path = dataset / "candidates.json"
    data = load(path)
    data["repositories"].reverse()
    save(path, data)
    rehash(dataset, "candidates.json")
    with pytest.raises(ValueError, match="V7 repository order or freshness differs"):
        v7.validate_frozen(dataset)


def test_v7_detects_evidence_drift(observed, monkeypatch):
    changed = copy.deepcopy(observed)
    analysis = changed["evaluation"]["cases"][0]["analysis"]
    rec = next(row for row in analysis["recommendations"] if row["evidence_edges"])
    edge = next(row for row in analysis["edges"] if row["id"] == rec["evidence_edges"][0])
    (edge["before"] + edge["after"])[0]["text"] += " Changed evidence"
    monkeypatch.setattr(v7, "collect", lambda _: changed)
    replay = v7.evaluate_v7(v7.DIRECTORY)
    assert replay["evaluation"]["regressions"] == [
        "V7 report differs from the frozen first measurement"
    ]


def test_v7_detects_discrepancy_drift(dataset, observed, monkeypatch):
    path = dataset / v7.BASELINE
    baseline = load(path)
    baseline["expected"]["parse_hyphenated_fields"]["false_positives"].pop()
    save(path, baseline)
    monkeypatch.setattr(v7, "collect", lambda _: copy.deepcopy(observed))
    replay = v7.evaluate_v7(dataset)
    assert replay["evaluation"]["regressions"] == [
        "V7 discrepancies differ from the recorded baseline"
    ]


@pytest.fixture
def verified_reference(observed, monkeypatch):
    monkeypatch.setattr(v7, "collect", lambda _: copy.deepcopy(observed))
    return v7.evaluate_v7(v7.DIRECTORY)


def test_v7_suite_rejects_missing_profile_before_analysis(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(suite, "SUCCESSORS", suite.SUCCESSORS[:-1])
    monkeypatch.setattr(v7, "evaluate_v7", lambda _: pytest.fail("unexpected analysis"))

    assert suite.main(["--output-dir", str(tmp_path)]) == 2
    assert "V7 suite profile inventory or order differs" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


def test_v7_suite_rejects_tampered_receipt(verified_reference, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(v7, "evaluate_v7", lambda _: verified_reference)
    project = tmp_path / "project"
    monkeypatch.setattr(suite.directives, "PROJECT", project)
    first = suite.SUCCESSORS[0]
    receipt_path = Path("datasets/real-v7-successors") / f"{first.standalone.NAME}.json"
    receipt = load(receipt_path)
    receipt["preservation_sha256"] = "0" * 64
    tampered = project / receipt_path
    tampered.parent.mkdir(parents=True)
    save(tampered, receipt)
    transition = project / first.transition
    transition.parent.mkdir(parents=True)
    transition.write_bytes(first.transition.read_bytes())

    output_dir = tmp_path / "reports"
    assert suite.main(["--output-dir", str(output_dir)]) == 2
    assert "format-directives-v1 preservation receipt changed" in capsys.readouterr().err
    assert {path.name for path in output_dir.iterdir()} == {v7.OUTPUT.name}


def test_v7_suite_rejects_predecessor_drift(verified_reference, monkeypatch, tmp_path, capsys):
    verified_reference["summary"]["selected_count"] += 1
    monkeypatch.setattr(v7, "evaluate_v7", lambda _: verified_reference)
    monkeypatch.setattr(
        suite.directives, "collect", lambda *args, **kwargs: pytest.fail("unexpected analysis")
    )

    assert suite.main(["--output-dir", str(tmp_path)]) == 2
    assert "format-directives-v1 predecessor replay differs" in capsys.readouterr().err
    assert {path.name for path in tmp_path.iterdir()} == {v7.OUTPUT.name}


def test_v7_suite_stops_on_successor_discrepancy(verified_reference, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(v7, "evaluate_v7", lambda _: verified_reference)
    monkeypatch.setattr(
        suite.directives,
        "measure",
        lambda *args: {"evaluation": {"regressions": ["successor evidence changed"]}},
    )

    assert suite.main(["--output-dir", str(tmp_path)]) == 2
    assert "successor evidence changed" in capsys.readouterr().err
    assert {path.name for path in tmp_path.iterdir()} == {v7.OUTPUT.name}


def test_v7_suite_reuses_each_verified_report_and_isolates_mutation(monkeypatch):
    analyzed = []

    def record(mode):
        analyzed.append(mode)
        return {"mode": mode, "evaluation": {"regressions": [], "cases": [{"path": ["original"]}]}}

    def successor(directory, previous, receipt, mode):
        assert previous["mode"] == analyzed[-1]
        assert previous["evaluation"] == {"regressions": [], "cases": [{"path": ["original"]}]}
        assert receipt.name == suite.SUCCESSORS[len(analyzed) - 1].standalone.NAME
        return record(mode)

    monkeypatch.setattr(v7, "evaluate_v7", lambda _: record(False))
    monkeypatch.setattr(suite.directives, "measure", successor)
    outputs = []
    for output, report in suite.evaluate_suite(v7.DIRECTORY):
        outputs.append(output)
        report["evaluation"]["cases"][0]["path"].clear()
        report["evaluation"]["regressions"].append("consumer mutation")

    assert len(outputs) == len(set(outputs)) == 20
    assert outputs == [v7.OUTPUT, *(p.standalone.OUTPUT for p in suite.SUCCESSORS)]
    assert analyzed == [False, *(p.mode for p in suite.SUCCESSORS)]

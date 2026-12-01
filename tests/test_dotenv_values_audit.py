"""Pin the two file-based dotenv traces and a separate production-only diagnostic."""

import json
from pathlib import Path

import pytest

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.models import AnalysisRequest

CASE = Path("datasets/real-v6/cases/dotenv_disable_loading.json")
TEST = "tests/test_main.py"
PACKAGE = "src/dotenv/__init__.py"
MAIN = "src/dotenv/main.py"


@pytest.fixture
def captured():
    return json.loads(CASE.read_bytes())["request"]


@pytest.mark.parametrize("name", ["test_dotenv_values_file", "test_dotenv_values_file_stream"])
def test_captured_values_candidates_keep_the_collection_path(captured, name):
    from codeimpact.dotenv_values_evaluate import production_paths

    request = AnalysisRequest.model_validate(captured)
    report = analyze(request)
    validate_report(request, report)
    sid = f"{TEST}::{name}"
    recommendation = next(item for item in report.recommendations if item.symbol == sid)
    assert recommendation.evidence_path == [sid, f"{TEST}::<module>"]
    assert recommendation.path_revision == "both"
    assert recommendation.score == 50
    assert production_paths(request)[sid] is None
    assert {
        (f"{TEST}::<module>", f"{PACKAGE}::<module>"),
        (f"{PACKAGE}::<module>", f"{MAIN}::<module>"),
    } <= {
        (edge.source, edge.target)
        for edge in report.edges
        if edge.kind == "import" and edge.before and edge.after
    }


def test_production_diagnostic_can_find_an_independent_call(captured):
    from codeimpact.dotenv_values_evaluate import production_paths

    for side in ("base", "head"):
        files = captured[side]["files"]
        files[TEST] = files[TEST].replace(
            "def test_dotenv_values_file(dotenv_path):\n",
            "def test_dotenv_values_file(dotenv_path):\n    dotenv.main.load_dotenv(dotenv_path)\n",
        )
    request = AnalysisRequest.model_validate(captured)
    paths = production_paths(request)
    sid = f"{TEST}::test_dotenv_values_file"
    assert paths[sid]
    assert paths[sid][-1] == f"{MAIN}::load_dotenv"
    assert paths[f"{TEST}::test_dotenv_values_file_stream"] is None


@pytest.mark.parametrize(
    "path, text",
    [
        ("tests/conftest.py", "@pytest.fixture\ndef tmp_path():\n    return custom_path()\n"),
        (TEST, "dotenv.dotenv_values = custom_values\n"),
    ],
)
def test_unproved_fixture_or_reexport_keeps_existing_evidence(captured, path, text):
    for side in ("base", "head"):
        files = captured[side]["files"]
        files[path] += "\n" + text
    request = AnalysisRequest.model_validate(captured)
    report = analyze(request)
    validate_report(request, report)
    assert {f"{TEST}::test_dotenv_values_file", f"{TEST}::test_dotenv_values_file_stream"} <= {
        rec.symbol for rec in report.recommendations
    }


def test_offline_gate_rejects_a_changed_predecessor(monkeypatch):
    from codeimpact import dotenv_values_evaluate as replay

    monkeypatch.setattr(replay, "evaluate_token_roundtrip", lambda _: {"evaluation": {}})
    with pytest.raises(ValueError, match="Dotenv values predecessor report changed"):
        replay.evaluate_dotenv_values(replay.DIRECTORY)

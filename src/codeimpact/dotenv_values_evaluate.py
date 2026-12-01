"""Replay the frozen dotenv values audit and isolate the production edit."""

from pathlib import Path
from typing import Any, cast

from codeimpact.analyzer import analyze
from codeimpact.evaluate import validate_report
from codeimpact.fresh_evaluate import PROJECT, file_hash
from codeimpact.holdout_evaluate import safe_file
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import main as real_main
from codeimpact.real_evaluate import read_metadata, require
from codeimpact.token_roundtrip_evaluate import evaluate_token_roundtrip
from codeimpact.v5_evaluate import file_digest
from codeimpact.v6_evaluate import DIRECTORY

AUDIT = "datasets/real-v6-audits/dotenv-values-v1.json"
AUDIT_SHA256 = "8aca3f0027667916e866cb0f077658f5c7cad745e0d1f58ffe20caa1cf48bb14"
OUTPUT = Path("reports/real-v6-dotenv-values-v1-evaluation.json")
TEST_MODULE = "tests/test_main.py"
CANDIDATES = tuple(
    f"{TEST_MODULE}::{name}"
    for name in ("test_dotenv_values_file", "test_dotenv_values_file_stream")
)


def production_paths(request: AnalysisRequest) -> dict[str, list[str] | None]:
    """Measure selection with the original test module on both sides, offline only."""
    files = {**request.head.files, TEST_MODULE: request.base.files[TEST_MODULE]}
    input_pair = request.model_copy(
        update={"head": request.head.model_copy(update={"files": files})}
    )
    report = analyze(input_pair)
    validate_report(input_pair, report)
    paths = {rec.symbol: rec.evidence_path for rec in report.recommendations}
    return {sid: paths.get(sid) for sid in CANDIDATES}


def evaluate_dotenv_values(directory: Path) -> dict[str, Any]:
    pin = safe_file(PROJECT, AUDIT)
    require(file_hash(pin) == AUDIT_SHA256, "Dotenv values audit changed")
    audit = cast(dict[str, Any], read_metadata(pin)[0])
    report = evaluate_token_roundtrip(directory)
    require(
        file_digest(report) == audit["predecessor_report_sha256"],
        "Dotenv values predecessor report changed",
    )
    case = next(
        row["case"] for row in report["evaluation"]["cases"] if row["case"]["id"] == audit["case"]
    )
    paths = production_paths(AnalysisRequest.model_validate(case["request"]))
    require(
        paths == {sid: row["production_only_path"] for sid, row in audit["candidates"].items()},
        "Dotenv values production-only evidence changed",
    )
    return {**report, "dotenv_values_audit": audit}


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_dotenv_values,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

"""Replay the tokenizer roundtrip audit without claiming a historical runner context."""

from pathlib import Path
from typing import Any, cast

from codeimpact.fresh_evaluate import PROJECT, file_hash
from codeimpact.holdout_evaluate import safe_file
from codeimpact.real_evaluate import main as real_main
from codeimpact.real_evaluate import read_metadata, require
from codeimpact.token_curly_escape_evaluate import evaluate_token_curly_escape
from codeimpact.v5_evaluate import file_digest
from codeimpact.v6_evaluate import DIRECTORY

AUDIT = "datasets/real-v6-audits/token-roundtrip-v1.json"
AUDIT_SHA256 = "80ce9cb024f0caf3527465275c5ed615a2d99411c8c168209022f9fe38957146"
OUTPUT = Path("reports/real-v6-token-roundtrip-v1-evaluation.json")


def read_audit(project: Path) -> dict[str, Any]:
    path = safe_file(project, AUDIT)
    require(file_hash(path) == AUDIT_SHA256, "Roundtrip audit changed")
    return cast(dict[str, Any], read_metadata(path)[0])


def evaluate_token_roundtrip(directory: Path) -> dict[str, Any]:
    audit = read_audit(PROJECT)
    report = evaluate_token_curly_escape(directory)
    require(
        file_digest(report) == audit["predecessor_report_sha256"],
        "Roundtrip predecessor report changed",
    )
    return {**report, "roundtrip_audit": audit}


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_token_roundtrip,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

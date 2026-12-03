"""Replay the bounded literal fixed-point successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_aligned_captures_evaluate import evaluate_format_aligned_captures
from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.fresh_evaluate import (
    FORMAT_FIXED_POINT_SOURCE_CHANGES,
    FORMAT_FIXED_POINT_TRANSITION,
    PROJECT,
    format_deferred_match_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-fixed-point-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_FIXED_POINT_SOURCE_CHANGES | {
    "src/codeimpact/format_fixed_point_evaluate.py",
}


def evaluate_format_fixed_point(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_FIXED_POINT_TRANSITION, SOURCES, format_deferred_match_source_hash
    )
    return measure(directory, evaluate_format_aligned_captures(directory), receipt, "fixed-point")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_fixed_point,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

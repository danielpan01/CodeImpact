"""Replay the bounded Parse untyped capture and flags successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_literal_escaping_evaluate import evaluate_format_literal_escaping
from codeimpact.fresh_evaluate import (
    FORMAT_UNTYPED_FLAGS_SOURCE_CHANGES,
    FORMAT_UNTYPED_FLAGS_TRANSITION,
    PROJECT,
    format_hyphenated_fields_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-untyped-flags-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_UNTYPED_FLAGS_SOURCE_CHANGES | {
    "src/codeimpact/format_untyped_flags_evaluate.py",
}


def evaluate_format_untyped_flags(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_UNTYPED_FLAGS_TRANSITION, SOURCES, format_hyphenated_fields_source_hash
    )
    return measure(directory, evaluate_format_literal_escaping(directory), receipt, "untyped-flags")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_untyped_flags,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

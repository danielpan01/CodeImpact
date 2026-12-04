"""Replay aligned and fixed-point captures across the Parse hyphenated-field edit."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_hyphenated_typed_evaluate import evaluate_format_hyphenated_typed
from codeimpact.fresh_evaluate import (
    FORMAT_HYPHENATED_ALIGNMENT_SOURCE_CHANGES,
    FORMAT_HYPHENATED_ALIGNMENT_TRANSITION,
    PROJECT,
    guarded_writes_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-hyphenated-alignment-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_HYPHENATED_ALIGNMENT_SOURCE_CHANGES | {
    "src/codeimpact/format_hyphenated_alignment_evaluate.py",
}


def evaluate_format_hyphenated_alignment(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_HYPHENATED_ALIGNMENT_TRANSITION, SOURCES, guarded_writes_source_hash
    )
    return measure(
        directory,
        evaluate_format_hyphenated_typed(directory),
        receipt,
        "hyphenated-alignment",
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_hyphenated_alignment,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

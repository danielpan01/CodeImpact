"""Replay typed and repeated captures across the Parse hyphenated-field edit."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_hyphenated_fields_evaluate import evaluate_format_hyphenated_fields
from codeimpact.fresh_evaluate import (
    FORMAT_HYPHENATED_TYPED_SOURCE_CHANGES,
    FORMAT_HYPHENATED_TYPED_TRANSITION,
    PROJECT,
    format_hyphenated_alignment_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-hyphenated-typed-captures-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_HYPHENATED_TYPED_SOURCE_CHANGES | {
    "src/codeimpact/format_hyphenated_typed_evaluate.py",
}


def evaluate_format_hyphenated_typed(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_HYPHENATED_TYPED_TRANSITION, SOURCES, format_hyphenated_alignment_source_hash
    )
    return measure(
        directory,
        evaluate_format_hyphenated_fields(directory),
        receipt,
        "hyphenated-typed-captures",
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_hyphenated_typed,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

"""Replay unreachable dictionary writes across two Schema edits."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_hyphenated_alignment_evaluate import evaluate_format_hyphenated_alignment
from codeimpact.fresh_evaluate import (
    GUARDED_WRITES_SOURCE_CHANGES,
    GUARDED_WRITES_TRANSITION,
    PROJECT,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "guarded-writes-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = GUARDED_WRITES_SOURCE_CHANGES | {
    "src/codeimpact/guarded_writes_evaluate.py",
    "src/codeimpact/guarded_writes.py",
}


def evaluate_guarded_writes(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(NAME, GUARDED_WRITES_TRANSITION, SOURCES)
    return measure(
        directory,
        evaluate_format_hyphenated_alignment(directory),
        receipt,
        "guarded-writes",
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_guarded_writes,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

"""Replay the bounded plain string capture successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_legacy_datetime_evaluate import evaluate_format_legacy_datetime
from codeimpact.fresh_evaluate import (
    FORMAT_PLAIN_CAPTURES_SOURCE_CHANGES,
    FORMAT_PLAIN_CAPTURES_TRANSITION,
    PROJECT,
    format_repeated_captures_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-plain-captures-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_PLAIN_CAPTURES_SOURCE_CHANGES | {
    "src/codeimpact/format_plain_captures_evaluate.py",
}


def evaluate_format_plain_captures(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_PLAIN_CAPTURES_TRANSITION, SOURCES, format_repeated_captures_source_hash
    )
    return measure(directory, evaluate_format_legacy_datetime(directory), receipt, "plain-captures")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_plain_captures,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

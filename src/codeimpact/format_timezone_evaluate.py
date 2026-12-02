"""Replay the bounded timezone-aware datetime successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_date_time_evaluate import evaluate_format_date_time
from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.fresh_evaluate import (
    FORMAT_TIMEZONE_SOURCE_CHANGES,
    FORMAT_TIMEZONE_TRANSITION,
    PROJECT,
    format_multi_date_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-timezone-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_TIMEZONE_SOURCE_CHANGES | {"src/codeimpact/format_timezone_evaluate.py"}


def evaluate_format_timezone(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_TIMEZONE_TRANSITION, SOURCES, format_multi_date_source_hash
    )
    return measure(directory, evaluate_format_date_time(directory), receipt, "timezone")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_timezone,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

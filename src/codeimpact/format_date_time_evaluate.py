"""Replay the bounded date-only and time-only successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import (
    evaluate_format_directives,
    measure,
    verified_receipt,
)
from codeimpact.fresh_evaluate import (
    FORMAT_DATE_TIME_SOURCE_CHANGES,
    FORMAT_DATE_TIME_TRANSITION,
    PROJECT,
    format_timezone_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-date-time-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_DATE_TIME_SOURCE_CHANGES | {"src/codeimpact/format_date_time_evaluate.py"}


def evaluate_format_date_time(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_DATE_TIME_TRANSITION, SOURCES, format_timezone_source_hash
    )
    return measure(directory, evaluate_format_directives(directory), receipt, "date-or-time")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_date_time,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

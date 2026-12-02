"""Replay the bounded literal date-capture successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_timezone_evaluate import evaluate_format_timezone
from codeimpact.fresh_evaluate import (
    FORMAT_MULTI_DATE_SOURCE_CHANGES,
    FORMAT_MULTI_DATE_TRANSITION,
    PROJECT,
    format_legacy_datetime_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-multi-date-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_MULTI_DATE_SOURCE_CHANGES | {"src/codeimpact/format_multi_date_evaluate.py"}


def evaluate_format_multi_date(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_MULTI_DATE_TRANSITION, SOURCES, format_legacy_datetime_source_hash
    )
    return measure(directory, evaluate_format_timezone(directory), receipt, "multi-date")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_multi_date,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

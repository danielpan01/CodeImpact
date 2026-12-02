"""Replay the bounded legacy datetime group-count successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_multi_date_evaluate import evaluate_format_multi_date
from codeimpact.fresh_evaluate import (
    FORMAT_LEGACY_DATETIME_SOURCE_CHANGES,
    FORMAT_LEGACY_DATETIME_TRANSITION,
    PROJECT,
    format_plain_captures_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-legacy-datetime-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_LEGACY_DATETIME_SOURCE_CHANGES | {
    "src/codeimpact/format_legacy_datetime_evaluate.py",
}


def evaluate_format_legacy_datetime(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_LEGACY_DATETIME_TRANSITION, SOURCES, format_plain_captures_source_hash
    )
    return measure(directory, evaluate_format_multi_date(directory), receipt, "legacy-datetime")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_legacy_datetime,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

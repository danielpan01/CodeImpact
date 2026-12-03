"""Replay the bounded literal Parse findall successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_deferred_match_evaluate import evaluate_format_deferred_match
from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.fresh_evaluate import (
    FORMAT_FINDALL_SOURCE_CHANGES,
    FORMAT_FINDALL_TRANSITION,
    PROJECT,
    format_eager_search_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-findall-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_FINDALL_SOURCE_CHANGES | {
    "src/codeimpact/format_findall_evaluate.py",
}


def evaluate_format_findall(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_FINDALL_TRANSITION, SOURCES, format_eager_search_source_hash
    )
    return measure(directory, evaluate_format_deferred_match(directory), receipt, "findall")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_findall,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

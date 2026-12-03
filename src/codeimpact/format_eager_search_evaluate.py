"""Replay the bounded eager Parse search successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_findall_evaluate import evaluate_format_findall
from codeimpact.fresh_evaluate import (
    FORMAT_EAGER_SEARCH_SOURCE_CHANGES,
    FORMAT_EAGER_SEARCH_TRANSITION,
    PROJECT,
    format_literal_escaping_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-eager-search-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_EAGER_SEARCH_SOURCE_CHANGES | {
    "src/codeimpact/format_eager_search_evaluate.py",
}


def evaluate_format_eager_search(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_EAGER_SEARCH_TRANSITION, SOURCES, format_literal_escaping_source_hash
    )
    return measure(directory, evaluate_format_findall(directory), receipt, "eager-search")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_eager_search,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

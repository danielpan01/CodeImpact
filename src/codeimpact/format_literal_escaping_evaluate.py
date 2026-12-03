"""Replay the bounded Parse literal escaping successor."""

from pathlib import Path
from typing import Any

from codeimpact.format_directives_evaluate import measure, verified_receipt
from codeimpact.format_eager_search_evaluate import evaluate_format_eager_search
from codeimpact.fresh_evaluate import (
    FORMAT_LITERAL_ESCAPING_SOURCE_CHANGES,
    FORMAT_LITERAL_ESCAPING_TRANSITION,
    PROJECT,
    format_untyped_flags_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v7_evaluate import DIRECTORY

NAME = "format-literal-escaping-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_LITERAL_ESCAPING_SOURCE_CHANGES | {
    "src/codeimpact/format_literal_escaping_evaluate.py",
}


def evaluate_format_literal_escaping(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_LITERAL_ESCAPING_TRANSITION, SOURCES, format_untyped_flags_source_hash
    )
    return measure(directory, evaluate_format_eager_search(directory), receipt, "literal-escaping")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_literal_escaping,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

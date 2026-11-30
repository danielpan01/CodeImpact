"""Replay the bounded named-escape regex initializer proof."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    REGEX_INITIALIZER_TRANSITION,
    token_operations_source_hash,
)
from codeimpact.pytest_registration_evaluate import evaluate_pytest_registration
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "regex-initializer-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_regex_initializer(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_pytest_registration(directory),
        verified_xml_receipt(NAME, REGEX_INITIALIZER_TRANSITION, token_operations_source_hash),
        "postprocessor",
        "tokenizer regex initializer",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
        regex_initializer=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_regex_initializer,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

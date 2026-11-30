"""Replay the bounded Token and Offset proof for the frozen v6 cases."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    TOKEN_OPERATIONS_TRANSITION,
    regex_helpers_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.regex_initializer_evaluate import evaluate_regex_initializer
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "token-operations-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_token_operations(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_regex_initializer(directory),
        verified_xml_receipt(NAME, TOKEN_OPERATIONS_TRANSITION, regex_helpers_source_hash),
        "postprocessor",
        "Token and Offset operations",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
        regex_initializer=True,
        token_operations=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_token_operations,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

"""Replay additive pytest registration against its own v6 receipt."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    PYTEST_REGISTRATION_TRANSITION,
    regex_initializer_source_hash,
)
from codeimpact.middle_tokens_evaluate import evaluate_middle_tokens
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "pytest-registration-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_pytest_registration(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_middle_tokens(directory),
        verified_xml_receipt(NAME, PYTEST_REGISTRATION_TRANSITION, regex_initializer_source_hash),
        "postprocessor",
        "additive pytest registration",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_pytest_registration,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

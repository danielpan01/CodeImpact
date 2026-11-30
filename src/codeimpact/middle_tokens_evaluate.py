"""Replay the v6 tokenizer middle-token proof against its own receipt."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    MIDDLE_TOKENS_TRANSITION,
    PROJECT,
    pytest_registration_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.usecwd_evaluate import evaluate_usecwd
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "tokenize-middle-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_middle_tokens(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_usecwd(directory),
        verified_xml_receipt(NAME, MIDDLE_TOKENS_TRANSITION, pytest_registration_source_hash),
        "postprocessor",
        "tokenizer middle-token",
        usecwd=True,
        middle_tokens=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_middle_tokens,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

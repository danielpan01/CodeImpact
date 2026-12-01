"""Replay bounded proof for tests consuming fresh tokenizer output."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    TOKEN_PIPELINES_TRANSITION,
    token_string_parts_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.regex_helpers_evaluate import evaluate_regex_helpers
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "token-pipelines-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_token_pipelines(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_regex_helpers(directory),
        verified_xml_receipt(NAME, TOKEN_PIPELINES_TRANSITION, token_string_parts_source_hash),
        "postprocessor",
        "fresh tokenizer output",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
        regex_initializer=True,
        token_operations=True,
        regex_helpers=True,
        token_pipelines=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_token_pipelines,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

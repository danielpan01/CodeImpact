"""Replay the bounded version-guarded f-string proof."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    TOKEN_VERSIONED_FSTRINGS_TRANSITION,
    token_cli_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.token_adjacent_strings_evaluate import evaluate_token_adjacent_strings
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "token-versioned-fstrings-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_token_versioned_fstrings(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_token_adjacent_strings(directory),
        verified_xml_receipt(NAME, TOKEN_VERSIONED_FSTRINGS_TRANSITION, token_cli_source_hash),
        "postprocessor",
        "version-gated f-string tokenization",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
        regex_initializer=True,
        token_operations=True,
        regex_helpers=True,
        token_pipelines=True,
        token_string_parts=True,
        token_adjacent_strings=True,
        token_versioned_fstrings=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_token_versioned_fstrings,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

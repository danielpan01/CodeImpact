"""Replay the bounded parenthesized string and call-boundary proof."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    TOKEN_STRING_PARTS_TRANSITION,
    token_adjacent_strings_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.token_pipelines_evaluate import evaluate_token_pipelines
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "token-string-parts-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_token_string_parts(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_token_pipelines(directory),
        verified_xml_receipt(
            NAME, TOKEN_STRING_PARTS_TRANSITION, token_adjacent_strings_source_hash
        ),
        "postprocessor",
        "parenthesized tokenizer string parts",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
        regex_initializer=True,
        token_operations=True,
        regex_helpers=True,
        token_pipelines=True,
        token_string_parts=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_token_string_parts,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

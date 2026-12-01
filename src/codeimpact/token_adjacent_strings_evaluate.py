"""Replay bounded reachability for ordinary adjacent and multiline strings."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    TOKEN_ADJACENT_STRINGS_TRANSITION,
    token_versioned_fstrings_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.token_string_parts_evaluate import evaluate_token_string_parts
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "token-adjacent-strings-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_token_adjacent_strings(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_token_string_parts(directory),
        verified_xml_receipt(
            NAME, TOKEN_ADJACENT_STRINGS_TRANSITION, token_versioned_fstrings_source_hash
        ),
        "postprocessor",
        "adjacent and multiline tokenizer strings",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
        regex_initializer=True,
        token_operations=True,
        regex_helpers=True,
        token_pipelines=True,
        token_string_parts=True,
        token_adjacent_strings=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_token_adjacent_strings,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

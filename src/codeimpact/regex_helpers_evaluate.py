"""Replay the bounded unchanged regex helper proof for the frozen v6 cases."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import PROJECT, REGEX_HELPERS_TRANSITION, token_pipelines_source_hash
from codeimpact.real_evaluate import main as real_main
from codeimpact.token_operations_evaluate import evaluate_token_operations
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "regex-helpers-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_regex_helpers(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_token_operations(directory),
        verified_xml_receipt(NAME, REGEX_HELPERS_TRANSITION, token_pipelines_source_hash),
        "postprocessor",
        "unchanged tokenizer regex helpers",
        usecwd=True,
        middle_tokens=True,
        pytest_registration=True,
        regex_initializer=True,
        token_operations=True,
        regex_helpers=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_regex_helpers,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

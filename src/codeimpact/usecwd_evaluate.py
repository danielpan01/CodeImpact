"""Replay the bounded find_dotenv usecwd rule against the frozen v6 inputs."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import PROJECT, USECWD_TRANSITION, middle_tokens_source_hash
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt
from codeimpact.xml_postprocessor_evaluate import evaluate_xml_postprocessor

NAME = "dotenv-usecwd-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_usecwd(directory: Path) -> dict[str, Any]:
    return measure_xml(
        directory,
        evaluate_xml_postprocessor(directory),
        verified_xml_receipt(NAME, USECWD_TRANSITION, middle_tokens_source_hash),
        "postprocessor",
        "dotenv usecwd",
        usecwd=True,
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_usecwd,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

"""Replay the local XML postprocessor refinement against a separate receipt."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import PROJECT, XML_POSTPROCESSOR_TRANSITION, usecwd_source_hash
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_cdata_callback_evaluate import evaluate_xml_cdata_callback
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt

NAME = "xml-postprocessor-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_xml_postprocessor(directory: Path) -> dict[str, Any]:
    receipt = verified_xml_receipt(NAME, XML_POSTPROCESSOR_TRANSITION, usecwd_source_hash)
    return measure_xml(
        directory,
        evaluate_xml_cdata_callback(directory),
        receipt,
        "postprocessor",
        "XML postprocessor",
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_xml_postprocessor,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

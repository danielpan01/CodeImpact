"""Replay the bounded local CDATA callback refinement against a separate receipt."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    XML_CDATA_CALLBACK_TRANSITION,
    xml_postprocessor_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt
from codeimpact.xml_selective_cdata_evaluate import evaluate_xml_selective_cdata

NAME = "xml-cdata-callback-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_xml_cdata_callback(directory: Path) -> dict[str, Any]:
    receipt = verified_xml_receipt(
        NAME, XML_CDATA_CALLBACK_TRANSITION, xml_postprocessor_source_hash
    )
    return measure_xml(
        directory,
        evaluate_xml_selective_cdata(directory),
        receipt,
        "cdata-callback",
        "XML CDATA callback",
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_xml_cdata_callback,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

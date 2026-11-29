"""Replay the v6 XML selective CDATA refinement against a separate receipt."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    XML_SELECTIVE_CDATA_TRANSITION,
    xml_cdata_callback_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt
from codeimpact.xml_text_formatting_evaluate import evaluate_xml_text_formatting

NAME = "xml-selective-cdata-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_xml_selective_cdata(directory: Path) -> dict[str, Any]:
    receipt = verified_xml_receipt(
        NAME, XML_SELECTIVE_CDATA_TRANSITION, xml_cdata_callback_source_hash
    )
    return measure_xml(
        directory,
        evaluate_xml_text_formatting(directory),
        receipt,
        "selective-cdata",
        "XML selective CDATA",
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_xml_selective_cdata,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

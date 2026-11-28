"""Replay the v6 XML formatting refinement against a separate receipt."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    XML_FORMATTING_TRANSITION,
    xml_attr_prefix_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import (
    evaluate_xml_declaration,
    measure_xml,
    verified_xml_receipt,
)

NAME = "xml-formatting-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_xml_formatting(directory: Path) -> dict[str, Any]:
    receipt = verified_xml_receipt(NAME, XML_FORMATTING_TRANSITION, xml_attr_prefix_source_hash)
    return measure_xml(
        directory, evaluate_xml_declaration(directory), receipt, "formatting", "XML formatting"
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_xml_formatting,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

"""Replay the v6 XML attribute-prefix refinement against a separate receipt."""

from pathlib import Path
from typing import Any

from codeimpact.fresh_evaluate import (
    PROJECT,
    XML_ATTR_PREFIX_TRANSITION,
    xml_text_formatting_source_hash,
)
from codeimpact.real_evaluate import main as real_main
from codeimpact.v6_evaluate import DIRECTORY
from codeimpact.xml_declaration_evaluate import measure_xml, verified_xml_receipt
from codeimpact.xml_formatting_evaluate import evaluate_xml_formatting

NAME = "xml-attr-prefix-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


def evaluate_xml_attr_prefix(directory: Path) -> dict[str, Any]:
    receipt = verified_xml_receipt(
        NAME, XML_ATTR_PREFIX_TRANSITION, xml_text_formatting_source_hash
    )
    return measure_xml(
        directory, evaluate_xml_formatting(directory), receipt, "attr-prefix", "XML attr_prefix"
    )


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_xml_attr_prefix,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

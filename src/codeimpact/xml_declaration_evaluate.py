"""Replay the v6 declaration-handler refinement against a separate receipt."""

from pathlib import Path
from typing import Any, Literal

from codeimpact.corpus import StrictModel
from codeimpact.equality_evaluate import Delta, changes
from codeimpact.fresh_evaluate import PROJECT, XML_DECLARATION_TRANSITION, file_hash
from codeimpact.holdout_evaluate import safe_file
from codeimpact.real_evaluate import SHA256, require
from codeimpact.real_evaluate import main as real_main
from codeimpact.v5_evaluate import file_digest, metadata
from codeimpact.v6_evaluate import DIRECTORY, collect, evaluate_v6

NAME = "xml-declaration-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")
RECEIPT = f"datasets/real-v6-successors/{NAME}.json"


class Receipt(StrictModel):
    schema_version: Literal["1.0"]
    name: Literal["xml-declaration-v1"]
    preservation_sha256: SHA256
    predecessor_report_sha256: SHA256
    report_sha256: SHA256
    cases: dict[str, Delta]


def evaluate_xml_declaration(directory: Path) -> dict[str, Any]:
    receipt = Receipt.model_validate(metadata(PROJECT, RECEIPT))
    transition = safe_file(PROJECT, XML_DECLARATION_TRANSITION.as_posix())
    require(
        file_hash(transition) == receipt.preservation_sha256, "XML preservation receipt changed"
    )
    recorded = metadata(PROJECT, XML_DECLARATION_TRANSITION.as_posix())
    for path, digest in sorted(recorded["current_sources_sha256"].items()):
        require(
            file_hash(safe_file(PROJECT, path)) == digest, f"XML successor source changed: {path}"
        )
    before = evaluate_v6(directory)
    require(
        not before["evaluation"]["regressions"]
        and file_digest(before) == receipt.predecessor_report_sha256,
        "XML predecessor replay differs",
    )
    after = collect(directory, xml_declaration=True)
    delta = changes(before, after)
    after["evaluation"]["regressions"] = (
        ["XML declaration replay differs from the successor receipt"]
        if file_digest(after) != receipt.report_sha256 or delta != receipt.cases
        else []
    )
    after.update(
        successor=NAME,
        predecessor_report_sha256=receipt.predecessor_report_sha256,
        successor_report_sha256=receipt.report_sha256,
        delta={cid: item.model_dump(mode="json") for cid, item in delta.items()},
    )
    return after


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_xml_declaration,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

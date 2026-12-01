"""Replay the v6 declaration-handler refinement against a separate receipt."""

from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal

from codeimpact.corpus import StrictModel
from codeimpact.equality_evaluate import Delta, changes
from codeimpact.fresh_evaluate import (
    PROJECT,
    XML_DECLARATION_TRANSITION,
    file_hash,
    xml_formatting_source_hash,
)
from codeimpact.holdout_evaluate import safe_file
from codeimpact.real_evaluate import SHA256, require
from codeimpact.real_evaluate import main as real_main
from codeimpact.v5_evaluate import file_digest, metadata
from codeimpact.v6_evaluate import DIRECTORY, collect, evaluate_v6
from codeimpact.xml_declaration import XMLDeclarationMode

NAME = "xml-declaration-v1"
OUTPUT = Path(f"reports/real-v6-{NAME}-evaluation.json")


class Receipt(StrictModel):
    schema_version: Literal["1.0"]
    name: Literal[
        "xml-declaration-v1",
        "xml-formatting-v1",
        "xml-attr-prefix-v1",
        "xml-text-formatting-v1",
        "xml-selective-cdata-v1",
        "xml-cdata-callback-v1",
        "xml-postprocessor-v1",
        "dotenv-usecwd-v1",
        "tokenize-middle-v1",
        "pytest-registration-v1",
        "regex-initializer-v1",
        "token-operations-v1",
        "regex-helpers-v1",
        "token-pipelines-v1",
        "token-string-parts-v1",
        "token-adjacent-strings-v1",
        "token-versioned-fstrings-v1",
        "token-cli-v1",
        "token-curly-escape-v1",
    ]
    preservation_sha256: SHA256
    predecessor_report_sha256: SHA256
    report_sha256: SHA256
    cases: dict[str, Delta]


def verified_xml_receipt(
    name: str,
    transition_path: Path,
    source_hash: Callable[[Path, str, str], str] | None = None,
) -> Receipt:
    receipt = Receipt.model_validate(metadata(PROJECT, f"datasets/real-v6-successors/{name}.json"))
    require(receipt.name == name, f"Wrong successor for {name}")
    transition = safe_file(PROJECT, transition_path.as_posix())
    require(
        file_hash(transition) == receipt.preservation_sha256, f"{name} preservation receipt changed"
    )
    recorded = metadata(PROJECT, transition_path.as_posix())
    for path, digest in sorted(recorded["current_sources_sha256"].items()):
        actual = file_hash(safe_file(PROJECT, path))
        if source_hash:
            actual = source_hash(PROJECT, path, actual)
        require(actual == digest, f"{name} source changed: {path}")
    return receipt


def measure_xml(
    directory: Path,
    before: dict[str, Any],
    receipt: Receipt,
    mode: XMLDeclarationMode,
    title: str,
    *,
    usecwd: bool = False,
    middle_tokens: bool = False,
    pytest_registration: bool = False,
    regex_initializer: bool = False,
    token_operations: bool = False,
    regex_helpers: bool = False,
    token_pipelines: bool = False,
    token_string_parts: bool = False,
    token_adjacent_strings: bool = False,
    token_versioned_fstrings: bool = False,
    token_cli: bool = False,
    token_curly_escape: bool = False,
) -> dict[str, Any]:
    require(
        not before["evaluation"]["regressions"]
        and file_digest(before) == receipt.predecessor_report_sha256,
        f"{title} predecessor replay differs",
    )
    after = collect(
        directory,
        xml_declaration=mode,
        usecwd=usecwd,
        middle_tokens=middle_tokens,
        pytest_registration=pytest_registration,
        regex_initializer=regex_initializer,
        token_operations=token_operations,
        regex_helpers=regex_helpers,
        token_pipelines=token_pipelines,
        token_string_parts=token_string_parts,
        token_adjacent_strings=token_adjacent_strings,
        token_versioned_fstrings=token_versioned_fstrings,
        token_cli=token_cli,
        token_curly_escape=token_curly_escape,
    )
    delta = changes(before, after)
    after["evaluation"]["regressions"] = (
        [f"{title} replay differs from the successor receipt"]
        if file_digest(after) != receipt.report_sha256 or delta != receipt.cases
        else []
    )
    after.update(
        successor=receipt.name,
        predecessor_report_sha256=receipt.predecessor_report_sha256,
        successor_report_sha256=receipt.report_sha256,
        delta={cid: item.model_dump(mode="json") for cid, item in delta.items()},
    )
    return after


def evaluate_xml_declaration(directory: Path) -> dict[str, Any]:
    receipt = verified_xml_receipt(NAME, XML_DECLARATION_TRANSITION, xml_formatting_source_hash)
    return measure_xml(directory, evaluate_v6(directory), receipt, True, "XML declaration")


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_xml_declaration,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

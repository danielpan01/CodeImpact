"""Verify pinned v7 Parse refinements against their receipts."""

from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal

from codeimpact.corpus import StrictModel
from codeimpact.equality_evaluate import Delta, changes
from codeimpact.format_directives import FormatDirectiveMode
from codeimpact.fresh_evaluate import (
    FORMAT_DIRECTIVES_SOURCE_CHANGES,
    FORMAT_DIRECTIVES_TRANSITION,
    PROJECT,
    file_hash,
    filename_source_hash,
    format_date_time_source_hash,
)
from codeimpact.holdout_evaluate import safe_file
from codeimpact.real_evaluate import SHA256, require
from codeimpact.real_evaluate import main as real_main
from codeimpact.v5_evaluate import file_digest, metadata
from codeimpact.v7_evaluate import DIRECTORY, collect, evaluate_v7

NAME = "format-directives-v1"
OUTPUT = Path(f"reports/real-v7-{NAME}-evaluation.json")
SOURCES = FORMAT_DIRECTIVES_SOURCE_CHANGES | {
    "src/codeimpact/format_directives.py",
    "src/codeimpact/format_directives_evaluate.py",
    "src/codeimpact/v7_evaluate.py",
}


class Receipt(StrictModel):
    schema_version: Literal["1.0"]
    name: Literal[
        "format-directives-v1",
        "format-date-time-v1",
        "format-timezone-v1",
        "format-multi-date-v1",
        "format-legacy-datetime-v1",
        "format-plain-captures-v1",
        "format-repeated-captures-v1",
        "format-typed-captures-v1",
        "format-aligned-captures-v1",
        "format-fixed-point-v1",
        "format-deferred-match-v1",
        "format-findall-v1",
        "format-eager-search-v1",
        "format-literal-escaping-v1",
        "format-untyped-flags-v1",
        "format-hyphenated-fields-v1",
        "format-hyphenated-typed-captures-v1",
        "format-hyphenated-alignment-v1",
        "guarded-writes-v1",
    ]
    preservation_sha256: SHA256
    predecessor_report_sha256: SHA256
    report_sha256: SHA256
    cases: dict[str, Delta]


def verified_receipt(
    name: str,
    transition: Path,
    expected_sources: set[str],
    source_hash: Callable[[Path, str, str], str] | None = None,
) -> Receipt:
    receipt = Receipt.model_validate(metadata(PROJECT, f"datasets/real-v7-successors/{name}.json"))
    require(receipt.name == name, f"Wrong successor receipt for {name}")
    require(
        file_hash(safe_file(PROJECT, transition.as_posix())) == receipt.preservation_sha256,
        f"{name} preservation receipt changed",
    )
    sources = metadata(PROJECT, transition.as_posix())["current_sources_sha256"]
    require(set(sources) == expected_sources, f"{name} source inventory differs")
    for path, expected in sorted(sources.items()):
        actual = file_hash(safe_file(PROJECT, path))
        actual = filename_source_hash(PROJECT, path, actual)
        if source_hash is not None:
            actual = source_hash(PROJECT, path, actual)
        require(actual == expected, f"{name} source changed: {path}")
    return receipt


def measure(
    directory: Path, before: dict[str, Any], receipt: Receipt, mode: FormatDirectiveMode
) -> dict[str, Any]:
    require(
        not before["evaluation"]["regressions"]
        and file_digest(before) == receipt.predecessor_report_sha256,
        f"{receipt.name} predecessor replay differs",
    )
    after = collect(directory, format_directives=mode)
    delta = changes(before, after)
    after["evaluation"]["regressions"] = (
        [f"{receipt.name} replay differs from its successor receipt"]
        if file_digest(after) != receipt.report_sha256 or delta != receipt.cases
        else []
    )
    return after | {
        "successor": receipt.name,
        "predecessor_report_sha256": receipt.predecessor_report_sha256,
        "successor_report_sha256": receipt.report_sha256,
        "delta": {cid: item.model_dump(mode="json") for cid, item in delta.items()},
    }


def evaluate_format_directives(directory: Path) -> dict[str, Any]:
    receipt = verified_receipt(
        NAME, FORMAT_DIRECTIVES_TRANSITION, SOURCES, format_date_time_source_hash
    )
    return measure(directory, evaluate_v7(directory), receipt, True)


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_format_directives,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

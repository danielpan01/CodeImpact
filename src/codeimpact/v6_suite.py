"""Replay every pinned v6 profile and audit in one offline invocation."""

import argparse
import sys
from collections.abc import Callable, Iterator
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, cast, get_args

from codeimpact import (
    dotenv_values_evaluate,
    middle_tokens_evaluate,
    pytest_registration_evaluate,
    regex_helpers_evaluate,
    regex_initializer_evaluate,
    token_adjacent_strings_evaluate,
    token_cli_evaluate,
    token_curly_escape_evaluate,
    token_operations_evaluate,
    token_pipelines_evaluate,
    token_roundtrip_evaluate,
    token_string_parts_evaluate,
    token_versioned_fstrings_evaluate,
    usecwd_evaluate,
    v6_evaluate,
    xml_attr_prefix_evaluate,
    xml_cdata_callback_evaluate,
    xml_declaration_evaluate,
    xml_formatting_evaluate,
    xml_postprocessor_evaluate,
    xml_selective_cdata_evaluate,
    xml_text_formatting_evaluate,
)
from codeimpact import fresh_evaluate as preservation
from codeimpact.holdout_evaluate import safe_file
from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import main as real_main
from codeimpact.real_evaluate import read_metadata, require
from codeimpact.v5_evaluate import file_digest
from codeimpact.xml_declaration import XMLDeclarationMode


class StandaloneSuccessor(Protocol):
    NAME: str
    OUTPUT: Path


@dataclass(frozen=True)
class Successor:
    standalone: StandaloneSuccessor
    source_hash: Callable[[Path, str, str], str]
    mode: XMLDeclarationMode = "postprocessor"
    enable: str | None = None


# Each stage consumes the preceding report. Tokenizer and dotenv options
# remain enabled through the rest of the measurement chain.
SUCCESSORS = (
    Successor(xml_declaration_evaluate, preservation.xml_formatting_source_hash, mode=True),
    Successor(xml_formatting_evaluate, preservation.xml_attr_prefix_source_hash, mode="formatting"),
    Successor(
        xml_attr_prefix_evaluate, preservation.xml_text_formatting_source_hash, mode="attr-prefix"
    ),
    Successor(
        xml_text_formatting_evaluate,
        preservation.xml_selective_cdata_source_hash,
        mode="text-formatting",
    ),
    Successor(
        xml_selective_cdata_evaluate,
        preservation.xml_cdata_callback_source_hash,
        mode="selective-cdata",
    ),
    Successor(
        xml_cdata_callback_evaluate,
        preservation.xml_postprocessor_source_hash,
        mode="cdata-callback",
    ),
    Successor(xml_postprocessor_evaluate, preservation.usecwd_source_hash),
    Successor(usecwd_evaluate, preservation.middle_tokens_source_hash, enable="usecwd"),
    Successor(
        middle_tokens_evaluate, preservation.pytest_registration_source_hash, enable="middle_tokens"
    ),
    Successor(
        pytest_registration_evaluate,
        preservation.regex_initializer_source_hash,
        enable="pytest_registration",
    ),
    Successor(
        regex_initializer_evaluate,
        preservation.token_operations_source_hash,
        enable="regex_initializer",
    ),
    Successor(
        token_operations_evaluate, preservation.regex_helpers_source_hash, enable="token_operations"
    ),
    Successor(
        regex_helpers_evaluate, preservation.token_pipelines_source_hash, enable="regex_helpers"
    ),
    Successor(
        token_pipelines_evaluate,
        preservation.token_string_parts_source_hash,
        enable="token_pipelines",
    ),
    Successor(
        token_string_parts_evaluate,
        preservation.token_adjacent_strings_source_hash,
        enable="token_string_parts",
    ),
    Successor(
        token_adjacent_strings_evaluate,
        preservation.token_versioned_fstrings_source_hash,
        enable="token_adjacent_strings",
    ),
    Successor(
        token_versioned_fstrings_evaluate,
        preservation.token_cli_source_hash,
        enable="token_versioned_fstrings",
    ),
    Successor(token_cli_evaluate, preservation.token_curly_escape_source_hash, enable="token_cli"),
    Successor(
        token_curly_escape_evaluate,
        preservation.format_directive_source_hash,
        enable="token_curly_escape",
    ),
)


def verified_copy(report: dict[str, Any]) -> dict[str, Any]:
    regressions = report["evaluation"]["regressions"]
    require(not regressions, "\n".join(regressions))
    # An emitted report must not share mutable evidence with the predecessor.
    return deepcopy(report)


def roundtrip_report(previous: dict[str, Any]) -> dict[str, Any]:
    audit = token_roundtrip_evaluate.read_audit(preservation.PROJECT)
    require(
        file_digest(previous) == audit["predecessor_report_sha256"],
        "Roundtrip predecessor report changed",
    )
    return {**previous, "roundtrip_audit": audit}


def dotenv_values_report(previous: dict[str, Any]) -> dict[str, Any]:
    dotenv = dotenv_values_evaluate
    pin = safe_file(preservation.PROJECT, dotenv.AUDIT)
    require(preservation.file_hash(pin) == dotenv.AUDIT_SHA256, "Dotenv values audit changed")
    audit = cast(dict[str, Any], read_metadata(pin)[0])
    require(
        file_digest(previous) == audit["predecessor_report_sha256"],
        "Dotenv values predecessor report changed",
    )
    case = next(
        row["case"] for row in previous["evaluation"]["cases"] if row["case"]["id"] == audit["case"]
    )
    paths = dotenv.production_paths(AnalysisRequest.model_validate(case["request"]))
    require(
        paths == {sid: row["production_only_path"] for sid, row in audit["candidates"].items()},
        "Dotenv values production-only evidence changed",
    )
    return {**previous, "dotenv_values_audit": audit}


def evaluate_suite(directory: Path) -> Iterator[tuple[Path, dict[str, Any]]]:
    evaluator = xml_declaration_evaluate
    expected = get_args(evaluator.Receipt.model_fields["name"].annotation)
    require(
        tuple(profile.standalone.NAME for profile in SUCCESSORS) == expected,
        "V6 suite profile inventory or order differs from the successor receipt sequence",
    )
    previous = v6_evaluate.evaluate_v6(directory)
    yield v6_evaluate.OUTPUT, verified_copy(previous)
    enabled: dict[str, bool] = {}
    for profile in SUCCESSORS:
        name = profile.standalone.NAME
        transition = Path("benchmarks") / f"{name}-preservation.json"
        receipt = evaluator.verified_xml_receipt(name, transition, profile.source_hash)
        if profile.enable is not None:
            enabled[profile.enable] = True
        previous = evaluator.measure_xml(
            directory, previous, receipt, profile.mode, name, **enabled
        )
        yield profile.standalone.OUTPUT, verified_copy(previous)
    previous = roundtrip_report(previous)
    yield token_roundtrip_evaluate.OUTPUT, verified_copy(previous)
    yield dotenv_values_evaluate.OUTPUT, verified_copy(dotenv_values_report(previous))


def write_profile(directory: Path, output: Path, report: dict[str, Any]) -> int:
    print(f"V6 profile {output.name}", flush=True)
    return real_main(
        [],
        evaluator=lambda _: report,
        default_corpus=directory,
        default_output=output,
        protected_inputs=tuple(
            preservation.PROJECT / name for name in ("corpus", "datasets", "benchmarks")
        ),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=v6_evaluate.DIRECTORY)
    parser.add_argument("--output-dir", type=Path, default=v6_evaluate.OUTPUT.parent)
    args = parser.parse_args(argv)
    count = 0
    try:
        for output, report in evaluate_suite(args.corpus):
            status = write_profile(args.corpus, args.output_dir / output.name, report)
            if status:
                return status
            count += 1
    except (OSError, ValueError, RecursionError) as exc:
        print(f"V6 suite error: {exc}", file=sys.stderr)
        return 2
    print(f"V6 suite: {count} profiles verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

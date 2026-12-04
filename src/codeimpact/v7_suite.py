"""Replay every pinned v7 profile in order in a single invocation."""

import argparse
import sys
from collections.abc import Callable, Iterator
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, get_args

from codeimpact import (
    format_aligned_captures_evaluate as aligned,
)
from codeimpact import (
    format_date_time_evaluate as date_time,
)
from codeimpact import (
    format_deferred_match_evaluate as deferred_match,
)
from codeimpact import (
    format_directives_evaluate as directives,
)
from codeimpact import (
    format_eager_search_evaluate as eager_search,
)
from codeimpact import (
    format_findall_evaluate as findall,
)
from codeimpact import (
    format_fixed_point_evaluate as fixed_point,
)
from codeimpact import (
    format_hyphenated_alignment_evaluate as hyphenated_alignment,
)
from codeimpact import (
    format_hyphenated_fields_evaluate as hyphenated_fields,
)
from codeimpact import (
    format_hyphenated_typed_evaluate as hyphenated_typed,
)
from codeimpact import (
    format_legacy_datetime_evaluate as legacy_datetime,
)
from codeimpact import (
    format_literal_escaping_evaluate as literal_escaping,
)
from codeimpact import (
    format_multi_date_evaluate as multi_date,
)
from codeimpact import (
    format_plain_captures_evaluate as plain_captures,
)
from codeimpact import (
    format_repeated_captures_evaluate as repeated_captures,
)
from codeimpact import (
    format_timezone_evaluate as timezone,
)
from codeimpact import (
    format_typed_captures_evaluate as typed_captures,
)
from codeimpact import (
    format_untyped_flags_evaluate as untyped_flags,
)
from codeimpact import (
    fresh_evaluate as preservation,
)
from codeimpact import guarded_writes_evaluate
from codeimpact import (
    v7_evaluate as reference,
)
from codeimpact.format_directives import FormatDirectiveMode
from codeimpact.real_evaluate import main as real_main
from codeimpact.real_evaluate import require


class StandaloneProfile(Protocol):
    NAME: str
    OUTPUT: Path
    SOURCES: set[str]


@dataclass(frozen=True)
class Successor:
    standalone: StandaloneProfile
    mode: FormatDirectiveMode
    transition: Path
    source_hash: Callable[[Path, str, str], str] | None = None


SUCCESSORS = (
    Successor(
        directives,
        True,
        preservation.FORMAT_DIRECTIVES_TRANSITION,
        preservation.format_date_time_source_hash,
    ),
    Successor(
        date_time,
        "date-or-time",
        preservation.FORMAT_DATE_TIME_TRANSITION,
        preservation.format_timezone_source_hash,
    ),
    Successor(
        timezone,
        "timezone",
        preservation.FORMAT_TIMEZONE_TRANSITION,
        preservation.format_multi_date_source_hash,
    ),
    Successor(
        multi_date,
        "multi-date",
        preservation.FORMAT_MULTI_DATE_TRANSITION,
        preservation.format_legacy_datetime_source_hash,
    ),
    Successor(
        legacy_datetime,
        "legacy-datetime",
        preservation.FORMAT_LEGACY_DATETIME_TRANSITION,
        preservation.format_plain_captures_source_hash,
    ),
    Successor(
        plain_captures,
        "plain-captures",
        preservation.FORMAT_PLAIN_CAPTURES_TRANSITION,
        preservation.format_repeated_captures_source_hash,
    ),
    Successor(
        repeated_captures,
        "repeated-captures",
        preservation.FORMAT_REPEATED_CAPTURES_TRANSITION,
        preservation.format_typed_captures_source_hash,
    ),
    Successor(
        typed_captures,
        "typed-captures",
        preservation.FORMAT_TYPED_CAPTURES_TRANSITION,
        preservation.format_aligned_captures_source_hash,
    ),
    Successor(
        aligned,
        "aligned-captures",
        preservation.FORMAT_ALIGNED_CAPTURES_TRANSITION,
        preservation.format_fixed_point_source_hash,
    ),
    Successor(
        fixed_point,
        "fixed-point",
        preservation.FORMAT_FIXED_POINT_TRANSITION,
        preservation.format_deferred_match_source_hash,
    ),
    Successor(
        deferred_match,
        "deferred-match",
        preservation.FORMAT_DEFERRED_MATCH_TRANSITION,
        preservation.format_findall_source_hash,
    ),
    Successor(
        findall,
        "findall",
        preservation.FORMAT_FINDALL_TRANSITION,
        preservation.format_eager_search_source_hash,
    ),
    Successor(
        eager_search,
        "eager-search",
        preservation.FORMAT_EAGER_SEARCH_TRANSITION,
        preservation.format_literal_escaping_source_hash,
    ),
    Successor(
        literal_escaping,
        "literal-escaping",
        preservation.FORMAT_LITERAL_ESCAPING_TRANSITION,
        preservation.format_untyped_flags_source_hash,
    ),
    Successor(
        untyped_flags,
        "untyped-flags",
        preservation.FORMAT_UNTYPED_FLAGS_TRANSITION,
        preservation.format_hyphenated_fields_source_hash,
    ),
    Successor(
        hyphenated_fields,
        "hyphenated-fields",
        preservation.FORMAT_HYPHENATED_FIELDS_TRANSITION,
        preservation.format_hyphenated_typed_source_hash,
    ),
    Successor(
        hyphenated_typed,
        "hyphenated-typed-captures",
        preservation.FORMAT_HYPHENATED_TYPED_TRANSITION,
        preservation.format_hyphenated_alignment_source_hash,
    ),
    Successor(
        hyphenated_alignment,
        "hyphenated-alignment",
        preservation.FORMAT_HYPHENATED_ALIGNMENT_TRANSITION,
        preservation.guarded_writes_source_hash,
    ),
    Successor(guarded_writes_evaluate, "guarded-writes", preservation.GUARDED_WRITES_TRANSITION),
)


def verified_copy(report: dict[str, Any]) -> dict[str, Any]:
    regressions = report["evaluation"]["regressions"]
    require(not regressions, "\n".join(regressions))
    # Only the private report can become the next profile's predecessor.
    return deepcopy(report)


def evaluate_suite(directory: Path) -> Iterator[tuple[Path, dict[str, Any]]]:
    expected = get_args(directives.Receipt.model_fields["name"].annotation)
    require(
        tuple(profile.standalone.NAME for profile in SUCCESSORS) == expected,
        "V7 suite profile inventory or order differs from the successor receipt sequence",
    )
    previous = reference.evaluate_v7(directory)
    yield reference.OUTPUT, verified_copy(previous)
    for profile in SUCCESSORS:
        standalone = profile.standalone
        receipt = directives.verified_receipt(
            standalone.NAME, profile.transition, standalone.SOURCES, profile.source_hash
        )
        previous = directives.measure(directory, previous, receipt, profile.mode)
        yield standalone.OUTPUT, verified_copy(previous)


def write_profile(directory: Path, output: Path, report: dict[str, Any]) -> int:
    print(f"V7 profile {report.get('successor', 'reference')}", flush=True)
    # Share the standalone report writer, output protection, and summary.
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
    parser.add_argument("--corpus", type=Path, default=reference.DIRECTORY)
    parser.add_argument("--output-dir", type=Path, default=reference.OUTPUT.parent)
    args = parser.parse_args(argv)
    try:
        for output, report in evaluate_suite(args.corpus):
            status = write_profile(args.corpus, args.output_dir / output.name, report)
            if status:
                return status
    except (OSError, ValueError, RecursionError) as exc:
        print(f"V7 suite error: {exc}", file=sys.stderr)
        return 2
    print(f"V7 suite: {1 + len(SUCCESSORS)} profiles verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

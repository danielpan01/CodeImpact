"""Replay unseen v7 changes on the frozen merged analyzer profile."""

from inspect import signature
from pathlib import Path
from typing import Any, Literal

from codeimpact.analyzer import analyze
from codeimpact.corpus import MAX_CORPUS_BYTES, StrictModel
from codeimpact.format_directives import FormatDirectiveMode
from codeimpact.fresh_evaluate import PROJECT, FirstRun, file_hash, format_directive_source_hash
from codeimpact.github import SHA
from codeimpact.holdout_evaluate import safe_file
from codeimpact.real_evaluate import SHA256, Selection, canonical_hash, require
from codeimpact.real_evaluate import main as real_main
from codeimpact.v5_evaluate import Baseline, discrepancies, file_digest, first_measurement, metadata
from codeimpact.v6_evaluate import BASELINE, DOCUMENTS, FIRST, FREEZE, CandidateInventory
from codeimpact.v6_evaluate import collect as collect_v6

REFERENCE = "302fbbb57c14ed4c75269dd9cb3c832678badc9e"
DIRECTORY = Path("datasets/real-v7")
OUTPUT = Path("reports/real-v7-evaluation.json")
ENGINE_PATHS_SHA256 = "a8657aecd3c5dde28f10dcdfa33d1b199e335475d2617c8f0f3b82569dfcab80"
REPOSITORIES = (
    "asottile/astpretty",
    "stefankoegl/python-json-pointer",
    "asottile/re-assert",
    "r1chardj0n3s/parse",
    "asottile/yesqa",
    "asottile/pyupgrade",
    "keleshev/schema",
    "jaraco/zipp",
    "pytoolz/toolz",
    "astanin/python-tabulate",
    "platformdirs/platformdirs",
)
PRIOR = (
    "corpus/real",
    "corpus/real-v2",
    "corpus/real-v3",
    "corpus/real-v4",
    "datasets/real-v5",
    "datasets/real-v6",
)


class FrozenInputs(StrictModel):
    schema_version: Literal["1.0"]
    reference_commit: SHA
    discovery_policy: Literal["test-files-v3"]
    files_sha256: dict[str, SHA256]


class FrozenAnalyzer(StrictModel):
    schema_version: Literal["1.0"]
    reference_commit: SHA
    analysis_settings: dict[str, str | bool]
    sources_sha256: dict[str, SHA256]


def analysis_settings(*, format_directives: FormatDirectiveMode = False) -> dict[str, Any]:
    return {
        name: parameter.default
        for name, parameter in signature(analyze).parameters.items()
        # Git tree witnesses are per-revision input evidence, like the request.
        if name not in {"request", "format_directives", "vendor_trees"}
    } | ({"format_directives": format_directives} if format_directives else {})


def validate_selection(directory: Path, selection: Selection) -> None:
    historic = {
        row["repository"].casefold()
        for path in PRIOR
        for row in metadata(PROJECT / path, "selection.json")["cases"]
    }
    ledger = CandidateInventory.model_validate(metadata(directory, "candidates.json"))
    inspected = tuple(item.repository for item in ledger.repositories)
    require(
        bool(inspected)
        and inspected == REPOSITORIES[: len(inspected)]
        and historic.isdisjoint(repo.casefold() for repo in inspected),
        "V7 repository order or freshness differs",
    )
    chosen, excluded = [], []
    accepted = 0
    for item in ledger.repositories:
        prefix = item.commits
        selected = [row for row in prefix if row.case_id is not None]
        require(
            accepted < 3
            and len({row.revision for row in prefix}) == len(prefix)
            and 1 <= len(prefix) <= 60
            and (
                (len(selected) == 2 and selected[-1] == prefix[-1])
                or (not selected and len(prefix) == 60)
            ),
            f"{item.repository}: invalid v7 inspected prefix",
        )
        accepted += bool(selected)
        for row in prefix:
            if row.case_id is None:
                excluded.append((item.repository, row.revision, row.reason))
            else:
                require(len(row.parents) == 1, f"{row.case_id}: single first parent required")
                chosen.append(
                    (row.case_id, item.repository, row.parents[0], row.revision, row.reason)
                )
    require(
        accepted == 3
        and chosen == [(c.id, c.repository, c.base, c.head, c.reason) for c in selection.cases]
        and excluded == [(e.repository, e.revision, e.reason) for e in selection.exclusions],
        "V7 selected or excluded revisions differ from the ledger",
    )


def validate_frozen(directory: Path, *, before_measurement: bool = False) -> FrozenInputs:
    frozen = FrozenInputs.model_validate(metadata(directory, FREEZE))
    selection = Selection.model_validate(metadata(directory, "selection.json"))
    expected = (
        DOCUMENTS
        | {f"{folder}/{c.id}.json" for c in selection.cases for folder in ("cases", "provenance")}
        | {f"licenses/{c.id}-{side}.txt" for c in selection.cases for side in ("base", "head")}
    )
    require(
        frozen.reference_commit == REFERENCE and set(frozen.files_sha256) == expected,
        "V7 frozen reference or input inventory differs",
    )
    paths = list(directory.rglob("*"))
    require(not any(path.is_symlink() for path in paths), "Symlink in v7 dataset")
    files = {path.relative_to(directory).as_posix() for path in paths if path.is_file()}
    receipts = {FREEZE} if before_measurement else {FREEZE, FIRST, BASELINE}
    require(files == expected | receipts, "Unexpected or missing v7 files")
    require(
        sum((directory / path).stat().st_size for path in files) <= MAX_CORPUS_BYTES,
        "V7 total size limit exceeded",
    )
    for path, digest in sorted(frozen.files_sha256.items()):
        require(file_hash(safe_file(directory, path)) == digest, f"V7 frozen input changed: {path}")

    engine = FrozenAnalyzer.model_validate(metadata(directory, "analyzer.json"))
    require(
        engine.reference_commit == REFERENCE
        and engine.analysis_settings == analysis_settings()
        and canonical_hash(sorted(engine.sources_sha256)) == ENGINE_PATHS_SHA256,
        "V7 analyzer identity, settings, or inventory differs",
    )
    for path, digest in sorted(engine.sources_sha256.items()):
        actual = file_hash(safe_file(PROJECT, path))
        require(
            format_directive_source_hash(PROJECT, path, actual) == digest,
            f"V7 engine source changed: {path}",
        )
    validate_selection(directory, selection)
    return frozen


def collect(directory: Path, *, format_directives: FormatDirectiveMode = False) -> dict[str, Any]:
    # The shared collector explicitly enables fixtures, runtime imports, and equality.
    # Other reference options are passed as recorded by the frozen analyzer signature.
    settings = analysis_settings(format_directives=format_directives)
    result = collect_v6(
        directory,
        **{name: settings[name] for name in signature(collect_v6).parameters if name in settings},
    )
    result.pop("v6_evaluation_schema_version")
    return result | {
        "v7_evaluation_schema_version": "1.0",
        "reference_commit": REFERENCE,
        "analysis_settings": settings,
        "interpretation": "Fresh v7 sample evaluated against draft source dependency labels.",
    }


def evaluate_v7(directory: Path) -> dict[str, Any]:
    frozen = validate_frozen(directory)
    first = FirstRun.model_validate(metadata(directory, FIRST))
    baseline = Baseline.model_validate(metadata(directory, BASELINE))
    require(
        first.reference_commit == REFERENCE
        and first.frozen_inputs_sha256 == canonical_hash(frozen.model_dump())
        and baseline.first_run_sha256 == file_hash(safe_file(directory, FIRST)),
        "V7 first-run receipt or freeze differs",
    )
    report = collect(directory)
    regressions = []
    if (
        file_digest(report) != first.first_report_sha256
        or first_measurement(report) != first.measurement
        or report["evaluation"]["regressions"] != first.initial_regressions
    ):
        regressions.append("V7 report differs from the frozen first measurement")
    if discrepancies(report) != baseline.expected:
        regressions.append("V7 discrepancies differ from the recorded baseline")
    report["evaluation"]["regressions"] = regressions
    return report | {
        "frozen_inputs_sha256": first.frozen_inputs_sha256,
        "first_report_sha256": first.first_report_sha256,
        "first_regressions": first.initial_regressions,
        "baseline_sha256": file_hash(safe_file(directory, BASELINE)),
    }


if __name__ == "__main__":
    raise SystemExit(
        real_main(
            evaluator=evaluate_v7,
            default_corpus=DIRECTORY,
            default_output=OUTPUT,
            protected_inputs=(PROJECT / "corpus", PROJECT / "datasets", PROJECT / "benchmarks"),
        )
    )

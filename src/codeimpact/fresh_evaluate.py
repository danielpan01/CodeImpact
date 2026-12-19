"""Replay preserved fresh-source inputs against an explicitly versioned regression baseline.

The fresh extension is versioned separately. Existing real dataset reports and
analysis/evaluation contracts are unchanged. No capture or upstream execution occurs.
"""

import hashlib
from pathlib import Path
from typing import Any, Literal

from pydantic import model_validator

from codeimpact.corpus import MAX_CORPUS_BYTES, KnownDiscrepancies, Nonblank, StrictModel
from codeimpact.github import SHA
from codeimpact.real_evaluate import (
    MAX_METADATA_BYTES,
    SHA256,
    canonical_hash,
    evaluate_real,
    label_hash,
    load_real,
    read_metadata,
    require,
)
from codeimpact.real_evaluate import (
    main as real_main,
)

PROJECT = Path(__file__).resolve().parents[2]
FROZEN_SOURCES = frozenset(
    f"src/codeimpact/{name}.py"
    for name in ("__init__", "analyzer", "selection", "arguments", "models", "github")
)

PARTIAL_BASELINE_FILE = "baselines/module-partial-v1.json"
ARGUMENT_BASELINE_FILE = "baselines/argument-guards-v1.json"
MAPPING_BASELINE_FILE = "baselines/mapping-fallback-v1.json"
DISCOVERY_BASELINE_FILE = "baselines/test-discovery-v1.json"
LFU_BASELINE_FILE = "baselines/lfu-callback-v1.json"
DESCRIPTOR_BASELINE_FILE = "baselines/descriptor-binding-v1.json"
LEGACY_BASELINE_FILE = "baselines/legacy-dispatch-v1.json"
TABLES_BASELINE_FILE = "baselines/literal-tables-v1.json"
EXPORTS_BASELINE_FILE = "baselines/additive-exports-v1.json"
BASELINE_FILE = "baselines/parameter-tables-v1.json"
V3_SET_CLEANUP = "corpus/real-v3/baselines/set-cleanup-v1.json"
V3_EMPTY_STRING_GUARD = "corpus/real-v3/baselines/empty-string-guard-v1.json"
V3_FINITE_STRING_GUARDS = "corpus/real-v3/baselines/finite-string-guards-v1.json"
PARTIAL_SOURCES = FROZEN_SOURCES | {"src/codeimpact/partial_bindings.py"}
ARGUMENT_SOURCES = PARTIAL_SOURCES | {"src/codeimpact/call_arguments.py"}
MAPPING_SOURCES = ARGUMENT_SOURCES | {"src/codeimpact/mapping_protocols.py"}
DISCOVERY_SOURCES = MAPPING_SOURCES | {"src/codeimpact/discovery.py"}
DESCRIPTOR_SOURCES = DISCOVERY_SOURCES | {"src/codeimpact/descriptor_binding.py"}
LEGACY_SOURCES = DESCRIPTOR_SOURCES | {"src/codeimpact/dispatch_fallback.py"}
TABLES_SOURCES = LEGACY_SOURCES | {"src/codeimpact/module_data.py"}
CURRENT_SOURCES = TABLES_SOURCES | {"src/codeimpact/additive_exports.py"}


class FrozenCase(StrictModel):
    snapshots_sha256: SHA256
    labels_sha256: SHA256


class FrozenInputs(StrictModel):
    schema_version: Literal["1.0"]
    reference_commit: SHA
    analyzer_sha256: dict[str, SHA256]
    selection_sha256: SHA256
    cases: dict[str, FrozenCase]
    review_pack_sha256: SHA256

    @model_validator(mode="after")
    def source_inventory(self) -> "FrozenInputs":
        require(set(self.analyzer_sha256) == FROZEN_SOURCES, "Frozen analyzer source inventory")
        return self


class FirstRun(StrictModel):
    schema_version: Literal["1.0"]
    reference_commit: SHA
    frozen_inputs_sha256: SHA256
    first_report_sha256: SHA256
    initial_regressions: list[str]
    measurement: dict[str, Any]


class CaseBaseline(StrictModel):
    category: Literal["supported", "known_limitation"]
    known_discrepancies: KnownDiscrepancies
    limitations: list[Nonblank]


class RegressionBaseline(StrictModel):
    schema_version: Literal["1.0"]
    name: Literal[
        "module-partial-v1",
        "argument-guards-v1",
        "mapping-fallback-v1",
        "test-discovery-v1",
        "lfu-callback-v1",
        "descriptor-binding-v1",
        "legacy-dispatch-v1",
        "literal-tables-v1",
        "additive-exports-v1",
        "parameter-tables-v1",
    ]
    previous_baseline_sha256: SHA256 | None = None
    explanation: Nonblank
    frozen_inputs_sha256: SHA256
    first_run_sha256: SHA256
    original_cases_sha256: dict[str, SHA256]
    historical_files_sha256: dict[str, SHA256]
    analyzer_sha256: dict[str, SHA256]
    annotations: dict[str, CaseBaseline]
    measurement: dict[str, Any]

    @model_validator(mode="after")
    def source_inventory(self) -> "RegressionBaseline":
        sources = {
            "module-partial-v1": PARTIAL_SOURCES,
            "argument-guards-v1": ARGUMENT_SOURCES,
            "mapping-fallback-v1": MAPPING_SOURCES,
            "test-discovery-v1": DISCOVERY_SOURCES,
            "lfu-callback-v1": DISCOVERY_SOURCES,
            "descriptor-binding-v1": DESCRIPTOR_SOURCES,
            "legacy-dispatch-v1": LEGACY_SOURCES,
            "literal-tables-v1": TABLES_SOURCES,
            "additive-exports-v1": CURRENT_SOURCES,
            "parameter-tables-v1": CURRENT_SOURCES,
        }
        require(
            set(self.analyzer_sha256) == sources[self.name],
            "Current analyzer source inventory",
        )
        require(
            (self.name != "module-partial-v1") == (self.previous_baseline_sha256 is not None),
            "Previous baseline receipt",
        )
        return self


def active_baseline(directory: Path, project: Path = PROJECT) -> RegressionBaseline:
    baseline = RegressionBaseline.model_validate(read_metadata(directory / BASELINE_FILE)[0])
    require(baseline.name == "parameter-tables-v1", "Active baseline name mismatch")
    require(
        file_hash(directory / EXPORTS_BASELINE_FILE) == baseline.previous_baseline_sha256,
        "Preserved additive exports baseline changed",
    )
    exports = RegressionBaseline.model_validate(read_metadata(directory / EXPORTS_BASELINE_FILE)[0])
    require(exports.name == "additive-exports-v1", "Additive exports baseline name mismatch")
    require(
        file_hash(directory / TABLES_BASELINE_FILE) == exports.previous_baseline_sha256,
        "Preserved literal tables baseline changed",
    )
    tables = RegressionBaseline.model_validate(read_metadata(directory / TABLES_BASELINE_FILE)[0])
    require(tables.name == "literal-tables-v1", "Literal tables baseline name mismatch")
    require(
        file_hash(directory / LEGACY_BASELINE_FILE) == tables.previous_baseline_sha256,
        "Preserved legacy dispatch baseline changed",
    )
    legacy = RegressionBaseline.model_validate(read_metadata(directory / LEGACY_BASELINE_FILE)[0])
    require(legacy.name == "legacy-dispatch-v1", "Legacy baseline name mismatch")
    require(
        file_hash(directory / DESCRIPTOR_BASELINE_FILE) == legacy.previous_baseline_sha256,
        "Preserved descriptor baseline changed",
    )
    descriptor = RegressionBaseline.model_validate(
        read_metadata(directory / DESCRIPTOR_BASELINE_FILE)[0]
    )
    require(descriptor.name == "descriptor-binding-v1", "Descriptor baseline name mismatch")
    require(
        file_hash(directory / LFU_BASELINE_FILE) == descriptor.previous_baseline_sha256,
        "Preserved LFU baseline changed",
    )
    lfu = RegressionBaseline.model_validate(read_metadata(directory / LFU_BASELINE_FILE)[0])
    require(lfu.name == "lfu-callback-v1", "LFU baseline name mismatch")
    require(
        file_hash(directory / DISCOVERY_BASELINE_FILE) == lfu.previous_baseline_sha256,
        "Preserved discovery baseline changed",
    )
    discovery = RegressionBaseline.model_validate(
        read_metadata(directory / DISCOVERY_BASELINE_FILE)[0]
    )
    require(discovery.name == "test-discovery-v1", "Discovery baseline name mismatch")
    require(
        file_hash(directory / MAPPING_BASELINE_FILE) == discovery.previous_baseline_sha256,
        "Preserved mapping baseline changed",
    )
    mapping = RegressionBaseline.model_validate(read_metadata(directory / MAPPING_BASELINE_FILE)[0])
    require(mapping.name == "mapping-fallback-v1", "Mapping baseline name mismatch")
    require(
        file_hash(directory / ARGUMENT_BASELINE_FILE) == mapping.previous_baseline_sha256,
        "Preserved argument baseline changed",
    )
    argument = RegressionBaseline.model_validate(
        read_metadata(directory / ARGUMENT_BASELINE_FILE)[0]
    )
    require(argument.name == "argument-guards-v1", "Previous baseline name mismatch")
    require(
        file_hash(directory / PARTIAL_BASELINE_FILE) == argument.previous_baseline_sha256,
        "Preserved partial baseline changed",
    )
    previous = RegressionBaseline.model_validate(
        read_metadata(directory / PARTIAL_BASELINE_FILE)[0]
    )
    require(previous.name == "module-partial-v1", "Previous baseline name mismatch")
    for path, expected in sorted(baseline.analyzer_sha256.items()):
        require(
            replay_source_matches(project, path, expected), f"Current analyzer mismatch: {path}"
        )
    return baseline


def file_hash(path: Path) -> str:
    require(path.is_file() and not path.is_symlink(), f"Expected regular file: {path.name}")
    # Same bound as other metadata, including review packs and local engine source.
    with path.open("rb") as stream:
        raw = stream.read(MAX_METADATA_BYTES + 1)
    require(len(raw) <= MAX_METADATA_BYTES, "Frozen file size limit exceeded")
    return hashlib.sha256(raw).hexdigest()


# Prior reports use the same indexer with the previous discovery policy. Allow
# only the exact recorded source transition for the four policy-aware files.
POLICY_SOURCE_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/corpus.py",
    "src/codeimpact/discovery.py",
    "src/codeimpact/evaluate.py",
}
VARIADIC_SOURCE_CHANGES = {"src/codeimpact/analyzer.py", "src/codeimpact/evaluate.py"}


FIXTURE_SOURCE_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/evaluate.py",
    "src/codeimpact/models.py",
}


RUNTIME_IMPORT_SOURCE_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/evaluate.py",
    "src/codeimpact/explicit_reexports.py",
}

EQUALITY_TRANSITION = Path("benchmarks/exact-equality-v1-preservation.json")
EQUALITY_SOURCE_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/evaluate.py",
    "src/codeimpact/fresh_evaluate.py",
}


FACTORY_TRANSITION = Path("benchmarks/prerelease-factories-v1-preservation.json")
FACTORY_SOURCE_CHANGES = EQUALITY_SOURCE_CHANGES | {"src/codeimpact/equality.py"}


FIRST_ASSERTION_TRANSITION = Path("benchmarks/first-assertion-v1-preservation.json")
FIRST_ASSERTION_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in ("analyzer", "equality", "fresh_evaluate", "equality_evaluate", "factory_evaluate")
}


LESS_THAN_TRANSITION = Path("benchmarks/exact-less-than-v1-preservation.json")
LESS_THAN_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "first_assertion_evaluate",
    )
}


INEQUALITY_TRANSITION = Path("benchmarks/exact-inequality-v1-preservation.json")
INEQUALITY_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in ("equality", "fresh_evaluate", "equality_evaluate", "less_than_evaluate")
}


DICTIONARY_INEQUALITY_TRANSITION = Path("benchmarks/dictionary-inequality-v1-preservation.json")
DICTIONARY_INEQUALITY_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in ("equality", "fresh_evaluate", "equality_evaluate", "inequality_evaluate")
}


PARAMETERIZED_LESS_THAN_TRANSITION = Path("benchmarks/parameterized-less-than-v1-preservation.json")
PARAMETERIZED_LESS_THAN_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "dictionary_inequality_evaluate",
    )
}


STRING_PARAMETER_LESS_THAN_TRANSITION = Path(
    "benchmarks/string-parameter-less-than-v1-preservation.json"
)
STRING_PARAMETER_LESS_THAN_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "parameterized_less_than_evaluate",
    )
}


RAISES_LESS_THAN_TRANSITION = Path("benchmarks/raises-less-than-v1-preservation.json")
RAISES_LESS_THAN_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "string_parameter_less_than_evaluate",
    )
}


RAISES_GREATER_THAN_TRANSITION = Path("benchmarks/raises-greater-than-v1-preservation.json")
RAISES_GREATER_THAN_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in ("equality", "fresh_evaluate", "equality_evaluate", "raises_less_than_evaluate")
}


KEYED_EXTREMA_TRANSITION = Path("benchmarks/keyed-extrema-v1-preservation.json")
KEYED_EXTREMA_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "raises_greater_than_evaluate",
    )
}


KEYED_PARAMETERS_TRANSITION = Path("benchmarks/keyed-parameters-v1-preservation.json")
KEYED_PARAMETERS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "keyed_extrema_evaluate",
    )
}


PARAMETER_DICTIONARY_EQUALITY_TRANSITION = Path(
    "benchmarks/parameter-dictionary-equality-v1-preservation.json"
)
PARAMETER_DICTIONARY_EQUALITY_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "keyed_parameters_evaluate",
    )
}


PARAMETER_REPLACE_EQUALITY_TRANSITION = Path(
    "benchmarks/parameter-replace-equality-v1-preservation.json"
)
PARAMETER_REPLACE_EQUALITY_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "parameter_dictionary_equality_evaluate",
    )
}


COMPARISON_HELPER_TRANSITION = Path("benchmarks/comparison-helper-v1-preservation.json")
COMPARISON_HELPER_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "equality",
        "fresh_evaluate",
        "equality_evaluate",
        "parameter_replace_equality_evaluate",
    )
}


DICTIONARY_COMPARISON_HELPER_TRANSITION = Path(
    "benchmarks/dictionary-comparison-helper-v1-preservation.json"
)
DICTIONARY_COMPARISON_HELPER_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "comparison_helper",
        "comparison_helper_evaluate",
        "equality",
        "equality_evaluate",
        "fresh_evaluate",
    )
}


NAMESPACE_CALLBACK_TRANSITION = Path("benchmarks/namespace-callback-v1-preservation.json")
NAMESPACE_CALLBACK_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "comparison_helper",
        "dictionary_comparison_helper_evaluate",
        "equality",
        "equality_evaluate",
        "fresh_evaluate",
    )
}


WARNING_CALLBACK_TRANSITION = Path("benchmarks/warning-callback-v1-preservation.json")
WARNING_CALLBACK_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "equality",
        "equality_evaluate",
        "fresh_evaluate",
        "namespace_callback",
        "namespace_callback_evaluate",
    )
}


def _previous_source_hash(
    project: Path, path: str, actual: str, successor: Path, predecessor: Path, changed: set[str]
) -> str:
    if path in changed and (project / successor).is_file():
        receipt, _ = read_metadata(project / successor)
        if (
            actual == receipt["current_sources_sha256"][path]
            and file_hash(project / predecessor) == receipt["previous_receipt_sha256"]
        ):
            previous, _ = read_metadata(project / predecessor)
            return str(previous["current_sources_sha256"][path])
    return actual


XML_DECLARATION_TRANSITION = Path("benchmarks/xml-declaration-v1-preservation.json")
XML_DECLARATION_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "call_arguments",
        "evaluate",
        "fresh_evaluate",
        "warning_callback_evaluate",
    )
}


XML_FORMATTING_TRANSITION = Path("benchmarks/xml-formatting-v1-preservation.json")
XML_FORMATTING_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "call_arguments",
        "evaluate",
        "fresh_evaluate",
        "v6_evaluate",
        "xml_declaration",
        "xml_declaration_evaluate",
    )
}


XML_ATTR_PREFIX_TRANSITION = Path("benchmarks/xml-attr-prefix-v1-preservation.json")
XML_ATTR_PREFIX_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "call_arguments",
        "fresh_evaluate",
        "xml_declaration",
        "xml_declaration_evaluate",
        "xml_formatting_evaluate",
    )
}


XML_TEXT_FORMATTING_TRANSITION = Path("benchmarks/xml-text-formatting-v1-preservation.json")
XML_TEXT_FORMATTING_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "fresh_evaluate",
        "xml_declaration",
        "xml_declaration_evaluate",
        "xml_attr_prefix_evaluate",
    )
}


XML_SELECTIVE_CDATA_TRANSITION = Path("benchmarks/xml-selective-cdata-v1-preservation.json")
XML_SELECTIVE_CDATA_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "fresh_evaluate",
        "xml_declaration",
        "xml_declaration_evaluate",
        "xml_text_formatting_evaluate",
    )
}


XML_CDATA_CALLBACK_TRANSITION = Path("benchmarks/xml-cdata-callback-v1-preservation.json")
XML_CDATA_CALLBACK_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "fresh_evaluate",
        "xml_declaration",
        "xml_declaration_evaluate",
        "xml_selective_cdata_evaluate",
    )
}


XML_POSTPROCESSOR_TRANSITION = Path("benchmarks/xml-postprocessor-v1-preservation.json")
XML_POSTPROCESSOR_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "fresh_evaluate",
        "xml_cdata_callback_evaluate",
        "xml_declaration",
        "xml_declaration_evaluate",
    )
}


USECWD_TRANSITION = Path("benchmarks/dotenv-usecwd-v1-preservation.json")
USECWD_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
        "xml_postprocessor_evaluate",
    )
}


MIDDLE_TOKENS_TRANSITION = Path("benchmarks/tokenize-middle-v1-preservation.json")
MIDDLE_TOKENS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "usecwd_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


PYTEST_REGISTRATION_TRANSITION = Path("benchmarks/pytest-registration-v1-preservation.json")
PYTEST_REGISTRATION_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "middle_tokens_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


REGEX_INITIALIZER_TRANSITION = Path("benchmarks/regex-initializer-v1-preservation.json")
REGEX_INITIALIZER_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "middle_tokens",
        "pytest_registration_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


TOKEN_OPERATIONS_TRANSITION = Path("benchmarks/token-operations-v1-preservation.json")
TOKEN_OPERATIONS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "middle_tokens",
        "regex_initializer_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


REGEX_HELPERS_TRANSITION = Path("benchmarks/regex-helpers-v1-preservation.json")
REGEX_HELPERS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "middle_tokens",
        "token_operations",
        "token_operations_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


TOKEN_PIPELINES_TRANSITION = Path("benchmarks/token-pipelines-v1-preservation.json")
TOKEN_PIPELINES_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "middle_tokens",
        "regex_helpers_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


TOKEN_STRING_PARTS_TRANSITION = Path("benchmarks/token-string-parts-v1-preservation.json")
TOKEN_STRING_PARTS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "token_pipelines",
        "token_pipelines_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


TOKEN_ADJACENT_STRINGS_TRANSITION = Path("benchmarks/token-adjacent-strings-v1-preservation.json")
TOKEN_ADJACENT_STRINGS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "token_pipelines",
        "token_string_parts_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


TOKEN_VERSIONED_FSTRINGS_TRANSITION = Path(
    "benchmarks/token-versioned-fstrings-v1-preservation.json"
)
TOKEN_VERSIONED_FSTRINGS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "regex_initializer",
        "token_adjacent_strings_evaluate",
        "token_ordinary_strings",
        "token_pipelines",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


TOKEN_CLI_TRANSITION = Path("benchmarks/token-cli-v1-preservation.json")
TOKEN_CLI_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "middle_tokens",
        "token_ordinary_strings",
        "token_pipelines",
        "token_versioned_fstrings_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


TOKEN_CURLY_ESCAPE_TRANSITION = Path("benchmarks/token-curly-escape-v1-preservation.json")
TOKEN_CURLY_ESCAPE_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "pytest_registration",
        "token_cli_evaluate",
        "v6_evaluate",
        "xml_declaration_evaluate",
    )
}


FORMAT_DIRECTIVES_TRANSITION = Path("benchmarks/format-directives-v1-preservation.json")
FORMAT_DIRECTIVES_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "fresh_evaluate",
        "token_curly_escape_evaluate",
        "v6_evaluate",
    )
}


FORMAT_DATE_TIME_TRANSITION = Path("benchmarks/format-date-time-v1-preservation.json")
FORMAT_DATE_TIME_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "evaluate",
        "format_directives",
        "format_directives_evaluate",
        "fresh_evaluate",
        "v6_evaluate",
        "v7_evaluate",
    )
}


FORMAT_TIMEZONE_TRANSITION = Path("benchmarks/format-timezone-v1-preservation.json")
FORMAT_TIMEZONE_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_date_time_evaluate",
        "format_directives",
        "format_directives_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_MULTI_DATE_TRANSITION = Path("benchmarks/format-multi-date-v1-preservation.json")
FORMAT_MULTI_DATE_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_timezone_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_LEGACY_DATETIME_TRANSITION = Path("benchmarks/format-legacy-datetime-v1-preservation.json")
FORMAT_LEGACY_DATETIME_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_multi_date_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_PLAIN_CAPTURES_TRANSITION = Path("benchmarks/format-plain-captures-v1-preservation.json")
FORMAT_PLAIN_CAPTURES_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_legacy_datetime_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_REPEATED_CAPTURES_TRANSITION = Path(
    "benchmarks/format-repeated-captures-v1-preservation.json"
)
FORMAT_REPEATED_CAPTURES_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_plain_captures_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_TYPED_CAPTURES_TRANSITION = Path("benchmarks/format-typed-captures-v1-preservation.json")
FORMAT_TYPED_CAPTURES_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_repeated_captures_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_ALIGNED_CAPTURES_TRANSITION = Path("benchmarks/format-aligned-captures-v1-preservation.json")
FORMAT_ALIGNED_CAPTURES_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_typed_captures_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_FIXED_POINT_TRANSITION = Path("benchmarks/format-fixed-point-v1-preservation.json")
FORMAT_FIXED_POINT_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_aligned_captures_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_DEFERRED_MATCH_TRANSITION = Path("benchmarks/format-deferred-match-v1-preservation.json")
FORMAT_DEFERRED_MATCH_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_fixed_point_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_FINDALL_TRANSITION = Path("benchmarks/format-findall-v1-preservation.json")
FORMAT_FINDALL_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_deferred_match_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_EAGER_SEARCH_TRANSITION = Path("benchmarks/format-eager-search-v1-preservation.json")
FORMAT_EAGER_SEARCH_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_findall_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_LITERAL_ESCAPING_TRANSITION = Path("benchmarks/format-literal-escaping-v1-preservation.json")
FORMAT_LITERAL_ESCAPING_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_eager_search_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_UNTYPED_FLAGS_TRANSITION = Path("benchmarks/format-untyped-flags-v1-preservation.json")
FORMAT_UNTYPED_FLAGS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_literal_escaping_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_HYPHENATED_FIELDS_TRANSITION = Path(
    "benchmarks/format-hyphenated-fields-v1-preservation.json"
)
FORMAT_HYPHENATED_FIELDS_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_untyped_flags_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_HYPHENATED_TYPED_TRANSITION = Path(
    "benchmarks/format-hyphenated-typed-captures-v1-preservation.json"
)
FORMAT_HYPHENATED_TYPED_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_hyphenated_fields_evaluate",
        "fresh_evaluate",
    )
}


FORMAT_HYPHENATED_ALIGNMENT_TRANSITION = Path(
    "benchmarks/format-hyphenated-alignment-v1-preservation.json"
)
FORMAT_HYPHENATED_ALIGNMENT_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_hyphenated_typed_evaluate",
        "fresh_evaluate",
    )
}


GUARDED_WRITES_TRANSITION = Path("benchmarks/guarded-writes-v1-preservation.json")
GUARDED_WRITES_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "format_directives",
        "format_directives_evaluate",
        "format_hyphenated_alignment_evaluate",
        "fresh_evaluate",
    )
}


FILENAME_TRANSITION = Path("benchmarks/filename-dispatch-v1-preservation.json")
DESCRIPTOR_FIXTURE_TRANSITION = Path("benchmarks/descriptor-fixtures-v1-preservation.json")
DESCRIPTOR_FIXTURE_SOURCE_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/fresh_evaluate.py",
    "scripts/evaluate_filename_dispatch.py",
}
FILENAME_SOURCE_CHANGES = {
    f"src/codeimpact/{name}.py"
    for name in (
        "analyzer",
        "api",
        "cli",
        "execution",
        "format_directives_evaluate",
        "fresh_evaluate",
        "github",
        "v7_evaluate",
        "worker",
    )
}


CACHED_REGISTRATION_TRANSITION = Path("benchmarks/cached-registration-v1-preservation.json")
CACHED_REGISTRATION_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/fresh_evaluate.py",
    "scripts/evaluate_filename_dispatch.py",
    "scripts/evaluate_descriptor_fixtures.py",
}


FIXTURE_MARKS_TRANSITION = Path("benchmarks/fixture-marks-v1-preservation.json")
FIXTURE_MARKS_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/evaluate.py",
    "src/codeimpact/fresh_evaluate.py",
    "scripts/evaluate_cached_registration.py",
}


FIXTURE_RECEIVERS_TRANSITION = Path("benchmarks/fixture-receivers-v1-preservation.json")
FIXTURE_RECEIVERS_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/fresh_evaluate.py",
    "scripts/evaluate_fixture_marks.py",
}


SETTINGS_BUDGET_TRANSITION = Path("benchmarks/settings-budget-v1-preservation.json")
SETTINGS_BUDGET_CHANGES = {
    "src/codeimpact/analyzer.py",
    "src/codeimpact/fresh_evaluate.py",
    "scripts/evaluate_fixture_receivers.py",
}


STREAM_BUDGET_TRANSITION = Path("benchmarks/fixture-stream-budget-v1-preservation.json")
STREAM_BUDGET_CHANGES = {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"}


FRESH_METHOD_TRANSITION = Path("benchmarks/fresh-method-budget-v1-preservation.json")
FRESH_METHOD_CHANGES = STREAM_BUDGET_CHANGES | {"scripts/evaluate_branch_ranking.py"}


GENERATOR_TRANSITION = Path("benchmarks/consumed-generator-v1-preservation.json")


OUTER_GENERATOR_TRANSITION = Path("benchmarks/outer-generator-v1-preservation.json")
INNER_GENERATOR_TRANSITION = Path("benchmarks/inner-generator-v1-preservation.json")
LEXER_RULE_TRANSITION = Path("benchmarks/lexer-rule-v1-preservation.json")
SPLIT_REGISTRATION_TRANSITION = Path("benchmarks/split-registration-v1-preservation.json")
EAGER_SQL_TRANSITION = Path("benchmarks/eager-sql-v1-preservation.json")
JOINED_SQL_TRANSITION = Path("benchmarks/joined-sql-v1-preservation.json")
LOCAL_RECEIVER_TRANSITION = Path("benchmarks/local-receiver-v1-preservation.json")
BOUND_ALIAS_TRANSITION = Path("benchmarks/bound-alias-v1-preservation.json")
PACKAGE_METHOD_TRANSITION = Path("benchmarks/package-method-v1-preservation.json")
MODULE_FIXTURE_TRANSITION = Path("benchmarks/module-fixture-v1-preservation.json")
EXPORT_LIST_TRANSITION = Path("benchmarks/export-list-v1-preservation.json")
EXPORT_MEMBERSHIP_TRANSITION = Path("benchmarks/export-membership-v1-preservation.json")
EXPORT_LOOP_TRANSITION = Path("benchmarks/export-loop-v1-preservation.json")
EXPORT_EQUALITY_TRANSITION = Path("benchmarks/export-equality-v1-preservation.json")
FIXTURE_INSTANCES_TRANSITION = Path("benchmarks/fixture-instances-v1-preservation.json")


INHERITED_MEMBERS_TRANSITION = Path("benchmarks/inherited-members-v1-preservation.json")


CONSTRUCTION_MEMBERS_TRANSITION = Path("benchmarks/construction-members-v1-preservation.json")


LOCAL_CLASS_MEMBERS_TRANSITION = Path("benchmarks/local-class-members-v1-preservation.json")


def local_class_members_source_hash(project: Path, path: str, actual: str) -> str:
    return _previous_source_hash(
        project,
        path,
        actual,
        Path("benchmarks/setup-properties-v1-preservation.json"),
        LOCAL_CLASS_MEMBERS_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def construction_members_source_hash(project: Path, path: str, actual: str) -> str:
    actual = local_class_members_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        LOCAL_CLASS_MEMBERS_TRANSITION,
        CONSTRUCTION_MEMBERS_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def inherited_members_source_hash(project: Path, path: str, actual: str) -> str:
    actual = construction_members_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        CONSTRUCTION_MEMBERS_TRANSITION,
        INHERITED_MEMBERS_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def fixture_instances_source_hash(project: Path, path: str, actual: str) -> str:
    actual = inherited_members_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        INHERITED_MEMBERS_TRANSITION,
        FIXTURE_INSTANCES_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def export_equality_source_hash(project: Path, path: str, actual: str) -> str:
    actual = fixture_instances_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FIXTURE_INSTANCES_TRANSITION,
        EXPORT_EQUALITY_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def export_loop_source_hash(project: Path, path: str, actual: str) -> str:
    actual = export_equality_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        EXPORT_EQUALITY_TRANSITION,
        EXPORT_LOOP_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def export_membership_source_hash(project: Path, path: str, actual: str) -> str:
    actual = export_loop_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        EXPORT_LOOP_TRANSITION,
        EXPORT_MEMBERSHIP_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def export_list_source_hash(project: Path, path: str, actual: str) -> str:
    actual = export_membership_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        EXPORT_MEMBERSHIP_TRANSITION,
        EXPORT_LIST_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def module_fixture_source_hash(project: Path, path: str, actual: str) -> str:
    actual = export_list_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        EXPORT_LIST_TRANSITION,
        MODULE_FIXTURE_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def package_method_source_hash(project: Path, path: str, actual: str) -> str:
    actual = module_fixture_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        MODULE_FIXTURE_TRANSITION,
        PACKAGE_METHOD_TRANSITION,
        {
            "src/codeimpact/analyzer.py",
            "src/codeimpact/fresh_evaluate.py",
            "src/codeimpact/package_methods.py",
        },
    )


def bound_alias_source_hash(project: Path, path: str, actual: str) -> str:
    actual = package_method_source_hash(project, path, actual)
    if path == "src/codeimpact/analyzer.py" and (project / PACKAGE_METHOD_TRANSITION).is_file():
        # The bound-alias milestone changed the resolver only. Its entry
        # bytes are still pinned by the preceding local-receiver receipt.
        transition, _ = read_metadata(project / PACKAGE_METHOD_TRANSITION)
        alias, _ = read_metadata(project / BOUND_ALIAS_TRANSITION)
        if (
            actual == transition["current_sources_sha256"][path]
            and transition["previous_receipt_sha256"] == file_hash(project / BOUND_ALIAS_TRANSITION)
            and alias["previous_receipt_sha256"] == file_hash(project / LOCAL_RECEIVER_TRANSITION)
        ):
            local, _ = read_metadata(project / LOCAL_RECEIVER_TRANSITION)
            return str(local["current_sources_sha256"][path])
    return _previous_source_hash(
        project,
        path,
        actual,
        PACKAGE_METHOD_TRANSITION,
        BOUND_ALIAS_TRANSITION,
        {"src/codeimpact/fresh_evaluate.py"},
    )


def local_receiver_source_hash(project: Path, path: str, actual: str) -> str:
    actual = bound_alias_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        BOUND_ALIAS_TRANSITION,
        LOCAL_RECEIVER_TRANSITION,
        {"src/codeimpact/local_receivers.py", "src/codeimpact/fresh_evaluate.py"},
    )


def joined_sql_source_hash(project: Path, path: str, actual: str) -> str:
    actual = local_receiver_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        LOCAL_RECEIVER_TRANSITION,
        JOINED_SQL_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def eager_sql_source_hash(project: Path, path: str, actual: str) -> str:
    actual = joined_sql_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        JOINED_SQL_TRANSITION,
        EAGER_SQL_TRANSITION,
        {"src/codeimpact/eager_sql.py", "src/codeimpact/fresh_evaluate.py"},
    )


def split_registration_source_hash(project: Path, path: str, actual: str) -> str:
    actual = eager_sql_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        EAGER_SQL_TRANSITION,
        SPLIT_REGISTRATION_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def lexer_rule_source_hash(project: Path, path: str, actual: str) -> str:
    actual = split_registration_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        SPLIT_REGISTRATION_TRANSITION,
        LEXER_RULE_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def inner_generator_source_hash(project: Path, path: str, actual: str) -> str:
    actual = lexer_rule_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        LEXER_RULE_TRANSITION,
        INNER_GENERATOR_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def outer_generator_source_hash(project: Path, path: str, actual: str) -> str:
    actual = inner_generator_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        INNER_GENERATOR_TRANSITION,
        OUTER_GENERATOR_TRANSITION,
        {
            "src/codeimpact/analyzer.py",
            "src/codeimpact/fresh_evaluate.py",
            "src/codeimpact/outer_generator.py",
        },
    )


def consumed_generator_source_hash(project: Path, path: str, actual: str) -> str:
    actual = outer_generator_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        OUTER_GENERATOR_TRANSITION,
        GENERATOR_TRANSITION,
        {"src/codeimpact/analyzer.py", "src/codeimpact/fresh_evaluate.py"},
    )


def fresh_method_source_hash(project: Path, path: str, actual: str) -> str:
    actual = consumed_generator_source_hash(project, path, actual)
    return _previous_source_hash(
        project, path, actual, GENERATOR_TRANSITION, FRESH_METHOD_TRANSITION, FRESH_METHOD_CHANGES
    )


def fixture_stream_source_hash(project: Path, path: str, actual: str) -> str:
    actual = fresh_method_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FRESH_METHOD_TRANSITION,
        STREAM_BUDGET_TRANSITION,
        FRESH_METHOD_CHANGES,
    )


def settings_budget_source_hash(project: Path, path: str, actual: str) -> str:
    actual = fixture_stream_source_hash(project, path, actual)
    actual = _previous_source_hash(
        project,
        path,
        actual,
        STREAM_BUDGET_TRANSITION,
        SETTINGS_BUDGET_TRANSITION,
        STREAM_BUDGET_CHANGES,
    )
    return _previous_source_hash(
        project,
        path,
        actual,
        SETTINGS_BUDGET_TRANSITION,
        FIXTURE_RECEIVERS_TRANSITION,
        SETTINGS_BUDGET_CHANGES,
    )


def fixture_receivers_source_hash(project: Path, path: str, actual: str) -> str:
    actual = settings_budget_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FIXTURE_RECEIVERS_TRANSITION,
        FIXTURE_MARKS_TRANSITION,
        FIXTURE_RECEIVERS_CHANGES,
    )


def fixture_marks_source_hash(project: Path, path: str, actual: str) -> str:
    actual = fixture_receivers_source_hash(project, path, actual)
    # The report validator's last pin predates the registration receipt.
    if path in FIXTURE_MARKS_CHANGES and (project / FIXTURE_MARKS_TRANSITION).is_file():
        receipt, _ = read_metadata(project / FIXTURE_MARKS_TRANSITION)
        if (
            actual == receipt["current_sources_sha256"][path]
            and file_hash(project / CACHED_REGISTRATION_TRANSITION)
            == receipt["previous_receipt_sha256"]
        ):
            return str(receipt["previous_sources_sha256"][path])
    return actual


def cached_registration_source_hash(project: Path, path: str, actual: str) -> str:
    return _previous_source_hash(
        project,
        path,
        fixture_marks_source_hash(project, path, actual),
        CACHED_REGISTRATION_TRANSITION,
        DESCRIPTOR_FIXTURE_TRANSITION,
        CACHED_REGISTRATION_CHANGES,
    )


def descriptor_fixture_source_hash(project: Path, path: str, actual: str) -> str:
    actual = cached_registration_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        DESCRIPTOR_FIXTURE_TRANSITION,
        FILENAME_TRANSITION,
        DESCRIPTOR_FIXTURE_SOURCE_CHANGES,
    )


def filename_source_hash(project: Path, path: str, actual: str) -> str:
    # This transition also covers verified Git ingestion and worker transport.
    # Their last source pins predate the guarded-write analyzer receipt.
    actual = descriptor_fixture_source_hash(project, path, actual)
    if path in FILENAME_SOURCE_CHANGES and (project / FILENAME_TRANSITION).is_file():
        receipt, _ = read_metadata(project / FILENAME_TRANSITION)
        if (
            actual == receipt["current_sources_sha256"][path]
            and file_hash(project / GUARDED_WRITES_TRANSITION) == receipt["previous_receipt_sha256"]
        ):
            return str(receipt["previous_sources_sha256"][path])
    return actual


def guarded_writes_source_hash(project: Path, path: str, actual: str) -> str:
    actual = filename_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        GUARDED_WRITES_TRANSITION,
        FORMAT_HYPHENATED_ALIGNMENT_TRANSITION,
        GUARDED_WRITES_SOURCE_CHANGES,
    )


def format_hyphenated_alignment_source_hash(project: Path, path: str, actual: str) -> str:
    actual = guarded_writes_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_HYPHENATED_ALIGNMENT_TRANSITION,
        FORMAT_HYPHENATED_TYPED_TRANSITION,
        FORMAT_HYPHENATED_ALIGNMENT_SOURCE_CHANGES,
    )


def format_hyphenated_typed_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_hyphenated_alignment_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_HYPHENATED_TYPED_TRANSITION,
        FORMAT_HYPHENATED_FIELDS_TRANSITION,
        FORMAT_HYPHENATED_TYPED_SOURCE_CHANGES,
    )


def format_hyphenated_fields_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_hyphenated_typed_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_HYPHENATED_FIELDS_TRANSITION,
        FORMAT_UNTYPED_FLAGS_TRANSITION,
        FORMAT_HYPHENATED_FIELDS_SOURCE_CHANGES,
    )


def format_untyped_flags_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_hyphenated_fields_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_UNTYPED_FLAGS_TRANSITION,
        FORMAT_LITERAL_ESCAPING_TRANSITION,
        FORMAT_UNTYPED_FLAGS_SOURCE_CHANGES,
    )


def format_literal_escaping_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_untyped_flags_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_LITERAL_ESCAPING_TRANSITION,
        FORMAT_EAGER_SEARCH_TRANSITION,
        FORMAT_LITERAL_ESCAPING_SOURCE_CHANGES,
    )


def format_eager_search_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_literal_escaping_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_EAGER_SEARCH_TRANSITION,
        FORMAT_FINDALL_TRANSITION,
        FORMAT_EAGER_SEARCH_SOURCE_CHANGES,
    )


def format_findall_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_eager_search_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_FINDALL_TRANSITION,
        FORMAT_DEFERRED_MATCH_TRANSITION,
        FORMAT_FINDALL_SOURCE_CHANGES,
    )


def format_deferred_match_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_findall_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_DEFERRED_MATCH_TRANSITION,
        FORMAT_FIXED_POINT_TRANSITION,
        FORMAT_DEFERRED_MATCH_SOURCE_CHANGES,
    )


def format_fixed_point_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_deferred_match_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_FIXED_POINT_TRANSITION,
        FORMAT_ALIGNED_CAPTURES_TRANSITION,
        FORMAT_FIXED_POINT_SOURCE_CHANGES,
    )


def format_aligned_captures_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_fixed_point_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_ALIGNED_CAPTURES_TRANSITION,
        FORMAT_TYPED_CAPTURES_TRANSITION,
        FORMAT_ALIGNED_CAPTURES_SOURCE_CHANGES,
    )


def format_typed_captures_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_aligned_captures_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_TYPED_CAPTURES_TRANSITION,
        FORMAT_REPEATED_CAPTURES_TRANSITION,
        FORMAT_TYPED_CAPTURES_SOURCE_CHANGES,
    )


def format_repeated_captures_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_typed_captures_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_REPEATED_CAPTURES_TRANSITION,
        FORMAT_PLAIN_CAPTURES_TRANSITION,
        FORMAT_REPEATED_CAPTURES_SOURCE_CHANGES,
    )


def format_plain_captures_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_repeated_captures_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_PLAIN_CAPTURES_TRANSITION,
        FORMAT_LEGACY_DATETIME_TRANSITION,
        FORMAT_PLAIN_CAPTURES_SOURCE_CHANGES,
    )


def format_legacy_datetime_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_plain_captures_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_LEGACY_DATETIME_TRANSITION,
        FORMAT_MULTI_DATE_TRANSITION,
        FORMAT_LEGACY_DATETIME_SOURCE_CHANGES,
    )


def format_multi_date_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_legacy_datetime_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_MULTI_DATE_TRANSITION,
        FORMAT_TIMEZONE_TRANSITION,
        FORMAT_MULTI_DATE_SOURCE_CHANGES,
    )


def format_timezone_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_multi_date_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_TIMEZONE_TRANSITION,
        FORMAT_DATE_TIME_TRANSITION,
        FORMAT_TIMEZONE_SOURCE_CHANGES,
    )


def format_date_time_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_timezone_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_DATE_TIME_TRANSITION,
        FORMAT_DIRECTIVES_TRANSITION,
        FORMAT_DATE_TIME_SOURCE_CHANGES,
    )


def format_directive_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_date_time_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FORMAT_DIRECTIVES_TRANSITION,
        TOKEN_CURLY_ESCAPE_TRANSITION,
        FORMAT_DIRECTIVES_SOURCE_CHANGES,
    )


def token_curly_escape_source_hash(project: Path, path: str, actual: str) -> str:
    actual = format_directive_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        TOKEN_CURLY_ESCAPE_TRANSITION,
        TOKEN_CLI_TRANSITION,
        TOKEN_CURLY_ESCAPE_SOURCE_CHANGES,
    )


def token_cli_source_hash(project: Path, path: str, actual: str) -> str:
    actual = token_curly_escape_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        TOKEN_CLI_TRANSITION,
        TOKEN_VERSIONED_FSTRINGS_TRANSITION,
        TOKEN_CLI_SOURCE_CHANGES,
    )


def token_versioned_fstrings_source_hash(project: Path, path: str, actual: str) -> str:
    actual = token_cli_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        TOKEN_VERSIONED_FSTRINGS_TRANSITION,
        TOKEN_ADJACENT_STRINGS_TRANSITION,
        TOKEN_VERSIONED_FSTRINGS_SOURCE_CHANGES,
    )


def token_adjacent_strings_source_hash(project: Path, path: str, actual: str) -> str:
    actual = token_versioned_fstrings_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        TOKEN_ADJACENT_STRINGS_TRANSITION,
        TOKEN_STRING_PARTS_TRANSITION,
        TOKEN_ADJACENT_STRINGS_SOURCE_CHANGES,
    )


def token_string_parts_source_hash(project: Path, path: str, actual: str) -> str:
    actual = token_adjacent_strings_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        TOKEN_STRING_PARTS_TRANSITION,
        TOKEN_PIPELINES_TRANSITION,
        TOKEN_STRING_PARTS_SOURCE_CHANGES,
    )


def token_pipelines_source_hash(project: Path, path: str, actual: str) -> str:
    actual = token_string_parts_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        TOKEN_PIPELINES_TRANSITION,
        REGEX_HELPERS_TRANSITION,
        TOKEN_PIPELINES_SOURCE_CHANGES,
    )


def regex_helpers_source_hash(project: Path, path: str, actual: str) -> str:
    actual = token_pipelines_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        REGEX_HELPERS_TRANSITION,
        TOKEN_OPERATIONS_TRANSITION,
        REGEX_HELPERS_SOURCE_CHANGES,
    )


def token_operations_source_hash(project: Path, path: str, actual: str) -> str:
    actual = regex_helpers_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        TOKEN_OPERATIONS_TRANSITION,
        REGEX_INITIALIZER_TRANSITION,
        TOKEN_OPERATIONS_SOURCE_CHANGES,
    )


def regex_initializer_source_hash(project: Path, path: str, actual: str) -> str:
    actual = token_operations_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        REGEX_INITIALIZER_TRANSITION,
        PYTEST_REGISTRATION_TRANSITION,
        REGEX_INITIALIZER_SOURCE_CHANGES,
    )


def pytest_registration_source_hash(project: Path, path: str, actual: str) -> str:
    actual = regex_initializer_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        PYTEST_REGISTRATION_TRANSITION,
        MIDDLE_TOKENS_TRANSITION,
        PYTEST_REGISTRATION_SOURCE_CHANGES,
    )


def middle_tokens_source_hash(project: Path, path: str, actual: str) -> str:
    actual = pytest_registration_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        MIDDLE_TOKENS_TRANSITION,
        USECWD_TRANSITION,
        MIDDLE_TOKENS_SOURCE_CHANGES,
    )


def usecwd_source_hash(project: Path, path: str, actual: str) -> str:
    actual = middle_tokens_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        USECWD_TRANSITION,
        XML_POSTPROCESSOR_TRANSITION,
        USECWD_SOURCE_CHANGES,
    )


def xml_postprocessor_source_hash(project: Path, path: str, actual: str) -> str:
    actual = usecwd_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        XML_POSTPROCESSOR_TRANSITION,
        XML_CDATA_CALLBACK_TRANSITION,
        XML_POSTPROCESSOR_SOURCE_CHANGES,
    )


def xml_cdata_callback_source_hash(project: Path, path: str, actual: str) -> str:
    actual = xml_postprocessor_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        XML_CDATA_CALLBACK_TRANSITION,
        XML_SELECTIVE_CDATA_TRANSITION,
        XML_CDATA_CALLBACK_SOURCE_CHANGES,
    )


def xml_selective_cdata_source_hash(project: Path, path: str, actual: str) -> str:
    actual = xml_cdata_callback_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        XML_SELECTIVE_CDATA_TRANSITION,
        XML_TEXT_FORMATTING_TRANSITION,
        XML_SELECTIVE_CDATA_SOURCE_CHANGES,
    )


def xml_text_formatting_source_hash(project: Path, path: str, actual: str) -> str:
    actual = xml_selective_cdata_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        XML_TEXT_FORMATTING_TRANSITION,
        XML_ATTR_PREFIX_TRANSITION,
        XML_TEXT_FORMATTING_SOURCE_CHANGES,
    )


def xml_attr_prefix_source_hash(project: Path, path: str, actual: str) -> str:
    actual = xml_text_formatting_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        XML_ATTR_PREFIX_TRANSITION,
        XML_FORMATTING_TRANSITION,
        XML_ATTR_PREFIX_SOURCE_CHANGES,
    )


def xml_formatting_source_hash(project: Path, path: str, actual: str) -> str:
    actual = xml_attr_prefix_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        XML_FORMATTING_TRANSITION,
        XML_DECLARATION_TRANSITION,
        XML_FORMATTING_SOURCE_CHANGES,
    )


def xml_declaration_source_hash(project: Path, path: str, actual: str) -> str:
    """Translate only the recorded successor bytes to the frozen engine digest."""
    actual = xml_formatting_source_hash(project, path, actual)
    transition = project / XML_DECLARATION_TRANSITION
    if path not in XML_DECLARATION_SOURCE_CHANGES or not transition.is_file():
        return actual
    receipt, _ = read_metadata(transition)
    reference = project / "datasets/real-v6/analyzer.json"
    if (
        actual == receipt["current_sources_sha256"][path]
        and file_hash(reference) == receipt["frozen_analyzer_sha256"]
        and file_hash(project / WARNING_CALLBACK_TRANSITION) == receipt["previous_receipt_sha256"]
    ):
        frozen, _ = read_metadata(reference)
        return str(frozen["sources_sha256"][path])
    return actual


def namespace_callback_source_hash(project: Path, path: str, actual: str) -> str:
    actual = xml_declaration_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        WARNING_CALLBACK_TRANSITION,
        NAMESPACE_CALLBACK_TRANSITION,
        WARNING_CALLBACK_SOURCE_CHANGES,
    )


def dictionary_comparison_helper_source_hash(project: Path, path: str, actual: str) -> str:
    actual = namespace_callback_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        NAMESPACE_CALLBACK_TRANSITION,
        DICTIONARY_COMPARISON_HELPER_TRANSITION,
        NAMESPACE_CALLBACK_SOURCE_CHANGES,
    )


def comparison_helper_source_hash(project: Path, path: str, actual: str) -> str:
    actual = dictionary_comparison_helper_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        DICTIONARY_COMPARISON_HELPER_TRANSITION,
        COMPARISON_HELPER_TRANSITION,
        DICTIONARY_COMPARISON_HELPER_SOURCE_CHANGES,
    )


def parameter_replace_equality_source_hash(project: Path, path: str, actual: str) -> str:
    actual = comparison_helper_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        COMPARISON_HELPER_TRANSITION,
        PARAMETER_REPLACE_EQUALITY_TRANSITION,
        COMPARISON_HELPER_SOURCE_CHANGES,
    )


def parameter_dictionary_equality_source_hash(project: Path, path: str, actual: str) -> str:
    actual = parameter_replace_equality_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        PARAMETER_REPLACE_EQUALITY_TRANSITION,
        PARAMETER_DICTIONARY_EQUALITY_TRANSITION,
        PARAMETER_REPLACE_EQUALITY_SOURCE_CHANGES,
    )


def keyed_parameters_source_hash(project: Path, path: str, actual: str) -> str:
    actual = parameter_dictionary_equality_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        PARAMETER_DICTIONARY_EQUALITY_TRANSITION,
        KEYED_PARAMETERS_TRANSITION,
        PARAMETER_DICTIONARY_EQUALITY_SOURCE_CHANGES,
    )


def keyed_extrema_source_hash(project: Path, path: str, actual: str) -> str:
    actual = keyed_parameters_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        KEYED_PARAMETERS_TRANSITION,
        KEYED_EXTREMA_TRANSITION,
        KEYED_PARAMETERS_SOURCE_CHANGES,
    )


def raises_greater_than_source_hash(project: Path, path: str, actual: str) -> str:
    actual = keyed_extrema_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        KEYED_EXTREMA_TRANSITION,
        RAISES_GREATER_THAN_TRANSITION,
        KEYED_EXTREMA_SOURCE_CHANGES,
    )


def raises_less_than_source_hash(project: Path, path: str, actual: str) -> str:
    actual = raises_greater_than_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        RAISES_GREATER_THAN_TRANSITION,
        RAISES_LESS_THAN_TRANSITION,
        RAISES_GREATER_THAN_SOURCE_CHANGES,
    )


def string_parameter_less_than_source_hash(project: Path, path: str, actual: str) -> str:
    actual = raises_less_than_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        RAISES_LESS_THAN_TRANSITION,
        STRING_PARAMETER_LESS_THAN_TRANSITION,
        RAISES_LESS_THAN_SOURCE_CHANGES,
    )


def parameterized_less_than_source_hash(project: Path, path: str, actual: str) -> str:
    actual = string_parameter_less_than_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        STRING_PARAMETER_LESS_THAN_TRANSITION,
        PARAMETERIZED_LESS_THAN_TRANSITION,
        STRING_PARAMETER_LESS_THAN_SOURCE_CHANGES,
    )


def dictionary_inequality_source_hash(project: Path, path: str, actual: str) -> str:
    actual = parameterized_less_than_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        PARAMETERIZED_LESS_THAN_TRANSITION,
        DICTIONARY_INEQUALITY_TRANSITION,
        PARAMETERIZED_LESS_THAN_SOURCE_CHANGES,
    )


def inequality_source_hash(project: Path, path: str, actual: str) -> str:
    actual = dictionary_inequality_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        DICTIONARY_INEQUALITY_TRANSITION,
        INEQUALITY_TRANSITION,
        DICTIONARY_INEQUALITY_SOURCE_CHANGES,
    )


def less_than_source_hash(project: Path, path: str, actual: str) -> str:
    actual = inequality_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        INEQUALITY_TRANSITION,
        LESS_THAN_TRANSITION,
        INEQUALITY_SOURCE_CHANGES,
    )


def first_assertion_source_hash(project: Path, path: str, actual: str) -> str:
    actual = less_than_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        LESS_THAN_TRANSITION,
        FIRST_ASSERTION_TRANSITION,
        LESS_THAN_SOURCE_CHANGES,
    )


def factory_source_hash(project: Path, path: str, actual: str) -> str:
    actual = first_assertion_source_hash(project, path, actual)
    return _previous_source_hash(
        project,
        path,
        actual,
        FIRST_ASSERTION_TRANSITION,
        FACTORY_TRANSITION,
        FIRST_ASSERTION_SOURCE_CHANGES,
    )


def equality_source_hash(project: Path, path: str, actual: str) -> str:
    actual = factory_source_hash(project, path, actual)
    return _previous_source_hash(
        project, path, actual, FACTORY_TRANSITION, EQUALITY_TRANSITION, FACTORY_SOURCE_CHANGES
    )


def replay_source_matches(project: Path, path: str, expected: str) -> bool:
    actual = equality_source_hash(project, path, file_hash(project / path))
    transition = project / EQUALITY_TRANSITION
    if actual != expected and path in EQUALITY_SOURCE_CHANGES and transition.is_file():
        receipt, _ = read_metadata(transition)
        predecessor = project / "benchmarks/literal-runtime-imports-v1-preservation.json"
        freeze = project / "datasets/real-v5/frozen-inputs.json"
        if (
            actual == receipt["current_sources_sha256"][path]
            and file_hash(predecessor) == receipt["previous_receipt_sha256"]
            and file_hash(freeze) == receipt["frozen_v5_sha256"]
        ):
            original, _ = read_metadata(freeze)
            actual = original["analyzer_sha256"][path]
    if _fixture_source_matches(project, path, expected, actual):
        return True
    successor = project / "benchmarks/literal-runtime-imports-v1-preservation.json"
    if path not in RUNTIME_IMPORT_SOURCE_CHANGES or not successor.is_file():
        return False
    predecessor = project / "benchmarks/pytest-fixtures-v1-preservation.json"
    receipt, _ = read_metadata(successor)
    if (
        file_hash(predecessor) != receipt["previous_receipt_sha256"]
        or actual != receipt["current_sources_sha256"][path]
    ):
        return False
    previous, _ = read_metadata(predecessor)
    return _fixture_source_matches(
        project, path, expected, previous["current_sources_sha256"][path]
    )


def _fixture_source_matches(project: Path, path: str, expected: str, actual: str) -> bool:
    if _recorded_source_matches(project, path, expected, actual):
        return True
    fixture_path = project / "benchmarks/pytest-fixtures-v1-preservation.json"
    if path not in FIXTURE_SOURCE_CHANGES or not fixture_path.is_file():
        return False
    predecessor = project / "benchmarks/finite-string-guards-v1-preservation.json"
    fixture, _ = read_metadata(fixture_path)
    if (
        file_hash(predecessor) != fixture["previous_receipt_sha256"]
        or actual != fixture["current_sources_sha256"][path]
    ):
        return False
    previous, _ = read_metadata(predecessor)
    return _recorded_source_matches(
        project, path, expected, previous["current_sources_sha256"][path]
    )


def _recorded_source_matches(project: Path, path: str, expected: str, actual: str) -> bool:
    if actual == expected:
        return True
    # Historical replays admit only the recorded module-data transitions.
    if path == "src/codeimpact/module_data.py":
        predecessor_path = (project / V3_SET_CLEANUP).with_name("parameter-tables-v1.json")
        previous, _ = read_metadata(predecessor_path)
        historical: set[str] = {previous["analyzer_sha256"][path]}
        for filename in (V3_SET_CLEANUP, V3_EMPTY_STRING_GUARD, V3_FINITE_STRING_GUARDS):
            successor_path = project / filename
            if not successor_path.is_file():
                return False
            successor, _ = read_metadata(successor_path)
            if file_hash(predecessor_path) != successor["previous_baseline_sha256"]:
                return False
            current: str = successor["analyzer_sha256"][path]
            if expected in historical and actual == current:
                return True
            historical.add(current)
            predecessor_path = successor_path
        return False
    receipt_path = project / "benchmarks/unittest-discovery-v1-preservation.json"
    if path not in POLICY_SOURCE_CHANGES or not receipt_path.is_file():
        return False
    receipt, _ = read_metadata(receipt_path)
    predecessor = project / "benchmarks/fresh-v4-preservation.json"
    if file_hash(predecessor) != receipt["previous_receipt_sha256"]:
        return False
    previous, _ = read_metadata(predecessor)
    previous_hash: str | None = previous["current_sources_sha256"].get(path)
    current_hash: str | None = receipt["current_sources_sha256"].get(path)
    if expected == previous_hash and actual == current_hash:
        return True
    transition = project / "benchmarks/variadic-dispatch-v1-preservation.json"
    if path not in VARIADIC_SOURCE_CHANGES or not transition.is_file():
        return False
    latest, _ = read_metadata(transition)
    latest_hash: str | None = latest["current_sources_sha256"].get(path)
    if file_hash(receipt_path) != latest["previous_receipt_sha256"]:
        return False
    if expected in {previous_hash, current_hash} and actual == latest_hash:
        return True
    rows_path = project / "benchmarks/parameter-rows-v1-preservation.json"
    if not rows_path.is_file():
        return False
    rows, _ = read_metadata(rows_path)
    rows_hash: str | None = rows["current_sources_sha256"].get(path)
    if file_hash(transition) != rows["previous_receipt_sha256"]:
        return False
    if expected in {previous_hash, current_hash, latest_hash} and actual == rows_hash:
        return True
    export_path = project / "benchmarks/explicit-reexports-v1-preservation.json"
    if not export_path.is_file():
        return False
    export, _ = read_metadata(export_path)
    export_hash: str | None = export["current_sources_sha256"].get(path)
    return (
        file_hash(rows_path) == export["previous_receipt_sha256"]
        and expected in {previous_hash, current_hash, latest_hash, rows_hash}
        and actual == export_hash
    )


def validate_frozen(directory: Path, project: Path = PROJECT) -> FrozenInputs:
    """Validate original inputs and the separately pinned current engine; retain old hashes."""
    selection, cases, _, _ = load_real(directory)
    frozen = FrozenInputs.model_validate(read_metadata(directory / "frozen-inputs.json")[0])
    require(
        canonical_hash(selection.model_dump()) == frozen.selection_sha256,
        "Frozen selection mismatch",
    )
    require(set(frozen.cases) == {c.id for c in cases}, "Frozen case inventory mismatch")
    for case in cases:
        receipt = frozen.cases[case.id]
        require(
            canonical_hash(case.request.model_dump()) == receipt.snapshots_sha256,
            f"Frozen snapshots mismatch: {case.id}",
        )
        require(label_hash(case) == receipt.labels_sha256, f"Frozen labels mismatch: {case.id}")
    require(
        file_hash(directory / "REVIEW.md") == frozen.review_pack_sha256,
        "Frozen source-only review pack mismatch",
    )
    baseline = active_baseline(directory, project)
    require(
        canonical_hash(frozen.model_dump()) == baseline.frozen_inputs_sha256,
        "Original frozen-input receipt mismatch",
    )
    require(
        set(baseline.original_cases_sha256) == set(frozen.cases), "Original case inventory mismatch"
    )
    for case in cases:
        require(
            canonical_hash(case.model_dump()) == baseline.original_cases_sha256[case.id],
            f"Original case annotations changed: {case.id}",
        )
    return frozen


def measurement(report: dict[str, Any]) -> dict[str, Any]:
    """Keep the first measured selections, mistakes and evidence hashes, not annotations."""
    return {
        "summary": report["summary"],
        "repositories": report["repositories"],
        "cases": report["cases"],
        "classifications": {
            item["case"]["id"]: item["results"] for item in report["evaluation"]["cases"]
        },
        "analysis_sha256": {
            item["case"]["id"]: canonical_hash(item["analysis"])
            for item in report["evaluation"]["cases"]
        },
    }


def uncertainty_counts(group: dict[str, Any]) -> dict[str, int]:
    total = group["unclassified_test_count"]
    selected = group["unclassified_recommendation_count"]
    return {"total": total, "selected": selected, "unselected": total - selected}


def evaluate_fresh(directory: Path) -> dict[str, Any]:
    frozen = validate_frozen(directory)
    baseline = active_baseline(directory)
    # Include the added receipts/review pack in the existing metadata total budget.
    metadata_paths = [
        directory / name
        for name in (
            "selection.json",
            "frozen-inputs.json",
            "first-run.json",
            BASELINE_FILE,
            EXPORTS_BASELINE_FILE,
            TABLES_BASELINE_FILE,
            LEGACY_BASELINE_FILE,
            DESCRIPTOR_BASELINE_FILE,
            LFU_BASELINE_FILE,
            DISCOVERY_BASELINE_FILE,
            MAPPING_BASELINE_FILE,
            ARGUMENT_BASELINE_FILE,
            PARTIAL_BASELINE_FILE,
        )
    ] + sorted((directory / "provenance").glob("*.json"))
    total = sum(read_metadata(path)[1] for path in metadata_paths)
    total += (directory / "REVIEW.md").stat().st_size
    require(total <= MAX_CORPUS_BYTES, "Fresh metadata total size limit exceeded")
    initial = FirstRun.model_validate(read_metadata(directory / "first-run.json")[0])
    require(initial.reference_commit == frozen.reference_commit, "First-run reference mismatch")
    require(
        initial.frozen_inputs_sha256 == canonical_hash(frozen.model_dump()),
        "First-run frozen-input receipt mismatch",
    )
    require(
        canonical_hash(initial.model_dump()) == baseline.first_run_sha256,
        "Original first-run measurement changed",
    )
    report = evaluate_real(
        directory,
        annotations={key: value.model_dump() for key, value in baseline.annotations.items()},
    )
    observed = measurement(report)
    matches = observed == initial.measurement
    current_matches = observed == baseline.measurement
    if not current_matches:
        report["evaluation"]["regressions"].append(
            "v2: measurement differs from parameter-tables-v1"
        )
    argument = RegressionBaseline.model_validate(
        read_metadata(directory / ARGUMENT_BASELINE_FILE)[0]
    )
    previous = RegressionBaseline.model_validate(
        read_metadata(directory / EXPORTS_BASELINE_FILE)[0]
    )
    tables = RegressionBaseline.model_validate(read_metadata(directory / TABLES_BASELINE_FILE)[0])
    legacy = RegressionBaseline.model_validate(read_metadata(directory / LEGACY_BASELINE_FILE)[0])
    descriptor = RegressionBaseline.model_validate(
        read_metadata(directory / DESCRIPTOR_BASELINE_FILE)[0]
    )
    lfu = RegressionBaseline.model_validate(read_metadata(directory / LFU_BASELINE_FILE)[0])
    discovery = RegressionBaseline.model_validate(
        read_metadata(directory / DISCOVERY_BASELINE_FILE)[0]
    )
    mapping = RegressionBaseline.model_validate(read_metadata(directory / MAPPING_BASELINE_FILE)[0])
    partial = RegressionBaseline.model_validate(read_metadata(directory / PARTIAL_BASELINE_FILE)[0])
    report.update(
        fresh_evaluation_schema_version="11.0",
        previous_baseline=previous.name,
        previous_baseline_sha256=baseline.previous_baseline_sha256,
        previous_summary=previous.measurement["summary"],
        tables_baseline=tables.name,
        tables_baseline_sha256=previous.previous_baseline_sha256,
        tables_summary=tables.measurement["summary"],
        legacy_baseline=legacy.name,
        legacy_baseline_sha256=tables.previous_baseline_sha256,
        legacy_summary=legacy.measurement["summary"],
        descriptor_baseline=descriptor.name,
        descriptor_baseline_sha256=legacy.previous_baseline_sha256,
        descriptor_summary=descriptor.measurement["summary"],
        lfu_baseline=lfu.name,
        lfu_baseline_sha256=descriptor.previous_baseline_sha256,
        lfu_summary=lfu.measurement["summary"],
        discovery_baseline=discovery.name,
        discovery_baseline_sha256=lfu.previous_baseline_sha256,
        discovery_summary=discovery.measurement["summary"],
        mapping_baseline=mapping.name,
        mapping_baseline_sha256=discovery.previous_baseline_sha256,
        mapping_summary=mapping.measurement["summary"],
        partial_baseline=partial.name,
        argument_baseline=argument.name,
        argument_baseline_sha256=mapping.previous_baseline_sha256,
        argument_summary=argument.measurement["summary"],
        partial_baseline_sha256=argument.previous_baseline_sha256,
        partial_summary=partial.measurement["summary"],
        active_baseline=baseline.name,
        active_baseline_sha256=canonical_hash(baseline.model_dump()),
        current_analyzer_sha256=baseline.analyzer_sha256,
        current_measurement_matches=current_matches,
        original_summary=initial.measurement["summary"],
        original_annotations_preserved=True,
        frozen_inputs=frozen.model_dump(),
        first_run_sha256=canonical_hash(initial.model_dump()),
        first_measurement_matches=matches,
        uncertainty={
            "overall": uncertainty_counts(report["summary"]),
            "repositories": {
                repo: uncertainty_counts(group) for repo, group in report["repositories"].items()
            },
            "cases": {
                case["id"]: {
                    **uncertainty_counts(case),
                    "unselected_test_ids": sorted(
                        set(case["unclassified_test_ids"]) - set(case["selected_test_ids"])
                    ),
                }
                for case in report["cases"]
            },
        },
        interpretation=(
            "Development/regression evaluation with parameter-tables-v1; "
            "original bef99db first run, module-partial-v1, argument-guards-v1 "
            "mapping-fallback-v1, test-discovery-v1, lfu-callback-v1 and "
            "descriptor-binding-v1, legacy-dispatch-v1, literal-tables-v1 and "
            "additive-exports-v1 preserved. "
            "agent-drafted labels, not independent review or runtime failures. "
            "Matching the baseline preserves mistakes; it does not certify safe test skipping."
        ),
    )
    return report


def main(argv: list[str] | None = None) -> int:
    return real_main(
        argv,
        evaluator=evaluate_fresh,
        default_corpus=Path("corpus/real-v2"),
        default_output=Path("reports/real-v2-parameter-tables-v1-evaluation.json"),
    )


if __name__ == "__main__":
    raise SystemExit(main())

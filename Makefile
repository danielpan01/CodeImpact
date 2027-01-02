.PHONY: setup dev check demo evaluate evaluate-real evaluate-real-v2 evaluate-real-v3 evaluate-real-v4 evaluate-real-v4-unittest evaluate-real-v4-variadic evaluate-real-v4-parameter-rows evaluate-real-v4-reexports evaluate-real-v5 evaluate-real-v5-equality evaluate-real-v5-factories evaluate-real-v5-first-assertion evaluate-real-v5-less-than evaluate-real-v5-inequality evaluate-real-v5-dictionary-inequality evaluate-real-v5-parameterized-less-than evaluate-real-v5-string-parameter-less-than evaluate-real-v5-raises-less-than evaluate-real-v5-raises-greater-than evaluate-real-v5-keyed-extrema evaluate-real-v5-keyed-parameters evaluate-real-v5-parameter-dictionary-equality evaluate-real-v5-parameter-replace-equality evaluate-real-v5-comparison-helper evaluate-real-v5-dictionary-comparison-helper evaluate-real-v5-namespace-callback evaluate-real-v5-warning-callback evaluate-real-v6 evaluate-real-v6-xml-declaration evaluate-real-v6-xml-formatting evaluate-real-v6-xml-attr-prefix evaluate-real-v6-xml-text-formatting evaluate-real-v6-xml-selective-cdata evaluate-real-v6-xml-cdata-callback evaluate-real-v6-xml-postprocessor evaluate-real-v6-dotenv-usecwd evaluate-real-v6-tokenize-middle evaluate-real-v6-pytest-registration evaluate-real-v6-regex-initializer evaluate-real-v6-token-operations evaluate-real-v6-regex-helpers evaluate-real-v6-token-pipelines evaluate-real-v6-token-string-parts evaluate-real-v6-token-adjacent-strings evaluate-real-v6-token-versioned-fstrings evaluate-real-v6-token-cli evaluate-real-v6-token-curly-escape evaluate-real-v6-token-roundtrip evaluate-real-v6-dotenv-values evaluate-real-v7 pilot benchmark serve verify-pilot
.PHONY: setup-python
setup: setup-python
	cd web && npm ci
setup-python:
	python3 -m venv .venv
	.venv/bin/python -m pip install -r requirements-dev.lock -r requirements-check.lock
	.venv/bin/python -m pip install --no-deps -e .
dev:
	.venv/bin/python scripts/dev.py
# Keep each evaluator in its own process. Workers share no mutable analyzer state.
TEST_WORKERS ?= 4
COVERAGE_CORE ?= sysmon
.PHONY: check-static check-fast
check-static:
	.venv/bin/ruff check src tests scripts
	.venv/bin/ruff format --check src tests scripts
	.venv/bin/mypy src
check: check-static
	COVERAGE_CORE=$(COVERAGE_CORE) .venv/bin/pytest -n $(TEST_WORKERS) --dist worksteal --durations=20
	cd web && npm run build
demo:
	.venv/bin/codeimpact --demo
.PHONY: demo-static verify-demo-static preview-demo
demo-static:
	cd web && npm run build:demo
	.venv/bin/python -m scripts.static_demo
verify-demo-static:
	.venv/bin/python -m scripts.static_demo --verify
	cd web && npm run test:demo
preview-demo: demo-static
	@echo "Open http://127.0.0.1:4173/CodeImpact/"
	.venv/bin/python -m http.server 4173 --bind 127.0.0.1 --directory web/demo-dist
evaluate:
	.venv/bin/python -m codeimpact.evaluate --runtime-imports
evaluate-real:
	.venv/bin/python -m codeimpact.real_evaluate --corpus corpus/real --output reports/real-evaluation.json
evaluate-real-v2:
	.venv/bin/python -m codeimpact.fresh_evaluate --corpus corpus/real-v2 --output reports/real-v2-parameter-tables-v1-evaluation.json
evaluate-real-v3:
	.venv/bin/python -m codeimpact.holdout_evaluate --corpus corpus/real-v3 --output reports/real-v3-finite-string-guards-v1-evaluation.json
evaluate-real-v4:
	.venv/bin/python -m codeimpact.v4_evaluate
evaluate-real-v4-unittest:
	.venv/bin/python -m codeimpact.unittest_evaluate
evaluate-real-v4-variadic:
	.venv/bin/python -m codeimpact.variadic_evaluate
evaluate-real-v4-parameter-rows:
	.venv/bin/python -m codeimpact.parameter_rows_evaluate
evaluate-real-v4-reexports:
	.venv/bin/python -m codeimpact.explicit_reexports_evaluate
evaluate-real-v5:
	.venv/bin/python -m codeimpact.v5_evaluate
evaluate-real-v5-equality:
	.venv/bin/python -m codeimpact.equality_evaluate
evaluate-real-v5-factories:
	.venv/bin/python -m codeimpact.factory_evaluate
evaluate-real-v5-first-assertion:
	.venv/bin/python -m codeimpact.first_assertion_evaluate
evaluate-real-v5-less-than:
	.venv/bin/python -m codeimpact.less_than_evaluate
evaluate-real-v5-inequality:
	.venv/bin/python -m codeimpact.inequality_evaluate
evaluate-real-v5-dictionary-inequality:
	.venv/bin/python -m codeimpact.dictionary_inequality_evaluate
evaluate-real-v5-parameterized-less-than:
	.venv/bin/python -m codeimpact.parameterized_less_than_evaluate
evaluate-real-v5-string-parameter-less-than:
	.venv/bin/python -m codeimpact.string_parameter_less_than_evaluate
evaluate-real-v5-raises-less-than:
	.venv/bin/python -m codeimpact.raises_less_than_evaluate
evaluate-real-v5-raises-greater-than:
	.venv/bin/python -m codeimpact.raises_greater_than_evaluate
evaluate-real-v5-keyed-extrema:
	.venv/bin/python -m codeimpact.keyed_extrema_evaluate
evaluate-real-v5-keyed-parameters:
	.venv/bin/python -m codeimpact.keyed_parameters_evaluate
evaluate-real-v5-parameter-dictionary-equality:
	.venv/bin/python -m codeimpact.parameter_dictionary_equality_evaluate
evaluate-real-v5-parameter-replace-equality:
	.venv/bin/python -m codeimpact.parameter_replace_equality_evaluate
evaluate-real-v5-comparison-helper:
	.venv/bin/python -m codeimpact.comparison_helper_evaluate
evaluate-real-v5-dictionary-comparison-helper:
	.venv/bin/python -m codeimpact.dictionary_comparison_helper_evaluate
evaluate-real-v5-namespace-callback:
	.venv/bin/python -m codeimpact.namespace_callback_evaluate
evaluate-real-v5-warning-callback:
	.venv/bin/python -m codeimpact.warning_callback_evaluate
evaluate-real-v6:
	.venv/bin/python -m codeimpact.v6_evaluate
evaluate-real-v6-xml-declaration:
	.venv/bin/python -m codeimpact.xml_declaration_evaluate
evaluate-real-v6-xml-formatting:
	.venv/bin/python -m codeimpact.xml_formatting_evaluate
evaluate-real-v6-xml-attr-prefix:
	.venv/bin/python -m codeimpact.xml_attr_prefix_evaluate
evaluate-real-v6-xml-text-formatting:
	.venv/bin/python -m codeimpact.xml_text_formatting_evaluate
evaluate-real-v6-xml-selective-cdata:
	.venv/bin/python -m codeimpact.xml_selective_cdata_evaluate
evaluate-real-v6-xml-cdata-callback:
	.venv/bin/python -m codeimpact.xml_cdata_callback_evaluate
evaluate-real-v6-xml-postprocessor:
	.venv/bin/python -m codeimpact.xml_postprocessor_evaluate
evaluate-real-v6-dotenv-usecwd:
	.venv/bin/python -m codeimpact.usecwd_evaluate

evaluate-real-v6-tokenize-middle:
	.venv/bin/python -m codeimpact.middle_tokens_evaluate

evaluate-real-v6-pytest-registration:
	.venv/bin/python -m codeimpact.pytest_registration_evaluate

evaluate-real-v6-regex-initializer:
	.venv/bin/python -m codeimpact.regex_initializer_evaluate

evaluate-real-v6-token-operations:
	.venv/bin/python -m codeimpact.token_operations_evaluate

evaluate-real-v6-regex-helpers:
	.venv/bin/python -m codeimpact.regex_helpers_evaluate

evaluate-real-v6-token-pipelines:
	.venv/bin/python -m codeimpact.token_pipelines_evaluate

evaluate-real-v6-token-string-parts:
	.venv/bin/python -m codeimpact.token_string_parts_evaluate

evaluate-real-v6-token-adjacent-strings:
	.venv/bin/python -m codeimpact.token_adjacent_strings_evaluate

evaluate-real-v6-token-versioned-fstrings:
	.venv/bin/python -m codeimpact.token_versioned_fstrings_evaluate

evaluate-real-v6-token-cli:
	.venv/bin/python -m codeimpact.token_cli_evaluate

evaluate-real-v6-token-curly-escape:
	.venv/bin/python -m codeimpact.token_curly_escape_evaluate

evaluate-real-v6-token-roundtrip:
	.venv/bin/python -m codeimpact.token_roundtrip_evaluate

evaluate-real-v6-dotenv-values:
	.venv/bin/python -m codeimpact.dotenv_values_evaluate

.PHONY: evaluate-real-v6-suite
evaluate-real-v6-suite:
	.venv/bin/python -m codeimpact.v6_suite

evaluate-real-v7:
	.venv/bin/python -m codeimpact.v7_evaluate

.PHONY: evaluate-real-v7-format-directives
evaluate-real-v7-format-directives:
	.venv/bin/python -m codeimpact.format_directives_evaluate

.PHONY: evaluate-real-v7-format-date-time
evaluate-real-v7-format-date-time:
	.venv/bin/python -m codeimpact.format_date_time_evaluate

.PHONY: evaluate-real-v7-format-timezone
evaluate-real-v7-format-timezone:
	.venv/bin/python -m codeimpact.format_timezone_evaluate

.PHONY: evaluate-real-v7-format-multi-date
evaluate-real-v7-format-multi-date:
	.venv/bin/python -m codeimpact.format_multi_date_evaluate

.PHONY: evaluate-real-v7-format-legacy-datetime
evaluate-real-v7-format-legacy-datetime:
	.venv/bin/python -m codeimpact.format_legacy_datetime_evaluate

.PHONY: evaluate-real-v7-format-plain-captures
evaluate-real-v7-format-plain-captures:
	.venv/bin/python -m codeimpact.format_plain_captures_evaluate

.PHONY: evaluate-real-v7-format-repeated-captures
evaluate-real-v7-format-repeated-captures:
	.venv/bin/python -m codeimpact.format_repeated_captures_evaluate

.PHONY: evaluate-real-v7-format-typed-captures
evaluate-real-v7-format-typed-captures:
	.venv/bin/python -m codeimpact.format_typed_captures_evaluate

.PHONY: evaluate-real-v7-format-aligned-captures
evaluate-real-v7-format-aligned-captures:
	.venv/bin/python -m codeimpact.format_aligned_captures_evaluate

.PHONY: evaluate-real-v7-format-fixed-point
evaluate-real-v7-format-fixed-point:
	.venv/bin/python -m codeimpact.format_fixed_point_evaluate

.PHONY: evaluate-real-v7-format-deferred-match
evaluate-real-v7-format-deferred-match:
	.venv/bin/python -m codeimpact.format_deferred_match_evaluate

.PHONY: evaluate-real-v7-format-findall
evaluate-real-v7-format-findall:
	.venv/bin/python -m codeimpact.format_findall_evaluate

.PHONY: evaluate-real-v7-format-eager-search
evaluate-real-v7-format-eager-search:
	.venv/bin/python -m codeimpact.format_eager_search_evaluate

.PHONY: evaluate-real-v7-format-literal-escaping
evaluate-real-v7-format-literal-escaping:
	.venv/bin/python -m codeimpact.format_literal_escaping_evaluate

.PHONY: evaluate-real-v7-format-untyped-flags
evaluate-real-v7-format-untyped-flags:
	.venv/bin/python -m codeimpact.format_untyped_flags_evaluate
.PHONY: evaluate-real-v7-format-hyphenated-fields
evaluate-real-v7-format-hyphenated-fields:
	.venv/bin/python -m codeimpact.format_hyphenated_fields_evaluate
.PHONY: evaluate-real-v7-format-hyphenated-typed-captures
evaluate-real-v7-format-hyphenated-typed-captures:
	.venv/bin/python -m codeimpact.format_hyphenated_typed_evaluate

.PHONY: evaluate-real-v7-format-hyphenated-alignment
evaluate-real-v7-format-hyphenated-alignment:
	.venv/bin/python -m codeimpact.format_hyphenated_alignment_evaluate

.PHONY: evaluate-real-v7-guarded-writes
evaluate-real-v7-guarded-writes:
	.venv/bin/python -m codeimpact.guarded_writes_evaluate

.PHONY: evaluate-real-v7-suite
evaluate-real-v7-suite:
	.venv/bin/python -m codeimpact.v7_suite

pilot:
	.venv/bin/python scripts/prepare_pilot.py
benchmark:
	.venv/bin/python scripts/benchmark.py
serve:
	cd web && npm run build
	.venv/bin/python -m codeimpact.serve
verify-pilot:
	.venv/bin/python scripts/verify_pilot.py

.PHONY: evaluate-real-v8
evaluate-real-v8:
	.venv/bin/python -m scripts.evaluate_real_v8

.PHONY: evaluate-real-v8-filename-dispatch
evaluate-real-v8-filename-dispatch:
	.venv/bin/python -m scripts.evaluate_filename_dispatch

.PHONY: evaluate-real-v8-descriptor-fixtures
evaluate-real-v8-descriptor-fixtures:
	.venv/bin/python -m scripts.evaluate_descriptor_fixtures

.PHONY: evaluate-real-v9
evaluate-real-v9:
	.venv/bin/python -m scripts.evaluate_real_v9

.PHONY: evaluate-real-v9-cached-registration
evaluate-real-v9-cached-registration:
	.venv/bin/python -m scripts.evaluate_cached_registration

.PHONY: evaluate-fixture-getter-validation
evaluate-fixture-getter-validation:
	.venv/bin/python -m scripts.evaluate_fixture_getters

.PHONY: evaluate-fixture-marks
evaluate-fixture-marks:
	.venv/bin/python -m scripts.evaluate_fixture_marks

.PHONY: evaluate-fixture-receivers
evaluate-fixture-receivers:
	.venv/bin/python -m scripts.evaluate_fixture_receivers

.PHONY: evaluate-schema-validation
evaluate-schema-validation:
	.venv/bin/python -m scripts.evaluate_schema_validation

.PHONY: evaluate-fixed-budget
evaluate-fixed-budget:
	.venv/bin/python -m scripts.evaluate_fixed_budget

.PHONY: evaluate-fixed-budget-isort-audit
evaluate-fixed-budget-isort-audit:
	.venv/bin/python -m scripts.evaluate_isort_audit

.PHONY: evaluate-settings-budget
evaluate-settings-budget:
	.venv/bin/python -m scripts.evaluate_settings_budget

.PHONY: evaluate-branch-ranking
evaluate-branch-ranking:
	.venv/bin/python -m scripts.evaluate_branch_ranking

.PHONY: evaluate-fixture-stream-budget
evaluate-fixture-stream-budget:
	.venv/bin/python -m scripts.evaluate_fixture_stream_budget

.PHONY: evaluate-literal-parser-ranking
evaluate-literal-parser-ranking:
	.venv/bin/python -m scripts.evaluate_literal_parser_ranking

.PHONY: evaluate-fresh-method-budget
evaluate-fresh-method-budget:
	.venv/bin/python -m scripts.evaluate_fresh_method_budget

.PHONY: evaluate-real-fresh-method
evaluate-real-fresh-method:
	.venv/bin/python -m scripts.evaluate_real_fresh_method

.PHONY: evaluate-consumed-generator
evaluate-consumed-generator:
	.venv/bin/python -m scripts.evaluate_consumed_generator

.PHONY: evaluate-sqlparse-generator
evaluate-sqlparse-generator:
	.venv/bin/python -m scripts.evaluate_sqlparse_generator

.PHONY: evaluate-outer-generator
evaluate-outer-generator:
	.venv/bin/python -m scripts.evaluate_outer_generator

.PHONY: evaluate-inner-generator
evaluate-inner-generator:
	.venv/bin/python -m scripts.evaluate_inner_generator

.PHONY: evaluate-lexer-rule
evaluate-lexer-rule:
	.venv/bin/python -m scripts.evaluate_lexer_rule

.PHONY: evaluate-split-registration
evaluate-split-registration:
	.venv/bin/python -m scripts.evaluate_split_registration

.PHONY: evaluate-eager-sql
evaluate-eager-sql:
	.venv/bin/python -m scripts.evaluate_eager_sql

.PHONY: evaluate-joined-sql
evaluate-joined-sql:
	.venv/bin/python -m scripts.evaluate_joined_sql

.PHONY: evaluate-heldout-ranking
evaluate-heldout-ranking:
	.venv/bin/python -m scripts.evaluate_heldout_ranking

.PHONY: evaluate-local-receiver
evaluate-local-receiver:
	.venv/bin/python -m scripts.evaluate_local_receiver

.PHONY: evaluate-bound-alias
evaluate-bound-alias:
	.venv/bin/python -m scripts.evaluate_bound_alias

.PHONY: evaluate-real-bound-alias
evaluate-real-bound-alias:
	.venv/bin/python -m scripts.evaluate_real_bound_alias

.PHONY: evaluate-package-method
evaluate-package-method:
	.venv/bin/python -m scripts.evaluate_package_method

.PHONY: evaluate-module-fixture
evaluate-module-fixture:
	.venv/bin/python -m scripts.evaluate_module_fixture

.PHONY: evaluate-export-list
evaluate-export-list:
	.venv/bin/python -m scripts.evaluate_export_list

.PHONY: evaluate-real-export-list
evaluate-real-export-list:
	.venv/bin/python -m scripts.evaluate_real_export_list

.PHONY: evaluate-export-membership
evaluate-export-membership:
	.venv/bin/python -m scripts.evaluate_export_membership

.PHONY: evaluate-real-export-membership
evaluate-real-export-membership:
	.venv/bin/python -m scripts.search_export_membership

.PHONY: evaluate-export-reader-history
evaluate-export-reader-history:
	.venv/bin/python -m scripts.search_export_readers

.PHONY: evaluate-trendspyg-membership
evaluate-trendspyg-membership:
	.venv/bin/python -m scripts.evaluate_trendspyg_membership

.PHONY: evaluate-export-loop
evaluate-export-loop:
	.venv/bin/python -m scripts.evaluate_export_loop

.PHONY: evaluate-data-read-ties
evaluate-data-read-ties:
	.venv/bin/python -m scripts.evaluate_data_read_ties

.PHONY: evaluate-export-equality
evaluate-export-equality:
	.venv/bin/python -m scripts.evaluate_export_equality

.PHONY: evaluate-ulid-mock-api
evaluate-ulid-mock-api:
	.venv/bin/python -m scripts.evaluate_ulid_mock_api

.PHONY: evaluate-fixture-instances
evaluate-fixture-instances:
	.venv/bin/python -m scripts.evaluate_fixture_instances

.PHONY: evaluate-real-fixture-instances
evaluate-real-fixture-instances:
	.venv/bin/python -m scripts.evaluate_real_fixture_instances

.PHONY: evaluate-inherited-members
evaluate-inherited-members:
	.venv/bin/python -m scripts.evaluate_inherited_members

.PHONY: evaluate-real-inherited-members
evaluate-real-inherited-members:
	.venv/bin/python -m scripts.evaluate_real_inherited_members

.PHONY: evaluate-construction-members
evaluate-construction-members:
	.venv/bin/python -m scripts.evaluate_construction_members

.PHONY: evaluate-local-class-members
evaluate-local-class-members:
	.venv/bin/python -m scripts.evaluate_local_class_members

.PHONY: evaluate-inherited-read-ties
evaluate-inherited-read-ties:
	.venv/bin/python -m scripts.evaluate_inherited_read_ties

.PHONY: evaluate-setup-properties
evaluate-setup-properties:
	.venv/bin/python -m scripts.evaluate_setup_properties

.PHONY: evaluate-evidence-priority
evaluate-evidence-priority:
	.venv/bin/python -m scripts.evaluate_evidence_priority

.PHONY: evaluate-annotation-impact
evaluate-annotation-impact:
	.venv/bin/python -m scripts.evaluate_annotation_impact

.PHONY: evaluate-postponed-imports
evaluate-postponed-imports:
	.venv/bin/python -m scripts.evaluate_postponed_imports

.PHONY: evaluate-test-package-alias
evaluate-test-package-alias:
	.venv/bin/python -m scripts.evaluate_package_alias

.PHONY: evaluate-guarded-typing
evaluate-guarded-typing:
	.venv/bin/python -m scripts.evaluate_guarded_typing

.PHONY: evaluate-initialization-impact
evaluate-initialization-impact:
	.venv/bin/python -m scripts.evaluate_initialization_impact

.PHONY: evaluate-formatter-exports
evaluate-formatter-exports:
	.venv/bin/python -m scripts.evaluate_formatter_exports

.PHONY: evaluate-returned-wrappers
evaluate-returned-wrappers:
	.venv/bin/python -m scripts.evaluate_returned_wrappers

.PHONY: evaluate-retry-wrappers
evaluate-retry-wrappers:
	.venv/bin/python -m scripts.evaluate_retry_wrappers

.PHONY: evaluate-retry-cells
evaluate-retry-cells:
	.venv/bin/python -m scripts.evaluate_retry_cells

.PHONY: evaluate-async-dispatch
evaluate-async-dispatch:
	.venv/bin/python -m scripts.evaluate_async_dispatch

.PHONY: evaluate-retry-policy
evaluate-retry-policy:
	.venv/bin/python -m scripts.evaluate_retry_policy

.PHONY: evaluate-policy-transfer compare-policy
evaluate-policy-transfer:
	.venv/bin/python -m scripts.evaluate_policy_transfer

compare-policy:
	@.venv/bin/python -m scripts.compare_policy

.PHONY: evaluate-http-dispatch audit-accuracy compare-impact explain-impact benchmark-impact profile-impact
evaluate-http-dispatch:
	.venv/bin/python -m scripts.evaluate_http_dispatch $(IMPACT_FLAGS)
audit-accuracy:
	.venv/bin/python -m scripts.impact_audit
compare-impact:
	@.venv/bin/python -m scripts.compare_impact
explain-impact:
	@.venv/bin/python -m scripts.compare_impact --explain
benchmark-impact:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_impact
profile-impact:
	@.venv/bin/python -m scripts.profile_impact
check-fast: check-static
	.venv/bin/pytest --no-cov tests/test_http_*.py tests/test_impact_*.py tests/test_scope_*.py tests/test_package_*.py tests/test_batch_*.py tests/test_helper_*.py tests/test_argument_*.py tests/test_receiver_*.py tests/test_semantic_*.py tests/test_lifecycle_*.py tests/test_safe*.py tests/test_atlas_*.py tests/test_horizon_*.py tests/test_prism_*.py tests/test_meridian_*.py tests/test_revision_evidence.py tests/test_transfer_replay.py
	$(MAKE) evaluate evaluate-fixed-budget

.PHONY: evaluate-module-scope compare-scope explain-scope benchmark-scope profile-scope
evaluate-module-scope:
	@.venv/bin/python -m scripts.evaluate_module_scope $(SCOPE_FLAGS)
compare-scope:
	@.venv/bin/python -m scripts.compare_scope
explain-scope:
	@.venv/bin/python -m scripts.compare_scope --explain
benchmark-scope:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_scope
profile-scope:
	@.venv/bin/python -m scripts.profile_scope

.PHONY: evaluate-package-dispatch compare-package benchmark-package
evaluate-package-dispatch:
	@.venv/bin/python -m scripts.evaluate_package_dispatch $(PACKAGE_FLAGS)
compare-package:
	@.venv/bin/python -m scripts.compare_package
benchmark-package:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_package

.PHONY: evaluate-batch-pipeline compare-batch benchmark-batch
evaluate-batch-pipeline:
	@.venv/bin/python -m scripts.evaluate_batch_pipeline $(BATCH_FLAGS)
compare-batch:
	@.venv/bin/python -m scripts.compare_batch
benchmark-batch:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_batch

.PHONY: evaluate-exported-helper compare-helper benchmark-helper profile-helper
evaluate-exported-helper:
	@.venv/bin/python -m scripts.evaluate_exported_helper $(HELPER_FLAGS)
compare-helper:
	@.venv/bin/python -m scripts.compare_helper
benchmark-helper:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_helper
profile-helper:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_helper

.PHONY: evaluate-argument-dispatch compare-arguments benchmark-arguments profile-arguments
evaluate-argument-dispatch:
	@.venv/bin/python -m scripts.evaluate_argument_dispatch $(ARGUMENT_FLAGS)
compare-arguments:
	@.venv/bin/python -m scripts.compare_arguments
benchmark-arguments:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_arguments
profile-arguments:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_arguments

.PHONY: evaluate-receiver-dispatch compare-receivers benchmark-receivers
evaluate-receiver-dispatch:
	@.venv/bin/python -m scripts.evaluate_receiver_dispatch $(RECEIVER_FLAGS)
compare-receivers:
	@.venv/bin/python -m scripts.compare_receivers
benchmark-receivers:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_receivers

.PHONY: evaluate-semantic-flow audit-semantic-flow compare-semantic-flow explain-semantic-flow
.PHONY: export-semantic-comparison benchmark-semantic-flow verify-semantic-determinism
.PHONY: benchmark-semantic-active profile-semantic-flow
evaluate-semantic-flow:
	@.venv/bin/python -m scripts.evaluate_semantic_flow $(SEMANTIC_FLAGS)
audit-semantic-flow:
	@.venv/bin/python -m scripts.audit_semantic_flow
compare-semantic-flow:
	@.venv/bin/python -m scripts.compare_semantic_flow
explain-semantic-flow:
	@.venv/bin/python -m scripts.compare_semantic_flow --explain
export-semantic-comparison:
	@.venv/bin/python -m scripts.export_semantic_comparison
benchmark-semantic-flow:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_semantic_flow
benchmark-semantic-active:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_semantic_flow --active
verify-semantic-determinism:
	@.venv/bin/python -m scripts.evaluate_semantic_flow --determinism
profile-semantic-flow:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_semantic_flow

.PHONY: evaluate-lifecycle-flow audit-lifecycle-flow compare-lifecycle-flow explain-lifecycle-flow
.PHONY: export-lifecycle-comparison benchmark-lifecycle-flow verify-lifecycle-determinism
.PHONY: profile-lifecycle-flow verify-lifecycle-comparisons
evaluate-lifecycle-flow:
	@.venv/bin/python -m scripts.evaluate_lifecycle_flow
audit-lifecycle-flow:
	@.venv/bin/python -m scripts.audit_lifecycle_flow
compare-lifecycle-flow explain-lifecycle-flow:
	@.venv/bin/python -m scripts.compare_lifecycle_flow
export-lifecycle-comparison:
	@.venv/bin/python -m scripts.export_lifecycle_comparison
verify-lifecycle-comparisons:
	@.venv/bin/python -m scripts.check_lifecycle_comparisons
benchmark-lifecycle-flow:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_lifecycle_flow
verify-lifecycle-determinism:
	@.venv/bin/python -m scripts.evaluate_lifecycle_flow --determinism
profile-lifecycle-flow:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_lifecycle_flow

.PHONY: evaluate-safe-runner audit-safe-runner compare-safe-runner verify-safe-runner-determinism
.PHONY: profile-safe-runner benchmark-safe-runner
evaluate-safe-runner:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_safe_runner
audit-safe-runner:
	@.venv/bin/python -m scripts.evaluate_safe_runner --audit
	@.venv/bin/python -m scripts.audit_safe_runner
compare-safe-runner:
	@.venv/bin/python -m scripts.compare_safe_runner
verify-safe-runner-determinism:
	@.venv/bin/python -m scripts.evaluate_safe_runner --determinism
profile-safe-runner:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.safeperf_profile
benchmark-safe-runner:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_safe_runner "$${OUTPUT:-reports/safe-runner-trial.json}"

.PHONY: evaluate-atlas audit-atlas compare-atlas explain-atlas inventory-atlas
.PHONY: verify-atlas-source verify-atlas-first verify-atlas-determinism verify-atlas-comparisons
.PHONY: profile-atlas benchmark-atlas verify-atlas-resources export-atlas-comparison test-atlas
.PHONY: verify-atlas
reports/safe-runner-v1.json:
	@$(MAKE) evaluate-safe-runner
evaluate-atlas: reports/safe-runner-v1.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_atlas
reports/atlas-v1.json:
	@$(MAKE) evaluate-atlas >&2
audit-atlas:
	@.venv/bin/python -m scripts.verify_atlas
.PHONY: review-atlas
review-atlas:
	@.venv/bin/python -m scripts.review_atlas
compare-atlas explain-atlas: reports/atlas-v1.json
	@.venv/bin/python -m scripts.compare_atlas
inventory-atlas: reports/safe-runner-v1.json
	@.venv/bin/python -m scripts.atlas_diagnostic
export-atlas-comparison: reports/atlas-v1.json
	@.venv/bin/python -m scripts.export_atlas_comparison
verify-atlas-comparisons:
	@.venv/bin/python -m scripts.export_atlas_comparison --check
verify-atlas-source:
	@.venv/bin/python -m scripts.atlas_screen
verify-atlas-first:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_atlas --fresh
verify-atlas-determinism: reports/safe-runner-v1.json
	@.venv/bin/python -m scripts.evaluate_atlas --determinism --workers "$${ATLAS_WORKERS:-2}"
profile-atlas:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_atlas
benchmark-atlas:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_atlas "$${OUTPUT:-reports/atlas-trial.json}"
verify-atlas-resources:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_atlas --verify datasets/atlas-v1/resources.json
test-atlas:
	@.venv/bin/pytest --no-cov tests/test_atlas_*.py
verify-atlas:
	$(MAKE) test-atlas evaluate-atlas audit-atlas verify-atlas-determinism verify-atlas-comparisons verify-atlas-resources

# Horizon v1 is a read-only successor. Existing Atlas commands remain independent.
.PHONY: test-horizon verify-horizon-source verify-horizon-binding evaluate-horizon-development
.PHONY: evaluate-horizon audit-horizon verify-horizon-first verify-horizon-determinism
.PHONY: profile-horizon benchmark-horizon verify-horizon-resources verify-horizon review-horizon
.PHONY: inventory-horizon compare-horizon explain-horizon withdrawals-horizon review-demo
.PHONY: export-horizon-comparison verify-horizon-comparisons
test-horizon:
	@.venv/bin/pytest --no-cov tests/test_horizon_*.py
verify-horizon-source:
	@.venv/bin/python -m scripts.horizon_screen
verify-horizon-binding:
	@.venv/bin/python -m scripts.horizon_package
evaluate-horizon-development: reports/atlas-v1.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_horizon --development
evaluate-horizon: reports/atlas-v1.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_horizon
reports/horizon-v1.json:
	@$(MAKE) evaluate-horizon >&2
audit-horizon: reports/horizon-v1.json
	@.venv/bin/python -m scripts.verify_horizon
review-horizon: reports/horizon-v1.json
	@.venv/bin/python -m scripts.review_horizon
verify-horizon-first:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_horizon --fresh
verify-horizon-determinism: reports/atlas-v1.json
	@.venv/bin/python -m scripts.evaluate_horizon --determinism --workers "$${HORIZON_WORKERS:-2}"
compare-horizon explain-horizon: reports/horizon-v1.json
	@.venv/bin/python -m scripts.compare_horizon
inventory-horizon: reports/horizon-v1.json
	@.venv/bin/python -m scripts.compare_horizon --inventory
withdrawals-horizon: reports/horizon-v1.json
	@.venv/bin/python -m scripts.compare_horizon --withdrawals
profile-horizon: reports/atlas-v1.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_horizon
benchmark-horizon:
	@mkdir -p reports
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_horizon "$${OUTPUT:-reports/horizon-trial.json}"
verify-horizon-resources:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_horizon --verify datasets/horizon-v1/resources.json
export-horizon-comparison: reports/horizon-v1.json
	@.venv/bin/python -m scripts.export_horizon_comparison
verify-horizon-comparisons: reports/horizon-v1.json
	@.venv/bin/python -m scripts.export_horizon_comparison --verify
verify-horizon:
	$(MAKE) test-horizon verify-horizon-source verify-horizon-binding evaluate-horizon audit-horizon review-horizon
	$(MAKE) verify-horizon-determinism verify-horizon-comparisons verify-horizon-resources
review-demo:
	@.venv/bin/python -m scripts.review_report --demo

.PHONY: test-prism verify-prism-source verify-prism-safety evaluate-prism-development review-prism
.PHONY: evaluate-prism verify-prism-first audit-prism verify-prism-determinism verify-prism
.PHONY: profile-prism benchmark-prism verify-prism-resources verify-prism-comparisons
.PHONY: explain-prism compare-prism inventory-prism export-prism-comparison
test-prism:
	@.venv/bin/pytest --no-cov tests/test_prism_*.py
verify-prism-source:
	@.venv/bin/python -m scripts.prism_screen
verify-prism-safety:
	@.venv/bin/python -m scripts.check_prism
review-prism:
	@.venv/bin/python -m scripts.review_prism
evaluate-prism-development: reports/horizon-v1.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_prism --development
evaluate-prism: reports/horizon-v1.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_prism
reports/prism-v1.json: reports/horizon-v1.json
	@$(MAKE) evaluate-prism >&2
verify-prism-first:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_prism --fresh
audit-prism: reports/prism-v1.json
	@.venv/bin/python -m scripts.verify_prism
verify-prism-determinism: reports/horizon-v1.json
	@.venv/bin/python -m scripts.evaluate_prism --determinism --workers "$${PRISM_WORKERS:-2}"
profile-prism: reports/horizon-v1.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_prism
benchmark-prism:
	@mkdir -p reports
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_prism "$${OUTPUT:-reports/prism-trial.json}"
verify-prism-resources:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_prism --verify datasets/prism-v1/resources.json
verify-prism-comparisons: reports/prism-v1.json
	@.venv/bin/python -m scripts.export_prism_comparison --verify
export-prism-comparison: reports/prism-v1.json
	@.venv/bin/python -m scripts.export_prism_comparison
compare-prism explain-prism: reports/prism-v1.json
	@.venv/bin/python -m scripts.compare_prism
inventory-prism: reports/prism-v1.json
	@.venv/bin/python -m scripts.compare_prism --inventory
verify-prism:
	$(MAKE) test-prism verify-prism-source verify-prism-safety review-prism evaluate-prism audit-prism
	$(MAKE) verify-prism-resources verify-prism-comparisons verify-prism-determinism

# Meridian v1 consumes a hash-verified, immutable Prism materialization. In CI
# only this artifact crosses jobs. Rebuild the earlier ladder if it is absent.
.PHONY: meridian-input test-meridian review-meridian verify-meridian-safety verify-meridian-source
.PHONY: evaluate-meridian-development evaluate-meridian verify-meridian-first audit-meridian
.PHONY: verify-meridian-determinism verify-meridian-comparisons verify-meridian-resources
.PHONY: profile-meridian benchmark-meridian export-meridian-comparison inventory-meridian
.PHONY: compare-meridian explain-meridian verify-meridian
meridian-input:
	@test -f reports/prism-v1.json || $(MAKE) reports/prism-v1.json >&2
test-meridian:
	@.venv/bin/pytest --no-cov tests/test_meridian_*.py
verify-meridian-source:
	@.venv/bin/python -m scripts.meridian_screen
	@.venv/bin/python -m scripts.verify_meridian --historical
verify-meridian-safety:
	@.venv/bin/python -m scripts.check_meridian
review-meridian:
	@.venv/bin/python -m scripts.review_meridian
evaluate-meridian-development: meridian-input
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_meridian --development
evaluate-meridian: meridian-input
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_meridian
reports/meridian-v1/report.json: | meridian-input
	@$(MAKE) evaluate-meridian >&2
verify-meridian-first:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_meridian --fresh
audit-meridian: reports/meridian-v1/report.json
	@.venv/bin/python -m scripts.verify_meridian
verify-meridian-determinism: meridian-input
	@.venv/bin/python -m scripts.evaluate_meridian --determinism --workers "$${MERIDIAN_WORKERS:-2}"
profile-meridian: meridian-input
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.profile_meridian
benchmark-meridian:
	@mkdir -p reports/meridian-v1
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_meridian "$${OUTPUT:-reports/meridian-v1/local-trial.json}"
verify-meridian-resources:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_meridian --verify datasets/meridian-v1/resources.json
verify-meridian-comparisons: reports/meridian-v1/report.json
	@.venv/bin/python -m scripts.export_meridian_comparison --verify
export-meridian-comparison: reports/meridian-v1/report.json
	@.venv/bin/python -m scripts.export_meridian_comparison
compare-meridian explain-meridian: reports/meridian-v1/report.json
	@.venv/bin/python -m scripts.compare_meridian
inventory-meridian: reports/meridian-v1/report.json
	@.venv/bin/python -m scripts.compare_meridian --inventory
verify-meridian:
	$(MAKE) test-meridian verify-meridian-source verify-meridian-safety review-meridian evaluate-meridian
	$(MAKE) audit-meridian verify-meridian-resources verify-meridian-comparisons verify-meridian-determinism

# Case owner v1 is a separate review of Meridian's conditional script additions.
.PHONY: test-case-owner evaluate-case-owner verify-case-owner
test-case-owner:
	@.venv/bin/pytest --no-cov tests/test_case_owner.py
evaluate-case-owner: reports/meridian-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_case_owner
verify-case-owner: test-case-owner reports/meridian-v1/report.json
	@set -e; for seed in 11 73; do \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_case_owner --verify; \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_case_owner --verify --reverse; \
	done

# Offline constructor edit admission, layered over the checked Case owner and Meridian orders.
.PHONY: test-constructor-flow evaluate-constructor-flow verify-constructor-flow
test-constructor-flow:
	@.venv/bin/pytest --no-cov tests/test_constructor_flow.py
evaluate-constructor-flow: reports/meridian-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_constructor_flow
verify-constructor-flow: test-constructor-flow reports/meridian-v1/report.json
	@set -e; for seed in 11 73; do \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_constructor_flow --verify; \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_constructor_flow --verify --reverse; \
	done

# Offline logging record delivery over authenticated Constructor flow orders.
.PHONY: test-logging-delivery evaluate-logging-delivery verify-logging-delivery
test-logging-delivery:
	@.venv/bin/pytest --no-cov tests/test_logging_delivery.py
reports/constructor-flow-v1.json:
	@$(MAKE) evaluate-constructor-flow >&2
evaluate-logging-delivery: reports/constructor-flow-v1.json reports/meridian-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_logging_delivery
verify-logging-delivery: test-logging-delivery reports/constructor-flow-v1.json reports/meridian-v1/report.json
	@set -e; for seed in 11 73; do \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_logging_delivery --verify; \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_logging_delivery --verify --reverse; \
	done

# Offline returned-callable proof over the authenticated logging delivery report.
.PHONY: test-fixture-runner evaluate-fixture-runner verify-fixture-runner
test-fixture-runner:
	@.venv/bin/pytest --no-cov tests/test_fixture_runner.py
reports/logging-delivery-v1.json:
	@$(MAKE) evaluate-logging-delivery >&2
evaluate-fixture-runner: reports/logging-delivery-v1.json reports/constructor-flow-v1.json reports/meridian-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_fixture_runner
	@.venv/bin/python -m scripts.recount_fixture_runner
verify-fixture-runner: test-fixture-runner reports/logging-delivery-v1.json reports/constructor-flow-v1.json reports/meridian-v1/report.json
	@set -e; for seed in 11 73; do \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_fixture_runner --verify; \
		PYTHONHASHSEED=$$seed .venv/bin/python -m scripts.evaluate_fixture_runner --verify --reverse; \
	done

# Hash seeds 11 and 73, snapshots forward and reversed. The four runs share no output, so they go together.
define four-modes
	@set -e; pids=; for seed in 11 73; do for way in "" --reverse; do \
		PYTHONHASHSEED=$$seed .venv/bin/python -m $(1) --verify $$way --workers 1 & pids="$$pids $$!"; \
	done; done; for pid in $$pids; do wait $$pid; done
endef

# Offline proofs that a test arrives at a changed operation, over the authenticated fixture runner
# orders. A producer and a separately written checker have to agree on every record.
.PHONY: test-operation-reach evaluate-operation-reach verify-operation-reach
test-operation-reach:
	@.venv/bin/pytest --no-cov -n 4 tests/test_operation_*.py tests/test_reach_check*.py \
		tests/test_evaluate_operation_reach.py
reports/fixture-runner-v1.json:
	@$(MAKE) evaluate-fixture-runner >&2
evaluate-operation-reach: reports/fixture-runner-v1.json reports/logging-delivery-v1.json reports/constructor-flow-v1.json reports/meridian-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_operation_reach
	@.venv/bin/python -m scripts.recount_operation_reach
verify-operation-reach: test-operation-reach reports/fixture-runner-v1.json reports/logging-delivery-v1.json reports/constructor-flow-v1.json reports/meridian-v1/report.json
	$(call four-modes,scripts.evaluate_operation_reach)

# Offline proofs that a test avoids every changed operation, joined with the reach proofs.
.PHONY: test-path-closure evaluate-path-closure verify-path-closure
test-path-closure:
	@.venv/bin/pytest --no-cov -n 4 tests/test_avoid_check*.py tests/test_runner_settings.py \
		tests/test_operation_bypass.py tests/test_operation_arms.py tests/test_evaluate_path_closure.py
reports/operation-reach.json:
	@$(MAKE) evaluate-operation-reach >&2
evaluate-path-closure: reports/operation-reach.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_path_closure
	@.venv/bin/python -m scripts.recount_path_closure
verify-path-closure: test-path-closure reports/operation-reach.json
	$(call four-modes,scripts.evaluate_path_closure)

# One reason for every kept, added and withdrawn test: make explain-decision CASE=... TEST=... [BUDGET=5]
.PHONY: test-decision-ledger decision-ledger explain-decision policy-study development-audit
test-decision-ledger:
	@.venv/bin/pytest --no-cov -n 4 tests/test_decision_ledger.py tests/test_policy_study.py \
		tests/test_review_metrics.py tests/test_development_audit.py
reports/operation_facts.json: reports/operation-reach.json
	@$(MAKE) evaluate-path-closure >&2
decision-ledger: reports/operation_facts.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.decision_ledger build --facts reports/operation_facts.json
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.decision_ledger build --verify --facts reports/operation_facts.json
	@.venv/bin/python -m scripts.decision_ledger summary --facts reports/operation_facts.json
explain-decision: reports/operation_facts.json
	@.venv/bin/python -m scripts.decision_ledger query "$$CASE" "$$TEST" --budget "$${BUDGET:-5}" --facts reports/operation_facts.json
policy-study: reports/operation_facts.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.policy_study --facts reports/operation_facts.json
reports/policy_study.json: reports/operation_facts.json
	@$(MAKE) policy-study >&2
# Checks the tables of SENSITIVITY.md and one of ROUTES.md. WRITE=1 fills them.
development-audit: reports/policy_study.json
	@.venv/bin/python -m scripts.development_audit $(if $(WRITE),--write)
	@.venv/bin/python -m scripts.development_audit --projections $(if $(WRITE),--write)

# Opt-in stress runs on authored programs that nothing ever executes. No default target or CI job needs them.
.PHONY: test-scenarios scenarios-smoke scenarios-full corruption-audit
test-scenarios:
	@.venv/bin/pytest --no-cov -n 4 tests/test_scenario*.py tests/test_evidence_corruption.py
# The second study fails while the producer still makes its known wrong claims, so it comes last.
scenarios-smoke:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.scenario_transform --smoke
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.scenario_run --smoke
scenarios-full:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.scenario_transform --full --jobs 3
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.scenario_run --full --workers 3
corruption-audit:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evidence_corruption --workers 3

# Timing of the offline proofs on the inherited workloads, 18 cyclic rotations and their reversals. A folder
# is written once and keeps every raw sample. Use a quiet machine.
.PHONY: test-benchmark-operation benchmark-operation verify-operation-resources
test-benchmark-operation:
	@.venv/bin/pytest --no-cov tests/test_benchmark_operation.py tests/test_operation_limits.py \
		tests/test_phase_manifest.py
benchmark-operation:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_operation run "$${OUTPUT:-reports/operation-benchmark/run}"
verify-operation-resources:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_operation verify "$${OUTPUT:-reports/operation-benchmark/run}"

# One sealed prospective panel. The freeze and the first prediction are no targets on purpose.
.PHONY: test-vantage check-vantage-source label-pack-vantage replay-vantage compare-vantage why-vantage
VANTAGE := datasets/vantage-v1/first
REPLAYS ?= reports/vantage-v1/replays
RESULT ?= reports/vantage-v1/result
test-vantage:
	@.venv/bin/pytest --no-cov -n 2 tests/test_vantage_run.py tests/test_vantage_screen.py tests/test_phase_manifest.py
# Without --source this command prints label counts. Nobody should read them before the first prediction.
check-vantage-source:
	@.venv/bin/python -m scripts.vantage_screen --source
# A blank sheet for a human reviewer, or with CASE the source of one change. Neither shows a label.
label-pack-vantage:
	@.venv/bin/python -m scripts.vantage_screen $(if $(value CASE),--blind "$$CASE",--human-worksheet)
# Never replaces a result. Name another folder for another run.
replay-vantage:
	@set -e; for mode in 11-forward-prepared 11-forward-cold 11-reverse-prepared 11-reverse-cold \
		73-forward-prepared 73-forward-cold 73-reverse-prepared 73-reverse-cold; do \
		.venv/bin/python -m scripts.vantage_run replay $(VANTAGE) $(REPLAYS) --mode $$mode --workers 2; \
	done
compare-vantage:
	@.venv/bin/python -m scripts.vantage_run compare $(VANTAGE) $(RESULT) --replays $(REPLAYS)
why-vantage:
	@.venv/bin/python -m scripts.vantage_run why $(VANTAGE) "$$CASE" "$$TEST"

# Offline proofs through classes that a project metaclass builds, over the sealed orders of path closure and
# of the opened Vantage panel. Both are development data. The scenarios are authored text that nothing runs.
.PHONY: test-metaclass-flow evaluate-metaclass-flow verify-metaclass-flow
.PHONY: metaclass-scenarios metaclass-scenarios-smoke
test-metaclass-flow:
	@.venv/bin/pytest --no-cov -n 4 tests/test_metaclass_*.py tests/test_evaluate_metaclass_flow.py \
		tests/test_operation_shared_errors.py
reports/path-closure.json: reports/operation-reach.json
	@$(MAKE) evaluate-path-closure >&2
evaluate-metaclass-flow: reports/path-closure.json reports/policy_study.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_metaclass_flow
	@.venv/bin/python -m scripts.recount_metaclass_flow
verify-metaclass-flow: test-metaclass-flow reports/path-closure.json reports/policy_study.json
	$(call four-modes,scripts.evaluate_metaclass_flow)
	@test -f reports/metaclass-flow.json || PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_metaclass_flow
	@.venv/bin/python -m scripts.recount_metaclass_flow
metaclass-scenarios:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.metaclass_scenarios run "$${OUTPUT:-reports/metaclass-scenarios.jsonl}" --jobs 3
metaclass-scenarios-smoke:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.metaclass_scenarios smoke

# Offline withdrawal of tests that nothing but an old doubt about the runner configuration keeps, over the sealed
# combined order of milestone 98. Both populations are development data. The shipped analyzer does not change.
.PHONY: test-protection-resolution evaluate-protection-resolution verify-protection-resolution
test-protection-resolution:
	@.venv/bin/pytest --no-cov -n 4 tests/test_protection_*.py tests/test_*_protection_resolution.py
reports/metaclass-flow.json: reports/path-closure.json reports/policy_study.json
	@$(MAKE) evaluate-metaclass-flow >&2
evaluate-protection-resolution: reports/metaclass-flow.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_protection_resolution
	@.venv/bin/python -m scripts.recount_protection_resolution
verify-protection-resolution: test-protection-resolution reports/metaclass-flow.json
	$(call four-modes,scripts.evaluate_protection_resolution)
	@test -f reports/protection-resolution.json || PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_protection_resolution
	@.venv/bin/python -m scripts.recount_protection_resolution

# Offline proof that no other test file can change what an older avoidance proof relies on, over the sealed order of
# milestone 99. All populations are development data. The shipped analyzer does not change.
.PHONY: test-cross-file-state evaluate-cross-file-state verify-cross-file-state
test-cross-file-state:
	@.venv/bin/pytest --no-cov -n 6 tests/test_cross_file_*.py tests/test_*_cross_file_state.py
reports/protection-resolution.json: reports/metaclass-flow.json
	@$(MAKE) evaluate-protection-resolution >&2
evaluate-cross-file-state: reports/protection-resolution.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_cross_file_state
	@.venv/bin/python -m scripts.recount_cross_file_state
verify-cross-file-state: test-cross-file-state reports/protection-resolution.json
	$(call four-modes,scripts.evaluate_cross_file_state)
	@test -f reports/cross-file-state.json || PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_cross_file_state
	@.venv/bin/python -m scripts.recount_cross_file_state

# Offline only. The prospective targets never create or replace a first observation.
.PHONY: test-proof-obligations evaluate-proof-obligations verify-proof-obligations
.PHONY: test-isolation-guard verify-isolation-guard test-compass evaluate-compass
.PHONY: verify-compass recount-compass verify-compass-fresh verify-compass-runtime
.PHONY: benchmark-compass profile-compass check-compass-source
COMPASS_WORKERS ?= 2
reports/cross-file-state.json: reports/protection-resolution.json
	@$(MAKE) evaluate-cross-file-state >&2
test-proof-obligations:
	@.venv/bin/pytest --no-cov tests/test_proof_obligations.py
evaluate-proof-obligations: reports/cross-file-state.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_proof_obligations --workers $(COMPASS_WORKERS)
	@.venv/bin/python -m scripts.recount_proof_obligations
reports/proof-obligations.json: reports/cross-file-state.json
	@$(MAKE) evaluate-proof-obligations >&2
verify-proof-obligations: test-proof-obligations reports/proof-obligations.json
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_proof_obligations --verify --reverse --workers 1
	@.venv/bin/python -m scripts.recount_proof_obligations

test-isolation-guard:
	@.venv/bin/pytest --no-cov tests/test_isolation_guard*.py
verify-isolation-guard: test-isolation-guard
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.isolation_guard_campaign --verify
test-compass:
	@.venv/bin/pytest --no-cov tests/test_compass_*.py
evaluate-compass: reports/proof-obligations.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_compass --workers $(COMPASS_WORKERS)
	@.venv/bin/python -m scripts.recount_compass
reports/compass/report.json: reports/proof-obligations.json
	@$(MAKE) evaluate-compass >&2
recount-compass: reports/compass/report.json
	@.venv/bin/python -m scripts.recount_compass
verify-compass: test-compass reports/compass/report.json
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_compass --reverse --verify --workers 1
	@.venv/bin/python -m scripts.recount_compass
check-compass-source:
	@.venv/bin/python -m scripts.compass_capture_screen
verify-compass-fresh: check-compass-source
	@.venv/bin/python -m scripts.compass_fresh verify --optimized --reverse --seed 73
	@.venv/bin/python -m scripts.recount_compass --fresh
verify-compass-runtime: reports/cross-file-state.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.compass_equivalence --workers $(COMPASS_WORKERS)
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.compass_equivalence --verify --workers 1 --reverse
profile-compass:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_operation profile aioretry_policy riprova_timeout traitlets init_guard scrapedo_hooks
benchmark-compass:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_compass --output "$${OUTPUT:-reports/compass/trial.jsonl}"

# Relay 105–110. Only immutable replay and comparison, never a first prediction.
.PHONY: test-relay check-relay-source verify-relay-compatibility evaluate-relay
.PHONY: verify-relay recount-relay verify-relay-runtime verify-relay-regressions
.PHONY: recount-relay-fresh verify-relay-fresh benchmark-relay verify-relay-resources
.PHONY: profile-relay compare-relay verify-relay-release
.PHONY: benchmark-relay-rotation verify-relay-rotation
RELAY_WORKERS ?= 2

test-relay:
	@.venv/bin/python -m pytest --no-cov tests/test_relay_*.py tests/test_benchmark_relay.py

check-relay-source:
	@.venv/bin/python -m scripts.relay_fresh_screen

reports/compass/fresh.json:
	@.venv/bin/python -m scripts.compass_fresh recount

verify-relay-compatibility: reports/compass/report.json reports/compass/fresh.json
	@.venv/bin/python -m scripts.relay_compatibility

evaluate-relay: reports/compass/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_relay --workers $(RELAY_WORKERS)

recount-relay:
	@.venv/bin/python -m scripts.recount_relay

verify-relay:
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_relay --workers 1 --reverse --verify

verify-relay-runtime:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.relay_equivalence --workers $(RELAY_WORKERS)
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.relay_equivalence --workers 1 --reverse

verify-relay-regressions:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.relay_campaign
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.relay_campaign --holdout
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.relay_delivery_campaign
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.relay_delivery_campaign --holdout
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.relay_receiver_campaign
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.relay_receiver_campaign --holdout

recount-relay-fresh:
	@.venv/bin/python -m scripts.relay_prospective recount

verify-relay-fresh:
	@.venv/bin/python -m scripts.relay_prospective verify

benchmark-relay:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay --diagnostic \
		--output "$${OUTPUT:-reports/relay/trial.jsonl}"

profile-relay:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay --diagnostic --profile \
		--workload "$${WORKLOAD:-aioretry_policy}"

verify-relay-resources:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay --diagnostic --verify \
		--output datasets/relay-v1/diagnostic.jsonl
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay_rotation verify \
		datasets/relay-v1/rotation | cmp datasets/relay-v1/rotation-result.json -

# Optional full schedule for the operation worker only. Exclusive directory.
benchmark-relay-rotation:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay_rotation run \
		"$${OUTPUT:-reports/relay/rotation}"

verify-relay-rotation:
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_relay_rotation verify \
		"$${OUTPUT:-reports/relay/rotation}"

compare-relay:
	@.venv/bin/python -m scripts.relay_release

verify-relay-release:
	$(MAKE) verify-relay-compatibility test-relay check-relay-source
	$(MAKE) evaluate-relay verify-relay recount-relay
	$(MAKE) verify-relay-regressions verify-relay-runtime verify-relay-resources
	$(MAKE) verify-relay-fresh compare-relay

# Milestone 111. The measured Relay parents remain immutable inputs.
.PHONY: test-wsgi evaluate-wsgi verify-wsgi benchmark-wsgi
reports/relay/report.json:
	$(MAKE) evaluate-relay

test-wsgi:
	@.venv/bin/python -m pytest --no-cov tests/test_wsgi_delivery.py
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.wsgi_campaign development

evaluate-wsgi: reports/relay/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_wsgi

reports/wsgi-delivery-v1/report.json:
	$(MAKE) evaluate-wsgi

verify-wsgi: reports/wsgi-delivery-v1/report.json
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_wsgi --verify --reverse
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.wsgi_campaign verify --reverse

benchmark-wsgi: reports/wsgi-delivery-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_wsgi

.PHONY: test-request-service evaluate-request-service verify-request-service benchmark-request-service
test-request-service:
	@.venv/bin/python -m pytest --no-cov tests/test_request_service.py
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.request_service_campaign development

evaluate-request-service: reports/wsgi-delivery-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_request_service

reports/request-service-v1/report.json:
	$(MAKE) evaluate-request-service

verify-request-service: reports/request-service-v1/report.json
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_request_service --verify --reverse
	@PYTHONHASHSEED=73 .venv/bin/python -m scripts.request_service_campaign verify --reverse

benchmark-request-service: reports/request-service-v1/report.json
	@PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_request_service

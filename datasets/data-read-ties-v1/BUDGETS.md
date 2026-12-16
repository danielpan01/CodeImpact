# Picks, missed drafts and evidence by cutoff

[Source audit and denominators](README.md) · [Exact lists by budget](first-result.json)

Read each budget column from the top. Each **P** is a pick in rank order.
For an affected draft outside the budget, **H** means higher scores alone
fill the budget, **I** means verified incidental imports cost it a slot,
**E** means other equal-score competition still keeps it out, and **M**
means there is no recommendation. A dot marks another draft outside
the budget. Each table includes the first ten picks and every affected
miss. The export tables also show the tied imports and named controls.

The last column gives the first edge kind and its test line range in
base → head order. A single range applies on both sides. **Read** is a
source-verified module edge. **Fallback** is the retained conservative
path without a specific read witness. **Edit** is the definition itself.
An absent site is shown as ∅. The [offline replay](README.md#replay)
supplies all further hops, exact edge IDs, source and target locations
and witness text. The ULID views reuse one change.

## Trendspyg controlled change

| Rank | Test ID | Draft | Score | 1 | 3 | 5 | 10 | Evidence |
| ---: | --- | --- | ---: | :-: | :-: | :-: | :-: | --- |
| 1 | `tests/test_async_mocked.py::TestAsyncImportError.test_async_function_exists` | unaffected | 50 | P | P | P | P | Import 18 |
| 2 | `tests/test_async_mocked.py::TestAsyncImportError.test_batch_async_function_exists` | unaffected | 50 | · | P | P | P | Import 24 |
| 3 | `tests/test_async_mocked.py::TestAsyncValidation.test_async_invalid_geo_raises_error` | unaffected | 50 | · | P | P | P | Import 35 |
| 4 | `tests/test_async_mocked.py::TestAsyncValidation.test_async_invalid_output_format_raises_error` | unaffected | 50 | · | · | P | P | Import 44 |
| 5 | `tests/test_async_mocked.py::TestBatchValidation.test_batch_async_function_signature` | unaffected | 50 | · | · | P | P | Import 79 |
| 6 | `tests/test_async_mocked.py::TestBatchValidation.test_batch_function_signature` | unaffected | 50 | · | · | · | P | Import 67 |
| 7 | `tests/test_explore.py::TestExploreApi.test_function_exported` | unaffected | 50 | · | · | · | P | Import 315 |
| 8 | `tests/test_explore.py::TestInterestOverTimeApi.test_function_exported` | unaffected | 50 | · | · | · | P | Import 281 |
| 9 | `tests/test_monitor.py::TestExports.test_package_level_exports` | affected | 50 | I | I | I | P | Read 226 |
| 10 | `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_cache_bypass` | unaffected | 50 | · | · | · | P | Import 727 |
| 11 | `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_rss_caching` | unaffected | 50 | · | · | · | · | Import 689 |
| 12 | `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_sync_async_cache_sharing` | unaffected | 50 | · | · | · | · | Import 706–711 |
| 13 | `tests/test_rss_downloader.py::TestRSSCacheFunctionality.test_rss_cache_bypass` | unaffected | 50 | · | · | · | · | Import 638 |
| 14 | `tests/test_rss_downloader.py::TestRSSCacheFunctionality.test_rss_cache_different_params` | unaffected | 50 | · | · | · | · | Import 650 |
| 15 | `tests/test_rss_downloader.py::TestRSSCacheFunctionality.test_rss_cache_output_format_reuse` | unaffected | 50 | · | · | · | · | Import 664 |
| 16 | `tests/test_rss_downloader.py::TestRSSCacheFunctionality.test_rss_caching_enabled_by_default` | unaffected | 50 | · | · | · | · | Import 619 |
| 17 | `tests/test_rss_downloader.py::TestRSSCacheIntegration.test_global_cache_functions` | unaffected | 50 | · | · | · | · | Import 593 |

## Multidict full and production-only

| Rank | Test ID | Draft | Score | 1 | 3 | 5 | 10 | Evidence |
| ---: | --- | --- | ---: | :-: | :-: | :-: | :-: | --- |
| 1 | `tests/test_multidict.py::test_exposed_names` | affected | 50 | P | P | P | P | Read 70 |
| 2 | `tests/test_abc.py::test_abc_inheritance` | unaffected | 40 | · | P | P | P | Fallback (module) 11–15 |
| 3 | `tests/test_abc.py::test_generic_type_in_runtime` | unaffected | 40 | · | P | P | P | Fallback (module) 30–32 |
| 4 | `tests/test_abc.py::test_multidict_inheritance` | unaffected | 40 | · | · | P | P | Fallback (module) 18–20 |
| 5 | `tests/test_abc.py::test_proxy_inheritance` | unaffected | 40 | · | · | P | P | Fallback (module) 23–27 |
| 6 | `tests/test_circular_imports.py::test_c_extension_preferred_by_default` | uncertain | 40 | · | · | · | P | Fallback (module) 95–113 |
| 7 | `tests/test_circular_imports.py::test_no_warnings` | uncertain | 40 | · | · | · | P | Fallback (module) 75–92 |
| 8 | `tests/test_copy.py::test_ci_multidict_clone` | unaffected | 40 | · | · | · | P | Fallback (module) 41–46 |
| 9 | `tests/test_copy.py::test_copy` | unaffected | 40 | · | · | · | P | Fallback (module) 10–16 |
| 10 | `tests/test_copy.py::test_copy_proxy` | unaffected | 40 | · | · | · | P | Fallback (module) 19–29 |

## ULID unchanged tests on both projections

| Rank | Test ID | Draft | Score | 1 | 3 | 5 | 10 | Evidence |
| ---: | --- | --- | ---: | :-: | :-: | :-: | :-: | --- |
| 1 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 84 | P | P | P | P | Call 131 |
| 2 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 84 | E | P | P | P | Call 139 |
| 3 | `tests/test_bugs.py::test_github_issue_452` | affected | 84 | E | P | P | P | Call 49 |
| 4 | `tests/test_bugs.py::test_github_issue_463` | affected | 84 | E | E | P | P | Call 60 |
| 5 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 50 | H | H | P | P | Read 16 |
| 6 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | · | · | · | P | Fallback (module) 12–16 |
| 7 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | · | · | · | P | Fallback (module) 19–23 |
| 8 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | · | · | · | P | Fallback (module) 26–30 |
| 9 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | · | · | · | P | Fallback (module) 32–55 → 33–56 (full), Fallback (module) 32–55 (production) |
| 10 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | · | · | · | P | Fallback (module) 86–93 → 79–86 (full), Fallback (module) 86–93 (production) |
| 59 | `tests/test_api_package.py::test_package_has_dunder_all` | unaffected | 40 | · | · | · | · | Fallback (module) 64–69 |
| 151 | `tests/test_providers_package.py::test_package_has_default_provider` | unaffected | 40 | · | · | · | · | Fallback (module) 26–30 |
| 152 | `tests/test_providers_package.py::test_package_has_monotonic_provider` | unaffected | 40 | · | · | · | · | Fallback (module) 33–37 |

## sqlparse isolated lexer rule

| Rank | Test ID | Draft | Score | 1 | 3 | 5 | 10 | Evidence |
| ---: | --- | --- | ---: | :-: | :-: | :-: | :-: | --- |
| 1 | `tests/test_parse.py::test_parse_tokenize` | affected | 50 | P | P | P | P | Read ∅ → 13 |
| 2 | `tests/test_regressions.py::test_issue13` | affected | 50 | E | P | P | P | Read ∅ → 22–24 |
| 3 | `tests/test_split.py::test_split_backslash` | affected | 50 | E | P | P | P | Read ∅ → 21 |
| 4 | `tests/test_split.py::test_split_casewhen` | affected | 50 | E | E | P | P | Read ∅ → 96 |
| 5 | `tests/test_split.py::test_split_comment_end_of_line` | affected | 50 | E | E | P | P | Read ∅ → 86 |
| 6 | `tests/test_split.py::test_split_comment_with_umlaut` | affected | 50 | E | E | E | P | Read ∅ → 78 |
| 7 | `tests/test_split.py::test_split_encoding_parsestream` | affected | 50 | E | E | E | P | Read ∅ → 131 |
| 8 | `tests/test_split.py::test_split_ignores_empty_newlines` | affected | 50 | E | E | E | P | Read ∅ → 149 |
| 9 | `tests/test_split.py::test_split_quotes_with_new_line` | affected | 50 | E | E | E | P | Read ∅ → 156 |
| 10 | `tests/test_split.py::test_split_semicolon` | affected | 50 | E | E | E | P | Read ∅ → 14 |
| 11 | `tests/test_split.py::test_split_simple` | affected | 50 | E | E | E | E | Read ∅ → 142 |
| 12 | `tests/test_split.py::test_split_stream` | affected | 50 | E | E | E | E | Read ∅ → 126 |
| 13 | `tests/test_split.py::test_split_unicode_parsestream` | affected | 50 | E | E | E | E | Read ∅ → 137 |
| 14 | `tests/test_tokenize.py::test_tokenize_simple` | affected | 50 | E | E | E | E | Read ∅ → 15 |
| 78 | `tests/test_tokenize.py::test_token_flatten` | unaffected | 22 | · | · | · | · | Fallback (module) 82–87 |
| 264 | `tests/test_split.py::test_split_cursor_declare` | affected | 1 | H | H | H | H | Fallback (call) 109 |
| 266 | `tests/test_split.py::test_split_dashcomments_eol` | affected | 1 | H | H | H | H | Fallback (call) 49 |
| 267 | `tests/test_split.py::test_split_dropif` | affected | 1 | H | H | H | H | Fallback (call) 69 |
| 268 | `tests/test_split.py::test_split_if_function` | affected | 1 | H | H | H | H | Fallback (call) 118 |
| 270 | `tests/test_split.py::test_split_strip_semicolon` | affected | 1 | H | H | H | H | Fallback (call) 185 |

## pyproject-hooks unchanged tests

| Rank | Test ID | Draft | Score | 1 | 3 | 5 | 10 | Evidence |
| ---: | --- | --- | ---: | :-: | :-: | :-: | :-: | --- |
| 1 | `tests/test_call_hooks.py::test__supported_features` | affected | 50 | P | P | P | P | Fallback (module) 218–230 → 216–228 |
| 2 | `tests/test_call_hooks.py::test_build_editable` | affected | 50 | E | P | P | P | Fallback (module) 96–107 → 97–108 |
| 3 | `tests/test_call_hooks.py::test_build_sdist` | affected | 50 | E | P | P | P | Fallback (module) 124–139 → 125–140 |
| 4 | `tests/test_call_hooks.py::test_build_sdist_unsupported` | affected | 50 | E | E | P | P | Fallback (module) 142–147 → 143–148 |
| 5 | `tests/test_call_hooks.py::test_build_wheel` | affected | 50 | E | E | P | P | Fallback (module) 82–93 → 83–94 |
| 6 | `tests/test_call_hooks.py::test_build_wheel_relpath` | affected | 50 | E | E | E | P | Fallback (module) 110–121 → 111–122 |
| 7 | `tests/test_call_hooks.py::test_custom_python_executable` | unaffected | 50 | · | · | · | P | Fallback (module) 174–185 → 175–186 |
| 8 | `tests/test_call_hooks.py::test_get_requires_for_build_editable` | affected | 50 | E | E | E | P | Fallback (module) 50–54 → 51–55 |
| 9 | `tests/test_call_hooks.py::test_get_requires_for_build_sdist` | affected | 50 | E | E | E | P | Fallback (module) 57–61 → 58–62 |
| 10 | `tests/test_call_hooks.py::test_get_requires_for_build_wheel` | affected | 50 | E | E | E | P | Fallback (module) 43–47 → 44–48 |
| 11 | `tests/test_call_hooks.py::test_missing_backend_gives_exception` | affected | 50 | E | E | E | E | Fallback (module) 34–40 → 35–41 |
| 12 | `tests/test_call_hooks.py::test_prepare_metadata_for_build_editable` | affected | 50 | E | E | E | E | Fallback (module) 73–79 → 74–80 |
| 13 | `tests/test_call_hooks.py::test_prepare_metadata_for_build_wheel` | affected | 50 | E | E | E | E | Fallback (module) 64–70 → 65–71 |
| 14 | `tests/test_call_hooks.py::test_runner_replaced_on_exception` | affected | 50 | E | E | E | E | Fallback (module) 150–171 → 151–172 |
| 15 | `tests/test_call_hooks.py::test_setup_py` | uncertain | 50 | · | · | · | · | Fallback (module) 209–215 → 207–213 |
| — | `tests/test_hook_fallbacks.py::test_get_requires_for_build_editable` | affected | — | M | M | M | M | No witness |
| — | `tests/test_hook_fallbacks.py::test_get_requires_for_build_sdist` | affected | — | M | M | M | M | No witness |
| — | `tests/test_hook_fallbacks.py::test_get_requires_for_build_wheel` | affected | — | M | M | M | M | No witness |
| — | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_editable` | affected | — | M | M | M | M | No witness |
| — | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_editable_missing_build_editable` | affected | — | M | M | M | M | No witness |
| — | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_editable_no_fallback` | affected | — | M | M | M | M | No witness |
| — | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_wheel` | affected | — | M | M | M | M | No witness |
| — | `tests/test_hook_fallbacks.py::test_prepare_metadata_for_build_wheel_no_fallback` | affected | — | M | M | M | M | No witness |

## ULID full change, complete head

| Rank | Test ID | Draft | Score | 1 | 3 | 5 | 10 | Evidence |
| ---: | --- | --- | ---: | :-: | :-: | :-: | :-: | --- |
| 1 | `tests/test_api_api.py::test_api_new_calls_provider_new` | affected | 90 | P | P | P | P | Edit ∅ → 59–66 |
| 2 | `tests/test_api_default.py::test_module_api_uses_correct_provider` | unaffected | 90 | · | P | P | P | Edit ∅ → 26–30 |
| 3 | `tests/test_api_microsecond.py::test_module_api_uses_correct_provider` | affected | 90 | E | P | P | P | Edit ∅ → 26–30 |
| 4 | `tests/test_api_microsecond.py::test_module_exposes_expected_interface` | affected | 90 | E | E | P | P | Edit ∅ → 19–23 |
| 5 | `tests/test_api_microsecond.py::test_module_has_dunder_all` | affected | 90 | E | E | P | P | Edit ∅ → 11–16 |
| 6 | `tests/test_api_monotonic.py::test_module_api_uses_correct_provider` | unaffected | 90 | · | · | · | P | Edit ∅ → 26–30 |
| 7 | `tests/test_providers_default.py::test_provider_new_returns_bytes_pair` | affected | 90 | E | E | E | P | Edit ∅ → 29–38 |
| 8 | `tests/test_providers_microsecond.py::test_provider_derives_from_base` | affected | 90 | E | E | E | P | Edit ∅ → 57–61 |
| 9 | `tests/test_providers_microsecond.py::test_provider_new_returns_bytes_pair` | affected | 90 | E | E | E | P | Edit ∅ → 64–73 |
| 10 | `tests/test_providers_microsecond.py::test_provider_new_returns_randomness_with_microseconds` | affected | 90 | E | E | E | P | Edit ∅ → 76–91 |
| 11 | `tests/test_providers_microsecond.py::test_provider_randomness_returns_bytes` | affected | 90 | E | E | E | E | Edit ∅ → 113–119 |
| 12 | `tests/test_providers_microsecond.py::test_provider_timestamp_returns_bytes` | affected | 90 | E | E | E | E | Edit ∅ → 94–100 |
| 13 | `tests/test_providers_microsecond.py::test_provider_timestamp_uses_time_epoch` | affected | 90 | E | E | E | E | Edit ∅ → 103–110 |
| 14 | `tests/test_providers_monotonic.py::test_provider_new_returns_bytes_pair` | affected | 90 | E | E | E | E | Edit ∅ → 31–40 |
| 15 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | 90 | E | E | E | E | Edit 19–23 |
| 20 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 84 | H | H | H | H | Call 131 |
| 21 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 84 | H | H | H | H | Call 139 |
| 22 | `tests/test_bugs.py::test_github_issue_452` | affected | 84 | H | H | H | H | Call 49 |
| 23 | `tests/test_bugs.py::test_github_issue_463` | affected | 84 | H | H | H | H | Call 60 |
| 24 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 50 | H | H | H | H | Read 16 |

## ULID production-only, complete head

| Rank | Test ID | Draft | Score | 1 | 3 | 5 | 10 | Evidence |
| ---: | --- | --- | ---: | :-: | :-: | :-: | :-: | --- |
| 1 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 84 | P | P | P | P | Call 131 |
| 2 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 84 | E | P | P | P | Call 139 |
| 3 | `tests/test_bugs.py::test_github_issue_452` | affected | 84 | E | P | P | P | Call 49 |
| 4 | `tests/test_bugs.py::test_github_issue_463` | affected | 84 | E | E | P | P | Call 60 |
| 5 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 50 | H | H | P | P | Read 16 |
| 6 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | · | · | · | P | Fallback (module) 12–16 |
| 7 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | · | · | · | P | Fallback (module) 19–23 |
| 8 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | · | · | · | P | Fallback (module) 26–30 |
| 9 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | · | · | · | P | Fallback (module) 32–55 |
| 10 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | · | · | · | P | Fallback (module) 86–93 |
| 12 | `tests/test_api_api.py::test_api_new_calls_provider_randomness` | affected | 40 | H | H | H | E | Fallback (module) 67–73 |
| 13 | `tests/test_api_api.py::test_api_new_calls_provider_timestamp` | affected | 40 | H | H | H | E | Fallback (module) 58–64 |
| 153 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | 40 | H | H | H | E | Fallback (module) 19–23 |

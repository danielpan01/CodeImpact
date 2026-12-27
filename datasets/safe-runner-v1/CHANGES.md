# Exact changes and missed definitions

All counts below use unchanged head, uncapped, against lifecycle v1. Judgments are drafts. No unchanged pick moved, left the list or lost a supported witness. For all cutoffs and references inspect [the offline outputs](README.md#reproduce).

## Changed development witnesses

The three additions enter at 5, 6 and 7. They do not displace another test. Existing precise paths outside this table are unchanged. Merchant evidence now ends at a specific expression. Its predecessors already reached the correct statement.

The four upgrades at ranks 1–4 previously followed the test through
`tests/test_collectors.py::<module>` to `elasticmetrics/http.py::<module>`
in both revisions. The score was 40. All seven current collector paths
end directly at `tests/test_collectors.py::TestElasticSearchCollector.setUp`
with score 87. The supported operation is the argument evaluated on line
10, before the call returns. No inference about the production parser is
required. Scores describe the graph evidence and do not estimate failure
probability. No other retained graph witness or score changed.

Across 454 development cases the successor preserves all 1,677 protected
whole-head picks and all 1,487 protected unchanged picks from lifecycle v1.
These are counts of case and definition pairs. At budget five in either
pool, only rank five enters. At ten and uncapped, all three enter.
At one and three, only the evidence changes. The [audit](README.md#reproduce)
lists each protected ID and the matrix shows its selection at each cutoff.

| Case | Stable test ID | Rank | Result | Base → head expression sites |
| --- | --- | ---: | --- | --- |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_cluster_health_queries_api_and_returns_parsed_json` | 1 | Strengthened | 10:69–10:85 → 10:69–10:86 |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_cluster_pending_tasks_queries_api_and_returns_parsed_json` | 2 | Strengthened | 10:69–10:85 → 10:69–10:86 |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_cluster_stats_queries_api_and_returns_parsed_json` | 3 | Strengthened | 10:69–10:85 → 10:69–10:86 |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_node_stats_queries_api_and_returns_parsed_json` | 4 | Strengthened | 10:69–10:85 → 10:69–10:86 |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasitcsearch_collector_is_an_http_client_instance` | 5 | Recovered | 10:69–10:85 → 10:69–10:86 |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_init_uses_es_port_by_default` | 6 | Recovered | 10:69–10:85 → 10:69–10:86 |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_init_uses_es_port_by_default_for_https` | 7 | Recovered | 10:69–10:85 → 10:69–10:86 |
| sem_merchant | `tests/test_merchant.py::test_get_state_success` | 1 | Revalidated | 18:26–18:73 → 18:26–18:71 |
| sem_merchant | `tests/test_merchant.py::test_handle_result_error` | 2 | Revalidated | 18:26–18:73 → 18:26–18:71 |
| sem_merchant | `tests/test_merchant.py::test_parse_xml_fail` | 3 | Revalidated | 18:26–18:73 → 18:26–18:71 |
| sem_merchant | `tests/test_robokassa.py::test_generate_open_payment_link` | 4 | Revalidated | 18:26–18:73 → 18:26–18:71 |
| sem_merchant | `tests/test_robokassa.py::test_generate_subscription_link` | 5 | Revalidated | 18:26–18:73 → 18:26–18:71 |
| sem_merchant | `tests/test_robokassa.py::test_is_redirect_valid` | 6 | Revalidated | 18:26–18:73 → 18:26–18:71 |
| sem_merchant | `tests/test_robokassa.py::test_is_result_notification_valid` | 7 | Revalidated | 18:26–18:73 → 18:26–18:71 |

Lines start at one. Byte offsets start at zero and end just after the expression. The merchant target is `robokassa/merchant.py` and the collector target is `tests/test_collectors.py`.

## Remaining development misses

| Case | Stable test ID | Missing proof |
| --- | --- | --- |
| life_feed | `tests/test_download.py::TestDownload.test_download_from_query` | Edited request argument. Session creation and generator advancement remain unverified. |
| life_feed | `tests/test_download.py::TestDownload.test_download_tarfile_from_query` | Edited request argument. Session creation and generator advancement remain unverified. |
| life_feed | `tests/test_download.py::TestDownload.test_download_with_custom_slugify_from_query` | Edited request argument. Session creation and generator advancement remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_create_source_not_in_validated_data` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_declared_field` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_exclude` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_happy_path` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_create` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer_disable_nested_update` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_field_serializer` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_update` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_with_create` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_list` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_list_disable_nested_update` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_list_no_data` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_none` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_none_allow_create_false` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields_bad` | Comprehension to list call. Django setup and DRF field construction remain unverified. |
| life_registry | `tests/test_ast.py::test_smoke` | Target cap and unsupported reading of source as input. |
| life_tokens | `tests/test_predictor.py::TestSmoothedNgramPredictor.test_predict` | Need a sufficient pinned input sequence for the tokenizer iteration. |
| life_workers | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned` | Two lambda-supplied counts require division and a structural edit proof. |
| life_workers | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive` | Two lambda-supplied counts require division and a structural edit proof. |
| sem_expand | `tests/test_example_expand.py::test_with_expand` | Interactive fixture needs terminal event delivery. |
| sem_parser | `tests/test_join_filter.py::test_fail_relation_filter` | Async autouse fixture needs external setup before relationship lookup. |
| sem_parser | `tests/test_join_filter.py::test_pass_custom_select_into_init` | Async autouse fixture needs external setup before relationship lookup. |
| sem_parser | `tests/test_join_filter.py::test_relation_search` | Async autouse fixture needs external setup before relationship lookup. |
| sem_parser | `tests/test_join_filter.py::test_reverse_relation` | Async autouse fixture needs external setup before relationship lookup. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_html` | File-backed setup is unproved before the generator constructor. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_json` | File-backed setup is unproved before the generator constructor. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_python` | File-backed setup is unproved before the generator constructor. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_yaml` | File-backed setup is unproved before the generator constructor. |

## Remaining prospective misses

| Case | Stable test ID | Missing proof |
| --- | --- | --- |
| safe_color | `tests/test_diff.py::test_diff_rgba` | Plugin fixture delivery and RGBA conversion. |
| safe_encode | `tests/test_automock.py::test_bad_attribute` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_broken_memory` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_debug` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_exception` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_function_mock` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_lock` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_missed_key` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_multiple_instance` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_out_of_sequence` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_automock.py::test_simple` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_plugin.py::test_automock_sync` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_plugin.py::test_defaults` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_plugin.py::test_remove` | Plugin activation and proxy construction before rejection. |
| safe_encode | `tests/test_plugin.py::test_target_variants` | Plugin activation and proxy construction before rejection. |
| safe_register | `tests/test_examples.py::test_bottle` | Application construction and template registration on import. |
| safe_register | `tests/test_examples.py::test_django` | Application construction and template registration on import. |
| safe_register | `tests/test_examples.py::test_falcon` | Application construction and template registration on import. |
| safe_register | `tests/test_examples.py::test_flask` | Application construction and template registration on import. |
| safe_register | `tests/test_examples.py::test_starltte` | Application construction and template registration on import. |
| safe_register | `tests/test_examples.py::test_tornado` | Application construction and template registration on import. |

## First prospective selections

Identical for all 16 arms. All 65 tests are unchanged. `safe_wait` retains one uncertain judgment outside the selections, `tests/test_aioevents.py::TestWorker.test_should_stop_on_signal`.

| Case | Rank | Stable ID | Draft judgment |
| --- | ---: | --- | --- |
| safe_urls | 1 | `test/test_parser.py::test_parse` | affected |
| safe_urls | 2 | `test/test_parser.py::test_parse_raises_on_invalid_url` | affected |
| safe_user | 1 | `tests/test_authentication.py::test_authenticate_raises_exception` | unaffected |
| safe_user | 2 | `tests/test_authentication.py::test_authenticate_with_anonymous_method` | unaffected |
| safe_user | 3 | `tests/test_authentication.py::test_authenticate_with_email_verification_disabled` | unaffected |
| safe_user | 4 | `tests/test_authentication.py::test_authenticate_with_email_verification_enabled` | unaffected |
| safe_user | 5 | `tests/test_authentication.py::test_authenticate_with_invalid_token` | unaffected |
| safe_user | 6 | `tests/test_authentication.py::test_create_new_user_with_firebase_payload` | affected |
| safe_user | 7 | `tests/test_authentication.py::test_valid_authentication` | unaffected |
| safe_wait | 1 | `tests/test_aioevents.py::TestWorker.test_should_call_handler_with_consumed_event_in_another_loop` | affected |

The whole-head pool additionally misses the directly edited
`life_tokens` definition `tests/test_tokenizer.py::TestForwardTokenizer.test_count_characters`.
The [paired source](../lifecycle-flow-v1/screen/life_tokens.json) removes
a comment about Windows on base line 22. The assertion is identical.
Its source judgment counts a text edit. The inherited executable-change
projection does not select it. This discrepancy predates this study.

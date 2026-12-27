# Refused proof attempts

[Decision by test](CHANGES.md) · [Starting inventory](INVENTORY.md) ·
[Source review](DIAGNOSTIC.md)

A proof refusal leaves the previous selection or omission in place.
An absent original witness here does not mean the definition was safe.
The original witnesses for selections are in `reports/atlas-audit-v1.json`.
The full parent orders, per-revision graph records and new proof steps
are in `reports/atlas-v1.json`. Use `make explain-atlas` with the
case and exact ID for a single row.

The isolation slice attempted 109 withdrawals. It withdrew nine draft
false positives and retained 100 controls, including 12 affected, 14
uncertain and 74 unaffected. Of the 100 refusals, 85 had an independent
source change. External test dependencies blocked seven, competing
providers or edited namespaces blocked six, and two lacked a supported
enclosing definition. These counts describe proof attempts within a
bounded subset of candidates. Most of the 627 development false positives
did not qualify for a closed-provider investigation.

No Atlas arm emitted any decision on the fresh panel. See the retrospective
[transfer analysis](TRANSFER.md) for explanations inferred separately
from source. A refusal in a conditional arm does not affect the primary.

| Case | Definition | Draft | Proof family | First recorded reason | Parent |
| --- | --- | --- | --- | --- | --- |
| `batch_factory` | `valideer/tests/test_validators.py::OptionalPropertiesTestValidator.test_required_properties_global` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_accepts` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_by` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_missing_property` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_ordered_dict_mapping` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_ordered_dict_object` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapt_to` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapts` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapts_kwargs` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapts_varargs` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_adapts_varargs_kwargs` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_additional_properties_parse_parameter` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_additional_properties_schema` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_allof` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_anyof` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_boolean` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_chainof` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_complex_adaptation` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_complex_validation` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_condition` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_enum` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_enum_class` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_error_message` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_error_message_custom_repr_value` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_error_message_json_type_names` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_error_properties` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_float` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_fraction` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_heterogeneous_sequence` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_homogeneous_sequence` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_humanized_names` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_ignore_optional_property_errors_parse_parameter` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_int` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_integer` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_mapping` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_nested_parsing` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_no_additional_properties` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_none` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_nonnullable` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_not_implemented_validation` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_nullable` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_nullable_with_default` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_nullable_with_default_object_property` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_number` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_object` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_parsing_additional_properties` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_parsing_ignore_optional_property_errors` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_parsing_required_properties` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_pattern` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_range` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_register` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_reject_types` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_remove_additional_properties` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_required_properties_global` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_required_properties_parse_parameter` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_returns` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_schema_errors` | affected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_sequence_max_length` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_sequence_min_length` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_string` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_string_max_length` | unaffected | isolation | Independent source change | conservative |
| `batch_factory` | `valideer/tests/test_validators.py::TestValidator.test_string_min_length` | unaffected | isolation | Independent source change | conservative |
| `dispatch-alias` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-conditional` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-constructor` | `tests/test_client.py::test_use` | unaffected | isolation | Independent source change | conservative |
| `dispatch-created` | `tests/test_client.py::test_use` | unaffected | isolation | Independent source change | conservative |
| `dispatch-driver` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-flag` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-import` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-missing_0` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-missing_1` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-opaque` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-ordinary` | `tests/test_client.py::test_use` | unaffected | isolation | Independent source change | conservative |
| `dispatch-partial` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-receiver` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-timeout` | `tests/test_client.py::test_use` | uncertain | isolation | Independent source change | conservative |
| `dispatch-undriven` | `tests/test_client.py::test_use` | unaffected | isolation | Independent source change | conservative |
| `life_feed` | `tests/test_api_bugs.py::TestAPIBugs.test_missing_title` | affected | generator | Missing or competing binding | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_invalid_format_id` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_invalid_id` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_max_results` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_no_duplicates` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_nonexistent_id_in_list` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_offset` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_query_page_count` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_retry` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_search_results_offset` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_sleep_between_errors` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_sleep_elapsed` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_sleep_multiple_requests` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_sleep_standard` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_client.py::TestClient.test_sleep_zero_delay` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_package.py::TestPackage.test_deprecated_import_pattern` | unaffected | generator | Unavailable import or shadowed identity | absent |
| `life_feed` | `tests/test_result.py::TestResult.test_from_feed_entry` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_result.py::TestResult.test_get_short_id` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_result.py::TestResult.test_legacy_ids` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_result.py::TestResult.test_result_shape` | affected | generator | Unavailable import or shadowed identity | conservative |
| `life_feed` | `tests/test_result.py::TestResult.test_to_datetime` | unaffected | generator | Unavailable import or shadowed identity | absent |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_bad_exclude` | unaffected | framework | Explicit field selection or rejection before defaults | absent |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_bad_fields` | unaffected | framework | Explicit field selection or rejection before defaults | absent |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_create_star_source` | unaffected | framework | Explicit field selection or rejection before defaults | absent |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_custom_setter` | unaffected | framework | Expected a single assignment | absent |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_validation_error_on_save` | unaffected | framework | Expected a single assignment | absent |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_with_fields` | unaffected | framework | Explicit field selection or rejection before defaults | absent |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_with_missing_declared_field` | unaffected | framework | Explicit field selection or rejection before defaults | absent |
| `life_fields` | `tests/test_utils.py::TestUtils.test_django_to_drf` | unaffected | framework | Unavailable import or shadowed identity | absent |
| `life_hashing` | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_dicts` | unaffected | isolation | Competing provider or edited namespace | conservative |
| `life_hashing` | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_lists` | unaffected | isolation | Competing provider or edited namespace | conservative |
| `life_hashing` | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_mixed_types` | unaffected | isolation | Competing provider or edited namespace | conservative |
| `life_hashing` | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_objects` | unaffected | isolation | Competing provider or edited namespace | conservative |
| `life_hashing` | `tests/test_benchmark.py::BenchmarkTestCases.test_timeit` | unaffected | isolation | Competing provider or edited namespace | conservative |
| `life_hashing` | `tests/test_benchmark.py::BenchmarkTestCases.test_timeit.test_handler` | unaffected | isolation | Competing provider or edited namespace | conservative |
| `life_hashing` | `tests/test_oo.py::OOTestCases.test_eq` | unaffected | isolation | External test dependency | conservative |
| `life_hashing` | `tests/test_oo.py::OOTestCases.test_hash` | affected | isolation | External test dependency | conservative |
| `life_hashing` | `tests/test_oo.py::OOTestCases.test_nonnull` | unaffected | isolation | External test dependency | conservative |
| `life_hashing` | `tests/test_oo.py::OOTestCases.test_pickled` | unaffected | isolation | External test dependency | conservative |
| `life_hashing` | `tests/test_oo.py::OOTestCases.test_pickled_protocol_4` | unaffected | isolation | External test dependency | conservative |
| `life_hashing` | `tests/test_oo.py::OOTestCases.test_singleton` | unaffected | isolation | External test dependency | conservative |
| `life_hashing` | `tests/test_oo.py::OOTestCases.test_to_string` | unaffected | isolation | External test dependency | conservative |
| `recv_document` | `tests/test_ass.py::TestDocument.test_dump_encoding` | affected | isolation | Independent source change | conservative |
| `riprova_timeout` | `tests/async_retrier_test.py::test_async_retrier_assestion_error` | unaffected | isolation | Independent source change | conservative |
| `riprova_timeout` | `tests/async_retrier_test.py::test_async_retrier_custom` | unaffected | isolation | Independent source change | conservative |
| `riprova_timeout` | `tests/async_retrier_test.py::test_async_retrier_defaults` | unaffected | isolation | Independent source change | conservative |
| `riprova_timeout` | `tests/async_retrier_test.py::test_async_retrier_istimeout` | unaffected | isolation | Independent source change | conservative |
| `riprova_timeout` | `tests/retry_test.py::test_retry` | unaffected | isolation | Independent source change | conservative |
| `riprova_timeout` | `tests/retry_test.py::test_retry_decorator` | unaffected | isolation | Independent source change | conservative |
| `safe_encode` | `tests/test_plugin.py::test_names_collision` | unaffected | plugin | Duplicate class path stops before yield. No invocation established. | absent |
| `safe_register` | `examples/_django/fish/test.py::MyTestCase.test_api` | unaffected | registration | Missing or competing binding | absent |
| `safe_register` | `examples/_django/fish/test.py::MyTestCase.test_validate` | unaffected | registration | Missing or competing binding | absent |
| `transfer-setup-hidden` | `tests/test_settings.py::test_policy` | uncertain | isolation | Unverified enclosure | conservative |
| `transfer-setup-mixed` | `tests/test_settings.py::test_policy` | uncertain | isolation | Unverified enclosure | conservative |
| `transfer-setup-overwrite` | `tests/test_settings.py::test_policy` | uncertain | isolation | Independent source change | conservative |

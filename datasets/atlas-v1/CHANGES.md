# Exact changes and remaining misses

Each location gives one-based line and zero-based UTF-8 byte bounds, end exclusive. For the original evidence or the earliest recorded obstacle, use `make explain-atlas CASE=... TEST='...'` with CANDIDATE set to combined, conditional or ranking.

## Withheld · development

| Case | Test | Draft | Policy | Target | Base | Head |
| --- | --- | --- | --- | --- | --- | --- |
| `life_hashing` | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_catches` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_catches_multiple` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_doesnt_catch_unspecified` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_uses_handler` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_error_handling.py::ErrorHandlingTestCases.test_silent_catch_catches` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_error_handling.py::ErrorHandlingTestCases.test_silent_catch_catches_multiple` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_utility.py::UtilityTestCases.test_repeat` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_utility.py::UtilityTestCases.test_sleep_after` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |
| `life_hashing` | `tests/test_utility.py::UtilityTestCases.test_sleep_before` | unaffected | primary | `paprika/oo.py::equals_and_hashcode.__hash__` | 86:21–86:75 | 86:21–87:70 |

## Withheld · fresh

None.

## Added · development

| Case | Test | Draft | Policy | Target | Base | Head |
| --- | --- | --- | --- | --- | --- | --- |
| `life_feed` | `tests/test_download.py::TestDownload.test_download_from_query` | affected | session-first-v1 | `arxiv/__init__.py::Client.__try_parse_feed` | 692:61–692:77 | 692:61–692:77 |
| `life_feed` | `tests/test_download.py::TestDownload.test_download_tarfile_from_query` | affected | session-first-v1 | `arxiv/__init__.py::Client.__try_parse_feed` | 692:61–692:77 | 692:61–692:77 |
| `life_feed` | `tests/test_download.py::TestDownload.test_download_with_custom_slugify_from_query` | affected | session-first-v1 | `arxiv/__init__.py::Client.__try_parse_feed` | 692:61–692:77 | 692:61–692:77 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_create_source_not_in_validated_data` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_declared_field` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_exclude` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_happy_path` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_create` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer_disable_nested_update` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_field_serializer` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_update` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_with_create` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_list` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_list_disable_nested_update` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_list_no_data` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_none` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_none_allow_create_false` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields_bad` | affected | drf-fields-v1 | `rest_dataclasses/serializers.py::DataclassSerializer.get_default_field_names` | 146:15–146:44 | 146:15–146:37 |
| `safe_encode` | `tests/test_automock.py::test_bad_attribute` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_broken_memory` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_debug` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_exception` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_function_mock` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_lock` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_missed_key` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_multiple_instance` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_out_of_sequence` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_automock.py::test_simple` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_plugin.py::test_automock_sync` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_plugin.py::test_defaults` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_plugin.py::test_remove` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_encode` | `tests/test_plugin.py::test_target_variants` | affected | pytest-explicit-v1 | `pytest_automock/mock.py::default_encode` | 28:11–28:41 | 28:11–28:50 |
| `safe_register` | `tests/test_examples.py::test_bottle` | affected | flask-registration-v1 | `apiman/flask.py::Apiman.init_app` | 36:8–36:32 | 36:8–36:26 |
| `safe_register` | `tests/test_examples.py::test_django` | affected | flask-registration-v1 | `apiman/flask.py::Apiman.init_app` | 36:8–36:32 | 36:8–36:26 |
| `safe_register` | `tests/test_examples.py::test_falcon` | affected | flask-registration-v1 | `apiman/flask.py::Apiman.init_app` | 36:8–36:32 | 36:8–36:26 |
| `safe_register` | `tests/test_examples.py::test_flask` | affected | flask-registration-v1 | `apiman/flask.py::Apiman.init_app` | 36:8–36:32 | 36:8–36:26 |
| `safe_register` | `tests/test_examples.py::test_starltte` | affected | flask-registration-v1 | `apiman/flask.py::Apiman.init_app` | 36:8–36:32 | 36:8–36:26 |
| `safe_register` | `tests/test_examples.py::test_tornado` | affected | flask-registration-v1 | `apiman/flask.py::Apiman.init_app` | 36:8–36:32 | 36:8–36:26 |

## Added · fresh

None.

## Strengthened · development

None.

## Strengthened · fresh

None.

## Unchanged misses · development · combined

| Case | Definition | First recorded limitation |
| --- | --- | --- |
| `life_feed` | `tests/test_download.py::TestDownload.test_download_from_query` | Requires session-first-v1 |
| `life_feed` | `tests/test_download.py::TestDownload.test_download_tarfile_from_query` | Requires session-first-v1 |
| `life_feed` | `tests/test_download.py::TestDownload.test_download_with_custom_slugify_from_query` | Requires session-first-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_create_source_not_in_validated_data` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_declared_field` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_exclude` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_happy_path` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_create` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer_disable_nested_update` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_field_serializer` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_update` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_with_create` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_list` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_list_disable_nested_update` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_list_no_data` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_none` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_nested_none_allow_create_false` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields` | Requires drf-fields-v1 |
| `life_fields` | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields_bad` | Requires drf-fields-v1 |
| `life_registry` | `tests/test_ast.py::test_smoke` | Target limit reached. |
| `life_tokens` | `tests/test_predictor.py::TestSmoothedNgramPredictor.test_predict` | Unmatched executable change |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned` | Unmatched executable change |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive` | Unmatched executable change |
| `safe_color` | `tests/test_diff.py::test_diff_rgba` | Unknown driver settings |
| `safe_encode` | `tests/test_automock.py::test_bad_attribute` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_broken_memory` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_debug` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_exception` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_function_mock` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_lock` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_missed_key` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_multiple_instance` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_out_of_sequence` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_automock.py::test_simple` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_plugin.py::test_automock_sync` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_plugin.py::test_defaults` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_plugin.py::test_remove` | Requires pytest-explicit-v1 |
| `safe_encode` | `tests/test_plugin.py::test_target_variants` | Requires pytest-explicit-v1 |
| `safe_register` | `tests/test_examples.py::test_bottle` | Requires flask-registration-v1 |
| `safe_register` | `tests/test_examples.py::test_django` | Requires flask-registration-v1 |
| `safe_register` | `tests/test_examples.py::test_falcon` | Requires flask-registration-v1 |
| `safe_register` | `tests/test_examples.py::test_flask` | Requires flask-registration-v1 |
| `safe_register` | `tests/test_examples.py::test_starltte` | Requires flask-registration-v1 |
| `safe_register` | `tests/test_examples.py::test_tornado` | Requires flask-registration-v1 |
| `sem_expand` | `tests/test_example_expand.py::test_with_expand` | Revision limit. Interactive fixture. Terminal event delivery is unverified. |
| `sem_parser` | `tests/test_join_filter.py::test_fail_relation_filter` | Async autouse fixture needs external setup before delivery. |
| `sem_parser` | `tests/test_join_filter.py::test_pass_custom_select_into_init` | Async autouse fixture needs external setup before delivery. |
| `sem_parser` | `tests/test_join_filter.py::test_relation_search` | Async autouse fixture needs external setup before delivery. |
| `sem_parser` | `tests/test_join_filter.py::test_reverse_relation` | Async autouse fixture needs external setup before delivery. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_html` | Unittest setup has an external file prerequisite before construction. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_json` | Unittest setup has an external file prerequisite before construction. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_python` | Unittest setup has an external file prerequisite before construction. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_yaml` | Unittest setup has an external file prerequisite before construction. |

## Unchanged misses · development · conditional

| Case | Definition | First recorded limitation |
| --- | --- | --- |
| `life_registry` | `tests/test_ast.py::test_smoke` | Target limit reached. |
| `life_tokens` | `tests/test_predictor.py::TestSmoothedNgramPredictor.test_predict` | Unmatched executable change |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned` | Unmatched executable change |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive` | Unmatched executable change |
| `safe_color` | `tests/test_diff.py::test_diff_rgba` | Unknown driver settings |
| `sem_expand` | `tests/test_example_expand.py::test_with_expand` | Revision limit. Interactive fixture. Terminal event delivery is unverified. |
| `sem_parser` | `tests/test_join_filter.py::test_fail_relation_filter` | Async autouse fixture needs external setup before delivery. |
| `sem_parser` | `tests/test_join_filter.py::test_pass_custom_select_into_init` | Async autouse fixture needs external setup before delivery. |
| `sem_parser` | `tests/test_join_filter.py::test_relation_search` | Async autouse fixture needs external setup before delivery. |
| `sem_parser` | `tests/test_join_filter.py::test_reverse_relation` | Async autouse fixture needs external setup before delivery. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_html` | Unittest setup has an external file prerequisite before construction. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_json` | Unittest setup has an external file prerequisite before construction. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_python` | Unittest setup has an external file prerequisite before construction. |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_yaml` | Unittest setup has an external file prerequisite before construction. |

## Unchanged misses · fresh · combined

| Case | Definition | First recorded limitation |
| --- | --- | --- |
| `atlas_forbidden` | `tests/test_ middleware.py::Error403EmailsMiddleware.test_it_sends_email_to_admins` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_freezer_move_to_method` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_frozen_by_default_with_fixture` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_mark_decorator` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_tick_method` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_context` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_inject_aliases` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_inject_factory` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_inject_value` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_no_provider` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_no_provider_soft` | No supported new route. See source rationale. |
| `atlas_limits` | `test_utils.py::Test.test_is_valid_password` | No supported new route. See source rationale. |
| `atlas_loaders` | `tests/test_testconfig.py::test_tc_file_from_json` | No supported new route. See source rationale. |
| `atlas_loaders` | `tests/test_testconfig.py::test_tc_file_from_python` | No supported new route. See source rationale. |
| `atlas_loaders` | `tests/test_testconfig.py::test_tc_file_from_yaml` | No supported new route. See source rationale. |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_extrapolated_preprocess` | No supported new route. See source rationale. |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_standard_preprocess` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case1` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case2` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case3` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_flow_processor_method_should_work_as_an_annotation_factory_to_add_processors` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_get_processors_should_return_processors` | No supported new route. See source rationale. |
| `atlas_template` | `demo_template/tests/test_custom_template_fixture.py::test_copie_custom_project` | No supported new route. See source rationale. |
| `atlas_template` | `demo_template/tests/test_template.py::test_template` | No supported new route. See source rationale. |
| `atlas_template` | `demo_template/tests/test_template.py::test_template_with_extra_answers` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_copy` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_copy_with_extra` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_fixture_keeps_directories` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_fixture_removes_directories` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_result_context` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_with_template_kwarg` | No supported new route. See source rationale. |

## Unchanged misses · fresh · conditional

| Case | Definition | First recorded limitation |
| --- | --- | --- |
| `atlas_forbidden` | `tests/test_ middleware.py::Error403EmailsMiddleware.test_it_sends_email_to_admins` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_freezer_move_to_method` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_frozen_by_default_with_fixture` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_mark_decorator` | No supported new route. See source rationale. |
| `atlas_freezer` | `tests/test_plugin.py::test_tick_method` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_context` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_inject_aliases` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_inject_factory` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_inject_value` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_no_provider` | No supported new route. See source rationale. |
| `atlas_inject` | `tests/test_injector.py::test_no_provider_soft` | No supported new route. See source rationale. |
| `atlas_limits` | `test_utils.py::Test.test_is_valid_password` | No supported new route. See source rationale. |
| `atlas_loaders` | `tests/test_testconfig.py::test_tc_file_from_json` | No supported new route. See source rationale. |
| `atlas_loaders` | `tests/test_testconfig.py::test_tc_file_from_python` | No supported new route. See source rationale. |
| `atlas_loaders` | `tests/test_testconfig.py::test_tc_file_from_yaml` | No supported new route. See source rationale. |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_extrapolated_preprocess` | No supported new route. See source rationale. |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_standard_preprocess` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case1` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case2` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case3` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_flow_processor_method_should_work_as_an_annotation_factory_to_add_processors` | No supported new route. See source rationale. |
| `atlas_processor` | `tests/test_flow.py::test_get_processors_should_return_processors` | No supported new route. See source rationale. |
| `atlas_template` | `demo_template/tests/test_custom_template_fixture.py::test_copie_custom_project` | No supported new route. See source rationale. |
| `atlas_template` | `demo_template/tests/test_template.py::test_template` | No supported new route. See source rationale. |
| `atlas_template` | `demo_template/tests/test_template.py::test_template_with_extra_answers` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_copy` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_copy_with_extra` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_fixture_keeps_directories` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_fixture_removes_directories` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_result_context` | No supported new route. See source rationale. |
| `atlas_template` | `tests/test_copie.py::test_copie_with_template_kwarg` | No supported new route. See source rationale. |

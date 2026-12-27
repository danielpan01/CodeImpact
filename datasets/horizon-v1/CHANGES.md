# Exact changes to membership and evidence

The decision tables compare unchanged tests at full budget with
conditional Atlas. The Horizon source order omits the 40 earlier
Atlas scenario picks. Companion direct-edit discrepancies are shown
separately. The same stable ID can appear in more than one case.
See [all budget views](BUDGETS.md) and use `make inventory-horizon`
for every retained, changed and unavailable record.

## Development

| Case | Test | Label | Action | Kind | Scenario | Changed definition | Base | Head |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| atlas_freezer | `tests/test_plugin.py::test_freezer_move_to_method` | affected | add | driver | pytest-installed-v1 | `pytest_freezer.py::freezer` | 18:14–18:67 | 15:14–15:52 |
| atlas_freezer | `tests/test_plugin.py::test_frozen_by_default_with_fixture` | affected | add | driver | pytest-installed-v1 | `pytest_freezer.py::freezer` | 18:14–18:67 | 15:14–15:52 |
| atlas_freezer | `tests/test_plugin.py::test_mark_decorator` | affected | add | driver | pytest-installed-v1 | `pytest_freezer.py::freezer` | 18:14–18:67 | 15:14–15:52 |
| atlas_freezer | `tests/test_plugin.py::test_tick_method` | affected | add | driver | pytest-installed-v1 | `pytest_freezer.py::freezer` | 18:14–18:67 | 15:14–15:52 |
| atlas_inject | `tests/test_injector.py::test_context` | affected | add | callable | — | `diana/injector.py::Injector._decorator._dec._inner` | 142:33–142:46 | 142:23–142:47 |
| atlas_inject | `tests/test_injector.py::test_inject_aliases` | affected | add | callable | — | `diana/injector.py::Injector._decorator._dec._inner` | 142:33–142:46 | 142:23–142:47 |
| atlas_inject | `tests/test_injector.py::test_inject_factory` | affected | add | callable | — | `diana/injector.py::Injector._decorator._dec._inner` | 142:33–142:46 | 142:23–142:47 |
| atlas_inject | `tests/test_injector.py::test_inject_value` | affected | add | callable | — | `diana/injector.py::Injector._decorator._dec._inner` | 142:33–142:46 | 142:23–142:47 |
| atlas_inject | `tests/test_injector.py::test_no_provider` | affected | add | callable | — | `diana/injector.py::Injector._decorator._dec._inner` | 142:33–142:46 | 142:23–142:47 |
| atlas_inject | `tests/test_injector.py::test_no_provider_soft` | affected | add | callable | — | `diana/injector.py::Injector._decorator._dec._inner` | 142:33–142:46 | 142:23–142:47 |
| atlas_keys | `tests/test_convert_keys.py::ConvertKeysTest.test_convert_dict_keys_to_camel_case` | unaffected | remove | bypass | — | `animal_case/convert.py::keys_to_camel_case` | 44:11–44:72 | 44:11–44:73 |
| atlas_keys | `tests/test_convert_keys.py::ConvertKeysTest.test_invalid_option_parse_keys` | unaffected | remove | bypass | — | `animal_case/convert.py::keys_to_camel_case` | 44:11–44:72 | 44:11–44:73 |
| atlas_limits | `test_utils.py::Test.test_is_valid_password` | affected | add | lookup | — | `utils.py::is_valid_password` | 152:23–152:46 | 152:23–152:39 |
| atlas_loaders | `tests/test_testconfig.py::test_tc_file_from_json` | affected | add | driver | pytest-installed-v1 | `pytest_testconfig.py::load_json` | 117:9–117:75 | 119:9–119:66 |
| atlas_loaders | `tests/test_testconfig.py::test_tc_file_from_python` | affected | add | driver | pytest-installed-v1 | `pytest_testconfig.py::load_python` | 109:4–109:72 | 110:4–111:22 |
| atlas_loaders | `tests/test_testconfig.py::test_tc_file_from_yaml` | affected | add | driver | pytest-installed-v1 | `pytest_testconfig.py::load_yaml` | 79:20–79:100 | 79:4–81:40 |
| atlas_processor | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case1` | affected | add | callable | pydantic-v2-construction-v1 | `crinkle/flow.py::Flow.processor.decorator` | 52:13–52:17 | 52:13–52:69 |
| atlas_processor | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case2` | affected | add | callable | pydantic-v2-construction-v1 | `crinkle/flow.py::Flow.processor.decorator` | 52:13–52:17 | 52:13–52:69 |
| atlas_processor | `tests/test_flow.py::test_execute_should_execute_all_processors_until_one_return_true_case3` | affected | add | callable | pydantic-v2-construction-v1 | `crinkle/flow.py::Flow.processor.decorator` | 52:13–52:17 | 52:13–52:69 |
| atlas_processor | `tests/test_flow.py::test_flow_processor_method_should_work_as_an_annotation_factory_to_add_processors` | affected | add | callable | pydantic-v2-construction-v1 | `crinkle/flow.py::Flow.processor.decorator` | 52:13–52:17 | 52:13–52:69 |
| atlas_processor | `tests/test_flow.py::test_get_processors_should_return_processors` | affected | add | callable | pydantic-v2-construction-v1 | `crinkle/flow.py::Flow.processor.decorator` | 52:13–52:17 | 52:13–52:69 |
| atlas_template | `demo_template/tests/test_custom_template_fixture.py::test_copie_custom_project` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `demo_template/tests/test_template.py::test_template` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `demo_template/tests/test_template.py::test_template_with_extra_answers` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `tests/test_copie.py::test_copie_copy` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `tests/test_copie.py::test_copie_copy_with_extra` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `tests/test_copie.py::test_copie_fixture_keeps_directories` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `tests/test_copie.py::test_copie_fixture_removes_directories` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `tests/test_copie.py::test_copie_result_context` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| atlas_template | `tests/test_copie.py::test_copie_with_template_kwarg` | affected | add | driver | pytest-installed-v1 | `pytest_copie/plugin.py::Copie.copy` | 83:21–89:13 | 83:21–90:13 |
| tomli_io | `tests/test_write_file.py::test_dump` | unaffected | remove | bypass | — | `src/tomli_w/_writer.py::dump` | 30:33–30:41 | 30:33–30:42 |
| tomli_load | `tests/test_data.py::TestData.test_invalid` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_data.py::TestData.test_valid` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_error.py::TestError.test_invalid_char_quotes` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_error.py::TestError.test_invalid_parse_float` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_error.py::TestError.test_line_and_col` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_error.py::TestError.test_missing_value` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_error.py::TestError.test_module_name` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_misc.py::TestMiscellaneous.test_deepcopy` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_misc.py::TestMiscellaneous.test_incorrect_load` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_misc.py::TestMiscellaneous.test_inline_array_recursion_limit` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_misc.py::TestMiscellaneous.test_inline_table_recursion_limit` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_misc.py::TestMiscellaneous.test_load` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |
| tomli_load | `tests/test_misc.py::TestMiscellaneous.test_parse_float` | unaffected | remove | bypass | — | `src/tomli/_parser.py::load` | 57:15–57:23 | 57:15–57:24 |

### Protected package checks

| Case | Revalidated Atlas exclusions |
| --- | --- |
| life_hashing | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_catches`<br>`tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_catches_multiple`<br>`tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_doesnt_catch_unspecified`<br>`tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_uses_handler`<br>`tests/test_error_handling.py::ErrorHandlingTestCases.test_silent_catch_catches`<br>`tests/test_error_handling.py::ErrorHandlingTestCases.test_silent_catch_catches_multiple`<br>`tests/test_utility.py::UtilityTestCases.test_repeat`<br>`tests/test_utility.py::UtilityTestCases.test_sleep_after`<br>`tests/test_utility.py::UtilityTestCases.test_sleep_before` |

### Missed after the conditional union

| Case | ID |
| --- | --- |
| atlas_forbidden | `tests/test_ middleware.py::Error403EmailsMiddleware.test_it_sends_email_to_admins` |
| atlas_preprocess | `tests/test_preprocess.py::TestPreprocess.test_extrapolated_preprocess`<br>`tests/test_preprocess.py::TestPreprocess.test_standard_preprocess` |
| life_registry | `tests/test_ast.py::test_smoke` |
| life_tokens | `tests/test_predictor.py::TestSmoothedNgramPredictor.test_predict` |
| life_workers | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned`<br>`tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive` |
| safe_color | `tests/test_diff.py::test_diff_rgba` |
| sem_expand | `tests/test_example_expand.py::test_with_expand` |
| sem_parser | `tests/test_join_filter.py::test_fail_relation_filter`<br>`tests/test_join_filter.py::test_pass_custom_select_into_init`<br>`tests/test_join_filter.py::test_relation_search`<br>`tests/test_join_filter.py::test_reverse_relation` |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_html`<br>`tests/test_openapi.py::TestOpenAPI.test_json`<br>`tests/test_openapi.py::TestOpenAPI.test_python`<br>`tests/test_openapi.py::TestOpenAPI.test_yaml` |

### Additional review work

| Case | ID | Label | First missing fact |
| --- | --- | --- | --- |
| atlas_forbidden | tests/test_ middleware.py::Error403EmailsMiddleware.test_it_sends_email_to_admins | affected | Check middleware, route, authentication and response status. |
| atlas_preprocess | tests/test_preprocess.py::TestPreprocess.test_extrapolated_preprocess | affected | Check activation at mimicbot/cli.py:419, then option and input delivery. |
| atlas_preprocess | tests/test_preprocess.py::TestPreprocess.test_standard_preprocess | affected | Check activation at mimicbot/cli.py:419, then option and input delivery. |
| life_workers | tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_illegal_n_formula_THEN_throws | unaffected | Check the matched name, arguments and earlier exits. |
| life_workers | tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_illegal_number_THEN_throws | unaffected | Check the matched name, arguments and earlier exits. |
| life_workers | tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_just_n_THEN_processes_returned | unaffected | Check the matched name, arguments and earlier exits. |
| life_workers | tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned | affected | Check the matched name, arguments and earlier exits. |
| life_workers | tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive | affected | Check the matched name, arguments and earlier exits. |
| retry-rebound | test_attempt.py::test_attempt | uncertain | Check the receiver and wrapper call before claiming delivery. |
| wrapper-disabled | test_memo.py::test_call | unaffected | Check the matched name, arguments and earlier exits. |
| wrapper-factory_rebound | test_memo.py::test_call | uncertain | Check the matched name, arguments and earlier exits. |
| wrapper-unlocked | test_memo.py::test_call | unaffected | Check the matched name, arguments and earlier exits. |

### Direct-edit discrepancy

| Case | Textually changed without direct category |
| --- | --- |
| atlas_learn | `test/test_builder.py::TestHMMBuilder.test_build_uniform` |
| life_tokens | `tests/test_tokenizer.py::TestForwardTokenizer.test_count_characters` |
| rtry_context | `tests/test_retry.py::TestRetry.test_swallow_custom_exception`<br>`tests/test_timeout.py::TestTimeout.test_restores_prev_signal_handler_with_expected_delay`<br>`tests/test_timeout.py::TestTimeout.test_timeout_with_unexpected_delay`<br>`tests/test_timeout_context.py::TestTimeoutContext.test_restores_prev_signal_handler_with_expected_delay` |

### Ranking displacements

No ranking displacement.

## Prospective

No new decision in this cohort.

### Protected package checks

No applicable inherited package exclusion.

### Missed after the conditional union

| Case | ID |
| --- | --- |
| horizon_005 | `test/test_ops.py::test_fuzzy_join_datetime`<br>`test/test_ops.py::test_fuzzy_join_range_overlap`<br>`test/test_ops.py::test_fuzzy_join_simple`<br>`test/test_ops.py::test_ineq_join`<br>`test/test_ops.py::test_ineq_join_edges`<br>`test/test_ops.py::test_ineq_join_overlap`<br>`test/test_ops.py::test_ineq_join_temporal`<br>`test/test_ops.py::test_theta_join_circle`<br>`test/test_ops.py::test_theta_join_numeric`<br>`test/test_ops.py::test_theta_join_relation`<br>`test/test_ops.py::test_theta_join_strings` |
| horizon_007 | `tests/test_dmr_methods.py::test_invalid_license_plate`<br>`tests/test_dmr_methods.py::test_invalid_license_plate_async`<br>`tests/test_dmr_object.py::test_dmr_object_electric_car`<br>`tests/test_dmr_object.py::test_dmr_object_hydrogen_car`<br>`tests/test_dmr_object.py::test_dmr_object_motorcycle`<br>`tests/test_dmr_object.py::test_dmr_object_normal_car`<br>`tests/test_dmr_object.py::test_dmr_object_plugin_hybrid_car`<br>`tests/test_dmr_object.py::test_dmr_object_van` |
| horizon_034 | `tests/test_cli.py::CLITestCase.test_build_all`<br>`tests/test_cli.py::CLITestCase.test_crate`<br>`tests/test_cli.py::CLITestCase.test_debug_and_release_builds`<br>`tests/test_cli.py::CLITestCase.test_singlefile` |
| horizon_189 | `tests/test_pexpect.py::test_make_multiple_pexpects`<br>`tests/test_pexpect.py::test_make_pexpects`<br>`tests/test_pexpect.py::test_pexpect_object`<br>`tests/test_pexpect.py::test_shell_default_parameters` |
| horizon_234 | `tests/test_reduce.py::test_reduce`<br>`tests/test_reduce.py::test_reduce_test_fails_by_itself` |
| horizon_297 | `tests/integration_test.py::test_should_detect_faulty_test`<br>`tests/integration_test.py::test_should_work_with_items_modifying_plugins` |
| horizon_339 | `tests/test_dino.py::test_context_manager` |

### Additional review work

| Case | ID | Label | First missing fact |
| --- | --- | --- | --- |
| horizon_005 | test/test_ops.py::test_fuzzy_join_datetime | affected | Check the matched name, arguments and earlier exits. |
| horizon_005 | test/test_ops.py::test_fuzzy_join_range_overlap | affected | Check the matched name, arguments and earlier exits. |
| horizon_005 | test/test_ops.py::test_fuzzy_join_safe | uncertain | Check the matched name, arguments and earlier exits. |
| horizon_005 | test/test_ops.py::test_fuzzy_join_simple | affected | Check the matched name, arguments and earlier exits. |
| horizon_005 | test/test_ops.py::test_ineq_join | affected | Check the matched name, arguments and earlier exits. |

### Direct-edit discrepancy

| Case | Textually changed without direct category |
| --- | --- |
| horizon_206 | `tests/test_sphinx_pyproject.py::test_missing_keys`<br>`tests/test_sphinx_pyproject.py::test_parse_config`<br>`tests/test_sphinx_pyproject.py::test_poetry` |

### Ranking displacements

No ranking displacement.

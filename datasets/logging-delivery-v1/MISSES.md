# Logging delivery v1 · remaining affected tests

Uncapped against the original source judgments. All 88 unchanged misses
remain from [Constructor flow](../constructor-flow-v1/MISSES.md). Including
direct edits gives 91 whole-head misses. Neither logging project has a
remaining draft affected miss. The [source review](../meridian-v1/FRESH_MISSES.md)
describes the missing paths in the 24-project panel.

## Meridian panel · 20 unchanged

| Case | Stable test ID |
| --- | --- |
| `meridian_026` | `tests/test_jason.py::test_dumps` |
| `meridian_027` | `tests/test_epyjson.py::test_make_single_phased` |
| `meridian_027` | `tests/test_epyjson.py::test_set_loads` |
| `meridian_051` | `tests/test_dfa.py::TestDFA.test_minimize` |
| `meridian_051` | `tests/test_dfa.py::TestDFA.test_minimize_2` |
| `meridian_132` | `tests/test_astatine.py::test_is_type_checking` |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error` |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error_w_parentheses` |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error_w_trace_stack` |
| `meridian_232` | `tests/test_generic.py::TestDecorators.test_log_on_error_wo_parentheses` |
| `meridian_271` | `tests/test_run_in_subdirectory.py::test_allows_passing_command_as_the_first_positional_argument` |
| `meridian_271` | `tests/test_run_in_subdirectory.py::test_executable_is_searched_in_path` |
| `meridian_271` | `tests/test_run_in_subdirectory.py::test_propagates_return_code_from_subprocess` |
| `meridian_271` | `tests/test_run_in_subdirectory.py::test_runs_command_in_current_directory` |
| `meridian_271` | `tests/test_run_in_subdirectory.py::test_runs_command_in_directory_at_specified_level` |
| `meridian_271` | `tests/test_run_in_subdirectory.py::test_runs_command_in_specified_directory` |
| `meridian_271` | `tests/test_run_in_subdirectory.py::test_uses_arguments_from_sys_argv_by_default` |
| `meridian_356` | `tests/test_yamltopy.py::test_should_handle_custom_name` |
| `meridian_356` | `tests/test_yamltopy.py::test_should_handle_json` |
| `meridian_356` | `tests/test_yamltopy.py::test_should_handle_yaml` |

## Earlier history · 68 unchanged

| Case | Stable test ID |
| --- | --- |
| `atlas_forbidden` | `tests/test_ middleware.py::Error403EmailsMiddleware.test_it_sends_email_to_admins` |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_extrapolated_preprocess` |
| `atlas_preprocess` | `tests/test_preprocess.py::TestPreprocess.test_standard_preprocess` |
| `horizon_005` | `test/test_ops.py::test_fuzzy_join_datetime` |
| `horizon_005` | `test/test_ops.py::test_fuzzy_join_range_overlap` |
| `horizon_005` | `test/test_ops.py::test_ineq_join_edges` |
| `horizon_005` | `test/test_ops.py::test_ineq_join_overlap` |
| `horizon_005` | `test/test_ops.py::test_ineq_join_temporal` |
| `horizon_005` | `test/test_ops.py::test_theta_join_circle` |
| `horizon_189` | `tests/test_pexpect.py::test_make_multiple_pexpects` |
| `horizon_189` | `tests/test_pexpect.py::test_make_pexpects` |
| `horizon_189` | `tests/test_pexpect.py::test_pexpect_object` |
| `horizon_189` | `tests/test_pexpect.py::test_shell_default_parameters` |
| `horizon_234` | `tests/test_reduce.py::test_reduce` |
| `horizon_234` | `tests/test_reduce.py::test_reduce_test_fails_by_itself` |
| `horizon_339` | `tests/test_dino.py::test_context_manager` |
| `life_registry` | `tests/test_ast.py::test_smoke` |
| `life_tokens` | `tests/test_predictor.py::TestSmoothedNgramPredictor.test_predict` |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned` |
| `life_workers` | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive` |
| `prism_068` | `tests/test_loaders.py::test_custom_loader` |
| `prism_072` | `tests/test.py::TestTool.test_return_type_required_exception` |
| `prism_102` | `tests/test_cli.py::test_simple_eval` |
| `prism_102` | `tests/test_cli.py::test_simple_keyword` |
| `prism_124` | `tests/test_html_converter.py::TestHTMLConverter.test_html_to_nodes_not_allowed_tag` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_created_time` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_default_color_by_just_message` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_exception_formatter` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_extra_attrs` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_get_name_color` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_get_thread_color` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_stuff` |
| `prism_137` | `tests/test_color_bucket_logger.py::test_term_formatter_no_args` |
| `prism_157` | `tests/test_static_analysis.py::test_topic_relays` |
| `prism_159` | `tests/test_basic.py::Testl3wtransformerMethods.test_empty` |
| `prism_227` | `tests/test_purger.py::test_delete_forked_repo_error` |
| `prism_227` | `tests/test_purger.py::test_delete_forked_repo_ok` |
| `prism_242` | `tests/test_config.py::ConfigTest.test_should_raise_an_error_when_notifier_is_initialized_with_an_invalid_config` |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_pass_exception_outside_of_notifier_block` |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_raise_error_when_sent_message_is_empty` |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_safely_send_message_to_bot_by_escaping_special_characters` |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_send_description_when_succeeded` |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_send_error_type_when_failed` |
| `prism_242` | `tests/test_notifier.py::NotifierTest.test_should_send_error_value_when_failed` |
| `prism_250` | `tests/test_tr001.py::TestTR001.test_it_checks_file_for_tr001` |
| `prism_250` | `tests/test_tr003.py::TestTR003.test_it_checks_file_for_tr003` |
| `prism_257` | `tests/test_binfootprint.py::test_functools_partial` |
| `prism_257` | `tests/test_shelve_cache.py::test_cache_integral` |
| `prism_257` | `tests/test_shelve_cache.py::test_shelve_cache` |
| `prism_310` | `tests/test_setup.py::test_default_setup_bdist` |
| `prism_310` | `tests/test_setup.py::test_default_setup_build` |
| `prism_310` | `tests/test_setup.py::test_default_setup_install` |
| `prism_310` | `tests/test_setup.py::test_default_setup_noargs` |
| `prism_310` | `tests/test_setup.py::test_default_setup_sdist` |
| `prism_310` | `tests/test_setup.py::test_setup_bdist_name` |
| `prism_310` | `tests/test_setup.py::test_setup_bdist_name_version` |
| `prism_310` | `tests/test_setup.py::test_setup_sdist` |
| `prism_320` | `tests/test_warmer.py::TestWarmerFanOut.test_warmer_fan_out` |
| `safe_color` | `tests/test_diff.py::test_diff_rgba` |
| `sem_expand` | `tests/test_example_expand.py::test_with_expand` |
| `sem_parser` | `tests/test_join_filter.py::test_fail_relation_filter` |
| `sem_parser` | `tests/test_join_filter.py::test_pass_custom_select_into_init` |
| `sem_parser` | `tests/test_join_filter.py::test_relation_search` |
| `sem_parser` | `tests/test_join_filter.py::test_reverse_relation` |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_html` |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_json` |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_python` |
| `sem_schema` | `tests/test_openapi.py::TestOpenAPI.test_yaml` |

## Whole head only · 3 direct edits

| Case | Stable test ID |
| --- | --- |
| `atlas_learn` | `test/test_builder.py::TestHMMBuilder.test_build_uniform` |
| `life_tokens` | `tests/test_tokenizer.py::TestForwardTokenizer.test_count_characters` |
| `prism_257` | `tests/test_ABC_Parameter.py::test_ABS_Parameter_deprecation` |

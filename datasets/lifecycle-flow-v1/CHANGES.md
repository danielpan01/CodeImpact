# Decisions by test ID

The comparison uses the full semantic engine as the reference and the combined lifecycle candidate as the challenger. Uncapped changes below are source judgments. The first two columns identify the capture and exact stable head ID. Follow a row with `make explain-lifecycle-flow CASE=… TEST=…`. Reproduce the original paths and all budget displacements with the [audit](COMMANDS.md).

## All development

### Newly selected (49)

| Case | ID | Label | Rule | Old rank | New rank | Provider | Base | Head |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sem_collection | `tests/test_jsonreport.py::test_bug_31` | affected | driver | – | 4 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_bug_41` | affected | driver | – | 5 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_bug_69` | affected | driver | – | 6 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_bug_75` | affected | driver | – | 7 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_create_no_report` | affected | driver | – | 8 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_create_report` | affected | driver | – | 9 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_create_report_file_from_arg` | affected | driver | – | 10 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_environment_via_metadata_plugin` | affected | driver | – | 11 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_indent` | affected | driver | – | 12 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_json_metadata` | affected | driver | – | 13 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_logging` | affected | driver | – | 14 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_modifyreport_hook` | affected | driver | – | 15 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_no_collectors` | affected | driver | – | 16 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_no_keywords` | affected | driver | – | 17 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_no_logs` | affected | driver | – | 18 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_no_streams` | affected | driver | – | 19 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_no_traceback` | affected | driver | – | 20 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_no_warnings` | affected | driver | – | 21 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_process_report` | affected | driver | – | 22 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_pytest_no_traceback` | affected | driver | – | 23 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_record_property` | affected | driver | – | 24 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_collectors` | affected | driver | – | 25 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_crash_and_traceback` | affected | driver | – | 26 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_failed_collector` | affected | driver | – | 27 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_failed_collector2` | affected | driver | – | 28 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_item_keys` | affected | driver | – | 29 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_keys` | affected | driver | – | 30 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_longrepr` | affected | driver | – | 31 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_outcomes` | affected | driver | – | 32 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_streams` | affected | driver | – | 33 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_summary` | affected | driver | – | 34 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_report_traceback_styles` | affected | driver | – | 35 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_runtest_metadata_hook` | affected | driver | – | 36 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_runtest_stage_hook` | affected | driver | – | 37 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_summary_only` | affected | driver | – | 38 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_terminal_summary` | affected | driver | – | 39 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_warnings` | affected | driver | – | 40 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_collection | `tests/test_jsonreport.py::test_xdist` | affected | driver | – | 41 | `pytest_jsonreport/plugin.py::JSONReport.__init__` | 123–123 | 123–123 |
| sem_cron | `test_main.py::test_system_incorrect_file_returns_non_zero` | affected | inputs | – | 20 | `checkcrontab/checker.py::check_user` | 167–174 | 165–174 |
| sem_cron | `test_main.py::test_system_valid_file_returns_zero` | affected | inputs | – | 21 | `checkcrontab/checker.py::check_user` | 167–174 | 165–174 |
| sem_head | `tests/test_iterable.py::IterableTests.test_match_iterable_HEAD` | affected | sentinel | – | 3 | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_iterable.py::IterableTests.test_match_iterable_HEAD_TAIL` | affected | sentinel | – | 4 | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_iterable.py::IterableTests.test_match_iterable_HEAD_should_be_in_first_position` | affected | sentinel | – | 5 | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_iterable.py::IterableTests.test_match_iterable_basic_HEAD` | affected | sentinel | – | 6 | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_keys | `tests/test_unittest.py::FuncTestCaseAPITests.test_assert_same` | affected | inputs | – | 1 | `hutils/unittest.py::TestCaseMixin.assert_same` | 276–276 | 277–277 |
| sem_merchant | `tests/test_robokassa.py::test_generate_open_payment_link` | affected | fixtures | – | 4 | `robokassa/merchant.py::OperationStateChecker.__init__` | 18–18 | 18–18 |
| sem_merchant | `tests/test_robokassa.py::test_generate_subscription_link` | affected | fixtures | – | 5 | `robokassa/merchant.py::OperationStateChecker.__init__` | 18–18 | 18–18 |
| sem_merchant | `tests/test_robokassa.py::test_is_redirect_valid` | affected | fixtures | – | 6 | `robokassa/merchant.py::OperationStateChecker.__init__` | 18–18 | 18–18 |
| sem_merchant | `tests/test_robokassa.py::test_is_result_notification_valid` | affected | fixtures | – | 7 | `robokassa/merchant.py::OperationStateChecker.__init__` | 18–18 | 18–18 |

### Withheld (61)

| Case | ID | Label | Rule | Old rank | New rank | Provider | Base | Head |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sem_binary | `tests/reader/test_reader_api.py::test_bitshift_api` | unaffected | fields | 3 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_byte_order_big_big` | unaffected | fields | 4 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_byte_order_big_little` | unaffected | fields | 5 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_byte_order_little_big` | unaffected | fields | 6 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_byte_order_little_little` | unaffected | fields | 7 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_byte_order_native_native` | unaffected | fields | 8 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_iterator_api` | unaffected | fields | 9 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_reader_clear` | unaffected | fields | 10 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_reader_export` | unaffected | fields | 11 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_api.py::test_reader_len` | unaffected | fields | 12 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_features.py::test_read_basic_datatypes` | unaffected | fields | 13 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_features.py::test_read_float_list_data` | unaffected | fields | 15 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_features.py::test_read_int_list_data` | unaffected | fields | 16 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_features.py::test_read_nested_data` | unaffected | fields | 17 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_features.py::test_read_nested_list_data` | unaffected | fields | 18 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_features.py::test_read_nested_structured_list_data` | unaffected | fields | 19 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_binary | `tests/reader/test_reader_features.py::test_read_structured_list_data` | unaffected | fields | 20 | – | `bytechomp/data_descriptor.py::build_data_description` | 79–85 | 80–86 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_append_error` | unaffected | membership | 4 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_empty` | unaffected | membership | 6 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_hash` | unaffected | membership | 9 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_id` | unaffected | membership | 10 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_is_bookmark` | unaffected | membership | 11 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_is_folder` | unaffected | membership | 12 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_len` | unaffected | membership | 13 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_movable` | unaffected | membership | 14 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_set_title` | unaffected | membership | 18 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_set_url` | unaffected | membership | 19 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_str` | unaffected | membership | 20 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_title` | unaffected | membership | 21 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarkItem.test_url` | unaffected | membership | 22 | – | `src/safaribookmarks/safaribookmarks.py::SafariBookmarkItem.__eq__` | 50–50 | 50–50 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_equality_comparison_should_be_strict` | unaffected | sentinel | 1 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match` | unaffected | sentinel | 2 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_None` | unaffected | sentinel | 3 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_action_can_be_empty_list` | unaffected | sentinel | 4 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_arguments_passing` | unaffected | sentinel | 5 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_class_hierarchy` | unaffected | sentinel | 6 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_not_strict_returns_false` | unaffected | sentinel | 8 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_raise_lambda_error` | unaffected | sentinel | 9 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_strict_raises` | unaffected | sentinel | 10 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_value` | unaffected | sentinel | 11 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_value_None` | unaffected | sentinel | 12 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_value_callable_pattern` | unaffected | sentinel | 13 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_value_is_vs_equal` | unaffected | sentinel | 14 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_match_value_var_extraction` | unaffected | sentinel | 15 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_regex_groups` | unaffected | sentinel | 16 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_basic.py::PampyBasicTests.test_regex_no_group` | unaffected | sentinel | 17 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_dog` | unaffected | sentinel | 18 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_exclude_previously_used_keys` | unaffected | sentinel | 19 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_match_asymmetric` | unaffected | sentinel | 20 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_match_dict` | unaffected | sentinel | 21 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_match_dict_ordering` | unaffected | sentinel | 22 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_match_nested` | unaffected | sentinel | 23 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_multi_underscore_ambiguous` | unaffected | sentinel | 24 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_dict.py::IterableTests.test_wild_dicts` | unaffected | sentinel | 25 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_elaborate.py::PampyElaborateTests.test_fibonacci` | unaffected | sentinel | 26 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_elaborate.py::PampyElaborateTests.test_lambda_cond` | unaffected | sentinel | 27 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_elaborate.py::PampyElaborateTests.test_lambda_cond_arg_passing` | unaffected | sentinel | 28 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_elaborate.py::PampyElaborateTests.test_lisp` | unaffected | sentinel | 29 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_elaborate.py::PampyElaborateTests.test_myzip` | unaffected | sentinel | 30 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_elaborate.py::PampyElaborateTests.test_parser` | unaffected | sentinel | 31 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |
| sem_head | `tests/test_elaborate.py::PampyElaborateTests.test_slide1` | unaffected | sentinel | 32 | – | `pampy/pampy.py::match_iterable` | 118–118 | 118–118 |

### Strengthened (3)

| Case | ID | Label | Rule | Old rank | New rank | Provider | Base | Head |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sem_merchant | `tests/test_merchant.py::test_get_state_success` | affected | fixtures | 1 | 1 | `robokassa/merchant.py::OperationStateChecker.__init__` | 18–18 | 18–18 |
| sem_merchant | `tests/test_merchant.py::test_handle_result_error` | affected | fixtures | 2 | 2 | `robokassa/merchant.py::OperationStateChecker.__init__` | 18–18 | 18–18 |
| sem_merchant | `tests/test_merchant.py::test_parse_xml_fail` | affected | fixtures | 3 | 3 | `robokassa/merchant.py::OperationStateChecker.__init__` | 18–18 | 18–18 |

### Restored conservative picks (42)

These were absent in the semantic order. The [stricter annotation check](EVIDENCE.md#restored-fallbacks) cleared the earlier suppressions before the lifecycle slices ran. All ranks here use whole head. These additional draft false positives offset 42 of the 61 removals.

| Case | ID | Label | Receiver rank | Combined rank | Reason |
| --- | --- | --- | --- | --- | --- |
| scrapedo_hooks | `tests/unit/models/test_browser_actions.py::TestBrowserActionSerialization.test_serialize_play_with_browser` | unaffected | 45 | 45 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_browser_actions.py::TestBrowserActionValidation.test_screenshot_validation` | unaffected | 46 | 46 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_header_and_cookies` | unaffected | 47 | 47 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_location_parameters` | unaffected | 48 | 48 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_minimal_request` | unaffected | 49 | 49 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_network_and_output_parameters` | unaffected | 50 | 50 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_render_params` | unaffected | 51 | 51 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_invalid_json_raises` | unaffected | 52 | 52 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_play_with_browser_parsing` | unaffected | 53 | 53 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_standard_parameters` | unaffected | 54 | 54 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_geo_code_super_proxy_validation` | unaffected | 55 | 55 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_invalid_country_codes` | unaffected | 56 | 56 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_invalid_postal_code_countries` | unaffected | 57 | 57 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_json_dependent_fields` | unaffected | 58 | 58 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_mutually_exclusive` | unaffected | 59 | 59 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_postal_code_dependencies` | unaffected | 60 | 60 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_render_dependent_fields` | unaffected | 61 | 61 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_screenshot_dependencies` | unaffected | 62 | 62 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_zipcode_regex_validation` | unaffected | 63 | 63 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestSerialization.test_serialize_header_to_httpx_kwargs` | unaffected | 64 | 64 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_get_body_warning` | unaffected | 65 | 65 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_invalid_extra_headers` | unaffected | 66 | 66 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_missing_headers_for_flag` | unaffected | 67 | 67 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_orphaned_headers` | unaffected | 68 | 68 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_payload_routing` | unaffected | 69 | 69 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_payload_type_mismatch` | unaffected | 70 | 70 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_render_method` | unaffected | 71 | 71 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_token_insertion` | unaffected | 72 | 72 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_valid_extra_headers` | unaffected | 73 | 73 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseSerialization.test_lazy_json_parsing_nested_models` | unaffected | 74 | 74 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseSerialization.test_missing_optional_json_arrays_safe_fallback` | unaffected | 75 | 75 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_cookie_parsing_custom_string` | unaffected | 76 | 76 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_is_proxy_error_branches` | unaffected | 77 | 77 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_raise_for_status_success` | unaffected | 78 | 78 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_response_header_telemetry_extraction` | unaffected | 79 | 79 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_screenshot_to_bytes_validation` | unaffected | 80 | 80 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_screenshot_to_file` | unaffected | 81 | 81 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_status_code_passthrough` | unaffected | 82 | 82 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_extraction` | unaffected | 83 | 83 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_routing_json` | unaffected | 84 | 84 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_routing_transparent` | unaffected | 85 | 85 | Unverified eager annotation. Keep original fallback. |
| scrapedo_hooks | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_suppression_on_proxy_error` | unaffected | 86 | 86 | Unverified eager annotation. Keep original fallback. |

### Remaining affected omissions

| Case | ID | Recorded stop |
| --- | --- | --- |
| sem_expand | `tests/test_example_expand.py::test_with_expand` | Revision limit. Interactive fixture. Terminal event delivery is unverified. |
| sem_parser | `tests/test_join_filter.py::test_fail_relation_filter` | Async autouse fixture needs external setup before delivery. |
| sem_parser | `tests/test_join_filter.py::test_pass_custom_select_into_init` | Async autouse fixture needs external setup before delivery. |
| sem_parser | `tests/test_join_filter.py::test_relation_search` | Async autouse fixture needs external setup before delivery. |
| sem_parser | `tests/test_join_filter.py::test_reverse_relation` | Async autouse fixture needs external setup before delivery. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_html` | Unittest setup has an external file prerequisite before construction. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_json` | Unittest setup has an external file prerequisite before construction. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_python` | Unittest setup has an external file prerequisite before construction. |
| sem_schema | `tests/test_openapi.py::TestOpenAPI.test_yaml` | Unittest setup has an external file prerequisite before construction. |

### Remaining draft false positives on the previous 18

| Case | ID | Evidence | Stop or inherited reason |
| --- | --- | --- | --- |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarks.test_dump` | conservative | Serialization through an external stream is outside scalar projections |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarks.test_dump__error` | conservative | tmp_path fixture and file mode need an external filesystem contract |
| sem_bookmarks | `tests/test_safaribookmarks.py::TestSafariBookmarks.test_load__error` | conservative | Independent or one-sided dependency |
| sem_bookmarks | `tests/test_cli.py::TestCLI.test_edit__invalid` | conservative | Monkeypatch fixture and command delivery remain unresolved |
| sem_bookmarks | `tests/test_cli.py::TestCLI.test_edit__valid` | conservative | Monkeypatch fixture and command delivery remain unresolved |
| sem_bookmarks | `tests/test_cli.py::TestCLI.test_empty__invalid` | conservative | Monkeypatch fixture and command delivery remain unresolved |
| sem_bookmarks | `tests/test_cli.py::TestCLI.test_empty__valid` | conservative | Monkeypatch fixture and command delivery remain unresolved |
| sem_bookmarks | `tests/test_cli.py::TestCLI.test_list` | conservative | Monkeypatch fixture and command delivery remain unresolved |
| sem_bookmarks | `tests/test_cli.py::TestCLI.test_run` | conservative | Monkeypatch fixture and command delivery remain unresolved |
| sem_console | `tests/test_thanos.py::TestMain.test_main_default_directory` | resolved | Resolved call path |
| sem_console | `tests/test_thanos.py::TestMain.test_main_with_dry_run` | resolved | Resolved call path |
| sem_console | `tests/test_thanos.py::TestMain.test_main_with_recursive` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_check_special_user_crontab` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_environment_variable_skipped` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_special_keyword_line_insufficient_fields` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_special_keyword_line_invalid_keyword` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_special_keyword_line_missing_command` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_system_crontab_line_insufficient_fields` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_system_crontab_line_missing_command` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_user_crontab_line_insufficient_fields` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_user_crontab_line_invalid_minute` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_invalid_user_crontab_line_missing_command` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_valid_user_crontab_line` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_valid_user_crontab_line_with_special_keyword` | resolved | Resolved call path |
| sem_cron | `test_main.py::test_valid_user_special_keyword_line` | resolved | Resolved call path |
| sem_fixtures | `tests/test_plugin.py::test_callable_fixtures_are_not_reported_as_duplicates` | conservative | Unverified test runner configuration |
| sem_fixtures | `tests/test_plugin.py::test_fixture_values_not_kept_alive_without_dup_fixtures` | conservative | Unverified test runner configuration |
| sem_fixtures | `tests/test_plugin.py::test_repeated_fixtures_found` | conservative | Unverified test runner configuration |
| sem_fixtures | `tests/test_plugin.py::test_repeated_fixtures_not_found` | conservative | Unverified test runner configuration |
| sem_fixtures | `tests/test_plugin.py::test_result_without_dict_is_not_compared_by_dict` | conservative | Unverified test runner configuration |
| sem_head | `tests/test_iterable.py::IterableTests.test_match_iterable_with_tuples` | conservative | Dynamic field or independent call |
| sem_messages | `tests/test_media_downloader.py::MediaDownloaderTestCase.test_main` | resolved | Resolved call path |
| sem_messages | `tests/test_media_downloader.py::MediaDownloaderTestCase.test_main_entry` | resolved | Resolved call path |
| sem_messages | `tests/test_media_downloader.py::MediaDownloaderTestCase.test_main_with_failed_ids` | resolved | Resolved call path |
| sem_parser | `tests/test_filter.py::test_custom_query` | conservative | Unverified test runner configuration |
| sem_parser | `tests/test_filter.py::test_empty_query` | conservative | Unverified test runner configuration |
| sem_parser | `tests/test_filter.py::test_order_by_id` | conservative | Unverified test runner configuration |
| sem_typescript | `tests/test_script.py::test_error_if_invalid_module_path` | conservative | Conservative module/import dependency |
| sem_typescript | `tests/test_script.py::test_error_if_json2ts_not_installed` | conservative | Conservative module/import dependency |
| sem_typescript | `tests/test_script.py::test_parse_cli_args` | conservative | Conservative module/import dependency |
| sem_validator | `tests/test_validators.py::test_explicit_keys` | conservative | Conservative module/import dependency |
| sem_validator | `tests/test_validators.py::test_invalid_int` | conservative | Conservative module/import dependency |
| sem_validator | `tests/test_validators.py::test_no_field` | conservative | Conservative module/import dependency |
| sem_validator | `tests/test_validators.py::test_types_converting` | conservative | Conservative module/import dependency |
| sem_validator | `tests/test_validators.py::test_valid` | conservative | Conservative module/import dependency |

## New prospective panel

### Newly selected (0)

None.

### Withheld (0)

None.

### Strengthened (0)

None.

### Restored conservative picks (0)

None.

### Remaining affected omissions

| Case | ID | Recorded stop |
| --- | --- | --- |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasitcsearch_collector_is_an_http_client_instance` | Unverified test runner configuration |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_init_uses_es_port_by_default` | Unverified test runner configuration |
| life_collector | `tests/test_collectors.py::TestElasticSearchCollector.test_elasticsearch_collector_init_uses_es_port_by_default_for_https` | Unverified test runner configuration |
| life_feed | `tests/test_download.py::TestDownload.test_download_from_query` | Unverified test runner configuration |
| life_feed | `tests/test_download.py::TestDownload.test_download_tarfile_from_query` | Unverified test runner configuration |
| life_feed | `tests/test_download.py::TestDownload.test_download_with_custom_slugify_from_query` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_create_source_not_in_validated_data` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_declared_field` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_exclude` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_happy_path` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_create` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_dataclass_serializer_disable_nested_update` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_dict_with_field_serializer` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_update` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_inplace_with_create` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_list` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_list_disable_nested_update` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_list_no_data` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_none` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_nested_none_allow_create_false` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields` | Unverified test runner configuration |
| life_fields | `tests/test_serializers.py::TestModelSerializer.test_read_only_fields_bad` | Unverified test runner configuration |
| life_registry | `tests/test_ast.py::test_smoke` | Target limit reached. |
| life_tokens | `tests/test_predictor.py::TestSmoothedNgramPredictor.test_predict` | Unmatched executable change |
| life_tokens | `tests/test_tokenizer.py::TestForwardTokenizer.test_count_characters` | Unittest setup has an external file prerequisite before construction. |
| life_workers | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_THEN_calculated_processes_returned` | Unmatched executable change |
| life_workers | `tests/test_internals.py::processespecParsingTestSuite.test_core_spec_parser_WHEN_n_formula_goes_too_low_THEN_calculated_processes_always_positive` | Unmatched executable change |

### Remaining draft false positives on the new panel

| Case | ID | Evidence | Stop or inherited reason |
| --- | --- | --- | --- |
| life_cascade | `tests/test_event_query.py::test_print_event_cascade_empty_log` | conservative | Target limit reached. |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_openml_list` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_openml_mixed` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_openml_mixed.test_split` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_pmlb_list` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_pmlb_mixed` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_pmlb_mixed.test_split` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_tuple` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_tuple_train_test` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDataFormat.test_tuple_train_test.test_split` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDropNa.test_custom` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDropNa.test_openml` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::TestDropNa.test_pmlb` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::test_get_results_as_df` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::test_output_dir` | conservative | Unmatched executable change |
| life_datasets | `tests/test_analysis.py::test_plot_results` | conservative | Unmatched executable change |
| life_device | `tests/test_client.py::test_device_list` | conservative | Unverified test runner configuration |
| life_device | `tests/test_client.py::test_device_status` | conservative | Unverified test runner configuration |
| life_device | `tests/test_client.py::test_device_status_ir_remote` | conservative | Unverified test runner configuration |
| life_device | `tests/test_client.py::test_providing_session` | conservative | Unverified test runner configuration |
| life_device | `tests/test_client.py::test_using_default_session` | conservative | Unverified test runner configuration |
| life_epoch | `olutils/tests/test_collection/test_deepdefaultdict.py::test_deepdefaultdict` | conservative | Source limit |
| life_feed | `tests/test_result.py::TestResult.test_eq` | resolved | Resolved call path |
| life_graphs | `tests/test_errors.py::test_max_edges` | conservative | Conservative module/import dependency |
| life_graphs | `tests/test_errors.py::test_min_max_nodes` | conservative | Conservative module/import dependency |
| life_graphs | `tests/test_errors.py::test_min_nodes` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_dicts` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_lists` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_mixed_types` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_benchmark.py::BenchmarkTestCases.test_access_counter_objects` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_benchmark.py::BenchmarkTestCases.test_timeit` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_benchmark.py::BenchmarkTestCases.test_timeit.test_handler` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_catches` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_catches_multiple` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_doesnt_catch_unspecified` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_error_handling.py::ErrorHandlingTestCases.test_catch_uses_handler` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_error_handling.py::ErrorHandlingTestCases.test_silent_catch_catches` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_error_handling.py::ErrorHandlingTestCases.test_silent_catch_catches_multiple` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_oo.py::OOTestCases.test_eq` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_oo.py::OOTestCases.test_nonnull` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_oo.py::OOTestCases.test_pickled` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_oo.py::OOTestCases.test_pickled_protocol_4` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_oo.py::OOTestCases.test_singleton` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_oo.py::OOTestCases.test_to_string` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_utility.py::UtilityTestCases.test_repeat` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_utility.py::UtilityTestCases.test_sleep_after` | conservative | Conservative module/import dependency |
| life_hashing | `tests/test_utility.py::UtilityTestCases.test_sleep_before` | conservative | Conservative module/import dependency |
| life_hub | `tests/test_commands_feedback_migration.py::test_feedback_blinding_signals_and_batch_flush` | conservative | Source limit |
| life_hub | `tests/test_commands_feedback_migration.py::test_submit_two_step_video_block_and_duplicate_early_stop` | conservative | Source limit |
| life_hub | `tests/test_edge_cases.py::test_feedback_collector_chunks_over_50_events` | conservative | Source limit |
| life_hub | `tests/test_edge_cases.py::test_plugin_ambient_tick_and_onebot_notice` | resolved | Resolved call path |
| life_identicon | `tests/test_pydenticon.py::GeneratorTest.test_generate_foreground` | conservative | Conservative module/import dependency |
| life_identicon | `tests/test_pydenticon.py::GeneratorTest.test_generate_format_invalid` | conservative | Conservative module/import dependency |
| life_identicon | `tests/test_pydenticon.py::GeneratorTest.test_generate_inverted_ascii` | conservative | Conservative module/import dependency |
| life_identicon | `tests/test_pydenticon.py::GeneratorTest.test_generate_inverted_png` | conservative | Conservative module/import dependency |
| life_number | `tests/test_elements.py::TypeOfAddressTestCase.test_decode_invalid_extension` | conservative | Unverified test runner configuration |
| life_number | `tests/test_elements.py::TypeOfAddressTestCase.test_decode_invalid_npi` | conservative | Unverified test runner configuration |
| life_number | `tests/test_elements.py::TypeOfAddressTestCase.test_unknown` | conservative | Unverified test runner configuration |
| life_orders | `tests/test_authenticated_client.py::TestAuthenticatedClientSyntax.test_place_order_input_1` | conservative | Unverified test runner configuration |
| life_orders | `tests/test_authenticated_client.py::TestAuthenticatedClientSyntax.test_place_order_input_4` | conservative | Unverified test runner configuration |
| life_orders | `tests/test_authenticated_client.py::TestAuthenticatedClientSyntax.test_place_order_input_5` | conservative | Unverified test runner configuration |
| life_representation | `tests/test_basic.py::test_easyrepr_preserves_relevant_attributes` | conservative | Unverified test runner configuration |
| life_results | `tests/test_adaptavist.py::TestAdaptavist.test_add_test_result_attachment` | conservative | Dynamic binding or patch |
| life_results | `tests/test_adaptavist.py::TestAdaptavist.test_add_test_script_attachment` | conservative | Dynamic binding or patch |
| life_results | `tests/test_adaptavist.py::TestAdaptavist.test_edit_test_script_status` | conservative | Dynamic binding or patch |
| life_results | `tests/test_adaptavist.py::TestAdaptavist.test_get_test_result_attachement` | conservative | Dynamic binding or patch |
| life_results | `tests/test_adaptavist.py::TestAdaptavist.test_get_test_script_attachment` | conservative | Dynamic binding or patch |
| life_tokens | `tests/test_tokenizer.py::TestForwardTokenizer.test_next_token` | conservative | Unmatched executable change |
| life_tokens | `tests/test_tokenizer.py::TestForwardTokenizer.test_reset_stream` | conservative | Unmatched executable change |
| life_toml | `tests/test_main.py::test_main_with_check_and_diff_options` | resolved | Resolved call path |
| life_walrus | `tests/main_test.py::test_complains_when_no_paths` | resolved | Resolved call path |
| life_weights | `tests/test_example.py::TestFairDistributor.test_validate_correct_data` | conservative | Unmatched executable change |

## Ranking alternatives that reduced affected counts

Rows are relative to semantic. The two panels are kept separate in the case IDs. The selected candidate uses the inherited relative order.

| Case | Ranking | Cut | Lost affected | Entrants |
| --- | --- | --- | --- | --- |
| humanize_private | evidence | unchanged/10 | `tests/test_number.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` (unaffected) |
| humanize_private | evidence | whole_head/10 | `tests/test_number.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` (unaffected) |
| humanize_private | priority | unchanged/10 | `tests/test_number.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` (unaffected) |
| humanize_private | priority | whole_head/10 | `tests/test_number.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` (unaffected) |
| humanize_private | ranking | unchanged/10 | `tests/test_number.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` (unaffected) |
| humanize_private | ranking | whole_head/10 | `tests/test_number.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` (unaffected) |
| life_feed | evidence | unchanged/1 | `tests/test_api_bugs.py::TestAPIBugs.test_missing_title` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | evidence | unchanged/10 | `tests/test_client.py::TestClient.test_search_results_offset` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | evidence | unchanged/3 | `tests/test_client.py::TestClient.test_invalid_id` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | evidence | unchanged/5 | `tests/test_client.py::TestClient.test_no_duplicates` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | evidence | whole_head/1 | `tests/test_api_bugs.py::TestAPIBugs.test_missing_title` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | evidence | whole_head/10 | `tests/test_client.py::TestClient.test_search_results_offset` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | evidence | whole_head/3 | `tests/test_client.py::TestClient.test_invalid_id` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | evidence | whole_head/5 | `tests/test_client.py::TestClient.test_no_duplicates` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | unchanged/1 | `tests/test_api_bugs.py::TestAPIBugs.test_missing_title` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | unchanged/10 | `tests/test_client.py::TestClient.test_search_results_offset` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | unchanged/3 | `tests/test_client.py::TestClient.test_invalid_id` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | unchanged/5 | `tests/test_client.py::TestClient.test_no_duplicates` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | whole_head/1 | `tests/test_api_bugs.py::TestAPIBugs.test_missing_title` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | whole_head/10 | `tests/test_client.py::TestClient.test_search_results_offset` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | whole_head/3 | `tests/test_client.py::TestClient.test_invalid_id` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | priority | whole_head/5 | `tests/test_client.py::TestClient.test_no_duplicates` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | unchanged/1 | `tests/test_api_bugs.py::TestAPIBugs.test_missing_title` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | unchanged/10 | `tests/test_client.py::TestClient.test_search_results_offset` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | unchanged/3 | `tests/test_client.py::TestClient.test_invalid_id` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | unchanged/5 | `tests/test_client.py::TestClient.test_no_duplicates` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | whole_head/1 | `tests/test_api_bugs.py::TestAPIBugs.test_missing_title` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | whole_head/10 | `tests/test_client.py::TestClient.test_search_results_offset` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | whole_head/3 | `tests/test_client.py::TestClient.test_invalid_id` | `tests/test_result.py::TestResult.test_eq` (unaffected) |
| life_feed | ranking | whole_head/5 | `tests/test_client.py::TestClient.test_no_duplicates` | `tests/test_result.py::TestResult.test_eq` (unaffected) |

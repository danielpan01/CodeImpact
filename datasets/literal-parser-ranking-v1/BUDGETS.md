# Exact fixed-budget picks and misses

Each row spends its budget within one projection on unchanged tests. Names are unique within each repository. The receipt gives their full stable IDs, scores and typed before/after evidence. The combined and conservative lists coincide throughout. The resolved-only list has zero picks, leaves all slots unused and misses every affected ID in the corresponding projection. Its precision is undefined. [First result](first-result.json) · [Source traces](../../docs/LITERAL_PARSER_RANKING.md)

## bibtexparser

### Full pair

29 draft affected, 57 unaffected and 1 uncertain. The analyzer selected 30 unchanged definitions. Direct edits selected separately: `test_blocks_not_starting_on_new_lines`.

| Slots | Picks, in order | Unnecessary picks | Uncertain picks | Unused | Classified precision | Recall |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | `test_comments` | None | None | 0 | 1/1 | 1/29 |
| 3 | `test_comments`, `test_entry`, `test_failed_block` | None | None | 0 | 3/3 | 3/29 |
| 5 | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings` | None | None | 0 | 5/5 | 5/29 |
| 10 | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings`, `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months` | None | None | 0 | 10/10 | 10/29 |

| Slots | Missed affected definitions |
| ---: | --- |
| 1 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |
| 3 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |
| 5 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |
| 10 | `test_long_string_months`, `test_short_string_months`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |

Uncertain across the complete list, including ranks beyond ten: selected `test_gbk`; unselected None.

### Block-start regex only

29 draft affected, 57 unaffected and 1 uncertain. The analyzer selected 30 unchanged definitions. Direct edits selected separately: None.

| Slots | Picks, in order | Unnecessary picks | Uncertain picks | Unused | Classified precision | Recall |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | `test_string_interpolation_middleware_interpolates_string` | None | None | 0 | 1/1 | 1/29 |
| 3 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months` | None | None | 0 | 3/3 | 3/29 |
| 5 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months` | None | None | 0 | 5/5 | 5/29 |
| 10 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months`, `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings` | None | None | 0 | 10/10 | 10/29 |

| Slots | Missed affected definitions |
| ---: | --- |
| 1 | `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months`, `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |
| 3 | `test_long_string_months`, `test_short_string_months`, `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |
| 5 | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |
| 10 | `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing`, `test_parse_empty_string`, `test_parse_string_key_val` |

Uncertain across the complete list, including ranks beyond ten: selected `test_gbk`; unselected None.

### Raw-entry slice only

26 draft affected, 60 unaffected and 1 uncertain. The analyzer selected 30 unchanged definitions. Direct edits selected separately: None.

| Slots | Picks, in order | Unnecessary picks | Uncertain picks | Unused | Classified precision | Recall |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | `test_string_interpolation_middleware_interpolates_string` | None | None | 0 | 1/1 | 1/26 |
| 3 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months` | None | None | 0 | 3/3 | 3/26 |
| 5 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months` | None | None | 0 | 5/5 | 5/26 |
| 10 | `test_string_interpolation_middleware_interpolates_string`, `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months`, `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings` | `test_handles_duplicate_strings` | None | 0 | 9/10 | 9/26 |

| Slots | Missed affected definitions |
| ---: | --- |
| 1 | `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months`, `test_long_string_months`, `test_short_string_months`, `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing` |
| 3 | `test_long_string_months`, `test_short_string_months`, `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing` |
| 5 | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing` |
| 10 | `test_preamble`, `test_strings`, `test_entry_type`, `test_entry_with_concatenated_field`, `test_entry_with_space_before_bracket`, `test_entry_without_fields`, `test_field_enclosings`, `test_field_value`, `test_multiple_identical_field_keys`, `test_trailing_comma`, `test_explicit_comment_parsing`, `test_implicit_comment_eof`, `test_implicit_comment_on_block_end_line`, `test_implicit_comment_start_of_file`, `test_multiline_implicit_comment`, `test_faulty_block_parsing`, `test_preamble_parsing` |

Uncertain across the complete list, including ranks beyond ten: selected `test_gbk`; unselected None.

### Companion test edit only

0 draft affected, 87 unaffected and 0 uncertain. The analyzer selected 7 unchanged definitions. Direct edits selected separately: `test_blocks_not_starting_on_new_lines`.

| Slots | Picks, in order | Unnecessary picks | Uncertain picks | Unused | Classified precision | Recall |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | `test_comments` | `test_comments` | None | 0 | 0/1 | Undefined (0/0) |
| 3 | `test_comments`, `test_entry`, `test_failed_block` | `test_comments`, `test_entry`, `test_failed_block` | None | 0 | 0/3 | Undefined (0/0) |
| 5 | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings` | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings` | None | 0 | 0/5 | Undefined (0/0) |
| 10 | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings` | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings`, `test_preamble`, `test_strings` | None | 3 | 0/7 | Undefined (0/0) |

| Slots | Missed affected definitions |
| ---: | --- |
| 1 | None |
| 3 | None |
| 5 | None |
| 10 | None |

Uncertain across the complete list, including ranks beyond ten: selected None; unselected None.

## iniconfig

### Full pair

12 draft affected, 7 unaffected and 4 uncertain. The analyzer selected 23 unchanged definitions. Direct edits selected separately: None.

| Slots | Picks, in order | Unnecessary picks | Uncertain picks | Unused | Classified precision | Recall |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | `test_ParseError` | `test_ParseError` | None | 0 | 0/1 | 0/12 |
| 3 | `test_ParseError`, `test_api_import`, `test_config_contains` | `test_ParseError`, `test_api_import` | None | 0 | 1/3 | 1/12 |
| 5 | `test_ParseError`, `test_api_import`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section` | `test_ParseError`, `test_api_import`, `test_continuation_cant_be_after_section` | None | 0 | 2/5 | 2/12 |
| 10 | `test_ParseError`, `test_api_import`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token`, `test_error_on_weird_lines`, `test_example_pypirc`, `test_iniconfig_duplicate_key_fails`, `test_iniconfig_from_file` | `test_ParseError`, `test_api_import`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token` | `test_error_on_weird_lines`, `test_iniconfig_duplicate_key_fails`, `test_iniconfig_from_file` | 0 | 3/7 | 3/12 |

| Slots | Missed affected definitions |
| ---: | --- |
| 1 | `test_config_contains`, `test_config_iter`, `test_example_pypirc`, `test_iniconfig_get_convert`, `test_iniconfig_get_missing`, `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |
| 3 | `test_config_iter`, `test_example_pypirc`, `test_iniconfig_get_convert`, `test_iniconfig_get_missing`, `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |
| 5 | `test_example_pypirc`, `test_iniconfig_get_convert`, `test_iniconfig_get_missing`, `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |
| 10 | `test_iniconfig_get_convert`, `test_iniconfig_get_missing`, `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |

Uncertain across the complete list, including ranks beyond ten: selected `test_error_on_weird_lines`, `test_iniconfig_duplicate_key_fails`, `test_iniconfig_from_file`, `test_iniconfig_section_first`; unselected None.

### Delimiter handling only

12 draft affected, 7 unaffected and 4 uncertain. The analyzer selected 19 unchanged definitions. Direct edits selected separately: None.

| Slots | Picks, in order | Unnecessary picks | Uncertain picks | Unused | Classified precision | Recall |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | `test_ParseError` | `test_ParseError` | None | 0 | 0/1 | 0/12 |
| 3 | `test_ParseError`, `test_config_contains`, `test_config_iter` | `test_ParseError` | None | 0 | 2/3 | 2/12 |
| 5 | `test_ParseError`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token` | `test_ParseError`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token` | None | 0 | 2/5 | 2/12 |
| 10 | `test_ParseError`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token`, `test_error_on_weird_lines`, `test_example_pypirc`, `test_iniconfig_from_file`, `test_iniconfig_get_convert`, `test_iniconfig_get_missing` | `test_ParseError`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token` | `test_error_on_weird_lines`, `test_iniconfig_from_file` | 0 | 5/8 | 5/12 |

| Slots | Missed affected definitions |
| ---: | --- |
| 1 | `test_config_contains`, `test_config_iter`, `test_example_pypirc`, `test_iniconfig_get_convert`, `test_iniconfig_get_missing`, `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |
| 3 | `test_example_pypirc`, `test_iniconfig_get_convert`, `test_iniconfig_get_missing`, `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |
| 5 | `test_example_pypirc`, `test_iniconfig_get_convert`, `test_iniconfig_get_missing`, `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |
| 10 | `test_iniconfig_lineof`, `test_iter_file_order`, `test_missing_section`, `test_section_get`, `test_section_getitem`, `test_section_iter`, `test_tokenize` |

Uncertain across the complete list, including ranks beyond ten: selected `test_error_on_weird_lines`, `test_iniconfig_from_file`; unselected `test_iniconfig_duplicate_key_fails`, `test_iniconfig_section_first`.

### Companion test edit only

1 draft affected, 22 unaffected and 0 uncertain. The analyzer selected 23 unchanged definitions. Direct edits selected separately: None.

| Slots | Picks, in order | Unnecessary picks | Uncertain picks | Unused | Classified precision | Recall |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | `test_ParseError` | `test_ParseError` | None | 0 | 0/1 | 0/1 |
| 3 | `test_ParseError`, `test_api_import`, `test_config_contains` | `test_ParseError`, `test_api_import`, `test_config_contains` | None | 0 | 0/3 | 0/1 |
| 5 | `test_ParseError`, `test_api_import`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section` | `test_ParseError`, `test_api_import`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section` | None | 0 | 0/5 | 0/1 |
| 10 | `test_ParseError`, `test_api_import`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token`, `test_error_on_weird_lines`, `test_example_pypirc`, `test_iniconfig_duplicate_key_fails`, `test_iniconfig_from_file` | `test_ParseError`, `test_api_import`, `test_config_contains`, `test_config_iter`, `test_continuation_cant_be_after_section`, `test_continuation_needs_perceeding_token`, `test_error_on_weird_lines`, `test_example_pypirc`, `test_iniconfig_duplicate_key_fails`, `test_iniconfig_from_file` | None | 0 | 0/10 | 0/1 |

| Slots | Missed affected definitions |
| ---: | --- |
| 1 | `test_tokenize` |
| 3 | `test_tokenize` |
| 5 | `test_tokenize` |
| 10 | `test_tokenize` |

Uncertain across the complete list, including ranks beyond ten: selected None; unselected None.

# Eager sqlparse callers at fixed budgets

The registration and eager engines use the same [frozen source drafts](../split-registration-v1/review.json). Independent review is pending. Each ordered list gives the exact test IDs. At budget K, take its first K entries or the whole list if it is shorter. To get every missed affected ID, combine the **always missed** list with the **additional misses** by position in that ordered list. A miss here means outside the budget, even if the test has a lower-ranked recommendation. [Full ID arrays, scores and evidence](successor.json)

The whole-head view includes the added test wherever present. The reviewed-unchanged view filters to the 25 unchanged definitions with draft labels before ranking. Each scope has 247 unreviewed definitions. Unreviewed and uncertain picks spend slots and contribute no precision or recall labels. Recall uses all affected definitions in the stated view. “Both” means both engines have identical picks, misses and metrics.

## Full upstream change

### Whole head · Successor

1. `tests/test_split.py::test_split_go` (affected)
2. `tests/test_split.py::test_split_casewhen` (affected)
3. `tests/test_split.py::test_split_encoding_parsestream` (affected)
4. `tests/test_split.py::test_split_ignores_empty_newlines` (affected)
5. `tests/test_split.py::test_split_quotes_with_new_line` (affected)
6. `tests/test_split.py::test_split_simple` (affected)
7. `tests/test_split.py::test_split_stream` (affected)
8. `tests/test_split.py::test_split_unicode_parsestream` (affected)
9. `tests/test_parse.py::test_parse_tokenize` (unreviewed)
10. `tests/test_regressions.py::test_issue13` (unreviewed)

**Always missed**

- `tests/test_split.py::test_split_backslash`
- `tests/test_split.py::test_split_comment_end_of_line`
- `tests/test_split.py::test_split_comment_with_umlaut`
- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_strip_semicolon`
- `tests/test_tokenize.py::test_tokenize_simple`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–8 | 0 | 0 | 0 | 1/1 | 1/18 |
| 3 | 1–3 | 4–8 | 0 | 0 | 0 | 3/3 | 3/18 |
| 5 | 1–5 | 6–8 | 0 | 0 | 0 | 5/5 | 5/18 |
| 10 | 1–10 | None | 0 | 2 | 0 | 8/8 | 8/18 |

### Whole head · Predecessor

1. `tests/test_split.py::test_split_go` (affected)
2. `tests/test_split.py::test_split_encoding_parsestream` (affected)
3. `tests/test_split.py::test_split_stream` (affected)
4. `tests/test_split.py::test_split_unicode_parsestream` (affected)
5. `tests/test_tokenize.py::test_tokenize_simple` (affected)
6. `tests/test_parse.py::test_2d_array_index` (unreviewed)
7. `tests/test_parse.py::test_aliased_array_index` (unreviewed)
8. `tests/test_parse.py::test_array_index_function_result` (unreviewed)
9. `tests/test_parse.py::test_array_literal` (unreviewed)
10. `tests/test_parse.py::test_configurable_keywords` (unreviewed)

**Always missed**

- `tests/test_split.py::test_split_backslash`
- `tests/test_split.py::test_split_casewhen`
- `tests/test_split.py::test_split_comment_end_of_line`
- `tests/test_split.py::test_split_comment_with_umlaut`
- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_ignores_empty_newlines`
- `tests/test_split.py::test_split_quotes_with_new_line`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_simple`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–5 | 0 | 0 | 0 | 1/1 | 1/18 |
| 3 | 1–3 | 4–5 | 0 | 0 | 0 | 3/3 | 3/18 |
| 5 | 1–5 | None | 0 | 0 | 0 | 5/5 | 5/18 |
| 10 | 1–10 | None | 0 | 5 | 0 | 5/5 | 5/18 |

### Reviewed unchanged tests · Successor

1. `tests/test_split.py::test_split_casewhen` (affected)
2. `tests/test_split.py::test_split_encoding_parsestream` (affected)
3. `tests/test_split.py::test_split_ignores_empty_newlines` (affected)
4. `tests/test_split.py::test_split_quotes_with_new_line` (affected)
5. `tests/test_split.py::test_split_simple` (affected)
6. `tests/test_split.py::test_split_stream` (affected)
7. `tests/test_split.py::test_split_unicode_parsestream` (affected)
8. `tests/test_split.py::test_split_backslash` (affected)
9. `tests/test_split.py::test_split_comment_end_of_line` (affected)
10. `tests/test_split.py::test_split_comment_with_umlaut` (affected)

**Always missed**

- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_strip_semicolon`
- `tests/test_tokenize.py::test_tokenize_simple`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–10 | 0 | 0 | 0 | 1/1 | 1/17 |
| 3 | 1–3 | 4–10 | 0 | 0 | 0 | 3/3 | 3/17 |
| 5 | 1–5 | 6–10 | 0 | 0 | 0 | 5/5 | 5/17 |
| 10 | 1–10 | None | 0 | 0 | 0 | 10/10 | 10/17 |

### Reviewed unchanged tests · Predecessor

1. `tests/test_split.py::test_split_encoding_parsestream` (affected)
2. `tests/test_split.py::test_split_stream` (affected)
3. `tests/test_split.py::test_split_unicode_parsestream` (affected)
4. `tests/test_tokenize.py::test_tokenize_simple` (affected)
5. `tests/test_tokenize.py::test_token_flatten` (unaffected)
6. `tests/test_split.py::test_split_backslash` (affected)
7. `tests/test_split.py::test_split_begintag` (uncertain)
8. `tests/test_split.py::test_split_begintag_2` (uncertain)
9. `tests/test_split.py::test_split_casewhen` (affected)
10. `tests/test_split.py::test_split_casewhen_procedure` (uncertain)

**Always missed**

- `tests/test_split.py::test_split_comment_end_of_line`
- `tests/test_split.py::test_split_comment_with_umlaut`
- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_ignores_empty_newlines`
- `tests/test_split.py::test_split_quotes_with_new_line`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_simple`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–4, 6, 9 | 0 | 0 | 0 | 1/1 | 1/17 |
| 3 | 1–3 | 4, 6, 9 | 0 | 0 | 0 | 3/3 | 3/17 |
| 5 | 1–5 | 6, 9 | 0 | 0 | 0 | 4/5 | 4/17 |
| 10 | 1–10 | None | 3 | 0 | 0 | 6/7 | 6/17 |

## Splitter-only projection

### Whole head · Successor

1. `tests/test_split.py::test_split_casewhen` (affected)
2. `tests/test_split.py::test_split_encoding_parsestream` (affected)
3. `tests/test_split.py::test_split_ignores_empty_newlines` (affected)
4. `tests/test_split.py::test_split_quotes_with_new_line` (affected)
5. `tests/test_split.py::test_split_simple` (affected)
6. `tests/test_split.py::test_split_stream` (affected)
7. `tests/test_split.py::test_split_unicode_parsestream` (affected)
8. `tests/test_parse.py::test_parse_tokenize` (unreviewed)
9. `tests/test_regressions.py::test_issue13` (unreviewed)
10. `tests/test_split.py::test_split_backslash` (affected)

**Always missed**

- `tests/test_split.py::test_split_comment_end_of_line`
- `tests/test_split.py::test_split_comment_with_umlaut`
- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–7, 10 | 0 | 0 | 0 | 1/1 | 1/16 |
| 3 | 1–3 | 4–7, 10 | 0 | 0 | 0 | 3/3 | 3/16 |
| 5 | 1–5 | 6–7, 10 | 0 | 0 | 0 | 5/5 | 5/16 |
| 10 | 1–10 | None | 0 | 2 | 0 | 8/8 | 8/16 |

### Whole head · Predecessor

1. `tests/test_split.py::test_split_encoding_parsestream` (affected)
2. `tests/test_split.py::test_split_stream` (affected)
3. `tests/test_split.py::test_split_unicode_parsestream` (affected)
4. `tests/test_cli.py::test_cli_main_empty` (unreviewed)
5. `tests/test_cli.py::test_encoding` (unreviewed)
6. `tests/test_cli.py::test_encoding_output_file` (unreviewed)
7. `tests/test_cli.py::test_encoding_stdin` (unreviewed)
8. `tests/test_cli.py::test_encoding_stdout` (unreviewed)
9. `tests/test_cli.py::test_invalid_args` (unreviewed)
10. `tests/test_cli.py::test_invalid_choice` (unreviewed)

**Always missed**

- `tests/test_split.py::test_split_backslash`
- `tests/test_split.py::test_split_casewhen`
- `tests/test_split.py::test_split_comment_end_of_line`
- `tests/test_split.py::test_split_comment_with_umlaut`
- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_ignores_empty_newlines`
- `tests/test_split.py::test_split_quotes_with_new_line`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_simple`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–3 | 0 | 0 | 0 | 1/1 | 1/16 |
| 3 | 1–3 | None | 0 | 0 | 0 | 3/3 | 3/16 |
| 5 | 1–5 | None | 0 | 2 | 0 | 3/3 | 3/16 |
| 10 | 1–10 | None | 0 | 7 | 0 | 3/3 | 3/16 |

### Reviewed unchanged tests · Successor

1. `tests/test_split.py::test_split_casewhen` (affected)
2. `tests/test_split.py::test_split_encoding_parsestream` (affected)
3. `tests/test_split.py::test_split_ignores_empty_newlines` (affected)
4. `tests/test_split.py::test_split_quotes_with_new_line` (affected)
5. `tests/test_split.py::test_split_simple` (affected)
6. `tests/test_split.py::test_split_stream` (affected)
7. `tests/test_split.py::test_split_unicode_parsestream` (affected)
8. `tests/test_split.py::test_split_backslash` (affected)
9. `tests/test_split.py::test_split_comment_end_of_line` (affected)
10. `tests/test_split.py::test_split_comment_with_umlaut` (affected)

**Always missed**

- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–10 | 0 | 0 | 0 | 1/1 | 1/16 |
| 3 | 1–3 | 4–10 | 0 | 0 | 0 | 3/3 | 3/16 |
| 5 | 1–5 | 6–10 | 0 | 0 | 0 | 5/5 | 5/16 |
| 10 | 1–10 | None | 0 | 0 | 0 | 10/10 | 10/16 |

### Reviewed unchanged tests · Predecessor

1. `tests/test_split.py::test_split_encoding_parsestream` (affected)
2. `tests/test_split.py::test_split_stream` (affected)
3. `tests/test_split.py::test_split_unicode_parsestream` (affected)
4. `tests/test_split.py::test_split_backslash` (affected)
5. `tests/test_split.py::test_split_begintag` (uncertain)
6. `tests/test_split.py::test_split_begintag_2` (uncertain)
7. `tests/test_split.py::test_split_casewhen` (affected)
8. `tests/test_split.py::test_split_casewhen_procedure` (uncertain)
9. `tests/test_split.py::test_split_comment_end_of_line` (affected)
10. `tests/test_split.py::test_split_comment_with_umlaut` (affected)

**Always missed**

- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_ignores_empty_newlines`
- `tests/test_split.py::test_split_quotes_with_new_line`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_simple`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–4, 7, 9–10 | 0 | 0 | 0 | 1/1 | 1/16 |
| 3 | 1–3 | 4, 7, 9–10 | 0 | 0 | 0 | 3/3 | 3/16 |
| 5 | 1–5 | 7, 9–10 | 1 | 0 | 0 | 4/4 | 4/16 |
| 10 | 1–10 | None | 3 | 0 | 0 | 7/7 | 7/16 |

## Lexer-only projection

### Whole head · Successor

1. `tests/test_parse.py::test_parse_tokenize` (unreviewed)
2. `tests/test_regressions.py::test_issue13` (unreviewed)
3. `tests/test_split.py::test_split_backslash` (affected)
4. `tests/test_split.py::test_split_casewhen` (affected)
5. `tests/test_split.py::test_split_comment_end_of_line` (affected)
6. `tests/test_split.py::test_split_comment_with_umlaut` (affected)
7. `tests/test_split.py::test_split_encoding_parsestream` (affected)
8. `tests/test_split.py::test_split_ignores_empty_newlines` (affected)
9. `tests/test_split.py::test_split_quotes_with_new_line` (affected)
10. `tests/test_split.py::test_split_simple` (affected)

**Always missed**

- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_stream`
- `tests/test_split.py::test_split_strip_semicolon`
- `tests/test_split.py::test_split_unicode_parsestream`
- `tests/test_tokenize.py::test_tokenize_simple`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 3–10 | 0 | 1 | 0 | undefined (0/0) | 0/17 |
| 3 | 1–3 | 4–10 | 0 | 2 | 0 | 1/1 | 1/17 |
| 5 | 1–5 | 6–10 | 0 | 2 | 0 | 3/3 | 3/17 |
| 10 | 1–10 | None | 0 | 2 | 0 | 8/8 | 8/17 |

### Whole head · Predecessor

1. `tests/test_split.py::test_split_encoding_parsestream` (affected)
2. `tests/test_split.py::test_split_stream` (affected)
3. `tests/test_split.py::test_split_unicode_parsestream` (affected)
4. `tests/test_tokenize.py::test_tokenize_simple` (affected)
5. `tests/test_parse.py::test_2d_array_index` (unreviewed)
6. `tests/test_parse.py::test_aliased_array_index` (unreviewed)
7. `tests/test_parse.py::test_array_index_function_result` (unreviewed)
8. `tests/test_parse.py::test_array_literal` (unreviewed)
9. `tests/test_parse.py::test_configurable_keywords` (unreviewed)
10. `tests/test_parse.py::test_configurable_regex` (unreviewed)

**Always missed**

- `tests/test_split.py::test_split_backslash`
- `tests/test_split.py::test_split_casewhen`
- `tests/test_split.py::test_split_comment_end_of_line`
- `tests/test_split.py::test_split_comment_with_umlaut`
- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_ignores_empty_newlines`
- `tests/test_split.py::test_split_quotes_with_new_line`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_simple`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–4 | 0 | 0 | 0 | 1/1 | 1/17 |
| 3 | 1–3 | 4 | 0 | 0 | 0 | 3/3 | 3/17 |
| 5 | 1–5 | None | 0 | 1 | 0 | 4/4 | 4/17 |
| 10 | 1–10 | None | 0 | 6 | 0 | 4/4 | 4/17 |

### Reviewed unchanged tests · Successor

1. `tests/test_split.py::test_split_backslash` (affected)
2. `tests/test_split.py::test_split_casewhen` (affected)
3. `tests/test_split.py::test_split_comment_end_of_line` (affected)
4. `tests/test_split.py::test_split_comment_with_umlaut` (affected)
5. `tests/test_split.py::test_split_encoding_parsestream` (affected)
6. `tests/test_split.py::test_split_ignores_empty_newlines` (affected)
7. `tests/test_split.py::test_split_quotes_with_new_line` (affected)
8. `tests/test_split.py::test_split_simple` (affected)
9. `tests/test_split.py::test_split_stream` (affected)
10. `tests/test_split.py::test_split_unicode_parsestream` (affected)

**Always missed**

- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_strip_semicolon`
- `tests/test_tokenize.py::test_tokenize_simple`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–10 | 0 | 0 | 0 | 1/1 | 1/17 |
| 3 | 1–3 | 4–10 | 0 | 0 | 0 | 3/3 | 3/17 |
| 5 | 1–5 | 6–10 | 0 | 0 | 0 | 5/5 | 5/17 |
| 10 | 1–10 | None | 0 | 0 | 0 | 10/10 | 10/17 |

### Reviewed unchanged tests · Predecessor

1. `tests/test_split.py::test_split_encoding_parsestream` (affected)
2. `tests/test_split.py::test_split_stream` (affected)
3. `tests/test_split.py::test_split_unicode_parsestream` (affected)
4. `tests/test_tokenize.py::test_tokenize_simple` (affected)
5. `tests/test_tokenize.py::test_token_flatten` (unaffected)
6. `tests/test_split.py::test_split_backslash` (affected)
7. `tests/test_split.py::test_split_begintag` (uncertain)
8. `tests/test_split.py::test_split_begintag_2` (uncertain)
9. `tests/test_split.py::test_split_casewhen` (affected)
10. `tests/test_split.py::test_split_casewhen_procedure` (uncertain)

**Always missed**

- `tests/test_split.py::test_split_comment_end_of_line`
- `tests/test_split.py::test_split_comment_with_umlaut`
- `tests/test_split.py::test_split_cursor_declare`
- `tests/test_split.py::test_split_dashcomments_eol`
- `tests/test_split.py::test_split_dropif`
- `tests/test_split.py::test_split_if_function`
- `tests/test_split.py::test_split_ignores_empty_newlines`
- `tests/test_split.py::test_split_quotes_with_new_line`
- `tests/test_split.py::test_split_semicolon`
- `tests/test_split.py::test_split_simple`
- `tests/test_split.py::test_split_strip_semicolon`

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | 2–4, 6, 9 | 0 | 0 | 0 | 1/1 | 1/17 |
| 3 | 1–3 | 4, 6, 9 | 0 | 0 | 0 | 3/3 | 3/17 |
| 5 | 1–5 | 6, 9 | 0 | 0 | 0 | 4/5 | 4/17 |
| 10 | 1–10 | None | 3 | 0 | 0 | 6/7 | 6/17 |

## Companion-test-only projection

### Whole head · Both

1. `tests/test_split.py::test_split_go` (affected)

**Always missed**

None.

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | 1 | None | 0 | 0 | 0 | 1/1 | 1/1 |
| 3 | 1 | None | 0 | 0 | 2 | 1/1 | 1/1 |
| 5 | 1 | None | 0 | 0 | 4 | 1/1 | 1/1 |
| 10 | 1 | None | 0 | 0 | 9 | 1/1 | 1/1 |

### Reviewed unchanged tests · Both

No picks.

**Always missed**

None.

| K | Positions picked | Additional misses by position | Uncertain picks | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 1 | None | None | 0 | 0 | 1 | undefined (0/0) | undefined (0/0) |
| 3 | None | None | 0 | 0 | 3 | undefined (0/0) | undefined (0/0) |
| 5 | None | None | 0 | 0 | 5 | undefined (0/0) | undefined (0/0) |
| 10 | None | None | 0 | 0 | 10 | undefined (0/0) | undefined (0/0) |

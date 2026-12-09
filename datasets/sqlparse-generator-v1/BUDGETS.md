# Exact budget results

Whole-head ranking spends slots on every recommended definition, including direct edits and unreviewed tests. Precision uses only classified picks. Recall uses all reviewed affected definitions present in that head. The second ranking spends slots only among reviewed unchanged tests and uses its own affected denominator. Empty denominators are listed as undefined. A dash means an empty list. The machine-readable receipt includes typed witnesses for every pick. [First result](first-result.json)

## Upstream full change

### Whole head

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_split.py::test_split_go`
2. `tests/test_split.py::test_split_backslash`
3. `tests/test_split.py::test_split_begintag`
4. `tests/test_split.py::test_split_begintag_2`
5. `tests/test_split.py::test_split_casewhen`
6. `tests/test_split.py::test_split_casewhen_procedure`
7. `tests/test_split.py::test_split_comment_end_of_line`
8. `tests/test_split.py::test_split_comment_with_umlaut`
9. `tests/test_split.py::test_split_create_function`
10. `tests/test_split.py::test_split_cursor_declare`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 0 | 0 | 1/1 | 1/5 |
| 3 | 1–3 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 2 | 0 | 1/1 | 1/5 |
| 5 | 1–5 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 4 | 0 | 1/1 | 1/5 |
| 10 | 1–10 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 9 | 0 | 1/1 | 1/5 |

### Reviewed unchanged tests

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_split.py::test_split_encoding_parsestream`
2. `tests/test_split.py::test_split_stream`
3. `tests/test_split.py::test_split_unicode_parsestream`
4. `tests/test_tokenize.py::test_token_flatten`
5. `tests/test_tokenize.py::test_tokenize_simple`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 0 | 0 | 1/1 | 1/4 |
| 3 | 1–3 | `test_tokenize_simple` | 0 | 0 | 3/3 | 3/4 |
| 5 | 1–5 | — | 0 | 0 | 4/5 | 4/4 |
| 10 | 1–5 | — | 0 | 5 | 4/5 | 4/4 |

## Synthetic splitter-only projection

### Whole head

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_cli.py::test_cli_main_empty`
2. `tests/test_cli.py::test_encoding`
3. `tests/test_cli.py::test_encoding_output_file`
4. `tests/test_cli.py::test_encoding_stdin`
5. `tests/test_cli.py::test_encoding_stdout`
6. `tests/test_cli.py::test_invalid_args`
7. `tests/test_cli.py::test_invalid_choice`
8. `tests/test_cli.py::test_invalid_infile`
9. `tests/test_cli.py::test_invalid_outfile`
10. `tests/test_cli.py::test_main_help`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream` | 1 | 0 | undefined | 0/3 |
| 3 | 1–3 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream` | 3 | 0 | undefined | 0/3 |
| 5 | 1–5 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream` | 5 | 0 | undefined | 0/3 |
| 10 | 1–10 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream` | 10 | 0 | undefined | 0/3 |

### Reviewed unchanged tests

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_split.py::test_split_encoding_parsestream`
2. `tests/test_split.py::test_split_stream`
3. `tests/test_split.py::test_split_unicode_parsestream`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | `test_split_stream`, `test_split_unicode_parsestream` | 0 | 0 | 1/1 | 1/3 |
| 3 | 1–3 | — | 0 | 0 | 3/3 | 3/3 |
| 5 | 1–3 | — | 0 | 2 | 3/3 | 3/3 |
| 10 | 1–3 | — | 0 | 7 | 3/3 | 3/3 |

## Synthetic lexer-only projection

### Whole head

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_parse.py::test_2d_array_index`
2. `tests/test_parse.py::test_aliased_array_index`
3. `tests/test_parse.py::test_array_index_function_result`
4. `tests/test_parse.py::test_array_literal`
5. `tests/test_parse.py::test_configurable_keywords`
6. `tests/test_parse.py::test_configurable_regex`
7. `tests/test_parse.py::test_dbldollar_as_literal`
8. `tests/test_parse.py::test_double_precision_is_builtin`
9. `tests/test_parse.py::test_double_quotes_are_identifiers`
10. `tests/test_parse.py::test_from_subquery`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 1 | 0 | undefined | 0/4 |
| 3 | 1–3 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 3 | 0 | undefined | 0/4 |
| 5 | 1–5 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 5 | 0 | undefined | 0/4 |
| 10 | 1–10 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 10 | 0 | undefined | 0/4 |

### Reviewed unchanged tests

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_tokenize.py::test_token_flatten`
2. `tests/test_tokenize.py::test_tokenize_simple`
3. `tests/test_split.py::test_split_encoding_parsestream`
4. `tests/test_split.py::test_split_stream`
5. `tests/test_split.py::test_split_unicode_parsestream`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`, `test_tokenize_simple` | 0 | 0 | 0/1 | 0/4 |
| 3 | 1–3 | `test_split_stream`, `test_split_unicode_parsestream` | 0 | 0 | 2/3 | 2/4 |
| 5 | 1–5 | — | 0 | 0 | 4/5 | 4/4 |
| 10 | 1–5 | — | 0 | 5 | 4/5 | 4/4 |

## Synthetic companion-only projection

### Whole head

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_split.py::test_split_go`
2. `tests/test_split.py::test_split_backslash`
3. `tests/test_split.py::test_split_begintag`
4. `tests/test_split.py::test_split_begintag_2`
5. `tests/test_split.py::test_split_casewhen`
6. `tests/test_split.py::test_split_casewhen_procedure`
7. `tests/test_split.py::test_split_comment_end_of_line`
8. `tests/test_split.py::test_split_comment_with_umlaut`
9. `tests/test_split.py::test_split_create_function`
10. `tests/test_split.py::test_split_cursor_declare`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | — | 0 | 0 | 1/1 | 1/1 |
| 3 | 1–3 | — | 2 | 0 | 1/1 | 1/1 |
| 5 | 1–5 | — | 4 | 0 | 1/1 | 1/1 |
| 10 | 1–10 | — | 9 | 0 | 1/1 | 1/1 |

### Reviewed unchanged tests

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_split.py::test_split_encoding_parsestream`
2. `tests/test_split.py::test_split_stream`
3. `tests/test_split.py::test_split_unicode_parsestream`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | — | 0 | 0 | 0/1 | undefined |
| 3 | 1–3 | — | 0 | 0 | 0/3 | undefined |
| 5 | 1–3 | — | 0 | 2 | 0/3 | undefined |
| 10 | 1–3 | — | 0 | 7 | 0/3 | undefined |

## Authored control

### Whole head

The picks column gives the ordered prefix of the list below. Each test name in the table maps to its unique full ID in the list or in the frozen review.

1. `tests/test_reader.py::test_close`
2. `tests/test_reader.py::test_consume`

| Budget | Picks (positions) | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | 1 | `test_consume` | 0 | 0 | 0/1 | 0/1 |
| 3 | 1–2 | — | 0 | 1 | 1/2 | 1/1 |
| 5 | 1–2 | — | 0 | 3 | 1/2 | 1/1 |
| 10 | 1–2 | — | 0 | 8 | 1/2 | 1/1 |

# Picks and misses at fixed test budgets

Each list gives the exact order. A budget spends its slots from the top of that list. The whole-head list includes every recommended definition. The reviewed-unchanged list restricts both the candidates and recall denominator to the frozen reviewed unchanged tests. Only classified picks enter precision. The 267 unreviewed definitions in each scope supply no accuracy labels. The source review assigned no uncertain labels within the reviewed subset. [Predecessor tables](../sqlparse-generator-v1/BUDGETS.md) · [Typed witnesses and machine-readable results](successor.json)

## Full upstream change

### Whole head

1. `tests/test_split.py::test_split_go` (affected)
2. `tests/test_split.py::test_split_encoding_parsestream` (affected)
3. `tests/test_split.py::test_split_stream` (affected)
4. `tests/test_split.py::test_split_unicode_parsestream` (affected)
5. `tests/test_split.py::test_split_backslash` (unreviewed)
6. `tests/test_split.py::test_split_begintag` (unreviewed)
7. `tests/test_split.py::test_split_begintag_2` (unreviewed)
8. `tests/test_split.py::test_split_casewhen` (unreviewed)
9. `tests/test_split.py::test_split_casewhen_procedure` (unreviewed)
10. `tests/test_split.py::test_split_comment_end_of_line` (unreviewed)

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | `tests/test_split.py::test_split_encoding_parsestream`, `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 0 | 0 | 1/1 | 1/5 |
| 3 | 1–3 | `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 0 | 0 | 3/3 | 3/5 |
| 5 | 1–5 | `tests/test_tokenize.py::test_tokenize_simple` | 1 | 0 | 4/4 | 4/5 |
| 10 | 1–10 | `tests/test_tokenize.py::test_tokenize_simple` | 6 | 0 | 4/4 | 4/5 |

### Reviewed unchanged tests

1. `tests/test_split.py::test_split_encoding_parsestream` (affected)
2. `tests/test_split.py::test_split_stream` (affected)
3. `tests/test_split.py::test_split_unicode_parsestream` (affected)
4. `tests/test_tokenize.py::test_token_flatten` (unaffected)
5. `tests/test_tokenize.py::test_tokenize_simple` (affected)

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 0 | 0 | 1/1 | 1/4 |
| 3 | 1–3 | `tests/test_tokenize.py::test_tokenize_simple` | 0 | 0 | 3/3 | 3/4 |
| 5 | 1–5 | None | 0 | 0 | 4/5 | 4/4 |
| 10 | 1–5 | None | 0 | 5 | 4/5 | 4/4 |

## Splitter-only projection

### Whole head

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

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream` | 0 | 0 | 1/1 | 1/3 |
| 3 | 1–3 | None | 0 | 0 | 3/3 | 3/3 |
| 5 | 1–5 | None | 2 | 0 | 3/3 | 3/3 |
| 10 | 1–10 | None | 7 | 0 | 3/3 | 3/3 |

### Reviewed unchanged tests

1. `tests/test_split.py::test_split_encoding_parsestream` (affected)
2. `tests/test_split.py::test_split_stream` (affected)
3. `tests/test_split.py::test_split_unicode_parsestream` (affected)

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream` | 0 | 0 | 1/1 | 1/3 |
| 3 | 1–3 | None | 0 | 0 | 3/3 | 3/3 |
| 5 | 1–3 | None | 0 | 2 | 3/3 | 3/3 |
| 10 | 1–3 | None | 0 | 7 | 3/3 | 3/3 |

## Lexer-only projection

### Whole head

1. `tests/test_parse.py::test_2d_array_index` (unreviewed)
2. `tests/test_parse.py::test_aliased_array_index` (unreviewed)
3. `tests/test_parse.py::test_array_index_function_result` (unreviewed)
4. `tests/test_parse.py::test_array_literal` (unreviewed)
5. `tests/test_parse.py::test_configurable_keywords` (unreviewed)
6. `tests/test_parse.py::test_configurable_regex` (unreviewed)
7. `tests/test_parse.py::test_dbldollar_as_literal` (unreviewed)
8. `tests/test_parse.py::test_double_precision_is_builtin` (unreviewed)
9. `tests/test_parse.py::test_double_quotes_are_identifiers` (unreviewed)
10. `tests/test_parse.py::test_from_subquery` (unreviewed)

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | `tests/test_split.py::test_split_encoding_parsestream`, `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 1 | 0 | undefined (0/0) | 0/4 |
| 3 | 1–3 | `tests/test_split.py::test_split_encoding_parsestream`, `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 3 | 0 | undefined (0/0) | 0/4 |
| 5 | 1–5 | `tests/test_split.py::test_split_encoding_parsestream`, `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 5 | 0 | undefined (0/0) | 0/4 |
| 10 | 1–10 | `tests/test_split.py::test_split_encoding_parsestream`, `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 10 | 0 | undefined (0/0) | 0/4 |

### Reviewed unchanged tests

1. `tests/test_tokenize.py::test_token_flatten` (unaffected)
2. `tests/test_tokenize.py::test_tokenize_simple` (affected)
3. `tests/test_split.py::test_split_encoding_parsestream` (affected)
4. `tests/test_split.py::test_split_stream` (affected)
5. `tests/test_split.py::test_split_unicode_parsestream` (affected)

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | `tests/test_split.py::test_split_encoding_parsestream`, `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream`, `tests/test_tokenize.py::test_tokenize_simple` | 0 | 0 | 0/1 | 0/4 |
| 3 | 1–3 | `tests/test_split.py::test_split_stream`, `tests/test_split.py::test_split_unicode_parsestream` | 0 | 0 | 2/3 | 2/4 |
| 5 | 1–5 | None | 0 | 0 | 4/5 | 4/4 |
| 10 | 1–5 | None | 0 | 5 | 4/5 | 4/4 |

## Companion-test-only projection

### Whole head

1. `tests/test_split.py::test_split_go` (affected)
2. `tests/test_split.py::test_split_backslash` (unreviewed)
3. `tests/test_split.py::test_split_begintag` (unreviewed)
4. `tests/test_split.py::test_split_begintag_2` (unreviewed)
5. `tests/test_split.py::test_split_casewhen` (unreviewed)
6. `tests/test_split.py::test_split_casewhen_procedure` (unreviewed)
7. `tests/test_split.py::test_split_comment_end_of_line` (unreviewed)
8. `tests/test_split.py::test_split_comment_with_umlaut` (unreviewed)
9. `tests/test_split.py::test_split_create_function` (unreviewed)
10. `tests/test_split.py::test_split_cursor_declare` (unreviewed)

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | None | 0 | 0 | 1/1 | 1/1 |
| 3 | 1–3 | None | 2 | 0 | 1/1 | 1/1 |
| 5 | 1–5 | None | 4 | 0 | 1/1 | 1/1 |
| 10 | 1–10 | None | 9 | 0 | 1/1 | 1/1 |

### Reviewed unchanged tests

1. `tests/test_split.py::test_split_encoding_parsestream` (unaffected)
2. `tests/test_split.py::test_split_stream` (unaffected)
3. `tests/test_split.py::test_split_unicode_parsestream` (unaffected)

| K | Positions picked | Missed reviewed affected tests | Unreviewed picks | Unused slots | Precision | Recall |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | 1 | None | 0 | 0 | 0/1 | undefined (0/0) |
| 3 | 1–3 | None | 0 | 0 | 0/3 | undefined (0/0) |
| 5 | 1–3 | None | 0 | 2 | 0/3 | undefined (0/0) |
| 10 | 1–3 | None | 0 | 7 | 0/3 | undefined (0/0) |

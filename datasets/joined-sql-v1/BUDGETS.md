# Whole-repository sqlparse budgets

Each **Picked at K** column lists every budget that includes the test. Read the selected rows from top to bottom for exact pick order. **Missed at K** includes only draft-affected tests outside that budget. A dash means no such budget. The last column identifies picks without a draft in the original review. With the two new drafts, every pick has a label. No budget includes an uncertain or draft-unaffected pick.

Both engines use each label set. The added review changes the classification of two tests, never their position. The only change to a whole-repository pick between engines occurs in the lexer-only top ten. [All arrays and the separate reviewed-unchanged view](successor.json) · [Source review and limitations](README.md)

## Full upstream change

| Review | K | Affected picks | Misses | Unreviewed picks | Unused slots | Classified precision | Reviewed recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1 | 1 | 17 | 0 | 0 | 1/1 | 1/18 |
| Original | 3 | 3 | 15 | 0 | 0 | 3/3 | 3/18 |
| Original | 5 | 5 | 13 | 0 | 0 | 5/5 | 5/18 |
| Original | 10 | 8 | 10 | 2 | 0 | 8/8 | 8/18 |
| Expanded | 1 | 1 | 19 | 0 | 0 | 1/1 | 1/20 |
| Expanded | 3 | 3 | 17 | 0 | 0 | 3/3 | 3/20 |
| Expanded | 5 | 5 | 15 | 0 | 0 | 5/5 | 5/20 |
| Expanded | 10 | 10 | 10 | 0 | 0 | 10/10 | 10/20 |

### Both engines

| Test ID in pick order, then remaining misses | Picked at K | Missed at K, original | Missed at K, expanded | Unreviewed pick at K, original |
| --- | --- | --- | --- | --- |
| `tests/test_split.py::test_split_go` | 1, 3, 5, 10 | — | — | — |
| `tests/test_split.py::test_split_casewhen` | 3, 5, 10 | 1 | 1 | — |
| `tests/test_split.py::test_split_encoding_parsestream` | 3, 5, 10 | 1 | 1 | — |
| `tests/test_split.py::test_split_ignores_empty_newlines` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_quotes_with_new_line` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_simple` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_stream` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_unicode_parsestream` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_parse.py::test_parse_tokenize` | 10 | — | 1, 3, 5 | 10 |
| `tests/test_regressions.py::test_issue13` | 10 | — | 1, 3, 5 | 10 |
| `tests/test_split.py::test_split_backslash` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_comment_end_of_line` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_comment_with_umlaut` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_cursor_declare` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dashcomments_eol` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dropif` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_if_function` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_semicolon` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_strip_semicolon` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_tokenize.py::test_tokenize_simple` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |

## Splitter only

| Review | K | Affected picks | Misses | Unreviewed picks | Unused slots | Classified precision | Reviewed recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1 | 1 | 15 | 0 | 0 | 1/1 | 1/16 |
| Original | 3 | 3 | 13 | 0 | 0 | 3/3 | 3/16 |
| Original | 5 | 5 | 11 | 0 | 0 | 5/5 | 5/16 |
| Original | 10 | 8 | 8 | 2 | 0 | 8/8 | 8/16 |
| Expanded | 1 | 1 | 17 | 0 | 0 | 1/1 | 1/18 |
| Expanded | 3 | 3 | 15 | 0 | 0 | 3/3 | 3/18 |
| Expanded | 5 | 5 | 13 | 0 | 0 | 5/5 | 5/18 |
| Expanded | 10 | 10 | 8 | 0 | 0 | 10/10 | 10/18 |

### Both engines

| Test ID in pick order, then remaining misses | Picked at K | Missed at K, original | Missed at K, expanded | Unreviewed pick at K, original |
| --- | --- | --- | --- | --- |
| `tests/test_split.py::test_split_casewhen` | 1, 3, 5, 10 | — | — | — |
| `tests/test_split.py::test_split_encoding_parsestream` | 3, 5, 10 | 1 | 1 | — |
| `tests/test_split.py::test_split_ignores_empty_newlines` | 3, 5, 10 | 1 | 1 | — |
| `tests/test_split.py::test_split_quotes_with_new_line` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_simple` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_stream` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_unicode_parsestream` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_parse.py::test_parse_tokenize` | 10 | — | 1, 3, 5 | 10 |
| `tests/test_regressions.py::test_issue13` | 10 | — | 1, 3, 5 | 10 |
| `tests/test_split.py::test_split_backslash` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_comment_end_of_line` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_comment_with_umlaut` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_cursor_declare` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dashcomments_eol` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dropif` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_if_function` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_semicolon` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_strip_semicolon` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |

## Lexer only

| Review | K | Affected picks | Misses | Unreviewed picks | Unused slots | Classified precision | Reviewed recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1 | 0 | 17 | 1 | 0 | undefined (0/0) | 0/17 |
| Original | 3 | 1 | 16 | 2 | 0 | 1/1 | 1/17 |
| Original | 5 | 3 | 14 | 2 | 0 | 3/3 | 3/17 |
| Original | 10 | 8 | 9 | 2 | 0 | 8/8 | 8/17 |
| Expanded | 1 | 1 | 18 | 0 | 0 | 1/1 | 1/19 |
| Expanded | 3 | 3 | 16 | 0 | 0 | 3/3 | 3/19 |
| Expanded | 5 | 5 | 14 | 0 | 0 | 5/5 | 5/19 |
| Expanded | 10 | 10 | 9 | 0 | 0 | 10/10 | 10/19 |

### Joined input

| Test ID in pick order, then remaining misses | Picked at K | Missed at K, original | Missed at K, expanded | Unreviewed pick at K, original |
| --- | --- | --- | --- | --- |
| `tests/test_parse.py::test_parse_tokenize` | 1, 3, 5, 10 | — | — | 1, 3, 5, 10 |
| `tests/test_regressions.py::test_issue13` | 3, 5, 10 | — | 1 | 3, 5, 10 |
| `tests/test_split.py::test_split_backslash` | 3, 5, 10 | 1 | 1 | — |
| `tests/test_split.py::test_split_casewhen` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_comment_end_of_line` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_comment_with_umlaut` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_encoding_parsestream` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_ignores_empty_newlines` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_quotes_with_new_line` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_semicolon` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_cursor_declare` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dashcomments_eol` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dropif` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_if_function` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_simple` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_stream` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_strip_semicolon` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_unicode_parsestream` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_tokenize.py::test_tokenize_simple` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |

### Eager predecessor

| Test ID in pick order, then remaining misses | Picked at K | Missed at K, original | Missed at K, expanded | Unreviewed pick at K, original |
| --- | --- | --- | --- | --- |
| `tests/test_parse.py::test_parse_tokenize` | 1, 3, 5, 10 | — | — | 1, 3, 5, 10 |
| `tests/test_regressions.py::test_issue13` | 3, 5, 10 | — | 1 | 3, 5, 10 |
| `tests/test_split.py::test_split_backslash` | 3, 5, 10 | 1 | 1 | — |
| `tests/test_split.py::test_split_casewhen` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_comment_end_of_line` | 5, 10 | 1, 3 | 1, 3 | — |
| `tests/test_split.py::test_split_comment_with_umlaut` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_encoding_parsestream` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_ignores_empty_newlines` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_quotes_with_new_line` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_simple` | 10 | 1, 3, 5 | 1, 3, 5 | — |
| `tests/test_split.py::test_split_cursor_declare` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dashcomments_eol` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_dropif` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_if_function` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_semicolon` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_stream` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_strip_semicolon` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_split.py::test_split_unicode_parsestream` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |
| `tests/test_tokenize.py::test_tokenize_simple` | — | 1, 3, 5, 10 | 1, 3, 5, 10 | — |

## Companion test only

| Review | K | Affected picks | Misses | Unreviewed picks | Unused slots | Classified precision | Reviewed recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 1 | 1 | 0 | 0 | 0 | 1/1 | 1/1 |
| Original | 3 | 1 | 0 | 0 | 2 | 1/1 | 1/1 |
| Original | 5 | 1 | 0 | 0 | 4 | 1/1 | 1/1 |
| Original | 10 | 1 | 0 | 0 | 9 | 1/1 | 1/1 |
| Expanded | 1 | 1 | 0 | 0 | 0 | 1/1 | 1/1 |
| Expanded | 3 | 1 | 0 | 0 | 2 | 1/1 | 1/1 |
| Expanded | 5 | 1 | 0 | 0 | 4 | 1/1 | 1/1 |
| Expanded | 10 | 1 | 0 | 0 | 9 | 1/1 | 1/1 |

### Both engines

| Test ID in pick order, then remaining misses | Picked at K | Missed at K, original | Missed at K, expanded | Unreviewed pick at K, original |
| --- | --- | --- | --- | --- |
| `tests/test_split.py::test_split_go` | 1, 3, 5, 10 | — | — | — |

## Reviewed unchanged definitions only

This separate ranking removes unreviewed definitions and the new test before applying the budget. All three production comparisons have ten affected picks at K=10 under both reviews. On lexer-only, the new tenth-place cutoff excludes `tests/test_split.py::test_split_unicode_parsestream` under the original review and `tests/test_split.py::test_split_simple` under the expanded review. The companion-only projection has no eligible recommendations or affected labels in this view. Precision and recall are undefined. The [receipt](successor.json) records every pick and miss under `reviewed_unchanged_budgets`.

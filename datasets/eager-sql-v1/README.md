# Eager sqlparse consumers

The full top ten now include **8 of 18 draft-affected tests**, up from 5. The remaining two picks are unreviewed. The ranking improves even though only one of the three starting examples enters the full top ten. The selected IDs stay fixed in all four comparisons.

[Exact picks and misses at each budget](BUDGETS.md) · [Per-revision inputs, edges and ranking changes](successor.json) · [Frozen review](../split-registration-v1/README.md)

## What changed

Each column of four numbers is in budget order 1, 3, 5, 10. A miss is a draft-affected test outside the budget. Uncertain and unreviewed picks consume slots and supply no precision or recall labels. Each projection has 247 unreviewed definitions.

| Scope | Selected | Affected picks before | Affected picks now | Misses now | Uncertain picks | Unreviewed picks |
| --- | ---: | --- | --- | --- | --- | --- |
| Full change | 273/273 | 1 / 3 / 5 / 5 | 1 / 3 / 5 / 8 | 17 / 15 / 13 / 10 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 2 |
| Splitter only | 257/272 | 1 / 3 / 3 / 3 | 1 / 3 / 5 / 8 | 15 / 13 / 11 / 8 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 2 |
| Lexer only | 272/272 | 1 / 3 / 4 / 4 | 0 / 1 / 3 / 8 | 17 / 16 / 14 / 9 | 0 / 0 / 0 / 0 | 1 / 2 / 2 / 2 |
| Companion test only | 1/273 | 1 / 1 / 1 / 1 | 1 / 1 / 1 / 1 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

The full change keeps `test_split_go` first and all three stream consumers in the top ten. Four eager `split` tests and two unreviewed `parse` tests enter. They displace `tests/test_tokenize.py::test_tokenize_simple` and five unreviewed definitions in `tests/test_parse.py` — `test_2d_array_index`, `test_aliased_array_index`, `test_array_index_function_result`, `test_array_literal` and `test_configurable_keywords`. The lexer-only list now starts with two unreviewed tests. Its classified precision at K=1 is undefined. The companion projection still selects only the directly added test, leaving 0, 2, 4 and 9 unused slots.

## Source trace

Both engines use the original [Python snapshots](../sqlparse-generator-v1/case.json) at `60486b91ca7b4183313b06f62f7b559f4920f099` and `7334ac99152d02bb09ab0abe79377174c2867f7c`. Only the three upstream files identified by the original gate differ. Each controlled projection replaces exactly one base file. The review criterion counts a consulted decision even when its condition fails. These source drafts remain pending independent review. No upstream code or regular expression was run.

In both revisions the nine tests below have no fixture arguments or decorators. The first call is unconditional. It passes one literal string directly or via the immediately preceding simple assignment. Adjacent source literals already form one constant in the AST. The [receipt](successor.json) records each exact decoded value under `eager_reads`, including newlines and quotes.

| Source call | First input boundary | Consumer | Full score | Full rank |
| --- | --- | --- | ---: | ---: |
| `tests/test_split.py::test_split_backslash` 21 | `select '` | tuple | 17 → 51 | 251 → 11 |
| `tests/test_split.py::test_split_casewhen` 96 | `SELECT case` | list comprehension | 17 → 61 | 254 → 2 |
| `tests/test_split.py::test_split_comment_end_of_line` 86 | `select *` | tuple | 17 → 51 | 256 → 12 |
| `tests/test_split.py::test_split_comment_with_umlaut` 78 | `select *` | tuple | 17 → 51 | 257 → 13 |
| `tests/test_split.py::test_split_ignores_empty_newlines` 149 | `select foo` | list comprehension | 17 → 61 | 264 → 4 |
| `tests/test_split.py::test_split_quotes_with_new_line` 156 | `select "` | list comprehension | 17 → 61 | 266 → 5 |
| `tests/test_split.py::test_split_simple` 142 | `select *` | list comprehension | 17 → 61 | 268 → 6 |
| `tests/test_parse.py::test_parse_tokenize` 13 | `select *` | tuple | 32 → 51 | 9, unreviewed |
| `tests/test_regressions.py::test_issue13` 22–24 | `select '` | tuple | 17 → 51 | 10, unreviewed |

1. **Consumption.** In `sqlparse/__init__.py:23–42`, `parse` forwards the input and default encoding to `parsestream`. Lines 40–42 build a fresh `engine.FilterStack`, enable grouping and return its generator. The unshadowed builtin `tuple` at 30 advances it. At 62–72, `split` constructs a fresh stack with the default false semicolon flag. Its list comprehension advances `stack.run(sql, encoding)` before applying `str(stmt).strip()`. The new call edge has source line 72. The existing package import and engine re-export bind the same class in both revisions.
2. **First token.** The [existing generator audit](../inner-generator-v1/README.md) establishes the shared receiver, exports, unchanged method body and scanner bindings for each revision. In `sqlparse/engine/filter_stack.py:16–47` preprocessing starts empty. Line 29 supplies the original text to `lexer.tokenize`. Line 34 creates the splitter iterator. The loop at 37 advances it, and the loop at `statement_splitter.py:84` advances the lexer. Grouping and postprocessing follow the first statement yield. The literals here reach the string branch at `lexer.py:117` directly. The first call at test line 156 suffices even if later assertions block the second call at 160.
3. **Lookup.** At `sqlparse/lexer.py:131–141`, the initial six letters are followed by one space and an ASCII letter, star or quote. The earlier name rules cannot consume them as a qualified name or a call. The earlier keyword alternatives do not accept SELECT. The base has no GO row. Only head attempts and rejects `SQL_REGEX[39]` at `keywords.py:81` on the initial S. Generic word lookup at base 89 and head 90 uppercases the spelling for `KEYWORDS_COMMON` at 675 and 676 respectively, returning `Keyword.DML`. Escape sequences, CASE expressions and trailing comments come later.
4. **Splitter.** In `sqlparse/engine/statement_splitter.py:14–99` the newly reset splitter has no pending yield. SELECT leaves level zero. The token is appended before the decision at base 102 or head 106–107. It is not punctuation, so the semicolon comparison is skipped. The new disjunct checks the token type. The DML subtype is distinct from the exact keyword object, so the value comparison inside that disjunct is also skipped. Only the audited addition or removal of this alternative can justify promotion.

### Other inputs in the reviewed split tests

The following traces explain the limits of the automated proof. They use the same two revisions and the same splitter sites at 102 and 106–107. In each case only the head can try the new lexer rule. These six definitions keep their conservative module paths.

| Definition and call | Source trace in both revisions | Why the resolver stops |
| --- | --- | --- |
| `test_split_semicolon:14` | Joining the two local strings without a separator starts with `select *`. The head rejects the rule at offset 0 and both versions split on the same initial DML token. | Two assignments and a join supply the argument. |
| `test_split_dashcomments_eol:49` | The LF, CR, CRLF and unterminated comment rows all begin with `select foo`. The head rejects at offset 0. The DML decision precedes the line ending. | The four strings come from a parameter mark. |
| `test_split_dropif:69` | At offset 0, DROP reaches the word rule after the head rejects GO. The DDL entry at 682/683 leaves level zero. It does not set the CREATE flag. | The first word differs from SELECT. |
| `test_split_cursor_declare:109` | DECLARE reaches word lookup and rejects GO in the head. Its keyword entry at 216/217 sees no preceding CREATE. At level zero, head compares the spelling with GO and rejects it. | Requires the DECLARE state check and a different keyword dictionary. |
| `test_split_if_function:118` | The earlier rule at 76 consumes CREATE, setting the create flag and leaving level zero for the first decision. After the space, the head tries and rejects GO on TEMPORARY at offset 7. | The lexer attempt needs a later token. |
| `test_split_strip_semicolon:185` | Four rows begin with `select *`. The indented row consumes two spaces first, reaching the decision on whitespace before the head rejects GO at offset 2. The optional filter runs after a statement is yielded. | The parameter table, leading spaces and explicit filter option require separate checks. |

At line 160 the second literal in `test_split_quotes_with_new_line` also starts with `select '`. Its backspace comes later. The call depends on the preceding assertions, so only the unconditional line 156 supplies evidence. The new `test_split_go` has no base definition. Its head rows begin with USE, SELECT and USE. The new rule rejects all three initial words and can match the later `GO 2` in the last row. Its direct test edit already takes precedence.

## Ranking and limits

Resolved call paths to the splitter take precedence on the full and splitter-only changes. Four hops through `parse` and `parsestream` score 51. Three through `split` score 61. Within a tie, stable ID order puts the two unreviewed `parse` consumers ahead of the three reviewed ones. On lexer-only, nine additional caller-specific module dependencies shorten existing conservative paths. Their evidence applies only to the revision with the GO row.

The formula is unchanged. The rule module now has 13 verified consumers plus two imports, so the fan-in contribution reaches its cap of ten. The four prior lexer-only witnesses rise from 46 to 50 with identical paths. Only `test_tokenize_simple` uses this score on the full pair. It moves from rank 5 to 14 behind the splitter paths. The companion-only recommendation, score, source evidence and all budget outcomes are identical. Its graph also gains the genuine both-revision `split → FilterStack.run` edge present in every scope. Its historical report is preserved separately.

The rule requires the existing audited stream route in that revision. It reuses its declaration bindings and checks the eager caller's own input and consumption. Unproved initialization, shadowing, replacement iterators and computed inputs cannot supply that proof. The seven file-backed cases keep their original conservative evidence and uncertain production labels because the ten SQL payloads remain absent. Six other reviewed affected definitions still use fallback. They involve joining strings, parametrization or initial words other than SELECT. The [prior source audit](../split-registration-v1/review.json) records their distinct traces.

The next small check could follow the two literal assignments and unshadowed empty-string join at `test_split_semicolon:11–14` through this same consumer. A separate source review of the two new unreviewed picks would clarify the lexer-only K=1 result without rewriting the current labels.

## Replay offline

Run `make evaluate-eager-sql` or `.venv/bin/python -m scripts.evaluate_eager_sql --reverse`. The gate checks the engine receipt, reruns the [archived predecessor](../split-registration-v1/README.md), validates each revision's graph and verifies the exact successor. The output is `reports/eager-sql-v1.json`. The original registration gate still runs with `make evaluate-split-registration`. The [budget tables](BUDGETS.md) include whole-head picks and a separate comparison restricted to reviewed unchanged tests.

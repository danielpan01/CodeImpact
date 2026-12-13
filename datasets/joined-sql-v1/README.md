# Two joined literals in sqlparse

**The new evidence lifts `test_split_semicolon` from rank 268 to 14 on the full change.** The same ten tests still lead. The lexer-only top ten swap one draft-affected test for another. At each measured budget, both engines have the same number of affected picks when judged on the same labels.

[Exact picks and misses](BUDGETS.md) · [Two additional drafts](review.json) · [Freeze](freeze.json) · [Both engines and both label sets](successor.json)

## Evidence changes

No selection was added or removed. Only `tests/test_split.py::test_split_semicolon` changed witnesses. The scoring formula, report schema, node identities and all previously recorded graph edges stay intact.

| Projection | Selected | Target rank | Target score | New evidence |
| --- | ---: | ---: | ---: | --- |
| Full | 273/273 | 268 → 14 | 17 → 51 | Resolved splitter path in both revisions. A separate lexer read exists in the head. |
| Splitter only | 257/272 | 239 → 13 | 17 → 51 | Same resolved splitter path in both revisions |
| Lexer only | 272/272 | 269 → 10 | 1 → 50 | Conservative dependency on the new rule in the head |
| Companion test only | 1/273 | Unselected | — | Identical report. Only `test_split_go` is selected, with direct score 90. |

The full and splitter-only paths used to run from `parse` through the package and engine modules to the splitter module. Four already recorded calls now support execution at the decision. The lexer-only path used to continue through the filter stack and lexer modules to the keyword table. In the full and lexer-only graphs, a new test-specific module edge records the head's rule attempt at the consumer line. No other edge changed. The existing fan-in contribution was already capped.

On the whole repository, only the tenth lexer-only pick changes. The new score of 50 ties the other verified readers. Stable ID order places `test_split_semicolon` just ahead of `test_split_simple`. The latter becomes a budget miss. On the full change `test_tokenize_simple` moves from 14 to 15, outside the measured budgets in both runs. The seven uncertain file-backed definitions still lack ten SQL payloads. They retain conservative evidence on all three production comparisons.

## First advance in each revision

The [captured pair](../sqlparse-generator-v1/case.json) goes from `60486b91ca7b4183313b06f62f7b559f4920f099` to `7334ac99152d02bb09ab0abe79377174c2867f7c`. Each controlled projection changes one of the three edited Python files. The source review uses the existing criterion of reaching a changed decision, even when the new condition rejects the input. It makes no claim that a test would fail.

1. In both revisions `tests/test_split.py:8,11–17` imports the captured package and defines a parameterless test. Lines 12 and 13 assign two distinct locals exact strings. The empty string at 14 binds the builtin string method. Its only argument is a fresh list loading the two locals once each in order. No intervening statement or custom iteration can change their values. The resulting input is `select * from foo;select * from foo where bar = 'foo;bar';`. Reaching the edit requires only the first word. The later quoted semicolon and assertions are beyond the proof.
2. At `sqlparse/__init__.py:23–42` the resolved public function uses default encoding and calls `tuple(parsestream(sql, encoding))` at 30. Lines 40–42 construct a fresh stack, enable grouping and return its generator. At `sqlparse/engine/filter_stack.py:16–42` preprocessing is empty. Line 29 supplies the original text to the lexer, 34 creates the splitter generator and 37 advances it. Grouping follows the first yield. The resolved witness is `test_split_semicolon → parse → parsestream → FilterStack.run → StatementSplitter.process` at lines 14, 30, 42 and 34.
3. In `sqlparse/lexer.py:47–81,88–99,114–144,149–155` the ordered scan begins at zero. The word `select` is followed by a space and a star. No earlier entry consumes it as a dotted name, call or special keyword. The base has no GO entry. Only a projection containing the lexer edit attempts and rejects the new rule at `sqlparse/keywords.py:81`. The word rule at base 89 or head 90 reaches the uppercased SELECT lookup at 675 or 676. Both return `Keyword.DML`.
4. At `sqlparse/engine/statement_splitter.py:14–25,27–77,79–99` the fresh splitter has no pending yield. The initial token leaves level zero and is appended. The punctuation guard fails at base 102 and head 106. The head then tests identity with the exact keyword object at 107. The DML subtype fails that test, so the value comparison is skipped. The isolated lexer edit retains the base splitter. The isolated splitter edit retains the base lexer.

The analyzer requires two consecutive local assignments and an immediate eager call. Unknown or duplicate names, reassignment, other separators, computed elements, unpacking, intervening effects and a lost binding cannot supply this proof. The joined value shares the existing 8–128 character SELECT-prefix checks and the [closed binding audit](../eager-sql-v1/README.md). The analyzer neither executes upstream code nor runs its regexes.

## Separate draft review

The two tests were chosen because they led the predecessor's lexer-only ranking. Their positions were known. The [additional source records](review.json) were frozen before candidate analysis. No independent human review occurred. These are regression measurements on a known sample.

| Unchanged test | Exact spans in both revisions | Full | Splitter | Lexer | Companion |
| --- | --- | --- | --- | --- | --- |
| `tests/test_parse.py::test_parse_tokenize` | Imports 6–8, definition 11–15, call 13 | Affected | Affected | Affected | Unaffected |
| `tests/test_regressions.py::test_issue13` | Imports 5–6, definition 21–26, call 22–24 | Affected | Affected | Affected | Unaffected |

The first passes one local string beginning with `select *`. The second passes adjacent literals beginning with `select '`. The escaped quote in the second statement comes later. Both advance via the same tuple, lexer and splitter sites before their assertions. The added parametrized test at `tests/test_split.py:198–205` registers a fresh name in a different module. Neither test requests a fixture or references that name. The three visible fixtures in `tests/conftest.py:8–47` do not run automatically.

Neither draft has an unresolved projection under ordinary isolated execution. The configurable lexer tests in `tests/test_parse.py:525–536,554–575` restore defaults on normal completion. The review cannot establish state leaked by a failed prior test or external plugin. The seven earlier uncertainties remain separate. Each scope has 247 unreviewed definitions on the original labels and 245 after adding the two drafts.

## What the review changes

The following fractions are reviewed recall on the whole repository. Both engines produce these same counts. Affected tests outside the budget count as misses, including lower-ranked recommendations. Unreviewed and uncertain picks use slots but do not supply classified labels.

| Projection | Review | K=1 | K=3 | K=5 | K=10 |
| --- | --- | ---: | ---: | ---: | ---: |
| Full | Original | 1/18 | 3/18 | 5/18 | 8/18 |
| Full | Expanded | 1/20 | 3/20 | 5/20 | 10/20 |
| Splitter | Original | 1/16 | 3/16 | 5/16 | 8/16 |
| Splitter | Expanded | 1/18 | 3/18 | 5/18 | 10/18 |
| Lexer | Original | 0/17 | 1/17 | 3/17 | 8/17 |
| Lexer | Expanded | 1/19 | 3/19 | 5/19 | 10/19 |
| Companion | Either | 1/1 | 1/1 | 1/1 | 1/1 |

The two new drafts explain the difference between the rows. They fill positions 9–10 in the full list, 8–9 in the splitter list and 1–2 in the lexer list. With the original labels lexer-only precision at K=1 is undefined. The expanded review gives it one classified hit. Neither label set has an uncertain pick at any budget. The companion change leaves 0, 2, 4 and 9 slots unused.

## Offline verification

Run `make evaluate-joined-sql` to reproduce `reports/joined-sql-v1.json`. Use `.venv/bin/python -m scripts.evaluate_joined_sql --reverse` to reverse snapshot file order. The gate replays both analyzers, checks the earlier stable report digests and original budget views, validates evidence for each recommendation, and applies the two new labels only after analysis. It checks the graph and exact receipt, including separate reviewed-unchanged views.

The historical `make evaluate-eager-sql` uses the archived analyzer and its original helper. Restoring the single redirected import reproduces the merged analyzer hash. The helper bytes match the prior pin directly. The [engine transition](../../benchmarks/joined-sql-v1-preservation.json) links the prior receipt to the new files.

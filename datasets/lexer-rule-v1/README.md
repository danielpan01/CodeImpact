# First advance through sqlparse’s lexer rule table

On the lexer-only edit, four reviewed affected tests move from outside the first ten to positions 1–4. On the full change, `test_tokenize_simple` improves from rank 96 to 25 and still misses all four budgets. No selection was added or removed. [Exact picks and misses](BUDGETS.md) · [Machine-readable evidence and deltas](successor.json)

## What the first advance proves

The comparison uses the original [sqlparse capture and projections](../sqlparse-generator-v1/README.md) at `60486b9` and `7334ac9`, and the [frozen source review](../sqlparse-generator-v1/review.json). That review counts consulting the changed rule as a dependency even when it rejects its input. The labels are author drafts. Independent review remains pending. Each projection has 267 unreviewed definitions. The evaluation reports their picks separately and excludes them from precision and recall. None of the reviewed labels is uncertain.

1. In both snapshots, `tests/test_tokenize.py:7,11–15` imports the captured lexer, sets `s = 'select * from foo;'`, and passes that local directly to `lexer.tokenize` at 13. The generator type assertion at 14 leaves the iterator untouched. The builtin `list` at 15 advances that same local. The graph retains the original both-revision call at 13.
2. At `sqlparse/lexer.py:149–155`, the wrapper returns the generator from `Lexer.get_default_instance().get_tokens(sql, encoding)`. Lines 47–81 initialize the singleton’s ordered pairs of compiled match methods and actions from `keywords.SQL_REGEX`. The pinned context covers the package imports, lexer class, default initialization and captured tests. The configurable-lexer tests restore defaults and their temporary rules do not intercept these first words. The audit assumes normal source-visible setup. It does not cover arbitrary plugins or injected state.
3. The direct argument is already text at 114–117. Each of the three [verified splitter consumers](../inner-generator-v1/README.md) instead supplies a fresh text stream read at 114–115. Their first words are `SELECT` followed by a space and a digit or `ö`. In all four calls the first iteration at 131–134 starts at position zero. On a failed match, 136–137 continues to the next rule. A successful rule yields before the loop can consider any later rule at that position.
4. In both revisions the first 39 rules at `sqlparse/keywords.py:17–80` reject these inputs. Comments, delimiters, number, quoted, whitespace and placeholder prefixes cannot start on the initial S. The earlier word alternatives do not accept SELECT. The name tests at 52, 55 and 56 require a following dot, preceding dot or immediate opening parenthesis. The star, digit or `ö` after the space rules out the dotted-name lookahead.
5. The base table has 47 rows. Only the 48-row head table contains `GO(\s\d+)\b` at index 39, line 81. The matcher at `lexer.py:134` attempts that rule and rejects the S in all four inputs. The ordinary word rule at base 89 / head 90 subsequently reaches `PROCESS_AS_KEYWORD`. The lookup at 88–99 and 140–141 uses the uppercased word and returns `Keyword.DML` with the original spelling. This proof stops at the first token.

The control `GO 2` reaches the rule, matches the required whitespace and digits, and ends at a word boundary. Bare `GO` reaches it but lacks the required suffix. A single `*` or `CREATE` matches an earlier rule at index 8 or 34. Closing the unstarted generator never enters the scan. The controls concern first advancement only. The analyzer reads the declarations as syntax and never runs the captured lexer or regexes.

## How the evidence affects rank

The added row is module data. A caller-specific `module` edge summarizes the dependency from the verified advance to `sqlparse/keywords.py::<module>`. Its text records the return site, match site, table index, row and outcome. The rule exists only in the head, so all four edges are after-only. Reversing the isolated change proves the before-only direction. The existing typed calls and imports remain in the graph. The offline receipt records all four attempts even when a stronger path takes precedence.

The new witness can shorten only an existing longer fallback to that same module. The module change must be the exact insertion or removal of the audited row. The unchanged conservative formula yields 46 for distance one and six incoming dependencies (two imports and four proved consumers). The extra consumers count only for those shortened witnesses. A different binding, altered rule order, opaque initialization, unknown prefix or unproved advance cannot supply this evidence.

| Test | Lexer-only rank | Lexer-only score | Full rank | Full score |
| --- | ---: | ---: | ---: | ---: |
| `tests/test_split.py::test_split_encoding_parsestream` | 261 → 1 | 1 → 46 | 2 | 61 |
| `tests/test_split.py::test_split_stream` | 268 → 2 | 1 → 46 | 3 | 61 |
| `tests/test_split.py::test_split_unicode_parsestream` | 271 → 3 | 1 → 46 | 4 | 61 |
| `tests/test_tokenize.py::test_tokenize_simple` | 72 → 4 | 22 → 46 | 96 → 25 | 22 → 46 |

On the full change the directly added `test_split_go` stays first. Three resolved splitter paths and 20 score-50 test-module fallbacks also outrank `test_tokenize_simple`. The four budget lists change only in the lexer-only projection. The splitter-only and companion-only stable reports match the preceding engine byte for byte. Both authored controls are verified separately.

| Change | Selected | Reviewed affected picks at K=1 / 3 / 5 / 10 | Unreviewed picks at K=1 / 3 / 5 / 10 | Reviewed affected missed at K=10 |
| --- | ---: | --- | --- | --- |
| Full | 273/273 | 1 / 3 / 4 / 4 of 5 | 0 / 0 / 1 / 6 | `tests/test_tokenize.py::test_tokenize_simple` |
| Splitter only | 257/272 | 1 / 3 / 3 / 3 of 3 | 0 / 0 / 2 / 7 | None |
| Lexer only | 272/272 | 1 / 3 / 4 / 4 of 4 | 0 / 0 / 1 / 6 | None |
| Companion only | 24/273 | 1 / 1 / 1 / 1 of 1 | 0 / 2 / 4 / 9 | None |

## Reproduce offline

Run `make evaluate-lexer-rule` or `.venv/bin/python -m scripts.evaluate_lexer_rule --reverse` for reversed snapshot file order. The gate checks the engine hashes, previous receipt, raw capture, review scope, typed evidence, stable reports, budget picks and exact successor bytes. The previous engine is archived byte-for-byte from `58e1664` and still runs through `make evaluate-inner-generator`. Older gates and original receipts remain in place. These are controlled rankings on development data. No runtime test outcomes were measured.

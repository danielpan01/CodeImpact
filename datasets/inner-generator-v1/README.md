# Reaching sqlparse’s splitter from an advancing stream test

On the isolated splitter edit, three reviewed affected tests now occupy the first three slots. Previously all ten whole-head picks were unreviewed. Each stream test now has three resolved calls ending at the edited `StatementSplitter.process` in each revision. The full change still puts the directly added `test_split_go` first.

## Source proof

The inputs are the complete supported snapshots of sqlparse revisions `60486b9` and `7334ac9`. The original benchmark also projects the splitter, lexer, and companion edits individually onto the base. The source-drafted review covers five unchanged definitions and the added test where present. Independent label review remains pending. [Pinned inputs, review and provenance](../sqlparse-generator-v1/README.md)

| Step | Evidence in both revisions |
| --- | --- |
| Advance the outer generator | `test_split_stream` makes a fresh `io.StringIO("SELECT 1; SELECT 2;")`, obtains `parsestream`’s generator at line 124, checks its type at 125 and consumes it at 126. The two neighboring callers advance their own iterators at 131 and 137. The Unicode input is `"SELECT ö"`. The outer proof follows the re-export, constructor, grouping setter and returned method at lines 40–42. |
| Bind and advance the inner generator | At `filter_stack.py:29` the stack obtains the lexer stream. The fresh preprocessor list is empty. The explicit import at line 12 and the constructor call at 34 identify the ordinary source class. Its initializer calls `_reset`, which sets `consume_ws=False`, `tokens=[]` and `level=0`. Method lookup reaches `process` at line 79. Line 34 passes the same lexer stream and assigns the returned iterator. The loop at line 37 advances that iterator before grouping. |
| Obtain the first token | The normal default lexer initializes its rule list and ordered dictionaries at `lexer.py:47–81`. `tokenize` passes the stream to `get_tokens` at 155. Its first advance reads the fresh text stream at 114–117 and visits the rules from position zero at 131–143. For both literal inputs, the first word is `SELECT`, followed by a space and a digit or `ö`. The earlier special rules, including the head-only GO expression, miss. The word rule at base 89 / head 90 uses `PROCESS_AS_KEYWORD`. The first dictionary, `KEYWORDS_COMMON`, maps `SELECT` at base 675 / head 676 to `Keyword.DML`. |
| Reach the edit | The first iteration at `statement_splitter.py:84` receives that pair. The fresh flag bypasses the yield at 89–90. For `Keyword.DML, "SELECT"`, the split-level helper returns zero and the ordinary token constructor and list append finish at 99. Execution reaches the base predicate at 102 and the head predicate at 106–107. The punctuation check is false, so the head evaluates the added keyword-identity check. The DML subtype is distinct from the exact `T.Keyword` object. No GO token or successful GO split is required to reach that edit. |

The rule reuses the outer proof’s audited import and setup environment. The captured configurable-lexer tests add BACON/SPAM/EGGS or a ZORDER rule and restore default initialization at lines 536 and 575. Neither customization changes the first SELECT token under discussion. The proof concerns the source-visible normal call with a fresh stream. It reads the input and regex declarations as syntax. It executes no captured SQL parser, tests or regexes.

Execution evidence belongs to a specific caller and revision. Constructing an iterator, checking its type, or closing it before the first advance supplies no execution witness. An ambiguous import, replacement stream, skipped loop, or unrelated edit in the method keeps the existing recommendation evidence. The graph edge at 34 records the creation call and identifies its advancing loop at 37. A recommendation uses it to explain an edit only when the caller reaches the changed predicate.

The shared package and test-module audit checks registration separately from each caller’s literal stream and final action. Closing one iterator or supplying an empty stream retains fallback for that caller while the two advancing neighbors keep their own paths. Unknown changes to shared setup can still block the proof for everyone in that revision. Promotion requires the exact addition or removal of the keyword alternative with the original punctuation check intact. A change confined to the semicolon comparison gets no promotion because the first token short-circuits before that comparison. The proof ends at the first splitter decision. It does not predict later tokenization, statement output or test success.

## Whole-head rankings

The three stream ranks in each cell are ordered by stable ID: `test_split_encoding_parsestream`, `test_split_stream`, `test_split_unicode_parsestream`. All are in `tests/test_split.py`. The score uses the existing three-edge distance and fan-in. No definition entered or left the selected set in any scope.

| Scope | Selected / discovered | Stream ranks before → after | Stream scores before → after | Unreviewed picks at K=1 / 3 / 5 / 10 | Reviewed affected recall at K=10 |
| --- | ---: | --- | --- | --- | --- |
| Full change | 273/273 | 14, 21, 24 → 2, 3, 4 | 50 → 61 | 0 / 0 / 1 / 6 | 4/5 |
| Splitter only | 257/272 | 231, 238, 241 → 1, 2, 3 | 17 → 61 | 0 / 0 / 2 / 7 | 3/3 |
| Lexer only | 272/272 | 261, 268, 271 in both | 1 in both | 1 / 3 / 5 / 10 | 0/4 |
| Companion test only | 24/273 | 14, 21, 24 in both | 50 in both | 0 / 2 / 4 / 9 | 1/1 |

Each real comparison gains one graph edge. Only the full and splitter-only changes edit the reached decision. In each of those scopes exactly the three stream witnesses are replaced. All other recommendation scores and witnesses match the predecessor. On the full change, `test_tokenize_simple` is the reviewed affected test still outside the top ten. Each scope has 267 unreviewed definitions. Neither precision nor recall assigns labels to those definitions. [Exact ordered picks, misses, unreviewed picks and denominators at every budget](BUDGETS.md) · [Machine-readable evidence and deltas](successor.json)

## Authored controls and replay

The historical direct-constructor pair still ranks the score-33 close-only caller first on a fallback tie. The outer-yield pair still ranks the advancing caller first at score 71, followed by the score-15 close-only caller. Both full authored reports reproduce their predecessors and are scored separately from sqlparse. [Original control](../sqlparse-generator-v1/README.md) · [Outer control](../outer-generator-v1/README.md)

Run `make evaluate-inner-generator` offline. The replay verifies the predecessor engines and receipts, source provenance, unchanged review universe, authored reports, candidate source hashes and revision-specific evidence. For reversed file order run `.venv/bin/python -m scripts.evaluate_inner_generator --reverse`. The first two measurements remain available through `make evaluate-sqlparse-generator` and `make evaluate-outer-generator`. The latter uses an archived outer-generator helper and checks its analyzer against the original hash after undoing the single import redirect in memory.

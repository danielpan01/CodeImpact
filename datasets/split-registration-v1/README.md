# Isolating an added sqlparse test

On the companion-test-only change, just `tests/test_split.py::test_split_go` remains selected, down from 24 recommendations. The full change still selects all 273 definitions. Removing the test-module explanation exposes independent production paths for all 20 neighbors. That moves `tests/test_tokenize.py::test_tokenize_simple` from position 25 to 5. **At ten slots the full ranking covers two fewer draft-affected tests.**

[Exact picks and misses for both engines](BUDGETS.md) · [Frozen source review](review.json) · [Witnesses, ranks and budget arrays](successor.json)

## Evidence and review boundary

The [freeze](freeze.json) pins the [original case](../sqlparse-generator-v1/case.json) at `60486b91ca7b4183313b06f62f7b559f4920f099` and `7334ac99152d02bb09ab0abe79377174c2867f7c`, the [six earlier labels](../sqlparse-generator-v1/review.json), the [lexer result](../lexer-rule-v1/successor.json) and the 20 additional records. The predecessor ranking determined the audit set. The source drafts and ranges were frozen before the candidate measurement. Both engines use this same overlay for the comparisons below. Neither receives labels as analysis inputs. These are development data. No independent human review or upstream test execution took place.

The review asks whether a normal execution consults the edit, even when the new rule rejects the word or the new condition is false. It makes no claim about an observable failure. The projections apply only the specified file change to the base. The isolated production projections omit the head-only definition. Across the four comparisons, 247 definitions per scope still have no labels.

### Registration and setup

Both versions of `tests/test_split.py:3–196` have the same imports, bindings, function bodies, fixture requests and parameter marks. At head lines 198–205 a single new function takes `sql` and `num` from three string/integer pairs. Its decorator calls the directly imported pytest mark. There are no indirect parameters, extra fixtures, defaults, annotations, competing definitions or module marks. The name `sql` in the older semicolon test belongs to that test's own rows. The new function's local assignment calls the package's `split` and checks the length. Neither operation runs during marking.

In both trees `tests/__init__.py` is empty. The fixtures at `tests/conftest.py:8–47` define path, text and stream providers. None runs automatically. No captured collection hook inspects or changes the set of siblings. The unchanged tests do not reference the new binding. This proves isolation for all 20 below and the three previously reviewed stream tests under ordinary pytest collection. External plugins, arbitrary test-order effects and uncaptured setup are outside the proof.

### Separate production paths

* At `sqlparse/__init__.py:23–42`, `parse` consumes `parsestream` with `tuple`. The fresh stack enables grouping. At 62–72, `split` advances a separate stack in a list comprehension. Its optional semicolon filter runs after statement splitting.
* In `engine/filter_stack.py:16–47` both start with empty preprocessing. The loop at 37 advances the fresh splitter from 34, whose loop at `engine/statement_splitter.py:84` pulls from the lexer. The grouping and statement filters run after that advance.
* The default lexer at `lexer.py:47–81,88–99,114–155` scans in order. The ordinary initial words SELECT, DROP and DECLARE bypass the earlier word alternatives and lack the dotted or function-name contexts. They reach generic word lookup at base `keywords.py:89` and head 90. Only head tries and rejects the new GO pattern at 81. CREATE matches earlier at 76, then the scan continues through the space to TEMPORARY at offset 7. In the indented semicolon row it consumes whitespace before SELECT. This trace uses the captured declarations as data.
* At `engine/statement_splitter.py:14–99` the fresh level is zero. CREATE sets a flag and returns zero. DECLARE has no preceding CREATE. SELECT and DROP leave the level unchanged. None of these first tokens is a semicolon. Base checks the old decision at 102–103. Head therefore reaches the new keyword alternative at 106–108. It need not compare the spelling when the token type already fails. The stream is advanced before any later assertion.
* The seven tests marked uncertain depend on ten distinct SQL files. The tree receipts give unchanged blob IDs. The supported Python snapshots contain no payloads for these files. The closure at `conftest.py:30–39` opens the path as UTF-8 and strips the result. The blob ID and size alone cannot establish successful decoding or an input that advances to either edited site. This uncertainty does not affect registration.

### All 20 unchanged definitions

Each row belongs to `tests/test_split.py`. The span includes any decorator and is the same in both revisions. Every companion-only draft is unaffected. The production column applies to each isolated production edit and the full change. The last column gives the full-change rank before and after the proof. The [review](review.json) gives the individual rationale and each missing file's blob ID.

| Definition | Lines | Call at line | Production | Rank |
| --- | ---: | --- | --- | ---: |
| `test_split_semicolon` | 11–17 | `parse` 14 | affected | 21 → 267 |
| `test_split_backslash` | 20–22 | `parse` 21 | affected | 5 → 251 |
| `test_split_create_function` | 25–34 | `parse` 32 | uncertain | 12 → 258 |
| `test_split_dashcomments` | 37–41 | `parse` 39 | uncertain | 14 → 260 |
| `test_split_dashcomments_eol` | 44–50 | `parse` 49 | affected | 15 → 261 |
| `test_split_begintag` | 53–57 | `parse` 55 | uncertain | 6 → 252 |
| `test_split_begintag_2` | 60–64 | `parse` 62 | uncertain | 7 → 253 |
| `test_split_dropif` | 67–71 | `parse` 69 | affected | 16 → 262 |
| `test_split_comment_with_umlaut` | 74–80 | `parse` 78 | affected | 11 → 257 |
| `test_split_comment_end_of_line` | 83–90 | `parse` 86 | affected | 10 → 256 |
| `test_split_casewhen` | 93–97 | `split` 96 | affected | 8 → 254 |
| `test_split_casewhen_procedure` | 100–103 | `split` 102 | uncertain | 9 → 255 |
| `test_split_cursor_declare` | 106–110 | `split` 109 | affected | 13 → 259 |
| `test_split_if_function` | 113–119 | `split` 118 | affected | 17 → 263 |
| `test_split_simple` | 141–145 | `split` 142 | affected | 22 → 268 |
| `test_split_ignores_empty_newlines` | 148–152 | `split` 149 | affected | 18 → 264 |
| `test_split_quotes_with_new_line` | 155–162 | `split` 156, 160 | affected | 20 → 266 |
| `test_split_mysql_handler_for` | 165–168 | `split` 167 | uncertain | 19 → 265 |
| `test_split_strip_semicolon` | 171–188 | `split` 185 | affected | 23 → 269 |
| `test_split_strip_semicolon_procedure` | 191–196 | `split` 192 | uncertain | 24 → 270 |

## What changed in selection

The rule checks the existing collection context in both revisions, including all 35 parsed Python files and the previously audited production variants. It allows a single fresh appended test with one direct mark, one to 32 rows, two distinct parameters, and a local split-and-length check. A new hook, local pytest substitute, changed fixture, ambiguous redefinition, opaque row or extra body operation invalidates the proof. This deliberately bounded check does not generalize to arbitrary packages.

The graph keeps the test-to-module edges. Only the contribution from the isolated registration seed is ineligible for an unchanged neighbor. The ordinary path search retains a separate witness where one exists.

* **Full change.** Exactly 20 score-50 paths ending at `tests/test_split.py::<module>` become score-17 paths in both revisions. Ten start with `parse` and ten with `split`. The retained path goes from that function to the package module, then to `sqlparse/engine/__init__.py::<module>` and `sqlparse/engine/statement_splitter.py::<module>`. It remains conservative. The source-label trace above does not add resolved edges. The other 253 witnesses are identical, including the score-90 direct addition, the three score-61 stream paths and the head-only score-46 lexer witness. The receipt's `edge_delta` lists existing edges newly used by witnesses. No graph edges changed.
* **Companion only.** The same 20 and the three stream consumers lose their sole witness. The new test keeps its exact direct after-only evidence. At ten slots, nine are now unused. Among unchanged reviewed tests there are no affected labels, so recall is undefined.
* **Splitter only and lexer only.** Both stable reports are unchanged. Only the larger evaluation label set changes how many misses we can count.

## Budget trade-off

Whole-head affected picks and unreviewed picks are listed in order for K=1, 3, 5 and 10. All four scopes use the same ordering as the app, descending score then stable ID.

| Scope | Selected before → after | Draft affected | Affected picks before → after | Unreviewed picks after |
| --- | --- | ---: | --- | --- |
| Full | 273 → 273 | 18 | 1 / 3 / 5 / 7 → 1 / 3 / 5 / 5 | 0 / 0 / 0 / 5 |
| Splitter only | 257 → 257 | 16 | 1 / 3 / 3 / 3 unchanged | 0 / 0 / 2 / 7 |
| Lexer only | 272 → 272 | 17 | 1 / 3 / 4 / 4 unchanged | 0 / 0 / 1 / 6 |
| Companion only | 24 → 1 | 1 | 1 / 1 / 1 / 1 unchanged | 0 / 0 / 0 / 0 |

On the full change, K=1 and K=3 stay fixed. At K=5 `test_tokenize_simple` takes the slot of `test_split_backslash`, another affected test. At K=10 the six displaced tests are `test_split_backslash`, `test_split_begintag`, `test_split_begintag_2`, `test_split_casewhen`, `test_split_casewhen_procedure` and `test_split_comment_end_of_line`. Three are affected and three uncertain. In addition to `test_tokenize_simple`, five unreviewed tests enter from `tests/test_parse.py` — `test_2d_array_index`, `test_aliased_array_index`, `test_array_index_function_result`, `test_array_literal` and `test_configurable_keywords`. Their impact is unknown. The reviewed recall loss from 7/18 to 5/18 is real under these drafts. Whole-repository accuracy is unmeasured.

The next source proof should check eager `parse` and `split` consumers with known text, starting at `test_split_backslash`. Stronger evidence should follow actual advancement into the edited decision. File-backed inputs still need their source bytes.

## Offline replay

Run `make evaluate-split-registration` or `.venv/bin/python -m scripts.evaluate_split_registration --reverse`. The gate verifies the archived lexer analyzer and its entire replay chain, the new engine hashes, the review overlay, same-revision evidence and the exact [successor](successor.json). It writes `reports/split-registration-v1.json`. The [predecessor](../lexer-rule-v1/README.md) remains available with `make evaluate-lexer-rule` and its original six-label universe.

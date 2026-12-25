# What the fresh source screen found

These are draft source judgments. Independent human review is pending.
Affected means a changed test definition or a source-supported path to
an edit. Even a local variable rename can count. No target was executed,
imported, installed or checked out. No failure or behavioral regression
is asserted.

## Selection record

The [protocol](PROTOCOL.md) and ordered [frame](frame.json) were hashed
before reading target source. Public GitHub metadata, including candidate
test and fixture filenames, informed the two search strata. Each pin
was screened for both mechanisms using bare Git objects. The study
did not consult analyzer output. No case was replaced.

The [ledger](search.json) retains all 80 pins. Of 3,386 first-parent pairs,
3,263 stopped at a mechanical exclusion. The 123 leads comprised 81
batch markers alone, two helper markers alone and 40 with both markers.
Fifty-one histories hit the pair limit, 15 hit the lead limit and 14
ended at a root. Four leads were ineligible due to shared ancestry.
The remaining decisions were 34 source exclusions, four acceptances and
81 skips after a project or group filled. Every lead has a reason.

Names, repository IDs, basenames and tips were screened against earlier
project records. A separate ancestry check compared the 5,485 distinct
commit IDs present in the depth-51 bare stores with repository records,
including earlier search frames. Seven IDs from switchupcb/srt3 occurred
in the previous cdown/srt screen despite distinct catalog identities.
That project was excluded in full. Both the mechanical leads and the
shared revisions remain visible. The offline verifier checks all 3,764
first-parent IDs against earlier HTTP, module, package and batch ledgers.
The ancestry tail after a lead stop is for this check only. Side-branch
history outside the fetch and unrecorded copies remain unknown.

| Group | Case and upstream change | License | Supported Python files per side | Affected | Unaffected | Uncertain |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Batch | [helper_poyo](https://github.com/hackebrot/poyo/commit/c4af13890117d195e4c74537fc623d6249abe5b2) | MIT | 9 | 2 | 22 | 0 |
| Batch | [helper_readsql](https://github.com/AzisK/readsql/commit/745d0f6702f5fd9a13dacd9aff7a05039878bf68) | MIT | 19 | 2 | 15 | 0 |
| Helper | [helper_partial](https://github.com/promplate/partial-json-parser/commit/7539dde18558e6520af9df6c00feabf7021a1e71) | MIT | 13 | 10 | 1 | 3 |
| Helper | [helper_lexer](https://github.com/nginxinc/crossplane/commit/3e616a890e9ad53c236bc934de0e0ed3ad290ee4) | Apache-2.0 | 21 | 35 | 10 | 0 |

Both groups filled. The 100 discovered head definitions include one
direct addition, five nested definitions in readsql and three uncertain
judgments. The IDs count definitions, including nested functions, without
assuming which ones a test runner collects. See [annotations](annotations.json)
for every span, rationale and direct flag. Each operation has a single
unchanged reaching ID and independent unchanged bypass. Other
operation-specific judgments are unknown, even for affected tests.

## Batch witnesses

**[Poyo](helper_poyo.json)** has a parametrized pytest fixture. In
`tests/test_parser.py`, `test_parse_multiline_string` selects
`multiline-string`. The `string_data` fixture at lines 9–13 formats the
path and reads the UTF-8 text. The test passes that text to the package
export `parse_string` at line 95. In `src/poyo/parser.py`, lines 278–280
construct and invoke the parser. Lines 272–274 advance over matches.
The indented folded block beginning on fixture line 2 matches the
multiline rule at line 93 after comment, blank, separator and list
checks fail. Lines 247–254 dispatch via the logging wrapper at line 67.
The nonempty lines reach the comprehension at **231 in both revisions**.
Only the comprehension variable name changes. The tox edit changes
the lint path. The control `test_parse_string_lists` processes lists
and comments without a block scalar header. This exercises a bound
method callback, outside the top-level helper criterion.

**[Readsql](helper_readsql.json)** passes a literal file path through a
nested test helper. In `tests/test_files.py:10–17`, `test_read_file_wrap`
calls a timing-decorated function. The wrapper at `tests/timing.py:10`
invokes it before processing timing records. It supplies
`tests/sql_example.sql` and `inplace=False` to `read_file`. In
`readsql/__main__.py`, the **base loop at 32–33** becomes **the call
at head 32**. The head delegates to the loop in `read` at 76–80.
Both use `readsql/regexes.txt`, whose first rule matches the first
lowercase select in the SQL fixture. The replacement loop processes
matches in the input. The pinned timing file differs only in recorded
durations. The independent `tests/test_strings.py::test_distinct` calls
`read` directly. Neither the file wrapper nor the altered command-line
branches run on that path. The multifile examples supply only Python
paths in preview mode and bypass the changed branches.

## Exported helper witnesses

**[Partial JSON Parser](helper_partial.json)** uses an explicit re-export
and a test wildcard import. `tests/test_examples.py:10,98–99` imports
`fix` via `src/partial_json_parser/__init__.py:2` and calls it with an
opening bracket. In `core/complete.py`, the default ALL mask and
top-level flag reach `_fix` at 15. `complete_any` checks leading blanks
at index zero, then dispatches to `complete_arr`. That routine calls
`skip_blank` at index one, past the input end. The **try statement at
32–36 on both sides** changes from a finally return to an IndexError
handler followed by a return. The version assignment is separate.
`test_fix_fast` passes a mask disabling STR and three incomplete strings
after commas. The truncation at `core/myelin.py:118–128` returns before
`_fix`. Generated values can vary delegation or cause early return in
`test_fine_json`, `test_partial_json` and `test_incomplete_json_faster`.
Those three remain uncertain.

**[Crossplane](helper_lexer.json)** uses the package attribute `parse`
re-exported at `crossplane/__init__.py:2`. In `tests/test_parse.py:489–492`,
`test_config_with_comments` supplies the pinned with-comments configuration
and `comments=True`. In `crossplane/parser.py:52,218–227`, the sole initial
entry binds that filename to `lex`. Calling the generator is insufficient.
The loop in `_parse` at 78 requests the first token and enters the
**file-opening call at lexer.py:148 on both sides**. The head adds a
decoding error policy. The fixture contains an events block, a comment
and an HTTP block. This file-backed helper changes opening the input
before processing individual records. It is counted as a helper only.
Other reaches to the same open require no assumptions about later file
contents. `test_combine_parsed_missing_values` builds a path but passes
only in-memory dictionaries to the combiner at line 891. The added
non-Unicode test is direct. Its binary input is outside the supplemental
text data and unnecessary to establish a direct edit. Both revisions
retain the Apache license and NOTICE.

## Verification

Run `python -m scripts.helper_screen` offline from the repository root.
Each case retains both complete supported snapshots, source hashes, raw
commits, recursive tree entries, license texts, test inventories and
review data. Supplemental files are outside the Python snapshots.
Per revision, combined configuration and fixture data peak at eight
files and 3,290 bytes across the four cases. The verifier checks bounds,
paths, Git identities and supplemental hashes before returning the data.
For a full source replay, pass `--mirrors DIRECTORY` with bare stores
`b01.git` through `b80.git` in frame order, each containing at least the
pinned depth or its root. The replay verifies the histories, mechanical
screens and selected captures. Human interpretation of the traces is
still required for independent review.

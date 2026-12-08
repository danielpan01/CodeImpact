# Ranking tests that supply literal parser input

On the python-bibtexparser full change, all first ten picks reach an edited production operation under the draft labels. Seven of those picks owe their rank to the edited **test module**. With the production edits isolated, the analyzer recommends the same 30 tests for both operations, each with conservative evidence ending at the production module. The raw-entry operation has three string-only false positives. On the historical iniconfig control, the only unchanged test that receives the new parameter row ranks last.

Run `make evaluate-literal-parser-ranking` offline. The first measurement records every pick, score, missed affected ID, uncertain pick, unused slot, path and before/after source location. Both repositories were nominated from the earlier source search. The labels measure source dependency at test-definition level. Independent review is pending. [Protocol](../datasets/literal-parser-ranking-v1/PROTOCOL.md) · [Frozen inputs, settings and hashes](../datasets/literal-parser-ranking-v1/freeze.json) · [Exact budget results](../datasets/literal-parser-ranking-v1/BUDGETS.md) · [First measurement and typed evidence](../datasets/literal-parser-ranking-v1/first-result.json)

## Python-bibtexparser

The complete MIT-licensed captures contain 45 supported Python files per revision and 87 → 88 discovered tests. The unchanged universe contains 87 tests. In both revisions `tests/e2e_example.py::test_example` falls outside filename discovery. The replay verifies the raw commits, first-parent relation, recursive tree hashes, supported blob bytes and SHA-256s, license contents and the auxiliary GBK fixture. [Base 770eb00](https://github.com/sciunto-org/python-bibtexparser/tree/770eb001349dcad48149bc101f07cfc88282d8b3) · [Head 92d38d8](https://github.com/sciunto-org/python-bibtexparser/tree/92d38d8d30c22c7232a3e173e8edb642d6518641) · [Source and provenance](../datasets/literal-parser-ranking-v1/bibtexparser.json) · [Labels and spans](../datasets/literal-parser-ranking-v1/bibtexparser-labels.json)

- **Block-start regex.** In both snapshots `test_entry` calls `_split()` at line 136. The helper at 77–78 constructs the imported `Splitter` with the module's literal `example_bibstr` and calls `.split()`. Construction prepends a newline. At line 257, the base requires a preceding newline for the block-start alternative. The head accepts the same marker immediately after a previous entry. In the normalized literal, the first valid article starts at index 78 with a preceding newline in both revisions. Both scans consume it. The model-only `test_entry_equality` constructs entries and fields directly and bypasses the scan. [Base helper and test](https://github.com/sciunto-org/python-bibtexparser/blob/770eb001349dcad48149bc101f07cfc88282d8b3/tests/splitter_tests/test_splitter_basic.py#L77-L153) · [Head scan and dispatch](https://github.com/sciunto-org/python-bibtexparser/blob/92d38d8d30c22c7232a3e173e8edb642d6518641/bibtexparser/splitter.py#L248-L292)
- **Raw-entry slice.** The article takes the ordinary entry branch. The field scanner returns the position just past the closing brace. For that first article, the constructor receives source slice `[78:652]` before the edit and `[78:651]` after it. The extra character is a newline. Both parameter rows in `test_entry` parse the entire sample and check structured fields, position and line numbers. Neither asserts the raw text. In contrast, both enclosing styles in `test_parse_empty_string` contain only an `@string` definition. They reach the scanner and take `_handle_string`, bypassing the entry slice. [Base slice](https://github.com/sciunto-org/python-bibtexparser/blob/770eb001349dcad48149bc101f07cfc88282d8b3/bibtexparser/splitter.py#L393-L399) · [Head slice](https://github.com/sciunto-org/python-bibtexparser/blob/92d38d8d30c22c7232a3e173e8edb642d6518641/bibtexparser/splitter.py#L393-L399) · [String-only bypass](https://github.com/sciunto-org/python-bibtexparser/blob/92d38d8d30c22c7232a3e173e8edb642d6518641/tests/splitter_tests/test_splitter_string.py#L32-L42)
- **Companion addition.** The new four-row test supplies literal adjacent blocks and asserts each entry's raw text. It gets direct after-only evidence on the full and companion projections. Its independent table supplies no existing definition, so companion-only recall has a zero denominator. The seven unchanged recommendations all end at the test module. The separate relative-file test `test_gbk` has an uncertain production label. Its captured file decodes as expected, but the effective working directory and file identity at runtime are prerequisites. [Added test](https://github.com/sciunto-org/python-bibtexparser/blob/92d38d8d30c22c7232a3e173e8edb642d6518641/tests/splitter_tests/test_splitter_basic.py#L324-L397)

The full pair puts `test_entry` second at score 49 with `test_entry → test_splitter_basic.py::<module>`. Each isolated production hunk puts it seventh at score 40 with `test_entry → test_splitter_basic.py::<module> → splitter.py::<module>`. All three paths have evidence in both revisions. The full graph does preserve the both-revision calls from `test_entry` to `_split` and from `_split` to the `Splitter` class. It has no call edge from the constructed receiver to `Splitter.split`, or from that method to `Splitter._handle_entry`. The raw-entry proof therefore needs a second dispatch step even after the first receiver is resolved. The raw-entry false positives are `test_handles_duplicate_strings`, `test_parse_string_key_val` and `test_parse_empty_string`. Only the first occupies a top-ten slot.

## Historical iniconfig control

The MIT-licensed first-parent pair contains four supported Python files and 23 discovered, unchanged definitions per side, with zero discovery exclusions. In both revisions the local `pytest_generate_tests` supplies literal input/expected pairs to `test_tokenize`. Its helper creates an `IniConfig` with `object.__new__` and calls `_parse(input)`. A nonempty assignment passes through `splitlines(True)` to `_parseline`. For `name: y=5`, the base tries colon-space first. The head tries equals first, sees colon-space in the tentative name and retries with colon-space. Both yield the same key and value. Both calls in `test_parse_empty` loop over zero lines. [Base 6ee30dc](https://github.com/pytest-dev/iniconfig/blob/6ee30dc8261abe1efae3a453501d3e9d82681c82/iniconfig.py#L69-L116) · [Head 625bed8](https://github.com/pytest-dev/iniconfig/blob/625bed8e3bfb8187054ec8e8adca3e426bcc9162/iniconfig.py#L69-L117) · [Source and provenance](../datasets/literal-parser-ranking-v1/iniconfig.json) · [Labels and spans](../datasets/literal-parser-ranking-v1/iniconfig-labels.json)

Only `test_tokenize` gains the companion row `value=xyz:5`. It ranks 23rd of 23 for the full and companion projections, and 19th of 19 for the delimiter projection. The empty-input bypass ranks 18th, 18th and 14th respectively. All three projections put the exception-formatting test `test_ParseError` first. Four production labels are uncertain due to a temporary-file lookup, legacy string-based exception calls or a custom mark requiring external runner behavior. Two of those four are selected by the delimiter-only projection. [Parameter table, helper and bypass](https://github.com/pytest-dev/iniconfig/blob/625bed8e3bfb8187054ec8e8adca3e426bcc9162/test_iniconfig.py#L75-L108)

## Interpretation and next measurement

Both production operations in python-bibtexparser and the delimiter operation in iniconfig have unchanged positives and bypasses. The first result preserves all seven projections, including the unscorable companion-only recall in python-bibtexparser. No unchanged recommendation has a resolved path to the edited method. The benchmark measures static reachability under draft labels. It does not establish which tests would fail at runtime.

The first measurement identified the local helper's fresh constructor result as the next call to investigate, starting with `_split() → Splitter(example_bibstr).split()`. Measure improved production evidence separately from pruning the three string-only raw-entry recommendations. Use the model-only bypass and the iniconfig companion-only row as controls. [Exact selections, misses and uncertainty by budget](../datasets/literal-parser-ranking-v1/BUDGETS.md)

## Fresh receiver audit

The captured class explains how the test would reach the changed regex with ordinary imports. Both snapshots leave an earlier import-time dependency unresolved. The source supports the existing test-to-helper and helper-to-class edges. It does not establish the identity of the live `split` method strongly enough to add the next edge. The original engine and labels therefore remain the comparison point. [Frozen snapshots, auxiliary workflow and Git receipts](../datasets/literal-parser-ranking-v1/bibtexparser.json)

| Step | Source evidence in both revisions |
| --- | --- |
| Test and helper | `tests/__init__.py` and `tests/splitter_tests/__init__.py` are empty. In `test_splitter_basic.py`, line 10 explicitly imports `Splitter` and line 12 assigns the literal `example_bibstr`. Both expected rows call `_split()` at 136. Its sole return at 78 immediately calls `.split()` on `Splitter(example_bibstr)`. The graph's call evidence points from line 136 to helper lines 77–78 and from 78 to the class at 23–458 in each revision. |
| Local construction | `Splitter` has no explicit base, metaclass or decorator, and defines no `__new__`, `__getattribute__` or `__getattr__`. In lines 33–45 the constructor prefixes a newline to the literal, initializes scanner state and invokes `self._reset_block_status(current_char_index=0)`. The local implementation at 47–56 assigns state on the receiver. Neither method assigns `self.split` or passes the receiver to an external callback. With these bindings intact, ordinary attribute lookup binds the plain function at 248 to the newly constructed instance. There is no captured assignment to the class or instance attribute `split` in either tree. |
| Earlier package initialization | Line 9 of the test imports `bibtexparser.library`. On a fresh import Python initializes the parent package first. Its line 2 imports the middleware package, which loads `latex_encoding` at lines 6–9. That module eagerly imports `pylatexenc`, `pylatexenc.latex2text` and `pylatexenc.latexencode` at lines 6–12. On the workflow's Python 3.7–3.11 versions, imported classes also enter the evaluated annotations at lines 93 and 158. Encoder/decoder construction inside middleware method bodies is a separate, deferred operation. Later the parent imports `entrypoint` at line 4, whose line 7 imports `.splitter.Splitter`. |
| Missing prerequisite | `setup.py:38–40` specifies `pylatexenc>=2.10`. The captured workflow installs the test extra. Neither recursive tree supplies the installed distribution, a lock identifying its implementation, or a verified initial module cache. Initialization of that dependency can fail or affect which module a later import finds, for example through the Python module cache. No captured source demonstrates such a replacement occurred. The missing evidence is that normal completion leaves the later child-module and class bindings intact. Treating a minimum version as an implementation pin would leave that question unanswered. |
| Later dispatch | With the captured receiver and literal, the first ordinary article matches the block scan at 256–257, starts at index 78, and takes the entry branch at 289. Reaching the raw slice at 398 additionally requires binding `self._handle_entry` at 289 to the plain method at 360 and taking the successful entry-construction route. The original graph has no such call edge. The string-only controls still take `_handle_string` on the source trace. |

The initializer, test imports and local construction are the same on both sides. The isolated block-start projection changes only line 257. The analyzer's ordinary dotted-name resolver accepts a name or an attribute chain rooted in a name. The outer attribute here is rooted in a call expression. Visiting the inner call still records the constructor edge. Token spelling or the existence of `Splitter.split` cannot by itself justify the missing edge. [Base test](https://github.com/sciunto-org/python-bibtexparser/blob/770eb001349dcad48149bc101f07cfc88282d8b3/tests/splitter_tests/test_splitter_basic.py#L77-L136) · [Head constructor](https://github.com/sciunto-org/python-bibtexparser/blob/92d38d8d30c22c7232a3e173e8edb642d6518641/bibtexparser/splitter.py#L23-L56) · [Middleware imports](https://github.com/sciunto-org/python-bibtexparser/blob/92d38d8d30c22c7232a3e173e8edb642d6518641/bibtexparser/middlewares/latex_encoding.py#L1-L19) · [Dependency requirement](https://github.com/sciunto-org/python-bibtexparser/blob/92d38d8d30c22c7232a3e173e8edb642d6518641/setup.py#L38-L46)

### Picks and evidence

For the isolated regex change, the exact picks at 1, 3, 5 and 10 slots are the corresponding prefixes below. Every pick has score 40 and the same kind of both-revision witness, from the test through its own module to `bibtexparser/splitter.py::<module>`. All ten are draft affected. The resolved-only ranking uses zero slots at every budget. No recommendation gained evidence, moved rank, or displaced another test. [Full stable IDs, misses and uncertainty for all seven projections](../datasets/literal-parser-ranking-v1/BUDGETS.md) · [Before/after edge locations](../datasets/literal-parser-ranking-v1/first-result.json)

| Slots | Additional picks in order | Cumulative draft recall |
| ---: | --- | ---: |
| 1 | `test_string_interpolation_middleware_interpolates_string` | 1/29 |
| 3 | `test_warning_is_raised_if_enclosings_are_removed`, `test_int_months` | 3/29 |
| 5 | `test_long_string_months`, `test_short_string_months` | 5/29 |
| 10 | `test_comments`, `test_entry`, `test_failed_block`, `test_handles_duplicate_entries`, `test_handles_duplicate_strings` | 10/29 |

`test_entry` remains seventh on both isolated production edits, with the production-module witness, and second on the full and companion edits, with score 49 and the test-module witness. The model-only `test_entry_equality` stays unselected. Under the raw-entry projection, the three string-only false positives retain ranks 10, 28 and 29 for `test_handles_duplicate_strings`, `test_parse_empty_string` and `test_parse_string_key_val` respectively. The historical iniconfig companion projection still puts `test_tokenize` 23rd at score 50 and misses it at every requested budget.

A useful next accuracy case would have a local class or a passively initialized package, a source-visible constructor and an explicit method-shadow bypass. That would isolate receiver lookup from dependency initialization before revisiting this repository.

## Authored immediate-receiver benchmark

Run `make evaluate-fresh-method-budget` to replay five independent base/head pairs.
Each pair edits only the return expression of `reader.py::Reader.scan`. The two
test definitions are identical across all ten snapshots. The labels and the
predecessor's picks were frozen on `7096f71172d5c6957ab5095e5407bd3c4ef15aa4`
before the resolver was edited. These are authored source-reachability labels.
Independent review is pending. [Inputs and labels](../datasets/fresh-method-budget-v1/freeze.json)

In the positive, `test_reader.py:9` calls `read` and
`reader.py:10` evaluates `Reader("record").scan()`. The class uses ordinary
construction. Its initializer writes the string to the fresh object's `text`
field. Its instance dictionary has no `scan` entry and class lookup finds the
plain function at lines 5–6. These facts hold in each revision. The new call
edge records line 10 and target lines 5–6 on both sides. The original
constructor edge still points from line 10 to the class at lines 1–6.
All earlier graph edges and source locations survived. The recommendation
previously ended at `reader.py::<module>`. It now reaches the edited method.
[Predecessor evidence](../datasets/fresh-method-budget-v1/first-result.json) · [Successor evidence](../datasets/fresh-method-budget-v1/successor.json)

The combined ranking in **each** pair picks exactly `test_reader.py::test_read`
at K=1, 3, 5 and 10. That leaves 0, 2, 4 and 9 slots unused respectively.
`test_reader.py::test_bypass` only calls the unchanged marker and is always
unselected. No combined list misses an affected ID or displaces a pick.

| Authored pair | Draft label for the pick | Predecessor → successor score | Evidence at all four budgets |
| --- | --- | --- | --- |
| Plain class | Affected | 36 → 71 | The resolved-only list gains the pick and recovers its sole miss. The conservative-only list loses the pick and now misses that same ID. |
| Instance shadow | Unaffected | 37 → 37 | The constructor installs another bound method under `scan`. The pick keeps its module fallback. |
| Replacement construction | Unaffected | 39 → 39 | `__new__` returns an alternative receiver. The pick keeps its module fallback. |
| Ambiguous binding | Uncertain | 38 → 38 | An external flag chooses the class. The pick keeps its module fallback. |
| Opaque initialization | Uncertain | 36 → 36 | The uncaptured import executes during initialization. The pick keeps its module fallback. |

For the last four rows the resolved-only list is empty and the conservative-only
list contains the combined pick. Each has zero draft-affected definitions, so
its recall denominator is zero. Across the five independent pairs combined
precision is 1/3 on classified picks, recall is 1/1, and two picks are uncertain
at every budget, for both engines. The four control reports, including their
graph digests, are byte-equivalent after the existing elapsed-time exclusion.

The successor gate also compares all seven real parser projections with the
original literal-parser result, including full report digests, typed witnesses,
scores, picks, misses and unused slots. No real pick or path changes.
Python-bibtexparser's isolated block-start `test_entry` remains seventh with
score 40. Its eager package initialization reaches uncaptured
`pylatexenc` before the class binding can be established. The next useful
measurement is a fresh real change with source-visible construction and
initialization, and at least two tests competing for the first slot.
[Real evidence and exact budgets](../datasets/literal-parser-ranking-v1/BUDGETS.md)

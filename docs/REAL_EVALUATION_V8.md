# Fresh-repository evaluation v8

The first v8 measurement covers four changes across three previously unused
MIT-licensed repositories. Two changes left the test tree intact and two
changed production and test source together. V7 serves as regression data
because it informed analyzer development. Pathvalidate was also excluded.
The protocol specifies the repository order, cutoff, eligibility criteria
and stopping rule. The ledger records the revisions inspected and the reasons
for selection or exclusion. [Protocol](../datasets/real-v8/PROTOCOL.md) ·
[Selection ledger](../datasets/real-v8/selection.json)

The freeze binds the complete supported Python snapshots, both Git trees,
license text, source hashes, discovery inventory, engine identities and
source-only review pack. All 129 head test definitions have a source rationale:
63 affected, 63 unaffected and three uncertain. The discovery audit found 129
test-shaped definitions in each revision across the four changes, zero outside
discovery and zero unparseable Python files. Parameter rows count together
as one test definition. Labels are drafts and independent review is pending.
[Frozen inputs](../datasets/real-v8/freeze.json) ·
[Source-only review pack](../datasets/real-v8/REVIEW.md)

## Engine and baseline results

The replay evaluates both frozen analyzer configurations and the existing
one-hop changed-module baseline. The latter selects tests in changed files
and tests whose modules explicitly import a changed production module. The
earlier analyzer configuration disables the guarded-write rule. Running
the actual archived CodeImpact engine at `9064e24` independently reproduced
all four earlier report digests. The gate validates the evidence and revision
for each analyzer recommendation and compares the complete measurement to
the first result. [Engine hashes and settings](../datasets/real-v8/engines.json)

The two analyzer revisions produced identical selections and evidence in every
case. They share one row below. Counts are per test definition per change.
Uncertain columns give selected / unselected. Precision excludes uncertain
labels. The JSON receipt lists the selected and missed IDs for each method,
case, repository and change group. [First measurement](../datasets/real-v8/first-result.json)

| Scope | Method | Selected / discovered | TP | FP | FN | TN | Uncertain | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| classify_cached_key | Both analyzers | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| classify_cached_key | One-hop | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| identify_env_shebang | Both analyzers | 32/36 | 4 | 26 | 0 | 4 | 2/0 | 13.33% | 4/4 |
| identify_env_shebang | One-hop | 28/36 | 4 | 23 | 0 | 7 | 1/1 | 14.81% | 4/4 |
| ini_parser_extraction | Both analyzers | 24/24 | 23 | 1 | 0 | 0 | 0/0 | 95.83% | 23/23 |
| ini_parser_extraction | One-hop | 24/24 | 23 | 1 | 0 | 0 | 0/0 | 95.83% | 23/23 |
| ini_path_protocol | Both analyzers | 24/24 | 21 | 3 | 0 | 0 | 0/0 | 87.50% | 21/21 |
| ini_path_protocol | One-hop | 24/24 | 21 | 3 | 0 | 0 | 0/0 | 87.50% | 21/21 |

| Scope | Method | Selected / discovered | TP | FP | FN | TN | Uncertain | Precision | Recall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| pytest-dev/iniconfig | Both analyzers | 48/48 | 44 | 4 | 0 | 0 | 0/0 | 91.67% | 44/44 |
| pytest-dev/iniconfig | One-hop | 48/48 | 44 | 4 | 0 | 0 | 0/0 | 91.67% | 44/44 |
| asottile/classify-imports | Both analyzers | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| asottile/classify-imports | One-hop | 45/45 | 15 | 29 | 0 | 0 | 1/0 | 34.09% | 15/15 |
| pre-commit/identify | Both analyzers | 32/36 | 4 | 26 | 0 | 4 | 2/0 | 13.33% | 4/4 |
| pre-commit/identify | One-hop | 28/36 | 4 | 23 | 0 | 7 | 1/1 | 14.81% | 4/4 |
| production-only | Both analyzers | 69/69 | 36 | 32 | 0 | 0 | 1/0 | 52.94% | 36/36 |
| production-only | One-hop | 69/69 | 36 | 32 | 0 | 0 | 1/0 | 52.94% | 36/36 |
| paired | Both analyzers | 56/60 | 27 | 27 | 0 | 4 | 2/0 | 50.00% | 27/27 |
| paired | One-hop | 52/60 | 27 | 24 | 0 | 7 | 1/1 | 52.94% | 27/27 |
| overall | Both analyzers | 125/129 | 63 | 59 | 0 | 4 | 3/0 | 51.64% | 63/63 |
| overall | One-hop | 121/129 | 63 | 56 | 0 | 7 | 2/1 | 52.94% | 63/63 |

The two analyzers selected all 69 tests on the production-only changes,
including 32 draft false positives. Broad selection therefore persisted even
when the test files were identical. The one-hop baseline selected four fewer
definitions overall, all in Identify's CLI tests: three draft false positives
and one uncertain test. All three methods selected all 63 affected tests.

## Largest error groups

**Classify-imports accounts for 29 of 59 analyzer false positives**, all
with conservative module/import evidence. The edit replaces a local key
descriptor with `functools.cached_property` on the two import record classes.
`test_import_import_key` exercises the edited descriptor directly.
`test_import_import_repr` reads the AST node's names to format the object and
does not read its key. Its recommendation follows the test module to the
production module. Two more false positives, `test_application_directories`
and `test_application_directory_case`, use `Settings` to classify temporary
directories. Their evidence passes through `Settings` to the module containing
the descriptors. [Case and source rationales](../datasets/real-v8/cases/classify_cached_key.json)

**Identify accounts for 26 false positives**, with 14 conservative explanations
and 12 resolved call paths. Both filename-only CLI tests pass the literal
`--filename-only` flag. The CLI chooses `tags_from_filename`; their
recommendations follow `main` and its module import to the changed shebang
parser's module. In contrast, `test_file_not_found` relies on a relative
path's absence and carries an uncertain label. Among the resolved paths,
`test_tags_from_path_directory` reaches a directory-mode early return before
shebang parsing. The call graph also contains the later call chain from
`tags_from_path` to `parse_shebang`. The affected executable-file test takes
that chain with an actual env shebang in its source fixture.
[Case and source rationales](../datasets/real-v8/cases/identify_env_shebang.json)

The two iniconfig changes account for four false positives. In the paired
extraction, `test_ParseError` constructs an exception and checks its string.
Its recommendation ends at the changed test module. For the production-only
path change, two false positives have module evidence. The third,
`test_tokenize`, has a resolved path through `parse_lines` to `ParseError`,
but its inputs are successful parse rows. [Path protocol](../datasets/real-v8/cases/ini_path_protocol.json) ·
[Parser extraction](../datasets/real-v8/cases/ini_parser_extraction.json)

## Next accuracy milestone at first measurement

Start with Identify's two explicit filename-only CLI tests. Verify in both
revisions that the literal switch binds the callable to `tags_from_filename`,
that package initialization is independent of the shebang edit and that every
other path is accounted for. Use the executable env-shebang case as a positive
control and preserve the uncertain relative-path case. Pin any subsequent
improvement separately. Classify-imports descriptor consumers are a second
candidate. Once v8 guides a refinement, use a new sample to measure its
generalization. The four purposively selected changes and draft labels limit
how far the current precision and recall estimates can be applied.

## Offline replay

```sh
make evaluate-real-v8
PYTHONHASHSEED=173 .venv/bin/python -m scripts.evaluate_real_v8 --reverse
```

Both commands validate the frozen inputs, compare the recomputed result with
the pinned first measurement and write `reports/real-v8-evaluation.json`.
The second reverses the case order and each snapshot's file order. CI runs
the standard target alongside v6, v7 and the Schema validation gate.

## Identify filename-only CLI dispatch

The successor measures the analyzer against the same v8 sources and draft
labels. V8 informed this rule and now serves as regression data. Independent
label review remains pending. The default full test suite remains the merge gate.

| Scope | Selected | TP | FP | FN | TN | Uncertain selected / unselected | Classified precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Identify, frozen | 32/36 | 4 | 26 | 0 | 4 | 2/0 | 4/30 (13.33%) | 4/4 |
| Identify, successor | 30/36 | 4 | 24 | 0 | 6 | 2/0 | 4/28 (14.29%) | 4/4 |
| V8, frozen | 125/129 | 63 | 59 | 0 | 4 | 3/0 | 63/122 (51.64%) | 63/63 |
| V8, successor | 123/129 | 63 | 57 | 0 | 6 | 3/0 | 63/120 (52.50%) | 63/63 |

**Removed in both revisions**

| Definition in `tests/cli_test.py` | Literal argv | Effect of the selected callable |
| --- | --- | --- |
| `test_identify_cli_filename_only` | `('setup.py', '--filename-only')` | The `.py` extension yields `python` and `text`. The CLI sorts the tags, prints the JSON array and returns zero. |
| `test_identify_cli_filename_only_unidentified` | `('x.unknown', '--filename-only')` | The filename and extension have no entry. The empty set takes the return-one branch without printing. |

Each previous recommendation scored 30 with both-revision conservative evidence
through `test → identify/cli.py::main → identify/cli.py::<module> → identify/identify.py::<module>`.
There were zero additions and zero reroutes. All 30 retained Identify rows keep
their scores, edge IDs, source ranges and revision evidence. The other three
case reports reproduce their complete frozen digests. The successor receipt
lists the removed rows, individual before/after edge locations, selected IDs,
case metrics and stable report hashes. [Separate successor receipt](../datasets/real-v8-successors/filename-dispatch-v1.json)

**Dispatch and initialization.** The base is `437ef92fd9331c0be3ec47eecc81aaa19971896e`
and the head is `90c7a1e580be5ccc6dde03456e79928d830fad81`. In both revisions
the test module imports the owned CLI, creates one literal argv tuple, calls
`main`, reads `capsys` and compares primitive results. The fresh standard
`ArgumentParser` registers one `store_true` option and a required positional
`path`. Its long-option spelling supplies the destination name. The flag
selects `identify.tags_from_filename` before the single `sorted(func(args.path))`
call. That reader (lines 86–105) splits the path lexically, reads the built-in
filename and extension tables, and updates a fresh set. Neither filename causes
a filesystem read. Without the flag the CLI selects `tags_from_path`, whose
executable-file branch can open a file and invoke the changed shebang parser.
[Base CLI source](https://github.com/pre-commit/identify/blob/437ef92fd9331c0be3ec47eecc81aaa19971896e/identify/cli.py#L10-L31) ·
[Head filename reader](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/identify/identify.py#L86-L105) ·
[Head CLI assertions](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tests/cli_test.py#L13-L24)

The owned package initializer is empty. Production initialization imports the
extension and interpreter data, builds the tag sets and compiles two license
normalization regexes. The changed production statements are inside
`parse_shebang` (lines 178–202). The other edit adds two literal byte-input
rows to its own parameterized test. The CLI tests share neither that parameter
nor a fixture supplied by that test module. The proof checks the audited
production and collection syntax in each revision, including the test module
imports and the plain `capsys` signature. A different parser action, dispatcher,
initialization, collection hook, helper call or unknown argument keeps fallback.
Direct changes and other seeds still participate in the ordinary graph traversal.
[Production and test diff](https://github.com/pre-commit/identify/commit/90c7a1e580be5ccc6dde03456e79928d830fad81)

**The omitted eager import matters.** Production eagerly imports
`identify.vendor.licenses`. The frozen capture excludes `vendor/`; the
335,105-byte module also exceeds the 200,000-byte per-file limit. Both
pinned recursive Git trees contain the empty package initializer and the
same licenses blob, `14ebfb3ea35e1cc3ff0ff401d91c0d32e99922a6`, in
tree `85924bf2dee1ed7ffa7f2c0b8a746e6429ee1e20`. Independent inspection
of the blob as text matched its Git object hash and SHA-256
`8ec02badbeffe6a7616e4788ac349c35686cf486754c4c3f27cd66d39159401c`.
Its entire AST is a future-annotations import and a tuple assignment with
35 pairs of literal strings. The only consumer reads it inside `license_id`;
the optional `ukkonen` import is local to that function.
[Audited blob](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/identify/vendor/licenses.py) ·
[Frozen tree inventories](../datasets/real-v8/provenance/identify_env_shebang.json)

GitHub PR analysis, local Git comparisons and offline replay obtain both
subtree hashes from the pinned trees. They check the ordinary file modes, both blob identities and the
audited project configuration. The package registers the console entry point
and the tox command invokes pytest under coverage. The analysis assumes normal
standard-library and pytest fixture behavior. An upload carries no trusted
Git metadata. If the import is missing, both recommendations stay selected.
A fully source-visible empty initializer and bounded literal-only data module
can establish the same fact from uploaded source. No upstream code was executed,
and the capture size limits still apply. [Package configuration](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/setup.cfg) ·
[Test configuration](https://github.com/pre-commit/identify/blob/90c7a1e580be5ccc6dde03456e79928d830fad81/tox.ini)

**Retained controls.** The ordinary `test_identify_cli` and uncertain
`test_file_not_found` keep their score-30 CLI fallback. The uncertain
`test_parse_shebang_from_file_does_not_exist` retains its score-72 path.
Their relative paths supply no proof of filesystem state. The affected
`test_tags_from_path_file_with_shebang_executable` retains its score-62
resolved chain through `tags_from_path → parse_shebang_from_file → parse_shebang`.
The edited parameterized test retains direct changed-test evidence and score 90.

**Replay.** `make evaluate-real-v8` runs the original, byte-verified CodeImpact
analyzer entry point in an isolated interpreter. Its shared engine files,
settings and resulting report must still match the frozen hashes. The new CI
gate runs `make evaluate-real-v8-filename-dispatch`. It validates the same
provenance and labels, verifies every recommendation and reconstructs each old
stable report by restoring exactly the reported removals and derived counts.
[Preservation record](../benchmarks/filename-dispatch-v1-preservation.json) ·
[Validated results](VALIDATION.md#identify-filename-only-dispatch)

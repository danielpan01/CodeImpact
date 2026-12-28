# Closing companion-test and helper paths

The [25 supported Horizon projects](../horizon-v1/FRESH_ERRORS.md) now count
as development data. The linked inventory retains every original test ID,
rank, revision range, uncertainty and review disagreement. The [frozen
witnesses](../horizon-v1/fresh-first.json) remain available under each
case's `reference.reference.witnesses`. The isolated `closed-call` pass
withdraws **six of 45** primary draft extras across two projects. Five of
34 conservative and one of 11 resolved recommendations qualify.
No affected, uncertain or unclassified selection is withdrawn. The 39
remaining extras comprise 29 conservative paths and ten resolved paths.

## Isolated effect

Both sides of the table use the same Horizon order before and after the six
verified deletions, filtered before cutting. Counts are affected / unaffected /
uncertain picks. The new dependency rules are excluded here.

| Budget | Whole head before → after | Unchanged before → after |
| --- | --- | --- |
| 1 | 18/3/1 → 18/3/1 | 15/5/1 → 16/4/1 |
| 3 | 40/15/1 → 42/12/1 | 36/17/1 → 38/13/2 |
| 5 | 55/27/1 → 57/22/2 | 51/28/1 → 53/22/2 |
| 10 | 88/40/2 → 88/34/2 | 77/40/2 → 77/34/2 |
| All | 99/45/3 → 99/39/3 | 87/45/3 → 87/39/3 |

Unchanged classified precision moves from 87/132 (65.91%) to 87/126
(69.05%). Recall stays at 87/119. The extra affected items visible at small
budgets already had paths. These are draft judgments with no human approval
or observed runtime outcome. The shared closure constraint exercised two
real projects. Each particular guard shape has one real example.

## Evidence boundary

[Inference](../../scripts/prism_cut.py) walks local function uses forward.
[Verification](../../scripts/prism_cut_check.py) masks the claimed edits,
checks all remaining syntax for equality and computes a separate graph
of possible consumers. It checks dominating guards with an independent
signature binder. Both use a [finite vocabulary and output
format](../../scripts/prism_cut_contract.py). The surrounding experiment
authenticates both commits and runner inventories and compares graph
closures. Missing runner data, another reachable changed declaration,
a prior veto, aliases outside the grammar, unresolved callbacks or extra
startup activity retain the prior recommendation.

Assume isolated execution with a clean project root, normal builtins,
standard Python import behavior, ordinary pytest and unittest collection
and compatible installed dependencies. Django imports, SRT data operations
and standard library calls are limited to the declared external vocabulary.
No ambient plugins, prior test contamination, custom loader or filesystem
overlay is modeled. No installation, file read from an analyzed path or
target execution occurs. A normalized data path needs identical ordinary
Git blob identity or absence on both sides. The proof records that identity
in each side's `data` map. A binary deserializer falls outside this contract.

At most ten source files, 16 producer functions, four changed expressions,
32 traversal nodes, 2,048 available graph edges and 32 evidence steps per
side. The general inherited syntax limits also apply. The call list is an
overapproximation of possible consumer sites in lexical order. Guards
identify the specifically excluded use. These sites do not assert runtime
scheduling or termination.

## Exact queues

### [horizon_088](../horizon-v1/screen/horizon_088.json)

Prefix every ID below with `tests/test_srt_equalizer.py::`. Whole-head
ranks include the direct edit. Remove the first row to obtain the unchanged
list in each column. The five deleted witnesses were each the given test
→ `tests/test_srt_equalizer.py::<module>` on both sides.

| ID suffix | Before | After | Source finding in both revisions |
| --- | ---: | ---: | --- |
| `test_split_subtitle_punctuation_keeps_latin_quotes_with_punctuation` | 1 | 1 | Added test at head 89–133. Literal parameter registration and a deferred body. |
| `test_load_srt` | 2 | — | Line 27 passes the unchanged Git blob at `tests/gwb.srt` through normalization. |
| `test_load_srt_file_not_found` | 3 | — | Line 34 supplies `notavailable.srt`, absent from both trees. |
| `test_path_validation_security` | 4 | — | Lines 13, 16 validate paths. Only 20 requests loading, with absent `non_existent.srt`. |
| `test_split_subtitle` | 5 | — | Line 45 uses the default greedy option. Guard 77 excludes call 83. |
| `test_split_subtitle_halving` | 6 | — | Line 97 → 142 supplies halving. Guard 79 excludes call 83. |
| `test_split_subtitle_punctuation` | 7 | 2 | Keeps punctuation path. |
| `test_split_subtitle_punctuation_keeps_quotes_with_punctuation` | 8 | 3 | Keeps parameterized punctuation path. |
| `test_whisper_result_to_srt` | 9 | 4 | Uncertain binary input retained. |

The wildcard at line 7 resolves to `src/srt_equalizer/srt_equalizer.py`.
The read path at 28–32 uses the validator at 10–25 and no splitter.
The two string options either return earlier at 72–75 or exclude the
punctuation call. Both regex operands in `split_by_punctuation` at
186 → 187 and 201 → 202 are therefore bypassed. No unchanged test can
request the new declaration through an accepted setup, fixture or alias.

### [horizon_333](../horizon-v1/screen/horizon_333.json)

Prefix every ID below with `tests/test_queryset_utils.py::`. Remove the
first row for the unchanged pool.

| ID suffix | Before | After |
| --- | ---: | ---: |
| `TestAnnotateReturnValue.test_annotate_return_value` | 1 | 1 |
| `TestMakeMockInBulkDict.test_make_mock_in_bulk_dict` | 2 | 2 |
| `TestMakeMockInBulkDict.test_make_mock_in_bulk_dict_empty_args` | 3 | — |

The original resolved edge goes directly from the last test to
`djangomockingbird/queryset_utils.py::make_mock_in_bulk_dict`. The
package publishes child modules only. Repeated sibling requests cannot
replace the imported child at test line 1. In both revisions lines 42–43
create and pass a fresh empty list. The length check at 27 enters line
28 and excludes the changed iterable at 30 (`args[0]` → `args`). A
consumed iterator would require different reasoning. The other edited
method at 57–61 belongs to a separate TestCase without setup.

## Why the other 39 stay

The [original per-ID source notes](../horizon-v1/FRESH_ERRORS.md) give
both sides of every group. Each row below counts each test once.

| Horizon case | Count | First unresolved obligation or competing path |
| --- | ---: | --- |
| 295 | 11 | CDI factory registration and receiver-specific policy dispatch. |
| 206 | 6 | External fixture and namespace delivery before parser rejection. |
| 339 | 5 | Prior decisions protected. Zero watch interval alone cannot rule out every stop or cleanup path. |
| 130 | 5 | Imported release literal changes independently. A masked label does not establish an inert version read or rule out Sphinx activation. |
| 234 | 4 | All call the edited companion helper `make_polluted_suite`. B and reconciliation count them affected. Preserve the primary labels and the dependency. |
| 152 | 3 | Need precise typing conversion failures before the new message loop in the callback passed to `assertRaises`. |
| 174 | 2 | Need verified plugin loading, invalid option rejection and a closed outer collection. |
| 037 | 1 | Mocked frame acquisition requires patch lifetime and no later factory use. |
| 048 | 1 | Need conftest client identity and proof that the lambda exits before the SDK header on every invocation. |
| 129 | 1 | Need active dictionary keys, boundaries and replacement callback demand after setup and cache lookup. |

For [CDI](../horizon-v1/screen/horizon_295.json), the test fixture at
34–47 supplies a container and default scope. In `src/cdi/_scope.py`
80 selects the default, 108 propagates it when forking, 159 installs
the lifetime variant and 338 dispatches on the active receiver.
The lifetime control at 210–220 caches one specialization and requests
a different one in the child. The parent lookup at 158–161 → 155–159
precedes the edited construction at 165–167 → 167–170. The old local
import at 153 also changed. Basic and generic requests, parent selection,
transient handling, unsupported types and context-variable or thread
activity do not themselves establish use of that lifetime receiver. The
explicit evaluation policy at 235–240 supplies another receiver. A safe
cut would have to close registration, recursive factory resolution and
all alternate scopes, including the threaded fixtures.

For [SphinxConfig](../horizon-v1/screen/horizon_206.json), the conftest
loads an external plugin. Under normal parser and temporary-path behavior
the invalid style stops at 146, absent namespaces at 221 or 334, and
comma rejection at 272. Valid project and override inputs supply the
expected keys. The affected email-only input reaches the author error
at 279 after key translation at 308–313. A class witness alone cannot
resolve the plugin fixture, file delivery, superclass parser, and all
three changed error sites at 156–164 and 279.

Run `.venv/bin/python -m pytest --no-cov tests/test_prism_cut.py` for the
authored, mutated, order-reversed and complete previous-panel controls.

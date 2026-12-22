# Retry limits across repeated wrapper calls

**Keep the candidate offline.** Two existing Backoff recommendations
gain call-site evidence. They move into slots that already held affected
tests. The fresh Riprova change has room for a gain, but all three
reports are identical. No fresh affected selection or increase in
affected slots occurred against either reference.

[Source trace](TRACE.md) · [Exact picks, displacements and missed IDs](PICKS.md) ·
[Precision and recall](BUDGETS.md) · [First result](first-result.json) ·
[Search protocol](PROTOCOL.md) · [Ledger](search.json) ·
[Drafts](labels.json) · [Trials](resources.json)

## What changed

The shipped reference is merged main
`0fabaf2c95f1df5f74737f90e7f5883c369ee5d6`. The previous reference is the
[retry wrapper experiment](../retry-wrappers-v1/README.md). Its original
218-case bytes were reproduced before edits. The new 242-case replay
adds 23 authored cases and one fresh project. All prior cases are
development or regression evidence. All labels remain drafts pending
independent review.

| Whole head | Shipped | Previous | Candidate |
| --- | ---: | ---: | ---: |
| Backoff limits, callable rank | 27 | 27 | 1 |
| Backoff limits, literal rank | 36 | 36 | 2 |
| Backoff limits, affected at 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 |
| Backoff give-up, affected | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 | 1 / 3 / 5 / 10 |
| Cachetools, affected | 1 / 3 / 5 / 8 | 1 / 3 / 5 / 9 | 1 / 3 / 5 / 9 |
| Humanize, affected | 0 / 0 / 1 / 2 | 1 / 2 / 2 / 3 | 1 / 2 / 2 / 3 |
| Riprova, affected | 0 / 2 / 2 / 6 | 0 / 2 / 2 / 6 | 0 / 2 / 2 / 6 |
| Riprova, affected misses | 9 / 7 / 7 / 3 | 9 / 7 / 7 / 3 | 9 / 7 / 7 / 3 |
| All cases, affected selected | 247 | 248 | 248 |
| All cases, uncertain selected | 292 | 292 | 292 |

Counts include overlapping case/test pairs. There is no affected
or uncertain loss and no per-case affected slot loss at any K, in
either pool. Both new focal pairs have unchanged test definitions.
Uncapped precision and recall on Backoff limits stay 50/59 and 50/50.
On Riprova they stay 9/56 and 9/9. All measured Riprova ranks,
including the decorated caller at 15, are unchanged.

* Relative to previous, membership is unchanged everywhere. Nine
  witnesses change, two in Backoff and seven for
  `test_calls.py::test_reuse` in `cell-literal`, `cell-once`, `cell-pure`,
  `cell-separate`, `cell-sync_isolated`, `cell-time` and `cell-twice`.
  Only Backoff limits changes budget membership.
* Relative to shipped, there are 48 replacements in total. All twelve
  removals and the single addition are inherited. The removals are
  `test_clock.py::test_value` in the direct, ordinary, readers and
  standard guarded controls, `test_display.py::test_message` in the
  import-cache, inert, namespace and reverse initialization controls,
  and four `tests/test_i18n.py` IDs in `init_guard` —
  `TestActivate.test_en_locale`, `TestActivate.test_none_locale`,
  `test_intcomma` and `test_naturaldelta`. The addition is
  `retry-setup`'s `test_attempt.py::test_attempt`. The full Humanize,
  Cachetools and earlier Backoff give-up reports match previous.

## Proof boundary

The [offline candidate](../../scripts/retry_cells.py) calls its parent
once. It considers unchanged top-level tests with an existing bilateral
module fallback. It requires the same file set, no removed symbols,
at most 20 files and 120,000 source characters per side, a single
changed synchronous exception retry wrapper and at most 80 candidate
tests. Larger or unrelated changes leave the parent report untouched.

The [library checks](../../scripts/cell_library.py) require the
Backoff-style package layout, explicit exports and supported AST
shapes for the factory, dispatch, defaults, helpers, handlers, wait
generators, returned functions and loop. Roots and local names can
vary. The [client checks](../../scripts/cell_calls.py) accept a
straight-line subset with one or two applications and at most two
ordered calls, each bounded to eight attempts. A known literal, a
constant-returning function or a private finite list supplies the
limit. Only deterministic clock stubs qualify for elapsed-time proofs.
No concurrency, reentrancy, arbitrary callbacks, dynamic import
machinery or external monkeypatches are modeled.

An edge requires a local/cell storage transition, a resolved invocation
in each revision and corroborating graph evidence on both sides. The
replay re-parses each side, checks every location and validates all
surviving paths. Multiple calls contribute separate source locations
on one edge. Repeated attempts do not add callers to the score. Async
bypasses are source records only. Base dispatch uses a function-local
async import, so the proof does not invent a module import edge.
Ambiguous paths and independent recommendations retain their evidence.
This intentionally leaves false positives. There is no production
change to the graph, ranking, discovery or public schema.

## Source selection and limitations

The [protocol](PROTOCOL.md) pinned twelve previously unused projects
and bounded the first-parent scan to 120 pairs per project. The
[candidate freeze](freeze.json) preceded source review. Of 573 pairs,
312 lacked a changed shared non-test source, 170 lacked a screened
limit edit, 28 were outside the test count range, nine failed parsing
and two lacked two unchanged tests. All 52 leads remain in the ledger.
The first qualified, so 51 were left unreviewed. A second scan of the
bare histories reproduced every decision. No upstream checkout, install,
import or test execution was used.

The [Riprova snapshots](riprova_timeout.json) include both raw commit
receipts, complete trees, all 38 Python files per revision, source
hashes, discovery and the [MIT license](riprova.LICENSE). The
[validation freeze](validation-freeze.json) locks the search, labels,
source and costs before measuring recommendations. An initial assertion
on the opening regression case compared volatile elapsed times. The
harness now excludes elapsed time from that comparison. No validation
case had been scored and the frozen candidate and inputs stayed intact.

The predeclared search admits a single call reaching a changed timeout
application. Riprova satisfies that criterion on Python 3.10. It has no
change from local to captured storage. Neither real pair demonstrates
a second call that observes changed state. The repeated-call behavior
is established only on authored controls. This search cannot establish
transfer to other closure implementations. The first complete result
is preserved, including all 47 fresh false positives.

## Resource checks

On macOS arm64, Python 3.12.0, seed 11, each input used a discarded
warm-up per engine and six timed processes per engine in the six
orders. Durations cover analysis. Peak RSS is the maximum process
high-water mark across measured trials. Times are machine-specific.
The gate checks the recorded trials and report hashes without retiming.

| Input | Median ms shipped / previous / candidate | Candidate overhead vs shipped / previous | Time cap | Peak MiB shipped / previous / candidate |
| --- | --- | --- | ---: | --- |
| Backoff limits, 13 files | 242.252 / 246.073 / 259.683 | +7.195% / +5.531% | 25% | 65.70 / 67.56 / 69.78 |
| Backoff give-up, 14 files | 468.350 / 509.350 / 498.675 | +6.475% / −2.096% | 15% | 68.42 / 72.42 / 73.39 |
| Traitlets, 34 files | 1459.968 / 1468.192 / 1465.011 | +0.345% / −0.217% | 10% | 135.81 / 144.41 / 137.30 |

All time limits and the 12 MiB additional peak cap against each
reference passed. Small negative differences are within run variation.

## Offline verification

Run `make evaluate-retry-cells` or
`.venv/bin/python -m scripts.evaluate_retry_cells --reverse` from the
repository root. The gate pins the first result at 8,405,321 bytes,
SHA-256 `06f6c69cf4023a735e675e6590e0c021a113fdc00ac0910dbeafca5b6c3ea035`.
The ignored output is `reports/retry-cells-v1.json`. In each case,
`vs_shipped` and `vs_previous` contain membership, replacements and
budget data under `whole_head` and `unchanged`. Equal rankings share
`both`. Each budget includes the ordered picks, missed affected IDs and
uncertain picks. The case-level `proof`, `bypasses`, `witnesses` and
`evidence_edges` supply the invocation histories and revision evidence.

For an optional source audit, run
`.venv/bin/python -m scripts.cell_validation --mirrors DIRECTORY`
with the pinned bare repositories named by project plus `.git`.
Remeasure separately with
`PYTHONHASHSEED=11 .venv/bin/python -m scripts.benchmark_retry_cells`.
Neither command overwrites the pins.

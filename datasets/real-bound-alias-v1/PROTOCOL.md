# Fresh imported bound-method ranking protocol

Recorded December 13, 2026 before fetching candidates or viewing rankings.
All three shortuuid gates matched their pins. Freeze CodeImpact
`c52e995118b8d23630e9e8ddc1e9fa25a458b6b6` and
`54d54a0dd6f2307a5c936b59338a9c7568d85280` with the same default
settings and scoring as the shortuuid comparison.

## Search order and budget

1. [ahawker/ulid](https://github.com/ahawker/ulid)
2. [pallets-eco/blinker](https://github.com/pallets-eco/blinker)

Neither repository occurs in the previous CodeImpact datasets, corpus,
benchmarks or docs. Use the default branch and start with the most recent
first-parent commit by traversal at or before 2025-12-31 23:59:59 UTC.
Inspect source-visible test calls and module captures. Examine at most
100 adjacent first-parent pairs per repository, newest first, 200 total.
Use the first qualifying pair. For multiple routes prefer lexical test
path then source order. Record exclusions, tip, start, exact parents
and selection reason. If inaccessible or exhausted, proceed to the next
repository. Stop permanently at selection, even if neither analyzer
recognizes the syntax or the ranking is unchanged.

## Eligibility

* A functional edit to one existing production operation in one Python
  module must be reachable through a module-level capture of an ordinary
  instance method. Permit a change to the method itself or a source-visible
  function it calls. Include explicit imports, re-exports and qualified
  module accesses. Verify initialization, capture and invocation in both
  revisions. Reject annotation, formatting, documentation or packaging
  changes alone, unrelated production edits, dynamically unresolved
  receivers and routes dependent on unavailable setup or data.
* Require an unchanged discovered test reaching the edited operation via
  that imported callable and an unchanged discovered test sharing the
  module or package but bypassing the operation. Use source evidence only.
  Companion test and non-Python edits are allowed. Keep the full pair
  and separately apply only the production file to the base snapshot.
* Require complete supported Python trees within current limits, exact
  raw commit and Git tree provenance, UTF-8 Python source, and MIT,
  BSD-3-Clause or Apache-2.0 redistribution terms. Never check out, run,
  install or import upstream code. Inspect source as data.

## Freeze and score

Before measuring, freeze the protocol, ledger, both snapshots, license,
source hashes, cited test and production ranges, per-definition draft
labels and engine identity. Affected means reaching the changed operation
on at least one input. Unaffected requires a bypass for every relevant
input. Mark uncertain whenever evidence cannot settle the path. Retain
discovery gaps and review status explicitly. Report changes to tests
separately and label each projection's whole head, including any test
present only in the base of the full pair.

Primary budget comparison uses unchanged tests. Also report whole-head
results and direct edits. Rank by existing descending score and ascending
stable ID at K = 1, 3, 5, 10. Count misses against every affected
definition in the universe. Precision uses classified picks only.
Uncertain picks consume capacity and stay outside TP/FP/FN/TN. Report
undefined ratios, unreviewed picks, unused slots, the uncapped matrix
and first-slot movement. Validate each witness in both revision indexes.
Keep mixed paths, conservative paths and direct edits distinct from
same-revision resolved calls. Preserve the first result.

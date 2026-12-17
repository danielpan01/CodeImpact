# Fresh inherited-member evaluation protocol

Declared on merged CodeImpact `bb306a79b796079a492a7f110712f0ece5a868fb`
after replaying Cacheout and checking repository metadata and prior
usage, before inspecting candidate source, history or recommendations.
Cacheout is regression data. Use the frozen predecessor
`ee4151d163e84115dabd828c34a3a9acea0e5de5` and merged main with the
Cacheout settings and unmodified scores. Never run, import, install or
check out upstream code. Read only bare Git objects.

## Roster and stopping rule

Use this order of previously unused public repositories. Prefer
introspection, CLI and wrapper libraries where enumeration is plausible.

| Order | Repository | Branch |
| ---: | --- | --- |
| 1 | google/python-fire | master |
| 2 | Aran-Fey/introspection | master |
| 3 | testing-cabal/mock | master |
| 4 | GrahamDumpleton/wrapt | develop |
| 5 | ipython/traitlets | main |
| 6 | tomerfiliba/plumbum | master |
| 7 | pyinvoke/invoke | main |
| 8 | openstack/cliff | master |
| 9 | python-cmd2/cmd2 | main |

Record branch tips. Walk first parents from the latest commit on the
recorded chain at or before 2025-12-31 23:59:59 UTC. Inspect at most
300 consecutive non-root pairs per repository, newest first (2,700
maximum). Log unavailable repositories, exhausted histories and the
reason for every exclusion. Stop at the first eligible pair. Break ties
by ascending reader ID, base declaration ID, subclass ID, sibling ID.
Retain the selection regardless of measurements.

## Source screen

* Require a complete supported Python snapshot in both revisions within
  CodeImpact limits (300 files, 200,000 bytes per file, 2,000,000 total),
  a root MIT, BSD-3-Clause or Apache-2.0 license, reviewable UTF-8
  source and at most 400 discovered definitions per side for labeling.
  No pruning files or replacing a pair on performance grounds.
* Seek a top-level named base class present in the same module on both
  sides and a surviving, explicitly derived top-level class. A declared
  method or literal class attribute must appear or disappear on the
  base, changing what the child inherits. Include source-visible example
  classes and support modules. Exclude overrides, mere body edits, moves
  that leave the member available, runtime-only registrations and
  ambiguous class identity or lookup. Allow companion edits.
* Require an unchanged discovered test that reads the inherited value
  on the child through source-visible enumeration. Accept direct use,
  local examples and captured helper paths. Start with `inspect.getmembers`
  (including imported spellings) or `dir` with a proved value lookup.
  Require a visible enumeration site in the supported tree. A name
  list alone, or enumeration only inside an external library, is
  insufficient. Check both revisions from the test to the enumerated
  class. Separate eager reads from subsequent lookups. Verify preceding
  iterations, filters, early exits and assertions before counting any
  later read. Admit source-proven shapes outside the current resolver.
* Require a distinct unchanged discovered sibling in the same test module
  or covering the same class family that bypasses the changed member
  and has no independent dependency on the production edits. Review setup,
  binding and initialization in each revision. Reject uncertain controls.

## Measurement

Pin revisions, recursive Git trees, source blobs, SHA-256 hashes, license
and test inventory. Before either analyzer sees the selected case, freeze
source ranges and draft affected, unaffected and uncertain labels for
every discovered definition. Record direct test edits and review status
separately. Never infer runtime pass or failure. Rank by descending score
and ascending stable ID. Report the unchanged tests and full head separately
if different. Use classified picks for precision and all affected drafts
in scope for recall. Uncertainty consumes slots and stays out of both
denominators. Include exact picks, misses and displacements at 1, 3, 5
and 10, uncapped counts and revision-specific evidence for the reader
and bypass. If exhausted, preserve the search ledger, report transfer as
unmeasured and check the search offline without substituting authored data.

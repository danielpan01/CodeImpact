# Decision fixed before the prospective observation

This is a research comparison starting at merged PR #176. Its 426 cases,
including the 18 previous fresh projects, are all development material.
Only new captures selected under the [prospective protocol](screen/PROTOCOL.md)
can support transfer. Source judgments are drafts. Independent review is
pending. No analyzed code may be run. Preserve unfavorable results.

## The comparison

The references are shipped Python analysis, async, policy, transfer, HTTP,
scope, package, batch, exported helper, argument, receiver and the full
semantic engine. The parent stays byte-frozen. Use the exact settings and
all projections in `freeze.json`. The challenger is `combined`. It keeps
the semantic order among retained tests and appends additions by stable ID.
All experimental rankings are diagnostics. Never pick a winner after
looking at validation results.

Measure each case separately for whole head and unchanged head. Remove
direct text edits before cutting the unchanged order. Use 1, 3, 5, 10 and
uncapped. Uncertain and unclassified selections consume slots. Count
precision as TP/(TP + FP), recall as TP/(TP + FN), and F1 from classified
counts when precision and recall are defined. Undefined metrics are null.
Report macro averages only over defined cases and show denominators.
A saturated cutoff has a draft affected selection in every slot.

Record a precision win only for a strict reduction in draft unaffected
selections while retaining every affected selection on the same case and
pool, uncapped. Count each project once for replication. Report this
separately from fixed-budget coverage. Also recompute with the disputed
iterable judgment varied for sensitivity only. Do not replace that label
or count its removal as a win.

## Necessary release conditions

1. Pass the [existing gate](../semantic-flow-v1/RELEASE.md). On at least one
   **single fresh case, pool and cutoff**, select strictly more draft
   affected tests than **each** reference. Counting tied or different
   cells across references is prohibited.
2. Against each reference, protect every affected, uncertain and unclassified
   uncapped selection. Permit no affected-count drop at any measured cutoff.
   Preserve inherited vetoes and precise evidence. Reject incomplete or
   unsupported exclusions, inconsistent source identities, changed labels,
   mixed-revision shortcuts and ranking drift.
3. Verify the full development and fresh artifacts independently with
   seeds 11 and 73, both insertion orders and both cold and prepared
   modes. Identical report and matrix bytes include the same first
   measurement and release decision. Verify the regression suite,
   compatibility, browser and accessibility checks separately.
4. Measure all 13 engines in independent processes on a quiet host. Keep
   the first trial. Validate each engine once per workload before the
   timed rotations. Each of 13 cyclic rotations and its reverse contributes
   one observation per engine. Use the original requests, seed 11 and Python
   3.12. Include graph construction and ordering inside the analysis clock.
   Exclude input decoding, external validation, signature hashing and
   serialization. Sample process maximum RSS before external validation.
   For each comparison separately, require median overhead at most 25% for
   python-aioretry, 20% for Riprova and 10% for Traitlets. Maximum peak
   RSS may increase by at most 12 MiB. Use unrounded values. Record
   nearest-rank p95, population variance and every raw measurement.
5. The computed decision is necessary for review. Missing provenance,
   unresolved safety findings, failed checks or unverified determinism
   independently block advancement. A passing result would permit only
   a separate owner-reviewed proposal for opt-in shadow evaluation.
   This study cannot activate production behavior.

Report any mechanism that has no fresh examples as untested. Separate
source-only results from the conditional controller scenario, show
development without the plugin project, and count breadth across independent
projects. Precision breadth alone cannot satisfy the strict gain condition.

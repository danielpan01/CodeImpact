# Fresh real-repository evaluation v7 protocol

Recorded on December 1, 2026 before requesting candidate history, inspecting
candidate source, or running CodeImpact on any v7 input. The reference is
merged commit `302fbbb57c14ed4c75269dd9cb3c832678badc9e`. Use its current
discovery, resolution, fallback, and scoring settings throughout. The authored
corpus and v1–v6 serve as development and regression data.

## Selection order

Request the default-branch commit listing as of `2025-10-01T00:00:00Z`.
Inspect at most the first 60 entries per repository in listing order, newest
first. Select the first two eligible changes from each of the first three
repositories supplying a pair. Preserve each inspected prefix and the reason
for each choice or exclusion. If a repository supplies fewer than two, record
the inspected prefix and continue in order.

1. `asottile/astpretty` for rendering Python syntax trees.
2. `stefankoegl/python-json-pointer` for JSON Pointer traversal and updates.
3. `asottile/re-assert` for readable regular-expression assertions.
4. `r1chardj0n3s/parse` for parsing text using format strings.
5. `asottile/yesqa` for removing redundant lint suppressions.
6. `asottile/pyupgrade` for Python syntax upgrades.

The initial queues showed several maintenance-only histories and two test
inventories that needed eligibility checks. Before requesting any history for
the reserve repositories below and before any v7 measurement, append this
reserve order. Apply the same cutoff, prefix, eligibility, and stop conditions.

7. `keleshev/schema` for validating Python data structures.
8. `jaraco/zipp` for ZIP-file path behavior.
9. `pytoolz/toolz` for iterable tools.
10. `astanin/python-tabulate` for rendering tables.
11. `platformdirs/platformdirs` for cross-platform directory selection.

## Eligibility

- Require a public repository unused in the measured v1–v6 selections. Require
  one first parent and independently verify the first-parent and head trees.
- Require a focused functional edit to production Python. Exclude merge
  commits, test-only edits, formatting, documentation, packaging, CI,
  and broad refactors with unrelated changes.
- Require complete supported snapshots within existing ingestion limits and
  an ordinary root MIT or BSD-3-Clause license in both revisions. Preserve
  exact revision, tree, blob and source hashes and copy the license notices.
- Require at most 120 statically discovered head test definitions, at least
  one with a source-supported dependency on the focal edit, and at least one
  with a separate source-supported path. Prefer captured source and standard
  library behavior. Exclude changes whose primary affected path depends on
  opaque third-party behavior or an uncontrolled execution environment.
  Record uncertainty for individual tests when the case itself is eligible.
- Keep all selected changes once the sample is frozen. Analyzer output may
  inform later development milestones and may never alter this sample.

## Source labels and measurement

In both revisions, inventory test-shaped definitions using the reference
discovery policy. Label every discovered head definition and record a source
rationale. Affected means the test was added or changed, or a captured
dependency reaches the edit under its visible inputs and setup. Unaffected
means a distinct route or input excludes that dependency. Uncertain means
binding, collection, runtime effects or input coverage leave the path
ambiguous. Keep outside-discovery definitions and reasons separate from the
confusion matrix. Count parameterized tests by definition.

Freeze the inspected prefix, the selected revisions, complete Python source,
provenance, license notices, discovery inventory, source-only review pack,
draft labels and analyzer hashes/settings before the first analyzer run.
Keep actual independent-review status and preserve the first result and
discrepancies as separate receipts. Replay with exact recommendation IDs
and evidence. Compare different hash seeds and reordered input, excluding
only documented analysis timing.

Read upstream code, tests and metadata as data. Do not check out repositories,
import or execute their source, or install their dependencies. This deliberate
sample measures static agreement with draft source labels.

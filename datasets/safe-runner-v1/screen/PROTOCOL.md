# Safe runner v1 prospective source screen

Lock this protocol and [ordered frame](frame.json) before fetching source.
Everything through CodeImpact PR 177, including all 454 labeled changes
and all previous source screens, is development material. No predictions
or analyzer explanations enter eligibility or the initial source review.

## Sampling and order

Use the unused remainder of the [lifecycle metadata searches](../../lifecycle-flow-v1/screen/PROTOCOL.md).
A catalog entry (repository metadata and test filenames only) is not a
source screen. This is a purposive sample of small public repositories,
not a prevalence estimate.

- Require a nonfork, unarchived Python repository, MIT, BSD-3-Clause or
  Apache-2.0 indication, at least 21 commits, up to 500 KiB reported
  disk usage and one to five test-like files directly in test or tests.
  Exclude earlier project names, basenames, database IDs and tips found
  in CodeImpact and earlier source frames. Use the first matching
  metadata record, taking general, fixtures, receivers, arguments and
  events in that order. Reject repeated identities.
- Consider at most the first 256 unused entries by ascending SHA-256
  of UTF-8 `safe-runner-v1/` and the decimal GitHub database ID.
  Probe GitHub for the same public nonfork identity and presence of
  root configuration filenames at the pinned tip, without reading blobs.
  Take the first 36 distinct projects with such metadata. Prioritize
  pytest.ini (ini), then pyproject.toml (toml), then setup.cfg (cfg),
  preserving hash order within each tier. The frame is authoritative.
  Filenames bias the search toward configuration. They do not prove that
  pytest options exist, apply or are supported at a selected change.

## Source eligibility and stopping

Use bare depth-41 HTTPS Git fetches of pinned tips only. Allow two
retries per unavailable tip. No checkout, submodules, target execution,
imports, dependencies, shell interpolation or archive extraction.
Record failures. Exclude history shared with earlier studies or earlier
pins within the bounded fetches, up to 10,000 IDs per project including
side ancestry. Reject detectable aliases and duplicate operations.
No assertion about unseen history.

Apply the [frozen package screen](../../../scripts/package_screen.py)
newest first, stopping at the root, 40 first-parent pairs or four leads
per project. Complete the mechanical ledger even if review fills.
Keep existing limits of 20,000 tree entries, 300 Python files, 200,000
bytes per file and 2,000,000 bytes total. Never truncate. Reject
missing licenses, conflicting attribution, unsupported layouts, parse
and discovery failures. Require a body change in one production module
after masking literal versions, with at least two common test IDs.
Allow companion test edits. Limit manual source review to 18 discovered
definitions per revision, below the 64-definition mechanical cap.

Select the first eligible pair per project, stopping at **six changes**
or frame exhaustion. Skip subsequent leads without replacement. Record
all exclusions, shortfalls and interruptions. Require a changed AST
operation in the same function or method on both sides, an unchanged
test reaching it and a distinct unchanged test avoiding the changes
on both sides. Do not rely on live services, unobserved files, guessed
scheduling or dynamic activation for either witness. Inspect actual
test setup, imports and configuration. A test is considered under direct
isolated invocation in its project's intended environment with declared
dependencies present and no user overrides. Record additional
assumptions with the source judgments. These judgments do not claim that
a particular runner invocation discovers or executes a test.

## Records and decision policy

Pin full supported snapshots with commit, parent and tree receipts,
source hashes, license text, attribution and root configuration. Retain
supplemental text through the [bounded helper capture](../../../scripts/helper_screen.py)
when needed, up to 16 files, 32 KiB each and 128 KiB total per revision.
Keep each record file below 4,000,000 bytes. Preserve one-based inclusive
ranges and a draft rationale for each discovered head definition.
A direct edit or source-supported reach of a changed operation in one
row suffices for affected, independent of output or runtime failure.
Require a supported bypass of all edits for unaffected. Mark unresolved
paths uncertain. Independent human adjudication remains pending.

Freeze inputs, labels, assumptions, rules, engines and settings before
prediction. Preserve the first result exclusively even for a tie or
loss. Do not tune, relabel, replace or drop cases after measurement.
Compare all references and the safety, configuration and combined
alternatives in both pools at 1, 3, 5, 10 and uncapped, filtering before
the cut. Uncertain and unclassified picks consume budget and stay out of
classified denominators. Keep the [lifecycle release gates](../../lifecycle-flow-v1/RELEASE.md)
including strict affected-count gain over every reference at a common
fresh case, pool and budget, all protection, safety, determinism,
performance and validation requirements. Keep the candidate offline.

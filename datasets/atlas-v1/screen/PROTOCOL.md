# Atlas prospective screen · source protocol v1

This protocol and the [ordered frame](frame.json) are fixed before fetching
any candidate source. Treat all 460 changes through Safe Runner v1, all
earlier source screens and their observed histories as development data.
A separate Codex source reviewer sees no predictions. Labels are drafts,
pending independent human review. This purposive sample cannot estimate
accuracy across Python repositories generally.

## Metadata and frame

Use the same GitHub metadata searches as the [lifecycle study](../../lifecycle-flow-v1/screen/PROTOCOL.md).
Start with the remaining 645 metadata-only entries from the [Safe Runner
catalog](../../safe-runner-v1/screen/PROTOCOL.md) before its filename probe.
The local catalog SHA-256 is
`73d29c18b9bf76564e7e0fa5baa472dfc2075be913e6cad313182272527cb23a`.
It excluded earlier identities and contained public, unarchived, nonfork
Python projects with 21 or more commits, at most 500 KiB reported size,
1–5 test-like filenames in test or tests, and MIT, BSD-3-Clause or Apache-2.0
metadata. Prior filename probes alone are eligible. Prior source review
or an earlier source frame disqualifies a project. Filter names, basenames,
database IDs and tips again against the semantic, lifecycle and Safe Runner
frames and earlier histories. This leaves 607 metadata entries.

Require 1–3 test-like filenames. Order by ascending SHA-256 of ASCII
`atlas-v1/` followed by the decimal GitHub database ID within each
search theme. Take the first 100 unused general projects. Then take
the first 40 unused in each of fixtures, receivers, events and arguments,
in that priority order. Skip repeated case-insensitive names and
basenames, IDs or tips. Interleave the four lists after the general list.
A project is assigned to the first list that selects it. This frozen
frame of 260 projects is authoritative, independent of later metadata
changes.

## Acquisition

Read pinned Git objects exclusively as inert data. Use bare HTTPS stores
at depth 41 without checkouts, code execution, dependencies, archive
extraction, imports, builds, hooks or submodules. Retry a failed fetch at
most twice on the same tip. Preserve failures without replacing projects.
Check all observed history including side ancestry, at most 10,000
revisions per project, against prior ledgers and previous pins. Exclude
overlap, detectable aliases, copied operations and conflicting licenses.
Do not claim exclusion of unobserved shared history.

Apply the [frozen package screen](../../../scripts/package_screen.py) to
consecutive first-parent pairs from each tip, newest first. Stop at the
root, 40 pairs or four leads. Complete this ledger even after filling
quotas. Require a production body edit confined to one module after
masking literal versions. Companion test edits are allowed. Reject
unsupported trees, missing licenses, invalid UTF-8, failed parsing,
ambiguity, fewer than two common test IDs and more than 64 discoveries per
revision. Keep the established limits of 20,000 tree entries, 300 Python
files, 200,000 bytes per file and 2,000,000 bytes total. No truncation.
For manual review further restrict to at most 16 discovered test
definitions per side. Require both full supported snapshots, source
hashes, licenses, attribution, tree and commit receipts, configuration
and any required supplemental text. Use the [bounded supplemental
capture](../../../scripts/helper_screen.py) with at most 16 texts of
32 KiB each and 128 KiB total per side. No study record over 4,000,000 bytes.

## Source-only eligibility

Review leads in order. Take the first eligible change per project.
Stop after **12 general** and **12 enriched** changes or exhaustion
of each frame independently. Record exclusions and skipped leads,
including any interruptions. No quota transfers or data-dependent
replacements. Report shortfalls and unrepresented mechanisms.

Require a changed executable operation in the same function or method,
an unchanged test reaching that operation and a distinct unchanged test
that bypasses all edits, each supported in both revisions. Inspect
initialization, setup and configuration. Assess direct isolated
invocation in a compatible project environment with declared dependencies
present and no unrecorded user overrides. Record material assumptions.
Neither control may depend on guessed scheduling, opaque input contents,
live services, unresolved dynamic activation or unverified external state.

General projects have no mechanism requirement. For the enriched
population require a mechanism below on the reaching or bypass path.
Assign the first supported category with room, at most six projects per
primary category. Record secondary mechanisms too.

1. **plugin** uses an explicitly sourced plugin registration and delivery.
2. **proxy** uses a fixture-provided proxy, factory or callable.
3. **registration** enters application initialization or registration.
4. **framework** uses a framework prerequisite, including explicit test
   fixture or class setup or setup-created values.
5. **generator** consumes a source-visible iterator or generator.
6. **argument** takes distinct paths in one callable based on an
   argument, option or default, including early rejection.

An unsupported mechanism remains unmeasured. A repository topic alone
cannot establish a mechanism. The above are source characteristics.
Eligibility never depends on which patterns an engine handles.

## Labels and measurement

Account for every discovered head definition using exact source spans
and draft rationales. Any direct edit or source-supported reach of an
edited operation in at least one row counts as affected. A demonstrated
bypass of every change counts as unaffected. Other cases are uncertain.
Record both operation ranges, controls and trace. Affected describes
source reach, not an observed failure. No human approval is claimed.

Seal labels, sources, assumptions, implementations, ranking, references,
settings and release rules before first prediction. Preserve the first
measurement exclusively, including ties or regressions. Compare both
pools at 1, 3, 5, 10 and uncapped after filtering, separately by cohort
and arm. Uncertain and unclassified selections consume budget and stay
outside classified denominators. Retain [all inherited gates](../../safe-runner-v1/RELEASE.md),
including strict common-case gain against every reference, safety,
preservation, timing, memory and deterministic reconstruction. Keep
production unchanged.

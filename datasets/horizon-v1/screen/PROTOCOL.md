# Horizon v1 prospective screen

This plan precedes metadata collection. Freeze the ordered frame before
reading source. All 483 observed changes through Atlas, and all prior
source screens including rejected changes, are development material.
Keep recommendations, explanations and scores away from both reviewers.
This study uses purposive sampling. It cannot estimate prevalence or
expected accuracy on Python projects generally.

## Metadata-only search

Search GitHub by topic, repository name or description in the order
specified in [queries.json](queries.json). Each panel uses the same
terms, requesting at most 60 hits per term, sorted by stars. Search
public unarchived nonfork Python projects of 12 to 500 KiB with 1 to
700 stars. Use up to two retries on a failed metadata query and log
unavailable results. Use default branch metadata and filenames only.

1. Search creation years 2021 through 2023.
2. If a frame allotment remains open, add 2024 through 2025.
3. If still short add 2017 through 2020.
4. Finally, if needed, add 2010 through 2016.

Retain projects with a pinned default tip, positive database ID, at
least 21 commits, GitHub MIT, BSD-3-Clause or Apache-2.0 indication and
one to three test-like regular filenames directly in test or tests.
Accept test.py, test_*.py and *_test.py with nonempty wildcard matches.
Remove prior names, basenames, IDs and tips from known source frames,
observed histories and locally available earlier metadata searches
(including the Safe Runner probes). Ignore case on name comparisons.
Inspect other historical dataset receipts for aliases and shared hashes.
Exclude identity concerns that cannot be resolved.

Keep the first passing metadata record per project within each theme.
Within the pooled results for each theme sort by ascending SHA-256 of
UTF-8 `horizon-v1/` followed by the decimal database ID. Assign first
to the general list (140 slots), then runner (65), callable (65), and
guards (70), discarding repeated identities across all four lists.
Take general first and interleave runner, callable, guards, omitting
exhausted lists. The frozen frame is authoritative even if online
metadata later changes. Retain any shortfall instead of transferring
slots. No more than 340 Git fetch targets.

## Acquisition and stopping

Read only pinned Git objects from public HTTPS repositories in private
bare stores. Disable hooks, redirects, recursive submodules, prompts and
replacement objects. Never check out, import, install, extract archives
or run upstream code. Fetch to depth 41, with two retries at the same
tip. Retain failed and interrupted acquisition records without replacing
projects. Check all visible ancestry, including side parents, up to
10,000 IDs per project. Exclude overlap with earlier screens and earlier
frame entries, aliases, known forks, copied operations, conflicting
licenses, missing notices or unresolved identity. The test for repeated
operations uses the pair of location-free AST dumps at the nominated
sites, matching the Atlas convention. No claim about unseen ancestry.

Use the [package screen](../../../scripts/package_screen.py) in order
from each tip until root, 40 consecutive first-parent pairs or four
mechanical leads. Complete the mechanical ledger even past a quota.
Allow only a changed production function or method body in one module
after masking literal version assignments. Allow companion edits.
Require a root license, complete supported Python trees, UTF-8, no
parse or discovery errors, at least two common discovered IDs and at
most 64 discoveries per side. For detailed review require at most **18**
per side. Never truncate. Apply the existing bounds of 20,000 tree
entries, 300 Python files, 200,000 bytes per file, 2,000,000 bytes total
per revision. Use [authenticated supplemental inputs](../../../scripts/helper_screen.py)
for required text and root configuration, together limited per revision
to 16 files of up to 32 KiB each and 128 KiB total. Reject unsupported
data, missing prerequisites and any case record over 4,000,000 bytes.

## Selection

Review leads in frozen order. Take the first eligible change per project
until **14 general** and **14 enriched** projects or independent frame
exhaustion. Record every mechanical exclusion, review decision, skipped
lead, interruption, unfilled quota and missing target mechanism. No
replacements, quota transfers or retrospective changes.

Require one executable operation with different syntax in the same
function or method, reached in both revisions by one unchanged test.
Require a distinct unchanged test bypassing all relevant edits in both.
Inspect imports, initialization, configuration, fixtures and setup.
Consider direct isolated invocation under normal project setup with
declared prerequisites installed, compatible dependencies and no user
overrides. Record necessary assumptions. Neither control may rely on
guessed activation, opaque file contents, live services, unverified
external state or speculative scheduling.

A general change needs no particular mechanism. Enriched projects must
exercise at least one of the following on a reaching or bypass path,
regardless of the search term. Assign the first supported category with
room. Cap each primary category at five enriched projects. Record
secondary mechanisms separately. No qualifying example means no
transfer evidence for that mechanism.

1. **plugin** uses explicit pytest plugin delivery.
2. **nested** invokes a nested test runner with generated test source.
3. **decorator** invokes a decorator factory or its wrapped callable.
4. **returned** calls a returned function, closure or bound method.
5. **closure** uses a receiver captured in a lexical environment.
6. **rejection** encounters failed argument binding or argument validation.
7. **export** uses a package re-export or a parent-child import binding.
8. **initialization** uses a common fixture, setup method or registered initializer.
9. **guard** uses distinct values to select or bypass a branch in one callable.
10. **shared** imports the same edited module but uses separate entry points,
    a source condition relevant to conservative fallback refinement.

## Prediction-free review

Freeze a blind manifest with both snapshots, Git and license receipts,
test identities, configuration and operation spans. Give a second
independent agent only this material and the protocol. Keep each draft
private until both are complete. Review every discovered head definition.
Record one-based inclusive ranges where present, imports, setup,
fixture requests, supporting callsites, rationale, assumptions and
uncertainty. Direct definition edits count as affected. Otherwise count
supported execution of a changed operation in at least one parameter row
as affected, even without an observed result change. Require supported
bypass of all changes for unaffected. Use uncertain for unresolved reach
or activation. Account explicitly for any unclassified definitions.

Record both drafts and disagreements before reconciliation. Preserve the
first draft for the primary analysis and compare against the second draft
and reconciled judgments separately. Resolve differences only from source,
recording reasons. Use uncertain where unresolved. Keep disputed controls
visible. Never replace a case in response to disagreement. No agent decision
constitutes human approval. All judgments remain draft pending human review.

## Measurement

Seal the source and judgment inventories, engine, dependencies, scenarios,
settings, comparison arms, ranking, resource methodology and acceptance
rules before prediction. Record the first successful measurement exclusively
and retain interrupted attempts separately. Report both cohorts and both
pools at 1, 3, 5, 10 and uncapped, filtering before each cut. Uncertain
and unclassified picks consume slots but stay outside classified ratios.
Keep [all inherited gates](../../atlas-v1/RELEASE.md), including a strict
common-case gain over every reference, plus independent verification,
no protected loss and prospective benefit on multiple projects.
Separate conditional findings from unconditional claims. Keep experimental
selection offline.

# Semantic flow prospective source screen v1

Baseline `546d38be3efd01bbb9186440df8de4a9e0485aaa`. All 408 earlier
cases are development data. Pin this protocol and [ordered frame](frame.json)
before fetching target source. Keep review separate from analyzer output.

## Population and order

Use public GitHub Python project metadata and filenames in `tests/` and
`test/` only. Search both a broader catalog (size 30–1,500, 5–6,000 stars)
and a smaller project catalog (size 20–450, 4–140 stars). Use returned
default branches with at least 21 commits, reported disk usage under
1,800 KiB and a test-like Python filename. Require public, unarchived
nonfork repositories with MIT, BSD-3-Clause or Apache-2.0 metadata.

The frame itself fixes the sample of 144 before source review. Catalog
results can change. Order eligible projects within each focus by SHA-256
of UTF-8 `semantic-flow-v1/` plus the decimal GitHub database ID. Take
the first unused pins within three filename strata (1–3, 4–7, 8 or
more test files). Keep the order by hash within a focus. Check upstream
slugs, basenames, GitHub IDs and default tips against earlier repository
records including search frames. Omit possible matches, aliases and
duplicate names, IDs and revisions before pinning.

* **General** takes 20, 20 and 8 respectively from broad Python
  package, library, module, tool and utility topics. No mechanism
  requirement. This is a purposive sample of public Python projects
  with tests, not a population prevalence estimate.
* **Enriched** takes 12, 8 and 4 respectively from each of four
  metadata searches. Interleave construction (factories, builders,
  injection, serialization), async (asyncio, clients, testing), syntax
  (parsing, formatting, validation) and binding (pytest, unittest,
  fixtures, decorators, plugins and mocks). Topic is a search aid only.
  A source-supported mechanism below is mandatory.

## Source and search limits

Read only Git data fetched into bare stores at the pinned commits.
Never check out, execute, import, install or build targets. Use no
target classifiers, recommendation outcomes or rankings for selection.
Allow retries only of the same pin. Keep a failure without replacement.
Compare bounded history with earlier recorded revisions and other pins.
Exclude shared history including renamed projects, duplicated changes
and copied providers where recognized. No claim extends to unobserved
history. Keep the first-parent identities separately from the review stop.

Use the frozen package study pair screen, newest first. Stop mechanically
at the root, 40 consecutive first-parent pairs or four leads per project.
Complete the mechanical ledger even if review slots fill. Both revisions
must contain complete supported Python snapshots within the existing
limits (300 files, 200,000 bytes per file, 2,000,000 bytes total, 20,000
recursive tree entries), a root license and parseable UTF-8 Python.
Retain one production module with an existing function or method body
edit after ignoring literal versions. Test changes may accompany it.
Exclude ambiguous test identities, fewer than two unchanged definitions
or over 64 discovered definitions on either side. The review cap is
48 per side. Do not truncate sources or test inventories.

## Review decisions

Review leads in frame and pair order. Take at most one change per
repository. Stop at eight general and ten enriched changes independently.
Never backfill from the other population. Stop reviewing represented
projects and full populations. Record each exclusion, skip and unused
slot. No replacement after measurement.

Require a changed executable operation with a complete expression or
statement span in both revisions. Require one unchanged test demonstrably
reaching it and a different unchanged test independently bypassing the
edits in both revisions. Match stable IDs and exact definition lines
including decorators. Document assumptions about setup, fixtures,
dependency contracts and external prerequisites. Exclude changes with
only documentation edits, uncontrolled competing changes, missing or
conflicting license attribution, unverified required data, or witnesses
dependent on live services, opaque contents or conjectured runtime state.
Tests other than these witnesses may be uncertain.

Assign the first applicable mechanism with room in this order, recording
additional supported mechanisms separately. Limit enriched changes to
two per primary mechanism. General cases have no per-mechanism cap.
Use a mechanism only if relevant to reaching or avoiding the changes.

1. **stored** copies a bound method to a name or field and later calls it.
2. **returned** calls a method on a receiver produced by an earlier call.
3. **class_factory** uses a class method to construct or select an instance.
4. **factory** selects an implementation from multiple constructors,
   plugins or ordered alternatives.
5. **registration** depends on test collection, registration, shared
   fixtures, decorators or setup beyond a direct call.
6. **async** uses coroutine or async fixture execution.
7. **parser** makes a parsing or decoding decision from the supplied input.
8. **exception** takes or guards an exceptional path including an
   explicit raise, catch or rejection before work.
9. **external** requires a specific dependency contract, external resource
   or mock boundary relevant to dispatch or control.
10. **companion** includes an added or edited discovered test alongside
    production changes and an unchanged control.
11. **receiver** distinguishes paths by the selected receiver method or override.
12. **argument** distinguishes paths inside the same callable by a known
    argument or default.
13. **ordinary** covers other eligible general changes only.

## Capture and labeling

Retain both raw commits, trees, supported snapshots, links, hashes,
license texts, discovery records and root configuration. Authenticate
required regular UTF-8 fixture text with pinned Git blobs and SHA-256
using the exported-helper screen. Keep the same path and suffix checks.
Combined configuration and fixture limits per revision are 16 files,
32 KiB each, 128 KiB total. No archive expansion or upstream path reads.

Label every head definition. Direct edits and source-supported execution
of changes are affected. Established bypasses are unaffected. Ambiguous
dispatch, inputs, setup and environment are uncertain. Report any
unclassified definitions separately. Record one-based inclusive ranges,
rationales, direct flags and both operation witnesses. Other judgments
about a specific operation remain unknown. Assume ordinary isolated
collection and intended dependencies where stated. These are agent
draft source judgments, pending independent human review. No runtime
failure is inferred.

## Measures and decision

Freeze eligibility, label and operation records, source inventory,
candidate, settings, reference identities and decision rules before
measurement. Retain the first result exclusively with its immutable
digest. No fresh tuning. Keep development, general and enriched results
separate. Compare production, receivers and the successor explicitly.
The primary test is a strict affected-count gain over **every** frozen
reference at a common fresh case, pool and budget. Use shipped, async,
policy, transfer, HTTP, scope, package, batch, exported, arguments and
receivers. Filter to whole head or unchanged tests before cutting at
1, 3, 5, 10 and uncapped. Require zero uncapped protected losses, no
affected-count regression at any protected cutoff, no weaker precise
evidence, no restored protected exclusion, no unsupported suppression,
no source or label drift, valid bilateral provenance, deterministic
replay, passing safety, resource and regression gates and documented limits.

Report precision gains separately. Require fewer false positives without
losing affected picks for a strict uncapped precision improvement.
Measure affected over classified picks, affected coverage, F1, rank,
evidence upgrades, errors, uncertainty and displacement. Uncertain and
unclassified picks cost slots. Preserve undefined denominators. Report
per project, mechanism and population with micro and macro results where
defined. Use projects as paired units for sensitivity and uncertainty,
never individual test counts as independent observations. A precision-only
gain cannot satisfy the current promotion rule. Keep production unchanged.

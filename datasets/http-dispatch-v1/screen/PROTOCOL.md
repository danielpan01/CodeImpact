# HTTP and retry dispatch source protocol v1

This plan starts at `7b656830b1af6f3c6fbd2420b9611c36b2686a36`.
The prior aiohttp-retry and HTTPX Retries pairs are development material.
[The ordered frame](frame.json) fixes both stages before opening any
candidate source. The sample targets at least six changes from at least
three independent implementations. It is a purposive search of public
Python projects spanning HTTP clients and middleware, SDKs and service
clients, and workers and retry utilities. It has no claim to represent
the broader Python population.

## Sampling and independence

Use GitHub repository metadata only for frame construction. Check canonical
names case-insensitively against prior datasets, corpus, docs, benchmarks,
scripts and tests. Omit prior screens, known aliases, archived projects,
forks, private projects, projects without an immutable default-branch pin
and repositories without a declared MIT, Apache-2.0 or BSD-3-Clause
license. Prefer active histories and plausible retry ownership. Review
accepted changes for delegation, ancestry, exact provider syntax overlap
and duplicate implementations across both stages and prior screens. Keep
the earliest eligible representative only. A wrapper around a shared retry
provider does not count as a separate implementation of its decision.

Open A first. Freeze the source ledger, complete accepted captures, draft
labels, operation layer and trace notes before any recommendation. Save the
first frozen-reference result even if A is empty. Only then may A inform
development. Keep B closed until the candidate, limits, ranking, settings,
label policy, resource thresholds and release criteria are frozen. On B
run only the declared references and combined candidate. Preserve its first
result. No replacement, source expansion, tuning or label revision based on
a recommendation. No upstream code, builds, tests or dependencies may run.
Read bare Git objects as data only. No checkout or archives.

## Screen and review

1. Work in frame order within each stage. Inspect at most 120 adjacent
   first-parent pairs per pin, newest first, ending at the root or history
   bound. Retain both commit and tree IDs. Report unavailable pins or
   missing objects. Reject partial captures. Only complete regular UTF-8
   Python files under CodeImpact's standard supported paths qualify.
   Keep the ordinary limits of 300 files, 200,000 bytes/file, 2,000,000
   bytes/revision and 20,000 recursive tree entries. Require a root license
   at both revisions. Save source SHA-256, Git provenance and both licenses
   for each accepted change. Include available root packaging, test and
   dependency configuration as review data.
2. Use the previous transfer screen's case-insensitive vocabulary on a
   surviving, edited non-test Python file. Either version must contain
   retry, retri, backoff or attempt. An added or removed line must match
   one of those stems or error, except, rais, status, sleep, fail, wait,
   policy, delay or limit. Ignore non-executable changes by requiring
   different parsed syntax in that file. Permit sync and async callers.
   Use current discovery on both complete, parseable snapshots. Require
   2–100 discovered definitions each and at least two unchanged definitions
   including decorators, compared by stable ID and source lines.
3. Enumerate up to three mechanical leads per project. Preserve the first
   eligible pair per project and mark any later leads skipped. Review at
   most three per project, with capacity for four accepted A cases and
   six accepted B cases. On reaching stage capacity cease manual review,
   marking all subsequent mechanical leads skipped. Keep the full mechanical
   ledger, including excluded pairs, short histories and zero yields.
4. Require an executable edit to a source-owned retry policy, setup,
   binding, validation, transport dispatch, failure handling, re-entry,
   delay or exhaustion operation. A mere logging, formatting, docs or test
   change cannot qualify. Require an unchanged test reaching that operation
   in both revisions, and a different unchanged test genuinely bypassing
   it in both. Examples include validation failure before a binding,
   first-try success before a delay, or an independent method or policy
   that omits the changed action. A bypass can depend on a companion edit.
   Companion test changes are allowed. Reject ambiguous witnesses, missing
   provenance, incompatible licenses, and unverifiable or external-only
   decisions. Eligibility depends on source traces, independent of the
   analyzer's feature support.

## Draft annotations

Classify every discovered head test before measuring recommendations.
Mark an edited test or one exercising changed behavior affected, including
a changed setup with a later successful request. Mark a test unaffected only
with a supported bypass of all relevant edits, and uncertain for incomplete
evidence. Retain uncertainty and explicitly account for unclassified IDs.
Record exact base and head definition ranges, direct edits, and the reason
for each label. An edited operation means an executable statement or
expression at specified inclusive one-based ranges on both sides. Independently
record the qualifying operation and at least two source-based reach and
bypass judgments per case in `operations.json` version 1. Other tests have
unknown operation status and do not count as bypasses. Do not derive
operation labels from dependency labels or rankings. Preserve source
assumptions in the traces. These are draft static judgments by a single
agent with independent review pending. No measured runtime outcomes.

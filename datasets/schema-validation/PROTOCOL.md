# Schema branch validation slice

Freeze one change before running the candidate. Use `alecthomas/voluptuous`,
a small Python validation library outside the authored and v1–v7 evaluations.
Scan first-parent production edits touching `voluptuous/validators.py` in
GitHub's newest-first history through 2025-10-01 UTC. Take the first
single-parent functional edit to input-dependent validator behavior with
source-visible tests and a complete supported snapshot within ingestion
limits. Exclude merges, annotation-only edits, formatting and packaging.
Keep the first eligible change regardless of measurement.

Label a small definition-level slice in the changed validator's test module.
Include the head tests that explicitly mention the edited validator, then
the first four other discovered definitions in that file in source order.
When tests live in a single suite, apply the same rule there. Classify
direct test edits or source-supported routes to changed behavior as
affected, provably separate routes as unaffected, and opaque setup or
external dispatch as uncertain. Record any exclusion and freeze the exact
IDs, rationales, revisions, license, trees and source hashes before scoring.

Compare the merged profile, the fixed candidate, and a one-hop module
baseline on these same IDs. The latter selects a definition in an edited
test file or one whose test module explicitly imports a changed production
module. Count uncertain outcomes separately. This is a purposive slice
with source-drafted labels and pending independent review.

The first functional Voluptuous edit, `503dd346a1be9ac016c43b902a6601ddeaa9bda8`,
places its relevant tests in `voluptuous/tests/tests.py`, outside CodeImpact
discovery. Earlier candidates `c5b63f8`, `a7a55f8`, `66df7be`, `4a610d3`
and `65f736c` edit import formatting, CI or typing. A slice with zero
discovered relevant definitions cannot compare recommendation accuracy.

Before inspecting reserve history, apply the same cutoff and functional-edit
criterion to `thombashi/pathvalidate`, path `pathvalidate/_filename.py`.
Use the edited test file, or the corresponding filename-validator test file
for a production-only change. Take the first four discovered head
definitions that mention the changed entry point or its public forwarding
API and the first four other definitions, in source order. Include directly
edited definitions in that file. Count each test definition once. Skip
changes that lack supported test definitions.

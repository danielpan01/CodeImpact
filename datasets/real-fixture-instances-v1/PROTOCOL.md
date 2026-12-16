# Fresh local fixture instance validation

Recorded December 16, 2026 on clean merged CodeImpact at
`39cbf83ca459101abea0fe6301bd26e7da973adf`, after reproducing the ULID
successor and before inspecting candidate history, source or rankings.
ULID is regression data. Repository metadata and prior CodeImpact paths
were checked before declaring the following roster.

## Screen in this order

1. dgilland/cacheout
2. grantjenks/python-diskcache
3. pallets-eco/cachelib
4. msiemens/tinydb
5. danielfm/pybreaker
6. barrust/pyprobables
7. fabfuel/circuitbreaker
8. tox-dev/filelock
9. prometheus/client_python
10. fgmacedo/python-statemachine
11. kevin1024/vcrpy
12. Delgan/loguru

Use the recorded default branch tip and follow first parents back to
the first commit dated at or before 2025-12-31 23:59:59 UTC. Consider
that head against its first parent, then the next older pair, up to 200
pairs per repository or exhaustion (2,400 pairs maximum). Use bare Git
objects only. Skip unavailable repositories and record exclusions.
Stop at the first qualifying pair. Break ties lexically by positive ID,
method ID and sibling ID. Retain that pair whatever the outcome.

## Eligibility before measurement

- Previously unused public Python repository, complete supported source
  on both sides under the existing 300-file, 200,000-byte file and
  2,000,000-byte snapshot limits. Require a root MIT, BSD-3-Clause or
  Apache-2.0 license, UTF-8 source, unambiguous modules and reviewable
  syntax. Retain at most 300 discovered definitions per side for this
  manual labeling pass. Never sample files or truncate a tree.
- A source-defined ordinary instance method changes executable body.
  Require stable class and method binding and an unchanged synchronous
  pytest fixture defined in the same test module as both tests, returning
  a fresh instance via direct class construction. Exclude yield fixtures,
  factories returned in place of instances, shared objects and ambiguous
  setup. Verify the class, setup and method lookup from source in both
  revisions under ordinary import and fixture delivery.
- Require an unchanged discovered top-level test whose first executable
  operation after a docstring calls that method directly on the fixture
  parameter. Admit bare calls, an assignment of the call or an assertion
  that starts with the call. Literal arguments are allowed. Require a
  sibling unchanged test using the same fixture that observes only
  unchanged behavior and has no path to the changed operation. Exclude
  unresolved dispatch, earlier actions, or an uncertain bypass. Allow
  syntax outside the resolver's current scope. Do not select on scores.
- Preserve companion changes. Label dependency on production edits
  separately from direct test changes. Count one definition, not each
  pytest row. Freeze all discovered IDs, ranges, draft rationales, direct
  edit status, uncertainty, coverage gaps, input and engine hashes before
  analysis. Record actual review. No execution, checkout, imports or
  installation of upstream code. No claims about runtime test outcomes.

## Comparison

Run the archived engine from `41420bf07f20e4b324516e0e6c7204ca2f5e8abe`
and the merged engine with the same frozen ULID settings. Use existing
scores, descending, then ascending stable ID. Compare all head definitions
and the unchanged competition separately. Also project only production
edits onto base tests if the source supports it. Show explicit direct
edits and removed IDs. At K = 1, 3, 5 and 10 list picks, affected misses,
uncertain and unnecessary picks, displacements, unused slots, classified
precision and recall over all affected drafts in scope. Uncertainty uses
a slot but contributes to neither denominator. Keep undefined ratios
explicit. Validate typed paths, both invocation sites and method ranges
where present, and the sibling's own evidence. Preserve the first result.
If no pair qualifies, publish the ledger and leave transfer unmeasured.

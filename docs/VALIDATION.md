# Validation record

## Milestone 111 · January 1, 2027

[WSGI delivery](../datasets/wsgi-delivery-v1/README.md) ·
[All panel decisions](../datasets/wsgi-delivery-v1/PANEL.md) ·
[Timing samples](../datasets/wsgi-delivery-v1/timing.json)

A clean detached checkout started at verified remote main
`8ee73551e13c8b02c85ca0951ce3b826b9cd0796` (PR #190).
Only CodeImpact dependencies were installed. Selected ignored parent
reports came from the local history archive with receipt checks, and
Make reconstructed historical prerequisites. Both original working
directories and the parallel developer-benefit work were left alone.
All analyzed source remained data.

**Baseline.** `make evaluate` matched the 25 authored cases (25 TP,
0 FP, 0 FN, 32 TN and two unclassified picks). `make evaluate-real`
and `make evaluate-real-v2` matched the recorded discrepancies with
56/201 and 327/581 selected. `make test-relay` passed 217 tests
with 16 warnings. The following passed locally.

```sh
make check-relay-source
make verify-relay-compatibility
make recount-relay
make recount-relay-fresh
make verify-relay
make verify-relay-fresh
make verify-relay-resources
```

The last command verifies the original failed resource decision. All
20 Relay first responses replayed, excluding the original volatile
timings. The 596-change report remains
`3e01aa311206f1e8a7ce46b13de0f0b3f2fc9d2e2b942720326a54d35f5c7712`.
The prospective receipt remains
`34ec82d61bd61c96f3734637b0a8a253654056fe06d0143b5aeb411ff0c25842`.

**Experiment.** `make test-wsgi` passed 104 focused tests and all
544 development controls. The [654-file freeze](../datasets/wsgi-delivery-v1/freeze.json)
preceded the [first reserved observation](../datasets/wsgi-delivery-v1/reserved.json).
Both generated products had 48 expected paths and 496 expected refusals,
zero mismatches. The reserved digest replayed with reversed inputs.
The products are authored examples. They give no estimate of transfer
on new projects.

```sh
make evaluate-wsgi
make verify-wsgi
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_wsgi --verify
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_wsgi --verify --reverse
.venv/bin/python -m scripts.evaluate_wsgi --case relay_063
```

The forward and reversed source orders under both 11 and 73 gave
identical bytes, SHA-256
`f4a670d4c88256f644bebd1d7bc3f5b283063a4af0b7ad93bbd0bda11a508991`.
The independent source walk agreed on all ten bilateral paths.
A separate count from IDs and labels matched 12,850 pooled and project
metric rows across four development groups, two pools, five budgets
and five engines. The 596 older orders matched Relay exactly.

Across the 20 projects, unchanged and uncapped, Relay had 45 TP, 49 FP,
45 FN and 92 TN. The successor had 55 TP, 49 FP, 35 FN and 92 TN.
Neither selected any of the three uncertain definitions. The gain is
confined to Spewe, with no protected losses or new false positives.
Source judgments remain drafts without human adjudication. Keep this
mechanism offline.

**Integrated checks.** `make check TEST_WORKERS=4` passed with
25,847 passed, six skipped, 30 expected failures, 122 warnings and
92% statement coverage of `src/codeimpact`. The web build completed
with a chunk-size warning. No dashboard behavior changed. This long
run started before the last focused controls and request-local reuse
were finalized. On the final files, `make check-static` passed (Ruff
checks, formatting and mypy on 144 sources). After verifying the ignored
ledger, policy table and scenario report from the archive, the following
follow-up passed 550 tests. Only the Linux-specific address-space test
skipped on macOS. Counts overlap with the integrated suite.

```sh
.venv/bin/pytest -rs --no-cov tests/test_wsgi_delivery.py tests/test_decision_ledger.py \
  tests/test_scenario_receipt.py tests/test_development_audit.py tests/test_evidence_corruption.py \
  tests/test_review_metrics.py tests/test_policy_study.py tests/test_benchmark_operation.py \
  tests/test_execution.py
```

**Cost.** `make benchmark-wsgi` ran after tests and replay stopped.
The median decision stage across 20 changes moved from 580.941 to
704.198 ms (+21.22%, maximum RSS +1.047 MiB). On Spewe alone it
moved from 24.595 to 148.849 ms (+505.20%, +2.391 MiB). These
are diagnostic windows with no full-chain release verdict. The
[original resource failures](../datasets/relay-v1/PERFORMANCE.md)
remain in force. No production code, public contracts or historical
study files changed.

## Relay rotation on clean checkouts · January 1, 2027

The original integrated `make check TEST_WORKERS=4` passed locally
(25,754 passed, one skip, 30 expected failures and 122 warnings).
Both GitHub workflows failed the rotation test at `dc1523b`. A clean
source export reproduced the failure because the ignored milestone 94
report `reports/fixture-runner-v1.json` was absent.

The timing tests now use the pinned resource history and two fixed
queue digests, comparing these references with the complete study
when present. A full schedule with one crowded sample must fail even
if all other samples have a quiet host. All 298 focused tests passed
with and without generated reports (16 warnings each). Static checks,
Relay resource verification and the Relay comparison passed. The
production verifier, recorded samples and release criteria are unchanged.

## Combined Relay and product studies · December 31, 2026

The release checkout at base `82842eb` combines the two studies on
CPython 3.12.16. All 678 Relay file pins and 106 product method pins
matched. The reverse patch in [the delivery archive](../datasets/relay-v1/DELIVERY.md)
reconstructed the documented first-version files, including the tests.
Its blank context lines retain the unified diff marker required for
the archived byte hash.

All 297 focused tests passed with 16 warnings. Static checks and the
authored, real and real-v2 baseline evaluations passed. The [24-project
recount](PRODUCT_TRANSFER.md) matched the original receipt, including
the 17 misses and the unchanged Relay order. Use this checkout as the
engine for [cold verification](../datasets/product-transfer-v1/README.md).
The individual development runs below predate this integration.

## Relay · milestones 105–110 · December 31, 2026

Local research checkout `12f436e0dd5893917aaa4df17509599fe7fdd037`,
CPython 3.12.0 and Node v24.2.0. See the
[technical comparison](../datasets/relay-v1/README.md),
[first measurements](../datasets/relay-fresh-v1/MEASUREMENTS.md) and
[decision matrix](../datasets/relay-v1/decision.json).
Production code, ranking, API schema and dashboard are unchanged.

### Reconstruction and first results

* Original recounts matched the operation-reach, path-closure, metaclass,
  protection, cross-file, proof-obligation and Compass receipts. Both
  Vantage and Compass source screens passed. The stricter compatibility
  check matched ten reports, 648 Compass file pins including the three
  explicit 3.12.16 repairs, twelve first observations and their scores.
  The repairs were verified on 3.12.0. This run did not execute 3.12.16.
* All four source, audit and archived resource checks from Atlas through
  Meridian passed, along with the Horizon binding and Prism and Meridian
  safety checks. The isolation guard passed 124 tests and both generated
  replays for 7,440 source pairs. The 46 provenance and 54 Compass tests
  passed. Reverse seed 73 reproduced the proof and Compass reports,
  including 1,486 protected decisions, 840 development tables and
  878 inventory rows. The optimized reverse Compass fresh replay and
  its independent recount of 1,260 tables passed.
* The successor development report covers 560 historical, 24 Vantage
  and twelve Compass changes. Its SHA-256 is
  `3e01aa311206f1e8a7ce46b13de0f0b3f2fc9d2e2b942720326a54d35f5c7712`.
  A development preview preceded the final accounting and alias checks.
  The stabilized report retained identical case records for all 596.
  History stayed at 1,475 / 743 / 53 / 1,378 plus 417 uncertain picks,
  Vantage at 89 / 68 / 7 / 86. Compass moved from 36 / 18 / 13 / 29
  to 49 / 18 / 0 / 29. Thirteen conditional additions, no removals.
  The [ambiguity audit](../datasets/relay-v1/AMBIGUITY.md) traces all
  341 ambiguous addresses. The five Compass discrepancies and all
  source judgments remain preserved.
* The new [source screen](../datasets/relay-fresh-v1/SOURCE.md) covered
  261 repositories and 7,433 pairs. It admitted 20 projects. Independent
  source readers reproduced 40 snapshots. Both agent drafts, protocol,
  admission ledger and transitive method pins were frozen before prediction.
  Study freeze SHA-256
  `f15e7e65d940b67293687f7eadc0d1dc4e9bf339261279be03635c24d1470376`.
  All 20 cold observations completed. First receipt SHA-256
  `34ec82d61bd61c96f3734637b0a8a253654056fe06d0143b5aeb411ff0c25842`.
  Score SHA-256
  `1b67a2335698071afe9d128657b82e9952782f84f5e3082d90127fb2fd6f2f92`.
  Unchanged primary draft 45 / 49 / 45 / 92 with three unselected
  uncertain tests. Alternate 43 / 50 / 47 / 92 with one uncertain pick.
  Neither draft shows an improvement over 104. No human review.
* A post-observation cross-check found a shared file-role defect in two
  historical and two new traces. The setup phase and source sites are
  correct. A fixture-only conftest was recorded as production. The
  [four affected records](../datasets/relay-v1/README.md#post-observation-correction-to-the-file-role-interpretation)
  cannot support a production attribution. First records remain unchanged.

### Regression and resource results

* The focused Relay suite passed 213 tests with 16 warnings, then 216
  with the same warnings after adding three cold-rotation controls. Earlier failing
  controls exposed phase and binding errors, unsafe registration aliases,
  receiver depth and import alias errors, control-arm overcredit, loss
  masking by equal counts and missing failure denominators. The regression
  target verified both halves of three campaigns, 11,336 generated pairs
  and 8,528 altered identity and receiver reports. The original request
  holdout preceded the additional alias fix. Its rerun is regression
  evidence only. A test lambda binding lint finding was corrected before
  the prospective freeze.
* All ten independent workload processes and both instrumented records
  preserved output signatures. The verified [diagnostic journal](../datasets/relay-v1/diagnostic.jsonl)
  showed aggregate CPU changes of −3.52% cold and −6.85% warm. Elapsed
  changes were +9.80% and −16.96%. Traitlets exceeded the 12 MiB
  additional peak allowance against ordinary. The load disqualified
  official measurement at that stage. No legacy operation trial folder
  was supplied in this checkout. The archived Compass diagnostic journal
  verified.
* A later [supplemental comparison](../datasets/relay-v1/rotation-result.json)
  reused Compass's three-workload schedule with the frozen Relay worker.
  The first preflight stopped on load before a reservation. After the
  other jobs finished the host passed preflight. All 555 worker samples
  were retained, including 16 Traitlets rows with excess load. Ordinary
  and optimized signatures matched on every row. Reading the saved
  phase independently reproduced its summary byte for byte. The study
  is unqualified overall. The two uncrowded workload medians exceeded
  shipped by 171.45% and 884.95% and their maximum peaks exceeded shipped
  by 13.625 and 24.172 MiB. There is no official pass.
* `make evaluate`, `make evaluate-real`, `make evaluate-real-v2`
  and `make check-static` passed. The final static pass covered 1,255
  formatted files and 144 files checked by mypy.
* `make check TEST_WORKERS=8` passed on the completed code in 1,427.64
  pytest seconds. There were **25,673 passes, one Linux-only address
  space skip, 30 expected failures, 178 warnings and 92% coverage**.
  Before the supplemental rotation adapter the same command had passed
  25,670 tests with the same skip, expected failures and coverage and
  156 warnings in 2,185.35 pytest seconds.
  The Vite production build passed independently and in the final run,
  with the existing large-chunk advisory. The comparison uses offline
  files only. No dashboard behavior or shared report contract changed,
  so the optional browser suite was outside this run.
* The earlier six-worker run started before all tests were present.
  It ended with 25,605 passes, one failure, one skip, 30 expected failures,
  112 warnings and 92% coverage. Under heavy load the CPU-exhaustion
  fixture hit its five-second wall budget first. It returned
  `analysis_timeout` instead of `resource_limit`. Replaying the whole
  execution module alone passed all 25 applicable tests before the
  successful full run. No resource limit, assertion or skip changed.
  Warnings include invalid escapes in archived text, a Starlette client
  deprecation and pytest deprecations.
* All individual Relay release steps passed. Seeds 11 and 73 with
  forward and reversed source order reproduced the development report
  with two workers and one. The independent audit rechecked 596 changes
  and 855 tables. Both drafts for the 20-project panel rechecked on
  reverse replay and separate recount. A second `make compare-relay`
  produced identical output with the matrix pinned. Runtime comparison
  with four and two workers respectively matched all 4,344 definitions,
  SHA-256 `9328cb50a27bd54c81ad5c5e8c4ca45f1f453f8316697ee79c1c2114907bf8ce`.
  The original Compass runtime matched all 4,248 decisions at both seeds
  with four and one workers. All four archived comparison projections
  from Atlas through Meridian passed. Case owner, constructor flow,
  logging delivery and fixture runner also passed both seeds in both
  file orders.
* Operation reach, path closure, metaclass flow, protection resolution and
  cross-file state each passed four verification modes with seeds 11 and
  73 and both file orders. Their focused suites passed 4,775, 1,907,
  2,127, 2,167 and 2,736 tests respectively. Operation reach also reported
  30 expected failures and eight warnings. The 100 digest remained
  `4cc9a286e3662cca45e1afae35f7954b35e86688d311f30e54d62f713834e8b2`.
  All eight Vantage modes matched the first observation. Running
  `make replay-vantage` and `make compare-vantage` with new
  `REPLAYS` and `RESULT` directories reproduced the earlier comparison
  JSON byte for byte. The adapter preserved IDs and ranks in 40 arms
  across 560 changes, including the existing `horizon_082` refusal.
* The 94 additional historical evaluation targets from CI passed,
  including both v6 and v7 suites. Accuracy, semantic-flow, lifecycle
  and safe-runner audits and the lifecycle projection checks passed.
  Several Node comparison runs emitted the experimental type-stripping
  warning. All 147 files retained in the local baseline copy match the
  corresponding current report files byte for byte. All 678 files in
  the prospective freeze still match their pins.
* Semantic flow, lifecycle, safe runner, Atlas, Horizon, Prism and Meridian
  each passed all eight determinism modes. These checks used the existing
  limits and dependency pins in this checkout. Hosted CI was not invoked.

## Compass integration on merged PR #188 · December 31, 2026

The integration checkout starts at `e5f32b1` with CPython 3.12.16. The
original experiment below used the earlier checker. Recomputing the
program fingerprints found one changed transitive dependency, the
inherited builtin slot checker from PR #188. The archived
[101 receipt](../datasets/proof-obligations-v1/pre-31216-receipt.json)
and [first Compass freeze](../datasets/compass-fresh-v1/freeze.json)
preserve the original inputs. The current 101 method digest and three
[explicit replay pins](../datasets/compass-fresh-v1/replay-31216.json)
cover the compatibility changes. First observations, scores, judgments,
order and historical report hashes are unchanged.

The integrated checkout passed `make check-static`, `make evaluate`,
`make evaluate-real`, `make evaluate-real-v2` and `make check-compass-source`.
The source check retained the original 12 of 240 projects. Recounting
the saved first observations matched all 1,260 prospective tables and
the original first receipt. The development recount matched 840 tables
and 878 errors. The 101 recount matched 1,486 decisions across 584
changes. These are checks of recorded results. The full-suite figures
below belong to the individual development runs.

## Compass · milestones 101–104

December 31, 2026. Independent local clone at
`ae6751d70ba1a7ea399b582a0599249bc8831e6b`, CPython 3.12.0. These are
offline source judgments. No shipped behavior changed. See
[the consolidated comparison](../datasets/compass-v1/README.md) and
[the prospective study](../datasets/compass-fresh-v1/README.md).

* The 100 recount and forward replay reproduced
  `4cc9a286e3662cca45e1afae35f7954b35e86688d311f30e54d62f713834e8b2`.
  The original three uncapped baselines were independently reproduced.
  The four source checks from Atlas to Meridian and the recounts of
  operation reach, path closure, metaclass flow and protection resolution
  passed, as did Vantage source validation and the Prism, Horizon and
  Meridian safety checks.
* The [101 report](../datasets/proof-obligations-v1/receipt.json) hashes to
  `2c7d79d08b59b474b0f52e861b9486db67a71fed6b88bd474f003190990894f2`.
  Its recount reconciles 1,486 decisions, 1,986 reasons and 2,972 test
  sites. Four draft false positives leave at 101. The guard retains
  `AnalyticsTests.test_empty`. The two other runner vetoes and all
  fourteen tox cases stay in force.
* All 124 guard tests passed. The [generated study](../datasets/isolation-guard-v1/README.md)
  checks 7,440 distinct source pairs. Both receipts repeated under seed 73.
  The reserved file SHA-256 is
  `d4655b54593d50b488568e6ed07c67cfa3c8aef254ced702b09385eeb694420d`.
* Compass forward report SHA-256
  `287c5427210299489b5428d02e8d240590545621b67834b6ffd925940fef0d42`.
  Its separate recount matches 840 tables and 878 development errors. On
  unchanged historical tests the first draft has 1,475 TP, 743 FP, 53 FN
  and 1,378 TN. Each of the two fixture routes contributes two conditional
  recoveries. Three extra picks leave in a different project. All Vantage
  orders of the combined comparison match 100. The optional priority rule
  loses one affected selection at ten in both pools of `maps_quota` and
  was rejected. The primary queue has no protected losses.
* Local audits for Atlas, Horizon, Prism and Meridian passed after
  reconstructing missing local predecessors. Five historical verification
  targets reproduced their original report bytes at seeds 11 and 73,
  both file orders. Operation reach passed 4,775 focused tests with 30
  expected failures and eight warnings, path closure 1,907, metaclass flow
  2,112, protection resolution 2,166 and cross-file state 2,735. The last
  target includes `make test-cross-file-state`.
* The 46 provenance tests and 52 Compass tests passed. Seed 73,
  reversed source order and one worker reproduced the 101 report and the
  combined comparison from the original seed 11 runs. The independent
  aggregate review matched every development table. Three workers on
  seed 11 and two in reverse on seed 73 reproduced the operation
  [equivalence file](../datasets/compass-v1/equivalence.json) byte for
  byte. All 4,248 decisions matched the unoptimized search with 218
  shortcuts. The comparison exercises proposals before checking.
* The [first prospective receipt](../datasets/compass-fresh-v1/receipt.json)
  hashes to `74a42a2374354674fa516d36eae8ff3d9d57757a9e6186aaff613fbd302bbdbd`.
  The full optimized chain with reversed source order and seed 73 reproduced
  every stable response of the cold seed 11 run. All 1,260 tables recount.
  The score SHA-256 is
  `45508bf53df859d53dbe2e3ad35ac688e22b765bf4050e626d92e15494c034da`.
  No failure, no fresh gain. For the 12 projects both drafts give 36 TP,
  18 FP, 13 FN and 29 TN on unchanged tests. Five of 13 confirmed paths
  refer to an edit outside the label interval. See the
  [per-test audit](../datasets/compass-fresh-v1/FIRST_ERRORS.md). SQLow
  does not demonstrate the required whole-change bypass. The original
  judgments stand. Leaving this disputed project out separately gives
  32/15/13/29 with no relative gain.
* The [resource comparison](../datasets/compass-v1/PERFORMANCE.md)
  was refused for official timing because of host load. The diagnostic
  reproduced all 45 fresh process signatures. All three workloads exceed
  the numeric median limits relative to shipped. Riprova uses an extra
  16.953 MiB peak. No production recommendation follows.
* `make evaluate` reproduced the 25 authored cases with 25 TP, 32 TN and
  two unclassified picks. `make evaluate-real` selected 56/201 and
  `make evaluate-real-v2` selected 327/581. All passed. The four frozen
  resource checks from Atlas through Meridian passed.
* Final `make check-static` passed with 1,210 formatted files and 144
  checked by mypy. `make check TEST_WORKERS=10` passed on the completed
  tree in 1,621 s of pytest time. There were 25,342 passes, one Linux-only
  address-space skip, 30 expected failures, 146 warnings and 92% coverage.
  The web production build passed with a large-chunk advisory. Warnings
  include dependency deprecations and syntax warnings in archived source.
* Earlier attempts remain in the local logs. The first stopped on three
  import-order errors during editing. A two-worker run started before the
  final guard and remaining tests were on disk. It had 25,329 passes, one
  skip, 30 expected failures, 100 warnings and three failures. Two worker
  tests exceeded time budgets. A parameter reference to a callable passed
  the enum guard in that process. The guard and its tests changed 31
  seconds after launch. The exact loaded version cannot be established.
  Replaying both files on the frozen tree gave 149 passes and one skip.
  The full clean-process run above also passed without changing assertions,
  analysis, limits or labels after measurement.
* Web type checking via `./node_modules/.bin/tsc --noEmit` and
  `npm run build` passed. The package has no `typecheck` alias.
  `npm run test:e2e` passed 547/581 on the loaded host. Failures
  included HTTP 504 responses and Playwright timeouts.
  `npm run test:e2e -- --last-failed --workers=1` passed 33 of the 34.
  The last mobile LFU check received the API time-budget message instead
  of a report. Running `npm run test:e2e -- --workers=1 --project=mobile tests/diagnostics.spec.ts:267`
  passed. All 581 thus passed across attempts, with no snapshot or time
  limit changes. There was no clean single full browser run.

## PR #188 compatibility and keyboard focus · December 31, 2026

At `ae6751d`, both hosted Python jobs failed during the import of
`scripts.metaclass_avoid_check_machine`. On CPython 3.12.0, `BaseException`
owns both mutation wrappers. On 3.12.16 it inherits them from `object`.
Indexing its own dictionary failed at `__setattr__` before the machine
could evaluate a single proof. The cascade included the two independent
hash-seed subprocess tests. Both errors reproduced locally.

The checker now resolves the two names on the two trusted builtins,
retains only wrapper descriptors, and compares by identity. Missing slots
and overrides cannot enter that shortcut. The existing checks on receivers,
arguments, descriptors and frozen records still apply. No captured program
runs. All 14 new tests passed on 3.12.0, 3.12.16, 3.13.15 and 3.14.7.
The affected modules on 3.12.16 passed individually (330, 388 and 219
tests) and in reversed module order with both subprocess tests (939
passed with two workers). All 114 evaluator tests passed.

The three `pre-31216-receipt.json` files preserve the exact preceding
integration receipts. The tests pin those bytes and compare the entire
successor after substituting only the following recomputed source hashes.
The original first receipts and the operation and path studies are unchanged.

| Study | Dependency | Previous | Successor |
| --- | --- | --- | --- |
| Metaclass flow | Machine source | `f1da7956` | `ca336534` |
| Metaclass flow | Closure | `99079dea` | `fde26f6a` |
| Protection resolution | Method | `2d35b70a` | `ca8f71a2` |
| Cross-file state | Method | `f40c6c71` | `be41ce08` |

Rebuilding from the PR's authenticated Prism and Horizon outputs gave
the same five report files as the existing seals. Operation reach and
path closure reproduced `55e3c64e` and `6cfafd6f`. For the three studies
that load the machine, both file orders under seeds 11 and 73 matched
`23bedbd3`, `3ea1b588` and `4cc9a286` respectively. Byte equality covers
IDs, ordering, evidence, decisions, rejections, metrics and protections.
The independent recounts passed. Cross-file state still has 36 confirmed
records, five withdrawals, one restoration and zero crashes across 584
changes. The contracts, assumptions, draft labels and release limits are
unchanged. The 25-case authored evaluation also passed.

The hosted mobile WebKit trace showed twelve rows before the skip-link
assertion failed. The trace alone did not identify the next focus target. On
the unmodified app a focus listener moved to the skip link once during
explorer activation. WebKit recorded explorer → link → explorer with
all twelve rows available at each event. Both explorer calls came from
the workspace layout effect under React development Strict Mode. The API
response and row count therefore could not establish focus stability.
The original test alone passed 20 times locally even before the repair.
The new regression failed with the inactive link and passed after making
the initial focus and scroll run once per keyed report. Explicit later
navigation and recorded-page startup retain their own focus behavior.

The original mobile test passed 20 times serially and 20 times with
three workers after the fix, including explorer activation, skip-link
focus and visibility, Enter navigation, review ordering, filters and
complete exports. All 40 impact tests passed across five projects.
The build and Prettier check passed. Local runs under heavy contention
also hit startup and analysis deadlines. The first full browser pass had
18 failures (nine analysis timeouts, four still loading and five test
timeouts). With reduced contention the same command passed all 586 tests
at normal concurrency. Local accessibility passed 152 checks and visual
preview rendered 32 cases. The canonical ARM64 comparison belongs to CI.

The first full Python run under load exceeded the LFU worker deadline
and the CPU fixture's wall limit. All ten worker controls passed separately
under lighter load. No timeout, resource limit, skip or expected failure
was changed. With all five study reports present, the four-worker
`make check` on 3.12.16 finished with 25,132 passes, six skips, 30 expected
failures, 92% statement coverage and a successful web build. Both parent
studies also matched in all four verification modes.

## Cross-file state · milestone 100

The original study ran on December 30, 2026 with CPython 3.12.0 in the
detached research worktree. The
[study](../datasets/cross-file-state-v1/README.md) starts from the sealed
order of milestone 98 and the inventory of milestone 99. The history and
Vantage are development data with draft labels. The shipped analyzer, API,
schemas and dashboard are unchanged.

* The question was asked about all 216 accepted avoidance proofs in 86 of
  584 changes. 73 of the 86 have no usable runner settings, so nothing is
  known about their other files. For 36 tests both sides agree that no other
  file can disturb the proof. 23 of the 36 are in runs without another
  collected file. 13, in five projects, have one.
* Of the 23 older withdrawals 22 are confirmed. pytest collects no other file
  in their projects. One returns to the queue:
  `tests/test_binfootprint.py::test_version_tag` in `prism_257`. The import of
  a neighbor there opens a data file and decorates with code that the method
  does not follow. Its label is unaffected.
* Of the ten tests that milestone 99 kept for other files alone, five leave.
  All ten are in `meridian_046` and labeled unaffected. The other five stay,
  because tests of their own file patch the class that they read. The contract
  accepts no restoration there.
* The panel has 65 TP, 38 FP and 2 FN on the unchanged tests, against 65, 43
  and 2. The 560 older changes have 1,471, 746 and 57, against 1,471, 750 and
  57. Vantage keeps 89, 68 and 7. No budget of any change loses an affected
  pick.
* All gains are in one project. The contract asks for two, so the method is
  not recommended for adoption.
* The checker was written from the
  [contract](../datasets/cross-file-state-v1/CONTRACT.md) without sight of the
  producer. It confirms all 36 records of real projects.
* An adversary wrote 885 programs, 771 of them unsafe. The older method has a
  proof to ask about for 765 of those. None passes both sides, none passes the
  producer alone, and one passes the checker alone: a type alias with a lazy
  value, which the producer refuses. Both sides accept 102 of the 114 harmless
  ones. The checker refuses all 1,322 damaged records and inputs.
* The receipt names the report
  `4cc9a286e3662cca45e1afae35f7954b35e86688d311f30e54d62f713834e8b2`. Seeds
  11 and 73 in both file orders gave it again with one worker each, and the
  sealed run had eight workers. A copy with the evaluators and receipts of
  the pending release gave it as well. The recount agrees on all totals.
  294 s with eight workers on a busy machine, at most 507 MiB per process.
* `make evaluate`, `make decision-ledger`, `make check-vantage-source` and
  `make verify-protection-resolution` passed. So did the recounts of
  milestones 95, 96, 98 and 99. One repeated evaluation of milestones 95, 96
  and 98 gave each sealed digest.
* `make verify-cross-file-state` passed: 2,735 focused tests, the four repeats
  and the recount.
* `make check TEST_WORKERS=14`: 23,781 passed, 1 skipped, 30 expected
  failures, 92% coverage, web build passed. It took 27 minutes on the busy
  machine.

### Integration on December 31, 2026

The release branch starts from `5abe6c9` and includes the daily health
report from `e1957ad`. The only change relative to the reviewed parent of
milestone 98 was `docs/maintenance/daily-health.md`. All 2,735 cross-file
tests passed on the integrated code. The authored baseline matched, as
did the separate recounts of 520 metaclass totals and 240 runner totals.
The original cross-file receipt and both sets of earlier receipts are
preserved.

### First failures and what they showed

* The first producer accepted a test class with only `runTest`, a `+=` on an
  alias of a shared list and a module-level `setup()`. In the logged runs 13
  unsafe programs passed both sides at some time, among them a module-level
  `__getattr__`, a dataclass factory that returns a shared list, and texts
  that import a module, as in `patch("helper.SIZE")`. Each became a rule in
  sections 14 and 15 of the contract. In the last round the code was frozen:
  none of 32 new unsafe programs passed both sides.
* The sealed method of milestone 98 misses `runTest`, `setup()`, a module-level
  `__getattr__` and `*=` through a local name when the program stands in the
  test's own file. None of the 23 withdrawals has one of these forms. A test
  records all four.
* Two identical runs once gave different answers. A cache used the address of
  an object as its key, and Python had used the address again for a later
  proof. The cache now keeps the object. A regression test fails with the old
  code.
* A search of my own for 56 ways to hand a shared list on first found nothing,
  because one line of its library blocked every program. With a control
  program that has to pass, it found seven gaps.
* The first checker declined 13 older withdrawals because of other tests in
  their only test file. The older proofs have settled that. The contract now
  says so, and this is the one later rule that keeps withdrawals.

### Limits

* The evidence covers the plain command `pytest` in one process. Options,
  plugins of the project and parallel runs are outside of it.
* A rehearsal with a stand-in for the checker printed totals with labels
  before section 15 was written. No rule in it names a project, and all but
  one can only keep more tests.

## Protection resolution · milestone 99

The original study ran on December 30, 2026 with CPython 3.12.0. The
[study](../datasets/protection-resolution-v1/README.md) starts from the
sealed combined order of milestone 98. The history and Vantage are
development data with draft labels. The shipped analyzer, API, schemas and
dashboard are unchanged.

* No protection is lifted. Every total of milestone 98 stays: 65 TP, 43 FP
  and 2 FN on the unchanged tests of the panel, 1,471, 750 and 57 on the 560
  older changes, 89, 68 and 7 on Vantage.
* The study asked about 1,486 protected tests in 176 changes. 1,164 have a
  protection of another kind. 59 have an avoidance proof, 30 of them with
  supported settings. Ten meet every condition except one. The file of the
  test must be the only test module, and their project has a second one.
* Without that condition the ten would leave, all labeled unaffected, all in
  one project: 33 instead of 43 unaffected picks on the panel, 60.19% to
  66.33% precision at 97.01% recall. That is a diagnosis and no order uses it.
* The checker was written from the
  [contract](../datasets/protection-resolution-v1/CONTRACT.md) without sight
  of the producer. It refuses all ten under the final rule and confirms all
  ten in the diagnosis.
* The two sides withdraw 36 of 342 authored programs, all of them safe, and
  none of the 305 that must stay. The checker refuses all 224 forged inputs.
  Alone, the producer is wrong about 11 programs. The checker keeps those.
* `make verify-protection-resolution` reproduced
  `3ea1b588ce6a81b19ea3d664243a41a94d3a4338b2261215ad66c0e75f794908` with
  seeds 11 and 73 in both file orders, with one worker each. Single runs with
  three and six workers gave the same digest. The recount agreed on 240
  totals. A run takes 60 seconds with six workers and at most 722 MiB per
  process.
* PR #187 corrected the handling of a failed avoidance search. The integrated
  milestone 98 receipt pins that dependency change. With the integrated
  parent, the original milestone 99 report matched byte for byte and the
  recount verified all 1,486 protected tests and 240 totals.
* `make evaluate`, `make decision-ledger` and `make check-vantage-source`
  passed. So did the recounts of milestones 95, 96 and 98, and one repeated
  evaluation of each gave its sealed digest.
* The second full `make check` passed: 21,046 tests, 1 skipped, 30 expected
  failures and 92% statement coverage in 12 minutes 30 seconds with 14
  workers, then the production web build. It ran before this line was written.

### First failures and what they showed

* The first draft run withdrew the ten tests. Then the adversarial programs
  found state that a second test file leaves behind, a plugin in a tox
  command, a doctest in `test*.txt`, a plugin in `.coveragerc`, a module-level
  `setup()` that older versions of pytest call, and a package setting that
  moves the import root. Both sides had accepted all of them. The rule was
  tightened three times. Each time it could only keep more tests.
* An earlier trial missed 806 protected tests, because the oldest decisions
  are in a separate file. The run now stops when its list differs from the
  list of milestone 98.
* The older policy saved only its first problem. Lifting that one alone
  would have hidden a `conftest.py` and a use of `__import__` in the same
  project. The study derives every stop again.

* The first full `make check` failed. `tests/test_protection_check.py` did not
  put the repository on the import path, so its tests could not load there.
  Earlier focused runs used `python -m pytest`, which hides that. The file now
  sets the path like the others. Running the evaluator and producer tests
  separately during integration exposed the same dependency on collection
  order. Both suites now set up their own import paths.

### Integration safeguards

Eight new regression cases failed before the fix and passed after it.
A checker returning the string `confirmed` could authorize a withdrawal
even though the contract accepts only `None`. A failure in the diagnostic
check could also abort the run. The evaluator now keeps the test on an
invalid response, an internal stop or a disagreement. The independent
recount rejects withdrawals recorded alongside an internal stop.

The [first receipt](../datasets/protection-resolution-v1/first-receipt.json)
is preserved byte for byte. The [integration receipt](../datasets/protection-resolution-v1/pre-31216-receipt.json)
changes only the evaluator source digest. A regression checks that the
original report hash, predictions, decisions and every other field remain
identical.

### Limits

* The proofs of milestones 95 to 98 assume that other test files leave
  captured modules as they found them. Seven of their 23 withdrawals are in
  changes with a second test module, so they lean on that. All seven are
  labeled unaffected.
* The sealed methods share the errors with the module-level `setup()`, the
  coverage plugin and the import root. None of the 23 withdrawals has such a
  function, option or pair of files.
* The history showed before this work that all 29 candidates are labeled
  unaffected. So it cannot show whether a wider rule is safe.
* A CI workflow or a Makefile can start pytest with other options. Their text
  is not captured.
* Not run: browser suites, hosted CI, a Linux run, a human label review.

## Metaclass flow · milestone 98

The original CPython 3.12.0 run took place on December 30, 2026.
The [study](../datasets/metaclass-flow-v1/README.md)
starts from the sealed combined orders of milestones 96 and 97. Vantage was
open before this work began, so every number here is a development result
with draft labels. The shipped analyzer, API, schemas and dashboard are
unchanged.

* Nine of 584 changes define or name a metaclass. On unchanged Vantage tests
  without a budget the combined order moves from 74 TP, 68 FP, 22 FN and 86
  TN to 89, 68, 7 and 86. That is 52.11% to 56.69% precision and 77.08% to
  92.71% recall. 13 of the 15 new tests are in one
  project and two in another. The Meridian panel stays at 65 TP, 43 FP and 2
  FN, and the 560 older changes at 1,471 TP, 750 FP and 57 FN.
* No protected test and no sealed proof left an order. No checker accepts a
  wrong claim about the 527 authored programs or the 8,050 generated ones. The
  producer makes two, both in authored programs. The checkers refused all
  3,375 false records.
* `make verify-metaclass-flow` reproduced
  `23bedbd3ce33450403237ac1f4d0f7518fea6ed09408ed68bad493d6d034f6ed`
  with seeds 11 and 73 in both file orders, and the recount agreed on 520
  totals and 72 intervals.
* The extended producer answered all 584 changes. Of 1,222 accepted sealed
  proofs it repeated 1,221 with the same record. One arrival proof in
  `safe_wait` is not repeated, because a class there holds an outside queue
  object that could be a descriptor.
* `make check-static` passed Ruff on 1,094 files and mypy on 144 production
  files. `make check` ended with 18,889 passed tests, 0 failures and 1
  skipped in 527 seconds of pytest, with 92% production statement coverage
  and a complete web build. Another 30 tests are strict expected failures.

### Integration with PR #187

The first reverse replay stopped at `Metaclass flow drift in program`.
Of the 588 files covered by the code digest, only
`scripts/evaluate_path_closure.py` differed. PR #187 fixed how it
handled a crash in the avoidance search. The
[first receipt](../datasets/metaclass-flow-v1/first-receipt.json) is
preserved byte for byte. The [integration receipt](../datasets/metaclass-flow-v1/pre-31216-receipt.json)
changes only `program.closure`. A regression test checks that every other
field stays identical, including the original predictions and report hash.

The integration run passed 2,112 metaclass and shared error tests and
232 earlier error and closure tests. The 200 generated smoke cases had
no incorrect accepted claim. All 25 authored cases matched their baseline.
A fresh forward replay with seed 11 matched the original report byte for
byte, including all recommendations and the seven remaining Vantage misses.

### First failures and what they showed

* The first contract said that an object with `__set__` in a metaclass
  always answers before the class. Python asks for `__get__` too. Producer
  and checkers followed the contract, so both accepted a wrong claim. The
  sealed method has the same error for ordinary classes. [Six kinds of
  wrong avoidance](../datasets/operation-reach-v1/LIMITS.md#wrong-avoidance-claims-that-both-implementations-accept)
  pass both of its sides. No measured withdrawal rests on them.
* Two methods of the new class had the name of something in the parent
  class. One hid the search for namespace packages. A test now compares all
  names, those of instances included.
* The full comparison found what the authored programs had missed. 47 sealed
  proofs were lost because a method called itself, 14 because a lookup
  before a write counted as a read, 20 because every undecided class
  attribute counted as a possible descriptor, and 3 because a slot such as
  `__non_key__` counted as a name of Python.
* An independent review of the finished code found one more kind that both
  sides accept, a patch that Python refuses. It is repaired in the new method
  and stays in the sealed one.

### Limits

* The gain comes from two projects that were known when the method was
  written. Whether it repeats needs another panel.
* The 281 Traitlets searches of the resource benchmark still end without a
  proof, now at a call of `globals()`. The inherited time and memory limits
  still fail and were not measured again.
* No interpreter confirmed the expected answers of the authored programs.
* Not run: browser suites, hosted CI, a Linux run, a human label review.

## Operation reach, path closure and Vantage · milestones 95 to 97

The original study ran on macOS with CPython 3.12.0 in a worktree based
on `7e1aee63bff380a5b5567f5ef1bf3f69a7ff5dca`.
The [reach](../datasets/operation-reach-v1/README.md) and
[closure](../datasets/path-closure-v1/README.md) studies start from the
Fixture runner order. All labels are agent drafts without a human review.
The shipped analyzer, API, schemas and dashboard are unchanged.

* The parent passed first, on untouched code: 3,980 recounted rows,
  `make check-static`, `make evaluate`, the Meridian, Prism and Horizon
  safety targets, and the verify targets of milestones 91 to 94 with 391
  tests. The first `make audit-meridian` stopped at a missing local
  matrix. It passed after `make evaluate-meridian` had reproduced
  `51b48352877d9e27f31e759970f4d071193ddd782e4e5a03429a65c88f2a5bb0`.
* `make test-operation-reach` passed 4,761 tests.
  `make evaluate-operation-reach` accepted 992 of 1,009 reach records. It
  added 28 unchanged tests, 4 of them in authored examples and the others
  in 12 projects. By draft label 24 are affected, 0 unaffected and 4
  uncertain. The unchanged panel moved from 54 TP, 47 FP and 13 FN to 65
  TP, 47 FP and 2 FN, the full history from 1,447 TP and 770 FP to 1,471 TP
  and 770 FP. All 2,875 parent selections kept their order.
  `make verify-operation-reach` reproduced
  `55e3c64ec9aaa623c83a58baefe364d34f31d25958683da4b2024da5c256f463` with
  seeds 11 and 73 in both file orders.
* `make test-path-closure` passed 1,906 tests. `make evaluate-path-closure`
  accepted 212 of 241 avoidance records. On the panel, `cuts` withdrew 4
  unaffected, 0 affected and 0 uncertain unchanged picks. In the full
  history these are 20, 0 and 0 in 5 projects. 29 more extras have a
  confirmed proof and stay, because an earlier study protects them. 0 more
  wait only for their runner settings. The combined order on the unchanged
  panel has 65 TP, 43 FP, 60.19% precision and 97.01% recall.
  `make verify-path-closure` reproduced
  `6cfafd6fb9bf8bf12ccd275df0ae163c8663cfdea9fc4993dce9fdaadf16d284` with
  seeds 11 and 73 in both file orders.
* `make decision-ledger` derived all 4,365 rows again and matched the saved
  rows and the receipt
  `1efdac90a3d96a2253c01f5ec384600d8f20d3f19a08801bbc13ee7ceab62eba`.
* `make policy-study` built seven arms from the final proofs. They leave
  out `closed-cuts` and the two diagnostic arms of the closure study and
  add `combined-ranking` and `unconditional`. Ranking alone puts 17
  affected tests in the first slot of the unchanged panel, against 16
  before. Under some budget it has fewer affected picks than an earlier
  order in 1 of the 560 changes.
* `make scenarios-smoke` asked for both proofs of 1,069 authored scenarios.
  47 claims of the producer contradicted the scenario model, and the
  checkers refused all of them. `make scenarios-full` wrote 61,483
  scenarios, of which 42,945 differ in their events. 29,646 were supported,
  11,972 rejected, 1,327 unverified, 0 timed out and 0 did not run within
  the time limit. 631 claims of the producer contradicted the model, in
  five groups, and the checkers refused all of them. The checkers were
  corrected with earlier runs of the same scenarios, so this is a
  regression result. The avoidance checker accepted 0 of 19,454 false
  records. Rewrites that keep the meaning, and edits that break one
  premise, ran on 575 changes. They gave 0 wrong claims, 11 lost proofs and
  0 errors.
* `make corruption-audit` changed one thing in each of 5,452 copies of 20
  valid records, or in their programs. The checkers refused 5,152. Of the
  accepted copies 195 are still true, 69 change only a count of the search,
  36 name a wrong detail of an assumption and 0 carry a false claim or
  false evidence. The [record audit](../datasets/path-closure-v1/CORRUPTION.md)
  has one row for each changed field.
* [Vantage](../datasets/vantage-v1/README.md) has 12 general and 12 enriched
  projects with 274 test definitions, 250 of them unchanged. The [protocol](../datasets/vantage-v1/screen/PROTOCOL.md)
  is older than the first search. Two agent drafts of the labels agree on
  268 of the 274 definitions, with a Cohen kappa of 0.956. Both drafts were
  sealed before the freeze
  `39716ed0ad4d9ee48479f27c1d6a88918f9f0bd2d80c23f9cf9cb1cd6c22f89a`. The
  first observation
  `1e7646c864bb775f0c29f2fb02d9abeb103de404f62c45cce47b2ef84259b129` ran
  once and is complete. `make replay-vantage` matched it in 8 of 8 process
  states. On unchanged tests without a budget, the combined order has 74
  TP, 68 FP, 22 FN and 86 TN. The milestone 94 order has 73, 71, 23 and 83,
  and the shipped order has 73 TP and 71 FP. The 95% interval of the recall
  difference from 2,000 paired project draws is +0.00 to +3.74 points.
  These release conditions fail for the combined order: `assumptions`,
  `checked proofs`, `replication`. These are unavailable: `audits`,
  `resources`.
* `make benchmark-operation` timed 648 fresh processes on python-aioretry,
  Riprova and Traitlets. The combined arm may raise the median by at most
  25%, 20% and 10% against each reference and the peak memory by at most 12
  MiB. The largest increase of the median is 170.8% on python-aioretry,
  974.8% on Riprova and 96.9% on Traitlets, and the largest extra peak is
  24.0 MiB. The time limit fails on python-aioretry, Riprova and Traitlets.
  The memory limit fails on python-aioretry, Riprova and Traitlets. The Mac
  slept for six hours during this run. No sample was removed. These inputs
  have no captured runner settings, so the avoidance search is timed and
  withdraws nothing.
* `make check-static` passed Ruff on 1,076 files and mypy on 144 production
  files. `make check` ended with 16,776 passed tests, 0 failures and 1
  skipped in 605 seconds of pytest, with 92% production statement coverage.
  Another 30 tests are strict expected failures. They mark known limits of
  the frozen producer, either a wrong claim or a proof that it does not
  find.

### First failures and what they showed

* During integration, a regression test showed that the offline closure
  evaluator could hide a crash in the avoidance search behind a successful
  reach claim. It now records the failure and keeps the test without
  granting it a ranking advantage. The independent recount rejects a
  promotion in that state. All 148 closure evaluator tests passed, and
  the original 560 changes still matched the recorded totals. A new Vantage
  replay with seed 73, reversed files and prepared workers matched all
  eight saved replays byte for byte.
* A first closure over names cleared 5 of the 770 historical extras and
  also 12 affected picks, because a name does not show which object a call
  reaches. The proof now follows every branch.
* Without rules for callbacks, loaders and plugins, 527 extras finished
  without the change, and so did 326 affected picks. Django, a child
  process or a test helper had entered the edit out of sight.
* The first complete avoidance run cleared 32 affected picks. Stricter
  rules for shared state, unknown values and outside errors left one,
  where the change adds a skip mark that pytest reads. The check now
  covers names that the runner reads.
* The first reach checker accepted 483 of 1,041 records. In 440 cases it
  derived another result from the same source. The producer had followed a
  private call although a subclass defined its long name `_Safe__open`.
  The checker had let an open file swallow an exception. A few errors were
  on both sides, such as `[1].sort(None)`, which raises in Python.
  Agreement of the two is therefore no proof by itself.
* The captured runner files alone would have turned 32 open changes into
  supported ones. The settings reader therefore needs the complete tree.
* One panel test of change 276 avoids the edit only when it runs alone.
  Two earlier tests of its class register calls that run the edit later. A
  proof now has to hold after the other tests of the file ran.
* The wording of a refusal depended on the hash seed for 18 tests and on
  the order of the questions for seven. No proof, decision or order
  changed. The engine sorts these names now and keeps no wording of an
  earlier test. The four runs of milestone 96 had found the second case,
  and its first receipt was withdrawn.
* A review of the finished code found that the protections were
  incomplete. The lifecycle study saved its decisions under a name of its
  own, and all readers had missed them. Five of 25 withdrawals broke the
  rule, three of them on the panel, and stay in the queue now. 61 tests
  that this study had withdrawn are no candidates any more. Milestone 95
  was sealed again, with the same additions and one less group of
  questions. No prediction on new projects existed at that time.
* The producer kept one table for each builtin class as long as its
  process lived. A change whose test sets `ValueError.__str__` could alter
  the answer about the next change. Two authored changes in both orders
  showed it. None of the 560 changes writes to a builtin class. After the
  repair 1,007 of 1,009 records were identical, and two list one more
  assumption.
* 510 ordinary expressions that raise, such as `os.environ['a'] = None`
  or `typing.List[1, 2]`, went into a `try` with the change in its
  handler. The producer wrongly cleared 33 of them, and the avoidance
  checker had let 15 of these pass. It refuses them now.
* Both sides still cleared tests after another test of the file had
  changed an object of the standard library, such as
  `Sized.register(int)` or `log.error = own`. The avoidance checker now
  treats such a call or store as unknown state.
* Several helper agents ran small programs of their own, some of them under
  pytest, to compare Python with a checker. The study rules did not allow
  this. The programs held no code of an analyzed project and were deleted.

### Limits

* The panel and the history guided the method. Only Vantage measures new
  projects.
* Nothing is withdrawn outside the 96 of 560 changes with supported runner
  settings. Of the others, 364 are authored examples without settings, 26
  have no captured runner files, 72 have an open setting and two change
  one. The history therefore says little about how often an avoidance
  proof would hold.
* Protections of earlier studies stay in force, also where the reader
  supports the settings. They cover 33 of the 47 extras of the panel.
* A proof says that a changed operation starts, or that no followed path
  starts one. It does not say that a test fails. The full test suite
  stays the merge gate.
* Producer and checker share the contract and the parser of Python. An
  error in the contract can pass both. The [known limits](../datasets/operation-reach-v1/LIMITS.md)
  list 84 small programs on which the frozen producer still makes a wrong
  claim, and one test checks that the second implementation refuses each.
  A few reach claims after a line that always raises pass both sides, and
  so do six kinds of wrong avoidance that milestone 98 found later. In
  the 560 changes the only such defects are eight records with a missing
  entry, and all eight are refused.
* Not run: browser suites (no dashboard file changed), hosted CI, a
  Linux run and a human review of the labels.

## Advisory PR summary

The [opt-in example](USAGE.md#optional-ci-step) was checked locally on
December 28, 2026 with Python 3.12.0 at `7b9c192`, with the walkthrough
and separate Case owner work present. The earlier CI snippet required
prepared snapshots and wrote a local file. The new example reads a PR
event and writes a job summary. Routine workflows, dashboard behavior,
analyzer selection and report schemas are unchanged by this work.

* The first `.venv/bin/pytest --no-cov tests/test_pr_summary.py -x`
  stopped at the missing adapter. The first implementation passed 42
  tests with three previews deselected. One malformed repository name
  returned an upstream error instead of an input error. The event
  validator now rejects that name before any request with exit 2.
  The next run passed 51 of 52. The fixture example expected a resolved
  dependency for an unsupported pattern. It now exercises an injected
  fixture that calls an edited helper.
* `.venv/bin/pytest --no-cov tests/test_pr_summary.py tests/test_github.py tests/test_horizon_review.py tests/test_cli.py tests/test_revision_evidence.py`
  passed **158 tests** in 18.05 s with one Starlette deprecation warning.
  The preceding run also passed 158, with an extra warning from an empty
  test matcher that was removed. Both same-repository and fork simulations
  matched the shipped `python -m codeimpact.cli --demo` report after
  checking the revision label separately and ignoring elapsed time.
  These use the same checkout input files and the real isolated worker.
  A final standalone `.venv/bin/pytest --no-cov tests/test_pr_summary.py`
  passed all **53** new tests in 6.70 s with the same deprecation warning.
* `make check` passed in 42 min 5 s. Ruff checked 915 files, mypy checked
  144 source files and pytest reported **8,793 passed**, one skip and 120
  warnings in 2,516.14 s with 92% production statement coverage.
  `.venv/bin/pytest --no-cov -rs tests/test_execution.py::test_linux_address_space_limit`
  confirmed the Linux-only skip on macOS. The web build passed with the
  existing 565.84 kB lazy comparison chunk warning. No dashboard behavior
  changed in this milestone, so browser suites were not repeated.
* Mock HTTP tests used different target, merge-base, head and synthetic
  merge IDs. They exercised movement before and during import, deleted
  dependencies, inconsistent comparisons, damaged blobs, missing history,
  incomplete trees, invalid events, source limits, timeouts, redirects
  and rate limits. Tests appended to temporary `GITHUB_STEP_SUMMARY`
  files, checked failure exits and rejected a symlink destination.
* The three `--preview` outputs matched the [recorded examples](examples/pr-summary/)
  byte for byte in a fresh macOS environment using just the 12 runtime
  dependencies and the template's copied package layout. In that environment
  `python -I -B -m scripts.pr_summary --github` returned 2 and wrote an
  unavailable summary for an empty event object.
* Ruby `YAML.safe_load` parsed the template and `bash -n` accepted both
  steps. The first cross-platform pip dry run required a target directory.
  With `--target`, `pip install --dry-run --require-hashes --only-binary=:all:`
  resolved all 12 downloaded CPython 3.12 Linux x86-64 wheels offline
  against the [runtime lock](examples/pr-summary/linux.lock).

No live GitHub call, fork workflow, trusted tool fetch or hosted runner
was tested. The workflow needs an owner-verified tool commit containing
these files. It remains outside `.github/workflows`.

## Product milestone 8

### Public demo verification

January 1, 2027. [GitHub Pages](https://danielpan01.github.io/CodeImpact/)
serves the [reviewed static build](https://github.com/danielpan01/CodeImpact/tree/8e103d8791e991e8a63c2fa07c7335d09e792e56).
The [deployment](https://github.com/danielpan01/CodeImpact/actions/runs/53233780963)
used the dedicated `gh-pages` branch. The site contains three saved
examples, the entry page, three assets and the RSS notice. The analysis
service and developer study run separately.

* On `a10c0a2` the reports replayed, 197 focused tests passed and all
  18 desktop and mobile walkthrough checks passed locally. All eight
  files matched the public HTTPS responses byte for byte.
* Chromium, Firefox and WebKit opened all three public examples directly
  and exported the same [flagged review plan](media/codeimpact/review-plan.md).
  No page errors, failed requests or external requests occurred in
  those sessions. A separate attempt to run the local browser suite
  against the public URL encountered connection errors and timeouts.
  Keep local fixture checks separate from end-to-end hosting checks.
* Publication supplies no human results, time savings or new evidence
  for changing test selection.

### Recording and portfolio checks

January 1, 2027. The [one-minute demo](SHOWCASE.md), [project brief](media/codeimpact/CodeImpact.pdf)
and [review plan](media/codeimpact/review-plan.md) use the existing recorded
walkthrough. This presentation update changes documentation and media only.
It makes no deployment, activation, adoption or time-saving claim.

* `make verify-demo-static` replayed the recorded reports on the primary
  checkout at `4cb6425`. All 18 desktop and phone browser checks passed.
  The automated accessibility output still lists manual contrast checks
  for checkout and RSS. No accessibility certification is implied.
* Chromium captured the local checkout, map, source comparison, RSS, empty
  queue and review plan with requests limited to the loopback demo. The
  exported Markdown identified one follow-up, two pending tests and the
  full-suite gate. The [RSS notice](media/codeimpact/NOTICE.txt) matches
  the build. A separate temporary build used release sources at `09fc8e0`
  from [PR 190](https://github.com/danielpan01/CodeImpact/pull/190),
  merged as `8ee7355`. All three reports replayed on the release analyzer.
  Repeating the same actions produced byte-identical images at both
  resolutions for ten states and the same Markdown export.
* The [MP4](media/codeimpact/demo.mp4) is a silent, edited screen walkthrough
  with on-screen captions, pointer cues and close-ups. Its SHA-256 is
  `76ce16f4c14e993f63505fa45d8c4049ce415e82a7f34559ff8f474272f9c405`.
  Decoding verified a single 1920 by 1080 H.264 video track, 1,440 frames
  in timestamp order at 24 fps and exactly 60 seconds. Review included
  rendered frames, the 13 [caption intervals](media/codeimpact/demo.vtt),
  and the single PDF page with four links. The optional local portfolio
  viewer started playback in Chromium and WebKit. Its map expanded by
  keyboard and the layout fit a 360-pixel viewport in both browsers.
* The [24-project panel](PRODUCT_TRANSFER.md#what-transferred) includes
  144 unchanged definitions. With up to three recommendations per project,
  the shipped queue reached 29 of 54 draft affected tests in 45 picks.
  Uncapped it reached 37 in 72 picks, with 33 labeled unaffected, two
  uncertain and 17 affected tests missed. Recounting the sealed orders
  reproduced these numbers. The labels concern source reach. No analyzed
  project ran. Experimental removals are separate from shipped behavior.
* 111 focused tests passed with one existing Starlette deprecation warning.
  The checked paths cover the static demo, advisory PR summary, developer
  study, product transfer and repository family checks. The app, workflows
  and study materials did not change. To recheck the shipped examples and
  source judgments with the existing development environment, run

```sh
make demo-static
make verify-demo-static
.venv/bin/python -m scripts.evaluate_product_transfer
```

## Product milestone 7

December 31, 2026 to January 1, 2027 at `4cb6425`. The owner requested
[local study preparation](DEVELOPER_BENEFIT.md) with no participant data.
The scorer reported zero observations, eight missing assignments and no
decision or estimates. No outreach or collection took place. This pilot
has no effect on analyzer selection, report schemas, the dashboard, CI
or the full-suite gate.

* [Version 1](../studies/developer-benefit-v1/PROTOCOL.md) balances four
  original changes over eight assignments. The [manifest](../studies/developer-benefit-v1/manifest.json)
  binds the materials to study ID
  `218ff977ef81f12ac67b32258f9a2278d8d45ed216c7122cc249d166b4c8ec56`
  (SHA-256 over compact sorted JSON without the final newline). Each path
  comes from a validated analysis of source strings. No example or
  upstream code ran. The two practice pages export no valid consent or
  participant slot. The local facilitator ZIP was checked byte for byte
  against its 13 intended files.
* [Review budgets](../studies/developer-benefit-v1/budget.json) reuse
  Milestone 6 and its draft labels. With up to three unchanged tests per
  change and backfill, suggestion-first and file order used 69 places
  each and reached 36 and 22 affected tests respectively. Without backfill
  the queue used 45 places and reached 29, with 17.4117 expected for
  uniform selection across those same project budgets. A separate count
  from the sealed observations enumerated every possible subset per
  project at each observed size. It matched all six summaries, including
  the 22-project sensitivity check. These counts measure ranking only.
* `TEST_WORKERS=6 make check` passed with 10,535 tests, one skip, 92%
  coverage and a production web build with a bundle size warning. After
  adding the frozen scoring check and file-order comparison, all 34
  focused tests passed separately, as did `make check-static` and
  Prettier on the HTML and browser check. Cases cover version drift,
  balanced order, duplicate and incomplete records, consent, timeouts,
  interruptions, unsafe skips and quicker but worse answers.
* A temporary combined copy at `dc1523b` initially lacked the older
  generated fixture-runner report needed by a Relay rotation test. With
  its pinned file present, 321 tests passed. After the parallel fix at
  `09fc8e0`, a fresh copy **without generated reports** passed 322 tests
  across Relay and product milestones 4–7. All 678 Relay file hashes and
  106 product method hashes matched. Both copies generated identical
  session files, manifest, empty result and budget report. No changes
  were applied to the release checkout.
* [Browser rehearsal](../studies/developer-benefit-v1/browser-check.mjs)
  used only previews. The initial third-task assertion expected an empty
  queue in the wrong assignment. Both complementary orders now exercise
  the broad and empty queues. Chromium and Firefox passed with pointer
  input and WebKit passed with keyboard input. Checks include consent,
  required fields, a 360-pixel viewport, no external requests, voluntary
  pass, expiry, practice download and withdrawal. Chromium axe checks
  reported no violations in the sampled views under the selected WCAG
  2.0 and 2.1 A/AA tags. This is partial automated coverage. Headless
  WebKit reported the HTML root intercepting pointer input at the consent
  control, including in isolation. Pointer use there remains unverified.
  Use the following command with the installed project browsers after
  preparing the local study. Set `WEBKIT_POINTER=1` to repeat that check.

```sh
PLAYWRIGHT_BROWSERS_PATH=0 node studies/developer-benefit-v1/browser-check.mjs
```

## Release checks for product milestones 7 and 8

January 1, 2027. Integrated the [developer study](DEVELOPER_BENEFIT.md)
and [walkthrough](SHOWCASE.md) in a separate checkout of `8ee7355`.
Updating to `27edc5a` changed only the daily health report. All 22 product
files retained their contents across the update. The product changes
leave the analyzer, report schema, dashboard and CI workflows unchanged.

* **Testing.** `TEST_WORKERS=6 make check` passed on Python 3.12 with
  25,759 passes, 31 skips, 30 expected failures, 128 warnings and 92% coverage.
  Ruff checked formatting on 1,274 files and mypy checked 144. The web build
  passed with the existing chunk-size warning. Web formatting, the
  [local pilot check](../scripts/verify_pilot.py) and all 18 static demo
  browser tests passed.
* **Dashboard.** All 586 cases passed together on a fresh run of
  `cd web && npm run test:e2e -- --workers=2` after the Python run
  finished. The first pass during concurrent tests had two desktop
  timeouts (preview limits and Meridian review). Five of six immediate
  retries passed. With the Python run finished, each case passed three
  successive runs before the full rerun. No dashboard code, test
  assertions or timeouts were changed.
* **Parallel work.** Applied the product changes alongside the 21 offline
  WSGI changes from [PR #191](https://github.com/danielpan01/CodeImpact/pull/191)
  in a temporary copy. Both application orders produced identical shared
  documentation. With the historical reports present, 652 focused tests
  and nine scenario receipt tests passed, covering the 30 report-dependent
  skips. The address-space limit test requires Linux. The WSGI comparison
  reproduced all 616 cases and both sets of 544 generated controls matched.
  These checks preserve the other study's evidence. They add no observations
  to the [24-project sample](PRODUCT_TRANSFER.md).
* **Study rehearsal.** The 11 generated files, equal-budget comparison
  and sealed project recount matched their original bytes. The scorer
  returned zero participants and no estimates. Chromium's headless shell
  stalled during the first accessibility scan. The [rehearsal script](../studies/developer-benefit-v1/browser-check.mjs)
  now uses the same full Chromium build as the demo and bounds each scan
  at 30 seconds on the host clock. Both rehearsals passed, including the
  original accessibility assertions and WebKit keyboard and pointer
  interaction. This resolves the earlier unverified pointer check on this
  machine. The study manifest, assignments and scoring are unchanged.
* **Public materials.** Chromium and WebKit both played the 60-second
  recording, expanded the map by keyboard at 360 pixels and produced the
  exact [review plan](media/codeimpact/review-plan.md) from the static
  build. The 13 caption intervals covered the full video. The static
  bundle contained only the entry page, three assets, three reports and
  the [RSS notice](media/codeimpact/NOTICE.txt).

## Product milestone 6

December 31, 2026 at `4cb6425`. [Transfer decision](PRODUCT_TRANSFER.md)
and [source inventory](../datasets/product-transfer-v1/README.md). This
offline comparison leaves shipped analysis, the API, GitHub advice, the
dashboard and required tests unchanged.

* The [plan](../datasets/product-transfer-v1/PROTOCOL.md) preceded search.
  The ordered frame preceded source capture. Local bare Git stores supplied
  the objects. No analyzed repository was checked out, executed, imported
  or installed. Capture and a second source check used the parallel
  CodeImpact checkout at `12f436e` with its local Relay files. The
  independent inventory calculation reproduced the digest for 203,234
  prior keys and the stored intersection after format filtering. The
  earlier 187,469 commit IDs and 230 operation pairs had no matches.
  The Relay source verifier rechecked all 24 pairs, including the owners,
  coordinates, runner texts, labels, receipts and discovery inventories.
  These mechanical checks do not constitute a second labeling review.
* The [freeze](../datasets/product-transfer-v1/freeze.json) covers 29
  study inputs, 106 local method and lock files, Python 3.12.0, package
  versions, arm order and cutoffs. Its SHA-256 is
  `020174aede4b7521ee70a9a12e1f94c22e432e98a68d5bf9d47c4e4f8ca444eb`.
  The [adapter](../scripts/transfer_worker.py) requires the separate
  678-file Relay manifest with SHA-256
  `f15e7e65d940b67293687f7eadc0d1dc4e9bf339261279be03635c24d1470376`.
  It passes file maps and capture evidence without review labels to
  Relay, which compares both operation implementations. It checks
  returned evidence before recording decisions.
* [All 24 first observations](../datasets/product-transfer-v1/first/)
  completed, with a separate exclusive reservation for each. The
  [receipt](../datasets/product-transfer-v1/receipt.json) seals all
  48 files and the canonical score digest
  `80e6c134ef6daba0724099c1b24dc148d7ba6a50bcf74e45769ffb7788ae1737`.
  [Recount](../scripts/evaluate_product_transfer.py) rebuilds discovery,
  validates every shipped report and verifies the shipped order before
  comparing the research orders. The separate Compass counter matched
  all 270 combinations of three groups, three pools, five budgets and
  six orders, including selected and unselected uncertainty.
* The seed 73 cold replay reversed both project and input order. All 24
  observations matched the seed 11 originals after excluding only volatile
  timing and peak counters. The formatted JSON was identical across the
  local recount, cold verification and temporary combined checkout.
  Its SHA-256 is
  `873f5d9c92e772a7b4b5a144ca64ce1c705477fe649bf4d30c9c18580d6b6172`.
* The 144 unchanged tests include 54 affected, 85 unaffected and five
  uncertain. Shipped selects 37 affected, 33 unaffected and two uncertain.
  Every experimental order selects the same 37 affected and two uncertain
  with 24 unaffected. The seven direct edits remain selected throughout
  the full orders. All differences from shipped occur on
  [transfer_125](../datasets/product-transfer-v1/first/transfer_125.json).
  Its two affected tests already lead the earlier combined operation
  order. Omitting that project gives identical 35 TP, 24 FP, 17 FN,
  52 TN and two uncertain selections for every complete unchanged order.
  Across single-project omissions experimental precision ranges from
  58.18% to 65.45% and recall from 65.31% to 84.09%.
* No case matches the Milestone 4 package, supplies an eligible Milestone
  5 depth stop or matches an audited pair. Neither extension changes an
  order. No protected pick is lost relative to Relay at any budget.
  Two projects with different histories share an owner and an unchanged
  helper. The related-project filter missed this. The separate
  [post-freeze check](../scripts/transfer_families.py) flags both, with no
  replacements or revisions to the primary results. The 22 remaining
  projects have 33 TP, 18 FP, 17 FN, 54 TN and two uncertain picks for
  Relay and the product orders. This sensitivity result does not meet a
  24-independent-project requirement.
* All 18 focused tests passed. They exercise the [historical positives,
  order protection and failure handling](../tests/test_product_transfer.py)
  and [related source checks](../tests/test_transfer_families.py).
  Two temporary integration runs omitted earlier receipts or test source
  required by Relay. Both stopped at the historical source check. With the
  complete inputs and no change to verification, all 284 tests across the
  four product suites and seven Relay suites passed in an isolated copy.
  Static checks passed on the final 1,018 files and mypy checked 144
  source files. The ordinary demo emits Python syntax warnings for old
  regular expression escapes in the archived RDF source.
* `TEST_WORKERS=6 make check` passed with 10,501 tests, one Linux-only
  address-space skip, 100 warnings and 92% reported coverage. The web
  build passed with the existing chunk-size advisory. The two family
  tests were added after collection and passed in the focused and
  combined runs above. No dashboard behavior changed.
* A local review patch preserves the parallel checkout’s Vantage and
  human-review notes. It passed `git apply --check --whitespace=error`
  with the Milestone 3–5 prerequisites in one stream against the
  concurrent Relay checkout. No files were applied there.

The panel remains a single admitting draft. The product comparison cannot
support deployment, a claim of replicated benefit or a claim about time
saved. The [release requirements](../datasets/meridian-v1/RELEASE.md)
including independent evidence, stability and workload timing still apply.

## Product milestone 5

December 31, 2026 at `4cb6425`. The [false-positive review](FALSE_POSITIVES.md)
is a retrospective source comparison. The analyzer, report schema, GitHub
integration, dashboard and CI jobs are unchanged.

* [Saved inputs](../datasets/depth-review-v1/orders.json) cover all ten
  conservative top-level test functions stopped at the call depth limit
  in the 584-case Compass order at `12f436e`. Four cases qualify. The
  replay rebuilds their shipped orders from the archived file maps.
  They match the corresponding Operation reach and Compass orders.
  No analyzed project was executed or installed.
* The [review](../scripts/depth_review.py) and [checker](../scripts/depth_review_check.py)
  agree on five conditional withdrawals. Of the ten candidates, the
  original drafts mark six unaffected, three affected and one uncertain.
  Five stay selected, including every affected or uncertain candidate.
  The second Memori draft also marks all four path withdrawals unaffected.
  There is no independent human adjudication here.
* The [replay](../scripts/evaluate_false_positives.py) with
  `--parents ../CodeImpact-accuracy-105/reports --json` and the same
  command with `--reverse` produced identical bytes with SHA-256
  `4581bf3a9a31c66ba5273c71fa79b5a1257b3636c2664d8ab5f89b0559f9c90f`.
  This full check requires the three original ignored reports pinned
  by the script. The ordinary demo needs only the local dataset files.
* On the 560 historical cases, classified unchanged picks move from
  1,475 TP and 743 FP to 1,475 TP and 738 FP. Both have 53 FN and 417
  uncertain selections. TN goes from 1,378 to 1,383. No protected pick
  was lost at 1, 3, 5, 10 or all in whole, unchanged or edited pools.
  Three earlier direct omissions in `atlas_learn`, `life_tokens` and
  `prism_257` remain absent in both orders. The JSON lists their IDs.
* The parallel Compass counter matched all 30 before and after totals.
  A separate local check compared the same cases, pools and budgets
  with both [Milestone 4](MISSED_TESTS.md) extensions, for 33,600
  case, pool, budget and order combinations in total. The studies
  touch disjoint cases. With the two literal additions the primary
  draft counts 1,477 TP, 738 FP and 51 FN. Including two generated
  examples gives 1,479 TP, 738 FP and 49 FN. These combined figures
  retain the earlier library assumptions and draft disagreement.
* During development, the first pass rejected an unrelated getter and
  setter with a shared name. The review now stops on a reachable
  ambiguity. The initial scope query assumed every prior addition
  had a shipped evidence kind. It now admits only explicit conservative
  picks. The first historical comparison assumed all direct edits were
  selected. The corrected check reports the three existing omissions
  separately and forbids losing any selected direct test.
* All 34 [focused tests](../tests/test_false_positives.py) passed.
  They include alternative routes through a module, property or test
  on either revision, rebinding, setup changes, deleted symbols and
  missing proof fields. Separately, changing every scalar in each
  withdrawal record one at a time caused **518 of 518** rejections
  (444 Memori and 74 olutils).
* A joint run of the Milestone 4 and 5 tests, Compass decisions, flow
  and freeze, and Relay study and identity tests passed all 136 checks.
  Expanding the run to delivery and receiver tests initially produced
  78 missing-file errors in the primary working directory. From the
  parallel checkout, which has both required Compass fixtures, the
  expanded run passed **288 tests**.
* We rechecked the 596-case Relay development report after it changed.
  The final receipt has SHA-256
  `3e01aa311206f1e8a7ce46b13de0f0b3f2fc9d2e2b942720326a54d35f5c7712`
  in the parallel checkout. None of the five withdrawals intersected
  its delivery, identity, avoidance or receiver evidence. All ten
  Pyramid and three Django additions remained in their original orders.
  Across 8,400 historical case, pool and budget combinations, no
  affected, uncertain, verified or conditional pick was lost. Uncapped
  unchanged counts retained 682 indexed operations and 997 supported
  picks, including 64 conditional picks. The initial comparison used an
  unrecognized order name that disabled Relay indexing. Both runs now
  use its combined scoring rules, varying only the list of tests.
* `TEST_WORKERS=6 make check` passed Ruff, formatting (1,011 files)
  and mypy (144 source files). With concurrent suites on the machine,
  pytest reported 10,483 passed, one Linux-only skip and two worker
  timeouts in 5,001.59 s. Statement coverage was 92%. The cachetools
  worker exceeded its wall budget. The CPU fixture reached the wall
  limit before reporting its CPU limit. The command exited before
  the web build.
* `COVERAGE_CORE=sysmon .venv/bin/pytest -n 0 --cov-append --durations=6 -rs tests/test_execution.py`
  passed all 25 applicable tests in 37.30 s, with the Linux-only skip.
  The two tests above took 14.86 s and 2.73 s with unchanged limits.
  All 10,485 applicable tests passed across the runs. There was no
  second full parallel run. The separate `cd web && npm run build`
  passed with the existing 565.84 kB comparison chunk advisory.
  Dashboard behavior did not change, so browser tests were not repeated.
* A local dry run against the concurrent edits at `12f436e` passed
  using the Milestone 3–4 patch followed by the eight-file Milestone 5
  patch in one input stream. Checking them as separate files had tried
  the documentation hunks against the original roadmap. No patch was
  applied to the parallel checkout.

## Product milestones 3 and 4

December 31, 2026. Local work at `4cb6425` with the preceding safety
studies present. [Roadmap](USAGE.md#product-roadmap-alongside-analyzer-development)
· [Safety decision](MILESTONE_3_REVIEW.md) · [Four-project demo](MISSED_TESTS.md)

### Safety closeout

* `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  passed. The [package example](PACKAGE_SAFETY.md#try-the-pair)
  retained the deferred import and withheld the eager one. The four
  strict commands below each returned 1 with the expected vetoes.
  They reproduced the Atlas collision, six Horizon problems, five Prism
  counterexamples and two Meridian launcher collisions. None was waived.
* The reversed TestCase replay reproduced
  `6ae14877c3663700ae4344f9179873d93b33f2b0c44e8dca5d8da8e2471956be`.
  The [container replay](#container-held-aliases-mutation-visibility-and-state-restoration-verification)
  reproduced `c3130604a28f8bc3144435911133ae80744bc9b34a0b02b6d377126c3737a286`.
  It retained 2,849 historical entries, 559 ordinary pairs and one
  path-loaded pair with seven withheld requests. Horizon 082 remains
  unavailable. A recount from the [membership boundary](../scripts/evaluate_runner_evidence.py)
  found 98 additions, 25 removals and nine isolation exclusions, matching
  the [132 recorded changes](#runner-evidence-and-revision-verification).
* All four release audits reproduced the recorded decisions. Atlas
  checked 483 cases and Horizon 508. Prism matched 1,777 historical
  files, 508 development and 28 later cases, and 69 obligations.
  Meridian checked 536 development and 24 later pairs and 92 claims.
  Its original performance failure remains active. No new resource
  trial was conducted.

With the earlier local reports materialized, run the checks separately.
Each `--require-safe` invocation must reject the corresponding frozen
candidate. An unexpected exception also needs investigation.

```sh
make verify-horizon-binding verify-prism-safety verify-meridian-safety
.venv/bin/python -m scripts.review_atlas --require-safe
.venv/bin/python -m scripts.review_horizon --require-safe
.venv/bin/python -m scripts.review_prism --require-safe
.venv/bin/python -m scripts.review_meridian --require-safe
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_case_owner --verify --reverse
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_container_alias --reverse
PYTHONHASHSEED=73 .venv/bin/python -m scripts.verify_atlas
PYTHONHASHSEED=73 .venv/bin/python -m scripts.verify_horizon
PYTHONHASHSEED=73 .venv/bin/python -m scripts.verify_prism
.venv/bin/python -m scripts.verify_meridian
```

### Missed-test comparison

* The unchanged production analyzer reproduced the archived shipped
  order on all four pairs, including the one direct test edit. The
  [compact reference](../datasets/missed-tests-v1/orders.json) matched
  the full Prism report here and the Compass report in the parallel
  clone at `ae6751d`. The latter includes the two earlier Operation
  reach additions. Its recorded SHA-256 is
  `287c5427210299489b5428d02e8d240590545621b67834b6ffd925940fef0d42`.
  All 144 Python source files and 36 Horizon screen JSON files agreed
  between checkouts at comparison time.
* The [evaluator](../scripts/evaluate_missed_tests.py) excludes direct
  edits before each cutoff. Of 51 unchanged definitions, the primary
  draft places 25 in the affected group. Compass already selected 21.
  Two literal paths raise that to 23 and two possible generated inputs
  to 25. The other draft counts 24 affected picks, one extra and one
  miss with all assumptions. All four additional paths are in Pandance.
  These are historical source judgments, with no independent human
  review, observed executions or evidence of generalization.
* All 29 [focused tests](../tests/test_missed_tests.py) passed. The
  Cartesian branch agreed with pairwise comparison for 6,400 combinations
  of relation and column contents. A forward run checking both full
  parents and a reversed run with the compact reference produced identical
  JSON, SHA-256 `73539d4f582bded9eeaf9719d1fea31f45e0a3ee41a314bf6c424c5defc055c4`.
* The parallel clone's Compass metric implementation reproduced all
  50 combinations of draft, order and cutoff. The Operation reach
  report matched the digest in the Compass receipt. None of the four
  additions intersected its ineligible tests or prior withdrawals.
  The independent [archive checker](../scripts/join_reach_check.py)
  rejected each of 210 one-at-a-time changes to scalar values in the
  four claims. This checks the recorded fields on one pair.
* A combined invocation passed 166 tests across the new file,
  `test_container_alias.py` and the other clone's
  `test_compass_decisions.py`, `test_compass_flow.py` and
  `test_compass_freeze.py`. Only the primary checkout ran the full
  suite. The nine-file incremental patch and the earlier seven-file
  container patch passed a joint `git apply --check` against the
  working copy at `ae6751d`. No files were applied there.
* The parallel development checkout advanced to `12f436e` during
  verification. That checkout already contains the container work.
  Its full Prism and Compass reports reproduced the identical comparison
  in reverse order. The 29 new tests here and three Compass test files
  from that checkout passed together in a 70-test run from the primary root.
  The nine-file patch alone passed a dry run against that checkout.
* `TEST_WORKERS=6 make check` passed at `4cb6425` on macOS with
  Python 3.12.0 and Node 24.2.0. Ruff checked 1,007 files and mypy
  checked 144. Pytest passed 10,451 tests with one skip, 100 warnings
  and 92% production statement coverage. A targeted rerun confirmed
  the Linux-only address-space check skips on macOS. The web build
  passed with the existing 565.84 kB comparison chunk warning.
  Dashboard behavior did not change, so browser tests were not rerun.

```sh
.venv/bin/pytest --no-cov tests/test_missed_tests.py
.venv/bin/python -m scripts.evaluate_missed_tests
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_missed_tests --json
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_missed_tests --json --reverse
```

The default comparison uses checked-in data only. Optional
`--prism PATH` and `--compass PATH` verify complete local parent
reports by digest and compare their recorded orders. A different
parent aborts the comparison. Production selection, schema, dashboard
and CI behavior are unchanged.

## Recorded walkthrough

Local checks on December 28, 2026 used Python 3.12.0 and Node 24.2.0
on the Meridian baseline (`180091f` and `7b9c192` share the same tree).
The [walkthrough](USAGE.md#preview-the-recorded-walkthrough) uses the
shipped analyzer. No research predictions or labels enter the site.

| Recording | Observed production result |
| --- | --- |
| Authored checkout | Three recommendations from four discovered tests. The unchanged `test_create_order` kept rank 3 and three directed calls to `discount` in both revisions. No path was detected for `test_health`. |
| [Loopwerk RSS change](../datasets/horizon-v1/screen/horizon_133.json) | The added `test_entry_without_link` ranked first. Nine unchanged tests had resolved calls to `filter_feed`, starting with `test_filter_categories` at rank 2. The before and after sources include only the two changed files. |
| Illustrative dynamic lookup | One unchanged test discovered, no recommendations. The analyzer recorded unresolved calls for `getattr`, `import_module` and `rate`. |

The initial `make demo-static` had no target. The first direct pytest
invocation could not locate `scripts`. Running with `python -m pytest`
confirmed the missing generator. The tests now use the project's scoped
import fixture pattern. An early assertion incorrectly expected no
diagnostics for the dynamic call. The test now verifies the exact warning.

* `.venv/bin/pytest --no-cov tests/test_static_demo.py` passed six tests
  in 1.13 s. They cover the source pin, reports, altered paths, the notice,
  unexpected files and invalid timing values.
* `make check` passed in 38 min 47 s. Ruff checked formatting for 908
  files and mypy checked 144 source files. Pytest recorded **8,666 passed**,
  one macOS skip (Linux address-space limit), 142 warnings and **92%**
  production statement coverage in 2,316.37 s. The web build passed.
  This run began before the separate Case owner tests were added.
* `make demo-static` and `make preview-demo` built a relative-path site.
  All eight files served on loopback under `/CodeImpact/` matched the
  built bytes. The inventory was one HTML page, JavaScript, CSS, favicon,
  three schema 2.0 reports and the original MIT notice with revision IDs.
* `make verify-demo-static` reanalyzed the inputs and checked the existing
  reports, allowing only elapsed time to vary. The first browser run passed
  8 of 16. Axe found that the excerpt button's accessible name omitted
  visible code. The button now exposes that text. Two assertions needed
  WebKit's Option-Tab and a distinction between the disabled map prompt
  and actual path options. All 16 then passed. With extra clean-link and
  JSON export coverage, **18 of 18** passed in 41.4 s on desktop Chromium
  and 320 px WebKit. No unexpected requests or page errors were recorded.
  The static server logged a peer reset while waiting for a request.
  Both downloaded reports matched the originals byte for byte.
* The 12 walkthrough axe scans covered both themes and all three cases
  on both profiles. There were zero violations. Eight scans left 38 contrast
  checks incomplete, including 34 decorative arrows and four partially
  obscured inspector labels. The corresponding foreground and background
  CSS token pairs had calculated contrast ratios from 4.95 to 12.90.
  These calculations do not resolve the rendered checks. Screenshots and
  incomplete nodes are under `web/test-results/walkthrough/` after the run.
* In `web`, `npm run format:check` passed in 19.6 s and `npm run build`
  passed in 18.7 s. Vite warned about the ordinary lazy comparison chunk
  over 500 kB. The static entry excludes that chunk.
* The first `cd web && npm run test:e2e` was interrupted after sandboxed
  Chromium aborted on launch. It recorded 40 failures, 26 passes, two
  interruptions and 513 unrun tests. The same command with browser access
  passed **581 of 581** in 9.1 minutes, including normal analysis,
  saved-report import, pilot and comparison coverage.
* From `web`, `CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- visual`
  passed **32 of 32** in 45.9 s. The same command with `-- a11y` passed
  **152 of 152** in 12.8 minutes. Axe reported zero violations and left
  50 incomplete contrast checks covering 400 nodes on the regular app.
  The container build's `npm ci` reported one critical severity advisory
  in the locked dependencies. This run did not assess applicability or
  change any dependencies.

During release review, `npm audit` traced the advisory to the Vite 8.3.6
development server and also flagged its React plugin through Vite.
The [security advisory](https://github.com/advisories/GHSA-p4f5-76q4-ffq7)
lists 8.3.7 as the first patched 8.3 release. The updated lock pins Vite
8.3.8 and Rolldown 1.2.19. A fresh `npm ci --ignore-scripts` in an empty
directory and a separate `npm audit` reported zero known vulnerabilities.
Formatting, the production build, the pilot smoke test and all 18
walkthrough browser checks passed again with that lock.

There is no public deployment, participant measurement or demonstrated
time saving from this work. Static examples illustrate a review decision.
They cannot establish runtime outcomes or whether an omitted test is safe.

## Meridian v1 · milestones 88–90

**Selection stays offline.** The [case study](MERIDIAN_CASE_STUDY.md)
and [study ledger](../datasets/meridian-v1/README.md) distinguish draft
source judgments from runtime outcomes. The Prism branch at `9f28e35`
and the subsequent [merge](https://github.com/danielpan01/CodeImpact/pull/181)
at `5403634` have identical trees. All successor results are local.

* [Development](../datasets/meridian-v1/RESULTS.md) has 536 supported
  pairs. The duplicate package owners in `horizon_082` and 12 labels
  remain recorded separately. On unchanged tests, shipped, Horizon,
  Prism and Meridian combined respectively selected 1,179, 1,363, 1,382
  and 1,393 affected definitions. Draft extras were 949, 732, 726 and
  723. All four kept 411 uncertain selections. Combined had no protected
  loss, weaker path, reinstated veto or affected-count drop at any budget.
* The [earlier 28 projects](../datasets/meridian-v1/MISSES.md) are
  development data. Two empty queues gained 11 affected picks, all
  conditional. Three [guarded exclusions](../datasets/meridian-v1/EXTRAS.md)
  in two other projects also qualified without those assumptions.
  Precision rose from 63.81% to 69.03% and recall from 57.76% to 67.24%.
* The [first prospective observation](../datasets/meridian-v1/fresh-first.json)
  has SHA-256 `521d4c65bba0693006567ec0e62fa71ba3c687540e90bb957270cc2fe421013d`.
  Two agent drafts were sealed before measurement. Human review remains
  pending. All 36 orders tied across 12 general and 12 enriched projects.
  Of 241 unchanged definitions, the engines selected 28 affected, 47
  unaffected and two uncertain ones. Precision was 37.33%, recall 41.79%,
  F1 39.44%, classified accuracy 61.95% and selection reduction 68.05%.
  The [39 misses](../datasets/meridian-v1/FRESH_MISSES.md) all preceded
  caller tracing. [Forty extras](../datasets/meridian-v1/FRESH_EXTRAS.md)
  had conservative evidence and seven had resolved calls. No strict gain
  or replication occurred.
* The inherited safety controls passed. A [post-freeze review](../datasets/meridian-v1/REVIEW.md)
  reproduced two unsupported inherited script paths when TestCase
  overwrote the named methods during class creation. Both proof passes
  missed these writes. This is an additional veto. No case was relabeled.
* The [local checks](../datasets/meridian-v1/CHECKS.md) include all eight
  seeds/order/preparation combinations and both readers' comparison sets
  (2,240 Meridian and 2,144 Prism files). The full suite passed 8,660
  tests with 120 warnings, 92% production statement coverage and one
  macOS skip verified on Linux ARM64. The final serial browser run passed
  581 tests. The visual and accessibility gates passed 32 and 152 checks.
  Axe left 50 incomplete contrast checks, none on the new views.
* The [first resource trial](../datasets/meridian-v1/PERFORMANCE.md)
  used 1,998 independent processes. Python-aioretry failed its median
  gate at +26.232% against shipped, 0.792 ms above the +25% allowance.
  Riprova passed at +18.243% and Traitlets at +3.400%. All 51 memory
  comparisons passed with a maximum additional peak of 10.953 MiB.
  The timing result is an independent release veto.

## Fixture runner v1 · milestone 94

Local CPython 3.12.0 on macOS, in a detached worktree at the reviewed
`2ad236dd56d59c4b98e4e0d39fcb960cc4630bdf`. The scheduled logging
branch still pointed there at kickoff. The [offline study](../datasets/fixture-runner-v1/README.md)
reuses draft judgments. It supplies one development-project gain under
explicit environment assumptions. No human adjudication or fresh study
occurred.

* The [investigation](../datasets/fixture-runner-v1/TRACE.md) located
  the common call and the help exit in both revisions. The first 88
  tests failed on absent runner modules. The first implementation run
  had 87 passes and one test harness failure. The independence test
  now preserves a reference to the original producer while disabling
  the module entry point. Further failing probes led to guards for
  collection hook aliases, empty patched program names, marker path
  normalization and malformed location types.
* `make test-fixture-runner` passed 98 tests. A joint run of
  `.venv/bin/pytest --no-cov tests/test_{package_safety,private_names,field_ownership,case_owner,constructor_flow,logging_delivery,fixture_runner}.py`
  passed 454. The three package, private-name and field example
  commands completed. `PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_field_ownership`
  preserved the four registration additions and 13 exclusions.
* `make verify-logging-delivery` passed 126 tests and four replays,
  matching `eeba589821b524f651f4c0677d2185c748d8cf5b8067e0bca3bca4330deea75b`.
  `make verify-constructor-flow` and `make verify-case-owner` passed
  93 and 74 tests respectively, each with four matching replays.
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  passed. `make audit-meridian` verified 536 earlier changes, 24 pairs
  and 92 claims with the existing decision intact.
* `make evaluate-fixture-runner` kept all 2,868 whole-head selections
  and added seven affected definitions. The unchanged Meridian panel
  reached 54 TP, 47 FP, 13 FN, 112 TN, 53.47% precision, 80.60% recall
  and 64.29% F1. Two uncertain picks remain. The independent recount
  checked 3,980 rows across 197 repository groups and two aggregates,
  both engines, both pools and five cutoffs. A separate AST check
  located all 644 recorded sites in the 14 revision witnesses. See
  [budgets](../datasets/fixture-runner-v1/BUDGETS.md) and
  [exact misses](../datasets/fixture-runner-v1/MISSES.md).
* `/usr/bin/time -l make evaluate-fixture-runner` with the authenticated
  parent reports present took 179.95 s wall time, 64.24 s user and 9.49 s
  system, with 377,520,128 bytes maximum RSS reported. An isolated
  invocation on the already loaded eight callers took 45.406 ms
  producer CPU and 45.985 ms checker CPU, including their separate
  source authentication. These single observations ran alongside
  other checks and do not measure production overhead or establish a
  resource pass. Historical AST parsing emitted escape-sequence warnings.
* `make verify-fixture-runner` reproduced
  `910188cfda7c1c1c67e373d39a24671f28519377b5aea832eff9555161ec5806`
  in four fresh processes with seeds 11 and 73, each in forward
  and reverse snapshot insertion order. A further ten manual source
  variations preserved all seven additions under renaming and the
  two long option forms. A mismatched marker removed just its caller.
  Replacing setup, the callback patch, forwarding, argv slicing,
  lookup polarity or parent indexing blocked the corresponding proofs.
* `make evaluate` matched all 25 authored cases, with 25 TP, 32 TN,
  zero FP or FN and two unclassified picks. `make check-static`
  passed Ruff on 945 files and mypy on 144 production files.
  `make check` passed with **9,172 tests**, zero failures, one
  Linux-only `RLIMIT_AS` skip and 98 warnings in 2,785.13 seconds
  of pytest. Production statement coverage was 92% (18,534 statements,
  1,460 missed). TypeScript and Vite passed with the existing comparison
  chunk warning. The full suite and determinism run collected the
  initial 97 runner tests. The additional independent recount test
  passed in the final focused and joint runs. No dashboard behavior
  changed and no browser tests were run.

### Integration check with the call binding study

Combining the two studies on the logging delivery branch passed
`make check-static` and 590 focused tests across ten suites. The
authored evaluation matched all 25 cases. Forward replay at seed
11 and reverse replay at seed 73 matched the fixture runner receipt.
The independent recount verified 3,980 rows. All 644 source locations
across the 14 revision witnesses matched nodes in the captured syntax
trees. The call binding examples and historical results matched the
hashes in the [call binding check](#call-binding-and-first-rejection).
The full suite results in each section refer to the individual studies.

## Logging delivery v1 · milestone 93

Local CPython 3.12.0 checks in a detached worktree at
`4cb64258d4dd4a6b6c0484014853207a5230e686`, the reviewed head of
[PR #184](https://github.com/danielpan01/codeimpact/pull/184), which
was open at kickoff. The [conditional model](../datasets/logging-delivery-v1/README.md)
uses the same 560 supported observations. There was no new holdout,
independent human adjudication, resource trial or production change.

* The first 49 regressions failed before the implementation existed.
  Further probes caught unchecked eager effects in setup, mock list
  construction and variadic annotations, competing module ownership
  and reliance on shared event locations. The final
  `make test-logging-delivery` passed 126 tests. The checker rejects
  corrupted levels and registration sites even when injected into
  the shared event decoder.
* `make evaluate-logging-delivery` retained all 2,858 whole-head picks
  in order and added ten draft affected tests. No affected, uncertain
  or unclassified pick was lost. No new draft false positive appeared.
  A separate recount matched all 520 aggregate and per-project metric
  rows for the two engines, including [both pools and all budgets](../datasets/logging-delivery-v1/BUDGETS.md).
  [Remaining misses](../datasets/logging-delivery-v1/MISSES.md) total
  88 unchanged and 91 whole-head. The unscorable layout stays separate.
* `make verify-constructor-flow` passed 93 tests and reproduced its
  pinned parent report in all four runs. The initial `make audit-meridian`
  stopped at a missing local matrix. After checking the matrix, summary,
  sensitivity and inventory against the original hashes and copying them
  into the worktree, the audit verified 536 earlier changes, 24 panel
  pairs and 92 claims. The original release vetoes stand.
  `make verify-case-owner` passed 74 tests and four parent replays.
* `make verify-logging-delivery` reran 126 tests and matched
  `eeba589821b524f651f4c0677d2185c748d8cf5b8067e0bca3bca4330deea75b`
  in four separate runs with seeds 11 and 73 and both file orders.
  An additional source check located all 576 recorded steps across
  the 20 revision witnesses in the pinned ASTs or package mapping.
* `make evaluate` matched 25 authored cases with 25 TP, 32 TN, zero
  FP or FN and two unclassified selections.
* `make check-static` passed Ruff checks and formatting on 934 files
  and mypy on 144 production files. `make check` passed **9,056 tests**
  with zero failures, one Linux-only `RLIMIT_AS` skip and 98 warnings
  in 1,177.22 seconds of pytest. Production statement coverage was
  92% (18,534 statements, 1,460 missed). TypeScript and Vite passed
  with the existing comparison chunk size warning. The dashboard
  was unchanged, so no browser behavior tests were run.
* A separate integration check combined this work with the
  [field ownership study](FIELD_OWNERSHIP.md). Static checks passed
  on 938 files with mypy checking 144 source files. All 443 tests
  across eight focused suites passed together. Both the forward
  (seed 11) and reverse (seed 73) logging replays matched the receipt.
  The field examples and historical comparison also reproduced their
  respective hashes. The full test counts above and in the field
  study refer to the two individual development runs.

## Constructor flow v1 · milestone 92

Local CPython 3.12.0 replay from `8de160f`. The [study](../datasets/constructor-flow-v1/README.md)
lists the nine recovered IDs, four static controls and exact operation
sites. The [miss inventory](../datasets/constructor-flow-v1/MISSES.md)
retains the existing labels. All 560 supported changes are development
data. No prospective evaluation or new release decision was attempted.

* A cold Meridian replay matched the original five orders. Zero of five
  modified methods entered its operation selector. The successor admits
  one constructor. Light Cache moves from 0/9 to 9/9 draft affected
  callers with all four static controls still absent. All gains are
  concentrated in this previously observed project.
* `make evaluate-constructor-flow` retains all 2,849 whole-head selections
  in place and adds nine. The 24-project unchanged result moves from
  28 TP, 47 FP, 39 FN to 37 TP, 47 FP, 30 FN. For unchanged tests across
  560 cases, precision moves from 1,421/2,191 to 1,430/2,200 and
  recall from 1,421/1,528 to 1,430/1,528. No affected or uncertain
  picks drop at 1, 3, 5, 10 or uncapped. An independent recount from
  the saved labels, parent orders and new claims matched both pools,
  all five cutoffs and every remaining missed ID.
* The Light Cache regression first failed with all nine missing.
  Additional adversarial tests exposed ambient name collisions, excessive
  alias depth, invalid asynchronous syntax, ambiguous module ownership,
  an invalid eager union and unsupported sibling registration. The
  tightened checks reproduce the first report byte for byte.
  `make test-constructor-flow` passed 93 tests. `make check-static`
  passed in the shared working tree.
* `make verify-constructor-flow` reran the 93 tests and reproduced
  `761622e512bc129c27d6eaeafdd4da28a838353d9d0c61f5154063f06e8a7d4a`
  in four separate processes with seeds 11 and 73 and both forward
  and reversed snapshot file insertion.
* `make verify-case-owner` passed 74 tests and all four parent replays.
  `make audit-meridian` retained the historical release vetoes. The
  Meridian report still hashes to
  `51b48352877d9e27f31e759970f4d071193ddd782e4e5a03429a65c88f2a5bb0`.
  `make evaluate` matched all 25 authored cases with 25 TP, 32 TN,
  zero FP or FN and two unclassified selections.
* To isolate concurrent work, `make check` used a local copy of CodeImpact
  at `8de160f` plus the milestone 92 code, tests, receipt and Makefile.
  **8,880 passed**, one skipped, 98 warnings in 2,509.51 s of pytest.
  Production coverage was 92% (18,534 statements, 1,461 missed).
  The Linux-only `RLIMIT_AS` test skipped on macOS. TypeScript and Vite
  passed with the existing comparison chunk size warning. This full run
  started with 87 constructor tests. After the final six startup and
  collection regressions and corresponding guards, the isolated copy
  passed `make check-static` and all 167 tests in
  `tests/test_case_owner.py` and `tests/test_constructor_flow.py`
  together under four workers.
* A final shared-tree compatibility run added `tests/test_package_safety.py`
  and `tests/test_private_names.py` to those two suites. All 211 tests
  passed together. Neither concurrent study is a dependency of this replay.

## Case owner v1 · milestone 91

The [offline correction](../datasets/case-owner-v1/README.md) starts
from the Meridian tree merged in PR #182. On CPython 3.12.0, the first
regression run failed for both documented collisions in both file
orders and passed for `light` and its renamed control. The frozen
`make review-meridian` still reports both collisions. Its
`--require-safe` invocation still exits 1 by design.

* `make evaluate-case-owner` retained all 2,849 case and test pairs in
  order across 560 scorable changes, with zero additions or withdrawals.
  All four `horizon_034` script additions kept their original bilateral
  execution evidence under the same assumptions. The two authored
  collisions lost the unsupported path. Neither affects historical
  precision or recall. No new panel or timing trial was run.
* `make verify-case-owner` passed 74 tests and matched the
  [receipt](../datasets/case-owner-v1/receipt.json) in four processes.
  Seeds 11 and 73 with forward and reversed file orders reproduced
  SHA-256 `6ae14877c3663700ae4344f9179873d93b33f2b0c44e8dca5d8da8e2471956be`.
  Each replay emitted 22 syntax warnings from archived source strings.
* `make test-meridian verify-meridian-source verify-meridian-safety`
  passed 295 tests and checked the 1,884 predecessor files, the original
  five contradictions and seven earlier controls. `make audit-meridian`
  checked 536 historical and 24 previously observed pairs and 92 claims.
  `make verify-meridian-resources` validated the original 18-engine,
  three-workload receipt. Its performance veto remains.
* `.venv/bin/pytest --no-cov tests/test_meridian_ownership.py tests/test_case_owner.py`
  passed all 142 tests together. `make review-atlas verify-horizon-binding
  review-horizon verify-prism-safety review-prism` reproduced the earlier
  reviews. `make verify-meridian-first` matched the original observation
  at `521d4c65bba0693006567ec0e62fa71ba3c687540e90bb957270cc2fe421013d`.
* `make evaluate-meridian` and `MERIDIAN_WORKERS=2 make verify-meridian-determinism`
  reproduced the frozen report at
  `51b48352877d9e27f31e759970f4d071193ddd782e4e5a03429a65c88f2a5bb0`.
  All eight combinations of seed, insertion order and cold or prepared
  analysis matched every parent pin.
* `make evaluate` reproduced 25 authored cases with 25 TP, 32 TN,
  zero FP and FN and two unclassified selections. The correction changes
  no production selections or public reports.
* The shared workspace's first `make check` passed 8,731 tests, with one
  skip, 120 warnings and 75% production coverage in 2,507.23 s of pytest.
  That collection included concurrent walkthrough work and preceded nine
  more ownership regressions. The cause of the low coverage is unconfirmed.
* The final `make check` used a separate local copy of the CodeImpact
  tree at `7b9c192` plus milestone 91, with its own coverage output.
  Ruff passed on 911 files and mypy checked 144 production files.
  **8,734 passed**, zero failed, one skipped and 120 warnings in
  2,519.89 s of pytest. The Linux-only `RLIMIT_AS` test skipped on macOS.
  Coverage matched Meridian at 92% (18,534 statements, 1,462 missed).
  Both builds passed with Vite's existing comparison chunk size warning.

## Prism v1 · milestones 85–87

**Offline only.** [PR #180](https://github.com/danielpan01/CodeImpact/pull/180)
merged at `7a331d45cbd0f3fced9fdbf0d5ce9ba94d75d7e0`. The
[hosted baseline](https://github.com/danielpan01/codeimpact/actions/runs/52184709569)
passed. Prism results are local. The [study](../datasets/prism-v1/README.md)
and [case study](PRISM_CASE_STUDY.md) separate the controlled comparison,
independent reconstruction and post-freeze release review.

* The audit rechecked 1,777 prior paths, 508 supported development pairs
  and all 28 prospective pairs. The duplicate layout in
  `horizon_082` remains unavailable with 12 separate labels.
* Horizon combined selected 1,296 affected and 694 unaffected unchanged
  definitions in development. Prism combined selected 1,315 and 688.
  Both kept 404 uncertain picks. All [19 additions](../datasets/prism-v1/QUEUES.md)
  require named assumptions. The [six removals](../datasets/prism-v1/PRECISION.md)
  qualified in the source arm too. No protected loss, affected-count drop
  or weaker retained precise path was recorded for combined.
* The [first prospective observation](../datasets/prism-v1/fresh-first.json)
  has SHA-256 `cc5fd3fb145ca7633aa96f4172c472dd51239782fd382a87f377f4ee68001cad`.
  Among 241 unchanged definitions, shipped, Horizon and Prism each selected
  67 of 116 affected, 38 of 117 unaffected and seven of eight uncertain
  tests. Precision was 63.81%, recall 57.76%, F1 60.63% and classification
  accuracy 62.66%. No common strict gain or project replication occurred.
  [Budget tables](../datasets/prism-v1/METRICS.md) include both populations
  and the three draft disagreements. No independent human review occurred.
* `make verify-prism-safety` exercises the six original problems and
  the earlier Atlas collision. A separate [adversarial review](../datasets/prism-v1/REVIEW.md)
  found two unsafe withdrawals and three unsupported additions on authored
  inputs after freezing. These remain release vetoes even when replay
  and regression tests pass. The instrumented inference and checker
  both accepted those counterexamples.

The final native suite passed 8,365 tests with 142 warnings, 92% production
statement coverage and one macOS skip verified on Linux ARM64. The complete
serial browser run passed 558 tests. The Linux gate passed 32 visual and
144 accessibility checks with 50 incomplete contrast results. All 2,144
Prism comparison files and all eight reconstruction modes matched.

The first [cold trial](../datasets/prism-v1/PERFORMANCE.md) failed the
Riprova median gate at +20.156% against shipped. Python-aioretry and
Traitlets timing passed. Maximum additional peak RSS was 5.703 MiB.
The [verification ledger](../datasets/prism-v1/CHECKS.md) gives local
commands, outcomes, warnings, limitations and artifact hashes.

## Container-held aliases, mutation visibility and state restoration verification

Does putting a saved object back in a dictionary undo a change made
through another name? The [walkthrough](CONTAINER_ALIAS.md) follows
one slot and its original object through distinct histories.

| Authored head example | Slot at the read | Object 41 at the read | Evidence for the scalar |
| --- | --- | --- | --- |
| Leave replacement | Object 58 | Changed | The replacement's initializer at 60 supplies `'False'`. |
| Restore reference | Object 41 | Changed | `paint` at 67 supplies `'teal'`. |
| Restore reference and field | Object 41 | Restored | The assignment at 70 supplies `'False'`. |
| Shadow `read` | Lookup stops | No final claim | The method is shadowed even after the reference returns. |

The [forward pass](../scripts/container_alias.py) tracks container
identity and the field values at the first binding of a returned object
to each location. The [checker](../scripts/container_alias_check.py)
uses the preceding verified receipt, rebuilds slot contents backward
and checks the starting, first different and last write to each field.
Typed values distinguish Boolean `False` from integer `0`. The two
passes share [syntax limits and source locations](../scripts/container_alias_contract.py).
Each observation ends at the inspected expression. It does not certify
cleanup on exceptional exits or isolation across tests.

### What the recorded source supports

Both [Prism 157 revisions](../datasets/prism-v1/screen/prism_157.json)
have the same sites in `clingwrap/launch_builder.py`. Lines 61–65
create a dictionary on the `None` branch, write `"use_sim_time"` and
return the parameter. Four assignments at 97, 161, 209 and 253 reuse
the input name for the result. The identity of each input stays open.

In `namespace`, the save and replacement at 124–125 precede the call
at 128 and suspension at 130. Calls at 133 and 135 precede the
assignment back at 138, outside `finally`. The parent at 56 remains
unbound. `container_sites` describes syntax. The evidence leaves
sharing, resumption and restoration unknown. All seven requests
remain withheld with no execution events.

### Container checks

* The initial regression reproduced the missing support in the earlier
  review. One argument-order example then reached the six-call limit.
  The [tests](../tests/test_container_alias.py) keep that refusal and
  separately verify that replacing the slot during argument evaluation
  cannot redirect an already selected method.
* All 96 focused tests passed. A separate coverage run exercised
  578 of 607 statements (95%) in the four new scripts. An additional
  1,596 tests passed in 22 related files.
* `make check` passed in 2 h 6 min 20 s at `4cb6425` with the
  preceding studies present. Ruff checked formatting on 1,003 files
  and mypy checked 144 source files. Pytest reported 10,422 passed,
  one skip, 98 warnings and 92% production statement coverage. A
  separate run confirmed the Linux address space check skips on
  macOS. The web build passed with the existing 565.84 kB comparison
  chunk warning. Dashboard behavior stayed unchanged, so the browser
  suite was not repeated.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  reproduced the preceding outputs byte for byte. The separate strict
  Horizon review exited 1 with the same six vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md),
  [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  and [transfer requirements](BUILD_PLAN.md#next-decisions-after-horizon)
  remain in force.
* A local audit changed one scalar at a time and recomputed each
  row's link. The checker rejected all 296 changes to new container
  events, 40 to observations and 152 to archived syntax evidence.
  These checks used one package example and one archived request.
* An independently written local Python model used authored values
  only. All 360 combinations of layout, import style, container,
  replacement, mutation and reader agreed on the object read, source
  allocation, typed value and final state in both revisions.

| Original reference at the end | Fields preserved | Fields changed | Fields restored |
| --- | ---: | ---: | ---: |
| Retained throughout | 24 | 72 | 24 |
| Replaced | 48 | 48 | 24 |
| Restored | 48 | 48 | 24 |

These counts describe authored examples. They do not estimate
the frequency of restoration or recommendation accuracy.

### Compatibility with parallel development

Only Prism 157 qualified for this layer across the 561 input pairs.
Fifteen mapping and suspension locations per revision matched the
archived bytes and the enclosing definitions. Removing `container_sites`
recovered all seven prior rows. Removing `container_alias` from the
comparison recovered the [previous report](#returned-object-method-dispatch-alias-tracking-and-mutation-verification)
exactly.

A separate read-only comparison verified 1,120 historical source maps,
4,365 records and 2,875 inherited ranks. Across the 560 shared cases,
the parallel Proof Obligations report at SHA-256
`2c7d79d08b59b474b0f52e861b9486db67a71fed6b88bd474f003190990894f2`
matched its receipt and inherited all 2,879 Cross-file State entries.
Its own order removes three in `meridian_246` and keeps 2,876. The
removals and their prior ranks match its receipt. Prism 157 retains
empty orders. The container verifier reads neither report. A field
restored on one path supplies no reason to remove a test.

The incremental patch passed `git apply --check` in the parallel
development clone at `ae6751d`. All 76 earlier files added at that
commit matched this checkout. The demo, trace and controls imported
512 project source files. Four come from the patch and the other
508 matched that clone byte for byte. None of the four files pinned
by Proof Obligations or the 13 pinned by Isolation Guard occur in
the patch. These checks do not establish a combined test run.

### Reproduce the container review

```sh
.venv/bin/pytest --no-cov tests/test_container_alias.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_container_alias --demo --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_container_alias --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_container_alias --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_container_alias --measure
```

The final command requires the saved Meridian report. This offline
study changes no production graph, recommendation, public report
or dashboard behavior.

Standard output matched byte for byte when repeated with
`PYTHONHASHSEED=73` and `--reverse`. CPU covers proposal and verification
with allocation tracing. Peak bytes are the largest traced peak for a
single pair. The historical measurement covers the eligible pair and
excludes loading, earlier comparisons and serialization. The runs
overlapped other checks. These are local measurements of the offline
review and do not measure cold latency or process memory.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Demo | `6da14bc9a24bd588ba824a56cfb835daaba6842ad9e93322c04a169e884187c3` | 3,883.723 / 3,573.663 ms | 721,992 / 721,928 |
| Trace | `8d3443fa06c212a451507bfe0eb2a9a241609b274d69f893cc2e71761698d97e` | 5,254.827 / 5,808.188 ms | 3,345,863 / 3,345,876 |
| Fourteen controls | `17a905250cc04d91e2e0fcdcc12b9069143d6e1b18cc5c5ecdce59ffc3174523` | 12,587.473 / 12,231.605 ms | 724,838 / 724,774 |
| Historical | `c3130604a28f8bc3144435911133ae80744bc9b34a0b02b6d377126c3737a286` | 7,861.617 / 7,541.626 ms | 3,320,743 / 3,320,687 |

## Returned-object method dispatch, alias tracking and mutation verification

The [walkthrough](OBJECT_MUTATION.md) follows a local alias of an
object returned by a [pinned constructor](EXTERNAL_CONSTRUCTOR.md).
The [forward pass](../scripts/object_mutation.py) updates fields per
allocation. The [checker](../scripts/object_mutation_check.py) rebuilds
the bindings and selects the most recent write to the same field on
the same object. Both use the earlier dependency pins and the same
[syntax limits](../scripts/object_mutation_contract.py).

| Authored case | Verified head history |
| --- | --- |
| Shared alias | `paint` writes `'teal'` at 54 on object 41. A later read through `current` uses that write. |
| Rebound alias | `paint` writes to a second object. `current` still holds object 41, so its read uses the original `'False'` from write 43. |
| Shadowed method | Writing `None` to `alias.paint` blocks lookup through the other reference before argument evaluation. |

The order of lookup and argument evaluation matters. A regression
changes the method field while evaluating an argument. The pending
call retains its selected method. The following lookup sees the field
and stops.

### What the captured alias sites establish

In both [Prism 157 revisions](../datasets/prism-v1/screen/prism_157.json),
`clingwrap/launch_builder.py` assigns `self` to `_action_list` at 55.
The parent call at 56 still blocks an inference about the receiver
at 80. The mapping write at 64 and property return at 69 both refer
to `_use_sim_time`. In the separate `namespace` method, the save at
124 and replacement at 125 precede a `yield` at 130. The call through
the saved name at 135 and the assignment back at 138 require resumption.

The new `alias_sites` record is syntax only. No archived method dispatch
or mutation became an execution event. All seven requests remain
withheld. There is no change to production edges, ranks, public schema
or dashboard behavior.

### Object mutation checks

* The first regression confirmed the previous review lacked these
  alias sites. A second regression caught two package exports of
  the same class. Copying the declaration before comparing it to
  the parent lost its identity. The verifier now checks the original
  declarations first. All 74 [focused tests](../tests/test_object_mutation.py)
  passed, exercising 431 of 463 statements (93%) in the four scripts.
  The wider run passed 1,596 tests across 22 files.
* I restarted `make check` after fixing the duplicate export. The
  complete run passed at `4cb6425` with the earlier studies present.
  Ruff checked formatting on 998 files and mypy checked 144 source
  files. Pytest reported 10,326 passed, one skip, 98 warnings and
  92% production statement coverage. Pytest reported 51 min 25 s.
  The full command recorded 2 h 7 min 43 s of wall time. A separate
  run confirmed the Linux address space test skips on macOS.
  The web build passed with the existing 565.84 kB comparison chunk
  warning. Dashboard behavior stayed unchanged, so the browser suite
  was not repeated.
* A local audit changed one scalar at a time and recomputed the
  link to the prior evidence. The checker rejected all 753 alterations
  to the archived row and all 3,730 to the package example.
* A separate local check used an independently written Python class
  with authored values. All 324 combinations of layout, import style,
  rebinding, writer, reader and operation matched on receiver, write
  source and typed value. The 228 shared reads saw the last mutation.
  The other 96 read the initializer on a different object. The checks
  distinguished the Boolean `False`, integer `0` and string `'False'`.
* A local check renamed 29 identifiers and keys across two dependency
  layouts and eight sets of names. All 64 cases agreed under reversal,
  with 16 each supported, rejected at argument binding, missing a
  method or blocked by an instance field.
* The patch with prerequisites passed `git apply --check` in both
  parallel worktrees at `7e1aee6` and `f753751`. The demo, trace and
  controls loaded 508 project source files. The patch supplies 45
  and the other 463 matched both worktrees byte for byte.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  matched the previous outputs. The separate strict Horizon check
  exited 1 with the same six vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md),
  [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  and [transfer requirements](BUILD_PLAN.md#next-decisions-after-horizon)
  still apply.

### Comparison with parallel work

Removing `object_mutation` recovered the previous constructor report
across 561 pairs. Only Prism 157 qualified. Twelve locations per
revision matched the archived bytes and enclosing method ranges.
Removing `alias_sites` recovered the seven prior rows exactly.

A read-only comparison matched 1,120 historical source maps and
2,875 inherited ranks across 4,365 records. The parallel Cross-file
State report matched its receipt at SHA-256
`4cc9a286e3662cca45e1afae35f7954b35e86688d311f30e54d62f713834e8b2`
and linked to the [verified Protection Resolution report](#built-in-callable-resolution-scalar-conversion-and-argument-value-verification).
Across the 560 shared changes, both agreed on discovered tests, direct
edits and all 2,883 entries in the `resolved` orders. The comparison
does not assume the studies have identical runner settings.

The parallel `isolated` orders remove five entries from `meridian_046`
and restore one in `prism_257`, leaving 2,879 entries. Both changes
match the parallel receipt. Neither affects Prism 157, where all seven
IDs match and every order remains empty. This verifier never reads
the parallel report. It assumes isolated entry for one request in one
revision. Seeing a write through an alias cannot establish that other
test files preserve the state that the request reads.

### Reproduce the object mutation review

```sh
.venv/bin/pytest --no-cov tests/test_object_mutation.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_object_mutation --demo --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_object_mutation --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_object_mutation --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_object_mutation --measure
```

The last command requires the saved Meridian report. Standard output
from each evaluator command matched byte for byte when repeated with
`PYTHONHASHSEED=73` and `--reverse`. The previous constructor demo,
trace and controls also matched their earlier outputs. CPU measures
proposal and verification with allocation tracing. Peak is the largest
traced peak for one pair. The historical numbers cover the one eligible
pair and exclude loading, earlier comparisons and serialization. Checks
ran concurrently. These measurements do not describe cold latency,
process RSS or accuracy on new repositories.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Demo | `009169374f657d1a75f86849a755b18977b5af20fc07a201a42a8e1133be1529` | 1,918.668 / 1,893.299 ms | 643,966 / 644,022 |
| Trace | `d989b9cb969a87384ef9874abe32081a4f1d85ff34dbd9cc087d3a724a771082` | 4,547.885 / 4,600.078 ms | 3,336,793 / 3,337,002 |
| Fifteen controls | `263ca6612d51e963fad501ffd1a963dcad582ceaeceb7535c5a73a4dc422798e` | 9,504.333 / 9,653.208 ms | 644,950 / 644,766 |
| Historical | `ec97af1b849530ba31b36807e628ac9d0da8a91e12396f899e23c4f587909ad5` | 5,774.630 / 5,485.500 ms | 3,311,766 / 3,311,817 |

## External callable identity, constructor argument binding and returned-object provenance verification

The [walkthrough](EXTERNAL_CONSTRUCTOR.md) follows a nested constructor
through a package re-export, a signature and a consuming method. The
[forward pass](../scripts/external_constructor.py) tracks writes by
allocation. The [checker](../scripts/external_constructor_check.py)
works back from the exported class and searches for the last matching
write on the returned object. Both re-use the earlier dependency and
[scalar conversion](SCALAR_CONVERSION.md) evidence under explicit
[syntax and allocation limits](../scripts/external_constructor_contract.py).
Analyzed source stays inert.

In the authored package example, object 41 receives `tone='False'` at
event 43 and reaches the setter at 53. Two evaluations of the same
call expression with equal inputs in the second example produce distinct
objects 40 and 62. Their reads point to writes 42 and 64 respectively.
The third example lacks the required `tone` keyword and produces no
returned-object evidence.

### Distinct uses of external results

In both [Prism 157 revisions](../datasets/prism-v1/screen/prism_157.json),
the two aliases in `clingwrap/launch_builder.py` lead to different
consumer expressions, conditional on reaching the displayed methods.

| Imported candidate | Use in the archived source |
| --- | --- |
| `launch.actions.DeclareLaunchArgument` | Line 4 binds `act`. At line 80, the result of the call with the forwarded keywords supplies argument zero to `self._action_list.add_action`. |
| `launch.substitutions.LaunchConfiguration` | Line 6 binds `sub`. The call at 81 takes only the name. Its return passes through line 85 to `self._use_sim_time` at 57. |

The [declaration](../datasets/dependency-lifecycle-v1/prism_157.package.xml#L14)
has no selected version. The parent remains unbound at line 56. Both
records have status `import-only` with null binding and object, and no
execution events. All seven requests remain withheld. There is no change
to the production graph, recommendation order, public report or dashboard.

### Constructor checks

* The initial regression recorded the missing distinction between
  the two results. A nested control first exceeded the existing
  six-call limit. The [focused suite](../tests/test_external_constructor.py)
  checks the last supported level and the next rejected level separately.
  All 81 tests passed. A separate coverage run exercised 478 of 509 statements (94%)
  across the four new scripts. The wider run passed 1,522 tests in
  21 files.
* After correcting the depth control, a fresh `make check` passed in
  1 h 10 min 5 s at `4cb6425` with the earlier studies present. Ruff
  reported 993 formatted files and mypy checked 144 source files.
  Pytest reported 10,252 passed, one skip, 98 warnings and 92%
  production statement coverage. A separate run confirmed the Linux
  address space test skips on macOS. The web build passed with the
  existing 565.84 kB comparison chunk warning. The dashboard did not
  change, so the browser suite was not repeated.
* A local audit changed each scalar separately and recomputed the
  link to the preceding evidence. Verification rejected 629 of 629
  altered archived records and 3,136 of 3,136 altered package controls.
* An independent, authored Python class checked 144 combinations of
  package layout, import style and arguments. All 32 successful cases
  matched on bound values, initialized fields and the final field read.
  The other 112 rejected the arguments and produced no returned object.
  The reference class received only authored values.
* A local check renamed 25 identifiers and keys, including the class,
  caller alias, receiver and stored fields. Across two dependency
  layouts and eight sets of names, all 64 cases agreed in forward
  and reverse order. There were 16 each with success, rejected
  arguments, a missing field or a duplicate keyword.
* The patch with prerequisites passed `git apply --check` in the
  worktrees at `7e1aee6` and `f753751`. The demos and controls loaded
  504 project source files. The patch supplies 41. The other 463
  matched both worktrees byte for byte.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  reproduced the preceding outputs. Strict Horizon review separately
  exited 1 with the same six vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md),
  [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  and [transfer requirements](BUILD_PLAN.md#next-decisions-after-horizon)
  still apply.

### Compatibility with parallel development

Removing `external_constructor` recovered all earlier results across
561 pairs. Only Prism 157 qualified for this pass. Ten locations per
revision matched the archived bytes, including the two imports and
the distinct call and consumer spans. Removing `external_calls` from
each revision recovered the seven previous rows exactly.

A separate read-only comparison checked 1,120 historical source maps
and 2,875 inherited ranks across 4,365 records. The parallel Protection
Resolution report matched its [previously verified digest](#built-in-callable-resolution-scalar-conversion-and-argument-value-verification).
Its resolved orders agreed with the Metaclass Flow combined orders on
all 560 shared changes (2,883 entries). The earlier difference of ten
entries in the separate `assumed` arm for `meridian_046` remained.
Prism 157 had empty orders throughout. The new verifier does not read
these parallel reports or change their decisions.

Object identity here is local to a single request and revision. The
parallel Cross-file State study addresses whether other test files
preserve the state a test relies on. This review retains its isolated
entry assumption and excludes the draft Cross-file State report from
the comparison. An allocation record cannot justify removing a test.

### Reproduce the returned-object review

```sh
.venv/bin/pytest --no-cov tests/test_external_constructor.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_external_constructor --demo --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_external_constructor --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_external_constructor --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_external_constructor --measure
```

The last command requires the saved Meridian report. Standard output
for each evaluator run matched byte for byte with `PYTHONHASHSEED=73`
and `--reverse`. The previous scalar demo, trace and controls also
matched their earlier outputs. CPU covers proposal and verification
with allocation tracing. Peak is the highest traced peak for one pair.
The historical measurements cover the sole eligible pair and exclude
loading, earlier comparisons and serialization. Other checks ran
concurrently. These figures do not measure cold latency, process RSS
or accuracy on new repositories.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Demo | `efa50ed8196a7133ccb1842eb20b0683dffcf545b551f4e024042b3fa6d62a44` | 1,631.148 / 1,654.417 ms | 612,453 / 612,629 |
| Trace | `bc8b036dacd8bb62d710f1759b63bad77408b0c607d87a94e95e65dd2bf22c5c` | 4,422.425 / 4,241.445 ms | 3,329,074 / 3,328,850 |
| Fourteen controls | `a642a9d14b6cdc15be07e5a14eecaa716c8e463d4e6af0912eb87ade1b92eb97` | 7,515.095 / 7,451.456 ms | 612,453 / 612,509 |
| Historical | `873c55108141737bd8df755a71a235c4e6648bf8bf0f0986625bf12cbc444ece` | 6,257.892 / 5,143.261 ms | 3,304,048 / 3,304,323 |

## Built-in callable resolution, scalar conversion and argument-value verification

The [walkthrough](SCALAR_CONVERSION.md) follows the exact argument
through a nested call, a conversion, a keyword expansion and a field
write. The [forward pass](../scripts/scalar_conversion.py) checks
the name before evaluating the argument. The [checker](../scripts/scalar_conversion_check.py)
rescans the module and method scopes and recomputes the typed result.
Both passes use the same [bounds and evidence format](../scripts/scalar_conversion_contract.py).
A local `str` binding, including a later assignment, blocks built-in
resolution. Only exact primitive values reach conversion. No analyzed
source is executed.

### Conditional values in the archive

Both [Prism 157](../datasets/prism-v1/screen/prism_157.json) revisions
contain `str(default_value)` in `clingwrap/launch_builder.py`. The
[earlier forwarding record](KEYWORD_FORWARDING.md) established the two
keyword dictionaries. The new `projection` records what the source
would supply if these methods were reached with stable globals and
standard built-ins.

| Source | Verified argument evidence |
| --- | --- |
| Lines 57 and 83 | The explicit boolean `False` binds to `default_value`. Its origin is the caller, even though the declared default is also `False`. |
| Lines 84–85 | `builtins.str` produces the string `'False'`. The other keyword carries the ordered list `["true", "false", "True", "False"]`. |
| Lines 79–80 | The expression `act.DeclareLaunchArgument` would receive `"use_sim_time"` followed by `default_value` and `choices`. |

The parent at line 56 remains unbound and external effects are unknown.
Neither revision gains an execution event. All seven requests stay
withheld. This is an offline review with no change to production edges,
recommendations, ranks, public schema or dashboard behavior.

### Scalar conversion checks

* The initial regression confirmed that the previous review left the
  call unresolved and failed at the missing evaluator. The
  [focused suite](../tests/test_scalar_conversion.py) passed 68 tests.
  Separate coverage measured 401 of 429 statements (93%) across the
  four new scripts. A wider run passed 1,441 tests in 20 files.
* `make check` passed in 23 min 50 s at `4cb6425` with the earlier
  studies present. Ruff reported 988 formatted files and mypy checked
  144 source files. Pytest reported 10,171 passed, one skip, 98 warnings
  and 92% production statement coverage. A separate run confirmed the
  Linux-only address space test skips on macOS. The web build passed
  with the existing 565.84 kB comparison chunk warning. Dashboard
  behavior was unchanged, so the browser suite was not repeated.
* The previous keyword demo, trace and controls matched byte for byte.
  Renaming 23 identifiers and keys across two dependency layouts and
  eight sets of names preserved the results in both source orders.
  The 64 cases split evenly between success, an unproved conversion,
  an unknown scalar and a conversion over the size limit.
* A local audit changed one scalar at a time and recomputed the outer
  link. Verification rejected 441 of 441 altered archived records and
  2,644 of 2,644 altered package controls.
* An independent reference check supplied 21 authored values to each
  of the three conversions across two dependency layouts. For 114
  successful conversions, the type and value matched Python both at
  conversion and at the final field write. The remaining 12 cases
  stopped without a value. Only authored primitives reached the
  reference functions.
* The patch with prerequisites passed `git apply --check` against the
  worktrees at `7e1aee6` and `f753751`. Of the 500 project source files
  loaded by the two demos and controls, 37 are in the patch and all 463
  others matched both worktrees byte for byte.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  matched the prior outputs. The separate strict Horizon run exited 1
  with the same six vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md),
  [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  and [transfer requirements](BUILD_PLAN.md#next-decisions-after-horizon)
  remain in force.

### Comparison with the other worktree

Removing `scalar_conversion` recovered the previous historical report
over all 561 pairs. Only Prism 157 qualified for this pass. Removing
the two projections recovered all seven earlier rows exactly. Eight
argument locations per revision matched the archived source bytes and
the recorded ranges of their enclosing methods.

The read-only comparison rechecked 1,120 source maps and the 2,875
inherited ranks across 4,365 records. The parallel Protection Resolution
report matched its receipt at SHA-256
`3ea1b588ce6a81b19ea3d664243a41a94d3a4338b2261215ad66c0e75f794908`.
Its `resolved` orders matched the Metaclass Flow combined orders on all
560 shared historical cases (2,883 entries). The separate `assumed`
orders omitted ten entries in `meridian_046`. That difference was
already present in the parallel report. Prism 157 had empty orders
throughout. Neither the evaluator nor the checker reads these sibling
reports or changes those experiments.

### Reproduce the argument-value review

```sh
.venv/bin/pytest --no-cov tests/test_scalar_conversion.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_scalar_conversion --demo --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_scalar_conversion --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_scalar_conversion --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_scalar_conversion --measure
```

The final command requires the saved Meridian report. Repeating each
evaluator command with `PYTHONHASHSEED=73` and `--reverse` produced
byte-identical standard output. CPU includes proposal and verification
with allocation tracing. Peak is the largest traced peak per pair.
The historical measurements cover the one eligible pair and exclude
loading, other comparisons and serialization. Checks ran concurrently.
These measurements do not describe cold latency, process RSS or
accuracy on new repositories.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Demo | `cf0210115742c9cf36f2d6278833befc0d98a3077a89caa4ca45d35c347e59ab` | 1,679.504 / 1,667.445 ms | 606,809 / 606,745 |
| Trace | `79c9a4affbf6582ebfb5645e97dba64b0e20f901e0915341cac8e78e006bc869` | 3,311.451 / 3,310.776 ms | 3,319,774 / 3,319,667 |
| Fifteen controls | `12d220a87a70af1b71411733a778289792be18d7ef3c5dec545c233f459f1fc5` | 6,129.048 / 5,872.653 ms | 606,809 / 606,745 |
| Historical | `a2043b4e193584b535c76171d23c94c03f7ea13c96e3c9a6d3c5bf508aad2b04` | 4,082.606 / 3,958.443 ms | 3,294,402 / 3,294,295 |

## Keyword expansion, argument forwarding and mapping-state verification

The [walkthrough](KEYWORD_FORWARDING.md) follows a value through three
fresh keyword dictionaries. The [preceding pass](CALL_EFFECTS.md)
withheld this example. The [forward resolver](../scripts/keyword_forwarding.py)
now records ordered updates and expansion snapshots. The [checker](../scripts/keyword_forwarding_check.py)
reconstructs each snapshot by first insertion and last write. It
checks the fixed parameters with the earlier signature binder and
rebuilds the remaining keywords in order.

In the authored example, `apply` consumes `copies=2` and passes `tone`
and `paper` to the pinned helper. A later assignment to the callee's
`tone` leaves the caller's value intact. A dictionary display can
replace `tone`. Supplying `tone` twice while assembling the same call
stops at the conflicting merge, before the later expansion or callee
entry. An independent Python control checks the evaluation of a group
of named arguments at this boundary.

### What the archive establishes about forwarding

For [Prism 157](../datasets/prism-v1/screen/prism_157.json), eight
source spans per revision matched the sealed source and fell within
the recorded caller or declaration. The two `arg_kwargs` parameters
are separate. The following sequence is conditional on reaching
the displayed definitions in `clingwrap/launch_builder.py`.

| Lines | Source evidence |
| --- | --- |
| 57 and 83 | `default_value=False` binds to its named parameter. The first keyword dictionary starts empty. |
| 84 | An assignment supplies `choices` in the order `["true", "false", "True", "False"]`. |
| 85 and 79 | The call supplies `default_value` explicitly and expands `choices`. The receiving signature collects both keys in that order. The result of `str(default_value)` stays unresolved. |
| 80 | The second dictionary is expanded in the nested call to `act.DeclareLaunchArgument`. |

The parent implementation is still unknown at line 56. The shared
[syntax checks](../scripts/keyword_forwarding_contract.py) describe
these locations without adding a resolved event. All seven requests
remain withheld. No production graph, public report, recommendation,
withdrawal or dashboard behavior changed.

### Comparison with the parallel worktree

Removing `keyword_forwarding` recovered the preceding report across
all 561 pairs. There were 559 ordinary pairs, one eligible case with
file-loaded fixtures, one incompatible layout and 132 earlier runner
checks. The inherited Decision ledger matched all 2,875 ranks across
4,365 test records.

A separate read-only check verified the historical Operation Reach
and Path Closure reports against the [previously recorded digests](#nested-argument-evaluation-and-external-call-effect-verification)
and matched 1,120 source maps. The Metaclass Flow report matched its
receipt at SHA-256
`23bedbd3ce33450403237ac1f4d0f7518fea6ed09408ed68bad493d6d034f6ed`.
For the 560 common historical cases, all parent, addition, cut and
combined orders matched Path Closure. In the separate ranking arm,
Metaclass Flow had already reordered two tests in `life_representation`
while retaining the same ten selections. That difference belongs to
the parallel experiment. Prism 157 had empty orders in every arm.
The new verifier consumes none of these sibling reports.

### Forwarding checks

* The initial regression reproduced the prior gap and failed at the
  missing evaluator. The [focused suite](../tests/test_keyword_forwarding.py)
  now passes 98 tests. A separate run covered 502 of 528 statements
  across the four new scripts (95%). The wider run passed 1,373 tests
  in 19 files.
* `make check` passed in 25 min 57 s at `4cb6425` with the preceding
  studies present. Ruff reported 983 formatted files and mypy checked
  144 source files. Pytest reported 10,103 passed, one skip, 98 warnings
  and 92% production statement coverage. A separate run confirmed the
  Linux-only address space test skips on macOS. The web build passed
  with the existing 565.84 kB comparison chunk warning. The dashboard
  did not change, so the browser suite was not repeated.
* The earlier nested-call demo, controls and archive trace stayed
  byte-identical after extracting the argument collection steps and
  enabling keyword parameters only for the new pass.
* A local check renamed 23 identifiers and keys across two layouts,
  eight name sets and four outcomes. All 64 inputs matched the reversed
  runs with 16 each supported, duplicate, missing-key and mapping-escape
  outcomes. These controls provide no estimate of accuracy on new projects.
* A local audit altered each scalar separately and recomputed its link
  to the preceding evidence. Verification rejected 313 of 313 altered
  archived records and 2,536 of 2,536 altered package controls.
* A separate Python reference function checked 192 combinations of two
  package layouts, six input orders, four extra dictionaries and four
  ways to merge or expand them. The 144 successful cases agreed on
  the bound parameter and ordered remaining entries. All 48 duplicate
  cases stopped at the expected key. The reference function received
  authored values only. No analyzed source was executed.
* The patch with prerequisites passed `git apply --check` at `7e1aee6`
  and `f753751`. The demo, trace and controls imported 496 project
  sources. The patch supplies 33. The other 463 matched both worktrees
  byte for byte. These checks left both worktrees unchanged.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  matched the preceding outputs byte for byte. Strict Horizon review
  exited 1 with the same vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md),
  [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  and [transfer requirements](BUILD_PLAN.md#next-decisions-after-horizon)
  still apply.

### Reproduce the forwarding review

```sh
.venv/bin/pytest --no-cov tests/test_keyword_forwarding.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_keyword_forwarding --demo --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_keyword_forwarding --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_keyword_forwarding --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_keyword_forwarding --measure
```

Only the final command needs the saved Meridian report. Repeating
the four evaluator runs with `PYTHONHASHSEED=73` and `--reverse`
produced byte-identical standard output. CPU covers proposal and
verification with allocation tracing. Peak is the largest traced
peak for a single pair. The historical figures cover the sole
eligible fixture pair and exclude archive loading, other comparisons
and serialization. These measurements were taken during other checks
and do not measure cold latency or process RSS.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Demo | `de01a5484ec71e732ec0e19e53ba2ad4f81d3bb44a3ab483c7925d8ddbc4a29c` | 984.265 / 979.112 ms | 504,746 / 504,634 |
| Trace | `a7b1c130f7dd1b5fd12851e568d7fe176f88a822d5ad9e90fcb2e4e9cd87fc4c` | 2,729.046 / 2,658.206 ms | 3,303,084 / 3,303,135 |
| Twelve controls | `8c78cd3f04c9bc6d5b249e2bdd985e3cace0d5f75281cc6d9dd2a64823523d46` | 3,658.179 / 3,626.482 ms | 504,626 / 504,562 |
| Historical | `36f8bf02c09ad0c2ef7e5fcadea7c8e7a4f019d3b64991a6c9df1427a2de287e` | 3,229.658 / 3,159.177 ms | 3,284,147 / 3,284,091 |

## Nested argument evaluation and external call-effect verification

The [walkthrough](CALL_EFFECTS.md) demonstrates a call whose argument
writes to the very method being called. The [earlier verifier](RECEIVER_STATE.md)
withheld this case. The [new pass](../scripts/call_effects.py) resolves
the callable first, evaluates the explicit arguments in order, then
binds their values. A write inside a nested argument can hide the method
from a later lookup. The call already waiting for its arguments still
holds the selected method.

The [independent checker](../scripts/call_effects_check.py) verifies
the preceding receiver evidence, reconstructs each argument and checks
the ordered writes of a completed external helper. Both passes share
[declaration checks and source bounds](../scripts/call_effects_contract.py).
A separately supplied binding must authenticate the module and its files
for that runner revision. No installed dependency is assumed or loaded.
Callbacks from an external helper and open argument expansion cannot
support a positive result.

### Historical comparison

Removing `call_effects` recovered the entire preceding JSON report.
The 561 pairs still comprise 559 ordinary pairs, one eligible case with
file-loaded fixtures and one incompatible layout. The 132 runner checks
and all 2,875 inherited ranks across 4,365 test records were preserved.

For [Prism 157](../datasets/prism-v1/screen/prism_157.json), the
review checked the following source sequences in both revisions of
`clingwrap/launch_builder.py`. All 15 locations per revision and the
line 4 import of `launch.actions` as `act` matched the captured bytes.

| Caller | Line | What has to happen before invocation |
| --- | ---: | --- |
| `declare_bool_arg` | 85 | Look up `self.declare_arg`, read `name`, evaluate `str(default_value)` and expand `**arg_kwargs`. |
| `declare_arg` | 80 | Look up `self._action_list.add_action` before looking up `act.DeclareLaunchArgument`, reading `name` and expanding `**arg_kwargs` for the inner call. |

The parent is still unbound at line 56. These are source references
only. The result for `test_topic_relays` contains no resolved events
or verified operation. Six other requests remain unsupported. No
production graph, report schema, ranking or dashboard behavior changed.

A separate read-only comparison verified these historical reports against
their receipts in the parallel worktree after generating the new evidence.

| Report | SHA-256 | Check |
| --- | --- | --- |
| Operation Reach | `55e3c64ec9aaa623c83a58baefe364d34f31d25958683da4b2024da5c256f463` | All 560 retained orders and 1,120 source maps matched. |
| Path Closure | `6cfafd6fb9bf8bf12ccd275df0ae163c8663cfdea9fc4993dce9fdaadf16d284` | All 560 parent orders and orders with additions matched the corresponding earlier reports. All seven Prism 157 requests remained open. |

These comparisons use the common historical population. The
[transfer and cost requirements](BUILD_PLAN.md#next-decisions-after-horizon)
remain open.

### Nested call checks

* The initial regression established that the previous pass withheld
  the saved method example, then failed at the missing evaluator. The
  [focused suite](../tests/test_call_effects.py) now passes 102 tests.
  In a separate run these covered 472 of 497 statements across the four
  new scripts (95%), including all statements in the forward resolver
  and independent checker. The wider run passed 1,275 tests in 18 files.
* `make check` passed in 27 min 12 s at `4cb6425` with the earlier
  studies present. Ruff reported 978 formatted files and mypy checked
  144 source files. Pytest reported 10,005 passed, one skip, 98 warnings
  and 92% production statement coverage. A separate run confirmed the
  Linux-only address space test skips on macOS. The web build passed
  with the existing 565.84 kB comparison chunk warning. The dashboard
  did not change, so the browser suite was not repeated.
* The shared receiver checks were factored out for reuse. The earlier
  demo, trace and controls remained byte-identical. A separate local
  check renamed 15 identifiers across eight name sets, two module
  layouts and three paths. All 48 cases matched their reversed inputs.
  There were 16 supported, 16 shadowed and 16 open-callback outcomes.
  These are authored controls and provide no new accuracy estimate.
* A local audit changed each scalar in turn and recomputed the link
  to the preceding receiver evidence. The checker rejected all 207
  altered records for the archived request and 1,750 for the supported
  package control. A separate check varied the initial receiver, the
  field written by the argument, later assignment, subsequent lookup,
  argument style and package layout. All 192 histories matched the
  expected call count and decision. There were 36 supported outcomes,
  68 changes of receiver and 88 cases of method shadowing.
* The patch including prerequisites passed `git apply --check` at
  `7e1aee6` and `f753751`. Of the 492 project sources imported by the
  standalone demo, trace and controls, the patch supplies 29. The
  other 463 matched both worktrees byte for byte. These checks left
  both worktrees unchanged.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  matched the prior outputs byte for byte. Strict Horizon review
  exited 1 with the same vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md)
  and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  still apply.

### Reproduce the nested call review

```sh
.venv/bin/pytest --no-cov tests/test_call_effects.py
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_call_effects --demo --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_call_effects --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_call_effects --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_call_effects --measure
```

Only the final command requires the saved Meridian report. Repeating
the four evaluator runs with `PYTHONHASHSEED=73` and `--reverse` gave
byte-identical standard output. CPU includes proposal and verification
with allocation tracing. Peak is the largest traced peak for one pair.
The historical measurement covers the single eligible fixture pair,
excluding archive loading, the rest of the comparison and serialization.
These local measurements were taken alongside other tests. They do
not measure cold latency or process RSS.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Demo | `4151a1c7becef1c2c1fd2fc49b5307205fa69522fb713d51a41086a034374cbd` | 681.952 / 684.276 ms | 383,897 / 383,833 |
| Trace | `2e322c05c7bc675ba3629fc1bf90f00434148aa773ce6c6965d87ac6b49eed4a` | 2,242.454 / 2,197.316 ms | 3,291,271 / 3,291,172 |
| Eleven controls | `f44ed215c856976ed7687168d0db17ec188920960080432f186e1913b3919004` | 2,350.302 / 2,332.100 ms | 369,616 / 369,616 |
| Historical | `077e33da058a731cad8c03d422c5850935aa290db6e389f835d9470e285510f5` | 2,644.304 / 2,543.807 ms | 3,271,856 / 3,271,861 |

## Post-constructor call resolution and receiver-state verification

The [walkthrough](RECEIVER_STATE.md) follows one instance through a
constructor, inherited helpers and subsequent fixture calls. The
[forward pass](../scripts/receiver_state.py) records ordered writes,
bound calls, returns and closure activation. The [checker](../scripts/receiver_state_check.py)
reconstructs each lookup from the declarations and the most recent
write. It can verify a record even when the appropriate result is to
withhold the operation.

### What changed in the replay

Removing `receiver_state` recovered the complete
[preceding report](#dependency-provenance-and-lifecycle-verification)
across 561 pairs. There were 559 ordinary pairs, one eligible case
with path-loaded fixtures, one incompatible layout and 132 prior
runner checks. All 2,875 ranks across 4,365 test records matched
the inherited Decision ledger through Fixture runner. This comparison
excluded the ongoing experiment's additional proof data.

A separate read-only check matched the historical Operation Reach
report with SHA-256
`55e3c64ec9aaa623c83a58baefe364d34f31d25958683da4b2024da5c256f463`
to its receipt in the parallel worktree. Its parent was the same
Fixture runner report. All 560 retained orders and 1,120 base and
head source maps matched. That report classified all seven Prism 157
requests as unsupported. The comparison ran after the replay and
supplied no inputs to either resolver.

In [Prism 157](../datasets/prism-v1/screen/prism_157.json), all seven
requests remain withheld. Six are unsupported by this check. For
`test_topic_relays`, the parent implementation is unbound in both
revisions. The two local helpers, the two same-named `add_action`
declarations on other classes and the requested `topic_relay` method
matched five ledger definition spans per revision. The nested argument
spans matched `str(default_value)` and `act.DeclareLaunchArgument(name,
**arg_kwargs)` in the captured source. The trace distinguishes these
references from resolved events. It creates no call edge.

On the authored example, the previous check could not confirm the
operation. The new one follows the inherited setter through a saved
instance alias and connects the `ink` read to its write. It withholds
the operation after replacing the alias or hiding `send` on the instance.
The production graph, public schema, rankings and dashboard are unchanged.
The [transfer and cost requirements](BUILD_PLAN.md#next-decisions-after-horizon)
remain open.

### Receiver checks

* The initial regression reproduced the archived gap and failed at
  the missing evaluator. After implementation, the
  [focused suite](../tests/test_receiver_state.py) passed 110 tests.
  A separate coverage run on those tests covered 614 of 650 statements
  in the four new scripts (94%). The wider run passed 1,173 tests
  across 17 files.
* `make check` passed in 27 min 58 s at `4cb6425` with the earlier
  studies present. Ruff reported 973 formatted files and mypy checked
  144 source files. Pytest reported 9,903 passed, one skip, 98 warnings
  and 92% production statement coverage. A separate run confirmed that
  `tests/test_execution.py::test_linux_address_space_limit` skips on
  macOS. The web build passed with the existing 565.84 kB comparison
  chunk warning. No dashboard behavior changed, so the browser suite
  was not repeated.
* In a local audit, changing each scalar in turn and recomputing the
  link to the lifecycle evidence produced 147 altered archived records
  and 862 altered package controls. Verification rejected all 1,009.
  A separate two-field exercise checked 256 ordered assignment histories
  against a simple identity model. All 128 that retained the instance
  gave conditional evidence. The other 128 stopped at `different-receiver`.
* Renaming 17 identifiers across three class arrangements, eight name
  sets and four call paths gave 96 additional controls. All matched
  their reversed inputs with eight local, 16 conditional and 72 withheld
  outcomes. These controls do not measure accuracy on new projects.
* The patch including prerequisites passed `git apply --check` in both
  worktrees at `7e1aee6` and `f753751`. Of 488 project source files
  imported by the standalone examples and trace, the patch supplies
  25. The other 463 matched both worktrees byte for byte. Neither
  worktree was modified by these checks.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  matched the preceding outputs byte for byte. Strict Horizon review
  exited 1 with the same vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md)
  and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  still apply.

### Reproduce the receiver review

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_receiver_state --demo --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_receiver_state --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_receiver_state --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_receiver_state --measure
```

Only the last command needs the saved Meridian report. Repeating each
command with `PYTHONHASHSEED=73` and `--reverse` produced byte-identical
standard output. CPU includes proposal and verification with allocation
tracing. Peak is the largest traced allocation peak for one pair. The
historical measurement covers the one eligible fixture case and excludes
archive loading, the rest of the comparison and serialization. These
local measurements were taken during other checks and say nothing about
cold latency or process RSS.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Demo | `10843b6ae7b068162ee1dd22f2f923b53491ff6c83054d8dc7fd1efa65c8df65` | 308.785 / 328.630 ms | 295,466 / 295,354 |
| Trace | `d2d607bd87aeb07e29c10d9bea6fe6f9ce12098b9c0307d3869f4480f95ab57b` | 1,110.105 / 1,673.673 ms | 3,272,634 / 3,272,586 |
| Ten controls | `00ab347b281d388637bcc158f79895753e51505ea5c53ed0b72fec703cf275fe` | 1,360.025 / 1,226.260 ms | 280,752 / 280,752 |
| Historical | `a1e88208ba2ac101692b725e32a857f783870d9e0a843f55ab18f63e247c371e` | 2,136.696 / 2,170.075 ms | 3,256,955 / 3,256,955 |

## Dependency provenance and lifecycle verification

The [walkthrough](DEPENDENCY_LIFECYCLE.md) extends the
[external boundary review](#external-dependency-assumptions-and-independent-activation-verification).
The offline checker now distinguishes a declared dependency, a separately
pinned provider and the effects of running its initializer. It never
executes a captured project or dependency.

### What the archive establishes

Three files read by Git blob ID from Spark-Autonomy/clingwrap matched
the recorded size and Git object ID in both verified trees. The
[sealed capture](../datasets/prism-v1/screen/prism_157.json) supplies
the commits, trees, license text and formatter settings. The
[additional manifest](../datasets/dependency-lifecycle-v1/prism_157.package.xml)
is separate from the original capture. The build file and README were
inspected locally as data and are unnecessary for offline replay.

| Metadata | Bytes | Git blob in both trees | Finding |
| --- | ---: | --- | --- |
| [package.xml](https://github.com/Spark-Autonomy/clingwrap/blob/6312442cee698b5c790aba698fe2fafff5da0271/package.xml#L14) | 717 | `add69956912e32246b0d4c05d4b088dafd83580e` | Line 14 declares `launch` without a version. |
| [CMakeLists.txt](https://github.com/Spark-Autonomy/clingwrap/blob/6312442cee698b5c790aba698fe2fafff5da0271/CMakeLists.txt) | 266 | `6edc86fccb0904baf4772be3bd2cc23cf0e188b7` | No selected `launch` artifact. |
| [README.md](https://github.com/Spark-Autonomy/clingwrap/blob/6312442cee698b5c790aba698fe2fafff5da0271/README.md) | 2,955 | `f57e67fe6c3f85706041f7a68815f6e2bdc079dc` | Usage examples supply no exact implementation. |

The additional manifest has SHA-256
`cbea03c9c14f72c1e0999880fdc1a7cd02fc382559cc3729817ca5279ab4f5fb`.
The GitHub Actions queries for the [base](https://api.github.com/repos/Spark-Autonomy/clingwrap/actions/runs?head_sha=2225b43eaeafad4fb26d7bc309bfd3f840233335&per_page=100)
and [head](https://api.github.com/repos/Spark-Autonomy/clingwrap/actions/runs?head_sha=6312442cee698b5c790aba698fe2fafff5da0271&per_page=100)
each returned zero runs during this review. That response supplies no
environment record. It cannot establish whether CI ever ran.

For `test_topic_relays`, the provider remains `unbound` on both
sides. The initializer at `clingwrap/launch_builder.py:54` stores the
instance in `_action_list` at 55 and calls `super().__init__()` at 56.
The two passes found the same later source references in both revisions.

| Caller | Line | Name at the call site |
| --- | ---: | --- |
| `LaunchBuilder.__init__` | 57 | `self.declare_bool_arg` |
| `LaunchBuilder.declare_bool_arg` | 85 | `self.declare_arg` |
| `LaunchBuilder.declare_arg` | 80 | `self._action_list.add_action` |

Each span matched the captured source inside its recorded caller.
The inherited Decision ledger does not resolve these sites as call
edges. The new record keeps them as diagnostics. Even supplying an
authored passive stand-in for the missing parent left the real project's
remaining construction steps unsupported. The route stays withheld
and the other six requests remain outside this check.

Removing `lifecycle` recovered the entire preceding JSON report across
561 archived pairs. The original 559 ordinary pairs, one file-request
case, one incompatible layout and 132 runner checks stayed intact.
All 2,875 ranks across 4,365 test records matched the inherited ledger
through Fixture runner. The comparison excluded experimental proof
data in the other checkout. No production graph, public schema,
recommendation, withdrawal or dashboard behavior changed. The
[roadmap](BUILD_PLAN.md#next-decisions-after-horizon) still requires
independent transfer and performance evidence.

### Lifecycle checks

* The initial regression reproduced the earlier withheld route and
  failed at the missing lifecycle evaluator. After implementation
  `.venv/bin/pytest --no-cov -x tests/test_dependency_lifecycle.py`
  passed 130 tests. The wider run passed 1,063 tests across 16 files.
* `make check` passed in 24 min 43 s at `4cb6425` with the earlier
  studies present. Ruff checked 968 files and mypy checked 144
  source files. Pytest reported 9,793 passed, one skip, 98 warnings
  and 92% production statement coverage. A separate run confirmed
  that `tests/test_execution.py::test_linux_address_space_limit` skips
  on macOS. The web build passed with the existing 565.84 kB comparison
  chunk warning. The dashboard did not change, so the browser suite
  was not repeated.
* The patch including prerequisites passed `git apply --check` in the
  worktrees at `7e1aee6` and `f753751`. The two standalone demos loaded
  484 CodeImpact source files. The patch supplies 21. The remaining
  463 matched both worktrees byte for byte. These checks left both
  worktrees unchanged.
* A local audit altered one scalar at a time, recomputing each link
  to the original runner evidence. Verification rejected all 135
  variants of the withheld record and 361 of the supported package
  control. Separately, 12 authored parent scenarios on each side
  formed 144 ordered pairs. All 16 combinations of two supported
  parents gave the expected conditional operation. The remaining
  128 withheld it. These are controls, with no accuracy estimate.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  matched the preceding outputs byte for byte. The strict Horizon
  review again exited 1 with the same vetoes. The
  [Horizon restriction](../datasets/horizon-v1/REVIEW.md) and
  [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  still apply.

### Reproduce the lifecycle review

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_dependency_lifecycle --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_dependency_lifecycle --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_dependency_lifecycle --measure
```

Only the full replay needs the saved Meridian report. Repeating all
three commands with `PYTHONHASHSEED=73` and `--reverse` produced
byte-identical standard output. CPU measures proposal and verification,
including earlier fixture, external and runner checks with allocation
tracing enabled. Peak is the largest traced peak for a single pair.
Historical CPU covers the one eligible fixture case, excluding archive
loading, the rest of the comparison and serialization. These figures
do not measure cold latency or RSS.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Trace | `f21efb26e6896ed0e971d9f886d704641f7c25af2cc92b7c3a804170b1a05c5a` | 1,119.317 / 1,101.849 ms | 1,532,959 / 1,532,895 |
| Eight controls | `0d600d26cad7a6889be7abda4c0745fc020503bf0123f1915a4d9a5c8fffbb01` | 713.097 / 727.522 ms | 206,080 / 206,080 |
| Historical | `043feb5d4381396a3781859dcd61164ca15d901a96d4c92cbe56df37d9cb28d8` | 1,194.649 / 1,193.118 ms | 1,508,928 / 1,508,928 |

## External dependency assumptions and independent activation verification

The [walkthrough](EXTERNAL_ACTIVATION.md) compares two source-only
readings of the same fixture. The [earlier result](#fixture-activation-and-operation-evidence-verification)
still explains how `test_topic_relays` could evaluate `input_topic`
under five assumptions. This review checks whether the route survives
without assuming an outside constructor preserves a mutable instance.

In [Prism 157](../datasets/prism-v1/screen/prism_157.json),
`clingwrap/launch_builder.py` imports `LaunchDescription` at line 3
and uses it as the base of `LaunchBuilder` at line 50. On both sides,
the initializer writes `self._action_list = self` at 55. The call
`super().__init__()` at `56:8–26` would give that instance to an
implementation absent from the capture. A normal return cannot establish
how `topic_relay` will resolve at fixture line 10. The independent
review withheld that route and left the other six tests unproved.
It found **zero independently supported operations** in the archive.
It did not infer that the test is unaffected.

### Historical coverage and compatibility

The [evaluator](../scripts/evaluate_external_activation.py) surveyed
direct calls spelled `spec_from_file_location` in the 561 archived
source pairs. Each site below appeared in both revisions. This syntax
count cannot identify renamed loaders or establish execution.

| Change | Site | Why it matters |
| --- | --- | --- |
| [dagflow_jitter](../datasets/http-dispatch-v1/screen/group-b/dagflow_jitter.json) | `src/dagflow/cli.py` L42 | A runtime path and a `sys.modules` write |
| [sem_typescript](../datasets/semantic-flow-v1/screen/sem_typescript.json) | `pydantic2ts/cli/script.py` L36 | A generated module name, search locations and a `sys.modules` write |
| [horizon_034](../datasets/horizon-v1/screen/horizon_034.json) | `rustimport/ipython_magic.py` L109 and `rustimport/load.py` L13 | A compiled extension loader and a caller-supplied path |
| `prism_157` | `tests/test_static_analysis.py` L34 | The only case with [verified fixture requests](FIXTURE_IDENTITY.md) |

Removing `external` reproduced the previous JSON report in full.
The 559 ordinary pairs, 132 runner checks and the incompatible
`horizon_082` layout were unchanged. The seven test IDs, both revision
identities, class and constructor spans, fixture call and runner digest
agreed with the earlier records. The inherited Decision ledger still
matched its receipt. All 2,875 ranks across 4,365 tests agreed through
Fixture runner. The comparison excluded experimental proof data in
the other checkout.

The `prism_157` queue remains empty. The source informed development
and the extra loader sites provide no second positive project. This
phase establishes neither a ranking improvement nor transfer. It
changes no production code, schemas, historical orders or dashboard
behavior. The [roadmap criteria](BUILD_PLAN.md#next-decisions-after-horizon)
remain open.

### Independent checks

* The initial regression reproduced the conditional candidate and
  failed at the missing external evaluator. Six further controls
  showed that parseable source could still receive a local result
  with unsupported encoding declarations, invalid loop control or
  unresolved annotations. The corrected review declines all six.
  The focused run passed 111 tests, including recomputed runner links,
  asymmetric revisions, aliases and independent argument reconstruction.
  The wider run passed 933 tests across 15 files.
* The first full run was interrupted to include the startup fixes.
  The fresh `make check` at `4cb6425` finished in 25 min 35 s.
  Ruff checked 963 files and mypy checked 144 source files.
  Pytest reported 9,663 passed, one skip, 98 warnings and 92%
  production statement coverage. A separate run of
  `tests/test_execution.py::test_linux_address_space_limit` confirmed
  the Linux-only skip on macOS. The web build passed with the existing
  565.84 kB comparison chunk warning. Dashboard behavior was unchanged,
  so the browser suite was not repeated.
* The patch with prerequisites passed `git apply --check` in the
  worktrees at `7e1aee6` and `f753751`. The trace and examples loaded
  480 CodeImpact source files. The patch supplies 17 of them. The
  remaining 463 matched both worktrees byte for byte. These were
  read-only comparisons. Neither worktree received the patch.
* In a separate local audit, changing each scalar in the withheld
  record and reissuing the runner links produced 133 rejections
  (66 per revision and the shared status). All six substitutions
  of another test and its own request failed verification. In 256
  generated sequences with two fields, two further writes and one
  read, the expected value at the call matched every result. There
  were 128 exposed instances and 128 conditional scalar calls.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  reproduced the previous outputs byte for byte.
  `.venv/bin/python -m scripts.review_horizon --require-safe` again
  exited 1 with the same vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md)
  and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  still apply.

### Reproduce the external review

Only the last command requires the saved Meridian report.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_external_activation --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_external_activation --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_external_activation --measure
```

Repeating each command with `PYTHONHASHSEED=73` and `--reverse`
produced byte-identical standard output. The earlier startup fixes also
left all three outputs unchanged. CPU covers proposal and verification,
including fixture and runner checks, with allocation tracing enabled.
Peak is the largest traced allocation peak for one pair. The historical
measurement covers the one pair with verified requests. It excludes
archive loading, the loader survey, earlier studies and serialization.
These figures do not establish cold latency or RSS compliance.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Trace | `d7eb22f52605766075d09234e4daf45c206e4b92875b89daa57d6832a81419c7` | 678.130 / 657.072 ms | 1,498,345 / 1,498,281 |
| Eight controls | `5b93c921252a1095a087bfff10b99cc7c4e48d0c42cd9aa7b1d2e15329aba48d` | 450.164 / 436.739 ms | 206,122 / 206,058 |
| Historical | `fb74958288ad3be6632326962531304fbfe954f81bec40ac03d5ecee70f26c86` | 744.961 / 713.877 ms | 1,473,778 / 1,473,778 |

## Fixture activation and operation evidence verification

The [activation walkthrough](FIXTURE_ACTIVATION.md) follows the
[previously verified file requests](FIXTURE_IDENTITY.md) to a changed
dictionary value. This is offline source analysis. No target project
was executed. The production analyzer, public schemas, dashboard and
historical orders stayed unchanged.

### Historical evidence

Removing the new `activation` section reproduced the complete previous
fixture comparison. Of 561 archived pairs, 559 remained eligible for
ordinary review, one had verified file requests only, and the two
`sockslib` owners still blocked `horizon_082`. All 132 prior runner
checks remained intact. The ordinary 559-pair order map retained
its [recorded digest](#layout-eligibility-and-module-identity-verification).

In [Prism 157](../datasets/prism-v1/screen/prism_157.json), the
conditional candidate is `tests/test_static_analysis.py::test_topic_relays`.
The other six tests remain unproved. With the reviewed ROS startup and
external-call assumptions, the first relay enters the container and
evaluates the following expression inside
`clingwrap/launch_builder.py::LaunchBuilder.topic_relay.create_node`.
The argument is evaluated before the call to `composable_node`.

| Revision | Fixture call | Nested call | First changed operand | Value read |
| --- | --- | --- | --- | --- |
| Base | `10:4–72` | `300:16–29` | `293:43–48` | `from_` bound to `"/input/camera"` |
| Head | `10:4–72` | `308:16–29` | `294:35–39` | `"in"` |

The runner evidence for the two commits has SHA-256
`c67bd308a028b8bd0248c46cf20184b63c0cb9d717f1fe923268363038d4bb30`.
The inherited Decision ledger in the other checkout still matched its
[receipt](#layout-eligibility-and-module-identity-verification). Its
graph records two possible calls to the closure on each side. The
selected sites agree with the second call in each list. Both method
and closure ranges matched the changed definitions. All 2,875 historical
ranks across 4,365 test records agreed through Fixture runner. The
comparison excluded experimental proof data in the other checkout.

The inherited queue for this case remains empty. The conditional
candidate coincides with the one draft affected test. The source
informed development and the external environment is unverified.
There is no measured ranking gain, generalization result or release
approval. The [roadmap criteria](BUILD_PLAN.md#next-decisions-after-horizon)
remain open.

### Activation checks

* The first regression reproduced unchanged fixture identities and
  stopped at the missing activation evaluator. After implementation,
  `.venv/bin/pytest --no-cov -x tests/test_fixture_activation.py`
  passed 114 tests. The wider run passed 822 tests across 14 files,
  including fixture identity, layout, call binding, field ownership,
  observation, runner and earlier analyzer controls.
* The first full run exposed a test isolation problem. During imports,
  the new graph guard temporarily replaced `build_index`. Two older
  replay tests kept an alias to the replacement and failed. The guard
  now intercepts index construction only during the activation review.
  Running the 114 activation tests and both affected formatter and
  guarded typing replays in one process passed all 116 tests. The
  analysis code and trace output were unchanged by this test fix.
* The final `make check` passed in 12 min 49 s at `4cb6425` with the
  preceding studies present. Ruff checked 958 files and mypy checked
  144 source files. Pytest reported 9,552 passed, one skip, 98 warnings
  and 92% production statement coverage. Running
  `.venv/bin/pytest --no-cov -rs tests/test_execution.py::test_linux_address_space_limit`
  confirmed the Linux-only skip on macOS. The web build passed with
  the existing 565.84 kB comparison chunk warning. The dashboard
  did not change, so the browser suite was not repeated.
  The patch including the preceding fixture identity, layout,
  runner and observation studies passed `git apply --check` in the
  worktrees at `7e1aee6` and `f753751`.
* Reissuing synthetic capture records after changing the constructor,
  tracker, export, property branch or context manager produced no
  activation claim. Restoring just the first operand moved the witness
  to `output_topic` in a control. Restoring both edited operands removed
  the claim even though surrounding code still differed.
* A separate local audit altered each scalar in the captured claim
  individually and issued new runner links to each altered claim.
  All 385 variants returned `unverified` (188 per side and nine shared).
  All six attempts to substitute another test and its own file
  identity for the activated test also failed verification.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  matched their previous outputs byte for byte. The strict
  `.venv/bin/python -m scripts.review_horizon --require-safe` again
  exited 1 with the same vetoes. The [Horizon restriction](../datasets/horizon-v1/REVIEW.md)
  and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  still apply.

### Reproduce activation evidence

The trace uses the sealed input. The examples use authored sources.
Only the full historical replay needs the saved Meridian report.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_fixture_activation --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_fixture_activation --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_fixture_activation --measure
```

Repeating each command with `PYTHONHASHSEED=73` and `--reverse` gave
byte-identical standard output. CPU covers activation proposal and
verification including their path and runner checks, with allocation
tracing enabled. Peak is the largest traced peak for one pair. The
historical time covers the one path case. It excludes archive loading,
the earlier layout and identity comparison, and serialization. Cold
latency and RSS gates remain open.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Trace | `f25c1888259a292e50b0ff4b0170507fd4679f0a5bbe5b055054c144b1770aec` | 703.684 / 690.191 ms | 2,278,746 / 2,278,682 |
| Six controls | `aeb236ab7cc89c1a00a5bf24810a974150a35e5179883dc6ebf208e868dccfd0` | 262.127 / 257.031 ms | 195,783 / 195,759 |
| Historical | `e6ef84709d8ec3315e073712b6ece68f3ff5ac427bb2e30241f92260eec18aad` | 864.752 / 775.221 ms | 2,256,635 / 2,256,635 |

## Path-loaded files and fixture identity verification

The [walkthrough](FIXTURE_IDENTITY.md) reconstructs file requests for
the layout that the [ordinary check](LAYOUT_ELIGIBILITY.md) could not
represent. This is a separate offline result. Analyzed sources stayed
inert and the production graph, schemas and rankings were unchanged.

| Historical source pairs | Count | What was verified |
| --- | ---: | --- |
| Ordinary layout | 559 | Same 2,849 Meridian entries and 132 runner checks |
| File requests only | 1 | Seven test requests and eight file definitions on each side of `prism_157` |
| Incompatible | 1 | Both `sockslib` owners on both sides of `horizon_082` |

For [Prism 157](../datasets/prism-v1/screen/prism_157.json), both
revision checks bound the Python sources and configuration to commits
`2225b43eaeafad4fb26d7bc309bfd3f840233335` and
`6312442cee698b5c790aba698fe2fafff5da0271`. The seven tests share one
spec name and request seven distinct files. Neither revision has a
direct request for `include_target.launch.py`. The two source maps
remain separate even though these request targets are unchanged.

The saved Meridian order for that pair was empty. It still omits the
draft affected `test_topic_relays` and six draft unaffected tests.
The new evidence stops at the requested entry. It leaves the operation
inside the fixture, the historical miss and any ranking decision open.
The original 560-pair order map and the 559 ordinary orders retain the
[prior digests](#layout-eligibility-and-module-identity-verification).

### Source controls and compatibility

* The first archived regression reproduced the old rejection and
  stopped at the missing producer. After implementation,
  `.venv/bin/pytest --no-cov -x tests/test_fixture_identity.py` passed
  202 tests. Adding the preceding layout study and its nine related
  test files passed 640 tests. The controls include renamed helpers,
  moved files, repeated load names, missing owners, import conflicts,
  competing objects, stale receipts and resource limits.
* `make check` passed in 28 minutes at `4cb6425` with the prior
  studies present. Ruff checked 953 files and mypy checked 144 source
  files. Pytest reported 9,438 passed, one skip, 120 warnings and 92%
  production statement coverage. Running
  `.venv/bin/pytest --no-cov -rs tests/test_execution.py::test_linux_address_space_limit`
  confirmed the Linux-only skip on macOS. The web build passed with
  the existing 565.84 kB comparison chunk warning. Dashboard behavior
  stayed unchanged, so the browser suite was not repeated.
* A separate local audit replaced each of the seven filename literals
  with each of the eight captured leaves, one at a time in each
  revision. The 14 self-replacements preserved the original result.
  The other 98 rejected stale evidence and each changed exactly one
  request after reconstruction. Altering each scalar in the two
  fixture records individually gave 294 `unverified` results.
* The other checkout's inherited Decision ledger matched its
  [previously checked receipt](#layout-eligibility-and-module-identity-verification).
  The comparison used the capture's case ID as its display label for
  the parent input hash. Both commits, both trees, all seven test IDs,
  14 helper call sites and eight entry definitions per side agreed.
  All 2,875 historical ranks across 4,365 test records matched through
  Fixture runner. Optional later proof data was excluded.
  The patch with the preceding observation, runner and layout studies
  passed `git apply --check` in the worktrees at `7e1aee6` and `f753751`.
* `make review-atlas`, `make review-horizon` and
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  reproduced the preceding outputs byte for byte.
  `.venv/bin/python -m scripts.review_horizon --require-safe` again
  exited 1 with the same six vetoes. The [Horizon release restriction](../datasets/horizon-v1/REVIEW.md)
  and [Meridian timing failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
  remain in force.

### Reproduction

Run these commands from the project root. The third needs the saved
Meridian report and the historical source archives.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_fixture_identity --trace --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_fixture_identity --examples --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_fixture_identity --measure
```

Repeating each command with `PYTHONHASHSEED=73` and `--reverse` gave
byte-identical standard output. CPU time covers the layout and fixture
proposal and verification under allocation tracing. Peak is the largest
traced peak for one pair. Both exclude the archive, provenance checks,
comparison join and serialization. These observations do not establish
cold latency or RSS compliance.

| Output | SHA-256 | CPU, forward / reverse | Peak bytes, forward / reverse |
| --- | --- | --- | --- |
| Trace | `3486a6bb6cb075d5689898b9b88099b593667d6dd39bae1b01cd5c8f4c401803` | 347.102 / 348.925 ms | 1,458,080 / 1,458,016 |
| Seven controls | `49d49e5c08b4d897c355f074bc7195c51c9d72acaa2b5d6ad751f4399405cb84` | 86.631 / 82.846 ms | 103,979 / 104,035 |
| 561 historical pairs | `45e30bded371b825651929b7fdc1200d8718113c2266d6af4d330a629046a3ac` | 2,049.095 / 1,967.313 ms | 1,453,902 / 1,453,902 |

## Layout eligibility and module identity verification

The [layout study](LAYOUT_ELIGIBILITY.md) checks the source inventory
before graph construction. It treats unavailable analysis separately
from an eligible result with no recommendations. The historical
comparison is read-only. No analyzed project was executed.

* `make review-atlas` and `make review-horizon` reproduced the original
  collision and six Horizon probes. Both commands exited 0.
  `.venv/bin/python -m scripts.review_horizon --require-safe` exited 1
  with the historical rejection. The earlier controls passed with
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`.
* The three first regressions confirmed that the shipped index emits
  a resolved call through a plain parent, a package split across source
  roots and a dotted filename. The earlier duplicate check accepted
  each layout. All three tests stopped at the missing preflight.
  After implementation,
  `.venv/bin/pytest --no-cov tests/test_layout_eligibility.py -x`
  passed 88 tests. The same file with `tests/test_analyzer.py`,
  `tests/test_runner_evidence.py`, `tests/test_source_observation.py`,
  `tests/test_package_safety.py`, `tests/test_horizon_receipts.py`,
  `tests/test_prism_safety.py`, `tests/test_prism_study.py`,
  `tests/test_meridian_receipts.py` and `tests/test_constructor_flow.py`
  passed 438 tests.
* `make check` passed in 38 min 35 s at `4cb6425` with the earlier
  field, call, observation and runner work present. Ruff checked 948
  files and mypy checked 144 source files. Pytest reported 9,236
  passed, one skip, 120 warnings and 92% production statement coverage.
  `.venv/bin/pytest --no-cov -rs tests/test_execution.py::test_linux_address_space_limit`
  confirmed Linux-only address space enforcement. The web build passed
  with the existing 565.84 kB comparison chunk warning. All four new
  Python files matched their pre-run hashes. The dashboard was unchanged
  and browser tests were outside this check.
* A separate local audit compared the independent key calculation
  to the shipped mapping for 4,820 paths. With random seed 7503 it
  sampled 2,000 layouts of one to 23 paths, reversing insertion order
  for the second revision. The passes agreed on 294 eligible and
  1,706 incompatible layouts. These are synthetic controls.
* Across 561 archived pairs, a second audit swapped a side, omitted a
  side, removed an owner, erased a conflict or supplied a success flag,
  and changed the source text. It applied these five changes separately
  in each revision. All 5,610 rechecks returned `unverified` with no
  report. Replaying the intact records reproduced every inventory hash.

The two revisions together contained 7,915 file occurrences. The
inventory recorded 6,304 module keys, 1,561 package entries, 16 root
initializers and 34 path-only entries. These are file counts before
eligibility. Seven admitted pairs acquired a total of 21 new module
keys. Owner moves and deletions were exercised on authored controls.

| Comparison | Supported pairs | Entries | Unavailable |
| --- | ---: | ---: | --- |
| Sealed Meridian combined | 560 | 2,849 | `horizon_082` |
| Layout check over Meridian | 559 | 2,849 | `horizon_082`, `prism_157` |
| Through Fixture runner, same 559 pairs | 559 | 2,875 | `horizon_082`, `prism_157` |

The [duplicate sockslib owners](../datasets/horizon-v1/INTERRUPTION.md#denominators-and-sensitivity)
and all 12 original labels were preserved separately. On each side of
[prism_157](../datasets/prism-v1/screen/prism_157.json#L44), eight
`.launch.py` fixture names would become ordinary dotted keys without
the corresponding directories. Its earlier order was empty for seven
unchanged tests, one draft affected and six draft unaffected. Removing
that pair from the comparable set costs coverage. It cannot count as
a correct rejection, recovered miss or accuracy improvement.

All 132 checks from the runner study still passed. The eligible order
map has SHA-256
`b21be8e36bed62b554fc9a97e3f7ef098e3e1eec606d985e908f88c33d401ba6`.
An independent compatibility check matched the Case owner, Constructor
flow, Logging delivery and Fixture runner reports to their receipts at
`7e1aee6`. All 26 later additions were on admitted pairs. Reconstructing
the eligible orders after each step gave 2,849, 2,858, 2,868 and 2,875
entries. The last eligible map has SHA-256
`0950a3d2064203f058c44fda27a057cab7f4f37fee22b59a8c3de84a7e301c36`.
The historical 560-pair map retained its earlier digest.
The layout patch with the preceding source observation and runner
studies passed `git apply --check` in both newer worktrees at
`7e1aee6` and `f753751`.

The other checkout's local Decision ledger recorded the same Fixture
runner order. Its inherited portion matched its local receipt with
SHA-256 `50b53914e0ecf51fb59307bdbdc0a355b051ce2b5e31baddd997055dd62addb8`.
Reading the final rank changes across 4,365 test records reproduced
all 2,875 ranks in the historical 560-pair map. Both lists of competing
`sockslib` owners also matched. This check excludes the ledger's
optional new proof data and makes no claim about ongoing experiments.

The examples need only the development environment. The full replay
also needs the saved Meridian report and source captures.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_layout_eligibility --examples --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_layout_eligibility --examples --measure --reverse
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_layout_eligibility --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_layout_eligibility --measure --reverse
```

Both comparisons produced byte-identical standard output. CPU is
summed over layout proposal and verification with tracing active.
The peak is the largest traced allocation peak for one pair. These
measurements exclude graph construction, runner checks, archive loading
and serialization. Full cold timing and RSS gates remain open.

| Output | SHA-256 | CPU, forward / reverse | Peak traced bytes, forward / reverse |
| --- | --- | --- | --- |
| Seven examples | `956e29ad81ad915c8b833522551f76d664fc5aa6409eeb314b0d58acf67ff96e` | 7.346 / 10.808 ms | 7,008 / 7,128 |
| Historical | `a73a75c258bee4021fbd7a1b8b727377eb53f9a837cc39d66fad88764c99a87e` | 2,305.062 / 1,983.484 ms | 580,556 / 580,556 |

## Runner evidence and revision verification

The [runner study](RUNNER_EVIDENCE.md) rechecks the original base and
head identities for decisions that changed membership between Safe
runner and Meridian combined. All analyzed source remained inert.

* `make review-atlas` and `make review-horizon` reproduced the collision
  and six Horizon probes. Both exited 0. The stricter
  `.venv/bin/python -m scripts.review_horizon --require-safe` exited 1
  with the historical rejection. The inherited checks passed with
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`.
* Two regressions first reproduced the inherited callable addition with
  null records and the observation check's acceptance of a replacement
  commit with the original tree. Both stopped at the missing evaluator.
  After implementation,
  `.venv/bin/pytest --no-cov tests/test_runner_evidence.py -x` passed
  93 tests. A wider run including the five preceding studies, Prism
  safety and effects, Horizon review, Meridian receipts, Constructor
  flow and Case owner passed 561 tests.
* `make check` passed in 42 min 25 s at `4cb6425` with the preceding
  field, call and observation changes present. Ruff checked 944 files
  and mypy checked 144 source files. Pytest reported 9,148 passed,
  one skip, 120 warnings and 92% production statement coverage.
  `.venv/bin/pytest --no-cov -rs tests/test_execution.py::test_linux_address_space_limit`
  confirmed Linux-only address space enforcement. The web build passed
  with the existing 565.84 kB comparison chunk warning. All four new
  Python files matched their pre-run hashes. Dashboard behavior was
  unchanged and the browser suites were outside this check.
* The initial replay gave Atlas the comparison orders appended by
  [its evaluation adapter](../scripts/atlas_study.py#L24). The engine
  rejected the record. Replaying its original fields and all of its own
  orders passed cold verification. The saved reports were unchanged.
* All 132 surviving changes in 24 pairs kept their earlier decisions.
  The two sides together supplied 48 commits with 56 parent entries,
  21 opaque signature headers, 418 ordinary Python files, 10
  `conftest.py` files, 44 configuration files and 42 other supplemental
  files. File counts include each captured occurrence in each revision.
  The other 536 supported orders came from the authenticated parent.
  All 2,849 entries across 560 supported cases retained their order.
  The duplicate layout in `horizon_082` remains unscorable.

| Originating decisions | Additions | Exclusions | Source pairs |
| --- | ---: | ---: | --- |
| Atlas | 40 | 9 | `life_feed`, `life_fields`, `life_hashing`, `safe_encode`, `safe_register` |
| Horizon | 28 | 16 | `atlas_freezer`, `atlas_inject`, `atlas_keys`, `atlas_limits`, `atlas_loaders`, `atlas_processor`, `atlas_template`, `tomli_io`, `tomli_load` |
| Prism | 19 | 6 | `horizon_005`, `horizon_007`, `horizon_034`, `horizon_088`, `horizon_297`, `horizon_333` |
| Meridian | 11 | 3 | `prism_008`, `prism_072`, `prism_145`, `prism_277` |

An additional local audit independently removed each of the 132 links
between a test and the shared evidence. Each removal affected only that
decision. For each pair and each revision, a second audit substituted
a null record, swapped in the opposite identity or removed a header
event, one at a time. Across 144 damaged pairs these repeated trials
restored 204 exclusions and withheld 588 additions. Each recovered the
original Safe runner order and evidence categories.

All 36 distinct decisions in the five earlier safety studies were
covered. The saved Case owner, Constructor flow, Logging delivery and
Fixture runner reports matched the receipts at `7e1aee6`. The four Case
owner checks in `horizon_034` overlap this audit. Reconstructing the
orders through Fixture runner preserved all 2,875 entries with SHA-256
`5ae17272355a2f43347360d6a123e99acaaac5616b7072fb13c3694f12da6aa9`.

A separate local compatibility check matched the versioned base and
head identities of all 26 later additions against their captures.
It then used the same inputs with the runner checker. This covered
nine constructor calls in `meridian_346`, five logging claims each in
`meridian_300` and `meridian_351`, and seven fixture claims in
`meridian_271`. Each addition survived with complete evidence. Removing
either side withheld the corresponding additions in all 52 checks.
These results concern compatibility. They add no accuracy observation.
The newer worktrees at `7e1aee6` and `f753751` already contained field
ownership and call binding. A patch containing this phase and the
preceding source observation study passed `git apply --check` in both.

The examples use the development environment. The historical runs also
need the saved Meridian report and source captures.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_runner_evidence --examples --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_runner_evidence --examples --measure --reverse
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_runner_evidence --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_runner_evidence --measure --reverse
```

Both pairs produced byte-identical standard output. The table sums CPU
for preparing and checking the new evidence with allocation tracing
active. The peak is the largest traced peak across input pairs.
Report loading, earlier verification and serialization are excluded.
These observations cannot settle the full cold timing or RSS gates.

| Output | SHA-256 | CPU, forward / reverse | Peak traced bytes, forward / reverse |
| --- | --- | --- | --- |
| Six examples | `5bf788215bbb73450e43d61f30449c3912933763fcd3d32ef65cda1318c4bc95` | 32.555 / 34.654 ms | 22,581 / 22,581 |
| Historical | `d7f7c2f3dd175097d9562723037be9face25bf997cb682f805948a556159f509` | 1,345.837 / 1,352.045 ms | 1,927,615 / 1,927,615 |

## Indirect source inspection and observation tracking

The [source observation study](SOURCE_OBSERVATION.md) checks whether
the source behind a captured exception could invalidate an exclusion
for a postponed annotation. The candidate is offline. All analyzed
snapshots remained inert.

* `make review-atlas` and `make review-horizon` reproduced the original
  collision and six probes. Both commands exited 0. The stricter
  `.venv/bin/python -m scripts.review_horizon --require-safe` exited 1
  with the historical release rejection. The inherited controls passed
  with `make verify-horizon-binding verify-prism-safety verify-meridian-safety`.
* The first regression confirmed that Horizon, Prism, Meridian and the
  field check still excluded the test reading the edited file. It stopped
  at the missing evaluator. After implementation,
  `.venv/bin/pytest --no-cov tests/test_source_observation.py -x`
  passed 57 tests. The same file with `tests/test_call_binding.py`,
  `tests/test_field_ownership.py`, `tests/test_private_names.py`,
  `tests/test_package_safety.py`, `tests/test_constructor_flow.py`,
  `tests/test_case_owner.py`, `tests/test_horizon_annotations.py`,
  `tests/test_horizon_review.py`, `tests/test_prism_effects.py` and
  `tests/test_meridian_ownership.py` passed 527 tests.
* `make check` passed at `4cb6425` in 20 min 50 s with the earlier field
  and call changes present. Ruff checked 940 files and mypy checked 144
  source files. Pytest reported 9,055 passed, one skip, 98 warnings and
  92% production statement coverage. Repeating the skip with
  `.venv/bin/pytest --no-cov -rs tests/test_execution.py::test_linux_address_space_limit`
  confirmed Linux-only address space enforcement. The web build passed
  with the existing 565.84 kB comparison chunk warning. All four new
  Python files matched their pre-run hashes. Dashboard behavior was
  unchanged and the browser suites were outside this check.
* A separate two-file local control exercised installed pytest 9.2.0
  with an authored helper raising each supported exception. The first
  marker also occurred in the caller's assertion. Splitting the caller's
  literal distinguished the files. In all three cases the traceback
  contained two frames. Indices 0 and −2 selected the caller, while 1
  and −1 selected the helper. No analyzed repository was run.
* An additional local audit inserted assignments to identifiers such
  as `étape0` at every subset of seven positions in the source expression
  and three positions in the message expression. For each exception
  type this gave 128 variants per frame index and eight for the message.
  Of 1,560 authored inputs, all 768 helper reads restored the test.
  The 768 caller reads and 24 message checks kept the exclusion.
  On both revisions the recorded byte spans selected the expected
  identifiers, frame indices and attribute names.
* Two historical input pairs were revalidated. All 13 parser exclusions
  and the one writer exclusion kept their earlier decisions. Each of the 14
  isolated replays matched the batched result. A separate local audit
  removed a file reader, changed a message binding or removed an
  observation site, and substituted the other commit ID. Each of the
  three alterations was tried independently on each side of every
  withdrawal. All 84 restored only the intended recommendation with
  its original conservative category and relative order.
* The other 558 supported orders passed through from the authenticated
  Meridian report. All 2,849 entries across 560 cases retained their
  order. The duplicate layout in `horizon_082` remains unscorable.
  Thirteen checks overlap the field study. The four earlier safety
  reports agreed on the original order digest.
* The saved Case owner, Constructor flow, Logging delivery and Fixture
  runner reports matched the receipts in the newer checkout at
  `7e1aee6`. Their separate claims were disjoint from the 14 checks.
  Reconstructing the order after each step gave 2,849, 2,858, 2,868
  and 2,875 entries respectively, with no duplicates within a case.
  The final order map had SHA-256
  `5ae17272355a2f43347360d6a123e99acaaac5616b7072fb13c3694f12da6aa9`.
  These are compatibility checks. The observation pass claims no
  accuracy gain or change to those orders.
  The isolated six-file patch passed `git apply --check` at both
  `7e1aee6` and the Fixture runner integration commit `f753751`.

The examples need only the development environment. The historical
commands also need the saved Meridian report and source captures.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_source_observation --examples --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_source_observation --examples --measure --reverse
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_source_observation --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_source_observation --measure --reverse
```

The initial pair of historical runs straddled the addition of the
`messages` evidence field. The other fields matched. Repeating both
orders on the final code produced byte-identical standard output for
each comparison. The historical output also matched the version that
recomputed the same source inventory for every withdrawal.

The observations below sum CPU for candidate proposal and checking
with allocation tracing active. The peak is the largest traced
allocation peak across input pairs. These numbers exclude parent
validation, report loading and serialization. They cannot settle
the full cold timing or process memory gates.

| Output | SHA-256 | CPU, forward / reverse | Peak traced bytes, forward / reverse |
| --- | --- | --- | --- |
| Three examples | `343d634231301fdefd360e0af95e058b20f6060f0d712da735f8d64f01b1122a` | 53.539 / 59.103 ms | 143,395 / 143,342 |
| Historical | `d2eebe9a71bc5699b9ab89bd9dcdeb1b227e533ee74745d8cae894c5287f4514` | 3,160.575 / 2,946.366 ms | 6,337,841 / 6,324,376 |

## Call binding and first rejection

The [call study](CALL_BINDING.md) checks where a registration parameter
came from and which argument prevented entry into a dispatcher. The
candidate stays offline. All source snapshots were read as data.

* `make review-atlas` and `make review-horizon` reproduced the original
  collision and six Horizon probes. Both commands exited 0. The strict
  `.venv/bin/python -m scripts.review_horizon --require-safe` exited 1
  with the historical rejection. The inherited controls passed with
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`.
* The first regression confirmed the earlier false addition through
  an unpacked string and stopped at the missing evaluator. After the
  implementation, `.venv/bin/pytest --no-cov tests/test_call_binding.py -x`
  passed 49 tests. The same file with `tests/test_field_ownership.py`,
  `tests/test_private_names.py`, `tests/test_package_safety.py`,
  `tests/test_constructor_flow.py`, `tests/test_case_owner.py`,
  `tests/test_horizon_flow.py`, `tests/test_horizon_cuts.py` and
  `tests/test_horizon_review.py` passed 386 tests.
* `make check` passed at `4cb6425` with the field and call work present
  in 42 min 40 s. Ruff checked 936 files and mypy checked 144 source
  files. Pytest reported 8,998 passed, one skip, 98 warnings and 92%
  production statement coverage. Repeating the skipped test with
  `-rs` confirmed Linux-only address space enforcement. The web build
  passed with the existing 565.84 kB comparison chunk warning.
  The four new Python files matched their pre-run hashes. No dashboard
  behavior changed, so the browser suites were outside this check.
* An additional local check used a fixed, authored CPython 3.12.0
  function `probe(a, b=90, *, c, d=91)` returning its four inputs.
  For zero through four positional integers, it tried every ordered
  subset of `a, b, c, d, unknown` as keywords with distinct integer
  values. The two static passes agreed with all 1,630 outcomes. The
  function returned 52 tuples. The remaining calls had 797 duplicate
  values, 737 unexpected keywords, 10 excess positional inputs and
  34 missing-parameter errors. This checks a single signature.
* Six decisions in two source pairs survived revalidation. The other
  558 orders were carried through from the authenticated Meridian report.
  All 2,849 entries across 560 supported cases retained their order.
  The duplicate layout in `horizon_082` remains unscorable. An additional
  local audit removed each call, changed a binding or rejection, and
  displaced an input span, one at a time, on both revisions. All 42
  mutations affected only the intended decision. Twelve restored resolved
  paths with their original rank relative to survivors and 30 withheld
  additions.
* The Case owner and Constructor flow reports matched their receipts.
  Their claims are disjoint from these checks. Adding the nine constructor
  paths gives 2,858 entries. The separate Logging delivery report matched
  its receipt at `2ad236d` and retained those orders. Including its ten
  additions gives 2,868 entries without a duplicate within any case.
  The SHA-256 of that combined order map is
  `b84077e76e38cf345e8d3fb2cefb0a555bb5799de818900b2b07fa1164fa8057`.
* The separate in-progress Fixture runner report matched its local
  receipt (`910188cfda7c1c1c67e373d39a24671f28519377b5aea832eff9555161ec5806`)
  and named that Logging delivery report as its parent. Its seven
  additions in `meridian_271` were disjoint from the six checks here.
  Appending them reproduced all 560 reported orders and 2,875 entries.
  These counts check compatibility and give no new accuracy result.
  The isolated patch passed `git apply --check` in the two newer
  worktrees based on `2ad236d`, which already include field ownership.

The five examples need only the development environment. The historical
commands also require the existing Meridian report and source captures.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_call_binding --examples --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_call_binding --examples --measure --reverse
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_call_binding --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_call_binding --measure --reverse
```

Both pairs produced byte-identical standard output. The following local
observations cover only proposal and verification with allocation tracing
active. CPU is summed across pairs and the peak is the largest traced
allocation peak. Report loading, earlier validation and serialization
are excluded. The full cold and process memory gates remain open.

| Output | SHA-256 | CPU, forward / reverse | Peak traced bytes, forward / reverse |
| --- | --- | --- | --- |
| Five examples | `a7725a370805e85e06a4eefb759c649ab4aea610c6c46fe31bb82f9ddfed7454` | 146.970 / 154.730 ms | 275,420 / 275,161 |
| Historical | `998708af8a0123e1581e9c53ee09ae3e048cfc7ee88aae4773048be5ca43f1cd` | 893.892 / 807.363 ms | 903,894 / 905,482 |

## Field ownership and assignment tracking

The [field study](FIELD_OWNERSHIP.md) checks which object owns the
maps read during registration and whether a constructor assignment
could shadow a method on a derived instance. It follows the existing
package and private-name checks. All work stays offline.

* `make review-atlas` and `make review-horizon` passed. The strict
  `.venv/bin/python -m scripts.review_horizon --require-safe` exited 1
  with the historical veto. The inherited checks passed with
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`.
  The original collision and six Horizon probes retained their expected
  outcomes in both input orders.
* The first test confirmed the incorrect path through both earlier
  safety layers and failed on the missing new evaluator. The subsequent
  `.venv/bin/pytest --no-cov tests/test_field_ownership.py -x` passed
  19 tests. Running that file with `tests/test_private_names.py`,
  `tests/test_package_safety.py`, `tests/test_constructor_flow.py`,
  `tests/test_case_owner.py`, `tests/test_meridian_ownership.py` and
  `tests/test_horizon_review.py` passed 317 tests.
* The shared-workspace `make check` at `4cb6425` with the field study
  present passed in 23 min 42 s. Ruff checked 932 files and mypy checked
  144 source files. Pytest reported 8,949 passed, one skip, 98 warnings
  and 92% production statement coverage. The web build passed with a
  chunk-size warning. The four new Python files matched their pre-run
  hashes. The study did not change dashboard behavior.
* The authenticated Meridian report has 560 supported cases and 2,849
  ordered entries. Two input pairs were revalidated from source.
  All four `atlas_inject` registration additions and 13 `tomli_load`
  exclusions survived. The other 558 orders pass through unchanged.
  The duplicate layout in `horizon_082` remains unscorable.
* The Case owner and Constructor flow reports matched their receipts.
  Their reviewed claims are disjoint from these 17 checks. The four
  registrations also appear in both earlier safety reports. Appending
  the nine existing constructor additions to the retained orders still
  gives 2,858 entries with no duplicates within a case. The SHA-256
  digest of the combined order map is
  `e42ffbba6d6e9416585c06b0a085e5296fc5ff293e359afe6783c55c233e8aad`.

The examples use authored snapshots. The historical commands require
the existing Meridian report and source captures.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_field_ownership --examples --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_field_ownership --examples --reverse --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_field_ownership --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_field_ownership --measure --reverse
```

Both comparisons produced byte-identical standard output across input
orders. Each observation sums CPU spent proposing and checking the
new evidence with allocation tracing active. The peak is the largest
traced allocation peak across input pairs. These measurements exclude
initial parent validation, report loading and serialization. The
full cold timing, process RSS and transfer gates remain outstanding.

| Output | SHA-256 | Candidate CPU, forward / reverse | Peak traced bytes, forward / reverse |
| --- | --- | --- | --- |
| Two examples | `1e89ef766bf0ce375a4bd2186f55ba0744aa18c8141326027a77940fc04c82e7` | 125.857 / 141.887 ms | 270,906 / 270,316 |
| Historical | `e5e274d639e173fdfdc75ef5db2deb38df41c3d6cb058b317f5e37bb50d2643e` | 29,579.107 / 21,852.668 ms | 6,101,601 / 6,382,648 |

## Private name safety

The [offline study](PRIVATE_NAMES.md) adds a private parameter check
after the package review and an independent reconstruction of Horizon's
private-local example. The original Atlas collision and six Horizon
controls retained their expected outcomes in both file orders.
`make review-atlas` and `make review-horizon` passed.
`.venv/bin/python -m scripts.review_horizon --require-safe` exited 1
with the expected release veto. The inherited checks passed with
`make verify-horizon-binding verify-prism-safety verify-meridian-safety`.

* The first test reproduced the unsupported keyword path through the
  package check, then failed at the missing new module.
  `.venv/bin/pytest --no-cov tests/test_private_names.py -x` later
  passed all 20 tests. Running the same file alongside
  `tests/test_package_safety.py`, `tests/test_case_owner.py`,
  `tests/test_constructor_flow.py` and `tests/test_horizon_review.py`
  passed 230 tests in the shared workspace.
* `make check` passed in the shared workspace at `8de160f` with both
  studies present and a separate coverage file. Ruff checked 928 files
  and mypy checked 144 source files. Pytest reported 8,930 passed, one
  skip, 98 warnings and 92% production statement coverage. The web
  build passed with a chunk-size warning. Total elapsed time was
  22 min 56 s. The four new Python files matched their pre-run hashes.
* The Meridian parent report and three affected source pairs were
  authenticated. The 11 surviving decorator additions and two
  `atlas_keys` exclusions retained their decisions. The other 557
  orders came from the parent. All 2,849 combined entries and their
  order were unchanged. The duplicate layout in `horizon_082` remains
  separate.
* A local compatibility check verified the Case owner and Constructor
  flow report receipts and matched their retained orders against the
  Meridian order digest. Their claims did not intersect the 13 name
  checks. Appending the nine existing `meridian_346` constructor
  additions produced 2,858 entries with no duplicates within a case.
  This is a comparison of the two workstreams. The nine additions
  belong to the constructor study.

The example pair of commands uses authored data. The historical
commands require the existing Meridian materialization and source
captures.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_private_names --examples --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_private_names --examples --reverse --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_private_names --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_private_names --reverse --measure
```

Both pairs produced byte-identical standard output across file orders.

| Output | SHA-256 | Candidate CPU, forward / reverse | Peak traced bytes, forward / reverse |
| --- | --- | --- | --- |
| Three controls | `c3ffa5a6baa6c8dd8571df5a07bb2c8598fdcf43b636192a193a201ac27b9a81` | 69.300 / 73.316 ms | 96,806 / 96,812 |
| Historical | `b477558757c8faaaa6976ed7bba92b6a2a7b335f730a2e611ef79252b0ab4b40` | 2,408.112 / 2,401.190 ms | 1,352,338 / 1,351,629 |

Each observation covers only the added inference and verification
with allocation tracing enabled. The totals exclude parent validation
and serialization. The highest traced allocation peak across the input
pairs is distinct from process RSS. These observations provide no cold
release trial or prospective accuracy estimate.

## Package import safety

The [offline comparison and probe matrix](PACKAGE_SAFETY.md) extend
roadmap 85 with a class-body import in a nested package initializer.
Both original passes accepted a stale constructor. The candidate
withholds that addition and preserves the deferred control. Production
code, report schemas, measured labels and frozen policies are unchanged.

* `make review-atlas` and `make review-horizon` reproduced the collision
  and six safety probes. `.venv/bin/python -m scripts.review_horizon --require-safe`
  exited 1 as expected with the historical release veto.
  `make verify-horizon-binding verify-prism-safety verify-meridian-safety`
  passed, including both input orders for the inherited controls.
* The first new test reproduced the accepted path and failed on the
  missing candidate module. The final focused run of
  `.venv/bin/pytest --no-cov tests/test_package_safety.py tests/test_horizon_review.py tests/test_case_owner.py`
  passed 117 tests, including 24 for the new study.
* The initial shared-workspace `make check` stopped on four Ruff errors
  in the concurrently edited `tests/test_constructor_flow.py`. The
  isolated `make check` used the tracked files at `8de160f` plus only the
  three new scripts and their test module, with the installed Python
  environment and web dependencies. It passed in 34 min 30 s with
  8,817 tests passed, one skip, 98 warnings and 92% production statement
  coverage. The web build passed with a chunk-size warning. All four
  Python files matched the workspace byte for byte after the run.
* After the concurrent updates, the shared-workspace run of
  `.venv/bin/pytest --no-cov tests/test_package_safety.py tests/test_constructor_flow.py tests/test_case_owner.py`
  passed 191 tests. The constructor study's candidate sets for
  `atlas_inject`, `atlas_processor` and `life_hashing` contained two,
  nine and zero tests respectively. None overlapped the 20 checks here.
  `make check-static` also passed in the shared workspace.

To replay, use the existing pinned Meridian report and source captures.
Only the two example commands work without those historical inputs.

```sh
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_package_safety --examples --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_package_safety --examples --reverse --measure
PYTHONHASHSEED=11 .venv/bin/python -m scripts.evaluate_package_safety --measure
PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_package_safety --reverse --measure
```

The two example outputs matched byte for byte, as did the two
historical outputs. The checked parent has 560 supported cases and
2,849 combined order entries. The three source replays preserve all
11 callable additions and nine package exclusions. Other orders pass
through unchanged. The unsupported layout in `horizon_082` stays separate.

| Standard output | SHA-256 in both directions | Candidate CPU, forward / reverse | Peak traced bytes, forward / reverse |
| --- | --- | --- | --- |
| Examples | `e74a1ca94a6eae279213f975e285b325edf2632ec4e9ba5e5c9551ef8f2fd97a` | 47.059 / 47.807 ms | 145,651 / 145,702 |
| Historical | `76f7cfa4d574e4faf1f5f36aafe88f49b79b0e217a33334b245e4ae7b913bd3e` | 3,923.624 / 2,667.697 ms | 1,997,634 / 1,998,348 |

These single observations sum process CPU for the added checks with
`tracemalloc` active and take the highest traced allocation peak across
the input pairs. They exclude report loading, parent verification and
serialization. They cannot establish cold latency, process RSS, transfer
or release eligibility. The existing timing and integrity gates stand.

## Horizon v1 · milestones 82–84

**Selection remains offline.** The [Horizon study](../datasets/horizon-v1/README.md)
addresses a child-package collision, fixture and decorator delivery,
argument rejection and conditional pytest activation. It also adds a
local review workflow. The production analyzer, public report format,
stable IDs and ranking are unchanged.

### Preservation and first prospective result

The [starting inventory](../datasets/horizon-v1/baseline.json) records
1,239 file hashes, main at `64f5d03` and 160 pending Atlas paths.
During this work Atlas was committed as `b95e8bc` and merged through
[PR #179](https://github.com/danielpan01/CodeImpact/pull/179)
as `0a2680b`. Both commits have the same tree. The
[PR checks](https://github.com/danielpan01/CodeImpact/actions/runs/52144235827)
and [main run](https://github.com/danielpan01/CodeImpact/actions/runs/52153699337)
passed for Atlas. The Horizon results below come from local runs.
See [Quality checks](https://github.com/danielpan01/CodeImpact/actions/workflows/ci.yml)
for hosted results by commit.

* On all 483 earlier changes, unchanged TP/FP/FN were 1,141/665/85
  for Atlas and 1,148/649/78 for Horizon source. The corresponding
  conditional projections were 1,181/665/45 and 1,209/649/17. These are
  development results. The [16 withdrawals](../datasets/horizon-v1/WITHDRAWALS.md)
  and [28 additions](../datasets/horizon-v1/CHANGES.md) have bilateral
  evidence under stated assumptions.
* Of 26 independently drafted prospective source reviews, one project
  had an [unsupported layout](../datasets/horizon-v1/INTERRUPTION.md).
  Two agents reviewed every definition before prediction. Human review
  is pending. All 34 orders tied on the 25 common projects, with 87 TP,
  45 FP, 32 FN, 103 TN and three uncertain picks among 282 unchanged
  definitions. The [first observation](../datasets/horizon-v1/fresh-first.json)
  remains fixed. Review disagreements change absolute precision and recall.
  They do not change the absence of prospective gain.
* An [independent review](../datasets/horizon-v1/REVIEW.md) identified
  two invalid withdrawals and an unsupported positive on authored inputs.
  The separate release probe reproduces those false premises. The
  [component decisions](../datasets/horizon-v1/DECISIONS.md) distinguish
  this veto from reproducibility, historical protections and workflow readiness.

### Local software checks

`make check-fast` including Horizon passed 3,302 tests with six warnings,
then the authored and fixed-budget evaluations. `make check` passed
8,003 tests with one platform skip, 120 warnings and
92% production-package statement coverage, then built the web bundle.
The skipped address-space case passed on Linux ARM64. All 100 earlier
evaluation and audit targets and all ten Atlas targets passed.
`make verify-pilot` passed on the rebuilt application. Native browser
checks passed 538 tests in five profiles. All 32 visual comparisons
and 136 accessibility checks passed after fixing an obscured phone
action. [Fifty incomplete contrast checks](DASHBOARD_REVIEW.md#horizon-contrast-review)
remain for manual review. Python and TypeScript verified
11,076 Semantic, 3,632 Lifecycle, 2,898 Atlas and 3,048 Horizon
comparisons. See [the check ledger](../datasets/horizon-v1/CHECKS.md)
for commands, historical hashes and exact limitations,
[browser checks](DASHBOARD_REVIEW.md#horizon-review-guide) for the
visual and accessibility results and [the performance study](../datasets/horizon-v1/PERFORMANCE.md)
for cold analysis, validation costs and resource gates. Green software
checks do not authorize a recommendation change.

All eight Horizon reconstruction modes reproduced the seven analytical
pins. The worst cold median increases against 15 reference engines
were 22.257% for python-aioretry, 19.853% for Riprova and 1.153% for
Traitlets, with at most 4.234 MiB extra maximum RSS. The first trial
passed all resource checks. Riprova had only 0.256 ms of median headroom.
The lack of a strict fresh gain, zero replicated benefits and the
independent safety veto keep selection offline.

## Atlas v1 · local verification

**Decision — offline only.** [Atlas](../datasets/atlas-v1/README.md)
is a research projection. The read-only workspace consumes comparison
exports. Shipped recommendations, runtime behavior and public analysis
schemas remain unchanged.

### Starting tree and preservation

The [starting manifest](../datasets/atlas-v1/baseline.json) records
978 hashes at `849aef146bb73c9217dfca6099f2a693cc16e8dc` with 67 pending
Safe Runner paths. During the study the owner committed those changes as
`0b0a15906fd975197b67a560d1bf64a82ecb97e4` with updated validation notes.
The [branch](https://github.com/danielpan01/CodeImpact/actions/runs/52090671810)
and [PR](https://github.com/danielpan01/CodeImpact/actions/runs/52090696707)
workflows passed. The owner merged PR #178 to
`64f5d03a67880ad9e91424d2ad4c9a7b1e86e2dc` with the same tree.
The [main push](https://github.com/danielpan01/CodeImpact/actions/runs/52096142679)
also passed. These hosted results cover the predecessor. All Atlas
verification here is local.

The unchanged Safe Runner strata reproduce 1,094 TP, 621 FP, 33 FN,
931 TN and 396 uncertain selections on the first 454 cases, then
4 TP, 6 FP, 21 FN, 33 TN and one omitted uncertain definition on six
more. Treat all 460 as development. The [error inventory](../datasets/atlas-v1/INVENTORY.md)
contains 1,403 issue records, including budget-only findings.

### Outcomes

Unchanged and uncapped, the primary improved classified precision
from 63.65% to 63.99% with recall unchanged at 95.31%. F1 rose from
76.33% to 76.57%. All nine withdrawals are in one project. Four
additional driver scenarios recovered 40 affected definitions.
The conditional total is 1,138 of 1,152 affected and 618 unnecessary
picks. Neither arm lost protected selections on the recorded data.
The alternate ranking reduced affected counts at ten review points
across two cases. See [the exact movements](../datasets/atlas-v1/CHANGES.md),
[fixed budgets](../datasets/atlas-v1/BUDGETS.md) and
[ranking changes](../datasets/atlas-v1/RANKING.md).

A separate Codex reviewer used only source before inference. All 260
pinned bare mirror histories, 7,850 parent-pair decisions and 23 stored
captures replayed during acquisition. `make verify-atlas-source` checks
the stored records offline. It emitted 24 invalid-escape warnings parsing
upstream source. The general quota stopped one short, leaving 11 general
and 12 enriched projects. First invocation stopped during predecessor
analysis of the first case, before any Atlas prediction. The
[interruption](../datasets/atlas-v1/attempt-1/README.md) and original
manifest are retained. Only the cohort adapter changed before the
next exclusive recording.

All 25 arms tied on every new project. Of 185 unchanged definitions,
95 were selected including five uncertain. Precision was 43/90 (47.78%),
recall 43/74 (58.11%) and F1 52.44%. There were 59 true negatives,
31 misses and no unclassified definitions. The 47 unnecessary selections
include seven resolved paths. [Results](../datasets/atlas-v1/RESULTS.md)
include both cohorts and the effects of removing the largest contributors.
[Transfer analysis](../datasets/atlas-v1/TRANSFER.md) describes the eight
projects that received no unchanged recommendations. None of the draft
judgments represents an observed failure or independent human review.

Even perfect replay does not certify the withdrawal grammar. An
[authored import collision](../datasets/atlas-v1/REVIEW.md) defeats the
frozen verifier. The separate release check detects it and reports a
veto. The nine measured withdrawals lack that specific collision.

### Analytical receipts

The successful first recording used seed 11. A separate cold replay
with seed 73 and reversed input order reproduced the observation before
materializing the following digests.

| Object | SHA-256 |
| --- | --- |
| audit | `1d389a24f395abf89c8cc7f4ee95fc3349e3bcdcdca892cb603993c701bde577` |
| first | `c2ea361a030c5e5979d43ac38b359eea642da4f96fea0c2959af1ec69835d768` |
| freeze | `57b7ec1d113290562d29652f4d11a5e6fabb85c4113a2f4475634083eeaee7f0` |
| inventory | `c497a9bd1f0086cc5b5f008c13109926696459621ccd9e49b3ddd6e20e55943c` |
| matrix | `abdc121fd1babfe061fd94beca1904e8213deb7a5fc03c1ecf7f8130a21eb2a1` |
| report | `170764c102f71478579f1618080dc9975c355dbeb53adb9c0687b2ef74ad73d0` |
| summary | `834aa79d2dd5c9c4c01f660acf10fbd0c264c56eb6344ad0a55ae278ea6e5847` |

[Exact commands and artifact meanings](../datasets/atlas-v1/README.md#offline-replay) · [Release criteria](../datasets/atlas-v1/RELEASE.md)

### Local quality checks

* All [100 historical offline evaluation and audit targets](../datasets/lifecycle-flow-v1/CHECKS.md#historical-evaluation-targets)
  exited successfully, including the 22 real v6 profiles. Semantic,
  lifecycle and Safe Runner evaluations and audits also passed with
  their existing receipts. No previous discrepancies were erased.
* The first `make check-fast` passed 2,770 tests with four warnings
  in 1,109.35 s, followed by the authored and fixed-budget evaluations.
  More adversarial and audit tests were added during the study.
  `make test-atlas` passed 541 tests in 41.74 s. The same 541 passed
  in 13.26 s during the final integrated run after recording resources.
* The first integrated command stopped at Ruff after anchor insertion
  left an extra blank line after imports. After formatting,
  `make check` passed Ruff on 793 files, mypy on 144 source files,
  **7,500 tests with one skip and 184 warnings** in 2,329.22 s,
  then TypeScript and the Vite build. The 92% line coverage is for
  `codeimpact` (18,534 statements, 1,465 missed). It does not measure
  coverage of the research scripts. Warnings came from parsing source
  with invalid escapes and Starlette's test client deprecation.
  The Linux-only address-space test skipped on macOS passed separately
  on Linux ARM64 with Python 3.12.16.
* `make verify-pilot` passed static UI, demo, protected local analysis,
  report identity and no-storage checks. Local software timings
  reflect competing workloads and are separate from the resource trial.
* The [browser review](DASHBOARD_REVIEW.md#atlas-review-checks)
  covers all 443 end-to-end checks, the two corrected evidence and
  keyboard regressions, mobile layouts, accessibility and 28 canonical
  screenshots. The [gallery](DASHBOARD_REVIEW.md#atlas-gallery) shows
  18 inspected views from the application.
* `make verify-lifecycle-comparisons` passed 11,076 semantic and 3,632
  lifecycle files. `make verify-atlas-comparisons` passed again after
  the reader correction, with 2,898 files, 20,730 rows, 302 traces,
  zero missing records and a maximum of 141,040 bytes. Node emitted
  its experimental TypeScript stripping warning. These counts use
  whole head uncapped and unchanged top five.
* The Atlas source-only check, example explanation, missed and
  withdrawn IDs, comparison, inventory, export, first observation
  and all eight independent replays passed. The preliminary audit
  reconstructed all five analytical artifacts. The archived audit
  entry point used an unavailable attribute. The working
  [verifier](../scripts/verify_atlas.py) checks input and historical
  identities through the real provider. The supplemental review
  reports 0 of 9 measured collisions and an authored counterexample.
  The explicit `--require-safe` invocation exited 1 as intended.

### Final verification and decision

All 110 historical commands passed locally. Semantic flow, lifecycle
flow, Safe Runner and Atlas each reproduced the eight seed, order and
preparation combinations in independent processes. The lifecycle
provider used on clean CI also reconstructed the 454 cases and the same
report digest from the archived inputs. The final Linux ARM64 run
passed 108 accessibility checks. See the [contrast follow-up](DASHBOARD_REVIEW.md#atlas-contrast-follow-up)
for the 44 incomplete states. They still require rendered-layer review.

The first [resource trial](../datasets/atlas-v1/PERFORMANCE.md) passed
all 42 workload/reference comparisons on the inherited clock. The worst
median increases were 20.913%, 19.614% and 1.294%. Maximum additional
peak was 3.688 MiB. This trial included 1,395 independent workers
including warm-ups. The reported analysis limit excludes verification.
The verified end-to-end Traitlets median was 4,204.800 ms.

After pinning the trial, `make check-static test-atlas audit-atlas
verify-atlas-resources verify-pilot` passed. The audit was separately
repeated with seeds 11 and 73. Both final decisions and the supplemental
safety findings matched. These three digests identify the raw trial,
numerical decision and independent safety review respectively.

```text
e0d3d956a32a5f28ad879894cfba29586208c203e9e90e8fc116b21e4bfe6d53
2c9d7560a93c7f490a68cb32f514963780c3f9702ac51462f43f224e36d4b442
c5e2ca2ac08d77d387e1f6ec89cd34d8eb94d8b2f11016ebb7229d3f809b9176
```

No arm achieved a common prospective affected-count gain or benefit in
multiple new projects. Positive-only also lacked a development gain,
ranking lost affected picks, and conditional depends on external
scenarios. The independent withdrawal veto applies even if a later
offline replay reproduces every benchmark. Do not promote Atlas v1.

## Safe runner v1 · local verification

At the start of this milestone local main, origin/main and the hosted main
ref matched merged PR #177 at `849aef146bb73c9217dfca6099f2a693cc16e8dc`.
The working tree was clean. [The push run](https://github.com/danielpan01/CodeImpact/actions/runs/52017634756)
initially failed one canonical visual assertion on review-plan-phone-dark
with a 472-pixel difference. The other seven jobs passed. The diff was
confined to the pending count and the edge of the Next pending button.
The [visual rerun](https://github.com/danielpan01/CodeImpact/actions/runs/52017634756/job/161067592710)
passed on the same revision with unchanged baselines and comparison
thresholds. The offline workflow now also reconstructs and audits the
pinned successor.

The sealed 454-case lifecycle study replayed from source with SHA-256
`5ed3a3fef3b438d94c3123a4f1f77a03e85b3b46ea384a990bbe1a04a7cb06bb`
for the report, `04116daa4fc5a14b8b6a130f6490d4f4d1fbf28f40dfaddcb10edc3c89b7456a`
for the picks and `4bb10a093b759e136ac9a70617995b6dd0b5038c54a4a1427d3ef363e11b1bc8`
for its first prospective observation. The three original audit hashes
also matched. The [safe runner study](../datasets/safe-runner-v1/README.md)
adds no production behavior. It recovered three unchanged tests and
strengthened four fallbacks on a single development project. No
protected losses, weaker retained precise paths or affected-count drops
appeared across either pool or any cutoff. All 16 arms tied on the
[six prospective projects](../datasets/safe-runner-v1/FRESH.md), with
4/10 classified precision and 4/25 recall. There was one unselected
uncertain definition and no unclassified definitions on that panel.
The strict fresh-gain gate fails. No draft judgment is independent
human review or evidence of a runtime failure.

The [first resource trial](../datasets/safe-runner-v1/PERFORMANCE.md)
passed all median and peak memory bounds in 1,218 fresh processes,
including warm-ups. Maximum overhead fell within 25% for python-aioretry
(+21.332%), 20% for Riprova (+17.378%) and 10% for Traitlets (+0.474%).
The largest increase in peak RSS was 8.25 MiB against the 12 MiB limit.
No other project jobs ran concurrently. Activity on the shared laptop
increased during the trial. The high p95 and host activity warrant caution
about generalizing these results. No timing sample was dropped or replaced.

### Safe runner SHA-256 receipts

The [manifest](../datasets/safe-runner-v1/pins.json) is pinned separately
from the implementation seal. See [results by budget and repository](../datasets/safe-runner-v1/RESULTS.md)
and [exact decisions](../datasets/safe-runner-v1/CHANGES.md). The replay
produces the following stable artifacts.

| Artifact | SHA-256 |
| --- | --- |
| Implementation and source freeze | `92d48fa4cdce52f09fc29047f19c220d93f033cae8671bfba179dfbc993441a6` |
| First prospective observation | `19ecdf6a09ccec8f2a2e062f2801aa0cd762f979c8958266107de3e9af7e71b5` |
| First resource trial | `bda63063c89738eda15eb5cfad6d7dc85b668176963faf33099dbfddc9821917` |
| Report | `cf82bea569327b11e7a56fc8b2ae46a57897ec715be666373754d18115f1360f` |
| Budget matrix | `e1ae391319576abe55a7210a01ba300cfee8dcae2c4b499302b03c4df324ae80` |
| Decisions audit | `d00a6e31bbd295a6c60ba7e718a442fe2007c5b7c5666cfefb256a7ab80c07ec` |
| Summary | `05973d5e253338bab3d5a667209fe4e0c8b53b095a09b32395342f31211eab76` |

### Local checks for this successor

* Both lifecycle v1 and safe runner v1 passed all eight independent
  reconstructions each. Seeds 11 and 73, forward and reversed file
  insertion, and cold and prepared analysis reproduced the pinned
  artifacts and the same offline decision. Resource checks replay the
  first raw observations and do not collect new timings.
* The successor evaluation reproduced all seven pinned digests. The audit
  recomputed the budgets and protections, then reconstructed seven runner
  proofs and seven generic proofs. The audit emitted 96 invalid-escape
  warnings while parsing historical source. The 342 precision wins in
  the audit are comparisons against older references, counting both pools
  and multiple references. None is a fresh win or a win over lifecycle v1.
  The comparison CLI showed the budget-five entrant and four changed
  explanations, the exact expression in both revisions, and the later
  stop for the feed generator.
* The updated `make check-fast` passed 2,258 tests with four warnings,
  then passed both baseline evaluations. A final `make check-static`
  checked 749 Python files including the new receipt anchor. Mypy passed
  on all 144 production files.
* The first full check completed 6,952 Python passes, one platform skip,
  96 warnings and 92% line coverage plus the web build. Seven cases were added
  after collection. A complete second `make check` passed 6,959 tests
  with one macOS skip, 96 warnings, 92% line coverage and a successful
  build. Ruff checked 748 files and mypy passed on 144. The focused final suite
  passed all 210 tests with four invalid-escape syntax warnings from
  parsing a historical snapshot as data. The [additional audit](../datasets/safe-runner-v1/REVIEW.md)
  replays the original proof functions and applies separate syntax checks
  that reject the two post-freeze counterexamples. The measured engine
  and the first prospective result are unchanged.
* The Linux address-space test passed on ARM64, Python 3.12.16. The first
  container could not mount the host temporary requirements file. A second
  attempt set PYTHONPATH, ignored by the isolated worker, and failed with
  worker_failed. Supplying CodeImpact through a virtual environment for
  both the test and worker corrected the harness. No worker settings changed.
* All 100 historical evaluation and audit targets listed in
  [the previous checklist](../datasets/lifecycle-flow-v1/CHECKS.md),
  plus the semantic replay and audit, returned zero. The remaining
  sequential jobs were redistributed to a three-worker pool during the
  run. The in-flight keyed-parameters evaluation was rerun to verify its
  exit status. No failed comparison was removed.
* The cross-language replay accepted 11,076 semantic files and 3,632
  lifecycle files. The [existing comparison contract](DASHBOARD_REVIEW.md#lifecycle-comparison)
  is unchanged. Ten Playwright checks across desktop, Pixel 7, Firefox,
  desktop WebKit and iPhone WebKit passed the multi-width and 320-pixel
  navigation regressions. All 26 canonical Linux ARM64 views matched
  locally without updating baselines, including the view that initially
  failed on GitHub. The local pilot passed.

```sh
make check-static
make check-fast
make check
.venv/bin/pytest --no-cov -o addopts= tests/test_safe*.py
make evaluate-semantic-flow audit-semantic-flow
make evaluate-lifecycle-flow audit-lifecycle-flow
make verify-lifecycle-determinism
make verify-lifecycle-comparisons
make evaluate-safe-runner audit-safe-runner
make verify-safe-runner-determinism
make profile-safe-runner
# Optional diagnostic on a quiet machine. Supply a new output filename.
make benchmark-safe-runner OUTPUT=reports/another-uncached-run.json
make verify-pilot
cd web
npm run test:e2e -- tests/lifecycle-review.spec.ts --grep "compact explorer tabs|source and dashboard" --workers=1
CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- visual
```

See [commands and exact ID inspection](../datasets/safe-runner-v1/README.md#reproduce)
and the [performance record](../datasets/safe-runner-v1/PERFORMANCE.md).
The research CLI does not change the browser comparison format.

## Lifecycle flow v1 · local verification

This study started from merged PR #176. At baseline verification
the working tree was clean and `main`, `origin/main` and remote main pointed
to `4dc7b45b66a23b34038825b17d8e2267433e8625`.
[The hosted workflow](https://github.com/danielpan01/CodeImpact/actions/runs/51923348975)
passed for that merged revision. The workflow adds a bounded independent offline job for lifecycle
reconstruction, audit and streamed comparison verification.

The handoff check found remote main one commit ahead at
`f681127763a770fc37912052728da6b0eda9c2b4`. The daily health update
changed only `docs/maintenance/daily-health.md`. No push run was listed
for that SHA at inspection. The release branch includes that health update.

Initial [PR #177 browser checks](https://github.com/danielpan01/CodeImpact/actions/runs/52010186178)
found that the explorer navigation overflowed at 320 pixels in Linux
Firefox and both WebKit profiles. The layout now reduces padding and
hides decorative tab icons at 350 pixels and below. Labels, counts and
44-pixel touch targets remain visible. A wider-text regression failed
before the fix. The new regression and the existing viewport test then
passed across all five local browser profiles.

### Historical controls

Before editing, `make evaluate-semantic-flow` reconstructed all 426 cases.
The three materialized SHA-256 values were checked independently. All
eight processes in `make verify-semantic-determinism` subsequently matched.
`make audit-semantic-flow` and the
[historical CI evaluations](../datasets/lifecycle-flow-v1/CHECKS.md)
also succeeded locally.

| Observation | SHA-256 |
| --- | --- |
| Semantic report | `cf3ddc685f696a7d470baddf2c2e47798ed054961f5339068822e00e70d9b885` |
| Semantic budget matrix | `18ddf078f243a3c66d95d624fefc8df5dcf7a10b120e3efa804c03dcd2d9a5b5` |
| Previous first prospective panel | `200f6d17b058e7ea3249de9952d46d7c747500c9569feac64bf7ee51ab210364` |

The prior eighteen projects became development material. The challenger
added 49 draft affected callers and withheld 61 draft false positives.
Of these gains, 38 require [one driver scenario](../datasets/lifecycle-flow-v1/driver/README.md).
The other eleven are distributed across four projects. Three retained
callers gained operation evidence. Across all 426 cases, the stricter
[header check](../datasets/lifecycle-flow-v1/EVIDENCE.md#restored-fallbacks)
restored 42 draft unnecessary recommendations on Scrape.do. This
leaves 19 fewer draft false positives across development. No change
was made to the semantic study or any of its labels.

### First prospective comparison

The [prospective record](../datasets/lifecycle-flow-v1/FRESH.md) covers
28 different projects, 550 head definitions and 18 directly edited
definitions. Production and the combined challenger selected 99/126
unchanged draft affected tests, 72 draft false positives and 14/28
uncertain tests. There were no unclassified definitions. No strict
gain occurred. The experiment remains offline regardless of the resource
outcome. No label reflects an observed runtime failure or independent
human adjudication.

See the [complete results](../datasets/lifecycle-flow-v1/RESULTS.md),
[exact ID ledger](../datasets/lifecycle-flow-v1/CHANGES.md),
[comparison review](DASHBOARD_REVIEW.md#lifecycle-comparison),
[resource trial](../datasets/lifecycle-flow-v1/PERFORMANCE.md)
and [reproduction commands](../datasets/lifecycle-flow-v1/COMMANDS.md).
[Post-freeze challenges](../datasets/lifecycle-flow-v1/SAFETY.md) exposed
two additional proof problems, private attribute names across classes
and unrelated autouse fixtures. They block wider use even if clocks
or accuracy were to improve. These source probes were outside the
measured populations and the ordinary regression suite.

The quality record below distinguishes the original failures from the
post-correction checks. Earlier sections of this file describe their
respective historical revisions.


### Successor outcomes

The [release policy](../datasets/lifecycle-flow-v1/RELEASE.md) was frozen
before any prospective recommendation. All figures are draft source
judgments. The previous 18 and the previous 408 both count as development.

| Unchanged tests, uncapped | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, shipped | 879 | 741 | 122 | 433 | 382 | 54.26% | 87.81% | 67.07% |
| Development, receivers | 941 | 679 | 60 | 495 | 382 | 58.09% | 94.01% | 71.80% |
| Development, semantic | 943 | 568 | 58 | 606 | 382 | 62.41% | 94.21% | 75.08% |
| Development, source only | 952 | 549 | 49 | 625 | 382 | 63.42% | 95.10% | 76.10% |
| Development, combined | 992 | 549 | 9 | 625 | 382 | 64.37% | 99.10% | 78.05% |
| Development, combined without plugin project | 952 | 549 | 9 | 622 | 382 | 63.42% | 99.06% | 77.34% |
| Prospective, primary engines | 99 | 72 | 27 | 306 | 14 | 57.89% | 78.57% | 66.67% |

The 38 conditional controller selections explain most of the incremental
development recall. Source-only also omits two inherited HTTP assumptions.
The combined order showed zero protected losses, zero weaker retained precise
paths in the recorded comparisons and no affected-count reductions across
the measured budgets. A header veto can add noise. The 42 added conservative
recommendations are distinct from the 49 recovered affected callers.

In the first 13-engine trial the new Riprova median was 210.806 ms versus
175.229 ms shipped (+20.303%). Python-aioretry reached 82.454 ms versus
65.883 ms shipped (+25.151%). Both exceed their original limits. Traitlets
and every RSS comparison passed. The [measurement record](../datasets/lifecycle-flow-v1/PERFORMANCE.md)
reports the clock interruption and short concurrent parser check during
the first workload. There was no replacement trial.

### Local quality checks

| Check | Local outcome |
| --- | --- |
| `make check-static` | Ruff lint and format passed, 722 files formatted. Strict mypy passed on 144 source files. |
| `make check-fast` | Final run passed 2,048 tests in 268.96 s plus `make evaluate` and `make evaluate-fixed-budget`. |
| `make evaluate-lifecycle-flow` and `make audit-lifecycle-flow` | Passed, 454 cases and 199,760 case, engine, pool and budget comparisons. |
| `make verify-lifecycle-determinism` | Eight of eight independent replays matched the report, matrix, first observation and negative release decision. |
| Focused lifecycle Python suite | 391 passed with coverage disabled. |
| `make check` | 6,749 passed, zero failed, one skipped and 136 warnings in 1,827.33 s of pytest. The TypeScript and Vite build then passed. |
| Production package statement coverage | 92% as displayed, 18,534 statements and 1,466 missed. Offline experiment scripts are outside this denominator. |
| `tests/test_execution.py::test_linux_address_space_limit` | Skipped on macOS, passed separately on Linux ARM64 with Python 3.12.16. |
| `make verify-pilot` | Passed with the rebuilt static UI. Readiness, protected requests, exact frozen report and absence of report storage were verified locally. |
| `npm run format:check` and `npm run build` in `web` | Both passed after the last spacing correction. |
| `npm run test:e2e` | 398 passed across five browser profiles. After a text spacing correction the 108 impacted tests passed again. |
| `npm run quality:container -- visual` | 26 of 26 matched on Linux ARM64 after the correction. No tolerance relaxation. |
| `npm run quality:container -- a11y` | 88 of 88 passed, zero reported violations. All 20 affected scans passed again after the correction. The full run had 38 incomplete contrast results. |

The full Python run used CPython 3.12.0, four work-stealing workers and
sysmon coverage. Four warnings were Starlette test-client deprecations.
The other 132 came from parsing invalid escape sequences in Schema
source fragments. No warning suppression was added to the test run.
See the [verification ledger](../datasets/lifecycle-flow-v1/CHECKS.md)
for intermediate failures and the [browser checks](DASHBOARD_REVIEW.md#lifecycle-workspace-verification)
for the original timeouts and pixel-level discrepancy. A supplementary
Chromium inspection revisited the incomplete contrast targets. It found
314 decorative arrows and 60 text instances, with the latter's computed
colors measuring at least 4.96 to 1. Manual review remains necessary.


The Python exporters sent 11,076 predecessor and
3,632 lifecycle exports through the TypeScript reader with
`make verify-lifecycle-comparisons`.
All 94,683 rows parsed. The stream preserved 688 and 32 missing historical
sides respectively. Node 24.2.0 emitted experimental type-stripping
warnings. [Import validation](DASHBOARD_REVIEW.md#lifecycle-comparison)
records the distinction between internal consistency and source authenticity.


## Original setup record

Verified locally on November 5, 2026, on macOS with Python 3.12.0 and Node 24.2.0.
This describes the starter delivered during setup, not future feature completion.

| Check | Observed result |
| --- | --- |
| Python tests | 33 passed |
| Python statement coverage | 92% overall; analyzer 100% of statements |
| Ruff lint and formatting | Passed |
| Strict mypy for source package | Passed |
| TypeScript check and Vite production build | Passed |
| Frontend Prettier format check | Passed |
| Playwright desktop/mobile browser cases | 6 passed |
| Python installed-dependency consistency | No broken requirements |
| npm installation audit | 0 reported vulnerabilities at install time |
| GitHub repository | danielpan01/codeimpact exists, private, owned by user |
| GitHub connector access | Read access to new private repo verified |
| Project Git history | No project commits, no staged files, no pushes by setup |
| Cloud chat | Created in CodeImpact; context response verified |
| Hosted CI / deployed app | Not run / not deployed |

Coverage measures executed statements, not correctness or accuracy. CLI tests use
subprocesses, whose executed lines are not fully included in the parent coverage
report. No real-repository precision, recall or latency benchmark is claimed.

Backend cases cover the relevant/unaffected demo tests, evidence paths, comments and
whitespace, deletion, removal of tests, rename semantics, aliases, relative imports,
src layout, package initialization, shadowing, cycles, syntax errors, module fallback,
nested/async/class symbols, duplicates, changed tests, dynamic/wildcard warnings,
non-execution of source, unsafe paths, request bounds and an actual temporary Git
history with diverged base/head branches. The CLI leaves its checkout untouched.

Browser cases cover real API-fed graph content, filtering to an unaffected test,
snapshot upload, empty state, invalid JSON, recovery and report download, at desktop
and Pixel 7 emulated dimensions. This is Chromium viewport testing, not testing on a
physical phone or Safari. Desktop/mobile screenshots are in docs/media/.

One upstream warning remains: the installed Starlette TestClient deprecates its
httpx integration in favor of httpx2. It does not fail tests; address this when
updating the HTTP test stack. The app itself does not need an HTTP client yet.

The macOS restricted environment initially prevented the browser from launching.
Authorized browser tests then exposed a rendering stall in the small headless-shell
binary. The checked-in configuration uses full Chromium headless with GPU disabled;
all six cases pass with that configuration. An empty-label test selector was corrected
to account for its subtitle. Export blob URLs are released after a short delay.

The first demo returns these priority/evidence results:

```text
82  test_discount → discount
72  test_checkout → checkout → discount
62  test_create_order → create_order → checkout → discount
```

The health test is unaffected in the static graph. These are heuristic priorities,
not probabilities that the tests fail. Timing varies per run and machine.

Reproduce with `make check`, then `cd web && npm run test:e2e`.

## Empty-module change detection milestone — November 5, 2026

Verified on this Mac in `/Users/danny/Documents/ChatGPT/CodeImpact` using Python
3.12.0, Node 24.2.0 and npm 11.3.0. This section records new observations separately
from the original setup above.

The attached Codex project folder was initially empty. The existing clean checkout
was found at the original location in PROJECT_CONTEXT.md and copied, including its
Git history, into the attached folder. The original checkout remains unchanged.
Codex then reported the local project as a Git repository. Branch `main`, commit
`0d5c06fbf7f168bac27eada6f4d2f56a67414c7f`, and the expected `origin` were verified;
`git ls-remote origin` returned that same commit for remote `main`. The GitHub
connector confirmed the existing repository is private and owned by danielpan01.
No project staging, commits, pushes, identity changes, PRs or deployment were done.

Dependencies were installed from `requirements-dev.lock` and `web/package-lock.json`
using the setup commands in the Makefile, with an explicit Python 3.12 environment:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.lock
.venv/bin/python -m pip install --no-deps -e .
cd web
npm ci --cache /private/tmp/codeimpact-npm-cache
npm run install:browsers
```

The initial plain `cd web && npm ci` failed with `EPERM`, syscall `open`, at
`/Users/danny/.npm/_cacache/tmp/6a749641`. The temporary-cache command above succeeded
without changing shared cache permissions or dependency pins. pip also reported its
shared cache was not writable, disabled that cache, and completed installation.

### Regression-first results

Before changing `src/codeimpact/analyzer.py`, ran:

```sh
.venv/bin/pytest tests/test_empty_modules.py -v --no-cov
```

Observed **3 failed, 8 passed**. The failing parameter cases in
`test_module_change_detection` were `empty-to-comment`,
`comment-and-whitespace-edits`, and `comment-line-movement`. Each incorrectly reported
`a.py::<module>` as changed. The executable-change, parse-transition, distinct/identical
invalid-source and removed-test controls passed before the correction.

The correction assigns an AST fingerprint on successful parsing, even with an empty
body, and uses a raw-source fingerprint only in the parse-failure branch. The same
focused command then reported **11 passed**.

The ten comparison cases include unchanged importing tests and an independent module
with its own test. They cover all eight requested scenarios, plus empty-to-invalid,
invalid-to-comment-only and line-movement boundaries. An additional case verifies
removed importing tests remain in the union graph but are never recommended.
Every recommendation in these cases is checked for a path beginning at the test,
ending at a changed symbol, and following valid consecutive returned graph edges.
Module/import fallback reasons and unaffected controls are asserted. Snapshot source
is supplied as strings, never imported or executed.

### Full validation

| Command / check | Observed result |
| --- | --- |
| `make check` | Passed: Ruff lint/format, strict mypy, 44 Python tests, TypeScript check and Vite production build |
| Coverage from `make check` | 92% statement coverage overall (339 statements, 27 missed); analyzer 100% (172 statements, 0 missed) |
| `.venv/bin/python -m pip check` | No broken requirements found |
| `cd web && npm run format:check` | Passed |
| npm installation audit | 0 vulnerabilities reported at installation time |
| Existing Playwright desktop/mobile cases, with temporary ports | 6 passed against this updated checkout |
| `git diff --check` | Passed |
| Project staging | No staged changes; task edits remain uncommitted |
| Hosted GitHub CI / deployment | Not run / not deployed |

The first `cd web && npm run test:e2e` exited 1: all six cases failed to launch
Chromium with `browserType.launch: Target page, context or browser has been closed`,
`signal=SIGABRT`, and `Error: kill EPERM` in the restricted environment. That run is
not counted as a pass. The original checkout's existing servers also occupied ports
8000 and 5173, so a temporary configuration was used to verify the updated checkout
on ports 8001 and 5174 with server reuse disabled. With authorized browser execution,
this command passed all six cases:

```sh
cd web
npm run test:e2e -- --config /private/tmp/codeimpact-validation-bdgciiku/playwright.config.ts
```

That temporary configuration imports the checked-in Playwright configuration and
retains its test cases, desktop/mobile projects and browser launch settings. It only
changes the test/output locations and server URLs/commands; a temporary Vite runner
points the API proxy at port 8001. No dashboard source or checked-in test configuration
was changed. Temporary test servers stopped after the run. The original servers were
left running; stop the original dev terminal before using the normal `make dev` or
browser-test commands against this checkout. Temporary configuration paths are local
validation artifacts, not dependencies required by the project.

The passing Python run still emits the existing Starlette/httpx deprecation warning.
The browser run also logged `ResizeObserver loop completed with undelivered
notifications` once; the six assertions passed, but the console error remains an
observed dashboard limitation outside this analyzer milestone. Node emitted a color
environment warning (`NO_COLOR` ignored because `FORCE_COLOR` is set).

Coverage is executed-statement coverage, not accuracy. No precision, recall,
performance benchmark, hosted CI result, model setting or cross-device sync result
is claimed. Static-analysis limitations and the full-suite merge gate remain as
documented in ARCHITECTURE.md.

## Public GitHub PR analysis milestone — November 8, 2026

Implemented and verified in `/Users/danny/Documents/ChatGPT/CodeImpact` on macOS,
Python 3.12.0, Node 24.2.0, npm 11.3.0. Starting branch was `main`, commit
`34eb6b05d193468df3903f8cccaf056ec688b8f5` (`Harden empty-module change detection`),
with a clean working tree and origin `https://github.com/danielpan01/codeimpact.git`.
The analyzer and its 11 empty-module regression cases were left unchanged. Existing
dependency lockfiles were retained; already-pinned httpx 0.28.1 is now declared as a
runtime dependency. No downloaded repository code was executed or installed.

### Automated results

| Command | Observed result |
| --- | --- |
| `.venv/bin/pytest tests/test_github.py --no-cov` | 63 passed |
| `make check` | Passed: Ruff lint/format, strict mypy, 107 Python tests, TypeScript check and Vite build |
| Coverage measured by `make check` | 94% overall (600 statements, 39 missed); importer 95% (214 statements, 10 missed); analyzer 100% (172 statements, none missed) |
| `.venv/bin/python -m pip check` | No broken requirements found; pip disabled its unwritable shared cache |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e` with authorized Chromium execution | 12 passed: six scenarios each on desktop and Pixel 7 emulation |
| `git diff --check` | Passed |
| Hosted GitHub CI / deployment | Not run / not deployed |

The first sandboxed `cd web && npm run test:e2e` exited 1 with all 12 cases unable
to launch Chromium: `browserType.launch: Target page, context or browser has been
closed`, `signal=SIGABRT`, and `Error: kill EPERM`. No page assertions ran in that
attempt. Running the same command with authorized browser execution passed all 12;
the final run after remaining changes also passed all 12. No assertions were removed
or weakened. The checked-in configuration now starts isolated test servers on
8002/5174 with reuse disabled, so it cannot silently validate an old dev server.

HTTP contract cases cover normal and fork PRs, merge-base scope, unchanged callers
and an unaffected control, deleted symbols/tests, rename-as-remove/add, comment-only
empty modules, branch movement after metadata retrieval, response identity checks,
URL rejection before network access, private/unavailable/404 repositories, redirects,
rate limits, upstream failures, timeouts, invalid encoding/content integrity, unsafe
paths, incomplete trees, source/tree/response/request budgets, skip warnings and an
empty Python scope. Download tests exercise four-way concurrency and cancellation
with no surviving tasks after failure. Fake optional credentials are asserted to
stay in server request headers and out of responses/logs. A source-file sentinel
test proves that fetched source is not executed. Real route reports match direct
analysis of the same complete snapshot pairs, excluding variable analysis timings.

The browser test server overrides only the GitHub HTTP transport, using a fresh
deterministic fixture per import; the actual importer, analyzer and API serialization
run. Browser cases verify keyboard PR submission, full SHA metadata, valid exported
evidence paths, an unaffected test, loading/disabled controls, clearing stale results,
rate-limit retry, correcting an invalid URL, and switching back to the demo. Existing
demo, snapshot upload/error recovery and export cases remain. Mobile checks assert no
horizontal page overflow. Success/error screenshots are generated under ignored
`web/test-results/`; desktop and mobile success images were visually inspected.
These are Chromium viewport tests, not physical-device or Safari validation.

The existing Starlette/httpx TestClient deprecation warning remains. Node logs that
`NO_COLOR` is ignored when `FORCE_COLOR` is set. An earlier successful browser run
logged React Flow's parent-size warning twice during report transitions; the final
passing run did not reproduce it. No claim of a fully warning-free browser is made.
Coverage is executed-statement coverage, not accuracy or safe test-skipping evidence.

### Live public PR smoke test

Anonymous GitHub access succeeded for
[pallets/markupsafe PR #469, “fix exact str check”](https://github.com/pallets/markupsafe/pull/469).
The real dev API, reached through Vite at `POST http://127.0.0.1:5173/api/github/pr`,
returned HTTP 200. No mocked provider was used in this smoke test.

| Recorded provenance / result | Observed value |
| --- | --- |
| Target base SHA | `b5291646cbabf945069db07c34b08fb1f623134d` |
| Merge-base SHA (analyzed before) | `b5291646cbabf945069db07c34b08fb1f623134d` |
| Head SHA (analyzed after) | `7add29c77b088299841e1017a7cd2f96133a6659` |
| Base and head repository | `pallets/markupsafe` |
| Analyzer version | `0.1.0` |
| Python files | 11 before, 11 after |
| Graph | 119 nodes, 164 edges |
| Changed | `src/markupsafe/__init__.py::escape` and its module node |
| Recommendations | 23: seven resolved-call paths, 16 conservative module/import paths |
| Warnings | 349, including dynamic/unresolved calls; retained in the report |
| Measured second import | 18 GitHub requests, 127,548 decoded response bytes |

A second live import produced the same source metadata. Its validated snapshots
were submitted to the existing `POST /api/analyze` route. All stable report fields
matched the PR response, with ingestion warnings combined and timing/provenance
excluded from the comparison. All 23 recommendations began at their test, ended at
a changed node and followed existing consecutive graph edges; none was a removed
test. For example, `tests/test_escape.py::test_escape` directly reaches the changed
`escape` function. These observations verify ingestion and contract parity, not that
all 23 tests would fail or that all affected tests were discovered. No source tests
from MarkupSafe were run.

Local ignored artifacts: `reports/github-smoke-report.json` and
`reports/github-smoke-snapshots.json`. The latter can be uploaded with **Analyze
snapshots** to reproduce the stored input without GitHub access. It is input data;
the report itself is not snapshot-upload input. To repeat the live request:

```sh
# Use this port override on this Mac because an unrelated app occupies 8000.
CODEIMPACT_API_PORT=8001 make dev
# In another terminal at the repository root:
curl --fail-with-body http://127.0.0.1:5173/api/github/pr \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://github.com/pallets/markupsafe/pull/469"}'
```

A later live request may see different metadata or GitHub rate limits; inspect its
returned SHAs. The previous CodeImpact dev pair was stopped and the updated app was
started on 8001/5173. The unrelated service on 8000 was left alone.

### Remaining limits and ownership

Public repositories only; complete regular Python files within documented bounds
and exclusions only. Large/truncated listings and unsupported encodings fail rather
than return partial analysis. Anonymous quotas may prevent otherwise valid imports.
Per-import network limits do not provide global request quotas, parser process
isolation or a hard analysis CPU deadline. Private auth, background jobs, durable
storage, cross-request caching and deployment remain future milestones. Existing
static-analysis blind spots and the full-test-suite merge gate still apply.

All task edits remain local, unstaged and uncommitted. No Git identity, visibility,
project history or remote content was changed. No hosted CI result, accuracy metric,
performance benchmark, active model setting or Mac/cloud synchronization is claimed.

## Inspectable changes and revision-aware evidence — November 10, 2026

Observed in `/Users/danny/Documents/ChatGPT/CodeImpact`, starting from clean `main`
at `2604fd74a372b30fe13812ccc1ec8b01c16c7ba7`, with origin
`https://github.com/danielpan01/codeimpact.git`. Existing Python 3.12.0 / Node 24.2.0
dependencies from the pinned lockfiles were reused; no dependency versions changed.
No analyzed source was executed, imported, installed or checked out.

### Regression-first observations

Before implementing the report/analyzer changes, ran:

```sh
.venv/bin/pytest tests/test_revision_evidence.py --no-cov
```

**16 failed** on missing schema-2.0 fields (`changes`, `source_files`, revision
evidence and typed recommendation paths). After implementation, those 16 plus the
existing analyzer/empty-module cases reported **47 passed**. The first complete
Python run then reported **123 passed**.

Review added four more focused cases. Before the corresponding line-range fixes,
the focused file reported **2 failed, 18 passed**: a parenthesized multiline decorator
started at line 2 instead of its `@` at line 1, and a Unicode separator inside a
string inflated the module's physical line count (4 instead of 3). After correcting
decorator prefix detection and universal-newline handling, **20 passed**.

The original four new browser scenarios were also added before the UI implementation:

```sh
cd web
npm run test:e2e -- tests/changes.spec.ts --workers=2
```

The first sandboxed attempt had **8 browser-launch failures** (`SIGABRT`, `kill EPERM`);
no page assertions ran. The same command with authorized Chromium execution reached
the app and had **8 expected failures**: missing Open changed code/Changes controls
and missing mixed-revision labels. After the UI implementation, the full then-current
suite reported **20 passed**. Additional assertions and one further scenario per
viewport expanded the final run to 22 cases; no assertions were removed or weakened.

### Final observed results

| Command / check | Observed result |
| --- | --- |
| `.venv/bin/pytest tests/test_revision_evidence.py --no-cov --tb=short` | 20 passed |
| `make check` | Passed: Ruff lint/format, strict mypy, 127 Python tests, TypeScript check and Vite production build |
| Statement coverage from `make check` | 94% overall (673 statements, 40 missed); analyzer 99% (214 statements, 1 missed) |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e` with authorized Chromium execution | 22 passed: 11 scenarios each on desktop and Pixel 7 emulation |
| `.venv/bin/python -m pip check` | No broken requirements; shared unwritable pip cache disabled |
| `git diff --check` | Passed |
| Existing dev website proxy at `127.0.0.1:5173` | Demo and mixed fixture returned schema 2.0; before/after source, unchanged demo scores and mixed path verified |
| Staging / commits / pushes / deployment | None by the agent; all changes left unstaged and uncommitted |
| Hosted CI / new live GitHub smoke / accuracy benchmark | Not run for this milestone |

The 20 focused backend cases cover modified/added/removed/renamed symbols, decorators
(including a multiline parenthesized decorator), nested definitions, line movement,
physical newlines, empty/comment-only modules, valid/invalid transitions, absent
files, before-only/after-only/shared evidence, retained repeated call/import locations,
mixed paths, conservative fallback, unaffected controls, removed-test exclusion,
stable edge IDs, deterministic ordering, cycles and source non-execution. The mixed
case reads the checked-in `tests/fixtures/mixed-revisions.json` as data. Typed-path
invariants check start test, changed endpoint, exact edge IDs/kinds/direction, distance,
revision intersection and removed-test exclusion. Existing API/CLI/GitHub tests now
also assert the 2.0 serialization and exact snapshot source. Demo priorities remain
82, 72, 62. GitHub source/network limits and immutable retrieval are unchanged.

Browser cases verify recommendation-to-code navigation, retained explanations,
file-grouped statuses, before/after line numbers, decorators, deleted-file source,
empty-file display, parse-failure raw text, mixed/shared/before/after labels, typed
export paths, source-inclusive export, truncation, HTML-like text without execution,
keyboard activation/tab order/focus, conservative module/import evidence, comment-only
controls and old-report-version recovery. The original demo, upload/error recovery,
public-PR loading/retry/error and provenance/export cases still pass. Public-PR cases
use the real importer/analyzer/API with a deterministic mocked GitHub HTTP transport;
they now also open the changed code and check its exact before/after content. No new
live GitHub result is implied by these tests. The November 8 live record is historical.

Desktop and mobile screenshots in ignored `web/test-results/` were visually inspected.
Desktop panes sit side by side; mobile stacks them above the retained explanation.
Browser assertions confirm no horizontal page overflow. These are Chromium viewport
tests, not physical-device/Safari tests. The existing Starlette/httpx deprecation and
Node color-environment warnings remain. An intermediate passing run logged React
Flow's parent-size warning twice during report transitions; the final 22-case run did
not reproduce it. Coverage measures statement execution, not analysis accuracy.

The already-running local API was still serving schema 1.0. After checking its
command and working directory, only that CodeImpact API process was restarted on
8001; the existing frontend on 5173 stayed running. Requests through that frontend's
proxy verified the demo and mixed fixture with the new schema. This is local
development, not a deployed website.

### Remaining limits and manual review

Static resolution limitations and the full-suite merge gate remain. Renames are
remove+add; modules aggregate nested changes; parse failures can make definitions
unavailable. A mixed label describes the shown path, not a claim that no alternative
single-revision path exists. Preview limits are 120 lines, 12,000 UTF-16 code units
and 500 code units per line; a long module may hide a changed statement beyond the
preview. Select its individual definition or export the complete source. Source is
stored once per changed file per revision; exports contain full source, including
content beyond the preview. Schema 1.0 consumers must upgrade and re-analyze their
snapshots. No inline line-diff, automatic rename matching, persistence or additional
infrastructure was added.

Manual clicks at `http://127.0.0.1:5173`:

1. Refresh, click **Load demo → Tests → test_create_order → Open changed code**.
   Inspect `discount` changing from `0.10` to `0.15`, line numbers, retained test path,
   and **Path exists in both revisions**. Expand a hop's Before/After evidence.
2. In **Changes**, select the `shop/pricing.py` module row, then `discount`. Switch
   to **Map** and **Tests** to verify both existing views remain.
3. Click **Analyze snapshots**, choose `tests/fixtures/mixed-revisions.json`, then
   **Tests → test_g → Open changed code**. Inspect removed `f`, the empty after file,
   **Mixed revisions**, and the after-only then before-only call hops.
4. Click **Export report**. Inspect `schema_version: "2.0"`, `source_files`, `changes`,
   revision evidence arrays and recommendation `evidence_edges` in the JSON.
5. To exercise real GitHub yourself, submit a public Python PR URL, expand **Exact
   analyzed revisions**, then use **Tests → Open changed code**. Anonymous rate
   limits and later PR revisions may change that result. Load demo remains available.

## Complete pre-push verification — November 10, 2026

This follow-up verifies the final local milestone after the owner's request to run
all tests and prepare push/merge instructions. Local `main` remains at `2604fd7`.
Read-only `git ls-remote --heads origin main codex/inspectable-changes` returned
remote `main` at the same full SHA, with no existing branch of the proposed name.
No staging, branch creation, commit, push, PR creation or merge was performed.

### Final suite and additional regression

The initial recheck passed all 127 application tests, all 8 maintenance-script tests
and the then-current 22 desktop/mobile cases. A further boundary test found that the
preview budget did not include rendered newlines: the fixture displayed 12,024 source
characters against the advertised 12,000 limit. Both desktop and mobile cases failed
before the correction. The preview now reserves one code unit per rendered newline.
The focused command reported **2 passed** after the fix, and the full final browser
suite reported **24 passed**. The regression also verifies complete exported source
and that opening a preview/export causes no additional API requests.

| Final command / check | Observed result |
| --- | --- |
| `make check` | Passed: 127 application tests, Ruff lint/format, strict mypy, TypeScript and Vite build |
| `.venv/bin/python -m unittest discover -s scripts -p 'test_*.py' -v` | 8 maintenance tests passed |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e` with authorized Chromium launch | 24 passed, 12 scenarios on each viewport |
| `.venv/bin/python -m pip check` | No broken requirements |
| `git diff --check` | Passed |
| `git diff --cached --stat` | Empty; changes remain unstaged |
| Hosted CI for these edits | Pending the owner's push; no hosted result claimed |

The existing Starlette/httpx and Node color-environment warnings remain non-failing.
Coverage remains 94% overall (673 statements, 40 missed), analyzer 99% (214 statements,
1 missed); these are statement-execution figures, not accuracy. Dependency pins were
unchanged. Maintenance fixtures use temporary files and mocked network responses.

### Actual running website and live GitHub verification

The owner's in-app browser initially retained the older interface. Refreshing did
not reveal Changes because the long-running Vite process was serving older compiled
modules. Its command and working directory were checked, then that frontend was
restarted. The browser visibly showed Changes and Open changed code afterwards.
The frontend was refreshed again after the final preview fix. The API remains on
8001 and the frontend/proxy on 5173. Restart both when verifying later code changes
if hot reload does not reflect them; isolated browser tests already start fresh servers.

Using the actual in-app browser and ordinary dev API (no GitHub transport override),
submitted `https://github.com/pallets/markupsafe/pull/469`, expanded the exact revisions,
opened changed code from `test_escape`, and downloaded the report using Export report.

| Live observation | Result |
| --- | --- |
| Target base / analyzed merge base | `b5291646cbabf945069db07c34b08fb1f623134d` |
| Analyzed head | `7add29c77b088299841e1017a7cd2f96133a6659` |
| Report schema | `2.0` |
| Python files | 11 before and 11 after |
| Graph | 119 nodes, 164 edges; all 164 shared across revisions |
| Changes | `src/markupsafe/__init__.py::<module>` and `::escape` |
| Source preview | Before lines 24–43 uses `s.__class__ is str`; after lines 24–45 uses `type(s) is str` |
| Recommendations | 23: 7 resolved-call paths, 16 conservative module/import paths |
| Path revisions | All 23 shown paths exist in both revisions |
| Warnings | 349, retained and visible |
| Export validation | All edge IDs unique; revision labels match evidence presence; source/target locations valid; all 23 typed paths begin at their test and end at a changed node, with matching direction, distance and revision intersection; no removed tests recommended |

The actual export was saved in the user's Downloads folder by the browser. An ignored
copy is at `reports/revision-review-live.json`; it contains public source and is not
part of the proposed commit. The source text and changed symbol ranges were checked
in that downloaded JSON, not inferred from the earlier milestone's smoke test. No
MarkupSafe source or tests were executed, imported or installed. Browser inspection
and export completed on the live PR analysis. The screenshot `/private/tmp/codeimpact-live-pr-review.jpg`
records its code view and is a local verification artifact.

### Owner handoff

README's **Review, commit and push** section now includes the exact changed-file
staging list, a feature-branch/rebase/push sequence, a ready-to-paste PR title/body,
and GitHub review/merge steps. The owner should wait for **Quality checks / check**
on the latest PR commit, inspect Files changed, and resolve any conflicts before
merging. The local validation is complete; approval, authoring commits, publishing
the branch and merging remain the owner's actions.

## Bounded analyzer correctness corpus — November 10, 2026

This is a separate milestone from the changed-code dashboard work above. The
active local checkout was `/Users/danny/Documents/ChatGPT/CodeImpact`, initially
clean on `main` at `546ee8e295c513d3137c4446c7ddde0b63e3075a`, with origin
`https://github.com/danielpan01/codeimpact.git`. The prior milestone was already
present in that commit. No existing uncommitted work needed preservation. Work was
performed on the Mac checkout, not in a cloud environment; no cross-environment
sync or downloadable cloud patch is claimed.

### Implemented scope

- 25 small, complete JSON base/head snapshot cases in `corpus/cases`, with authored
  affected/unaffected labels and rationales, explicit unclassified tests, feature
  tags, categories and exact explained known discrepancies.
- `src/codeimpact/corpus.py`: bounded data-only loading, duplicate JSON/case-ID
  checks, snapshot validation and independent AST test-discovery/label validation.
- `src/codeimpact/evaluate.py`: deterministic readable/JSON evaluation schema 1.0,
  per-case and aggregate metrics, separate supported/known-limitation groups,
  null zero-denominator ratios, exact discrepancy drift failures and validation of
  every recommendation's typed path and revision evidence.
- `tests/test_corpus.py` and `tests/test_evaluation.py`: positive and malformed-input
  controls, all-case baseline checks, intentional report corruption, exact-drift
  checks in both directions, no-execution sentinel, CLI failures and deterministic
  reports. Evidence examples also require reviewed explanations when resolution
  changes without changing the selected test set.
- `make evaluate`, a corpus guide, updated architecture/roadmap/context and an
  owner-only review/commit/push/merge handoff in README.

Labels were authored from source relationships before running the evaluator. A
one-off authoring helper wrote literal strings and labels without importing the
analyzer; all stored cases contain complete snapshots, not patches. They are
authored expectations, not external ground truth or independently reviewed labels.
No fixture source or fixture test was executed/imported/installed/checked out.
There are no skips or xfails for difficult cases. No analyzer bug blocked this
evaluation, so `analyzer.py`, existing analysis models, API/CLI and dashboard were
left unchanged. Scoring, IDs, graph direction/union, deletion handling, limits,
cycle traversal and the empty-module fix retain their existing regression tests.

The initial focused run, before implementing the new modules, failed collection
with two `ModuleNotFoundError: No module named 'codeimpact.corpus'` errors. This was
the expected missing implementation for the new tests, not a pre-existing analyzer
failure. After implementation and additional failure-mode checks, all 81 focused
tests passed. The independently authored fixture labels needed no changes to agree
with the deliberately recorded discrepancy baseline.

### Observed evaluation

| Population | Cases | TP | FN | FP | TN | Selected unclassified | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| All cases | 25 | 22 | 3 | 6 | 26 | 2 | 22/28 (78.6%) | 22/25 (88.0%) |
| Supported demonstrations | 14 | 15 | 0 | 0 | 15 | 0 | 15/15 (100%) | 15/15 (100%) |
| Known limitations | 11 | 7 | 3 | 6 | 11 | 2 | 7/13 (53.8%) | 7/10 (70.0%) |

There are 57 labeled case/test pairs, plus two unclassified pairs. All 30 returned
recommendations pass the typed-path/revision checks; two are unclassified, leaving
28 labeled recommendations for the precision denominator. All 25 cases match their
explicit baseline. This is not a claim that the 6 FPs or 3 FNs were fixed.

Observed false positives: unchanged sibling module function (1), shadowed
parameter/local callable (2), stale imported alias after module rebinding (1),
conditional-definition module fallback (1), and independent inherited method (1).
The module-rebinding false positive has a resolved-call explanation; that static
resolution is still semantically wrong for the reassigned name.

Observed misses: function-local import (1), pytest fixture injection (1), and
runtime import/reflective call (1). Re-export fallback selects the affected test
without a precise call edge, so its limitation has no selection error. Unclassified
selections are the invalid-to-invalid syntax case and the mixed-revision path case;
their explicit rationales remain in the case files and outside precision/recall.
All difficult cases and their labeled controls are included in overall totals.

### Commands and actual results

| Command / check | Observed result |
| --- | --- |
| `.venv/bin/pytest tests/test_corpus.py tests/test_evaluation.py --no-cov --tb=short` | 81 passed |
| `make evaluate` | Exit 0; all 25 cases matched the exact baseline; readable summary and JSON produced |
| `.venv/bin/python -m codeimpact.evaluate --corpus corpus/cases --output reports/corpus-repeat.json > reports/corpus-repeat.txt` | Exit 0; second independent CLI run |
| `cmp reports/corpus-evaluation.json reports/corpus-repeat.json` | Exit 0; byte-identical reports |
| `make check` | Passed: 208 application tests, Ruff lint/format, strict mypy for 9 source files, TypeScript and Vite build |
| `.venv/bin/python -m unittest discover -s scripts -p 'test_*.py' -v` | 8 maintenance tests passed |
| `git diff --check` | Passed |
| Frontend formatting and desktop/mobile browser tests | Not rerun: no dashboard files or behavior changed; the previous milestone's 24-case run is historical, not a new result |
| Hosted CI, human review and remote publishing | Not performed for these uncommitted changes |

Used the existing `.venv` and installed pinned dependencies; no dependency or lockfile
changes. The one existing Starlette/httpx deprecation warning remains non-failing.
Statement coverage: 91% overall (972 statements, 83 missed); analyzer 99% (214
statements, 1 missed). CLI subprocess checks run successfully but are not counted
in this in-process coverage report. Coverage measures executed lines, not correctness.
Passing regressions do not establish general analyzer accuracy; tiny authored
fixtures do not represent every repository. Dependency relevance is different from
whether a test actually fails, and the full suite remains the merge gate.

The ignored full JSON report is 493,947 bytes. Its SHA-256 is
`ff6d0154ad216dd50ca988bec37a4d6a1b2f050341acd1d18bb369b6854d21fc`.
Its canonical corpus digest is
`8d081ec3364683fb4a9e5a5e379427c61f8299c80ec628e274938d3802695d03`.
The report omits elapsed timing and includes complete fixture inputs, labels,
annotations and analyzer evidence. The digest identifies corpus data, not analyzer
code; retain the checkout version and pinned environment when reproducing it.
No performance benchmark was added. Repeated runs and reordered case/snapshot
inputs are also covered by automated checks.

### Handoff and remaining work

All milestone changes remain unstaged/uncommitted. The owner reviews the files and
report, creates `codex/analyzer-corpus`, stages the explicit README file list,
commits, rebases on current `origin/main`, rechecks, pushes and opens/merges the PR.
No agent stage, commit, push, identity change, PR, deployment or repository-visibility
change occurred. README provides exact commands and a proposed PR description.

[CORPUS.md](CORPUS.md) contains the full schema, case inventory, adding/reviewing
workflow and an interview walkthrough: transitive call → module false positive →
local-import miss. The next bounded development step is function-local import
resolution with alias/scope/shadowing regressions. Preserve authored labels and
deliberately update the recorded miss only after that separate fix is verified.
Other known limitations remain visible rather than being bundled into this milestone.

## Bounded function-local import resolution — November 10, 2026

This section records the initial implementation checks. The pre-commit verification
below supersedes its test counts and adds desktop/mobile coverage.

Started from clean local `main` at merged corpus commit
`4b50d9fd58d28809def15e753032595a66ba76ea` in
`/Users/danny/Documents/ChatGPT/CodeImpact`. Origin remained
`https://github.com/danielpan01/codeimpact.git`. Read AGENTS.md, README, architecture,
the actual analyzer, existing regression tests, and the corpus before editing.
All work below is local and unstaged/uncommitted. No branch, stage, commit, push,
identity change or PR was performed by the agent.

### Regression-first evidence

Added `tests/test_local_imports.py` before changing `analyzer.py`. The initial
58 checks reported **40 failed, 18 passed** with:

```sh
.venv/bin/pytest tests/test_local_imports.py --no-cov --tb=no -rN
```

Failures demonstrated the existing missed local import, unresolved module/function
aliases and relative/src imports, and incorrect fallback to a same-named module
alias before or instead of a local binding. Additional controls covered separate
functions, nested/async method scopes, shadowing, assignments/deletions, repeated
imports, exception/pattern captures, conditional imports, nonlocal mutation,
same-line ordering, wildcard/overdeep relative imports, scoped module fallback,
deletion/revision evidence, and a source-as-data sentinel. Source strings in those
checks were never executed or imported. Some negative controls are intentionally
parseable AST input whose full Python runtime validity is not asserted.

After implementation, those checks passed. A further local-import cycle regression
brings the file to **59 passing tests** and verifies finite deterministic evidence
paths. Existing analyzer, revision-evidence, corpus and evaluator tests remain
active; no skips or xfails were added.

The first full evaluation after the code fix, before annotation updates, exited
**1** with exactly this expected baseline drift:

```text
local_import: false negatives: expected ['tests/test_worker.py::test_read'], observed []
```

After inspecting that improvement, only `local_import` metadata changed: category
to `supported`, updated description/features, empty known-FN map and empty
limitation notes. Its complete snapshots and all authored label maps/rationales
were preserved. The evaluator guard test now uses the still-missed pytest fixture
case for unexpected misses and deliberately reinstates the old local-import FN
to verify that stale expectations still fail on an improvement.

### Implementation and preserved contracts

- Shared import-syntax decoding supports module/function aliases, relative package
  imports and `src/` layouts without importing source.
- Each function/async function gets its own local import bindings; separately
  indexed nested functions and methods can resolve their own imports. Calls must
  follow the import's end line/column, including statements sharing one line.
- Ambiguous or unsupported local import names reserve their scope and cannot
  incorrectly fall through to module-level aliases. Parameters, competing stores,
  deletions, duplicate imports, definitions, exception/pattern captures,
  global/nonlocal declarations and alias mutation conservatively suppress precise
  resolution. Nested assignments do not pollute the outer local alias, while a
  potential nested nonlocal/attribute write invalidates it.
- Direct local imports add conservative function-to-module import edges, using
  that statement's location. Module-constant changes can reach the importing
  function's callers without adding an import edge for unrelated sibling functions.
- Existing edge IDs, caller-to-dependency direction, base/head union, source ranges,
  deleted-test exclusion, cycle traversal, ordering and score formula are retained.
  Analysis/evaluation schemas remain 2.0/1.0; input limits, API, CLI entry point,
  dependency pins and dashboard files are unchanged.

The implementation is intentionally not a control-flow or runtime binding
interpreter. Any competing binding in the function can suppress the alias even
if unreachable or after a call. Imports nested under conditionals/loops/try,
class-body import bindings, closure propagation, and precise local-alias calls in
lambda/comprehension scopes remain unsupported. Rebinding can leave a conservative
import fallback, so lack of a precise call does not imply no recommendation. The
broader module-level rebinding, fixture injection, re-export and dynamic/runtime
dispatch limitations remain. See ARCHITECTURE.md for the exact boundary.

### Measured corpus comparison

The same 25 snapshots and 57 labeled case/test pairs were used before and after.
No new authored cases were added for this milestone. Two additional unclassified
case/test pairs remain separate from label ratios.

| Population | Cases | TP | FN | FP | TN | Selected unclassified | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| Original overall | 25 | 22 | 3 | 6 | 26 | 2 | 22/28 (78.6%) | 22/25 (88.0%) |
| Updated overall | 25 | 23 | 2 | 6 | 26 | 2 | 23/29 (79.3%) | 23/25 (92.0%) |
| Updated supported | 15 | 16 | 0 | 0 | 16 | 0 | 16/16 (100%) | 16/16 (100%) |
| Updated known limitations | 10 | 7 | 2 | 6 | 10 | 2 | 7/13 (53.8%) | 7/9 (77.8%) |

`tests/test_worker.py::test_read` now follows the exact resolved path
`test_read → worker.read → core.price`, present in both revisions. Its independent
control remains unselected. All other **24 case reports**, including recommendations,
scores, graph edges, source evidence, warnings and classifications, are identical
to the saved pre-change evaluation (elapsed timing is already omitted). All **31**
current recommendations pass the evaluator's typed-path/revision checks.

These figures measure agreement with authored dependency labels, not production
accuracy or runtime failures. Statement coverage measures executed lines, not
correctness; the complete test suite remains the merge gate.

### Actual checks and artifacts

| Command / check | Observed result |
| --- | --- |
| `.venv/bin/pytest tests/test_local_imports.py tests/test_analyzer.py tests/test_revision_evidence.py tests/test_corpus.py tests/test_evaluation.py --no-cov --tb=short` | 180 passed, including all 59 local-import checks |
| `make check` | Passed: 267 application tests, Ruff lint/format, strict mypy, TypeScript and Vite production build |
| `make evaluate` | Exit 0; all 25 explicit baselines match |
| `.venv/bin/python -m codeimpact.evaluate --output reports/local-import-repeat.json > reports/local-import-repeat.txt` | Exit 0 |
| `cmp reports/corpus-evaluation.json reports/local-import-repeat.json` | Exit 0; byte-identical JSON |
| Snapshot/label comparison to saved pre-change evaluation | All 25 complete inputs and authored affected/unaffected/unclassified maps unchanged |
| Stable comparison of the other 24 case results | Identical |
| `git diff --check` | Passed |
| Dashboard formatting/browser tests | Not rerun; no dashboard behavior or files changed |
| Hosted CI for these edits | Not run; changes remain local and uncommitted |

The existing non-failing Starlette/httpx deprecation warning remains. Coverage was
92% overall (1,059 statements, 86 missed), with analyzer coverage 99% (301
statements, 4 missed). CLI subprocess execution is not included in this in-process
statement coverage. No performance claims or benchmarks were introduced.

Ignored reproducibility artifacts:

- `reports/local-import-milestone-before.json`: original analyzer/corpus evaluation.
- `reports/local-import-before-baseline-update.json`: improved selection with the
  intentionally stale known-miss annotation and its exit-1 discrepancy.
- `reports/corpus-evaluation.json`: final current report.
- `reports/local-import-repeat.json`: independent CLI repeat.

Final corpus digest:
`af41e279db16a3c6baa52dd0ce45d9e12d2e8166d4803bc4f7864aac05da68e8`.
Final JSON report SHA-256:
`610fdc3077e42d1c157ccad1d45ca63cadffc7612b41ce5919642852e38abe4d`.
The corpus digest includes the deliberately updated annotations; it does not
identify the analyzer code. Retain the eventual owner-created commit and pinned
environment when reproducing results.

### Owner handoff

Review `src/codeimpact/analyzer.py`, the new `tests/test_local_imports.py`, the
evaluator guard adjustment and the small metadata-only corpus diff. README,
ARCHITECTURE, CORPUS, BUILD_PLAN, PROJECT_CONTEXT and this record describe the new
boundary and actual results. The owner creates a feature branch, stages reviewed
files, commits, pushes and opens the PR. No publication has been performed here.

A separate next candidate is module-level rebinding: remove stale resolved-call
evidence in `module_rebinding`, then measure any remaining conservative fallback.
That evidence correction need not remove the recorded false positive, so do not
promise improved precision or weaken its unaffected label in advance.

## Pre-commit verification of function-local imports

A follow-up review found one additional defect in the new binding scan: a nested
definition's default value, decorator or class base can rebind the enclosing
function's import alias with an assignment expression. Skipping those headers
incorrectly retained a resolved call to the original imported function.

Added five regression cases for positional defaults, keyword-only defaults,
decorators, class bases and lambda defaults. All **five failed before the fix**
with `pytest -k nested_definition_headers`. The scan now examines definition
headers in the enclosing scope while preserving separate nested body bindings.
All **64 local-import tests** then passed. No regression was skipped or marked
as an expected failure.

Added one browser scenario, run on both desktop and mobile, which uploads the
unchanged `local_import` corpus input through the real API. It verifies the sole
selected test, the resolved three-node evidence path, the function-scoped import
edge, before/after changed-code previews, shared revision evidence and an exported
report identical to the API response. Snapshot Python remains JSON string data.
The dashboard's application code and report schemas are unchanged.

| Command / check | Observed result |
| --- | --- |
| `.venv/bin/pytest tests/test_local_imports.py --no-cov --tb=short` | 64 passed |
| `make check` | Passed: **272 application tests**, Ruff lint/format, strict mypy, TypeScript and Vite production build |
| `.venv/bin/python -m unittest discover -s scripts -p 'test_*.py' -v` | **8 maintenance tests passed** |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e` | **26 passed**, including the new upload/evidence/preview/export scenario on desktop and mobile |
| `.venv/bin/python -m pip check` | No broken requirements found |
| `make evaluate` | Exit 0; all 25 explicit baselines match |
| `.venv/bin/python -m codeimpact.evaluate --output reports/local-import-prepush-repeat.json > reports/local-import-prepush-repeat.txt` | Exit 0 |
| `cmp reports/corpus-evaluation.json reports/local-import-prepush-repeat.json` | Exit 0; byte-identical JSON |
| Comparison against `reports/local-import-milestone-before.json` | All 25 snapshots and authored label maps unchanged; the other 24 complete case reports remain identical |
| `git diff --check` | Passed |
| Git index and publication | No staged changes; no commits, pushes or PR created by the agent |
| Hosted CI for these edits | Pending the owner's commit and push |

The first browser attempt failed to launch Chromium under the local sandbox
(`EPERM` / `SIGABRT`), before browser assertions could execute. The existing
24-test suite passed with the required browser-launch permission; after adding
the new scenario, the full 26-test suite passed with the same permission. This
was an execution-environment restriction, not a failing application assertion.

The existing Starlette/httpx deprecation warning and browser environment warnings
were non-failing. Current application coverage is **92%** (1,069 statements,
86 missed); analyzer coverage is **99%** (311 statements, 4 missed). Coverage does
not establish correctness or production accuracy.

The corpus results and digests above remain unchanged after the header fix:
**23 TP, 2 FN, 6 FP, 26 TN**, plus two unclassified recommendations. All 31
recommendations pass the evaluator's evidence-path checks. Fixture injection and
runtime imports remain the two measured misses; the recorded conservative false
positives also remain outside this milestone. These are explicit analyzer limits,
not failing regression tests. The complete test suite remains the merge gate.

The milestone is ready for owner review and commit based on these local checks.
Review the added browser test along with the analyzer, regressions and documentation.
All requested changes remain unstaged and uncommitted.

## Bounded module-level rebinding — November 11, 2026

Started in `/Users/danny/Documents/ChatGPT/CodeImpact` on clean branch
`codex/module-level-rebinding` at `68ae852fdc47a76da960c59caba03afb90252907`,
the owner's merged function-local import milestone. Origin remained
`https://github.com/danielpan01/codeimpact.git`. Read AGENTS.md, README,
ARCHITECTURE, CORPUS, this validation history, the analyzer/models/evaluator,
existing regressions and `module_rebinding.json` before editing. No pre-existing
uncommitted work was present. No Git branch, index, commit, remote or identity
mutation was performed by the agent.

### Defect, failing tests and correction

The previous module alias table remembered imports but never invalidated a name
when module code reassigned, deleted or shadowed it. In the corpus example,
`from core import price` followed by `price = lambda: 42` still produced a precise
`worker.read → core.price` edge, despite the replacement binding.

Saved the original 25-case evaluation to `reports/module-rebinding-before.json`
and its console output to `reports/module-rebinding-before.txt`, before edits to
analyzer or corpus annotations. Then added `tests/test_module_rebinding.py` and ran:

```sh
.venv/bin/pytest tests/test_module_rebinding.py --no-cov --tb=short
```

**Before the analyzer change: 59 failed, 28 passed (87 tests).** Failures exposed
stale imported function/module call targets, competing imports/definitions,
module-scope compound bindings, relative/src variants, and incorrect revision
presence for invalidated calls. Passing controls included ordinary imports,
separate scopes, bare annotations and deterministic source-as-data handling.
The original 64 function-local import regressions were not edited.

The correction adds a module-scope binding audit requiring one direct import per
name and no competing binding in that scope. It traverses compound statements but
does not enter separate function/class/lambda bodies. Definition headers and lambda
defaults can bind in the enclosing scope; comprehension iteration targets do not.
Plain/chained/unpacked/annotated/augmented assignments, assignment expressions,
deletions, definition names, loop/with targets, exception names and pattern captures
are accounted for. An annotation without a value does not assign a module name.
Attribute/subscript stores do not rebind their root object name.

Ambiguous imported roots cannot resolve via the stale alias or fall through to a
guessed replacement definition. Their directly relevant diagnostics are visible.
The prior direct import edges remain conservative dependencies. Supported local
imports retain precedence within their own function. No scoring, traversal, model,
schema, stable-ID, source-safety or resource-limit changes were made.

The first corrected run passed **151 tests** (87 new plus 64 function-local).
The broader regression run then reported **271 passed, 1 failed**: the existing
evidence-specific `module_rebinding` assertion deliberately still expected
`Resolved call path`. Inspection confirmed the intended switch to fallback, after
which that expected reason was updated. The case-specific new regression also
asserts the exact fallback path, edge kinds, revision and both resulting scores.
No assertions were skipped or weakened to hide the remaining FP.

### Selection versus evidence measurements

All 25 original snapshots and authored affected/unaffected/unclassified maps and
rationales are unchanged. Every case keeps the same selected test IDs and order,
classifications and metrics. Overall counts remain **TP 23, FN 2, FP 6, TN 26**,
with two selected unclassified pairs. Precision remains **23/29 (79.3%)** and recall
**23/25 (92.0%)**. Categories remain 15 supported and 10 known limitations.

For `module_rebinding`, before and after selection is exactly:

- `tests/test_price.py::test_price` — TP.
- `tests/test_worker.py::test_read` — FP.

The independent `tests/test_control.py::test_control` remains unselected (TN).
Thus the case remains TP 1, FN 0, FP 1, TN 1.

| Evidence | Before | After |
| --- | --- | --- |
| `worker.py::read → core.py::price` call | Present in both revisions | Removed in both revisions |
| Wrapper recommendation | `test_read → worker.read → core.price` | `test_read → tests/test_worker.<module> → worker.<module> → core.<module>` |
| Wrapper reason / distance / priority | Resolved call path / 2 / 72 | Conservative module/import dependency / 3 / 23 |
| Direct affected test | Resolved `test_price → core.price`, priority 82 | Same path, priority 81 |
| Both recommendation path revisions | Both | Both |

No edge is added. Every retained edge, stable ID and per-revision evidence item
is identical to the original case report. The direct test loses one priority point
because the changed target has one fewer incoming dependent. The wrapper's changed
path uses the existing fallback starting score and distance term. These are effects
of graph correction under the **unchanged formula**, not recalibration or failure
probabilities. Warnings now identify the ambiguous module name and unresolved call.

The other **24 complete case reports are identical**, including their scores,
warnings and evidence. All **31** returned recommendations pass validation of
head-test membership, non-removed status, start/end, consecutive typed edges,
direction, revision intersection, deterministic order and resolved/fallback reason.
Separate regressions preserve a valid before-only/after-only call when only the
other revision rebinds, and retain deleted-symbol handling and stable edge IDs.

The existing FP ID and `known_limitation` category are retained. Only its FP
explanation, limitation text and feature tag change to describe the remaining
module/import fallback. No discrepancy membership or category is changed because
selection did not improve. `make evaluate` therefore passed even before those
annotation edits; the separate evidence assertion caught the explanation drift.

### Validation and reproducibility

| Command / check | Observed result |
| --- | --- |
| `.venv/bin/pytest tests/test_module_rebinding.py tests/test_local_imports.py tests/test_analyzer.py tests/test_revision_evidence.py tests/test_corpus.py tests/test_evaluation.py --no-cov --tb=short` | **272 passed**, including all 87 rebinding and 64 local-import tests |
| `make check` | **359 passed**; Ruff lint/format, strict mypy, TypeScript and Vite production build passed |
| `.venv/bin/python -m unittest discover -s scripts -p 'test_*.py' -v` | **8 maintenance tests passed** |
| `.venv/bin/python -m pip check` | No broken requirements found |
| `make evaluate` | Exit 0; all 25 explicit baselines match |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e` | **28 passed**, desktop and mobile |
| Repeated evaluation JSON and console output | Byte-identical across repeated runs using the same output path; JSON also identical to `make evaluate` output |
| Snapshot file-order and repeated analyzer-report regression | Identical after excluding only `stats.elapsed_ms` |
| Before/after comparison | All 25 snapshot/label/classification/selected-ID sets unchanged; other 24 complete case reports identical |
| `git diff --check` | Passed |
| Hosted CI for this milestone | Not run; edits remain local and uncommitted |

The added browser scenario uploads the existing rebinding case through the real
local API and checks two selected tests, the wrapper's conservative explanation,
priority 23, four-node module path, absent stale call edge, shared revision evidence,
changed-code preview and an exported report equal to the API response. The dashboard
application code is unchanged. Browser execution used the Chromium launch permission
already established as necessary in this environment; all 28 tests passed. These
browser checks exercise stored snapshot strings, not execution of their Python.

Coverage was **92% overall** (1,123 statements, 88 missed) and **98% analyzer**
(365 statements, 6 missed). The existing Starlette/httpx deprecation and browser
environment warnings were non-failing. Coverage measures executed lines, not
accuracy. No runtime accuracy, performance or hosted-CI claim is made for these edits.

Ignored local artifacts:

- `reports/module-rebinding-before.json` / `.txt`: original evaluation.
- `reports/module-rebinding-red.txt`: 59 failing / 28 passing checks before the fix.
- `reports/module-rebinding-after-code.json` / `.txt`: corrected analysis before
  metadata and evidence-expectation updates.
- `reports/module-rebinding-comparison.json`: before/after evidence and unchanged
  selection counts, with full copies of the changed case result.
- `reports/module-rebinding-focused-final.txt`, `module-rebinding-check.txt` and
  `module-rebinding-browser.txt`: final check output under `reports/`.
- `reports/corpus-evaluation.json`: final `make evaluate` result.
- `reports/module-rebinding-repeat-first.json` and `module-rebinding-repeat.json`:
  repeat reports, with identical `module-rebinding-repeat-first.txt` and
  `module-rebinding-repeat-second.txt` console output.

Final corpus SHA-256:
`41f8992ec96f473cb9bd1d0f8bd89614a42f5c49833c264f9e9f8713f09e0c94`.
Final JSON report SHA-256:
`cb04cff672f0f8cce1f80ca1ad84c3226242de8409ee7d767389a69d755d8a9c`.
The corpus hash changes because annotations changed, not because labels or sources
changed. Reproduction also needs the analyzer code and pinned environment.

### Boundaries and owner handoff

The audit is deliberately flow-insensitive: even unreachable, earlier or identical
repeated bindings can suppress a precise import. Conditional imports remain
unsupported for precise resolution. Global writes inside separate bodies,
attribute/shared-object mutations, reflective changes, runtime imports, dispatch,
re-export/closure propagation and full Python control flow remain outside this
milestone. Conservative module fallback still produces the six recorded FPs;
fixture injection and runtime imports remain the two measured misses.

For an interview: “The analyzer remembered an import even after the code replaced
it. I added a scope-aware binding check, proved the old call edge was wrong with
failing tests, and removed it. The test still appears through conservative module
fallback, so I reported better evidence without claiming better selection accuracy.”

Review analyzer.py, the new module-binding tests, the evidence assertion, the
metadata-only corpus diff and the new browser regression. README, ARCHITECTURE,
CORPUS, BUILD_PLAN, PROJECT_CONTEXT and this record describe the bounded correction.
All changes remain unstaged and uncommitted; the owner handles commit, push, PR and
merge. Reports are ignored reproducibility artifacts, not files to stage.


## Real-repository evaluation v1 — November 11, 2026

Implemented on `codex/real-repository-evaluation`, starting from
`aca764e9e3205a612898e29b065230695667fc85` (merged module-rebinding milestone).
This adds an evaluation workflow and dataset; analyzer behavior, scoring, stable
IDs, revision evidence, deleted-symbol handling, report 2.0, GitHub PR ingestion,
and dashboard design are unchanged. No commit, staging, push, PR or merge was made.

### Data and labeling procedure

Selected six actual functional source changes across MarkupSafe, ItsDangerous and
Schedule, with two changes each. Selection and eight considered/excluded changes
are recorded in `corpus/real/selection.json`; no analyzer output was used to choose
cases. This is a purposive historical pilot, not random or representative sampling.
All three repositories fit; no repository exclusion or size trimming was needed.
Two heads are merges, explicitly compared against pinned first parents. All twelve
complete recursive trees were untruncated. Each revision contains 4–18 supported
Python files and at most 77,705 source bytes, within unchanged ingestion limits.
No captured tree has excluded Python paths, symlinks or submodules. Non-Python
entries remain in tree receipts; non-Python contents other than licenses are not
part of supported snapshots.

The optional capture helper read GitHub REST commit/tree/blob objects, checked
public identity and existing network/source budgets, and retained exact source
strings, SHA-256 hashes, Git blob IDs/sizes and original licenses. Pallets licenses
are BSD-3-Clause; Schedule is MIT. All twelve license receipts match the accessible
attribution copies. No analyzed repository was cloned, checked out, installed,
imported or executed. Source, including setup/test code, remains JSON string data.

Source inspection and AST-only test discovery produced 45 affected, 123 unaffected
and 33 uncertain labels **before the first analyzer run on any of the six cases**.
All six review records remain `draft`, author Codex, reviewer/reference null.
Canonical hashes frozen at that point remain unchanged. This is an agent process
attestation, not independently verified chronology or label review. The review pack
contains all 201 definition IDs, rationales, pinned source links and complete Python
diffs; its generator does not run the analyzer. Inherited contexts and C-extension
variants remain uncertain where Python-only inspection is insufficient. The unit is
a test definition per change, not an expanded pytest item or runtime failure.

The first evaluation, with empty discrepancy maps, exited nonzero. After inspecting
recommendations, the observed FP IDs/explanations and selected-unclassified IDs were
recorded as deliberate baselines. The frozen labels, source snapshots and analysis
outputs were compared before/after this metadata update and are identical. There
was no analyzer tuning. All six cases remain `known_limitation`.

### Observed results

| Case | Selected / discovered | TP | FP | FN | TN | Unclassified total / selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| itsdangerous_fips | 33 / 37 | 29 | 4 | 0 | 4 | 0 / 0 |
| itsdangerous_future | 20 / 44 | 7 | 2 | 0 | 17 | 18 / 11 |
| markupsafe_format_map | 22 / 23 | 1 | 14 | 0 | 0 | 8 / 7 |
| markupsafe_striptags | 22 / 23 | 1 | 15 | 0 | 0 | 7 / 6 |
| schedule_repr | 38 / 38 | 3 | 35 | 0 | 0 | 0 / 0 |
| schedule_tags | 36 / 36 | 4 | 32 | 0 | 0 | 0 / 0 |
| **Overall** | **171 / 201** | **45** | **102** | **0** | **21** | **33 / 24** |

Draft-label precision is 45/147 (30.6%); recall is 45/45 (100%), conditional on the
classified drafts. Selected IDs and all classifications are present in the JSON;
[REAL_EVALUATION.md](REAL_EVALUATION.md) also lists every selected ID. Explanations:
48 resolved paths, 116 conservative module/import paths, 7 changed tests. Every
recommendation passed the existing typed path, caller-to-dependency direction,
changed endpoint, stable edge ID, source range and revision-evidence checks.

The main measured mistakes are broad module/test-module fallback and class-level
fingerprints. `Markup` construction reaches a changed class even when the called
method is unrelated; Schedule selects every discovered test in both cases.
“Resolved call path” does not guarantee feature-level relevance. The 33 uncertain
labels, seven changed-test selections, correlated case-test pairs and nonrandom
sample prevent general accuracy claims. No upstream assertion failures, FIPS runtime
behavior, production performance, hosted CI or deployed integration is asserted.

### Verification

Commands were run from the project root, except the browser suite:

```sh
.venv/bin/pytest tests/test_real_evaluate.py --no-cov
make check
make evaluate
make evaluate-real
.venv/bin/python -m codeimpact.real_evaluate --output reports/real-repeat.json
cd web && npm run test:e2e
```

The focused suite covers offline operation, source-as-data imports/process guards,
exact-repeat determinism, complete denominator accounting, deliberate baseline drift,
output containment and atomic replacement (including hard links and failed writes),
source/tree/license/pin/label tampering, duplicate keys/paths, missing or symlinked
metadata, per-file/aggregate bounds, fabricated review status, invalid evidence
paths, source-only review generation, and mocked recapture of three stored upstream
object sets. The initial test collection failed before the new module existed;
all final workflow/failure-mode regressions pass.

Final results: **34 focused tests passed; 393 Python tests passed** in `make check`,
with Ruff lint/format, strict mypy and TypeScript/Vite production build also passing.
**28 Playwright tests passed**, covering desktop and Pixel 7 layouts against isolated
local servers. Chromium used the required local launch permission. Browser tests
exercise existing dashboard behavior; no dashboard code was changed. Existing
Starlette/httpx deprecation and React Flow/environment warnings were non-failing.

Both final real reports are byte-identical, excluding only embedded analyzer
`stats.elapsed_ms` via the unchanged evaluator. No timestamps or other volatile
fields are removed. The source-only review pack was regenerated and matched exactly.

- Real dataset digest: `9fd07dda75c07067d2f19a9a5202281748d68791832ffe3a0e8d71f40ed64e57`.
- Real corpus digest: `94776d2b16538e5bc837773f4dc4259e84dd804329f4e7be61092ba9fd4ad836`.
- Real report SHA-256: `802054f1bf9b460653ca5da211e19b0c6da841618922de05432fcd0e2beaf32c`.

The original 25 authored case files have **no diff from starting HEAD**. Their
complete before/after evaluation JSON is byte-identical: TP 23, FN 2, FP 6, TN 26,
plus two unclassified selections. Corpus digest remains
`41f8992ec96f473cb9bd1d0f8bd89614a42f5c49833c264f9e9f8713f09e0c94`;
report digest remains
`cb04cff672f0f8cce1f80ca1ad84c3226242de8409ee7d767389a69d755d8a9c`.

Ignored local artifacts: `reports/real-capture/*.json`, `real-first-evaluation.json`,
`real-first-evaluation.txt`, `real-authored-before.json`, `real-authored-before.txt`,
`real-authored-after.txt`, `real-focused.txt`, `real-check.txt`, `real-browser.txt`,
`real-evaluation.json`, `real-evaluation.txt`, `real-repeat.json`, `real-repeat.txt`.
The checked-in dataset, review pack and result document reproduce the workflow
without those artifacts or network access.

Offline provenance checks establish consistency with recorded trees and hashes;
they do not reconstruct raw commit objects, verify commit signatures or authenticate
GitHub afresh. See [the full protocol](../corpus/real/README.md) for this trust
boundary, limits and the human review procedure. Independent label review remains
outstanding by design. All milestone changes are left unstaged and uncommitted.

## Scoped class/module selection refinement — November 11, 2026

This is a user-requested follow-up to real-repository evaluation v1, in the same
unstaged working tree starting at `aca764e9e3205a612898e29b065230695667fc85`.
The earlier section records the initial unchanged-analyzer measurement; the
results below supersede it for the current implementation. No commit, staging,
push, PR or merge was performed.

### Change and regression evidence

`selection.py` separates full AST display fingerprints from propagation seeds.
Body-only aggregate classes no longer imply constructor impact. Aggregate-only
module fallback is filtered through bounded possible source references. Actual
initialization changes, parse failures and constructor changes retain conservative
propagation. The helper uses AST data only and never creates a precise call edge
from an uncertain method spelling. Scoring, stable IDs, edge direction, deletion
handling, schemas and dashboard design are unchanged. See
[Architecture](ARCHITECTURE.md#scoped-aggregate-fallback) for the exact boundaries.

The first regression run failed **15 tests** before implementing the filter
(`reports/selection-red.txt`). Additional safety checks exposed four more protocol
gaps before correction: `str` falling back to `__repr__`, container element
representation, shadowed builtins and unmodeled operator protocols
(`reports/selection-protocol-red.txt`). All **41 selection regressions** now pass.
Coverage includes sibling/test-body edits, method additions/deletions, constructor
changes, direct/local receivers, properties, fluent factories, field/property
name collisions, callbacks, callable aliases, conditional and inherited members,
initialization/default/decorator effects, parse failures, parameter rebinding,
foreign field writes, external bases/custom allocation, local imports, protocol
fallbacks and reference-budget exhaustion. Unsupported special-method changes and
exhausted symbol budgets retain broad fallback with visible warnings.

The first full application run exposed expected stale discrepancy and evidence
assertions. Those were updated only after inspecting actual recommendations; no
source or affected/unaffected/uncertain label was changed. The final check also
caught a mypy variable-type conflict in the new protocol guard; it was corrected
before rerunning the complete check successfully.

### Actual measured results

| Dataset | Before selection | Current selection | Current TP | FP | FN | TN | Unclassified total / selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored 25 cases | 31 | 25 | 23 | 0 | 2 | 32 | 2 / 2 |
| Real 6 cases | 171 | 60 | 45 | 4 | 0 | 119 | 33 / 11 |

The authored refinement removes six FPs across `module_overselection`,
`module_rebinding`, `shadowed_names`, `conditional_definitions` and
`inherited_dispatch`. The first three become supported demonstrations: 18 supported
and 7 limitation cases overall. Conditional and inherited references remain
conservative. Fixture injection and runtime imports remain the same two misses.

The real refinement removes **98 of 102 FPs**: all 29 MarkupSafe, all 67 Schedule,
and both timestamp-case FPs. Four FIPS default-initialization FPs remain:
`TestSerializer.test_fallback_signers`, `TestSigner.test_digest_method`,
`TestSigner.test_invalid_separator`, and `test_abstract_algorithm`. These need
argument-sensitive constructor/factory and early-exit analysis; the current filter
does not claim it. No label editing or case-specific suppressions hide them.
All 45 affected drafts remain selected. Current reasons: 6 resolved call paths,
47 conservative module/import paths and 7 changed tests.

Real draft-label precision is 45/49 (91.8%), recall 45/45 (100%). Authored precision
is 23/23 (100%), recall 23/25 (92.0%). The 33 uncertain real labels remain in the
report; none was moved to improve a denominator. The real cases informed this fix
and are now development/regression data, not an unseen accuracy benchmark. All six
review statuses remain draft; no upstream runtime failures or independent label
review are claimed. Full application tests remain the merge gate.

### Commands and verification

Run from the project root, except the browser command:

```sh
.venv/bin/pytest tests/test_selection_precision.py tests/test_module_rebinding.py \
  tests/test_evaluation.py tests/test_real_evaluate.py --no-cov -q
make check
make evaluate
make evaluate-real
.venv/bin/python -m codeimpact.evaluate --output reports/selection-authored-repeat.json
.venv/bin/python -m codeimpact.real_evaluate --output reports/selection-real-repeat.json
.venv/bin/python scripts/review_real.py > reports/selection-label-review.md
cd web && npm run test:e2e
```

- **220 focused regressions passed.**
- **`make check` passed:** Ruff lint/format, strict mypy, **434 Python tests**,
  and TypeScript/Vite production build. Observed statement coverage: 94%; coverage
  is not a correctness or accuracy claim. One existing Starlette/httpx deprecation
  warning was non-failing.
- **`make evaluate` and `make evaluate-real` passed**, with no baseline drift and
  every recommendation's typed paths and revision/source evidence validated.
- **30 Playwright tests passed**, across desktop and Pixel 7 layouts against
  isolated local servers. The rebinding browser regression now checks that the
  unrelated wrapper is absent while import graph evidence remains. A new class
  method regression checks one conservative recommendation, visible full changes,
  source preview and exact JSON export on both layouts. Chromium used its required
  local launch permission; no dashboard production code changed.
- Both evaluation reports are **byte-identical on repeat**. Only embedded analysis
  `stats.elapsed_ms` is excluded. Reversing base/head snapshot file insertion order
  also produces identical complete stable analyses for all 31 cases.
- All 31 source snapshots and affected/unaffected/unclassified maps match their
  pre-refinement records. All graph nodes/edges, `changed`, `removed`, `changes`
  and `source_files` also match exactly. Scores may change when selected paths
  change, but the formula and graph dependent counts do not.
- The regenerated 201-label review pack is byte-identical. Real provenance, exact
  pins, complete tree/source hashes, licenses and frozen label hashes still pass
  the offline loader. No upstream code was executed/imported/installed/checked out.

[The historical baseline](../corpus/selection-baseline-v1.json) retains original
annotations, selected IDs, classification counts and source/label hashes for both
datasets. Active baselines deliberately remove fixed FP annotations and update
uncertain-selection lists and limitation explanations; none was accepted silently.
The corpus/dataset digests change because those annotations are part of the digest.

| Artifact | SHA-256 |
| --- | --- |
| Authored corpus | `33ff141b4817c94c7bb2dccf01ae4aa7cd7722ef6ce2de8e44ddf7afe540629d` |
| Authored report | `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b` |
| Real corpus | `ed5d8ae64a1d372792408baab537bc347bb7e80ede86766974400f4e7bcb1f72` |
| Real dataset | `fafaf7e886d99f2fc0c47378314c86865b8b8843f9138af032c8fe2daa89882a` |
| Real report | `3bfac5389b252016355396cda5a03e73353b6201744173e572e6247c03b707fa` |

Ignored local artifacts: `reports/selection-before-*.json`, `selection-red.txt`,
`selection-protocol-red.txt`, `selection-focused.txt`, `selection-focused-all.txt`,
`selection-check.txt`, `selection-browser.txt`, `selection-evaluate*.txt`,
`selection-*-repeat.json`, `selection-preservation.json`, `selection-label-review.md`.
The final preservation record contains exact hashes and comparisons. Final
`git diff --check` passed; the index is empty and HEAD remains the starting commit.
All edits, including the earlier real-evaluation workflow, are unstaged/uncommitted.

## Bounded constructor/factory argument tracking — November 12, 2026

Implemented at the user's request to remove the four remaining ItsDangerous
recommendations after the class/module selection refinement. Starting HEAD remains
`aca764e9e3205a612898e29b065230695667fc85`; all preceding work and this follow-up are
unstaged/uncommitted. The previous section is the intermediate 60-selection record.

### Implementation and boundaries

The new `arguments.py` performs bounded AST data-flow queries for changes confined
to supported class-default bindings. It tracks supplied positional/keyword values,
known argument expansions, partial factories, wrapper calls, stored option mappings,
known collection iteration, and source-level early exceptions. Both revisions must
support exclusion. The graph and evidence remain unchanged; separate per-module
traversals preserve recommendations justified by other changed sources.

Pure local pytest factory providers (including known `request.param` alternatives)
and direct literal data providers can supply values. This is narrower than general
fixture injection. The original authored injection miss remains unchanged.
Explicit standard-library digest references can be recognized as non-None callable
values without importing or calling them; arbitrary external settings cannot.
An added passive helper import from an already-imported module no longer creates
an independent all-tests fallback. Other initialization effects stay conservative.

Unknown arguments, imported values, callables, iteration counts, source/unknown
implicit protocols, escaping objects, unsupported mutation/flow and exceeded
budgets retain recommendations. The applicability check declines descriptor
construction, custom `staticmethod`, class creation hooks, unsupported bases and
other module changes. Limits are documented in
[Architecture](ARCHITECTURE.md#bounded-constructor-and-factory-arguments). No
analyzed source, dependency, fixture or upstream test was executed/imported/installed
or checked out. No repository/test names are used for suppression.

### Regression development and observed outcomes

The initial regression run, before changing the analyzer, had **9 failures and
12 passes** (`reports/arguments-red.txt`). It covered explicit/positional/expanded
arguments, default/None/unknown controls, wrappers and partials, local parameterized
factory providers, stored factory options, fallback dictionaries, early exceptions,
rebinding, before/head preservation, other initialization effects, and the exact
four real false positives. Additional failing controls were added for passive-helper
imports, unknown imported values, implicit protocols, branch mutation, descriptor
and custom decorator effects, local-import timing, unknown iterations and comparisons. A further failing control verifies that a helper
import cannot hide a change in module initialization order.

All **47 argument regressions** now pass, also covering query budgets, source-as-data,
repeatability, keyword-only arguments and deep alias chains. Later failing controls
cover captured constructor defaults, shared mutable function defaults and unchanged
module/class initialization effects. These cases retain conservative fallback;
nonliteral defaults are not recreated or guessed. Effectful definition headers
and arbitrary surrounding initialization decline the exclusion filter. A full run before the
baseline update failed only the three stale real-evaluation expectations. The
updated drift test deliberately restores an obsolete FP annotation and still
requires a nonzero evaluator exit; improvements are not silently accepted.

| Dataset | Selected before | Selected now | TP | FP | FN | TN | Unclassified total / selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored 25 cases | 25 | 25 | 23 | 0 | 2 | 32 | 2 / 2 |
| Real 6 cases | 60 | 56 | 45 | 0 | 0 | 123 | 33 / 11 |

All four former `itsdangerous_fips` FPs are excluded:

- `TestSigner.test_digest_method`: explicit MD5 survives the partial factory,
  constructor and nested algorithm construction; no changed default is read.
- `TestSerializer.test_fallback_signers`: visible serializer factory variants,
  signer options and fallback dictionaries all supply explicit digests.
- `TestSigner.test_invalid_separator`: known byte membership establishes an early
  source-level exception before default lookup.
- `test_abstract_algorithm`: the unrelated abstract class/method does not consume
  the edited defaults.

The FIPS case now selects **29/37**, TP 29 / FP 0 / FN 0 / TN 8. The other five
real cases retain identical analysis reports. Overall reasons are 6 resolved call
paths, 43 conservative module/import paths and 7 changed tests. All 45 affected
labels remain selected; all 33 uncertain labels and their 11 selections are unchanged.
Classified draft-label precision and recall are both 45/45. These are regression
results on cases used to develop the fix, not independently reviewed labels,
production accuracy, runtime failures or an unseen benchmark. Existing fixture
injection and runtime-import misses remain in the authored totals.

### Final verification

Commands from the project root, except the browser suite:

```sh
.venv/bin/pytest tests/test_arguments.py tests/test_selection_precision.py \
  tests/test_module_rebinding.py tests/test_evaluation.py tests/test_real_evaluate.py --no-cov
make check
make evaluate
make evaluate-real
PYTHONHASHSEED=17 .venv/bin/python -m codeimpact.real_evaluate \
  --output reports/arguments-real-repeat.json
PYTHONHASHSEED=31 .venv/bin/python -m codeimpact.evaluate \
  --output reports/arguments-authored-repeat.json
.venv/bin/python scripts/review_real.py > reports/arguments-label-review.md
cd web && npm run test:e2e
```

- **267 focused regressions passed**; the new argument file contributes 47.
- **`make check` passed:** Ruff lint/format, strict mypy, **481 Python tests**, and
  TypeScript/Vite production build. Statement coverage was 93%; it is not an
  accuracy claim. One existing Starlette/httpx deprecation warning was non-failing.
- **Both evaluations passed** with zero baseline drift. All typed evidence paths,
  source ranges, revision provenance, pins, complete source/tree hashes, licenses
  and frozen label hashes pass their existing validations.
- **32 Playwright tests passed**, desktop and Pixel 7. The additional regression
  checks that an explicit constructor override is excluded, the default user retains
  its existing resolved class path in both revisions, changed-source preview works,
  and exported JSON equals the API response. No dashboard production code changed.
- Repeat reports are **byte-identical**, including different hash seeds. Reversing
  snapshot file order also yields identical stable analyses for all 31 cases.
  Only the already-documented `stats.elapsed_ms` field is omitted.
- All 31 source/label maps, graph nodes/edges, changed and removed IDs, change ranges
  and full source-evidence records match the preceding milestone exactly.
  The entire authored evaluation JSON is byte-identical. The other five complete
  real case analyses are identical; only FIPS recommendation/impact propagation
  changes. Scoring formulas, report schemas and stable IDs are preserved.
- The regenerated 201-label review pack is byte-identical. Review statuses remain
  draft. Only the FIPS discrepancy map and limitation explanation were deliberately
  updated. The historical archive now also retains the intermediate four-FP baseline.

| Artifact | SHA-256 |
| --- | --- |
| Authored corpus | `33ff141b4817c94c7bb2dccf01ae4aa7cd7722ef6ce2de8e44ddf7afe540629d` |
| Authored report | `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b` |
| Real corpus | `cc295683bb432a32bc554cfc2dd3b31dd1ac6dbc83ea4e1e2eb417c5060c67f3` |
| Real dataset | `bcc3c986a75f83baacfd7348e4ed2d7394cfb03a299b147138010a0ea0c69bec` |
| Real report | `258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae` |

Ignored local evidence includes `reports/arguments-before-*.json`, `arguments-red.txt`,
`arguments-*-red.txt`, `arguments-focused.txt`, `arguments-focused-all.txt`,
`arguments-check.txt`, `arguments-browser.txt`, `arguments-evaluate*.txt`,
`arguments-*-repeat.json`, `arguments-preservation.json`, and `arguments-label-review.md`.
Final `git diff --check` passed, the index is empty, and HEAD is unchanged. No commit,
push, PR, branch creation or merge was performed.

## Original fresh-repository evaluation v2 and regression gates — November 12, 2026

Implemented on `codex/fresh-repository-validation` from merged reference
`bef99db1bbc144ac399ecb3f537269293fe3f22e`. The work adds evaluation data and gates;
**analyzer behavior, scoring, app report contracts and dashboard are unchanged**.
No commits, staging, pushes, PRs or merges were performed for this milestone.

### Source selection, labels and first measurement

The pre-analysis protocol selected two localized source changes each from
Atomicwrites, Python Slugify and Cachetools, all previously absent from v1.
Ten considered changes were excluded for documented documentation/release/test-only,
duplicate-merge or broad-refactor reasons. This is purposive small-project sampling,
not random or newest-two sampling. All six changes fit the original limits.
The existing bounded capture script read exact commit/tree/blob objects over HTTPS,
including full supported before/after Python trees and MIT license bytes. No
repository was checked out, imported, installed or executed. No snapshot was trimmed.

Source inspection produced **581 definition labels: 109 affected, 450 unaffected,
22 uncertain**. All six review statuses remain draft, author Codex, with no human
reviewer claimed. Complete sources, label/selection hashes, six frozen engine/source
hashes and the source-only review pack were recorded before the first analysis.
The pre-analysis `frozen-inputs.json` file SHA-256 is
`3cf5b6d90e1d04e2b1b0632b3fd68ce6f3f34e4958a69344ef0669a20e4c210c`.
Hashes attest to integrity and recorded procedure, not independent certification.

The first evaluator run exited 1 against deliberately empty discrepancy annotations.
`corpus/real-v2/first-run.json` preserves first measured IDs, counts, classifications,
reason counts, stable analysis hashes, original drift messages and raw-report hash.
Only discrepancy maps, expected uncertain selections and limitation explanations
were then deliberately annotated. Source/label/provenance/review-pack hashes remain
unchanged. No analyzer tuning or replacement of difficult cases occurred.

| Dataset | Selected | TP | FP | FN | TN | Uncertain total / selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored 25 | 25 | 23 | 0 | 2 | 32 | 2 / 2 |
| Real v1 six | 56 / 201 | 45 | 0 | 0 | 123 | 33 / 11 |
| Fresh v2 six | 362 / 581 | 65 | 284 | 44 | 166 | 22 / 13 |

V2 explanation totals: 6 resolved paths, 349 conservative module/import paths,
7 changed tests. Precision is 65/349 (18.6%); recall 65/109 (59.6%) against classified
draft labels. Per-case/repository IDs, metrics, pins, coverage, concrete mistakes and
interpretation are in REAL_EVALUATION_V2.md and generated reports. V2 is kept separate
from both existing datasets; passing a recorded baseline does not remove mistakes.

### Workflow and failure-mode verification

The new `fresh_evaluate.py` reuses `evaluate_real` and its typed evidence validation.
The existing CLI accepts an evaluator/default paths so both workflows share output
protection and atomic writes. It adds an explicitly versioned fresh extension 1.0;
existing dataset wrapper 1.0, evaluation 1.0 and analysis 2.0 remain unchanged.
The v2 gate checks frozen source/label/engine receipts, complete provenance, all
recommendation evidence, recorded discrepancy annotations and the first measured
selections/classifications/analysis hashes. Metadata limits include added receipts
and the source-only review pack. Original data/report hashes have a preservation test.

28 new workflow tests cover incomplete or altered snapshots, missing/overlapping
labels, coordinated label-hash rewrites, truncated provenance, parent/license
mismatch, invalid review claims, frozen-source inventory/path tampering, changed
engine/review bytes, metadata limits, symlink/missing first-run receipts, malformed
evidence, baseline drift, protected output, offline/source-as-data execution,
reordered inputs, original data/report preservation, and CI gate presence.
The first workflow test invocation failed collection because the new module did not
yet exist (`reports/v2-workflow-red.txt`); the implemented failure-mode suite passes.

Observed commands:

```sh
.venv/bin/pytest tests/test_fresh_evaluate.py tests/test_real_evaluate.py \
  tests/test_corpus.py tests/test_evaluation.py --no-cov
make check
make evaluate
make evaluate-real
make evaluate-real-v2
PYTHONHASHSEED=17 .venv/bin/python -m codeimpact.evaluate \
  --output reports/v2-repeat-authored.json
PYTHONHASHSEED=31 .venv/bin/python -m codeimpact.real_evaluate \
  --output reports/v2-repeat-v1.json
PYTHONHASHSEED=47 .venv/bin/python -m codeimpact.fresh_evaluate \
  --output reports/v2-repeat-fresh.json
.venv/bin/python scripts/review_real.py --corpus corpus/real-v2 \
  > reports/v2-review-repeat.md
cd web && npm run test:e2e
```

- **509 Python tests passed**, including **28 new v2 workflow tests**; the combined
  focused evaluator/corpus suites passed **143 tests**.
- `make check` passed Ruff lint/format, strict mypy, pytest and the TypeScript/Vite
  production build. One existing Starlette/httpx deprecation warning was non-failing.
- **32 Playwright tests passed** on desktop and Pixel 7 using isolated local servers.
  No dashboard behavior or upstream runtime tests were changed/executed.
- **All three evaluations passed** with matching recorded mistakes. Offline tests
  forbid socket connections, subprocesses and imports of the three analyzed packages.
- All three report JSON files are **byte-identical** across repeat runs/different
  hash seeds. Reversing snapshot file order yields identical stable analyses for
  **all 37 cases**. Only the existing `stats.elapsed_ms` field is omitted.
- All original authored/v1 dataset files, historical baselines and stable reports
  remain byte-identical. Frozen analyzer/selection/argument/model/ingestion source
  hashes match the reference commit. The 581-label review pack regenerates identically.
- CI is configured with all three offline commands, using pinned local data and no
  capture step. These uncommitted workflow changes have not run on GitHub; the checks
  above were executed locally. Remote CI must pass after the user's eventual push.

| Stable artifact | SHA-256 |
| --- | --- |
| Authored report (unchanged) | `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b` |
| V1 report (unchanged) | `258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae` |
| Fresh v2 report | `ec86ffd62cedcdd19c97e1287f6902355e250ecb1b0e7dc0321d3afe555749ed` |

Ignored local evidence: `reports/v2-capture/`, `v2-first-report.json`,
`v2-first-run.txt`, `v2-check.txt`, `v2-browser.txt`, `v2-focused.txt`,
`v2-evaluate*.txt`, `v2-repeat-*.json`, `v2-review-repeat.md`, and
`v2-verification.json`. Initial results and all pinned source/provenance inputs needed
for offline reproduction are retained in the versioned dataset, not only reports/.

### Remaining work

The 44 v2 misses are partial-bound modern Slugify calls; recommended next work is
bounded module-level `functools.partial` call binding with ambiguity/rebinding guards.
The 284 false positives expose separate dispatcher-argument and protocol-fallback
limitations. Independent human label review remains outstanding, as do the authored
fixture-injection/runtime-import misses. No omitted test is certified safe to skip.
Future analyzer or reviewed-label work must preserve the initial v2 measurement and
explicitly version its new reference/baseline instead of silently updating this gate.

Final diff validation passed; the index is empty and HEAD remains the reference.
All milestone changes are unstaged and uncommitted.

## Bounded module-level partial binding — November 12, 2026

Implemented after the original v2 measurement above, at the user's request to
repair the Slugify misses. This changes bounded call resolution, so v2 is now
**development/regression data**. It is not fresh validation of this fix. All labels
remain agent drafted; no upstream code or tests were executed and no human review
or runtime failure evidence is claimed.

### Implementation and regression development

`partial_bindings.py` recognizes single direct module assignments to imported
`functools.partial`, including aliases and annotated assignments. Targets are plain,
undecorated functions reached through direct/relative imports, module aliases,
`src/` layouts, same-module definitions and bounded package re-exports. Slugify's
wildcard package exports require a complete static export inventory and a unique
target; dynamic or competing exports are declined. Ordinary call resolution is
otherwise unchanged. No synthetic nodes or invocation edges at construction are added.

The new call edge retains the actual call-site range, underlying function range
and a textual partial-binding location. Source order, module and lexical shadowing,
rebinding/deletion, conditional imports/bindings, wildcard uncertainty, dynamic
arguments/targets, import cycles and local stdlib shadowing have regression controls.
Unsupported/rebound/conditional/chained candidates cannot fall through to a same-named
function. Before-only and deleted-target evidence remains valid. Stable IDs, edge
direction, report 2.0, scoring formula and selection/argument code are unchanged.
The new graph can change scores; heuristic scores remain non-probabilistic.

Initial tests ran before implementation: **15 failed, 33 passed**, including both
real Slugify misses (`reports/partial-red.txt`). A final ambiguity review added five
controls; four reproduced the same-name fallthrough before the guard was tightened
(`reports/partial-ambiguity-red.txt`). Final focused suite: **72 passed**. No labels
were modified to make these regressions or evaluations pass.

### Preserved and current measurements

| Dataset / baseline | Selected | TP | FP | FN | TN | Uncertain total / selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored 25 (unchanged) | 25 | 23 | 0 | 2 | 32 | 2 / 2 |
| Real v1 six (unchanged) | 56 / 201 | 45 | 0 | 0 | 123 | 33 / 11 |
| Original v2 `bef99db` (preserved) | 362 / 581 | 65 | 284 | 44 | 166 | 22 / 13 |
| Current v2 `module-partial-v1` | 413 / 581 | 109 | 291 | 0 | 159 | 22 / 13 |

All **44 Slugify false negatives** are now selected. The fix also exposes **seven
additional false positives**, explicitly recorded: four case/test pairs reject
invalid arguments before the changed helper, and three ASCII-case calls use
`allow_unicode=True` to bypass transliteration. Existing 284 false positives remain.
See REAL_EVALUATION_V2.md for their exact IDs, per-case/repository counts and examples.
Current precision is 109/400 (27.25%) and recall 109/109 (100%) against classified
draft labels. Explanation totals are 58 resolved paths, 348 conservative paths and
7 changed tests. All 22 uncertain IDs remain counted: 13 selected, 9 unselected.

Every original authored/v1/v2 file remains byte-identical, including v2's 24 original
files, source/labels/provenance, discrepancy annotations, review pack, frozen engine
receipt and first measurement. Current results and current engine hashes are stored
separately in `corpus/real-v2/baselines/module-partial-v1.json`; no automatic baseline
update command was added. The final ambiguity guard changed only the current source
hash: a direct measurement comparison confirmed unchanged selections and evidence
before that hash was deliberately updated.

The current gate validates original input/annotation/first-run hashes and the current
seven-file engine inventory. Only discrepancy category/maps/limitations may be
applied as in-memory overlays; labels and snapshots cannot be overlaid. The active
measurement and discrepancy maps must both match. Fresh extension **2.0** reports
current and original summaries separately, with `first_measurement_matches: false`
and `current_measurement_matches: true`. The original analyzer is retained as a
recorded first measurement, not claimed to be rerun by the current command. Analysis
2.0, evaluation 1.0 and dataset-wrapper 1.0 remain unchanged.

### Final verification of the completed change

Observed on the final source:

```sh
.venv/bin/pytest tests/test_partial_bindings.py --no-cov
make check
make evaluate
make evaluate-real
make evaluate-real-v2
PYTHONHASHSEED=17 .venv/bin/python -m codeimpact.evaluate \
  --output reports/partial-repeat-authored.json
PYTHONHASHSEED=31 .venv/bin/python -m codeimpact.real_evaluate \
  --output reports/partial-repeat-v1.json
PYTHONHASHSEED=47 .venv/bin/python -m codeimpact.fresh_evaluate \
  --output reports/partial-repeat-v2.json
cd web && npm run test:e2e
```

- **587 Python tests passed**, including **72 partial-binding regressions** and
  **34 v2 workflow tests**. One existing Starlette/httpx deprecation warning remains
  non-failing. Ruff lint/format, strict mypy and TypeScript/Vite production build passed.
- **32 Playwright tests passed** on desktop and Pixel 7. No dashboard changes were made.
- **All three evaluation commands exited 0** against their deliberate baselines.
  Passing preserves the recorded mistakes; it does not establish safe test skipping.
- All three stable report files match byte-for-byte on repeated runs with different
  hash seeds. A separate seed-73 run reversed snapshot file order and reproduced
  stable analysis for **all 37 cases**. Only existing `analysis.stats.elapsed_ms` is
  excluded. Authored/v1 reports still match their original hashes exactly.
- Source/provenance/evidence validation, original-v2 preservation, baseline-drift
  rejection, offline/source-as-data guards and source-only review regeneration pass.
  Selection, argument tracking, models and GitHub ingestion source bytes are unchanged.
- Local checks passed; remote GitHub CI has not run on these uncommitted changes.
  The existing CI configuration includes all three offline evaluations and browser tests.

| Final stable artifact | SHA-256 |
| --- | --- |
| Authored report (unchanged) | `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b` |
| V1 report (unchanged) | `258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae` |
| Current v2 report | `efe5413cdb4c73b554f5d526d0947f597ea71b5588768969a8198a84985885ed` |

Ignored local verification artifacts include `reports/partial-{red,ambiguity-red,
focused,check,browser,determinism}.txt`, `partial-evaluate-*.txt`,
`partial-repeat-*.json`, `partial-verification.json`, `partial-before-files.json`
and before-report copies. Versioned baseline receipts contain the results needed
by offline CI. Final Git checks confirm an empty index and unchanged HEAD `bef99db`;
all work remains unstaged and uncommitted.

### Remaining boundaries and next work

This milestone binds the underlying callable; it does not evaluate arbitrary factories,
imports, execution order, monkeypatches, dynamic dispatch or argument-dependent paths.
Function-local/imported/nested partial bindings, constructors and bound methods remain
outside this resolver. The two authored misses (fixture injection and runtime imports)
and Cachetools fallback over-selection remain. Recommended next work is bounded
argument-sensitive reachability for ordinary/partial calls, starting with the seven
newly exposed early-validation/unicode-bypass controls. Preserve both v2 baselines and
all labels; independent human review remains outstanding.

## Bounded argument-sensitive call filtering — November 12, 2026

Implemented at the user's request to remove the seven false positives introduced by
partial binding. All seven case/test pairs are now excluded, while all 109 affected
v2 selections remain. The original and partial-binding v2 baselines are preserved;
this section records a third measurement. V2 remains development/regression data,
with agent-drafted labels and no independent review or upstream runtime evidence.
Analyzed source was read as data; no upstream code or tests were executed.

### Implementation and regression development

`call_arguments.py` follows existing resolved call sites using bounded literal and
parameter bindings, partial captures, keyword overrides, forwarded options,
supported branch guards and early returns/raises. Filtering requires the complete
changed module difference to consist of existing undecorated function bodies. Both
revisions and every relevant call site must support exclusion. Reaching an edited
function retains its dependency; this does not infer whether an edited line runs.

Only test-to-function call contributions to selection are filtered. Serialized
graph nodes, edges, IDs, direction, change records, source evidence and the scoring
formula remain unchanged. Module/import fallback remains conservative. Twenty
retained ASCII-case recommendations now use the modern branch instead of the
legacy branch, with unchanged scores, distances and revision classifications.

Unknown bindings, mutable defaults, modified/escaping options, mutable partial
captures, unsupported control flow, callbacks, recursion, customized functions and
exhausted budgets retain the existing path. Limits are 2,000 query steps, 16 nested
callable levels and 64 carried arguments/collection items. General dynamic dispatch,
implicit protocols and external monkeypatching remain outside this bounded query.
Internal call metadata does not change analysis report schema 2.0.

The first regression run preceded implementation: **9 failed, 20 passed**
(`reports/dispatch-red.txt`). Additional failure-mode regressions caught mutable
options/defaults, callable escape/customization, invalid bindings and conservative
fallback boundaries during development. Final coverage includes **61 call-argument
tests** and **five additional v2 gate tests**, including previous-baseline tampering,
a missing previous receipt and the required new source hash. No labels were changed.

### Preserved and current measurements

| Dataset / baseline | Selected | TP | FP | FN | TN | Uncertain total / selected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Authored 25 (unchanged) | 25 | 23 | 0 | 2 | 32 | 2 / 2 |
| Real v1 six (unchanged) | 56 / 201 | 45 | 0 | 0 | 123 | 33 / 11 |
| Original v2 `bef99db` (preserved) | 362 / 581 | 65 | 284 | 44 | 166 | 22 / 13 |
| V2 `module-partial-v1` (preserved) | 413 / 581 | 109 | 291 | 0 | 159 | 22 / 13 |
| Current v2 `argument-guards-v1` | 406 / 581 | 109 | 284 | 0 | 166 | 22 / 13 |

The seven removed recommendations comprise four case/test pairs that reject invalid
arguments before the changed helper and three ASCII-case unicode bypasses. Exact
IDs and per-case/repository counts are in [REAL_EVALUATION_V2.md](REAL_EVALUATION_V2.md).
Current explanation totals are **51 resolved paths, 348 conservative paths and
7 changed tests**. Precision is 109/393 (**27.74%**) and recall 109/109 (**100%**) against
classified draft labels. All 22 uncertain IDs remain counted: 13 selected, 9 unselected.
No new false positives or false negatives appeared relative to the partial baseline.

Every pre-existing corpus file remains byte-identical, including all 25 prior v2
files, both measurement receipts, snapshots, labels, provenance, discrepancy
annotations and the review pack. The new baseline is separately recorded at
`corpus/real-v2/baselines/argument-guards-v1.json`, with eight current engine source
hashes and the previous baseline's byte hash. The gate checks both historical
receipts and current measurements; it never automatically accepts drift. Fresh
wrapper **3.0** exposes original, previous and current summaries separately, with
`first_measurement_matches: false` and `current_measurement_matches: true`. Analysis
2.0, evaluation 1.0 and dataset-wrapper 1.0 remain unchanged.

### Final verification of the completed change

Observed on the final source:

```sh
.venv/bin/pytest tests/test_call_arguments.py tests/test_partial_bindings.py \
  tests/test_arguments.py --no-cov
.venv/bin/pytest tests/test_fresh_evaluate.py --no-cov
make check
make evaluate
make evaluate-real
make evaluate-real-v2
PYTHONHASHSEED=17 .venv/bin/python -m codeimpact.evaluate \
  --output reports/dispatch-repeat-authored.json
PYTHONHASHSEED=31 .venv/bin/python -m codeimpact.real_evaluate \
  --output reports/dispatch-repeat-v1.json
PYTHONHASHSEED=47 .venv/bin/python -m codeimpact.fresh_evaluate \
  --output reports/dispatch-repeat-v2.json
cd web && npm run test:e2e
```

- **653 Python tests passed**, including the **180 focused argument/partial tests**
  and **39 v2 workflow tests**. One existing Starlette/httpx deprecation warning is
  non-failing. Ruff lint/format, strict mypy and TypeScript/Vite production build passed.
- **32 Playwright tests passed** on desktop and Pixel 7. No dashboard files changed.
- **All three evaluation commands exited 0** against their deliberate baselines.
  Passing means recorded results match, not that no mistakes remain.
- All three stable reports are byte-identical across repeated runs with different
  hash seeds (17, 31 and 47). A seed-73 run reversed snapshot file order for **all
  37 cases** and reproduced their stable analysis. Only the already documented
  `analysis.stats.elapsed_ms` field is excluded from stable analysis comparisons.
- Authored/v1 stable reports are byte-identical to the pre-change copies. All
  original dataset bytes and both prior v2 baselines match their pre-change hashes.
  Selection, constructor argument tracking, partial binding, models and GitHub
  ingestion source bytes are unchanged. V2 graphs and retained scores are unchanged;
  exactly seven recommendations disappeared and 20 retained evidence paths improved.
- Local checks passed. Remote GitHub CI has not run on these uncommitted changes;
  the existing workflow includes all three offline evaluations and browser tests.

| Final stable artifact | SHA-256 |
| --- | --- |
| Authored report (unchanged) | `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b` |
| V1 report (unchanged) | `258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae` |
| Current v2 report | `fc33aede311104cd63bdef021484f8be81471a588c9d9cd486230937be491fb9` |

Ignored local evidence includes `reports/dispatch-{red,focused,workflow,check,browser,
determinism}.txt`, `dispatch-evaluate-*.txt`, `dispatch-repeat-*.json`,
`dispatch-before-files.json`, before-report copies and `dispatch-verification.json`.
The versioned baseline contains the current results and receipts needed by offline CI.
Final diff checks passed; the index is empty and HEAD remains `bef99db`. All changes
remain unstaged and uncommitted.

### Remaining boundaries and next work

The older **284 false positives** remain: 117 Slugify and 167 Cachetools selections.
The two authored misses involving fixture injection and runtime imports also remain.
These are recorded analyzer limitations, not failing regression checks. Recommended
next work is a separate bounded Cachetools protocol-fallback milestone, beginning
with the 136 LFU case false positives and treating the 31 descriptor-case false
positives as a distinct control. Preserve all three measurements and obtain human
label review before broader accuracy claims. No omitted test is certified safe to skip.

## Merged milestone and frontend roadmap review — November 12, 2026

[PR #6](https://github.com/danielpan01/CodeImpact/pull/6) is merged into `main` as
`f06f72350a552722d91bd529a5ffd0b1d48cc2b5`. The PR quality run
[43289784168](https://github.com/danielpan01/CodeImpact/actions/runs/43289784168)
passed. The separate push-triggered run on the actual merged commit,
[43290736589](https://github.com/danielpan01/CodeImpact/actions/runs/43290736589),
also completed successfully. Its logs confirm **653 Python tests passed**, the
production build passed, all three offline evaluations matched their recorded
baselines, and **32 desktop/mobile browser tests passed**. The existing single
deprecation warning remains non-failing. No open repository PRs were returned by
the verification search at this time.

Before the roadmap edits, the completed feature branch and fetched `origin/main`
had identical file trees. The local documentation branch `codex/frontend-roadmap`
starts at the merged commit. This update changes only roadmap/context/validation
documentation and README; application code and corpus data remain unchanged.

The running interface was visually inspected at the existing narrow browser width.
Observed hierarchy and layout issues inform [FRONTEND_ROADMAP.md](FRONTEND_ROADMAP.md).
The new plan prioritizes the visual foundation and complete workspace, graph/test/code
refinement, then responsive/theme/accessibility polish. These are future deliverables;
no redesigned interface or completed usability study is claimed by this update.

Documentation diff whitespace and local-link checks passed. Full application tests
were not rerun solely for these documentation changes; the merged-commit CI results
above are the current code verification. Roadmap edits remain unstaged/uncommitted.

## Frontend milestone 1 — November 12, 2026

Implemented locally on top of the owner's existing documentation/roadmap edits.
Those edits were preserved; `docs/PROJECT_CONTEXT.md` was not changed by this work.
No dependencies, analyzer code, report types/contracts, scoring, resource limits or
corpus data changed. Analyzed Python remained source-string data throughout.

### Delivered workspace

The existing React/TypeScript/Vite application now has a warm light canvas, compact
ink navigation, cobalt selection, shared semantic tokens, system fonts and SVG
controls. PR input, snapshot upload and the demo share an initial input screen.
Successful analyses open Tests, select the first recommendation and collapse input
behind New analysis. Failed analyses clear stale results and retain correction/retry.
Export still includes full source and the exact GitHub revision metadata.

Tests show every recommendation in the original order, with file context, reason
and labeled heuristic score. Map retains its layout algorithm, node/edge identities,
caller-to-dependency direction, search, module toggle and zoom/fit controls. The
initial map scale favors readable nodes; Fit View supplies a complete overview.
Changes provides collapsible file/symbol navigation and distinctly labeled source
revisions; source panes remain escaped text with the original preview bounds.
Evidence leads with the reason and dependency trail. Before/after/shared/mixed
badges, expandable locations, deleted source and Open changed code remain intact.

At tablet/phone widths, evidence replaces the main pane with Back to results and
Escape behavior; the view navigation remains available. Focus moves after React
commits the destination. Switching views retains selection and expanded evidence.
Zero recommendations explicitly lead to Changes without a safe-to-skip claim.

### Observed verification

| Check | Observed result |
| --- | --- |
| Focused workspace browser regressions | 18 passed (nine scenarios on desktop and Pixel 7 projects) |
| `make check` | Passed: Ruff lint/format, strict mypy, 653 Python tests, TypeScript and Vite production build |
| `make evaluate` | Passed; authored report byte-identical to pre-change output |
| `make evaluate-real` | Passed; v1 report byte-identical to pre-change output |
| `make evaluate-real-v2` | Passed; v2 report byte-identical to pre-change output |
| `cd web && npm run test:e2e` | 50 passed; all 32 prior cases retained and 18 additional checks |
| `cd web && npm run format:check` | Passed |
| Normal local launcher | `CODEIMPACT_API_PORT=8003 CODEIMPACT_WEB_PORT=5175 make dev` served the website and proxied health successfully; those temporary servers were stopped |
| Console and layout | No console/page errors in the final five-size checkout visual pass; no page errors or horizontal overflow in the real-case visual pass |
| Git and preservation | Empty index; no commits/pushes/PRs; all 104 pre-existing protected files under `src`, `tests` and `corpus` retain their byte hashes |

New browser coverage exercises initial Tests, keyboard input reopening/cancel,
selection and evidence expansion across views, phone/tablet Back/Escape and focus
restoration, zero recommendations, 360 px long names/code scrolling, keyboard graph
selection, module visibility, Fit View containment, and pinned large-case list/score/
evidence/export preservation. Existing invalid JSON, rate limit, retry, version
rejection, PR provenance, empty/absent source, parse warnings, deleted/mixed paths,
safe text rendering and preview bounds continue to pass. Public PR tests still use
the existing test-only GitHub transport override with the real ingestion/analyzer;
no fresh live GitHub smoke test or deployment is claimed here.

Development checks caught and corrected a focus-before-commit race after analysis,
a mobile recovery helper that checked the evidence button before the result mounted,
and an overly constrained Fit View. Initial browser-launch attempts were blocked by
the macOS sandbox; the authorized Chromium runs above completed. Existing non-failing
Starlette/httpx deprecation and Node color-environment warnings remain. Vite retained
stale modules during this environment's hot reload, so owned previews were restarted
before final captures; isolated browser tests always start fresh servers.

### Preserved measurements

All three stable evaluation files are byte-identical to copies generated before
frontend changes. Their existing serializers already exclude `analysis.stats.elapsed_ms`;
no new volatile exclusions, changed baselines or accepted drift were introduced.

| Report | SHA-256 (unchanged) |
| --- | --- |
| Authored | `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b` |
| Real v1 | `258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae` |
| Real v2 | `fc33aede311104cd63bdef021484f8be81471a588c9d9cd486230937be491fb9` |

Authored counts remain 23 TP / 0 FP / 2 FN / 32 TN; v1 remains
45 TP / 0 FP / 0 FN / 123 TN; v2 remains 109 TP / 284 FP / 0 FN / 166 TN.
Unclassified selections remain separately recorded. The original v2 first run,
module-partial-v1 and argument-guards-v1 receipts, labels, provenance and review
metadata are unchanged. These are regression measurements against agent-drafted
labels, not independent accuracy validation or permission to omit tests.

### Visual review and remaining scope

Captured the original desktop and phone layouts before editing, then inspected the
running redesign at 1440×900, 1280×800, 768×1024, 390×844 and 360×844. The report
workspace now appears well above its former position; phone evidence has an explicit
return route instead of stacking below the entire graph. The final screenshot set:

- [Desktop Tests](media/desktop.png), [Map](media/map.png), [changed code](media/changes.png).
- [Phone Tests](media/mobile-tests.png), [phone evidence](media/mobile.png), [phone code](media/mobile-changes.png).
- [Original desktop](media/before-desktop.png), [original phone](media/before-mobile.png).

Both pinned Slugify cases and Cachetools LFU were inspected on desktop and phone:
100, 108 and 150 recommendations respectively, with the entire lists retained.
Deleted/before-only and mixed-revision evidence, empty results, long file/test names,
loading and invalid-URL error states were also inspected. Screenshots use real API
responses; the long-name case is an explicitly authored source fixture analyzed by
the API, not a synthesized report. The loading capture holds a real request pending
and displays no invented progress. Timing in screenshots is measured per request.

Keyboard/focus and sampled text-color contrast were checked; this is not a full
accessibility audit, physical-phone/Safari test, usability study or independent
review. There is one light theme. Large graphs still need pan/zoom/search; test
search, filters, sorting, graph path-focus and code syntax coloring remain milestone 2.
Dark theme and broader device/accessibility polish remain milestone 3. Source preview
bounds and analyzer limitations are unchanged. No accounts, history, jobs, storage,
private-repository support or hosting were added. Remote CI has not run for these edits.

Ignored local evidence: `reports/frontend-before/`, `reports/frontend-after/`,
`reports/frontend-preservation.json`, `reports/frontend-{check,browser,focused-final}.log`
and the three `frontend-evaluate*.log` files. All changes remain unstaged/uncommitted.

## Frontend milestone 2 — November 12, 2026

At the owner's explicit request to push and merge first, the completed milestone 1
work was committed as `567e19b13457b8be93cb544550d9effcd8ce8388`, pushed and opened as
[PR #7](https://github.com/danielpan01/CodeImpact/pull/7). Its
[Quality checks run](https://github.com/danielpan01/CodeImpact/actions/runs/43298739605)
passed `make check`, all three offline evaluations and the browser suite before
squash merge at `37781e658fc6c2c8f527e87cf196f985818edaa0`.
Milestone 2 started from that merged tree on local branch
`codex/frontend-interactions`. Only milestone 1 was published. Milestone 2 changes
remain unstaged/uncommitted, with no milestone 2 PR or remote CI claim.

### Delivered interactions

Tests supports case-insensitive literal search over test/file names, explanation
categories with full-report counts, deterministic analysis/name/file/ascending-priority
ordering, filtered/total counts and reset. Multiple query words must all match.
Sorting copies the filtered array and uses code-point ordering with full-symbol tie
breakers. Original row ranks and scores remain visible. Unknown explanation strings
have an Other category. Filtering out a selected test keeps its evidence and offers
Show selected test, which restores the list and focuses that row. Controls persist
across views and reset on new analysis. Exports retain the exact original report.

Map highlights the selected evidence nodes and edges and mutes the surrounding
context. Focus uses only the report's recorded path/edge IDs, including module nodes
regardless of the overview toggle. It stays pinned while inspecting a dependency.
Paths run left to right on wider screens and top to bottom on narrow screens.
Jump to path symbol centers an individual step at readable scale; Fit view frames
all visible measured cards. Reset clears map search/module/focus settings and fits
the overview. Pan/zoom persists across view changes. Calls stay solid, fallback
edges dashed, direction remains caller → dependency, and mixed/deleted revision
context remains explicit. The inspector numbers trail steps and opens focused Map
without discarding expanded source evidence or the route to changed code.

Changes retains file/symbol navigation, added/modified/removed status and all source
states. Lightweight lexical coloring uses escaped React text spans over the existing
bounded preview. Concatenating the spans preserves source text, including malformed
Python and HTML-like strings. It is approximate coloring, not parsing or execution.
The 120-line / 12,000-code-unit / 500-code-unit-per-line bounds are unchanged.

### Observed verification

| Check | Observed result |
| --- | --- |
| Focused review regressions | 54 passed across desktop and Pixel 7 projects |
| `make check` | Passed: Ruff lint/format, strict mypy, 653 Python tests, TypeScript and Vite build |
| `make evaluate` | Passed; authored output byte-identical to the pre-milestone copy |
| `make evaluate-real` | Passed; v1 output byte-identical to the pre-milestone copy |
| `make evaluate-real-v2` | Passed; v2 output byte-identical to the pre-milestone copy |
| `cd web && npm run test:e2e` | 74 passed: all 50 existing checks plus 24 new checks |
| `cd web && npm run format:check` | Passed |
| Preservation | All 107 protected files retained their hashes: 104 existing files under `src`, `tests`, `corpus`, plus report types, package manifest and lockfile |
| Visual/browser diagnostics | No page overflow or console/page errors in the five-size demo and six real-case/device captures |

New checks cover literal/combined searches, category classification including unknown
reasons, deterministic sort ties, non-mutation, zero matches, keyboard reveal/reset,
selection/expanded-evidence retention, complete exports after filtering, exact path
node/edge identities and direction, fallback module visibility/dashes, full fit/reset,
an eleven-symbol path, viewport restoration, deleted/mixed focus, new-analysis reset,
source escaping/coloring and exact preview character budgets. The pinned Slugify
ASCII/boundary and Cachetools LFU cases exercise 100/108/150 recommendations with the
real local ingestion/analyzer. Existing PR provenance, loading/error/retry, bounds,
empty/absent/parse-error and revision workflows remain covered.

Development regressions exposed accessible-label lookup and graph framing issues.
The final graph waits for measured controlled nodes and the position commit before
reading bounds; its viewport restoration waits for the viewport to initialize.
The original fit-containment assertions remain intact. Browser runs required the
existing macOS sandbox exception. Non-failing Starlette/httpx deprecation and Node
color-environment warnings remain. No new dependency was installed or added.

All three evaluation SHA-256 values match the milestone 1 table above. Authored
counts remain 23 TP / 0 FP / 2 FN / 32 TN; v1 remains 45 TP / 0 FP / 0 FN / 123 TN;
v2 remains 109 TP / 284 FP / 0 FN / 166 TN, including 13/22 uncertain selections.
All three v2 baseline receipts, labels, source, provenance and review metadata remain
unchanged. No analyzer improvement or independent accuracy validation is claimed.

### Rendering observations and visual review

Before adding controls, a local Chromium/Playwright observation of LFU measured
151.4 ms from API response completion to the observed 150-row list, and 323.7 ms from
Map click to the observed 585 non-module nodes. The same script after implementation
observed 143.1 ms and 300.2 ms respectively. Whole-document DOM counts were 5,267 →
5,290 in Tests and 8,522 → 8,529 in Map. These are single local observations including
automation overhead, not a benchmark, performance regression gate or speedup claim.
They did not demonstrate a need for virtualization or a graph-layout dependency;
all original rows/nodes remain available. Large overview graphs still require
search/pan/zoom; focused paths and individual-step navigation provide readable detail.

Inspected the demo at 1440×900, 1280×800, 768×1024, 390×844 and 360×844, and both
Slugify cases plus LFU on desktop and phone. Screenshots use actual API results.
Graph fitting was refined after the first captures; the final wide path uses the
available horizontal space. Filters and selectors wrap within phone width. Source
coloring retains the before/after hierarchy and line numbers.

- [Tests](media/milestone2-tests.png), [focused Map](media/milestone2-map.png), [changed code](media/milestone2-changes.png).
- [Phone Tests](media/milestone2-mobile-tests.png), [phone evidence](media/milestone2-mobile-evidence.png), [phone fallback path](media/milestone2-mobile-map.png), [phone code](media/milestone2-mobile-changes.png).
- Milestone 1 screenshots remain at their original paths for comparison.

This is agent visual/keyboard verification in Chromium, not a complete accessibility
audit, physical-phone/Safari check, usability study or independent developer review.
Dark theme and broader device/accessibility polish remain milestone 3. No hosting,
accounts, jobs, storage, private-repository support or live GitHub ingestion changes
were introduced.

Ignored local evidence: `reports/milestone2-before/`, `reports/milestone2-after/`,
`reports/milestone2-preservation.json`, `reports/milestone2-{check,browser,focused}.log`,
the three `milestone2-evaluate*.log` files and the local capture/measurement scripts.

## Frontend milestone 3 — November 12, 2026

At the owner's explicit request, completed milestone 2 was committed as
`1e5d37ee0394c0c32c2ba670890a01900751be89`, pushed and opened as
[PR #8](https://github.com/danielpan01/CodeImpact/pull/8). Its
[Quality checks run](https://github.com/danielpan01/CodeImpact/actions/runs/43303869032)
passed `make check`, all three evaluations and the browser suite before squash merge
at `01dc2eacac3880277f229a256265dc128b2f0224`. Milestone 3 started from that merged
tree on `codex/frontend-polish`. Only milestone 2 was published; the new milestone 3
changes remain unstaged/uncommitted. No remote milestone 3 CI or deployment is claimed.

### Delivered behavior

Shared light and graphite dark tokens cover input, Tests, Map, source coloring,
revision evidence and recovery states. Appearance follows the OS until chosen, then
saves only `light`/`dark` under `codeimpact.theme` and synchronizes open tabs. Blocked
storage falls back to an in-memory choice. The first paint applies the preference;
switching themes preserves the report, export, selection, filters, expanded evidence
and map viewport. No new dependency or report persistence was added.

Compact review controls have larger touch targets, keyboard focus remains visible,
and returning from evidence keeps the selected row below the sticky navigation.
Escape dismisses evidence or reopened input and restores focus. A desktop inspector
that becomes hidden during resize opens as the compact evidence pane. Tracking the
last real focus target handles engines that blur hidden elements first; listening to
resize as well as media-query events handles WebKit's coalesced breakpoint changes.
Resizing an already visible inspector retains focus within its content. Symbol jumps
take priority over pending graph framing, preventing an initial-frame WebKit race.

Input, rate-limit, network and unreadable-response failures have distinct headings,
preserve API explanations and focus recovery actions. Retry resends the same PR URL
or parsed snapshot; snapshot input is held only in memory and cleared on success.
Invalid JSON directs users to choose a valid snapshot pair. Loading announces the
operation without invented completion percentages. Empty filtered maps offer Show
all symbols; empty recommendations retain the existing safety caveat and code route.

### Observed verification

| Check | Observed result |
| --- | --- |
| Focused release regressions | 60 passed across Chromium desktop/Pixel 7, Firefox desktop, WebKit desktop/iPhone 13 |
| WebKit compact focus regression after final fix | 10 consecutive repetitions passed, including focus retention within an already open inspector |
| `make check` | Passed: Ruff lint/format, strict mypy, 653 Python tests, TypeScript and Vite build |
| Final frontend build and formatting | Passed; HTML bootstrap formatting checked separately |
| `make evaluate` | Passed; authored output byte-identical to merged milestone 2 |
| `make evaluate-real` | Passed; v1 output byte-identical to merged milestone 2 |
| `make evaluate-real-v2` | Passed; v2 output byte-identical to merged milestone 2 |
| `cd web && npm run test:e2e -- --workers=3` | 134 passed: all 74 existing checks plus 60 release checks |
| Preservation | 106 of 107 protected files byte-identical; the only difference is the package script installing Firefox/WebKit alongside Chromium; dependency versions and lockfile unchanged |
| Visual diagnostics | No page overflow or console/page errors in the ten demo size/theme captures; no overflow or page errors in the real-case and edge-state captures |

The 12 new release scenarios run in five browser configurations, preserving all 74
existing desktop/phone checks. They cover OS/saved/cross-tab/blocked-storage themes,
unchanged full exports, retained review state, graph viewport and edge colors,
keyboard/Escape navigation, compact touch targets, breakpoint focus recovery,
same-snapshot network retry, invalid JSON/PR, rate limits, unreadable responses,
reduced motion, empty results, real large reports and mixed/deleted source evidence.
The existing long-path check now verifies horizontal as well as vertical centering.
Both the local browser-install script and CI configuration include all three engines.
WebKit with Safari/iPhone emulation is not a physical Safari or iPhone test.

Checks verify 18 semantic text/background pairs at a contrast ratio of at least 4.5
in both themes and input borders at least 3 against panels. Visible focus, sampled
44-pixel compact targets, reduced-motion styles and keyboard dismissal are asserted.
A separate keyboard pass verified the skip link and header → report actions → view
navigation → search tab order at desktop/phone sizes in both themes. These are bounded
checks, not an accessibility certification or exhaustive assistive-technology audit.

Development checks exposed and resolved the WebKit framing/focus issues above.
One intermediate run was invalidated by editing the application entry point during
Vite's live reload; the final full run uses frozen application files. Browser launch
required the existing macOS sandbox exception. Non-failing Starlette/httpx deprecation
and Node color-environment warnings remain.

### Baseline preservation and visual review

All 104 existing files under `src`, `tests` and `corpus`, plus the TypeScript report
contract and dependency lockfile, retain their pre-milestone SHA-256 values. The
package manifest changed only its browser-install command. Evaluation outputs retain
the exact SHA-256 values recorded for milestones 1 and 2 above: authored
`4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b`, v1
`258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae`, v2
`fc33aede311104cd63bdef021484f8be81471a588c9d9cd486230937be491fb9`.
Counts remain 23 TP / 0 FP / 2 FN / 32 TN authored; 45 TP / 0 FP / 0 FN / 123 TN v1;
109 TP / 284 FP / 0 FN / 166 TN v2, plus 13/22 uncertain selections. Scores, IDs,
edge directions, revision evidence, input/preview bounds, labels, provenance and all
three v2 measurement receipts are unchanged. No analyzer accuracy improvement is claimed.

Reviewed the running demo at 1440×900, 1280×800, 768×1024, 390×844 and 360×844 in both
themes, including reduced motion at tablet size. Both Slugify cases and Cachetools
LFU were captured on desktop and phone in both themes, retaining 100/108/150
recommendations. Additional captures cover empty recommendations, deleted symbols,
mixed revisions, long file/test names, loading and invalid input. Source fixtures go
through the real API; loading captures hold an actual request, and no source is executed.
The screenshots are inspected captures, not pixel-golden tests; no UI content is masked.

- [Light Tests](media/milestone3-light-tests.png), [dark Tests](media/milestone3-dark-tests.png).
- [Dark focused Map](media/milestone3-dark-map.png), [changed code](media/milestone3-dark-changes.png).
- [Phone Tests](media/milestone3-mobile-tests.png), [evidence](media/milestone3-mobile-evidence.png), [code](media/milestone3-mobile-changes.png).

The README and usage walkthrough now describe these controls. Historical screenshots
remain available. The owner explicitly waived the requested separate developer
walkthrough; it was not performed. This is agent verification, not independent review
or a usability study. Independent source-label review and bounded Cachetools fallback
work remain next; hosting, accounts, jobs and private-repository support were not added.

Ignored local evidence: `reports/milestone3-before/`, `reports/milestone3-after/`,
`reports/milestone3-preservation.json`, `reports/milestone3-{check,focused,browser,resize}.log`,
the three `milestone3-evaluate*.log` files, and local visual/keyboard/debug scripts.

## Frontend milestone 3 publication — November 12, 2026

The owner explicitly requested pushing and merging milestone 3 before implementing
the next build-plan milestone. The frontend changes were committed as
`faaeecf6b9eaba45aac650180c05615e43d02555`, pushed on `codex/frontend-polish`, and
merged through [PR #9](https://github.com/danielpan01/CodeImpact/pull/9). Squash merge:
`1dbec1bd1051b2ced15a5bd10aa980e768f07cca`.
[GitHub Actions run 43310062607](https://github.com/danielpan01/CodeImpact/actions/runs/43310062607)
completed successfully, including `make check`, all three evaluation gates and the
Chromium/Firefox/WebKit browser suite. The historical milestone-3 record above
describes its local checks before publication. Its developer walkthrough remained waived.

## Bounded mapping fallback — November 12, 2026

Implemented the next active BUILD_PLAN milestone locally on `codex/mapping-fallback`
from the milestone-3 merge. New changes remain unstaged and uncommitted. No new
remote CI run, deployment or independent review is claimed for this analyzer work.

### Scope and observed result

`mapping_protocols.py` narrows only eligible aggregate fallback for body-only edits
to existing item methods. It follows bounded source receiver references in both
revisions, retaining unknown/customized receivers, class-stored callables, shared
mixins, initialization effects (including annotations/decorators) and exhausted
budgets. Existing source indexing,
graph edges, scoring formula, deleted-symbol handling and analysis report 2.0 remain
unchanged. No analyzed repository was executed, imported, installed or checked out.

The LFU case changes from 150 to **139 of 156** selected definitions: **6 TP,
125 FP, 0 FN, 17 TN**, with **all eight uncertain definitions selected**. Eleven
previous false positives are removed: three FIFO, four LRU and four RR controls.
The exact IDs and source reasoning are recorded in
[MAPPING_FALLBACK_REVIEW.md](MAPPING_FALLBACK_REVIEW.md). Class-stored decorators
remain conservative; the TTL datetime control was deliberately retained after an
initial prototype excluded it. Original draft labels were never changed.

Overall v2 is **395/581 selected; 109 TP, 273 FP, 0 FN, 177 TN**, with **13/22
uncertain selections**. Five other v2 case analyses are identical. Descriptor
fallback still contributes 31 false positives; Slugify contributes 117; LFU retains
125. These are development/regression results against agent-drafted labels. Human
label review is explicitly **pending**, with no reviewer or approval invented.

LFU graph nodes/edges, changed/deleted IDs and source evidence are unchanged. All
139 retained recommendations keep their scores, distances, reason categories and
revision presence. Twenty-two evidence paths now traverse existing test-module
imports after unrelated class paths are filtered; each passes typed edge/revision
validation. The obsolete blanket “unmodeled protocol change” warning is removed
only for eligible mapping changes. Other unresolved-call warnings remain.

### Checks

| Check | Observed result |
| --- | --- |
| Focused mapping/selection regressions | 108 passed, covering receiver identity, aliases/factories, inheritance, generic ABCs, private storage, unknown operations, rebinding, custom hooks, deleted/mixed edits, initialization effects and query exhaustion |
| `make check` | Passed: Ruff lint/format, strict mypy, **725 Python tests**, TypeScript and Vite production build |
| `make evaluate` | Passed; authored report byte-identical: 23 TP / 0 FP / 2 FN / 32 TN, plus 2 uncertain selections |
| `make evaluate-real` | Passed; v1 report byte-identical: 45 TP / 0 FP / 0 FN / 123 TN, plus 11 uncertain selections |
| `make evaluate-real-v2` | Passed against the separate `mapping-fallback-v1` baseline; no unrecorded discrepancy or measurement drift |
| `cd web && npm run test:e2e -- --workers=3` | **134 passed**, covering Chromium desktop/phone, Firefox, WebKit desktop/phone |
| Preservation | All 75 protected existing files byte-identical, including every original corpus file, schema/type contract and frontend dependency manifests |
| Documentation and diff | Changed documentation's relative links resolve; `git diff --check` passes; Git index remains empty |

The first authored controls failed on known unrelated mapping receivers before the
implementation. Development runs exposed additional callable/storage guards, which
were fixed before the final full suite. An earlier full Python run was stopped
before applying those guards; the final successful run used the frozen engine and
baseline. No upstream tests were run. Non-failing Starlette/httpx deprecation and
Node color-environment warnings remain. Browser launch used the existing macOS
sandbox exception and isolated test servers; it did not replace the user's API server.

### Historical preservation and explicit new receipt

Original first-run, `module-partial-v1` and `argument-guards-v1` receipts remain
byte-identical, along with all source snapshots, labels, provenance, review packs
and discrepancy annotations. The new `mapping-fallback-v1` file pins nine engine
files, current measurements, a discrepancy overlay and the prior baseline hash.
The gate verifies the mapping → argument → partial hash chain. Missing/tampered
prior receipts fail before analysis and are never regenerated by evaluation.

Only the separate fresh-evaluation wrapper advances to **4.0**: it exposes the
original, partial and argument summaries alongside current results. Dataset wrapper
1.0, evaluation 1.0 and analysis 2.0 stay unchanged. All 581 original labels retain
their draft status; uncertain IDs remain present and are not reclassified.

Stable report SHA-256 values:

- Authored (unchanged): `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b`.
- V1 (unchanged): `258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae`.
- New v2 wrapper/result: `e4cd3fe60b1728dccfb5abc6326b998815f7f3d477314638a1fbcf520397b254`.

Ignored local evidence: `reports/mapping-before/`, `mapping-red.log`,
`mapping-focused.log`, `mapping-check.log`, `mapping-evaluations.log`,
`mapping-browser.log`, `mapping-baseline.log` and `mapping-preservation.json`.
The next build-plan milestone is fresh evaluation and a developer pilot; pending
source-label review and the remaining known mistakes carry forward explicitly.

## Milestone 5: fresh evaluation and pilot preparation — November 14, 2026

Implemented locally on `codex/fresh-evaluation-pilot`, based on
`25b58040ede56918755a6a83277de98408f3dcb9`. The roadmap now records bounded mapping
fallback as merged in [PR #10](https://github.com/danielpan01/CodeImpact/pull/10).
Its [post-merge CI run](https://github.com/danielpan01/CodeImpact/actions/runs/43376818685)
passed. The new milestone 5 work is unstaged/uncommitted; its CI configuration has
been exercised locally, not claimed as a new remote CI run.

### Fresh selection, measurement and limits

Before analysis, a protocol and six previously unused changes across PyISO8601,
Inflection and Ordered Set were selected by source/commit inspection. HTTMock was
excluded before capture for its Apache license, outside the existing corpus license
scope. Complete supported Python trees were captured as JSON strings with Git
object receipts and original MIT notices. Ordered Set's `MIT-LICENSE` required a
bounded capture-helper extension; no engine changes were made. No upstream source,
installation script, tests or pickle payload was imported or executed.

All 90 discovered head definitions were labeled from source before the first run:
41 affected, 49 unaffected, zero uncertain. The 31-file freeze includes the review
pack, selection, protocol, provenance, discovery inventory and preservation receipt,
plus hashes of the nine unchanged engine files. All labels remain **agent drafts**;
independent source-label review is pending. Hashes attest to recorded integrity,
not independent authorship, timing or accuracy.

First measurement: **84/90 discovered definitions selected; 41 TP / 43 FP / 0 FN /
6 TN**. Draft-label precision is 41/84 (48.81%); recall is 41/41 (100%) only within
that discovery inventory. Inflection contributes 37 false positives; ISO validator
addition contributes six. The Ordered Set syntax repair contributes 30 positives
through module loadability, not 30 observed failing executions.

The older Ordered Set pop case retains **30 test-shaped functions outside discovery**
in `test.py`, including the direct pop test. It has zero discovered definitions;
precision/recall are undefined, and those functions are not counted as true negatives
or uncertain labels. This finding motivated the dashboard's **No tests discovered**
state, distinct from **No tests recommended**, with naming guidance and changed-code
navigation. Selection, evidence and analyzer schemas/behavior are unchanged.

The original first report hash, complete stable measurement and three initial
false-positive discrepancy failures are preserved. A separate `baseline.json`
records the mistakes without changing the frozen cases. V3 adds its own wrapper
schema **1.0**, retaining dataset/evaluation 1.0, analysis 2.0 and v2 wrapper 4.0.
See [REAL_EVALUATION_V3.md](REAL_EVALUATION_V3.md) for per-case/repository counts.

### Checks and observed recovery

Environment: macOS arm64, Python 3.12.0, Node 24.2.0, existing pinned dependencies.

| Check | Observed result |
| --- | --- |
| V3 integrity/failure tests | **40 passed**, including exact first-report reproduction, source-only discovery, receipt/label/engine drift, symlink/traversal rejection, metadata budget, invalid evidence, offline execution and safe pilot exports |
| `make check` | Passed: Ruff lint/format, strict mypy, **765 Python tests**, TypeScript and Vite production build |
| `make evaluate` | Passed; 23 TP / 0 FP / 2 FN / 32 TN, plus 2 uncertain selections; stable report unchanged |
| `make evaluate-real` | Passed; 45 TP / 0 FP / 0 FN / 123 TN, plus 11/33 uncertain selections; stable report unchanged |
| `make evaluate-real-v2` | Passed; 109 TP / 273 FP / 0 FN / 177 TN, plus 13/22 uncertain selections; stable report and all prior baselines unchanged |
| `make evaluate-real-v3` | Passed; exact first measurement, recorded mistakes and typed evidence reproduced |
| `cd web && npm run test:e2e` | **144 passed**, Chromium desktop/phone and Firefox/WebKit desktop/phone release checks |
| `make pilot` | Prepared the two validated JSON snapshot uploads in ignored `reports/developer-pilot/`; no analysis or upstream execution during export |
| Visual review | Inspected desktop and WebKit phone captures of the discovery-limit state; readable text, intact navigation and no clipping |
| Preservation | All 72 pre-existing corpus files and three stable report files byte-identical; all original engine files unchanged |
| Documentation and Git | Relative links checked, `git diff --check` passed, index empty and HEAD unchanged |

Overall statement coverage was 94%; this is not analyzer accuracy. The first
sandboxed browser attempt aborted every browser before tests started. The approved
macOS sandbox exception allowed the required suite to run with isolated test
servers. A targeted run then exposed an incorrect test assumption about a whole-file
preview: previews stop at 120 lines. The walkthrough and test now select
`OrderedSet.pop` explicitly. The final full browser suite passed with that correction.
Non-failing Starlette/httpx deprecation and Node color-environment warnings remain.

Stable report SHA-256 values:

- Authored: `4b877c9b23cc8b44bf9a679ba799b2fdb63e702b4b5d3466800e06ea0547d77b`.
- V1: `258ab743f6af677e714d238e9e1f3fd099f090a7e65ec3bd0c61b1e144992cae`.
- V2: `e4cd3fe60b1728dccfb5abc6326b998815f7f3d477314638a1fbcf520397b254`.
- Original v3 first report: `82ff0de3eeadad1bd0a8725ca00b3800f06a9f3e868934e8a0e59b3289d1f2a8`.
- V3 replay wrapper: `fc831956188fd545315aa3f9a7c981b562b555b256563bf1b38ebb809f52c6a4`.

### Human pilot status

**Deferred by the owner on November 14, 2026.** The reproducible
[walkthrough and blank feedback record](DEVELOPER_PILOT.md) are ready, with normal
evidence navigation and the discovery-limit task covered by automated browsers.
No participant, feedback, completion time or independent usability finding is
invented. Source-label review remains pending separately. Performance measurement,
worker isolation and any hosted pilot remain milestone 6 work.

Ignored local evidence includes `reports/milestone5-before/`, `milestone5-capture/`,
`milestone5-tests-final.log`, `milestone5-check.log`, `milestone5-evaluations.log`,
`milestone5-browser.log`, `milestone5-pilot.log`, `real-v3-first-run.json`,
`real-v3-evaluation.json`, `developer-pilot/` and the browser captures under
`web/test-results/`. These are local observations, not a new remote CI result.

## Milestone 5 publication — November 14, 2026

At the owner's explicit request, milestone 5 was committed, rebased over the two
intervening daily-health documentation commits, pushed as
`799055a2bb6b5a5753f0447c6e48626d76e0b5fa`, and squash merged in
[PR #11](https://github.com/danielpan01/CodeImpact/pull/11). Merge commit:
`02598a155bda061b56d03a0fcee161e13df10e89`. Both PR and branch checks passed before
merge. The [post-merge CI run](https://github.com/danielpan01/CodeImpact/actions/runs/43648104444)
also passed, including all four evaluations and 144 browser checks. The preceding
milestone 5 section records its earlier local state. No human pilot was performed.

## Milestone 6: performance, isolation and local deployment — November 14, 2026

Implemented on `codex/performance-isolation-pilot` from the PR #11 merge. Only
milestone 5 was published. These milestone 6 changes remain unstaged/uncommitted;
their new CI configuration has not run remotely. The owner requested local
deployment preparation and verification and explicitly deferred live hosting.

### What changed

The API uses disposable Python worker processes with JSON IPC, a sanitized
environment, wall/CPU/RSS/output budgets, cancellation and deterministic cleanup.
It keeps the existing engine, schemas, source handling and recommendation evidence.
Service controls authorize/admit before body buffering, bound upload/response time,
cancel on disconnect and release capacity after failures. Readiness probes a real
worker, and structured request logs contain only request ID, route, status and time.

The pilot launcher requires a shared key, serves the built UI and API together,
and defaults to loopback. Its public demo needs no key. The dashboard's password
field stays in React memory, clears on reload/user action, and uses the existing
theme tokens and a minimum 44-pixel touch target. No source/report storage, durable
job layer, queue, database, individual-account system or GitHub App was added.
See [DEPLOYMENT.md](DEPLOYMENT.md) for exact settings and operation.

### Observed checks

Environment: macOS 26.6.2 arm64, Python 3.12.0, Node 24.2.0. Added pinned psutil
7.2.2 and its typing package; no analyzed repository dependencies were installed.

| Check | Observed result |
| --- | --- |
| `make check` | Passed: Ruff lint/format, strict mypy over 21 modules, **810 Python tests**, TypeScript and Vite build; **one Linux-only test skipped** |
| Worker failure/lifecycle coverage | Wall timeout, RSS exhaustion, CPU limit, output overflow, malformed/failed reply, spawn/monitor failure, cancellation/shutdown during spawn, reaping and a successful subsequent request |
| Access/admission coverage | Authorization before body reads, duplicate/wrong credentials, rate and concurrency limits, health availability, slow upload/response, disconnect cancellation, source-free errors/logs and static-file boundaries |
| `make evaluate` | Passed; unchanged 23 TP / 0 FP / 2 FN / 32 TN plus two uncertain selections |
| `make evaluate-real` | Passed; unchanged 45 TP / 0 FP / 0 FN / 123 TN plus 11/33 uncertain selections |
| `make evaluate-real-v2` | Passed; unchanged 109 TP / 273 FP / 0 FN / 177 TN plus 13/22 uncertain selections |
| `make evaluate-real-v3` | Passed; unchanged 41 TP / 43 FP / 0 FN / 6 TN, 84/90 selected and 30 definitions outside discovery |
| `make verify-pilot` | Passed against a real built loopback server: readiness/assets/public demo, unauthorized rejection, exact frozen authorized report, no saved-report endpoint and server cleanup |
| `cd web && npm run test:e2e` | **154 passed**, including ten production-build pilot checks across Chromium desktop/phone and Firefox/WebKit desktop/phone |
| Frontend formatting | `npm run format:check` passed |
| Measurement | Six fixed inputs, one warmup and ten measured fresh workers each; stable report hashes and valid evidence paths in all runs |
| Preservation | All **106 corpus files** and **16 existing non-API Python modules** byte-identical; all four stable reports byte-identical |
| Remote state | PR #11 merged with post-merge CI passing; no milestone 6 publication or deployed URL |

Overall statement coverage remains 94%; it is not analyzer accuracy. The existing
Starlette/httpx deprecation warning remains non-failing. Browser execution used the
approved macOS sandbox exception because sandboxed browser processes aborted before
tests started. Early checks caught shared test-client rate exhaustion, a TypeScript
header-fixture type, and an incorrect assertion that the intentionally hidden mobile
status badge was visible. Test factories now explicitly use higher automation limits;
production defaults have dedicated checks. Visual review then caught the unstyled
password field; it now shares the established input style and the full suite passed.
Final lifecycle review also covered shutdown while a child is still starting; a
late child is reaped instead of beginning an analysis after the runner has closed.

Desktop light/dark and Chromium/WebKit phone pilot captures were inspected for
readability, wrapping, focus and clipping. The new browser checks verify key removal,
reload, same-snapshot retry, storage/URL/report non-disclosure and public demo recovery.
There is no human usability or accessibility certification claim.

### Measurements and preservation

[PERFORMANCE.md](PERFORMANCE.md) and the [raw receipt](../benchmarks/milestone6.json)
record every sample and source/input hash. The largest measured case, Cachetools LFU,
had median wall time **1,120.9 ms**, nearest-rank P95 **1,140.8 ms**, and maximum worker
OS peak RSS **85.1 MiB**. This is a small sequential local sample, not production
capacity, network latency or improved accuracy. No speedup claim is made.

The [preservation receipt](../benchmarks/preservation.json) records 122 protected
files and the four pre-work report hashes. The post-work report hashes are exactly
the authored/v1/v2/v3 replay values listed in milestone 5 above. Core analyzer,
models, ingestion, CLI and evaluators were not edited. Historical first measurements,
baseline variants, labels and review status remain intact; no new baseline is needed.

The RSS watchdog and CPU/wall limits were exercised on this Mac. The Linux
`RLIMIT_AS` integration test is configured for Linux CI but skipped locally; no Linux
or container deployment is claimed. Resource-limited processes are not an OS security
sandbox. Live hosting and the separate human pilot remain owner-deferred; independent
source-label review remains pending. Local deployment verification fulfills the
owner's revised milestone scope without claiming an actual hosted service.

Ignored local evidence: `reports/milestone6-before/`, `milestone6-check.log`,
`milestone6-evaluations.log`, `milestone6-browser.log`, `milestone6-pilot-smoke.log`,
`milestone6-benchmark.log` and `web/test-results/`. Published-intent measurement and
preservation receipts live outside the historical corpus in `benchmarks/`.

## Milestone 6 publication — November 15, 2026

The owner authorized pushing and merging milestone 6 while keeping live hosting
deferred. The implementation was committed, rebased over the November 15 daily-health
report, and pushed in [PR #12](https://github.com/danielpan01/CodeImpact/pull/12).
The preceding section preserves the November 14 local validation record. The
[PR checks](https://github.com/danielpan01/CodeImpact/pull/12/checks) record the Linux
publication gate, including the address-space integration test skipped on macOS,
all four evaluation replays, local-server verification and the 154 browser checks.
No live host or human pilot is part of this publication.

The first PR CI run passed all 811 Python tests (including the Linux-only limit)
and 154 browser checks. Its duplicate push run caught a WebKit phone theme race:
another tab could change the saved theme between the initial read and listener
registration. A deterministic regression reproduced the missed update locally.
Theme synchronization now subscribes and re-reads the preference during layout;
an in-memory explicit choice still works when storage is unavailable. The ordinary
cross-tab test also waits for the second tab's controls before exercising updates.
The focused startup, cross-tab and unavailable-storage checks passed across all
five browser projects (15 checks). The new regression expands the full browser
suite to 159 checks. The final local rerun passed all 159 browser checks,
`make check` (810 Python tests, one Linux-only skip, lint/types/build), frontend
formatting and `make verify-pilot`. All preservation hashes still match. The linked
PR checks track the final publication result.

## Repository and UI review — November 15, 2026

Reviewed clean local `main` at `8d9661f1640619741ed25e570911bea838198666`, matching
GitHub `main` and merged [PR #12](https://github.com/danielpan01/CodeImpact/pull/12).
The [post-merge CI run](https://github.com/danielpan01/CodeImpact/actions/runs/43778102565)
completed successfully. Milestones 1–6 match their implemented technical scope;
human label review is pending and live hosting/the human pilot remain owner-deferred.

The [repository review](REPOSITORY_REVIEW.md) records the evidence, remaining discovery
and fallback limitations, visual observations and next priorities. BUILD_PLAN now
specifies milestones 7–13; FRONTEND_ROADMAP includes current verification commands
and ongoing professional design standards.

A new phone-layout regression failed before the CSS change: only about 6% of the
first demo recommendation was in the 360×844 viewport. Reduced spacing and removal
of a redundant mobile heading now show the entire row at both 360×844 and 390×844,
in both themes, without scrolling or removing controls. The five-project focused
run passed, followed by **164 passing full browser checks**. Existing touch/focus,
theme, large-report, mixed/deleted-source and protected pilot checks remain intact.
Desktop light/dark, graph/code review, tablet and phone states were inspected; no
JavaScript console errors were reported in the manual session. This is agent review,
not a human usability study or complete accessibility certification.

Other observed checks: `make check` passed (**810 Python tests**, one Linux-only
skip, lint/format/types and production build); all **four evaluations** matched;
`make verify-pilot` passed; frontend formatting passed. The final browser run rebuilt
the final CSS. The existing deprecation/color-environment warnings are non-failing.
All **139 protected files/artifacts** match the pre-review hashes: 106 corpus files,
21 Python modules, two benchmark receipts and ten saved report artifacts. No analyzer,
scoring, report contract, source label or historical baseline changed.

Logs and screenshots are listed in REPOSITORY_REVIEW.md. These local UI/documentation
changes remain unstaged/uncommitted; the merged CI result above does not claim to
cover them. Documentation links and diff checks pass; no hosting was performed.

## Milestone 8A visual refinement — November 15, 2026

Implemented in the local working tree over PR #12 and the existing repository-review
edits. [The visual receipt](FRONTEND_MILESTONE8A.md) records design decisions,
before/after screenshots, inspected states and limitations. The README, build plan,
frontend roadmap and project context distinguish this local implementation from
merged history. Milestones 8B/8C remain future work; live hosting remains deferred.

| Required check | Observed final result |
| --- | --- |
| `make check` | Passed: **810 Python tests**, **1 expected Linux-only address-space skip**, 1 non-failing Starlette/httpx deprecation warning; Ruff lint and format, mypy (21 modules), TypeScript and production build passed |
| `make evaluate` | Passed: **23 TP / 0 FP / 2 FN / 32 TN**, 2 uncertain recommendations; recorded discrepancies unchanged |
| `make evaluate-real` | Passed: **45 TP / 0 FP / 0 FN / 123 TN**, 11 uncertain recommendations; baseline unchanged |
| `make evaluate-real-v2` | Passed: **109 TP / 273 FP / 0 FN / 177 TN**, 13 uncertain recommendations; mapping-fallback baseline unchanged |
| `make evaluate-real-v3` | Passed: **41 TP / 43 FP / 0 FN / 6 TN**; the 30 definitions outside discovery remain outside the metric denominator |
| `make verify-pilot` | Passed: readiness, built UI, public demo, protected analyses, frozen report equality and no report storage |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e` | **174 passed**, no failures or skips, across the existing five browser projects |
| `git diff --check` | Passed |

Focused runs: **15 passed** for the retained phone-first-result, keyboard/touch and
semantic contrast checks; **10 passed** for the new entry/control/reduced-motion
checks; **10 passed** for the built pilot after the field-size correction. The
final full browser run includes all of these cases. Existing Node color-environment
warnings remain non-failing. The first full browser run caught a fractional Firefox
pilot-field height (43.9999847 px); increasing the field to 48 px fixed it without
weakening the assertion. An initial Python run was interrupted after 388 passes and
one skip while the longer offline tests were running; the final complete run above
supersedes it. No check remains blocked.

Before/after browser inspection covered all five requested viewports in both themes
with the demo and pinned Cachetools LFU report, plus long identifiers, empty and
zero-discovery states, deleted/mixed evidence, loading/error recovery and the pilot
form. Screenshots were inspected and the tablet summary was refined after crowded
large-value labels were observed. The final capture records show no horizontal page
overflow or JavaScript page errors. Zoom verification was bounded to 200%-equivalent
viewport reflow and 2× page-scale zoom; it was not a native browser-menu or
screen-reader certification. No independent usability review was performed.

All **138 protected files/artifacts** match the task-start hashes: 106 corpus files,
21 Python source modules, two benchmark receipts, four stable evaluation reports,
two Python project/dependency files and three frontend dependency/type-contract files.
The preexisting phone regression is unchanged, and `docs/REPOSITORY_REVIEW.md` is
byte-identical to its starting uncommitted version. Existing roadmap/README/context/
validation edits were extended, not discarded. This milestone adds presentation
changes, browser regressions, documentation and 12 representative screenshots.
Nothing is staged or committed.

Final local receipts: `reports/milestone8a-check-final.log`,
`milestone8a-evaluations.log`, `milestone8a-pilot-final.log`,
`milestone8a-format-final.log`, `milestone8a-browser-final.log`,
`milestone8a-preservation.json`, and the `milestone8a-before/` / `milestone8a-after/`
capture directories. These are local artifacts, not a claim of CI publication or
new screenshot-comparison infrastructure.

## PR #13 browser timeout follow-up — November 15, 2026

The owner committed milestone 8A as `244d608` and opened
[PR #13](https://github.com/danielpan01/CodeImpact/pull/13). Both the
[pull-request run](https://github.com/danielpan01/CodeImpact/actions/runs/43784016835)
and [push run](https://github.com/danielpan01/CodeImpact/actions/runs/43784012008)
failed in the browser step: **173 passed, 1 failed** in each run. The new entry
refinement test exceeded its **30-second total test timeout** in `webkit-phone`.
This was not a workflow timeout. The PR run's trace shows successful checks through
four complete viewport/theme pairs and the fifth viewport's light theme, before
the timeout interrupted the next theme switch. The push run exhausted the same
budget earlier, while loading another viewport. No preceding assertion failed.
Both runs passed `make check`, all four evaluations and `make verify-pilot`; the
Linux PR run passed **811 Python tests** with one non-failing deprecation warning.

The local fix parameterizes the five entry viewport cases into separate tests,
each with an isolated page and the unchanged default timeout. Both themes,
keyboard order, close/focus restoration, 44 px controls, overflow and loaded report
assertions remain in every case. No retries, increased timeouts or relaxed
assertions were added. The full suite now contains **194 cases** because each of
five browser projects runs five entry cases instead of one. Application code,
analyzer behavior and the existing phone-first-result regression are unchanged.

Focused verification: `npm run test:e2e -- --project=webkit-phone --grep
'entry refinement' --repeat-each=3 --workers=2` passed **15/15** locally.
The full `npm run test:e2e -- --workers=2` run passed **194/194** with no skips
or failures across the existing five browser projects. Two workers match the
observed GitHub runs. Formatting and `git diff --check` passed; all **138 protected
files/artifacts** match the saved pre-milestone hashes, including stable evaluation
reports. The original phone-first-result test is byte-for-byte unchanged.
`make check` passed locally: **810 Python tests**, **1 expected Linux-only
address-space skip**, one non-failing Starlette/httpx deprecation warning, Ruff
lint/format, mypy (21 modules), TypeScript and production build. The four evaluation
commands and standalone pilot verification were not rerun for this test-only
follow-up; their passing CI results above cover the unchanged application code.

Local receipts: `reports/pr13-ci-fix-focused.log`, `pr13-ci-fix-browser.log`,
`pr13-ci-fix-check.log` and `pr13-ci-fix-preservation.json`; the downloaded failing
trace is under `reports/pr13-ci-failure/`. These remain ignored local artifacts.

The fix remains unstaged and uncommitted; GitHub verification of it requires the
owner to commit and push it to the existing PR branch. The failing CI runs above
describe `244d608`, not the local follow-up.

## Milestone 8B diagnostics — November 15, 2026

Started from clean `main` at `e7e4c37aa149381c3a92324040337ee50d5e7a00`, merged
[PR #13](https://github.com/danielpan01/CodeImpact/pull/13). Its
[post-merge run](https://github.com/danielpan01/CodeImpact/actions/runs/43788431424)
passed. The earlier 8A implementation/timeout records above remain historical;
8B's new local changes are unstaged and uncommitted. No existing uncommitted work
was present or discarded. Starting status, patch, tracked hashes and protected
hashes were saved in `reports/milestone8b-before/` before editing.

The flat warnings list is now a lossless diagnostics browser: exact-format category
classification, report-validated file grouping, literal complete-text search,
optional category/file controls, matching/total occurrence counts, expandable groups
and explicit 50-note pages. Unknown/ambiguous messages and duplicates remain
accessible. Search covers collapsed groups and all pages. Existing selection,
evidence, graph and summary behavior is unchanged; export still serializes the
full original report. New analyses reset diagnostics state. See
[the rules and visual receipt](FRONTEND_MILESTONE8B.md) for supported formats and
fallback behavior, complete count semantics, before/after images and limitations.

Fresh API analysis confirmed **2 demo notes** and **3,128 LFU notes / 139 LFU
recommendations**. LFU groups are 2 scope, 3 imports, 2,988 unresolved calls and
135 dynamic calls; every returned occurrence is accounted for. The prior desktop
flat list was 90,210 px tall; the new collapsed-category overview is 543 px. Complete
entries remain reachable through disclosure and paging. These are local UI
measurements, not analyzer improvements or production performance claims.

### Observed final checks

| Command / check | Actual result |
| --- | --- |
| `make check` | **810 passed**, **1 expected Linux-only RLIMIT_AS skip**, 1 non-failing Starlette/httpx deprecation warning; Ruff lint/format, mypy (21 modules), TypeScript and production build passed |
| `make evaluate` | Passed; **23 TP / 0 FP / 2 FN / 32 TN**, 2 uncertain selections; exact existing discrepancies retained |
| `make evaluate-real` | Passed; **45 TP / 0 FP / 0 FN / 123 TN**, 11 uncertain selections; baseline unchanged |
| `make evaluate-real-v2` | Passed; **109 TP / 273 FP / 0 FN / 177 TN**, 13 uncertain selections, 395/581 selected; baseline unchanged |
| `make evaluate-real-v3` | Passed; **41 TP / 43 FP / 0 FN / 6 TN**, 84/90 discovered definitions selected; the 30 outside-discovery definitions remain outside that denominator |
| `make verify-pilot` | Passed: readiness, built UI, public demo, protected analysis, frozen report equality and no report storage |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e` | **248 passed**, no failures or skips, across the existing five projects |
| Focused diagnostics browser run | **40 passed** across Chromium desktop/phone, Firefox and WebKit desktop/phone |
| Pure presentation cases | 7 classification/filtering/immutability cases, included in both Chromium projects in the full suite |
| `git diff --check` | Passed |

Regression-first evidence: the original flat-list UI failed the new duplicate/literal
search/export case because the search control did not exist. Initial implementation
runs found overly broad dropdown accessible names and WebKit rendering the new
selects below 44 px. Explicit names and 48 px heights fixed those failures; assertions
were retained. The initial failing run was stopped after enough evidence identified
the label issue. The final complete suite above supersedes intermediate runs.
Node color-environment warnings remain non-failing. No required check is blocked.

Browser tests cover recognized/unknown notes, duplicate counts, literal regex-like
text, Unicode and multiline content, full HTML-like text without script/image
execution, combined filters, no matches/reset, empty notes, entries after the first
50, focus when paging, retained filters/expansion across all views, reset on a new
report, accurate totals and full unchanged exports while filtered. LFU is exercised
from the pinned snapshot through the real API. Existing public PR/mock transport,
snapshot upload, Tests search/filter/sort, Map navigation, changed source,
mixed/deleted evidence, Back/Escape/focus, themes, reduced motion, phone first-result
and pilot access checks remain green.

Before/after inspection covered 1440×900, 768×1024, 390×844 and 360×844 in both themes.
The 16 demo/LFU records and 12 synthetic empty/unknown/long/no-match records report no
page overflow or JavaScript errors. Screenshots were inspected in each size/theme;
the small-report controls were simplified after visual review. Keyboard order,
visible focus, disclosure states and 44 px minimum targets are covered by the new
browser cases. This is not independent usability review, screen-reader certification
or a comprehensive rendered-accessibility audit. Milestone 8C remains future work.

### Preservation and local receipts

All **144 protected files/artifacts** remain byte-identical to the starting state:
106 corpus files, 21 Python source modules, two benchmark receipts, ten saved report
artifacts, two Python project/dependency files and three frontend dependency/type
files. This covers analyzer/scoring/discovery, resource limits, schemas, labels,
provenance and historical baselines. All four freshly generated stable evaluation
outputs match their starting hashes exactly; their established serializers already
omit elapsed time. The captured API demo/LFU reports match before/after with only
`stats.elapsed_ms` excluded. Full export equality includes the actual elapsed value
of each loaded report. The preexisting phone-first-result regression is unchanged.

Receipts: `reports/milestone8b-{check,evaluations,pilot,format,browser}.log`,
`milestone8b-red.log`, `milestone8b-diagnostics-final.log`,
`milestone8b-preservation.json`, and `milestone8b-before/` / `milestone8b-after/`.
Nine representative screenshots are retained under `docs/media/milestone8b/`.
Other local captures/scripts remain ignored; no new screenshot-comparison pipeline
or dependencies were introduced. README, architecture, frontend roadmap, build plan,
project context and this validation history reflect the actual local/merged status.

Preview: `CODEIMPACT_WEB_PORT=5183 CODEIMPACT_API_PORT=8013 make dev`, then open
http://127.0.0.1:5183 and Load demo → Analysis scope & limitations. An LFU snapshot
upload is prepared locally as `reports/milestone8b-lfu-snapshots.json`. The next
frontend task is **8C**; analyzer milestone 7 remains separate. Live hosting and the
human pilot remain deferred. No commits, staging, pushes, PRs or merges were performed
for 8B.

### Milestone 8B publication recheck — November 15, 2026

The owner subsequently authorized committing, pushing and merging the current
changes. The implementation-stage status above records the earlier handoff.
Before publication, the full checks were rerun: `make check` passed with **810
Python tests**, the same expected Linux-only skip and non-failing deprecation
warning, plus lint, formatting, types and the production build. All **248 browser
checks** passed without failures or skips. All four offline evaluations matched
their existing baselines, and `make verify-pilot` passed. Frontend formatting,
documentation link targets and diff whitespace checks passed. All **144 protected
files/artifacts** still match the original hashes. No application correction was
needed during this recheck; current roadmap wording was prepared for publication.

Local logs: `reports/premerge-8b-check.log`, `premerge-8b-browser.log`,
`premerge-8b-evaluations.log` and `premerge-8b-pilot.log`. These are local results;
GitHub check and merge status is recorded on the publication pull request.

## Milestone 8C — rendered UI gates, November 15, 2026

Started from clean `main` at `c967862fd7152c6d2883d5289b762ea24b67857d`, merged
[PR #14](https://github.com/danielpan01/CodeImpact/pull/14). Its final branch and PR
checks passed; the [post-merge run](https://github.com/danielpan01/CodeImpact/actions/runs/43795661155)
also completed successfully before the new implementation was verified. Starting
status/commit, the empty existing patch and file hashes are retained under
`reports/milestone8c-before/`. No preexisting user changes were present or discarded.

The new local implementation adds 16 reviewed screenshot comparisons and 48 axe
rendered-accessibility cases, an explicit baseline-update command, isolated failure
artifacts, fixed complete report fixtures and a separate CI job. The canonical
Linux ARM64 image pins Ubuntu/font dependencies by digest and installs the exact
locked Playwright 1.65.0 Chromium 158.0.8127.18, revision 1254. Tests run with network
disabled and read-only expected images. The owner authorized installation of a
local Colima/Docker test runtime after inspection found no existing one. See
[FRONTEND_MILESTONE8C.md](FRONTEND_MILESTONE8C.md) for the image digest, commands,
fixture provenance, complete screenshot matrix and update/artifact policy.

The only report fixture normalization is `stats.elapsed_ms = 12.5`; no content is
masked. Threshold is 0.1 per pixel with zero differing pixels allowed, zero retries,
and explicit failure for missing expectations. Every initial/final baseline was
inspected. Inspection improved the empty, mixed-evidence and phone-first-screen
captures before acceptance; it did not hide application content or broaden tolerance.
Historical 8A/8B documentation images are unchanged.

### Observed checks

| Command / check | Actual final result |
| --- | --- |
| `make check` | **810 passed, 1 expected Linux-only RLIMIT_AS skip**, 1 non-failing Starlette/httpx deprecation warning; 94% statement coverage; Ruff lint/format (53 files), mypy (21 modules), TypeScript and production build passed |
| `make evaluate` | Passed; **23 TP / 0 FP / 2 FN / 32 TN**, 2 uncertain selections; stable report unchanged |
| `make evaluate-real` | Passed; **45 TP / 0 FP / 0 FN / 123 TN**, 11 uncertain selections; stable report unchanged |
| `make evaluate-real-v2` | Passed; **109 TP / 273 FP / 0 FN / 177 TN**, 13 uncertain selections, 395/581 selected; stable report unchanged |
| `make evaluate-real-v3` | Passed; **41 TP / 43 FP / 0 FN / 6 TN**, 84/90 discovered definitions selected; 30 outside-discovery definitions remain outside that denominator |
| `make verify-pilot` | Passed: readiness, static UI, public demo, protected analyses, exact frozen report and no report storage |
| `cd web && npm run format:check` | Passed, including the new test configs and scripts |
| `cd web && npm run test:e2e` | **248 passed**, no failures/skips, all five existing browser projects |
| Canonical `npm run test:visual`, through `CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- visual` | **16 passed twice consecutively** after the final corrections (11.4 s and 10.5 s); zero retries/updates |
| Canonical `npm run test:a11y`, through the same wrapper with `a11y` | **48 passed**, zero violations in the configured WCAG A/AA scope; 43.1 s |
| Native macOS `npm run test:a11y` | **48 passed**, 52.2 s; supplemental, not a canonical pixel comparison |
| Focused phone-first-result and diagnostics-state regressions | **10 passed** across all five browser projects |
| `git diff --check` | Passed |

Existing API/mock public-PR, snapshot/demo/export, search/filter/sort/counts,
selection/expansion, graph focus/fit/reset/pan/zoom, source limits, mixed/deleted
revisions, Back/Escape/focus restoration, phone/tablet/long paths, theme/reduced
motion, 44 px controls and built pilot access coverage all remain. Existing browser
selectors were updated to match the corrected full Tests/Changes accessible names;
assertions were not removed or relaxed. The phone-first-result test body is
byte-identical to the starting version.

### Failure and recovery evidence

- Normal comparison with no initial entry baseline: **1 expected failure** and
  **zero expected files created**. Missing expectations cannot silently pass CI.
- Native macOS `npm run test:visual` and `CI=1 npm run test:visual:update` both
  rejected execution as intended; canonical wrappers are required for comparisons,
  and CI cannot approve baselines. These guard checks are expected failures, not
  blocked canonical tests.
- `QUALITY_PROBE=visual` on the desktop light entry: **1 expected failure**, exactly
  **5,825 differing pixels** after changing the primary button to square/magenta in
  test DOM. Expected/actual/diff images and a trace were retained. All 16 baseline
  hashes remained identical before/after this probe. Recovery passed all 16 cases.
- `QUALITY_PROBE=a11y` on the same entry: **1 expected failure**, rule `button-name`,
  after removing only the button's accessible name in test DOM. Complete affected
  element/rule details were retained. Recovery passed all 48 cases.
- The initial native scan had **36 failing / 12 passing cases** due to the same
  navigation label/count mismatch. Including the visible counts in accessible names
  fixed it. No violation-count allowance or rule exclusion was introduced.
- Reviewing axe incomplete results also corrected unsupported labels on source
  `pre` elements, note-number spans and the library's generic controls wrapper.
  Named source regions, explanatory note text and a named zoom group preserve the
  existing visible UI. The attribution link now uses opaque shared surface/text
  tokens. Only its Map screenshot needed an intentional appearance update.
- An early concurrent behavioral run removed the default shared output directory,
  interrupting one baseline capture. Behavioral results now use `test-results/e2e`;
  canonical/native quality results each have separate directories. The corrected
  full suites and repeats passed. No retry or timing allowance conceals that issue.

Failure artifacts were copied to `reports/milestone8c-proofs/` before passing runs
replaced normal outputs. Probe flags exist only in test code and were absent from
final runs. Production code contains no deliberate defects. Fixture and baseline
updates are explicit developer actions; the normal CI job uses neither.

### Accessibility and visual limits

Axe 4.14.0 scans the full page with `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` and
`wcag22aa`. No app region is excluded and no rule is disabled. AAA/best-practice
rules and manual assistive-technology assessment are outside this automated scope.
All final violations are zero. Complete results still retain **six incomplete
color-contrast assessments**: transformed Map labels in four size/theme states,
and a partly clipped inspector label in the two desktop deleted-source states.
These are not silently promoted to passes or hidden by an exception list.

Agent review of the live local preview exercised keyboard input → Analyze PR →
snapshot → demo actions, visible focus, named source focus, Map zoom and phone
Escape/focus restoration in both themes. Measured actual rendered Map text/background
pairs were at least **4.96:1 light / 7.14:1 dark**. The complete phone evidence trails
were visually inspected. Reflow at 720×450 was inspected as the layout-viewport
equivalent of 1440×900 at 200%; an OS-level browser-zoom study was not performed.
These checks do not resolve every overlapping/scrolling graph contrast case. Manual
contrast and assistive-technology assessment remain coverage limits, not disabled
automated rules. No screen-reader testing, independent usability review or
accessibility certification is claimed.

Only pinned Chromium has pixel expectations. Firefox/WebKit, tablet and 360-pixel
phone coverage remain behavioral; the 16-image matrix deliberately avoids every
state/size/theme/browser combination. Visual fixtures do not replace real integration
checks or prove analyzer correctness. Full upstream source stays data and is never
executed, imported, installed or checked out.

### Preservation and handoff

All **186 protected files/artifacts** match their starting SHA-256 values:
**106 corpus files, 21 Python source modules, 44 historical media files, ten saved
report artifacts, two benchmark receipts, two Python dependency/project files and
the frontend report types**. All four newly generated stable evaluation reports
match their original bytes. This preserves analyzer/discovery/scoring/limits,
schema/stable IDs, evidence, labels, provenance and every historical baseline.
The sole new npm library is pinned axe; the existing installed Playwright version
is now exact-pinned without changing its version. Full exports remain unchanged.

Local receipts include `reports/milestone8c-{check,evaluations,pilot,format,browser}.log`,
`milestone8c-visual-{defect,recovery,final,final-repeat}.log`,
`milestone8c-{a11y-defect,a11y-recovery,a11y-final,native-a11y-final}.log`,
`milestone8c-preservation.json`, `milestone8c-canonical-environment.txt`,
`milestone8c-manual-review.json` and `milestone8c-proofs/`. The current artifact root
is `web/test-results/quality/`; reviewed expected images are committed-source
candidates under `web/tests/quality/baselines/`.

The new GitHub workflow has been prepared but **has not run remotely for these
uncommitted changes**. Local canonical results are not a remote CI claim. No
remaining required local check is blocked. Changes are unstaged/uncommitted, with
no commit, push, PR or merge performed. README, frontend roadmap, build plan,
project context and the new gate receipt reflect that boundary.

Local preview: `CODEIMPACT_WEB_PORT=5185 CODEIMPACT_API_PORT=8015 make dev`, then
http://127.0.0.1:5185. API health and the real demo were verified. Recommended next
work is the roadmap's bounded **milestone 7 test-discovery policy**, with original
baselines retained and new measurements versioned. Live hosting and the human pilot
remain owner-deferred.
The Colima test VM was stopped after verification; installed tools and cached
image remain available. The separate native local application preview remains up.


### Milestone 8C publication preparation — November 15, 2026

The owner subsequently requested a push of the completed milestone. Publication
uses `codex/frontend-milestone-8c`, keeping `main` unchanged. The unstaged/uncommitted
wording above records the earlier implementation handoff. The existing final check
logs were rechecked before publication; no application/test changes followed those
passing runs. All 186 protected files/artifacts still match their original hashes,
and the final whitespace check passes. Current documentation now distinguishes
implementation completion, branch publication and merge status. Remote Actions
results belong to the pushed commit; local results alone are not a remote pass.
No new PR or merge was authorized in this push request.

### Milestone 8C clean-checkout publication fix — November 15, 2026

The first published commit, `0734d036ff5aabe245f8246c0775959d5d35bc5a`, exposed
a setup failure in [Actions run 43800264793](https://github.com/danielpan01/CodeImpact/actions/runs/43800264793).
The `ui-quality` job could build the image, but Docker could not create
`/work/web/node_modules` inside the read-only repository bind. Both quality
commands exited **125 before any tests ran**. The local development checkout had
that directory already, which explained the difference from CI.

A separate copy containing only Git-tracked CodeImpact files, with no host
`node_modules`, reproduced the exact failure. The wrapper now creates that empty
mountpoint before binding the repository read-only; the isolated volume continues
to use the image's Linux dependencies. The same clean copy then passed **16/16
visual comparisons in 11.0 s** and **48/48 accessibility scans in 40.4 s**. No
expected images or tolerances changed. Frontend formatting passes, all **186**
protected files/artifacts retain their original hashes, and all **16** baseline
images remain byte-identical to the published commit. Reproduction/recovery logs
are `reports/milestone8c-clean-checkout-{reproduction,visual,a11y}.log`.
The follow-up commit's remote workflow is a separate result; the first failed run
is retained as publication history.
`make check` was rerun after the wrapper fix: **810 passed, one expected macOS
RLIMIT_AS skip, one existing Starlette/httpx warning**, 94% statement coverage,
lint/types and production build passing. The receipt is
`reports/milestone8c-publication-check.log`; `git diff --check` also passes.

## Milestone 7 — bounded test discovery (November 16, 2026)

Starting tree: clean, with no user edits. Milestone 8C was published at
`753e234bb306370b666c766d24b279c50fa0d878`; its branch checks passed. The owner
authorized its merge in [PR #15](https://github.com/danielpan01/CodeImpact/pull/15).
Merged commit `7084ab04dd60881a6dde6e91986911f1d9f6ece2` subsequently passed both
[post-merge jobs](https://github.com/danielpan01/CodeImpact/actions/runs/43808633061).
Milestone 7 started from that commit on local `codex/test-discovery-milestone-7`.
Its changes remain unstaged/uncommitted; no new commit, push, PR or merge was made.

### Scope and evidence

The shared `test-files-v2` filename policy adds literal, case-sensitive `test.py`
while retaining `test_*.py` / `*_test.py`, direct class methods and nested functions.
Utility/production filenames and compound-statement definitions stay excluded.
No runtime collection, configuration imports, dependency installation or upstream
execution occurred. Scoring, selection filters, stable IDs, graph direction,
deleted-symbol handling, typed paths, source/resource limits and application/export
schema 2.0 are unchanged. Milestone 9 fallback work was not included.

Before implementation or expanded recommendations, the 30 newly eligible Ordered
Set definitions received source-only draft labels: **1 affected, 17 unaffected,
12 uncertain**. The [label receipt](../corpus/real-v3/baselines/test-discovery-v1-labels.json)
retains exact source ranges and rationales. Its initial SHA-256 remains
`bb40f5912e4cc8e535c8aa908db2c44871a355336ca9f4457df862356653b879`.
No independent reviewer is claimed. The original 90 labels and 30 excluded entries
are untouched; uncertain definitions remain unknown even when not recommended.

Only `test_pop` is newly selected, with the existing conservative path
`test.py::test_pop → test.py::<module> → ordered_set.py::<module>`.
That is not a newly resolved instance call or observed test failure. All
recommendations pass the existing typed path/revision evidence validation.
The other five v3 analysis hashes and the full stable v2 measurement are unchanged.
A test-scoped replay of only the legacy filename predicate reproduces the **exact
original v3 first-report SHA-256 and original discrepancy failures**; production
analysis uses the current policy and refuses missing labels.

### Observed checks

| Check | Result |
| --- | --- |
| Discovery regressions before implementation | **8 failed, 7 passed**, demonstrating missing literal `test.py` support without changing old scope controls |
| Focused discovery/evaluation/preservation checks | **32 passed** after the final legacy replay test; no upstream code execution |
| Corpus and evaluation regression suite | **156 passed** after updating explicit versioned expectations; additional new cases are included in the full check |
| `make check` | **841 passed, 1 skipped, 1 warning**, 265.06 s; 94% statement coverage; Ruff lint/format, mypy (22 files), TypeScript and production build passed |
| `make evaluate` | Passed; **23 TP / 0 FP / 2 FN / 32 TN**, two uncertain selections; stable output byte-identical |
| `make evaluate-real` | Passed; **45 TP / 0 FP / 0 FN / 123 TN**, 56/201 selected, 11 uncertain selections; stable output byte-identical |
| `make evaluate-real-v2` | Passed; **109 TP / 273 FP / 0 FN / 177 TN**, 395/581 selected, 13/22 uncertain selected; complete measurement identical to mapping baseline |
| `make evaluate-real-v3` | Passed; **42 TP / 43 FP / 0 FN / 23 TN**, 85/120 selected, 0/12 uncertain selected; original 84/90 and 30 exclusions retained separately |
| `make verify-pilot` | Passed: readiness, static UI, public demo, protected analyses, exact frozen report and no report storage |
| `cd web && npm run format:check` | Passed |
| Focused browser regressions, one worker | **15 passed** across desktop/mobile Chromium, Firefox, desktop/phone WebKit |
| `cd web && npm run test:e2e -- --workers=1` | **253 passed**, 4.8 min; all five projects, no skipped tests or retries |
| Canonical `quality:container -- visual` | **16 passed**, 13.1 s, zero retries; no masks or tolerance changes |
| Canonical `quality:container -- a11y` | **48 passed**, 55.8 s; zero reported enabled-rule violations, six cases retain incomplete contrast findings |
| `git diff --check` | Passed; staging area empty and HEAD remains the 8C merge commit |
| Historical hashes | **176/176 protected files/artifacts unchanged**, including all 106 original corpus files, benchmark records, all 16 original 8C expected images and stable historical evaluation reports |
| Local preview | HTTP 200 for UI and health; real Ordered Set snapshot through the preview discovers 30 definitions and recommends only `test_pop` |

The one expected platform skip is `test_linux_address_space_limit`: macOS does
not enforce the tested Linux `RLIMIT_AS` behavior. The Python warning is the
existing Starlette/httpx test-client deprecation. Browser tooling reports the
existing `NO_COLOR`/`FORCE_COLOR` warning; Docker reports its legacy-builder
notice. No dependency upgrade was introduced to silence these warnings.

The first full check exposed the milestone 6 preservation test's exact 106-file
inventory assertion: three intentionally added versioned corpus receipts required
an explicit extension. The old receipt was not edited. The new preservation
receipt pins it, all old corpus bytes, the exact three additions, and the current
engine/evaluator inventory. Old source hashes remain historical; precisely five
changed implementation files have separately pinned current hashes.
The first evaluation-regression run also exposed eight obsolete wrapper/count
expectations, corrected to assert both the preserved originals and new versions.

Initial native browser attempts encountered an unset bundled-browser path and
restricted-process launch failures. The correctly launched parallel run then had
one new mobile assertion select a hidden result-row copy instead of the visible
inspector label, and six native WebKit timeouts with `html` intercepting pointer
hits before analysis. Scoping the assertion to the inspector fixed the selector.
The unchanged Safari entry/phone behavior passed in isolation and all 15 focused
cases passed with one worker; no forced clicks, increased timeouts, retries or
weakened assertions were added. The full local suite uses one worker to avoid
that concurrent native-browser issue; CI browser projects remain unchanged.

### UI and screenshot review

The new scope disclosure uses the 8A theme/control styles below results, preserving
the first complete recommendation. New browser cases cover 30 discovered definitions,
conservative evidence, changed source, full exports, zero discovery versus zero
recommendations, keyboard expansion and reaching the final scope paragraph.
The expanded desktop empty-state explanation initially clipped at the panel edge;
it now uses the existing scrollable results area, with an explicit viewport assertion.

The active zero-discovery fixture now contains authored unsupported filename and
conditional-definition cases. Its audit records both; the UI explicitly counts
only the one indexed test-shaped ordinary function. Original Ordered Set UI data
and its manifest entry remain archived unchanged. Other active fixture bytes are
unchanged apart from the already documented fixed elapsed-time convention.

The first canonical visual run passed 14/16, identifying the intended empty and
zero-discovery differences. Expected/actual/diff images and the actual running UI
were inspected. The new phone image uses the existing full-app-shell capture
pattern to include the complete disclosure; the earlier component capture clipped
its bottom despite correct live layout bounds. Exactly two reviewed expected
images were added under new names, retaining all old baselines:

- Empty phone: [8C before](../web/tests/quality/baselines/empty-phone-light.png) →
  [7 after](../web/tests/quality/baselines/milestone7-empty-phone-light.png).
- Zero discovery desktop: [8C before](../web/tests/quality/baselines/zero-discovery-desktop-dark.png) →
  [7 after](../web/tests/quality/baselines/milestone7-zero-discovery-desktop-dark.png).

The matrix remains 16 active comparisons, 18 retained image files. Canonical scans
use the documented 8C Linux ARM64/Ubuntu/Playwright 1.65.0/Chromium 158 environment.
Expanded scope is scanned in both themes and sizes; its collapsed visual capture
keeps the zero-discovery heading/action in view. The same six incomplete
`color-contrast` cases remain: transformed Map labels in four theme/size cases
(12 desktop nodes or six phone nodes), and one clipped trail label in each desktop
deleted-source case. No rules were disabled or regions excluded. These are manual
review findings, not established violations or certification. There was no new
screen-reader study, independent usability review, human pilot or live hosting.

### Artifacts, preview and next step

Current output files are `reports/real-v2-discovery-v1-evaluation.json` (fresh wrapper
5.0) and `reports/real-v3-discovery-v1-evaluation.json` (holdout wrapper 2.0).
Original output filenames, snapshots, freezes, labels, provenance and baseline
receipts are unchanged. The complete decisions and measurement comparison are in
[TEST_DISCOVERY.md](TEST_DISCOVERY.md). Starting hashes and the unchanged pre-analysis
label receipt are in `reports/milestone7-before/`; completion hashes/metrics are in
`reports/milestone7-preservation-result.json`. Run logs use `reports/milestone7-*`.
Canonical reports are under `web/test-results/quality/canonical/{visual,a11y}/`;
full axe findings are retained, with a compact review in
`reports/milestone7-a11y-review.json`. Browser artifacts use `web/test-results/e2e/`.

The local preview was verified at http://127.0.0.1:5185. To start it from the root:

```sh
CODEIMPACT_WEB_PORT=5185 CODEIMPACT_API_PORT=8015 make dev
```

The local test VM was stopped after canonical verification. Hosting and the human
pilot remain owner-deferred. Next is **milestone 9A**, one bounded Cachetools LFU
fallback pattern; its 125 false positives are unchanged. Do not combine the
remaining 9-series mechanisms or claim unselected/uncertain tests are safe to omit.

### Milestone 7 publication recheck — November 16, 2026

The owner subsequently requested committing, pushing and merging milestone 7.
The implementation-stage status above records the earlier handoff. All required
checks were rerun before publication: `make check` passed **841 Python tests**,
with the same expected macOS-only skip and existing deprecation warning, plus
lint, formatting, types and the production build. All **253 browser checks**
passed with one worker, without skips or retries. All four evaluations matched
their recorded baselines, and `make verify-pilot` passed.

The canonical Linux ARM64 container passed **16 visual comparisons** and **48
accessibility scans**. The same six incomplete contrast cases described above
remain manual-review findings; there were no enabled-rule violations or changes
to masks, rules, tolerances or expected screenshots during this recheck. The
existing local test VM was started for these checks and stopped afterward.

All **176 protected historical files/artifacts** retained their original hashes,
and the pre-analysis label receipt retained its recorded SHA-256. Frontend
formatting, documentation link targets and diff whitespace checks passed. No
application correction was needed; current status wording was prepared for
publication. Remote CI and merge status are recorded on the publication PR.

Local logs: `reports/premerge-m7-{check,browser,evaluations,pilot,visual,a11y}.log`.

## Milestone 9A — bounded LFU callback fallback (November 16, 2026)

Started from clean merged milestone 7,
`a4d29a7c7c462c32f0bb7978e45708166b0106b0`. PR #16's push and PR quality/UI jobs
passed, as did [post-merge run 43930425754](https://github.com/danielpan01/CodeImpact/actions/runs/43930425754).
There were no pre-existing user edits. Work is on local branch
`codex/cachetools-lfu-milestone-9a`; HEAD is unchanged and all changes remain
unstaged and uncommitted. No push, PR or merge was performed.

### Source boundary and observed measurements

The [source decision and implementation review](LFU_CALLBACK_REVIEW.md) was drafted
before changing behavior. The existing nested-definition veto now permits only
unrebound local functions whose sole statement raises a literal builtin exception,
used directly as an argument to a source-known plain constructor. Existing mapping,
initialization, inheritance, revision and budget checks still apply. Unknown,
effectful, aliased/escaped and reflectively rebound callback/exception forms retain
fallback. No new edges, scores, report/API fields, discovery rules, dependencies or
source/resource limits were introduced. Upstream source was never run or imported.

Exactly one ID is removed and none added:
`tests/test_rr.py::RRCacheTest.test_rr_bad_choice`. LFU changes from **139/156**
selected (6 TP / 125 FP / 0 FN / 17 TN) to **138/156** (6 TP / 124 FP / 0 FN /
18 TN). All six affected and eight uncertain selections remain. Every retained
recommendation object is identical, including scores, distances, reasons, paths,
edge IDs and revisions. The graph, changed/removed symbols, source and 3,128 raw
notes are unchanged; only the same test leaves the impact list (394 → 393).

| Dataset | TP | FP | FN | TN | Uncertain selected / total | Change |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Authored, 25 cases | 23 | 0 | 2 | 32 | 2 / 2 | Full stable report unchanged |
| Real v1, 6 cases | 45 | 0 | 0 | 123 | 11 / 33 | Full stable report unchanged |
| Real v2, 6 cases | 109 | 272 | 0 | 178 | 13 / 22 | 394/581 selected; one fewer LFU FP; other five analyses identical |
| Expanded real v3, 6 cases | 42 | 43 | 0 | 23 | 0 / 12 | Complete measurement unchanged; 85/120 selected |

Original v3's 90-definition denominator and 30 exclusions remain frozen separately.
All datasets retain their labels, uncertain classifications and known mistakes.
These are development/regression cases, not unseen or independently reviewed
validation. There is no claim of runtime failures or safe test skipping.

### Verification actually run

| Check | Observed result |
| --- | --- |
| Initial callback regressions before implementation | Five expected exclusion failures, 28 controls passed |
| Additional reflective-binding controls before correction | Three failures exposed unsafe assumptions; fixed with conservative declines |
| Final focused mapping regressions | **114 passed**, including 47 callback tests |
| Preserved LFU replay / retained evidence regression | Exact milestone 7 analysis hash reproduced with only the historical nested-definition veto; every current path validated |
| `make check` | **894 passed, 1 skipped, 1 warning**, 94% statement coverage; Ruff lint/format, mypy and production build passed |
| `make evaluate` | Passed; authored discrepancies and stable bytes unchanged |
| `make evaluate-real` | Passed; v1 discrepancies and stable bytes unchanged |
| `make evaluate-real-v2` | Passed; strict `lfu-callback-v1` engine, history and current measurement match |
| `make evaluate-real-v3` | Passed; strict replay and preserved discovery/first-run chains match |
| `make verify-pilot` | Passed: built UI, readiness, public demo, protected analysis, exact report and no storage |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e -- --workers=1` | **253 passed**, no skips or retries, Chromium/mobile/Firefox/WebKit phone projects |
| `CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- visual` | **16 passed**, zero expected-image changes |
| `CODEIMPACT_DOCKER_CONTEXT=colima-codeimpact npm run quality:container -- a11y` | **48 passed**, no enabled-rule violations; six unchanged incomplete contrast cases |
| Determinism | All four full report files byte-identical with seeds **7 and 173**; all 12 v2/v3 cases identical with reversed snapshot order; existing authored reordering/repeat tests passed |
| Integrity / whitespace / documentation targets | All **186 protected hashes**, including **109 historical corpus files**, unchanged; staged diff empty; `git diff --check` and local Markdown targets passed |

The native Python skip is `test_linux_address_space_limit`: `RLIMIT_AS` enforcement
is Linux-only. The existing Starlette test-client deprecation warning remains.
Browser processes also emit the existing `NO_COLOR`/`FORCE_COLOR` environment warning;
it does not skip or alter assertions. The browser suite uses the documented one-worker
native setup, without forced clicks, retries, timeouts or weaker assertions.

The first broader focused pass found an old current-v2 expectation still comparing
to the historical mapping result; it now explicitly checks both the preserved
mapping/discovery equality and the new current receipt. A new evidence test's source
field typo was also fixed. Final full verification has no remaining test failures.
The complete native suites were rerun after tightening the reflection boundary.

### UI preservation and remaining findings

8A styling, 8B lossless diagnostics and 8C quality infrastructure are unchanged.
The live-analysis LFU browser expectation changes deliberately to 138 and asserts
absence of the exact removed ID, while retaining 3,128 notes and full export checks.
Historical UI fixtures, all 18 screenshot PNGs, masks, tolerances and axe rules remain
byte-identical. Canonical comparisons use the existing pinned Linux ARM64 environment.

Axe's six incomplete `color-contrast` cases remain: Map in both themes at desktop
(12 nodes each) and phone (six each), plus one clipped trail label in each desktop
deleted-source state. These remain manual-review findings, not enabled-rule
violations or accessibility certification. No independent usability review was done.
The existing Colima VM was started for canonical checks and **stopped afterward**;
its stopped state was verified. Live hosting and the human pilot remain deferred.

### Receipts and handoff

New `lfu-callback-v1` v2/v3 receipts and a preservation extension link their unchanged
`test-discovery-v1` predecessors. Current output files are
`reports/real-v2-lfu-callback-v1-evaluation.json` (fresh wrapper 6.0) and
`reports/real-v3-lfu-callback-v1-evaluation.json` (holdout wrapper 3.0). Existing report
filenames and all historical receipts are retained. Application/export report 2.0
and evaluation schema 1.0 remain unchanged. Normal commands reject drift rather
than rewriting baselines.

Local evidence: `reports/milestone9a-before/`, `reports/milestone9a-*.log`,
`reports/milestone9a-determinism.json`, `reports/milestone9a-preservation-result.json`
and `reports/milestone9a-a11y-review.json`. Full canonical output is under
`web/test-results/quality/canonical/{visual,a11y}/` and native browser artifacts under
`web/test-results/e2e/`.

Next: **one milestone 9B descriptor instance/classmethod pattern**, with its 31
false positives and eight uncertain definitions considered explicitly. Keep Slugify's
117 false positives and 9C module-data work separate. The 124 remaining LFU mistakes,
authored fixture/runtime-import misses and unmodeled dynamic dispatch remain open.

### Milestone 9A publication recheck — November 16, 2026

The owner explicitly authorized committing, pushing and merging this milestone.
Before publication, `origin/main` was refreshed and matched the starting commit
`a4d29a7c7c462c32f0bb7978e45708166b0106b0`; there was no base-branch divergence.
The implementation was reviewed without further analyzer changes. Current roadmap
wording now identifies descriptor refinement as the next bounded 9B slice.

The publication recheck passed `make check` (**894 passed, one Linux-only skip,
one existing warning**, 94% coverage, lint/format, typing and production build),
all four offline evaluation commands, `make verify-pilot`, frontend formatting,
and the full one-worker browser suite (**253 passed**). The canonical Linux ARM64
checks passed **16 visual comparisons and 48 accessibility scans**. No expected
image, mask, tolerance or axe rule changed. The six incomplete contrast findings
described above remain; enabled-rule violations are zero.

All **186 protected hashes** still match, including **109 historical corpus files**.
The four current report hashes exactly reproduce the recorded implementation and
determinism receipts. Markdown file targets and `git diff --check` pass. Evidence
is saved in `reports/premerge-9a-{check,evaluations,pilot,browser,visual,a11y}.log`
and `reports/premerge-9a-a11y-review.json`. PR checks and the merge are separate
publication steps; these local results do not claim a future CI outcome.

## Milestone 9B — bounded descriptor binding

The working tree started clean on `main` at merged milestone 9A
(`41753b3522246fe8c947a27326ada95b1c285dce`). The remote main ref matched.
All four PR #17 checks and both jobs in the
[post-merge quality run](https://github.com/danielpan01/CodeImpact/actions/runs/43965036481)
passed. The 9B work is unstaged and uncommitted.

Ordinary zero-argument class lookup reaches a separate unbound wrapper in the
pinned Cachetools case. That wrapper has no receiver to forward. The proof
removes `tests/test_cachedmethod.py::UnboundMethodTest.test_class_call_without_instance`
from conservative module propagation. Direct raw calls and ambiguous classmethod
paths retain their existing evidence across both revisions. The synthetic controls
include affected routes because the pinned descriptor case has no affected labels.
[Source review, exact IDs and measured results](DESCRIPTOR_REFINEMENT_REVIEW.md)

Descriptor selection changes from **36/154 to 35/154**, with 0 TP, 30 FP, 0 FN and
116 TN. Five uncertain definitions remain selected and three remain unselected.
All 35 retained recommendations, graph data, source and diagnostics match their
prior values. The other five v2 analyses match their historical hashes.

| Evaluation | TP / FP / FN / TN | Uncertain selected / unselected | Result |
| --- | ---: | ---: | --- |
| `make evaluate` | 23 / 0 / 2 / 32 | 2 / 0 | Stable report matched |
| `make evaluate-real` | 45 / 0 / 0 / 123 | 11 / 22 | Stable report matched |
| `make evaluate-real-v2` | 109 / 271 / 0 / 179 | 13 / 9 | 393/581 selected, strict successor receipt matched |
| `make evaluate-real-v3` | 42 / 43 / 0 / 23 | 0 / 12 | 85/120 selected, full expanded measurement matched |

V2 and v3 write separate `descriptor-binding-v1` reports using wrappers 7.0 and
4.0. Their current source and measurement hashes link `lfu-callback-v1` and the
earlier receipt chains. The original v3 denominator and 30 exclusions remain
frozen. The audit matched **200 protected hashes**, including **111 prior corpus
files**, the screenshot baselines, UI fixtures and historical reports. The
canonical data for every evaluation matched with hash seeds 7 and 173.
Reversing snapshot file order across all **43 cases** produced identical
analysis and validated evidence, excluding only `stats.elapsed_ms`.

Before the change, two intended exclusion tests failed and 25 controls passed.
A later control exposed an exception-superclass path that could still reach the
raw descriptor, and the final guard follows that path. The first full run
overlapped this correction and reported ten current-engine hash failures while
the versioned receipts were being refreshed. Verification was restarted once
the source and receipts matched.

| Check | Observed result |
| --- | --- |
| Final focused descriptor, evidence, receipt and 9A callback regressions | 86 passed |
| Final `make check` | 933 passed, one Linux-only skip, one existing Starlette deprecation warning, 94% statement coverage. Ruff, mypy and production build passed. |
| `make verify-pilot` | Passed local readiness, built UI, public demo, protected requests, exact report and storage checks |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e -- --workers=1` | 253 passed across Chromium, mobile, Firefox and WebKit projects |
| Canonical Linux ARM64 visual comparisons | 16 passed |
| Canonical Linux ARM64 accessibility scans | 48 passed, zero enabled-rule violations |
| `git diff --check` and preservation audit | Passed |

The existing Colima `codeimpact` profile ran both canonical suites with Docker
context `colima-codeimpact` and was stopped afterward. Six incomplete
`color-contrast` findings still require manual review. These cover Map in both
themes at desktop (12 nodes each) and phone (six nodes each), and one clipped
trail label in each desktop deleted-source state. Screenshots, fixtures, masks,
tolerances and axe rules match their starting hashes. The browser run emitted
the pre-existing `NO_COLOR` / `FORCE_COLOR` environment warning.

Local evidence is under `reports/milestone9b-*`, including the starting hashes,
regression logs, determinism results and canonical axe summary. The analyzed
repositories were read as source data. Labels remain agent drafts. The next
bounded roadmap slice covers one Slugify fallback mechanism, with hosting and
the human pilot deferred.

### Milestone 9B descriptor publication review

The owner authorized publication of the descriptor slice. Three new regressions
failed against the original local implementation. The supported proof now declines
when a property getter or non-`None` initializer result could change control flow,
and it advances supported iterators on each `next()` call. All three regressions
pass with the corrections.

The local recheck passed the focused descriptor, callback, receipt and performance
tests, all four strict offline evaluations, local pilot verification and frontend
formatting. All **200 protected hashes** still match. Only engine and link hashes
changed in the three new receipts. Their measurements and annotations reproduce
the same recorded results, including the single removed recommendation and every
uncertain outcome. The original local verification above describes the initial
implementation. The pull request records checks for the final publication commit.

## Milestone 9B — bounded Slugify dispatch

Work started from clean local and remote main at
`383b819667f91e3bcf6a39e23c1cf5a7b6b3554e`, the merged descriptor milestone.
All four PR #18 checks and both jobs in the
[post-merge quality run](https://github.com/danielpan01/CodeImpact/actions/runs/43974800145)
passed. The local Slugify work remains unstaged and uncommitted.

The pinned `TestSlugify.test_accented_text` calls the public re-export with
the omitted legacy default. The existing binder and literal guard evaluator,
together with the eager and selected-module audit, prove the terminal legacy
branch in both revisions. The audit retains paths on unknown arguments,
callable escapes, changed leaf modules, imports with unsupported effects,
and exhausted budgets. Fixed external backend calls use the captured-source
boundary described in the review. The analyzer only reads source and AST data.
[Source trace, exact IDs and retained evidence](SLUGIFY_FALLBACK_REVIEW.md)

Two intended exclusion controls failed before the new filter. An early synthetic
rebinding control had no prior recommendation because its only callable was
shadowed. The isolated predecessor replay of the corrected fixture reports two
failures and 23 passing controls. Additional red tests caught a reachable eager
invocation and an undefined external-import result shape. The final proof treats
both as conservative. The baseline evidence regression reproduces the exact
prior analysis hash and verifies every retained recommendation field.

| Evaluation | TP / FP / FN / TN | Uncertain selected / unselected | Result |
| --- | ---: | ---: | --- |
| `make evaluate` | 23 / 0 / 2 / 32 | 2 / 0 | Exact stable report matched |
| `make evaluate-real` | 45 / 0 / 0 / 123 | 11 / 22 | Exact stable report matched |
| `make evaluate-real-v2` | 109 / 205 / 0 / 245 | 13 / 9 | 327/581 selected, strict successor receipt matched |
| `make evaluate-real-v3` | 42 / 43 / 0 / 23 | 0 / 12 | 85/120 selected, complete expanded measurement matched |

Boundary drops from **108/133 to 42/133**. All 66 removed IDs are conservative
false positives against the preserved drafts. The same 28 affected definitions
remain selected and the same three uncertain definitions remain unselected.
There are zero added IDs. All 42 retained recommendations match their previous
score, reason, path and revisions. The ASCII case, LFU, descriptor and both
Atomicwrites analyses match their complete prior hashes. V2 has 51 resolved,
269 conservative and seven changed-test recommendations. Slugify retains
51 draft false positives across Boundary (14) and ASCII (37).

V2 and v3 write distinct `legacy-dispatch-v1` reports using wrappers 8.0 and 5.0.
The two receipts link `descriptor-binding-v1` and its predecessors. The audit
matched **221 protected hashes**, including all **113 historical corpus files**,
the historical reports, screenshot baselines and fixtures. The original v3
outside-discovery inventory remains frozen. Every evaluation is byte-identical
under hash seeds 7 and 173. Reversing file order reproduces stable analysis and
valid evidence for all 43 cases, excluding only `stats.elapsed_ms`.

| Check | Observed result |
| --- | --- |
| Focused dispatch, call-argument, evidence and receipt regressions | 92 passed |
| `make check` | 964 Python tests passed, one expected Linux-only skip, one existing Starlette deprecation warning, 93% statement coverage. Ruff, mypy and production build passed. |
| `make verify-pilot` | Local readiness, built UI, public demo, protected requests, exact report and storage checks passed |
| `cd web && npm run format:check` | Passed |
| `cd web && npm run test:e2e -- --workers=1` | 253 passed across Chromium, mobile, Firefox and WebKit |
| Canonical Linux ARM64 visual comparisons | 16 passed |
| Canonical Linux ARM64 accessibility scans | 48 passed with zero enabled-rule violations |
| `git diff --check` and protected hashes | Passed |

The existing `codeimpact` Colima profile ran the canonical suites with context
`colima-codeimpact` and was stopped afterward. The six existing incomplete
`color-contrast` cases still need manual review. They cover both themes for
desktop and phone Map nodes, and a clipped trail label in both desktop
deleted-source states. The native browser processes emitted the existing
`NO_COLOR` / `FORCE_COLOR` environment warning.

Local logs and preservation receipts are under `reports/slugify-*`. Labels
remain agent drafts pending independent review. The next roadmap slice is
one bounded **9C module-data** mechanism. Hosting and the human pilot remain
deferred.

### Slugify prepublication unittest lifecycle review

Two source-only regressions reproduced missing recommendations when the test body
took the legacy route but `__new__` or `doCleanups` called the edited function.
The pre-fix run had two failures and one passing plain `TestCase` control. The
proof now requires an unambiguous direct standard `TestCase` subclass with only
distinct undecorated test methods and passive class statements. This covers
lifecycle overrides without depending on a list of unittest hook names. Both new
cases retain a validated conservative path in both revisions. The plain control
still qualifies for exclusion.

The focused suite passed **95 tests**. All four offline evaluation commands and
`make verify-pilot` passed. The post-fix v2 and v3 reports differ from the prior
local reports only in engine and baseline hashes. Boundary still selects **42/133**,
removing exactly the same 66 IDs and preserving all 28 affected selections and
all three unselected uncertain definitions. ASCII, retained evidence, and all 221
protected hashes match their prior records. Only dependent hash fields changed in
the three unpublished receipts. All four reports match with hash seeds 7 and 173.
Reversed snapshot inputs reproduce stable analysis and valid evidence for all 43
cases.

`make check` passed Ruff, mypy, the production build and **967 Python tests**,
with one expected Linux-only skip, one existing Starlette deprecation warning
and 93% statement coverage. Frontend formatting and all **253 browser tests**
passed. The canonical Linux ARM64 rerun passed **16 visual comparisons** and
**48 accessibility scans**. The same six incomplete contrast findings remain
for manual review, with zero enabled-rule violations. The CodeImpact Colima VM
was stopped. `git diff --check` passed and all changes remain unstaged and
uncommitted. Logs and comparison records are under `reports/slugify-lifecycle-*`.

### Slugify publication recheck

The owner authorized publication after rechecking the lifecycle fix. Local main
fast-forwarded over the health-report commit `005c2d00be00f2bc7c185064f4712a6c9d301317`,
which touched only `docs/maintenance/daily-health.md`. The milestone edits carried
over intact. The focused suite passed **95 tests**, all four offline evaluations
matched the strict baselines, and `make verify-pilot` passed. All **221 protected
hashes** match, including **113 prior corpus files**. The full final-candidate CI
results are recorded on the publication pull request.

## Milestone 9C — literal rule-table dependencies

Started from clean local and remote main at
`614e18bfd5d7f38b0a1a8564ba470f2fc34ded20`, merged Slugify PR #19.
All four publication checks and the
[post-merge quality run](https://github.com/danielpan01/CodeImpact/actions/runs/43984577616)
passed. There were no pre-existing working-tree edits. Implementation and
verification read the captured upstream source as data.

The source review identified two independent initialization seeds in
`inflection_rules`. Production edits `PLURALS` and `SINGULARS`, while
the test module edits `SINGULAR_TO_PLURAL`. The new proof checks literal-table
reads through tests, parameter decorators, defaults and transitive calls, with
an eager initialization audit. It removes each test's contribution from one
module seed only after both revisions support exclusion.
[Exact source pattern, removed IDs and evidence comparison](MODULE_DATA_REVIEW.md)

Three focused regressions failed before implementation and 16 controls passed.
They demonstrated unrelated tests sharing changed production/test modules and
source-owned rule registration. Later controls cover mutations, aliases and
re-exports, data escape, defaults, eager effects, unknown decorators and lifecycle,
deleted bindings, revision differences, recursion and query budgets.

The first exploratory replay changed titleize through its edited parameter table.
Its production module has a different function-body edit. The final proof declines
whenever a reachable module has another change shape, and all five nontarget v3
analyses now match their prior hashes. A focused regression protects this scope.
An initial evidence test expected identical retained recommendations and exposed
four valid replacement paths. It now asserts their exact production paths,
distances, scores and revision evidence.

Final review added six failing source-only regressions for derived global data,
table-dependent eager conditions, helper calls in defaults, function setup and
teardown, and captured conftest fixtures. The tightened audit retains these
unproven effects and still supports literal-only rule registration. Current
measurements remain identical; only unpublished successor hashes were refreshed.
The first full Python run had loaded the older evidence assertion and failed
there (998 passed, one expected skip). It was rerun after the assertion and final
source safeguards were complete.
Three additional failing controls cover changed container types and malformed or
mutated parameter rows. They pass after the shape/collection guard. An initial
guard also declined unchanged parameter comprehensions; restricting its arity
check to the changed binding restores the exact intended corpus result without
allowing changed-data reads or collection effects.

Inflection rules selects **8/22**, with **6 TP / 2 FP / 0 FN / 14 TN**.
Exactly 14 draft false-positive IDs are removed, with zero additions. All six
affected definitions remain selected. Four retained recommendation objects match
their predecessors. Four lose their unrelated test-module path and use an existing
two-hop production path in both revisions, changing priority from 50 to 40 under
the existing scoring formula. Every retained explanation stays conservative.

| Evaluation | TP / FP / FN / TN | Uncertain selected / unselected | Result |
| --- | ---: | ---: | --- |
| `make evaluate` | 23 / 0 / 2 / 32 | 2 / 0 | Stable report matched |
| `make evaluate-real` | 45 / 0 / 0 / 123 | 11 / 22 | Stable report matched |
| `make evaluate-real-v2` | 109 / 205 / 0 / 245 | 13 / 9 | Entire 327/581 measurement matched |
| `make evaluate-real-v3` | 42 / 29 / 0 / 37 | 0 / 12 | Strict current baseline matched, 71/120 selected |

Titleize, both PyISO8601 cases, Ordered Set and all six v2 analyses match their prior
hashes. The new `literal-tables-v1` v2/v3 receipts link the preserved
`legacy-dispatch-v1` files and earlier chains. Fresh wrapper 9.0 and holdout
wrapper 6.0 use distinct output filenames. All **250 protected hashes** matched,
including **115 historical corpus files**, historical reports and all UI fixtures
and screenshot baselines. The original v3 denominator and excluded inventory,
draft labels, review packs and provenance remain preserved. Normal gates enforce
current engine hashes, exact measurements and predecessor integrity.

All four evaluation reports match byte for byte under hash seeds **7 and 173**.
Reversed snapshot input order matches stable analysis for all **43 cases**.
The only excluded volatile field is `stats.elapsed_ms`. Typed path and revision
validation runs on every recommendation. A test-scoped predecessor replay also
reproduces the exact previous Inflection analysis hash.

| Verification | Observed result |
| --- | --- |
| Focused table, evidence, history and preservation tests | 58 passed |
| `make check` | Ruff lint/format, mypy (25 modules), 1,008 tests passed, one expected skip, 93% coverage, TypeScript and production build passed |
| `make verify-pilot` | Readiness, built UI, public demo, protected requests, exact report and storage checks passed |
| Frontend formatting | Passed |
| Full desktop/mobile browser suite, one worker | 253 passed |
| Canonical Linux ARM64 visual comparisons | 16 passed |
| Canonical Linux ARM64 accessibility scans | 48 passed, zero enabled-rule violations |
| Protected hashes, staged diff and whitespace | Matched, empty staged diff and `git diff --check` passed |

The final native-browser rerun first encountered sandbox process-launch failures
(`SIGABRT` and `EPERM`). It was interrupted with 135 launch failures, 22 passes,
one interrupted test and 95 not run. The full suite was restarted with process
permissions; no assertion, browser setting or dependency was changed to bypass
the failure. The failed attempt is in `reports/module-data-browser-sandbox.log`.

The Python skip is `test_linux_address_space_limit`: `RLIMIT_AS` enforcement is
Linux-only and this host is macOS. The one warning is the existing
Starlette/httpx test-client deprecation. No Python test failed in the final run.

Six pre-existing incomplete contrast findings still need manual review. These
concern Map labels in both themes and sizes and the clipped desktop deleted-source
trail label. The full axe results match the previous findings. The existing
`NO_COLOR` / `FORCE_COLOR` browser environment warning remains. The CodeImpact
Colima test VM was started for the canonical gates and stopped afterward.

The implementation was handed off unstaged and uncommitted. The 14 exact removals,
six affected IDs and four evidence replacements are in MODULE_DATA_REVIEW.md. Local logs and
hash/determinism summaries are under `reports/module-data-*`. Labels remain
agent drafts pending independent review. The two rule-case false positives concern
empty/uncountable argument bypasses. The next bounded 9C slice can study
PyISO8601 validator/export handling. Hosting and the human pilot remain deferred.

## Milestone 9C — validator addition and package exports

Started from clean local and remote main at PR #20's merge
`c1bfd751b0c6f4f64434e3c6d90d08166346b6df`. Before edits, the pinned
validator report matched the literal-table baseline, with all eight definitions
selected. The two changed tests used one-node paths. The other six reached the
package initializer through their own module. The captured adjacent export
literals parse as one name, `is_iso8601ParseError`. The snapshots retain those
bytes. [Baseline trace, IDs and evidence](VALIDATOR_EXPORT_REVIEW.md)

The initial synthetic run had three expected failures and 18 passing controls.
Named and qualified consumers still had package fallback despite using existing
members. The new two-revision proof audits the additive initializer, the child
module and the consumer. Wildcards, dynamic or ambiguous binding, unproved
initialization and test lifecycle retain fallback. The 137 focused tests
include the new source-only cases, exact retained evidence, historical replay,
successor receipt tampering and preservation gates.

The validator addition now selects 4/8, with 2 TP, 2 FP, 0 FN and 4 TN
against its frozen draft labels. The two Hypothesis tests retain their
conservative package paths because the proof does not model decorated
execution. Both affected tests retain their exact one-node evidence.
The four removed recommendations and no other IDs leave the impacted list.
The 23 nodes, 36 edges and six changes match the predecessor.

| Evaluation | TP / FP / FN / TN | Uncertain selected / unselected | Observed result |
| --- | ---: | ---: | --- |
| `make evaluate` | 23 / 0 / 2 / 32 | 2 / 0 | Byte-identical report |
| `make evaluate-real` | 45 / 0 / 0 / 123 | 11 / 22 | Byte-identical report |
| `make evaluate-real-v2` | 109 / 205 / 0 / 245 | 13 / 9 | All six analyses and the full 327/581 measurement match |
| `make evaluate-real-v3` | 42 / 25 / 0 / 41 | 0 / 12 | 67/120 selected. Only the validator addition changes |

The new `additive-exports-v1` receipts link both literal-table receipts and
their earlier chains. Fresh wrapper 10.0 and holdout wrapper 7.0 use distinct
output paths. Application report schema 2.0 is preserved. All 237 captured
protected hashes match, including 117 historical corpus files and all tracked
UI source, fixtures and baselines. The frozen first runs, provenance and
draft labels are intact.

All four offline reports match byte for byte under hash seeds 7 and 173.
Reversed snapshot file order produces the same validated analysis in all
43 cases, excluding only `stats.elapsed_ms`. `make verify-pilot` passed local
readiness, built UI, public demo, protected requests, exact frozen report and
storage checks. No upstream source was run or imported. Independent label
review is pending.

| Verification | Observed result |
| --- | --- |
| Focused synthetic and evaluation regressions | 137 passed |
| `make check` | Ruff lint and format, mypy (26 modules), 1,036 tests passed, one skip, 93% coverage, TypeScript and production build passed |
| Frontend formatting | Passed |
| `npm run test:e2e -- --workers=1` | 253 passed across desktop and mobile Chromium, Firefox and WebKit |
| Historical hashes and final `git diff --check` | Passed |

The skip is the Linux-only address-space enforcement test on macOS. Existing
warnings are the Starlette/httpx test-client deprecation and the browser
`NO_COLOR` / `FORCE_COLOR` environment warning. Local logs are under
`reports/validator-*`. The implementation was handed off unstaged and uncommitted.

## Milestone 9C — test parameter tables and production body edits

Local and remote main started clean at PR #21's merge
`7f1f99d6b565fa90833f09c864661c45fb7629fe`. Before edits, the pinned
titleize report reproduced the `additive-exports-v1` hash and validated all
22 paths. Only `test_titleize` reached the changed production function and
its aggregate module seed. The other 21 tests reached their edited test
module. The pre-edit per-seed capture is under `reports/titleize-before/`.
[Source trace and exact IDs](PARAMETER_TABLE_REVIEW.md)

The first focused run against the old analyzer recorded two expected
failures and 19 passing controls. The mixed-change proof verifies the
production definition header and all other production statements, audits
eager initialization in both revisions, and requires direct registration
of the edited literal rows for parameter collection. Tests with unknown
collection, mutable or escaped table data and other production edits retain
fallback. Regressions cover direct and transitive production callers,
table-only and shared table readers, malformed rows, before-only resolved
evidence and a table-use path found in only one revision.

The current titleize case selects 2/22, with 1 TP, 1 FP, 0 FN and 20 TN
against the frozen draft labels. Both retained recommendation objects
match exactly. The remaining conservative recommendation is the test that
mutates `UNCOUNTABLES` with `try/finally` cleanup. Twenty tests lose only
their table contribution. The 40 nodes, 70 edges, three changed symbols and
revision evidence are preserved.

| Evaluation | TP / FP / FN / TN | Uncertain selected / unselected | Observed result |
| --- | ---: | ---: | --- |
| `make evaluate` | 23 / 0 / 2 / 32 | 2 / 0 | Byte-identical report |
| `make evaluate-real` | 45 / 0 / 0 / 123 | 11 / 22 | Byte-identical report |
| `make evaluate-real-v2` | 109 / 205 / 0 / 245 | 13 / 9 | All six hashes and 327/581 measurement match |
| `make evaluate-real-v3` | 42 / 5 / 0 / 61 | 0 / 12 | 47/120 selected. Only titleize changes |

The `parameter-tables-v1` v2 and v3 receipts link the preserved additive-export
and earlier baselines. Fresh wrapper 11.0 and holdout wrapper 8.0 write new
output filenames. The application schema remains 2.0. Of 240 protected
starting hashes, 239 match, including all 119 historical corpus files,
historical receipts, provenance and tracked UI source and visual baselines.
The one expected change is the pilot browser test's assertion of the two
rendered rows. No UI implementation changed.

The first `make verify-pilot` run failed at the original first-run hash
assertion. The verifier now reads the active, integrity-checked measurement
and validates the exact built-server report for the same frozen request.
It passed readiness, static UI, public demo, protected analysis and no-storage
checks. The original first run retains its hash.

All four reports match byte for byte under hash seeds 7 and 173. Under each seed,
all 43 cases with reversed snapshot file order produce identical analysis
with only `stats.elapsed_ms` excluded. Every recommendation in those reruns
passes typed validation. The original snapshots and draft labels were
preserved. Independent label review remains pending.

| Verification | Observed result |
| --- | --- |
| Focused synthetic, evidence and evaluation regressions | 177 passed |
| `make check` | Ruff lint and format, mypy (26 modules), 1,063 tests passed, one expected skip, 93% coverage, TypeScript and production build passed |
| Frontend formatting | Passed |
| `npm run test:e2e -- --workers=1` | 253 passed across desktop and mobile Chromium, Firefox and WebKit |
| Final `git diff --check` and staged diff | Passed. No staged files |

The skip is the Linux-only address-space enforcement test on macOS. Existing
warnings are the Starlette/httpx test-client deprecation and the browser
`NO_COLOR` / `FORCE_COLOR` warning. Local logs and integrity records are under
`reports/titleize-*`. The implementation was handed off unstaged and uncommitted.

## Milestone 10 — fresh-repository evaluation v4

Local and remote main were clean at merged PR #22,
`ed728a0851e87308c0ed454071ded12adb37eda8`. The v4 reference records 16
source hashes checked against that commit. The two shared evaluation wrappers
have compatibility changes for the new dataset. The analyzer, discovery,
scoring and application report contract retained the pinned behavior.

Repository, license and commit screening occurred before measurement. JSON
Logger was excluded for BSD-2-Clause, and Cached Property's considered windows
lacked two eligible changes. The protocol records the original and expanded
windows. The final sample uses six exact first-parent changes across Humanize,
IceCream and oyaml. All 33 pre-analysis files, including capture receipts,
complete supported source snapshots, draft labels, MIT notices, discovery
and source-only review pack, were frozen before analysis. The pre-analysis
freeze SHA-256 was
`faaa19165674dcebc5d5eeb16ae9fef4ba44d82b731e9f2ecd45b96423f4b123`.
[Protocol and decisions](../corpus/real-v4/PROTOCOL.md)

The preserved first stable report selects 92/105, with 19 TP, 57 FP, 0 FN,
13 TN and all 16 uncertain definitions selected. There are 87 conservative
and five changed-test explanations. All 64 IceCream mixed-case methods
remain outside discovery across the two changes. They are reported separately
from the metrics. The unannotated first run recorded six discrepancy messages.
The baseline records those exact expected cases, with no source-label changes.
Replay verifies the complete 2,191,394-byte first stable report by SHA-256 and
checks the discrepancy IDs again. [V4 results and scope](REAL_EVALUATION_V4.md)

The focused v4 and preservation tests passed, including incomplete and tampered
source, label partition, review metadata, typed revision evidence, drift and
a source-only review regeneration. The first focused attempt encountered a
test-only import path error for the repository scripts. The corrected tests
use an explicit path to the project scripts. No upstream source was executed
for capture, review or analysis. Independent review is pending, and the
review-workflow smoke check used a synthetic record only.

All five offline evaluations matched their recorded baselines. The four prior
stable reports match their pre-task copies byte for byte. All 121 historical
corpus files match their starting hashes, including the original labels,
provenance and `parameter-tables-v1` receipts. The v4 preservation receipt
records those files and the prior stable report hashes. Under both hash
seeds 7 and 173, the five full reports match byte for byte, and reversing
each snapshot's file order produces equal analysis for all 49 cases, excluding
only `stats.elapsed_ms`. Typed evidence validation passed in those reruns.

| Verification | Observed result |
| --- | --- |
| Focused v4, review and preservation tests | 20 passed |
| `make check` | Ruff lint and format, mypy (27 modules), 1,080 tests passed, one expected skip, 93% coverage, TypeScript and production build passed |
| All five offline evaluations | Passed. Prior stable reports match byte for byte |
| `make verify-pilot` | Passed for the existing local pilot and frozen v3 input |
| Frontend formatting and desktop/mobile browser suite | Formatting passed, 253 browser tests passed |
| Determinism and final `git diff --check` | Passed. No staged files |

The skip is the Linux-only address-space enforcement test on macOS. Existing
warnings are the Starlette/httpx test-client deprecation and the browser
`NO_COLOR` / `FORCE_COLOR` notice. Local logs and smoke-check records are
under `reports/v4-*`. The implementation was handed off unstaged and uncommitted.

## Mixed-case unittest discovery

Local and remote main started at merged PR #23,
`782eb227a9ae73006a5084766208a97f0f2c349c`, with a clean working tree.
Before implementation, frozen v4 replayed with 105 of 169 test-shaped
definitions discovered and 64 outside discovery. The audit covered the same
30 `TestIceCream` and two `TestIceCreamInstall` definitions in both revisions
of each pinned change. The new labels and source rationales were frozen before
expanded analysis. The original v4 files retain their starting hashes.

The initial synthetic regression run had seven expected failures and 22
passing controls. The implemented `test-files-v3` rule uses the same
eligibility check in the analyzer and corpus walker. It classifies each
revision independently and retains before-only deletion evidence. The frozen
v4 gate still runs with v2 and reproduces the original stable report. The new
`make evaluate-real-v4-unittest` gate checks the pre-analysis labels and the
separate observed measurement. Tests cover invalid ranges, incomplete labels,
output protection, evidence and measurement drift.

Expanded v4 discovers all 169 definitions and selects 156. The 64 new IceCream
selections include eight draft true positives, 48 draft false positives and
eight uncertainties. All 64 have typed conservative module/import paths
present in both revisions. The successor overall has 27 TP, 105 FP, 0 FN,
13 TN and 24 uncertain selections. All 157 historical corpus files and five
original replay reports match their starting hashes. Applying active discovery
to those same 49 cases changed only the two IceCream analyses.
[Results and exact IDs](REAL_EVALUATION_V4.md#mixed-case-unittest-successor)

All labels remain drafts pending independent source review. Upstream source
was parsed as data. Hosting and the developer usability pilot remain deferred.

| Verification | Observed result |
| --- | --- |
| Focused discovery, replay and preservation tests | 71 passed |
| `make check` | Ruff lint and format, mypy (28 modules), 1,117 tests passed, one expected skip, 93% coverage, TypeScript and production build passed |
| Five original offline evaluations | All matched their recorded baselines and starting report bytes |
| `make evaluate-real-v4-unittest` | Matched the separately recorded classifications and full stable report digest |
| Snapshot analysis API for both IceCream cases | Both returned 32 recommendations with schema 2.0 and matched the stable successor analyses |
| `make verify-pilot` | Local readiness, public demo, access gate and exact pinned pilot report passed |
| `npm run format:check` | Passed |
| `npm run test:e2e -- --workers=1` | 253 passed across desktop/mobile Chromium, Firefox and desktop/mobile WebKit |
| Determinism and evidence | All six reports matched byte for byte under hash seeds 7 and 173. For each seed all 55 case replays with reversed snapshot file order matched, excluding only `stats.elapsed_ms`, and passed typed path validation |
| `git diff --check` | Passed with an empty staging area |

An intermediate `make check` run caught a v2 replay source-hash mismatch
while the discovery source and its unpublished receipt were being updated.
The targeted reversal test passed once the source and receipt were finalized.
The final run had no failures. The macOS skip covers Linux-only address-space
enforcement. The existing warnings are the Starlette/httpx test-client
deprecation and Playwright's `NO_COLOR` / `FORCE_COLOR` notice.
The local verification logs are under `reports/unittest-*`.

## Guarded variadic timestamp fallback

Clean local main started at PR #24,
`58da6a4fa6505344ada8e965bd84e2a54ebc382f`. The predecessor replay selected
all 32 timestamp definitions. The source audit distinguished the edited
method, the display-only class fingerprint, and the independent module seed
from reordering the adjacent standard-library imports. It also traced the
package re-export, the singleton constructor, the existing unittest setup,
and the forwarded arguments in both revisions.

The pre-implementation synthetic run failed the two new exclusion and
replacement-evidence assertions, with 12 controls passing. The guarded
variadic proof now excludes the closed nonempty-only call and retains
empty, mixed, unknown, opaque and one-revision paths. A synthetic test with an
independent dependency keeps its recommendation and gets an exact alternate
module path. The actual IceCream proof declines the conditional bindings,
dynamic package initialization and uncaptured frame-based helper effects.
Consequently the timestamp replay still selects 32/32, with 7 TP, 22 FP,
0 FN, 0 TN and all 3 uncertain definitions selected. All 32 IDs and their
conservative two-revision evidence are retained. There are no replacements.

Prepublication review reproduced four incorrect exclusions with captured
collection hooks or module lifecycle bindings. Those four regressions now pass:
the refinement declines when a captured `conftest.py` or an unsupported module
hook is present. No historical baseline was rewritten.

All 159 pre-existing corpus files and 11 pre-existing benchmark receipts
match their starting hashes, including the v4 labels, discovery overlay and
previous measurements. The six previous reports are byte-identical. Running
the active filter across their 55 case replays also leaves every complete
analysis unchanged, apart from the excluded timing field. The new
`make evaluate-real-v4-variadic` gate pins the successor measurement and
its exact delta. The five other v4 cases retain their complete analyses.
No upstream source was executed. The source labels remain drafts pending
independent review.
[Timestamp replay and exact IDs](REAL_EVALUATION_V4.md#icecream-timestamp-successor)

| Verification | Observed result |
| --- | --- |
| Focused fallback, discovery, replay and preservation tests | 56 passed |
| Implementation `make check` | Ruff lint and formatting, mypy (30 modules), 1,133 tests passed, one expected skip, 93% coverage, TypeScript and production build passed |
| All seven offline evaluations | Matched all recorded measurements and evidence |
| `make verify-pilot` | Local readiness, public demo, access gate and exact pinned report passed |
| `npm run format:check` | Passed |
| `npm run test:e2e -- --workers=1` | 253 passed across desktop/mobile Chromium, Firefox and desktop/mobile WebKit |
| Determinism and evidence | All seven full reports matched byte for byte under hash seeds 7 and 173. Each seed also matched all 61 reversed-snapshot replays, excluding only `stats.elapsed_ms`, with typed evidence validated |
| `git diff --check` | Passed with an empty staging area |

The macOS skip covers Linux-only address-space enforcement. Existing warnings
are the Starlette/httpx test-client deprecation and the Playwright
`NO_COLOR` / `FORCE_COLOR` notice. Local verification logs are under
`reports/icecream-*`. The implementation was handed off unstaged and uncommitted.

## Inline pytest parameter row fallback

Clean local main started at PR #25,
`ca15245a128583f3b63b7e4794c163778a698acd`. Before changes, the variadic
successor reproduced the pinned Humanize small-delta case at 20/33
selected, with 5 draft TP, 15 FP, 0 FN and 13 TN. The source and evidence
audit separated the edited `precisedelta` body from the new decorator row.
All 15 false positives and three of the true positives ended at the changed
test module. The isolated decorator audit accepted the eight base rows and
nine head rows with the direct `pytest` and `datetime` imports.

Before the implementation, two synthetic exclusion tests failed and 21
controls passed. The implemented proof isolates a single added, inline
row and permits a proven `datetime.timedelta` call with bounded numeric
literal keywords. It drops the unrelated closed-source test's module-only
recommendation and preserves direct, transitive and separate valid
dependencies. The existing literal-table query keeps the pinned Humanize
paths conservative. In both revisions, it encounters the uncaptured
`pkg_resources` import while inspecting the package initializer. The source
also contains an uncaptured `freeze_time` context and test decorators.
The successor therefore leaves all 20 recommendations, all 15 draft false
positives and all evidence paths intact. The source remains draft-labeled
and independent review is pending.

The new offline gate pins the original variadic report and the successor
measurement and recommendation delta. The other five v4 analyses match,
including both IceCream cases, Humanize locale grouping and oyaml. Upstream
sources were read as data. All 160 pre-existing corpus files and 12
benchmark receipts match their starting hashes. All seven prior reports are
byte-identical. The active proof also preserves every complete analysis in the
61 prior case replays, excluding only timing.
[Source trace and exact IDs](REAL_EVALUATION_V4.md#humanize-inline-parameter-row-successor)

| Verification | Observed result |
| --- | --- |
| Focused parameter-row, literal-table, replay and preservation tests | 93 passed |
| `make check` | Ruff lint and formatting, mypy (32 modules), 1,162 tests passed, one expected skip, 93% coverage, TypeScript and production build passed |
| All eight offline evaluations | Matched their recorded measurements and evidence |
| `make verify-pilot` | Local readiness, public demo, access gate and exact pinned report passed |
| `npm run format:check` | Passed |
| `npm run test:e2e -- --workers=1` | 253 passed across desktop/mobile Chromium, Firefox and desktop/mobile WebKit |
| Determinism and evidence | All eight reports matched byte for byte under hash seeds 7 and 173. Each seed also matched all 67 reversed-file replays, excluding only `stats.elapsed_ms`, with typed evidence validated |
| `git diff --check` | Passed with an empty staging area |

The macOS skip covers the Linux-only address-space enforcement test.
Existing warnings are the Starlette/httpx test-client deprecation and
Playwright's `NO_COLOR` / `FORCE_COLOR` notice. Local logs are under
`reports/humanize-*`. The implementation was handed off unstaged and uncommitted.

## Explicit package re-export evidence

Clean local main started at PR #26,
`876a42268979ef6ddc2c7dfba0d7afd8d178cafa`. The `parameter-rows-v1`
baseline replayed at 20/33 for Humanize small delta. The source audit
checked the explicit import from `humanize.time`, the defining function and
all seven call sites across the five affected tests. Package initialization
imports uncaptured `pkg_resources` and calls `get_distribution` after
binding the export. The time tests also use uncaptured `freezegun` setup.

Before implementation, four positive synthetic tests failed and 17
conservative controls passed. The proof checks passive eager imports and
unique, read-only source bindings in each revision. The regressions establish
a direct qualified call, preserve changed-test precedence and independent
module paths, and retain exact before-only and removed-target evidence.
The pinned case adds no call edges or path replacements. All 20 selected
IDs stay selected, with 19 conservative paths and one changed-test path.
The 5 draft TP, 15 FP, 0 FN and 13 TN are unchanged. Independent label
review is pending.

Publication review added two regressions for a local import before the qualified
call. The proof now declines both `import` and `from ... import` in the caller
body because their effects have not been audited. Historical receipts are unchanged.

All five non-target v4 analyses match their predecessors. All 161 existing
corpus files and 13 benchmark receipts match their starting hashes. The
eight prior reports are byte-identical. Enabling the proof across those 67
case replays also preserves every analysis except for timing. The new offline
gate verifies the predecessor report and the stable successor measurement
with exact selected IDs and evidence delta. Upstream source was read as AST
data.
[Call-site trace and exact IDs](REAL_EVALUATION_V4.md#humanize-explicit-re-export-successor)

| Verification | Observed result |
| --- | --- |
| Focused re-export, import binding, typed evidence and preservation tests | 248 passed |
| Implementation `make check` | Ruff lint and formatting, mypy (34 modules), 1,188 tests passed, one expected skip, 93% coverage, TypeScript and production build passed |
| All nine offline evaluations | Matched their recorded measurements and evidence |
| `make verify-pilot` | Local readiness, demo, access control and exact pinned report passed |
| `npm run format:check` | Passed |
| `npm run test:e2e -- --workers=1` | 253 passed across desktop/mobile Chromium, Firefox and desktop/mobile WebKit |
| Determinism and evidence | All nine reports matched byte for byte under hash seeds 7 and 173. Each seed also matched all 73 reversed-file replays, excluding only `stats.elapsed_ms`, with typed evidence validated |
| `git diff --check` | Passed with an empty staging area |

The macOS skip covers Linux-only address-space enforcement. Existing
warnings are the Starlette/httpx test-client deprecation and Playwright's
`NO_COLOR` / `FORCE_COLOR` notice. Local logs are under
`reports/reexports-*`. The implementation was handed off unstaged and uncommitted.

## Humanize package initialization audit

Clean main and its tracking ref began at PR #27,
`4b712eea8e9c9e231430610c42cac8470fcb300b`. Fifteen metadata and license
files matched both pinned Git trees by blob ID and byte length. The audit
found unpinned setuptools declarations, no dependency lock or constraints
file, and no installed-version record in either exact-SHA Actions query.
It traced the import before the export, captured child module initialization,
the distribution lookup after the export, and the i18n sibling tests'
`importlib` usage. The source did not establish a narrower resolved call.
The decision was to retain the existing analyzer and gate. This is a
documentation-only audit. [Source-linked audit](HUMANIZE_INITIALIZATION_AUDIT.md)

| Verification | Observed result |
| --- | --- |
| `make evaluate-real-v4-reexports` | 20/33 selected in Humanize small delta with one changed-test path and 19 conservative paths. The existing receipt matched. |
| Historical reports and protected files | All nine report files matched their starting bytes. All 332 tracked source, test, corpus, benchmark, web and build files checked matched their starting SHA-256 hashes. |
| Two hash seeds and reversed files | Under seeds 7 and 173, all nine offline evaluations reproduced the starting report bytes. All 73 reversed-file case replays per seed matched excluding only `stats.elapsed_ms`, with typed evidence validated. |
| Whitespace and staging | `git diff --check` passed and the staging area was empty. |

External metadata and reproducibility logs are under the ignored local
`reports/humanize-init-audit/` directory. The frozen snapshots, draft labels
and receipts were preserved. The next roadmap candidate is the remaining
draft false positive in v3's `inflection_title` case.

## Inflection set mutation and finally cleanup

Started from main at `4b712eea8e9c9e231430610c42cac8470fcb300b` with the
earlier uncommitted Humanize audit in the working tree. Replayed the pinned
`parameter-tables-v1` titleize analysis and validated both recommendation paths
before changing the engine. The first focused run showed one failing positive
control: the plain literal-set insertion and matching cleanup still selected
the unrelated test. Nineteen controls passed. Upstream Python was read as data.
[Source trace, proof boundaries and exact evidence](SET_CLEANUP_REVIEW.md)

The `set-cleanup-v1` successor removes only
`test_inflection.py::test_uncountable_word_is_not_greedy` in `inflection_title`.
The case is 1/22 selected, with 1 TP, 0 FP, 0 FN and 21 TN. Its sole resolved
recommendation retains its exact score and evidence. Expanded v3 is 46/120,
with 42 TP, 4 FP, 0 FN and 62 TN. All 12 uncertain definitions remain
unselected. The other five v3 analysis hashes match. The original snapshots,
provenance and draft labels are preserved. Independent review remains pending.

| Verification | Observed result |
| --- | --- |
| Focused table, pinned evidence and v3 replay regressions | 105 passed |
| Focused benchmark preservation checks | 3 passed after linking the new corpus receipt to the existing source-hash chain. |
| Final `make check` | Passed Ruff, strict mypy across 34 source files, Python tests, TypeScript and the production build. Python reported 1,212 passed, one expected skip, one warning and 93% statement coverage. |
| All nine offline evaluations | Passed. Eight current reports matched their predecessor bytes. V3 wrote `real-v3-set-cleanup-v1-evaluation.json`, and its previous report was preserved. |
| Hash seeds 7 and 173 and reversed inputs | Each seed reproduced all nine current report files byte for byte. All 73 reversed-file replays per seed matched with only `stats.elapsed_ms` excluded, and every recommendation passed typed evidence validation. |
| `make verify-pilot` | Passed readiness, public demo, protected snapshot analysis, exact report and storage checks. |
| Frontend formatting | Passed. |
| Full desktop/mobile browser suite | 253 passed across all five projects after updating the exact pilot expectation. |
| Canonical Linux ARM64 visual and accessibility checks | 16 visual comparisons and 48 accessibility checks passed. Axe reported zero enabled-rule violations and six incomplete color-contrast assessments. |
| Historical integrity | All 162 existing tracked corpus files and all nine previous reports matched their starting bytes. Existing benchmark receipts, visual baselines and frontend application source matched HEAD. |
| Final whitespace and staging | `git diff --check` passed and the staging area was empty. |

The first native browser run was interrupted after sandbox browser launches
failed with `SIGABRT` and `EPERM`. It recorded 83 failures, 22 passes,
6 interrupted tests and 142 unrun tests. The authorized run then exposed the
pilot test's stale expectation of two titleize-case rows. That run stopped after
2 failures, 134 passes, 1 interrupted test and 116 unrun tests. The pilot test
now requires exactly one `test_titleize` row. The other pilot assertions and
browser settings still apply.

The first `make check` flagged the preservation test's expected corpus
inventory. A [successor preservation receipt](../benchmarks/set-cleanup-v1-preservation.json)
pins the new baseline and changed source hashes, with the project’s existing
receipt chain intact.

The expected macOS skip is the Linux-only address-space enforcement test.
The existing Starlette TestClient deprecation and Playwright `NO_COLOR` /
`FORCE_COLOR` warnings were observed.

Logs and reproducibility receipts are under the ignored local
`reports/titleize-set-cleanup/` directory.

## Humanize re-export post-merge recheck

On November 19, 2026, clean main was at
`39c8ab6a875379ce72b097ddbd5d7dc9b757d45c` (PR #28), with the parameter-row
baseline from PR #26 and the bounded re-export proof from PR #27 already merged.
The seven affected call sites in both pinned revisions call
`humanize.precisedelta`. The initializer's `pkg_resources` effects remain
unproved, and the time tests still depend on uncaptured `freezegun` setup.
The synthetic controls still produce resolved and before-only evidence where
source establishes the binding.
[Source trace and scope](REAL_EVALUATION_V4.md#humanize-explicit-re-export-successor)

Both Humanize gates reproduced 20/33 selected with 5 draft true positives,
15 false positives, 0 false negatives, and 13 true negatives. The
parameterized `test_precisedelta_multiple_units` retains changed-test evidence.
The other 19 paths stay conservative, including `test_i18n`. The exact IDs,
evidence and all five non-target v4 analyses matched. Independent label review
remains pending. The recheck changes only documentation.

| Verification | Observed result |
| --- | --- |
| Focused re-export, binding, replay and preservation tests | 105 passed. |
| `make check` | Passed Ruff, mypy, Python tests, TypeScript and the production build. Python reported 1,212 passed, one Linux-only skip on macOS, the existing Starlette TestClient deprecation warning and 93% statement coverage. |
| All nine offline evaluations | Passed. All ten saved evaluation files match their starting bytes, including both v3 report versions. |
| Hash seeds 7 and 173 and reversed files | Each seed reproduced all nine current outputs byte for byte. All 73 reversed-file replays per seed matched with only `stats.elapsed_ms` excluded. Every recommendation passed typed evidence validation. |
| Pilot and frontend | `make verify-pilot` and frontend formatting passed. All 253 browser tests passed across five desktop and mobile projects. |
| Protected artifacts | SHA-256 verification passed for 178 existing corpus and benchmark files. Git history since PR #26 shows only added successor receipts in those directories. |
| Whitespace and staging | `git diff --check` passed and the staging area was empty. |

The next evidence-backed candidate is the known empty-string argument in
Inflection's `test_pluralize_empty_string`. Audit whether it bypasses the
edited rule tables in both pinned revisions and trace the test-module seed
on its own. [Current roadmap](BUILD_PLAN.md#milestone-sequence-and-remaining-work)

## Inflection literal empty-string guard

Started from clean main at PR #29,
`17a2962a3232500a79c84e051fcad16c7f6e82c6`. The pinned `set-cleanup-v1`
replay selected 8 of 22 definitions in `inflection_rules`. The before and
after source both return the literal empty string before reading the edited
production rule tables. The test-module table already had a separate proof
of independence. Before implementation, the literal-empty control failed
and 15 controls passed. Upstream source was analyzed as data.
[Source audit and proof boundary](EMPTY_STRING_GUARD_REVIEW.md)

The successor removes only `test_inflection.py::test_pluralize_empty_string`.
The rule case selects 7/22, with 6 draft true positives, 1 false positive,
0 false negatives, and 15 true negatives. All seven retained recommendations
match their complete prior evidence, including `test_uncountability`.
Expanded v3 selects 45/120, with 42 TP, 3 FP, 0 FN, and 63 TN. All 12
uncertain definitions remain unselected. Independent label review is pending.

| Verification | Observed result |
| --- | --- |
| Focused module-data, exact evidence, historical replay and preservation tests | 90 passed. |
| `make check` | Passed Ruff, mypy across 34 source files, Python tests, TypeScript and the production build. Python reported 1,233 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning, and 93% statement coverage. |
| All nine offline evaluations | Matched their recorded measurements. `make evaluate-real-v3` writes a new output and the other eight reports match their prior bytes. Only the `inflection_rules` analysis changes within v3. |
| Hash seeds 7 and 173 and reversed files | Each seed reproduced all nine current outputs byte for byte. All 73 reversed-file replays per seed matched with only `stats.elapsed_ms` excluded. Every recommendation passed typed evidence validation. |
| Pilot and frontend | `make verify-pilot` and frontend formatting passed. All 253 browser tests passed across five desktop and mobile projects. |
| Protected files and reports | All 178 existing tracked corpus and benchmark files and all ten saved predecessor reports matched their starting bytes. |
| Whitespace and staging | `git diff --check` passed and the staging area was empty. |

The [successor preservation receipt](../benchmarks/empty-string-guard-v1-preservation.json)
pins the new baseline and changed source hashes. Logs and deterministic replay
receipts are under the ignored local `reports/inflection-empty-string/` directory.

## Inflection finite uncountability guard

Started from clean main at PR #30, `c1572b796410ce01a3b945287122a5f4fbff7d06`.
The `empty-string-guard-v1` replay selected 7/22 definitions in `inflection_rules`.
The source walkthrough verified the nine literal parameters and identity
returns in both revisions, including the sibling test's balanced set cleanup.
The captured third assertion compares two independent calls. The synthetic
suite covers the nested form and a case where one input reaches the rules.
Before implementation, two positive controls failed and 15 controls passed.
Upstream source and its regex template were examined as data.
[Source walkthrough and proof scope](UNCOUNTABLE_GUARD_REVIEW.md)

Only `test_inflection.py::test_uncountability` loses its recommendation and
impact entry. The rule case is 6/22 selected, with 6 draft true positives,
0 false positives, 0 false negatives, and 16 true negatives. The earlier
empty-string exclusion and the six affected paths are preserved. Expanded v3
is 44/120, with 42 TP, 2 FP, 0 FN, and 64 TN. All twelve uncertain definitions
remain unselected. Independent label review is pending.

| Verification | Observed result |
| --- | --- |
| Focused finite-set, module-data, historical replay and preservation tests | 111 passed. |
| `make check` | Passed Ruff, mypy across 34 source files, Python tests, TypeScript and the production build. Python reported 1,254 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning, and 93% statement coverage. |
| All nine offline evaluations | Matched their receipts. Only `inflection_rules` changes within v3. The successor uses a separate output file, and the other eight outputs match their saved bytes. |
| Hash seeds 7 and 173 and reversed files | Each seed reproduced all nine current reports byte for byte. All 73 reversed-file replays per seed matched with only `stats.elapsed_ms` excluded. Every recommendation passed typed evidence validation. |
| Independent eager path | A source-only probe excluded the production contribution and retained a separate changed-module initialization path with evidence in both revisions. |
| Pilot and frontend | `make verify-pilot` and frontend formatting passed. All 253 browser tests passed across five desktop and mobile projects. |
| Protected artifacts | All 180 existing tracked corpus and benchmark files and all eleven saved predecessor reports matched their starting bytes. |
| Whitespace and staging | `git diff --check` passed and the staging area was empty. |

The [successor preservation receipt](../benchmarks/finite-string-guards-v1-preservation.json)
pins the analyzer transition and new measurement. Logs and deterministic replay
receipts are under the ignored local `reports/inflection-uncountable/` directory.

## PyISO8601 Hypothesis wrapper audit

Started from clean main at PR #31, `3618b40f13da19aefcedac7db69a9c2b75257a8b`.
The `finite-string-guards-v1` replay reproduced 4/8 selected in the validator
case, with 2 draft true positives, 2 false positives, 0 false negatives,
and 4 true negatives. The audit checked both captured decorators and bodies,
the package export change, the Poetry pin and artifact metadata, and the
unpinned Nox test session. Static inspection of Hypothesis 6.27.1 exposed
entry-point loading and pytest collection and execution hooks. No installed
runner or plugin inventory was established for either PyISO8601 revision.
[Source and workflow audit](HYPOTHESIS_VALIDATOR_AUDIT.md)

Both wrapped paths retain their exact typed evidence, score 32 and revision
`both`. Both edited validator tests keep their exact changed-test evidence.
The analyzer and receipts stay as published. Added two source-only controls
for recognized naive and aware strategy construction and strengthened the
pinned replay regression. Labels remain drafts pending independent review.

| Verification | Observed result |
| --- | --- |
| Focused additive-export and pinned-replay tests | 30 passed. |
| `make check` | Passed Ruff, mypy across 34 source files, Python tests, TypeScript and the production build. Python reported 1,256 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning, and 93% statement coverage. |
| All nine offline evaluations | Matched their existing measurements. The validator analysis hash and all five other v3 analysis hashes match. |
| Hash seeds 7 and 173 and reversed files | Each seed reproduced nine report files byte for byte and passed all 73 reversed-file replays with only `stats.elapsed_ms` excluded. Typed evidence was validated. |
| Pilot and frontend | `make verify-pilot` and frontend formatting passed. All 253 browser tests passed across five desktop and mobile projects. |
| Protected artifacts | The 182 existing tracked corpus and benchmark files and all twelve saved reports matched their starting bytes. |
| Whitespace and staging | `git diff --check` passed and the staging area was empty. |

Audit source bytes, Git blob and SHA-256 records, and validation logs are
under the ignored local `reports/hypothesis-validator-audit/` directory.

## Bounded pytest fixture dependency resolution

Started from clean main at `9d252cd` (PR #32). The original authored replay
reproduced 23 TP, 2 FN, 0 FP, 32 TN and 2 unclassified selections. Before the
resolver change, source-only tests reproduced the missing fixture path, the
missing before-only path on fixture removal, and the missing after-only path
on fixture registration.

The successor adds one recommendation, at score 71 and distance 2.

```text
tests/test_fixture.py::test_quote
  → tests/conftest.py::quoted  [fixture injection, parameter line 1 → declaration lines 4–6]
  → core.py::price             [call, line 6 → lines 1–2]
```

Both edges exist in both revisions. The control remains unselected.
`tests/test_worker.py::test_read` remains the reflective runtime-import miss.
The 25-case total is now 24 TP, 1 FN, 0 FP, 32 TN and 2 unclassified selections.
The [versioned receipt](../benchmarks/pytest-fixtures-v1-preservation.json)
pins the original and successor report bytes without editing authored snapshots,
labels or discrepancy annotations.

The proof accepts one required parameter on a plain synchronous top-level test
and a unique, zero-argument same-directory fixture with bare `@pytest.fixture`.
It declines on competing registrations, parametrization, ancestor conftests,
unproved initialization or pytest binding, and the reserved fixture name
`request`. New paths never join evidence from different revisions. The UI
labels the injection separately in the inspector, explanation filter and map,
and exports the exact schema 2.1 report. Reports without fixture edges use 2.0.
[Architecture and proof scope](ARCHITECTURE.md#bounded-pytest-fixture-injection)

| Verification | Observed result |
| --- | --- |
| Focused fixture, evaluation and preservation regressions | 82 passed, including 21 fixture-specific cases. Altered report digests and a fixture edge under schema 2.0 were rejected. |
| `make check` | Ruff, strict mypy, TypeScript and production build passed. Python reported 1,277 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning and 93% statement coverage. |
| All nine offline evaluations | Passed. All eight real-evaluation outputs match their saved bytes. With fixture resolution enabled in the current analyzer, all 24 real cases also match the corresponding runs with fixture resolution disabled. |
| Seeds 7 and 173 with reversed snapshots | Each seed reproduced ten stable reports and passed 98 reversed-snapshot checks. Comparison of analysis reports excluded only `stats.elapsed_ms`. |
| Frontend and pilot | Prettier passed. The full browser rerun passed all 255 tests across five projects after correcting the new fixture-edge locator. `make verify-pilot` passed the protected local deployment checks. |
| Historical artifacts | All 182 existing corpus and benchmark files and all twelve previously saved reports match their starting bytes. |
| Whitespace and staging | `git diff --check` passed. The staging area is empty. |

Replay logs are under the ignored local `reports/pytest-fixture-proof/` directory.

## Bounded static resolution of literal runtime imports

Started from clean main at `e9e6025` (PR #33). `make evaluate` reproduced
`pytest-fixtures-v1` with 24 TP, 1 FN, 0 FP, 32 TN and two unclassified
selections. The sole miss was `tests/test_worker.py::test_read`. The initial
source-only regressions failed for the root and `src/` module layouts and for
the before-only path after removing the target.

In both snapshots, `worker.py:1` imports `importlib`. The unchanged `read`
body binds the result of `importlib.import_module("core")` on line 4 and
immediately invokes builtin `getattr(module, "price")()` on line 5. The
uniquely bound `core.py::price` on lines 1–2 is the changed definition.
The new recommendation is `test_read → worker.read → core.price`, with two
ordinary call edges in both revisions and score 72. The directly affected
`test_price` retains its exact edge and gets score 82 instead of 81 because
the existing formula counts the new incoming edge. The independent control
remains unselected and the authored fixture path retains its evidence.
The successor records 25 TP, 0 FN, 0 FP, 32 TN and two unclassified selections.
[Source trace and measured results](CORPUS.md#literal-runtime-import-successor)

The proof analyzes the two snapshots independently. It accepts a literal
absolute module name and member, a plain local binding and immediate
zero-argument invocation, and a directly defined source target with passive
initialization. Unsupported reflection, rebinding, module registration changes,
and opaque initialization leave the lookup unresolved. The analyzer reads
snapshot strings and never performs the captured imports or calls.
Both report schemas retain their existing contracts.
[Proof scope](ARCHITECTURE.md#literal-runtime-import-calls)

| Verification | Observed result |
| --- | --- |
| Focused runtime-import, fixture, evaluation and preservation regressions | 126 passed. Controls cover the two supported target layouts, a removed target, namespace changes to the caller or target, and unsupported lookups or initialization. The replay rejected altered digests for all three authored measurements. |
| `make check` | Ruff, strict mypy, TypeScript and the production build passed. Python reported 1,321 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning and 93% statement coverage. |
| All nine offline evaluations | Passed. The eight real-evaluation outputs match their saved bytes. Comparing the current analyzer with the rule enabled and disabled also found identical reports for all 24 distinct real cases. |
| Snapshot API and browser suite | The authored runtime import returned schema 2.0 with two call edges, and the fixture case returned schema 2.1 with its fixture and call edges. All 255 browser tests passed across five projects. |
| Determinism | Seeds 7 and 173 each reproduced 11 report files byte for byte and passed 123 reversed-snapshot replays with only `stats.elapsed_ms` excluded. |
| Local pilot | `make verify-pilot` passed. |
| Historical artifacts | All 183 existing corpus and benchmark files and 29 previously saved reports matched their starting bytes. |
| Whitespace and staging | `git diff --check` passed. The staging area is empty. |

Local logs are in the ignored `reports/runtime-import-proof/` directory.

## Independent source-label review pilot for v4

Started from clean main at `8f74c1d` (PR #34). The pilot covers
`humanize_small_delta` (33 definitions) and `oyaml_error_context` (18).
All seven draft uncertain labels are in the oyaml case. Two offline Markdown
packets and two blank schema 1.0 templates were generated from the frozen data.
The packets contain the captured Python changes, draft rationales, pinned
definition ranges, numbered source for both revisions, and license notices.

The local summary is **ready for review** with zero submitted records and all
51 IDs unreviewed. Conflicting proposals by different reviewers are retained
with their rationales and evidence. Multiple records for the same reviewer
and case are rejected. Coverage counts use only decisions actually supplied.
New fictional submissions exist only in tests. A pre-existing local smoke
record identifies itself as synthetic and was excluded from the pilot summary.
The offline gates continue to report independent review as pending.
[Reviewer and maintainer commands](V4_REVIEW_PILOT.md)

| Verification | Observed result |
| --- | --- |
| Focused source-only review regressions | 21 passed. Controls cover stale hashes, unknown IDs, invalid pinned source ranges, duplicate reviewers, differing proposals, and partial or complete coverage. |
| `make check` | Ruff, strict mypy, TypeScript and the production build passed. Python reported 1,335 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning and 93% statement coverage. |
| All nine offline evaluations | Passed. All 30 previously saved reports matched their starting bytes. |
| Determinism | Seeds 7 and 173 reproduced both packets, both templates, and the empty summary byte for byte. Reordered submissions produced identical summary bytes in tests. The original v4 source-only review pack regenerated exactly. |
| Protected files | All 220 existing tracked files under corpus, benchmarks and src matched their starting SHA-256 hashes. |
| Whitespace and staging | `git diff --check` passed. The staging area is empty. |

Packets and the empty summary are under the ignored local
`reports/real-v4-review-pilot/` directory. Logs and comparison copies are under
`reports/review-v4-verification/`.

### v4 pilot record intake

Started from clean main at `db88af7` (PR #35). The two submitted JSON files
identify their reviewer as the original Codex draft author. The independent
review validator and maintainer summary rejected both for matching the author.
The files were preserved byte for byte.

The owner designated the two files as the completed self-review. The intake
audit matched both pinned input and label hashes, all 51 original labels and
IDs, and checked the bounds of all 228 cited source spans.
Both assessments retain every original classification. There are no proposed
label changes or disputes to adjudicate. The independent summary still lists
all 51 IDs as unreviewed, including the seven draft uncertainties.

The pinned Humanize diff and the frozen recommendation report confirm that
the added parameter row belongs to `test_precisedelta_multiple_units`. The v4
results narrative now names that definition. The frozen reports and evaluation
data retain their original contents.

The offline v4 replay matched its saved report and the independent maintainer
summary matched its empty baseline. All 30 saved historical reports and all
220 protected files matched their saved bytes or hashes. Evaluation metrics
and uncertainty counts stayed the same.

## oyaml dump-versus-load dependency audit

Started from `db88af7` with the existing self-review documentation edits.
The owner chose to skip the independent human-review pilot. The self-review
records, all draft classifications, and the frozen review status in existing
reports were preserved.

`make evaluate-real-v4-reexports` reproduced `oyaml_error_context` at 18/18
selected, with 3 draft true positives, 8 false positives, 0 false negatives,
0 true negatives, and all 7 uncertain definitions selected. Each of the six
dump tests has a score-50, both-revisions module edge to
`test_oyaml.py::<module>`. Adding only the new `ConstructorError` import to
the base test module reproduces those six paths. The registration audit
covers the unchanged dumper registrations, the conditional external loader
registration, and the wildcard namespace re-export. Both revisions leave
PyYAML unpinned, and the pinned CI configuration supplies compatible release
ranges. This leaves the initialized bindings and effects unproved in both
revisions.

Zero recommendations or evidence paths changed. The source-label drafts and
analyzer behavior are preserved, and the original replay remains the
measurement. The new tests cover both revisions of the pinned edges,
independent test-module initialization, and synthetic mixed and independently
affected paths with source missing on either side.
[Exact evidence and dependency audit](OYAML_DUMP_LOAD_AUDIT.md)

| Verification | Observed result |
| --- | --- |
| Focused regressions | 7 passed, including five new oyaml boundary checks. |
| `make check` | Ruff, mypy, TypeScript and the production build passed. Python reported 1,340 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning and 93% statement coverage. |
| All nine offline evaluations | Passed. All 30 saved reports matched their starting bytes. |
| Determinism | Seeds 7 and 173 each reproduced 11 report files byte for byte and passed 123 reversed-snapshot checks with only `stats.elapsed_ms` excluded. |
| Protected files | All 220 tracked corpus, benchmark and analyzer source files matched their starting hashes. The original review artifacts and the two submitted self-review records were preserved. |
| Whitespace and staging | `git diff --check` passed. The staging area is empty. |

Logs and the metadata checked against the capture receipts are under the ignored
`reports/oyaml-boundary-audit/` directory.

## Fresh-repository evaluation v5 — November 24, 2026

Started from clean `main` at `06f8a31` (merged PR #36). The selection protocol
preceded candidate inspection. Four pinned changes from Cached Property and
Python SemVer were retained. The freeze records 21 dataset inputs and 27
reference files. The first measurement was made after source, labels, discovery
and analyzer bytes were frozen. Human review was skipped. The draft labels and
analyzer behavior were preserved after measurement.
[Candidate decisions](../datasets/real-v5/CANDIDATES.md) ·
[Freeze](../datasets/real-v5/frozen-inputs.json)

The replay selected 102 of 239 discovered head definitions, with 49 draft
true positives, 52 false positives, 33 false negatives, 104 true negatives
and one selected uncertain definition. Both SemVer cases record two unsupported
symlinks per revision. No supported Python blobs were omitted. The replay
validates all 102 recommendation paths and their typed revision evidence.
The first stable report SHA-256 is
`ef71b5624841d70322a3a659e1d45d6100c99650f0cad13d3d02043856e35ee7`.
[Counts and source traces](REAL_EVALUATION_V5.md) ·
[First-run receipt](../datasets/real-v5/first-run.json) ·
[Separate discrepancy baseline](../datasets/real-v5/baseline.json)

| Verification | Observed result |
| --- | --- |
| Focused v5 regressions | Five passed. They cover offline replay, changed source, incomplete snapshots, invalid typed evidence, and drift from the frozen result. |
| `make check` | The first run exposed an incorrect error-message assertion in the new evidence test. The corrected run passed Ruff, mypy, TypeScript and the production build. Python reported 1,345 passed, one expected Linux-only skip on macOS, one existing Starlette TestClient deprecation warning, and 93% statement coverage. |
| Ten offline evaluations | All existing targets and `make evaluate-real-v5` passed. All 30 saved historical reports matched their starting bytes. |
| Determinism | Seeds 7 and 173 each reproduced 12 stable reports byte for byte and passed 127 reversed-snapshot checks with only `stats.elapsed_ms` excluded. |
| Protected files | All 220 tracked corpus, benchmark and source files matched their starting SHA-256 hashes. |
| Whitespace and staging | `git diff --check` passed. The staging area is empty. |

Local verification logs and the first raw report are under
`reports/real-v5-verification/`. The v5 gate is configured in CI.

## Python SemVer exact-class equality

Started from clean merged `main` at
`bcb0bc5c1cda631403d7535c145af4cc1c2ea441` (PR #37). The original
`make evaluate-real-v5` reproduced 102/239 with 33 draft misses before the
analyzer changed. Three initial regressions reproduced the missing equality
path. A direct submodule-import control later exposed an initialization-order
error. A separate control covers an imported source file that becomes
unparseable. Its evidence is retained only in the valid before revision.

The successor records 104/239 selected with 51 draft true positives, 52 false
positives, 31 false negatives, 104 true negatives and one selected uncertain
definition. The two new paths reach the edited SemVer comparison wrapper in
both revisions. All existing recommendation paths and scores match the original
v5 report. The prerelease case gains the same two graph edges with its
recommendations and discrepancies unchanged. Its four misses and the subclass
case's remaining 27 misses are recorded by exact ID. No upstream code was
imported or executed. Labels remain drafts.
[Exact results and proof scope](REAL_EVALUATION_V5.md#exact-class-equality-successor)

| Verification | Observed result |
| --- | --- |
| Focused regressions | 33 equality and preservation tests passed on the publication revision, covering exact dispatch, conservative controls, before-only evidence, successor drift and frozen v5 replay. |
| `make check` | Passed Ruff, mypy, Python and the frontend production build. Python reported 1,374 passed, one expected Linux-only skip on macOS and one existing Starlette TestClient deprecation warning. |
| Eleven offline evaluations | All ten existing targets and `make evaluate-real-v5-equality` passed. |
| Determinism | Seeds 7 and 173 each reproduced 13 stable reports byte for byte and passed 131 reversed-snapshot checks with only `stats.elapsed_ms` excluded. |
| Preservation | 170 saved reports are byte-identical. 241 protected tracked files match their starting SHA-256 hashes. Four expected analyzer and evaluator source edits supply the new behavior and replay profile. The frozen v5 inputs, drafts and receipts match their starting hashes. |
| Whitespace | `git diff --check` passed. |

Local logs are under `reports/semver-equality/`. The successor gate is
configured in CI.

## Dashboard Review plan

The report toolbar opens a keyboard-accessible Review plan. Its queue filters
by test, file and review status. The detail pane shows the selected test's
heuristic priority, evidence reason and revision, and caller-to-dependency
path. The workflow supports marking evidence reviewed, flagging follow-up,
picking the next pending test and reopening the full inspector.

The browser stores up to 12 SHA-256 report fingerprints and maps of
recommendation positions to decisions. The fingerprint excludes
`stats.elapsed_ms`. Storage failures leave an in-memory plan for the open
report. The Markdown handoff includes statuses, test identifiers and evidence
paths. The existing JSON download retains the complete source and report.

| Verification | Observed result |
| --- | --- |
| Focused browser regressions | 15 passed across five Chromium, Firefox and WebKit projects. Covered restoration after reload, isolation of two same-label snapshots, blocked storage, Markdown download, evidence focus and first-result visibility at phone widths. |
| Canonical visual comparisons | 18 passed. The review dialog has two new captures. Six report-toolbar cases use versioned images alongside the historical captures. |
| Rendered WCAG A/AA checks | 52 passed in the pinned Linux ARM64 container. |

Run logs are under `reports/review-plan-delivery/`.

## Offline report reopening

Verified on clean starting revision `9d6b70d6cf31dcf87f4b25fd52fc42a8246d737e`
(PR #38). The browser opened exports from the real demo, the authored schema 2.1
fixture case and the local API’s deterministic GitHub PR fixture. After exporting
the demo from the protected pilot, the test reloaded the dashboard, disconnected
the browser, reopened the file by keyboard, inspected the map and before/after
source, and exported byte-identical JSON. No HTTP request occurred during the
disconnected workflow. A separate run aborted the startup configuration request
and successfully opened both the fixture and PR reports.

The plan restored its reviewed decision when only elapsed time changed. Adding a
different warning under the same report label started a separate plan. Its
HTML-shaped text rendered literally. Malformed JSON, an unsupported schema,
damaged evidence and a file one byte over 96 MiB each produced a local error.
A failed replacement retained the active Map and returned focus to the file picker.
The focused suite also exercised the large LFU export, empty results, mixed revisions,
deleted symbols, duplicate IDs, direction, ranges and unsafe or mismatched PR links.

| Check | Observed result |
| --- | --- |
| Focused saved-report regressions | 25 passed across desktop/mobile Chromium, Firefox and desktop/mobile WebKit. Earlier WebKit checks exposed a retry-focus issue. The final implementation focuses the picker directly and associates it with the error. |
| Offline evaluation | All eleven targets passed. The 171 pre-existing evaluation JSON files checked before and after replay matched byte for byte. An additional validator check accepted 81 embedded analyses from the eleven outputs after supplying a placeholder for their intentionally omitted elapsed time. |
| `make check` | Ruff, format, mypy and the production TypeScript/Vite build passed. Python reported 1,375 passed, one Linux-only resource-limit skip on macOS and one existing Starlette TestClient deprecation warning. Coverage was 93%. |
| Pilot and formatting | `make verify-pilot` passed readiness, static UI, demo, protected analyses and the frozen-input report check. `npm run format:check` passed. |
| Full browser suite | All 290 tests passed across five Playwright projects. An earlier run exposed an entry test that expected focus to jump straight to snapshot analysis. It now verifies the complete keyboard sequence including the saved-report action at all five viewport sizes. |
| Canonical visual comparison | All 20 screenshot cases passed twice (40 comparisons) in the pinned Linux ARM64 container. Six new images cover the file action in entry, loading and error states and the reopened desktop and phone workspace. Earlier images remain available. An initial one-pixel discrepancy in the phone Review plan summary prompted including the open dialog and its contents in the layout-stability check. |
| Canonical accessibility | 60 scans passed across desktop/phone and light/dark with zero reported WCAG A/AA rule violations. Axe left contrast incomplete in eight existing views: four Map views, two desktop deleted-source views and both phone Review plan views. The new file and file-error states had no incomplete findings. |

[Desktop file picker](../web/tests/quality/baselines/offline-entry-desktop-light.png) ·
[Phone file picker](../web/tests/quality/baselines/offline-entry-phone-dark.png) ·
[Reopened desktop workspace](../web/tests/quality/baselines/saved-report-desktop-light.png) ·
[Reopened phone workspace](../web/tests/quality/baselines/saved-report-phone-dark.png)

The offline check starts with the dashboard already loaded. Source, revisions and
analysis timing come from the file. Local validation checks relationships that the
export contains. Independent verification of authorship or omitted source requires
additional evidence. Logs are under `reports/offline-reopening/`.

The preceding main-branch CI run measured 97.8% of the first recommendation
in view on Linux Firefox at 360 × 844. Narrow-phone result rows now use 8 px
of vertical padding. The full-row visibility test still requires a ratio of 1
at zero scroll. The Linux ARM64 Firefox publication check showed the whole
row at both 360 and 390 px. [Original CI run](https://github.com/danielpan01/CodeImpact/actions/runs/45705691960)

The first publication run passed the narrow-phone assertion. Linux Firefox
then timed out waiting for a third native file chooser in the same offline
review. The workflow test opens the initial report by keyboard and selects
the two comparison files on the same input. All three loads check focus,
and the test verifies plan isolation and restoration while disconnected.

## Class-preserving prerelease factories

Work started on clean `main` at `d358a171426a743f88277316261a37610c26c704`.
Before editing the analyzer, `make evaluate-real-v5` reproduced 102/239
selected and `make evaluate-real-v5-equality` reproduced 104/239. In both
pinned subclass-comparison revisions the existing proof stopped at the
static helper call on line 335. Three synthetic cases failed before
implementation, covering a supported helper in both revisions, before
only, and after only.

The new `make evaluate-real-v5-factories` selects 112/239. All eight added
recommendations reach the edited comparison wrapper in both revisions.
The two previous equality paths retain their locations and gain eight
score points. The subclass case retains 19 draft misses and two draft
false positives. The remaining uncertainty is in Cached Property.
[Measurements, exact IDs and source ranges](REAL_EVALUATION_V5.md#class-preserving-prerelease-factories)

| Check | Observed result |
| --- | --- |
| Focused equality regressions | 46 passed. Coverage includes alternate return classes, overridden and rebound helpers, shadowed names, opaque calls, before-only and after-only evidence, bounded proof recovery and a corrupted successor edge. |
| `make check` | Passed Ruff lint and format, mypy, pytest and the TypeScript/Vite production build. Python reported 1,390 passed, one Linux-only address-space-limit skip on macOS, one existing Starlette TestClient deprecation warning and 93% coverage. The budget-recovery regression was added after this suite collected tests and passed in the 46-test focused run. |
| Offline evaluations and preservation | All eleven existing targets and the new factory target matched their receipts. All 171 pre-existing evaluation JSON files matched their starting SHA-256 hashes after replay. |
| Current analyzer against its exact-equality predecessor | Compared all 53 authored and real cases and validated every current recommendation path. All 49 pre-v5 analyses and both Cached Property analyses were identical after excluding only `stats.elapsed_ms`. Only the two SemVer graphs changed. |
| Determinism | At each of `PYTHONHASHSEED=7` and `173`, 14 replay outputs were byte-identical. Reversing both snapshots' file order reproduced and validated all 135 case analyses per seed, excluding only `stats.elapsed_ms`. The 14 outputs include the two historical authored profiles and the new successor. |
| Pilot and browser | `make verify-pilot` passed. All 290 Playwright tests passed across desktop Chromium, Firefox, WebKit and both phone projects. |

Snapshots, draft labels and prior receipts retain their tracked bytes. The
new measurement pins the predecessor report and the complete current report
including typed evidence. Upstream Python and regexes were inspected as data.
Local verification logs are under `reports/prerelease-factory/`.

## First equality assertion before later test statements

Started on clean `main` at `98aa3e6ace145a81042da308e42d5115d232fd20`
(PR #40). Before the analyzer changed, `make evaluate-real-v5-factories`
reproduced 112/239 selected overall and 13/106 in the SemVer subclass case.
Seven new regressions failed on the predecessor. Both pinned snapshots
placed the first comparison on line 64. The old rule tried line 66 and
declined because its prefix contained the earlier assertion.

| Check | Observed result |
| --- | --- |
| Focused equality and preservation tests | 73 passed. Controls cover shadowing by later local bindings, reassignment, conditional assertions, early exits, generators, ambiguous operands, before-only and after-only proof, comparison line drift, and bounded proof recovery. |
| `make check` | Ruff, format, mypy and the TypeScript/Vite production build passed. Pytest reported 1,417 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 93% coverage. |
| Offline replays | All 13 targets passed, including `make evaluate-real-v5-first-assertion`. All 172 pre-existing evaluation JSON files matched their starting SHA-256 hashes. |
| Current analyzer comparison | Compared 53 captured cases to the factory predecessor and validated each current recommendation. The 49 pre-v5 analyses and both Cached Property analyses were identical with only elapsed time excluded. Both SemVer graphs gained the two operator edges. Only the subclass case gained recommendations. |
| Determinism | Seeds 7 and 173 each reproduced all 15 report files byte for byte, including the two older authored profiles. Reversing file order in both snapshots reproduced and validated all 139 case analyses per seed, excluding only `stats.elapsed_ms`. |
| Pilot and browser | `make verify-pilot` passed readiness, static UI, demo, protected analysis and the frozen-input report check. All 290 desktop and mobile browser tests passed. |

The new recommendations cite line 64 of `tests/test_bump.py` and line 155
of `tests/test_parsing.py`. Both target the edited wrapper at lines 41–52
in base and head. Their scores are 90. All prior recommendation records
retain their exact bytes in the stable analyses. Labels remain drafts.
[Measurements, remaining mistakes and successor receipt](REAL_EVALUATION_V5.md#first-equality-assertion)

Local logs are under `reports/first-equality/`.

## Exact-class less-than evidence

Started on merged `main` at `5dac2ea23cfbf58f9e8d7ba58e9179726c0ea2e9`
(PR #41). Before implementation, `make evaluate-real-v5-first-assertion`
reproduced 114/239 selected overall and 15/106 in the SemVer subclass case.
Five positive regressions failed on that predecessor, including the pinned
comparison, first dispatch with `NotImplemented`, and evidence available
in only one revision.

The successor selects 116/239 overall and 17/106 in the subclass case. Its
two new paths cite line 129 and lines 299–301 of `tests/test_compare.py`.
Both lead to the edited wrapper at lines 41–52 in base and head. The
existing recommendations retain their scores and evidence. The subclass
case retains 15 draft misses and two draft false positives.
[Trace, measurements and receipt](REAL_EVALUATION_V5.md#exact-class-less-than-evidence)

| Check | Observed result |
| --- | --- |
| Focused equality, ordering and preservation tests | 95 passed. Controls cover unknown and mixed operand classes, subclass priority, ambiguous or missing method bindings, chained comparisons, direct assertion scope, proof budget, first dispatch with `NotImplemented`, and before-only and after-only evidence. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,439 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 93% coverage. |
| Offline evaluations | All 14 targets passed, including `make evaluate-real-v5-less-than`. All 173 pre-existing evaluation files matched their starting SHA-256 hashes. |
| Determinism | Seeds 7 and 173 each reproduced 16 report files byte for byte, including two earlier authored profiles. Reversing file order in both snapshots reproduced and validated all 143 case analyses per seed, excluding only `stats.elapsed_ms`. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. |
| Pilot verification | Passed readiness, static UI, public demo, protected analyses, the frozen-input report check and absence of report storage. |
| Current analyzer comparison | Compared all 53 captured cases with the first-assertion profile and validated all current recommendation paths. After excluding elapsed time, all 49 pre-v5 analyses and both Cached Property analyses matched. Both SemVer graphs gained the operator edges. Only the subclass case gained recommendations. |

Local logs are under `reports/less-than/`.

## Exact-class inequality evidence

Started on merged `main` at `19187f1867b9aa5655611d3d902fa623c64ede5d`
(PR #42). Before implementation, `make evaluate-real-v5-less-than`
reproduced 116/239 selected overall and 17/106 in the SemVer subclass case.
Five positive regressions failed on that predecessor, including the
pinned comparison, the first dispatch to an explicit `__ne__` returning
`NotImplemented`, and evidence available in only one revision.

The successor selects 117/239 overall and 18/106 in the subclass case.
Its added recommendation cites `tests/test_compare.py` line 138 and
the edited wrapper at `src/semver/version.py` lines 41–52 in both revisions.
All earlier recommendation scores and evidence match the predecessor.
The subclass case retains 14 draft misses and two draft false positives.
[Trace, measurements and receipt](REAL_EVALUATION_V5.md#exact-class-inequality-evidence)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 110 passed. Controls cover missing and rebound `__ne__` bindings, ambiguous decorators, mixed and unknown operands, chained comparisons, later local shadowing, first dispatch with `NotImplemented` and revision-specific evidence. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,454 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 93% coverage. |
| Offline evaluations | All 15 passed, including the new inequality target and the preserved less-than replay. All 174 pre-existing report files matched their starting hashes. An in-memory change to the new edge's before-revision range failed the successor check. |
| Determinism | Hash seeds 7 and 173 each reproduced 17 report files byte for byte, including two earlier authored profiles. Reversing snapshot file order reproduced and validated 147 case analyses per seed, excluding only `stats.elapsed_ms`. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. |
| Pilot verification | Passed readiness, static UI, public demo, protected analyses, the frozen-input report check and absence of report storage. |
| Current analyzer comparison | Compared all 53 captured cases against the less-than profile and validated every current recommendation path. All 49 pre-v5 analyses and both Cached Property analyses matched after excluding elapsed time. Both SemVer graphs gained the operator edge, and only the subclass case gained a recommendation. |

Local logs are under `reports/inequality/`.

## Inequality with a builtin dictionary

Started on merged `main` at `379c0d73943076fb4238016fcfb5afbf8c4d57d0`
(PR #43). Before implementation, `make evaluate-real-v5-inequality`
reproduced 117/239 selected overall and 18/106 in the SemVer subclass
case. Eight positive regressions failed on the predecessor, including
the pinned comparison, literal and constructor forms, and revision-specific
evidence.

The successor selects 118/239 overall and 19/106 in the subclass case.
The added recommendation cites `tests/test_compare.py` line 167 and
`src/semver/version.py::_comparator.wrapper` lines 41–52 in both revisions.
All previous recommendation scores and evidence match the predecessor.
The subclass case retains 13 draft misses and two draft false positives.
[Trace, measurements and successor receipt](REAL_EVALUATION_V5.md#inequality-with-a-builtin-dictionary)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 136 passed, including 26 dictionary inequality cases. Controls cover shadowed constructors, unsupported arguments and unpacking, reversed operands, dictionary subclasses, missing or rebound methods, first dispatch with `NotImplemented` and one-revision proofs. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,480 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 93% coverage. |
| Offline evaluations | All 16 passed, including the new dictionary inequality target and the historical exact-class inequality target. All 175 pre-existing report files matched their starting SHA-256 hashes. |
| Successor range check | An in-memory change to the new edge's after-revision range failed the replay check. |
| Determinism | Hash seeds 7 and 173 each reproduced 18 report files byte for byte, including two earlier authored profiles. Reversing snapshot file order reproduced and validated 151 case analyses per seed, excluding only `stats.elapsed_ms`. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. |
| Pilot verification | Passed readiness, static UI, public demo, protected analyses, the frozen-input report check and absence of report storage. |
| Current analyzer comparison | Compared all 53 captured cases against the same-class inequality profile and validated every current recommendation path. All 49 pre-v5 analyses and both Cached Property analyses matched after excluding elapsed time. Both SemVer graphs gained one operator edge. Only the subclass case gained a recommendation. |

Local logs are under `reports/dictionary-inequality/`.

## Less-than with literal pytest parameters

Started on merged `main` at `b8de2b7d71f240bf9bfadf1c37a77ea10137c1fb`
(PR #44). Before implementation, `make evaluate-real-v5-dictionary-inequality`
reproduced 118/239 selected overall and 19/106 in the SemVer subclass
case. Six positive regressions failed on the predecessor, including the
tuple and list controls, each revision-only case and both pinned comparisons.

The successor selects 120/239 overall and 21/106 in the subclass case.
The added recommendations point from lines 206 and 235 of
`tests/test_compare.py` to `src/semver/version.py::_comparator.wrapper`
at lines 41–52 in both revisions. Each scores 90 and records one
resolved path per test definition. Earlier recommendation scores and
evidence match the predecessor. The subclass case retains 11 draft
misses and two draft false positives.
[Trace, measurements and successor receipt](REAL_EVALUATION_V5.md#less-than-with-literal-pytest-parameters)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 169 passed, including 33 literal parameter cases. Coverage includes tuple and list tables, mixed or computed rows, shadowing, parameter rebinding, stacked or indirect decorators, reversed operands, subclass scope, one-revision evidence and an initial method that returns `NotImplemented`. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,513 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 93% coverage. |
| Offline evaluations | All 17 passed, including the new parameterized less-than target and the preserved dictionary replay. All 176 pre-existing reports matched their starting SHA-256 hashes. An in-memory alteration to a comparison's after-revision range failed the successor check. |
| Determinism | Hash seeds 7 and 173 each reproduced 19 report files byte for byte, including two earlier authored profiles. Reversing both snapshots' file order reproduced and validated all 155 case analyses per seed, excluding only `stats.elapsed_ms`. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects with `npm run test:e2e -- --workers=3`. |
| Pilot verification | Passed readiness, static UI, public demo, protected analyses, the frozen-input report check and absence of report storage. |
| Current analyzer comparison | Compared all 53 captured cases against the dictionary profile and validated current recommendation paths. The 49 pre-v5 cases and both Cached Property analyses matched after excluding elapsed time. Both SemVer graphs gained two operator edges. Only the subclass case gained recommendations. |

Local logs are under `reports/parameterized-less-than/`.

## Less-than with literal pytest string parameters

Started on merged `main` at `5976a758e401fd28cf1ad55da0b6e4c7fc7e6cc3`
(PR #45). Before implementation, `make evaluate-real-v5-parameterized-less-than`
reproduced 120/239 selected overall and 21/106 in the SemVer subclass
case. Four new positive regressions failed against the predecessor,
including the pinned assertion and before-only and after-only proofs.

The successor selects 121/239 overall and 22/106 for the subclass case.
The only added recommendation cites `tests/test_compare.py` line 264
and `src/semver/version.py::_comparator.wrapper` at lines 41–52 in
both revisions. Its score is 90. Earlier scores and evidence match the
predecessor. The subclass case retains ten draft misses, including the
comparison inside `pytest.raises`, and two draft false positives.
[Trace, measurements and successor receipt](REAL_EVALUATION_V5.md#less-than-with-literal-pytest-string-parameters)

The initial offline run caught the tuple/list evaluator using the new
profile. The evaluator now explicitly selects its historical profile,
and the predecessor replay again matches its original receipt. The
source hashes in the new successor receipt record that fix.

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation checks | 184 passed on the final code, including 15 string cases covering exact string rows, mixed and empty tables, computed rows, shadowing, rebinding, reversed operands, `pytest.raises` and one-revision evidence. |
| `make check` | Passed with 1,528 Python tests, one Linux-only address-space skip on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. The Python suite was already running when the historical CLI profile was corrected. Ruff lint and format and mypy passed again on the final code, and the offline gates exercised the corrected CLI. The production build passed. |
| Offline evaluations | All 18 targets passed after the profile fix. All 177 pre-existing report files matched their starting SHA-256 hashes. |
| Determinism | Hash seeds 7 and 173 each reproduced 20 report files byte for byte, including two earlier authored profiles. Reversing both snapshots' file order reproduced and validated all 159 case analyses per seed, excluding only `stats.elapsed_ms`. |
| Browser suite | First full run had 289 passed and one failure. The full rerun had 287 passed and three failures. Each failure reported a non-finite value from Playwright's injected `expectHitTarget` listener calling `elementsFromPoint` in WebKit. A full run from an isolated copy of merged main reproduced the same stack in a different WebKit test (289 passed, one failure). The initial failed case passed on three isolated repetitions. A rerun of the three later failures passed both Slugify cases and reproduced the error in the mixed/deleted evidence case. |
| Pilot verification | Passed readiness, static UI, public demo, protected analyses, the frozen-input report check and absence of report storage. |
| Current analyzer comparison | Compared all 53 captured cases against the tuple/list profile and validated current recommendation paths. The 49 pre-v5 cases and both Cached Property analyses matched after excluding elapsed time. Both SemVer graphs gained one edge. Only the subclass case gained a recommendation. |

Local logs are under `reports/string-parameter-less-than/`.

## Less-than inside pytest.raises

Started on merged `main` at `7305fa19501b826c33d6d33222d48a92eb3b1fe6`
(PR #46). Before implementation, the direct string replay reproduced
121/239 selections overall and 22/106 in the SemVer subclass case.
Four positive regressions failed on that predecessor, including the
pinned comparison and both one-revision controls.

The successor selects 122/239 overall and 23/106 in the subclass case.
The only added recommendation cites `tests/test_compare.py` line 283
and `src/semver/version.py::_comparator.wrapper` at lines 41–52 in both
revisions. Its score is 90. Existing recommendations retain their scores
and evidence. The subclass case retains nine draft misses and two
draft false positives.
[Trace, measurements and successor receipt](REAL_EVALUATION_V5.md#less-than-inside-pytestraises)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation checks | 208 passed, including 24 raises cases. Controls cover shadowed pytest and builtin exception bindings, unsupported context manager and body shapes, mixed and computed rows, local rebinding, reversed operands, and revision-specific evidence. A control confirms that the initial call can be recorded when the method returns `NotImplemented`. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,552 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. |
| Offline evaluations | All 19 passed. All 178 pre-existing report files matched their starting SHA-256 hashes. |
| Determinism | Hash seeds 7 and 173 each reproduced 21 report files byte for byte. Reversing snapshot file order reproduced and validated all 163 case analyses per seed, excluding only `stats.elapsed_ms`. An in-memory alteration to the new comparison's after-revision range failed the successor check. |
| Browser suite | The first full run passed 289 of 290 tests. The WebKit phone Slugify ASCII test reproduced the non-finite Playwright hit-target error previously observed on unchanged main. The full serial rerun with one retry enabled passed all 290 tests without retries. |
| Pilot verification | Passed readiness, static UI, public demo, protected analyses, the frozen-input report check and absence of report storage. |
| Current analyzer comparison | Compared all 53 captured cases with the direct string profile and validated current recommendation paths. All 49 pre-v5 cases and both Cached Property cases matched after excluding elapsed time. Both SemVer graphs gained one edge. Only the subclass case gained a recommendation. |

Local logs are under `reports/raises-less-than/`.

## Greater-than inside pytest.raises

Started on merged `main` at `e0ed81159ca354012e08e549077e0e5244b373aa`
(PR #47). Before implementation, the raises less-than replay reproduced
122/239 selected overall and 23/106 in the SemVer subclass case. Four
positive regressions failed on that predecessor, including the pinned
comparison and both evidence-in-one-revision cases.

The successor captures one new recommendation. It cites line 291 in
`tests/test_compare.py` and lines 41–52 of
`src/semver/version.py::_comparator.wrapper` in both revisions, with score
90. Earlier recommendation scores and evidence match the predecessor.
The subclass case retains eight draft misses and two draft false positives.
[Trace, measurements and successor receipt](REAL_EVALUATION_V5.md#greater-than-inside-pytestraises)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation checks | 239 passed, including 31 greater-than cases. Controls cover shadowed bindings, booleans, computed and reversed operands, unsupported context manager shapes, ambiguous methods and before-only and after-only evidence. The positive control records the first call even when the method returns `NotImplemented`. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,583 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. |
| Offline evaluations | All 20 targets passed, including the preserved raises less-than replay and the greater-than successor. All 179 pre-existing report files matched their starting hashes. The successor rejected an in-memory alteration to the new after-revision comparison range. |
| Determinism | Hash seeds 7 and 173 each reproduced 22 report files byte for byte. Reordering both snapshots reproduced and validated all 167 case analyses per seed after excluding only `stats.elapsed_ms`. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. Ran serially with one retry enabled for the known WebKit hit-target error. No retries were needed. |
| Pilot verification | Passed readiness, static UI, public demo, protected analyses, the frozen-input report check and absence of report storage. |
| Current analyzer comparison | Compared all 53 captured cases with the raises less-than profile and validated current recommendation paths. All 49 pre-v5 cases and both Cached Property cases matched after excluding elapsed time. Both SemVer graphs gained one edge. Only the subclass case gained a recommendation. |

Local logs are under `reports/raises-greater-than/`.

## Keyed min and max

Started on clean, merged `main` at `d8916a205a5e5e1906d68e71486a5d441d33048d`
(PR #48). Before editing the analyzer, `make evaluate-real-v5-raises-greater-than`
reproduced 123/239 selections overall and 24/106 in the subclass case.
Seven positive regressions failed on the predecessor, covering the two
operators, equal inputs, either revision alone and the pinned SemVer tests.

The successor adds four resolved recommendations at score 72. Each has
two revision-verified hops and a comparison at line 217 or 236 of
`src/semver/_deprecated.py`. The subclass case selects 28/106 with
26 draft true positives, two false positives, four false negatives
and 74 true negatives. V5 overall selects 127/239 with 74 draft true
positives, 52 false positives, eight false negatives, 104 true negatives
and one uncertain selection. The frozen labels and prior measurements
are preserved.
[Source audit and exact recommendation changes](REAL_EVALUATION_V5.md#keyed-min-and-max)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 273 passed, including 34 keyed-comparison tests. Controls cover equal inputs, shadowed builtins, unproved receiver and key bindings, mixed key returns, unsupported argument forms and evidence in only one revision. The changed-test path retains precedence. |
| Offline evaluations | All 21 targets passed, including the preserved raises greater-than replay and the keyed successor. All 180 pre-existing report files matched their starting SHA-256 hashes. An in-memory change to the after-revision `max` range failed the successor check. |
| Pilot and frontend formatting | `make verify-pilot` passed readiness, built UI, public demo, key protection, exact frozen-input report and absence of report storage. Prettier passed. |
| Current analyzer comparison | Validated paths for all 53 captured cases against the raises greater-than profile. The 49 pre-v5 cases and both Cached Property cases match after excluding elapsed time. Each SemVer case gains six edges. Only the subclass case gains recommendations. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. The final run used four workers with one retry enabled. No retries were needed. |
| Determinism | Hash seeds 7 and 173 each reproduced 23 report files byte for byte, including the two earlier authored profiles. Reversing both snapshots' file order reproduced and validated 171 case analyses per seed, excluding only `stats.elapsed_ms`. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,617 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. |

Local logs and the determinism receipt are under `reports/keyed-extrema/`.

Publication review reproduced a revision-evidence issue with two tests
sharing a helper. When opaque setup prevents one test's proof in a
revision, the other test's helper edge and an ordinary call edge can still
appear together. The analyzer now checks the complete proof for each
revision before selecting the resolved path. The added regression passed,
and the keyed successor still matches its recorded results.

## Keyed min and max from literal pytest tables

Started from clean, merged `main` at `06b5343a393a377d2636178ec005fb7f21ca42bc`
(PR #49). The unchanged `make evaluate-real-v5-keyed-extrema` baseline
reproduced 127/239 selected overall and 28/106 in the subclass case.
Seven positive regressions failed on the predecessor, including the
pinned test, both operators, before-only and after-only proof, and
shared-helper revision isolation.

The successor adds only `tests/test_max-min.py::test_prerelease_order`.
Both revisions cite the helper call on line 43 and builtin `min` on
line 236. The seven rows receive one test-definition recommendation
with score 72 and distance 2. The subclass case rises to 29/106
selected with 27 draft true positives, two false positives, three
false negatives and 74 true negatives. V5 overall selects 128/239
with 75 draft true positives, 52 false positives, seven false
negatives, 104 true negatives and one uncertain selection.
[Source trace and exact delta](REAL_EVALUATION_V5.md#keyed-min-and-max-from-literal-pytest-tables)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 307 passed, including 33 tests for keyed pytest tables. They cover malformed and computed rows, duplicate or mismatched columns, size bounds, shadowed or rebound bindings, unsupported decorators or keys, single-revision proof and shared helper isolation. |
| Pilot and frontend formatting | `make verify-pilot` passed readiness, built UI, public demo, key protection, exact frozen-input report and absence of report storage. Prettier passed. |
| Current analyzer comparison | Validated paths for all 53 captured cases against the keyed-extrema profile. The 49 pre-v5 cases and both Cached Property cases match after excluding elapsed time. Both SemVer graphs gain one edge, and only the subclass case gains a recommendation. An in-memory change to its after-revision call range failed the successor check. |
| Offline evaluations | All 22 targets passed, including the preserved keyed-extrema replay and the literal-table successor. All 181 pre-existing report files matched their starting SHA-256 hashes. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. The run used four workers with one retry enabled. No retries were needed. |
| Determinism | Hash seeds 7 and 173 each reproduced 24 report files byte for byte, including the two earlier authored profiles. Reversing both snapshots' file order reproduced and validated 175 case analyses per seed, excluding only `stats.elapsed_ms`. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,651 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. |

Local logs and the determinism receipt are under `reports/keyed-parameters/`.

## Factory equality with literal pytest dictionaries

Started on clean, merged `main` at `165d262ef284eb3ec212a3eea2d98a70732203ca`
(PR #50). The `make evaluate-real-v5-keyed-parameters` baseline reproduced
128/239 selections overall and 29/106 in the subclass case. Six positive
regressions failed before the analyzer edit, covering the pinned test,
the two assertion shapes, a plain factory, and both single-revision cases.

The successor adds only
`tests/test_parsing.py::test_should_parse_version_with_optional_minor_and_patch`.
Its edge cites assertion line 103 and the comparison wrapper at lines
41–52 in both revisions. The five rows contribute one recommendation
with score 90 and distance 1. The legacy parser test remains
unselected. The subclass case selects 30/106 with 28 draft true positives,
two false positives, two false negatives and 74 true negatives.
V5 overall selects 129/239 with 76 draft true positives, 52 false
positives, six false negatives, 104 true negatives and one uncertain
selection.
[Source trace and exact delta](REAL_EVALUATION_V5.md#factory-equality-with-literal-pytest-dictionaries)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 344 passed, including 37 new regressions for dictionary rows, unpacking, factory results, computed inputs, shadowing, rebinding and revision isolation. |
| Pilot and frontend formatting | `make verify-pilot` passed readiness, built UI, public demo, key protection, exact frozen-input report and absence of report storage. Prettier passed. |
| Current analyzer comparison | Validated paths for all 53 captured cases against the keyed-parameters profile. The 49 pre-v5 cases and both Cached Property cases match after excluding elapsed time. Each SemVer case gains one edge. Only the subclass case gains a recommendation. An in-memory change to the after-revision assertion range failed the successor check. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. The run used four workers with one retry enabled. No retries were needed. |
| Offline evaluations | All 23 targets passed, including the preserved keyed-parameters replay and the factory dictionary successor. All 182 pre-existing report files matched their starting SHA-256 hashes. |
| Determinism | Hash seeds 7 and 173 each reproduced 25 report files byte for byte, including two earlier authored profiles. Reversing both snapshots' file order reproduced and validated 179 case analyses per seed, excluding only `stats.elapsed_ms`. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,688 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. |

Local logs and the determinism receipt are under `reports/parameter-dictionary-equality/`.

## Replacement equality with literal pytest keywords

Started on clean, merged `main` at `5a76cfe3562c18d7e46022bc0ad3792209266023`
(PR #51). The `make evaluate-real-v5-parameter-dictionary-equality`
baseline reproduced 129/239 selections overall and 30/106 in the
subclass case. Four positive regressions failed before the analyzer
edit, covering the pinned test, the synthetic method and both
single-revision cases.

The successor adds only
`tests/test_replace.py::test_should_return_versioninfo_with_replaced_parts`.
Its edge cites assertion line 45 and the comparison wrapper at lines
41–52 in both revisions. The five rows contribute one recommendation
with score 90 and distance 1. The legacy replacement test remains
unselected. The subclass case selects 31/106 with 29 draft true positives,
two false positives, one false negative and 74 true negatives.
V5 overall selects 130/239 with 77 draft true positives, 52 false
positives, five false negatives, 104 true negatives and one uncertain
selection.
[Source trace and exact delta](REAL_EVALUATION_V5.md#replacement-equality-with-literal-pytest-keywords)

| Check | Observed result |
| --- | --- |
| Pilot and frontend formatting | `make verify-pilot` passed readiness, built UI, public demo, key protection, exact frozen-input report and absence of report storage. Prettier passed. |
| Current analyzer comparison | Validated paths for all 53 captured cases against the parameter-dictionary-equality profile. The 49 pre-v5 cases and both Cached Property cases match after excluding elapsed time. Each SemVer case gains one edge. Only the subclass case gains a recommendation. An in-memory change to the after-revision assertion range failed the successor check. |
| Focused comparison and preservation tests | 383 passed, including 39 replacement regressions for exact field reads, keyword binding, shadowing, unknown keys, unsupported dispatch, alternate returns and revision isolation. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. The run used four workers with one retry enabled. No retries were needed. |
| Offline evaluations | All 24 targets passed, including the preserved parameter-dictionary-equality replay and the replacement successor. All 183 pre-existing report files matched their starting SHA-256 hashes. |
| Determinism | Hash seeds 7 and 173 each reproduced 26 report files byte for byte, including two earlier authored profiles. Reversing both snapshots' file order reproduced and validated 183 case analyses per seed, excluding only `stats.elapsed_ms`. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,727 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. |

Local logs and the determinism receipt are under `reports/parameter-replace-equality/`.

## Rich comparison paths to the changed helper

Started on clean, merged `main` at `55d34e56c0509409d66d3a7595301c93b9097fa1`
(PR #52). The `make evaluate-real-v5-parameter-replace-equality`
baseline reproduced 130/239 selections overall and 71/105 in the
prerelease case. Six positive regressions failed before the analyzer
edit, covering both pinned assertions, normalized synthetic operands
for both operators, and both single-revision cases.

The successor adds two recommendations at lines 138 and 299–301 and
resolves an existing conservative recommendation at line 129. Each
edge records the complete forwarding trace and cites the changed
helper in both revisions. The prerelease case selects 73/105 with 33
draft true positives, 40 false positives, two false negatives and 30
true negatives. V5 overall selects 132/239 with 79 true positives,
52 false positives, three false negatives, 104 true negatives and
one uncertain selection.
[Source trace and exact delta](REAL_EVALUATION_V5.md#rich-comparison-paths-to-the-changed-helper)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 414 passed, including 31 new cases covering exact constructor arguments, equal or unequal normalized core fields, shadowed bindings, forwarding guards, and revision isolation. |
| Pilot and frontend formatting | `make verify-pilot` passed readiness, built UI, public demo, key protection, exact frozen-input report and absence of report storage. Prettier passed. |
| Current analyzer comparison | Validated paths for all 53 captured cases against the parameter-replace-equality profile. All 49 pre-v5 cases and both Cached Property cases match after excluding elapsed time. Both SemVer graphs gain three edges. The subclass recommendations and all original edge evidence are unchanged. An in-memory change to the after-revision assertion range failed the successor check. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. The run used four workers with one retry enabled. No retries were needed. |
| Offline evaluations | All 25 targets passed, including the preserved parameter-replace-equality replay and the comparison helper successor. All 184 pre-existing report files matched their starting SHA-256 hashes. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,758 passed, one Linux-only address-space test skipped on macOS, one existing Starlette TestClient deprecation warning and 92% coverage. |
| Determinism | Hash seeds 7 and 173 each reproduced 27 report files byte for byte, including two earlier authored profiles. Reversing both snapshots' file order reproduced and validated 187 case analyses per seed, excluding only `stats.elapsed_ms`. |

Local logs and the determinism receipt are under `reports/comparison-helper/`.

## Rich comparison through literal dictionary conversion

Started on clean, merged `main` at `1bdb1f6d60c7530445fe96cce389c65f058ea4ad`
(PR #53). `make evaluate-real-v5-comparison-helper` reproduced 132/239
selections overall and 73/105 in the prerelease case. Four positive
regressions failed before the analyzer edit. They covered the pinned
line 167 assertion, synthetic dictionary conversion, and separate
before-only and after-only evidence.

The successor adds `test_should_compare_version_dictionaries` in the
prerelease case. It records line 167 in each snapshot and cites the
verified conversion and helper definition for that revision. The
prerelease case reaches 74/105 with 34 draft true positives, 40 false
positives, one false negative and 30 true negatives. V5 overall reaches
133/239 with 80 true positives, 52 false positives, two false negatives,
104 true negatives and one uncertain selection. Three existing same-helper
scores move from 83 to 84 under the existing incoming-edge formula.
[Source trace, exact recommendation delta and remaining misses](REAL_EVALUATION_V5.md#rich-comparison-through-literal-dictionary-conversion)

| Check | Observed result |
| --- | --- |
| Focused comparison and preservation tests | 439 passed, including 25 new cases for wrapper acceptance, constructor binding, normalized cores, unsupported inputs and revision-specific evidence. |
| Current analyzer comparison | Validated paths for all 53 captured cases against the comparison-helper profile. The 49 earlier cases and both Cached Property cases match with elapsed time excluded. Each SemVer graph gains one test-scoped edge. The subclass recommendations and all existing edge evidence stay intact. An in-memory change to the new after-revision assertion range failed the successor check. |
| Pilot and frontend formatting | Local verification passed readiness, built UI, public demo, key protection, the exact frozen-input report and absence of report storage. Prettier passed. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. The run used four workers with one retry enabled. No retries were needed. |
| Offline evaluations | All 26 targets passed, including both the comparison helper baseline and its dictionary successor. All 185 starting report files matched their SHA-256 hashes. Existing corpus inputs, labels, provenance and receipts matched the starting revision. |
| `make check` | Ruff lint and format, mypy and the production build passed. Pytest reported 1,783 passed, one Linux-only `RLIMIT_AS` test skipped on macOS, one existing Starlette TestClient deprecation warning and 91% coverage (9,298 of 10,163 statements). |
| Determinism | Hash seeds 7 and 173 each reproduced 28 report files byte for byte, including two earlier authored profiles. Reversing both snapshots' file order reproduced and validated 191 case analyses per seed, excluding only `stats.elapsed_ms`. |

Local logs and the determinism receipt are under `reports/dictionary-comparison-helper/`.

## Literal namespace callbacks through the CLI

Started from clean, merged `main` at `b29ae315d0dda710c869390a9fa260466d68eec6`
(PR #54). `make evaluate-real-v5-dictionary-comparison-helper` reproduced
74/105 prerelease selections and 133/239 v5 selections. The pinned
line 104 regression failed before the analyzer edit.

The successor selects the CLI callback test in the prerelease case with
a resolved path to `Version._nat_cmp` in both revisions. Prerelease now
selects 75/105 with 35 draft true positives, 40 false positives, zero false
negatives and 30 true negatives. V5 selects 134/239 with 81 true positives,
52 false positives, one false negative, 104 true negatives and one
uncertain selection. Four existing scores rise from 84 to 85 under the
existing incoming-edge formula.
[Source trace, exact delta and remaining miss](REAL_EVALUATION_V5.md#literal-namespace-callbacks-through-the-cli)

| Check | Observed result |
| --- | --- |
| Callback controls | Pinned evidence cites only the equal-version row. Removing that row from both in-memory snapshots removes the helper edge and selection while both unequal-version rows remain. The synthetic checks cover shadowed bindings, computed fields, context entry, wrapper forwarding and independent revision proof. |
| Focused regressions | 475 passed, including 36 callback cases and the historical preservation test. |
| Report comparison | Validated current paths across all 53 captured cases. The 49 pre-v5 cases and both Cached Property reports match the dictionary helper profile with elapsed time excluded. Both SemVer graphs gain one test-scoped edge. All prior edges and the subclass recommendations retain their evidence. Changing the new after-revision call range in memory caused the strict successor check to fail. |
| Pilot and frontend formatting | Local verification passed readiness, the built UI, public demo, key protection, the exact frozen-input report and absence of report storage. Prettier passed. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox and WebKit and both mobile projects. The run used four workers with one retry enabled. No retries were needed. |
| Offline evaluations | All 27 targets passed, including the dictionary helper predecessor and the namespace callback successor. All 186 prior report files matched their starting SHA-256 hashes. Existing corpus inputs, labels, provenance and receipts matched the starting revision. |
| `make check` | Ruff lint and format, mypy, and the production build passed. Pytest reported 1,819 passed, one Linux-only `RLIMIT_AS` test skipped on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage (9,612 of 10,536 statements). |
| Determinism | Hash seeds 7 and 173 each reproduced all 29 report profiles byte for byte, including the two earlier authored profiles. Each seed also reproduced 195 case analyses with both snapshots' file order reversed, excluding only `stats.elapsed_ms`. |

Publication review added a regression for a class-local regex template declared
after pattern compilation. It reproduced a resolved edge obtained from the later
declaration. The proof now checks only class-local declarations that precede
compilation. All 38 callback and historical preservation checks passed in the
focused recheck.

Local logs are under `reports/namespace-callback/`.

## Keyed callbacks in pytest.warns

Started from clean, merged `main` at `c886355a1b6434a18ccd55c0a3332eaf6f904183`
(PR #55). `make evaluate-real-v5-namespace-callback` reproduced 31/106
subclass selections and 134/239 v5 selections. The pinned line 63
regression and both single-revision positive controls failed before
the analyzer edit.

The successor adds the warning callback test in the subclass case.
Both revisions record the row 44 path through `max_ver` and the row 45
path through `min_ver`. The subclass case now selects 32/106 with
30 draft true positives, two false positives, zero false negatives and
74 true negatives. V5 selects 135/239 with 82 true positives, 52 false
positives, zero false negatives, 104 true negatives and one uncertain
selection.
[Source trace and exact changes](REAL_EVALUATION_V5.md#keyed-callbacks-in-pytestwarns)

| Check | Observed result |
| --- | --- |
| Focused regressions | 505 passed, including 29 warning callback cases and the historical preservation test. Removing both pinned rows removes the path. Independent row and revision controls retain only the proved evidence and preserve changed-test precedence. |
| Report comparison | Validated current paths across all 53 captured cases. The 49 pre-v5 cases and both Cached Property reports match the namespace callback profile with elapsed time excluded. Both SemVer graphs gain two edges. All prior recommendation evidence and scores match. An in-memory change to the after-revision row witness failed the successor check. |
| Pilot and frontend formatting | Local verification passed readiness, built UI, public demo, key protection, the exact frozen-input report and absence of report storage. Prettier passed. |
| Browser suite | The first run reported 289 passes and one flaky mobile Chromium test. Its browser launch timed out before the test ran, and its retry passed. The full rerun with two workers and retries disabled passed all 290 desktop and mobile tests. |
| Offline evaluations | All 28 targets passed, including the preserved namespace callback replay and the warning callback successor. All 187 starting report files matched their SHA-256 hashes. Existing snapshots, draft labels, provenance, and receipts matched the starting revision. |
| Determinism | The successor report matched byte for byte at hash seeds 7 and 173 and matched the standard replay. Each seed validated 199 analyses across 30 report profiles with both snapshots' file order reversed, excluding only `stats.elapsed_ms`. |
| `make check` | Ruff lint and format, mypy, and the production build passed. Pytest reported 1,849 passed, one Linux-only `RLIMIT_AS` test skipped on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage (9,742 of 10,684 statements). |

Local logs are under `reports/warning-callback/`.

## Fresh real-repository evaluation v6

Started from clean merged `main` at `060547c3375a999eb4bc8d582cff9883f7c39ef5`
(PR #56). Recorded protocol and hashes for 61 reference files before candidate
inspection. Inspected 53 commits and excluded 47 under that protocol. Captured
12 complete supported Python snapshots across XMLtodict, python-dotenv, and
tokenize-rt. None of the three repositories appeared in v1–v5.

The 32-file input freeze predates the first analysis of the v6 snapshots.
It includes the 399 source-based head labels and source-only review pack.
Independent review is pending. The selected source path is read and indexed
as data. The upstream packages and tests were never executed.

The first measurement selected 239/399 definitions with 27 draft true positives,
208 false positives, zero false negatives, and 152 true negatives. Four of 12
uncertain definitions were selected. The engine and scoring remained at the
reference revision. Resolved paths to XMLtodict's `parse` account for 107 of
the false positives and are the next precision target.
[Measured results and proposed scope](REAL_EVALUATION_V6.md)

| Check | Observed result |
| --- | --- |
| Focused v6 regressions | 11 passed, covering edited or incomplete snapshots, label errors, engine and candidate hashes, first-run integrity, evidence drift, and discrepancy drift. |
| Capture and replay integrity | Checked the exact first parents and reconstructed every captured Git tree. Verified source blobs, SHA-256 hashes, licenses, discovery inventories, and label receipts. The replay validates every recommendation's typed path and source ranges. |
| Pilot and frontend formatting | Local verification passed readiness, the built UI, public demo, key protection, the exact frozen-input report, and absence of report storage. Prettier passed. |
| Browser suite | All 290 tests passed with two workers and retries disabled across desktop Chromium, Firefox, and WebKit and both mobile projects. |
| Determinism | Hash seeds 7 and 173 produced byte-identical v6 reports. At each seed, 205 analyses across 31 report profiles matched with both snapshots' file order reversed. The full v6 evaluation also matched with case order reversed. The only excluded analysis field was `stats.elapsed_ms`. |
| Offline evaluations | All 29 targets passed, including the new v6 gate. Each of the 188 pre-existing report files matched its starting SHA-256 hash. Earlier datasets, receipts, and all 61 reference files matched the starting revision. The frozen input manifest and review pack retained their independent pre-analysis hashes. |
| `make check` | Ruff lint and format, mypy, and the production build passed. Pytest reported 1,860 passed, one Linux-only `RLIMIT_AS` test skipped on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage (9,866 of 10,809 statements). |

Local logs and the initial full report are under `reports/fresh-v6/`.

## Bounded XML declaration-handler reachability

Started from clean merged `main` at `b9063c9`. The original v6 replay selected
239/399 definitions. Its first-run receipt, draft labels, source-only review
pack, and the pinned XMLtodict snapshots are the reference for this slice.

Both initial source-only regressions failed before the change. The resolved
calls with explicit false were selected. Ordinary literal XML was also
selected even though all its events go to unchanged handlers. The successor
checks the actual argument binding, guarded AST difference, fresh standard
parser, and supported event route independently in both revisions. Synthetic
inputs use inert markup. Captured upstream source and tests were only read
as data.

The successor selected **227/399**, with **27 draft true positives**,
**196 false positives**, **zero false negatives**, **164 true negatives**,
and **four selected uncertain definitions**. Six draft false positives were
removed from each XMLtodict case. Each retained recommendation matches its
previous evidence and score. The XML graphs retain their original edges,
the other four cases match their original reports, and independent label
review remains pending.
[Exact IDs, call lines and metrics](REAL_EVALUATION_V6.md#xml-declaration-handler-reachability)

| Check | Observed result |
| --- | --- |
| Focused regressions | 103 passed. Coverage includes keyword and positional false, unsupported options and parser bindings, reachable comments, unknown and malformed input, callback recursion and escape, separate evidence, revision differences, frozen integrity and exact successor replay. |
| Local pilot and frontend formatting | The pilot passed readiness, static UI, demo, key protection, exact frozen-input reports, and the no-storage check. Prettier passed. |
| Browser suite | 290 passed across desktop Chromium, Firefox, and WebKit and both mobile projects. Two workers, retries disabled. |
| Offline evaluations and preservation | All 30 Make evaluation targets passed. All 189 archived report hashes matched. Frozen snapshots, labels, first-run receipts, and historical baselines matched the starting tree. |
| Determinism | The successor JSON was byte-identical at hash seeds 7 and 173. At each seed, 211 analyses across 32 report profiles matched with both snapshots' file order reversed. The full successor replay also matched with reversed case order. The only omitted analysis field was `stats.elapsed_ms`. |
| `make check` | Ruff lint and format, mypy, and the production build passed. Pytest reported 1,890 passed, one Linux-only `RLIMIT_AS` skip on macOS, and one existing Starlette TestClient deprecation warning. Overall coverage was 91%. |
| Worktree | `git diff --check` passed. Changes are unstaged and uncommitted. |

Logs and the determinism scripts are under `reports/xml-declaration/`. The
versioned receipts pin the reference engine hashes and the complete successor
recommendation delta. [Engine preservation](../benchmarks/xml-declaration-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/xml-declaration-v1.json)

## Bounded XML boolean formatting options

Started from clean merged `main` at `2539947`. The declaration-handler
baseline reproduced 227/399 selected, with 196 draft false positives.
Before changing the analyzer, the two inert source-only controls failed
because `test_force_cdata` and `test_skip_attrib` still had resolved
recommendations. A separate regression caught an inline character
callback that could invoke the changed handler directly. The formatting
proof now requires the normal event callbacks to bind to the verified
handler object in both revisions.

The formatting successor selects **221/399** definitions with **27 draft
true positives**, **190 false positives**, **zero false negatives**,
**170 true negatives**, and **four selected uncertain definitions**.
Each XMLtodict case drops `test_force_cdata`, `test_skip_attrib`, and
`test_minimal`. Both calls in `test_minimal` qualify independently.
The default-comment regression, affected declaration tests, uncertain
streams, and custom parser cases keep their recommendations. Every
retained recommendation keeps its exact evidence and score. Independent
label review is pending.
[Source trace, IDs, and remaining discrepancies](REAL_EVALUATION_V6.md#xml-boolean-formatting-options)

| Check | Observed result |
| --- | --- |
| Focused tests | 130 passed, covering exact and combined options, caller keyword expansion, handler rebinding and escape, callback reachability, revision-specific evidence, and both preserved v6 replays. |
| Pilot and frontend formatting | The local pilot passed readiness, static UI, public demo, key protection, frozen-input report replay, and the no-storage check. Prettier passed. |
| Determinism | The successor report was byte-identical at hash seeds 7 and 173. At each seed, 217 analyses across 33 report profiles matched with snapshot files reversed. The complete successor report also matched with case order reversed. The only omitted analysis field was `stats.elapsed_ms`. |
| Offline evaluations and preservation | All 31 Make evaluation targets passed. All 190 archived report hashes matched. The original v6 snapshots, labels, first-run receipts, and declaration-handler successor matched the starting tree. |
| Browser suite | The full rerun passed all 290 desktop and mobile tests with two workers and retries disabled. The preceding run had 289 passes and one WebKit phone failure from Playwright's hit-target code (`The provided value is non-finite`). The affected test passed five isolated repetitions before the full rerun. |
| `make check` | Ruff lint and format, mypy, and the production build passed. Pytest reported 1,917 passed, one Linux-only `RLIMIT_AS` skip on macOS, and one existing Starlette TestClient deprecation warning. Overall coverage was 91%. |
| Worktree | `git diff --check` passed. Changes are unstaged and uncommitted. |

Logs and determinism scripts are under `reports/xml-formatting/`.
[Source preservation receipt](../benchmarks/xml-formatting-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/xml-formatting-v1.json)

## Bounded XML literal attribute prefix

Started from clean merged `main` at `5f03baa`. The boolean-formatting
baseline reproduced 221/399 selected with 190 draft false positives.
Before implementation, both pinned `test_custom_attrib` regressions
failed because they still had resolved recommendations. The exact string
binds to the fresh SAX handler and prefixes the local attribute key.
The proof checks both revisions and keeps the resolved call in the graph.
A synthetic regression also verifies that rebinding the name helper
through `self.__class__` keeps the recommendation. Upstream snapshots
and tests were read as source data.

The successor selects **219/399**, with **27 draft true positives**,
**188 false positives**, **zero false negatives**, **172 true negatives**,
and **four selected uncertain definitions**. Each XMLtodict case drops
only `tests/test_xmltodict.py::test_custom_attrib`. The original graph
edges, direct changed-test recommendations, and retained scores and
evidence are preserved. The other four cases match their prior reports.
Independent label review is pending.
[Exact delta, source trace, and remaining discrepancies](REAL_EVALUATION_V6.md#xml-literal-attribute-prefix)

| Check | Observed result |
| --- | --- |
| Focused regressions | 164 passed. Coverage includes both pinned tests, caller binding, namespace and callback exclusions, handler rebinding and escape, one-sided proof, independent paths, and preserved v6 replays. |
| Pilot and frontend formatting | The local pilot passed readiness, static UI, public demo, key protection, frozen-input report replay, and the no-storage check. Prettier passed. |
| Determinism | The successor report was byte-identical at hash seeds 7 and 173. At each seed, 223 analyses across 34 report profiles matched with snapshot files reversed. The full successor report also matched with case order reversed. The only omitted analysis field was `stats.elapsed_ms`. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox, and WebKit and both mobile projects. Two workers, retries disabled. |
| Offline evaluations and preservation | All 32 Make targets passed. All 191 archived report hashes matched. The frozen v6 snapshots, draft labels, first-run receipts, and both earlier successor receipts matched the starting tree. |
| `make check` | Ruff lint and format, mypy, and the production build passed. Pytest reported 1,951 passed, one Linux-only `RLIMIT_AS` skip on macOS, and one existing Starlette TestClient deprecation warning. Overall coverage was 91%. |
| Worktree | `git diff --check` passed. Changes are unstaged and uncommitted. |

Logs and determinism scripts are under `reports/xml-attr-prefix/`.
[Source preservation receipt](../benchmarks/xml-attr-prefix-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/xml-attr-prefix-v1.json)

## Bounded XML literal text formatting

Started from clean merged `main` at `8dc8606`. The attribute-prefix
replay reproduced 219/399 selections with 188 draft false positives and
zero false negatives. The four pinned regressions failed before the
change because `test_custom_cdata` and `test_semi_structured` were
recommended in both cases. All four passed after implementation. The
regressions check the original call locations in both revisions,
including the two independent calls in `test_semi_structured`.
Upstream snapshots and tests were read as source data.

The text-formatting successor selects **215/399** definitions with
**27 draft true positives**, **184 false positives**, **zero false
negatives**, **176 true negatives**, and **four selected uncertain
definitions**. The two target recommendations are the only removals
in each XMLtodict case. Retained selections, scores, and evidence
match the prior replay. The call graph and direct changed-test paths
are preserved. The other four cases match exactly. Independent label
review is pending.
[Source trace, exact delta, and remaining discrepancies](REAL_EVALUATION_V6.md#xml-literal-text-formatting)

| Check | Observed result |
| --- | --- |
| Focused regressions | 199 passed. Coverage includes the four pinned regressions, mixed proved and unproved calls, unknown options and keyword expansion, custom callbacks and allocators, handler state, one-sided proof, independent evidence, and direct changed tests. |
| Pilot and frontend formatting | The local pilot passed readiness, static UI, public demo, key protection, frozen-input report replay, and the no-storage check. Prettier passed. |
| Browser suite | All 290 tests passed across desktop Chromium, Firefox, and WebKit and both mobile projects. Two workers, retries disabled. |
| Determinism | The successor report was byte-identical at hash seeds 7 and 173. At each seed, 229 analyses across 35 report profiles matched with snapshot files reversed. The full successor report also matched with case order reversed. The only omitted analysis field was `stats.elapsed_ms`. |
| Offline evaluations and preservation | All 33 Make targets passed. All 192 archived report hashes matched. Frozen v6 snapshots, draft labels, first-run receipts, and all three earlier successor receipts matched the starting tree. |
| `make check` | Ruff lint and format, mypy, and the production build passed. Pytest reported 1,986 passed, one Linux-only `RLIMIT_AS` skip on macOS, and one existing Starlette TestClient deprecation warning. Overall coverage was 91%. |
| Worktree | `git diff --check` passed. Changes are unstaged and uncommitted. |

Logs and determinism scripts are under `reports/xml-text-formatting/`.
[Source preservation receipt](../benchmarks/xml-text-formatting-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/xml-text-formatting-v1.json)

## Bounded XML selective CDATA

Started from clean merged `main` at `5eb3c53`. The text-formatting replay
reproduced 215/399 selections with 184 draft false positives and zero
false negatives. All twelve pinned regressions failed before the change
and passed afterward. They verify that each target's call locations
stay in the graph in both revisions, including both calls in the
backwards-compatibility test. The callable control remains selected.
Upstream snapshots and tests were read as source data.

The selective successor selects **203/399** definitions with **27 draft
true positives**, **172 false positives**, **zero false negatives**,
**188 true negatives**, and **four selected uncertain definitions**.
The six target recommendations are the only removals in each XMLtodict
case. Retained scores, evidence, call edges, and direct changed-test
paths match the prior results. The four non-XML cases match exactly.
Independent label review is pending.
[Source trace, exact delta, and remaining discrepancies](REAL_EVALUATION_V6.md#xml-selective-cdata)

| Check | Observed result |
| --- | --- |
| Focused tests | 242 passed, including the twelve pinned regressions, conservative controls, and replay and receipt checks. |
| `make check` | Ruff lint and formatting, mypy, and the production build passed. Pytest reported 2,029 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. |
| Offline evaluations | All 34 Make targets passed, from `make evaluate` through `make evaluate-real-v6-xml-selective-cdata`. All 193 archived report hashes matched. |
| Pilot and frontend formatting | The local pilot passed readiness, static UI, public demo, key protection, frozen-input report replay, and the no-storage check. Prettier passed. |
| Desktop and mobile browser suite | 290 passed with two workers and no retries. The run logged the Starlette TestClient deprecation and a Node color environment warning. |
| Determinism and evidence | All 235 analyses across 36 profiles matched their stable reports at hash seeds 7 and 173 with snapshot file order reversed. Evidence validation passed for every recommendation. The complete successor report also matched byte for byte after reversing case and file order. Only `stats.elapsed_ms` was excluded. |
| Working tree | `git diff --check` passed. The index is empty, and all tracked corpus, dataset, and historical receipt bytes match merged `main`. |

Logs and determinism scripts are under `reports/xml-selective-cdata/`.
[Source preservation receipt](../benchmarks/xml-selective-cdata-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/xml-selective-cdata-v1.json)

## Bounded XML test-local CDATA callback

Replayed `make evaluate-real-v6-xml-selective-cdata` in a clean checkout
of merged `main` at `7759650`. Its tree matches the working copy's base
commit `731372c`. The baseline selected 203/399 definitions with 172
draft false positives and zero false negatives, and matched the archived
report byte for byte. Both pinned regressions check the line 61 parser
edge in each revision. The review added a literal string list control
that failed before the fix and two controls for reusing a callback on
both supported XML and XML with a comment. The upstream snapshots were
read as source data.

The new replay selects **201/399** definitions with **27 draft true
positives**, **170 false positives**, **zero false negatives**, **190
true negatives**, and **four selected uncertain definitions**. The
callback test is the only removal in each XMLtodict case. The four
non-XML reports match exactly. All retained scores, revision evidence,
call edges, and direct changed-test paths are preserved. Independent
label review is pending. The successor matched its prior report
byte for byte. Only the analyzer hash and its enclosing preservation
hash changed in the unpublished receipts.
[Source trace and exact delta](REAL_EVALUATION_V6.md#xml-test-local-cdata-callback)

| Check | Observed result |
| --- | --- |
| Focused tests | 204 passed, including 45 isolated callback controls, the strict successor replay, and preservation checks. The callback controls covered both pinned line 61 edges, arbitrary exact string entries, and both orders of a mixed pair reusing the same callback. |
| `make check` | Ruff lint and formatting, mypy, and the production build passed. Pytest reported 2,075 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 92% coverage. |
| Offline evaluations | All 35 Make targets passed through `make evaluate-real-v6-xml-cdata-callback`. All 1,541 archived report hashes matched. |
| Determinism and evidence | All 241 analyses across 37 profiles matched their stable reports at hash seeds 7 and 173 with snapshot file order reversed. All recommendation evidence validated. The full successor report also matched byte for byte after reversing case and snapshot file order. Only `stats.elapsed_ms` was excluded. |
| Local pilot and frontend formatting | The pilot passed readiness, static UI, the public demo, key protection, the frozen-input report, and absence of report storage. Prettier passed. |
| Desktop and mobile browser suite | The first run passed 289 of 290 tests. WebKit phone's Slugify ASCII test hit the documented Playwright hit-target error, `The provided value is non-finite`. It passed all five isolated repetitions. The full serial rerun passed all 290 without using its enabled retry. |
| Working tree | `git diff --check` passed. No changes are staged. The tracked corpus, datasets, and historical receipts match merged `main` at `7759650`. |

Review logs are under `reports/xml-cdata-callback/merged-review/`.
The determinism scripts are under `reports/xml-cdata-callback/`.
[Source preservation receipt](../benchmarks/xml-cdata-callback-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/xml-cdata-callback-v1.json)

## Bounded XML test-local postprocessors

Started from clean merged `main` at `d9e1b49`.
`make evaluate-real-v6-xml-cdata-callback` selected 201 of 399 definitions
with 170 draft false positives and zero false negatives. The six pinned
tests and three synthetic positive controls failed before the change
and passed afterward. The source trace uses only captured text and ASTs.

The postprocessor replay selects **195/399** with **27 draft true
positives**, **164 false positives**, **zero false negatives**, **196
true negatives**, and **four selected uncertain definitions**. Only
the three named postprocessor tests are removed from each XMLtodict case.
Their call edges remain. Stable IDs, retained scores and evidence,
and the four non-XML analyses are preserved. Independent label review
is pending.
[Source trace and exact delta](REAL_EVALUATION_V6.md#xml-test-local-postprocessors)

| Check | Observed result |
| --- | --- |
| Callback and postprocessor controls | All 99 passed, including both conversion shapes, unproved scopes and data, every-call checks, one-sided handler changes, independent paths, and changed-test precedence. |
| Focused regressions | 259 passed across the v6 evaluator, argument binding, and source preservation tests. |
| `make check` | Ruff lint and formatting, mypy, and the production build passed. Pytest reported 2,130 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 92% coverage. |
| Offline evaluations | All 36 Make targets passed through `make evaluate-real-v6-xml-postprocessor`. All 1,541 archived report hashes matched. |
| Determinism and evidence | All 247 analyses across 38 profiles matched their stable reports at hash seeds 7 and 173 with snapshot file order reversed. The full successor report matched after reversing case and snapshot file order. Only `stats.elapsed_ms` was excluded. Every recommendation path validated. |
| Local pilot and frontend formatting | The pilot passed readiness, the public demo, protected analyses, the frozen-input report, and absence of report storage. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed in the serial run without using its enabled retry. |
| Working tree | `git diff --check` passed. No changes are staged. The tracked corpus, datasets, and historical receipts match the starting commit. |

Logs and determinism scripts are under `reports/xml-postprocessor/`.
[Source preservation receipt](../benchmarks/xml-postprocessor-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/xml-postprocessor-v1.json)

## Explicit dotenv current-directory guard

Started from clean merged `main` at `22dab85`.
`make evaluate-real-v6-xml-postprocessor` reproduced 195/399 selections,
164 draft false positives, and zero false negatives. Three regressions
based on the captured test, helper, and search bodies failed before
the change and passed with closed initialization and setup. All three
original tests keep their conservative path because the actual
collection and package initialization remain unproved.
[Pinned source audit](REAL_EVALUATION_V6.md#dotenv-explicit-current-directory-search)

The separately pinned successor matches all six predecessor analyses.
It selects **195/399**, with **27 draft true positives**, **164 false
positives**, **zero false negatives**, **196 true negatives**, and
**four selected uncertain definitions**. The snapshots were read as
source data. Independent label review is pending.

| Check | Observed result |
| --- | --- |
| Focused regressions | 326 passed, including the 67 usecwd tests, the v6 evaluators, argument binding, and source preservation checks. |
| `make check` | Ruff lint and formatting, mypy, and the production build passed. Pytest reported 2,197 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 92% coverage. |
| Offline evaluations | All 37 Make targets passed through `make evaluate-real-v6-dotenv-usecwd`. All 1,542 archived report hashes matched. |
| Determinism and evidence | All 253 analyses across 39 profiles matched their stable reports at hash seeds 7 and 173 with snapshot file order reversed. The full successor also matched after reversing case and file order. Each of the three closed positive examples matched across hash seeds and reversed file inputs. Only `stats.elapsed_ms` was excluded. Every recommendation path validated. |
| Local pilot and frontend formatting | The pilot passed readiness, static UI, public demo, key protection, the frozen-input report, and absence of report storage. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed in the serial run without using its enabled retry. |

Logs and determinism scripts are under `reports/dotenv-usecwd/`.
[Source preservation receipt](../benchmarks/dotenv-usecwd-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/dotenv-usecwd-v1.json)

## Tokenizer middle-token reachability

Reproduced `make evaluate-real-v6-dotenv-usecwd` on clean merged `main`
at `46e0847` before editing. The two pinned regression cases failed on
their original direct-call evidence. The successor retains the same
**195/399** selections, **164 draft false positives**, and **zero false
negatives**. Twelve recommendations now cite independent test-module
evidence. The lexical audit found no interpolation-middle tokens in all
24 case-revision inputs on both CPython 3.12.0 and 3.14.7. The original
snapshots and the audit inputs were read as data.
[Pinned call sites, exact evidence delta, and retained paths](REAL_EVALUATION_V6.md#tokenizer-middle-token-reachability)

| Check | Observed result |
| --- | --- |
| Focused regressions | All 19 tokenizer regressions passed on the final implementation, including the check for unchanged ranking when two body edits tie. The initial combined run passed 216 tokenizer, v6 replay, performance, and preservation tests. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,216 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 92% coverage. |
| Offline evaluations | All 38 Make targets passed, including the separately pinned tokenizer successor. All 1,543 archived report hashes matched, and the tracked corpus, snapshots, labels, and earlier receipts had no diff. |
| Determinism and evidence | At hash seeds 7 and 173, 259 analyses across 40 profiles matched their stable reports with reversed snapshot file order. The full successor also matched byte-for-byte with case and file order reversed. The only excluded analysis field was `stats.elapsed_ms`. Every path validated. |
| Local pilot and frontend formatting | The pilot passed readiness, static UI, public demo, pilot-key protection, the exact frozen-input report, and absence of storage. Prettier passed. |
| Desktop and mobile browser suite | The final run passed all 290 tests without retrying. An earlier run passed 288 on the first attempt. Two WebKit cases (the titleize pilot and dark Slugify ASCII) logged a non-finite value error and passed on retry. All 12 targeted reruns across the two WebKit projects passed with retries disabled. |

Logs and determinism scripts are under `reports/tokenize-middle/`.
[Source preservation receipt](../benchmarks/tokenize-middle-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/tokenize-middle-v1.json)

## Additive pytest registration

Reproduced `make evaluate-real-v6-tokenize-middle` on clean merged
`main` at `60c7d3f` before editing. The pinned regression cases failed
on their prior test-module evidence. The successor removes six
template-string recommendations and reroutes the six named-escape
recommendations to the independent production module. The v6 result
is **189/399**, with **158 draft false positives** and **zero false
negatives**. The upstream snapshots were read as data. Independent label
review remains pending.
[Exact IDs and source paths](REAL_EVALUATION_V6.md#additive-pytest-registration)

| Check | Observed result |
| --- | --- |
| Focused regressions | All 57 tokenizer and registration cases passed, including rebinding, dynamic marks, malformed rows, unknown fixtures, opaque imports, unmatched revisions, and preserved independent paths. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,254 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. |
| Offline evaluations | All 39 Make targets passed, including the separately pinned registration successor. All 1,544 archived report hashes matched. The tracked corpus, snapshots, labels, and earlier receipts had no diff. |
| Determinism and evidence | At hash seeds 7 and 173, 265 analyses across 41 profiles matched their stable reports with reversed snapshot file order. The full successor matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison, and every recommendation path validated. |
| Local pilot and frontend formatting | The pilot passed readiness, static UI, public demo, pilot-key protection, the pinned-input report, and absence of report storage. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed in the serial run without using its enabled retry. |

Logs and determinism scripts are under `reports/pytest-registration/`.
[Source preservation receipt](../benchmarks/pytest-registration-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/pytest-registration-v1.json)

## Isolated named-escape regex initialization

Reproduced `make evaluate-real-v6-pytest-registration` from clean merged
`main` at `474c987` before editing. The pinned regression initially
failed on the remaining production-module path for the numeric tests.
The successor removes all six, selecting **183/399** with **152 draft
false positives** and **zero false negatives**. The five other case
reports and all retained recommendation records match the predecessor.
Upstream source and the captured regex were inspected as data.
Independent label review remains pending.
[Exact IDs and source proof](REAL_EVALUATION_V6.md#isolated-named-escape-regex-initialization)

| Check | Observed result |
| --- | --- |
| Focused regressions | All 81 tokenizer, registration, and initializer cases passed. Controls cover computed patterns, shadowed compilation in either revision, rebinding, dynamic reads, cache inspection, unrelated changes, and independent helper evidence with its exact revision. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,278 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. |
| Offline evaluations | All 40 Make targets passed, including the pinned initializer successor. All 1,545 archived report hashes matched. The tracked corpus, snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 271 analyses across 42 profiles matched their stable reports at hash seeds 7 and 173 with snapshot files reordered. The full successor matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | The pilot passed readiness, static UI, public demo, pilot-key protection, the pinned-input report, and absence of report storage. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed in the serial run without using its enabled retry. |

Logs and determinism scripts are under `reports/regex-initializer/`.
[Source preservation receipt](../benchmarks/regex-initializer-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/regex-initializer-v1.json)

## Unchanged Token and Offset operations

Reproduced `make evaluate-real-v6-regex-initializer` on clean merged
`main` at `c5721db` before editing. All six pinned regressions failed
on the original test-module fallback. The successor removes three
recommendations per tokenizer case and selects **177/399** with **146
draft false positives** and **zero false negatives**. All retained
records and the four other full case reports match the predecessor.
The captured Python was inspected as data.
[Exact IDs and source proof](REAL_EVALUATION_V6.md#unchanged-token-and-offset-operations)

| Check | Observed result |
| --- | --- |
| Focused regressions | All 117 tokenizer, registration, initializer, and tuple-operation cases passed. Controls cover rebinding, shadowed constructors, custom descriptors and subclasses, dynamic arguments, one-sided setup, and independent calls and initialization paths. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,314 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. |
| Offline evaluations | All 41 Make targets passed, including the pinned tuple-operation successor. All 1,546 archived report hashes matched. The tracked corpus, snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 277 analyses across 43 profiles matched their stable reports at hash seeds 7 and 173 with snapshot files reordered. The full successor matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, pilot-key protection, pinned-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed in the serial run without using its enabled retry. |

Logs and determinism scripts are under `reports/token-operations/`.
[Source preservation receipt](../benchmarks/token-operations-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/token-operations-v1.json)

## Unchanged tokenizer regex helpers

Reproduced `make evaluate-real-v6-token-operations` on clean merged
`main` at `ddb76b0` before editing. All six pinned regressions failed on
their prior test-module fallback. The successor removes three per
tokenizer case and selects **171/399**, with **140 draft false
positives** and **zero false negatives**. All retained records and
the four other full case reports match the predecessor. Captured
Python and regex literals were inspected as data.
[Exact IDs, match routes, and parameter rows](REAL_EVALUATION_V6.md#unchanged-tokenizer-regex-helpers)

| Check | Observed result |
| --- | --- |
| Focused regressions | All 156 cases passed. Controls cover shadowed compilers, rebound helpers, custom pattern objects, malformed and dynamic rows, invalid parameter names, incorrect expected tuples, cache inspection, changed setup, and independent call evidence. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,353 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. The local run used `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 42 Make targets passed, including the pinned regex-helper successor. All 1,547 archived report hashes matched. The tracked corpus, snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 283 analyses across 44 profiles matched their stable reports at hash seeds 7 and 173 with snapshot files reordered. The full successor matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, pilot-key protection, pinned-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed with two workers and no retries used, across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/regex-helpers/`.
[Source preservation receipt](../benchmarks/regex-helpers-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/regex-helpers-v1.json)

## Fresh token lists and unchanged helpers

Reproduced `make evaluate-real-v6-regex-helpers` on clean merged `main`
at `aea13f2` before editing. All six new pinned regressions failed on
the original direct `src_to_tokens` path. The measured successor removes
three per tokenizer case and selects **165/399**, with **134 draft false
positives** and **zero false negatives**. Every retained recommendation
and the four other case reports match the predecessor. Captured inputs
and helper bodies were inspected as data.
[Exact IDs, literal rows, and proof boundaries](REAL_EVALUATION_V6.md#fresh-token-lists-and-unchanged-helpers)

| Check | Observed result |
| --- | --- |
| Focused regressions | All 198 cases passed. Controls cover each literal row, changed setup, shadowed helpers, builtins and tokenizer imports, dynamic inputs, formatted and template strings, invalid indices, list mutation or escape, one-sided proof, and independent evidence. The three preservation tests also passed. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,395 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. The local run used `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 43 Make targets passed, including the separately pinned token-pipeline successor. All 1,547 archived report hashes matched. The tracked snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 289 analyses across 45 profiles matched their stable reports at hash seeds 7 and 173 with snapshot files reordered. The full successor matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed with two workers and no retries used, across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/token-pipelines/`.
[Source preservation receipt](../benchmarks/token-pipelines-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/token-pipelines-v1.json)

## Parenthesized strings and call boundaries

Reproduced `make evaluate-real-v6-token-pipelines` on clean merged `main`
at `911ec7d0f447ed8d849ada6b6e414139e171e66e` before editing. All four
pinned regressions failed on the original direct `src_to_tokens` path.
The successor removes two per tokenizer case and selects **161/399**,
with **130 draft false positives** and **zero false negatives**. Every
retained evidence record and the four other case reports match the
predecessor. The eight literal rows, converter, and helper were inspected
as data.
[Exact IDs and row-by-row trace](REAL_EVALUATION_V6.md#parenthesized-strings-and-call-boundaries)

| Check | Observed result |
| --- | --- |
| Focused regressions | All 245 passed, including the preservation tests and 44 cases for the new rule. Each literal row passed in isolation for both frozen cases. Controls cover invalid starts and expected indices, computed and interpolated inputs, shadowed bindings, list mutation and escape, extra calls, direct edits, and independent evidence. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,439 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. The local run used `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 44 Make targets passed, including the pinned string-part successor. All 1,552 archived and predecessor report hashes matched. The tracked snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 295 analyses across 46 profiles matched at hash seeds 7 and 173 with snapshot files reordered. The full successor replay also matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed with two workers and no retries used across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/token-string-parts/`.
[Source preservation receipt](../benchmarks/token-string-parts-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/token-string-parts-v1.json)

## Adjacent and multiline ordinary strings

Reproduced `make evaluate-real-v6-token-string-parts` on clean merged
`main` at `95ded01d496be07abdb92a6b0e53d87cf3568d28` before editing.
All four pinned regressions failed on the original direct
`src_to_tokens` path. The measured successor removes two per tokenizer
case and selects **157/399**, with **126 draft false positives** and
**zero false negatives**. Each retained evidence record and the four
other case reports match the predecessor.
[Exact IDs, search rows, and all token offsets](REAL_EVALUATION_V6.md#adjacent-and-multiline-ordinary-strings)

| Check | Observed result |
| --- | --- |
| Lexical audit | CPython 3.12.0 and 3.14.7 produced matching token records for all 20 case-revision inputs. Each audited start and complete index tuple matched the bounded search. Captured Python was inspected as data. |
| Focused regressions | All 293 passed, including 48 cases for the new rule and the preservation tests. Controls cover every adjacent row in isolation, invalid starts and expected values, wrong line and byte offsets, computed and interpolated text, escaped newlines, rebinding, mutation and escape, direct edits, and independent evidence. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,487 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. The local run used `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 45 Make targets passed, including the pinned adjacent-string successor. All 1,557 archived and predecessor report hashes matched. The tracked snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 301 analyses across 47 profiles matched at hash seeds 7 and 173 with snapshot files reordered. The full successor also matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed with two workers and no retries used across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/token-adjacent-strings/`.
[Source preservation receipt](../benchmarks/token-adjacent-strings-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/token-adjacent-strings-v1.json)

## Version-gated f-string tokenization

Reproduced `make evaluate-real-v6-token-adjacent-strings` on clean merged
`main` at `e2c5f9400d5a75eb7ea88b8eda969f90723adca6` before editing.
Four new regressions failed on the prior converter path. The measured
successor removes three template-case recommendations and one
named-escape-case recommendation. It selects **153/399**, with
**122 draft false positives** and **zero false negatives**. The other
four cases and every retained evidence record match the predecessor.
[Exact cases, restoration results, and offsets](REAL_EVALUATION_V6.md#version-gated-f-string-tokenization)

| Check | Observed result |
| --- | --- |
| Lexical audit | CPython 3.9.6, 3.12.0, and 3.14.7 scanned 11 captured inputs each as text. The newer interpreters agreed on all raw token text and spans. The modeled legacy records and modern spans matched the audits. |
| Focused regressions | All 334 passed, including 41 cases for the new rule and the preservation tests. Controls cover both version branches, wrong token text and offsets, unknown guards and inputs, local or module shadowing, rebinding, helper changes, independent evidence, and directly added tests. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,528 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. The local run used `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 46 Make targets passed, including the pinned version-gated successor. All 1,562 archived and predecessor report hashes matched. The tracked snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 307 analyses across 48 profiles matched at hash seeds 7 and 173 with snapshot files reordered. The full successor also matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed with two workers and no retries used across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/token-versioned-fstrings/`.
[Source preservation receipt](../benchmarks/token-versioned-fstrings-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/token-versioned-fstrings-v1.json)

## Unchanged tokenizer CLI test

Reproduced `make evaluate-real-v6-token-versioned-fstrings` on clean
merged `main` at `1037775769b1a6fb05a3af9eeb4cd4a8be1f254a` before
editing. Both new regressions failed on the original two-edge CLI
path. The pinned successor removes one recommendation per tokenizer
case and selects **151/399**, with **120 draft false positives** and
**zero false negatives**. The other four case reports and every
retained evidence record match the predecessor.
[Exact paths and modeled stdout](REAL_EVALUATION_V6.md#unchanged-tokenizer-cli-test)

| Check | Observed result |
| --- | --- |
| Text audit | CPython 3.9.6, 3.12.0, and 3.14.7 tokenized the captured literal as text. Each interpreter reproduced all seven modeled stdout lines in all four snapshots. The file and CLI execution were modeled from AST data. |
| Focused regressions | All 379 passed, including 45 cases for the CLI proof and the preservation tests. Controls cover fixture overrides, changed CLI code, mismatched text and output, shadowing, extra operations, independent initialization, and an unproved caller of the same CLI. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,573 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage. The local run used `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 47 Make targets passed, including the pinned tokenizer CLI successor. All 1,567 archived and predecessor report hashes matched. The tracked snapshots, draft labels, and earlier receipts had no diff. |
| Determinism and evidence | All 313 analyses across 49 profiles matched at hash seeds 7 and 173 with snapshot files reordered. The full successor also matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. The pilot rerun passed after the successor receipt was created. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed with two workers and no retries used across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/token-cli/`.
[Source preservation receipt](../benchmarks/token-cli-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/token-cli-v1.json)

## Unchanged brace escape assertions

Reproduced `make evaluate-real-v6-token-cli` on clean merged `main` at
`45a7efe1ed716756d8390436dd00d13d42daaf3e` before editing. The new regression
failed on the original score-50 test-module fallback. The pinned successor
removes that one recommendation and selects **150/399**, with **119 draft
false positives** and **zero false negatives**. All five other case reports,
both added tests, both roundtrip recommendations, and all retained evidence
match the predecessor. The v6 labels remain drafts.
[Source audit and exact delta](REAL_EVALUATION_V6.md#unchanged-brace-escape-assertions)

| Check | Observed result |
| --- | --- |
| Source audit | Checked the direct import, exact regex initializer and helper, and all four rows in both template revisions. The file audit matched the modes, Git blob IDs, and SHA-256 digests for the three roundtrip resources in all four snapshots. The relative reads still lack a proved working directory. |
| Focused regressions | All 402 passed, including 23 cases for the brace escape proof. The additive-registration regression compares its original feature in isolation, and the new regression pins the exact additional recommendation removal. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,596 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 91% coverage with `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 48 Make targets passed, including the new replay. All 1,572 archived and predecessor hashes matched. The tracked snapshots, labels, and prior receipts had no diff. |
| Determinism and evidence | All 319 analyses across 50 profiles matched the recorded reports at hash seeds 7 and 173 with file order reversed. The full successor output matched byte-for-byte with case and file order reversed. Only `stats.elapsed_ms` was excluded from the analysis comparison. Every recommendation path validated. |
| Local pilot and frontend formatting | Pilot readiness, the built UI, public demo, pilot-key protection, the exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/token-curly-escape/`.
[Source preservation receipt](../benchmarks/token-curly-escape-v1-preservation.json)
· [Successor measurement](../datasets/real-v6-successors/token-curly-escape-v1.json)

## Tokenizer roundtrip runner audit

Reproduced `make evaluate-real-v6-token-curly-escape` on clean merged `main`
at `fd2fd87efaf4e379cea94daafd965243bb907ab7` before editing. The separate
roundtrip audit pins the same **150/399** selections, **119 draft false
positives**, and **zero false negatives**. The two roundtrip recommendations
retain their both-revision call evidence. The retrieved configuration
could identify an intended invocation, but public records did not bind
the historical execution context in either case. Captured configurations,
checkout code, and resource files were read as data.
[Exact runner and file findings](REAL_EVALUATION_V6.md#roundtrip-runner-audit)

| Check | Observed result |
| --- | --- |
| Text-only reconstruction | Verified all three regular blobs in each of four revisions. The source model reproduced all 12 UTF-8 inputs on each of CPython 3.9.6, 3.12.0, and 3.14.7, with five preserved escaped newlines in the continuation file and no middle tokens. The runtime cwd and encoding remain unproved. |
| Focused regressions | All 410 passed, including eight roundtrip tests. The two gate regressions failed before the gate was implemented. Controls cover unproved cwd or file bindings, a mismatched capture, independently edited reconstruction, and replay or audit drift. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,604 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 92% coverage with `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 49 Make targets passed. The new audit replay preserves the complete predecessor report. All 1,577 archived and predecessor hashes matched. The tracked corpus, labels, and earlier receipts had no diff. |
| Determinism and evidence | All 319 analyses across 50 profiles matched at hash seeds 7 and 173 with snapshot files reversed, excluding only `stats.elapsed_ms`. The complete offline roundtrip replay matched byte-for-byte with cases and files reversed. The replay keeps the predecessor's validated evidence. |
| Local pilot and frontend formatting | Pilot readiness, the built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. The run logged the existing Starlette TestClient deprecation and Node color environment warnings. |

Logs and determinism scripts are under `reports/token-roundtrip/`.
[Pinned runner audit](../datasets/real-v6-audits/token-roundtrip-v1.json)

## Dotenv explicit file and stream audit

Reproduced `make evaluate-real-v6-token-roundtrip` and
`make evaluate-real-v6-token-curly-escape` from clean merged `main` at
`a42aa74ca00ed977c3e2b28d75e553348c952914`. Both reference replays selected
**150/399** tests, with **119 draft false positives and zero false
negatives**. The new audit retains the score-50 test-module fallback for
both candidates. The diagnostic removes the test-module edit from its
input copy and finds no independent production path for either candidate.
Unproved collection-time imports and decorator bindings prevent a safe
exclusion in the frozen case. [Exact findings](REAL_EVALUATION_V6.md#dotenv-explicit-file-and-stream-audit)

| Check | Observed result |
| --- | --- |
| Source audit | Verified the five additive definitions, literal rows, explicit file and stream arguments, and re-export and fixture shapes from both snapshots. The retrieved workflow, tox, and setup config bytes match their Git blob hashes in both trees. Upstream code was inspected as data. |
| Focused regressions | All 171 passed, including six tests for the new audit. Four audit regressions failed before the replay existed. Controls cover a fixture override, a rebound public export, an independent call to the changed function, and a changed predecessor report. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,610 passed, one Linux-only `RLIMIT_AS` skip on macOS, one existing Starlette TestClient deprecation warning, and 92% coverage with `COVERAGE_CORE=sysmon`. |
| Offline evaluations | All 50 Make targets passed. The new replay preserves the full predecessor. All 1,582 archived and predecessor file hashes matched, and the tracked corpus, labels, and prior receipts had no diff. |
| Determinism and evidence | All 319 analyses across 50 existing profiles matched at hash seeds 7 and 173 with files reversed, excluding only `stats.elapsed_ms`. The full new replay, including its audit and diagnostic verdict, matched byte-for-byte with case and file order reversed. |
| Local pilot and frontend formatting | Pilot readiness, the built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. The existing Starlette TestClient and Node color environment warnings appeared. |

Logs and determinism scripts are under `reports/dotenv-values/`.
[Pinned audit](../datasets/real-v6-audits/dotenv-values-v1.json)

## Fresh real-repository evaluation v7

Before inspecting the v7 inputs, verified clean merged `main` at
`302fbbb57c14ed4c75269dd9cb3c832678badc9e`. The v6 dotenv-values reference
replay reproduced **150/399** selected, **119 draft false positives**, and
**zero false negatives**. The engine inventory records 95 exact file
hashes and the settings used in the v7 replay.

The selection and source review produced six cases from parse, schema,
and zipp, 356 exclusions, a complete discovery inventory, and draft labels
for all 519 head definitions. The source-only pack and 32 data input hashes
were frozen before the first analyzer measurement. The resulting first
receipt records **417/519** selected, **22 draft true positives**, **381
false positives**, **zero false negatives**, **102 true negatives**, and
**14 of 14 uncertain definitions selected**. Review remains pending.
[Case, repository, and evidence breakdown](REAL_EVALUATION_V7.md)

| Check | Observed result |
| --- | --- |
| V7 pre-analysis freeze | All 33 pre-analysis hashes matched before execution, including the freeze manifest. Git object integrity and both first-parent links were checked for each selected pair. The reviewer pack was generated from source and labels. |
| Focused evaluation and failure-mode tests | 246 passed, including all nine v7 regressions. The captured schema test contains an invalid escape spelling that emitted 24 Python `SyntaxWarning`s during AST parsing. The captured bytes were preserved. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,619 passed, one Linux-only `RLIMIT_AS` skip on macOS, 92% coverage with `COVERAGE_CORE=sysmon`, and 25 warnings. The warnings were the 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| V7 replay and evidence | `make evaluate-real-v7` matched the frozen first measurement and exact discrepancy baseline. Every retained path passed the shared revision-aware report validator. All six reports also matched direct calls to the analyzer with its default settings, excluding `stats.elapsed_ms`. |
| Offline evaluations and preservation | All 51 Make targets passed. All 1,587 historical input, baseline, and archived report hashes and all 33 v7 pre-analysis hashes matched after verification. |
| Determinism | The complete v7 report matched at hash seeds 7 and 173 with the order of cases and snapshot files reversed. The 319 historical analyses across 50 profiles also matched. The comparisons exclude only `stats.elapsed_ms`. |
| Local pilot and frontend formatting | Pilot readiness, the built UI, public demo, pilot-key protection, exact frozen-input report, and absence of report storage passed. Prettier passed. |
| Desktop and mobile browser suite | All 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. The existing Starlette TestClient and Node color environment warnings appeared. |

Local logs, capture inspection, and the complete initial report are under
`reports/fresh-v7/`. [Reference settings](../datasets/real-v7/analyzer.json)
· [First measurement](../datasets/real-v7/first-run.json)

## V7 fractional-seconds directive refinement

On merged `68c9669529abf051781dfec4e3bc5290fb080c3c`, the original v7
replay selected 95/95 in `parse_fractional_seconds`, including 92 draft
false positives. Both target regressions reproduced that selection
before the analyzer edit. The successor removes exactly the fixed-offset
comparison and the literal datetime with colons. The case selects 93/95
with three draft true positives, 90 false positives, zero false negatives,
and two true negatives. The full successor selects 415/519 with 379 draft
false positives, zero false negatives, and all 14 uncertain selections.
The evidence delta contains two removals and zero additions or reroutes.
[Source proof and exact IDs](REAL_EVALUATION_V7.md#fractional-seconds-directive-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 26 passed, including 16 fractional-seconds controls, nine frozen-v7 tests, and the preservation-chain check. The chain check exposed a stale terminal hash in the first full run. It now verifies the new transition and keeps all prior receipts intact. AST parsing of the captured schema source emitted 24 existing invalid-escape warnings. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,635 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 92% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Parser AST portability | Both captured production revisions match the same masked syntax fingerprint on CPython 3.12 and 3.14. Only parsing was performed. |
| Retained evidence and graph | The other five v7 case results match exactly after omitting `stats.elapsed_ms`. The target graph, source, changes, and retained recommendation fields match. All retained paths passed revision-aware validation. |
| Offline evaluations and preservation | All 52 targets passed. The original v7 replay matches its first measurement at 417/519, and the v6 dotenv-values replay remains 150/399. All 1,587 historical hashes and all 33 frozen v7 hashes match. |
| Determinism | The reference and successor reports each matched at hash seeds 7 and 173 after reversing case and snapshot file order. Comparisons omit only `stats.elapsed_ms`. |
| Local pilot and frontend formatting | Local pilot readiness, UI, public demo, key protection, exact frozen report and no report storage passed. Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. Existing Starlette TestClient and Node color environment warnings appeared. |

Local logs and deterministic replay commands are under
`reports/parse-fractional-seconds/`.

## V7 literal date and time refinement

Continued on the local fractional-seconds changes over `68c9669`. The
previous replay reproduced 415/519 before edits. Four new regressions
reproduced recommendations for the unchanged numeric date, ordinal date,
hour-minute-second and minute-second tests.

The successor removes exactly those four recommendations, with zero
additions or reroutes. The target case is 89/95 with three draft true
positives, 86 false positives and zero false negatives. Overall v7 is
411/519 selected, with 375 draft false positives, zero false negatives,
and all 14 uncertain selections. The prior receipt files match their
starting hashes. [Exact IDs and proof boundary](REAL_EVALUATION_V7.md#literal-date-and-time-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 39 passed. They cover both ordinal calls, unknown and fractional formats, invalid values, mismatched affixes and assertions, one-sided initialization, and independent test-module evidence. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,648 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library calendar checks | All five captured input and result pairs matched on CPython 3.12.0 and 3.14.7 using standard-library code alone. The upstream parser and test bodies were inspected as data. |
| Evidence and determinism | The reference and both successor reports each matched at hash seeds 7 and 173 with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The graph, retained recommendations, and other five analyses match the predecessor exactly. |
| Offline evaluations and preservation | All 53 targets passed. Both earlier v7 replays matched their receipts at 417/519 and 415/519. All 1,587 historical hashes, 33 frozen v7 hashes, and both first-successor receipt file hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, public demo, key protection, report replay, and no report storage passed. Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. Existing Starlette TestClient and Node color environment warnings appeared. |

Local logs and deterministic replay commands are under
`reports/format-date-time/`.

## V7 literal UTC datetime refinement

From merged `a07f69f5c49e4b41864fab112549a1876b5619ac`, the date/time
replay reproduced 411/519 selected, with 375 draft false positives and
zero false negatives. Two focused regressions failed before the edit
because both timezone tests still used the conservative module path.

The UTC successor removes exactly those two recommendations. No other
recommendation is added or rerouted. The case is 87/95 selected with
three draft true positives, 84 false positives, zero false negatives,
and eight true negatives. Overall v7 is 409/519 selected with 373 draft
false positives and all 14 uncertain selections. [Source proof and exact IDs](REAL_EVALUATION_V7.md#literal-utc-datetime-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 53 passed. They cover both UTC tests, malformed and nonzero offsets, a dynamic input, the `%f` format, rebound timezone and assertion operands, altered version marks, additional calls, independent test-module evidence, and one-sided initialization changes. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,662 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library UTC checks | CPython 3.12.0 and 3.14.7 matched both UTC assertions and rejected `+000` and `+00:0000`. The upstream production and test bodies were inspected as data. |
| Evidence and determinism | The original and three successor reports each matched at hash seeds 7 and 173 with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The graph, retained recommendations, and other five analyses match the predecessor exactly. |
| Offline evaluations and preservation | All 54 targets passed. All 1,587 historical hashes, 33 frozen v7 hashes, and 95 starting dataset and benchmark hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, UI, public demo, key protection, exact frozen report and no report storage passed. Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. Existing Starlette TestClient and Node color environment warnings appeared. |

Local logs and deterministic replay commands are under
`reports/format-timezone/`.

## V7 literal date capture refinement

From merged `624467cc828c9b6d5fd60c2d31fd8128194f3e13`, the timezone
replay reproduced 409/519 selected, with 373 draft false positives and
zero false negatives. The new regression failed before the edit because
`test_flexible_datetimes` still used the conservative module path.

The successor removes exactly that recommendation with zero additions or
reroutes. The case is 86/95 selected with three draft true positives,
83 false positives, zero false negatives, and nine true negatives.
Overall v7 is 408/519 selected, with 372 draft false positives, zero
false negatives, and all 14 uncertain selections.
[Source proof and exact delta](REAL_EVALUATION_V7.md#literal-date-capture-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 68 passed. Controls cover fractional and unknown formats, malformed input and integer fields, mismatched named and positional captures, shadowed `len`, key initialization, captured locale setup, and independent test-module evidence. The earlier date/time test checks its own replay mode. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,677 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library date and decimal checks | CPython 3.12.0 and 3.14.7 matched all six conversion inputs under `C`. Both numeric dates matched under `fr_FR.UTF-8` and all four named-month conversions were rejected in both snapshots. No upstream code or test body was run. |
| Evidence and determinism | The original and four successor reports each matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. Retained recommendations, graph edges, and all five other analyses match the predecessor exactly. |
| Offline evaluations and preservation | All 55 targets passed. All 1,587 historical hashes, 33 frozen v7 hashes, and 97 starting dataset and benchmark hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, UI, public demo, key protection, exact frozen report and no report storage passed. Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. Existing Starlette TestClient and Node color environment warnings appeared. |

Local logs and deterministic replay commands are under
`reports/format-multi-date/`.

## V7 legacy datetime group-count refinement

From merged `12c0894aaf994ad2c2ea4ed25956c5f514dbc708`, the date-capture
replay reproduced 408/519 selected, with 372 draft false positives and
zero false negatives. The new regression failed before the edit because
`test_datetime_group_count` still followed the both-revision module
path through `parse`.

The successor removes exactly that recommendation with zero additions
or reroutes. The case is 85/95 selected, with three draft true positives,
82 false positives, zero false negatives, and ten true negatives.
Overall v7 is 407/519, with 371 draft false positives, zero false
negatives, and all 14 uncertain selections.
[Seven-call source proof and exact delta](REAL_EVALUATION_V7.md#legacy-datetime-successor)

| Check | Observed result |
| --- | --- |
| Pinned evaluation gates | All 81 Make evaluation targets passed, including the 39 configured in CI, both batched suites, every standalone replay and the new receiver gate. |
| Full merge gate | `make check` passed Ruff lint and formatting (231 files), strict mypy (123 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,241 passed, one skipped, 89 warnings and 92% coverage in 3,781.09 seconds. The skip covers Linux-only address-space enforcement on macOS. Frozen Schema source generated 88 invalid-escape warnings. Starlette TestClient generated one deprecation warning. `git diff --check` passed. |
| Focused regressions | 82 passed. Controls cover `%f`, unknown aliases and computed values, custom converters, malformed inputs, wrong capture indices and values, one-sided initializer changes, and independent test-module evidence. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,691 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 matched the seven legacy regex layouts, converter arguments, and trailing captures in each snapshot. The production parser and tests were inspected as data. |
| Evidence and determinism | The original and five successors each matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The graph, retained recommendations, and the five other analyses match the predecessor exactly. |
| Offline evaluations and preservation | All 56 targets passed. All 1,587 historical hashes, 33 frozen v7 hashes, and 99 starting dataset and benchmark hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, UI, public demo, key protection, exact frozen report and no report storage passed. Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. Two workers ran with zero retries used. Existing Starlette TestClient and Node color environment warnings appeared. |

Local logs and deterministic replay commands are under
`reports/format-legacy-datetime/`.

## V7 plain fixed, named, and mixed captures

From merged `5158132e688bf666766bf3f1c95860c53ce36d90`, the legacy
datetime replay reproduced 407/519 selected, 371 draft false
positives, and zero false negatives. All three new target regressions
failed before the edit with the expected both-revision module path
through `parse`.

The successor removes exactly `test_fixed`, `test_named`, and
`test_mixed` in `tests/test_parse.py` in the fractional-seconds case,
with zero additions or reroutes. The case is 82/95 selected, with three
draft true positives, 79 false positives, zero false negatives, and
13 true negatives. Overall v7 is 404/519, with 368 draft false positives,
zero false negatives, and all 14 uncertain selections.
[Capture layouts and exact delta](REAL_EVALUATION_V7.md#plain-capture-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 104 passed. Controls cover computed formats and inputs, typed and fractional fields, duplicate names, malformed and mismatched captures, one-sided initialization, direct test edits, and independent module evidence. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,713 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 confirmed the anchored match groups, fixed positions, and named keys and values in both snapshots. Captured source was inspected as data. |
| Evidence and determinism | All seven v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The six predecessor profiles match their archived reports byte for byte. Graph edges, retained recommendations, and the other five case analyses are identical to the preceding replay. |
| Offline evaluations | All 57 Make targets passed, including the plain-capture successor. The seven v7 Make reports match their deterministic runs. |
| Historical preservation | All 364 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, key protection, exact frozen report and no report storage passed. Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The first run stopped after Chromium aborted at launch inside the managed sandbox. The rerun with browser process permissions passed with two workers and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-plain-captures/`.

## V7 repeated named captures

From merged `c0b810dce2c8f2b5a6a580149ba8a322d374caf2`, the plain
capture replay reproduced 404/519 selected, 368 draft false positives,
and zero false negatives. All four new target regressions failed
before the edit with the expected both-revision path through `parse`
to the production module.

The successor removes exactly `test_named_repeated`,
`test_named_repeated_fail_value`, `test_named_repeated_type`, and
`test_named_repeated_type_fail_value` in `tests/test_parse.py` in the
fractional-seconds case. There are zero additions or reroutes. The case
is 78/95 selected, with three draft true positives, 75 false positives,
zero false negatives, and 17 true negatives. Overall v7 is 400/519,
with 364 draft false positives, zero false negatives, and all 14
uncertain selections.
[Capture layouts and exact delta](REAL_EVALUATION_V7.md#repeated-named-capture-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 128 passed. Controls cover computed formats and inputs, mixed field types, `%f`, custom converters, exact assertions, case-insensitive backreferences, mismatch before conversion, altered initialization, and independent module evidence. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,737 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 confirmed the single named group, the text captured on success, and the backreference misses in both snapshots. Captured source was inspected as data. |
| Evidence and determinism | All eight v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The seven predecessor profiles matched their archived reports byte for byte. Graph edges, retained recommendations, and the five non-target case analyses are identical to the preceding replay. |
| Offline evaluations | All 58 Make targets passed, including the repeated-capture successor. The eight v7 Make reports match their deterministic runs. |
| Historical preservation | All 366 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, key protection, exact frozen report, no report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-repeated-captures/`.

## V7 literal decimal and word captures

From merged `1288e6e030c256a19f9293be5e3764e853fb4082`, the repeated
capture replay reproduced 400/519 selected, 364 draft false positives,
and zero false negatives. The four new target regressions failed before
the edit with the expected both-revision path through `parse` to the
production module.

The successor removes exactly `test_typed`, `test_named_typed`,
`test_typed_fail`, and `test_hexadecimal` in `tests/test_parse.py`
in the fractional-seconds case. There are zero additions or reroutes.
The case is 74/95 selected, with three draft true positives, 71 false
positives, zero false negatives, and 21 true negatives. Overall v7 is
396/519, with 360 draft false positives, zero false negatives, and all
14 uncertain selections.
[Capture layouts and exact delta](REAL_EVALUATION_V7.md#literal-decimal-and-word-capture-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 153 passed. Controls cover computed inputs and formats, `%f`, custom converters, unsupported numeric forms, duplicate names, mismatched results, altered initialization, and independent module evidence. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,762 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 confirmed the six match and result layouts in both snapshots. Captured source was inspected as data. |
| Evidence and determinism | All nine v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The eight predecessor profiles matched their archived reports byte for byte. Graph edges, retained recommendations, and the five non-target case analyses match the preceding replay. |
| Offline evaluations | All 59 Make targets passed, including the typed-capture successor. The nine v7 Make reports match their deterministic runs. |
| Historical preservation | All 368 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, key protection, exact frozen report, no report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-typed-captures/`.

## V7 literal aligned captures

From merged `e5870f57ab6b803e72f003d5e854efab277ff1ac`, the typed
capture replay reproduced 396/519 selected, 360 draft false positives,
and zero false negatives. The four new target regressions failed
before the edit with the expected both-revision path through `parse`
to the production module.

The successor removes exactly `test_left`, `test_right`, `test_center`,
and `test_named_aligned_typed` in `tests/test_parse.py` in the
fractional-seconds case. There are zero additions or reroutes. The
case is 70/95 selected, with three draft true positives, 67 false
positives, zero false negatives, and 25 true negatives. Overall v7 is
392/519, with 356 draft false positives, zero false negatives, and all
14 uncertain selections.
[Capture boundaries and exact delta](REAL_EVALUATION_V7.md#literal-aligned-capture-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 182 passed. Controls cover custom fills, widths, unsupported numeric forms, computed inputs and formats, `%f`, a captured space, mismatched assertions, one-sided initialization, and independent module evidence. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,791 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 confirmed the six anchored match layouts, raw capture spans, and the extra leading-space decimal case in both snapshots. Captured source was inspected as data. |
| Evidence and determinism | All ten v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The nine predecessor profiles matched their archived reports byte for byte. Graph edges, retained recommendations, and the five non-target case analyses match the preceding replay. |
| Offline evaluations | All 60 Make targets passed, including the aligned-capture successor. The ten v7 Make reports match their deterministic runs. |
| Historical preservation | All 370 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, key protection, exact frozen report, no report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-aligned-captures/`.

## V7 literal fixed-point captures

From merged `92be5b2619d20bb1fbef04e935e6995a36e09e55`, the aligned
capture replay reproduced 392/519 selected, 356 draft false positives,
and zero false negatives. Both new target regressions failed before
the edit with the expected both-revision path through `parse` to the
production module.

The successor removes exactly `test_sign` and `test_precision` in
`tests/test_parse.py` in the fractional-seconds case. There are zero
additions or reroutes. The case is 68/95 selected, with three draft
true positives, 65 false positives, zero false negatives, and 27 true
negatives. Overall v7 is 390/519 selected, with 354 draft false
positives, zero false negatives, and all 14 uncertain selections.
[Fixed-point trace and exact delta](REAL_EVALUATION_V7.md#literal-fixed-point-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 206 passed. Controls cover `%f`, custom converters, computed inputs and formats, unsupported widths and numeric forms, mismatched tuples, one-sided initialization, and independent module evidence. The 24 captured-source invalid-escape warnings still appear. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,815 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 confirmed the eight anchored match layouts, raw capture spans, and exact float conversions in both snapshots. Captured source was inspected as data. |
| Evidence and determinism | All eleven v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The ten predecessor profiles matched their archived reports byte for byte. Graph edges, retained recommendations, and the five non-target case analyses match the preceding replay. |
| Offline evaluations | All 61 Make targets passed, including the fixed-point successor. The eleven v7 Make reports match their deterministic runs. |
| Historical preservation | All 372 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, built UI, public demo, key protection, exact frozen report, no report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-fixed-point/`.

## V7 deferred Parse Match evaluation

From merged `79a5ec101ba106225703604b856f7cb540939db5`, the fixed-point
replay reproduced 390/519 selected, 354 draft false positives, zero
false negatives, and 14 uncertain selections. Both new regressions
failed before the edit with the expected score-40 both-revision paths.

The successor removes exactly `tests/test_parse.py::test_no_evaluate_result`
and `tests/test_search.py::test_no_evaluate_result` in the
fractional-seconds case. There are zero additions or reroutes. The
case is 66/95 selected, with three draft true positives, 63 false
positives, zero false negatives, and 29 true negatives. Overall v7 is
388/519 selected, with 352 draft false positives, zero false negatives,
and all 14 uncertain selections.
[Deferred Match trace and exact delta](REAL_EVALUATION_V7.md#deferred-parse-match-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 232 passed after the independent search-module fixture was corrected to change collection through a supported registration. A test-body edit in the initial fixture produced no independent module path. Controls cover dynamic inputs, missing and earlier matches, converters, bounds, immediate evaluation, and one-sided initialization. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,841 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 confirmed both full-match and capture spans and exact fixed tuples in each snapshot. Captured source was inspected as data. |
| Evidence and determinism | All twelve v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The eleven predecessor profiles matched their archived reports byte for byte. Graph edges, retained recommendations, and the five non-target case analyses match the preceding replay. |
| Offline evaluations | All 62 Make targets passed, including the deferred Match successor. The twelve v7 Make reports match their deterministic runs. |
| Historical preservation | All 374 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-deferred-match/`.

## V7 literal Parse findall iteration

From merged `bb732033cf493d07bdbe528e1b17d5311da7f770`, the deferred
Match replay reproduced 388/519 selected, 352 draft false positives,
zero false negatives, and 14 uncertain selections. The three new
regressions failed before the analyzer edit on the expected score-40
both-revision paths, each through `parse.py::findall` to
`parse.py::<module>`.

The successor removes exactly `test_findall`, `test_no_evaluate_result`,
and `test_case_sensitivity` in `tests/test_findall.py` in the
fractional-seconds case. It adds or reroutes zero recommendations. The
case is 63/95 selected, with three draft true positives, 60 false
positives, zero false negatives, and 32 true negatives. Overall v7 is
385/519 selected, with 22 draft true positives, 349 false positives,
zero false negatives, 134 true negatives, and all 14 uncertain
selections. [Literal `findall` trace and exact delta](REAL_EVALUATION_V7.md#literal-parse-findall-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 259 passed, with 24 captured-source invalid-escape warnings. The initial run exposed two predecessor tests using the current default profile. Both tests now explicitly exercise the deferred Match profile and retain their original assertions. The new controls cover bounds, custom converters, dynamic inputs, unproved progress, altered initialization, and independent module evidence. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,868 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 confirmed full-match and capture spans, advancing positions, and exact eager, deferred, and case-sensitive outputs in each snapshot. Captured source was inspected as data. |
| Evidence and determinism | All 13 v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The 12 predecessor profiles matched their archived reports byte for byte. The graph and retained evidence matched the preceding replay. |
| Offline evaluations | All 63 Make targets passed, including the literal `findall` successor. The 13 v7 Make reports match their deterministic runs. |
| Historical preservation | All 376 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, static UI, public demo, key protection, the exact current frozen report, lack of report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-findall/`.

## V7 bounded eager Parse search

From merged `8cb776007d60c4faa1c3b14a765d2692537d44b2`, the `findall`
replay reproduced 385/519 selected, 349 draft false positives, zero
false negatives, and 14 uncertain selections. The three new
regressions failed before the analyzer edit on the expected score-40
both-revision paths through `parse.py::search` to `parse.py::<module>`.

The successor removes exactly `test_basic`, `test_multiline`, and
`test_pos` in `tests/test_search.py` in the fractional-seconds case.
There are zero additions or reroutes. The case is 60/95 selected, with
three draft true positives, 57 false positives, zero false negatives,
and 35 true negatives. Overall v7 is 382/519 selected, with 346 draft
false positives, zero false negatives, and all 14 uncertain selections.
[Eager search trace and exact delta](REAL_EVALUATION_V7.md#literal-eager-parse-search-successor)

| Check | Observed result |
| --- | --- |
| Eager search regressions | 34 passed. Controls cover earlier unsupported or different first captures, dynamic arguments, wrong assertions, custom converters, explicit end bounds, altered initialization, and independent module evidence. |
| Focused suite and preservation test | 293 passed, with 24 captured-source invalid-escape warnings. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,902 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 91% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 reproduced all three searches in both snapshots, including the full-match and capture spans and the absent match from position 2. Captured source was inspected as data. |
| Evidence and determinism | All 14 v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The 13 predecessor profiles matched their archived reports byte for byte. The graph and retained recommendations matched the preceding replay. |
| Offline evaluations | All 64 Make targets passed, including the pinned eager search successor. CI includes all 64 targets, and the 14 v7 Make reports matched the deterministic runs. |
| Historical preservation | All 378 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, static UI, public demo, key protection, the exact current frozen report, lack of report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-eager-search/`.

## V7 bounded Parse literal escaping

From merged `9915eb9e2917ed1c96f43fc092931fdf7a2c39f2`, the eager
search replay reproduced 382/519 selected, 346 draft false positives,
zero false negatives, and 14 uncertain selections. All four new
regressions failed before the analyzer edit on the expected score-40
both-revision paths through `parse.py::parse` to `parse.py::<module>`.

The successor removes exactly `test_no_match`, `test_nothing`,
`test_question_mark`, and `test_pipe` in `tests/test_parse.py` in the
fractional-seconds case. There are zero additions or reroutes. The
case is 56/95 selected, with three draft true positives, 53 false
positives, zero false negatives, and 39 true negatives. Overall v7
is 378/519 selected, with 342 draft false positives, zero false
negatives, and all 14 uncertain selections.
[Literal escaping trace and exact delta](REAL_EVALUATION_V7.md#literal-parse-escaping-successor)

| Check | Observed result |
| --- | --- |
| Literal escaping regressions | 38 passed. Controls cover anchored misses, malformed and unmatched braces, typed fields, dynamic and unbounded inputs, custom converters, unsupported result access, altered initialization, and independent module evidence. |
| Focused suite and preservation test | 331 passed, with 24 captured-source invalid-escape warnings. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,940 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 90% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 reproduced all four matches or misses in both snapshots, including the exact whole-match and capture spans, empty collections, and indexed captures. Captured source was inspected as data. |
| Evidence and determinism | All 15 v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. The 14 predecessor profiles matched their archived reports byte for byte. The graph and retained recommendations matched the preceding replay. |
| Offline evaluations | All 65 Make targets passed, including the pinned literal escaping successor. CI includes all 65 targets, and the 15 v7 Make reports matched the deterministic runs. |
| Historical preservation | All 380 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, static UI, public demo, key protection, the exact current frozen report, lack of report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-literal-escaping/`.

## V7 bounded Parse untyped captures and flags

From merged `e241c972fefacf74381981fa806754ff8f8d6a03`, the literal
escaping replay reproduced 378/519 selected, 342 draft false positives,
zero false negatives, and 14 uncertain selections. All four new
regressions failed before the analyzer edit on the expected score-40
both-revision paths through `parse.py::parse` to `parse.py::<module>`.

The successor removes exactly `tests/test_parse.py::test_multiline`,
`tests/test_parse.py::test_unicode`,
`tests/test_bugs.py::test_match_trailing_newline`, and
`tests/test_parsetype.py::test_case_sensitivity` in the fractional-seconds
case. There are zero additions or reroutes. The case is 52/95 selected,
with three draft true positives, 49 false positives, zero false negatives,
and 43 true negatives. Overall v7 is 374/519 selected, with 338 draft false
positives, zero false negatives, and all 14 uncertain selections.
[Untyped capture and flag trace and exact delta](REAL_EVALUATION_V7.md#untyped-parse-capture-and-flag-successor)

| Check | Observed result |
| --- | --- |
| Untyped capture and flag regressions | 37 passed. Controls cover unproved first or second case-sensitivity calls, dynamic and oversized input, typed fields, custom converters, exact result access, altered initialization, and independent module evidence. |
| Focused suite and preservation test | 368 passed, with 24 captured-source invalid-escape warnings. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,977 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 90% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Standard-library checks | CPython 3.12.0 and 3.14.7 reproduced the five calls in both snapshots, including whole-match and capture spans, the preserved Unicode character and newline, and the case-sensitive miss. Captured source was inspected as data. |
| Evidence and determinism | All 16 v7 profiles matched between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot order, excluding only `stats.elapsed_ms`. Each profile was analyzed once per run and reused for predecessor validation. The 15 predecessor profiles matched their archived reports byte for byte. Graph edges and retained recommendations matched the preceding replay. |
| Offline evaluations | All 66 Make targets passed, including the pinned untyped capture and flag successor. CI includes all 66 targets, and the 16 v7 Make reports matched the deterministic runs. |
| Historical preservation | All 382 starting tracked corpus, dataset, and benchmark hashes, 32 v7 frozen entries, and 1,582 historical archive hashes matched. |
| Local pilot and frontend formatting | Pilot readiness, static UI, public demo, key protection, the exact current frozen report, lack of report storage, and Prettier passed. |
| Desktop and mobile browser suite | 290 passed across desktop Chromium, Firefox, and WebKit, plus mobile Chromium and WebKit. The suite ran with two workers, browser launch permissions, and zero retries. |

Local logs and deterministic replay commands are under
`reports/format-untyped-flags/`.

## Batched v7 offline gate

All 16 standalone v7 targets reproduced from merged
`167527904995c825692eb8b1f0703ca6aa02cba2` before editing. The latest
profile selected 374/519, with 338 draft false positives, zero false
negatives, and 14 uncertain selections. The suite uses the same receipts,
provenance, evidence, and discrepancy checks for each profile. The
analyzer and existing evaluator sources stayed pinned, so this change
needed no source-hash transition.

| Workflow | Wall time | Profile analyses |
| --- | ---: | ---: |
| 16 standalone Make invocations, in CI order | 666.19 s | 136 |
| `make evaluate-real-v7-suite` | 99.31 s | 16 |

The measured suite run was 6.71× faster. Both timings used the same
arm64 Mac, CPython 3.12.0, seed 7, `LC_ALL=C`, and the same collector
counter. The counter preserved the collector signature used to pass
analysis settings. An initial measurement attempt without that
signature preservation was discarded. Wall time covers each Make
invocation and report writes. Copying the completed reports is outside
the timed interval. Each profile analysis covers all six frozen cases.

| Check | Observed result |
| --- | --- |
| Focused tests | 15 passed, including tests for missing profiles, a tampered receipt, predecessor drift, successor discrepancies, and report mutation between profiles. Pytest emitted 24 captured-source invalid-escape warnings. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,982 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 92% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Report comparison and determinism | All 16 reports matched byte for byte across the standalone targets and the suite, using seed 7 with captured order and seed 173 with reversed case and snapshot-file order. The comparison applied the existing `stats.elapsed_ms` exclusion. |
| Offline evaluations | All 66 standalone Make targets and the batched suite passed. |
| Historical preservation | All 384 starting tracked corpus, dataset, and benchmark hashes and 1,582 archive hashes matched. Existing evaluator sources and historical receipts stayed pinned. |
| CI step coverage | The workflow diff replaces only the 16 serial v7 steps. The other offline evaluation, pilot, visual accessibility, and browser gates remain configured. |

Local timings, profile counts, and replay logs are under
`reports/v7-suite/`.

## Batched v6 offline gate

All 22 standalone v6 reports reproduced and were saved from merged
`5d156f1f6294f86146c944f00142f484ee48c89e` before editing. The final
dotenv values audit selected 150/399, with 119 draft false positives,
zero false negatives, and four uncertain selections. The batch retains
the tokenizer roundtrip audit and the separate production-only evidence
check for dotenv values. Existing evaluator sources and historical
receipts stayed pinned, so no source-hash transition was needed.

| Workflow | Wall time | Full-profile analyses | Production-only analyses |
| --- | ---: | ---: | ---: |
| 22 standalone Make invocations, in CI order | 815.10 s | 250 | 1 |
| `make evaluate-real-v6-suite` | 72.41 s | 20 | 1 |

The suite was 11.26× faster in the measured run. Both timings used
the same arm64 Mac, CPython 3.12.0, hash seed 7, and `LC_ALL=C`.
The same counters tracked full corpus evaluation calls and separately
counted the production-only analyzer call. The counters preserved the
wrapped function signatures. The first counter bound the imported
reference module, so its partial attempt was discarded and the shared
corpus evaluation entry point was counted for both workflows. Wall
time covers the Make commands and report writes. Saving copies after
completion is outside the timed interval.

| Check | Observed result |
| --- | --- |
| Focused tests | 219 passed, including nine new controls for missing or reordered profiles, tampered successor and audit receipts, predecessor drift, changed audit evidence, and mutation between reports. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 2,991 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 92% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Report comparison and determinism | All 22 reports matched byte for byte across standalone and batched replays under seed 7 with captured order and seed 173 with reversed case and snapshot-file order. The comparison applied only the existing `stats.elapsed_ms` exclusion. |
| Suite targets | Both v6 and v7 suite targets passed. The 16 v7 reports matched their saved standalone baselines byte for byte. |
| Offline evaluations | All 66 standalone Make targets passed. |
| Historical preservation | All 384 starting tracked corpus, dataset, and benchmark hashes and 1,582 historical archive hashes matched. The original evaluator source hashes and receipts stayed pinned. |
| CI step coverage | The workflow diff replaces only the 22 serial v6 steps. The v7 suite, other evaluations, local pilot, visual accessibility checks, and browser steps remain configured. |

Local timings, saved reports, and replay logs are under
`reports/v6-suite/`.

## V7 bounded Parse hyphenated-field handling

From clean merged `2c1cf14da5fd59139c84496c1f990b1b68f02c3c`, the
16-profile v7 suite reproduced 374/519 selected, with 338 draft false
positives, zero false negatives, and 14 uncertain selections. Each
of the nine new target regressions failed before the analyzer edit.
All nine reproduced score-40, both-revision evidence through
`parse.py::parse` to `parse.py::<module>`.

The successor removes the nine recommendations and their impact
entries in `parse_hyphenated_fields`. There are zero additions or
reroutes. Both added tests retain direct after-revision evidence,
including the name-collision assertion. The case selects 88/97
with two draft true positives, 86 false positives, zero false
negatives, and nine true negatives. Overall v7 selects 365/519
with 22 draft true positives, 329 false positives, zero false
negatives, 154 true negatives, and all 14 uncertain selections.
[Per-test delta and proof limits](REAL_EVALUATION_V7.md#parse-hyphenated-field-successor)

| Check | Observed result |
| --- | --- |
| Focused regressions | 27 passed after nine expected red regressions. Controls keep evidence for unknown calls, incompatible formats or results, changed initialization, collection overrides, shadowing, independent paths, and direct test edits. The direct-edit assertion uses `both` revision evidence because the edited test exists in both snapshots. |
| Replay and preservation tests | 17 passed. Pytest emitted 24 captured-source invalid-escape warnings. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 3,018 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 92% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Source audit | CPython 3.12.0 and 3.14.7 standard-library checks reproduced token splits, the match or miss, capture indices, and result contents in both snapshots. The captured code was inspected as data. |
| Offline replays | `make evaluate-real-v6-suite` verified 22 profiles. `make evaluate-real-v7-suite` verified 17 profiles, including the pinned successor. `make evaluate-real-v7-format-hyphenated-fields` also passed. The existing v7 CI step runs the full suite. |
| Determinism | All 39 reports matched across seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot-file order. The comparison applied only the existing `stats.elapsed_ms` exclusion. The standalone successor report matched the suite report byte for byte. |
| Historical preservation | The 16 pre-edit v7 reports, 22 stored standalone v6 reports, 384 starting tracked corpus, dataset, and benchmark hashes, 32 v7 freeze entries, and 1,582 historical archive hashes matched. The successor preserves graph edges and retained evidence. |
| Final diff | `git diff --check` passed. The index is empty. |

Local source checks, reports, and logs are under
`reports/format-hyphenated-fields/`.

## V7 typed and repeated captures across the Parse hyphenated-field edit

From clean merged `baa9b228d43eeea4695fe93827e8e4fee9a2009b`, the
17-profile v7 suite reproduced 365/519 selections, 329 draft false
positives, zero false negatives, and 14 uncertain selections. Each
new target regression reproduced a score-40, both-revision fallback
through `parse.py::parse` to the production module before the edit.

The successor removes exactly eight recommendations and their impact
entries in `parse_hyphenated_fields`, with zero additions or reroutes.
The case selects 80/97, with two draft true positives, 78 false
positives, zero false negatives, and 17 true negatives. Overall v7
selects 357/519, with 22 draft true positives, 321 false positives,
zero false negatives, 162 true negatives, and all 14 uncertain
selections. Overall precision moves from 22/351 (6.27%) to 22/343
(6.41%), with recall at 22/22 (100%) under the same draft labels.
[Per-test delta, spans, and proof limits](REAL_EVALUATION_V7.md#parse-typed-captures-across-the-hyphenated-field-edit)

| Check | Observed result |
| --- | --- |
| Red and focused regressions | Eight expected failures and 15 passing controls before the edit. After the edit, all 50 hyphenated-field regressions passed, including the preceding literal-capture tests. |
| Replay and preservation tests | 17 passed, with 24 captured-source invalid-escape warnings. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 3,041 passed, one Linux-only `RLIMIT_AS` skip on macOS, and 92% coverage with `COVERAGE_CORE=sysmon`. The 25 warnings were 24 captured-source invalid-escape warnings and the existing Starlette TestClient deprecation. |
| Source audit | Standard-library checks on CPython 3.12.0 and 3.14.7 reproduced ten literal token splits and match outcomes in both revisions, including the six successful captures and four misses. The captured source was inspected as data. |
| Offline replays | `make evaluate-real-v6-suite` verified 22 profiles. `make evaluate-real-v7-suite` verified 18 profiles. `make evaluate-real-v7-format-hyphenated-typed-captures` passed and matched the suite report. The existing v7 CI step runs the full suite. |
| Determinism | All 40 suite reports matched byte for byte across seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case and snapshot-file order. The comparison used the existing `stats.elapsed_ms` exclusion. |
| Historical preservation | The 17 pre-edit v7 reports, 22 stored v6 reports, 386 starting tracked corpus, dataset, and benchmark hashes, and 1,582 historical archive hashes matched. Both added hyphenated-field tests, the repeated-type mismatch, the retained evidence, and the graph were preserved. |
| Final diff | `git diff --check` passed. The index is empty. |

Local audits, reports, and logs are under
`reports/format-hyphenated-typed/`.

## Parse alignment and fixed-point captures across the hyphenated-field edit

The v7 suite reproduced all 18 predecessor profiles on merged main at
`02ff94c449a95884d1f63b3d944c0122bb3d5fb9`. Its last profile selected
357/519 with 321 draft false positives, zero false negatives, and 14
uncertain selections. The pinned successor selects 351/519 with 315
false positives. Precision rises from 22/343 (6.41%) to 22/337 (6.53%)
and recall stays at 22/22 (100%) on the same classified draft labels.
In the hyphenated-field case, six score-40 recommendations drop and all
74 retained recommendations keep their scores and evidence. There are
zero additions or reroutes across v7.
[Per-test results, capture spans and proof limits](REAL_EVALUATION_V7.md#parse-alignment-and-fixed-point-captures-across-the-hyphenated-field-edit)

| Check | Observed result |
| --- | --- |
| Source audit | CPython 3.12.0 and 3.14.7 standard-library checks reproduced all 14 token splits, capture spans, conversions, and assertions in each revision. Captured source and tests were read as data. |
| Red and focused regressions | Before the analyzer edit, the six requested exclusions failed and 15 controls passed. After the edit, all 71 hyphenated-field regressions passed. |
| Preservation and replay tests | 17 passed, with 24 existing invalid-escape warnings from captured Schema source. |
| V6 and v7 offline suites | The v6 suite verified all 22 profiles and the v7 suite verified all 19. The standalone `make evaluate-real-v7-format-hyphenated-alignment` report matched the suite output byte for byte. CI runs this successor through the existing v7 suite step. |
| Determinism | All 41 profile reports matched byte for byte between seed 7 under `C` and seed 173 under `fr_FR.UTF-8` with reversed case order and both revisions’ snapshot-file order. The structured comparison excluded only `stats.elapsed_ms`. |
| Historical preservation | All 18 pre-edit v7 reports, 22 archived v6 reports, 388 starting corpus, dataset and benchmark hashes, and 1,582 historical archive hashes matched. Separate authored and v1–v5 replays each reproduced their existing report bytes. |
| `make check` | Ruff lint and formatting, mypy, and the production frontend build passed. Pytest reported 3,062 passed, one Linux-only address-space-limit test skipped on macOS, 25 warnings, and 92% coverage. The warnings were 24 existing captured-source invalid-escape warnings and one Starlette TestClient deprecation. |
| Final working tree | `git diff --check` passed and the index was empty. |

Local logs, source checks and replay comparisons are under
`reports/format-hyphenated-alignment/`.

## Schema guarded writes and fresh validation

Started from merged main at `9064e24c62d0e8e3efb69b4ea5f85dabcdcc013f`.
The saved pre-edit v7 suite selected 351/519, with 22 TP, 315 FP, 0 FN,
168 TN and 14 uncertain selections. All 95 Schema false positives had the
same score-40, both-revision module path. The candidate removed the array
test in each Schema case. The 349 retained recommendations have identical
scores, reasons and revision evidence. Both Schema graphs retain all 456
edges each. No v7 case gained a selection or lost a draft-affected or
uncertain test. [Metrics, per-ID receipt and proof limits](REAL_EVALUATION_V7.md#schema-guarded-dictionary-writes)

| Check | Observed result |
| --- | --- |
| Red regressions | Four failures and 11 passing controls before implementation. The failures were the two frozen array tests and both differently named record-builder variants. |
| Focused regressions | The initial focused run passed 18 guarded-write tests, three performance and preservation tests, and 14 v7 replay tests. Release review added two controls for reflective access to shared state from another test. Both reproduced the unsafe exclusion before the guard was tightened. All 20 guarded-write tests passed afterward. |
| Offline suites and standalone | All 22 v6 and 20 v7 profiles validated. The standalone `make evaluate-real-v7-guarded-writes` report matched its suite report byte for byte. |
| Determinism | Seed 7 in the C locale and seed 173 with reversed cases and reversed snapshot-file order under `fr_FR.UTF-8` produced 42 byte-identical reports. The structured comparison excluded only `stats.elapsed_ms`. |
| Historical preservation | All 19 pre-edit v7 reports and all 22 archived v6 reports matched byte for byte. All 390 pre-existing corpus, dataset and benchmark files matched their merged Git blobs. All 1,582 entries in the historical report hash manifest verified. Separate authored and v1–v5 replays reproduced six prior release reports byte for byte. |
| Fresh validation | Before measurement, the selection protocol, complete source capture and nine draft labels were frozen. The freeze SHA-256 is `76725f82a2199ffe69062103116f8eddf201a90e6973d30eef505dd8a7587999`. The merged analyzer from Git, its retained replay profile and the candidate produced the same complete analysis digest. `make evaluate-schema-validation` and the reversed-files replay both reproduced the first measurement. Corrupting a copy of the labels or first result caused validation to fail. |
| Dashboard browser suite | All 290 desktop and phone tests passed with normal macOS browser-launch permissions. The first sandboxed run had 257 failures during browser startup and 33 passes. |
| Full merge gate | After tightening the guard, `make check` passed lint, formatting, mypy, all applicable Python tests and the production frontend build. Pytest reported 3,082 passed, one Linux-only address-space test skipped on macOS, 89 warnings and 92% coverage. The warnings were 88 invalid-escape notices from static parsing of captured Schema source and one Starlette TestClient deprecation. |
| Working tree | The final whitespace check passed. The index was empty. Local reports and verification logs are under `reports/schema-branches/`. |

On fresh Pathvalidate, both analyzers and the one-hop baseline selected two
affected, six unaffected and one uncertain definition. Each had 25% classified
precision and 2/2 recall. There were zero newly missed tests. These draft
labels await independent review. The default CI merge gate still runs the
full test suite. The fresh comparison also runs as an offline CI step.
[Fresh results](../datasets/schema-validation/first-result.json) · [Draft labels](../datasets/schema-validation/labels.json)

## Fresh real-repository evaluation v8

The v8 protocol and source-only review pack were present and frozen before
the first v8 measurement in this working copy. The selection ledger applies
its fixed repository order and eligibility rules. The review status is draft
with no independent human review. The four snapshot pairs cover three new public
repositories, two production-only and two paired changes. Each has complete
supported revisions, MIT license and source/tree hashes. Discovery accounted
for all 129 head definitions and reported no outside-discovery or unparseable
test files. [Frozen protocol, inputs and results](REAL_EVALUATION_V8.md)

| Check | Observed result |
| --- | --- |
| Starting replay | The v7 suite reproduced its 20-profile merged baseline at 349/519, with 22 TP, 313 FP, 0 FN, 170 TN and 14 uncertain selections. The v6 suite reproduced all 22 profiles, including the dotenv-values result of 150/399, with 27 TP, 119 FP, 0 FN, 241 TN and four uncertain selected definitions. The Schema validation target reproduced its frozen Pathvalidate first result. The separate 9064e24 source tree matched all 37 frozen source hashes and reproduced the four reference profile report digests. |
| V8 first measurement and replay | The existing frozen first result was reproduced by `make evaluate-real-v8`; candidate data and labels were not changed. The 9064e24 profile and merged 5d72878 analyzer each selected 63 draft-affected, 59 draft-unaffected and three uncertain definitions. The one-hop baseline selected 63 affected, 56 unaffected and two uncertain definitions. No new false negatives occurred. |
| Per-case and group results | Case-qualified selections, all scores and evidence paths, TP/FP/FN/TN, uncertain outcomes, repository and production-only/paired aggregates are recorded in `datasets/real-v8/first-result.json`. The largest FP groups were 29 in classify-imports and 26 in Identify. |
| Failure modes | Ten v8 tests passed for input tampering, missing labels, invalid recommendation paths, first-result drift and determinism after reversing case and snapshot order. |
| Reversed replay | Seed 173 with reversed case and snapshot order reproduced the frozen result. Seed 7 standard order did as well. |
| Full suites | The v6 and v7 suites were rerun. All 22 v6 profiles and all 20 v7 profiles matched their pinned reports. |
| Merge gate | `make check` passed Ruff lint and formatting, mypy, pytest and the production web build. Pytest reported 3,092 passed, one Linux-only address-space test skipped on macOS, 89 warnings and 92% coverage. The warnings comprised 88 captured-source invalid-escape warnings and one Starlette TestClient deprecation. |

The fresh labels are source-based drafts; no independent review was performed.
The findings are specific to this selected sample. The 9064 and 5d728 analyzer
results were identical. The one-hop baseline's four fewer selections are all
in the paired Identify case, where it kept all four affected tests and
classified three additional false positives as true negatives. The next milestone investigates the two explicit filename-only CLI paths
with executable-shebang and uncertain relative-path controls.

## Identify filename-only dispatch

Started from clean merged `bc31bcd46c31cd6c32ebedbcc62a4d1210b48cbd`.
The original v8 replay reproduced 32/36 selected in Identify before any edit.
The two explicit filename-only tests each had a three-edge, score-30
conservative path in both revisions. The ordinary CLI path, the executable
env-shebang test and both uncertain relative-path controls were checked
individually. [Source audit, precision, recall and exact evidence](REAL_EVALUATION_V8.md#identify-filename-only-cli-dispatch)

| Check | Observed result |
| --- | --- |
| Red regressions | Before the analyzer edit, both filename-only rows remained selected even with source-visible inert vendor data. The Git-context tests also failed on the missing input support. A separate renamed-option and renamed-test regression failed before the option spelling and destination were derived from the parser. |
| Focused regressions | 105 passed, including mocked GitHub-to-worker analysis, local Git inventory, unchanged snapshot export, overrides, one-sided proof, an independent changed call, archive tampering and successor drift. One Starlette TestClient deprecation warning. |
| Original v8 | `make evaluate-real-v8` reproduced the first measurement byte for byte. Its SHA-256 is `306ac039229e9fe848294cf21345badb852d0742dbe2695d84e346c4e9a42165`. The archived CodeImpact entry point matches its original source pin and runs in a separate interpreter. Shared engine and environment pins are checked against the frozen manifest. |
| Candidate v8 | `make evaluate-real-v8-filename-dispatch` selected 30/36 in Identify and 123/129 overall. Exactly two draft false positives were removed. All 63 affected and three uncertain selections remained. Restoring the two rows and corresponding counts reproduced all four complete predecessor report hashes. |
| Determinism | Seed 23 in normal order and seed 173 with reversed cases and snapshot files produced byte-identical reports for each gate. The candidate report SHA-256 is `864a53534a81d128e6d5b4c88a38f8b93ebe5c80cf21ebab6d3fe27b61dff5f5`. Only the existing `stats.elapsed_ms` exclusion applies to analyzed reports. |
| V6 suite | All 22 pinned profiles passed. The final audit reproduced 150/399 selected, 27 TP, 119 FP, zero FN, 241 TN and four uncertain selections. |
| V7 suite | All 20 pinned profiles passed. The guarded-write result reproduced 349/519 selected, 22 TP, 313 FP, zero FN, 170 TN and 14 uncertain selections. Repeated invalid-escape warnings came from static parsing of captured Schema source. |
| Historical replay order | All 22 v6 and 20 v7 output files matched byte for byte between seed 23 and seed 173 with reversed case and snapshot-file order. |
| Schema validation | All three Pathvalidate methods reproduced 2 TP, 6 FP, 0 FN, 0 TN and one uncertain selection. Reversing the snapshot order also reproduced the frozen measurement. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the production web build. Pytest reported 3,119 passed, one Linux-only address-space test skipped on macOS, 89 warnings and 92% statement coverage. The warnings comprised 88 invalid-escape notices from parsing captured Schema source and one existing Starlette TestClient deprecation. |
| Frozen files | All 412 previously tracked files under `benchmarks/`, `corpus/` and `datasets/` matched the starting commit. The successor and its preservation record are separate files. |

The metrics use frozen source-drafted labels. Independent review is pending.
V8 now serves as regression data. Snapshot-only analysis retains both fallback
paths when the vendor module is missing. The Git-backed proof verifies the
excluded module by identity without expanding report or ingestion limits.

## Classify-imports cached descriptor audit

Starting from clean `main` at `f81d5aed69143d9db16aebabd262e16de13780c9`,
both existing v8 gates reproduced their pinned output before edits. The
candidate preserves all 45 Classify-imports recommendations, including the
15 draft-affected tests, 29 draft false positives and the uncertain subprocess
test. Classified precision remains 15/44 (34.09%) and recall 15/15. Across v8,
precision remains 63/120 (52.50%), recall 63/63 and all three uncertain tests
remain selected. The separate receipt verifies the complete report digests for
all four cases. Labels remain source drafts pending independent review.
[Trace, synthetic deltas and remaining errors](REAL_EVALUATION_V8.md#classify-imports-cached-descriptor-audit)

| Check | Observed result |
| --- | --- |
| Source and environment | Verified the frozen test and both production snapshots. The Git blob identities for `setup.cfg`, `tox.ini` and the CI workflow matched in both revisions. The package and CI dropped Python 3.7 in the same edit that introduced the eager lookup of `functools.cached_property`. |
| Red regressions | Merged main omitted `test_caption` with a fixture getter read, an opaque receiver factory and an opaque decorator. During refinement, a getter-independent literal rendering control caught over-selection. Additional controls caught an autouse getter read and a module passed to an opaque configurator. |
| Focused tests | 91 passed across the descriptor, historical descriptor binding, filename dispatch, v8, and preservation tests. These include checks for retained stronger evidence and rejection of a changed predecessor. |
| V6 and v7 | `make evaluate-real-v6-suite` verified 22 profiles. The final result was 150/399 selected (27 TP, 119 FP, 0 FN, 241 TN, four uncertain selected). `make evaluate-real-v7-suite` verified 20 profiles, ending at 349/519 selected (22 TP, 313 FP, 0 FN, 170 TN, 14 uncertain selected). Static parsing of Schema source produced the existing invalid-escape warnings. |
| Pathvalidate | `make evaluate-schema-validation` reproduced two TP, six FP, zero FN, zero TN and one uncertain selection for each of the three methods. |
| V8 replays | `make evaluate-real-v8`, `make evaluate-real-v8-filename-dispatch` and `make evaluate-real-v8-descriptor-fixtures` all passed. The historical Identify entry point is archived at its pinned SHA-256, `ca5802004db61ddc6f443d42ccfae92736bd843b33ba62bcc3ec8fa03c5b3a41`. |
| V8 determinism | Hash seed 23 in forward order and seed 173 with reversed cases and snapshot files produced identical bytes. Report SHA-256s are `306ac039229e9fe848294cf21345badb852d0742dbe2695d84e346c4e9a42165` (frozen), `864a53534a81d128e6d5b4c88a38f8b93ebe5c80cf21ebab6d3fe27b61dff5f5` (Identify) and `cb11228da66c7473a8e81ea0ed151b2f59913c5f39f93b2d16f924c89f478190` (descriptor). The eight synthetic getter-body variants also matched across seeds and reversed file order on both engines, comparing all 16 complete report digests with only `stats.elapsed_ms` excluded. Reversing Pathvalidate reproduced its first result. |
| Historical determinism | All 22 v6 and 20 v7 report files were byte-identical between seed 23 in forward order and seed 173 with reversed cases and snapshot files. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the production web build. Pytest reported 3,132 passed, one Linux-only address-space test skipped on macOS, 89 warnings and 92% coverage in 21m 47s. There were 88 invalid-escape warnings from captured Schema test source and one Starlette TestClient deprecation. |
| Frozen inputs | All 414 previously tracked files under `benchmarks/`, `corpus/` and `datasets/` matched the starting commit. The new measurement and preservation record have their own filenames. |

## Fresh cached-descriptor evaluation v9

The checkout started clean on merged `ff754f5127ce909e464ae7c0527d35b4f0efa6bd`. The dataset freezes four previously unused repositories, complete supported source in eight revisions, interpreter evidence, 65 head labels and the two engine manifests before the first measurement. Review consists of Codex source inspection. Independent review remains pending. [Measured outcomes and scope](REAL_EVALUATION_V9.md)

| Check | Observed result |
| --- | --- |
| Source and provenance | Reconstructed eight commit and recursive tree identities. Verified MIT license bytes at both revisions of all four repositories, along with every supported Python blob size, Git ID and SHA-256 hash. Interpreter declaration bytes matched their tree entries and were identical across each pair. |
| Focused tests | Eight passed. Covered changed frozen files and first measurement, missing labels, an invalid revision on an evidence path, and recomputed metric drift. The first run found a pytest import-path error in the new tests; the corrected tests use the existing repository-root fixture convention. |
| Fresh offline gate | Both pinned analyzers produced identical full stable reports in each case. Each had 1 TP, 16 FP, 0 FN, 39 TN and 9 uncertain selected. One hop had 1 TP, 22 FP, 0 FN, 33 TN and 9 uncertain unselected. |
| Determinism | `PYTHONHASHSEED=1 make evaluate-real-v9` and `PYTHONHASHSEED=73 .venv/bin/python -m scripts.evaluate_real_v9 --reverse` produced byte-identical JSON matching the first measurement. Reverse mode reverses case traversal and both snapshot file maps. The report digest excludes only `stats.elapsed_ms`. |
| Integrity | First-result SHA-256 is `aa5ffb6718bcf3cb8ba7cc0cac77f997a75d4e360ef43d8e43696127ff41cd27`. The source/label freeze is `e6a0fa0908e30aa02dab7a8874880a12b9a863a69fce8ad30201e8d4bc01d041`. All earlier tracked analyzer, corpus, dataset and benchmark bytes matched the starting commit. |
| Historical gates | All 77 Makefile evaluation targets passed locally. This includes the 34 existing CI evaluation commands, all 42 additional standalone v6/v7 replays and the new v9 gate. The suites verified 22 v6 and 20 v7 profiles. All three v8 receipts reproduced. |
| Offline operation | The v9 replay also passed with a Python audit hook rejecting DNS lookups, socket connections and datagram sends. It verified all four cases from the dataset after the temporary Git object stores had been moved outside the working copy. |
| Full merge gate | `make check` passed Ruff lint and formatting (216 files), strict mypy (120 source files), pytest and the production web build. Pytest reported 3,140 passed, one Linux-only address-space test skipped on macOS, 89 warnings and 92% coverage in 4,467.11 seconds. The warnings were 88 invalid-escape notices from frozen Schema source and one Starlette TestClient deprecation. |

## PyBotB cached-property registration audit

On December 4, 2026, `make evaluate-real-v9` reproduced the original first report from merged `5f5927b1d25153b0745651e29b34c58d310c5c34`. Two synthetic regressions initially failed because an unrelated peer-method consumer was selected on both renamed classes. A further positive control exposed a missed fixture setup read before the change to retain that evidence.

The 35 focused registration, descriptor, replay and preservation tests passed. A defaulted test argument with the fixture’s name stays unselected when pytest would skip setup. They include an edited getter read by an unchanged fixture consumer, observation of the class namespace, one-sided unknown initialization, an independent resolved call, isolated PyBotB source and test edits, and tampering with a retained path.

Separate processes used `PYTHONHASHSEED=1` in forward order and `PYTHONHASHSEED=73` with reversed case and snapshot file orders. Each pair produced byte-identical JSON. The historical report SHA-256 is `aa5ffb6718bcf3cb8ba7cc0cac77f997a75d4e360ef43d8e43696127ff41cd27`. The successor SHA-256 is `69b04d48d3e9e32fa6b5bf04077036282e0438d936fe41711180b563b6bb5f1c`. Its four full report digests match the historical analyzer. The 360-change source search found no eligible new positive. [Audit and source links](PYBOTB_REGISTRATION_REVIEW.md) · [Candidate evidence and outcomes](../datasets/real-v9-successors/cached-registration-v1.json)

All 78 local Make evaluation targets passed on the final candidate. This includes the original and successor v9 replays, v8 and its successors, Schema validation, both suites, every v6 and v7 standalone target, and the authored through v5 gates.

The final `make check` passed Ruff lint, formatting of 220 files, strict mypy on 121 source files, the complete pytest suite and the TypeScript/Vite production build. Pytest reported **3,154 passed, one skipped, 89 warnings and 92% coverage** in 3,684.37 seconds. The skip is the Linux-only address-space limit on macOS. The warnings comprise 88 invalid-escape notices in frozen Schema source and one Starlette TestClient deprecation. An earlier development run observed source-pin mismatches during edits and was interrupted. The final run used the finished source and receipts. Original corpus files, snapshots, labels and historical receipts have no tracked differences from the starting commit. `git diff --check` passed.

## PDM fixture-setup getter validation

On December 5, 2026, the checkout started clean at `a25aab22bd55a36c4ff16b8a789ea8d5bd020a53`. The original v9 and cached-registration replays reproduced their pinned reports before the fixture-first search. Their SHA-256s were `aa5ffb6718bcf3cb8ba7cc0cac77f997a75d4e360ef43d8e43696127ff41cd27` and `69b04d48d3e9e32fa6b5bf04077036282e0438d936fe41711180b563b6bb5f1c`. The analyzers at `d0b5182` and `a25aab2` and the one-hop selector were frozen for the fresh comparison.

| Check | Observed result |
| --- | --- |
| Source and labels | Verified both PDM commit objects, recursive trees, MIT licenses, complete supported source, interpreter metadata and the unchanged spans of all 18 labeled tests. The 388 base and 391 head discovery IDs reproduced. The source and draft-label freeze is `474aa6002a401ae18d918ac6ccaf90df3906b66a6d5b9f93378fbe565a255822`. Independent review is pending. |
| Fresh measurement | Each analyzer missed all six marked fixture consumers. On the 18 whole-change labels, each recorded 0 TP, 2 FP, 14 FN and 2 TN. One hop recorded 0 TP, 0 FP, 14 FN and 4 TN. The two analyzers selected identical IDs with identical evidence, recovering zero affected tests and adding zero unnecessary recommendations. Under the separate getter-specific labels, all three methods missed 11 affected tests and left three uncertain tests unselected. |
| Focused regressions | 15 passed in 15.13 seconds. Checks included snapshot, label and first-result tampering, an incorrect definition span, fixture consumption on the shared instance and evidence drift with constant selections. |
| Historical and fresh gates | All 78 existing Make evaluation targets passed, including the original v9, its registration successor, the v6 and v7 suites and their standalone targets. The new `make evaluate-fixture-getter-validation` also passed. All 563 previously tracked files under `src/`, `benchmarks/`, `corpus/` and `datasets/` matched the starting commit. |
| Determinism | Hash seed 1 in forward order and seed 73 in reverse order reproduced the first PDM receipt byte-for-byte, SHA-256 `ae5ca1bd4268b563fde00fd86ae52db9229d2ed946b7e6ae3fe0e25aeadcf0b2`. Every recommendation path was validated on the full snapshots. Each engine's full stable report hashed to `13ab810f55321b6376bf82664f0a15df7c5cf1bc0406a62dd8022c7486556305` after excluding only `stats.elapsed_ms`. Both historical v9 reports also matched byte-for-byte between those runs. |
| Offline operation | With all temporary search repositories moved outside the workspace, replay reproduced the first result for all three methods under a Python audit hook rejecting socket operations. |
| Full merge gate | `make check` passed Ruff lint and formatting (222 files), strict mypy (121 source files) and the TypeScript/Vite production build. Pytest reported **3,160 passed, one skipped, 89 warnings and 92% coverage** in 3,685.53 seconds. The skip covers Linux-only address-space enforcement on macOS. There were 88 invalid-escape warnings from frozen Schema test source and one Starlette TestClient deprecation. `git diff --check` passed. |

The PDM commit includes CLI changes and some tests also read the getter in their bodies. The six tests establish a fixture setup read under the captured default project factory. Recall for an otherwise unrelated consumer receiving a getter-warmed object directly from the fixture remains unmeasured. [Protocol, controls and per-test results](FIXTURE_GETTER_VALIDATION.md)

## Literal pytest fixture marks through a registered plugin

The working tree started clean on merged `f7d63a4d2d1504e0341e832164959c02b7d37303`. Before analyzer edits, `make evaluate-fixture-getter-validation` reproduced the original PDM result. Each frozen analyzer selected two of the 18 labeled definitions and missed all six marked consumers. The one-hop baseline selected none of the 18.

| Check | Observed result |
| --- | --- |
| Red regressions | Five synthetic tests initially failed on the missing fixture edges. They included the renamed plugin, both one-sided registrations, a complete recommendation path, an unresolved getter, and two literal marks on a test. Further negative controls exposed false edges through ambiguous registration and namespace writes. |
| Focused regressions | 86 passed in the development run. Release review reproduced two false plugin edges when a class decorator could install a nearer fixture. Those tests passed after tightening the decorator check, including a decorator named `dataclass` imported from a local module. The release-focused run passed 82 tests and reproduced the PDM edges. Coverage includes ancestor and sibling scopes, competing and aliased fixtures, dynamic registrations, pytest shadowing, opaque collection effects, exact revision ranges, recommendations requiring a full path and historical source preservation. |
| Frozen and candidate PDM gates | The source-label freeze and original receipt reproduced with the archived indexes. The candidate added 53 typed fixture edges, all supported in both revisions. Six edges target `venv_backends`. Across the full head there were zero added, removed or rerouted recommendations and zero score changes. On whole-change labels there are still 0 TP, 2 FP, 14 FN and 2 TN. Three getter-specific uncertainties remain unselected. |
| Determinism | Separate processes used seed 1 in forward order and seed 73 with both snapshot maps reversed. Each output matched its receipt byte-for-byte. Original SHA-256 `ae5ca1bd4268b563fde00fd86ae52db9229d2ed946b7e6ae3fe0e25aeadcf0b2`. The release successor SHA-256 is `3835c228af6d24830c7900b860ce5608868808070c04ccdfb3d32fa0dd265c40`. The candidate's full graph digest is `23d9befed527925612beca50dabdcd644c16c8de1cc8112f1eca1965a571eedf`, excluding only `stats.elapsed_ms` from the report. |
| Live candidate on historical snapshots | Independently ran the current analyzer on all four v8 and all four v9 source pairs. Validated every recommendation and matched the full stable graph digest of every v8 descriptor and v9 registration report. |
| Pinned evaluation gates | All 80 Make evaluation commands exited zero before release review, including both suites and every standalone replay. After tightening the class decorator check, all 38 CI evaluation targets and the local pilot gate passed again. All 42 suite reports matched the preceding release byte for byte. All 450 previously tracked files under `benchmarks/`, `datasets/` and `corpus/` match the starting commit. |
| Browser tests | All 290 desktop and mobile Playwright tests passed with four workers. |
| Full merge gate | After the class decorator check was tightened, `make check` passed Ruff lint and formatting (227 files), strict mypy (122 source files), pytest and the TypeScript/Vite production build. Pytest reported **3,220 passed, one skipped, 89 warnings and 92% coverage** in 1,419.21 seconds. The skip is Linux-only address-space enforcement on macOS. There were 88 invalid-escape warnings from frozen Schema source and one Starlette TestClient deprecation. `git diff --check` passed. |

The directly requested fixture is now visible in the graph. The missing dependency lies inside setup, where the receiver comes from a second fixture and the configuration is read through a cached descriptor. The validation uses source drafts with independent review pending. [Source lines, remaining misses and exact successor evidence](FIXTURE_GETTER_VALIDATION.md#literal-plugin-fixture-marks)

## Fixture-supplied receivers and cached getter reads

Reference `ff5baacdb7da40458d28438fc5c2a88411960854` reproduced both existing PDM receipts before implementation. The positive synthetic test and its two one-revision variants failed because the graph contained the marked fixture request but lacked the getter read. A separate failing control exposed a competing plugin module on pytest’s prepended import path. The final proof checks both the plugin and model import roots.

| Measurement | Observed result |
| --- | --- |
| Synthetic control | Two both-revision graph edges added. `prepare → tin` records fixture injection at line 9. `prepare → Swatch.shade` records the cold read at line 10. One added recommendation, `test_canvas`, score 70. Zero removals or reroutes. |
| Frozen PDM | Zero edge, score, evidence or recommendation changes. All six marked tests still lack a witness to the edited getter. The full stable report SHA-256 is `23d9befed527925612beca50dabdcd644c16c8de1cc8112f1eca1965a571eedf`. The 18 source-draft labels yield 0 TP, 2 FP, 14 FN and 2 TN. The three getter-specific uncertain tests remain unselected. |
| Historical inputs | All 452 previously tracked files under `benchmarks/`, `corpus/` and `datasets/` match the starting commit. The archived fixture-mark analyzer matches its original source pin `24bf2233b7d7d3b29574c81134be55ef4d3b9e8bc48258ffd91c109f52264ec0`. |
| Pinned evaluation gates | All 81 Make evaluation targets passed, including the 39 configured in CI, both batched suites, every standalone replay and the new receiver gate. |
| Full merge gate | `make check` passed Ruff lint and formatting (231 files), strict mypy (123 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,241 passed, one skipped, 89 warnings and 92% coverage in 3,781.09 seconds. The skip covers Linux-only address-space enforcement on macOS. Frozen Schema source generated 88 invalid-escape warnings. Starlette TestClient generated one deprecation warning. `git diff --check` passed. |
| Focused regressions | 82 passed, including one-sided and disjoint revision evidence, provider shadowing, descriptor mutation, cold/warm receivers, direct test edits, receipt tampering and historical source preservation. |
| Deterministic replay | Three receipts each reproduced byte-for-byte with hash seed 1 and forward order, then seed 73 and both input maps reversed. The new serialized receipt SHA-256 is `5bab8ebe91cccaa2a2491632e71d45d7a73db6a10598540da5c2348d21f7d443`. |
| Live historical comparison | The current analyzer reproduced all four v8 descriptor and all four v9 registration full-report digests, excluding only `stats.elapsed_ms`. Each recommendation’s typed edges and revision ranges passed validation. |

The PDM source trace distinguishes the default factory, the installed entry-point boundary and CLI registration. The separately pinned successor records exact predecessor and candidate graph digests, synthetic changes, both retained slice witnesses and every remaining missed ID. Independent label review remains pending. [Receiver audit](FIXTURE_GETTER_VALIDATION.md#fixture-supplied-receivers) · [Successor receipt](../datasets/fixture-getter-successors/fixture-receivers-v1.json)

## Fresh validation search for fixture-supplied receivers

The search started from clean merged main at `63025d96f363117729d49c73f2f6b7c20e07cc2d`. The original PDM, fixture-mark and receiver gates passed before source inspection. The protocol fixed 16 projects, two cutoff dates, site ordering, getter-history bounds, a bypass requirement and labeling rules. The analyzer and scoring stayed frozen.

| Check | Observed result |
| --- | --- |
| Fresh source screen | 32 pinned trees, 2,441 Python file occurrences, 406 fixture definitions, 172 cached getter definitions, 40 explicit mark call sites. Zero parameter/alias getter candidates. The broader check found one unrelated `os.sep` spelling match. Zero eligible changes. |
| First-parent history | Hatch’s getter file had 55 visited first-parent commits. Its earliest appearance added the file. There was no body-change pair with the retained cached descriptor. |
| Determinism | Two independent scans at seeds 1 and 73 matched every pinned tree record, including license and source hashes. The second run reversed repository, cutoff and file order. |
| Full merge gate | `make check` passed Ruff lint and formatting (233 files), strict mypy (123 source files), pytest, TypeScript and the Vite production build. Pytest reported 3,246 passed, one skipped, 89 warnings and 92% coverage in 3,842.69 seconds. The Linux-only address-space test skips on macOS. There were 88 invalid-escape warnings from frozen Schema source and one Starlette TestClient deprecation. |
| Focused regressions | 86 passed. Search-specific checks cover fixture aliases, receiver identity versus spelling, real first-parent selection, docstring-only edits, corrupt and missing blobs, parse limits and the empty denominator. |
| Historical fixture gates | `make evaluate-fixture-getter-validation`, `make evaluate-fixture-marks` and `make evaluate-fixture-receivers` passed. All three serialized outputs matched their existing receipts byte-for-byte at seed 1 and at seed 73 with reversed snapshot maps. PDM still misses all six marked consumers. The one score-70 synthetic recommendation remains in the authored stratum. |

The fresh sample has no scored tests or frozen labels. Precision, recall, false positives, uncertainty and same-revision path comparisons for the two engines and one hop are unmeasured. The source screen had one author and no independent review. [Source findings and next accuracy step](FIXTURE_GETTER_VALIDATION.md#fresh-search-for-a-source-constructed-receiver) · [Per-repository pins and exclusions](../datasets/fixture-receiver-validation/search.json)

## PDM command-registration audit

At CodeImpact `a947ebc814e9b76c3b4584e1d4c8e9ad90da0bc7`, all three fixture gates reproduced their frozen outcomes. The six marked tests still lack getter witnesses. The companion CLI audit proved zero new paths to the edited registration method. The whole-change slice remains at 0 TP, 2 FP, 14 FN and 2 TN, with no uncertain labels. The getter-only endpoint has 11 FN and three unselected uncertain labels. Historical measurements and source labels remain intact. [Per-test IDs, conditional dispatch and exclusions](PDM_COMMAND_REGISTRATION.md)

| Check | Observed result |
| --- | --- |
| Focused tests | 92 passed in 35.72 seconds across the PDM audit, fixture validation, mark and receiver tests. Five audit regressions cover both captured revisions and the synthetic dispatch controls. |
| Authored evaluation | `make evaluate` reproduced 25 cases, 25 TP, 0 FP, 0 FN, 32 TN and two unclassified selections. |
| Fixture getter validation | `make evaluate-fixture-getter-validation` passed. Both pinned engines retained their two draft false positives. One hop selected zero of the 18 labeled tests. |
| Fixture marks | `make evaluate-fixture-marks` passed. The historical 53 typed edges changed zero recommendations. |
| Fixture receivers | `make evaluate-fixture-receivers` passed. PDM retained 211/391 selections and its stable report digest. The historical synthetic case has two additional edges and one recovery. |
| Determinism | Each of the three replay results serialized byte-for-byte to its respective receipt with hash seed 1 and forward file order, and again with seed 73 and reversed file order. The two cross-checks (seed 1 reversed and seed 73 forward) also passed for every receipt. |
| Full merge gate | A fresh `make check` passed after a desktop restart interrupted the first run. Ruff lint and formatting passed (234 files), mypy passed (123 source files), and the TypeScript/Vite build passed. Pytest reported 3,251 passed, one platform skip, 89 warnings and 92% coverage in 3,731.87 seconds. The skip covers Linux address-space enforcement. Warnings comprised 88 invalid-escape warnings from frozen Schema source and one Starlette TestClient deprecation. |

## Fixed-budget ranking benchmark v1

The engine at `bcdb6f806cf4d36fed02989f134343e3865efba3` scored three previously unused repositories. The selection protocol, complete supported snapshots, draft labels, settings and engine hashes were frozen before the first recommendation run. Each of the 58 discovered head definitions has a source rationale. Five directly edited tests were selected and reported separately. The shared unchanged universe has 38 affected, 13 unaffected and two uncertain definitions. Independent review is pending. [Selection, measurements and coverage limits](FIXED_BUDGET_RANKING.md)

| Check | Observed result |
| --- | --- |
| Focused regressions | 10 passed. Coverage includes stable-ID ties, short lists, uncertain picks, undefined ratios, mixed and single-revision evidence, fallback displacement, separate per-change budgets, source/edit validation, tampered inputs and unexpected ranking drift. |
| New offline gate | `make evaluate-fixed-budget` passed. All 45 recommendation witnesses validated. At K=10, combined selected 19 affected and three unnecessary, missed 19 affected, and left eight slots unused. Resolved-only selected nine affected and one unnecessary. Conservative-only selected ten affected and five unnecessary. No uncertain test entered these budgets. |
| Determinism | Seeds 1 and 73, each in forward and reversed case/file order, reproduced the first measurement byte-for-byte (SHA-256 `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3`). Full analyzer report digests exclude only the recorded elapsed time. |
| Authored evaluation | `make evaluate` passed all 25 cases with 25 TP, 0 FP, 0 FN, 32 TN and two unclassified selections. |
| Fixture getter validation | `make evaluate-fixture-getter-validation` passed. Both pinned PDM engines reproduced 0 TP, 2 FP, 14 FN and 2 TN. |
| Fixture marks | `make evaluate-fixture-marks` passed. Its historical 53 typed fixture edges produced zero recommendation changes. |
| Fixture receivers | `make evaluate-fixture-receivers` passed. PDM reproduced zero edge and recommendation changes; the authored control reproduced two added edges and one recommendation. |
| Full merge gate | `make check` passed Ruff lint and formatting (236 files), mypy (123 source files), pytest, TypeScript and the Vite build. Pytest reported 3,261 passed, one Linux-only address-space skip, 89 warnings and 92% coverage in 3,556.17 seconds. The warnings comprised 88 invalid escapes in frozen Schema source and one Starlette TestClient deprecation. |

## Pyproject-hooks child-process audit — December 6, 2026

Started on clean merged main at `28230ca1d60701b64d65b8178f8c19271c8fed62` and ran the original fixed-budget gate before the audit. Both captured revisions identify the default runner, logical resource and literal hook. The external context entry and installed resource identity leave the link from the test to the changed child `main` unproved. The nonforwarding mock keeps its score-50 test-module evidence. No analyzer or ranking change was warranted. Source labels remain drafts. [Revision ranges, mock control and exact case results](FIXED_BUDGET_RANKING.md#child-process-audit-of-the-wheel-requirements-fallback)

| Check | Observed result |
| --- | --- |
| Focused | All 16 tests passed across `tests/test_backend_hook_boundary.py` and `tests/test_fixed_budget.py`. The new cases check both captured dispatchers and four synthetic runner/script/hook boundaries with an independently resolved same-revision positive control. |
| `make evaluate` | All authored discrepancies matched. 25 TP, 0 FP, 0 FN, 32 TN, two unclassified selections. |
| `make evaluate-fixture-getter-validation` | Both analyzer profiles reproduced 0 TP, 2 FP, 14 FN, 2 TN. The one-hop baseline reproduced 0 TP, 0 FP, 14 FN, 4 TN. |
| `make evaluate-fixture-marks` | 53 historical fixture edges, zero recommendation delta. |
| `make evaluate-fixture-receivers` | Zero PDM edge or recommendation delta. The authored receiver control reproduced two additional edges and one recommendation. |
| `make evaluate-fixed-budget` and determinism | Passed. Seeds 1 and 73 in forward and reversed input order each reproduced the entire first-result file byte-for-byte, SHA-256 `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3`. Pooled combined recall at 1, 3, 5 and 10 picks per change remains 2/38, 6/38, 10/38 and 19/38. No IDs, evidence or scores moved. |
| `make check` | Passed on macOS with Python 3.12.0. Ruff, formatting, strict mypy and the TypeScript/Vite build passed. Pytest recorded 3,267 passes, one skip, 89 warnings and 92% coverage in 3,596.78 seconds. The warnings came from captured Schema source escapes and Starlette's HTTPX test client. The final focused regressions and their formatting and lint checks also passed independently. |

## Fresh subprocess search — December 6, 2026

Started on clean merged main at `870e59e1f0b319d387e5101882b33b1b6c03e215`. The original fixed-budget gate ran first. Codex screened eight repositories, then four separately predeclared reserve repositories. Across four 120-pair histories, 181 pairs changed traced files. At 132 heads the discovery count exceeded the predeclared 150-label budget; 49 others contained duplicate IDs. The other 299 pairs had no edit in the traced files. The 12 pinned cutoffs and 39 source ranges are in the search ledger. No candidate ranking was inspected. No case was admitted, so there are no new draft labels, independent reviews or accuracy denominators. [Search findings and two-revision launch trace](SUBPROCESS_VALIDATION.md)

| Check | Observed result |
| --- | --- |
| Focused tests | 19 passed across `test_subprocess_search.py`, `test_backend_hook_boundary.py` and `test_fixed_budget.py`. The search regressions cover the 150/151 boundary, duplicate IDs, ordering, absent measurement and tampered source or ledger. |
| Offline source replay | All 12 root trees, 39 cited ranges and 480 revision-pair decisions verified against local bare Git objects. Seeds 1 and 73 with forward and reversed file/blob order reproduced the ledger; the four verifier summaries were byte-identical. |
| `make evaluate-fixed-budget` | The original three-repository report reproduced byte-for-byte in all four seed/order runs, SHA-256 `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3`. Combined recall at 1/3/5/10 remained 2/38, 6/38, 10/38 and 19/38. These are historical scores. |
| `make evaluate` | All authored discrepancies matched, with 25 TP, 0 FP, 0 FN, 32 TN and two unclassified selections. |
| `make evaluate-fixture-getter-validation` | The two analyzer profiles reproduced 0 TP, 2 FP, 14 FN, 2 TN. The one-hop baseline reproduced 0 TP, 0 FP, 14 FN, 4 TN. |
| `make evaluate-fixture-marks` | Reproduced 53 fixture edges and zero recommendation delta. |
| `make evaluate-fixture-receivers` | Zero PDM edge or recommendation delta; the authored control reproduced two extra edges and one recommendation. |
| `make check` | Final full run passed on macOS, Python 3.12.0. Ruff checked 239 formatted files, strict mypy passed for 123 source files, and the TypeScript/Vite build passed. Pytest recorded 3,270 passes, one Linux-only skip, 89 warnings and 92% coverage in 3,681.61 seconds. The first run collected the synthetic test before its ledger-pin update and failed that test. The focused rerun and the full rerun used matching final files. |

## Seed-isort-config fixed-budget audit

The audit started on clean merged main at `fc0aa8e001cece6619f397750c8e49fd355f51d2` and reproduced the original benchmark before isolating the edits. The conditional new-file route is clear in both revisions. The filesystem state after external calls remains unproved. The first pick stays `test_exclude` at 90, and the existing-settings control stays fourth at 90. All 36 case/budget/ranking cells retain their exact picks and missed IDs. The two alternative module witnesses are preserved. Source labels remain drafts pending independent review. [Source ranges, controls and budget-by-budget results](ISORT_BUDGET_AUDIT.md)

| Check | Observed result |
| --- | --- |
| Focused source and ranking regressions | 13 passed. Both temporary-directory setups, both external Git calls, the intervening classifier and the three isolated evidence paths were checked against the pinned sources. |
| `make evaluate` | 25 TP, 0 FP, 0 FN, 32 TN and two unclassified picks. All recorded discrepancies matched. |
| `make evaluate-fixture-getter-validation` | Both analyzer profiles reproduced 0 TP, 2 FP, 14 FN and 2 TN. The changed-module baseline reproduced 0 TP, 0 FP, 14 FN and 4 TN. |
| `make evaluate-fixture-marks` | 53 fixture edges and zero recommendation changes. |
| `make evaluate-fixture-receivers` | Zero PDM edge or recommendation changes. The authored control gained two edges and one recommendation as pinned. |
| `make evaluate-fixed-budget` | All three case reports, labels, historical witnesses and rankings reproduced. File SHA-256 `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3`. |
| `make evaluate-fixed-budget-isort-audit` | Both tests reproduced the resolved call at 90 for the rewrite alone, the production-module witness at 40 for the initializers alone and the test-module witness at 50 for the test-file changes alone. Report SHA-256 `1a8dcdc8a1ddd7d7a2242d939d3f137a32e22b8a145bd411ea39c861a2f832eb`. |
| Determinism | Hash seeds 1 and 73, each with forward and reversed input order, produced byte-identical historical and audit reports. |
| `make check` | Passed. Ruff lint and formatting (241 files), strict mypy (123 source files), pytest and the TypeScript/Vite build passed. Pytest recorded 3,273 passed, one Linux-only skip, 89 warnings and 92% coverage in 3,652.01 seconds. The warnings came from captured Schema escape sequences and the Starlette HTTPX test client. |

## Controlled fixed-budget settings store

Started on clean merged main at `aef41f9216b983752548964e3d77315d696829fb`. Both historical budget replays passed before editing. The source and two draft labels were frozen before measurement, and the original picks were recorded before changing the analyzer. Three regressions initially failed for the bypass and the two independent module witnesses. The successor retains all six authored graph edges and the existing-file test's score-82 witness in both revisions. Its first pick recovers the sole authored positive. The three real-repository reports preserve every original ranking and stable digest. [Exact picks and misses](FIXED_BUDGET_RANKING.md#controlled-settings-file-creation-and-rewrite)

| Check | Observed result |
| --- | --- |
| Focused source, ranking, audit and preservation tests | 27 passed. Controls include renamed modules and keys, unknown or mutated state, repeated calls, setup hooks, an intervening callee side effect, a one-revision guard change and independently edited modules. |
| `make evaluate` | 25 TP, 0 FP, 0 FN, 32 TN and two unclassified selections. |
| `make evaluate-fixture-getter-validation` | Both analyzer profiles reproduced 0 TP, 2 FP, 14 FN and 2 TN. The changed-module baseline reproduced 0 TP, 0 FP, 14 FN and 4 TN. |
| `make evaluate-fixture-marks` | 53 fixture edges and zero recommendation delta. |
| `make evaluate-fixture-receivers` | Zero PDM edge or recommendation delta. The authored receiver control reproduced two additional edges and one recommendation. |
| Historical budget replays | Both passed. Original benchmark SHA-256 `7058bb9430e1c721fbc924e2f617fc1c0d3039c9b148b856cb63ce919a82c7b3`; isort audit `1a8dcdc8a1ddd7d7a2242d939d3f137a32e22b8a145bd411ea39c861a2f832eb`. |
| `make evaluate-settings-budget` | Reproduced the frozen predecessor and the separately pinned successor. One unnecessary authored selection was removed. At K=3/5/10 the sole affected ID stays selected. |
| Determinism | Seeds 1 and 73 with forward and reversed snapshot order produced byte-identical output for all three budget replays. The authored comparison report SHA-256 is `8321e464b1d42d40dc6cc028cb033344aa00b8c23ad24010397c1804ac67e48e`. |
| `make check` | Passed. Ruff lint and formatting (245 files), strict mypy (124 source files), and the TypeScript/Vite build passed. Pytest recorded 3,286 passes, one Linux-only skip, 89 warnings and 92% coverage in 3,639.14 seconds. Warnings came from captured Schema string escapes and the Starlette HTTPX test client. |

## Fresh branch-sensitive fixed-budget replay — December 7, 2026

The starting tree was clean at `2faa8532320266c0023bb54549ddd2d2ca0dba7b`. Before candidate measurement, the settings budget, original fixed-budget and isort audit gates reproduced their retained outputs. The python-decouple source pair, search ledger, engine settings and 46 source labels were frozen before ranking. Independent review is pending. The analyzer, scoring and historical receipts are unchanged. [Source evidence and exact rankings](BRANCH_RANKING.md)

| Check | Observed result |
| --- | --- |
| Fresh replay | `make evaluate-branch-ranking` passed. Both engines selected the same 12 unchanged affected tests through score-50 module evidence and the same directly edited test at 90. Among 45 unchanged definitions, 33 unaffected tests stayed unselected and there were zero uncertain labels. There were no displacements. |
| Independent paths | Production-only analysis selected zero tests. Test-only analysis reproduced all 13 witnesses. The score-50 K=1 pick was `test_env_bool_false`; `test_env_support_space` was tenth. The proposed mapping bypass did not match the source shape in either revision. |
| Determinism | Fresh replay under seeds 11 and 73, each with original and reversed snapshot-file order, produced the same first-result SHA-256, `09722c5534bf8f207fb2c7fe84c0ce011341c7e94cd64b29bf5cbb77dd39ae03`. The report digest excludes only elapsed time. All three historical budget and all three fixture gates also produced identical results under all four seed/order combinations. |
| Focused regressions | 27 passed, including input, label and receipt tampering, independent witnesses, exact budget misses and the authored and historical controls. An initial test collection error was corrected by loading the replay script using the repository’s pytest fixture pattern. |
| Authored evaluation and fixture gates | `make evaluate` matched all recorded discrepancies across 25 authored cases. All three fixture targets passed. PDM kept 0 TP, 2 FP, 14 FN and 2 TN. The receiver control kept its two new edges and one recovered synthetic recommendation. |
| Historical rankings | All three fixed-budget targets passed again. The original, isort audit and settings reports retained SHA-256 prefixes `7058bb9430e1`, `1a8dcdc8a1dd` and `8321e464b1d4`. The real ambiguous isort case still ranks `test_exclude` first. The authored successor still ranks `test_rewrite` first. |
| Full merge gate | `make check` passed Ruff lint and formatting (247 files), strict mypy (124 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,290 passed, one platform skip, 89 warnings and 92% statement coverage in 3,957.93 seconds. Of the warnings, 88 were invalid escape sequences from captured Schema source and one was the Starlette test-client deprecation. |

## Python-decouple patched-stream audit — December 7, 2026

The initial checkout matched merged `main` at `52ecc05ed982ecdfe92c3e5fe368ee48178ddc33`. The branch ranking replay reproduced the frozen first-result SHA-256, `09722c5534bf8f207fb2c7fe84c0ce011341c7e94cd64b29bf5cbb77dd39ae03`, before the audit. Neither captured tox environment establishes the implementation of the external patch context used to install the stream. The audit leaves both engines, scores, labels and receipts unchanged. Independent review of the labels remains pending. [Source trace, all picks and misses, and authored controls](BRANCH_RANKING.md#can-the-production-only-edit-reach-the-space-assertion)

| Check | Observed result |
| --- | --- |
| Focused tests | 45 passed across the new audit, branch ranking, pytest fixtures and settings budget. The seven new regressions cover each captured revision, retained class-call and module evidence, and four authored variants. None of the authored variants counts toward real-repository recall. |
| Full pair and isolated edits | Production-only produced zero selections and zero recoveries. On the full pair both engines retained 12 unchanged module witnesses and one direct test. K=1,3,5,10 recovered 1,3,5,10 of the same 12 unchanged draft-affected definitions, respectively, with zero uncertain picks. The test-only projection reproduced every witness. |
| Ranking replay and determinism | All four make targets passed: fixed-budget, fixed-budget-isort-audit, settings-budget and branch-ranking. Seeds 11 and 73, each with forward and reversed snapshot-file order, reproduced identical bytes for each report. SHA-256 prefixes in that order were `7058bb9430e1`, `1a8dcdc8a1dd`, `8321e464b1d4` and `09722c5534bf`. |
| Authored and fixture gates | `make evaluate` passed with 25 TP, 32 TN, zero FP/FN and two unclassified selections. Fixture getter validation, fixture marks and fixture receivers passed. PDM kept 0 TP, 2 FP, 14 FN and 2 TN. The separate synthetic receiver control retained its two added edges and one recommendation. |
| Full merge gate | `make check` passed Ruff lint and formatting (248 files), strict mypy (124 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,297 passed, one Linux-only address-space skip, 89 warnings and 92% coverage in 3,863.03 seconds. The warnings comprised 88 invalid escapes from captured Schema source and one Starlette test-client deprecation. |

## Authored fixture-stream budget — December 7, 2026

Work began on clean merged `main` at `2b571d89ff84f1b503de710bb29e69b71086191c`. The python-decouple branch-ranking gate reproduced its first result before any edit. The authored source pair and labels were frozen before the old engine’s measurement. Its empty ranking was preserved before implementing the resolver. [Source, scope, evidence and exact picks](BRANCH_RANKING.md#authored-direct-stream-to-constructor-benchmark)

| Check | Observed result |
| --- | --- |
| Original and successor | At K=1,3,5,10 the original made no picks and missed `test_records.py::test_quoted`. The successor picked only that test, with score 70 and both-revision fixture and call evidence. It missed no affected test, left 0,2,4,9 slots unused respectively, and left both unaffected controls and one uncertain control unselected. All 15 original edges survived; two edges were added. |
| Regressions | The positive and two revision-isolation tests failed before implementation. A separate regression caught a spurious witness for an edit confined to an untaken else arm. After checking the edit itself, all 14 stream regressions passed, including renamed bindings, shared fixtures, direct edits and independent module evidence. The focused run passed 62 tests. |
| Historical and real-repository accuracy | All four predecessor ranking gates passed. The original python-decouple report remained `09722c5534bf8f207fb2c7fe84c0ce011341c7e94cd64b29bf5cbb77dd39ae03`. The working engine also reproduced its full pair and both isolated projections. Zero real recommendations gained, lost, rescored or rerouted. |
| Authored and fixture gates | `make evaluate` passed with 25 TP, 32 TN, zero FP/FN and two unclassified selections. All three fixture gates passed. The PDM slice kept 0 TP, 2 FP, 14 FN, 2 TN and no uncertain selections. The earlier synthetic receiver control kept its two added edges and one recommendation. |
| Determinism | Seeds 11 and 73, each with original and reversed snapshot-file order, reproduced identical output for all five ranking and all three fixture gates. The new combined replay SHA-256 was `419771bf24e5db212bc0eef60f291387d080408487a4272a9eee145091a524e6`. Analyzer report digests exclude only elapsed time. |
| Full merge gate | `make check` passed Ruff lint and formatting (252 files), strict mypy (125 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,311 passed, one Linux-only address-space skip, 89 warnings and 92% coverage in 3,640.44 seconds. The warnings comprised 88 invalid escapes from captured Schema source and one Starlette test-client deprecation. |

## Fresh fixture-stream source search — December 7, 2026

The checkout matched merged main `fe41ed575b40658564ebb97a3e0b6579d7aa26ea`. The search covered 391 first-parent pairs across five previously unused repositories. The sixth repository resolved to pytest-dev/iniconfig, already represented in v8. Its 72 pairs are recorded separately. All candidate inspection used Git objects as data. No qualifying fixture-to-stream-to-edited-parser pair was found, so fresh picks, misses, uncertainty, precision, recall and companion-edit effects are unmeasured at all four budgets. Independent label review did not occur. [Protocol, exclusions, pinned sources and offline verification](../datasets/real-fixture-stream-v1/README.md)

| Check | Observed result |
| --- | --- |
| Starting replay | `make evaluate-fixture-stream-budget` reproduced the authored predecessor miss and the successor's score-70 `test_records.py::test_quoted` at 1, 3, 5 and 10 slots. The combined report SHA-256 was `419771bf24e5db212bc0eef60f291387d080408487a4272a9eee145091a524e6`. |
| Focused regressions | 25 passed, covering search integrity, source identity, custom-reader leads and existing stream ranking and ambiguity controls. |
| Authored evaluation and fixture gates | `make evaluate` recorded 25 TP, 32 TN, zero FP/FN and two unclassified selections. Getter validation, fixture marks and fixture receivers passed. The PDM slice retained 0 TP, 2 FP, 14 FN and 2 TN. |
| Ranking replays | All five passed. Fixed-budget, isort-audit, settings, branch-ranking and fixture-stream report SHA-256 prefixes were `7058bb9430e1`, `1a8dcdc8a1dd`, `8321e464b1d4`, `09722c5534bf` and `419771bf24e5`. The real python-decouple full pair and its two projections reproduced the pinned digest. |
| Historical determinism | The three fixture and five ranking gates reproduced identical canonical result objects in all four combinations of hash seeds 11 and 73 and forward/reversed snapshot-file order. |
| Fresh search determinism | The local bare-mirror replay reconstructed all 463 pairs, including the 72 historical controls, for each seed and input order. Every full-file and cited-range hash matched. All four summaries had SHA-256 `c45e310cd044598c851f323f7faf0e35821ed41367751ce9d65071d9c9d2af89`. |
| Full merge gate | `make check` passed Ruff lint and formatting (254 files), strict mypy (125 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,315 passed, one Linux-only address-space skip, 89 warnings and 92% statement coverage in 3,720.42 seconds. The warnings comprised 88 captured-source invalid escapes and one Starlette test-client deprecation. |

## Literal parser-input ranking — December 7, 2026

Started on clean merged main `eb8541b38f0ee14711ee3c189c48e7c42cc30835`. Draft labels, projection boundaries, raw Git inputs and engine hashes were frozen before the first analysis. Independent review is pending. Complete MIT-licensed captures account for 87 → 88 discovered python-bibtexparser definitions and 23 → 23 in the historical iniconfig control. Both full changes, all three production operations and both companion-only edits replay offline. [Source review](LITERAL_PARSER_RANKING.md) · [Exact picks, misses and uncertainty](../datasets/literal-parser-ranking-v1/BUDGETS.md)

| Check | Observed result |
| --- | --- |
| New gate | `make evaluate-literal-parser-ranking` passed. The first result SHA-256 is `d755f0e66ef3ee5a4b9b9a30a0f050011d69e9fccccfc25fca6cd72b0bf4675f`. Each retained path was checked against the indexes for its projected base and head. |
| Budget outcomes | Python-bibtexparser K=10 classified precision was 10/10 on the full pair and regex projection, 9/10 on the raw-entry projection and 0/7 on the companion projection. The companion has no unchanged affected definition. For iniconfig at K=10 the full, delimiter and companion picks recovered 3/12, 5/12 and 0/1 affected definitions respectively. |
| Focused regressions | Five passed, covering the source-backed positive and bypass, isolated edit reconstruction, exact evidence, empty recall denominator, tampered pins and missing controls. |
| Authored and historical gates | `make evaluate` passed. All three fixture gates and all five existing ranking gates passed. The fixed-budget, isort, settings, branch and stream reports reproduced SHA-256 prefixes `7058bb9430e1`, `1a8dcdc8a1dd`, `8321e464b1d4`, `09722c5534bf` and `419771bf24e5`. |
| Determinism | Seeds 11 and 73 with both forward and reversed snapshot maps each reproduced the complete first result. Stable analyzer report digests omit only elapsed time. |
| Full merge gate | `make check` passed Ruff lint and formatting (256 files), strict mypy (125 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,320 passed, one Linux-only address-space skip, 89 warnings and 92% statement coverage in 3,651.00 seconds. Warnings comprised 88 invalid escapes in captured Schema source and one Starlette test-client deprecation. |

## Python-bibtexparser fresh receiver audit — December 7, 2026

Started on clean merged main at `44343949bf109914e87662e835054cb7a1b7eb86`. The initial `make evaluate-literal-parser-ranking` reproduced the frozen first result. Both snapshots support the calls to the local helper and the class. The eager middleware import traverses uncaptured `pylatexenc` code before the test binds its receiver class. The original engine, scores, labels and receipt apply. [Audit, exact picks and downstream controls](LITERAL_PARSER_RANKING.md#fresh-receiver-audit)

| Check | Observed result |
| --- | --- |
| Focused tests | 11 passed, covering both source revisions, exact positive helper and constructor edges, conditional class rebinding, replacement construction, instance shadowing, the model bypass, string-only controls and the historical companion projection. |
| Ranked evidence | The test's isolated block-start path still ends at the production module at score 40, rank 7. The full path ends at the test module at score 49, rank 2. No stronger witness, added or displaced pick, or score change at 1, 3, 5 or 10 slots. |
| Authored, fixture and ranking gates | `make evaluate` passed with 25 TP, 32 TN and two unclassified selections. The getter-validation, fixture-marks and fixture-receivers gates and all six ranking replays passed. The literal-parser report SHA-256 remains `d755f0e66ef3ee5a4b9b9a30a0f050011d69e9fccccfc25fca6cd72b0bf4675f`. |
| Determinism | All nine fixture and ranking replays returned identical canonical results in the four combinations of hash seeds 11 and 73 and forward/reversed snapshot-file order. |
| Full merge gate | `make check` passed Ruff lint and formatting (257 files), strict mypy (125 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,326 passed, one Linux-only address-space skip, 89 warnings and 92% statement coverage in 3,654.32 seconds. The warnings comprised 88 captured-source invalid escapes and one Starlette test-client deprecation. |

## Authored immediate method calls — December 7–8, 2026

Started from clean merged main at `7096f71172d5c6957ab5095e5407bd3c4ef15aa4`.
The initial `make evaluate-literal-parser-ranking` reproduced SHA-256
`d755f0e66ef3ee5a4b9b9a30a0f050011d69e9fccccfc25fca6cd72b0bf4675f`.
The authored inputs, draft labels and all predecessor picks were frozen before
implementation. The positive regression failed on the absent method edge.
All four ambiguity controls passed on the predecessor. No upstream code was
executed and there was no independent label review.

| Check | Observed result |
| --- | --- |
| Focused regressions | 23 passed, covering fresh and ambiguous receivers, independent and revision-specific evidence, python-bibtexparser, literal parser rankings and the historical hash chain. |
| Authored measurement | Only the plain pair changes. The positive gains one call edge and a both-revision resolved witness. Its score goes from 36 to 71. Combined picks and misses match at K=1, 3, 5 and 10. Across five pairs each budget selects one affected, two unaffected and two uncertain tests. The resolved-only list gains the affected test at all four budgets. |
| Real regression | The candidate reproduces all seven frozen python-bibtexparser and iniconfig projections, including graph digests, scores, picks, misses and paths. |
| Offline gates | `make evaluate`, all three fixture gates, all six previous ranking gates, and `make evaluate-fresh-method-budget` passed. The frozen predecessor and pinned candidate each reproduced their own measurement. |
| Determinism | Seeds 11 and 81, each with forward and reversed input maps, reproduce the archived and successor measurements. The nine historical fixture and ranking replays also matched across all four combinations. All four emitted fresh-method reports have SHA-256 `6603c70fb1e4db772b7a822fe2cfaf3d476c2f4a6ad7b44cc5c1a46dce49ebce`. Stable analyzer digests omit only elapsed time. |
| Full merge gate | `make check` passed Ruff lint and formatting (261 files), strict mypy (126 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,337 passed, one Linux-only address-space skip, 89 warnings and 92% coverage in 3,616.24 seconds. The warnings comprised 88 captured Schema invalid-escape warnings and one Starlette test-client deprecation. |

[Exact picks and source ranges](LITERAL_PARSER_RANKING.md#authored-immediate-receiver-benchmark) · [Historical source preservation](../benchmarks/fresh-method-budget-v1-preservation.json)

## Fresh immediate-receiver rankings on Bracex — December 8, 2026

The initial `make evaluate-fresh-method-budget` passed on clean merged main at
`0fe27652cbd2035844b28485f4fcf50a2c7e13ba`. The comparison used the archived
predecessor from `7096f71172d5c6957ab5095e5407bd3c4ef15aa4` and the merged
analyzer. Pair 32 in the first repository qualified. The complete six-file
snapshots, MIT license, source spans, labels, settings and engine identities
were frozen before measurement. All 17 discovered definitions are unchanged;
13 are draft affected, four are draft unaffected, zero are uncertain and zero
are outside discovery. Independent review is pending.

| Check | Observed result |
| --- | --- |
| New offline gate | `make evaluate-real-fresh-method` reproduces first-result SHA-256 `d009b2d85f5798734892a6a56187fbae30a4d9dd6b0acd7b7c46033ab1273b2a`. The stable report, exact recommendations, scores, paths and budget lists agree between engines. |
| Budget results | Both engines pick `tests/test_brace.py::TestBraces.test_bash_cases` first. At K=1/3/5/10 they pick 1/3/5/10 affected and miss 12/10/8/3, with no unnecessary or uncertain picks. All 13 selections retain conservative evidence in both revisions. Every resolved-only list is empty. |
| Focused checks | 26 tests passed. They cover selection order, source isolation, complete labels and snapshot validation, receipt tampering, budget picks, historical python-bibtexparser controls and the authored receiver behavior. |
| Other offline gates | `make evaluate` reproduced 25 TP, 32 TN, zero FP/FN and two unclassified selections. All three existing fixture and seven previous ranking gates passed. The historical literal-parser first-report SHA-256 remains `d755f0e66ef3ee5a4b9b9a30a0f050011d69e9fccccfc25fca6cd72b0bf4675f`. |
| Determinism | Seeds 11 and 73 with ordinary and reversed snapshot maps each reproduced the complete first measurement. Reversing the source-search input order also reproduced all 32 Git-pair records. Stable analyzer report digests exclude only elapsed time. |
| Full merge gate | The first run was interrupted during pytest. A fresh `make check` completed successfully, including Ruff lint and formatting (264 files), strict mypy (126 source files), pytest and the TypeScript/Vite production build. Pytest reported 3,341 passed, one skipped, 89 warnings and 92% statement coverage in 3,574.84 seconds. |

[Protocol, source trace and exact picks and misses](../datasets/real-fresh-method-v1/README.md) · [Typed paths and scores](../datasets/real-fresh-method-v1/first-result.json)

## Bracex consumed generator (December 8, 2026)

Reference main was `44e5756e580502625899ea6b03a0c8be2a585014`. Both archived engines reproduced the original Bracex first measurement before the active analyzer changed. Its SHA-256 remains `d009b2d85f5798734892a6a56187fbae30a4d9dd6b0acd7b7c46033ab1273b2a`.

| Check | Observed result |
| --- | --- |
| Regression sequence | Three positive or revision-specific assertions exposed the missing edge before implementation. Twelve conservative controls passed at that point. The final focused tests reported 49 passed. |
| Successor | Both revisions support the call at line 56. One graph edge was added. The consuming test rose from score 40 at rank 13 to score 71 at rank 1. All 12 other selected tests kept their evidence and scores. All four bypasses remained unselected. |
| Budget replay | One draft-affected test displaced another at each of K=1, 3, 5 and 10. Each list still picked K affected tests and missed 13−K. Full selection remained 13 TP, four TN, zero FP/FN and zero uncertain against the original draft labels. Independent review remains pending. |
| Offline checks | `make evaluate` reproduced 25 TP, 32 TN and two unclassified selections, with zero FP/FN. All three fixture gates, all eight preceding ranking gates and `make evaluate-consumed-generator` passed. The candidate replay also verified all seven literal-parser projections, including python-bibtexparser. |
| Determinism | Two hash seeds crossed with ordinary and reversed source-map order yielded identical successor receipts, SHA-256 `fbc57c25c0ad88466ac613e1c3761eaa7604d2f7cbccc0cc69030ed93baf4c7c`. |
| Full merge gate | `make check` passed. Ruff checked formatting for 268 files, strict mypy checked 127 source files, and the TypeScript/Vite production build passed. Pytest reported 3,363 passed, one Linux-only resource-limit test skipped on macOS, 89 warnings and 92% statement coverage in 3,638.67 seconds. |

[Source audit and exact budget picks and misses](CONSUMED_GENERATOR.md) · [Successor evidence](../datasets/consumed-generator-v1/successor.json)

## Fresh consumed-generator ranking search (December 8, 2026)

The search began on clean merged main `88b322487cced479ee9c5ae5a12504368367aa59`.
The Bracex replay reproduced the archived result at `44e5756e` and the merged
analyzer’s rank-1 consumer. Its original first-result SHA-256 remained
`d009b2d85f5798734892a6a56187fbae30a4d9dd6b0acd7b7c46033ab1273b2a` and
the consumed-generator successor remained
`fbc57c25c0ad88466ac613e1c3761eaa7604d2f7cbccc0cc69030ed93baf4c7c`.

| Check | Observed result |
| --- | --- |
| Fresh search | Four repositories, 100 pairs each. Of 400 pairs, 177 had no supported production change, 208 had no established body edit to an existing generator, and 15 combined such an edit with other production changes. Zero pairs qualified. |
| Source review | Both sqlparse trees show the unchanged stream test advancing the splitter. The change also edits the lexer's rules. All three adjacent stream tests consume their results. The complete supported snapshots had 272 and 273 discovered definitions against a review budget of 150. |
| Measurement | No candidate reached label freeze or analyzer measurement. Fresh picks, misses, typed ranking evidence, precision and recall at K=1, 3, 5 and 10 are unmeasured. One source audit was performed with no independent review. |
| Determinism | Seed 11 with ordinary tree order and seed 73 with reversed order reproduced every pair and both sqlparse source receipts. The complete frozen ledger SHA-256 is `c4ad326980a000a18d19c5167ac4d3d4ef52b3ce53ee7c12e737a5fdc85a9441`. |
| Focused and offline checks | All 30 focused tests passed, including four new search controls. The authored evaluation reproduced 25 TP, 32 TN, zero FP/FN and two unclassified selections. All three fixture gates and all nine existing ranking gates passed. |
| Full merge check | Ruff lint and formatting passed (270 files), strict mypy passed (127 source files), and the TypeScript/Vite production build passed. Pytest reported 3,367 passed, one Linux-only skip, 89 warnings and 92% coverage in 3,667.86 seconds. |

[Predeclared search and closest source trace](../datasets/real-consumed-generator-v1/README.md)

## Controlled sqlparse generator evaluation (December 8, 2026)

Starting main was `d0f5e4f97ee4d6765792e94c4939ae86ccd91a08`. The existing Bracex gate reproduced the score-71, rank-1 consumer before capture. The evaluation freezes that main revision's analyzer sources and settings. Both supported Python snapshots, raw Git commit objects, recursive tree records and license were checked against the previous sqlparse search pins.

| Check | Observed result |
| --- | --- |
| Source-only review | Five unchanged tests and one new test labeled before analysis. The other 267 definitions stay unreviewed. All labels are author drafts, with independent review pending. |
| Real change and projections | Full selected 273/273, splitter only 257/272, lexer only 272/272, companion only 24/273. The stream test ranked 21, 238, 268 and 21 respectively. Its first missing resolved method link is from parsestream to FilterStack.run in both revisions. |
| Budget and control results | The splitter-only whole-head top ten contain no reviewed test. Restricting ranking to reviewed unchanged tests puts all three affected tests in the first three. The separate authored control gives both tests score 33 with both-revision module/import paths. The unstarted generator takes K=1 and the consumer enters at K=3. |
| Offline gate and determinism | `make evaluate-sqlparse-generator` passed. Seeds 11 and 73 crossed with normal and reversed snapshot mappings reproduced the first measurement SHA-256 `26be596569fb8278ea327de4c4210a6f5c47a2d283d429a9dd24a9ed33255a3e`. |
| Focused tests | 31 passed in 13.22 seconds, including checks for complete provenance, isolated projections, partial-label metrics, typed evidence and receipt drift. |
| Full merge check | Ruff lint and formatting, strict mypy, and the TypeScript/Vite production build passed. Pytest reported 3,372 passed, one Linux-only skip, 89 warnings and 92% statement coverage in 3,626.82 seconds. |

[Controlled evaluation and source audit](../datasets/sqlparse-generator-v1/README.md) · [Exact budget picks and misses](../datasets/sqlparse-generator-v1/BUDGETS.md)

## sqlparse outer generator (December 9, 2026)

The starting commit was `5b502fcc7535b76a65d0daf023c796cf237d422f`. Before the analyzer change, `make evaluate-sqlparse-generator` reproduced the original first result. The new regressions failed on the real line-42 edge, the authored advancing caller and the one-revision export. Seven conservative controls already passed. The new authored baseline gave the close-only test the first slot.

| Check | Observed result |
| --- | --- |
| Captured graph | Each real comparison gained exactly one both-revision call edge, `parsestream → FilterStack.run` at `sqlparse/__init__.py:42`. The full and companion projections went from 994 to 995 edges, the splitter and lexer projections from 992 to 993. No previous edge was removed or changed. |
| Execution and remaining gap | Three unchanged stream tests advance their returned generator at lines 126, 131 and 137. The edge to the inner `StatementSplitter.process` is absent in both revisions. The splitter-only stream test keeps its score of 17 and rank of 238/257. |
| Budget comparison | All real selections, ranking scores, recommendation paths and picks at K=1, 3, 5 and 10 match the first result. All ten splitter-only whole-head picks are unreviewed. The separate authored consumer moves from score 15 to 71 and takes K=1. At K=3, 5 and 10 both tests fit, with one, three and eight unused slots. The close-only test retains its score-15 fallback. The historical authored pair still has two score-33 fallbacks. |
| Determinism and preservation | Seeds 11 and 73 crossed with normal and reversed snapshot order reproduced identical successor bytes, SHA-256 `4fed6325503bab8caaa5194db37d3566515ddd3b4a9e31120a62b831d3afc199`. The archived analyzer reproduced the historical sqlparse receipt `26be596569fb8278ea327de4c4210a6f5c47a2d283d429a9dd24a9ed33255a3e`. |
| Focused tests and pilot | 44 focused regressions passed. The local pilot verified readiness, the built UI, public demo, protected analysis, exact frozen-input report and absence of report storage. |
| Offline gates | All 49 predecessor evaluation commands passed, including the v6 suite (22 profiles), v7 suite (20 profiles), fixture and ranking gates, and both fixed-budget audits. The new `make evaluate-outer-generator` also passed. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, 3,388 Python tests, and the TypeScript/Vite production build. Pytest took 3,766.50 seconds with 92% statement coverage, one Linux-specific skip on macOS and 89 warnings from Starlette and captured Schema source. |

Metrics use the frozen source-draft review subset. The 267 unreviewed definitions in each real scope are counted separately. Independent review is pending. [Source trace, budget tables and successor](../datasets/outer-generator-v1/README.md)

## Consumed sqlparse splitter (December 9–11, 2026)

Starting main was `355931ac10b43a84de940db7eb854e433f7bb104`. Both predecessor commands passed before the analyzer edit. The initial focused run reproduced three failures for the full caller path and the base-only and head-only paths. Strengthening the controls exposed two failures where a single caller disabled its advancing neighbors and a third where a short-circuited punctuation edit gained unwarranted evidence. The method-replacement control now modifies only the constructor's first reset and checks that the altered source parses.

| Check | Observed result |
| --- | --- |
| Source and graph comparison | Both revisions bind the fresh splitter at line 34, advance it at 37 and receive a first `Keyword.DML` token with value `SELECT`. The test reaches the condition at base 102 and head 106–107. Exactly one call edge was added in each real scope. Full and companion graphs went from 995 to 996 edges, splitter and lexer from 993 to 994. All pre-existing edges and nodes matched. |
| Selections and evidence | Zero test IDs added or removed. Exactly the encoding, stream and Unicode stream tests gained a score-61 resolved path in the full and splitter-only scopes. All three previously scored 50 and 17 respectively. They occupy whole-head positions 2–4 and 1–3 respectively. The lexer-only and companion-only recommendations retained their exact witnesses. |
| Whole-head K=10 | Full change picked 4/5 reviewed affected and six unreviewed. Splitter-only picked 3/3 and seven unreviewed. Lexer-only picked 0/4 and ten unreviewed. Companion-only picked 1/1 and nine unreviewed. Each scope has 267 unreviewed definitions. Independent review of the frozen source drafts remains pending. |
| Authored controls | The original close-only test still wins a score-33 tie. The outer-yield consumer still scores 71 and takes the first slot ahead of the score-15 close-only test. Both authored stable reports matched their predecessor bytes. |
| Focused verification | 59 tests passed in 151.53 seconds. Controls cover before-only and after-only witnesses, an outer close, an empty input alongside advancing peers, an unadvanced inner iterator, ambiguous binding, a replacement stream, direct test edits, short-circuiting and historical receipt integrity. The local pilot passed. |
| Determinism | Hash seeds 11 and 73, each with normal and reversed file order, reproduced successor SHA-256 `6329c17903ecf0d154b6805a79e565d795d450b5c548bf82bd57ebc9bef1d867`. The original and outer-generator replays reproduced their frozen results. |
| Offline gates | All 93 Makefile evaluation targets passed individually, including `evaluate-inner-generator`, its two predecessors, all standalone historical profiles, the v6 suite (22 profiles) and the v7 suite (20 profiles). |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,403 passed and 92% statement coverage in 4,087.05 seconds. The Linux-only `RLIMIT_AS` test skipped on macOS. The 89 warnings comprised one Starlette TestClient deprecation and 88 invalid-escape warnings from captured Schema source. |

[Source trace and replay instructions](../datasets/inner-generator-v1/README.md) · [Exact picks, misses, uncertainty and separate reviewed budgets](../datasets/inner-generator-v1/BUDGETS.md)

## First advance through the sqlparse lexer rule table (December 11, 2026)

Starting main was `58e166428677ded708421f7d3c0c5085a5b97b52`. Before edits, `make evaluate-inner-generator` reproduced the frozen predecessor. The lexer-only top ten had zero reviewed picks. The first regression run failed five cases covering the four consumers, the positive and negative GO outcomes, the reversed comparison and the full change. Ten conservative controls passed.

| Check | Observed result |
| --- | --- |
| Source trace | The four reviewed consumers reach position zero. The first 39 rules reject their initial word. Only the head attempts `SQL_REGEX[39]` at `keywords.py:81`, and it rejects all four inputs. The GO-with-digits control matches. Earlier wildcard and CREATE matches, unstarted iterators and uncertain bindings supply no attempt evidence. Captured code and regexes were inspected as data. |
| Preservation | The new graph has four additional after-only module dependencies in each comparison containing the rule. Full went from 996 to 1,000 edges and lexer-only from 994 to 998. Every prior edge, node and selected ID matched. The splitter-only and companion-only stable reports matched their predecessor digests. Both authored controls reproduced their original results separately. |
| Lexer-only | Three stream consumers rose from ranks 261, 268 and 271 to ranks 1–3. `test_tokenize_simple` rose from 72 to 4. All four now score 46. Reviewed affected recall at K=1, 3, 5 and 10 was 1/4, 3/4, 4/4 and 4/4 with 0, 0, 1 and 6 unreviewed picks. |
| Other budgets | On the full pair only `test_tokenize_simple` changed evidence, moving from score 22 at rank 96 to score 46 at rank 25. All full, splitter-only and companion-only whole-head picks stayed unchanged at every budget. At K=10 they covered 4/5, 3/3 and 1/1 reviewed affected tests, with 6, 7 and 9 unreviewed picks respectively. |
| Scope | An independent calculation from the two engine outputs checked all 32 budget rows against the receipt and tables. The 267 unreviewed definitions per scope contribute no accuracy labels. The reviewed labels remain author drafts. No independent label review took place. |
| Focused verification | 57 tests passed in 233.05 seconds, including lexer-rule controls, the three predecessor suites and the historical preservation test. The local pilot passed. |
| Determinism | Seeds 11 and 73 crossed with normal and reversed file order reproduced successor SHA-256 `083f109429b60796ac109295436aa824d712451a07433172b2ef29cdc8b9d673`. The archived inner-generator engine is byte-identical to the analyzer at `58e1664`. All four sqlparse reports matched their own pinned bytes. |
| Offline gates | All 94 evaluation targets passed, including `make evaluate-lexer-rule`, all historical standalone targets, the 22-profile v6 suite and the 20-profile v7 suite. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,423 passed with 92% statement coverage in 4,285.02 seconds. The Linux-only `RLIMIT_AS` test skipped on macOS. Warnings comprised one Starlette TestClient deprecation and 88 invalid escapes in the captured Schema source. |

[Source audit and remaining limits](../datasets/lexer-rule-v1/README.md) · [Exact picks and misses at all four budgets](../datasets/lexer-rule-v1/BUDGETS.md)

## Isolated sqlparse test registration (December 12, 2026)

Started on clean merged `main` at `496e2ceeba5ca7b0116d5d4a1fe4e47d33945a20`. Before edits, `make evaluate-lexer-rule` reproduced SHA-256 `083f109429b60796ac109295436aa824d712451a07433172b2ef29cdc8b9d673`. The audit froze the exact 20 full-change score-50 neighbors, source ranges, calls, missing fixture blob IDs and draft labels before candidate analysis. The first run failed the companion-only, full-change and renamed-addition regressions. All 22 initial ambiguity controls passed. Further regressions exposed an opaque mutation, duplicate parameter and illegal local binding. All three now retain fallback.

| Check | Observed result |
| --- | --- |
| Review | All 20 unchanged neighbors are unaffected by the test-only addition. Thirteen have visible input reaching both edited decisions. Seven depend on ten uncaptured SQL payloads and remain uncertain on production edits. Each scope has 247 unreviewed definitions. Independent review of the drafts is pending. |
| Full change | 273/273 selected. Twenty paths rerouted from score 50 to 17 through the package to the splitter module in both revisions. The other 253 witnesses matched exactly. The direct addition is still first. The head-only score-46 lexer witness for `test_tokenize_simple` moves from rank 25 to 5. |
| Whole-head budgets | At K=1, 3, 5 and 10 the successor picks 1, 3, 5 and 5 of 18 reviewed affected tests on the full pair. At K=5 it swaps one affected test for another. At K=10 it loses three affected and three uncertain picks and gains one affected and five unreviewed picks. Reviewed recall falls from 7/18 to 5/18 on identical labels. |
| Projections | Companion-only goes from 24 to 1, retaining the exact direct witness for `test_split_go`. The other 23 have no independent path in this projection. Both isolated production reports match their predecessor digests. Splitter-only and lexer-only cover 3/16 and 4/17 reviewed affected tests at ten slots, with seven and six unreviewed picks respectively. |
| Graph and budget checks | Separate calculations from both engines verified 64 comparisons across four scopes, both budget views and four slot counts, including all IDs in the tables. Nodes and edges matched exactly. Full, splitter-only, lexer-only and companion-only retain 1,000, 994, 998 and 996 edges respectively. |
| Preservation and determinism | The archived lexer analyzer matches the merged file byte for byte. The original, outer, inner and lexer replays match their receipts. Seeds 11 and 73 crossed with normal and reversed file order reproduced identical successor bytes, SHA-256 `dd74c2a4ea405d00ab7b384ab1281515a1860e4eec7474456433837fdc2b5792`. |
| Focused verification | 94 tests passed in 248.59 seconds, including prior lexer and registration tests and the historical preservation check. The local pilot verified readiness, static UI, public demo, protected analysis, exact frozen-input output and absence of report storage. |
| Offline gates | All 95 Makefile evaluation targets passed, including `make evaluate-split-registration`, the 94 historical targets, the 22-profile v6 suite and the 20-profile v7 suite. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,458 passed in 4,342.49 seconds with 92% statement coverage. The Linux-only `RLIMIT_AS` check skipped on macOS. The 89 warnings comprised one Starlette TestClient deprecation and 88 invalid escapes in captured Schema source. |

[All 20 source traces and limits](../datasets/split-registration-v1/README.md) · [Picks, misses, uncertainty and unreviewed slots](../datasets/split-registration-v1/BUDGETS.md) · [Pinned successor](../datasets/split-registration-v1/successor.json)

## Eager sqlparse consumers (December 13, 2026)

Started on clean merged `main` at `05b2793450813b0ee29d142afb4e8f30caccd675`. Before edits, `make evaluate-split-registration` reproduced SHA-256 `dd74c2a4ea405d00ab7b384ab1281515a1860e4eec7474456433837fdc2b5792`. The first focused run failed four checks covering the full pair, each production projection and the reversed lexer edit. The other 17 passed. The successor uses the same frozen draft labels and source ranges. Independent review remains pending. No upstream code or tests ran.

| Check | Observed result |
| --- | --- |
| First advance | Nine callers have an unconditional literal input and reach the splitter in both revisions. The five `parse` paths score 51 through `tuple`. The four `split` paths score 61 through the comprehension. Only the head tries the added lexer rule. It rejects all nine initial words. |
| Full change | All 273 remain selected. Nine paths reroute and one score changes with the same evidence. The other 263 witnesses match exactly. `test_split_backslash`, `test_split_casewhen` and `test_split_comment_end_of_line` move from 251, 254 and 256 to 11, 2 and 12. `test_tokenize_simple` moves from 5 to 14 despite its score rising from 46 to 50 under the existing fan-in formula. |
| Whole-head budgets | At K=1, 3, 5 and 10 the full change covers 1, 3, 5 and 8 of 18 draft-affected tests. Ten-slot recall rises from 5/18 to 8/18. Splitter-only rises from 3/16 to 8/16. Lexer-only rises from 4/17 to 8/17 at ten but drops from 1, 3 and 4 hits to 0, 1 and 3 at the smaller budgets. The two leading lexer picks are unreviewed. |
| Registration and uncertainty | Companion-only still selects just `test_split_go` with the identical score-90 witness. All four scopes have zero uncertain picks through ten slots. The seven file-backed tests keep their conservative paths on the production changes. The ten required SQL payloads are absent. Each scope still contains 247 unreviewed definitions. |
| Graph and ranking audit | The replay verifies all previous edges, node identities, changed symbols, schema and selected IDs. All scopes gain the real `split → FilterStack.run` call at line 72. The full and lexer-only scopes also gain nine head-only rule dependencies. The four graphs have 1,010, 995, 1,008 and 997 edges in full, splitter, lexer and companion order. An independent calculation checked 64 budget comparisons, including the published picks, misses and denominators. |
| Preservation and determinism | The registration archive matches the analyzer at `05b2793` byte for byte. All five previous sqlparse reports and the new one matched their pinned files. Hash seeds 11 and 73 in normal and reversed file order reproduced successor SHA-256 `794c4a1a5473ee8d15450fafbf112e52d8037270f6c0f16d5c490afa0dcde996`. Stable report comparisons exclude only `stats.elapsed_ms`. |
| Focused verification | 118 tests passed in 633.84 seconds. The local pilot passed its readiness, UI, demo, protected analysis, frozen-output and no-storage checks. |
| Offline gates | All 96 Makefile evaluation targets passed, including `make evaluate-eager-sql`, the 95 historical targets, the 22-profile v6 suite and the 20-profile v7 suite. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,484 passed in 4,946.71 seconds with 92% statement coverage. The Linux-only `RLIMIT_AS` test skipped on macOS. There were 88 invalid-escape warnings from captured Schema source and one Starlette TestClient deprecation. |

[Per-call audit and limits](../datasets/eager-sql-v1/README.md) · [Exact budgets](../datasets/eager-sql-v1/BUDGETS.md) · [Pinned successor](../datasets/eager-sql-v1/successor.json)

## Joined sqlparse literals and separate source review (December 13, 2026)

Started on clean merged `main` at `adea6c7612c2e49afff4d89a0d588d72102103f0`. Before edits, `make evaluate-eager-sql` matched the pinned report byte for byte, SHA-256 `794c4a1a5473ee8d15450fafbf112e52d8037270f6c0f16d5c490afa0dcde996`. The predecessor failed five new checks covering the full change, isolated production edits, reversed lexer edit and renamed locals. The other 22 passed. The source audit used captured data only.

| Check | Observed result |
| --- | --- |
| Review | The two original unreviewed lexer leaders were known before the audit. The new records for `test_parse_tokenize` and `test_issue13` were frozen before measuring the candidate. Both have affected drafts for the full and two production scopes and unaffected drafts for companion-only. Independent review is pending. Seven file-backed uncertainties remain. Each scope has 247 unreviewed definitions originally and 245 with the new drafts. |
| Source evidence | At lines 12–14 the test joins two exact strings. In both revisions the first SELECT reaches the DML lookup and the splitter condition through `parse → parsestream → FilterStack.run → StatementSplitter.process`. Only head attempts the new GO rule and rejects that word. No evidence claims that the spelling comparison in the splitter or a test failure occurred. |
| Target change | Only `test_split_semicolon` changes witnesses. Its full and splitter-only scores rise from 17 to 51. It moves from 268 to 14 and from 239 to 13 respectively. Lexer-only moves it from 269 to 10 with a head-only module path scoring 50 instead of 1. It displaces `test_split_simple` at K=10. Both have affected drafts. |
| Ranking | Across K=1, 3, 5 and 10, original full hits are 1, 3, 5 and 8 of 18. Expanded hits are 1, 3, 5 and 10 of 20 for both engines. Original splitter and lexer K=10 coverage is 8/16 and 8/17. Expanded coverage is 10/18 and 10/19. No hit count changes between engines at a fixed review scope. All uncertain picks are zero. |
| Graph and audit | The full and lexer-only graphs each add one head-only module dependency. The splitter-only graph preserves all 995 edges. Companion-only has an identical stable digest and retains only the score-90 direct addition. No selected IDs changed. An independent calculation checked 128 comparisons across four scopes, two engines, two label sets, two ranking views and four budgets, including the published whole-repository IDs. |
| Preservation and determinism | The six historical sqlparse reports and the new successor matched their pinned files byte for byte. Seeds 11 and 73 crossed with normal and reversed file order reproduced SHA-256 `2a5843bc87b2b3fdfc38f771cf9a03f8f1d5d1d992bc946f82f3960e5aea2508`. Stable analyzer report digests omit only `stats.elapsed_ms`. |
| Focused verification | 149 tests passed in 797.56 seconds. The local pilot passed readiness, static UI, public demo, protected analysis, exact frozen output and no-storage checks. |
| Offline gates | All 97 Makefile evaluation targets passed, including `make evaluate-joined-sql`, the 96 historical targets, the 22-profile v6 suite and the 20-profile v7 suite. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,515 passed in 6,238.47 seconds with 92% statement coverage. The Linux-only `RLIMIT_AS` test skipped on macOS. The 89 warnings comprised 88 invalid escapes in captured Schema source and one Starlette TestClient deprecation. |

[Source trace and limits](../datasets/joined-sql-v1/README.md) · [Exact picks, misses and unreviewed picks](../datasets/joined-sql-v1/BUDGETS.md) · [Pinned successor](../datasets/joined-sql-v1/successor.json)

## Held-out ranking on shortuuid (December 13, 2026)

Started from clean merged `main` at `e41ea561e084726339e0a35dbe3eacf48d2924ed`.
Before edits, `make evaluate-joined-sql` matched the historical receipt byte for
byte (SHA-256 `2a5843bc87b2b3fdfc38f771cf9a03f8f1d5d1d992bc946f82f3960e5aea2508`).
The analyzer and score stayed frozen.

| Check | Observed result |
| --- | --- |
| Selection and provenance | The first qualifying shortuuid change was pair 8 of a maximum 60 per repository. Search stopped before hpack. Verified the eight first-parent pairs and all 19 blobs per revision against the Git objects. Each side includes five supported Python files and the BSD-3-Clause license. No upstream code was executed. |
| Review | Before either measurement, froze the source spans, rationales, settings, engine hashes, capture and search ledger under SHA-256 `0c6f96d3fc7ee4ad19aacd2e5784d22b80e6bb0f5ec70403c52d2377e4849f77`. All 19 definitions were discovered and unchanged, with 2 affected and 17 unaffected source drafts. Zero uncertain, unreviewed or outside-discovery definitions. Independent review is pending. |
| Comparison | Both `44e5756` and `e41ea56` selected all 19, with 2 TP, 17 FP, 0 FN and 0 TN. The production-only and full inputs produce identical rankings and graphs (49 nodes, 67 edges). The five companion changes are outside the Python snapshot. All 19 paths are conservative in both revisions. Twelve use a constructor call and module edge, seven use module and import edges. |
| Budgets | All scores tie at 40. The first pick, `ClassShortUUIDTest.test_alphabet`, bypasses the edit. The two affected `test_random` methods rank 6 (local instance) and 16 (bound alias). At K=1, 3 and 5 precision and recall are zero. At ten, precision is 1/10 and recall 1/2. No uncertain or unreviewed picks. A separate calculation checked the eight combined budget rows and all 19 documented paths against the receipt. |
| Focused checks | Nine tests passed, including drift, incomplete source and label coverage, invalid ranges and one-sided evidence corruption. `make evaluate-heldout-ranking` passed. The gate is configured in CI. |
| Determinism | Hash seeds 11 and 73 crossed with normal and reversed file order reproduced first-result SHA-256 `1430a22d91cdbf50ae194595c5441109d4a9269dc3bb8d128993e0aa259f791b`. Both engine reports and both projections have stable SHA-256 `b15affb48d679fcac9b651005b285030988861649cd08f921cea665b69c878b2`, excluding only `stats.elapsed_ms`. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,524 passed in 4,705.22 seconds with 92% statement coverage. The Linux-only `RLIMIT_AS` check skipped on macOS. The 89 warnings were 88 invalid escapes in captured Schema source and one Starlette TestClient deprecation. |

[Source audit, exact picks and misses](../datasets/heldout-ranking-v1/README.md) · [First measurement](../datasets/heldout-ranking-v1/first-result.json)

## Fresh local receiver across range loops (December 13, 2026)

Started on clean merged `main` at `b872feb39aee8f3304b27023732d982858976bcc`.
Before edits, `make evaluate-heldout-ranking` reproduced the first report
byte for byte. All 19 scores were 40. `ClassShortUUIDTest.test_alphabet`
ranked first and the local and legacy random tests ranked sixth and
sixteenth. The frozen source drafts now serve as regression data.
Independent review is pending.

| Check | Observed result |
| --- | --- |
| Regressions | Before implementation five new checks failed and 20 controls passed. Additional controls caught a missing size field, a shadowed builtin in the setter and an opaque import. After tightening the proof, all 65 focused tests passed, including the historical gate, preservation chain and immediate-call regressions. |
| Source audit | In both revisions the class call at 88 establishes the same local receiver. The setter stores the distinct alphabet and its size without replacing the method. Two nonempty range loops call the method at 90 and 93. Both sites support one new call edge to lines 102–108 before and 102–107 after. The analysis used captured source as data only. |
| Graph and ranking | All 67 original edges remain. The 68th gives `ClassShortUUIDTest.test_random` resolved evidence, raising its score from 40 to 81 at distance one. Two unresolved diagnostics clear. No IDs, other witnesses, scores, graph direction, schema or labels changed. Both draft-affected tests remain selected among all 19. |
| Full and production-only | The local receiver takes first place in both projections. At K=1, 3 and 5 recall improves from 0/2 to 1/2, displacing the alphabet, encoded-length and generation controls respectively. At K=10 precision stays 1/10 and recall 1/2. The sole remaining budget miss is the global bound alias in `LegacyShortUUIDTest.test_random` at rank 16. No unreviewed or uncertain picks. A separate calculation verified 16 budget rows, the documented order and every retained evidence hop. |
| Preservation and determinism | The archived analyzer matches the starting entry point exactly. Hash seeds 11 and 73 crossed with normal and reversed snapshot order reproduced SHA-256 `1430a22d91cdbf50ae194595c5441109d4a9269dc3bb8d128993e0aa259f791b` for the original replay and `5a0f83805328737fff4d6924c98cd6bdac1083bd6224c1932d4e059193c53f0f` for `make evaluate-local-receiver`. Both successor projections share stable analyzer digest `2c677d4571ab537bb5185493989091b86a71254727aa7c83119ed8bd76f8110e`, excluding only `stats.elapsed_ms`. |
| Offline gates | All 99 evaluation targets passed, including the 98 historical targets and the new local receiver gate. All seven sqlparse reports, the original shortuuid report and the successor matched their respective pinned files byte for byte. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,568 passed in 4,667.39 seconds with 92% statement coverage. The Linux-only `RLIMIT_AS` test skipped on macOS. The 89 warnings comprised 88 invalid escapes in captured Schema source and one Starlette TestClient deprecation. |

[Source audit and exact budgets](../datasets/local-receiver-v1/README.md) · [Successor report](../datasets/local-receiver-v1/successor.json) · [Engine preservation](../benchmarks/local-receiver-v1-preservation.json)

## Module-level bound methods on shortuuid (December 13, 2026)

Started from clean merged `main` at `c52e995118b8d23630e9e8ddc1e9fa25a458b6b6`.
Before editing, `make evaluate-heldout-ranking` and `make evaluate-local-receiver`
matched the original and local-receiver receipts byte for byte. The latter
ranked the local random test first and the imported alias sixteenth.
The 19 source labels remain drafts pending independent review. This sample
now serves as regression data. Captured source was inspected as data only.

| Check | Observed result |
| --- | --- |
| Focused regressions | The initial synthetic ambiguity cases lacked an independent module seed. After adding that control and before implementation, seven tests failed and 27 passed. Two later tests exposed a missed post-capture replacement. All 95 focused checks now pass across the bound alias, local receiver, held-out ranking and preservation tests. |
| Source evidence | The constructor at 132 before and 131 after initializes an ordinary instance. Attribute lookup at 136 before and 135 after binds the method before the direct import at 14. The new edge records only the two calls at 64 and 66, with target 102–108 before and 102–107 after. The local edge at 90 and 93 survives. The graph retains all 68 previous edges and clears only the two unresolved alias diagnostics. |
| Rankings | On both the full and production-only inputs, the local test stays first and the legacy test moves from 16 to 2. Two incoming callers give each a score of 82. Recall stays 1/2 at one slot and moves from 1/2 to 2/2 at three, five and ten. The 17 remaining draft false positives keep their score-40 evidence. There are no uncertain or unreviewed picks. A separate calculation checked all 16 budget rows, the documented order and each typed path. |
| Frozen engines | The original held-out entry remains unchanged. The archived local resolver matches its original SHA-256. Reversing the one redirected import in the archived entry restores the pinned entry hash. The successor checks its own source hashes, the prior transition and both historical reports. |
| Determinism | Seeds 11 and 73 crossed with normal and reversed snapshot order reproduced all three reports byte for byte. The original, local and bound-alias SHA-256 values were `1430a22d91cdbf50ae194595c5441109d4a9269dc3bb8d128993e0aa259f791b`, `5a0f83805328737fff4d6924c98cd6bdac1083bd6224c1932d4e059193c53f0f` and `b1b894b601164cb92727838b798b46c828e8ebe3d39ef703e3ea6ebd84058926`. Both successor scopes have stable analyzer digest `c9627d794b6aa01375d4ef36820e1410932458d8d6790cd04fd4cf3b7da0cc69`, excluding only `stats.elapsed_ms`. |
| Offline evaluations | All 100 Make evaluation targets passed, including both suites, 99 historical gates in total and the new `make evaluate-bound-alias` CI gate. All seven sqlparse and all three shortuuid outputs matched their respective receipts byte for byte. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,609 passed, one skipped and 89 warnings in 5,525.02 seconds, with 92% statement coverage. The Linux-only address-space limit test skipped on macOS. The warnings comprise 88 invalid escapes in captured Schema source and one Starlette TestClient deprecation. |

[Source audit and exact budgets](../datasets/bound-alias-v1/README.md) · [Successor report](../datasets/bound-alias-v1/successor.json) · [Engine preservation](../benchmarks/bound-alias-v1-preservation.json)

## Fresh imported bound-method ranking on ULID (December 13, 2026)

Started from clean merged `main` at `54d54a0dd6f2307a5c936b59338a9c7568d85280`.
Replayed the held-out, local-receiver and bound-alias shortuuid gates
before editing. All three matched their receipts. Kept the analyzer and
scoring frozen. Compared the merged engine with
`c52e995118b8d23630e9e8ddc1e9fa25a458b6b6` on identical inputs and settings.
Read upstream files only as data.

The original screen required an edit within one production module. No
pair qualified, so that comparison is unmeasured. After source screening
and before measuring either engine, a [supplement](../datasets/real-bound-alias-v1/MULTI_FILE.md)
allowed related changes across modules. The first qualifying pair was
ULID change 9. The full pair includes eight production and ten test
file changes. The production-only projection retains all base tests.
The results describe that change and cannot isolate the alias alone.

| Check | Observed result |
| --- | --- |
| Search and capture | The optional local Git object audit verified the cutoff, first parents and path changes for 100 pairs each in ULID and Blinker. The offline gate verified both selected commits, complete trees, 39 and 43 supported Python files, hashes and Apache-2.0 license. |
| Pre-measurement freeze | SHA-256 `995dfe1c7c6d841e87affecd0c2e25a54fa5d10d142e2cc1a684e35ee27b8cbc` covers selection, inputs, settings, draft source labels, ranges and engine pins. Checked 52 source hashes per engine against Git. All 213 distinct test IDs have source drafts, including three uncertainties. Discovery found 199 definitions at base and 211 at head, with no out-of-scope test-shaped definitions. Independent review remains pending. |
| Unchanged competition | In both scopes both engines selected 192/192. The draft counts are 5 TP, 184 FP, 0 FN, 0 TN and 3 uncertain selected. Precision is 5/189 and recall 5/5 without a cap. At K=1, 3, 5 and 10 recall is 0/5. Precision is undefined, 0/2, 0/3 and 0/7. The first pick is the uncertain benchmark callback. The method caller and bypass rank 53 and 55 with score-40 module/import evidence in both revisions. |
| Whole heads | Full selected 211/211 with 18 TP, 190 FP, 0 FN, 0 TN and 3 uncertain. Ten direct edits lead, with 8/18 affected drafts covered. Production-only selected 199/199 with 8 TP, 188 FP, 0 FN, 0 TN and 3 uncertain. Conservative paths lead, with 2/8 covered in ten picks. Recalculation from the labels and ordered witnesses confirmed all 32 budget rows. No incoming call to `Api.new` appears in either revision. |
| Focused tests | 108 passed across the new evaluation, bound alias, local receiver and held-out ranking tests. Controls include missing base labels, invalid spans, incomplete before evidence, engine drift, altered inputs, discontinuous history and unexpected picks. |
| Replays and determinism | All 100 historical Make evaluation targets passed, including the v6 and v7 suites. The new `make evaluate-real-bound-alias` CI gate also passed. Seeds 11 and 73 crossed with original and reversed file order reproduced all four ranking receipts byte for byte in 16 runs. The ULID receipt SHA-256 is `5168a693a8772b11f0b8bf99cddc01235fd37e927cfcac204fb47f0a9520a6f7`. Within each scope both engines have identical stable report hashes excluding only `stats.elapsed_ms`. |
| Full merge gate | `make check` passed Ruff lint and formatting, mypy, pytest and the TypeScript/Vite build. Pytest reported 3,623 passed, one skipped and 89 warnings in 4,945.63 seconds with 92% statement coverage. The Linux-only address-space test skipped on macOS. There were 88 invalid-escape warnings from the captured Schema tests and one Starlette TestClient deprecation. |

The next trace is the fixture-free `test_github_issue_452` through the
package re-export to the default provider's captured method. The unchanged
decoder in `test_github_issue_58` supplies a bypass. Resolving the module
parameter of `test_new_returns_ulid_instance` requires a separate fixture proof.

[Search and audit](../datasets/real-bound-alias-v1/README.md) · [Budget tables and source ranges](../datasets/real-bound-alias-v1/BUDGETS.md) · [First measurement](../datasets/real-bound-alias-v1/first-result.json)

## Fixture-free package method calls on ULID (December 14, 2026)

Started on clean merged `main` at `c0a30b59608b28643d2d9819d18f1fdaab656c88`.
Before edits, `make evaluate-real-bound-alias` reproduced the frozen first
report byte for byte. ULID is now a regression sample. The 213 source
drafts are unchanged and independent review remains pending. Both
upstream snapshots were read as data only.

| Check | Observed result |
| --- | --- |
| Regressions | Before implementation 5 failed and 29 passed. Additional checks exposed a parent attribute collision and a constructor storing the provider in a different field. Both now decline. The final focused run passed 149 tests, including historical preservation, archived-engine tampering, one-sided evidence, a renamed passive package, import and method replacement, altered setup, a decoder bypass and changed-test precedence. |
| Same-revision proof | The export at 16 copies the method captured at 19 from the instance initialized at 10 with the default provider. Both indexes resolve the two test calls at 49 and 60 to `Api.new` at 51–63 before and 51–62 after. The unchanged scoring formula gives each caller 82. Only their two unresolved-call diagnostics clear. The full graph retains 676 old edges and the production projection retains 645. Both gain exactly two typed calls. |
| Unchanged tests | Both projections move issues 452 and 463 from ranks 107 and 108 to 1 and 2. Issue 58 retains its score-40 fallback and rank 109. At K=1, 3, 5 and 10 classified precision is 1/1, 2/2, 2/4 and 2/7. Recall rises from 0/5 to 1/5, 2/5, 2/5 and 2/5. The top ten include three uncertainties and five unnecessary picks. All 192 are still selected without a cap, with 5 TP, 184 FP, 0 FN, 0 TN and three uncertain. |
| Complete heads | The full top ten remain directly edited tests with 8/18 affected drafts covered. The production-only top ten improve from 2/8 to 4/8. No selections or other chosen witnesses changed. An independent calculation checked all 32 before/after budget rows against the frozen drafts. |
| Archive and determinism | The old entry point matches SHA-256 `c71ae103b79e367e7841d6b5b2b004dcfa8c041a5c024b8a1cc23ff8e8092fae`. The source-hash gate rejected the changed evaluator before the new transition was recorded. After recording it, both archived gates matched their original pins. Seeds 11 and 73 crossed with forward and reversed files reproduced the three shortuuid and two ULID receipts byte for byte in 20 runs. The new receipt SHA-256 is `f79ae933b84faac866777cdec2072f035b0ee477d29a1ba107daa13aff0e726e`. |
| Offline evaluations | All 102 Make evaluation targets passed locally, including both batched suites, the 101 historical targets in total and the new `make evaluate-package-method` gate added to CI. The successor's stable full and production-only report hashes are `24136600cf6b705ce40efce8a8c812327c90e94310b7504dae46c5766deec405` and `3ffed80019d7b43224b115b7528e4c7da2ba86b04823dbafb42ce9dbab317966`, excluding only `stats.elapsed_ms`. |
| Full merge gate | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,663 passed, one skipped and 89 warnings in 6,920.45 seconds with 92% statement coverage. The Linux-only address-space check skipped on macOS. The warnings were 88 invalid escapes in captured Schema source and one Starlette TestClient deprecation. |

The three unchanged misses at ten slots are the two module-valued fixture
callers and the provider export-list reader. No fixture inference or
cross-instance provider dispatch was added. The next bounded step is to
prove both module rows of the fixture before crediting either call.

[Source trace and limits](../datasets/package-method-v1/README.md) · [Exact picks and misses](../datasets/package-method-v1/BUDGETS.md) · [Successor receipt](../datasets/package-method-v1/successor.json)

## ULID module-valued fixture calls (December 14, 2026)

The clean starting point was merged `main` at
`cb977fd442c7c12af3b7601ac893619df4d311ca`. Before editing,
`make evaluate-package-method` matched the original successor byte for byte.
All results below use the frozen source drafts. Independent review is
pending. ULID is regression data. Upstream source was inspected as data.

| Check | Observed result |
| --- | --- |
| Regressions | The pre-implementation run failed 11 tests and passed 34. The final focused run passed 93, including the archived package-method gate and historical preservation. A negative control initially expected fallback for a simultaneous file and package with the same module name. The existing index rejects that input before resolution. The test now verifies that rejection, and the full check was restarted after the correction. |
| Typed paths | The two rows separately capture the same ordinary method on distinct receivers. The edges point from the tests at 131 and 139 to `Api.new` at base 51–63 and head 51–62. Both graphs gain only those two calls and clear only those two unresolved-call warnings. All 678 prior full edges and 647 production-only edges are intact. Issues 452 and 463 keep their exact evidence and score 84 instead of 82 because the target now has four callers. |
| Unchanged population | In both projections the fixture callers rise from ranks 55 and 65 to 1 and 2. Issues 452 and 463 rank 3 and 4. The API export-list bypass keeps its score-40 fallback at rank 58. At K=1, 3, 5 and 10 classified precision is 1/1, 3/3, 4/4 and 4/7. Recall is 1/5, 3/5, 4/5 and 4/5. Three top-ten picks are uncertain. The only remaining affected miss at ten slots reads the provider export list at rank 151. The uncapped counts stay at 5 TP, 184 FP, 0 FN, 0 TN and three uncertain selections. |
| Complete heads | The full top ten still cover 8/18 affected drafts, all through direct changes. With production edits alone and all base tests competing, the fixture callers displace two affected provider-call tests at K=10. Coverage stays 4/8. Recalculation from the labels and ranked witnesses verified all 32 before and after budget rows. |
| Replay preservation | The archived resolver matches its original SHA-256. Restoring the single redirected import reproduces the predecessor entry hash. Seeds 11 and 73 crossed with forward and reverse snapshot order reproduced all six shortuuid and ULID receipts byte for byte in 24 runs. The new receipt SHA-256 is `c7669dcdfbadc07cf4035068a9aa214a29c8aa448d1f0b16a3637537abfb7634`. |
| Offline evaluations | All 102 historical Make evaluation targets passed, including both batched suites. The new `make evaluate-module-fixture` gate passed locally and is included in CI. The full and production-only stable report hashes are `2b6210a7727667af0b3d970240c15c074dd471d8906773274289514f828c51db` and `a99495bc9facf5d38a201d7a6e07b2751cc914b8944b30d7e9b787263b000ca7`, excluding only `stats.elapsed_ms`. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,715 passed, one skipped and 89 warnings in 7,686.80 seconds with 92% statement coverage. The Linux-only `RLIMIT_AS` enforcement test skipped on macOS. Captured Schema strings produced 88 invalid-escape warnings and Starlette emitted one TestClient deprecation warning. |

The next separate dependency to investigate is the changed provider export
list. The fixture proof does not resolve that data read or the later
`api.parse(value)` call.

[Source traces and limits](../datasets/module-fixture-v1/README.md) · [Exact picks, misses and displacements](../datasets/module-fixture-v1/BUDGETS.md) · [Successor receipt](../datasets/module-fixture-v1/successor.json)

## ULID provider export-list evidence (December 14, 2026)

The starting tree was clean on merged `main` at
`0c5045d9a5655894cba40378b3581dbb8cf7117a`. Before editing,
`make evaluate-module-fixture` reproduced its original receipt byte for
byte. ULID remains regression data. The frozen labels are source drafts
pending independent review. The reader tests the type of a changed list.
The evidence makes no claim of a runtime failure.

| Check | Observed result |
| --- | --- |
| Regressions | Before implementation, 19 tests failed and 23 passed. One negative case also exposed the shorter existing fallback for a test module that reassigns the attribute. Its assertion now checks that precise prior path. The final 159 focused tests passed, including the renamed package, one-sided proof, unknown mutation, import and builtin shadowing, direct edits, the previous module-data rule, all four resolved callers and receipt tampering. |
| Graph and score | The new `module` edge locates the read at `tests/test_providers_package.py:16` and cites `ulid/providers/__init__.py` at base 14 and head 15. The one-hop conservative score is 50, up from 40. The full graph retains all 680 prior edges and production only retains all 649. Each graph gains one edge. All other scores, explanations, warnings, selected IDs and the report schema remain intact. |
| Unchanged tests | The reader goes from 151 to 5 on both inputs. At K=1, 3, 5 and 10, precision is 1/1, 3/3, 5/5 and 5/8. Recall is 1/5, 3/5, 5/5 and 5/5. The reader displaces the uncertain `test_ulid_new` at five and `test_api_from_timestamp_calls_provider_randomness` at ten. Two uncertain picks and three unnecessary picks remain at ten. The uncapped population still includes all 192 tests with 5 TP, 184 FP, 0 FN, 0 TN and three uncertain. |
| Complete heads | The reader moves from 170 to 24 on the full change, after 19 direct edits and four calls. The full top ten stay at 8/18 affected. Production only moves the reader from 154 to 5 and top-ten recall from 4/8 to 5/8. A separate calculation from frozen labels and ordered witnesses checked all 32 before and after budget rows, including the exact displaced IDs. |
| Preservation | The archived entry matches the predecessor SHA-256 `8b6535e80f1b3a39833034c8cef4d6c1ee77cad41bada953fbc9abfcbe631bed`. The three shortuuid and four ULID receipts matched byte for byte across seeds 11 and 73 with original and reversed file order in 28 runs. The new receipt SHA-256 is `1d1230330958ce5e9997091a586262ce9247797d043f21efb170ee86d82ace70`. |
| Offline gates | All 103 historical evaluation targets and the new `make evaluate-export-list` target passed locally, including the v6 and v7 suites. CI includes the new gate. Excluding only `stats.elapsed_ms`, the full and production-only report hashes are `c20a2b6b9a02c1facea2afc590f6bb9d707b047a92b19525d5afb7d893b66845` and `2ea2756ea10ef225a252f56bc031c047bb9a7660dd2380c9e654c2fd3887ac7b`. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite production build. Pytest reported 3,761 passed, one skipped and 89 warnings in 7,119.78 seconds. Statement coverage was 92% overall and 95% for the new resolver. The Linux-only `RLIMIT_AS` test skipped on macOS. Captured Schema strings accounted for 88 invalid-escape warnings and Starlette emitted one TestClient deprecation warning. |

[Source audit and scope](../datasets/export-list-v1/README.md) · [Budget tables](../datasets/export-list-v1/BUDGETS.md) · [Successor receipt](../datasets/export-list-v1/successor.json)

## Fresh Multidict export-list ranking (December 14, 2026)

Started on clean merged `main` at
`2c7f5de9e337e497c67bca4971d7038f8bbe4b8a`. Before editing,
`make evaluate-export-list` reproduced the ULID successor byte for byte.
The fresh comparison kept both this engine and the archived predecessor
`0c5045d9a5655894cba40378b3581dbb8cf7117a` frozen, including scoring.

| Check | Observed result |
| --- | --- |
| Source selection | The predeclared search stopped at the first eligible change, pair 16 of `aio-libs/multidict`, after 2,303 pairs across 11 repositories. Local bare Git objects verified the first-parent history and initializer paths. The gate checked both raw commits, recursive trees, all 32 supported Python files per side, source digests and the upstream Apache-2.0 notice. |
| Review | Before measurement, the freeze pinned 354 unchanged definitions, one affected, 348 unaffected and five uncertain. No test-shaped definitions fell outside discovery. No source failed to parse. Independent review remains pending. The sole reader checks membership in a reordered tuple. Both names remain members, so the draft label measures a dependency without implying a failed assertion. |
| Rankings | The two engines and both projections produced the same stable digest, `8904a6449c10644e38667a44b86ad553f551571fb4f1bb76dc65e088857872b3`. The release changed one Python initializer and two changelog paths. The production-only request therefore equals the full Python pair. The reader stayed 126th, the ABC bypass stayed first and no picks changed. All selected paths retain score 40 with module and import evidence in both revisions. |
| Budgets | An independent calculation from the ordered witnesses and labels checked all 16 rows. At K of 1, 3, 5 and 10, precision was 0/1, 0/3, 0/4 and 0/8. Recall stayed 0/1. The last two budgets included one and two uncertain picks respectively. No slot went unused. Uncapped, 332/354 were selected, with 1 TP, 327 FP, 0 FN, 21 TN and four of five uncertain selected. Classified precision was 1/328 and recall 1/1. |
| Regression checks | 67 focused tests passed across the guarded export-list and fresh ranking modules. The new tests cover ordering, stopping, missing labels, invalid spans, projection contamination, engine and input tampering, and witness or budget drift. |
| Determinism and history | Seeds 11 and 73 with original and reversed file order reproduced the three shortuuid, four ULID and new Multidict receipts byte for byte in 32 runs. Only `stats.elapsed_ms` is omitted from application report hashes. The new first measurement SHA-256 is `b51a7ac9d6b7cb0ac9e0ed88d451ef7772b6b4a0a7af6fe578d2283a6d498849`. Tracked analyzer sources, datasets, corpus and historical receipts remain unchanged. |
| Offline gates | All 104 previous Make evaluation targets passed locally, including both suites. The new `make evaluate-real-export-list` passed and is wired into CI. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and format checks, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,782 passed, one skipped and 89 warnings in 5,641.29 seconds, with 92% statement coverage. The Linux-only `RLIMIT_AS` test skipped on macOS. Captured Schema strings produced 88 invalid-escape warnings and Starlette emitted one TestClient deprecation warning. |

The current proof requires a guarded list type check. The fresh reader
instead tests a fixture value against a package tuple. The next accuracy
question is whether a direct read witness can safely distinguish that
membership check from explicit class imports across both initialization
branches. Keep this measurement frozen when using the case for development.

[Search protocol](../datasets/real-export-list-v1/PROTOCOL.md) · [Source traces, exact picks and limits](../datasets/real-export-list-v1/README.md) · [First measurement](../datasets/real-export-list-v1/first-result.json)

## Multidict package tuple membership (December 14, 2026)

Started from clean merged `main` at
`cfb6880c58ac5ee6c0dc432c5e7b07a97850570b`. Before editing,
`make evaluate-real-export-list` matched its original first measurement
byte for byte. Multidict now serves as regression data. Its 354 frozen
labels remain source drafts pending independent review.

| Check | Observed result |
| --- | --- |
| Regressions | The initial run had 19 expected failures and 28 passes. The final focused run passed 119 tests, with five additional branch and setup controls passing separately. The controls cover reordered names, removal of a member, order-sensitive indexing, fixture values and overrides, tuple rebinding, opaque initialization, one-sided proof, direct edits and disabled fixture resolution. |
| Source evidence | The sole added `module` edge starts at `tests/test_multidict.py:70` and ends at `multidict/__init__.py::<module>`. It cites the fixture at `tests/conftest.py:84` and the assignments at base 13 and head 14. All 811 original edges remain. The conservative score rises from 40 to 50 using the existing formula. The other 331 recommendations keep their scores and evidence. |
| Budget results | The reader moves from rank 126 to 1. The ABC bypass moves from first to second. At K of 1, 3, 5 and 10, classified precision moves from 0/1, 0/3, 0/4 and 0/8 to 1/1, 1/3, 1/5 and 1/8. Recall rises from 0/1 to 1/1 at each budget. The displaced tests are respectively `test_abc_inheritance`, `test_multidict_inheritance`, `test_c_extension_preferred_by_default` and `test_copy_std_copy`. An independent calculation verified all 16 before/after rows and the displacements for both projections. |
| Uncapped results | Both projections have the same Python inputs and unchanged IDs. Both still select 332/354, with 1 TP, 327 FP, 0 FN, 21 TN and four of five uncertain selected. Precision remains 1/328 and recall 1/1. Seven unnecessary and two uncertain picks remain at ten. |
| Historical integrity | The archived analyzer matches the merged entry byte for byte. The original Multidict and ULID commands reproduce their existing receipts. Both complete ULID report digests also match with the active analyzer. No historical data, labels or receipts changed. |
| Determinism | Seeds 11 and 73 crossed with forward and reversed file order reproduced nine pinned results byte for byte in 36 runs. Only `stats.elapsed_ms` is excluded from the application report hash. The successor report digest for both projections is `ae0ae2c3b82c508ffc8812e6b663b65453a53b9b7ab794bfec6ebd88e5a24b75`. The successor receipt SHA-256 is `644816d2e98fe7d211421c1585719902c05acc95c7826771a6a77f9e3d4ddbac`. |
| Offline gates | All 105 historical Make evaluation targets passed locally, including the v6 and v7 suites. The new `make evaluate-export-membership` passed and is configured in CI. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,838 passed, one skipped and 89 warnings in 5,820.79 seconds. Statement coverage was 92% overall and 93% for the new resolver. The Linux-only `RLIMIT_AS` test skipped on macOS. Captured Schema strings produced 88 invalid-escape warnings and Starlette emitted one TestClient deprecation warning. |

Independent inspection of the literal rows placed `MultiDict` at positions
5 and 3 and `CIMultiDict` at 6 and 1 in base and head respectively. Both
membership answers stay true. The proof measures use of changed data and
assumes ordinary imports of the captured implementation. Python source
alone cannot establish the identity of a runtime native binary. No
upstream code was run or imported.

[Branch audit and exact picks](../datasets/export-membership-v1/README.md) · [Successor receipt](../datasets/export-membership-v1/successor.json) · [Engine preservation](../benchmarks/export-membership-v1-preservation.json)

## Fresh export membership search (December 14, 2026)

On clean merged `main` at `7850aa50a00ae57cb748a199fbc2fa442feea5bc`,
`make evaluate-export-membership` reproduced the original Multidict
successor byte for byte before screening. The archived entry matches
`cfb6880c58ac5ee6c0dc432c5e7b07a97850570b`. Both analyzers, scoring,
historical captures, labels and receipts stayed unchanged.

**The fresh comparison is unmeasured.** The [predeclared protocol](../datasets/real-export-membership-v1/PROTOCOL.md)
covered 32 repository slugs. Thirty accessible repositories yielded
15,296 adjacent first-parent pairs. The two unavailable slugs were
`pydantic/annotated-types` and `python-dateutil/dateutil`. Of the 78
pairs with added or removed names, 76 lacked any supported test file
mentioning `__all__` in either revision. In the two isort pairs the
mentions occurred in comments or strings. No unchanged assertion read
the changed collection. Six changes preserving the set of names were
excluded separately.

No case advanced to labeling or independent review. Neither engine ran
on a candidate. For both full and production-only inputs, picks, misses,
displacements, precision, recall and uncertain picks at 1, 3, 5 and 10,
uncapped false positives and revision evidence remain unavailable.
No upstream code was executed or imported. The Multidict result continues
to measure a data read whose membership answers stayed true.

| Check | Observed result |
| --- | --- |
| Source audit | A second pass with `--mirrors` reproduced all 30 pinned histories and 15,296 exclusion decisions from bare Git objects. An independent Git text search agreed with the source screen across 1,783 test-file occurrences in the 156 trees with literal additions or removals. |
| Focused regressions | 92 passed across the fresh search, Multidict ranking and membership proof. Checks include text-only mentions, direct and imported reads, order-sensitive access, unsupported syntax, tampered pins, pending candidates and changed histories. |
| Determinism | The complete source replay with seed 11 and the ledger check with seed 73 produced SHA-256 `77242cfe0ec2c3d304f3a951ca961f171bb3d414d323d82a136623fb136e6db2`. Reversing Git blob requests and pair-check traversal reproduced all 78 literal change records and the same summary. The nine shortuuid, ULID and Multidict receipts also matched byte for byte in 36 runs across both seeds and forward and reversed snapshot order. |
| Offline evaluations | All 106 historical Make evaluation targets passed, including both batched suites. The new `make evaluate-real-export-membership` verified the [ledger](../datasets/real-export-membership-v1/search.json) offline and is configured in CI. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,853 passed, one skipped and 89 warnings in 5,768.20 seconds with 92% statement coverage. The Linux-only memory-limit test skipped on macOS. The warnings were 88 invalid escapes in captured Schema source and one Starlette deprecation. |

[Exclusion traces, limits and reproduction](../datasets/real-export-membership-v1/README.md)

## Export reader history (December 15, 2026)

Started on clean merged `main` at `5bf6e212b0f0500abbde30d69f91db45643378ea`.
Before screening, `make evaluate-real-export-membership` reproduced the
prior ledger summary with SHA-256
`77242cfe0ec2c3d304f3a951ca961f171bb3d414d323d82a136623fb136e6db2`.
The archived entry matched `cfb6880c58ac5ee6c0dc432c5e7b07a97850570b`
byte for byte. Analyzer sources at `7850aa50a00ae57cb748a199fbc2fa442feea5bc`
and merged main matched. No engine or scoring changes were made.

**Fresh ranking remains unmeasured.** The [protocol](../datasets/export-reader-history-v1/PROTOCOL.md)
and [verified roster](../datasets/export-reader-history-v1/roster.json)
preceded the source screen. All 32 canonical histories were available.
The scan covered 905 supported test files. A second Git search checked
all 30 files mentioning `__all__` and found the same six direct membership
expressions. Five used packages and one a regular module. None used a
fixture. Two order-sensitive equalities and four other export assertions
were recorded separately.

Across 653 first-parent pairs in the three histories with readers, nine
names were added with their tests. The base had no corresponding assertion.
The two Python CQRS names stayed absent, so their direct `not in`
expressions stayed true. No answer flipped in 359 comparisons with a
common package reader and input. This counts repeated lines of history.
No upstream code ran. No pair qualified for labeling, independent review
or either engine. Full and production-only rankings, evidence, budget
metrics and uncapped counts remain unavailable.

| Check | Observed result |
| --- | --- |
| Focused tests | 85 passed, including 14 new checks for ledger integrity, a changed answer with a common reader, fixture and loop detection, order-sensitive equality, compound assertions, export mutation and incomplete histories. |
| Reproduction | The bare-object replay at seed 11 and the offline ledger at seed 73 produced identical bytes. Repeating the bare-object check with seed 73 and reversed Git blob requests also matched. Summary SHA-256 was `6b7d8f975cd7ca646222ed165844618e5045103cbcd5e8e5e3bddb8da47fa0c5`. |
| Offline evaluations | All 107 historical Make evaluation targets passed, including the v6 and v7 suites. The new `make evaluate-export-reader-history` passed and is configured in CI. Hosted CI was not run. Existing datasets, labels and historical receipts stayed unchanged. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,867 passed, one skipped and 89 warnings in 5,248.43 seconds with 92% statement coverage. The Linux-only memory-limit test skipped on macOS. Captured Schema strings accounted for 88 invalid-escape warnings and Starlette emitted one deprecation warning. |

[Trace and limits](../datasets/export-reader-history-v1/README.md) · [Pinned ledger](../datasets/export-reader-history-v1/search.json)

## Controlled Trendspyg export membership (December 15, 2026)

Started from clean merged `main` at `c3dca7cb2c89af435cc243925c2ef3d55265a799`.
The [reader-history replay](../datasets/export-reader-history-v1/README.md)
still has no qualifying fresh pair. The [controlled benchmark](../datasets/trendspyg-membership-v1/README.md)
uses both original revisions for provenance and only the release source
for measurement. The parent lacks the reader. The gate verifies both Git
commits, complete supported snapshots, license and per-file hashes. The
only controlled difference is four export lines in the initializer.
All 37 files are present on each side.

The [premeasurement freeze](../datasets/trendspyg-membership-v1/freeze.json)
covers the protocol, original and controlled inputs, license, 359 source
drafts, settings and engine sources. All 55 predecessor and 56 membership
engine files matched their respective Git revisions `cfb6880` and `7850aa5`
byte for byte. Independent label review is pending. There were no discovery
gaps, unreviewed definitions or uncertain labels under the stated assumptions.
No upstream code ran. With successful imports and enabled assertions the
four attributes would exist on both sides. The base would stop at the first
false membership assertion and the head would reach four true assertions.

**Both engines missed the reader at K = 1, 3, 5 and 10.** Precision and
recall were zero at every budget. No entries, displacements, uncertain
picks or unused slots occurred. The named-import bypass led on a one-hop
import at line 18 (score 50). The reader ranked 55th on a two-hop path
through its test module and line 12 import (score 40). Both paths hold in
both revisions. The loop at line 226 received no direct data evidence.
Uncapped, both selected 160/359 with one draft TP, 159 FP, zero FN and
199 TN. Precision was 1/160 and recall 1/1. The [first receipt](../datasets/trendspyg-membership-v1/first-result.json)
retains every ID and witness. Analyzer behavior and scoring stayed fixed.

| Check | Observed result |
| --- | --- |
| Focused regressions | 166 passed, including 14 new cases covering the two source traces, original Git blob tampering, projection scope, input and receipt hashes, reordered files, rank drift and one-sided evidence drift. |
| Export gates | The six historical targets for v4 re-exports, ULID, Multidict, its membership successor and both search ledgers passed. The new offline `make evaluate-trendspyg-membership` passed locally and was added to CI. Hosted CI was not run. |
| Determinism | Seeds 11 and 73 with both original and reversed snapshot order reproduced the first receipt byte for byte, SHA-256 `d0240953ddd3e78afe96934d16315c901f7189ce22382b1975a4d7d48160210d`. The stable application digest excludes only `stats.elapsed_ms`. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,881 passed, one skipped and 89 warnings in 5,225.89 seconds with 92% statement coverage. The Linux-only address-space check skipped on macOS. There were 88 captured Schema escape warnings and one Starlette deprecation warning. |

## Literal-loop export membership (December 15, 2026)

Started on clean merged `main` at `11c368d622e7530b3219ab726bd5223ab54de6c9`.
Before editing, `make evaluate-trendspyg-membership` reproduced the
[controlled baseline](../datasets/trendspyg-membership-v1/first-result.json).
Both frozen engines put the reader 55th and the named-import control
first. The original 359 source drafts remain frozen. Independent review
is pending. This is controlled regression evidence. No upstream code ran.

**The reader now ranks ninth.** One conservative `module` edge from
`tests/test_monitor.py::TestExports.test_package_level_exports` at line 226
reaches the package initializer at 1–105 before and 1–109 after. Line 73
assigns the list. With assertions enabled, the attribute check succeeds
before the first membership assertion would stop the base loop. The
head would reach all four rows. The new edge retains those separate
counts. The score rises from 40 to 50 under the existing formula.
The named import at `tests/test_async_mocked.py:18` still wins the tie.
All 1,071 previous edges and the 159 other recommendations' scores and
witnesses are unchanged.

| K | Precision before → after | Recall before → after | Change |
| ---: | --- | --- | --- |
| 1 | 0/1 → 0/1 | 0/1 → 0/1 | Same bypass |
| 3 | 0/3 → 0/3 | 0/1 → 0/1 | Same picks |
| 5 | 0/5 → 0/5 | 0/1 → 0/1 | Same picks |
| 10 | 0/10 → 1/10 | 0/1 → 1/1 | Reader enters at 9, displacing `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_rss_caching` |

Uncapped selections remain 160/359 with one draft TP, 159 FP, zero FN
and 199 TN. No labels are uncertain. All budget slots are filled.
[Exact picks, audit and assumptions](../datasets/export-loop-v1/README.md)
and the [successor receipt](../datasets/export-loop-v1/successor.json)
are separate from the original measurement.

| Check | Observed result |
| --- | --- |
| Regressions | Before implementation 11 failed and 25 passed. Afterward 209 focused checks passed, including 42 loop tests, the preservation chain, negative controls, the renamed passive package and the active Multidict and ULID reports. |
| Preservation | The archived analyzer entries matched Git at `cfb6880` and `7850aa5` byte for byte. The [source transition](../benchmarks/export-loop-v1-preservation.json) links the new analyzer and preserved predecessor. Prior snapshots, labels and receipts stayed unchanged. |
| Historical gates | At seeds 11 and 73, the v4 re-export, ULID export-list, fresh Multidict, Multidict membership, two search ledger and controlled Trendspyg gates passed. Reversing snapshot order also passed for each source replay. The two ledgers have no analysis snapshots. |
| New gate | `make evaluate-export-loop` passed locally and is configured in CI. At seeds 11 and 73 with forward and reversed snapshot order the receipt matched byte for byte, SHA-256 `e3918b660ce3c514bae20bdd0b02bf284f35e4d2aa455e29cdb9a0d87d5461d3`. Only `stats.elapsed_ms` is omitted from the stable application report hash. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,923 passed, one skipped and 89 warnings in 5,739.41 seconds. Statement coverage was 92% overall and 94% in `export_loop.py`. The Linux-only memory-limit test skipped on macOS. The warnings were 88 captured Schema escape warnings and one Starlette deprecation. |

## Fixed-budget data reads and incidental imports (December 15, 2026)

Started on clean merged `main` at `dec48dd0c987c87d73a1a8bc5c3bc6d6d9035e80`.
`make evaluate-export-loop` first reproduced the Trendspyg reader at 9
and bypass at 1, with 1 TP, 159 FP, 0 FN and 199 TN. The
[predeclared audit](../datasets/data-read-ties-v1/PROTOCOL.md) used five
regression changes. ULID contributes two projections, each with two
ranking populations. The six distinct analysis inputs reproduced all
six earlier stable report hashes. No analyzer, label, scoring, snapshot
or historical receipt changed. No upstream code ran. Independent review
remains pending.

| Primary unchanged ranking | Affected hits at 1 / 3 / 5 / 10 | Precision at 10 | Recall at 10 | Why the reader misses smaller budgets |
| --- | --- | --- | --- | --- |
| Trendspyg | 0 / 0 / 0 / 1 | 1/10 | 1/1 | Eight of sixteen score-50 named imports come first. |
| Multidict | 1 / 1 / 1 / 1 | 1/8 | 1/1 | Reader wins. The next score is 40. |
| ULID | 1 / 3 / 5 / 5 | 5/8 | 5/5 | Four score-84 calls lead the score-50 read in both projections. |
| sqlparse lexer only | 1 / 3 / 5 / 10 | 10/10 | 10/19 | Fourteen score-50 reads of the new rule compete, all head-only. Five additional affected drafts have broad evidence only. |
| pyproject-hooks | 1 / 3 / 5 / 9 | 9/10 | 9/21 | No proved read. Thirteen affected drafts have only test-module evidence and eight have no path. |

Multidict and ULID each spend two top-ten slots on uncertain tests.
No unreviewed definition enters any measured budget. On the complete
ULID head, 19 direct test edits and four calls move the provider reader
to rank 24. On the complete production-only input its rank is 5.
The separate list equality assertion at line 23 ranks 153rd with
root-package fallback on that projection. Only Trendspyg meets the
import displacement criterion. Three lost budgets here represent one
change. The recurrence threshold for proposing a ranking change was
not met.

[All denominators, source checks and limits](../datasets/data-read-ties-v1/README.md)
· [Test IDs, revision ranges and cutoff reasons](../datasets/data-read-ties-v1/BUDGETS.md)
· [Pinned audit receipt](../datasets/data-read-ties-v1/first-result.json)

| Check | Observed result |
| --- | --- |
| Focused tests | All 10 passed. Cases include invalid before and after sites, reversed paths, false revision claims, receipt and report drift, a pick-order change with identical counts, ambiguous competition and undefined denominators. |
| Historical gates | The v4 re-export, ULID export list, Multidict export list and membership, both search ledgers, controlled Trendspyg and literal loop targets passed, as did the joined SQL and fixed-budget controls. The five snapshot-based ULID, Multidict and Trendspyg gates also passed in reverse order with seed 73. |
| Offline replay | `make evaluate-data-read-ties` passed and is configured in CI. Seeds 11 and 73 with normal and reversed snapshot order produced identical complete reports, SHA-256 `db5ddc3b967454f76f91989407134136ba14479b730be3d70b2c65c76b94df16`. Stable application digests omit only `stats.elapsed_ms`. The replay covers 1,190 recommendation records and 1,241 referenced typed edges summed over the six inputs. A second check verified picks, misses and metric denominators for all 32 budget tables. Hosted CI was not run. |
| Full check | After an app update interrupted the first run, a complete rerun of `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,933 passed, one skipped and 89 warnings in 6,412.77 seconds, with 92% statement coverage. The Linux-only address-space limit test skipped on macOS. Warnings comprised 88 escape warnings in captured Schema source and one Starlette deprecation. |

## Ordered provider export equality (December 15, 2026)

Started on clean merged `main` at `97c8c8be0ce8ec2108f20b150edc9143afe8b4df`.
Before editing, `make evaluate-export-list` and `make evaluate-data-read-ties`
reproduced the two ULID projections. The earlier analyzer selected
`tests/test_providers_package.py::test_package_exposes_expected_interface`
through its test module and the root initializer in the production-only
pair. It ranked 153rd at score 40. In the full pair the direct test edit
ranked 15th at score 90.

The successor adds a single module edge in each projection. The read
at line 23 points to `ulid/providers/__init__.py` at 1–14 → 1–15.
The exact ordered lists compare equal in the base. In the production-only
head the inserted `MICROSECOND` makes them unequal. In the full head the
test also adds that string and the lists compare equal. The full
recommendation retains its zero-hop evidence. These are static answers
if reached. The upstream code was read as data. ULID remains regression
data with draft labels and independent review pending.

| K | Production-only precision before → after | Recall before → after | Displacement |
| ---: | --- | --- | --- |
| 1 | 1/1 → 1/1 | 1/8 → 1/8 | None |
| 3 | 3/3 → 3/3 | 3/8 → 3/8 | None |
| 5 | 5/5 → 5/5 | 5/8 → 5/8 | The equality reader takes fifth at score 50, moving the affected list type check to sixth. |
| 10 | 5/8 → 6/9 | 5/8 → 6/8 | Both list readers fit. The uncertain `test_api_from_randomness_calls_provider_timestamp` moves to 11th. |

The 211-test full head retains its exact order and top-ten recall of
8/18. The 192 common unchanged definitions exclude the edited reader
on both projections and retain 5/5 recall at five and ten slots. All
199 base tests remain selected without a cap in the isolated projection,
with eight affected, 188 unaffected and three uncertain drafts. No
other score or chosen path changes. All 681 full and 650 isolated
predecessor edges remain intact.

[Exact picks and misses](../datasets/export-equality-v1/BUDGETS.md) ·
[Source proof and limits](../datasets/export-equality-v1/README.md) ·
[Successor receipt](../datasets/export-equality-v1/successor.json)

| Check | Observed result |
| --- | --- |
| Focused regressions | Before implementation 15 failed and 22 passed. Afterward all 197 focused checks passed, including 42 equality tests, the historical preservation chain and the prior tie audit. |
| Historical replays | The v4 re-export, original ULID, package-method, module-fixture, export-list, Multidict, two search ledgers, Trendspyg and data-read audit gates passed with seed 11. Six source gates from export-list through data-read ties also passed with seed 73 and reversed snapshots. The archived analyzer matched the merged entry byte for byte. The prior tie report matched the saved pre-change file. |
| Successor | `make evaluate-export-equality` passed locally and is wired into CI. Seeds 11 and 73 in forward and reversed file order produced the pinned bytes, SHA-256 `24b3197241d2b99a58b0863abf11217d4ceaa2abceb00807b31f20d3b1c30262`. Stable analyzer hashes exclude only `stats.elapsed_ms`. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest reported 3,975 passed, one Linux-only address-space test skipped on macOS, and 89 warnings in 5,632.77 seconds. Statement coverage was 92% overall and 96% in `export_equality.py`. The warnings were 88 escape warnings in captured Schema source and one Starlette deprecation. |

## ULID mock API receiver audit (December 15, 2026)

Started from clean merged `main` at
`fee741a067a9a5a0878ffa6444243ecb4f139935`. Before editing,
`make evaluate-export-equality` reproduced the pinned receipt byte for
byte. The [offline audit](../datasets/ulid-mock-api-v1/README.md) keeps
the engine, scoring, draft labels and historical receipts fixed.
Independent review remains pending. No captured code or tests were run.

The two production-only misses share the function-scoped fixture at
`tests/test_api_api.py:24–29`. The fixture returns a real `Api`. Its
constructor at `ulid/api/api.py:42–49` stores the mock as a provider.
Given ordinary setup, lines 62 and 71 enter `Api.new` at 51–63 in base
and 51–62 in head. The graph records the fixture's constructor call
but lacks the binding from the test parameter to that receiver.

| Whole-head test in `tests/test_api_api.py` | Rank | Score | Evidence |
| --- | ---: | ---: | --- |
| Production only, `test_api_new_calls_provider_randomness` | 13 | 40 | Both revisions, test at 67–73 → test module → `ulid/__init__.py::<module>` via line 9 |
| Production only, `test_api_new_calls_provider_timestamp` | 14 | 40 | Both revisions, test at 58–64 → same module and import |
| Upstream replacement, `test_api_new_calls_provider_new` | 1 | 90 | Direct head edit at 59–66 |

The isolated head keeps the base fixture at 13–21. The changed provider
spec includes `new`, but the fixture only configures component mocks.
The new pair request at `Api.new:61` has no source-proved delegation.
Only the upstream head configures `provider.new` at test line 19 and
replaces both callers with the call at 64. The captured requirements
declare pytest-mock but omit its implementation. Mock behavior, successful
unpacking and assertion outcomes remain unmeasured.

The [receipt](../datasets/ulid-mock-api-v1/audit.json) preserves exact
picks and misses at 1, 3, 5 and 10 slots. At ten, the isolated ranking
retains 6/9 classified precision and 6/8 draft recall, including one
uncertain pick. Full head retains 8/10 and 8/18. All 199 isolated and
211 full definitions remain selected without a cap, with three uncertain
selections in each. The two removed tests and their replacement are
outside the common unchanged population.

| Local check | Observed result |
| --- | --- |
| Focused | 222 passed, including 18 receiver checks covering duplicate and renamed fixtures, competing setup, class and instance replacement, a changed method body, swapped revisions, projection leakage and receipt drift. |
| Historical | All 13 ULID and export gates from v4 re-exports through ordered equality passed with seed 11. Ten source replays passed again with seed 73 and reversed snapshots. Nine regenerated files matched their pinned JSON byte for byte. The full data-read audit matched the SHA-256 in its compact receipt. |
| New replay | `make evaluate-ulid-mock-api` passed locally and is configured in CI. Seeds 11 and 73 with both forward and reversed files produced SHA-256 `1e97703f0dcb19dc5b2608527a7e0a1b1b90f1708d1b9a760849aae9e502a51d`. Both analyzer digests match ordered equality, excluding only `stats.elapsed_ms`. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy, pytest and the TypeScript/Vite build. Pytest recorded 3,993 passed, one Linux-only address-space check skipped on macOS, 89 warnings and 92% statement coverage in 5,580.49 seconds. Warnings comprised 88 captured Schema escape warnings and one Starlette deprecation. |

## Local fixtures returning fresh instances (December 16, 2026)

Started on clean merged `main` at `41420bf07f20e4b324516e0e6c7204ca2f5e8abe`.
Before editing, `make evaluate-ulid-mock-api` reproduced the frozen
[receiver audit](../datasets/ulid-mock-api-v1/README.md) byte for byte.
Both historical ULID gates for ordered equality and the mock audit now
use an [archived entry](../scripts/frozen_v8/export_equality_analyzer.py)
identical to that commit's analyzer. The
[preservation record](../benchmarks/fixture-instances-v1-preservation.json)
links the previous engine hashes to the active implementation. The original
ULID case, draft labels and receipts are unchanged. Independent review is
pending. ULID is regression data. Upstream source was read only as data.

The module-local fixture in `tests/test_api_api.py:24–29` returns a fresh
`Api(mock_provider)`. The initializer stores that argument at
`ulid/api/api.py:49`. In both production-only revisions the first operation
of each test invokes the real method. These calls establish method entry
given ordinary fixture setup. The resolver stops before provider dispatch.
Plugin behavior, mock delegation and runtime outcomes remain unmeasured.

| Production-only test in `tests/test_api_api.py` | Line | Rank | Score |
| --- | ---: | ---: | ---: |
| `test_api_new_calls_provider_randomness` | 71 | 13 → 1 | 40 → 86 |
| `test_api_new_calls_provider_timestamp` | 62 | 14 → 2 | 40 → 86 |

Both new call edges target `ulid/api/api.py::Api.new` at 51–63 before
and 51–62 after. The original module/import edges remain, as does the
fixture's constructor edge. The isolated graph retains 651 edges and
adds two. The full pair retains 682 and adds three. The removed tests
have before-only calls and no head rank. The replacement at line 64
has an after-only call while direct-edit evidence keeps it first at 90.
Only the unresolved warnings for those invocation sites disappear.

The four earlier resolved callers keep their evidence. Their score rises
from 84 to 86 in the isolated pair and to 87 in the full pair. The
unchanged formula counts six and seven distinct incoming test IDs
respectively. The full graph includes removed callers. Stable ID order
breaks the ties.

| K | Production-only classified precision | Draft recall | Displaced |
| ---: | ---: | ---: | --- |
| 1 | 1/1 → 1/1 | 1/8 → 1/8 | `test_new_returns_ulid_instance` |
| 3 | 3/3 → 3/3 | 3/8 → 3/8 | `test_parse_returns_given_ulid_instance`, `test_github_issue_452` |
| 5 | 5/5 → 5/5 | 5/8 → 5/8 | `test_github_issue_463`, `test_package_exposes_expected_interface` |
| 10 | 6/9 → 8/9 | 6/8 → 8/8 | `test_uuid_v4_new`, `test_all_defined_expected_methods` |

The last two isolated picks are the uncertain `test_ulid_new` benchmark
and the draft false positive `test_uuid_v1_new`. The full head retains all
four budgets, including 8/10 precision and 8/18 recall at ten. The 192
common unchanged tests retain their picks and 5/5 recall at five and ten.
Uncapped selections remain 199/199 isolated and 211/211 full with three
uncertain selections each.

[Source proof](../datasets/fixture-instances-v1/README.md) ·
[All picks, misses, scores and ranks](../datasets/fixture-instances-v1/BUDGETS.md) ·
[Successor receipt](../datasets/fixture-instances-v1/successor.json)

| Local check | Observed result |
| --- | --- |
| Focused | Six regressions failed and 34 controls passed before implementation. The final focused run passed 266 tests including fixture instances, historic audit and preservation checks. |
| Historical | All 14 historical gates from v4 re-exports through the ULID mock audit passed with seed 11. Eleven historical source replays also passed with seed 73 and reversed snapshots. The regenerated reports matched their receipts, including the full data-read report digest. |
| Successor | `make evaluate-fixture-instances` passed locally and is wired into CI. Seeds 11 and 73, each with forward and reversed file order, reproduced the pinned bytes for the successor, mock audit and ordered equality. The successor SHA-256 is `7b340bb4d2922812912126fbca479d40dbea897144300ba7ef5372cfac2d928d`. Stable report digests exclude only `stats.elapsed_ms`. The published budget rows were checked against the receipt. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy and the TypeScript/Vite build. Pytest recorded 4,036 passed, one Linux-only address-space test skipped on macOS and 89 warnings in 5,703.34 seconds. Statement coverage was 92% overall and 96% in `fixture_instances.py`. The warnings were 88 captured Schema escape warnings and one Starlette deprecation. |

## Cacheout transfer of local fixture-instance evidence

The reference was clean merged `main` at
`39cbf83ca459101abea0fe6301bd26e7da973adf`. The ULID fixture-instance
gate reproduced its pinned successor before selection. ULID remains
regression data. The [protocol](../datasets/real-fixture-instances-v1/PROTOCOL.md)
specified 12 unused repositories, a first-parent walk of at most 200
changes each and a first-eligible stop. The
[ledger](../datasets/real-fixture-instances-v1/search.json) records 59
exclusions followed by the selected Cacheout change. The earlier apparent
match at pair 24 exposed every sibling to changed construction.

Both complete supported snapshots contain 23 Python files. Their sole
source change is in `src/cacheout/cache.py`. Applying that edit to the base
produces the full head, with zero direct test edits and zero removals.
Both sides have the same 74 discovered definitions. All have source drafts
and ranges frozen before measurement. There were no uncertain labels,
unreviewed IDs, discovery exclusions or parse errors. Independent review
is pending. No upstream code ran and runtime outcomes remain unmeasured.

The byte-identical archived analyzer from `41420bf` and merged `39cbf83`
used the same ULID settings. They produced identical stable reports
(`d7ad44f5a496b992fc2407a544d2b3c59e98d698cf46c9555968458631500270`).
Each of the ten recommendations is a score-30 module/import fallback in
both revisions. `tests/test_cache.py::test_cache_clear` wins the stable-ID
tie. `test_cache_delete_many` ranks third. Its first call at 290 reaches
`Cache.set_many` at 317–326 by source inspection, but neither engine records
that call. The local fixture returns `Cache(timer=timer)` and the test has
a parameter table and four annotated arguments. The resolver excludes
that test shape before method lookup. The same-fixture single-key
`test_cache_add` control remains unselected.

| Budget | Draft precision, both | Draft recall, both | Missed affected | Displacements |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1/1 | 1/11 | 10 | 0 |
| 3 | 3/3 | 3/11 | 8 | 0 |
| 5 | 5/5 | 5/11 | 6 | 0 |
| 10 | 10/10 | 10/11 | 1 | 0 |

Uncapped results are 10 TP, 0 FP, 1 FN and 63 TN. The missed FIFO
identity test observes the new helper names through inherited member
enumeration without entering either helper. The changed method's
callers are all selected, with no improvement in evidence or ranking.

[Source trace and exact budget IDs](../datasets/real-fixture-instances-v1/README.md) ·
[Engine and input hashes](../datasets/real-fixture-instances-v1/freeze.json) ·
[First measurement](../datasets/real-fixture-instances-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 167 tests passed across the Cacheout gate, local fixture instances, ULID mock audit, module fixtures and export equality. Controls cover damaged source, license, labels, search order, engine identity, one-sided evidence, wrong call sites, sibling attribution and measurement drift. |
| Offline | 26 existing Make targets passed, including authored evaluation, v4 re-exports, v8 descriptor fixtures, v9 and cached registration, fixture getter, marks, receivers and stream gates, held-out and bound aliases, ULID and export gates. The ULID fixture, mock audit and export equality reports also matched pinned bytes with seed 73 and reversed inputs. |
| Fresh gate | `make evaluate-real-fixture-instances` passed locally. Seeds 11 and 73 with forward and reversed snapshot order each matched the first receipt byte for byte. Stable report hashing excludes only `stats.elapsed_ms`. The optional bare-history check confirmed all 60 pairs and changed Python paths. Published picks and misses were checked against both engines. The gate is configured in CI. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy and the TypeScript/Vite build. Pytest recorded 4,048 passed, one skipped, 89 warnings and 92% coverage. |

## Inherited class-member reads on Cacheout

The starting point was clean merged `main` at
`ee4151d163e84115dabd828c34a3a9acea0e5de5`. Before editing,
`make evaluate-real-fixture-instances` reproduced the first receipt
byte for byte. The only uncapped miss was
`tests/test_fifo.py::test_fifo_does_not_override_cache_class`.

In both revisions the test imports standard-library `inspect` at 1
and the two classes at 3. The package binds them at 5–6. The child
imports the identical base at `fifo.py:9` and inherits its members
without overrides at 12–20. The eager enumeration at line 8 reads the
two new functions at head `cache.py:382–389` and `328–330`.
Neither function was present in base. Neither body is called.

The five exclusions at lines 9–16 leave both helper names eligible.
They also leave `__annotations__` eligible. The base declares three
fields at 55–57. The subclass declares none. On the older Python
versions in the captured tox matrix the subclass inherits its base's
annotations. On CPython 3.12 an independent authored example confirmed
that the child and base dictionaries differ by identity and that the
metadata sorts before the private functions. The graph credits the
eager enumeration alone. No assertion result or runtime test outcome
was measured on the captured source.

The successor preserves all 271 previous edges and the exact ten
prior recommendations. It adds 34 both-revision data edges and two
after-only reads. The FIFO test enters at rank 1 with score 41 through
`Cache._delete_many`. Both helper edges are visible. The scoring formula
and report versions are unchanged. All 74 tests are unchanged, so full
and production-only rankings coincide. Cacheout is regression data.
Independent review of the frozen drafts is pending.

| Budget | Displaced affected test in `tests/test_cache.py` | Classified precision, both | Draft recall, both |
| ---: | --- | ---: | ---: |
| 1 | `test_cache_clear` | 1/1 | 1/11 |
| 3 | `test_cache_delete_many` | 3/3 | 3/11 |
| 5 | `test_cache_get_many__ttl_expires_during_call` | 5/5 | 5/11 |
| 10 | `test_cache_values` | 10/10 | 10/11 |

Uncapped TP/FP/FN/TN change from 10/0/1/63 to 11/0/0/63.
Recall increases from 10/11 to 11/11. There are no uncertain labels.

[Source audit and exact ranks, picks and misses](../datasets/inherited-members-v1/README.md) ·
[Successor receipt](../datasets/inherited-members-v1/successor.json) ·
[Preservation record](../benchmarks/inherited-members-v1-preservation.json)

| Local verification | Observed result |
| --- | --- |
| Regressions | Four expected failures and 22 passing controls before implementation. The final focused run passed 203 tests, including 35 inherited-member tests, both fixture comparisons, ULID regressions and historical preservation. |
| Historical | 27 existing Make targets passed with seed 11, including Cacheout, fixture getter, marks, receivers, streams, local fixture instances, ULID, export and authored gates. Both fixture comparisons run the archived analyzer with its original hash. |
| Determinism | The new `make evaluate-inherited-members` gate, original Cacheout comparison, ULID fixture successor and ULID mock audit matched their pinned report bytes with seeds 11 and 73, each in forward and reversed snapshot order. Stable report hashes omit only `stats.elapsed_ms`. The published rank and budget tables were checked against the receipt. The new gate is configured in CI. Hosted CI was not run. |
| Full check | `make check` passed Ruff lint and formatting, strict mypy and the TypeScript/Vite build. Pytest recorded 4,083 passed, one skipped, 89 warnings and 92% coverage. |

## Fresh inherited-member evaluation on Traitlets

The historical Cacheout gate reproduced the FIFO recommendation at
rank 1 and uncapped draft recall of 11/11 before the new search.
[The protocol](../datasets/real-inherited-members-v1/PROTOCOL.md)
specified nine repositories and up to 300 first-parent pairs apiece.
The first eligible change was pair 216 in the fifth repository,
`ipython/traitlets`, after 1,216 exclusions across the search.
Both complete supported snapshots contain 34 Python files. The source
review froze 281 unchanged definitions and one added test before
measurement. Independent review is pending. Upstream files were read
as data only and runtime outcomes remain unmeasured.

The two frozen engines, `ee4151d` and `bb306a7`, produced identical
stable reports. `TestApplication.test_aliases` has constructor calls at
341, 348 and 355 in both revisions. Its retained path is a score-40
module edge at 340 and import at 33. Neither engine follows inherited
allocation to `setup_instance`. The head adds `_get_log_handler` at
configurable.py:458–469. The eager class walk reads it at traitlets.py:229.
The separate instance walk reaches line 1048 after registering the earlier
config observer. The bypass `TestConfigContainers.test_append_extend`
has a score-50 test-module witness at base 498 and head 499. It leads
among unchanged tests. The reader ranks 35th. Including the newly added
`TestLogger.test_logger_adapter` puts that score-90 direct edit first
and moves the two unchanged tests to ranks 2 and 36 respectively.

| Scope | Selected | TP / FP / FN / TN | Precision | Recall | Uncertain in / out |
| --- | ---: | --- | ---: | ---: | ---: |
| Unchanged | 124/281 | 40 / 76 / 0 / 157 | 40/116 | 40/40 | 8 / 0 |
| Whole head | 125/282 | 41 / 76 / 0 / 157 | 41/117 | 41/41 | 8 / 0 |

| K | Unchanged precision / recall | Missed | Whole-head precision / recall | Missed |
| ---: | --- | ---: | --- | ---: |
| 1 | 0/1 and 0/40 | 40 | 1/1 and 1/41 | 40 |
| 3 | 2/3 and 2/40 | 38 | 2/3 and 2/41 | 39 |
| 5 | 2/5 and 2/40 | 38 | 3/5 and 3/41 | 38 |
| 10 | 2/10 and 2/40 | 38 | 3/10 and 3/41 | 38 |

No uncertain test entered a measured budget. No engine displacement
occurred in either ranking. Both rankings use the full change, with the
added test excluded from the unchanged pool. The 76 draft false positives
include 27 configurable and 49 loader tests.

[Ordered search ledger](../datasets/real-inherited-members-v1/search.json) ·
[Source trace, controls and exact picks](../datasets/real-inherited-members-v1/README.md) ·
[First receipt with every missed ID and typed path](../datasets/real-inherited-members-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 118 tests passed across the fresh replay, inherited reads, original Cacheout comparison, fixture-instance successor and ULID audit. |
| Historical | 27 existing targets passed with seed 11, including the original Cacheout and fixture gates, plus the inherited-member predecessor comparison. |
| Offline replay | `make evaluate-real-inherited-members` reproduced both first measurements. A separate local bare-object screen reproduced all 1,217 pairs in reverse input order. |
| Determinism | Seeds 11 and 73 in both snapshot orders reproduced the pinned bytes for Traitlets, Cacheout's two gates, the ULID fixture-instance comparison and its mock audit. Only elapsed time is excluded from stable analyzer digests. |
| Full check | `make check` passed Ruff lint and formatting, mypy on 141 source files, pytest (4,093 passed, one skipped, 89 warnings, 92% coverage) and the TypeScript/Vite build. |

## Inherited reads during instance construction on Traitlets

Started at `ef82534d2b12bf1d1a074b2787588569953cff9a`. Before editing,
`make evaluate-real-inherited-members` and `make evaluate-inherited-members`
reproduced the frozen Traitlets and Cacheout reports. The two directions
of the authored pair and the Traitlets regression then failed on missing
dispatch evidence. The 24 original negative controls passed. A rejected
trace keeps the predecessor's recommendations, including cases where
it had no recommendation.

The [successor](../datasets/construction-members-v1/README.md) traces
`MyApp()` at 341 through allocation and two setup implementations in
both revisions. The earlier observer registers a callback on the fresh
instance. It does not invoke it. Only head reads the new inherited
function at 1048. This is a data dependency. The separate class-creation
lookup at 229 earns no instance credit. An earlier raising descriptor,
an interrupted walk or a changed observer context prevents the proof.

The original 1,809 edges survive. The successor adds 23 calls and 159
data edges supported on both sides, plus 21 head-only data edges.
Twenty draft-affected witnesses move from score 40 to 50 under the
same formula. Among unchanged tests, `test_aliases` moves from 35 to 1
and the sibling `test_append_extend` from 1 to 21. The added logger
test stays first at score 90 in the whole head.

| Scope | K | Affected picks before → after | Affected misses before → after | Displaced | New precision / recall |
| --- | ---: | ---: | ---: | ---: | --- |
| Unchanged | 1 | 0 → 1 | 40 → 39 | 1 | 1/1 and 1/40 |
| Unchanged | 3 | 2 → 3 | 38 → 37 | 3 | 3/3 and 3/40 |
| Unchanged | 5 | 2 → 5 | 38 → 35 | 5 | 5/5 and 5/40 |
| Unchanged | 10 | 2 → 10 | 38 → 30 | 10 | 10/10 and 10/40 |
| Whole head | 1 | 1 → 1 | 40 → 40 | 0 | 1/1 and 1/41 |
| Whole head | 3 | 2 → 3 | 39 → 38 | 2 | 3/3 and 3/41 |
| Whole head | 5 | 3 → 5 | 38 → 36 | 4 | 5/5 and 5/41 |
| Whole head | 10 | 3 → 10 | 38 → 31 | 9 | 10/10 and 10/41 |

Both ten-slot lists displace the affected `test_config_default` and
`test_config_default_deprecated`. No uncertain test enters a measured
budget. Uncapped selection remains 124/281 unchanged and 125/282 on
the whole head, with classified precision of 40/116 and 41/117 and
recall of 40/40 and 41/41. Both include 76 draft false positives and
all eight uncertain tests. These are regression measurements on draft
labels. Independent review is pending and runtime outcomes are unmeasured.

[Exact picks, misses and displacements](../datasets/construction-members-v1/BUDGETS.md) ·
[Ranks, evidence and report digests](../datasets/construction-members-v1/successor.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 157 tests passed across construction reads, inherited members, Traitlets, Cacheout, fixture instances, the ULID audit and preservation checks. |
| Offline | `make evaluate-construction-members` passed alongside 29 historical targets, including the two inherited-member gates, both fixture-instance gates and the ULID mock audit. |
| Determinism | Seeds 11 and 73 with forward and reversed inputs reproduced all six pinned report files byte for byte. Stable analyzer digests exclude elapsed time. |
| Full check | `make check` passed Ruff lint and formatting, mypy on 142 source files, pytest (4,129 passed, one skipped, 89 warnings, 92% coverage) and the TypeScript/Vite build. |

## Eager inherited reads during test-local class creation

Started from clean merged `094e7bae3487fbcc8c296fe687613b0e96f3ff8d`.
Before changes, `make evaluate-construction-members` and
`make evaluate-real-inherited-members` reproduced both historical reports
byte for byte. The authored addition and removal and the pinned
Traitlets regression initially failed on missing reads. The other 25
initial controls passed.

In the two `TestConfigContainers` tests the first class statement defines
`SomeSingleton` at base 559 / 583 and head 560 / 584. Its metaclass
reaches eager enumeration at 818 in both revisions. The earlier
`_config_changed` descriptor returns itself on class access. The helper
fetches the new function at 229 only in head, before any subclass hooks.
This yields data evidence at both the local statement and the lookup.
The separate instance read at 1048 and shared class creation at import
supply no credit for these local statements.

All 2,012 original graph edges survive. There are 38 additional data
edges in both revisions and six head-only edges. Five tests now cite
the new method instead of their test module. Their scores remain 50
because the existing data fan-in bonus is already capped. The bypass
`test_append_extend` stays at 21 among unchanged tests and 22 on the
whole head. The two targets follow it at 22 and 23, or 23 and 24 on
the whole head. Neither returns to the top ten. The other three
changed witnesses retain unchanged-test ranks 46, 53 and 54.

| K | Precision in either pool | Unchanged recall | Misses | Whole-head recall | Misses | Displaced |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1/1 | 1/40 | 39 | 1/41 | 40 | 0 |
| 3 | 3/3 | 3/40 | 37 | 3/41 | 38 | 0 |
| 5 | 5/5 | 5/40 | 35 | 5/41 | 36 | 0 |
| 10 | 10/10 | 10/40 | 30 | 10/41 | 31 | 0 |

The rankings are identical before and after. Uncapped selection remains
124/281 unchanged and 125/282 on the whole head. Classified precision
is 40/116 and 41/117, recall 40/40 and 41/41. Both pools retain 76
draft false positives, zero false negatives, 157 true negatives and
all eight uncertain tests outside the top ten. Traitlets is regression
data. Labels remain drafts, independent review is pending and runtime
outcomes are unmeasured.

[Source trace and proof limits](../datasets/local-class-members-v1/README.md) ·
[Exact picks and missed IDs](../datasets/local-class-members-v1/BUDGETS.md) ·
[Successor evidence and ranks](../datasets/local-class-members-v1/successor.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 194 tests passed, including the earlier interrupted walk, sibling and import-time controls, retained direct evidence, reversed replay and receipt tampering. |
| Offline | `make evaluate-local-class-members` and 30 historical targets passed, including both earlier Traitlets gates, both Cacheout gates, the ULID mock audit and fixture gates. |
| Determinism | Seeds 11 and 73 in forward and reversed snapshot order produced byte-identical pinned reports for the three Traitlets replays, both Cacheout replays, ULID fixture instances and the ULID mock audit. |
| Full check | All `make check` steps passed. Ruff checked lint and formatting, mypy checked 143 source files, pytest reported 4,166 passed, one skipped, 89 warnings and 92% coverage, and the TypeScript/Vite build succeeded. |

## Fresh inherited-reader tie audit on AnyTree

Started from merged `3c9709a0f12c56f9753a56150d8c63fb632f39c6`.
`make evaluate-local-class-members` reproduced the Traitlets score-50
cutoff at 21. `make evaluate-data-read-ties` reproduced the controlled
Trendspyg losses at 1, 3 and 5. Those are prior development cases.

The [predeclared screen](../datasets/inherited-read-ties-v1/PROTOCOL.md)
stopped at the second AnyTree pair after one exclusion. Before analysis,
both 61-file supported snapshots, the first-parent chain, license,
settings, engine hashes and 163 source drafts were frozen. The two
discovery inventories agree. No unreviewed definitions remain.
Independent review is pending. The Graphviz-dependent test remains
uncertain. Static source reachability counts even when the returned
value stays the same. In particular, most tree-building paths consult
a flag with a changed initializer. No upstream code ran.

| Pool | Selected | TP / FP / FN / TN | Uncertain selected | Precision | Recall |
| --- | ---: | --- | ---: | ---: | ---: |
| Unchanged | 138/138 | 135 / 2 / 0 / 0 | 1 | 135/137 | 135/135 |
| Whole head | 163/163 | 160 / 2 / 0 / 0 | 1 | 160/162 | 160/160 |

| K | Precision in both | Unchanged recall | Misses | Whole-head recall | Misses | Direct edits in whole-head picks |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1/1 | 1/135 | 134 | 1/160 | 159 | 0 |
| 3 | 3/3 | 3/135 | 132 | 3/160 | 157 | 0 |
| 5 | 5/5 | 5/135 | 130 | 5/160 | 155 | 2 |
| 10 | 10/10 | 10/135 | 125 | 10/160 | 150 | 5 |

The first pick in both views is `tests/test_cachedsearch.py::test_find`.
All 23 unchanged score-90 calls point to `tests/helper.py::assert_raises`.
Two other unchanged calls score 83. The 25 directly edited definitions
also score 90. No uncertain or unreviewed definition takes a fixed slot.

The `ancestors` and `siblings` root reads are visible in source at
237 / 236 and 246 / 245. Each retained path ends at the test module
with score 50 in both revisions. Removing only the two earlier tied
parent bypasses would admit the first reader at 39–40 unchanged or
64–65 on the whole head. The second reader would enter at 59–60 or
84–85. **No budget shows displacement of an analyzer-witnessed inherited
read.** The graph has neither property edge. Keep the scoring rule and
ID order fixed and investigate that missing evidence first.

[Source audit](../datasets/inherited-read-ties-v1/README.md) ·
[All scores, paths, picks and misses](../datasets/inherited-read-ties-v1/BUDGETS.md) ·
[First measurement](../datasets/inherited-read-ties-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused tests | 65 passed across the new measurement, local-class and earlier tie tests. The 18 new tests include drift, missing read sites, independent edges and ties outside the fixed budgets. |
| Offline replays | `make evaluate` matched its recorded discrepancies. `make evaluate-local-class-members`, `make evaluate-data-read-ties` and `make evaluate-inherited-read-ties` passed. The optional bare history check reproduced both screened pairs. |
| Determinism | All three ranking reports matched their pins byte for byte with seeds 11 and 73, each in forward and reversed file order. The stable analyzer digest excludes only elapsed time. |
| Full check | `make check` passed. Ruff lint and formatting passed, mypy checked 143 files, pytest reported 4,184 passed, one skipped, 89 warnings and 92% coverage, and the TypeScript/Vite build succeeded. |

## Inherited properties on unittest setup receivers

Started from merged `1b6b62c046f3605c64ccbc03dd47151f9712867e`.
`make evaluate-inherited-read-ties` first reproduced the AnyTree receipt
byte for byte. Both root readers initially failed their new getter-path
regressions. The plain receiver, direct-edit and one-sided controls also
lacked property evidence. An existing descriptor exclusion already
recognized the explicitly overridden getter in the small layout.

The two new `module` edges point to the inherited getter definitions.
Both carry before and after evidence from the actual read sites. The
independent setup and module dependencies remain in the graph. All
725 existing edges, all 163 selections and the other 161 retained
recommendations are unchanged. The source proof assumes ordinary
delivery and the audited initialization contexts. No upstream code ran.

| TestConsistency read | Before / after line | Return | Score | Unchanged rank | Whole-head rank |
| --- | --- | ---: | ---: | ---: | ---: |
| `test_ancestors__root1` | 237 / 236 | 347 | 50 → 41 | 41 → 63 | 66 → 88 |
| `test_siblings__root1` | 246 / 245 | 424 | 50 → 41 | 61 → 64 | 86 → 89 |

The selected evidence now ends at a getter with one incoming reader.
The old module received the maximum ten incoming points. With fixed
scoring, the two parent bypasses at 50 now lead by score. No equal-score
bypass costs either reader a slot in the successor.

| Pool | K | Precision | Recall | Affected misses | Changed picks |
| --- | --- | --- | --- | --- | ---: |
| Unchanged | 1, 3, 5, 10 | 1/1, 3/3, 5/5, 10/10 | 1/135, 3/135, 5/135, 10/135 | 134, 132, 130, 125 | 0 |
| Whole head | 1, 3, 5, 10 | 1/1, 3/3, 5/5, 10/10 | 1/160, 3/160, 5/160, 10/160 | 159, 157, 155, 150 | 0 |
| First prior tie, unchanged | 39 | 36/38 | 36/135 | 99 | 0 |
| First prior tie, whole head | 64 | 61/63 | 61/160 | 99 | 0 |

Comparing every prefix of both rankings shows changed picks at K=41–63
unchanged and K=66–88 on the whole head, including the second reader's
old decisive cutoffs. Each replacement exchanges draft positives.
Uncapped precision stays 135/137 and 160/162, recall stays 135/135
and 160/160, and the Graphviz-dependent uncertainty stays selected.
There are no unreviewed definitions. This is regression data with
source drafts pending independent review.

[Allocation, traps and proof limits](../datasets/setup-properties-v1/README.md) ·
[Exact evidence, picks, misses and displacements](../datasets/setup-properties-v1/successor.json)

| Local verification | Observed result |
| --- | --- |
| Focused tests | 115 passed across setup properties, both tie audits, test-local classes and the preservation checks. |
| Offline | All 44 targets passed, including `make evaluate`, three fixture gates, all 39 historical targets from `evaluate-fixed-budget` through `evaluate-inherited-read-ties`, and `make evaluate-setup-properties`. |
| Determinism | Seeds 11 and 73 with forward and reversed file order reproduced the pinned bytes for both AnyTree reports, Traitlets local-class creation and the data-read tie audit. Only elapsed time is excluded from the stable analyzer digest. |
| Full check | `make check` passed. Ruff lint and formatting passed, mypy checked 144 files, pytest reported 4,231 passed, one skipped, 89 warnings and 92% coverage, and the TypeScript/Vite build succeeded. |

## Evidence priority at fixed test budgets

Started at merged `a813844e7dafc0b29b32806e880b0e237a2b8994`. The three
control replays matched their pins before edits. The predeclared search
qualified Webcolors at first-parent pair 154. We froze all 36 discovered
definitions and both ten-file snapshots before ranking. Five methods in
unsupported test filenames are outside the measured universe. Independent
review remains pending and runtime outcomes are unmeasured.

The reader calls the edited `hex_to_rgb` at line 73 of
`tests/test_conversion.py` and independently reads the changed
`IntegerRGB` type at 74. Both revisions have a direct call and a path
through the test module and its import at line 7. The gate validates
both against the captured sources and reproduces 85 points for the call
and 40 for the import. The diagnostic sorts the same recommendations
using the alternate priority while retaining the original evidence.
The reader moves from second to 30th. The HTML conformance bypass moves
from fifth to fourth. Neither analyzer behavior nor tie ordering changed.

| K | Published precision · recall | Fallback precision · recall | Misses, published / fallback |
| ---: | --- | --- | --- |
| 1 | 1/1 · 1/24 | 1/1 · 1/24 | 23 / 23 |
| 2, first swap | 2/2 · 2/24 | 2/2 · 2/24 | 22 / 22 |
| 3 | 3/3 · 3/24 | 3/3 · 3/24 | 21 / 21 |
| 5 | 4/5 · 4/24 | 4/5 · 4/24 | 20 / 20 |
| 10 | 7/10 · 7/24 | 6/10 · 6/24 | 17 / 18 |

The unchanged and whole-head rankings coincide. Both select 24 TP and
12 FP uncapped, with zero FN, TN, uncertain or unreviewed definitions.
Across the 28 changed cutoffs, 20 exchange positives and eight favor the
specific witness over an unaffected alternative. At ten slots that
alternative is `test_normalize_hex`. No cutoff favors the fallback over
an unaffected pick. The higher of the two scores preserves the published
order exactly on this pair.

The AnyTree control restores two 50-point aggregate paths in place of
41-point getter scores. The first exchange replaces one affected test
with another at K=41 unchanged and K=66 whole head. All 23 changed
cutoffs per pool have this same classification. Traitlets ties at 50 on
both paths, with no change in picks. The controls retain one and eight
uncertain selections respectively. No evidence here warrants a separate
scoring experiment. A resolved call has a higher starting score than an
inherited data read, so transfer of the AnyTree priority drop is open.

[Protocol and source audit](../datasets/evidence-priority-v1/README.md) ·
[Exact ranks](../datasets/evidence-priority-v1/RANKS.md) ·
[First report, paths and missed IDs](../datasets/evidence-priority-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused tests | 109 passed across evidence priority, setup properties, inherited-read ties and local classes, including seven new tests. |
| Offline gates | `make evaluate` matched all authored discrepancies. `make evaluate-setup-properties`, `make evaluate-inherited-read-ties`, `make evaluate-local-class-members`, `make evaluate-data-read-ties` and `make evaluate-evidence-priority` passed. The optional bare history check reproduced the 154-pair prefix. |
| Determinism | Seeds 11 and 73 in original and reversed file order reproduced the pinned bytes for both AnyTree reports, Traitlets local-class creation and the new comparison in all 16 runs. Stable analyzer digests exclude only elapsed time. |
| Full check | `make check` passed. Ruff lint and formatting passed, mypy checked 144 source files, pytest reported 4,238 passed, one skipped, 89 warnings and 92% coverage, and the TypeScript/Vite build succeeded. |

## Annotation-aware test impact, offline experiment

Started on clean main at `98abd786de41f91bbf88666d2a4a4bb03450bc49`
(PR #156). Before edits, evidence priority, AnyTree setup properties
and Traitlets local class members reproduced their published rankings and
report hashes. Five Webcolors definitions compare equal after removing
only their immediate parameter and return annotations. Fourteen others
require different type bindings. The isolated projection exchanges five
headers. The complement retains both body edits and all other changes.

The candidate checks the use of the function separately from changes
to definition-time behavior and later metadata reads. It keeps all 27
affected authored examples including five consumers in each annotation
mode. On full Webcolors seven witnesses now continue from the call to the
changed module. HTML falls from fifth to 22nd, valid hex normalization from
11th to 34th and the edited RGB conversion stays second. The top five
cover 5/24 instead of 4/24 and the top ten cover 10/24 instead of 7/24.
The independent initialization fallback keeps all 12 false positives.

| Data, whole head | N | TP / FP / FN / TN, before → after | Selected uncertain |
| --- | ---: | --- | ---: |
| Webcolors full | 36 | 24 / 12 / 0 / 0 → unchanged | 0 |
| Headers only | 36 | 0 / 29 / 0 / 7 → 0 / 0 / 0 / 36 | 0 |
| Remaining edits | 36 | 24 / 12 / 0 / 0 → unchanged | 0 |
| 44 authored pairs | 54 | 27 / 7 / 0 / 0 → 27 / 1 / 0 / 6 | 20 |
| Four fresh pairs | 74 | 45 / 24 / 0 / 0 → unchanged | 5 |

The search stopped after 54 decisions. All four leads qualified in
order across Tomli-W and Termcolor. The holdout has 72 unchanged test
definitions with 43 TP, 24 FP, zero FN or TN and five uncertain
selections. Both engines cover 21/43 at ten slots per change and 23/45
including the two direct edits. The unchanged and whole-head populations
have no unreviewed tests. No affected slot was lost in any individual
case at K=1, 3, 5 or 10. Independent review remains pending.

**Keep the rule offline.** None of the four fresh cases qualified for
the exclusion. The next precision target is Tomli-W's 22 module paths
on a typing import used only in a postponed annotation. The other two
Tomli-W changes have independent body or class creation dependencies.
No upstream source was run and no runtime outcomes were measured.

[Results and exact commands](../datasets/annotation-impact-v1/README.md) ·
[Budget picks](../datasets/annotation-impact-v1/BUDGETS.md) ·
[Proof and language references](../datasets/annotation-impact-v1/SEMANTICS.md) ·
[First frozen measurement](../datasets/annotation-impact-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 161 passed across five files, including 52 annotation tests with tampering, revision and drift failures. |
| Replays | All ten existing targets listed in the results passed, including authored, v8, v9, both control chains and evidence priority. `make evaluate-annotation-impact` reproduced all 53 input pairs. A separate bare Git check reproduced the two history prefixes and all four fresh inputs. |
| Determinism | Seeds 11 and 73 in both file orders matched all four saved evaluations byte for byte in 16 runs. Only variable `stats.elapsed_ms` is omitted from each underlying canonical analyzer digest. All 682 historical corpus, benchmark and dataset files matched their starting Git blobs. |
| Cost | Six trials per engine and input. Median full Webcolors time rose from 152.065 to 317.428 ms with the additional selection pass. Traitlets took 1,506.173 and 1,482.321 ms, with peak RSS 132.41 and 135.19 MiB. [Conditions and individual samples](../datasets/annotation-impact-v1/RESOURCES.md) |
| Full check | `make check` passed on macOS with Python 3.12.0 and Node 24.2.0. Ruff passed, mypy checked 144 files, pytest reported 4,290 passed, one Linux-only skip, 89 warnings and 92% coverage, and TypeScript and Vite built successfully. Dashboard behavior did not change. Browser E2E and hosted CI were not run. |

## Postponed typing imports through package re-exports

Started on clean merged main at `03c7d9d0e59f47da621cc0dd3c0177c9d8406149`
(PR #157). Before edits, `make evaluate-annotation-impact` reproduced
`a9663dfa818a003c01fa764364841bdf229a47ff39a0a54615f133ad792b54cc`
and `make evaluate-evidence-priority` reproduced
`2f320ead12970d0fc29e86a6564f19ac5a33832de2d94ce56e38b2985a32d091`.
The four source pairs and their draft labels remain pinned in the
original audit. They are development data in this separate replay.

**Release decision — keep the candidate offline.** The source proof
removes the 22 unnecessary Tomli-W IO selections. The changed typing
name at line 8 is used only in the postponed field at 30. Both
revisions re-export the same two functions at package line 4. One
test calls `dump` and 21 call `dumps`. All baseline paths are conservative
three-hop dependencies on writer initialization with score 30.
The Mapping body checks, changed NamedTuple field evaluation and
Termcolor selections retain exact evidence.

| Whole head | Definitions | TP / FP / FN / TN, baseline → candidate | Uncertain selected |
| --- | ---: | --- | ---: |
| Tomli-W IO | 22 | 0 / 22 / 0 / 0 → 0 / 0 / 0 / 22 | 0 |
| Tomli-W Mapping | 22 | 21 / 1 / 0 / 0 unchanged | 0 |
| Tomli-W future annotations | 20 | 20 / 0 / 0 / 0 unchanged | 0 |
| Termcolor RGB | 10 | 4 / 1 / 0 / 0 unchanged | 5 |
| 57 authored controls | 63 | 15 / 6 / 0 / 0 → 15 / 0 / 0 / 6 | 42 |
| Fresh Tomli | 13 | 0 / 13 / 0 / 0 unchanged | 0 |

The predeclared search covered 1,752 decisions in 12 histories.
Only one of four leads met the sample rules. The other three exceeded
80 discovered tests. The frozen candidate first rejects Tomli's
additional package files. Relative imports, an exception class mutation
and the test package alias also exceed its scope. All 13 four-hop
paths survive. The fresh sample has no affected tests, so recall is
undefined. The independent authored signature reader retained its
witness. No case lost an affected slot at K=1, 3, 5 or 10 in either the
unchanged or whole-head population. No affected or uncertain selection
was lost. Independent review remains pending. All upstream material
was handled as data.

[Search, resources and per-case budgets](../datasets/postponed-imports-v1/README.md) ·
[Tomli-W call sites](../datasets/postponed-imports-v1/PROOF.md) ·
[Fresh rationales](../datasets/postponed-imports-v1/labels.json) ·
[Exact IDs and revision evidence](../datasets/postponed-imports-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 69 passed in the two new files. The combined run with annotation impact and evidence priority passed 128 tests, including one-sided evidence loss, positive controls, drift checks and a single analysis per candidate invocation. |
| Replays | `make evaluate` matched all recorded discrepancies. Both previous gates passed again. `make evaluate-postponed-imports` reproduced 62 cases with SHA-256 `bcf27ca9579dd8ce87e6bf39f96b0e5cfd5180a2b8d1938fedf20865c5a0a2fb`. The optional bare history replay reproduced the search decisions. |
| Determinism | Seeds 11 and 73 in original and reversed file order matched the saved bytes of all three reports in 12 runs. Underlying stable analyzer hashes omit only elapsed time. All 701 original corpus, benchmark and dataset files matched the starting Git blobs. |
| Resources | Six measured trials per engine after warmup. Median Tomli-W IO time rose 14.12% (93.044 → 106.182 ms), below the 20% budget. Traitlets varied by −5.405% (1,746.789 → 1,652.372 ms), within 10%. Neither maximum process peak grew. Both passed the 12 MiB allowance. |
| Full check | `make check` passed on macOS with Python 3.12.0 and Node 24.2.0. Ruff lint and formatting passed, mypy checked 144 files, pytest reported 4,359 passed, one skipped, 89 warnings and 92% coverage. TypeScript and Vite built successfully. Dashboard behavior was unchanged. Browser E2E and hosted CI were not run. |

## Test-package aliases, sibling imports and initialization

Started on clean merged main at `ccd461850542694334496d098747b58a8265ca9a`
(PR #158). Before edits, `make evaluate-postponed-imports`,
`make evaluate-annotation-impact` and `make evaluate-evidence-priority`
matched their pinned first results byte for byte. Tomli is regression
data here. This comparison isolates the four-hop rule against the shipped
analyzer. The prior three-hop candidate retains its own separate replay.

**Keep the rule offline.** The candidate removes all 13 Tomli typing
recommendations. Its primary search screened 4,684 first-parent pairs
across 24 unrelated histories. None of four structural leads re-exported
the edited function. Three also exceeded the test cap. The validation
sample is empty, so fresh transfer is unmeasured. Humanize, the sole
in-limit lead, is a separate preservation control. Its private helper
has a first-ranked resolved call while all 12 draft positives reaching
moved regex imports keep their recommendations.

The original Tomli selections all score 20 via test method, test
module, test initializer, production initializer and parser. Two
methods call `load`, ten call `loads` and one checks the exception's
module. Changing only the package assignment retains that reader at
rank 7 with score 23. No case loses an affected or uncertain selection
or an affected slot at K=1, 3, 5 or 10 in either population.

| Whole head | Definitions | TP / FP / FN / TN, baseline → candidate | Uncertain selected |
| --- | ---: | --- | ---: |
| Tomli typing | 13 | 0 / 13 / 0 / 0 → 0 / 0 / 0 / 13 | 0 |
| Tomli assignment control | 13 | 1 / 12 / 0 / 0 unchanged | 0 |
| Four Tomli-W and Termcolor pairs | 74 | 45 / 24 / 0 / 0 unchanged | 5 |
| 73 authored fixtures | 225 | 10 / 20 / 0 / 0 → 10 / 0 / 0 / 20 | 195 |
| Humanize boundary control | 43 | 12 / 31 / 0 / 0 unchanged | 0 |

Independent review remains pending. All upstream material was handled
as data. Recall is undefined on the Tomli typing change because there
are no draft positives.

[Source observations and proof](../datasets/test-package-alias-v1/TRACE.md) ·
[Search, controls and per-case budgets](../datasets/test-package-alias-v1/README.md) ·
[Exact IDs, scores and revision evidence](../datasets/test-package-alias-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 16 new tests passed. The combined run with postponed imports, annotation impact and evidence priority passed 144 tests. |
| Replays | `make evaluate` matched the authored discrepancies. All three historical targets passed again. `make evaluate-test-package-alias` reproduced 80 cases with SHA-256 `1d19cdc1538854a64be341c07e3192a83d298baec032faf01ff3326e17736058`. The optional bare Git replay reproduced the ledger, exports and exclusion counts. |
| Cost | Six alternating trials after warmup. Tomli median time rose 12.152% (216.659 → 242.988 ms), within 20%. Traitlets rose 0.092% (1,475.228 → 1,476.579 ms), within 10%. Both passed the 12 MiB additional peak RSS allowance. |
| Determinism | Seeds 11 and 73 with original and reversed file order matched the saved bytes of all four reports in 16 runs. All 712 historical corpus, dataset and benchmark files matched their starting Git blobs. |
| Full check | `make check` passed on macOS with Python 3.12.0. Ruff lint and formatting passed, mypy checked 144 files, pytest reported 4,375 passed, one skipped, 89 warnings and 92% coverage. TypeScript and Vite built successfully. Dashboard behavior was unchanged. Browser E2E and hosted CI were not run. |

## Private calls and guarded typing imports

**Decision — keep the candidate offline.** This experiment started on
merged main at `039d94b5c0588215b41a0ee3f020a76c6aafdd16`. The
test-package-alias, postponed-import and annotation-impact receipts
reproduced byte for byte before editing. The new replay compares
the shipped analyzer to one guarded-import rule. It preserves prior
inputs, draft labels and evidence. Independent review remains pending.

Both calls in `tests/test_time.py::test_date_and_delta` inspect
ordinary return pairs. The unchanged default, datetime operations
and conversion fallback do not use the moved Any import. An independent
module dependency survives. The original resolved witness at rank 1
and score 83 becomes a conservative witness at rank 18 and score 40.
The new first pick, `tests/test_i18n.py::TestActivate.test_en_locale`,
is also draft-unaffected. All 12 affected regex callers survive.
Precision and recall at K = 1, 3, 5 and 10 are unchanged at 0 and 0,
0 and 0, 1/5 and 1/12, and 2/10 and 2/12 respectively.

| Whole-head sample | Definitions | TP / FP / FN / TN, baseline → candidate | Uncertain selected |
| --- | ---: | --- | ---: |
| Humanize full | 43 | 12 / 31 / 0 / 0 unchanged | 0 |
| Humanize annotation only | 43 | 0 / 15 / 0 / 28 unchanged | 0 |
| Humanize companion edits | 43 | 12 / 31 / 0 / 0 unchanged | 0 |
| 26 guarded-import controls | 31 | 13 / 4 / 0 / 0 → 13 / 0 / 0 / 4 | 14 |
| Tomli typing and separate assignment control | 26 | 1 / 25 / 0 / 0 unchanged | 0 |
| Four Tomli-W and Termcolor pairs | 74 | 45 / 24 / 0 / 0 unchanged | 5 |
| 73 previous authored fixtures | 225 | 10 / 20 / 0 / 0 unchanged | 195 |

The two projections isolate the effect of the helper header while
preserving its bindings. Recall is undefined on the annotation-only
projection. In the mixed authored edit the surviving resolved call
points to the independently changed body. Actual metadata consumers
remain selected. Neither population loses a protected selection or
an affected budget slot in any case.

The [predeclared search](../datasets/guarded-typing-v1/PROTOCOL.md)
exhausted 8,136 consecutive pairs in 44 histories. No private
function matched the structural screen for caller review. A fresh
false-positive removal is therefore unmeasured. The four authored
removals and the rank change cannot establish transfer.

[Humanize trace](../datasets/guarded-typing-v1/TRACE.md) ·
[Proof and limits](../datasets/guarded-typing-v1/README.md) ·
[All 108 cases at fixed budgets](../datasets/guarded-typing-v1/BUDGETS.md) ·
[Exact IDs and revision evidence](../datasets/guarded-typing-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused | 18 new tests passed. The combined run with guarded writes, test-package aliases, postponed imports and annotation impact passed 175 tests. |
| Replays | `make evaluate` matched all recorded discrepancies. All three historical targets passed again. `make evaluate-guarded-typing` reproduced 108 cases with SHA-256 `ba688e9693f80ea6ee645d3a010d00de570800233218495b64934ba801714fe8`. |
| Resources | Six alternating fresh trials after warmup. Humanize rose 14.351% (284.881 → 325.764 ms), within 20%. Traitlets rose 0.190% (1,440.436 → 1,443.168 ms), within 10%. Both passed the 12 MiB additional peak RSS limit. |
| Determinism | Seeds 11 and 73 with original and reversed file order matched all four receipts in 16 runs. All 724 historical dataset, corpus and benchmark files matched the starting Git blobs. |
| Search | A second traversal of all 44 bare repositories reproduced the 8,136 saved screening decisions exactly. No upstream source was run. |
| Full check | `make check` passed on macOS with Python 3.12.0. Ruff lint and formatting passed, mypy checked 144 source files, and pytest reported 4,393 passed, one skipped, 89 warnings and 92% coverage. TypeScript and Vite built successfully. Dashboard behavior was unchanged. Browser E2E and hosted CI were not run. |

## Initialization dependencies and incidental module fallbacks

**Keep the successor offline.** Starting on merged main at
`b1742f1a1e2214594fd57b46b1caf2902bd204d9`, the guarded-typing,
test-package-alias and postponed-import gates reproduced their
original bytes before editing. The new experiment compares the
shipped and guarded-typing results separately with the incremental
candidate. It verifies all 108 historical cases, two new projections
and 24 new controls. Independent review of the draft labels is pending.

Humanize's English and French-then-None tests read unchanged translation
state. Both guards are false, leaving the os and pathlib imports
inactive. The fallback through activate no longer explains these
callers as well as their independent path through the time module.
Both retain conservative evidence at score 30, ranks 38 and 39.
The two formatter tests reach moved regex imports. The graph lacks
complete public call paths to those operations, so their original
witnesses remain. All 43 full-change recommendations survive, including
all 12 draft positives. The new first pick is still draft-unaffected.

| Humanize full change | K=1 | K=3 | K=5 | K=10 |
| --- | ---: | ---: | ---: | ---: |
| Affected picks, shipped | 0 | 0 | 1 | 2 |
| Affected picks, guarded typing | 0 | 0 | 1 | 2 |
| Affected picks, successor | 0 | 1 | 2 | 3 |
| Successor precision | 0/1 | 1/3 | 2/5 | 3/10 |
| Successor recall | 0/12 | 1/12 | 2/12 | 3/12 |

The isolated guard view loses four draft false positives and retains
39. Its recall is undefined. The companion-only view retains all 43
recommendations and the previous witnesses. The 24 controls retain
six affected and 16 uncertain selections and remove four ordinary
callers. Neither reference loses a protected selection or an affected
slot in either pool in any case.

The [bounded search](../datasets/initialization-impact-v1/PROTOCOL.md)
covered 8,136 pairs from 44 repositories. No guard exchange or
observable state edit met the structural requirements. The ten
literal candidates had no direct module-function reader. No eligible
fresh change establishes a false-positive removal. The original
two-reference result, empty transfer sample and measurements are frozen.

[Source and displacement audit](../datasets/initialization-impact-v1/TRACE.md) ·
[Scope and release decision](../datasets/initialization-impact-v1/README.md) ·
[All case budgets](../datasets/initialization-impact-v1/BUDGETS.md) ·
[Exact IDs, replacements and evidence](../datasets/initialization-impact-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Focused | All 21 new tests passed. The combined run with guarded typing, test-package aliases and postponed imports passed 124 tests. |
| Replays | `make evaluate` matched the authored discrepancies. All three historical gates passed. `make evaluate-initialization-impact` reproduced 134 cases with SHA-256 `d17a5d5aee655ba0f5d3768d58d2ed4af84dad67aceebc51ce905e964b0cc3c0`. A second bare-source pass verified all 8,136 decisions. |
| Resources | Six balanced trials per arm after warmup. Humanize rose 10.195% over guarded typing and 26.475% over shipped, within 20% and 35%. Traitlets rose 0.283% and 0.613%, within 10%. Both cases passed the 12 MiB additional peak RSS limits. |
| Determinism | Seeds 11 and 73 and both file orders produced 16 byte-identical comparisons across the four reports. |
| Integrity | All 734 historical dataset, corpus and benchmark files matched their Git blobs at the starting commit. |
| Full check | `make check` passed on macOS with Python 3.12.0. Ruff lint and formatting passed. Mypy checked 144 source files. Pytest reported 4,414 passed, one skipped, 89 warnings and 92% coverage. TypeScript and Vite built successfully. Dashboard behavior was unchanged. Browser E2E and hosted CI were not run. |

## Public formatter exports and reached operations

**Keep the rule offline.** Merged main
`04fbbbce3d080294f34920c5e66796ea43d71c8d` reproduced the initialization,
guarded typing and test-package alias receipts byte for byte before edits.
The [successor](../datasets/formatter-exports-v1/README.md) preserves
all 134 earlier cases and adds 22 controls and the first eligible fresh
change from a bounded 44-project search. All labels remain drafts.

In both Humanize revisions the first assertions at
`tests/test_i18n.py:45,73` call the explicit exports at
`src/humanize/__init__.py:12,21`. The first supplies 10,000,000.
The second converts 38,915,424,000 seconds to 1,234 years and calls
intcomma at time.py:220. Both reach the re binding at number.py:6 → 168
and substitution at 169 → 171. Their new bilateral call witnesses
score 83 and 73, replacing the activation fallbacks. The previous
first pick uses three seconds, 67 seconds and ordinal 5. It keeps
the conservative score of 40 at rank 3. All 43 selections remain,
including all 12 draft positives.

| Affected picks | K=1 | K=3 | K=5 | K=10 |
| --- | ---: | ---: | ---: | ---: |
| Full Humanize, shipped | 0 | 0 | 1 | 2 |
| Full Humanize, initialization | 0 | 1 | 2 | 3 |
| Full Humanize, candidate | 1 | 2 | 2 | 3 |
| Humanize candidate precision | 1/1 | 2/3 | 2/5 | 3/10 |
| Humanize candidate recall | 1/12 | 2/12 | 2/12 | 3/12 |
| Fresh Cachetools, all three | 1 | 3 | 5 | 8 |
| Cachetools precision | 1/1 | 3/3 | 5/5 | 8/10 |
| Cachetools recall | 1/10 | 3/10 | 5/10 | 8/10 |

The [source screen](../datasets/formatter-exports-v1/search.json)
found 45 leads in 8,136 pairs. The first qualified. Both Cachetools
snapshots and 39 draft labels were frozen before measurement.
All three arms selected the same 22 definitions, including all ten
draft positives. Two affected callers of the public cached export
rank 18 and 20. They require proving a returned wrapper's later locked
cache miss. The fresh report hashes match, so neither a new affected
selection nor a ranking gain transferred. There were no lost affected
or uncertain selections and no per-case loss of affected slots in
either pool against either reference.

[Source traces and displacements](../datasets/formatter-exports-v1/TRACE.md) ·
[Ordered picks](../datasets/formatter-exports-v1/PICKS.md) ·
[Per-case precision and recall](../datasets/formatter-exports-v1/BUDGETS.md) ·
[Exact IDs and evidence](../datasets/formatter-exports-v1/first-result.json)

| Local verification | Observed result |
| --- | --- |
| Regressions | The reference failed eight of the first 22 tests. All 40 new tests passed. The focused run with initialization, guarded typing and test-package aliases passed 95 tests. |
| Replays | `make evaluate` matched all authored discrepancies. The three historical targets and `make evaluate-formatter-exports` passed. The latter reproduces 157 cases with SHA-256 `1dc8030e549b29ad81666f8ebbfe629dee7a8288103d215942fb2732b254d1e6`. A second bare-history screen reproduced all 8,136 decisions. |
| Resources | Six balanced measured processes per arm after warm-up. Humanize took 450.831 ms median, +47.288% over shipped and +18.281% over initialization, within +50% and +20%. Traitlets took 1,639.341 ms, −6.335% and +1.894%, within +10% against each. Both passed the additional 12 MiB maximum RSS limits. |
| Determinism | Seeds 11 and 73 with original and reversed file order matched all four receipts byte for byte in 16 runs. A separate local calculation cross-checked 3,768 budget rows and 5,423 edge uses across the three arms. |
| Integrity | All 744 historical dataset, corpus and benchmark files matched their Git blobs at the starting commit. Production source and dashboard files are unchanged. |
| Full check | `make check` passed on macOS with Python 3.12.0. Ruff lint and formatting passed on 427 files. Mypy checked 144 source files. Pytest reported 4,454 passed, one skipped, 89 warnings and 92% coverage in 6,112.15 seconds. TypeScript and Vite built successfully. Dashboard behavior is unchanged. Browser E2E and hosted CI were not run. |

## Returned decorator wrappers and cache writes

Started from clean merged main at
`15f806ba8c3f66dbb4fba82db7d25750a5def6c8`. Before edits,
`make evaluate-formatter-exports`, `make evaluate-initialization-impact`
and `make evaluate-guarded-typing` matched the original 157, 134 and
108 case receipts. The [offline successor](../datasets/returned-wrappers-v1/README.md)
reuses all 157 cases, adds 34 controls and measures one fresh pair.

In both Cachetools revisions the zero-capacity caller at line 135
attempts insertion despite the size error. The mixin misses at 95
and 97 with both concrete caches, then hits at 99. The proof records
the public factory applications at 130 and 91 and the later misses
that reach `decorators.py:39 → 40`. Both callers gain a one-hop
score of 82 and rise from 18 and 20 to 1 and 2. Of the two displaced
method tests, test_locked_nocache bypasses the write and test_locked_nospace
reaches the separate cachedmethod edit. Both remain selected at 11 and
12. All six function callers keep their independent paths.

| Affected picks by case and engine | K=1 | K=3 | K=5 | K=10 |
| --- | ---: | ---: | ---: | ---: |
| Cachetools shipped and formatter | 1 | 3 | 5 | 8 |
| Cachetools returned wrappers | 1 | 3 | 5 | 9 |
| Humanize shipped | 0 | 0 | 1 | 2 |
| Humanize formatter and returned wrappers | 1 | 2 | 2 | 3 |
| Backoff, both populations and all engines | 1 | 3 | 5 | 10 |

The [predeclared search](../datasets/returned-wrappers-v1/PROTOCOL.md)
covered 859 consecutive first-parent pairs across six projects. Of
16 leads, the first three lacked an unchanged reaching and bypassing
pair. Backoff qualified fourth. The candidate was frozen before
opening leads. Source snapshots and all 59 draft labels were frozen
before rankings. Independent review remains pending. A second bare
Git screen reproduced every decision. Upstream source was read as data.

**Keep production unchanged.** The Backoff decorator forwards a new
option and builds a retry wrapper. Sixteen definitions reach the
give-up decision and another sixteen use the edited builder alone.
All three engines already select all 32 draft positives among 50
recommendations. They fill all ten slots with positives even after
excluding the two directly edited tests. Their full report digests
match. The fresh selection or affected-slot gain required against
both references is absent. The positive Cachetools result is a
regression result. No per-case affected count declines at any budget
and no affected or uncertain selection is lost against either reference.

[Revision traces and exits](../datasets/returned-wrappers-v1/TRACE.md) ·
[Exact picks](../datasets/returned-wrappers-v1/PICKS.md) ·
[Per-case precision and recall](../datasets/returned-wrappers-v1/BUDGETS.md) ·
[First result and evidence](../datasets/returned-wrappers-v1/first-result.json) ·
[Resource trials](../datasets/returned-wrappers-v1/resources.json)

| Check | Local observation |
| --- | --- |
| Regressions | Against the formatter reference the first 47 tests had five expected failures. The focused wrapper, formatter, initialization and guarded typing run passed 144 tests including all 65 new tests. |
| Resources | Six measured processes per arm in all orders after warm-up. Candidate median time and change against shipped / formatter were 354.265 ms (+11.690% / +8.930%) for Cachetools, 422.561 ms (+45.183% / −1.449%) for Humanize and 1,482.472 ms (+0.854% / +1.822%) for Traitlets. All time caps and 12 MiB additional peak RSS limits passed. |
| Replay audit | An independent calculation checked the order of 2,082 recommendations, 5,814 evidence-edge uses and 4,608 budget rows across engines and populations, including uncertainty and all displacements. |
| Replays | `make evaluate` matched all recorded discrepancies. All three historical targets and `make evaluate-returned-wrappers` passed. The 192-case successor SHA-256 is `f40043ec2b70909d67ed37916e87bf4dab3163b57ea4f2e1ed5b8c0d3572e818`. |
| Determinism | Seeds 11 and 73 crossed with forward and reversed snapshot file order produced byte-identical copies of all four receipts in 16 runs. |
| Integrity | All 757 prior dataset, corpus and benchmark files matched the starting Git blobs. The analyzer and dashboard source trees are unchanged. |
| Full check | `make check` passed locally on macOS with Python 3.12.0. Ruff lint and formatting passed on 437 files and mypy checked 144 source files. Pytest reported 4,519 passed, one skipped, 89 warnings and 92% coverage in 6,384.62 seconds. TypeScript and Vite built successfully. Dashboard behavior is unchanged. Browser E2E and hosted CI were not run. |

## Retry decorator setup and later give-up decisions

Started from clean merged main at
`6cf3101ce24371d3db205c5ac59f1accdc8da7a2`. Before edits,
`make evaluate-returned-wrappers`, `make evaluate-formatter-exports`
and `make evaluate-initialization-impact` reproduced the original
192, 157 and 134 case reports byte for byte. The
[retry successor](../datasets/retry-wrappers-v1/README.md) replays all
192 prior cases, 25 additional authored pairs and one fresh change.

On the original Backoff change the sync call at 130 and async await
at 100 both reach the third KeyError. The returned wrappers change
at _sync 118 → 118–120 and _async 162 → 162–164. Default behavior
re-raises. The new false branch returns None. Two successful callers
and two finite wait callers bypass the choice while exercising the
edited builder. These four gain setup witnesses at 84. The two later
decisions score 81 and move from ranks 14 and 36 to 7 and 8.
Existing changed-test witnesses stay first and second.

| Affected picks | K=1 | K=3 | K=5 | K=10 |
| --- | ---: | ---: | ---: | ---: |
| Backoff give-up, all arms and both populations | 1 | 3 | 5 | 10 |
| Cachetools shipped | 1 | 3 | 5 | 8 |
| Cachetools previous and retry proof | 1 | 3 | 5 | 9 |
| Humanize shipped | 0 | 0 | 1 | 2 |
| Humanize previous and retry proof | 1 | 2 | 2 | 3 |
| Backoff limits, all arms and both populations | 1 | 3 | 5 | 10 |

The [protocol](../datasets/retry-wrappers-v1/PROTOCOL.md) used
the twelve unreviewed leads from the prior 859-pair source screen.
The candidate freeze preceded source review. The first three leads
had no later edited operation. The fourth, an earlier Backoff change,
writes synchronous retry limits to closure cells. Coroutine tests
bypass those writes. The full pair, all 59 drafts, search ledger and
resource sample were frozen before measuring recommendations.
A repeat screen using bare Git data matched the original decisions.
Independent label review is pending.

**Keep production unchanged.** The first result improves evidence
on the regression with all 32 affected selections intact. Its six
rank changes with new evidence exchange only affected slots. An
authored setup-only test gains a selection. On the fresh pair all
three reports match, selecting all 59 tests including all 50 draft
positives. Both references already fill all measured slots with
positives. No fresh affected addition or fixed-budget gain occurred.
Across both comparisons no affected or uncertain selection was lost,
and no per-case affected count declined.

[Revision traces](../datasets/retry-wrappers-v1/TRACE.md) ·
[Picks and displacements](../datasets/retry-wrappers-v1/PICKS.md) ·
[Per-case precision and recall](../datasets/retry-wrappers-v1/BUDGETS.md) ·
[First result](../datasets/retry-wrappers-v1/first-result.json) ·
[Resource measurements](../datasets/retry-wrappers-v1/resources.json)

| Check | Local observation |
| --- | --- |
| Regressions | The previous experiment failed eight of the initial 26 tests. All 47 proof tests passed after implementation. The focused run passed 176 tests including all 50 new tests. |
| Resources | Six measured processes per arm in all orders after warm-up. Candidate medians and overhead against shipped / previous were 492.763 ms (+2.704% / +5.722%) on Backoff, 354.118 ms (+9.871% / +0.073%) on Cachetools and 1,563.611 ms (−1.683% / +4.233%) on Traitlets. All time and additional 12 MiB maximum RSS limits passed. |
| Replay audit | Independent calculations verified the order of 2,329 recommendations, 6,344 edge uses and 5,232 budget rows with uncertainty and displacements. |
| Replays | `make evaluate` matched the authored baseline. The three historical targets and `make evaluate-retry-wrappers` passed. The new 218-case receipt has SHA-256 `3784cbb648d100ea1c3ab603fdc66eae26b736965688a36483811038f352c39f`. |
| Determinism | Seeds 11 and 73 crossed with normal and reversed snapshot file order reproduced each of the four receipts byte for byte in all 16 runs. |
| Integrity | All 770 historical dataset, corpus and benchmark files matched the starting Git blobs. Production and dashboard source are unchanged. |
| Full check | `make check` passed locally on macOS with Python 3.12.0. Ruff lint and formatting passed on 447 files. Mypy checked 144 source files. Pytest reported 4,569 passed, one skipped, 89 warnings and 92% coverage in 7,521.69 seconds. TypeScript and Vite built successfully. Dashboard behavior is unchanged. Browser E2E and hosted CI were not run. |

## Retry limits across repeated wrapper calls

**Decision — keep the proof offline.** Starting at merged main
`0fabaf2c95f1df5f74737f90e7f5883c369ee5d6`, the 218-case
[predecessor](../datasets/retry-wrappers-v1/README.md) reproduced its
original bytes before edits. The [successor](../datasets/retry-cells-v1/README.md)
adds 23 authored pairs and one previously unused change. Labels remain
drafts pending independent review. All captured source was read as data.

The Backoff change writes evaluated limits to ordinary wrapper cells.
One invocation can make three attempts but evaluates the limit only
once. The two proved upstream callers each invoke their wrapper once.
With a finite supplier returning 2 then 3, two ordinary calls on one
instance produce 2 then 3 attempts in base and 2 then 2 in head. Two
separate applications and two awaited calls yield 2 then 3 in both.
Only authored controls demonstrate that second invocation. Opaque
clocks or suppliers, rebinding, conditional order and partial evidence
retain the prior recommendation.

The callable and literal Backoff tests improve from ranks 27 and 36
to 1 and 2 at score 82. Every displaced pick was draft-affected.
All three arms still select 50 of 50 positives among 59 recommendations.
The two new real witnesses and seven authored replacements are all
the evidence differences against the predecessor. Uncapped membership
is identical to that reference. The previous Backoff give-up, Cachetools
and Humanize reports are preserved. Across overlapping case/test pairs,
shipped selects 247 affected and 292 uncertain, previous and candidate
each select 248 affected and 292 uncertain. Neither comparison loses
an affected or uncertain recommendation or any affected slots by
case and budget, for either whole head or unchanged tests.

The [predeclared search](../datasets/retry-cells-v1/PROTOCOL.md)
screened 573 first-parent pairs across twelve unused projects. A bare
object replay matched the [ledger](../datasets/retry-cells-v1/search.json).
The first of 52 leads qualified. On Python 3.10 an unchanged Riprova
test drives a decorated coroutine to a changed timeout application.
A separate ordinary decorator test bypasses it. This is a single call,
with no changed closure storage. All three reports match. The affected
caller remains at 15, outside all four budgets. This leaves no fresh
selection or affected slot gain against either reference, even though
the preservation and resource gates pass.

| Both pools and all three engines | K=1 | K=3 | K=5 | K=10 | Uncapped |
| --- | --- | --- | --- | --- | --- |
| Backoff limits, precision · recall | 1/1 · 1/50 | 3/3 · 3/50 | 5/5 · 5/50 | 10/10 · 10/50 | 50/59 · 50/50 |
| Riprova, precision · recall | 0/1 · 0/9 | 2/3 · 2/9 | 2/5 · 2/9 | 6/10 · 6/9 | 9/56 · 9/9 |

[Source and invocation trace](../datasets/retry-cells-v1/TRACE.md) ·
[Selections, misses and displacements](../datasets/retry-cells-v1/PICKS.md) ·
[All per-case metrics](../datasets/retry-cells-v1/BUDGETS.md) ·
[First result](../datasets/retry-cells-v1/first-result.json) ·
[Raw trials](../datasets/retry-cells-v1/resources.json)

| Check | Local observation |
| --- | --- |
| Regressions | The predecessor failed 10 of the initial 24 tests. All 43 proof tests passed after implementation. The focused suite passed 161 tests including the three new replay checks. |
| Costs | Seed 11, one warm-up then six fresh processes per arm in balanced orders. Median analysis against shipped / previous was 259.683 ms (+7.195% / +5.531%) on Backoff limits, 498.675 ms (+6.475% / −2.096%) on Backoff give-up and 1465.011 ms (+0.345% / −0.217%) on Traitlets. All respective 25%, 15% and 10% limits and the additional 12 MiB peak RSS cap passed. |
| Independent arithmetic | Recomputed 2,567 recommendation ranks, 6,923 evidence edge uses and 5,808 budget rows including exact misses, uncertain picks and exits. |
| Receipts | `make evaluate` matched all recorded discrepancies. The new 242-case SHA-256 is `06f6c69cf4023a735e675e6590e0c021a113fdc00ac0910dbeafca5b6c3ea035`. The predecessor remains `3784cbb648d100ea1c3ab603fdc66eae26b736965688a36483811038f352c39f`. |
| Determinism | `make evaluate-retry-cells` and `make evaluate-retry-wrappers` passed. Seeds 11 and 73 crossed with forward and reversed snapshot file order reproduced both original receipts byte for byte in all eight runs. |
| Integrity | All 783 starting dataset, corpus and benchmark files matched their Git blobs. The shipped analyzer and dashboard are unchanged. |
| Full check | `make check` passed locally on macOS with Python 3.12.0. Ruff lint and formatting passed on 457 files and mypy checked 144 source files. Pytest reported 4,615 passed, one skipped, 89 warnings and 92% coverage in 6,522.61 seconds. TypeScript and Vite built successfully. Dashboard behavior is unchanged. Browser E2E and hosted CI were not run. |

## Driven async retries and timeout argument binding

**Keep this candidate offline.** The [261-case replay](../datasets/async-dispatch-v1/README.md)
starts at merged main `2e017a49ad2ea8400378ad9af2d04424a65e0ee0`.
The [retry-cell predecessor](../datasets/retry-cells-v1/README.md)
matched its 242-case receipt before editing. All 242 cases are retained.
The successor adds 18 authored controls and one fresh change. Labels
remain drafts pending independent review. No upstream code was run.

The explicit Python 3.10 scenario follows Riprova’s marked partial
through the public decorator to a fresh async retrier, then follows
the driver into `run`. Base passes an invalid loop keyword to
`asyncio.wait_for`. Head omits it. Both sites are reached. The
proof stops at argument binding and makes no claim that the inner
coroutine starts in head. The 3.9 branch retains the earlier arguments.
Unknown versions, ambiguous receivers and partials, ordinary functions,
constructor-only tests and undriven calls retain their prior evidence.

The constructor-only `test_async_retrier_assestion_error` moves from
first to tenth. The decorated `test_retry_async` moves from 15 to 8.
Seven direct runs, the decorator and the context helper account for
all nine real replacements. The three-hop helper moves from 3 to 9,
leaving that affected test outside K=3 and K=5 even as total affected
coverage rises. All 56 Riprova recommendations survive, including all
nine affected tests and 47 false positives.

| Population and arm | K=1 precision · recall | K=3 | K=5 | K=10 |
| --- | --- | --- | --- | --- |
| Riprova both pools, shipped and previous | 0/1 · 0/9 | 2/3 · 2/9 | 2/5 · 2/9 | 6/10 · 6/9 |
| Riprova both pools, candidate | 1/1 · 1/9 | 3/3 · 3/9 | 5/5 · 5/9 | 9/10 · 9/9 |
| python-aioretry whole head, all | 1/1 · 1/8 | 3/3 · 3/8 | 5/5 · 5/8 | 8/10 · 8/8 |
| python-aioretry unchanged, all | 1/1 · 1/7 | 3/3 · 3/7 | 4/5 · 4/7 | 7/10 · 7/7 |

The [source protocol](../datasets/async-dispatch-v1/PROTOCOL.md)
covered twelve unused repository names. Git transport could not
resolve GitHub. GitHub API objects supplied the complete first-parent
scan and source blobs. The [ledger](../datasets/async-dispatch-v1/search.json)
records 266 pair observations, 228 distinct pairs, 17 leads and two
reviews. The first lacked an unchanged bypass. In the second,
`test_abandon` reaches the edited policy call after an exception and
`test_success` returns before it. Only `test_simple` changes directly.
The [frozen change](../datasets/async-dispatch-v1/aioretry_policy.json)
uses a policy callback after a failed await. The instance timeout
proof has no applicable path. Its report matches both references,
leaving no fresh affected selection or budget gain.

The two additional authored replacements bring the total against
previous to eleven. Uncapped membership matches previous in every
case. Across overlapping case/test pairs, shipped selects 258
affected and 303 uncertain, previous and candidate each select 259
affected and 303 uncertain. No affected or uncertain selection or
per-case affected slot count is lost against either reference.
The two Backoff reports, Cachetools and Humanize match previous.

[Source trace](../datasets/async-dispatch-v1/TRACE.md) ·
[Picks, misses and displacements](../datasets/async-dispatch-v1/PICKS.md) ·
[All precision and recall rows](../datasets/async-dispatch-v1/BUDGETS.md) ·
[First result](../datasets/async-dispatch-v1/first-result.json) ·
[Raw costs](../datasets/async-dispatch-v1/resources.json)

| Check | Local observation |
| --- | --- |
| Regressions | The predecessor failed four of the initial 22 controls. All 35 proof tests passed after implementation. The final focused suite passed 136 tests, including five checks in the new replay module. |
| Review after measurement | Two additional synthetic clients incorrectly gained evidence when an unbound name would prevent entry into a `pytest.raises` block. Both controls failed before restricting these blocks to the fixture form with verified imports. Both passed afterward. The [validator](../scripts/dispatch_validation.py) checks the original bytes and separately pins the one-line guard. Neither control is part of the frozen 261 cases. |
| Resources | Seed 11, one warm-up then six measured processes per engine in all orders. Median analysis and overhead vs shipped / previous were 188.321 ms (+9.367% / +8.655%) for Riprova, 251.613 ms (+9.019% / −0.368%) for Backoff limits and 1447.433 ms (−0.002% / +0.482%) for Traitlets. All respective 25%, 20% and 10% time budgets and the additional 12 MiB peak RSS cap passed. |
| Resources after review | [Separate trials](../datasets/async-dispatch-v1/resources-after-review.json) during the full suite matched every report digest and passed all caps. Medians were 198.777 ms on Riprova (+4.132% / +5.762%), 268.365 ms on Backoff limits (+11.790% / −0.918%) and 1456.223 ms on Traitlets (+0.288% / +0.441%). |
| Independent arithmetic | Recomputed 2,657 recommendation ranks, 7,067 evidence edge uses and 6,264 budget rows including misses, uncertainty and displacements. |
| Receipts | `make evaluate` matched all recorded discrepancies. The 261-case SHA-256 is `612e6ad789b579d7af498605e0544239db0fb81bb599c10b13ebc150bed7bb5c`. The predecessor remains `06f6c69cf4023a735e675e6590e0c021a113fdc00ac0910dbeafca5b6c3ea035`. |
| Determinism | `make evaluate-async-dispatch` and `make evaluate-retry-cells` passed. Seeds 11 and 73 crossed with forward and reversed snapshot file order matched both receipts byte for byte in all eight runs. |
| Integrity | Reconstructed and verified 496 distinct tree objects and 283 Python blobs from the source scan. All 796 historical files in datasets, corpus and benchmarks matched the starting Git blobs. Production and dashboard code are unchanged. |
| Full check | `make check` passed locally on macOS arm64 with Python 3.12.0. Ruff lint and formatting passed on 467 files. Mypy checked 144 source files. Pytest reported 4,655 passed, one skipped, 89 warnings and 92% coverage in 8,674.01 seconds. TypeScript and Vite built successfully. Dashboard behavior is unchanged. Browser E2E and hosted CI were not run. |

## Retry policy calls after a failed await

**Keep the candidate offline.** The [281-case evaluation](../datasets/retry-policy-v1/README.md)
starts from merged main `23006c4c58a024ad25c020b1a51ae0ec10db0e40`.
Before editing, `make evaluate-async-dispatch` reproduced the original
261-case result with SHA-256
`612e6ad789b579d7af498605e0544239db0fb81bb599c10b13ebc150bed7bb5c`.
The new comparison retains all 261 cases, including python-aioretry
as regression data, and adds twenty authored controls. Source labels
remain drafts pending independent review.

The first failed attempt in `test_abandon` passes a failure count
of one to the local policy. Both revisions unpack (False, 0.1).
Head inspects that pair and skips the await. The zero-argument policy
in `test_retry_policy_raises` rejects the supplied argument before it
can return. The proof records invocation alone. The direct edit in
`test_simple` keeps first place at score 90. Successful first attempts
and a failed string lookup retain their module paths. The
[source trace](../datasets/retry-policy-v1/TRACE.md) covers both
revisions and the limits of the one-attempt proof.

| python-aioretry population | K=1 precision · recall | K=3 | K=5 | K=10 |
| --- | --- | --- | --- | --- |
| Whole head, all engines | 1/1 · 1/8 | 3/3 · 3/8 | 5/5 · 5/8 | 8/10 · 8/8 |
| Unchanged, shipped and previous | 1/1 · 1/7 | 3/3 · 3/7 | 4/5 · 4/7 | 7/10 · 7/7 |
| Unchanged, candidate | 1/1 · 1/7 | 3/3 · 3/7 | 5/5 · 5/7 | 7/10 · 7/7 |

Both resolved callers rise from 50 to 71. In the unchanged pool
`test_abandon` stays first and `test_retry_policy_raises` moves from
eighth to second. The affected `test_error_normal_before_retry`
moves into fifth on its original evidence. `test_error_usage` moves
to sixth. The new top five miss only `test_recursive` and
`test_retry_policy_on_exceptions`. The [picks and displacements](../datasets/retry-policy-v1/PICKS.md)
also identify the affected-for-affected exchanges at K=3 in both pools
and K=5 in the whole head. The [metrics](../datasets/retry-policy-v1/BUDGETS.md)
cover every case.

Against the async-dispatch predecessor, seven existing recommendations
gain evidence, two real and five authored. Uncapped membership is
identical. Against shipped there are 66 replacements, twelve inherited
removals and one inherited addition. Across overlapping case/test pairs,
shipped selects 265 affected and 313 uncertain. The two offline engines
each select 266 affected and 313 uncertain. No affected or uncertain
selection is lost. No case loses an affected slot at a fixed budget
in either pool. The production analyzer, scoring and dashboard are
unchanged.

The [predeclared search](../datasets/retry-policy-v1/PROTOCOL.md)
covered 142 distinct first-parent pairs from 16 previously unused
projects. Of these, 95 lacked a changed shared non-test source, 25
exceeded the input bounds, twelve lacked a matching async edit and
five fell outside the test-count bounds. Of the five reviewed leads,
two changed delay or logging behavior without a changed policy call.
The three pytryagain changes lacked an unchanged affected caller.
The [ledger](../datasets/retry-policy-v1/search.json) retains every
exclusion. The [implementation freeze](../datasets/retry-policy-v1/freeze.json)
preceded lead review. The [validation freeze](../datasets/retry-policy-v1/validation-freeze.json)
retains the empty fresh set and source-based drafts. There was no
eligible fresh pair to measure against the two references. This
blocks promotion despite the improvement on the pinned regression.

| Check | Local observation |
| --- | --- |
| Regressions | The predecessor failed eight of 21 initial checks. All 39 proof tests passed after implementation. The focused suite passed 129 tests, including four new replay tests. |
| Resources | Seed 11, one discarded warm-up and six measured fresh processes per engine in all orders. [Medians and overhead vs shipped / previous](../datasets/retry-policy-v1/resources.json) were 77.921 ms (+13.555% / +11.126%) for python-aioretry, 189.008 ms (+8.138% / −0.331%) for Riprova and 1456.110 ms (+0.396% / −2.181%) for Traitlets. The respective 25%, 20% and 10% caps and 12 MiB extra peak RSS limit passed. |
| Independent checks | Recomputed 2,717 ranks, checked 7,170 evidence-edge uses and rechecked 6,744 budget rows including precision, recall, missed IDs, uncertainty and displacements. |
| Source integrity | Re-screened GitHub objects as data and verified 508 distinct tree objects and 275 distinct Python blobs. All 810 historical files in datasets, corpus and benchmarks matched their Git blobs. |
| First result | `make evaluate` matched all recorded discrepancies. The [first 281-case receipt](../datasets/retry-policy-v1/first-result.json) is 9,290,755 bytes with SHA-256 `973e8415dc3ddb44991af445b88c0504d9d013e11f729300818b8d152b1fe023`. |
| Determinism | `make evaluate-retry-policy` and `make evaluate-async-dispatch` passed. Seeds 11 and 73 crossed with forward and reversed snapshot file order matched both original receipts byte for byte in all eight runs. |
| Full check | `make check` passed locally on macOS arm64 with Python 3.12.0. Ruff lint and formatting passed on 477 files. Mypy checked 144 source files. Pytest reported 4,698 passed, one skipped, 89 warnings and 92% coverage in 6,874.84 seconds. TypeScript and Vite built successfully. Dashboard behavior is unchanged. Browser E2E and hosted CI were not run. |

## Policy transfer v1

**Keep the successor offline.** The [353-case result](../datasets/policy-transfer-v1/first-result.json)
records one failed condition. On the untouched Group B change all
four reports are identical, including the weak explanation for a
failed request. The search found eligible source, so this is a measured
transfer gap. No protected selection or affected slot was lost.
There is no production analyzer, API, dashboard or hosting change.

The starting point was clean merged `main` at
`cbc2211ea359aeb624f82ba9a8299b8a894014a5`. Before editing, the
authored evaluation, fixed-budget archive and 242-, 261- and 281-case
gates all reproduced their recorded results. The
[manifest](../datasets/policy-transfer-v1/references.json) pins the
versions, implementation hashes and settings. The separate
[inventory](../datasets/policy-transfer-v1/INVENTORY.md) reconstructs
the historical misses, low-ranked resolved paths, earlier operations
and uncertain picks. The old 142-pair null search remains intact.

### Two blind measurements

[The ordered frame](../datasets/policy-transfer-v1/PROTOCOL.md) used
24 previously unused projects, up to 80 first-parent pairs and four
review leads per project. The [A exclusions](../datasets/policy-transfer-v1/group-a/search.json)
cover 298 pairs and 11 leads. Nine reviews found one qualifying pair.
The [three original engines](../datasets/policy-transfer-v1/group-a-first.json)
selected only the edited definition. Group A then informed development.
After the [successor freeze](../datasets/policy-transfer-v1/freeze.json),
[Group B](../datasets/policy-transfer-v1/group-b/search.json) produced
377 pairs and seven leads. Five reviews found a distinct eligible pair.
Complete supported Python snapshots comprise nine files per side for A
and six for B. Git objects were read as data. Both mechanical ledgers
and captures reproduced from local bare mirrors. The gate needs only
the pinned files. All 97 fresh definitions have draft labels and reasons.
Independent semantic review remains pending. An affected label describes
a source dependency, without establishing a failing test.

| Unchanged pool | Eligible affected | Affected at K=1, 3, 5, 10 | Uncapped precision · recall |
| --- | ---: | --- | --- |
| python-aioretry shipped and async dispatch | 7 | 1, 3, 4, 7 | 7/11 · 7/7 |
| python-aioretry frozen and successor | 7 | 1, 3, 5, 7 | 7/11 · 7/7 |
| aiohttp-retry all references | 33 | 0, 0, 0, 0 | undefined · 0/33 |
| aiohttp-retry successor after development | 33 | 1, 3, 5, 6 | 6/6 · 6/33 |
| HTTPX Retries all engines | 50 | 1, 3, 5, 10 | 50/57 · 50/50 |

Slice A resolves two receiver calls in python-aioretry and adds six
Group A construction paths through the policy options write at
`retry_options.py:35` on each side. Slice B resolves three additional
python-aioretry callers including two using one shared helper edge.
The two receiver calls replace those two helper callers in the unchanged
top five. The five stronger paths add no affected slot over frozen.
C in isolation records nine exits. With the other slices it records
twelve. Only three isolated authored controls lose their fallback.
Registration, initialization or other independent evidence keeps the
four real python-aioretry bypasses. See [proofs and limits](../datasets/policy-transfer-v1/PROOF.md)
and [exact picks](../datasets/policy-transfer-v1/PICKS.md).

The [first blind B result](../datasets/policy-transfer-v1/group-b-first.json)
leaves `test_async_failed_request` at rank 47 unchanged and 53 whole-head.
The GET at 184 → 257 reaches `retry.py:208 → 223` after status 429.
The first-try success at 49 unchanged and 55 whole-head exits before
delay evaluation. Both retain score 50 to the test module and both
exercise changed setup. The [source trace](../datasets/policy-transfer-v1/group-b/TRACE.md)
establishes the missing transport path. All references already select
every affected caller and fill each measured slot with an affected pick.
Seven earlier validation failures remain unaffected picks. Neither
HTTP decision fits the wrapper provider contract. Only A has a new
independent setup path.

### Reproduction and cost

Run `make evaluate-policy-transfer` and
`make compare-policy CASE=aioretry_policy POOL=unchanged BUDGET=5`.
Use `CASE=aiohttp_methods REFERENCE=shipped BUDGET=3` for the
constructor gain. `FORMAT=json` exposes both scorecards, including
missed IDs. The [budget tables](../datasets/policy-transfer-v1/BUDGETS.md)
separate real changes from projections and authored controls. Across
the entire mixed replay the successor selected 355 affected and 348
uncertain definitions on the whole head, and 335 affected and 347
uncertain in the unchanged pool. All 27 uncapped affected misses are
in Group A. These repeated case/test counts do not estimate project-wide
accuracy.

| Check | Observation |
| --- | --- |
| Focused | All 87 new tests passed after negative controls for bindings, drivers, competing paths, missing evidence, altered ranges, search integrity and reference drift. |
| Independent arithmetic | Reconstructed 28,200 pool/budget views, 8,023 arm-level paths, 20,226 edge hops and 1,520 aggregate rows. Checked all 97 new direct-edit flags and 276 fresh edge locations. |
| Resources | [Eight uncached trials per arm](../datasets/policy-transfer-v1/resources.json) after warm-up. Successor medians were 82.651 ms on python-aioretry, 190.678 ms on Riprova and 1,475.332 ms on Traitlets. Maximum overhead over any reference was 16.311%, 8.618% and 2.437%, within 25%, 20% and 10%. Maximum additional peak RSS was 5.25 MiB against a 12 MiB limit. |
| Reference reuse | [Paired six-case study](../datasets/policy-transfer-v1/reuse.json) averaged 21.209 s without reuse and 9.246 s with reuse. Maximum RSS was 130.047 and 124.672 MiB. Repeated stable reports matched byte for byte. New cases, settings, metadata, engines or implementation identity invalidate reuse. |
| First complete measurement | 5,807,723 bytes, SHA-256 `d27615269fa8716de2e0c152e8dea10d0e9a02409d085cdbee045986a5f91367`. [Local guide and decision](../datasets/policy-transfer-v1/README.md). |
| Determinism | Seeds 11 and 73, each with forward and reversed snapshot order, matched byte for byte on the authored, fixed-budget, retry-cell, async-dispatch, retry-policy and policy-transfer gates. Four case comparisons also matched across seeds in both terminal and JSON form. |
| Integrity | All 821 historical files in datasets, corpus and benchmarks matched the starting Git blobs. The original 281-case receipt remains SHA-256 `973e8415dc3ddb44991af445b88c0504d9d013e11f729300818b8d152b1fe023`. |
| Full check | `make check` passed locally in 7,789.888 s. Ruff checked formatting on 503 files and mypy checked 144 source files. Pytest reported 4,785 passed, one skipped, 89 warnings and 92% coverage in 7,787.23 s. TypeScript and Vite built successfully. The dashboard was unchanged. Browser E2E and hosted CI were not run. [Commands, exits and elapsed times](../datasets/policy-transfer-v1/COMMANDS.md). |

## HTTP dispatch v1 and local test review

The [387-case comparison](../datasets/http-dispatch-v1/README.md) starts
from PR #168. The [freeze](../datasets/http-dispatch-v1/freeze.json)
is `c4467bf486e4106cf0b01236d3d0b8560d6063ff1d7d60d4fcce313f218ed049`.
The new [first result](../datasets/http-dispatch-v1/first-result.json)
is 4,118,638 bytes, SHA-256
`86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a`.
The 353 policy-transfer cases, their previous measurements and the
earlier 281-case retry-policy report remain independently digest-checked.
`make audit-accuracy` reconstructs the former inventory from local source,
labels and witnesses. Its receipt hash is
`b3b45f61f99b91a3a3f5385a6f98f1ae829ca2b7e88ca15f04644dcfcb6920ce`.

The two original HTTP pairs are development cases. The combined arm
recovers 25 of 27 additional unchanged aiohttp-retry definitions under
the [stated assumptions](../datasets/http-dispatch-v1/PROOF.md).
On HTTPX Retries it removes seven validation tests and preserves 50/50
unchanged affected picks. The failed async request moves from 47 to 1,
the successful one from 49 to 5. Both retain changed setup. Only the
former reaches the reviewed delay. All original HTTPX budgets already
contain exclusively affected picks. [Source ranges and exclusions](../datasets/http-dispatch-v1/PATHS.md)

The four-case Stage A reference capture precedes development on that
sample. The six-case Stage B source and draft annotations were opened
only after the candidate freeze. All five arms on B retain 243/243
unchanged affected tests, 130/147 unaffected tests and all 18 uncertain
definitions. No unclassified IDs. No fixed budget or uncapped gain over
all four references. The combined arm proves zero of twelve requested
blind operation judgments. The two existing Humanize witness differences
from shipped remain visible. The initial balanced resource trials exceed
time limits on python-aioretry and Riprova. A separate lower-load
repeat passed all three workloads with identical stable output hashes.
The original gate remains binding. **Keep the candidate offline.**
See [decision](../datasets/http-dispatch-v1/DECISION.md),
[all picks and denominators](../datasets/http-dispatch-v1/METRICS.md)
and [exclusions and source verification](../datasets/http-dispatch-v1/screen/README.md).

The [dashboard walkthrough](DASHBOARD_REVIEW.md) documents local-only
comparison import, review limits, navigation, contrast and the actual
reviewed screenshots. In addition to browser coverage, 7,740 exports
from the final pinned result parsed successfully in the compiled
TypeScript validator in 29.069 seconds. That covers 387 cases, both
pools, five budgets and two references, shipped and transfer, versus
combined. The largest formatted file was 1,029,468 bytes. Parser agreement
does not establish source validity. The Python gate verifies the source
and prior receipts. No deployment or independent human review occurred.

All 90 historical workflow evaluation targets passed locally after
restoring the original project metadata pins. Seven historical reports
and the new report matched byte for byte with seeds 11 and 73 and both
snapshot orders. The new reversed seed 73 check also recomputed the
references cold. The candidate remained frozen. `make verify-pilot`
passed twice, most recently in 6.090 s.

The default four-worker `make check` passed in 2,086.871 s before the
last 40 tests were added. The expanded `make check TEST_WORKERS=6`
passed in 1,064.662 s. Ruff checked 535 files for formatting, mypy
checked 144 source files and the web app built. Pytest reported 5,038
passed, one skipped, 116 warnings and 92% coverage in 1,061.30 s.
The skipped Linux address-space test passed independently in a
read-only Linux ARM64 container. `make check-fast` passed 281 tests
and its other checks in 49.655 s.

Web formatting and build passed separately. The default browser
command passed all 333 tests after limiting parallelism to three
workers. In the canonical Linux environment 23 visual comparisons
matched and 72 axe scans reported zero violations. Thirty scans
flagged contrast for manual review. No human assistive technology
study or hosted CI run evaluated this local change.

See [command exits and digests](../datasets/http-dispatch-v1/COMMANDS.md)
and [profile, runtime and memory](../datasets/http-dispatch-v1/PERFORMANCE.md).

## Module initialization, registration and execution v1

The [offline study](../datasets/module-scope-v1/README.md) starts at
merged PR #169, `349c2e7e1c8756c44fe0d5026544d511b19c37f3`.
`make audit-accuracy` and `make evaluate-http-dispatch` reproduced
the earlier inventory and 387-case comparison. The latter matches
`86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a`.
All 895 earlier files under datasets, corpus and benchmarks matched
their starting Git blobs.

Of 135 production and 23 companion draft negatives on 11 historical
pairs, the body proof excludes three Cachetools callers and the
registration proof excludes 13 Backoff callers. Unchanged classified
precision goes from 161/319 to 161/303 and recall stays 161/161.
Whole-head precision goes from 166/324 to 166/308 with 166/166 recall.
All five uncertain picks remain selected. There are two additional
authored exclusions. No real top-ten pick changes relative to HTTP.
The six former HTTP holdouts keep all 130 draft false positives,
243/243 unchanged affected hits and all 18 uncertain selections.
[Full path inventory](../datasets/module-scope-v1/PATHS.md) ·
[Exclusions and proof ranges](../datasets/module-scope-v1/REMOVALS.md)

Both inherited Humanize downgrades remain recorded. Reusing the
verified first call edge restores the resolved witness and score 83.
The HTTP review ranks stay 16 and 12. Sorting again by the repaired
evidence would put each second, dropping one affected pick from the
original's top ten. The projection has no such count loss.

The [source-only search](../datasets/module-scope-v1/screen/TRACE.md)
screened 495 pairs from 14 pinned repositories. The offline check
and the local bare-object reconstruction both passed. Of five eligible
pairs, three have a body edit and bypass control, two change eager
setup. The 99 head definitions include 27 affected, 68 unaffected and
four uncertain. All arms select the same 19 affected and 13 unaffected
whole head, including two directly edited tests. Unchanged precision
is 17/30 and recall is 17/25. Four uncertain tests remain unselected,
none are unclassified. All eight affected misses predate this candidate.
[Exact missed calls](../datasets/module-scope-v1/FRESH.md) ·
[Per-population denominators and saturation](../datasets/module-scope-v1/METRICS.md)

The [first fresh observation](../datasets/module-scope-v1/fresh-first.json)
is 221,698 bytes with SHA-256
`2f1657e655d1b38bc6265f7603ec4d2cda64ee8266397207fa56b0b0a020c48a`.
The complete 392-case [first report](../datasets/module-scope-v1/first-result.json)
is 7,446,495 bytes with SHA-256
`3396021037e5614d68ffb2af9bac4d699a8b9f095c12f5c6d8f69a37fe830e82`.
`make evaluate-module-scope` also emits all 19,600 score views and
23,520 comparisons in `reports/module-scope-picks-v1.json`, SHA-256
`8c4ef3c6eb4180f7b35c6cde78a436afae5e3c2c73925db0c94e41ef1282ac4f`.
An independent arithmetic pass matched every view and comparison,
every HTTP selection's display and both reachable subgraphs. A separate
pass verified all 1,760 shipped witnesses. The [local commands](../datasets/module-scope-v1/GUIDE.md)
support both pools and each requested cutoff.

`make profile-scope` identified repeated index and proof reconstruction.
The first `make benchmark-scope` ran 18 validating warm-ups and 216
measurements in separate processes. Maximum median overhead against
any reference was 23.097% on python-aioretry, 7.028% on Riprova and
0.085% on Traitlets, within 25%, 20% and 10%. The largest additional
peak RSS was 0.891 MiB against a 12 MiB limit.
[Raw trials and interpretation](../datasets/module-scope-v1/PERFORMANCE.md)

After measurement, [adversarial controls](../datasets/module-scope-v1/SAFETY.md)
exposed possible alternate receivers, assertion evaluation and
introspection gaps on authored variants. A separate veto layer passes
all 17 focused safety checks and preserves all 18 recorded exclusions.
The first measurements and predeclared rules remain unchanged.
**Keep this candidate offline.** There is no fresh precision win or
strict affected-count gain. Independent human review remains pending.

Both the HTTP and module comparisons matched their pinned bytes
with seeds 11 and 73, each in forward and reversed file order.
The reversed seed 73 runs recomputed the earlier engines cold. All
four new replays also matched the expanded budget export. Running the
guarded experiment separately on all 392 requests in reverse order
with cold proof reconstruction matched every recorded ledger, order
and signature. The terminal and JSON comparison probes agreed across
seeds. An unknown case returned the expected usage error.

All 28 distinct historical audit and evaluation targets in the
[command log](../datasets/module-scope-v1/COMMANDS.md) passed.
The 162 focused tests passed. `make check-fast` passed its 443 tests,
static checks and both evaluations in 103.870 s. `make verify-pilot`
passed twice, most recently in 3.509 s. The viewer did not change.

The [post-merge run for #169](https://github.com/danielpan01/CodeImpact/actions/runs/51697309740)
failed the first-recommendation viewport assertion in
`web/tests/release.spec.ts:174` on Firefox, WebKit and WebKit Phone.
The first button's observed viewport ratios were 0.799, 0.908 and
0.908, below the required 1.0. Hosted Playwright reported 330 passed
and three failed. Corpus, evidence, retry and UI quality jobs passed.
The run evaluated the merged baseline. No local change was pushed.
Running `cd web && npm run test:e2e -- tests/release.spec.ts:163` with
a temporary output directory passed all five local projects in 39.5 s,
including both phone widths and themes. This focused macOS run does
not resolve the hosted failure. No viewer or browser assertion changed.

The first `make check TEST_WORKERS=6` passed 5,177 tests in
842.718 s before the final safety and CLI controls were included.
The expanded full check passed in 1,017.929 s. Ruff checked all 555
files, mypy checked 144 source files and the web build succeeded.
Pytest reported 5,200 passed, one skipped, 94 warnings and 92% coverage
in 1,015.04 s. The Linux address-space check skipped on macOS passed
separately in a read-only ARM64 container in 1.10 s. The temporary
container was removed and the CodeImpact VM returned to stopped state.

### Release follow-up for the phone viewport

The hosted traces show the first result extending below the 360 × 844
viewport. The release follow-up shortens the review instructions, reduces
spacing above the results on narrow phones, and hides the inactive reset
button there. The controls retain their 44-pixel touch targets. The end-to-end
check still requires the entire first recommendation at scroll offset zero
in both themes and at both phone widths. It also checks the review limit.

The pinned ARM64 Linux browser container passed the focused viewport probe
in Chromium, Firefox, WebKit and WebKit Phone at 360 × 844 and 390 × 844 in
both themes, using the local demo fixture. At 360 pixels the bottom of the
first result moved up 34 CSS pixels in each engine. The container also
passed the original layout in this probe, so the hosted assertion remains
the check for the original environment. Eight reviewed visual baselines
reflect the shorter copy, tighter spacing and changed capture positions.
The separate Ubuntu browser job builds the static assets before verifying
the pilot and running cross-browser tests. Its first run exposed the
build dependency that had previously been supplied by the Python job.

On the release rerun, `make check-fast` passed all 443 tests. A cold
`make evaluate-module-scope` rerun with seed 73 and reversed inputs
reproduced the 392-case report and the extended budget table byte for byte.

## Package exports and ordered registry dispatch v1

This [offline comparison](../datasets/package-dispatch-v1/README.md)
starts at merged PR #170, `c166c103339d0352fd7170f66490bfd911490ed3`.
Before editing, `PYTHONHASHSEED=11 make evaluate-module-scope` reproduced
all 392 cases at
`3396021037e5614d68ffb2af9bac4d699a8b9f095c12f5c6d8f69a37fe830e82`.
The earlier 387-case HTTP digest also reproduced at
`86287ad00c7bd81b5b1ef3bd5934604dc9134625d365adb9c2f2d25e5999905a`.
Those observations remain development data.

### Development and transfer

The [five converter calls](../datasets/package-dispatch-v1/EXPORTS.md)
and [three ordered matches](../datasets/package-dispatch-v1/REGISTRY.md)
all regain bilateral resolved evidence. The URL and spacing controls,
earlier JPEG match and raw JXL return have no new selections. The
four uncertain Filetype definitions remain uncertain and unselected.
The separate [formatter review](../datasets/package-dispatch-v1/FORMATTER.md)
keeps the affected setup, both direct edits and all 13 draft false
positives. The default and TTY receivers alone cannot rule out shared
setup or initialization.

Across the five previous scope holdouts, unchanged recall improved
from 17/25 to 25/25 and classified precision from 17/30 to 25/38.
Whole-head recall improved from 19/27 to 27/27 and precision from
19/32 to 27/40. No false positive was removed relative to scope.
The two newly covered cases had empty orders. No previous scope pick
moved or disappeared. The [all-budget results](../datasets/package-dispatch-v1/METRICS.md)
include the 92 capped comparison cells where older orders select a
different affected ID. There is no affected-count regression, weaker
precise witness or uncapped protected loss against any reference.

The [sealed screen](../datasets/package-dispatch-v1/screen/TRACE.md)
covered 704 adjacent pairs from 20 previously unused projects.
Three changes qualified, with 63 unchanged definitions, 16 affected,
45 unaffected, two uncertain and none unclassified. The [first fresh
comparison](../datasets/package-dispatch-v1/FRESH.md) tied all ten arms
at 14/19 precision and 14/16 recall in both pools. Both missed IDs
are Cucco batch callers. No slice established a fresh proof. None
of the changes exercised a wildcard export or an edited first-match
handler. These are source drafts pending independent review. There
is no observation of runtime failures.

### Reproduction and decision

```sh
make evaluate-package-dispatch
make compare-package CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_avif
make compare-package CASE=scope_image TEST=tests/test_types.py::TestFileType.test_guess_jxl
make compare-package CASE=scope_color CANDIDATE=formatter FORMAT=json
PYTHONHASHSEED=73 make evaluate-package-dispatch PACKAGE_FLAGS='--cold --reverse --verify-only'
```

The fresh receipt has SHA-256
`f57699ea6663a4744a2d4cdc39f5b2dac34119379de346b598e991059fb949d0`.
The full 395-case report has
`6c5a4b836de1d81fbfb323f5cf1c6a9e64224fd365aebdff028345aa8a61c18a`.
The 39,500 scored views and 94,800 pairwise comparisons have
`63680509991bd396efaab9453fa11ccfd66a73711b5e2676f0e97137925f612f`.
A separate data-only check matched all 1,780 combined witnesses to
their edge chains and checked the eight added paths in both revisions.

The [first resource trial](../datasets/package-dispatch-v1/PERFORMANCE.md)
ran 294 measured processes. Maximum median overhead across references
was 20.216%, 8.605% and 0.613% on python-aioretry, Riprova and
Traitlets respectively. The largest additional peak RSS was 1.547 MiB.
All three pass. The predeclared fresh affected-count requirement fails.
Keep the candidate offline and leave production selection unchanged.

Both normal and reversed file order reproduced the sealed bytes in
cold mode with each of seeds 11 and 73. The [command log](../datasets/package-dispatch-v1/COMMANDS.md)
records the original fixture failure, corrected runs, offline replays
and resource trial. The final focused run passed 223 tests.
`make check-fast` passed 666 tests and both evaluation steps.
`make check TEST_WORKERS=6` passed 5,367 tests at 92% reported
coverage and built the web application. The one macOS skip passed
separately on Linux. `make verify-pilot` passed after the build.
All six jobs of the [merged baseline CI run](https://github.com/danielpan01/CodeImpact/actions/runs/51710637894)
passed. Local changes have no hosted run. The CLI and offline
replay are the only new interfaces. No browser behavior changed.

## Fixture-backed batch pipelines v1

The [batch study](../datasets/batch-pipeline-v1/README.md) starts at
merged PR #171, `b9fe7ffbf214805d93c14ffc706233a728cf35cb`.
All six [hosted jobs](https://github.com/danielpan01/CodeImpact/actions/runs/51720703284)
passed on the baseline. The local main and remote main refs matched.
Before changes, `PYTHONHASHSEED=11 make evaluate-package-dispatch`
reproduced the 395-case report with SHA-256
`6c5a4b836de1d81fbfb323f5cf1c6a9e64224fd365aebdff028345aa8a61c18a`.
All old cases, including Cucco, are development data.

### Recovery and controls

[Both new selections](../datasets/batch-pipeline-v1/PATHS.md) have
resolved caller-to-dependency evidence with matching stable IDs in
both revisions. `tests/test_batch.py::TestConfig.test_process_file`
enters at rank 4. `tests/test_batch.py::TestConfig.test_process_files`
enters at rank 5. One authenticated 13-byte file supplies a line for
each. The directory proof uses the first non-recursive call with no
assumption about entry order. Both tests reach the dispatch at
`cucco/cucco.py:131 → 132`. Reaching the protected operation leaves
the exception outcome open. The worker in `test_watch` and
`test_watch_recursive` has no guaranteed event delivery. Neither
uncertain definition enters.

In the earlier three-case sample, both pools move from 14/19 to
16/21 classified precision and from 14/16 to 16/16 recall uncapped.
At K = 1 and 3 nothing changes. At 5, 10 and all, two additional
affected definitions enter in each pool. No existing ID moves or leaves
the package order. No existing explanation changes. The false-positive
count stays at five. The isolated arm shows the same effect against
scope. Combined keeps all five Persian and three Filetype recoveries,
the spacing, URL, JPEG and raw JXL bypasses and the four uncertain
Filetype judgments. The [Colorlog check](../datasets/batch-pipeline-v1/FIXTURE.md#why-colorlog-stays-unchanged)
retains 13 draft false positives. A stored receiver cannot establish
independence from shared logging, initialization and registration.
The explicit formatter path and two direct edits remain selected.

The [metrics](../datasets/batch-pipeline-v1/METRICS.md) report all
nine arms, two pools and five budgets for 397 cases. Comparing
combined against the seven references gives zero uncapped protected
losses, zero affected-count losses at any budget and no weaker
witnesses. Capped substitutions inherited from older orders remain
visible separately. The first report is
`0b80f22199020710032cb492f0698bbca79d653dbafa93c05c8f83cf1df54a46`.
The expanded comparison matrix is
`28849f12e3643d1afdee7c13decd4aa5bb2a09ee55e244b48e39254821868600`.

### First fresh comparison and release

The [source screen](../datasets/batch-pipeline-v1/screen/TRACE.md)
examined 3,580 pairs at 80 unused pins. The 51 leads yielded two
wildcard cases. Valideer also exercises an edited first-match
predicate. No eligible fixture-backed batch case survived. The
[exclusion ledger](../datasets/batch-pipeline-v1/screen/search.json)
remains frozen. The [first measurement](../datasets/batch-pipeline-v1/FRESH.md),
SHA-256 `e8614635bed98d2915175bada6f8782d6e79a5145ad003dcb3eb5de8f3e0ae21`,
contains draft source judgments. Independent human review is pending.
No target ran. No conclusion about generalization of the batch rule
follows from this sample.

Every arm produced the same fresh order. Each cell below is classified
precision followed by recall. There are no uncertain or unclassified
fresh IDs. Valideer saturates K = 1 in both pools. No other fresh
cutoff saturates.

| Pool | 1 | 3 | 5 | 10 | All |
| --- | --- | --- | --- | --- | --- |
| Whole head | 1/1 · 1/19 | 2/3 · 2/19 | 2/5 · 2/19 | 3/10 · 3/19 | 11/63 · 11/19 |
| Unchanged | 1/1 · 1/18 | 1/3 · 1/18 | 1/5 · 1/18 | 2/10 · 2/18 | 10/62 · 10/18 |

All eight affected Split Folders callers are missed. All 52 Valideer
draft false positives stay selected. The comparison records no fresh
precision, recall, ranking or explanation gain. The [uncached trial](../datasets/batch-pipeline-v1/PERFORMANCE.md)
also failed the Riprova time gate (+27.679% against shipped, cap 20%).
Worst median overheads were +21.030% on python-aioretry and +5.425%
on Traitlets, inside 25% and 10%. Maximum RSS differences were
+1.438, +1.719 and +3.156 MiB for python-aioretry, Riprova and
Traitlets respectively, within +12 MiB. **Keep the candidate offline.**
Both the strict fresh affected-count gain and the resource gate fail.

### Local verification

```sh
.venv/bin/pytest --no-cov tests/test_batch_*.py
make check-fast
make check TEST_WORKERS=6
make evaluate-batch-pipeline
make compare-batch CASE=pkg_cucco BUDGET=5
make compare-batch TEST=tests/test_batch.py::TestConfig.test_process_files FORMAT=json
make compare-batch TEST=tests/test_batch.py::TestConfig.test_watch
PYTHONHASHSEED=73 make evaluate-batch-pipeline BATCH_FLAGS='--cold --reverse --verify-only'
make benchmark-batch
make verify-pilot
```

The [command record](../datasets/batch-pipeline-v1/COMMANDS.md)
includes all 24 historical checks and replays. The focused suite
passed 253 tests. `make check-fast` passed 919 tests and both evaluation
steps. `make check TEST_WORKERS=6` passed 5,620 tests at 92% reported
coverage and built the web application. The one macOS skip passed
separately in the read-only Linux environment. The suite reported 94
warnings from the test client and escape sequences in historical
source. The pilot passed again against rebuilt assets.

All four cold replays matched the saved report, matrix and fresh receipt
with seeds 11 and 73 and both snapshot file orders. Separate checks
covered 35,730 scores, 55,580 comparisons and 1,845 paths. All 948
previously tracked data files matched the merge. The local CLI is
the only new reviewer interface. No dashboard behavior changed, so
browser checks were outside this change. The unstaged changes have
no hosted run.

## Exported helper calls and guarded loops v1

The baseline was the clean merge of PR #172 at
`cf2af9e831b58c755d641607c04dfe2f951f6358`. Local and remote main
matched and [baseline CI](https://github.com/danielpan01/CodeImpact/actions/runs/51733974166)
passed all six jobs. Before edits, `PYTHONHASHSEED=11 make evaluate-batch-pipeline`
reproduced the 397-case report with SHA-256
`0b80f22199020710032cb492f0698bbca79d653dbafa93c05c8f83cf1df54a46`.
All 397 cases entered the development set. Historical receipts remain
separate from this [offline comparison](../datasets/exported-helper-v1/README.md).

### Recovery and retained recommendations

The [eight unchanged Split Folders tests](../datasets/exported-helper-v1/GUARD.md)
gain their missing call to the package export. Every possible first
class reaches the existing helper's comparison at line 249 in both
revisions. The ordinary input provides 11 and 9 files, the prefix
input 5 and 4 complete groups. The unbalanced request for 10 can
fail on the first class. No comparison changes truth value on these
inputs. The authored equality case distinguishes reach from a changed
outcome. The invalid input and ratio controls gain no evidence.

Relative to the frozen batch order, helper and combined gain
1, 3, 5, 8 and 8 affected picks at 1, 3, 5, 10 and all in each pool.
The former two-case batch sample goes from 11/63 classified precision
and 11/19 recall to 19/71 and 19/19 for whole heads. Unchanged tests
go from 10/62 and 10/18 to 18/70 and 18/18. The numerator increased.
Zero draft false positives were removed or introduced. Earlier ranks
and evidence are preserved, including both Cucco, five Persian and
three Filetype recoveries. The two watcher and four Filetype uncertain
judgments remain. The HTTP and scope vetoes remain in force.

[Valideer's three traces](../datasets/exported-helper-v1/FACTORY.md)
are diagnostic only. The front-inserted factory list accepts the local
function at Condition, but accepts the classes int and float earlier
at Type. In both revisions the parser path is independent of the
companion test module. Its added import and registration of a new
method leave collection and setup isolation unresolved. All 52 draft
false positives remain, as do all 11 affected definitions.

### First fresh result

The [predeclared search](../datasets/exported-helper-v1/screen/PROTOCOL.md)
covered 3,386 pairs across 80 pinned histories. Two exported-helper
changes and two file pipelines qualified. Each has an unchanged
source witness and independent bypass. Poyo uses a parametrized
fixture. Readsql passes a file path through a nested helper. The
[trace and exclusions](../datasets/exported-helper-v1/screen/TRACE.md)
describe the source-only review, including the discarded overlapping
history. Both groups filled. No new case replicated the particular
directory-count shape. These are 100 draft source judgments pending
independent review, with no target imports, installations, checkouts
or executions.

After the implementation, eight references, labels, protocol and
decision rules were frozen, the [first result](../datasets/exported-helper-v1/FRESH.md)
tied all eleven arms on all four cases at every cutoff. Whole-head
precision and recall were 39/45 and 39/49 uncapped. Unchanged results
were 38/44 and 38/48. Partial JSON Parser accounts for all ten affected
misses and all three unselected uncertain definitions. Four Poyo and
two Readsql draft false positives remained. There is no fresh recall,
ranking, precision or operation evidence gain. See the [budget tables](../datasets/exported-helper-v1/METRICS.md)
for denominators, saturated cutoffs and inherited substitutions.

### Performance and decision

The [fresh-process trial and profile](../datasets/exported-helper-v1/PERFORMANCE.md)
preserve the earlier +27.679% Riprova observation. The prior package
median already exceeded shipped by 47.531 ms. The batch projection
on a fixed parent without a capture cost 14.310 µs of CPU and did
no fixture proof work. Inherited analysis includes 162 AST parses
versus 76 shipped. Validation independently rebuilds both indexes
outside the timer. The substantial timing variation precludes assigning
the entire old 19.819 ms package-to-batch difference to a particular
cause. Local reuse of verified provider syntax reduced Split Folders
inspection from 427.943 to 194.251 ms of CPU with identical proofs.
Release trials remained uncached.

| Workload | Combined median ms | Worst time increase | Limit | Largest RSS increase MiB |
| --- | ---: | ---: | ---: | ---: |
| python-aioretry | 81.351 | +25.631% vs async | +25% | 0.422 |
| Riprova | 293.991 | +24.635% vs HTTP | +20% | 2.547 |
| Traitlets | 1538.507 | +1.568% vs transfer | +10% | 4.562 |

Riprova was +16.175% against shipped in this trial. The limit applies
against every reference. All memory comparisons passed the +12 MiB
cap. In the separate active Cucco trial, uncaptured batch took
183.393 ms, captured batch 654.141 ms and combined 663.646 ms.
**Keep the candidate offline.** The strict fresh gain and two time
limits failed. Production selection, ranking and schemas are unchanged.

### Local verification

The [command log and hashes](../datasets/exported-helper-v1/COMMANDS.md)
cover the baseline, accuracy audit and 23 other historical evaluations.
The 290 focused checks and 1,209 tests in `make check-fast` passed.
The fast target also ran both standard evaluations. Reproduce the new
study and inspect the two traces from the repository root.

```sh
make evaluate-exported-helper
make compare-helper TEST=tests/test_split.py::test_split_fixed_oversample_unbalanced FORMAT=json
make compare-helper CASE=batch_factory CANDIDATE=factory TEST=valideer/tests/test_validators.py::TestValidator.test_int
make benchmark-helper > /tmp/codeimpact-helper-trial.json
make profile-helper > /tmp/codeimpact-helper-profile.json
```

The report SHA-256 is
`6dbb108efdbe16e7cd555a24612f87edbec8772d679b1ecc482cec34f8ff8e3e`.
Independent checks covered 44,110 scores, 96,240 comparisons, 1,898
paths and 343 detail views. All 971 tracked historical data files
matched their Git objects. The comparison tool is local. No dashboard
behavior changed, so browser checks were outside this change.

All four cold replays matched the report, budget matrix and first
fresh result with seeds 11 and 73 in both file orders. The full
`make check TEST_WORKERS=6` run passed 5,910 tests with 92% reported
coverage and built the web application. The one macOS skip passed
separately under Linux. The 116 warnings concerned the test client
and invalid escape sequences in historical source. `make verify-pilot`
passed before and after the rebuild. These changes have local checks
only.

## Argument-sensitive helper dispatch v1

[Release record](../datasets/argument-dispatch-v1/README.md) ·
[All commands, hashes and source checks](../datasets/argument-dispatch-v1/COMMANDS.md) ·
[Per-population results](../datasets/argument-dispatch-v1/METRICS.md)

The starting tree was clean on merged PR #173, commit
`71efba0d17e3d36705642d71df3f1c4d9c33b825`. All six jobs in its
[hosted run](https://github.com/danielpan01/CodeImpact/actions/runs/51780225926)
passed. Before edits `PYTHONHASHSEED=11 make evaluate-exported-helper`
reproduced the 401-case report and hashes above.

The [development traces](../datasets/argument-dispatch-v1/PATHS.md)
recover ten unchanged parser IDs, remove two Readsql and four Poyo
draft false positives, and preserve the old bypasses and uncertainty.
The exported-helper sample moves from 39/49 to 49/49 affected picks
whole-head and 38/48 to 48/48 unchanged. Filtering Poyo also brings
one affected pick forward at K=1 in each pool. This is a rank gain
on an existing selection. The 18 prior call recoveries still have
bilateral witnesses. All earlier vetoes stand.

The [source screen](../datasets/argument-dispatch-v1/screen/TRACE.md)
selected two fixture and two literal cases from 32 unused projects,
1,156 pairs and 43 leads. Two changes qualify in both categories.
The first [fresh result](../datasets/argument-dispatch-v1/FRESH.md)
ties all nine references and three isolated arms. At all recommendations
the whole-head pool has precision 12/49 and recall 12/13. Unchanged
has precision 10/47 and recall 10/11. Both have 37 false positives,
nine uncertain selections and zero unclassified selections. The one
miss is `tests/test_bencode.py::test_decode_simple`. No fresh gain
qualifies. Keep the candidate offline. These are draft judgments
pending independent review.

The previous worst median overheads were +25.631% on python-aioretry
and +24.635% on Riprova. In this [first uncached trial](../datasets/argument-dispatch-v1/PERFORMANCE.md)
worst overheads against any individual reference were +22.879%,
+8.672% and +3.875% on python-aioretry, Riprova and Traitlets respectively.
Peak differences stayed below 1.1 MiB. The active parser projection
used 36 parses with revision-local preparation and 90 cold.
The retry workloads kept their inherited parse counts.

```sh
.venv/bin/pytest --no-cov tests/test_argument_*.py
make check-fast
make check TEST_WORKERS=6
make verify-pilot
.venv/bin/python -m scripts.argument_screen
make evaluate-argument-dispatch
make compare-arguments CASE=helper_partial TEST=tests/test_examples.py::test_fix
make compare-arguments CASE=helper_poyo TEST=tests/test_parser.py::test_parse_string_lists FORMAT=json
make benchmark-arguments
make profile-arguments
PYTHONHASHSEED=11 .venv/bin/python -m scripts.argument_parse_counts
```

The 405-case report SHA-256 is
`0c60d83cda1cad9b99ad4ec67e6ee56f6c4e375746cce5b7db76b4358097f12d`.
Independent local checks covered 52,650 scores, 145,800 comparisons,
1,960 paths, six withheld witnesses and 413 CLI detail views. All 996
prior data files matched the merge commit. The 68 focused tests and
1,277 fast tests passed. No dashboard behavior changed.

All four cold replays (seeds 11 and 73, normal and reversed file
order) matched the first fresh receipt, full report and matrix.
`make check TEST_WORKERS=6` passed 5,978 tests with 92% reported
coverage, one macOS skip and 116 warnings. The skipped worker limit
passed separately on Linux ARM64. The web build succeeded and
`make verify-pilot` passed before and after the rebuild. The uncommitted
candidate has local verification only.

## Stored methods and receiver dispatch v1

[Release record](../datasets/receiver-dispatch-v1/README.md) ·
[Commands and provenance](../datasets/receiver-dispatch-v1/COMMANDS.md) ·
[Exact IDs and blockers](../datasets/receiver-dispatch-v1/DECISIONS.md) ·
[Budget results](../datasets/receiver-dispatch-v1/METRICS.md)

The baseline was merged PR #174. Before edits, the 405-case replay
reproduced its report, fresh observation and budget hashes above.
The new offline candidate compares ten references, three isolated
slices and combined. Each inherited combined order, label and input identity
is checked. No production or dashboard behavior changed.

### Development

The [stored-call trace](../datasets/receiver-dispatch-v1/PATHS.md)
recovers `tests/test_bencode.py::test_decode_simple` uncapped.
The first six assertions consume complete scalars. The final byte at
offset 13 of the next list literal reaches stack compression at L163
and L164 respectively. The direct test and six uncertain binary
definitions stay selected. Dedicated validator selection removes
twelve LocalizationKit draft false positives. Superclass extraction
removes four tomlparse draft false positives, preserving all six
loading attempts including the missing file.

On the four former holdouts, whole-head classified precision rises
from 12/49 to 13/34 and recall from 12/13 to 13/13. Unchanged
precision rises from 10/47 to 11/32 and recall from 10/11 to 11/11.
Both pools keep nine uncertain picks and zero unclassified picks.
The prior five Persian, three Filetype, two Cucco, eight Split Folders
and ten Partial JSON Parser recoveries remain, as do the two Readsql
and four Poyo exclusions. There are no uncapped protected losses,
weaker retained witnesses or affected-count losses at any budget.

### Independent sample

The [predeclared screen](../datasets/receiver-dispatch-v1/screen/PROTOCOL.md)
considered 1,730 pairs from 56 previously unused projects. Of 80 leads,
75 were excluded and two skipped under the stopping rule. One stored
alias and two primary receiver examples qualified. The stored case
also exercises receiver selection. The [first result](../datasets/receiver-dispatch-v1/FRESH.md)
has 34 draft labels including four direct edits. All fourteen orders
tie for every case and budget. Uncapped classified precision is
22/24 whole-head and 18/20 unchanged. Recall is 22/22 and 18/18.
There are no uncertain or unclassified picks on this sample. These
judgments await independent review. **Keep offline.** No fresh
comparison has a strict affected-count gain over all ten references.

### Resource trial

The [first uncached trial](../datasets/receiver-dispatch-v1/PERFORMANCE.md)
retains 726 timed observations and another 72 on Cucco. Maximum
median overhead across references is +22.683% on python-aioretry
(limit 25%), +9.566% on Riprova (20%) and +1.607% on Traitlets
(10%). The largest peak increase is 8.875 MiB (12 MiB).
The three gate workloads do not time active receiver proofs.

### Local reproduction

```sh
.venv/bin/python -m scripts.receiver_screen
make evaluate-receiver-dispatch
make compare-receivers CASE=arg_bencode TEST=tests/test_bencode.py::test_decode_simple
make compare-receivers CASE=arg_tokens TEST=tests/test_key_length.py::test_key_length
make compare-receivers CASE=arg_config TEST=tests/test_argparse.py::TestArgparse.test_missing_toml
make benchmark-receivers
```

A separate active-path diagnostic measured median projection CPU time
with ordinary revision-local reuse at 47.792 ms for torrentool,
40.751 ms for LocalizationKit and 5.9135 ms for tomlparse. The same
outputs with cold reconstruction took 299.2145, 40.972 and 5.9815 ms.
These diagnostic times exclude parent analysis and external validation.

The 408-case report SHA-256 is
`6263123dbc4642c42f8c61608b898308a7d1fd385a4f69aef64fe53c395781d5`.
Its matrix SHA-256 is
`36ce32e0092e7f637f91b680c2bc254197394770faab0739bf117a8e7fb9391d`.
The four cold replays (seeds 11 and 73, forward and reversed file
orders) matched the first fresh receipt, report and matrix. Separate
checks covered 57,120 scores, 163,200 comparisons, 1,969 surviving
witnesses, 16 withheld paths, 447 detail views and all 1,021 prior
data files. The bare-object replay reproduced the screen.

All 61 focused and 1,338 fast tests passed. `make check TEST_WORKERS=6`
passed 6,039 tests with one macOS skip, 94 warnings and 92% reported
coverage. The skipped address-space check passed separately on Linux
ARM64. The web build succeeded and `make verify-pilot` passed before
and after it. No browser behavior changed.

Release review reproduced two ambiguous class bindings on synthetic
source. The [reader](../scripts/evaluate_receiver_dispatch.py) now
checks the authenticated source for new stored-method paths and
rejects private entry names subject to name mangling and class-local
`classmethod` shadowing. All 65 focused tests passed, including each
hazard on the base and head separately. The 408-case receipt passed
the additional check without changing any frozen input or result.

## Semantic flow v1 and the local experiment workspace

[Study](../datasets/semantic-flow-v1/README.md) ·
[Replays and hashes](../datasets/semantic-flow-v1/COMMANDS.md) ·
[All arms and budgets](../datasets/semantic-flow-v1/METRICS.md) ·
[Source paths](../datasets/semantic-flow-v1/PATHS.md) ·
[Isolation ledger](../datasets/semantic-flow-v1/ISOLATION.md) ·
[Browser evidence](DASHBOARD_REVIEW.md#semantic-review-screenshots)

The starting checkout on main and the remote matched merged #175,
`546d38be3efd01bbb9186440df8de4a9e0485aaa`. The pre-edit replay
reproduced all three identities above and the 408-case unchanged count.
The production analyzer and earlier studies are unchanged.

**Development.** Mechanically pooling regression and authored material,
including projections, gives these unchanged uncapped draft results.

| Engine | Affected | False positives | Misses | Uncertain | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped | 788 | 635 | 64 | 376 | 788/1,423 | 788/852 | 69.27% |
| Receivers | 850 | 573 | 2 | 376 | 850/1,423 | 850/852 | 74.73% |
| Combined | 852 | 462 | 0 | 376 | 852/1,314 | 852/852 | 78.67% |

The 111 withheld recommendations comprise 42 Scrape.do controls,
41 Riprova, 21 Tomli, five torrentool, one json5kit and one
NestedParser. All had conservative evidence. The two additions in
`aiohttp_methods` require the [external scenario](../datasets/semantic-flow-v1/CONTRACTS.md).
The returned document is diagnostic only. No retained conservative
explanation was upgraded relative to #175. Neither pool loses an
uncapped protected pick. The final order improves unchanged affected
counts at 1/3/5/10 from 130/201/258/369 to 132/205/260/371.
Individual affected picks still move across cutoffs. The rejected
development ranker is preserved separately. All 52 Valideer controls,
15 timezone and 13 Colorlog draft false positives remain.

**New repositories.** The [frozen source comparison](../datasets/semantic-flow-v1/FRESH.md)
covers eight general and ten enriched changes from distinct projects.
Every order tied within each case. Whole-head precision was 94/200,
recall 94/152 and F1 53.41%. Unchanged precision was 91/197,
recall 91/149 and F1 52.60%. Both pools have 106 unaffected picks,
58 misses, six uncertain picks and no unclassified picks. There
are four stronger explanations versus shipped, already present in
the receiver study's engine. No new precision or recall gain.
[Post-measurement review](../datasets/semantic-flow-v1/FRESH_ERRORS.md)
traces 38 misses to a single pytest plugin and flags one disputed
tuple-adapter label for adjudication. Independent human review remains
pending. The original measurements stand. No target code ran.

**Resource decision.** The [first process trial](../datasets/semantic-flow-v1/PERFORMANCE.md)
used 24 observations per arm per workload after validation.
Worst time changes against the eleven references were +23.189%
on python-aioretry, +27.303% on Riprova and +2.383% on Traitlets.
Only Riprova exceeded its cap, against shipped. Maximum RSS growth
was 5.219 MiB across all comparisons. Separate active trials checked
six source paths in prepared and cold modes. The strict fresh gain
and resource gates both fail. Keep production unchanged.

```sh
PYTHONHASHSEED=11 make evaluate-semantic-flow
make verify-semantic-determinism
make audit-semantic-flow
make explain-semantic-flow CASE=aiohttp_methods TEST=tests/test_client.py::test_additional_params
make export-semantic-comparison CASE=recv_nested OUTPUT=nested.json
```

The 426-case report SHA-256 is
`cf3ddc685f696a7d470baddf2c2e47798ed054961f5339068822e00e70d9b885`.
The matrix SHA-256 is
`18ddf078f243a3c66d95d624fefc8df5dcf7a10b120e3efa804c03dcd2d9a5b5`.
The first fresh result SHA-256 is
`200f6d17b058e7ea3249de9952d46d7c747500c9569feac64bf7ee51ab210364`.

All eight independent process combinations of seed 11 or 73,
normal or reversed snapshot order and cold or prepared analysis
matched all three pins and the negative decision. A separate check
verified 93,720 scored views and 89,460 comparisons. All 100 historical
targets passed. The [verification log](../datasets/semantic-flow-v1/COMMANDS.md)
records the initial resource-mutation test assertion failure. The
parent manifest detected the drift earlier than expected. Correcting
the expected message left all release checks in force.

The initial release run passed 313 focused tests and 1,655 fast tests.
`make check TEST_WORKERS=6` passed 6,356 tests with zero failures,
one macOS skip, 94 warnings and 92% production coverage. The skipped
address-space test passed on Linux ARM64. Ruff, mypy, the production
web build and `make verify-pilot` passed. The local-only review
workspace passed 362 browser checks across Chromium, Firefox and
WebKit including phone emulation, 23 visual comparisons and 76
accessibility scans. The TypeScript reader accepted all 5,538 tested
sealed comparisons. The [dashboard record](DASHBOARD_REVIEW.md#sealed-report-compatibility)
includes missing historical evidence, interaction timings and the
limits of these measurements. Hosted checks refer only to #175.

Pre-merge review found that an in-bounds final edge could disagree
with the recorded changed definition. The Python exporter and TypeScript
reader now check every terminal site against the definition for that
revision, including withheld paths. Base and head mutations failed
before the fix. Afterward all 315 focused tests (including 27 exporter
tests) and all six semantic reader checks passed. These checks establish
internal consistency. Verifying the source still requires the pinned
snapshots.

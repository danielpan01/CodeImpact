# Horizon v1 verification ledger

These are local runs. The [Atlas pull request checks](https://github.com/danielpan01/CodeImpact/actions/runs/52144235827)
passed for the Atlas commit, which subsequently merged as
[PR #179](https://github.com/danielpan01/CodeImpact/pull/179).
The results below describe the Horizon working tree at measurement time.
The [CI workflow](../../.github/workflows/ci.yml) repeats the Horizon replay,
audit, resource, comparison and determinism checks on each push and pull request.

## Reconciliation and analytical artifacts

The starting manifest matches 1,239 file digests at the original
Atlas boundary. The same Git tree underlies the PR head and main merge.
Reproduction uses CPython 3.12.0 and the pinned project environment.
Analysis reads complete Python sources and archived data as inputs.
The screen's authenticating checks include 37 inventory entries. A
supplementary local bare-store replay reproduced all 339 acquisitions
and the 26 captures. It did not rerun an internet search.

Run the [ordinary validation commands](README.md#offline-reproduction).
Stable SHA-256 values for the [materialization](pins.json) follow.
The reserved file in [the interrupted attempt](INTERRUPTION.md) is
intentionally empty. The independent analytical audit rebuilt every
supported case, matched the unavailable inventory and preserved the
original first successful raw observation.

| Product | SHA-256 |
| --- | --- |
| Initial freeze before the unsupported layout error | `3df3421fcaef82890b340d632d1ecb9de1cdb9629b20f63f095f4f573c8a407d` |
| Freeze with failure accounting | `94e743103a486c1dd2d477f7afda7e1521ab946a63d1c129ae1c63380b15711f` |
| First successful prospective record | `db2597d8828c7048acc109cb7f43c7502e2e3121d7eab3d7c3da7ef4265396c4` |
| Report | `22cd40b923c4942d1cc6ba14d6bc167df8dfe10a8c957ed9e0303643d7580bd0` |
| Matrix | `e03a9173149b8a11b0e273bf0014fad73e2f098f9b8ebef2595e4435a6cb668e` |
| Audit | `0848f58ec2fce49500ce331ec0aeea84ded7e632b042229d628182ae3e30fc1f` |
| Summary | `b9d86111f44544d609e52cd06060e326b8ccbdd1bd7f6a1752dd5f26bcbcf604` |
| Draft sensitivity | `90a5bce0290218f25b3750b5b1ad52425898efa303d890c481cd4e9540385035` |
| Pins | `f0dd93b362fe2dc19182eeaa4743b6519da9db31aadff995e487aed18d7cd4c1` |
| Analytical gate before timing | `2b8516a8683d6387d98e38b2a933d6d0ecb1188fa2ee620684acda35d3703595` |

## Independent checks

* `make verify-horizon-binding` rejected the inherited authored
  collision. `make review-atlas` reproduced the original unsafe
  exclusion and `.venv/bin/python -m scripts.review_atlas --require-safe`
  exited 1 as expected.
* `make verify-horizon-source`, the blind source-pack, individual
  reading and human worksheet commands passed. `make evaluate-horizon`
  and `make verify-horizon-first` reproduced the pins and first
  observation. `.venv/bin/python -m scripts.verify_horizon --analysis-only`
  independently audited 508 cases. It checks the entire predecessor
  join and all proposed evidence, plus observed failure records.
* `make review-horizon` reproduced six issues. The strict option
  `.venv/bin/python -m scripts.review_horizon --require-safe` exited
  1 as required. See [counterexamples](REVIEW.md). This is a negative
  experimental decision even when the integrity check is green.
* `make compare-horizon`, `make explain-horizon`, the single comparison
  export for Animal Case and the full withdrawal and inventory commands
  succeeded. The full inventory contained 3,851 definitions, plus one
  unavailable project. The default withdrawal query had 16 IDs.
  `make review-demo` and snapshot-backed replay succeeded. A saved
  demo without the required unchanged source was rejected. A missing
  local file yielded status 3. See [CLI status meanings](../../docs/USAGE.md).

## Python and TypeScript interoperability

| Replay | Comparison files | Test rows | Traces | Missing markers | Largest bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Semantic | 11,076 | 69,095 | 0 | 688 | 228,090 |
| Lifecycle | 3,632 | 25,588 | 678 | 32 | 250,880 |
| Atlas | 2,898 | 20,730 | 302 | 0 | 141,040 |
| Horizon | 3,048 | 22,458 | 658 | 0 | 154,169 |

`make verify-lifecycle-comparisons`, `make verify-atlas-comparisons`
and `make verify-horizon-comparisons` streamed the files through
the TypeScript reader. Historical missing markers are retained. The
browser index of 1,524 Horizon projections covers 508 cases with three
pairs each. Each pair was exercised for whole head uncapped and
unchanged budget five. The browser can recompute budget membership
without replacing the original rank.

Index reconstruction took 91.63 seconds. Full stream verification
took 100.76 seconds including 7.65 seconds in the reader, with
concurrent jobs on the host. The browser's local index SHA-256 was
`51230e2ac55355abc208e81cc901d7693ca7acae3a6548c21a7bac76ef727a22`.
The metadata inside an arbitrary uploaded file cannot authenticate its
own provenance. Node warned about experimental type stripping.

## Local regression evidence

* The full `make check TEST_WORKERS=4` passed **8,003 tests** with one
  macOS skip, 120 warnings and no failures in 2,276.14 seconds of pytest.
  A separate coverage file protected the existing job. Ruff checked
  838 files and strict mypy passed on 144 source files. Statement
  coverage of `codeimpact` was 92% with 1,465 of 18,534 missed.
  This number excludes the experimental scripts. The TypeScript and
  Vite build passed. Invalid escape sequences from parsed source and
  a Starlette test-client deprecation contributed warnings.
* The Linux address-space test passed separately on ARM64 with CPython
  3.12.16 in a Linux container. The shared host runs CPython 3.12.0.
  `make verify-pilot` passed both before and after rebuilding, including
  the demo, protected local analysis, exact frozen output and absence
  of report storage.
* `make check-fast` initially passed 2,799 tests with four warnings plus
  the original evaluation and fixed-budget replay. The target now also
  includes all sixteen Horizon test modules. The 503 Horizon tests in
  the full suite include 95 adversarial and 96 driver tests.
  [Seeded metamorphic checks](../../tests/test_horizon_generated.py)
  comprise 64 generated namespaces and 48 generated deliveries across
  seeds 11 and 73. They perturb ordering, aliases and comments, then
  add competing bindings or remove reliable invocation in one revision.
  No generated source was executed.
* All [100 earlier evaluation and audit targets](../lifecycle-flow-v1/CHECKS.md#historical-evaluation-targets)
  returned zero, including the authored, fixed-budget, real-profile,
  retry, package, argument, receiver, HTTP and historical accuracy
  replays. Semantic, Lifecycle and Safe Runner evaluations and audits
  also passed. The semantic export for `recv_number` and all ten
  requested Atlas checks passed, including 541 Atlas regressions,
  resource verification and all eight reconstruction modes.
* The native browser run passed 538 tests with no skips in 12.9 minutes
  across five profiles. Consult the [browser record](../../docs/DASHBOARD_REVIEW.md#horizon-review-guide)
  for the original failures, environmental interference, corrective
  changes, profiling and explicit browser settings.

## Integrated completion

* The expanded `make check-fast` passed 3,302 tests with six warnings
  in 926.23 seconds, followed by the authored and fixed-budget checks.
  After inserting the raw trial and gate anchors, `make check-static`
  and `make test-horizon` passed. The latter passed 503 tests with two
  invalid-escape warnings in 16.52 seconds.
* All 110 commands in the historical batch returned zero, including the
  100 earlier targets and ten additional semantic, lifecycle, contract
  and Safe Runner checks. All eight cold/prepared, forward/reverse and
  seed 11/73 process combinations passed for Semantic, Lifecycle,
  Safe Runner, Atlas and Horizon. All seven Horizon analytical hashes
  matched on every pass. Elapsed time, peak RSS, profile and host data
  remain separate. The release check joins identical analytical inputs
  to one pinned resource record. The timings are never resampled as
  part of determinism verification.
* Semantic retained report
  `cf3ddc685f696a7d470baddf2c2e47798ed054961f5339068822e00e70d9b885`,
  matrix `18ddf078f243a3c66d95d624fefc8df5dcf7a10b120e3efa804c03dcd2d9a5b5`
  and first observation
  `200f6d17b058e7ea3249de9952d46d7c747500c9569feac64bf7ee51ab210364`.
  The original [Atlas pins](../atlas-v1/pins.json) also remain unchanged.
* The canonical Linux ARM64 visual run passed 32 comparisons. All 136
  axe scans passed with zero reported violations. Fifty states require
  [contrast review](../../docs/DASHBOARD_REVIEW.md#horizon-contrast-review).
  Native formatting and the final web build passed. The owner’s
  [main CI](https://github.com/danielpan01/CodeImpact/actions/runs/52153699337)
  passed on Atlas, separate from these local results.
* The [raw cold trial](resources.json) SHA-256 is
  `9af308c81293b576909d941c668f50032fd530f4b6327e09c54bd9ae0ec479d9`.
  `make verify-horizon-resources` verified three workloads and 16
  engines including the fresh Traitlets signature. All 45 timing and
  45 RSS comparisons passed. See [measured costs](PERFORMANCE.md).

* The final `make audit-horizon` reconstructed 508 comparable cases,
  checked the original unsupported-project entry, verified the separate
  raw resource digest and reproduced the release SHA-256
  `242ebf5af902f663eb538697e2b6d1282434fddd9d65e7c9c21a1ceed893c61a`.
  All seven gated projections are ineligible. The verdict is independent
  of the additional safety veto. The analytical audit also passed before
  the resource record was available.
* A second agent independently recomputed all 2,924 group, arm, pool
  and budget count rows, project tables, omission statistics, macro
  denominators and the 44 new development decisions. Another checked
  the first official trial from raw samples. Neither check adjudicates
  the draft labels. All additions remain local. The final diff check
  found no tracked production or historical research source changes.

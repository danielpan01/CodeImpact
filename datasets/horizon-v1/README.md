# Horizon v1 · evidence, delivery and review

**Decision — retain the experiment offline.** The new analysis improves
selected development examples. No order improved on previously unseen
projects. A separate safety review reproduced incorrect recommendations.
No recommendation rule, production score, test ID or public report
schema changed.

[Engineering case study](../../docs/HORIZON_CASE_STUDY.md) ·
[Interface guide](../../docs/DASHBOARD_REVIEW.md#horizon-review-guide) ·
[Atlas predecessor](../atlas-v1/README.md) · [Next priorities](../../docs/BUILD_PLAN.md#next-decisions-after-horizon)

## Main results

Draft, uncapped unchanged tests. The two conditional orders include
environment-specific paths that need their stated assumptions. The
source projection inherits earlier evidence with its original caveats.

| Study and arm | TP | FP | FN | TN | Precision | Recall | Selected / eligible | Empty |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 483 development, production | 1,025 | 866 | 201 | 831 | 54.20% | 83.61% | 2,292 / 3,353 | 37 |
| Atlas | 1,141 | 665 | 85 | 1,032 | 63.18% | 93.07% | 2,207 / 3,353 | 39 |
| Atlas conditional | 1,181 | 665 | 45 | 1,032 | 63.98% | 96.33% | 2,247 / 3,353 | 36 |
| Horizon source | 1,148 | 649 | 78 | 1,048 | 63.88% | 93.64% | 2,198 / 3,353 | 39 |
| Horizon conditional union | 1,209 | 649 | 17 | 1,048 | 65.07% | 98.61% | 2,259 / 3,353 | 32 |
| 12 general, every arm | 42 | 13 | 23 | 47 | 76.36% | 64.62% | 57 / 136 | 3 |
| 13 enriched, every arm | 45 | 32 | 9 | 56 | 58.44% | 83.33% | 78 / 146 | 1 |
| 25 supported prospective, every arm | 87 | 45 | 32 | 103 | 65.91% | 73.11% | 135 / 282 | 4 |

Across the previous 23-project Atlas panel, 43 TP and 47 FP became
50 and 45 under Horizon source, or 71 and 45 with the conditional
projection. The number of empty queues fell from eight to six and two
respectively. The two rejections at Animal Case are a precision finding.
The 28 recovered affected definitions concern six other projects.
The other 14 removals in the 483-case study concern related Tomli inputs.
No one should infer that any test can be skipped.

The [source screen](screen/TRACE.md) covered 26 projects. The first
measurement was [interrupted](INTERRUPTION.md) by an unsupported module
layout. Twelve definitions remain explicitly unavailable, with all
original reviews. The 25 supported projects provide the common comparison
set. Every engine produced the same list on each. The same 135 picks
include three uncertain definitions. No unclassified selections occurred.
The first successful result is preserved [here](fresh-first.json).

## Read the evidence

| Question | Evidence |
| --- | --- |
| What did Horizon inherit and commit to measure? | [Starting inventory](baseline.json), [plan](WORK.md), [predeclared decision protocol](RELEASE.md) |
| How is a decision supported? | [Evidence grammar and bounds](CONTRACTS.md), [conditional driver contracts](DRIVER.md), [implementation](../../scripts/horizon_engine.py) |
| Where do the 483 earlier cases break down? | [Historical clusters](DIAGNOSTICS.md), [exact changes and missed IDs](CHANGES.md), [withdrawal review](WITHDRAWALS.md) |
| What transferred? | [Cohort results](FRESH.md), [fresh errors and disputes](FRESH_ERRORS.md), [original screen](screen/PROTOCOL.md), [first interruption](INTERRUPTION.md) |
| What about small budgets? | [Both pools at every cutoff](BUDGETS.md), [ablations](ABLATIONS.md), [project counts and empty queues](PROJECTS.md) |
| How sensitive is that conclusion? | [Macro, micro, paired intervals, alternate judgments and omitted clusters](RESULTS.md) |
| What blocks release? | [Independent counterexamples](REVIEW.md), [component decisions](DECISIONS.md), [engineering profile](PROFILE.md), [first resource trial](PERFORMANCE.md) |
| Can I replay the evidence? | [Checks and artifact hashes](CHECKS.md), [verified analytical pins](pins.json), [manifest](freeze.json) |

## Offline reproduction

Use the project environment from `make setup`. The analytical commands
operate on the pinned data without GitHub access. A clean run needs time
for the historical layers. Use the ordinary replay targets below.
Never replace a freeze, first result or measurement when validating.

```sh
make verify-horizon-source
make verify-horizon-binding
make test-horizon
make evaluate-horizon-development
make evaluate-horizon
make verify-horizon-first
make audit-horizon
make review-horizon
make verify-horizon-comparisons
make verify-horizon-resources
make verify-horizon-determinism
```

The [integration target](../../Makefile) `make verify-horizon` runs
the main gates. Set `HORIZON_WORKERS=1` when memory is scarce.
`make profile-horizon` writes a new diagnostic to `reports/`.
The official resource record is verified offline. An optional new
trial on a quiet host uses an unused output path such as
`make benchmark-horizon OUTPUT=reports/horizon-local-trial.json`.
It has no authority to replace the official trial.

## Inspect an individual decision

```sh
make explain-horizon CASE=atlas_inject TEST=tests/test_injector.py::test_context
make compare-horizon CASE=atlas_freezer REFERENCE=source CANDIDATE=combined BUDGET=3
make export-horizon-comparison CASE=atlas_keys OUTPUT=reports/keys-comparison.json
make withdrawals-horizon > reports/withdrawals.json
make inventory-horizon > reports/review-inventory.json
```

The full inventory contains 3,851 definitions in 508 comparable changes
and a separate unavailable record. The default withdrawals file has
16 IDs across three changes. Inspect the original witness, both source
proofs, competing edges and each arm's full and budgeted rank.
`reports/horizon-matrix-v1.json` stores each distinct view once per
case and point. Use `lookup[pool][budget][arm]` to select its index
in `views`. `differences` contains nonempty deltas for declared pairs.
An individual comparison can use any two supported arms in the CLI.
Browser exports support a narrower set of verified projections.

Use `make dev` and [Compare experiments](http://127.0.0.1:5173/?compare)
for the built-in examples or to open the exported file. Static examples
never turn on candidate selection. To see the independent release
rejection, run `.venv/bin/python -m scripts.review_horizon --require-safe`.
Its expected exit code is 1.

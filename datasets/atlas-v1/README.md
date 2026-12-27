# Atlas v1 · explaining test delivery

**Keep offline.** The primary experiment withdrew nine draft false
positives from one development project. It recovered no misses beyond
Safe Runner. Explicit runner scenarios recovered 40 definitions on four
development projects. On 23 newly screened projects, all 25 alternatives
produced the same recommendations in the same order. An independent
[adversarial check](REVIEW.md) also found an unsafe import corner case.
No production selection or ranking behavior changed.

[Engineering case study](../../docs/ATLAS_CASE_STUDY.md) ·
[Decision rules](RELEASE.md) · [Measurement tables](RESULTS.md) ·
[Resource trial](PERFORMANCE.md) · [Review guide](../../docs/DASHBOARD_REVIEW.md#atlas-file-contract)

## Read the evidence

1. [Work log](WORK.md), [starting inventory](baseline.json) and
   [prior study](../safe-runner-v1/README.md) identify the actual starting
   tree. The first 454 changes and following six projects are separate
   historical strata. All 460 are now development cases.
2. [Error inventory](INVENTORY.md) and [design decisions](DIAGNOSTIC.md)
   separate a first obstacle from the additional evidence needed to
   change a decision. [Refusals](REFUSALS.md) list all 132 recorded
   attempts that did not change a decision. [Proof limits](CONTRACTS.md), [plugin sources](PLUGIN.md)
   and [external identities](contracts.json) define the scenarios.
3. [Exact movements](CHANGES.md) show definitions, terminal sites and
   conditional assumptions. [Both pools and all budgets](BUDGETS.md)
   include the isolated alternatives. [Ablations](ABLATIONS.md) break
   down evidence and missing judgments. [Ranking](RANKING.md) explains
   which proposed reorders displaced useful tests.
4. [Search protocol](screen/PROTOCOL.md), [ledger](screen/search.json),
   [trace](screen/TRACE.md) and [annotations](screen/annotations.json)
   precede measurement. A separate Codex source reviewer had no predictions.
   These judgments remain drafts. Human review is pending.
5. [Interrupted predecessor join](attempt-1/README.md), [successful seal](freeze.json),
   [first complete observation](fresh-first.json), [digests](pins.json),
   [first results](FRESH.md) and [transfer analysis](TRANSFER.md)
   preserve the actual sequence. No tuning followed the first prediction.
6. [Supplemental review](REVIEW.md) can block release independently
   of [the frozen numerical policy](RELEASE.md). An audit that reproduces
   a rejection is a successful software check.

## Offline replay

Use the project root with the ordinary CodeImpact dependencies, CPython
3.12 and Node 24. No live upstream access is required. The first command
authenticates the stored search ledger and captures. The source-only
review pack includes both file inventories, spans, provenance and notes.

```sh
make verify-atlas-source
.venv/bin/python -m scripts.atlas_screen --review atlas_template > /tmp/copie-review.json
make test-atlas
make evaluate-atlas
make audit-atlas
make review-atlas
make inventory-atlas
make verify-atlas-first
make verify-atlas-determinism
make verify-atlas-comparisons
make verify-atlas-resources
```

`make evaluate-atlas` rebuilds the Safe Runner report if absent.
If a materialized historical receipt is corrupt, rebuild it explicitly
with its own evaluation command. Never replace a historical digest.
The longer `make verify-atlas` groups the focused regressions, evaluation,
audit, determinism and both comparison and resource verification.
Set `ATLAS_WORKERS=1` on a memory-constrained machine. All eight
seed, insertion and preparation combinations are still required.

| Generated file in reports/ | Contents |
| --- | --- |
| atlas-v1.json | Reference records, all orders, per-test categories, changes, source-bound decisions and pre-resource decisions |
| atlas-matrix-v1.json | Exact ID lists, budget ranks and paired differences. Look up a view by pool, cutoff and arm before reading its picks. |
| atlas-summary-v1.json | Project and aggregate metrics, paired draws, sensitivity and leave-one-out results |
| atlas-inventory-v1.json | Starting errors with historical evidence and source obligations |
| atlas-audit-v1.json | Per-case transformations, historical witnesses, direct omissions and remaining errors |
| atlas-release-v1.json | Frozen release policy applied to the authenticated resource trial |
| atlas-supplement-v1.json | Independent post-freeze exclusion check and additional safety veto |

The original sealed audit entry point used a nonexistent
`receipt.inputs` attribute. `make audit-atlas` uses
[the post-recording verifier](../../scripts/verify_atlas.py) to join
the actual historical provider and reconstruct **all five** analytical
artifacts with the sealed assembler. It checks the failed attempt, the
preserved first result, historical equality, actual retained evidence
and decision digests. It invokes the supplemental review separately.
No candidate or numerical gate was changed to fix the entry point.

## Inspect a decision

The CLI accepts exact, case-sensitive IDs. The default reference is
`safe_runner`. Use `combined` for the primary comparison,
`conditional` for the driver scenarios or `ranking` for the ordering
experiment. A missing obligation means the proof engine recorded no
stronger route. Use the source notes separately.

```sh
make compare-atlas CASE=life_hashing CANDIDATE=combined
make explain-atlas CASE=life_hashing CANDIDATE=combined TEST='tests/test_utility.py::UtilityTestCases.test_repeat'
make explain-atlas CASE=safe_register CANDIDATE=conditional TEST='tests/test_examples.py::test_bottle'
make explain-atlas CASE=atlas_template CANDIDATE=combined TEST='tests/test_copie.py::test_copie_copy'
make export-atlas-comparison CASE=safe_register CANDIDATE=conditional OUTPUT=reports/registration.json
```

Use an unused output path. Import the export at
[Compare experiments](http://127.0.0.1:5173/?compare) after `make dev`.
For a quick demonstration without replay, choose **Investigate rates**.
It uses an authored parcel example, separate from the study.

## Performance

```sh
make profile-atlas
make benchmark-atlas OUTPUT=reports/atlas-separate-trial.json
```

The [profiler](PROFILE.md) uses development inputs with and without preparation.
The benchmark requires a new output filename, an existing parent
directory and a quiet host. Do not run it during other evaluations.
The original [timings](resources.json) remain the release observation.
`make verify-atlas-resources` verifies signatures, input identities,
the complete schedule and arithmetic without replacing any timing.

# Prism v1 · independent resolution and prospective transfer

**Offline research only.** Six draft extras were removed on two development
projects. Conditional paths recovered 19 previously missed definitions on
four others. The same changes produced **no improvement** on 28 previously
unused projects. [Adversarial review](REVIEW.md) also found five unsafe
decisions on authored inputs. [Riprova](PERFORMANCE.md#why-riprova-failed)
exceeded the timing allowance by 0.282 ms. Production selection, stable IDs
and reports are unchanged.

| Question | Start here |
| --- | --- |
| What changed and why? | [Technical case study](../../docs/PRISM_CASE_STUDY.md), [plan](PLAN.md), [proof contract](CONTRACTS.md) |
| Which historical decisions changed? | [Every ID and rank](METRICS.md#decision-ledger), [four empty queues](QUEUES.md), [45 prior extras](PRECISION.md) |
| How were projects selected? | [Protocol](screen/PROTOCOL.md), [trace and exclusions](screen/TRACE.md), [28 source reviews](FRESH.md) |
| How well did it transfer? | [Metrics and ablations](METRICS.md), [misses](MISSES.md), [extras and uncertainties](EXTRAS.md) |
| What blocks release? | [Predeclared policy](RELEASE.md), [post-freeze findings](REVIEW.md), [timings](PERFORMANCE.md), [verification record](CHECKS.md) |
| Can I inspect one decision? | [Browser walkthrough](../../docs/DASHBOARD_REVIEW.md#prism-comparisons), [CLI](../../docs/USAGE.md#follow-a-prism-proof) |

## Read the numbers

The unit is a Python test definition. Each case has an eligible whole-head
and unchanged population. Limit the population first, then take 1, 3, 5, 10
or all recommendations. Uncertain and unclassified picks occupy review
slots but have no classified outcome. Undefined ratios remain undefined.
Judgments are draft source assessments. Independent human review is pending.
An omitted test can still fail.

The 508 supported historical changes include Horizon's 25-project panel.
The 509th input has competing module owners in both snapshots. Its 12 labels
remain available separately. Selecting either owner would detach existing
symbol IDs from their evidence. The new panel supplies another 28 supported
changes. Input coverage is 508/509 in development and 28/28 prospectively.
Do not blend the two samples into an accuracy claim.

Each case compares 18 historical alternatives with 11 projections.
`safe` applies the extra prerequisites to Horizon combined. `prefix`,
`session`, `table`, `script`, `console` and `closed-call` isolate additions
or withdrawals. `reach` combines additions and `cuts` combines withdrawals.
`source` starts from Horizon source and permits no new scenario. `combined`
uses Horizon combined and all named contracts. Explicit assumptions from
earlier studies remain attached to inherited decisions. The study introduces
no ranking rule. Additional affected picks after cutting a queue may simply
reflect the removal of an earlier item.

## Reproduce from the project root

Use the [project setup](../../README.md#quick-start) with CPython 3.12 and
Node 24. Dependencies belong to CodeImpact. No analyzed project is installed,
checked out, run or imported. The following checks use captured inputs offline.

```sh
make test-prism
make verify-prism-source
make verify-prism-safety
make review-prism
make evaluate-prism-development
make evaluate-prism
make verify-prism-first
make audit-prism
make verify-prism-resources
make verify-prism-comparisons
make verify-prism-determinism
```

`make verify-prism` groups the main gates. The first evaluation needs the
authenticated Horizon report. Make rebuilds it when missing. Development and
first-result replays are available separately. Set `PRISM_WORKERS=1` to
serialize determinism on a small host. All eight processes still run.
`make review-prism` checks reproduction of the additional safety findings.
The following commands check historical continuity and expose the independent
release veto. The last command is expected to return nonzero on this version.

```sh
.venv/bin/python -m scripts.verify_prism --historical
.venv/bin/python -m scripts.review_prism --require-safe
```

Inspect exact orders, paths, blockers and budget changes after evaluation.

```sh
make inventory-prism > reports/prism-errors.json
make compare-prism CASE=horizon_082
make compare-prism CASE=prism_102 REFERENCE=shipped CANDIDATE=combined POOL=unchanged BUDGET=5
make explain-prism CASE=horizon_007 TEST=tests/test_dmr_methods.py::test_invalid_license_plate BINDINGS=tests/test_dmr_methods.py
make export-prism-comparison CASE=horizon_297 OUTPUT=reports/console.json
make export-prism-comparison CASE=horizon_088 CANDIDATE=source BUDGET=5 OUTPUT=reports/bypass.json
```

Exports require a new destination. Use `?compare` on the local dashboard.
The bundled examples do not require a replay. The CLI exposes the complete
binding inventory and unavailability record. The browser compares the sealed
source or combined projection to its corresponding Horizon order. It cannot
apply a new inference or authenticate an external installation.

Use the following diagnostic commands separately. A benchmark takes many
fresh processes on an otherwise idle host and refuses to overwrite a result.
The resource check above always uses the original observation.

```sh
make profile-prism
make benchmark-prism OUTPUT=reports/prism-diagnostic.json
```

## Receipt map

- [Starting point](baseline.json) and [1,777 historical hashes](historical.json)
  anchor the inherited work. [Freeze](freeze.json) binds code, settings,
  protocol, review drafts, sources and alternatives.
- [First observation](fresh-first.json) was reserved before prediction.
  [Pins](pins.json) identify the stable materializations. The audit verifies
  the original records separately from later safety findings and resource costs.
- `reports/prism-v1.json` joins complete cases, reference graphs and decisions.
  `prism-matrix-v1.json` contains cutoffs, classifications and exact picks.
  `prism-inventory-v1.json` covers errors and rank changes.
  `prism-summary-v1.json` contains project, bootstrap, concentration and gate
  tables. Its resource state is deliberately pending at prediction time.
  `prism-sensitivity-v1.json` compares review drafts on identical orders.
  `prism-release-v1.json` incorporates the separately pinned trial and vetoes.
- Sources are untrusted public data. Keep license notices with captures.
  Review upstream fixture content, in particular the example user fields in
  306, before redistributing. See [screening history](screen/TRACE.md).

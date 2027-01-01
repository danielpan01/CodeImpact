# Relay · first observations on new repositories

[Admission protocol](screen/PROTOCOL.md) · [Screen and draft reviews](SOURCE.md) ·
[Source manifest](screen/freeze.json) · [Study freeze](freeze.json) ·
[First evidence](first/) · [Receipt](receipt.json) ·
[Technical report](../relay-v1/README.md)

**No incremental selection gain.** The [first results](MEASUREMENTS.md)
cover all 20 projects without an unavailable analysis. On 234 unchanged
definitions the combined queue has 45 TP, 49 FP, 45 FN and 92 TN. The
remaining three are uncertain and unselected. Precision is 47.87%,
recall 50.00% and F1 48.91%. The alternate draft gives 43 / 50 / 47 / 92
and one uncertain pick. Every primary experimental order agrees with
milestones 100 and 104. The sole gain over shipped comes from one
inherited selection at PostHog. It vanishes when that project is omitted.

Read the post-observation reviews of [general projects](GENERAL.md),
[web requests](WEB.md) and [objects and callback delivery](OBJECTS.md).
They have no effect on admission, judgments, scoring or the frozen candidate.

The screen considered 261 repositories across four nonexchangeable groups.
Six general, six web and six object-oriented projects qualified. Two
fixture, factory or callback projects qualified. The declared search
exhausted its frame four projects short of the minimum goal. There was
no substitution across groups. One pair per project makes a project
comparison also a case comparison. These are purposively selected small
public projects with visible source controls. Pooling cannot estimate
overall prevalence or a production service's accuracy.

## How to read the comparison

The [primary draft](screen/annotations.json) and
[independent draft](second.json) were written by separate agents with the
same nominated operations before the first prediction. They agree on
234 of 240 definitions. The primary draft counts 96 affected including
six direct edits, 141 unaffected and three uncertain. The alternate
counts 96 affected, 142 unaffected and two uncertain. The six divergent
judgments remain unreconciled. Human review and execution evidence are
absent. See [source review](SOURCE.md) for the assumptions, including
a possible collection block in a demo module.

The prediction worker takes only the two file maps and capture evidence.
Each first response has a sibling reservation referencing the exact study
and source digests. Creation is exclusive. A lost response after reservation
stays an interrupted attempt. Error records consume their original slots
and retain the classification denominator. They have no recommendation
rates. Replays check successful answers byte for byte after dropping only
the clocks and peak counters. An error never becomes an empty selection.
Recount independently checks the claims and reconstructs the queues and
counts before the first receipt is sealed.

From a prepared checkout use the same pinned Python environment as
[Relay](../relay-v1/README.md). All commands are offline.

```sh
make check-relay-source
make recount-relay-fresh
make verify-relay-fresh
```

The full report is `reports/relay/prospective.json`. Inspect
`groups.pooled`, `groups["stratum/relay-general"]`, `mechanism/…` and
`family/…` groups separately. The latter name the projects and list their
case IDs. Each contains an inventory per draft, failed and completed IDs,
timing totals and the two draft summaries. The path
`first.tables.unchanged.all.combined` gives counts, micro rates and
project means. Replace `all` with 1, 3, 5 or 10, `unchanged` with
`whole` or `edited`, and `first` with `second` for the other comparisons.
All cuts filter before truncation. Excluded, unknown and uncertain labels
are never recoded as negatives.

`shipped`, `isolated` (100) and `compass` (104) are the references.
The `identity`, `receiver` and `optimized` arms preserve the previous
order and isolate evidence or implementation changes. The common request
representation (`shared`) cannot on its own authorize delivery. The
individual `pyramid` and `django` arms and `delivery` with both adapters
show the incremental selections. `combined` includes all mechanisms.
The six `without_*` arms suppress each component or adapter in turn.
`all` and `edited` are controls. Shared decisions are evaluated once.
The operation-stage optimization is compared against the full ordinary
response on each input before sharing its order.

The fields `certified` and `conditional` follow the Compass convention.
The former includes direct edits and operation evidence, even when that
evidence concerns a companion edit. `request` counts conditional request
adds within the selected queue. `indexed` counts independently verified
operation identities. Use `attribution` to check which verified arrivals
actually match the draft's outer statement or expression in both versions.
An edited child in the same owner is only related. An unverified claim
provides no exact credit. `fallback` separates conservative support from
a more specific reason.

`changes` reports per-test movement relative to Compass. `protected_losses`
checks affected, uncertain and unclassified losses by ID at each budget
against each reference. `sensitivity` gives unchanged uncapped micro
differences and leaves each project out in turn. With five or more projects
in a stratum or the pool, `bootstrap` samples paired whole projects with
replacement 2,000 times, seed 105. The endpoints are inclusive empirical
2.5th and 97.5th percentiles of defined values. Each entry records the
number of defined draws. The combined arm's entries describe its levels.
Reference entries describe combined minus reference. Interpret these
as sensitivity to this small set of projects. The two-project fixture
group is too small for this summary.

Timings are cold source-worker measurements in nanoseconds after import.
`through_operation` includes the ordinary and optimized stage comparisons.
`total` is measured directly. Do not add nested timers. Peak bytes are
process high-water marks, maximized across a group. Shared computation
does not give standalone timing for each ranking, and the parent
recount is outside these timers. The [workload study](../relay-v1/PERFORMANCE.md)
compares cold and warm operation times separately.

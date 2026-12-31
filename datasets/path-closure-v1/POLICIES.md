# Path closure v1 · policies and metric conventions

The seven arms were fixed on December 29, 2026, before a facts file or any new outcome existed.
One rule came later on the same day, after a first look at provisional results: no arm withdraws
a test where the runner configuration was not captured. It applies the `settings` obligation of
an avoidance proof, uses no label and can only shrink a cut.

The rule for protected tests was completed on December 30, 2026, before any prediction on new projects.
A review found that the readers missed the lifecycle study. The complete rule only keeps more tests.
It covers the six studies from Lifecycle flow to Meridian. The older semantic study is not among them,
because its successors decided its tests again and withdrew 40 that it had kept.

The [study command](../../scripts/policy_study.py) builds every arm, compares it with the
milestone 94 order and writes the result tables. This file holds rules only.

## What an arm may read

| Input | Origin |
| --- | --- |
| Parent order and the evidence category of each selected test | Meridian, constructor flow, logging delivery and fixture runner reports, each checked against its receipt |
| Test definitions in head, and which of them were edited | the same reports |
| Whether the runner configuration of both revisions was captured | sealed source captures, each file checked against its pinned digest |
| Reach and avoidance proofs, open obligations, protected tests, mechanism tags | facts file |

Draft labels are split off while the reports are read. The function that builds an arm has no
argument for them. A test removes all labels, shuffles them and compares the bytes of every arm.

## Arms

| Arm | Members | Order |
| --- | --- | --- |
| `parent` | milestone 94 selection | unchanged |
| `additions` | parent and every new candidate with a reach proof | parent, then new tests by stable id |
| `cuts` | parent without unprotected tests that have an avoidance proof | parent |
| `combined` | both changes | surviving parent, then new tests by stable id |
| `ranking` | parent | evidence tiers |
| `combined-ranking` | combined | evidence tiers |
| `unconditional` | as `combined`, from `confirmed` reach and `closed` avoidance only | as `combined` |

These rules hold in every arm, including the diagnostic ones below.

* A new candidate is an unchanged definition in head that the parent does not select. An edited
  test that the parent misses stays missed.
* A protected test is never withdrawn. Protection comes from the facts file and from every retain
  decision, veto and prior exclusion of all six earlier studies. The oldest one, the lifecycle study,
  saved its decisions under a name of its own. Its sealed results complete the parent report.
* A test with any reach proof is never withdrawn, even where the arm does not use that proof.
* An edited test is never withdrawn.
* Nothing is withdrawn from a change without captured runner configuration. A capture counts when
  it lists the whole tree of both revisions and holds the text of every runner file at the root.
  A project without such a file therefore counts as captured. The first screen stays out although
  it saved a few runner files, because its loader never handed them to an evaluator.
* No arm is chosen per change, project or budget.

An added test that an earlier release withdrew is not filtered here. It fails the veto condition
below, because the evaluator that writes the facts file has to respect the earlier decision.

A selected, unprotected test can have an avoidance proof that lacks only the runner settings. No
arm uses such a proof. A separate table counts these tests by draft label and gives the reason:
the configuration was not captured, or it changed or is unsupported. The study decides the first
case itself. For the second it relies on the facts file, where the test is open under `settings`.

## Evidence tiers

| Tier | Evidence |
| ---: | --- |
| 1 | the test definition was edited |
| 2 | confirmed reach proof |
| 3 | conditional reach proof |
| 4 | resolved calls, including every inherited category that is not in tier 5 |
| 5 | conservative, mixed or unavailable evidence |

The order inside a tier is the order before ranking. Nothing is learned and no threshold exists.

## Mechanisms

A facts file may tag a proof through `"mechanism": {test_id: tag or [tags]}` in its case. Four
components take part in the factorial comparison.

| Component | On means |
| --- | --- |
| `application` | reach proofs with this tag are used |
| `entry` | reach proofs with this tag, or with no component tag, are used |
| `bypass` | avoidance proofs are used |
| `order` | the evidence tiers are applied |

A proof that needs several components is used only when all of them are on. All 16 combinations
are built. With everything off the result is `parent`, and with everything on it is
`combined-ranking`. A main effect is the mean difference over the eight pairs that differ in one
component. The interaction of two components is half the difference between the effect of one with
the other on and with the other off.

Leaving out one mechanism rebuilds `combined` and `combined-ranking` without every proof that
carries its tag. Other tags than these components are allowed and are left out the same way.
Removing a proof never removes its protection against withdrawal.

## Populations

| Name | Changes |
| --- | --- |
| panel | the 24 Meridian projects, also shown as 12 general and 12 enriched |
| history | all 560 supported changes, which include the panel |
| real history | history without the authored, derived, control and response-control groups |

`horizon_082` has no supported layout and stays outside every count. A project is the recorded
repository. Both populations are development data with draft source labels.

## Counts and rates

* The unchanged pool leaves out edited tests. The whole head keeps them. The pool is filtered
  first. The cut at 1, 3, 5, 10 or all then applies to each change alone.
* TP, FP, FN and TN count affected and unaffected labels. An uncertain or unclassified pick uses
  a slot and stays outside these four counts.
* Precision is TP / (TP + FP), recall is TP / (TP + FN) and F1 is 2TP / (2TP + FP + FN).
  F1 is undefined when one of its parts is. An undefined ratio is never replaced by a number.
* Ordering headroom, membership headroom and unavoidable misses use labels. They bound what could
  be gained and never enter an arm.

## Order metrics

| Metric | Unit | Empty queue | Left out |
| --- | --- | --- | --- |
| First-hit rate at K | changes with an affected pick in the first K | a miss | changes without an affected label |
| Affected ranks | affected tests by slot, uncapped | missed | nothing |
| Mean reciprocal rank | mean of 1 / first affected rank per change | 0 | changes without an affected label |
| Average precision | mean per change over its affected labels | 0 | changes without an affected label, with an uncertain label or with an unknown pick |
| Inspections before the first hit | unaffected picks ahead of the first affected pick | left out | queues without an affected pick |

Each metric is reported with its eligible and omitted changes. The
[shared scorer](../../scripts/review_metrics.py) computes them. Adding up the affected ranks to
slot K gives the affected picks at K. The inspections average covers only changes with a hit, and
those differ between arms. The shift columns compare equal changes: the first hit comes earlier
or later, is found for the first time or is lost.

## Equal budgets

Both arms get the same K slots per change. A slot is **saved** when the parent fills it and the
arm leaves it empty. It is **extra** in the opposite case. A pick of the parent that loses its slot
is **withdrawn** when the arm no longer recommends it and **displaced** when it now stands lower.
Displaced affected tests are counted on their own. A smaller K saves nothing by itself, because it
applies to both arms.

Every test that enters or leaves the first K is listed with its rank on both sides and one reason.

| Reason | Meaning |
| --- | --- |
| added | new candidate with a reach proof |
| promoted | its tier moved it ahead of a test that is still recommended |
| refilled | withdrawals ahead of it freed the slot |
| withdrawn | an avoidance proof removed it |
| displaced | tests that it used to precede now stand ahead of it |

## Where a change comes from

The effect of `combined-ranking` at each K is split into `additions` minus parent, `cuts` minus
parent, `ranking` minus parent and a joint remainder. The four parts add up to the total by
construction. A reordering never counts as a withdrawn extra.

## Release conditions

The conditions come from the [Meridian](../meridian-v1/RELEASE.md), [Prism](../prism-v1/RELEASE.md)
and [Horizon](../horizon-v1/RELEASE.md) policies. Each arm gets pass, fail or unavailable for each
of them. A failed or unavailable condition blocks promotion.

| Condition | Checked here |
| --- | --- |
| losses | no affected, uncertain or unclassified pick of the parent or an older reference is missing uncapped |
| budgets | no change has fewer affected picks than the parent or an older reference in either pool at any K |
| evidence | no retained pick falls back from precise to conservative evidence, or from an edit to anything else |
| vetoes | no test that an earlier release withdrew is selected again |
| protected | no protected test is missing |
| consistent | no test carries both a reach and an avoidance proof |
| benefit | at least one real project gains uncapped over the parent |
| breadth | at least two real projects gain uncapped over the parent |
| assumptions | the arm contains no evidence that needs a scenario |
| baseline | the parent matches its receipts and the published starting table |
| new panel, strict gain, replication | need projects that are new to these policies |
| checked proofs, determinism, resources, audits | come from other commands |

A real project gains when the arm selects more of its affected tests, or when it drops a draft
extra and keeps every affected pick. The two kinds are listed separately. The parent already
contains scenario evidence from earlier milestones, so every arm fails the assumptions condition.
The older references are the 29 orders that the Meridian gate used and the three append-only steps
after it. The parent is the reference and gets no verdict.

## Sensitivity

* Primary: 2,000 paired project draws with seed 438 for the panel, its two strata and the real
  history. All changes of a project are drawn together. Every arm sees the same draws.
* Exploratory: 10,000 paired draws with seed 95970 on unchanged tests. Projects are drawn inside
  their stratum where a population has several strata and no project belongs to two of them.
* Intervals are the 2.5 and 97.5 percentiles of the defined draws. Undefined draws are counted.
* One project is left out at a time. The range names the projects at both ends. The full history
  is included, so that the largest authored groups are left out as well.
* The concentration table gives the share of each project in gained, lost, dropped and added tests.
* Uncertain labels are read as affected and then as unaffected, for all arms alike. The bounds of
  a single arm read its unknown picks and omissions against it and for it. They are never
  subtracted between arms.

The panel is small, and a larger number of draws does not make it representative.

## Commands

```sh
.venv/bin/python -m scripts.policy_study --facts reports/operation_facts.json
```

This is the full run with two processes, and `--processes 1` or `3` gives the same bytes. It
stops when a receipt, a sealed capture, a published starting count or the shape of the facts file
is wrong, and otherwise writes three files.

| File | Content |
| --- | --- |
| `reports/policy_study.md` | compact tables, also printed |
| `reports/policy_study.json` | every number, population, interval, moved test and counterexample |
| `reports/policy_study-table.json` | the orders of every arm with the draft labels |

`--smoke` runs the same code on the same input with 100 and 200 draws, and writes
`policy_study-smoke` files instead. The third file is a score table, so the shared scorer can
recount any pair of arms without this study:

```sh
.venv/bin/python -m scripts.review_metrics reports/policy_study-table.json --left parent --right combined
```

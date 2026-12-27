# Horizon v1 engineering case study

**Keep experimental selection offline.** CodeImpact's production analyzer
ranks Python tests using revision-specific evidence. Horizon asked whether
more precise source proofs could close missing paths and justify shorter
review queues on other projects. It helped on earlier changes. On the
next supported projects, every order tied. Independent checks also found
unsound decisions in the candidate.

[Reproduction](../datasets/horizon-v1/README.md) ·
[Review workspace](DASHBOARD_REVIEW.md#horizon-review-guide) ·
[Demonstration](HORIZON_PORTFOLIO.md) ·
[Previous study](ATLAS_CASE_STUDY.md)

## A package import that changes the answer

![The package collision with each provider visible](screenshots/horizon/13-collision.png)

A Python initializer publishes a function named `apps`. Importing the
child module `market.apps` can then bind a module object to the same
parent attribute. A test imports that attribute as `count`, passes it
through a list and invokes a nested function on the module. Atlas
mistook the binding for the first function, judged the test isolated
from the edit and removed its recommendation. Its verifier agreed.

Horizon preserves that [original result](../datasets/atlas-v1/REVIEW.md).
It models import order and child publication. A separate flat-package
checker enumerates candidate children and providers. Either revision
can veto a withdrawal. On the authored collision the result is to keep
the conservative dependency. On nine actual package exclusions, the
existing withdrawals pass the stronger check. They are counted once,
as Atlas improvements. The new package checker adds zero measured
precision gain.

A second independent review later constructed a more difficult case.
One module imports a child indirectly and overwrites a class export
before a fixture tries to instantiate it. The flat exclusion check
does not guard the separate callable proof. The new positive path
assumes that the class survived. This is one reason to use a single
event model for all consumers of a binding, with an independent
checker for the final witness. See [all six findings](../datasets/horizon-v1/REVIEW.md).

## Evidence before ranking

```mermaid
flowchart TD
    A[Base and head source plus verified captures] --> B[Revision-local facts]
    B --> C[Imports, binders, arguments and allocation sites]
    C --> D[Reach a changed operation]
    C --> E[Reject all applicable routes]
    F[Named driver assumptions] --> D
    G[Preserved Atlas records] --> H[Inherited package safety checks]
    D --> I[Source verification and graph checks]
    E --> I
    H --> I
    I --> J[Separate membership and ranking projections]
    J --> K[Exact budget views]
    L[Blind draft judgments] --> K
    J --> M[Read-only investigation]
```

The [implementation map](../datasets/horizon-v1/CONTRACTS.md) describes
the precise grammar and limits. The engine receives the two sources,
stable test identities, prior evidence and applicable runner records.
Repository identity and draft outcomes stay outside inference. A witness
records the revision, lexical owner, location, binding and decision.
The last step identifies the changed expression, including an expression
whose evaluation could itself fail. A complete test execution is not
implied.

### Reaching a call

![Inspect a recovered wrapper invocation](screenshots/horizon/17-recovered.png)

For Diana, the fixture produces an injector. The decorator captures that
receiver. The unchanged test invokes the resulting wrapper, entering
the edited loop. Six callers gain evidence. The analogous Crinkle
construction needs a Pydantic initialization scenario for five callers.
Those five are conditional. Banking supplies a seventh source case
through literal argument evaluation and the first operand of a lookup.
It matters that a name lookup can fail after the operand has been reached.

The new [driver scenarios](../datasets/horizon-v1/DRIVER.md) account for
another 16 definitions in three pytest projects. Thirteen need a nested
pytester session, three use an ordinary direct request. The proof checks
plugin eligibility, activation, request and the first relevant operation
in order. It never concludes that a plugin ran merely from registration.
Observed primary gains for explicit plugin loading alone are zero.
The common activation sequence appears in three development repositories.
Each endpoint grammar is supported by only one of them. Decorator delivery
appears in two, with the qualification above. Neither family has an
independent prospective improvement here.

### Withholding a path

![The two rejected dispatches and their changed operations](screenshots/horizon/19-withdrawals.png)

One Animal Case test supplies a keyword that the dispatcher cannot bind.
Another selects the first raising guard. Both previously had a graph
path to edited providers. The bypass analysis checks literal setup,
arguments and every applicable target in both versions. The Tomli
examples concern postponed annotation changes and the possibility of
observing them. None of the 14 callers in the two related cases reads
the changed annotations or those files as source under the stated
conditions. They constitute one related family of evidence.

The [case-by-case review](../datasets/horizon-v1/WITHDRAWALS.md)
explains why these 16 draft removals look supportable. The general
rules still admit a private-name alias and a source reader which make
other withdrawals unsafe. A draft improvement cannot override a
counterexample. Continuing to show both earlier and newer evidence lets
a reviewer inspect the competing reasoning.

## Results

The tables below use unchanged tests at full budget. TP, FP and FN refer
to source judgments about reaching an edit. Human review is pending.
Each unknown consumes one review slot and is excluded from classified
ratios. Precision uses TP / (TP + FP). Recall uses TP / (TP + FN).
Accuracy uses (TP + TN) / classified. Reduction uses the entire eligible
population. See [macro and micro results](../datasets/horizon-v1/RESULTS.md),
[budget views](../datasets/horizon-v1/BUDGETS.md) and
[each changed ID](../datasets/horizon-v1/CHANGES.md).

### Previously examined changes

| Order | TP | FP | FN | Precision | Recall | F1 | Accuracy | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Production | 1,025 | 866 | 201 | 54.20% | 83.61% | 65.77% | 63.50% | 31.64% |
| Atlas | 1,141 | 665 | 85 | 63.18% | 93.07% | 75.26% | 74.34% | 34.18% |
| Atlas with scenarios | 1,181 | 665 | 45 | 63.98% | 96.33% | 76.89% | 75.71% | 32.99% |
| Horizon source | 1,148 | 649 | 78 | 63.88% | 93.64% | 75.95% | 75.13% | 34.45% |
| Horizon with scenarios | 1,209 | 649 | 17 | 65.07% | 98.61% | 78.40% | 77.22% | 32.63% |

All 483 changes are development data. The 3,353 eligible definitions
include 401 uncertain selections across these orders. The source arm
inherits the ordinary Atlas order including any assumptions already
attached to individual paths. The combined union uses a further 40
Atlas and 21 Horizon conditional selections. It is an envelope of
possible environments. It cannot describe one verified installation.

At fixed TP, reaching 80% precision on the conditional development
projection would require removing another 347 FP. The source projection
would require 362. The last two Atlas-era cohorts had many conservative
module paths. Declining to remove those without ruling out startup,
fixture and indirect execution preserves useful coverage at the cost
of extra review. See the [cluster audit](../datasets/horizon-v1/DIAGNOSTICS.md).

### Previously unseen projects

The [ordered screen](../datasets/horizon-v1/screen/PROTOCOL.md) sought
14 general and 14 enriched projects. It exhausted its budget with
13 of each. Two prediction-blind agent drafts agree on 290 of 306
definitions. The primary analysis uses the first draft, including its
disagreements. Neither review supplies human ground truth.

One [unsupported module layout](../datasets/horizon-v1/INTERRUPTION.md)
interrupted the reference ladder. The original zero-byte reservation,
logs and implementation remain available. The harness records that
failure explicitly, keeping every file and judgment. No replacement
was drawn. The [first successful observation](../datasets/horizon-v1/fresh-first.json)
covers 25 supported projects. All 34 orders agree on every one.

| Cohort | Projects | TP | FP | FN | TN | Unknown in | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| General | 12 | 42 | 13 | 23 | 47 | 2 | 76.36% | 64.62% |
| Enriched | 13 | 45 | 32 | 9 | 56 | 1 | 58.44% | 83.33% |
| Together | 25 | 87 | 45 | 32 | 103 | 3 | 65.91% | 73.11% |

Across 282 supported unchanged definitions, F1 was 69.32%, accuracy
71.16% and reduction 52.13%. The whole-head result including 12 direct
edits was 99 TP, 45 FP, 32 FN, 103 TN and three unknown picks.
Counting the nine additional unavailable affected unchanged tests as
unreached gives end-to-end affected coverage of 87/128, or 67.97%.
These results cannot estimate population prevalence or failure rates.

Twenty-five of the 32 unchanged misses are concentrated in four empty
queues. The special review aid identifies four missed tests and one
uncertain definition on one of those projects. They remain unranked.
The [prospective error analysis](../datasets/horizon-v1/FRESH_ERRORS.md)
explains why each cluster stops. At the current TP count, 24 of 45 FP
would have to go to reach 80% precision. At the current denominator,
nine more affected picks would reach 80% recall. These are separate
arithmetic targets. Neither change is guaranteed achievable.

## Cost, deployment and review

The [profile](../datasets/horizon-v1/PROFILE.md) separates the large
active proof workloads from the [resource gate](../datasets/horizon-v1/PERFORMANCE.md).
Prepared syntax reduces repeated scans but independently rebuilding
complete evidence remains expensive. Exact decisions must match in
cold mode. The [verification ledger](../datasets/horizon-v1/CHECKS.md)
reports automated checks separately from accuracy and safety.

The first trial passed all 45 latency and RSS comparisons. Median
analysis took 77.557 ms on python-aioretry, 209.365 ms on Riprova
and 1,550.865 ms on Traitlets. Median inclusive costs rose to
145.819, 658.365 and 4,230.175 ms with verification and hashing.
Riprova had 0.256 ms of margin. In the separate active Tomli
profile, prepared inference took 968 ms of CPU and verification took
5,924 ms. Passing on three established workloads leaves a genuine
cost problem on large active paths.

No experimental projection is eligible for rollout. There are no
projects with a strict prospective gain and no replicated prospective
precision benefit. The independent safety veto also stands. The shipped
graph, score, CLI JSON and API remain in place. The local read-only
reviewer and UI can be assessed independently. See [the next three
milestones](BUILD_PLAN.md#next-decisions-after-horizon) for the proposed
work on resolution events, empty queues and independent validation.

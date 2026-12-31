# Engineering decisions for milestones 101–104

All inputs are untrusted text. The study neither loads an upstream package
nor invokes pytest on a captured repository. No order here drives production.
See [the frozen contract](CONTRACT.md), [full results](README.md) and the
[blind protocol](../compass-fresh-v1/screen/PROTOCOL.md).

## Why the queue is still noisy

Against the first draft the two disjoint development groups have 814 unchanged
false positives. The 38 on Meridian already count in the 746 historical ones.
On the historical queue 696 of 746 inherited conservative evidence. One,
`export-branch_change test_render.py::test_seconds`, also has a confirmed
operation arrival, leaving 695 conservative entries in the inventory.
On Vantage 36 of 68 have conservative evidence. A justified call into a function can coexist with an unaffected
judgment for a particular branch. A source judgment can itself be wrong.

[The inventory](INVENTORY.md) groups all 878 historical and Vantage errors.
[JSON Lines](inventory.jsonl) keeps the first surviving reason, test spans,
review state, per-arm ranks after removing edits, and what would have to be
shown. The report holds the complete orders and the marked operation spans
per revision. Classifications index the earlier traces by their first open
obligation. They do not independently prove a causal explanation. “Source
disagreement” invites adjudication of the operation and label, including
whether an already proved arrival depends on an external assumption.

| Priority | Opportunity | Evidence and risk | Decision |
|---|---|---|---|
| 1 | Reconstruct superseded code stops | Six candidates in four projects outside the fourteen tox cases. A stopped search can conceal another concern. | Check the same operation, phase, old failure, settings and isolation again. Require both proof families. |
| 2 | Prove the provider of a missing pytest argument | A literal entry point can supply an ordinary fixture or a callable. Registration alone cannot imply invocation. | Separate conditional delivery arms with independent transition checks. |
| 3 | Reserve high ranks for actual arrivals | A small budget can expose a miss even inside an exhaustive list. Blanket promotion disrupted previous budgets. | Exchange conservative slots only in a diagnostic order. Reject a per-case affected drop. |
| 4 | Close paths through callbacks, mutable state and import hooks | Large clusters include client hooks, validation factories, delayed retry wrappers and registration. An alias can survive suspension. | Search for counterexamples. Veto uncertain cuts. Keep unsupported external scheduling and unknown decorators open. |
| 5 | Bound repeated startup and branch work | Repeated initialization dominates several profiles. A later branch may have observed earlier state. | Reuse an unconditional refusal only. Keep every successful path independent. |

The parser, logging, CLI and asynchronous groups require additional contracts.
For example the color formatter needs dispatch through registered handlers and
a group that gets past earlier filters. The image comparison plugin uses an
imperative setup script, a report hook, overridden conftest fixtures and
external image operations. The installed distribution and call arguments
alone cannot establish those paths. A directory-wide fallback, a fixture
name and a test that reaches only the enclosing definition all remain weak
evidence.

## What each analysis can decide

1. The original shipment and frozen studies produce immutable queues and
   their own explanations. Milestone 98 supplies the pre-withdrawal order.
   Milestone 100 supplies the starting comparison and the checked sibling
   effects. A previous exclusion still prohibits adding a test.
2. [Milestone 101](../proof-obligations-v1/README.md) authenticates the
   actual older uncertainty, matches its operation and checks intervening
   decisions. The [independent replay](../../scripts/proof_obligations_check.py)
   does not accept a line of prose as a release from an old constraint.
3. [Milestone 102](../isolation-guard-v1/README.md) checks every proposed
   removal, including the earlier ones. Only the source producer and a
   freshly reconstructed answer together can clear the extra veto. When a
   visible write is delegated to the two existing sibling proofs, both must
   identify the file as unrelated or restored on that side. Missing evidence,
   failure or conflicting effects retain the earlier order. The
   [failure inventory](../isolation-guard-v1/FAILURES.md) separates constructs
   known to pass older checks from defensive refusals.
4. [Milestone 103](../../scripts/compass_entry.py) proposes additions. A
   single literal pytest11 provider in a src package augments a pytester
   registration for the projection only. The method never writes the
   projected text to either capture. The [second pass](../../scripts/compass_entry_check.py)
   reads the source again, checks package and fixture ownership, declarations,
   applicable configuration, operation identity and the active call chain
   in each revision, then asks the independent operation checker to reproduce
   the arrival. A returned closure requires its own invocation. The bare
   method of an unrelated class cannot hide a module fixture.
5. [Decisions](../../scripts/compass_decisions.py) preserve parent order
   through withdrawals and append accepted new tests by ID. The guard, two
   entry paths, proposed cuts, combined method and two optional rankings can
   be compared separately. The proposed M101 order is an ablation without
   M102. Use the combined order to inspect the actual successor.

The plugin comparison assumes an isolated environment with the exact
distribution installed, entry point loading enabled, no extra plugins,
default options and successful setup. Also assume ordinary imports of
external dependencies and no hidden order-dependent import effects when
the installed provider loads earlier than in the projection. An explicit
pytest disable, alternate startup effect, incompatible pluggy signature,
unknown provider, new competing fixture or rebinding blocks the proof.
No result asserts an actual runtime failure.

## Accounting

Each budget applies separately to each change after filtering the whole,
unchanged or edited population. Unknown picks occupy slots. For a given
pool, let A be the affected definitions, U unaffected and P the selected
tests. TP is |P ∩ A|, FN is |A − P|, FP is |P ∩ U| and TN is |U − P|.
Precision uses TP + FP, recall uses |A|. F1 is twice TP divided by
2 TP + FP + FN if both rates exist. Undefined ratios are null. Specificity
is TN / |U|. False-positive and false-negative rates divide by |U| and |A|.
Selection rate divides all picks by all definitions. Reduction is its
complement. Utilization divides by available slots, capped by pool size per
change. Counts include selected uncertain and unclassified tests separately.
The JSON counts named disputed and unknown denote all uncertain and
unclassified tests respectively, regardless of selection.

Coverage counts direct edits or verified operation evidence available to
that arm. Resolved function evidence alone does not qualify. Conservative
frequency uses that arm's inherited evidence on remaining picks. The two
simple controls select everyone in ID order or only directly edited tests.
Their orders are reference policies. They make no claims about call paths.

Micro totals pool counts. Macro means first pool by repository or authored
family, then average defined ratios equally and report how many projects
contributed. Per-project counts and paired leave-one-project-out deltas
show concentration. These purposive samples and correlated source drafts
do not justify a population confidence claim. Strict improvement requires
a gain against all reference analyzers at the same comparison point. Losses
are checked per change, including displacements, even when totals improve.

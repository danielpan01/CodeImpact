# Milestone 3 · When does CodeImpact keep a test?

**December 31, 2026 — Product safety review closed. Release blocked.**

When a verifier cannot establish why an earlier recommendation should
disappear, keep its original evidence and relative order. When the
evidence for a new recommendation fails, withhold that addition. Report
an incompatible input separately from an empty queue.

This is the stopping point for the [product roadmap](USAGE.md#product-roadmap-alongside-analyzer-development).
The [engineering plan](BUILD_PLAN.md#next-decisions-after-horizon)
also evaluates research candidates for adoption. Those release conditions
still apply. No research engine was enabled.

## A concrete decision

A test calls a method through a fixture. The package exports a class,
then imports a submodule with the same name. At the point of the call
the package attribute can already refer to the submodule. Treating the
old class binding as current would recommend a test on a false premise.

Run the [package comparison](PACKAGE_SAFETY.md#try-the-pair) and compare
eager publication with a deferred import. Only the eager write changes
the binding before lookup.

```sh
.venv/bin/python -m scripts.evaluate_package_safety --examples
```

## What was checked

| Question | Evidence and disposition |
| --- | --- |
| Could an import replace the provider? | The [Atlas collision and six Horizon probes](PACKAGE_SAFETY.md#probe-matrix) cover implicit parent writes, whole from-lists, private names, source reads, missing receipts and expanded arguments. The successor controls preserve the earlier test, decline the new claim or resolve the correct provider as appropriate. |
| Is the receiver or argument actually the one used? | [Private names](PRIVATE_NAMES.md), [field owners](FIELD_OWNERSHIP.md) and [binding](CALL_BINDING.md) distinguish a receiver from an unrelated holder, check the first rejection and preserve calls made while evaluating arguments. The [TestCase check](../datasets/case-owner-v1/README.md) rejects both overwritten launchers and keeps the ordinary control. |
| Can the edit still be observed? | [Indirect reads](SOURCE_OBSERVATION.md) can defeat an exclusion even without calling the edited function. The [runner review](RUNNER_EVIDENCE.md) checks base and head separately. Missing or altered support cannot justify a withdrawal. |
| Does each source file have a valid identity? | Of 561 pairs, 559 use [ordinary module identities](LAYOUT_ELIGIBILITY.md). The duplicate owners in Horizon 082 remain unavailable. Prism 157 gets a separate [path-based check](FIXTURE_IDENTITY.md). Its seven requests stay withheld because the parent at line 56 is unresolved. |
| Did fixture setup, the constructor and the operation all run? | [Activation](FIXTURE_ACTIVATION.md), [external assumptions](EXTERNAL_ACTIVATION.md) and [lifecycle](DEPENDENCY_LIFECYCLE.md) distinguish syntax from execution evidence. An installed dependency or fresh instance cannot be inferred from a name alone. |
| What value reaches the call? | [Receiver state](RECEIVER_STATE.md), [nested calls](CALL_EFFECTS.md), [forwarding](KEYWORD_FORWARDING.md), [scalar conversion](SCALAR_CONVERSION.md) and [constructor binding](EXTERNAL_CONSTRUCTOR.md) check the order of effects and ownership before attributing a value. |
| Is the original state restored? | [Method dispatch](OBJECT_MUTATION.md) and [container aliases](CONTAINER_ALIAS.md) distinguish putting an object back from undoing a write to it. The observation stops at the inspected expression. Cleanup after suspension remains unknown. |

## Earlier withdrawals

The [runner ledger](VALIDATION.md#runner-evidence-and-revision-verification)
compares Safe runner with Meridian combined across 560 supported pairs.
The reverse replay preserved all 2,849 entries. There were 132 membership
changes across 24 pairs, comprising 98 additions and the 34 withdrawals below.
The evidence checks apply to these changes. They do not independently
certify every decision inside Safe runner.

| Source of the withdrawal | Count | Recorded supporting evidence |
| --- | ---: | --- |
| Atlas | 9 | [Package isolation and the child collision](../datasets/atlas-v1/REVIEW.md) |
| Horizon | 16 | [Two rejected or guarded calls and fourteen annotation observations](../datasets/horizon-v1/WITHDRAWALS.md) |
| Prism | 6 | [Companion and helper calls](../datasets/prism-v1/PRECISION.md) |
| Meridian | 3 | [Two timestamp bounds and one default argument](../datasets/meridian-v1/EXTRAS.md) |

All 34 retain the recorded support under the existing contracts. The
[original damaged-input trials](VALIDATION.md#runner-evidence-and-revision-verification)
show how removing a link restores its corresponding withdrawal or blocks
its addition. No historical judgment was rewritten.

## Release decision

The strict reviews still reject [Atlas](../datasets/atlas-v1/REVIEW.md),
[Horizon](../datasets/horizon-v1/REVIEW.md), [Prism](../datasets/prism-v1/REVIEW.md)
and [Meridian](../datasets/meridian-v1/REVIEW.md). Each reproduces an
unsafe premise in a frozen candidate. Successor controls catch those
specific examples. The [resource failure](../datasets/meridian-v1/PERFORMANCE.md#aioretry_policy)
and [transfer requirements](../datasets/meridian-v1/RELEASE.md) still
prevent adoption. Keep the shipped analyzer and required test jobs in place.

Reopen this product review if a protected path disappears, an unsupported
claim gets accepted or a release proposal depends on an unproved assumption.
The [missed-test study](MISSED_TESTS.md) adds conditional evidence only.
[Reproduction and local checks](VALIDATION.md#product-milestones-3-and-4)

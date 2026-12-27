# Horizon v1 independent safety review

**Block selection changes.** A new projection has to survive attacks on
its premises as well as reproduce its measured predictions. The tests
below hold the experiment accountable to both standards. No rules or
historical decisions were changed in response to these results.

## Run the negative controls

From the project root, after `make evaluate-horizon`, use

```sh
make review-horizon
.venv/bin/python -m scripts.review_horizon --require-safe
```

The first command checks that the problems can still be reproduced. The
second should exit **1**. Its output and `reports/horizon-veto.json`
are a separate review of the [frozen policy](RELEASE.md). An analytical
eligibility flag alone cannot authorize release. The two checks use data
constructed in [review_horizon.py](../../scripts/review_horizon.py).
The upstream-looking code inside those strings is inert, including the
apparent file read. An independent agent found the examples after the
candidate freeze. There was no independent human adjudication.

## Three contradictions accepted by both passes

| Source fact | Result of the frozen projection | Missing obligation |
| --- | --- | --- |
| A TestCase method binds `__role = 'bad'` then `_T__role = 'ok'` in class `T`. | It drops a resolved dependency, expecting an invalid option to raise before the edit. | Python's class-name mangling gives the two targets the same local key. The actual argument passes the guard. Normalize private names before checking aliases or decline the entire class scope. |
| A helper returns the defining file's text. A test searches it for the removed typing name. | It drops a fallback because nobody accesses the postponed annotation object. | File content is a separate observable. Track the file being read and the actual destination of those bytes. A read of an unrelated data file need not veto a cut. |
| The initializer imports `Shelf` from `store`, then loads `aux`, which imports a child module named `Shelf`. | It adds an apparently proven call through a decorated fixture value. | The child publication replaces the class on the package. The constructor would call a module. The positive proof must replay transitive parent writes independently of the simple facade lookup. |

Each counterexample reconstructs the production and predecessor graphs,
then checks the actual inference and verifier on both sides. The independent
review identified issues shared by the two passes. Matching signatures
establish reproducibility. They cannot establish soundness.

None of these are new label disagreements. A separate
[case review](WITHDRAWALS.md) covers all 16 actual development withdrawals
and their residual assumptions. The two observed decorator packages have
no matching transitive child modules. There is no basis here to relabel
any measured test. The known [Atlas veto](../atlas-v1/REVIEW.md) still
applies to Atlas. Horizon's flat-package isolation check catches that
example and checks all nine historical package withdrawals. Its narrower
success cannot validate every other use of a package import.

## Additional limits

1. **Whole from-list order.** In `from shop import calculate as cost, handler`
   the import machinery may load a missing `handler` before binding
   `cost`. Loading it imports `shop.calculate`, replacing a package
   function. The generic loader binds the function too early. This probe
   demonstrates an incorrect binding. It does not show a passed final
   flat-package exclusion.
2. **Verifier mismatch.** Inference accepts an expanded literal list
   passed to a lookup, then verification rejects the claim with
   `Lookup: Unknown input`. This is a fail-closed availability defect.
   The projection should decline before it proposes such a claim.
3. **Absent runner records.** A truthy envelope containing two null
   revisions gets past the inner withdrawal check. Neither side supplies
   a verified tree. The inputs in this study are limited to
   authenticated snapshots. The separate release audit now checks both
   receipt envelopes before validating withdrawals. Do not expose the
   research engine as an API.

## What would change this decision

Start a new version with independent tests for these six failures. Check
whether the consumer's actual object identity, activated runner and
observable values survive competing assignments. Test missing premises
on either side. Reject an entire certificate if validation cannot describe
the same argument form as inference. Keep this frozen version, including
its failures, as a development reference. A new design also needs a
new prospective comparison and the full resource trial.

# Additional exclusion checks

The [first experiment](first-result.json) is immutable. An adversarial
review **after measurement** found authored counterexamples to its
exclusion contracts. They were constructed from small synthetic examples
and the historical Cachetools pair. They use neither the five new
projects nor the new labels. The original experiment should be used
only to reproduce its measurements.

For further offline work, use
[`scripts.scope_safety.Experiment`](../../scripts/scope_safety.py).
It runs the frozen engine and independently checks proposed removals.
An objection in either revision restores the incoming HTTP witness
and position relative to the surviving tests. The outer decision is
authoritative even if an inner `proof.remove` is true. The validator
rechecks the graph, rebuilds the original proposals cold, reapplies the
vetoes from source and compares the ledger and orders. This step
cannot admit an extra exclusion or modify a ranking tier.

| Counterexample | Why an outgoing graph alone misses it | Additional requirement |
| --- | --- | --- |
| Another module subclasses a unittest receiver or its mixin | The subclass imports the original test. Its setup or cache provider can enter the locked closure under the same stable test ID. | Reject references to the test module from other files, including wildcard and aliased dynamic imports, and unsupported reflective receiver lookups. |
| Membership assertion on a disabled cache | The absence of a cache variable and a failed lookup for an expression both appeared as a missing name. Python still calls the expression supplying the container. | A membership check requires the proved unlocked mapping and a named container. |
| An assertion fails and formats the cache | The representation can call another helper directly or through a property. | Check the complete representation AST and the unshadowed list constructor when a custom cache can be formatted. |
| A second edit introduces a stray `break` | A parser can produce an AST for invalid control flow. A later import could fail. | Check loop context, including function, class and loop-else boundaries. |
| A helper's local is mistaken for a global in the outer function | A set of names pooled across nested scopes does not establish lexical resolution. | Inspect the standard Python symbol tables for all reachable scopes. |
| An unchanged peer inspects its traceback line | A newly registered sibling can shift source positions. | Reject code and frame metadata reads and escaping traceback values. Allow the logging form that destructures `sys.exc_info()` and never reads the traceback. |
| A class pattern extracts the globals dictionary | Pattern attributes have no ordinary attribute node. | Decline pattern matching in a reachable definition. |

The [17 focused checks](../../tests/test_scope_safety.py) include positive
controls, direct and aliased imports, both membership predicates, a
property reached by error formatting and the two forms of scope escape.
The earlier 15-check counterexample run against the frozen implementation
had 13 failures and two passes. A subsequent dynamic-import alias control
failed until the veto inspected imported names. Keep these observations
separate from both the development counts and the fresh evaluation.

The additional pass allows 32,000 syntax nodes per revision and a
4,096-node reference traversal per companion claim. Ordinary imports,
valid supported source, isolated collection and tests, no external
plugins or instrumentation, and the original binding assumptions
remain necessary. The check cannot certify arbitrary dynamically
generated subclasses, runtime mutation or side effects in installed
dependencies. Static graph completeness is relative to those assumptions.

`make evaluate-module-scope` checks the extra review's source digest
separately and verifies every proposed exclusion against the original
request digest. All four cases with exclusions pass unchanged. The
review only considers exclusions. It cannot recover a missed definition.
The guarded version has no independent fresh transfer win or production
approval. Keep the shipped defaults and complete suite.

## Whole-study cross-check

A separate run with hash seed 73 constructed the guarded experiment
with `cold=True` on every one of the 392 original requests after
reversing file order in both trees. For each case, it verified the
canonical request hash, called `analyze` and `validate`, compared
the entire ledger and all four projected orders, and compared the
stable report, HTTP and scope digests to `cases[id].combined`.
All 392 matched. The SHA-256 of the canonical case-ID to signature
mapping is
`d321e66782b6e71368829016522803cce466816911c49975930a5bd2dce7fbec`.
This is a post-measurement equivalence check, with no new labels or
claims about unseen data.

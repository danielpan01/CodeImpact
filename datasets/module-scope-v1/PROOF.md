# How an exclusion is justified

[Source review](DEVELOPMENT.md) · [Companion slice](COMPANION.md) ·
[Decision rules](RELEASE.md) · [Inspect a test](GUIDE.md)

## Boundary

Only the offline experiment changes. Start from the exact HTTP dispatch
combined graph and order, including its existing exclusions. Keep the
graph, direct edits, precise recommendations and production score policy.
Each new exclusion needs a conservative witness fully present on both
sides, an unchanged test, and independent positive proofs of irrelevance
for the relevant edits. Absence of a resolved call is insufficient.

The source model assumes complete captures, valid Python under the
project's intended runtime, ordinary imports and builtin bindings,
standard unittest and pytest collection and isolated tests. It cannot
observe third-party hooks, import instrumentation, generated modules,
unmodeled fixture injection, edits to non-Python configuration, or state
leaked between test executions. No analyzed Python is loaded or run.

## Two ways to establish a body bypass

[The production slice](../../scripts/scope_body.py) checks for one or
two edited production files with no file additions or deletions and no
deleted definitions. Compare every top-level AST statement in order.
Only an ordinary existing function can differ, with the same name,
arguments, docstring and passive header. The two supported routes then
apply stricter checks.

1. A test can inspect a callable's identity, truth, name or callability
   without calling it. Require one ordinary scalar-returning function,
   one direct import, possibly a verified one-hop re-export, and a
   test module with passive definitions. Check the binding including
   aliases and reject conflicting names. Only up to eight specific
   assertion expressions in the observed test are admitted. Calls,
   code or docstring inspection, class bodies, marks, hooks, fixtures,
   and computed annotations or defaults defeat this route. This is
   an authored boundary test, separate from the real measurements.
2. [The closure check](../../scripts/scope_closure.py) reuses the
   [verified package and mapping contracts](../../scripts/wrapper_bindings.py)
   and [earlier factory and unittest checks](../../scripts/wrapper_calls.py).
   The factory can construct a disabled, unlocked or locked implementation.
   Require an unchanged AST after masking just the locked implementation's
   body. The old and new locked bodies must be covered by the existing
   lookup and write contracts. Compare all possible concrete receivers
   of each supported mixin test. Require a checked callback and key
   binding, then check every statement of the selected test. A literal
   None cache or an omitted lock with the verified None default selects
   another implementation. Ordinary Python evaluates the selected
   branch before defining the returned function. The alternative body
   cannot execute on that call.

For a mapping, the nonzero capacity must cover all distinct observed
scalar input keys. At zero capacity, the checked setter raises before
eviction. A smaller positive capacity could invoke a different method
through eviction, so the selection remains. Assertion-side key lookups
must name the same verified function, with no package attribute masking
the key module. The proof tracks the difference between invoking the
factory and reaching its returned write. No conclusion about a cache
hit, elapsed wait or actual test pass is required.

This second route accepts the ordinary, zero-size and disabled wrapper
cases in Cachetools. It declines the typed-key helper and per-method
decorators with eager class setup. The edits to the sibling factory
and the unloaded module are separate. The closed package import
walk, audited test initialization and restricted calls exclude them from
the selected test. Locked callers retain their precise evidence. See
[the exact historical source review](DEVELOPMENT.md).

## Collection, fixtures and other paths

The [companion proof](COMPANION.md) separately compares registration,
production declarations, imports, fixture inputs, the test body and
transitive possible names in both trees. It can accept a literal
parameter table added to a different test. A production change in the
same pair requires an independent declaration and dependency proof.

After either slice proposes an exclusion, [the shared engine](../../scripts/scope_engine.py)
traverses **every outgoing edge**, including the edges absent from
the displayed witness. Each revision has its own visited set. Cycles
close on the first completed visit. Reachable changed definitions, any
uncovered changed module, a one-sided edge or an incomplete traversal
veto the proposal. The source checks cover cases where the graph alone
would miss a dynamic route. A graph consistency check alone cannot
establish semantic independence.

Bounds apply before a decision. The production slice accepts at most
32 files and 150,000 source characters per revision, 64 prospective
callers and 4,096 syntax nodes in an edited provider or wrapper client.
The shared check allows up to 80 proposals, 12 hops and 256 inspected
edge IDs per traversal. The [companion limits](COMPANION.md#assumptions-and-limits)
apply independently. These are local cost ceilings. A limit keeps
the existing recommendation. The offline engine does not add a new
process-wide memory limit.

## Witness repair

If a retained bilateral path consists of a call into a changed
definition followed by its enclosing module edge, the first edge is
already sufficient for a resolved definition-level witness. Verify
both edge IDs, both revisions, the changed target and the enclosing
module, then reuse the first edge and existing fan-in score formula.
Keep the full previous route. This repairs the two observations of
`test_date_and_delta`. The ordinary executable statements of that
function are unchanged. The proof establishes a call to a changed
definition, with no assertion of a changed outcome or an evaluated
postponed annotation. The combined order inherits the HTTP ranks
after exclusions. A separate diagnostic recomputes ordering using
the repaired score to expose any trade-off.

## Integrity

The candidate reconstructs the HTTP graph with the predecessor's
independent validator, then repeats the source checks separately per
test and compares the entire ledger, order and projection. The new
report can only filter references or take a validated prefix. The
source captures, settings, implementation pins, earlier witnesses and
rank orders are checked separately. Reversing file insertion order and
recomputing all historical reference arms cold are independent checks.

Regression tests exposed teardown hooks, a conftest named as a
provider, a malformed return body, a key re-export alias, a masked
package key attribute and an eviction route to a locked call. All
now prevent exclusion. Tests also alter a recorded proof range and
introduce a competing call in just one revision. Source controls and
static draft labels cannot establish universal absence of false negatives.

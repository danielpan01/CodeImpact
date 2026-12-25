# Setup, dispatch, exclusion and ordering

This offline experiment extends the frozen [policy transfer engine](../policy-transfer-v1/PROOF.md).
The [inventory](INVENTORY.md) identifies every previously missed caller.
[Per-test paths](PATHS.md) give both revisions of all 31 positive setup
proofs and the seven negative decisions. The [HTTPX trace](RESPONSE.md)
covers request entry through increment and contrasts the success path.

## Model and bounds

Read Python as syntax. No snapshot is executable input. Assume normal
collection and imports on the declared CPython 3.10 target, independent
tests, ordinary library bindings and no outside mutation, tracing or plugin
interference. The host tools run on Python 3.12. A proof stops at the
reviewed operation. It establishes neither subsequent execution nor the
outcome of an assertion.

[Exact values](../../scripts/http_flow.py) reuse the analyzer's literal
representation. A value carries a kind, payload and sorted source sites.
Known None differs from unknown. Empty collections, short-circuit comparisons
and membership use only bounded built-in values. Joins require identical
kinds, types and values for scalars or a common callable or class. Mutable
collections and differing values become ambiguous. The queries normally
follow one concrete branch and decline an unknown split. They never
promote a speculative join. [Response evaluation](../../scripts/http_response_flow.py)
extends the existing argument query and frame machinery. Bound methods,
object ownership, partial arguments and state belong to a single query.
There is no persisted abstract heap.

| Boundary | Limit and rationale |
| --- | --- |
| Scope | Up to 32 Python files, 150,000 source characters per side, 64 prospective callers per slice. These are extra limits inside the ordinary request and file bounds. Larger projects retain the predecessor. |
| Callers and arguments | Eight nested hops or expression levels for setup, four successive constructors, one receiver per call, up to 32 arguments, collection entries or parameter rows. A four-hop helper path and short literal sequences suffice here. No recursive expansion. |
| Paths | One active execution state per query, at most four inputs to an exact join, 64 entered contexts, no allocation-site merging. Parameter rows must agree on path and operation. |
| Work | 2,048 steps, 256 statements and at most 256 distinct sites per setup fact. The six-row method caller consumed 474 steps, 198 statements and 24 contexts during development. Smaller statement caps discarded valid rows. Response queries use 3,072 steps, 160 statements and one bounded loop re-entry. The measured failed async caller needs two passes to observe the delay. |
| Space | A parse cache belongs to one snapshot and holds at most 32 modules. Integers stop at 128 bits in the scalar domain, text uses the analyzer limit. Queries are discarded between callers. The ordinary worker limits still apply in production. Offline Python has no additional process-wide hard allocation cap. Peak RSS is measured separately with a 12 MiB incremental limit. |

These are conservative engineering ceilings chosen with development traces,
not estimates of real project distributions. Failure to resolve an import,
unsupported syntax, shadowing, conflicting writes, ambiguous control flow
and exhausted work all stop the added proof. No negative judgment follows
from a missing proof.

## Constructors

[Setup](../../scripts/http_setup.py) handles one edited initializer in a
flat or one-level package. It checks both trees, unambiguous imports,
closed package exports and one copy of each binding. A previous star
export can survive only when it exposes the same provider. Inspect
function-wide bindings, including later local assignment, before treating
a name as global. Check the entered prefix in execution order. A literal,
known local, local callback definition without eager effects or a verified
inline argument may precede construction. A helper can delegate to the
constructor. A call in the context expression precedes entry into the
context manager. No later use of its result follows automatically.

An initializer can contain a single direct field write with a supported
literal or argument expression. A separate rule reuses the predecessor's
None guards, set defaults and normalized set comprehension. It checks
the sufficient prefix and binds actual parameters at each cooperative
super call. A class keyword, custom allocation or assignment hook, data
descriptor, multiple inheritance, prior raising operation, unknown
expansion or unsupported default defeats this path. General arbitrary
factories, object reuse after escaping a helper and custom async fixture
graphs remain open.

In the [aiohttp-retry capture](../policy-transfer-v1/group-a/aiohttp_methods.json),
the shared client helper calls the test app and obtains the app property,
then awaits the supplied fixture before constructing the client. The
[driver files](../policy-transfer-v1/group-a-driver.json) declare pytest
async auto mode and pin pytest-aiohttp 1.0.5. They leave aiohttp unpinned.
The [setup contract](../../scripts/http_contracts.py) therefore explicitly
assumes aiohttp 3.9.5, successful local fixture setup and ordinary session
creation in an active loop. See [Application.__call__](https://github.com/aio-libs/aiohttp/blob/v3.9.5/aiohttp/web_app.py#L505-L507)
and [the fixture factory](https://github.com/aio-libs/pytest-aiohttp/blob/v1.0.5/pytest_aiohttp/plugin.py#L127-L154).
It verifies the source-owned route registrations, fresh app and getter.
It also assumes normal standard-library logger lookup and integer seeding
of random generators. No random result is required.

The 25 additional definitions break down into four literal or seeded
cases, two local callbacks, three inline arguments and sixteen delegated
defaults. The latter sixteen depend on the explicit aiohttp scenario.
These are disjoint trace categories, not isolated causal effects. Even
the six previously resolved paths can receive more setup detail. In
both revisions the default branch at client.py:210 reaches
ExponentialRetry, then RetryOptionsBase at retry_options.py:58–65,
then the edited methods write at line 35. The later membership check in
client.py:92 remains unknown, including for the two reviewed controls.
No response status follows from an application route name.

The two unchanged misses are both in tests/test_client.py. In
`test_add_trace_request_ctx`, TraceConfig at line 165 and the signal
mutation at 166 precede client construction at 168 in both versions.
In `test_additional_params`, BasicAuth at 467 precedes helper entry
at 468 in base. The head locations are 478 and 479. These external
constructors are outside the contract. Their normal completion remains
unproved.

## Negative evidence

[Exit analysis](../../scripts/http_exits.py) first diagnoses a reachable
literal return or ValueError. Only a guaranteed matching exception in
both revisions can support withdrawal. Require a single synchronous
argument-free test with one matching exception context and one keyword-only
construction at that site. Check argument names, defaults, literal
comparisons, guard order, the exact executed prefix and built-in exception.
An optional new parameter defaulting to None must be omitted and cannot
alter any executed guard. Binding failure, a different exception type,
a second call or attribute read, a changed guard, an unknown earlier
effect or a competing edge keeps the recommendation.

For the HTTPX pair, neither revision reaches the instance writes after
validation. The new retry_on_exceptions binding has no earlier use. The
tests never inspect the class constant. The closed declaration pass
checks stable import targets, allowed passive typing and exception tuple
changes, sibling registration, fixtures and class bindings, including
the new companion tests. The unchanged module edge survives in the
graph. These findings depend on the isolated-test and version assumptions
above. They do not license blanket exclusion of all callers that raise.

## Report and ranking

[Integration](../../scripts/http_dispatch.py) builds on the unchanged
transfer report. Add a call chain only for a missing or conservative
recommendation. Verify original source sites on both sides, rebuild
indexes with the same typed edges, check every ordered edge ID, then
reconstruct the report and ledger. Recompute fan-in for inherited
resolved calls sharing newly connected targets. Keep the original graph
for exclusions and preserve the old witness for comparison. The
experiment stores operation facts and rank order separately. No public
schema or production default changes.

[Ordering](../../scripts/impact_metrics.py) chooses one best tier.
Direct edits lead, followed by verified changed delays or decisions,
verified setup or existing policy proofs, other resolved paths, then
conservative evidence. Ties retain descending heuristic score, then
stable ID. A successful response with changed setup receives the setup
tier. Duplicate evidence never adds points. The dependency-only arm keeps
the ordinary score order. The ranking-only arm sees only predecessor
proofs. The operation review matches exact bilateral locations, requires
a corresponding reachable delay on the same loop for a bypass, or a
validated earlier raise before a head insertion. Unannotated operations
remain outside the denominators.

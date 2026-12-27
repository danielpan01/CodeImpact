# Atlas proof boundaries

Atlas is offline. Inputs are complete supported Python snapshots,
authenticated supplemental files where available, the previous graph
and test identities. It never executes Python from a snapshot. Ordinary
source paths use a clean process, unmodified builtins, normal imports,
an isolated selected node and the recorded test runner conventions.
No background mutation, injected plugin or unrelated test is assumed.
A claim concerns *entry into a specific expression*, not success,
output differences, equivalence or failure. A driver prefix can reach
an operation even if later collection or setup fails.

[Contract inventory](contracts.json) records upstream Git identities,
immutable source and license URLs, file digests, byte lengths and reviewed
line ranges. The source was read as text. An external contract describes
an explicit scenario. Pinning a source release cannot establish that the
project installed it or that a particular runner selected these options.
The [plugin contract](PLUGIN.md) separately authenticates pytest and
pytest-asyncio. External scenarios use the captured ordinary package
layout, compatible imported dependencies, standard Python import
semantics and no custom site initialization. A scenario assumes
prerequisite external imports resolve without project callbacks,
appropriate file permissions, no developer overrides or concurrent
writes. Each scenario stands alone.

## Registration

`flask-registration-v1` selects one module-level test with the ordinary
pytest 7.4.4 importer, disabling third-party autoload and overriding the
known coverage profile before option parsing. The example package and
extension package have inert initializers. Any earlier named sibling
examples are already loaded successfully, are ordinary modules and have
not modified the target bindings. The importing test and the selected
application are not cached. The proof depends on that sibling state.
Neither default import success nor successful collection is implied.

Under Flask 2.2.5 ordinary construction supplies a fresh extensions
mapping and the two registration methods. Where an inherited constructor
loads a template, the working directory is the captured root and the
literal relative file names a corresponding ordinary blob on each side.
The reader supports a restricted ASCII mapping grammar with two-space
indentation, simple quoted or plain values and a singleton scalar list.
It checks shape and provenance without interpreting YAML. PyYAML 6.0.2
safe loading is a scenario prerequisite. The terminal is registration
method lookup. A lambda body, endpoint, URL request and response are
outside the claim. In particular another example in the *same importing
module* can require Flask initialization, while a separate Django test
module does not supply this route.

## Serializer validation

`drf-fields-v1` selects one synchronous SimpleTestCase via isolated
unittest, with no preconfigured settings and no alternate settings
module. Django 3.2.25 default configuration, initialization and test
environment setup must be present in order. DRF 3.14.0 ordinary serializer
initialization, an input mapping and validation request lead to writable
field access. The importer checks declarations and headers. An ordinary
dataclass with passive defaults supplies the field dictionary. Only
the all-fields or valid exclusion route past the depth and field guards
can request the inherited default provider. Read-only metadata processing
is later. Evaluate a one-clause, unfiltered identity comprehension or the
unshadowed list constructor over that concrete dictionary. The two
operations have distinct source locations. Arbitrary iterables,
metaclasses, custom fields and pre-validation effects are unsupported.

## First consumption

`session-first-v1` selects one ordinary synchronous unittest method.
Compatibility-module imports have their own namespace. Warnings are
nonfatal, logging does not raise, and the fresh Requests 2.32.3 session
has its unmodified initializer and bound request method. No network
response is assumed. The supported query form binds literal identifiers,
ordinary enum and offset defaults and no result cap. Iteration begins
only at the first next call. The delegated generator prepares one page,
including a concrete primitive URL parameter mapping. A null previous
timestamp bypasses the delay. Reaching a changed header argument
precedes network delivery. The second consumption in setup requires
additional facts and is not a witness.

Separately, the source-only generator subset accepts two plain modules,
no extra configuration, an immediately demanded first result, bounded
literal islice, and at most six levels of direct delegation to an edited
literal yield. A generator object alone, prior alternative result,
unresolved cardinality, zero slice and unestablished input all decline.

## Closed sibling exports

Exclusion requires a single paired nested-body change, unchanged
surrounding syntax, an inert flat wildcard facade, an ordinary unittest
module and a disjoint set of explicitly imported sibling functions. The
checker examines the complete reachable sibling modules and the entire
test module. It rejects reflection, hidden attribute patterns, framework
hooks, dynamic module declarations, competing import providers,
configuration ambiguity and arbitrary mutation. A narrow local list
counter may be incremented by a single nonescaping nested helper.
Library primitives retain ordinary semantics. No untrusted third-party
plugin or external package is assumed to import and invoke project code.

The original conservative witness must cover both sides and end at the
changed module. The directed closure in each revision must find exactly
that aggregate target, with no independent changed dependency. The
verifier rebuilds the path with fresh syntax and independently checks
the edge chain, original scope, lexical enclosure and bypass sites.
Overlapping active explanations block exclusion. A declined proof
does not eliminate the original fallback.

## Bounds and failure behavior

Revisions have distinct owners. Charge up to 32 files, 150,000 source
characters and 30,000 syntax nodes per proof, including cache hits.
Evict unused ASTs with their startup checks before exceeding the node
budget. Keep at most 32 transitions per side, 12 modified non-test targets,
128 test definitions and 512 candidate attempts per case. Graph closure
stops above 2,048 edges or 256 visited symbols. Foreign calls, resource
limits and unsupported grammar supply no positive or exclusion proof.
The verifier uses a fresh context for every reconstruction and also
checks identity-bound AST sites, valid transitions, ordering, source and
configuration fingerprints, target bounds, assumption keys and original
graph paths. Reconstruction shares the grammar with inference. The
additional structural checks do not constitute independent human review.

# Meridian v1 proof boundary

Meridian is a local, offline experiment above [Prism](../prism-v1/CONTRACTS.md).
The [selection rules](RELEASE.md) and the [screen](screen/PROTOCOL.md) are
frozen separately from the final observations. Stable IDs retain their
file and qualified name. All dependency paths run from consumer to provider.
There is no production edge, score or probability for these certificates.

## Inputs, ownership and replay

Both passes receive the original source pair, discovered identifiers,
changed declarations, an authenticated predecessor and available Git and
runner receipts. Neither pass uses the request display name (which can carry a
case key). Neither receives draft judgments or expected answers. The historical reports stay intact. Development loads the verified
Prism orders and independently checks the relevant obligations. Prospective
analysis runs the original ladder as well. The ordinary source model assumes
CPython 3.12, supported source roots, normal imports of the captured modules,
the selected test in isolation, ordinary discovery, no instrumentation,
no external monkeypatching and normal built-ins. Framework and setup
conditions beyond that boundary are named below. No source operation
is executed.

[Inference](../../scripts/meridian_engine.py) and
[verification](../../scripts/meridian_verify.py) use separate contexts. A
context is private to a request and revision. Source ranges are inclusive
line numbers and half-open UTF-8 byte columns. Every accepted change has a
base and head proof, tied to the same changed symbol and to the digest of
that side's source, supplemental data and provenance. The checker validates
the original declaration ranges, target expression, intermediate owners,
event order and exact admission assumptions. A separate completeness replay
runs after verification. It cannot supply missing evidence. A malformed
record stops the audit. Failure to establish a new path at search time leaves
the old decision alone.

The inherited [runner inventory](../../scripts/prism_effects.py) checks
raw commits, trees, supported file inventory and recorded configuration.
The checker uses the [separate consumer](../../scripts/prism_guard.py).
Missing metadata cannot be treated as proof of an empty configuration.
Both passes decline incompatible source coding declarations, line separators
that disagree with source ranges and forbidden writes to the debug constant.
There is no target codec lookup. This is a bounded syntax model and does not
certify that arbitrary Python programs compile, import or terminate.

## Ancestor review

[Forward scan](../../scripts/meridian_ownership.py) and
[reverse check](../../scripts/meridian_recheck.py) extend the earlier vetoes.
The first builds possible alias sets. The second follows definitions back
from writes and independently classifies events. The following checks apply
in addition to the original positive proof, never as a sufficient proof
by themselves.

* A cached spelling can change before a read. Treat path slot mutations,
  dynamic mutation and an unproved write destination at a reader as possible
  observations. Limit dormant sibling exceptions to the independently
  validated Atlas provider boundary.
* Collect loads, stores, deletes, imports and reflective observations of
  edited companion names. Even a write to an attribute first resolves its
  owner. A failed lookup can be observable.
* Check method declarations, member reads and competing writes across the
  participating files. Respect CPython type data descriptors, properties,
  instance fields initialized by TestCase and attribute interception.
  Separate an ordinary holder's undeclared fields only for a top-level
  class whose plain initializer copies arguments directly. Unknown bases,
  multiple inheritance, explicit initializer lookup, constructor replacement
  and positional-only receiver ambiguity defeat this separation. A path
  slot write always vetoes a disjointness claim when a reader is active.
* Inspect the script directory in the authenticated tree for a competing
  module or initialized package, including extension and bytecode spellings.
  Decline a standard library claim on possible launch shadowing.

A blocked withdrawal restores the earlier witness in its graph order.
A blocked recovery loses only the unsupported claim. The five authored
examples and earlier seven checks are separate from the measured panel.
The event inventory permits at most 64 files, 400,000 source characters,
100,000 nodes, 1,024 assignment links per reader and 128 recorded events.
Exhaustion vetoes a claim.

## Calls into edited operations

The [ordinary search](../../scripts/meridian_reach.py) follows
[scoped writes](../../scripts/meridian_reach_scope.py). The
[checker](../../scripts/meridian_reach_check.py) rebuilds
[import owners](../../scripts/meridian_reach_owners.py) before binding any
arguments. A wildcard export needs a finite unambiguous supplier.
Supported paths can bind immutable aliases, plain positional and keyword
arguments, defaults, a local provider, an explicitly called returned
function, simple method or class-body decorator application, and a first
consumed iteration. Merely producing a callable is insufficient.

The terminal must be a changed guard, return expression or first call
attempt inside a supported protected block of a modified function.
A registration, skipped operand, unresolved early exit, conflicting
rebind, unverified startup, private-name ambiguity, recursive import or
different provider across revisions defeats the proof. There is no claim
that a changed comparison returns a different value. Signature inspection
uses the CPython 3.12 behavior of ordinary functions with explicit parameter
order, immutable defaults, annotation presence and the empty sentinel.
No runtime introspection of the target takes place.

| Named assumption | What must hold | What remains unknown |
| --- | --- | --- |
| native-package-v1 | The recorded Maturin Python source root and native child correspond to a working installation of this revision. Import publishes the declared names without mutating other Python state. | Execution of native parser or extension code beyond import |
| socket-setup-v1 | Local IPv4 stream allocation, clock, delay and timeout setup succeed. | Connection success, server response, cleanup or the next iteration |
| pytest-provider-v1 | Ordinary synchronous pytest supplies the sole local provider to the selected test without external overrides or interfering plugins. | Autoload, arbitrary fixture scheduling or plugin delivery |

Search permits at most 128 tests, 32 files per revision, 24 changed IDs,
64 candidate callers and 512 caller/change combinations. The source
context enforces 150,000 characters and 30,000 syntax nodes. Per call
proof there are at most six active imports, 12 calls, eight active call
frames and 32 recorded steps per revision. Bounded preparation retains
local immutable lexical name sets. A cold pass reconstructs them.

## Withdrawals

The [guard pass](../../scripts/meridian_cut.py) and
[backward verification](../../scripts/meridian_cut_check.py) require a
bilateral resolved call with no earlier protected proof. Enumerate the
complete alternative graph in both revisions. Independently inventory
the whole runner, scope writes, startup, test registration, fixtures,
all call sites and any single forwarding helper. The supported miniature
layout has two or three Python files, up to 32 eligible resolved callers,
one production body change and at most one added deferred companion.
No extra runner configuration is admitted. Earlier rejection by a numeric
range or exclusion by a literal discriminator must dominate the only
changed operation. A new observer, uncertain argument, competing branch,
unclosed edge or alternative route retains the original evidence. The
possible call sites do not assert execution order. The complete inventory
and retained blockers are in [EXTRAS](EXTRAS.md).

## Export and inference boundary

A meridian-comparison-v1 file carries the complete nested Prism projection,
candidate variant, whole-head order, additional bilateral proof, source
bounds, targets and recorded stops. An outer pool and cutoff reproject
that order. Only the installed projection hashes are trusted for this
local reader. The browser checks shape, order, membership, revision
locations, scenarios and checksum. It does not independently authenticate
source. Use the Python audit for that. The local authored safety examples
are checked separately and are never mixed into study counts. Corrupt
imports leave the last valid local view intact.

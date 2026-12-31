# Isolation Guard v1 · additional obligations for exclusions

Milestone 102 is a veto. Every proposed removal still needs a checked avoidance
proof, prior eligibility, intact provenance and cross-file isolation under the
same runner. A successful scan adds **zero** permissions on its own. A refusal
keeps or restores the parent selection with its earlier evidence. The scanner
never reads labels, case names, prior outcomes or scores.

## Evidence and failure policy

The producer binds the requested test to a unique lexical declaration on each
side. Its plain record names the version, stable test ID and, per revision,
the capture and source digests, Git tree, scope of collected files, number of
scanned AST nodes and definition span. A second pass rebuilds the record from
both snapshots and settings. It reads syntax again and checks exact fields,
types, identities and order. Neither pass evaluates target expressions.

The gate requires an explicit matching digest from the checker. Missing input,
invalid replies, unresolved effects, exceptions, raised deadlines, exhausted
budgets or conflicting evidence all prevent removal. An interrupted worker
cannot produce a confirmation. Only synchronous, complete answers count.
The caller must authenticate the capture against its sealed parent or fresh
manifest. An internally self-consistent replacement capture cannot identify
its own upstream revision.

## Narrow scope

* Inspect both program trees, including files that earlier proofs already
  called loaded. Verify captured blobs and tree structure. Start from the
  predecessor runner rules. Refuse unsupported package roots, competing
  modules, coverage activation, project plugins and alternate runners.
* Reject unmodeled collection hooks, class constructors, implicit subclass
  work, attribute interception, lazy type aliases, registrations and
  unsupported decorators. Check conftests and all test files for shared
  effects, including aliases hidden in containers and reads of a saved
  binding after suspension.
* Local, freshly allocated values can be changed in the same scope when
  the binding is unambiguous. A name initialized from a shared location
  does not acquire that property through an assignment. An in-place update
  can mutate the earlier object even without an attribute store.
* Earlier proofs remain responsible for all ordinary paths, standard library
  semantics, actual invocation and receiver state. This pass cannot prove
  general absence of effects in Python. Supported assumptions are a single
  ordinary pytest process and the captured source roots with no ambient
  changes to loading, collection or external library behavior.

## Campaign protocol

Use small authored programs as inert input. The oracle concerns acceptance
of this additional guard only. An unsafe form must obtain no confirmation.
Safe controls test unnecessary refusals. Deduplicate scenarios by paired ASTs
and configuration, including exact literal changes. Vary scope, side,
declaration order, import and local names, operation, syntax, depth and
exception context. Run development cases before freezing implementations.
Generate the reserved cases only after recording the source pins, with a
different seed and separate receipt. Preserve failures and disagreements.
These are regression checks, separate from repository transfer or human review.

## What each pass reconstructs

The producer traverses the syntax in order. It tracks entered scopes and
import spellings and searches for an allocation that dominates a mutation.
The checker builds a separate parent map, import and store index and walks
outward from the operation. It tests ownership against all competing stores
it sees. It also reads structured package settings independently with
`tomllib`. For root modules the producer checks for cycles with a topological
sort, while the verifier independently eliminates leaves. They share the
earlier snapshot commitment algorithm, standard-library parser, pytest
configuration semantics and this specification. Their agreement is useful
against implementation errors but cannot rule out a shared modeling mistake.

Plain list, tuple, set and dictionary displays with recursively local data
and scalar literal initializations can establish a fresh local binding for
the supported operations. A terminal yield is accepted only as the sole
expression in the final statement. A second suspension or an intervening
callback can require state reconstruction, so the gate declines. For
parameterized tests, automatic ID callbacks, alternate selection options and
nonliteral rows are outside the contract. The limited additions to literal
rows are plain enum member references from captured modules, unary constants
and literal text concatenation and joining. These are extra filters. The
underlying checked proof still owns argument evaluation and delivery.

A revision's `deferred` list records [path, line, field] triples for direct
assignments of literal data to imported owners inside ordinary, undecorated
top-level tests in another collected file. Each path must also appear exactly
once as unrelated or restored in the checked parent isolation evidence on
that side. Implicit, nested, aliased, conftest and same-file writes have no
such exception. Explicit fixture object writes, bounded patch operations
and a direct `sys.modules.pop` remain subject to earlier state analysis.
No exclusion is valid merely because the new scan has no objections.

Bounds per revision include 64 Python files, 500,000 source characters,
500,000 settings characters, 20,000 tree entries and 80,000 syntax nodes.
A file whose syntax size times the count of potentially repeated scope
inspections exceeds 1,000,000 is rejected by the producer. The checker also
meters local binding lookups and scans. The gate does not launch a worker
or implement its own wall-clock alarm. Raised deadlines, missing worker
replies and other failures cannot produce the required digest. A process
that never finishes cannot issue an eligible decision.

## Adversarial grammar locked for this study

The generator is `isolation-challenges-v1` in
`scripts/isolation_guard_campaign.py`. The 31 families cover 27 refusals and
four positive control families. Each is crossed with base only, head only
and both revisions, eight call forms and five surrounding control contexts.
The forms include a package reference, local aliases, a second binding,
a local import, a scalar and an indexed tuple. The contexts include a direct
assertion, a result binding, a guard, an exception handler and a nested
function. The generator reorders declarations and input files. The seed
controls names and file order. Neither naming nor order alone creates an
additional observation. Deduplication uses the paired, name-normalized ASTs
and non-Python configuration. This is syntactic equivalence within the
grammar, not a claim of semantic independence.

Seed 11 uses positional calls. Seed 73 reserves keyword calls and changes
how hazards arise, including a longer import cycle, different plugin
configuration channels, an alternate in-place operator, another registry,
different fixture scopes, and a same-line resumption. No reserved sample
is generated by the campaign before validating `freeze.json`. The campaign
compares the proposal, independent reconstruction and actual gate separately.
It preserves all disagreements and unexpected verdicts as reproducible
[family, side, variant, three booleans] rows and a digest of every scenario.
The minimal development replay also calls both pairs of ancestor methods.
An old avoidance and isolation record is distinct from a release decision.
The gate's confirmed negative controls represent known risks or unsupported
inputs, including ones that would never be collected in a particular run.

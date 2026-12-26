# Lifecycle flow v1 proof contract

This policy is fixed before measuring new projects. It is separate from
the public report schemas and the earlier [semantic contract](../semantic-flow-v1/CONTRACTS.md).

## What a proof means

A new selection has one unchanged test and one modified definition. For
each revision, a source-visible invocation must reach an edited operation
or an explicitly identified insertion boundary. The claim is about the
reviewed operation under the stated framework contract. It makes no claim
about output changes, failures, scheduling, or coverage of all rows.
Failures and limits produce diagnostics. They never authorize an exclusion.

The input boundary supplies two bounded snapshots and, where necessary,
independently verified supporting text. Treat packages, annotations,
configuration, fixtures and file operations as data. Assume the ordinary
documented behavior of builtins, a compatible interpreter and successful
imports of declared external dependencies. For example, the historical
matcher uses `collections.Iterable` and needs a compatible Python version.
Do not presume a database, process, prompt, worker event, writable path
or unobserved plugin option to finish a proof.

| Layer | Responsibility |
| --- | --- |
| [Revision](../../scripts/lifecycle_ir.py) | One syntax index per side. Classify unique local definitions, aliases, relative imports, src layouts and ordered bases. Keep stable identities and ranges. |
| [Headers](../../scripts/lifecycle_headers.py) | Check eager declarations before expanding a call. Reconsider inherited typed exclusions at inference time. Never evaluate annotation expressions. |
| [Fixture requests](../../scripts/lifecycle_fixtures.py) | Identify providers visible from the test, literal plugins, ancestor conftests, explicit names, marks, autouse and dependencies. Reject competing providers. |
| [Value flow](../../scripts/lifecycle_flow.py) | Bind positional and keyword arguments, literal defaults, simple partials and lexical captures. Keep fields on distinct receiver identities. Follow one proved branch. |
| [Operation adapters](../../scripts/lifecycle_engine.py) | Use additional narrow structural contracts for sentinel identity, data descriptors, membership, an inherited lookup, a file validator and a conditional driver. |
| [Validation](../../scripts/lifecycle_evidence.py) | Check endpoints, intermediate source sites and direction. Rebuild from independent inputs, then validate the report against reconstructed graph indexes. |
| [Evaluation](../../scripts/lifecycle_inputs.py) | Authenticate references and input identities. Join labels only after inference. No training or outcome-based recognition. |

### Boundaries

The generic resolver admits at most 32 files and 150,000 characters per
side, 30,000 AST nodes at depth 72, eight alias steps, six base levels,
eight fixture requests, eight captures, sixteen objects with 48 fields
each, 28 calls at depth ten and 128 statements per proof. It examines at
most 64 candidate tests and four modified functions in the generic path.
It merges no speculative branches. Unknown conditions, recursion, mutable
namespace access, unsupported object escape and resource exhaustion stop
the transaction. The public ingestion limits remain unchanged.

The pytest shape covers ordinary function-scoped injection. Autouse
prerequisites precede explicit `usefixtures` and ordinary arguments.
A provider runs during setup. Its returned value carries identity separately.
A yielded value requires a simple, single yield. The resolver checks direct
calls, literal indirect fixture names, imported providers and explicitly
marked async tests under the corresponding driver. It does not assume an
arbitrary callback ran. Generic overrides, active plugins, unproved
parametrization and custom scheduling are unsupported. Individual adapters
can admit stricter, fully enumerated controls.

For unittest, resolve class setup, instance setup, the test, instance
teardown and class teardown in order. Async setup requires the isolated
async runner. Stop at an earlier exception or unverified predecessor. Only
disjoint bases with unambiguous method ownership are eligible. The bounded
property case uses an ordinary source-defined read-only getter on a fresh
instance. A property may itself return a method. Invoking that method is
a separate operation.

The generic operation rule compares matching signatures and top-level
statement sequences with a single executable substitution. Entry into an
unchanged outer block is insufficient for an inner edit. Specialized rules
must prove their own narrower branch predicates on both sides.

## Decisions and evidence

Every active certificate has 3–14 ordered steps, starting at the test and
ending at a changed operation. Each step carries a stable enclosing symbol,
an inclusive one-based statement or definition range, an event kind and
a short detail. Setup, argument, return, invocation, constructor, method,
field, branch, exception, teardown, registration and driver events are
distinct. Only a proved bypass may support removal. Retained diagnostics
can have partial observations with no claimed path.

The experimental graph compresses a complete lifecycle certificate into
a caller-to-provider dependency using the existing call edge representation.
The call-site span is the test definition. Its meaning comes from the
certificate, never a claim of direct call syntax. The provider range is
the complete changed definition. The terminal statement in each trace
identifies the narrower operation. The full receipt retains additional
trace, control and veto facts. An unchanged selected test keeps its
original path. Unavailable historical evidence remains unavailable.

An exclusion additionally requires an inherited bilateral conservative
recommendation, unchanged discovery and initialization, no independent
execution path, and a closed proof over relevant imports, registration,
setup, aliases and operations. Graph closure visits alternate paths,
including cycles and changes exclusive to one revision. A separate precise
path, direct test edit or missing fact vetoes exclusion. Deleted symbols
remain in the frozen engine and disable new decisions. No source names,
case IDs, expected labels or frozen repository hashes select behavior.

## Scenarios and rankings

- `source` removes the new controller scenario and the two conditional
  HTTP additions from the parent. Other source-based gains stay active.
- `driver` adds just the documented nested pytest scenario to the full
  parent. See [versioned framework evidence](driver/contract-v1.json).
  Reaching controller construction says nothing about session completion.
- Feature arms apply the corresponding certificates over the semantic
  baseline. Some traces depend on several capabilities. A leave-one-out
  arm drops certificates requiring that feature. Never sum overlapping gains.
- `dependencies` and `combined` use the preserved parent ordering with
  additions appended. `ranking` rescores the parent order only. `evidence`
  uses the full new report's score and stable ID. `priority` prioritizes
  lifecycle evidence after direct edits. Neither alternative changes the
  production engine. Scores are ordinal.
- The cold process always starts with empty request state. The version
  isolation fast path can reuse an immutable syntax scan only for unchanged
  paths with exactly equal source. The frozen parent independently rebuilds
  both sides during validation. The evaluator compares its complete
  signature, witnesses, edges and order with the sealed predecessor.
  No persistent source or verdict cache is permitted.

# Prism v1 proof contract

The offline input is a pair of bounded, complete Python source inventories. Each
revision owns its AST, bindings, calls and evidence. A historical order can be
retained as a reference. It cannot prove a new edge. Test IDs retain the
`path::qualified_name` convention. Graph edges point from consumer to dependency.
Source spans in a certificate use one-based lines and zero-based UTF-8 byte
columns with exclusive ends. Changed definitions include decorators. The study
does not execute any upstream Python, fixtures, commands or regex patterns.

## Binding and use

[The timeline](../../scripts/prism_events.py) records owner, triggering file,
span, prior value, origin, revision and earlier event indexes. It resolves
ordinary and src-layout identities, relative imports, finite wildcard exports,
aliases, assignment, deletion, explicit requests and implicit publication by
a child. A multi-name request first loads all missing children. Only then does
it select the requested values. That distinction matters when a later child
transitively overwrites a previously exported constructor. Partial initialization
or a competing identity prevents a precise result. Publication is an effect
of loading, never an invocation. Values with unknown initialization are opaque.

[The independent import checker](../../scripts/prism_guard.py) advances a stack
of suspended requests and resolves names on return. It does not read timeline
events. A function-local absolute from-import can copy one already initialized
top-level package member into the local scope. It cannot activate another child.
Scope inventory includes later assignments and shadowing. Class-private identifier
inspection records both lexical and runtime names, including nested classes,
parameters and attributes. The predecessor's cuts are ineligible on private
bindings because their lexical keys cannot establish runtime disjointness.

[Use proofs](../../scripts/prism_reach.py) bind positional, keyword and literal
default arguments, track local values, return flow, class/static methods,
aliases and supported context entry. Demand stops at the first unequal executable
statement with a supported change. The certificate covers the prefix up to
that statement, with no assertion about its result. Eager declarations and
the active receiver must be supported as well. The separate
[certificate consumer](../../scripts/prism_reach_check.py) owns its own binder,
eager checks, method lookup and branch state. It reconstructs the exact events,
spans, names and arguments, rejects extra steps, and checks the changed expression
in both revisions. A prepared checker holds at most one private syntax index per
revision and entry, keyed by all file paths and contents. It never reuses a
decision or the other pass's syntax. The cold path constructs fresh indexes.

The historical first-threshold lookup additionally supports at most 16 strings
of at most 1,024 characters, supplied directly or via finite list/tuple stars.
The checker rebinds these operands without the predecessor's narrower unpacker.
The remaining frozen consumer and provider constraints still apply. No
arbitrary iteration, keyword unpacking or string evaluation is allowed.

## Observations and withdrawal

A withdrawal requires verified runner inputs, unchanged startup and collection,
and a complete supported explanation for all competing routes in both revisions.
The runner joins raw commit bytes and parent order, recursive tree hashes, regular
modes, source inventory, license, supplemental data, configuration and both
snapshots. Unknown and empty side records are rejected. Git object consistency
does not certify the identity of a remote publisher.

The [effect pass](../../scripts/prism_effects.py) propagates path shapes forward.
The checker traces the corresponding uses backwards. Possible inspection of the
source, metadata, escaped reader methods, unknown paths, indirect reassignment
and altered file protocols veto a cut. A data read needs a distinct finite path
shape. Recognized cases include ordinary data suffixes, temporary files,
unmodified pathlib enumeration and bounded iteration, with no symlinks or
external replacement. A pytest-derived path needs an isolated test consumer.
Calling the decorated function manually invalidates this assumption. No path
from the analyzed input is opened. These checks supplement the predecessor's
closed module and reflection restrictions.

The [closed-call analysis](../../scripts/prism_cut.py) covers a modified function
and one added or modified companion test with no independent change. It requires
a complete bilateral predecessor route, checks eager headers, import bindings,
fixtures, argument rejection and the supported input domain. The independent
[reverse-use check](../../scripts/prism_cut_check.py) accounts for the original
graph and the rest of the syntax, including other calls. A caller with an unknown
effect, a shared setup change or an independent use of the operation stays on
the list. The [precision inventory](PRECISION.md) describes each development group.
This does not generalize to arbitrary initializers or unrestricted pytest plugins.

## Environment and limits

All versions presume ordinary CPython 3.12 semantics, functioning imports of the
declared external dependencies, standard test entry, no dynamic tracing, prior
test contamination, unrecorded plugins, custom import hooks, filesystem races or
resource failures. The source projection retains its historical reference
assumptions. Additional scenarios are opt-in research comparisons. Each is
conditional on compatible library behavior, not checked availability on this host.

| Scenario | Additional assumption |
| --- | --- |
| pandas-columns-v1 | Ordinary dataframe construction, columns and bounded preprocessing |
| numpy-range-v1 | Finite integer range construction and compatible NumPy shapes |
| http-session-v1 | Successful ordinary entry into a requests or aiohttp session |
| async-loop-v1 | New loop starts and drives the explicitly submitted coroutine |
| python-script-v1 | Explicit source-relative script, normal interpreter, temp directory and parser startup |
| project-script-v1 | Installed command resolves to the authenticated project script entry point |
| posix-pipe-v1 | Normal POSIX argument delivery and process startup |
| pytest-param-v1 | Standard parametrization supplies the witnessed callable to the invoked helper |

See [the queue analysis](QUEUES.md) for delivery paths. No server response,
native build, child exit code, plugin scheduling or test failure is established.
[Process inference](../../scripts/prism_process.py) and its
[checker](../../scripts/prism_process_check.py) parse argument vectors and
entry metadata as inert data. The scenario labels are model versions, not claims
that an environment was installed or observed.

New search is capped at 128 tests, 32 files per revision and 24 changes.
The prefix path also caps pending tests at 64 and the cross product at 512.
The import model allows 150,000 source characters, 30,000 nodes, depth below
12, 256 loads, 64 names per request and 512 writes. Prefixes allow 12 calls,
nine frames, 400 evaluation steps and 32 evidence steps per side. The closed-call
grammar admits at most 10 head files. Runner supplements retain the inherited
16-file, 32 KiB each and 128 KiB total caps. No reduction follows from a limit
or a missing fact. The diagnostic ledger describes why a search stopped.
It does not assert the absence of a dependency.

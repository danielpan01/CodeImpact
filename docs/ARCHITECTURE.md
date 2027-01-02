# Architecture

CodeImpact answers: **Which tests deserve attention after this Python change, and why?**
The application is a stateless vertical slice. Its value lies in an explainable analysis
engine; the API and graph are ways to inspect the engine's evidence.

```mermaid
flowchart LR
    A[Git base/head refs] --> B[Resolve merge base and immutable blobs]
    P[Public GitHub PR URL] --> Q[Validate URL and pin revisions]
    Q --> R[Bounded complete Python trees and verified blobs]
    R --> C
    B --> C[Validated Python snapshot pair]
    U[Uploaded JSON or demo] --> C
    C --> D[AST symbol and dependency indexes]
    D --> E[Semantic diff and base/head graph union]
    E --> F[Reverse BFS and evidence paths]
    F --> G[Ranked tests and versioned JSON report]
    G --> H[FastAPI / React Flow explorer]
    G --> I[CLI JSON export]
```

## Operation reach and path closure after Fixture runner

[Operation reach v1](../datasets/operation-reach-v1/README.md) and
[Path closure v1](../datasets/path-closure-v1/README.md) are offline
studies on top of the Fixture runner order. The first adds tests that
start a changed operation. The second removes selected tests that finish
without one. Both follow one [contract](../datasets/operation-reach-v1/CONTRACT.md).
No production graph edge, score, schema or report field changes.

```mermaid
flowchart LR
    A[Two raw snapshots] --> B[Align revisions and mark edits]
    B --> C[Follow every branch of a test]
    C -->|starts an edit| D[Reach record]
    C -->|finishes without one| E[Avoidance record]
    A --> F[Second implementation]
    D --> F
    E --> F
    F --> G[Arm builder]
    S[Captured runner settings] --> G
    P[Parent order and protection] --> G
    G --> H[One order per arm]
    L[Draft labels] --> I[Score]
    H --> I
```

* **Input.** The [reach](../scripts/evaluate_operation_reach.py) and
  [closure](../scripts/evaluate_path_closure.py) evaluators authenticate
  the parent report, both snapshots and the captured runner files. A
  worker process gets two snapshots and a list of test names, but no
  label, case name or project.
* **Search.** The [aligner](../scripts/operation_targets.py) marks the
  smallest changed expression or statement. The
  [evaluator](../scripts/operation_engine.py) parses the source, runs
  nothing and follows every branch, both ways where a condition is
  unknown. [Library rules](../scripts/operation_library.py) cover
  documented builtin and standard library behavior. The result of any
  other outside call is unknown and recorded as an assumption. An
  unsupported step ends the proof.
* **Reach.** The [reach search](../scripts/operation_harness.py) needs one
  parameter row in which every branch starts a changed operation, in both
  revisions and at the same edit. A branch that ends in an uncaught
  exception may be set aside when another one arrives. The proof is then
  conditional. Importing the module or entering the function is never
  enough.
* **Avoidance.** The [avoidance search](../scripts/operation_bypass.py)
  needs every row and every branch to finish without a changed operation,
  also after other tests of the same file ran. Six more obligations must
  hold: startup, modules, callbacks, loaders, plugins and settings. For
  example, no outside code may start project code from a name, a path or a
  process.
* **Second implementations.** The [reach checker](../scripts/reach_check.py)
  and the [avoidance checker](../scripts/avoid_check.py) were written from
  the contract, without sight of the producer's code. Each starts again
  from the raw text. A refused record changes nothing. Both sides share
  the contract, its [vocabulary](../scripts/operation_contract.py) and the
  parser of Python, so an error in the contract can pass both.
* **Runner settings.** The [reader](../scripts/runner_settings.py)
  compares the captured root configuration of both revisions and answers
  supported, unsupported, changed or missing. A withdrawal needs supported
  settings. The reader never lifts a protection of an earlier study.
* **Arms.** The [arm builder](../scripts/operation_arms.py) turns the
  answers into one order per arm. A test without a usable proof keeps its
  evidence, category and place. A reach proof cancels an avoidance proof
  of the same test. The closure study has six arms and two diagnostic
  ones. The [policy study](../scripts/policy_study.py) and the new projects
  use a second fixed set of seven, without `closed-cuts` and the
  diagnostic arms and with `combined-ranking` and `unconditional`.
* **Decision ledger.** The [ledger](../datasets/decision-ledger-v1/README.md)
  has one row for each test definition of each change, with its rank at
  every stage, each recorded decision and the first open obligation. A
  [second derivation](../scripts/decision_routes.py) builds every row
  again.
* **New projects.** The [prospective runner](../scripts/vantage_run.py) of
  [Vantage v1](../datasets/vantage-v1/README.md) pins all inputs and all
  code before a prediction. It writes one journal entry for each change.
  Labels join only in the last step.
* **Project metaclasses.** [Metaclass flow v1](../datasets/metaclass-flow-v1/README.md)
  is asked only about a change whose syntax trees hold such a class. Its
  [producer](../scripts/metaclass_run.py) subclasses the search above and
  replaces only the steps that make a class, read or write its attributes and
  call it. The metaclass runs as ordinary followed code on a copy of the
  class namespace. The [reach](../scripts/metaclass_reach_check.py) and
  [avoidance](../scripts/metaclass_avoid_check.py) checkers were again written
  apart, from the [contract](../datasets/metaclass-flow-v1/CONTRACT.md). A
  proof of the sealed method stays in use whatever the new one says, unless
  the two contradict each other.
* **Inherited protections.** [Protection resolution v1](../datasets/protection-resolution-v1/README.md)
  is a separate last step after the combined order. The
  [producer](../scripts/protection_resolution.py) reads the saved decisions of
  the six older studies, sorts each reason into one category and goes on only
  when every reason is a doubt about the runner configuration. It derives all
  stops of the older policy again and needs a rule for each one. The
  [checker](../scripts/protection_check.py) starts from the source, the
  captured settings, the Git tree and both proof records. It gets no verdict
  of the producer. A test leaves only when both agree. By the
  [contract](../datasets/protection-resolution-v1/CONTRACT.md) the file of the
  test has to be the only test module, because nothing follows what other test
  files leave behind. No test of the history or of Vantage passes, so the arm
  `resolved` equals the combined order. The arm `assumed` shows what would
  leave without that condition. It is a diagnosis.
* **Other files of the run.** [Cross-file state v1](../datasets/cross-file-state-v1/README.md)
  checks the assumption that every avoidance proof makes about other test
  files. The [producer](../scripts/cross_file_state.py) imports every file
  that pytest would collect, follows the test of the proof once more and notes
  each place it reads. Then it compares [names](../scripts/cross_file_names.py):
  can the import, a fixture, a hook or a test of another file write one of
  these places? If a name fits, that test is
  [followed](../scripts/cross_file_faults.py) on every path, with a failure at
  every point where a place is changed, and has to put the old value back.
  [Code that hides what it does](../scripts/cross_file_refusals.py), such as
  threads, `exec` or a runner hook, is a refusal. The
  [checker](../scripts/cross_file_check.py) was written from the
  [contract](../datasets/cross-file-state-v1/CONTRACT.md) without sight of the
  producer and answers again from the raw source. Only its answer `None`
  confirms. An older withdrawal without a confirmed record returns to its old
  place in the arm `audited`. A protected test that milestone 99 kept for other
  files alone may leave in the arm `isolated`.
* **Proof provenance and isolation.** [Milestone 101](../datasets/proof-obligations-v1/README.md)
  checks the source and the earlier decision that created each obligation.
  [Isolation Guard](../datasets/isolation-guard-v1/CONTRACT.md) can veto an
  otherwise eligible withdrawal. Shared writes outside the tested module must
  also have both sibling proofs in the applicable revision.
* **Conditional fixture delivery.** The [Compass study](../datasets/compass-v1/ENGINEERING.md)
  verifies delivery of a default installed pytest plugin through its literal
  entry point. It checks fixture setup and returned-callable execution
  separately. Only a confirmed arrival in each revision can add a caller.
  [The runtime](../scripts/compass_runtime.py) reuses an early collection
  refusal inside one request. The ordinary search remains available for
  independent replay. None of these modules runs in the shipped analyzer.
* **Operation identity.** [Relay](../datasets/relay-v1/README.md)
  joins a checked trace to a bilateral edit by kind, owner and exact
  half-open byte spans. The producer records revision digests, AST routes,
  syntax, lexical scope and evaluation phase. A separate checker rebuilds
  the syntax and calls, including both alignments for repeated edits.
  Without a separately nominated operation the label comparison remains
  insufficient. A related arrival cannot justify a withdrawal.
* **Request and receiver evidence.** The offline
  [decision layer](../scripts/relay_decisions.py) only appends eligible
  unchanged callers with independently checked, conditional request paths
  in both revisions. Earlier orders, withdrawals and vetoes have priority.
  Property slices and local allocation traces have no selection authority.
  The [operation worker](../scripts/relay_runtime.py) scopes a refused
  collection to a single world, module and mode in one request. It charges
  the original steps and never shares a live interpreter heap across tests.
* **Instance-aware WSGI delivery.** [Milestone 111](../datasets/wsgi-delivery-v1/README.md)
  is an offline append-only successor. A revision-local syntax index
  validates bindings, fixture visibility, startup effects and allocations.
  The producer follows the client, exact receiver and synchronous invocation
  through a bounded prefix to a changed constructor assignment. The checker
  starts again from the source pair, isolates the structural difference,
  resolves the first request independently and compares complete certificates.
  Shared effect rules define the supported primitives. Syntax digests and
  initialization facts live only within one walk of one revision. Neither
  labels nor project IDs enter delivery. Earlier vetoes and orders survive.
* **First request service access.** [Milestone 112](../datasets/request-service-v1/README.md)
  examines only eligible omissions from the sealed WSGI queues. A bounded
  timeline relates setup or fixture, configuration, application, client,
  GET, root traversal and view selection. It keeps the act of registering
  a request method separate from invoking it. A fresh receiver must read
  the reified property before any competing cache effect. Utility identity
  and a new container lead to the exact edited call. A separate checker
  starts at the GET, reconstructs allocations backwards on fresh trees and
  checks both complete paths. It shares syntax and primitive effect rules.
  Reuse is confined to one pass on one revision. Only verified additions
  can follow the prior queue. No scoring, public schema or production
  analyzer depends on these scripts.
* **Offline comparison.** A cold [source worker](../scripts/relay_live.py)
  receives only two source maps and capture metadata. It checks canonical
  equality of both operation searches before settlement. The parent
  [journal](../scripts/relay_prospective.py) authenticates inputs and
  reservations, checks proofs, then joins draft labels. Independent recounts
  precede the final receipt. Only replay and recount are Make targets.
  These versioned research records do not extend the API report schema.
* **Assumptions.** Each record lists what it leans on. A reach proof may
  assume that outside calls return and that undecided assertions hold. An
  avoidance proof that runs outside code assumes that this code never
  enters the project on its own and that no installed package keeps what
  another test gave it. Both assume that other test files leave captured
  modules as they found them. Only the arms `audited` and `isolated` of
  cross-file state check that.
* **Out of scope.** Data files, child processes and command line
  frameworks are not modeled. An unknown plugin blocks a withdrawal. Fixed
  limits end a proof, and the parent decision then stands. The
  [known limits](../datasets/operation-reach-v1/LIMITS.md) list wrong
  claims that the producer still makes and the second implementation
  refuses, and the wrong claims that both accept. Six kinds of these are
  avoidances. The extension for metaclasses does not repeat them. The service, the CLI
  and the dashboard contain none of this code.

## Fixture-returned command runners after Logging delivery

[Fixture runner v1](../datasets/fixture-runner-v1/README.md) is an offline,
append-only experiment. It authenticates the logging and constructor
orders, checks the frozen Meridian inputs and applies the earlier vetoes.
No production graph edge, score or public report field changes.

* The [source index](../scripts/fixture_runner_syntax.py) binds an import,
  local pytest declarations and an ordinary returned nested function
  separately in each revision. A [closed command prefix](../scripts/fixture_runner_commands.py)
  identifies the option loop, directory guards, patched lookup, first
  comprehension call and the changed right side in the nested helper.
* The [producer](../scripts/fixture_runner_flow.py) expands fixture requests,
  tracks the active patches and forwards a small argument vector.
  Temporary paths are symbolic. A successful directory check requires
  a known working directory or evidence of the exact directory creation.
  The first token reaches path construction before any subsequent file
  observation or subprocess execution.
* The [checker](../scripts/fixture_runner_check.py) separately authenticates
  and parses the snapshots. It solves fixture prerequisites by readiness,
  reconstructs invocation, binding and option handling, and uses an
  explicit parent sequence for levels. It compares the entire bilateral
  result, including unsupported callers. The passes share syntax and
  serialization, so common grammar errors remain a risk.
* The [evaluator](../scripts/evaluate_fixture_runner.py) keeps prior evidence
  by pinned reference and checks all previous budget prefixes. A
  [separate recount](../scripts/recount_fixture_runner.py) verifies saved
  membership, misses, classified counts and ratios from the labels.

## Logging record delivery after Constructor flow

[Logging delivery v1](../datasets/logging-delivery-v1/README.md) is an
offline extension to the verified Constructor flow order. The
[declaration index](../scripts/logging_syntax.py) resolves literal package
mappings, imports, aliases, ordinary TestCase methods and supported setup
effects in each revision. [Route extraction](../scripts/logging_routes.py)
records the source order of configuration, receiver binding and emission.

The [forward pass](../scripts/logging_delivery.py) checks effective level,
registration and the destination of the record. A logger filter runs
before the handler threshold. A formatter needs a live attachment,
passing filters and a record reaching the handler. The field-loop proof
also requires an explicit key that survives the source predicate. A
caught exception, context entry or inherited method alone is insufficient.

The [checker](../scripts/logging_check.py) starts again from raw inputs.
The passes share the narrow syntax and event grammar. The checker resolves
bindings backwards, re-indexes the decisive sites, checks earlier receiver
definitions, and derives the terminal expression and field set independently.
Proofs include explicit environment assumptions. Both complete records
must agree before a new unchanged test can be appended. No production
graph edge, score or public schema depends on the experiment.

## Constructor admission after Case owner

[Constructor flow v1](../datasets/constructor-flow-v1/README.md) extends
the verified offline order with a narrow method edit. The
[producer](../scripts/constructor_flow.py) pairs a constructor call site
on the instance with the same call under a new field guard. It resolves
the imported class, binds the actual arguments and applies the preceding
instance writes in order. Reaching the guard and invoking its body are
distinct facts. The [checker](../scripts/constructor_check.py) reconstructs
the difference from the tail, resolves aliases backwards and checks
parameter positions, field ownership and spans in each snapshot.

The [offline evaluator](../scripts/evaluate_constructor_flow.py) verifies
the parent receipt and only appends previously undecided, unchanged tests
with bilateral evidence. Existing safety decisions take precedence.
The production graph, ranking and report schemas are unchanged.

## TestCase ownership after Meridian

[Case owner v1](../datasets/case-owner-v1/README.md) is a separate offline
check on Meridian combined. Its input is a verified parent order and the
Prism script certificates behind surviving conditional additions. The
[forward pass](../scripts/case_owner.py) applies declarations, inherited
class-creation writes and instance initialization in order. The
[independent checker](../scripts/case_owner_check.py) works back from the
claim, reconstructing the command, receiver, setup and winning write from
each revision and the pinned CPython source. They share syntax limits and
the receipt format. Neither pass reads draft judgments.

An instance lookup for the test or launcher can be shadowed by an instance
write. The command vector uses a class lookup. All three must still resolve
to the original sites on **both** sides. A conflict or unknown owner
invalidates that conditional addition only. Existing direct, resolved and
conservative evidence stays in its original relative order. This check
does not change the production graph, scores or public report.

## Meridian experimental boundary

[Meridian v1](../datasets/meridian-v1/README.md) runs outside the service,
dashboard analyzer and production CLI. The offline evaluator authenticates
the Prism materialization, joins the original base and head files by
snapshot digest, and passes dependency facts to a bounded overlay. Review
judgments enter the measurement layer only.

```mermaid
flowchart LR
    A[Original source pair] --> B[Scoped bindings and calls]
    A --> C[Competing observations]
    D[Frozen orders and witnesses] --> C
    C --> E[Review ancestor and guard claims]
    B --> F[Proposed changes]
    E --> F
    A --> G[Independent reconstruction]
    F --> G
    G --> H[Separate experimental orders]
    H --> I[Local comparison]
    H --> J[Draft evaluation]
    K[Sealed labels] --> J
```

A call path needs an owner, a bound invocation and a reached edit in
each revision. A withdrawal needs a stronger negative proof covering
every relevant call and independent setup or observation. In particular,
a constructor storing a callback on one object need not replace a method
on a different class. The checker rebuilds the constructor, name and
write inventories separately. Unknown receiver identity keeps the earlier
dependency. A veto on an inherited withdrawal restores the earlier witness.

The [proof contract](../datasets/meridian-v1/CONTRACTS.md) specifies
the limits and named environment assumptions. Prepared work is request
local. The timing adapter reuses syntax only for byte-identical client
inputs under the inherited async contract. It checks provider versions and
edges in each revision. Validation repeats the original unoptimized path.
There is no source cache between requests.

The comparison file carries the complete earlier projection, both
diagnostic sets and a compact change set. The browser recreates both
orders before filtering, checks the installed digest and reuses existing
timeline and graph components. The browser has no research analyzer.

## Prism experimental boundary

The [Prism study](../datasets/prism-v1/README.md) runs entirely outside
the API and production CLI. Its input adapter authenticates both source
inventories and the frozen comparison. It hands the analyzer stable test
IDs and prior graph witnesses without evaluation judgments. Layout
preflight reports both competitors if paths collapse to one production
identity. Selection stays unavailable for that input.

```mermaid
flowchart LR
    A[Verified snapshot pair] --> B[Per-revision binding timeline]
    B --> C[Prefix, process or bypass claim]
    A --> D[Independent namespace and use checks]
    C --> D
    E[Historic order and directed graph] --> D
    D --> F[Audited projections]
    F --> G[Join draft labels and compute review budgets]
    F --> H[Read-only comparison]
```

A name can acquire a different owner during another import. The loader
records those transitions, while the checker reconstructs package state
using suspended requests. A second forward trace and reverse-use analysis
check an exclusion. A source observation can veto it even without a call
edge. The process layer builds literal argument vectors in memory. Its
results identify the assumptions about interpreter or command delivery.
See [limits and supported syntax](../datasets/prism-v1/CONTRACTS.md) and
[review data integrity](DASHBOARD_REVIEW.md#prism-comparisons).
Both passes can still omit the same prerequisite. A separate
[adversarial safety check](../datasets/prism-v1/REVIEW.md) can veto
release without changing the original observations.

## Symbols and semantic comparison

Each node has an ID `repository/path.py::qualified.name`, source lines and a kind:
module, class, function or test. Policy `test-files-v2` recognizes functions named
`test_*` inside case-sensitive `test.py`, `test_*.py` or `*_test.py` files at any
directory depth, including direct class methods and nested functions. This shared
filename predicate is also used by the independent corpus walker and discovery
audit. It is static discovery, not pytest collection. Arbitrary production files,
parametrized executions and inherited test executions are outside static discovery.
Fixture injection is a separate dependency analysis. See [bounded scope and versioned measurements](TEST_DISCOVERY.md).

The default `test-files-v3` policy also recognizes direct methods whose names
start with `test` and an ASCII capital letter. The module must have one unique
and prior `import unittest` and the top-level class must directly inherit
only `unittest.TestCase` with a proven lexical binding. The analyzer and corpus
walker share this eligibility check. Each revision is classified independently.
[Mixed-case scope and exclusions](TEST_DISCOVERY.md#mixed-case-unittest-methods)

`ast.dump(..., include_attributes=False)` is SHA-256 hashed for every successfully
parsed module, including empty and comment-only modules, to compare semantics
without source locations. Comments, whitespace and moved lines do not count. A
function body, signature, decorator or annotation change can count. Modules include
the whole AST, so a function change also changes its module. Classes include methods;
nested functions also affect their enclosing function. These full fingerprints remain visible in Changes; propagation seeds are filtered as described below.

The collector recursively visits direct function/class bodies; definitions inside
conditional/loop/try blocks are not currently indexed. Duplicate module paths such
as `a.py` and `src/a.py` are rejected. Parse failures remain indexed as modules with
visible warnings and raw-source fingerprints. Distinct invalid revisions and
valid/invalid transitions count as changes; identical invalid source keeps its
warning without inventing a change. Report warnings include both revisions, so a
repaired file can still carry its base-revision parse warning. Renames are represented
as removal and addition.

## Graph semantics

Edges point **from dependent to dependency**:

- `call`: a supported call resolves to a known symbol through a direct binding
  or a test-scoped comparison trace.
- `fixture`: a supported test parameter or an explicit pytest mark requests a source-defined fixture.
- `import`: a module, or a function with a supported direct local import, imports a known module.
- `module`: a symbol depends conservatively on its own module's initialization or has a bounded, test-specific dependency on an initialized rule table, literal export list or inherited member. An enumerated function can be read without calling it. A proven instance property load enters its getter.

No runtime import takes place. Selected `import`, `from ... import`, aliases,
relative imports and a conventional leading `src/` directory are supported.
Parameters and local assignments that shadow a callable suppress that precise edge.
Function-local imports and module import rebinding have the bounded support described
below. Re-exports, inherited methods, runtime mutation, closures with complex assignments and
dynamic dispatch are incomplete. Even a resolved edge is a
static inference, not proof that a call executes.

### Bounded pytest fixture injection

The resolver recognizes a plain, top-level, synchronous test with one required
positional-or-keyword parameter. Its same-directory `conftest.py` must define a
unique, top-level, zero-argument synchronous function of the same name, decorated
with bare `@pytest.fixture` after a direct, unaliased `import pytest`. The test is
already discovered under the existing filename policy. Each revision is checked
independently. An edge records the argument line and the fixture declaration range,
starting at its decorator. [Pytest fixture availability](https://docs.pytest.org/en/stable/reference/fixtures.html#fixture-availability)

The proof reuses the lexical binding audit and the passive initialization checks
for captured imports. It declines on ancestor conftests, shadowing, competing
registrations, eager initialization or collection hooks, test decorators,
fixture options, fixture chains, and yield fixtures. Runtime plugin loading and
pytest configuration are outside the Python snapshot proof.

Recommendation selection uses the fixture edge followed by existing call edges
to a changed definition, with the full path present in at least one revision.
A removed fixture can serve as the changed target with before-only evidence.
Existing changed-test and resolved-call paths keep precedence. The resolved-path
score formula is shared, with the fixture hop counted in distance. Fixture edges
do not enter the existing selection traversals or their fan-in calculations.

### Module-local fixture with a direct text stream

A separate bounded proof recognizes a flat two-module snapshot with ordinary pytest collection, a direct `from io import StringIO`, and an explicit import of the source-defined class. The test requests one uniquely declared local fixture and reads its ordinary instance field. The fixture returns the class instantiated with a fresh stream containing a string literal. The class has no bases, decorators, custom metaclass or other methods. Its initializer reads the stream once, stores the text and checks its length and matching quote delimiters before writing the field. The supported edit switches between stripping the delimiter and slicing one pair. Both initializer shapes are verified; a revision contributes a witness only if its own fixture binding and value reach the edited arm.

The index retains the existing class call and records the typed injection and specific constructor call for the proved input. Selection checks the initializer as the changed endpoint and preserves independent paths and changed-test precedence. Report schema 2.1 and the existing fixture-hop score apply. Tests with empty or unquoted inputs do not acquire this witness. A sibling fixture may choose between literal strings using pytest’s verbosity option, whose outcome stays unknown. Patches, hooks, competing bindings, additional setup, dynamic constructors and unsupported input or parser shapes fall outside the proof. [Source pair and ranking measurements](BRANCH_RANKING.md#authored-direct-stream-to-constructor-benchmark)

### Literal plugin fixture marks

A synchronous, top-level discovered test can request setup with a direct
`@pytest.mark.usefixtures("name")` or a bounded list of literal names. The
resolver checks for a unique, unaliased pytest import at the mark and fixture
declaration. It admits one literal plugin module in a list or tuple assigned to
`pytest_plugins` in the outermost captured ancestor conftest. A sibling conftest
cannot supply this proof. A package member such as `src/pdm/pytest.py` resolves
by its qualified plugin name. A captured top-level pytest replacement, competing
registration or local override prevents the plugin edge.

The fixture may use a bounded, nonempty literal parameter table, including one
held in a uniquely bound name. A second, direct parametrization mark must have
a supported literal table and distinct parameter names. The resolver checks
each fixture name independently for a parameter or nearer binding that could
replace it. Unknown marks, class-level marks, dynamic registrations, collection
hooks and unsupported namespace writes decline the proof. An opaque class
decorator can install another fixture. The check admits a bare standard-library
`@dataclass` on a plain class when the import is uniquely bound. It assumes
ordinary pytest collection with the captured source roots. Installed plugins,
custom import machinery and command-line overrides are outside the model.

Each revision records its own typed fixture edge from the literal argument to
the fixture declaration. The evidence text identifies the conftest registration
and its line. A test can request setup without receiving the fixture's return
value. Downstream getter reads, fixture-to-fixture injection and runtime outcomes
need separate evidence. [Pytest fixture marks](https://docs.pytest.org/en/stable/how-to/fixtures.html#use-fixtures-in-classes-and-modules-with-usefixtures) · [Pytest plugin registration](https://docs.pytest.org/en/stable/how-to/writing_plugins.html#requiring-loading-plugins-in-a-test-module-or-conftest-file)

### Fixture-supplied cached-property receivers

The receiver check starts from a verified fixture request in one snapshot. A bare function-scoped plugin fixture takes one required parameter from a second bare fixture in the same plugin. Its first and only statement reads an attribute of that parameter. The provider returns a direct zero-argument construction of a uniquely imported top-level class. The model module contains the standard cached-property import and a plain class with public literal-return methods, inherited allocation, and ordinary instance storage. The check audits all member decorators and the surrounding captured collection for competing providers, eager effects and additional setup. It admits inert package initializers, literal registration and tests with passive bodies. A previously touched receiver, a custom constructor or an opaque class factory leaves the getter unresolved.

Under those conditions a parameter-site fixture edge records the provider, and a read-site call edge records the initial descriptor invocation. The marked test gains a recommendation for an edited getter only when the setup request and getter read coexist in one revision. Both the schema 2.1 evidence format and the existing scoring formula apply. [Source control and PDM limits](FIXTURE_GETTER_VALIDATION.md#fixture-supplied-receivers)

### Bounded module-level rebinding

Module import aliases are audited before connecting calls. A precise imported target
requires **one direct import binding and no competing binding in the module's own
scope**. Assignments or deletions invalidate that imported name; duplicate imports
(even identical ones), imports under compound statements and wildcard competition
are treated as ambiguous. The existing absolute/relative imports, aliases and `src/`
layouts remain supported when this check passes.

The syntax-only scan recognizes:

- Plain, chained, tuple/list/starred and annotated assignments with a value;
  augmented assignments, assignment expressions and deletion targets.
- Function, async-function, class and Python 3.12 type-alias definition names.
- Bindings under module-level `if`, loops, `with`, `try`/`except`/`finally` and
  `match`, including iteration targets, context-manager targets, exception names
  and pattern captures. Branches are not evaluated.

`name: Type` without a value does not assign a module name. Attribute/subscript
stores do not rebind their root object name. A function/class/lambda body has a
separate scope and is not scanned for ordinary module bindings. Their definition
headers (defaults, decorators, bases and annotation expressions) are scanned for
enclosing-scope stores. Comprehension iteration targets remain separate; assignment
expressions in result/iterable/filter expressions conservatively count as possible
enclosing-scope bindings. Type-parameter and deferred-annotation execution semantics
are not interpreted.

This is flow-insensitive: a competing binding anywhere in the module suppresses
that import name, even if unreachable or followed by an import that could restore
it. Source order is not used to guess when a function will execute. An ambiguous
imported root cannot fall through to a same-named definition or another guessed
replacement. Supported function-local imports retain their own resolution and
can override an ambiguous module name. Ambiguous module names and unresolved calls
produce diagnostics.

Existing direct module-to-module import edges remain, with their original locations.
No new conditional-import fallback edges are added. A caller can therefore still be
recommended by conservative module/import evidence after its precise call is removed.
The ranking formula is unchanged, but the new path or changed incoming-edge count
can change a priority score. Each revision is audited independently before the
unchanged graph union: a justified before-only call must survive a head rebind.

Global writes executed inside separate function/class bodies, mutations of callable
attributes/shared objects, reflective namespace changes, re-export propagation,
runtime imports and general control-flow analysis are outside this correction.
The scan does not infer which replacement object is callable or execute source.

### Bounded module-level `functools.partial` calls

`partial_bindings.py` adds an independent syntax-only resolver used only for
module partial candidates. A candidate is one direct simple-name assignment
(including an annotated assignment) to an unambiguous imported
`functools.partial` or module alias. A local snapshot named `functools` disables
stdlib identification. The captured callable must resolve to a plain, undecorated
function through earlier direct imports/aliases, relative imports, a `src/` layout,
or an earlier same-module definition. Bound arguments must be small immutable
literal expressions (at most 64 AST nodes per argument); unpacking and dynamic
expressions are declined. No constructor, bound method, nested partial, function-local
partial construction, imported partial binding, or arbitrary factory is inferred.

Target re-exports are followed for at most 16 hops. Explicit package re-exports
retain the import's module/member boundary, avoiding a same-named submodule collision.
Slugify also requires wildcard re-exports: those are followed only when every source
module has a complete static export inventory and exactly one exports the target.
A single literal list/tuple `__all__` (at most 256 names), or the public names from a
module without `__all__`, supplies that inventory. Unknown/dynamic/competing stars,
conditional stars, dynamic module attribute hooks, export-list reads/mutations,
recognized export-source namespace reflection and import cycles decline precision. This support is confined to resolving
a partial's target; ordinary wildcard call handling remains unchanged.

The partial, factory and target must have one binding with no competing assignment,
delete, definition, conditional binding, wildcard, observed global/nonlocal declaration,
or direct attribute/subscript mutation. Construction must follow its captured bindings;
a same-file call must textually follow construction. This conservative source-order
rule does not infer when a function actually runs. Separate functions do not leak
ordinary local bindings. Local/enclosing parameters, imports, assignments, annotations,
definitions and declarations block the global partial. Lambdas and comprehensions
may use it only without shadowing the name. Unsupported candidates reserve their
name instead of falling through to a same-named function.

A supported invocation creates the existing caller-to-underlying-function `call`
edge. Evidence names the partial's source location, with the actual invocation as
source range and the underlying function as target range. Construction itself adds
no invocation edge or synthetic node. Both revisions resolve independently, so
before-only/deleted-target evidence survives. Stable IDs, edge direction, schema 2.0,
selection code and scoring formula remain unchanged; new edges can change paths and
scores. A resolved partial target does not establish branch reachability, runtime
execution or valid arguments. General monkeypatching, reflective alias mutation,
control flow and dispatch-argument pruning remain outside this bounded inference.

### Qualified calls through explicit package re-exports

`explicit_reexports.py` checks `package.member(...)` in an undecorated top-level
source function. One direct module-scope import must bind the package or its
alias. The package initializer must re-export the member through one explicit
from-import from an immediate source module, where a unique plain function
defines it. The proof follows captured eager imports and permits only passive
initialization statements. A function containing a local import is outside this
proof. A missing or external import, cycle, competing
binding, namespace escape, observed mutation or reflective access declines
the proof.

The analyzer adds the typed call edge after the existing selection walks.
It can replace a selected test's conservative explanation with a direct
resolved edge to a changed function. Existing resolved or changed-test
explanations retain precedence. Independent module edges and selection
membership stay intact. Upgraded paths use the existing scoring formula.
Each revision supplies its own caller and callee ranges.
[Humanize source trace and measured result](REAL_EVALUATION_V4.md#humanize-explicit-re-export-successor)

The [offline formatter experiment](../datasets/formatter-exports-v1/README.md)
starts with recommendations from the initialization successor. Each
revision must bind a public name through one explicit import, establish
the relevant package setup and prove which numeric branch reaches an
edited operation. A direct test call may forward once over an existing
sibling call. An unchanged early return, unknown input or incomplete
import keeps the preceding evidence. The candidate adds only missing
call edges to existing definitions, merges the two source locations
with the ordinary edge ID algorithm and reuses the call score. It
retains selection membership and independent edges. A separate validator
rebuilds each revision's index. The [fresh Cachetools audit](../datasets/formatter-exports-v1/TRACE.md#fresh-control-with-returned-wrappers)
requires reasoning about a returned decorator and a later wrapper
invocation. No gain transferred, so the shipped path remains unchanged.

The [offline returned wrapper experiment](../datasets/returned-wrappers-v1/README.md)
extends that result after one analysis. It follows one explicit package
export through a factory call and decorator application, then checks
the bound wrapper's later calls against a small model of the actual
lock, callback, key and cache. Every supported concrete mixin receiver
must agree. Each revision must independently prove a locked miss and
the reached insertion. A hit, an unknown receiver or a bypass cannot
justify an upgrade. The call edge targets the indexed factory. Evidence
records the factory site and subsequent misses with the write location
in each revision. Existing edges and selection membership survive.
The replay rebuilds each per-revision index outside the analysis.
The [fresh Backoff case](../datasets/returned-wrappers-v1/TRACE.md#fresh-backoff-paths)
uses a retry builder outside this proof and shows no ranking gain.

The [offline retry experiment](../datasets/retry-wrappers-v1/README.md)
separates the call that creates a decorator from the later invocation
of its returned function. It checks ordinary and coroutine dispatch,
known wait generators, handlers and sleep stubs. It follows at most
eight attempts in each revision. A reached change to the give-up choice
supports a call or await edge to that revision's indexed retry wrapper.
Earlier success and iterator exhaustion bypass the choice. A proved
change to builder arguments can still justify a factory call edge at
decoration time. Direct test edits, independent resolved paths and
uncertain traces keep their earlier evidence. Separate index rebuilds
validate both sides outside the candidate's single analysis. The
[fresh limit change](../datasets/retry-wrappers-v1/TRACE.md#fresh-limit-assignments)
shows no affected selection or coverage gain, so this remains offline.

The [offline retry limit experiment](../datasets/retry-cells-v1/README.md)
models a supplier separately from the closure cells created by each
builder call. It checks up to two ordered invocations of up to two
wrappers, with at most eight attempts per invocation. It evaluates
the bound symbolically once at entry. A local leaves the captured
input intact. A nonlocal assignment replaces the input for the next
invocation on that wrapper. Coroutine dispatch follows a separate
checked body. A time limit needs a known clock sequence.

Only an existing bilateral fallback can gain a resolved edge. The
proof checks the package bindings, factory, selected builder, returned
function, actual calls and helper spans independently in each snapshot.
Multiple invocations add locations to a single caller-to-wrapper edge.
The replay rebuilds the histories and validates both indexes. Unknown
bindings, outcomes, order or clock retain the previous evidence.
The one-pass candidate is confined to scripts. The shipped analyzer
and public report contract are unchanged.

The [async dispatch experiment](../datasets/async-dispatch-v1/README.md)
checks the binding of an instance method, the call that creates its
coroutine and the driver that enters it. It follows a marked partial
through a public decorator, direct calls and a context helper. It
checks receiver construction, timeout normalization, state reset and
the version guard before recording an edge at the invocation. Nested
helper calls retain their original hops. The 3.10 scenario reaches
an invalid keyword in base and an accepted call in head. The proof
ends at argument binding. The 3.9 control reaches equivalent arguments
and preserves the prior evidence. Unknown versions and undriven calls
also retain their fallback. The candidate remains offline.

The [retry policy experiment](../datasets/retry-policy-v1/README.md)
adds a call edge from a driven test invocation to the returned wrapper.
The existing wrapper-to-`perform` edge completes the path. Each
revision must separately establish the package export, decoration,
policy lookup, first failed await and handling of the policy result.
The trace distinguishes argument binding failure, a raise in the
policy body, a synchronous pair and two kinds of awaitable. A failed
unpack has a source location and no pair. The validator checks the
operations in evaluation order, including the condition that selects
the await. Successful first attempts and invalid lookups keep their
earlier paths. Direct edits and independently resolved calls are
excluded from replacement. The shipped engine remains unchanged.

### Comparing policy evidence offline

The [policy transfer experiment](../datasets/policy-transfer-v1/README.md)
wraps the retry-policy engine once per candidate analysis. It has three
independently measurable slices. A verifies policy identity through
receiver lookup, explicit forwarding, aliases and restricted partial
application. An independent A path follows a literal policy constructor
and a leading super call to a changed option assignment. B follows one
driven coroutine helper and records failure, argument binding, invocation,
inspection, await, unpack and a later hook only where reached. C first
records bypasses. Its stricter mode removes a fallback only when the
decision block is the sole relevant edit in a closed three-file snapshot.
See [proof limits and source sites](../datasets/policy-transfer-v1/PROOF.md).

The offline validator reconstructs each side, checks new calls and
operation ranges against the syntax, and accounts for every added
edge and removed recommendation. It retains caller-to-dependency
direction, IDs and the distance and fan-in score. Added paths use
ordinary call edges. Operation records live in the separately versioned
experiment receipt. No production report schema, default, service or
dashboard changes are involved.

The evaluator validates a reference once per case and shares that
read-only capture across comparisons. Its key includes engine, source
pair including its label, settings, review metadata, target version and
the pinned implementation digest. Nothing persists between cases, runs,
source orders or seeds. The resource trials instantiate fresh processes
without this reuse. The comparison command reads a digest-checked local
receipt, with ordered picks separate from sorted JSON object keys.
It distinguishes head edits from unchanged definitions and source-review
observations from operations established by the engine.

### Bounded function-local imports

An `import` or `from ... import` statement directly in a function/async-function
body can bind a local alias. This includes methods and separately indexed nested
functions, absolute/module aliases, relative imports based on the containing
package, and conventional `src/` layouts. Import syntax is decoded as data using
the same helper as module imports; no imported source is executed or installed.

A local call resolves only after the import's end position, using line and column
offsets so same-line calls before and after an import differ. All local import
names reserve their scope even when unsupported: a call before the import or an
ambiguous binding cannot fall through to a same-named module alias. Aliases never
leak into sibling functions or overwrite the module's alias table.

Support deliberately requires one import binding per name and no competing
parameter, assignment/deletion, definition, exception/pattern capture, `global` or
`nonlocal` declaration. Repeated imports, imports under conditionals/loops/try, and
overdeep relative imports are unresolved. Attribute/subscript mutation through an
alias and possible nested nonlocal/attribute writes also suppress its precise call.
Assignments in nested definition headers (defaults, decorators and class bases),
including lambda defaults, are checked in the enclosing scope. Ordinary nested
body assignments retain their separate scope.
Competing bindings are checked across the whole function rather than interpreted
statement by statement; even a later or unreachable rebind can suppress an earlier
call. This conservative boundary can miss dependencies and is not control-flow
analysis. Unsupported/ambiguous import bindings emit warnings.

Nested functions resolve their own imports but do not inherit precise outer local
aliases; those outer names block incorrect fallback to module globals. Local
aliases are not resolved inside lambda/comprehension/generator-expression scopes.
Comprehension targets with the same name can conservatively suppress resolution
elsewhere in the function. Class-body imports, wildcard binding semantics,
reflection, runtime imports and object-alias mutation tracking remain outside this
milestone. Direct syntax does not establish that a statement executes at runtime.

Every supported direct import also adds a conservative `import` edge from its
**owning function** to the imported module, with the import statement's source
range. It is not promoted to an edge from the entire containing module. This lets
a changed module constant reach its caller without contaminating unrelated sibling
functions. Such an import edge can remain when rebinding suppresses a precise call;
it describes the conservative dependency on importing the module. Conditional
imports do not get these new fallback edges. Resolved call paths retain preference
over fallback paths. The selection refinement below filters aggregate-only
fallback without changing the scoring formula.

Both revisions contribute nodes and edges. Removed functions stay visible and old
callers still propagate impact. A union path may combine edges from different
revisions, making the estimate intentionally conservative. Removed tests are never
recommended for execution in head.

Each typed edge retains separate before/after evidence arrays and revision presence.
Call sites, import statements and conservative definition-to-module edges include
source and target line ranges. Repeated sites at distinct lines are retained;
identical text/location entries are deduplicated. Shared edges may have different
locations or evidence text in each revision. Their identity excludes source locations.

### Literal runtime import calls

A plain top-level synchronous function in a root or `src/` module file can bind
one local name to `importlib.import_module("module")` and immediately return
`getattr(local, "member")()`. An optional docstring may precede the two
statements. The import must be one prior, unaliased `import importlib` and
`getattr` must resolve to its builtin binding. The literal name must identify
one captured top-level module file at the snapshot root or under `src/`.
The member must be a uniquely bound, directly defined synchronous function
with a passive definition. The proof checks initialization of both files and
their captured imports. Python's normal import mechanism and the indexed source
layout are the scope of the inference. [Python import semantics](https://docs.python.org/3.12/reference/import.html#the-module-cache)

Relative or computed names, packages, re-exports, standard-library target
names, decorated functions, and opaque initialization are outside this rule.
The namespace audit rejects observed binding mutations, import state changes,
and unsupported reflection. The audit uses the existing 12,000-node limit
and leaves unresolved evidence in place when the proof fails.

Each revision resolves independently. The edge is the existing `call` kind
at the outer invocation, with the import binding line in its explanation and
the source definition as its target. Ordinary traversal and fan-in scoring
apply, including before-only evidence for a removed target. The rule emits no
new edge kind and uses the existing report schemas 2.0 and 2.1.

## Offline HTTP dispatch and review

[The HTTP comparison](../datasets/http-dispatch-v1/README.md) builds on
the frozen policy-transfer implementation in a separate evaluator.
Constructor reachability, response dispatch and validation exits have
independent entry points and controls. Values carry source ranges.
Every added hop points from caller to dependency. Both revisions must
agree on the path. Diagnostic exits and exclusions have separate rules.
Suppressing an isolated recommendation leaves the prior witness in the
ledger and the original call in the graph. The evaluator rebuilds the
source indexes and validates the resulting report. The ranking layer
uses one semantic tier, then the heuristic score and stable ID. It never
reads the draft labels. [Bounds and failure modes](../datasets/http-dispatch-v1/PROOF.md)

The normal API, analyzer, report versions and ordered exports are
unchanged. The Tests workspace applies a review limit to original ranks
before search, filtering and display sorting. Navigation to Changes
preserves the selected recommendation and return state. The separate
[offline comparison](DASHBOARD_REVIEW.md) reads a bounded local JSON
file. It validates its shape and witness chains without calling the
analysis API. Receipt provenance and source correctness require the
offline Python verifier. A locally edited file cannot certify itself.

## Offline module initialization and test registration

The [v1 experiment](../datasets/module-scope-v1/PROOF.md) starts with
the frozen HTTP dispatch graph, witnesses and review order. The
production check compares the module statements and function headers
in order. It supports a narrowly bounded observation of an imported
function object and a verified decorator factory that selects an
unchanged closure before the edited alternative could be defined.
An import remains a dependency when eager setup or another caller
could reach the edit.

The [companion check](../datasets/module-scope-v1/COMPANION.md) can
isolate direct literal pytest rows on a sibling. It checks imports,
eager expressions, fixtures, marks and definitions in each revision.
Possible name and attribute reads include nested functions and both
branches. Any possible read of a changed definition prevents exclusion.
Supported setup assumes isolated collection, ordinary external bindings
and complete captured Python trees.

Both slices require a conservative bilateral witness and source facts
for each revision. A separate traversal follows every outgoing edge
from the test in each graph. Uncovered changes, one-sided edges or
work limits retain the recommendation. The overlay keeps graph nodes,
deleted definitions and caller-to-dependency direction intact. It can
also shorten a verified path ending at a module when the first call
already reaches an edited definition. The ledger preserves the original
path and uses the inherited order after exclusions. A diagnostic
measures the effect of reordering by the repaired witness.

`scripts.scope_engine` reproduces the frozen study. For new offline
inputs, [scope_safety.Experiment](../scripts/scope_safety.py) additionally
vetoes ambiguous receiver ownership, unchecked assertion expressions,
lexical scope gaps and observable traceback or pattern reads. The replay
applies this separate review to every frozen exclusion and fails if
any needs reinstatement. These checks were added after measurement.
No production endpoint or schema reads these experiment files.
The [comparison CLI](../datasets/module-scope-v1/GUIDE.md) verifies
pinned records and displays source ranges and alternate paths locally.

### Offline package exports and ordered dispatch

The [package comparison](../datasets/package-dispatch-v1/README.md)
runs `scope_safety.Experiment` as its parent and checks the frozen
scope report, order, ledger and HTTP proof digests. The scope and HTTP
exclusions remain ineligible. Only missing tests can enter. Isolated
arms append their own proved IDs to the existing order. The combined
arm appends their union in stable ID order. This review order is
separate from the scores in the validated report.

* [Package binding](../scripts/package_exports.py) reads explicit and
  wildcard exports in source order, with a revision-local module map,
  syntax trees, namespace audit and the existing argument binder.
  Repeated exports must resolve to the same definition. Both revisions
  need the same test and target sequence. The direct arm requires a
  changed function as the target.
* [Registry resolution](../scripts/package_registry_source.py) follows
  the receiver constructors, default registry and iteration order.
  [The predicate interpreter](../scripts/package_registry.py) tracks
  known bytes and the unknown portion of a bounded read. An unknown
  earlier outcome blocks the path. Both revisions must reach the
  changed expression. Only the previous sealed capture can supply
  recorded fixture prefixes. No binary file is opened during replay.
* [Formatter setup](../scripts/package_formatter.py) records the
  requested fixture, returned callable, chosen class and logging
  setup. A different receiver cannot close the independent import,
  collection and shared-handler paths. This arm is diagnostic only.

[The offline engine](../scripts/package_engine.py) overlays witnessed
caller-to-dependency edges using the HTTP experiment's graph builder.
An edge inside a shared helper can support only a test with its own
operation proof. Selection does not propagate from that edge to every
caller. Reconstruction repeats the source walk, checks each call and
target range and validates the extended graph on both snapshots.
The engine never receives labels. The [study](../scripts/package_study.py)
checks separate implementation and input seals, preserves the first
fresh result and scores only complete orders. Cold mode recomputes the
earlier references and repeats the scope closure checks per test.
All caches of parsed exports are local to one revision of one walk.
No changes reach the analyzer, public schemas, API or viewer.

### Offline fixture-backed batch processing

The [batch engine](../scripts/batch_engine.py) preserves the complete
package prefix. The isolated batch order starts from scope. Both
append only missing bilateral proofs in stable ID order after the
prior scope and HTTP vetoes. The engine considers a single modified
method and up to 32 unchanged class tests. A verified supplemental
capture is required. Missing facts leave the existing order intact.

1. [Fixture resolution](../scripts/batch_fixture.py) reuses the source
   index, binding audit, pytest decorator and argument checks to follow
   a class fixture through local constructors and explicit field stores.
   It distinguishes the processor's configuration from the stored
   receiver's own defaults. Shadowing, ambiguous aliases or competing
   writes prevent a proof.
2. [Input resolution](../scripts/batch_paths.py) checks commit and
   tree provenance, full supported snapshots, regular modes, sizes
   and Git blob identities. Embedded data are limited to 16 entries,
   32 KiB each and 128 KiB total per revision. A relative path is
   only a key in that inventory. Restricted syntax with consistent
   identifier bindings establishes cleanup, the selected directory
   branch, path join, output suffix, generator yield and consumption.
   Lexical choice of a nonempty ASCII witness implies neither runtime
   order nor successful processing of every file.
3. [Loop resolution](../scripts/batch_loop.py) checks the default
   rule list and first generator item. The edit must add or remove
   the supported exception wrapper around the same dispatch. Reaching
   that operation leaves the exception outcome open. Both revisions
   are proved separately under the source assumptions in the
   [trace](../datasets/batch-pipeline-v1/PATHS.md).
4. The graph uses witnessed caller-to-dependency calls. Setup and
   iteration facts stay attached to their originating test. Each
   added path must agree on caller and target IDs across revisions.
   Validation reconstructs the parent, proof ledger and extended
   indexes and checks call ranges and report paths. Worker starts
   supply diagnostics only. The fixture proof cannot close independent
   Colorlog initialization, collection or shared logging paths.

The [study](../scripts/batch_study.py) seals references, code, scoring,
the protocol, source inventory and draft annotations before inference.
The engine receives only source and provenance. Cold replay recomputes
the earlier comparisons and verifies the old signatures. Both complete
orders and budget tables are offline artifacts. Public schemas, APIs,
the production ranker and browser behavior are unchanged.

### Offline exported helpers and guarded loops

[Each slice](../scripts/helper_engine.py) starts from the entire frozen
batch order. The helper slice can add a missing first call from an
unchanged test. It requires one modified top-level provider helper,
an existing second call edge and a verified capture. Deleted symbols
and tests subject to HTTP or scope vetoes cannot enter this way.

1. [Bind the first eager invocation](../scripts/helper_calls.py)
   independently per revision. Reuse the package resolver, binding
   audit and argument binder. Allow the provider's isolated optional
   progress import only after checking both outcomes. Reject conflicting
   bindings, client wildcards, fixtures, hooks and unsupported setup.
   Join literal segments relative to the caller and require cleanup
   to operate on disjoint output. Limit the search to 64 test IDs.
2. [Prove entry](../scripts/helper_guard.py) using the parent engine's
   authenticated Git inventory. Check the validation sequence, the
   listing and loop, the call and every statement before the edited
   comparison. Consider **every possible first child**. Skip hidden
   files according to the source. For grouping, require disjoint
   prefix groups whose members independently choose the same group.
   A false comparison still establishes reach. An unknown first
   iteration withholds the proposal. The [bounds and assumptions](../datasets/exported-helper-v1/GUARD.md)
   exclude arbitrary filesystem state and external effects.
3. Retain the original helper edge, including its sites. Extend each
   revision's index only with the caller's proved first hop. Append
   new IDs in sorted order. The ordinary path validator checks the
   extended graph. Independent reconstruction checks both sides of
   the operation proof. During discovery only, callers may reuse syntax
   preparation local to a pair, target, revision and provider. Arguments
   and directory facts are always specific to the caller. Cold replay
   and validation rebuild preparation too.

The [factory diagnostic](../scripts/helper_factory.py) separately follows
a test method through a static parser binding to a front-inserted list
of factories. It records attempts in dispatch order and stops at first
acceptance. A dispatch bypass cannot establish isolation of collection,
fixtures, setup or import-time effects. This slice has no authority to
change the graph or picks.

The [evaluation](../scripts/helper_study.py) verifies the previous
signatures, witnesses and ranks and seals the new source inventory
separately from inference. [Budget projections](../scripts/helper_metrics.py)
consume draft labels after analysis. The [local comparison tool](../scripts/compare_helper.py)
shows operation evidence and retained graph paths separately. The
production analyzer and public report format are unchanged.

## Offline argument-sensitive helper dispatch

[The argument experiment](../scripts/argument_engine.py) runs after
the complete exported-helper experiment. It has no production import
path. It verifies the previous signature, stable order, input digest
and retained witnesses. Decisions use source and verified captures.
Only the [study](../scripts/argument_study.py) reads labels to score
them. New edges follow the caller toward the changed dependency.
Historical receipt bytes, deletion logic and the public schema stay
unchanged.

1. For a single changed function, bind the caller independently on each
   side. [The general rule](../scripts/argument_literal.py) applies the
   package resolver and argument binder to one early return and a final
   helper call. Limit conditions to primitive values, comparisons,
   short-circuit logic and literal string prefix or suffix tests.
   [The parser rule](../scripts/argument_parser.py) separately recognizes
   a closed scanner implementation, reconstructs a finite flag namespace
   and distinguishes a truncation from delegation. Verify an earlier
   assertion before crossing it. A registered callback needs a specific
   invocation contract. Only add absent, unchanged IDs after checking
   both paths, calls, targets and edited operations. Prior vetoes win.
2. For the independently measured [file cases](../scripts/argument_bypass.py),
   require the authenticated tree, fixture and supported import, setup and
   collection shapes in both revisions. Prove that *every* path selects
   Python preview or that the entire input lacks a required callback
   marker. Veto on an independent reachable dependency, including another
   call site on the same edge. Save original evidence for withheld picks.
   Keep survivors in order. Append new calls in stable ID order.
3. Restrict new syntax analysis to 32 files, 150,000 characters and
   30,000 syntax nodes per revision. Bound new paths to eight symbols,
   alternative searches to 96 visited nodes and graphs to 512 edges
   for removals. Unknown facts retain the earlier decision. Reuse
   definition maps only within one projection, keyed separately by
   revision and path. No target AST persists across requests. Replay
   independently reconstructs proofs and validates the report. The
   [profile](../datasets/argument-dispatch-v1/PERFORMANCE.md) separates
   this work from validation and inherited dispatch.

See the [specific contracts and limitations](../datasets/argument-dispatch-v1/PATHS.md).
The release comparison uses nine references, three isolated slices and
their combination. The [CLI](../datasets/argument-dispatch-v1/GUIDE.md)
shows evidence and draft judgments separately.

## Offline stored methods and receiver dispatch

The [receiver experiment](../scripts/receiver_engine.py) projects the
frozen argument-dispatch result. Each isolated arm starts at that same
order. Combined filters only bilateral bypasses and appends proved
missing calls in stable ID order. It preserves HTTP, scope and argument
exclusions and declines removals of precise evidence or direct edits.
Deleted symbols, production ranking, public schema and test IDs are
unchanged. The experiment has no production entry point.

1. [Stored methods](../scripts/receiver_methods.py) uses the package
   revision index, ordered import bindings and the argument binder.
   Bind the class at assignment, then again at the direct class
   delegation. Accept a changed single return or the checked decoder
   shape. For that decoder, verify earlier scalar assertions and advance
   by token boundaries to the first stack compression. Record assignment,
   imports, calls, changed operation and receiver separately for each
   revision. This proves entry, with no inference about exception delivery.
2. [Receiver controls](../scripts/receiver_controls.py) authenticate
   supplemental data through the inherited batch engine. Compare trees
   with just the permitted function bodies masked, retaining headers and
   eager expressions. Close imports, registration, fixtures and test
   execution against two narrow source shapes. Follow either
   [validator discovery](../scripts/receiver_validators.py) with pinned
   blacklist and opt-in settings or the superclass argument reader versus
   the configuration-loading override. Independently walk all outgoing
   dependencies before suppressing a conservative path. Keep the original
   witness for inspection. Extra calls, fixture edges, one-sided paths or
   unknown setup veto the removal.
3. Bound positive analysis to 32 files, 150,000 characters, six import
   levels, 32 absent tests, twelve assertions and 32 tokens of up to
   256 ASCII characters per input. Negative shapes allow 40 files and
   120,000 characters. Both enforce 30,000 syntax nodes per revision.
   A negative graph can have at most 512 edges and 96 visited nodes per
   control. Revision syntax and definition maps stay inside one projection.
   Validation reconstructs cold and checks each changed report with the
   extended index. Labels enter only during scoring.

The [review tool](../datasets/receiver-dispatch-v1/GUIDE.md) separates
the graph explanation from the dispatch proof. The [first comparison](../datasets/receiver-dispatch-v1/FRESH.md)
had identical selections across ten references and four candidate arms.

## Safe runner and operation entry

[Safe runner v1](../datasets/safe-runner-v1/README.md) is an offline
successor to the sealed lifecycle candidate. The [projection](../scripts/saferunner_engine.py)
keeps the reference report separate. A fresh object identity and the
declaring method's lexical class jointly determine a private field.
The fixture scheduler orders dependencies before consumers and treats
only demonstrably inert independent setup as commuting. The expression
proof records the active guards and exact changed literal on each side.

The [runner gate](../scripts/safeconfig_policy.py) checks the direct-root
pytest scenario, inventory, directory ancestors and option semantics in
each revision. Eligibility grants no execution. Under the additional
[TestCase and mock contract](../datasets/safe-runner-v1/SETUP.md) a separate
prefix proof can end at a changed setup argument. It never requires the
test method to finish. Unsupported flags, competing initialization or
unproved delivery leave prior evidence intact. Failed generic upgrades
restore their original witness unless an independent proof succeeds.

An [offline preparation layer](../scripts/safeperf_engine.py) avoids
redundant scans within a single analysis. Validation reruns sealed retry
proofs and reconstructs runner, operand and setup facts with fresh revision
contexts. It checks types, decision records, graph paths and sites before
labels are joined. The research CLI consumes pinned local receipts. There
is no new public report field, dashboard format or production code path.

## Lifecycle analysis and review

The [successor](../datasets/lifecycle-flow-v1/README.md) lives under
`scripts/`. No server route loads it. It takes a pair of snapshots and
verified supporting data. A separate evaluator supplies the old references
and joins draft judgments.

```mermaid
flowchart LR
  A[Base file map] --> B[Revision index]
  C[Head file map] --> D[Revision index]
  B --> E[Request and receiver flow]
  D --> E
  E --> F[Bilateral operation proof]
  K[Versioned driver assumptions] --> F
  G[Semantic predecessor] --> H[Protection and exclusion checks]
  F --> H
  H --> I[Experimental orders and witnesses]
  I --> J[Replay and graph validation]
  J --> L[Sealed offline comparison]
  L --> M[Local TypeScript reader]
```

The lexical index resolves module identity, import order, shadowing,
declarations and a bounded inheritance tree. Lookup depth includes any
already indexed ancestor. The value layer assigns per-trace object
identities and closure environments. A provider can return a receiver or
a callable. Only an explicit invocation, setup operation or separately
documented delivery contract crosses into its body. A failed prerequisite
or unproved predecessor stops the path. See the
[proof contract and exact limits](../datasets/lifecycle-flow-v1/CONTRACTS.md).

Additional structural proofs cover sentinel identity, field-specific
allocation, wrapper equality, integer conversion failure, system file rows
and a versioned nested pytest scenario. These bounded grammars do not
interpret arbitrary Python. A proof records the test, ordered events and
edited operation on **each** side. The graph projects a complete certificate
to one test-to-definition dependency. The displayed lifecycle trace carries
the intermediate source sites. Retained precise paths stay intact when
fan-in changes their scores. An exclusion has a second obligation to close
all independent paths and preserve its original conservative witness.

The comparison exporter joins a verified case with its actual source
inventory, checks symbol ranges and emits bounded excerpts. The client
independently checks the [comparison format](DASHBOARD_REVIEW.md#lifecycle-comparison).
It stores both orders and derives budget views locally. A changed explanation,
a changed dependency path and a changed rank are separate observations.
Import rejection preserves the last valid result. The UI never runs the
experimental engines on ordinary input.


## Offline semantic flow and review

The [successor](../scripts/semantic_engine.py) adapts the #175 result
once, snapshots its protected exclusions and operation evidence, and
projects eleven views. The existing analyzer, reference code, ranking
and report types are unchanged. Labels, repository names, snapshot
digests and archived picks are unavailable to the new inference rules.
The adapter uses the live inherited recommendations to find eligible
callers. A stored-method proposal must pass a lexical safety check before
joining any successor view. It may be rejected even when the parent
suggested it. This never erases an independent older path.

* [Core facts](../scripts/semantic_core.py) are scoped to one request.
  A binding records a file, a definition, a possible attribute and its
  import or assignment sites. Follow at most eight alias steps. Restrict
  the revision to 32 files, 150,000 characters, 30,000 AST nodes and depth
  72. Inspect at most 64 tests and four changed method targets in this
  family. Literal values, known receiver identities, ordered mappings
  and call completions are separate facts. Unsupported alternatives
  terminate a proof. No expression evaluator runs on source.
* [Stored and returned identities](../scripts/semantic_receiver.py)
  use the argument binder, ordinary class environments, explicit
  construction and a stable local return. A caller must still invoke
  a method on that object and reach the edited statement. The
  [document trace](../scripts/semantic_document.py) illustrates a
  conditional identity without an established parser completion.
* [Literal dispatch](../scripts/semantic_parser.py) checks transitions
  against source before interpreting bounded token positions. The
  scanner accepts at most 2,048 ASCII characters, depth eight and
  128 spans. [Exceptional exits](../scripts/semantic_exception.py)
  check a mapping of at most 16 entries and the first failing key
  against a small splitting grammar. Never invoke target regexes.
  Check all outgoing paths, at most 512 edges and 96 visited nodes.
* [Isolation](../scripts/semantic_isolation.py) examines class, fixture,
  import and test effects before a graph veto. Its limits are 48 files,
  250,000 characters, 32,000 nodes per revision, 1,024 edges and 128
  recommendations. Cheap syntax filters only identify work. Reaching
  a module is insufficient to withhold anything. A deleted definition
  normally stops a proof. The bounded client contract separately checks
  the removed sibling and retained imports. Unsupported setup, an
  independent call or a one-sided dependency keeps the fallback.
* [External prerequisites](../scripts/semantic_prerequisites.py)
  require a named [version scenario](../datasets/semantic-flow-v1/CONTRACTS.md),
  exact import identity, supported literal arguments and a checked prefix.
  Signal registration and callback delivery remain separate.
* Changes in membership and reranking can be inspected separately.
  Stable ranking considers the direct edit first and then a verified
  bilateral operation. The previous relative order breaks ties.
  Ordinary resolved paths stay distinct from proved operation entry.
  No heuristic score is a probability.

Prepared mode shares read-only syntax for identical text at the same
path within a projection, definition tables per revision and already
validated reference witnesses for identical report digests in one
case. Only authored AST templates outlive the request. Cold mode
reconstructs the source facts and reference views. Validation rebuilds
the projection cold, [checks the graph and operation sites](../scripts/semantic_validate.py)
and revalidates changed reports using the extended indexes. The
[receipt](../scripts/semantic_receipt.py) stores lossless differences
from the pinned parent, including suppressed witnesses and evidence
ranges. The report, study matrix and fresh first result have independent
byte pins. [Scoring](../scripts/semantic_metrics.py) is downstream.

The [comparison exporter](../scripts/export_semantic_comparison.py)
reads a single case from verified receipts. Its versioned local file
contains only the selected pool and two engine views. The
[browser validator](../web/src/semantic-comparison.ts) cross-checks
the selection, provenance and evidence before replacing the previous
view. A missing historical path stays unavailable. Ordinary dashboard
analysis has no dependency on this format or the experiment.

## Impact and ranking

Multi-source reverse breadth-first search starts at propagation seeds. A visited set
terminates cycles. Sorted inputs and adjacency lists make ordering deterministic.
One pass traverses all edges from executable changes; another traverses only call
edges from non-module seeds. Aggregate-only changed modules have separate filtered
fallback passes. A call path is preferred when available; otherwise the report
labels conservative module/import evidence. The path runs **test → ... → changed
node**. Typed `evidence_edges` identify every hop; ties prefer `call`, `import`, then
`module`. Across fallback passes, equal-length paths use lexicographic path order.
The intersection of edge revision sets determines `path_revision`; an empty
intersection is `mixed`. A changed test has a zero-hop path and its node presence.

### Annotation edits and ordinary calls

The shipped analyzer includes function annotations in the semantic
fingerprint. A resolved call to an edited function can therefore rank
an ordinary caller even when only a hint changed. The initialization
outline skips ordinary function annotations. Aggregate module paths can
still reach the same caller or a reader of annotation metadata. Neither
mechanism proves what an annotation expression does at definition time.

The [offline experiment](../datasets/annotation-impact-v1/PROOF.md)
checks both source revisions and the typed graph after selection. In
two passive flat modules it distinguishes literal calls from possible
metadata consumers. A separate exact-source audit covers Webcolors.
Only an isolated, proved delta can remove a recommendation. On a mixed
change a second selection pass restores the proved definitions and
must reproduce every graph edge and source span. A surviving witness
can then replace an ordinary call to an annotation-only target. A call
followed by a module hop remains conservative. All other recommendations
keep their original evidence. The experiment runs only under scripts.
The [fresh evaluation](../datasets/annotation-impact-v1/README.md)
found no case in which the exclusion transferred.

The [postponed-import experiment](../datasets/postponed-imports-v1/PROOF.md)
runs the shipped analyzer once. A separate script checks the source
behind three-hop test → test module → package → child fallbacks.
Each revision must bind the changed typing names only in the changed
postponed fields. The proof compares the remaining executable ASTs,
checks the public bindings and rejects metadata reads or escapes.
Only a proved ordinary caller can leave the selection. Every other
witness must match exactly. The offline replay validates both reports
against source. The fresh Tomli case reaches the parser through a test
package alias and has additional initialization effects. No exclusion
transferred, so the application does not use this filter.

The [test package alias experiment](../datasets/test-package-alias-v1/TRACE.md)
checks a separate four-hop path through a test initializer. It rebuilds
the sibling import bindings and initialization order for each revision.
A single exception `__module__` assignment is allowed only after an
explicit re-export, with a proven builtin exception base and the
unshadowed package name as the value. A changed assignment retains
the reader's fallback to the package. Unresolved imports, cycles,
other edits and metadata reads keep the original recommendations.
The filter runs only in the offline comparison. No eligible fresh
case was found.

The [guarded typing experiment](../datasets/guarded-typing-v1/README.md)
checks a direct private call separately from the module that defines it.
It verifies the binding and call sites on each side of a move behind a
false guard. Only a closed pair of modules can lose a recommendation.
A second changed direct callee keeps resolved evidence. A package with
changed sibling imports can retain a conservative path through the
helper to its module. The candidate uses the existing graph from one
analysis, keeps the scoring formula and never edits the application
report schema. The [two projections](../datasets/guarded-typing-v1/TRACE.md)
check the Humanize witnesses outside the candidate. The filter remains
offline because the bounded search yielded no eligible validation pair.

The [initialization experiment](../datasets/initialization-impact-v1/README.md)
applies an additional proof to the preceding offline result. It compares
provider syntax after proving the two false guard bindings. A sole inert
delta can lose an ordinary caller. In a mixed change, an existing import
path to a changed sibling can replace the fallback only with independent
binding and call-site checks on both sides. The Humanize locale tests
keep conservative evidence through the time module. The formatters keep
their existing recommendations because the graph cannot prove the whole
route from each public call to the moved regex operation. The successor
uses one analysis and preserves the graph. A separate comparison retains
both reference rankings. No application behavior changes.

### Scoped aggregate fallback

`selection.py` separates full display fingerprints from propagation. A body-only
method edit still changes its method, enclosing class and module in the report,
but the class is not a constructor-impact seed solely because its method changed.
Function/test changes and additions/removals remain seeds. Class `__init__`/`__new__`
changes seed constructor users. Module/class assignments, bases, decorators,
potentially effectful defaults and parse failures retain broad initialization
fallback. Builtin `@property` and simple `name = property(getter)` declarations are
normalized as deferred accessors only when the builtin is not shadowed.

For an aggregate-only module, entering a symbol through a `module` edge or a
function-local `import` edge requires a possible source reference to an edited
declaration, in either revision. These checks follow lexical/import aliases,
passed callables, conditional declaration names, member spellings, simple source
constructors, fluent/factory returns, properties and consistent stored-field
values. Known incompatible receivers can exclude an unrelated member. Uncertain
receivers retain possible same-name members in their source import scope; inherited
bodies also consider known subclasses. Competing parameters/bindings, external
bases, custom allocation, field mutations and reflective writes prevent the
corresponding type exclusions. Recognized builtin calls include `repr`, `str`,
`len`, `bool`, `iter` and `next`, with their bounded fallback protocols; shadowed
builtins do not invent dispatch. Containers remain uncertain because protocols
can touch their elements. Unmodeled special-method changes retain broad fallback
and a warning rather than suppressing operator dependencies.

**These are possible references, not new resolved call edges.** Every retained
recommendation still uses existing typed module/import evidence. No source is
executed. Node/edge IDs, graph direction, before/head evidence, removed symbols,
full changed-file source and report schemas are unchanged. A subsequent bounded
argument filter handles eligible class-default initialization changes as described
below; other initialization effects still propagate conservatively.

The v7 fractional-seconds filter checks an isolated literal `%f` value
edit against the full audited parser AST with that one value masked.
The table's ordered keys and the standard-library regex initializer
remain identical in both revisions. The proof follows exact bindings
for a fixed-offset constructor and comparison, or a single literal
named datetime field using six unchanged directives. It independently
checks test-module collection and the addition of fresh, unmarked
definitions. Unknown arguments, rebinding, table escape, and opaque
initialization retain conservative paths. The filter removes only
the proved module seed for a test and leaves the graph and independent
paths available to the existing selection walk.
[Source audit and measured delta](REAL_EVALUATION_V7.md#fractional-seconds-directive-successor)

The literal date and time successor reuses that production and collection
audit. It checks each direct parse call followed by an assertion against a
statically bound standard-library `date` or `time` constructor. It admits
one named numeric field at a time, with bounded alphanumeric and space
affixes. The admitted date directives include an explicit year. Each
ordinal day must resolve within that year, and each clock value must be
within range. Every call and assertion in the supported sequence must
qualify in both revisions.
[Supported formats and measured delta](REAL_EVALUATION_V7.md#literal-date-and-time-successor)

The UTC datetime successor admits the same single datetime field with
`%z` and the literal offsets `+0000` and `+00:00:00`. The masked
production AST pins the `%z` entry, key-only regex initialization,
substitution, and conversion. The test proof checks the exact Python 3
skip guard, standard-library bindings, local `timezone` import, and
`timezone.utc` assertion. Additional statements or an unproved offset
keep the recommendation.
[UTC source audit and measured delta](REAL_EVALUATION_V7.md#literal-utc-datetime-successor)

The date-capture successor checks a bounded sequence of direct literal
parse assignments and assertions. Its grammar admits numeric dates,
the literal `Feb` and `February` forms, and one optional decimal `:d`
field. It proves the positional or plain named capture layout, date
assertion, and any count or integer assertion. The masked production
audit pins the converter and literal month patterns. At a fixed test
locale, successful conversions and conversion failures follow the same
path in both revisions. The analyzer's own locale is outside the proof.
[Date capture proof and measured delta](REAL_EVALUATION_V7.md#literal-date-capture-successor)

The legacy datetime successor admits the seven audited literal alias and
input pairs followed by an exact assertion on the second fixed capture.
The aliases inspect only table keys and dispatch to the unchanged
`date_convert` bindings. The masked production audit pins each regex,
inner group count, and result assembly. Every direct call and assertion
must qualify in both revisions. Custom converters and unproved inputs
or captures preserve fallback.
[Legacy datetime source audit and measured delta](REAL_EVALUATION_V7.md#legacy-datetime-successor)

The plain capture successor checks one bound parse call with literal
input, a leading ASCII alphanumeric word, and one to four anonymous or
distinct plain named fields separated by single spaces. In the audited
parser, each untyped field adds one group and returns before type
dispatch. The anchored input contains exactly the space separators in
the format, so group order determines the fixed tuple and named
dictionary. The test must assert the exact values for each nonempty
result attribute. Both revisions must prove the complete route.
Repeated names, typed fields, computed arguments, and unsupported
assertions retain fallback.
[Plain capture source audit and measured delta](REAL_EVALUATION_V7.md#plain-capture-successor)

The repeated named capture successor admits exactly two identical named
fields with a single space separator and one literal input per field.
The fields may be untyped or use the same bare `:d` specifier. The
audited parser binds one group and uses a case-insensitive backreference
for the second field. A match must assert the first captured string or
its single decimal conversion. A mismatch must assert `None` because the
parser returns before conversion. The proof compares the bounded ASCII
input text before conversion and requires both revisions to qualify.
Mixed types, custom converters, and unsupported input or assertion
shapes retain fallback.
[Repeated named capture source audit and measured delta](REAL_EVALUATION_V7.md#repeated-named-capture-successor)

The literal decimal and word capture successor checks a bare anonymous
`:d` field or two fixed or distinct named fields after a literal prefix.
The two-field form admits untyped fields and bare `:d` or `:w`, with
at least one typed field. Inputs use single spaces and bounded ASCII
alphanumeric tokens. A decimal field accepts up to three digits and
proves a miss for bare letters. A word field keeps its text. The proof
checks the exact result tuple or dictionary, or the `None` assertion
on a miss. Each direct call in the test must qualify in both revisions.
Unknown bindings, unsupported inputs, and independent paths retain
their evidence.
[Literal decimal and word capture source audit and measured delta](REAL_EVALUATION_V7.md#literal-decimal-and-word-capture-successor)

The aligned capture successor checks the default-space forms of
`:<`, `:>`, and `:^` with literal word affixes. It also admits one
short aligned decimal field followed by one distinct untyped named
field. A bounded anchored match resolves the capture boundaries using
the audited lazy group and greedy padding. An optional space inside a
decimal capture follows the converter's default positive-sign route
and is removed before conversion. Every call across both revisions
must produce the exact asserted tuple or dictionary. Custom fills,
widths, unsupported inputs, and independent paths retain evidence.
[Literal aligned capture source audit and measured delta](REAL_EVALUATION_V7.md#literal-aligned-capture-successor)

The fixed-point successor checks one anonymous `:f` field after a
literal prefix. It models the audited parser's optional input sign,
leading padding for default right alignment, and bounded decimal capture. The
format admits optional sign flags, optional width eight, and one digit
of precision. The built-in `f` branch uses the same capture pattern
with each supported sign flag and precision. An anchored match and
builtin `float` determine the exact expected tuple. Each direct call
must qualify in both revisions. Datetime `%f`, custom converters,
unsupported numeric forms, and independent paths retain evidence.
[Literal fixed-point source audit and measured delta](REAL_EVALUATION_V7.md#literal-fixed-point-successor)

The deferred Match successor checks a direct literal `parse` or
`search` call with exactly `evaluate_result=False`, followed by an
immediate call to the same local match's `evaluate_result()` and the
exact fixed tuple assertion. The anchored parse proof admits a plain
word followed by an anonymous capture. The unanchored search proof
checks the first match of a literal label, a built-in `:d` field, and
a newline over the default search bounds. It checks all audited
decimal alternatives before accepting the captured ASCII digits.
The masked production AST pins the fresh parser, Match storage and
forwarding, and result conversion in both revisions. Explicit
search bounds, converters, missing matches, intervening operations,
and independent paths retain fallback. Iterator routes are outside
this proof.
[Deferred Match source audit and measured delta](REAL_EVALUATION_V7.md#deferred-parse-match-successor)

The literal `findall` successor checks direct calls with the two
audited single-capture formats, bounded ASCII input, and default search
bounds. Their delimiters and nonempty capture guarantee that each match
advances the iterator. The masked production AST pins the unanchored
search, iterator state, eager result, and deferred Match handoff. The
proof checks the exact comprehension and asserted output in each
revision. Custom converters, explicit bounds, altered initialization,
and independent test-module evidence retain fallback.
[Literal `findall` source audit and measured delta](REAL_EVALUATION_V7.md#literal-parse-findall-successor)

The eager search successor checks a direct literal `search` call followed
by its exact fixed tuple or `None` assertion. It models the unanchored
first match over bounded ASCII input. The decimal proof searches with
all signed and base-prefixed alternatives before validating the winning
capture. The start-offset proof requires a literal positional `2`, a
default match before that offset, and exhaustion from the offset to the
input end. Dynamic arguments, custom converters, explicit end bounds,
and independent test-module paths retain fallback.
[Eager search source audit and measured delta](REAL_EVALUATION_V7.md#literal-eager-parse-search-successor)

The literal escaping successor checks three audited formats over bounded
ASCII input with default options. It models literal braces, the escaped
question mark and pipe, and the anchored match. The proof checks the
direct `None` assertion, both empty collections, or index-zero access to
the single untyped capture. The masked parser AST pins the formatter,
regex flags, and `Result` access. Malformed braces, typed fields,
unsupported assertions, and independent paths retain fallback.
[Literal escaping source audit and measured delta](REAL_EVALUATION_V7.md#literal-parse-escaping-successor)

The untyped capture and flag successor checks the three audited
one-field formats with anchored `DOTALL` matching. It admits bounded
Unicode input for the bare capture and ASCII input for the two formats
with literal prefixes and suffixes. It checks the exact index-zero
assertion and, for the case-sensitivity test, the second call with the
same literals and `case_sensitive=True`. Both calls must match their
asserted outcomes in both revisions. Computed options, typed fields,
unsupported access, and independent paths retain fallback.
[Untyped capture and flag audit and measured delta](REAL_EVALUATION_V7.md#untyped-parse-capture-and-flag-successor)

The hyphenated-field successor pins both library ASTs, including
regular-expression initialization and group-name normalization. For a
single bound literal parse call, it compares the old and new format
tokenizations and reuses the bounded plain, untyped, and escaping
assertion proofs. Unique ASCII identifier fields keep their original
names. Both revisions require closed collection, and the test-module
change must be limited to additional plain, fixture-free test definitions.
Unproved routes and independently supported evidence keep their fallback.
[Hyphenated-field source audit and measured delta](REAL_EVALUATION_V7.md#parse-hyphenated-field-successor)

The typed and repeated capture follow-up uses the same pinned library
pair and collection check. It reuses the bounded decimal, word, and
repeated-field assertion proofs, then compares the two tokenizer splits
for every call in the verified test body. Plain identifiers retain their
group names. A repeated field with the same type uses the first group's
backreference and registers a single conversion. Unsupported types, extra
converters, unproved calls, and independent paths retain evidence.
[Typed and repeated capture audit](REAL_EVALUATION_V7.md#parse-typed-captures-across-the-hyphenated-field-edit)

For aligned fields and fixed-point numbers, the hyphenated-field proof
uses the same bounded assertion checks as the fractional-seconds proof.
It verifies up to three aligned calls or four fixed-point calls per test
and compares the tokenizer splits for each format. Only whole verified
bodies qualify. Each captured revision independently supplies the call
binding, capture boundaries, conversion, and result. The production
fingerprints and test-registration checks protect the other module paths.
[Alignment and fixed-point results](REAL_EVALUATION_V7.md#parse-alignment-and-fixed-point-captures-across-the-hyphenated-field-edit)

The guarded-write proof starts at a directly bound pytest parameter table.
It follows each admitted row into a fresh constructor and its instance
method. A proved-false field guard permits removal of one dictionary write
from a comparison copy of the AST. The two remaining programs must match.
A field-only constructor and record builder can supply the guard facts
structurally. For recursive array rendering, an audited residual module AST
also fixes constructor defaults, properties, dispatch, imports and local
result construction. Collection and test-file edits are checked separately.
Reflective access to shared state within a test module preserves fallback.
Only aggregate seeds are filtered, per test and revision pair. The stored graph
and independent evidence paths remain available to selection.
[Source audit and scope](REAL_EVALUATION_V7.md#schema-guarded-dictionary-writes)


Arbitrary mutation, reflection, descriptors, implicit protocols, closure/data flow,
fixture injection and runtime imports remain incomplete. This filter is not a
proof that unselected tests are independent.

Reference recursion is capped at 24 levels, becoming unknown at the boundary.
Dependency exploration is capped at 2,000 visited symbols per check; exceeding it
retains fallback with a warning. Caches are request-local. Each aggregate changed
module may add a graph traversal and reference checks, so cost can increase with
changed modules; this is not a linear-time or adversarial-isolation guarantee.

### Bounded constructor and factory arguments

`arguments.py` adds a contextual exclusion check for modules whose **entire** AST
difference is confined to supported class default assignments and passive helper
function additions/removals referenced by those assignments. Other module effects,
constructor body changes, descriptor construction, custom `staticmethod`, class
creation hooks, decorated/customized classes and unsupported bases keep the existing
fallback. Eligible values are literals, unadorned source functions, simple aliases
of those values and explicit `hashlib` digest references (`md5`, `sha1`, `sha224`,
`sha256`, `sha384`, `sha512`), optionally wrapped in builtin `staticmethod`.
These names are data; no digest or upstream callable is imported or invoked.
The surrounding module/class bodies must also have passive initialization: arbitrary
expressions, definition-header effects and conditional initialization decline this
filter even when those statements themselves are unchanged.

The AST query carries positional and keyword arguments, known `*`/`**` expansions,
keyword-only parameters, source wrapper calls, `functools.partial` keyword overrides,
instance fields and option dictionaries through known constructors/methods. It can
follow stored class factories, bounded collection iteration/comprehensions and
forwarded fallback configurations. Unknown conditions explore alternatives. Omitted nonliteral or mutable definition
defaults retain fallback, preserving captured values and shared-default uncertainty. Literal
identity/equality/membership checks can establish an early `raise` before a default
read; a read before that raise still retains impact. Partial known text can prove
membership in a fixed suffix without guessing unknown characters. Reading a changed
default or helper retains the dependency in either revision. Graph edges are not
added, removed or upgraded to precise dispatch.

A local module/class `@pytest.fixture(...)` provider is considered only when its
body is a single return (apart from a docstring), its parameters are limited to
`self`/`request`, and its factory variants are statically available. Direct literal
data returns can supply argument values too. This narrowly supports fixture-provided
partial factories and constant options. Same-directory conftest injection uses the
separate proof above. Arbitrary setup effects and inherited fixture contexts remain
outside that proof. Function-local
aliases become available only after their direct import statement.

Unresolved arguments/calls, arbitrary imported settings that may be `None`, mutable
or conflicting bindings, unknown iteration counts, implicit protocols on source
or unknown objects, reflection, unsupported statements and source objects escaping
to external calls keep recommendations. Known scalar/container values and opaque
external data results are carried without executing operations from analyzed source.
A small set of literal operations, UTF-8/ASCII conversion and builtin/standard-library
API shapes are modeled internally; arbitrary Python behavior is not interpreted.

Limits per query: 12,000 AST/data-flow steps, 24 call/lookup levels, 16 alternatives
or branch states, 64 literal sequence/comprehension items and 4,096-character/byte
literals. Budget exhaustion or recursive uncertainty retains fallback. Caches are
request-local. Each eligible changed module is traversed separately so excluding
one default dependency cannot erase a path to a different change. Both snapshots
must support exclusion; existing deleted-symbol and mixed-revision handling remains.
A new passive helper import from a module already imported in both revisions does
not independently fan out to every test in the importing module. Prior initialization
must be established by an earlier eager import (including its eager dependencies)
or by a retained import in the same statement; moving initialization earlier keeps
broad fallback. In either case, its other changes
and actual helper references still propagate.

This is bounded source dependency analysis, not full Python execution or proof that
unselected tests are safe. Arbitrary factories, mutation, descriptors, dispatch,
fixture injection and runtime imports remain incomplete. The six pilot cases
informed these fixes; they are regression data, not an unseen accuracy benchmark.

### Bounded argument guards on resolved call paths

`call_arguments.py` is a selection-only filter for changes confined to existing,
undecorated, top-level function bodies. The entire module difference must fit that
shape; additions/deletions, signature/default/decorator changes, class edits and
initialization changes decline this filter. Reaching any edited function body counts
as a dependency regardless of which edited lines execute.

The index retains internal per-call AST bindings, including captured partial arguments.
These are not serialized. A test-to-function call contribution can be excluded only
when every recorded invocation in both revisions avoids all edited bodies for that
module. Tests themselves changed, module/class targets and paths supported only by
fallback are not excluded. Queries are grouped by changed module so one exclusion
cannot erase evidence to a different edit. Import/module fallback is preserved;
ordinary direct calls can therefore remain conservatively recommended even after
a resolved route is filtered. All graph nodes/edges, stable IDs, revision evidence,
core report 2.0 and scoring formula remain unchanged.

The query carries literal positional/keyword arguments, immutable defaults, bounded
known `*`/`**` expansion, forwarded parameters/options and call-time overrides of
partial keywords. Boolean operators retain operand values. Literal equality, identity
to `None`, tuple membership, `not`, and unshadowed builtin `isinstance` can decide
branches, including Python's bool-as-int relationship. Unknown conditions retain
both alternatives. Calls in return/raise expressions are inspected before stopping;
a call before an early raise still retains impact. Loops are visited conservatively
without inferring cardinality. `try`, context managers, recursion and unsupported
control flow retain the path.

Competing parameter writes invalidate their carried values. Missing/duplicate/unknown
argument bindings, mutable captured defaults, customized function code/defaults,
reflected or unresolved named calls, decorated/ambiguous callees and constructors
retain uncertainty. Possible mutation, mutable aliases and mutable values escaping
to other calls retain paths; mutation effects are not simulated. A terminal return
to an already-known unrelated function has no later guard to invalidate. Partial
attribute access or escape prevents trusting captured keywords. A literal loop alias
is allowed solely when all uses of that alias are direct invocations, as required by
the captured Slugify source. This does not execute a provider or infer arbitrary factories.

Bounds are 2,000 query steps, 16 nested callable levels and 64 carried arguments or
literal collection items. Exceeding a bound retains the call path. Caches and AST
metadata are request-local. This is bounded filtering of **existing resolved paths**,
not full Python execution or new dynamic/implicit-protocol resolution. Unresolved
attribute dispatch, external effects and arbitrary monkeypatching remain limitations.
Source is only parsed and read as data. The constructor/default filter in
`arguments.py` is unchanged.

The current priority formula is:

```text
clamp(1, 100,
      (90 for a call path, otherwise 50)
      - 10 × dependency distance
      + min(10, direct dependent count at the changed endpoint))
```

Scores sort descending with symbol ID as the tie-breaker. They are not trained or
calibrated failure probabilities. A directly modified test is explained separately.
The full test suite remains the correctness gate. A missing path means only that
this analyzer did not find one.

AST parsing/indexing is approximately linear in input size for simple cases. Each
graph traversal visits O(V+E) graph elements, but copying full evidence paths adds
O(V × path length) storage/work and can be quadratic on a long chain. Current sorting
and repeated nested AST walks add overhead. A later predecessor-map representation
can make traversal storage linear and materialize paths only for selected tests.
The CLI currently launches Git for each blob/size; batch object reads are a useful
measurable optimization once correctness is stable.

### Guarded XML declaration handlers

The Expat selection rule compares existing function bodies in both
revisions. A single undecorated function in the module has one changed
top-level parameter guard. The signature and all statements outside the
guard are unchanged. Under the guard, the supported statements define local
callbacks without eager effects and register them on the parser created
from the imported standard-library Expat default.

The proof requires an existing resolved direct call in each revision. The
argument binder establishes an explicitly passed exact `False` or a
default-enabled parse of a bounded ordinary XML string. The latter uses
a small lexical check for one balanced ASCII element tree with ordinary
attributes and text, with a cap of 4,096 characters and 32 nested elements.
The source proof also checks normal handler registration, parser ownership,
the supported input dispatch, and default parser options. This grammar
leaves declarations, comments, processing instructions, references and
whitespace outside the root unproved. The captured text is read as data.
[Expat handler semantics](https://docs.python.org/3/library/pyexpat.html)

Separate call sites must all qualify in both snapshots. A closed test scope
is required to drop the corresponding aggregate import fallback. Other
changed modules, test edits and independent paths can still select the test.
Custom parser bindings, unsupported setup, unknown options and streams keep
the available evidence. The graph, evidence model, and ranking formula are
shared with the reference engine.

### Boolean XML formatting options

With the declaration guard enabled, the ordinary literal XML rule also
accepts explicit `force_cdata=True` and `xml_attribs=False`, individually
or together. It verifies that the
actual keyword arguments land in the parser's forwarded dictionary and
bind to constructor parameters on the fresh, source-defined handler.
Each parameter is stored once in its own field. The registered element
and character callbacks must be methods on that handler.

The start-element proof confines the attribute flag to a branch that
sets the local attribute result to `None`. The end-element proof
confines the text flag to a helper whose builtin boolean check returns
before callable dispatch. The helper's result controls only whether
the ordinary callback allocates a dictionary for text. The handler's
scope and defaults must preserve this route. Unknown values, caller
keyword expansion, arbitrary options, parser overrides, and changed
handler setup retain the available evidence.

### Literal XML attribute prefix

For ordinary literal XML with the declaration guard enabled, the
attribute-prefix rule accepts the explicit keyword `attr_prefix='!'`
as the only supplied formatting option. It follows the keyword through
the parser's forwarding dictionary to an exact string field on the fresh
handler. The shape check covers the registered start callback, builtin
attribute normalization, and insertion of prefixed keys in a local
dictionary. With the namespace table bound to `None` and no namespace
events in the input, the name helper returns the ordinary name directly.
The callback defaults keep the postprocessor inactive.

Each relevant call needs both-revision proof. Dynamic or expanded
arguments, other prefixes or option combinations, namespace-aware input,
custom parsers or callbacks, and rebound or escaped handler state preserve
the recommendation when the declaration path is still possible.

### Literal XML text formatting

For the same ordinary literal XML, the text rule accepts either
`force_cdata=True` paired with `cdata_key='_CDATA_'` or a standalone
`cdata_separator='\n'`. It checks the forwarded arguments and exact
constructor field bindings on the fresh handler. The start, character,
and end callbacks own the character buffer and stack. The end callback
joins the buffered strings and passes the formatted text to local
dictionary insertion. The forced text branch uses a builtin dictionary
and the exact key. Callback defaults keep the postprocessor inactive
and the force-list helper on its early return.

The proof requires the supported callback shapes and local state in both
revisions. Unproved calls, handler rebinding or escape, expanded keywords,
custom parsers or callbacks, overridden dictionary constructors, and
other text option values preserve evidence. A test with multiple calls
loses the declaration path only when every call qualifies in both
revisions.

### Selective XML text wrapping

On the verified ordinary SAX text route, the selective rule accepts
standalone `force_cdata=False` or a literal tuple of up to 32 exact,
non-namespaced ASCII element names with at most 4,096 characters total.
The forwarded value is stored on the fresh handler. The exact helper
returns early for `False` and the empty tuple. For a nonempty tuple, the
name helper supplies an ordinary Expat string, and builtin tuple
membership compares it with exact strings. That comparison cannot
enter the helper's callable fallback. Its result only controls the
allocation of a local text wrapper.

Each call site qualifies independently in both revisions, including
tests that pass `True` and `False` in separate calls. Dynamic or mixed
tuples, expanded arguments, other formatting overrides, custom parser
or callback bindings, and rebound or escaped handler state keep their
available evidence.

### Test-local CDATA callbacks

The ordinary SAX route can also accept one test-local function passed
directly as the standalone `force_cdata` keyword. Its definition must
precede each use at the test's top level, count as the only binding of
its name, and have three plain positional parameters. The entire body
must return whether its second parameter is in a fresh literal list of
at most 32 exact strings and 4,096 total characters. The list entries
can be any exact strings because comparison with the ordinary element
name uses builtin string equality. The test can reuse that function in
several proved parse calls.

The verified handler receives an ordinary element-name string. A
plain function does not support membership, so the helper's builtin
`TypeError` branch sends the function the built-in path slice, element
name, and buffered text. The function reads just the name, and the
boolean result only controls a local text wrapper.

Captures, aliases, escapes, rebinding, decorators, defaults, computed
list entries, and unproved parser or handler state preserve available
declaration evidence. The selection check uses both revisions and
every relevant call site without changing the graph.

### Test-local XML postprocessors

The ordinary SAX route can also pass a single unconditionally defined,
unrebound test-local function as the standalone `postprocessor`
keyword. The exact three-argument function can only be used directly
at the proved parse calls. The handler stores it once and reads it
only in the attribute loop and local `push_data`.

The attribute loop supplies an exact string key with the default
`@` prefix and an Expat string value. The end callback can supply
joined and stripped text, `None`, or the handler's own builtin
dictionary. It uses element-name keys and the fixed `#text` key.
Repeated keys accumulate lists inside the dictionary. The parent
receives that dictionary as a whole.
The existing ordinary-input proof excludes namespace events and
keeps streaming, force-list, and forced CDATA behavior inactive.
Both callback bodies ignore the path and can only return a tuple or
`None`, so the results stay within local dictionary construction.

The suffix pattern appends `':int'` to the key and converts the value
with builtin `int`. Failed string conversions and conversions of
exact dictionaries or `None` use the verified `ValueError` and
`TypeError` fallback. The skip pattern only converts key `'b'` and
returns `None` for integer `3`. Neither attribute keys nor the text
slot match `'b'`. Every element named `b` must be an attribute-free
leaf containing an optionally signed ASCII decimal of at most 32
digits after stripping. This proves the exact string input to each
unguarded conversion. Computed inputs, shadowed builtins, captures,
escaped callbacks, and custom parser or handler behavior preserve
available evidence. All relevant calls must qualify in both revisions.

### Explicit current-directory dotenv calls

The dotenv rule considers only aggregate fallback from a module whose
entire change is in the body of `find_dotenv._is_interactive`. It checks
the relative import that re-exports `find_dotenv`, the function body,
and the source-owned parent-directory search in both revisions. An
explicit builtin `True` for `usecwd` makes the first operand of the
`or` guard true before the changed helper can run.

The test and its applicable setup must form a closed source route.
The audit recognizes the default pytest `tmp_path` fixture, path
joins and mkdir setup, path writes, `os.chdir`, and the exact
`pytest.raises(IOError)` context. It checks the enclosing packages,
applicable conftest files, and the initialization and binding of the
public function. Unproved eager imports, changed setup, unknown
fixtures, rebinding, and other calls keep the aggregate fallback.
Each supported call must supply the literal keyword in both revisions.

The proof only skips this module's aggregate contribution. It leaves
the call graph, independent paths, changed-test precedence, and
the loading-flag case unchanged. Uncaptured dependency code and
arbitrary pytest plugins are outside the closed source proof.

### Tokenizer middle-token branches

The selection walk can exclude a direct test-to-converter call for a
change confined to a middle-token branch. It checks the entire supported
conversion loop, the unshadowed standard-library imports, a fresh
`io.StringIO`, its rewind, `tokenize.generate_tokens` on its bound
`readline`, and the lookup in `tokenize.tok_name`. The initialization audit
allows the source-visible legacy `tokenize._compile` cache wrapper and
known literal regex initializers. It checks those expressions as syntax.

The input proof recognizes bounded unquoted numeric expressions,
assignments, explicit line joins with LF or CRLF, and implicit
continuation in numeric tuples. These strings cannot contain interpolated
string literals on any supported Python version. Every direct tokenizer
call in the test must qualify independently in both revisions. Computed
inputs, quoted strings, other operations, rebound names, and unproved
initialization keep the original path.

The proof is also scoped to a changed helper when all resolved calls to
that helper from the converter appear within the guarded branch. Each
affected change seed can get a separate traversal that retains unrelated
edges and module fallback. Tests whose original path still qualifies keep
the original traversal order. The report keeps resolved call edges and their
revision-specific source ranges, even when recommendation evidence uses
a different path. Direct test edits still take precedence. Collection
effects and module or import changes remain separate contributions.
[Token kinds in Python 3.12](https://docs.python.org/3.12/library/token.html#token.FSTRING_MIDDLE)
· [Token kinds in Python 3.14](https://docs.python.org/3.14/library/token.html#token.TSTRING_MIDDLE)

### Additive pytest test registration

The registration proof extends the tokenizer route only for unchanged,
closed numeric-input tests that already pass the two-revision
middle-token proof. It requires the existing top-level test-module
statements to appear unchanged and in order. Added top-level functions
must have fresh test names and passive headers. The supported marks
are a direct version check with `pytest.mark.skipif` and direct
`pytest.mark.parametrize` with bounded literal scalar rows. Every
parameter of an added test must be supplied by that table. The rule
audits the unshadowed mark and version bindings before use.

An added direct import must introduce a fresh plain function name from
the same closed source module after an unchanged import has loaded
that module. Hook and fixture names, opaque and early imports,
rebinding, module-wide marks, computed or indirect rows, applicable
conftest files, and unproved package initialization retain fallback.
The proof models ordinary collection from the captured source.
Custom plugin behavior, execution order, and effects of actually
running added tests are outside that model.
[Pytest skip marks](https://docs.pytest.org/en/stable/how-to/skipping.html#skipif)
· [Pytest direct parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize-parametrizing-test-functions)

Only the recommendation contribution from the test-module seed is
excluded. A production aggregate path can also be excluded when the
entire production diff is the already disproved existing function-body
edit. An independent production initialization seed stays eligible.
Traversal keeps the original ranking for paths that still qualify, and
direct edits, stable IDs, graph edges, and revision ranges stay intact.

### Isolated tokenizer regex initialization

A further selection check composes the closed tokenizer and additive
registration proofs. It matches the complete production diff after
removing one fresh audited literal `re.compile` assignment and one
plain helper and masking the known middle-token edit. The remaining
statements and the converter header must match in order.

The rule verifies the preceding standard-library import, checks for
source modules shadowing the compiler and its known imports, and
checks all source reads of the fresh binding. The regex may be read
only as the receiver of the verified helper's `split` call. The
helper's only production use must be the resolved call inside the
middle-token guard. The added test import is covered by the preceding
registration proof. The numeric-call proof bypasses the branch in
both revisions. Under these conditions the extra compilation can
populate the standard regex cache, which the closed route cannot
observe. The rule recognizes one audited pattern without compiling it.
[Python regex compilation and caching](https://docs.python.org/3.14/library/re.html#re.compile)
· [CPython 3.9 regex module](https://github.com/python/cpython/blob/v3.9.25/Lib/re.py)
· [CPython 3.14 regex module](https://github.com/python/cpython/blob/v3.14.7/Lib/re/__init__.py)

Shadowed imports, extra readers, namespace reflection, cache
inspection, competing bindings, and other production changes
retain the module path. The rule drops only the production seed
contribution for callers already proved to bypass it. The changed
module, guarded helper, and direct test edits remain visible with
their existing revision evidence.

### Unchanged Token and Offset operations

This proof reuses the closed tokenizer pair and the additive registration
audit. In both revisions it checks the direct constructor imports, the
preceding standard-library `typing.NamedTuple` binding, and the complete
`Token` and `Offset` declarations. It binds literal arguments to their
known fields, including the optional offset defaults. Values must be
exact builtin strings, integers, or `None` as appropriate. Each local
must keep one proved instance binding.

The supported assertions are equality between exact instances of the
same tuple type and direct positive or negated `Token.matches` calls
with two literal string keywords. Access to `Token.offset` requires the
verified builtin property body, which passes the two stored fields to
the verified `Offset` constructor. Tuple equality and the comparisons
in `matches` operate on builtin values. Subclasses, rebound imports,
custom descriptors, expanded or computed arguments, and other operations
retain fallback.
[Python NamedTuple definitions](https://docs.python.org/3.14/library/typing.html#typing.NamedTuple)
· [Python tuple subclass fields and defaults](https://docs.python.org/3.14/library/collections.html#collections.namedtuple)

The collection proof can exclude the test-module contribution on its own.
Production evidence needs a separate certificate for an isolated converter
body edit or the previously verified named-escape initializer and helper.
An additional production effect or a separate call remains eligible.
The rule only filters recommendations. The graph and direct changed-test
evidence retain their existing IDs and source ranges.

### Unchanged tokenizer regex helpers

The same module fallback check can prove two closed regex test shapes
in both revisions. It checks direct imports, the unshadowed standard
compiler and its known imports, and each complete source helper body.
The partition test must pass `re.compile` of the literal `'b'` or
`'z'` directly to the verified helper, with a bounded printable ASCII
subject. A literal string search establishes the match position or
absence and verifies the three expected tuple fields.

The parser test must compare the result of the verified helper to its
expected parameter. A single direct `pytest.mark.parametrize` names the
two distinct parameters and supplies a bounded complete table. The names
cannot shadow the imported helper or use pytest's reserved `request`.
The code checks the preceding `_string_re` assignment with its exact
anchored pattern and `re.DOTALL`. For each supported ASCII row the first
quote separates the captured prefix from the remaining text. The expected
tuple must match both strings. The check works on source literals and does not
compile or run snapshot regexes.
[Python regex matching and caching](https://docs.python.org/3.14/library/re.html#re.compile)

Collection and production initialization remain separate proofs. The
two supported bodies compare tuples of strings and cannot inspect
the cache or the new named-escape binding. Shadowed imports, custom
patterns, dynamic rows, additional calls, or unproved initialization
preserve the relevant fallback. Graph edges and direct changed-test
evidence retain their existing IDs and source ranges.

### Fresh token lists passed to unchanged helpers

The middle-token filter also accepts two closed forms of test bodies
that start with a direct, resolved converter call. The full converter
loop must establish the fresh standard-library stream and the fresh list
of exact source-owned `Token` tuples. The proof checks the consumer's
direct import, complete source body, and builtin bindings independently
in both revisions.

One form checks reverse iteration for the ASCII assignment `x = 5\n`.
ASCII token columns and the converter's gap insertion yield seven
entries with known offsets. The test consumes index 6 with builtin
`next`, then indices 5 through 0 with builtin `list`. Its literal
`Token` assertions must match those values exactly.

The other form calls the verified string-part helper at integer index
zero. The first token is `NAME` for `print`, so the helper exits with an
empty tuple. The supported literal spellings `""`, `b''`, and `r'''.'''`
each yield a single initial `STRING` token and the result `(0,)`.
A single, direct pytest mark binds every collected source row. The
proof checks these spellings as text across supported token kinds.
[Python string-literal grammar](https://docs.python.org/3.14/reference/lexical_analysis.html#formal-grammar)
· [Standard-library tokenizer API](https://docs.python.org/3.9/library/tokenize.html#tokenize.generate_tokens)

Unknown inputs, shadowing, unsupported indices, list mutation or
escape, extra calls, and one-sided proofs keep the middle-token path.
Separate registration and initializer checks determine whether each
fallback still applies, including the named-escape production seed.
Graph edges and evidence for retained recommendations match the
predecessor on the frozen sample.

### Parenthesized strings and call boundaries

The same fresh-list proof recognizes a straight-line parametrized test
that passes a literal source column into the converter and the starting
index column into the unchanged string-part helper. A direct pytest
mark must supply every argument. Each row uses one of eight audited
ASCII spellings and an exact integer index at the final closing
parenthesis, before the synthetic newline and end marker.

The bounded lexical split preserves each inter-token space as an
`UNIMPORTANT_WS` entry. The backward scan accounts for the parentheses,
the string position, the comma inside a call, and the preceding
non-space token. The proof checks the direct standard `keyword` import
and rejects shadowing or rebinding. `or` belongs to `keyword.kwlist`,
while `x` is an ordinary name. The proof requires the expected index
tuple or the empty tuple for every row in each revision.
[Python keywords](https://docs.python.org/3.14/reference/lexical_analysis.html#keywords)
· [Standard keyword list](https://docs.python.org/3.14/library/keyword.html#keyword.kwlist)

Other source forms, invalid starts, computed rows, a changed helper,
extra operations on the list, and incomplete binding or setup proofs
preserve evidence. Registration and production initialization are still
checked independently of the direct converter path.

### Adjacent and multiline ordinary strings

The fresh-list proof also recognizes four audited adjacent-string inputs.
Their literal tables supply the source, exact integer start, and complete
expected index tuple. The converter retains separate ordinary `STRING`
tokens. For implicit continuation, it retains `NL` and inserts a
whitespace token for each indented gap. The known string-part helper
skips both while scanning backward. Starting at a string inside the
call leaves depth at zero, so the opening parenthesis ends that search.
[Implicit line joining](https://docs.python.org/3.14/reference/lexical_analysis.html#implicit-line-joining)
· [Non-terminating newline tokens](https://docs.python.org/3.14/library/token.html#token.NL)

The exact multiline assignment accepts one closed token-list assertion.
The proof walks the fixed stream, advancing by UTF-8 byte counts on
each line and resetting to the consumed prefix of the ending line when
a token spans lines. It checks every asserted `Token` field against
the verified constructor and stream, including the punctuation after
the multiline string and the end marker.

These forms use ordinary unprefixed strings, so both middle-token
branches and the guarded named-escape helper remain unreachable.
Computed text, interpolated strings, escaped newlines, other source
spellings, list mutation or escape, and unproved bindings preserve
evidence. Collection and production initialization retain their
separate checks and direct test edits still take precedence.

### Version-gated f-string tokenization

The same closed converter proof accepts the exact
`sys.version_info >= (3, 12)` guard with one assertion per branch and a
direct, unshadowed `sys` import. It derives both outcomes independently
of the analyzer's running version. At index zero an empty f-string is
an ordinary `STRING` before 3.12. From 3.12 it has start and end tokens
and bypasses the middle-token branch. The verified string-part helper
returns `(0,)` for the older stream and `()` for the newer one.
[Python 3.12 f-string tokenization](https://peps.python.org/pep-0701/#changes-to-the-tokenize-module)
· [Python version tuple](https://docs.python.org/3.12/library/sys.html#sys.version_info)

For two audited nonempty f-strings the proof checks the source-resolved
`curly_escape` call, the exact helper and its named-escape regex before
matching every asserted token field and offset in both branches. It
doubles the audited ordinary brace fragments and preserves the named
Unicode capture. The resulting byte lengths must agree with the adjusted
columns and subsequent offsets. This covers the change from the f-string
guard to the combined f-string and template-string guard only when both
revisions establish the same restoration path.

Other input spellings, version guards, helper changes, or shadowed
bindings retain the relevant recommendation. Module initialization
and test registration have separate proofs. The report preserves graph
edges and independent paths, including direct changed-test evidence.

### Unchanged tokenizer CLI test

The closed `test_main` shape uses the standard `tmp_path` and `capsys`
fixtures under ordinary pytest collection. It creates `simple.py` under
a fresh absolute directory, writes one fixed ASCII assignment, and
passes that same path as the only explicit `main` argument. The proof
checks both resolved calls and the full unchanged CLI body. Standard
`argparse` binds the path to `filename`. The builtin `open` and full text
read pass the symbolic file contents into the closed converter.
[Temporary directory fixture](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture)
· [Explicit parser arguments](https://docs.python.org/3.12/library/argparse.html#the-parse-args-method)
· [Builtin text file reads](https://docs.python.org/3.12/library/functions.html#open)

The proof reuses the seven numeric token records and matches the full
stdout string with the captured `capsys.readouterr()` assertion. The
file and output are symbolic. The proof considers successful text I/O
under standard fixture behavior. Captured configuration, additional
test modules, fixture overrides, shadowing, extra operations, changed
CLI code, and unproved contents or output keep evidence.
[Text capture fixture](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)

For a proved call, the selection walk excludes the test-to-CLI edge
only for the converter or its guarded-helper seed. The graph and the
shared CLI-to-converter edge stay available to all callers. Independent
module paths and changed-test precedence retain their separate checks.

### Unchanged brace escape assertions

The additive pytest registration proof can exclude the candidate's own
test-module seed when both revisions prove the direct brace escape test.
The proof checks the closed collection context, explicit source imports,
and the graph's resolved call to the unchanged helper. It verifies the
literal initializer and its standard `re.compile` binding, the exact
helper body, and an unshadowed `enumerate`. For each audited literal, the
verified split supplies the text surrounding the named escape and the
captured escape itself. Doubling braces in the even-indexed text yields
the exact expected string. The analysis models the four split results from
source and never compiles a captured regex. [Python regex splitting](https://docs.python.org/3.12/library/re.html#re.split)

The test-module filter leaves the call edge, other seeds, and direct test
changes eligible. Missing imports, setup overrides, extra calls, and
unsupported regexes or parameter rows keep the fallback. A captured
relative file path still requires a verified runtime working directory
before analysis can substitute snapshot text for a builtin `open` read.
[Python file opening](https://docs.python.org/3.12/library/functions.html#open)

### Offline tokenizer roundtrip audit

The dedicated replay freezes the runner audit separately from the v6
snapshots. It verifies the audit bytes and the complete brace escape
report, then attaches the audit to the offline output. The live analyzer
receives the same Python snapshots and preserves both resolved
`test_roundtrip_tokenize` paths. A tree listing shows which regular file
exists at a repository-relative path. It cannot bind a relative `open`
to the test process's current directory. A runner-specific proof would
also need the actual checkout, effective test command and setup, and text
encoding. [Pinned source and runner audit](REAL_EVALUATION_V6.md#roundtrip-runner-audit)

### Offline dotenv file and stream audit

The loading-flag case has separate test registration and production
contributions. Its offline audit pins the complete predecessor and
replays a diagnostic pair with the base test module on both sides. This
isolates the production edit in a copy of the snapshots. The diagnostic
can identify whether the current selector has an independent path. It
provides no runtime assurance about the package or pytest collection.
The replay preserves the original candidate records and the analyzer
receives its original inputs. [Dotenv file and stream audit](REAL_EVALUATION_V6.md#dotenv-explicit-file-and-stream-audit)

## Interfaces and UI

`GET /health`, `GET /ready`, `GET /api/config`, `GET /api/demo`, `GET /api/demo/snapshots`, `POST /api/analyze` and
`POST /api/github/pr` are implemented. OpenAPI is at `/docs`. All report-producing
interfaces (including the CLI) emit schema 2.1 when the graph contains fixture
injection edges and schema 2.0 otherwise.

React Flow displays dependency arrows, search, module filtering, selection and
evidence highlighting using exact edge IDs. The dashboard uses real API results,
including the explicitly loaded demo. Successful requests open Tests and collapse
input behind New analysis. Light and dark workspaces share semantic CSS tokens and local
system fonts. The shell, input, report context, Tests, Map and evidence inspector are
separate React components. API request schemas are shared by both report versions. Focus moves
after React commits a destination. Selection and expanded evidence persist when
switching review views; mobile/tablet evidence replaces the primary pane.
Metrics include module nodes where labeled. Search filters the visible graph only;
it does not recompute recommendations. The snapshot picker sends an analysis request. A separate saved-report picker reads exported report JSON in the browser.

`theme.ts` follows the OS color scheme until an explicit preference is chosen. The
`codeimpact.theme` local-storage value contains only `light` or `dark`; storage errors
fall back to in-memory state. A small HTML bootstrap applies appearance before React
paints, and storage events synchronize open tabs. Layout-time subscription followed
by a fresh preference read closes the startup gap where another tab could change
storage before the listener was attached. An explicit in-memory choice remains
independent of listener setup, so unavailable storage does not reset it.
Theme changes affect CSS and React
Flow color mode, not report objects, selected IDs or exports. No report/source storage
is added. Reduced-motion CSS disables transitions; compact layouts use larger touch
targets. Focus tracking retains an active inspector when a desktop viewport becomes
compact, including engines that blur a newly hidden element before a media-query event.
Resize events also cover WebKit's coalesced breakpoint notifications; an inspector
that remains visible keeps focus on its current control.

The API client categorizes access, input, rate-limit, network and response failures while
preserving server messages. Retry holds the submitted PR URL or parsed snapshot in
memory and resends it only on user action; successful loads clear the retry snapshot.
Invalid JSON, unavailable API and unreadable responses have explicit recovery routes.
Loading announces the operation, with no invented completion estimate. Snapshot
limits, request/report schemas and the analyzer remain unchanged. The pilot adds
service-level admission and worker budgets described below.

Test review controls live in the application shell, so query/category/sort survive
view changes. Pure presentation helpers filter a new array and use locale-independent
code-point ordering with full-symbol tie breakers. Default analysis order, original
row ranks, scores and the exported report remain unchanged. Unknown explanation
strings get an explicit Other category. Hidden selections retain their inspector.
New analyses reset both test and map controls.

Analysis diagnostics are also presentation-only. `diagnostics.ts` classifies an
allowlist of exact producer formats, confirming file/symbol associations against
report nodes or source files. Unsupported or ambiguous text stays General /
unclassified; skipped-source summaries remain report-wide. Occurrence indices keep
duplicate strings distinct, category/file ordering is deterministic, and original
order is retained within groups. Literal case-insensitive search examines complete
messages before filtering or paging. `AnalysisDiagnostics` preserves controls and
expansion across view changes and resets them for each analysis request. Large
groups have explicit 50-note pages; no raw text is truncated. No inferred severity,
revision, source link or grouping metadata enters the schema or JSON export. See
[supported formats and count semantics](FRONTEND_MILESTONE8B.md).

Focused maps use the recommendation's exact `evidence_path` and `evidence_edges`,
including module nodes regardless of the overview toggle. No edges are synthesized.
Focus stays pinned while inspecting a dependency. Wider screens lay paths left to
right; narrow screens stack them. A symbol picker frames individual steps, while
Fit view frames all visible measured cards. Reset clears graph controls and fits the
overview. Measured node bounds and a saved viewport remain presentation state;
neither enters report data. The overview layout algorithm is unchanged. Large
reports retain all rows/nodes; no virtualization or layout dependency was added.
Symbol jumps, initial framing and fitting share the measured-node scheduling path;
an explicit jump takes priority over initial framing. Empty filtered maps offer a
reset that clears search and includes module nodes without changing the report.

The Changes view groups added/modified/removed symbols by file. Open changed code
from a recommendation preserves the selected test's explanation and opens the last
node in its path. Selecting another change directly shows that symbol's own details.
Before/after panes use inclusive source ranges, including the first decorator's `@`
and multiline parentheses. Module ranges use Python physical newlines (LF, CRLF, CR),
not Unicode separators embedded in string literals. Existing node `line` still points
to the definition; changed-code ranges may begin earlier at its decorators.

A display-only lexical scanner colors keywords, numbers, comments and quoted strings
in the already-bounded preview. Token spans remain React text children; concatenated
source content is unchanged. This is approximate coloring, not Python parsing or
validation. Source is never HTML or executable code. Each
pane displays at most 120 lines, 12,000 UTF-16 source code units including rendered
newlines, and 500 code units of source per line (excluding its newline). Generated
line numbers and truncation labels are outside that source-character budget.
Any omitted lines/characters have a visible truncation notice. Scrolling supports
keyboard access; phones stack source panes and use a separate evidence view with
Back/Escape navigation. Tablets also use a separate evidence pane. Previews may omit
the changed statement in a large module; select the individual definition where
available or export the full source. There is no inline line-diff or rename matching.

## Report 2.0 and 2.1 contracts

Report 2.0 defines typed evidence and full changed-file source. Report 2.1 adds
the `fixture` edge kind and the `Resolved fixture dependency` recommendation
reason. Both versions use the same fields and input contracts. The API response
models/OpenAPI, CLI JSON, TypeScript types and browser exports support both
versions. The dashboard rejects other response versions with a restart message.
The saved-report picker accepts schema 2.0 and 2.1. For earlier versions, re-analyze the original snapshots to obtain revision-specific evidence. The package/API release number is independent of the report schema.

| Field | Contract |
| --- | --- |
| `schema_version` | `"2.1"` with fixture edges, otherwise `"2.0"` |
| `changed`, `removed`, `impacted`, `nodes` | Existing IDs/order/meaning retained; union nodes prefer after metadata |
| `changes[]` | One entry per changed ID: `symbol`, `path`, `status` (`added`, `modified`, `removed`), nullable `before`/`after` inclusive `{line, end_line}` |
| `source_files[]` | Sorted changed file paths only; each `before`/`after` is null for absent file, otherwise `{text, parse_status}` with complete original text and `parsed`/`unparseable` |
| `edges[]` | Sorted by `(source, target, kind)`; stable `id`, `source`, `target`, `kind`, `revision` (`before`, `after`, `both`) and separate `before`/`after` evidence arrays |
| Edge evidence | Each item has `text`, `location` and `target_location`; locations contain `path`, `line`, `end_line`, from that revision. An absent revision has an empty array. This replaces 1.0's single `evidence` string. |
| `recommendations[].evidence_edges` | Ordered edge IDs, exactly one per consecutive pair in the retained `evidence_path`; empty for a changed test itself |
| `recommendations[].path_revision` | `before`, `after`, `both`, or `mixed` for the entire shown typed path |

Edge IDs are SHA-256 of Python `json.dumps((source, target, kind), ensure_ascii=True)`
encoded as UTF-8 (default comma/colon spacing). They are deterministic across input
ordering and line movement. Evidence arrays sort by start line, end line, then text.
Both locations are inclusive, one-based lines. Empty modules retain the existing
synthetic line-1 node/range; the UI displays "Empty file" with no fictitious code line.
A null symbol range means not indexed in that revision; if its file is unparseable,
the UI reports unavailable definitions and shows bounded raw file text. That must
not be confused with a file's null (absent) source entry or empty text.

Exports now contain source code, explicitly disclosed beside the export button.
The report stores complete changed files once per revision, shared by all symbol
ranges. This adds at most the existing two snapshots' 4,000,000 raw UTF-8 source bytes
in aggregate, before JSON escaping/metadata. No source fetches occur while selecting
code, and no current branch content is substituted. PR before means merge base;
after means pinned head. Upload/demo/local-Git source comes from the exact request
already analyzed. Network and snapshot ingestion limits below are unchanged.

### Opening an exported report

The browser checks the file size before reading or parsing JSON. The 96 MiB ceiling
allows room above the worker’s 32 MiB compact-output budget for JSON indentation,
graph edges and both revisions of evidence. Captured source is limited to 200,000
UTF-8 bytes per file and 2,000,000 per revision. These bounds apply locally and do
not change the API’s snapshot-upload limit.

`web/src/saved-report.ts` validates the JSON fields and indexes symbols, changes,
source files and typed edges. It checks identities and endpoints, changed/removed
membership, counts, the direction and length of each recommended path, its reason
and the intersection of its edges’ revisions. A changed-test path derives its
revision from the change record. Source ranges must be inclusive, one-based and
within the captured revision when present. For uncaptured files, module-target evidence supplies revision-specific bounds
where available. After-side node metadata also records the module extent. If
before-side bounds are absent, only the snapshot size limit bounds those lines.
Validation establishes internal consistency. The file cannot authenticate the author
or reconstruct omitted source. A GitHub link must match the recorded public repository
and PR number exactly. Displayed source, evidence and filenames are text.

Successful validation starts a new workspace session. The file origin and filename
are display state, separate from the report. The existing SHA-256 Review plan key
uses the serialized report with only `stats.elapsed_ms` omitted. Restoration requires
the same browser storage origin and an available fingerprint and saved plan. Re-export preserves
the captured fields and their order. A rejected file leaves the active session,
selection and plan mounted. Opening a file uses browser file APIs and has no
dependency on the service configuration request at page startup.

## Authored correctness corpus

`corpus/cases/*.json` contains complete base/head source strings and independently
authored dependency labels. `corpus.py` validates bounded inputs, disjoint complete
head-test classifications and explicit discrepancy annotations. Its AST discovery
check is separate from analyzer recommendation generation; neither executes source.

`python -m codeimpact.evaluate` invokes the existing analyzer, validates typed paths
and revision evidence, compares selections to labels, and emits readable results
plus a separate evaluation schema **1.0**. The historical authored replay embeds
report **2.0**. The `--fixtures` and `--runtime-imports` successors also use
report **2.1** for cases with fixture edges. The latest gate verifies both
predecessor report digests and the current result. Embedded reports omit only
elapsed timing. JSON is deterministic; cases
are sorted and no timestamps are added. Known limitations remain in overall totals
as well as their own group. Exact FP/FN and unclassified-selection baselines fail
on any change, including an improvement requiring reviewed annotations.

Precision/recall use labeled case/test pairs only; all counts and denominators are
reported, with null for zero denominators. The measurement is agreement with
authored dependency labels, not production accuracy or runtime failure prediction.
Re-indexed evidence checks establish structural consistency, not independent proof
of Python semantics. See [the corpus guide](CORPUS.md) for limits, schema, all 25
cases, observed mistakes and the workflow for adding a case. The corpus milestone
left the analyzer unchanged; the later local-import milestone extends resolution
within the bounds above. The fixture milestone adds a typed edge while reusing
the existing resolved-path scoring, stable ID rules, and snapshot input contract.

## Real-repository evaluation v1

`real_evaluate.py` is an offline wrapper around the unchanged authored loader and
evaluator. `corpus/real` is a separate dataset: six real changes across three
public repositories, exact first-parent/head pairs, complete supported Python
snapshots, source hashes, full tree inventories and original license text. The
optional `scripts/capture_real.py` uses the existing bounded GitHub reader; neither
capture nor evaluation checks out or executes the upstream repositories.

Before invoking the analyzer, the wrapper validates selection identity and pins,
parent linkage, source path completeness, SHA-1 blob sizes/hashes, SHA-256 source
hashes, license bytes and frozen label hashes. It reconstructs recursive Git tree
hashes to detect incomplete inventories. Metadata has separate 4 MB per-file and
20 MB total bounds; source/case limits are unchanged. Recorded commit metadata is
an HTTPS capture attestation, not raw commit/signature authentication. The protocol
states this trust boundary explicitly.

`make evaluate-real` emits a **separate dataset wrapper schema 1.0**, identified by
`dataset_schema_version`. It embeds unchanged evaluation schema 1.0 and analyzer
report 2.0. It adds a dataset digest, coverage/provenance summaries, review status,
selected IDs/counts, total unclassified tests (including unselected ones), selected
unclassified counts and explanation categories, per case/repository/overall.
Existing `validate_report` checks every typed recommendation path and its revision
evidence. Only embedded `stats.elapsed_ms` is removed for determinism.

All current labels are agent drafted, frozen before analysis and awaiting human
review. FP/FN/unknown-selection baselines were added after the first run, without
changing those labels or source. Reviewed status requires a reviewer and review
reference; fields alone do not certify independent review. The source-only review
generator does not invoke the analyzer. See [the protocol](../corpus/real/README.md)
and [observed results](REAL_EVALUATION.md). The initial evaluation milestone did not change the analyzer. The subsequent
selection refinement uses these cases as regression inputs, preserves frozen source
and labels, and deliberately updates discrepancy annotations. Scoring, app report
contract, GitHub PR ingestion and dashboard design remain unchanged; historical
results are retained in `corpus/selection-baseline-v1.json`.

## Fresh-repository evaluation v2

`fresh_evaluate.py` reuses `evaluate_real` and its typed evidence checks. The original
`frozen-inputs.json` pins the six engine/ingestion files at `bef99db`, selection,
snapshots, labels and source-only review pack. `first-run.json` retains the initial
selections, classifications, uncertainty, explanation counts and analysis hashes.
Those original receipts and all original case annotations remain unchanged.

The partial milestone added `baselines/module-partial-v1.json` with its seven-file
engine receipt, measurements and discrepancy annotations. It remains byte-identical.
The argument-guard milestone added `baselines/argument-guards-v1.json`, pinning eight
engine files, the previous baseline's file hash and the unchanged original
receipts/cases. Only category, limitations and discrepancy maps may be overlaid in
memory. `dataset_sha256` still identifies the original dataset; the active baseline
hash identifies the overlay, and the nested evaluation hash identifies evaluated
cases. No expected results are generated or accepted automatically.

The mapping milestone adds `baselines/mapping-fallback-v1.json`, pinning nine engine
files and the argument baseline's file hash. The gate validates both links in the
mapping → argument → partial receipt chain; all three historical measurements remain
intact. The mapping milestone’s fresh extension is **4.0** (historical). Its `previous_baseline`,
`previous_baseline_sha256` and `previous_summary` identify the argument baseline.
New `partial_baseline`, `partial_baseline_sha256` and `partial_summary` fields preserve
the earlier summary alongside `original_summary` and current results.
`first_measurement_matches` stays honestly
false; `current_measurement_matches` must be true. Historical analyzers are retained
as recorded measurements, not claimed to be rerun by the current command.
Invalid inputs/evidence, modified current engine bytes or rewritten historical
receipts exit 2; measured drift exits 1; a matching imperfect baseline exits 0.
Dataset wrapper 1.0, evaluation 1.0 and analysis 2.0 remain unchanged. V1 output is
identical. Metadata retains its 4 MB per-file / 20 MB total bounds, including
all three versioned baseline files. Writes remain atomic and cannot target the dataset. Only
existing elapsed timing is excluded from comparisons.

The workflow now runs all four offline evaluation commands against pinned data. Historical dataset
bytes, authored/v1 stable reports and all three prior v2 measurements have preservation tests.
Hashes establish recorded integrity, not independent review or authenticated authorship.
V2 remains development/regression data. See [v2 results](REAL_EVALUATION_V2.md).

### Bounded mapping fallback

`mapping_protocols.py` filters only aggregate module/import fallback for a narrow
shape: an existing class's item-method body changes, possibly with other existing
method bodies in that class/module. AST comparison requires unchanged definitions,
signatures, decorators and module/class initialization text. Deleted/added methods,
mixed initialization edits, duplicate definitions and unmodeled special-method edits
decline the filter. Unchanged initialization is also checked: unknown calls,
annotations with calls, decorators and implicit container operations retain fallback.
Bounded exceptions cover plain `object()`, literal stdlib `collections.namedtuple`,
builtin method decorators and stdlib `functools.total_ordering` on a class without
bases or metaclass keywords. Rebound or snapshot-local stdlib names decline these checks.

The query considers both revisions and follows source references with receiver
context. Subscripts, deletion, mapping methods, iteration, membership and selected
builtin protocols can reach the relevant source methods. It reuses the existing
reference index and receiver checks without changing ordinary call resolution.
Single inheritance, simple aliases/factory returns, private lexical storage and
unmodified `collections.abc` mapping generic aliases supply the bounded receiver
information needed by the pinned FIFO/LRU/RR controls. Compatible eager `collections`
imports are recognized only inside this query; ambiguous, shadowed or mutated bindings
do not justify exclusion. Python's [container protocol](https://docs.python.org/3/reference/datamodel.html#emulating-container-types)
and [mapping ABC documentation](https://docs.python.org/3/library/collections.abc.html#collections.abc.MutableMapping)
describe the underlying operations; this is a limited static model, not Python execution.

Unknown receivers, inherited shared test definitions, custom hooks/metaclasses,
class-stored callables, reflective writes, nested callbacks and unsupported receiver
flow retain fallback. Depth/visit limits and recursion exhaustion also retain it.
The descriptor change remains outside this scope. No source repository is imported,
executed or installed, and no runtime failure or safe omission is inferred.

This query neither synthesizes protocol call edges nor changes graph IDs, direction,
scoring, deleted-symbol handling or source/revision evidence. Surviving paths remain
explicitly conservative. The LFU case loses 11 false positives; all retained
recommendations keep their scores, distances, reason categories and revision presence.
Twenty-two now use existing import paths after unrelated class paths are filtered;
each path remains valid. The five other v2 analyses are identical to the argument
baseline. See [source-only review notes](MAPPING_FALLBACK_REVIEW.md) for limits and status.

## Fresh-repository evaluation v3

`holdout_evaluate.py` adds a separate **1.0** wrapper around the existing real-source
evaluator. It validates a pre-analysis freeze of 31 input files, nine engine files
and a preservation receipt for all 72 historical corpus files. The first measurement
retains selected IDs, classifications, counts and stable analysis hashes. A separate
annotation overlay records the first mistakes without rewriting frozen cases or labels.
Replay rejects drift and validates typed evidence through the existing evaluator;
the original dataset/evaluation schemas and analyzer report 2.0 stay unchanged.
Per-file metadata limits and a combined 20 MB budget cover the added receipts.

A source-only head audit inventories test-shaped functions outside filename or
compound-statement discovery and reports unparseable files. It is not runtime test
collection. Outside-discovery definitions remain separate from metric denominators;
zero discovered tests yields undefined precision/recall. The dashboard derives its
empty-state wording from nonremoved test nodes; no report schema change is needed.
`scripts/prepare_pilot.py` exports two validated snapshot requests as JSON data,
refusing to replace an existing output directory. Human pilot status is deferred,
not inferred from browser tests. See [v3 results](REAL_EVALUATION_V3.md).

### Milestone 7 discovery replay

The original v3 audit is replayed under `test-files-v1`; current analysis uses
`test-files-v2`. Frozen cases load with their historical label policy, then each
evaluated case must validate complete current labels before analysis. A separate
30-definition source-only draft extends Ordered Set; an extension cannot rewrite
an original label. Exact source ranges, inventory, input hashes and draft status
are validated. The original outside-discovery inventory remains in the current
report alongside the expanded inventory.

The v2 `test-discovery-v1` receipt preserves the full mapping measurement while
pinning the current engine. The fresh wrapper is **5.0**; mapping, argument,
partial and original summaries are separate. V3’s new `test-discovery-v1` receipt
pins the expanded measurement, original freeze/baseline and new labels. The
holdout wrapper is **2.0**, with `original_summary`, `original_discovery`, policy,
label receipt and current match status. Make targets write new
`real-v2-discovery-v1-evaluation.json` / `real-v3-discovery-v1-evaluation.json`
files. Original outputs and corpus/benchmark receipts are retained.
Application/export 2.0, dataset 1.0 and evaluation 1.0 contracts are unchanged.
The dashboard explains scope from existing node data; its outside-scope count
only counts indexed test-shaped ordinary functions, not invisible definitions.
See [TEST_DISCOVERY.md](TEST_DISCOVERY.md) for current results and exclusions.

## Bounded execution and local pilot service

`execution.py` launches the trusted `codeimpact.worker` module with a fresh Python
process per analysis. JSON crosses stdin/stdout; no pickle, shell or upstream
execution is involved. Isolated Python mode ignores environment import overrides.
Only PATH/LANG are inherited; access keys and GitHub credentials remain in the
parent. The worker applies CPU/core-file limits before decoding source and importing
the engine. Linux also applies an address-space cap; the parent watches RSS on both
macOS and Linux. These are resource controls, not a filesystem/network sandbox.

The worker invokes the unchanged analyzer and returns the same typed report.
Internal node fingerprints are included only in IPC for reconstruction; public
serialization continues to exclude them. Stable IDs, edge direction, deterministic
ordering, scores, before/head paths and deleted-symbol handling are unchanged.
Wall time, CPU time and memory live in a separate execution result, not report 2.0.
`stats.elapsed_ms` still measures analysis alone. The CLI/evaluators continue to call
the engine directly; service worker limits do not change their historical baselines.

The parent bounds reply reads, converts resource/worker errors to source-free
messages, and terminates/reaps children on failure or cancellation. Cleanup drains
the killed child's pipe before waiting so a full stdout buffer cannot deadlock
reaping. Cancellation during process creation still acquires and reaps the child.
Each subsequent request gets a clean worker. There is no queue or persistent job.

`service.py` authorizes submitted-code endpoints using a constant-time bearer-key
comparison, then applies a process-local token bucket and nonblocking admission
before buffering the body. Disconnect detection cancels in-flight ingestion or
analysis. Defaults: two analyses, 30 requests/minute, 6 MB body, 10-second upload,
90-second response, 20-second worker wall time, 15-second CPU time, 256 MiB sampled
RSS, Linux 1 GiB virtual address space, and 32 MiB worker output. See
[deployment details and platform limitations](DEPLOYMENT.md).

`serve.py` requires a key and existing frontend build and binds to loopback by
default. One API process serves static assets and API routes together. Startup
probes a real worker before `/ready` reports ready. `/api/config` exposes only the
access requirement. The dashboard stores its password field in React memory,
adds the bearer header only for user submissions, and clears it on reload or user
action. The demo remains public. Request logs omit source, credentials and URLs;
API responses are marked no-store. There is no server-side source/report storage.
Measured performance is recorded separately in [PERFORMANCE.md](PERFORMANCE.md).

## Public GitHub ingestion

`github.py` owns URL validation, provider models, immutable-object reads and network
bounds. It returns validated `AnalysisRequest` snapshots, source metadata and input
warnings. `api.py` owns the HTTP client and optional server credential, invokes this
reader, and runs the shared analyzer in a bounded disposable process. The frontend only posts
`{"url":"https://github.com/owner/repo/pull/number"}` and renders the returned report.

Only exact HTTPS github.com PR URLs are accepted: no credentials, ports, queries,
fragments, suffixes or alternative hosts. Requests go to fixed `https://api.github.com`
paths constructed from validated repository names and full 40-character SHAs. Provider
download URLs are never followed; redirects fail with an instruction to use the
current PR URL. Both base and head repositories must be public, even with a token.

The reader fetches PR metadata once and pins target base and head SHAs. It requests
the comparison of those SHAs, using `head-owner:head-sha` for fork support, and uses
only its merge-base metadata. The comparison's paginated commits and limited diff
files are **not** input to the graph. Instead, each pinned commit's complete recursive
tree supplies all ordinary `.py` blobs in scope, including unchanged tests/callers.
Truncated listings fail rather than produce a partial report. There is no pagination
fallback or archive extraction. Renames remain removal plus addition.

Commit/tree identities are checked. Blob base64 is decoded strictly; the content's
Git object hash and sizes must match the requested object and tree entry. UTF-8 is
required. Blobs are deduplicated by SHA within one import, not cached across requests.
Downloaded Python stays in memory as strings and is only parsed as data. Symlinks,
submodules and Python files under `.venv`, `venv`, `node_modules`, `vendor` and `.git`
are skipped with counts and example paths in warnings. Thus "complete" means all
regular Python source in this explicitly supported scope, not all repository content.

| Bound | Limit |
| --- | --- |
| Incoming HTTP body | Existing 6,000,000 bytes |
| Python source per revision | Existing 300 files, 200,000 bytes/file, 2,000,000 total bytes |
| Entries in each recursive tree | 20,000, counting all file types and directories |
| Decoded response body | 4,000,000 bytes; blob JSON 400,000 bytes |
| Total decoded response bytes per import | 20,000,000 bytes |
| Requests per import | 650 maximum, no automatic retries |
| Concurrent upstream requests per import | 4 maximum |
| HTTP timeouts | 5 seconds connecting, 10 seconds read/write/pool inactivity |
| Whole network import deadline | 60 seconds, including queued blob requests |

Pending blob downloads are cancelled and awaited when one fails. Bounds are per
import; service-wide admission and worker budgets are separate controls above. The 60-second
deadline covers ingestion, not analyzer CPU time. Timings in report stats continue to
measure analysis, excluding network retrieval. Live hosting still needs verification
of the actual host, TLS/secrets and resource configuration.

The PR response is an additive `GitHubPRReport`: schema 2.0 or 2.1 report fields
plus a required `source` object (`kind`, repository/head repository, PR number/URL,
title, `base_sha`, `head_sha`, `merge_base_sha`, `analyzer_version`). Demo and upload
responses use the same 2.0 core without GitHub provenance. `base_sha` records the
target revision; the actual before input is `merge_base_sha`. A new submission may
observe a new head; an in-flight
analysis never switches to branch names. Export preserves all this metadata.

Errors contain `detail: {code, message, retryable}`. Invalid URLs, unsupported/large
input, private repositories and incomplete trees return 422; missing PRs/revisions
404; rate limits 429; upstream/network failures 502/503; timeouts 504. The existing
body boundary returns 413 with a structured detail. Error messages do not
echo upstream bodies, credential-bearing URLs or validation input. Optional
`CODEIMPACT_GITHUB_TOKEN` is read only on the server and sent as a GitHub API header.
The pilot access-key field is separate from GitHub credentials. No GitHub auth UI,
secret persistence or automatic token discovery is implemented.

The form disables duplicate submissions, announces loading, clears stale results on
failure and offers retry of the same PR. Revisions expand without changing the graph;
keyboard submission, mobile wrapping, JSON export and recovery have browser coverage.
Browser tests use a test-only API dependency override for GitHub transport; the real
reader, validation, analyzer and serialization still run. Development uses live GitHub.

No database, queue or GitHub credential is required. The pilot launcher requires
its own access key. A future job layer can wrap ingestion and analysis without
altering either module's data contracts. Durable jobs, individual accounts and live
hosting remain separate future work. Any cross-request cache
must include repository, pinned analyzed revisions, analyzer version and settings.

Provider references: [PR metadata](https://docs.github.com/en/rest/pulls/pulls#get-a-pull-request),
[comparison and merge base](https://docs.github.com/en/rest/commits/commits#compare-two-commits),
[recursive trees and truncation](https://docs.github.com/en/rest/git/trees#get-a-tree),
[Git blobs](https://docs.github.com/en/rest/git/blobs#get-a-blob),
[HTTPX timeouts](https://www.python-httpx.org/advanced/timeouts/).

References: [Python AST](https://docs.python.org/3/library/ast.html),
[FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/),
[React Flow](https://reactflow.dev/learn), [Vite](https://vite.dev/guide/).

## Milestone 9A: literal-raising local callbacks

`MappingReferences.closed_callbacks` replaces the blanket nested-definition veto
only for direct synchronous locals with a sole literal builtin-exception raise.
Whole-module bounded shadowing checks cover assignments, parameters, imports,
exception handlers and match bindings. Callback uses must be unrebound direct
arguments to a plain source constructor with literal/qualifying-callback arguments.
Aliases, escapes, function mutation, decorators, annotations, defaults, effectful
bodies and unknown arguments decline. Existing mapping receiver, initializer,
inheritance, before/head and query-budget checks still apply. There are no new
edges, scoring changes, discovery changes or API fields.

The fresh evaluator advances to wrapper 6.0 and the holdout evaluator to 3.0,
writing new `real-v2-lfu-callback-v1-evaluation.json` and
`real-v3-lfu-callback-v1-evaluation.json` outputs. New receipts link the preserved
`test-discovery-v1` predecessors. V3 is an engine-only replay with identical complete
measurements. Metadata/source limits and historical integrity checks remain.
[LFU_CALLBACK_REVIEW.md](LFU_CALLBACK_REVIEW.md) records the proof and exclusions.

## Bounded ordinary descriptor binding

For a decorated getter-body edit, a test can depend on the getter during
fixture setup even when its assertion only renders the fixture. After normal
selection, `descriptor_fixtures.py` considers direct `repr(parameter)` calls
whose same-module fixture references the getter's source class. It can restore
an existing two-hop module/import path when setup, construction, rendering or
decorator binding is ambiguous. It checks each revision's index separately
and uses the ordinary graph for evidence and scoring. A descriptor replacement
at class definition time also has an eager module dependency of its own.
[Classify-imports audit and limits](REAL_EVALUATION_V8.md#classify-imports-cached-descriptor-audit)

When the complete module AST change moves only an existing descriptor
`__call__` receiver into the positional-only list, `descriptor_binding.py`
can inspect a narrow zero-argument ordinary descriptor invocation. The source
query follows eager package initialization, decorator factories, constructor and
receiver aliases, and a binding that returns a separate callable. The query must
complete in both revisions, within 12,000 steps and 24 levels. Unknown effects,
custom hooks, escaped values and classmethod dispatch retain the path.
Only this test's aggregate contribution is excluded. Graph construction, active
and resolved propagation, ranking, source and revision evidence retain their
existing contracts. [Proof and exact measurement](DESCRIPTOR_REFINEMENT_REVIEW.md)

Fresh v2 wrapper 7.0 and v3 wrapper 4.0 write separate `descriptor-binding-v1`
reports and verify their predecessor chains. Analyzer/API schema 2.0 and
evaluation schema 1.0 continue to apply.

## Literal dispatch and aggregate fallback

`DispatchFallback` uses the existing plain-body-change checks, re-export resolver
and argument binder. A named dispatcher with a literal guard and terminal return
may exclude a test's aggregate contribution when both snapshots select an
unchanged source module and the alternate branch reaches the edited function.
Eager effects and reachable calls in the selected module are audited. Unknown
bindings, external module escape, mutable guards and unsupported control flow
decline. For unittest methods, a direct standard `TestCase` subclass must
define only distinct undecorated test methods and passive class statements.
Other class members keep fallback because construction, execution and cleanup
can invoke code outside the test body. Other aggregate seeds and all
active/resolved evidence follow their existing traversals. The capture boundary
and budgets are described in the
[Slugify review](SLUGIFY_FALLBACK_REVIEW.md).

## Guarded variadic method fallback

`variadic_fallback.py` handles an existing instance method whose only edit
is in its body. An unchanged method on the same class must call it inside an
empty-varargs branch. The module comparison can commute the two recognized
standard-library imports when adjacent and unshadowed. Other initialization
changes retain their contribution.

The proof reuses the source binding query to trace a direct unittest method,
its optional `setUp`, the instance constructor and bound forwarding into
the guarded method. It checks the remaining helpers and callbacks. Both
revisions must demonstrate a nonempty call, avoid the edited body and agree
on source-module and callable traces. Unknown expansions, dynamic initialization,
competing bindings, unproved hooks and uncaptured calls keep fallback. Only
the winning module contribution can be dropped. Its surviving alternatives
come from the original graph and the method seed remains independent.
[Timestamp replay and source boundaries](REAL_EVALUATION_V4.md#icecream-timestamp-successor)

## Literal module-data dependencies

`ModuleDataFallback` recognizes full module edits confined to existing literal
sequence-of-row assignments. A bounded source query checks each test's reads,
parameter decorators, defaults, transitive calls and eager initialization.
Each changed module has its own traversal, so production and test parameter data
can supply independent contributions. A changed-data read retains fallback.
Unknown effects, aliases/re-exports, rebinding and other reachable change shapes
decline the proof. The original graph supplies every retained path. The query
uses a 12,000-step and 24-level bound and reads source as AST data.
[Supported initialization and exact boundaries](MODULE_DATA_REVIEW.md)

The query can also prove a direct literal empty-string call returns before
an edited production table is read. The audited source function must begin
with a return of its required parameter under `not parameter`, optionally
followed by a supported short-circuit membership operand. The existing
initialization, collection, and two-revision checks still apply. Other calls
and independent module contributions retain their ordinary evidence.
[Source audit and exact result](EMPTY_STRING_GUARD_REVIEW.md)

One supported parameter comprehension supplies exact rows from a source-owned
literal set of lowercase ASCII strings. The query proves that every collected
value returns unchanged through the matching membership or fixed word-boundary
guard. That result can feed another supported call. The proof also audits peer
test effects, including balanced insertion and removal of an absent literal.
It filters only the proven production-table contribution. [Source proof and scope](UNCOUNTABLE_GUARD_REVIEW.md)

### Guarded export-list reads

`export_list.export_reads` indexes a specific data dependency in each
revision. The supported top-level test takes no arguments or decorators.
After an optional docstring it asserts `hasattr(child, "__all__")` and then
`isinstance(child.__all__, list)`. The resolver checks the complete body,
builtin names and single earlier `from parent import child` binding. The
parent and child must both be captured packages. The child ends in a
unique assignment of a nonempty list of at most 256 distinct public name
strings with earlier bindings. The read is at the attribute expression
in the second assertion. Its typed `module` edge cites the assignment
line in the evidence text. The target location covers the module as
required by the existing report contract.

A three-file layout supports a passive parent, literal child bindings
and a client with inert sibling assertions. For the larger package,
separate AST fingerprints restrict the surrounding production and
test code to the audited contexts. The production check uses sorted
package-relative paths and omits only the final assignment. The test
check uses snapshot paths and omits only the structurally checked
reader. Peer tests, hooks, fixtures, constructors and parent exports
remain in scope. This permits head production with base tests. Unknown
mutations, shadowing or an unrecognized initializer prevent that
revision's edge. The proof assumes ordinary imports and isolated tests
without external patching. It stops at eight candidate bodies per index
and declines parse errors or snapshots above 64 files.

After traversal, only a changed list on the same active child in both
revisions can shorten the unchanged reader's two-hop fallback through
its test module to the parent or child. A one-sided edge stays in the
graph without strengthening the recommendation. Existing calls, direct
edits and unrelated paths retain precedence. The original graph remains
available and only the reader's conservative score uses the extra incoming
dependency. A type check observes the list even when the result stays
true. No claim is made about test failure or calls to exported members.
[Source trace and rankings](../datasets/export-list-v1/README.md)

### Ordered equality on a child package export list

`export_equality.export_reads` extends the guarded export-list index.
It admits a plain, parameterless, undecorated top-level test whose
only statement after an optional docstring is
`assert child.__all__ == ["name", ...]`. The right operand has 1–256
literal strings. Neither calls, expansions, chained operators nor an
assertion message qualify. The complete body rules out function-local
shadowing. The same 64-file and parse checks apply, with a separate
limit of eight candidate comparisons per snapshot.

The resolver checks for a unique earlier absolute import and an
unambiguous test definition. For a standalone comparison it uses the
existing child-package resolver. Where a guarded read already proved
initialization and the complete surrounding collection, that proof can
be reused only for the **same import statement** in this revision.
No other test needs to run. Each equality site and its expected values
are checked separately. Both lists contain exact strings, so comparing
their ordered sequences preserves length, order and multiplicity.
Dynamic operands, an unknown initializer or possible list mutation
leave the ordinary paths in place.

The test-to-module edge cites the attribute location, declaration and
static comparison answer. It describes a read even when both answers
agree. The existing two-revision rule uses the changed ordered export
values to shorten an eligible fallback. A one-sided proof records only
the supported site, and a directly edited assertion keeps its zero-hop
witness. The earlier loop and data-read audit gates use the archived
predecessor. [ULID source trace and replay](../datasets/export-equality-v1/README.md)

### Membership in a package export tuple

With fixture analysis enabled, `export_membership.membership_reads`
checks a separate top-level test shape. The sole assertion after any
docstring must be `assert item in package.__all__`. The test receives one
required argument and has no decorators. The package must resolve through
a unique, earlier, unaliased import. The same-directory conftest must
supply a single direct pytest fixture whose only operation returns
`request.param`. Two literal strings form the parameter tuple. Optional
IDs are also a pair of strings. The scope can be omitted or set to
`session`. Each string is bounded to 64 characters. A unique assignment
binds a nonempty tuple of at most 256 distinct identifier strings.

In a closed three-file snapshot the proof checks every package, fixture
and client statement for the supported passive forms. The larger audited
contexts hash sorted paths and parsed syntax, replacing only the checked
assignment with a placeholder at its original position. This covers the
probe before assignment, both implementation imports, ABC registration,
fixture registration, hooks and peers. The native branch uses the
extension already loaded by the probe under normal import semantics.
The proof assumes ordinary package and pytest behavior without external
patching. It cannot identify or inspect a substituted runtime binary.
Parse errors, more than 64 files or an assertion beyond the first eight
candidate sites decline.

Each revision can contribute an edge at the attribute read. Shortening
the import path requires proof in both revisions, a change in the ordered
tuple and an existing two-hop fallback to the same active package.
The edge uses conservative `module` evidence and cites the assignment
and fixture lines. It describes reading the tuple even when both strings
remain members. Positional indexing, unproved initialization and dynamic
fixture inputs keep their prior evidence. The score formula and the
guarded child-package list rule stay unchanged.
[Multidict proof and replay](../datasets/export-membership-v1/README.md)

### Guarded export membership in a literal loop

`export_loop.loop_reads` checks a plain test method in a top-level
`Test*` class with no inheritance, decorators or custom setup. The
method takes one ordinary receiver. After an optional docstring its
whole body must loop over a tuple of 1–16 exact public name strings of
at most 64 characters. Each iteration asserts `hasattr(package, name)`
and then `name in package.__all__` using the same bindings. The package
must have one earlier unaliased import. Neither the receiver, local
target nor module scope may shadow that binding or builtin `hasattr`.

The final package assignment must bind a literal list of at most 256
distinct identifier strings. For each reached name, the guard requires
a separate earlier binding to an ordinary function or literal, either
local or explicitly imported from a captured sibling. Membership in the
list alone cannot establish that attribute. The passive import proof
checks the initializer and its transitive imports. Simple clients admit
inert statements and sibling named-import callability checks. The larger
audited context uses separate AST fingerprints for package code and
peers, omitting only the checked list assignment and reader method.
Changes to unaudited initialization, setup or mutation paths disable
the proof. The same assumptions about ordinary imports and isolated
tests apply. Snapshots above 64 files or containing parse failures are
excluded. At most eight candidate loops are checked per revision.

The edge starts at the membership expression and includes the first
false answer in the reached count. Later rows cannot influence that
revision. For a fixed sequence, the successful prefix determines all
observable answers. The export-data traversal compares those prefixes
and shortens only an existing two-hop fallback to the same active
package when both revisions prove a read and the prefixes differ.
An unrelated addition, a reorder, or a change hidden behind a prior
failure retains the existing path. One-sided reads remain in the graph.
Direct edits and independent witnesses keep precedence. The edge remains
conservative under the existing score and stable-ID ordering.
[Controlled trace and ranking](../datasets/export-loop-v1/README.md)

## Additive package exports

For a top-level package whose initializer contains only explicit child imports
and a literal `__all__`, an additive edit can isolate its initialization seed.
`AdditiveExports` verifies the child module's existing source, the new functions'
passive headers, and the consumer's collection and explicit member use in both
revisions. The analyzer can then omit that seed's contribution to an unrelated
plain test. Wildcard consumers and unproved dynamic access, initialization, and
test execution retain conservative paths. Each added callable still has its
separate seed, and all retained recommendations use the original graph.
[Source boundary and pinned case](VALIDATOR_EXPORT_REVIEW.md)

## Test parameter tables alongside production body edits

The literal-table audit has a separate mixed-change branch for tests in the
edited table's own module. It can inspect a reachable production module with
one changed, undecorated top-level function body and identical definition
header and surrounding statements. The import-time audit rejects any eager
invocation of that edited function. Each test is still audited separately in
both revisions. The mixed branch requires direct registration of every
changed binding in supported parameter decorators and rejects other table
uses. Only the test-table seed's contribution is filtered.
[Source boundary and pinned titleize case](PARAMETER_TABLE_REVIEW.md)

The mixed-change audit also supports one temporary insertion into an imported
source-owned literal string set. A plain test can add an initially absent string,
run audited assertions in an immediately following `try`, and remove the same
key in `finally`. Both revisions must prove the binding and cleanup. An edited
call, table read, or unproved effect retains the contribution. The graph and
report schema stay the same. [Source audit and successor replay](SET_CLEANUP_REVIEW.md)

## Inline pytest parameter rows

`parameter_rows.py` isolates one added row in one existing top-level
`pytest.mark.parametrize` decorator. The rest of the module must match.
It checks argument names, row arity and each cell in both revisions. The
constructor exception requires a direct standard-library `datetime` module
binding and bounded numeric literal keywords to `timedelta`.

The query reuses the literal-table initialization and source-call audit.
A read of an edited production body or an unproved lifecycle, state mutation
or call retains fallback. Only the owning test module's contribution to an
unrelated sibling can be removed. Changed-test and production paths use their
existing traversals and typed edges.
[Measurement and source trace](REAL_EVALUATION_V4.md#humanize-inline-parameter-row-successor)

## Frozen fresh-repository evaluation v4

The v4 wrapper reuses the real-source tree, provenance, label and typed path
validation. It loads labels under the frozen `test-files-v2` policy and separately
audits mixed-case source test names. The frozen inputs pin discovery, the
source-only review pack and the reference analyzer. Replay verifies the
complete first stable report hash and the declared discrepancy and uncertain
selection IDs. The new wrapper's own metadata is versioned separately from
the unchanged application report. Review decisions are separate source
records and only a future versioned label receipt can change metrics.
[Dataset and review workflow](../corpus/real-v4/README.md)

The `unittest-discovery-v1` successor validates the frozen inventories before
overlaying source labels for exactly the newly discovered head definitions. It
uses the same typed path validation under `test-files-v3` and checks a separate
full report digest and classification receipt. Older gates pin the v2 analysis
policy and verify the recorded source transition for the policy-aware files.
[Replay commands and measurements](REAL_EVALUATION_V4.md)

## Exact-class equality evidence

The equality proof follows a single `==` in a direct assertion of a plain
top-level test. An AST-only audit checks captured imports and class creation,
assignments, ordinary constructor and factory returns, and the direct
method binding. It requires the two proved operands to have the same exact
source class. A supported source decorator factory returns a nested
callable with an unshadowed `functools.wraps` binding. The edge points to
the callable bound to `__eq__` and uses the existing call edge kind.
Subclass dispatch, reflected or unknown operands, mutation, and unsupported
initialization or decorators leave the prior analysis in place.

The analyzer audits each revision independently and adds equality edges
after its existing propagation walks. A direct path to a changed active
callable can select a test or explain an existing fallback. Direct test,
resolved call and fixture paths keep their precedence. Report schemas 2.0
and 2.1, caller-to-dependency direction, and revision evidence are unchanged.
Historical evaluation profiles disable the new proof and check their
original stable reports. The v5 successor enables it explicitly.
[Source trace and exact results](REAL_EVALUATION_V5.md#exact-class-equality-successor)

The factory extension follows an exact class through a one-argument static
helper that rewrites scalar data using a class-owned regular expression.
It checks the search, guarded capture and span operations, builtin bindings,
and returned value in the captured AST. On normal return the constructor
still supplies the operand's class. If the extension exhausts its proof
budget, a bounded replay recovers comparisons supported by the earlier rule.
The offline `exact-equality-v1` replay uses the earlier rule, and
`prerelease-factories-v1` measures the extension on the same pinned cases.
[Factory scope and measurements](REAL_EVALUATION_V5.md#class-preserving-prerelease-factories)

The first-assertion extension accepts a single equality before later
statements if it has a straight-line prefix of supported assignments or
`pass`. The scope audit covers the entire function. An import, annotation,
assignment or other local binding later in the body can make an earlier
read unbound. Only the prefix supplies runtime values for the comparison.
An early exit, conditional assertion, unsupported prefix or ambiguous operand
declines the new proof. It also declines functions containing a yield,
including nested yield syntax. Each revision records the range of the
comparison it proved. Later assertions supply no additional edges. The
factory replay keeps its terminal-assertion policy.
[First assertion trace and measurement](REAL_EVALUATION_V5.md#first-equality-assertion)

### Exact-class less-than evidence

The less-than proof accepts a single `<` as the first direct assertion
after a supported straight-line prefix. Both operands must resolve to the
same exact source class, whose `__lt__` must bind to a supported callable.
The edge points to that first call and cites the comparison's range. Exact
class identity rules out right-subclass priority. The proof stops before
reflected `__gt__` dispatch, which can follow a `NotImplemented` return.
Mixed or unknown classes, missing or ambiguous bindings and chained
comparisons leave the prior analysis in place. The first-assertion replay
uses its original equality-only profile.
[Less-than trace and measurement](REAL_EVALUATION_V5.md#exact-class-less-than-evidence)

### Exact-class inequality evidence

A single `!=` can use the same direct-assertion and operand proof. The
exact source class must have an explicit, supported `__ne__` binding.
The edge records the first invocation and comparison range in each proved
revision. Default delegation to `__eq__` and any dispatch after
`NotImplemented` are outside this proof. The less-than replay retains
its earlier comparison profile.
[Inequality trace and measurement](REAL_EVALUATION_V5.md#exact-class-inequality-evidence)

### Inequality with a builtin dictionary

The direct `!=` assertion proof also accepts a source-defined class on
the left and an exact builtin dictionary on the right. The left class's
explicit, supported `__ne__` has priority because builtin `dict` is
unrelated to the proved source class. The proof recognizes constant-key
dictionary literals and an unshadowed `dict` call with supported explicit
keyword values, either in the straight-line test prefix or inline on the
right. It records the initial method and source range per revision.
Reversed operands, dictionary subclasses, positional constructor inputs,
unpacking and subsequent dispatch are outside this proof.
[Dictionary inequality trace and measurement](REAL_EVALUATION_V5.md#inequality-with-a-builtin-dictionary)

### Less-than with literal pytest parameters

The direct `<` assertion proof accepts one parameter supplied by a
direct `pytest.mark.parametrize` decorator. The binding must come from
an unshadowed `import pytest`. A bounded literal table must give the
parameter the same exact builtin type in every row. The proof accepts
literal tuples, lists or strings. The earlier replay covers tuples
and lists.
The assertion must read the unrebound parameter directly on the right
and a proved source-class instance on the left. The exact builtin is
unrelated to that class, so its reflected method has no subclass priority.
The report records one edge at the test-definition level in each proved
revision. It cites the assertion and the explicit initial `__lt__`
binding. Indirect or stacked parametrization, computed rows, reversed
operands and later dispatch are outside this proof.
[Literal parameter trace and measurement](REAL_EVALUATION_V5.md#less-than-with-literal-pytest-parameters)

### Less-than inside pytest.raises

The literal string parameter proof also accepts one top-level
`with pytest.raises(ValueError):` after a supported straight-line prefix.
It requires the direct pytest import, an unmodified `raises` binding,
and an unshadowed builtin `ValueError`. The body must contain one
bare `<` expression. The existing operand proof establishes the exact
source class on the left and the unrebound literal string parameter on
the right. Evidence cites the comparison and initial `__lt__` binding
in each revision. Exception outcomes and reflected dispatch are outside
the proof.
[Raises comparison trace and measurement](REAL_EVALUATION_V5.md#less-than-inside-pytestraises)

### Greater-than inside pytest.raises

The same context proof supports one bare `>` expression in a top-level
`with pytest.raises(TypeError):` after a supported straight-line prefix.
It checks the direct pytest import and unshadowed builtin exception
binding. The left operand must resolve to an exact source-defined
class and the right operand must be a builtin integer constant.
The exact `int` has no subclass priority, so the proof records the
initial `__gt__` binding and the comparison range for each revision.
Computed operands, booleans, reflected dispatch and the exception
outcome are outside this proof.
[Greater-than trace and measurement](REAL_EVALUATION_V5.md#greater-than-inside-pytestraises)

### Two-argument keyed min and max

A plain top-level test can begin with a direct equality assertion whose
left operand calls a source-owned helper with two positional literals.
The proof audits the whole test scope and the helper's module binding.
The helper returns one
unshadowed builtin `min` or `max` call with both inputs and a single
`key` keyword. A direct builtin `str` conversion of the result is also
supported. A decorated helper must have a source-proved forwarding wrapper.

The key is a source-owned plain function or a classmethod bound to a proved
class. Both normal key returns must establish the same exact source class
with an explicit initial `__lt__` or `__gt__` binding. The graph records
the test-to-helper call and the helper-to-comparison call at their own
source ranges in each revision. Selection requires both hops from a
single revision. A shared helper edge can overlap an ordinary call edge
in another revision. The analyzer checks the complete test-specific proof
before using those combined edges for a recommendation. Existing resolved
evidence keeps precedence, and new
recommendations use the existing score formula with distance two. The
proof ends at the initial ordering call, before any reflected dispatch,
winner selection or warning outcome.
[Source trace and successor replay](REAL_EVALUATION_V5.md#keyed-min-and-max)

The keyed comparison proof also accepts a top-level test with one direct
`pytest.mark.parametrize` decorator from an unshadowed `import pytest`.
A literal comma-separated column list must match the function's required
positional-or-keyword parameters by name. A nonempty literal list or tuple
of rows can provide up to 64 rows and 256 cells. Every row must have the
declared number of columns and every cell must be a string literal.

The two helper operands must directly reference proved columns. The
test's full lexical scope must preserve those bindings, including after
the assertion. The same exact-class proof covers all normal key returns,
so the analyzer records one path for the test definition. It checks the
whole trail in each revision. If ordinary graph edges and a shared helper
could make the path appear proved in an unsupported revision, selection
does not use that trail. The predecessor replay covers parameterless
tests only.
[Literal table trace and successor replay](REAL_EVALUATION_V5.md#keyed-min-and-max-from-literal-pytest-tables)

### Factory equality with literal pytest dictionaries

The same bounded table shape can supply two columns for an equality assertion.
One column contains only string literals. The other contains only dictionary
literals with scalar literal keys and values. The table uses one direct pytest
decorator bound by an unshadowed import, and both parameter names must remain
unrebound across the test.

The left operand is a supported source factory call with the string parameter
and optional literal keyword values, either inline or assigned immediately
before the assertion. The right operand reads the dictionary parameter.
The existing factory proof establishes an exact source class on normal
return. Builtin `dict` has no subclass priority over that class, so the
existing equality resolver records the initial `__eq__` target. Each
revision must establish the whole call at the test-definition level.
[Factory and dictionary trace](REAL_EVALUATION_V5.md#factory-equality-with-literal-pytest-dictionaries)

### Replacement equality with literal pytest keywords

A direct equality assertion can compare a factory result after an instance
method call with another factory result. The bounded table supplies two string
columns and one column of unshadowed builtin `dict` calls with literal keyword
values. The method takes the dictionary through a single keyword expansion.
Each factory must establish the same exact source-owned class.

The supported method reads a fresh builtin dictionary through a proved
receiver method, updates it from its keyword parameter, and returns
`type(self)(**fields)` under a `TypeError` handler. Each dictionary value
must be an initialized field read or the result of a property getter
that directly reads one. The proof checks builtin bindings and verifies
that the fresh keys bind the constructor and cover every update key.
The handler must end in an unconditional raise. The diagnostic message
is outside the successful construction proof.

The analyzer records the initial `__eq__` binding at the assertion, with
one test-definition edge and independently proved source ranges.
[Replacement source trace and evaluation](REAL_EVALUATION_V5.md#replacement-equality-with-literal-pytest-keywords)

### Rich comparison through a changed helper

The first direct `<` or `!=` assertion can reach a helper when both
operands come from literal constructors of the same exact source class.
The proof checks the wrapper's type guard and forwarding call, then
follows the bound operator into the source comparison method. It binds
the constructor arguments and literal defaults, checks the initialized
fields and their tuple projection, and proves the core comparison yields
zero before following the helper invocation. Unknown or unequal fields,
shadowed bindings and unsupported control flow decline the proof.

The evidence uses one edge from the test assertion to the helper, with
the wrapper, operator, and comparison call sites in the evidence text.
Each snapshot must prove its own entire trace. The analyzer adds these
edges after the ordinary graph traversal so the shared wrapper and
comparison method cannot supply another test's argument-dependent proof.
Existing resolved recommendations retain precedence.
[Source trace and evaluation](REAL_EVALUATION_V5.md#rich-comparison-paths-to-the-changed-helper)

A first direct `!=` assertion may also compare the exact source-class
instance with an unshadowed builtin `dict` call whose keyword values are
string, integer or `None` literals. The wrapper must accept the dictionary
and forward it to the bound `__ne__`. The comparison method binds `cls = type(self)`,
then select a proved type branch whose sole statement replaces the input
with `cls(**other)`. The same constructor binder checks the keys, defaults
and initialized fields before comparing the normalized core tuples.
Computed inputs, unpacking at the test site, unknown keys, and ambiguous
conversion branches decline the proof. The evidence text includes the
conversion site with the wrapper and helper calls. Dictionary sites have
a separate proof budget so they cannot displace exact-instance proofs.
[Dictionary conversion trace](REAL_EVALUATION_V5.md#rich-comparison-through-literal-dictionary-conversion)

### Literal namespace callbacks

A top-level pytest test can use one direct literal parameter table to supply
a source-owned callback, an unshadowed `argparse.Namespace` of literal
keywords, and a `contextlib.contextmanager` that only yields its argument.
The test must enter that context and pass the namespace directly to the
callback. The proof checks eager table setup in declaration order. Captured
collection hooks, rebinding, computed cells and unproved context entry
decline this path.

The callback can resolve through an explicit re-export and a proved
forwarding wrapper. It must read the two literal string fields directly,
parse the first through a source classmethod, and compare it with the second.
The comparison method must invoke the same parser on the second string.
The parser proof recognizes a narrow anchored pattern for three decimal
fields, with a supported optional suffix pattern. A class-local template
must be declared before the pattern is compiled. The grammar verifies the
captured pattern text and extracts fields from canonical dotted inputs. All
matching uses analyzer-owned expressions. The constructor and guard proof
requires equal normalized core tuples before recording the helper call.

Each revision proves the path from its own row to the helper. The edge
cites the callback expression, and its text identifies the row, context,
wrapper, conversion and helper invocation. The proof assumes the supported
standard-library bindings, ordinary pytest collection and normal warning
processing. It does not infer behavior from external plugins or warning filters.
[CLI callback trace](REAL_EVALUATION_V5.md#literal-namespace-callbacks-through-the-cli)

### Keyed callbacks in `pytest.warns`

A direct literal pytest table can also supply a source-owned callback, a
tuple of two literal strings, and an empty keyword dictionary to the first
statement inside `with pytest.warns(DeprecationWarning)`. The proof requires
the unshadowed pytest import and builtin warning category. It accepts `match`
with a supported literal pattern and verifies that eager expressions in every
row are within scope. Computed cells, unresolved bindings, and captured
collection hooks decline the proof.

Each qualifying row separately resolves the callback and checks that its
wrapper forwards the expanded arguments. The keyed extrema proof verifies the
builtin `min` or `max` and two exact-class key results. The bounded source
parser verifies normal construction from the actual string inputs. The graph
records the row and callback location on the first call edge and the builtin
comparison location on the second. Selection uses the existing per-revision
keyed path check. Warning emission, message matching, reflected dispatch,
and the result of the comparison are outside this proof.
[Warning callback trace](REAL_EVALUATION_V5.md#keyed-callbacks-in-pytestwarns)


## Fresh-repository evaluation v8

The v8 offline gate compares two frozen analyzer configurations and a simple
one-hop changed-module selection rule. It pins complete source snapshots,
licenses, revisions, engine hashes, test discovery and source-drafted labels.
Each recommendation path is validated before scoring. Case-qualified IDs keep
shared names separate across repositories. Uncertain selected and unselected
tests are reported outside classified precision and recall. The first report
is a strict replay receipt, not an observed runtime test result. Independent
source-label review is pending.
[V8 protocol and measurements](REAL_EVALUATION_V8.md)

The filename-dispatch successor checks each revision's argparse registrations,
literal argv, selected reader and import initialization before removing a single
test-to-module fallback contribution. The graph and ranking formula still
serve every other path. Git-backed analyses can pass an audited subtree hash
to the engine for an excluded eager import. The importer checks the tree,
file modes, content identities and collection configuration first. Snapshot
uploads require visible inert source to establish the same fact. The public
request, export and report schemas keep their existing formats.
[Identify source audit and replay](REAL_EVALUATION_V8.md#identify-filename-only-cli-dispatch)

### Cached-property registration and fixture setup

The registration check compares parsed modules in both revisions. In a flat two-file snapshot it can exclude a production-module seed for an unchanged test whose fresh fixture receiver calls only constant-return peer methods. Both snapshots must already import the standard descriptor, and all class and test declarations must have supported shapes. Independently, an explicit instance getter read in a local fixture can preserve an existing import path for its consumer. The recommendation carries the graph’s conservative module and import witnesses. PyBotB crosses external initialization and transport boundaries and retains its original paths. [Proof boundaries and evidence](PYBOTB_REGISTRATION_REVIEW.md)

### Method calls on fresh receivers

A revision can add a call edge for a top-level zero-argument helper returning
`LocalClass("literal").method()`. The constructor must resolve to the unique
local class. The class has an ordinary initializer storing its string argument
in a public instance field and a separate plain method returning that field
or a string literal. The proof checks the absence of bases, metaclass options,
decorators, replacement construction and instance shadowing. It audits up to
eight flat, parseable source modules for passive declarations and explicit
imports of the owner's functions. Opaque initialization, arbitrary method
bodies and package imports fall outside this proof.

The constructor and method have separate graph edges at the expression.
Selection requires the test-to-helper and helper-to-method calls together in
one revision. An existing resolved witness keeps precedence. A newly resolved
path uses the existing distance and fan-in score. [Evidence, ambiguities and budget results](LITERAL_PARSER_RANKING.md#authored-immediate-receiver-benchmark)


### Local receivers across range loops

`local_receivers.index_local_receivers` checks one revision at a time.
It requires a direct method on an ordinary `unittest.TestCase`, a unique
explicit class import and an existing constructor call binding in that
index. A single local receives a no-argument construction. One to four
nonempty, literal builtin `range` loops follow, with bounds from 0 through
1,000. Each body is a single `assertEqual` on the builtin length of the
same receiver's method result. It accepts a default call and an integer
expectation, or the same positive counter as argument and expectation.
The loop may only store its counter. Reassignment, escapes, ambiguous
bindings, extra effects or unverified lookup leave the fallback available.
The scan stops after 32 candidate loop tests and declines snapshots with
more than eight files or any unparseable file.

The constructor passes a string to one setter, either directly or after
a checked default. The proof validates its writes against method names.
A passive flat pair permits a single field assignment and a literal
string result. For the more complex package, syntax fingerprints cover
the surrounding collection and imports, helpers, property and the two
read-only method bodies paired with their respective environments.
The test body is excluded from the peer fingerprint. The constructor
and setter bodies are also checked structurally. The normalized alphabet
and its length must be stored in the fields used by the audited code.
The default length assertion is checked with bounded integer powers.
This is a limited source proof under normal imports and returns.

A successful proof adds one test-to-method `call` edge with a separate
location for each call site. The analyzer removes only the corresponding
unresolved diagnostics in that revision. The edge is added after the
general traversal to avoid lending evidence to other callers. An active
edited method can strengthen its own test's recommendation. Existing
resolved witnesses and directly edited tests keep precedence. The
constructor and module paths remain in the graph. The distance and fan-in
formula counts the caller once, independent of iteration count. The
original held-out and joined-SQL gates use a byte-identical archive of the
prior entry point. [Revision traces, evidence and limits](../datasets/local-receiver-v1/README.md)

### Imported bound methods

The same revision-local index can resolve an explicit absolute import of
a module variable assigned from a fresh instance's ordinary method.
It checks the class definition, the no-argument construction and the
attribute load in source order. It reuses the constructor, setter,
storage and read-only method checks above. The production module must
match the complete audited initialization or a passive flat module with
just the class, the instance and the capture. The consumer's surrounding
declarations are checked with that consumer removed. The passive variant
has only the unittest import, the direct alias import and one test class.

The attribute load saves the exact function and instance. One later
assignment to that same attribute on the instance or class is harmless
for this stored pair if its value is literal `None` or a plain,
undecorated function read from the known class. The proof excludes only
this assignment from the alias initialization check. The separate local
receiver proof still sees the replacement. An earlier replacement,
opaque right side, alias reassignment, escape or unsupported scope
leaves the dependency unresolved.

A direct zero-argument call inside a length assertion precedes one
nonempty bounded loop. Its assertion passes the positive counter to
the same alias and compares the returned length with that counter.
The checks exclude lexical shadowing, including a counter that would
make the alias a function-wide local. Evidence attaches to the two
invocation ranges. Construction, capture and import are prerequisites.
The analyzer merges one caller-to-method edge per test with separate
before and after evidence. Every existing module and import edge stays
available. Distinct callers contribute to fan-in once each.

The local-receiver replay uses the archived resolver and a copy of the
entry point with just its resolver import redirected. The gate checks
the original entry bytes after reversing that redirect, the archived
resolver bytes and the source-hash transition. The held-out replay
continues to use its own frozen engines. [Source trace and exact ranking](../datasets/bound-alias-v1/README.md)

### Package re-exports of bound methods

`package_methods.index_package_methods` resolves a test's direct zero-argument
call on an imported child package. Each source index must independently
establish the import, the assignment from a sibling module, the earlier
capture of an ordinary method, the receiver construction and the provider
argument. The scope audit checks uniqueness and ordering at each step.
The receiver class has no bases or custom construction. Its initializer
stores the supplied argument in one field distinct from the method.
The provider comes from a source-visible zero-argument construction.

The caller is an undecorated top-level test without fixtures. After an
optional docstring it assigns the call result directly or passes the
call as the only argument to an unshadowed `copy.deepcopy`, then asserts.
The check covers function-wide local bindings. It declines unparsed
snapshots, more than 64 files, and candidates after the first 32 matching
call shapes in stable order. A passive package of six production modules
plus the test module has a structural check for all import statements,
ordinary classes, construction, captures and exports. A same-named
submodule must not replace the imported child on its parent.

The larger package also has eager constant and clock construction,
an abstract provider base, sibling providers and pytest registration.
Separate syntax fingerprints restrict that support to the audited
initializers and collection contexts. In sorted file order each digest
includes the path, a null separator and the AST fingerprint. Production
paths are package-relative. The target method's body is omitted, keeping
its signature, constructor and surrounding declarations. The caller
module is checked structurally. Other test modules keep decorators,
headers, hooks and fixtures, omitting bodies of ordinary top-level
`test_` functions. This permits base tests with head production code.
An unrecognized context keeps fallback. The proof assumes normal imports
and isolated tests, with no outside runtime patches.

The two checks run in the per-revision index and after the ordinary
selection walks. Each successful caller contributes a single `call` edge
at its invocation site. The evidence stops at the method. It cannot
assign that instance's provider to other callers of the same class.
The existing graph, changed-test precedence, fan-in and ranking rules
apply. The archived entry for
the shortuuid bound-alias and original ULID replays is byte-identical
to the previous analyzer. [Source proof and regression results](../datasets/package-method-v1/README.md)

### Module-valued pytest fixtures

`module_fixtures.index_module_fixture_calls` checks a direct zero-argument
method invocation on the single required parameter of an undecorated
top-level test. After its docstring, the test assigns the result or uses
the invocation as the first argument of an `isinstance` assertion.
A function-wide audit rejects rebinding, shadowing and generator bodies.
The local fixture must use an unshadowed `pytest.fixture` with module
scope and two distinct names in a literal parameter list. Both resolve
to unaliased imports from the same child package before registration.
Its sole statement after any docstring must return `request.param`.

In each snapshot the resolver follows **both** saved methods using
`package_methods.capture_method`. The modules construct distinct instances
of the same ordinary class. One provider is constructed without arguments.
The other wraps that earlier provider and stores the exact argument.
Both module attributes must resolve to the same method definition.
An ambiguous row invalidates the proof for that revision. Only the
fixture and member proof is cached within an index. Each invocation
must establish its own test binding and source range.

The structural check covers a closed nine-file layout with passive
initializers. For the larger package the initialization fingerprints
above also cover the sibling constructors and provider inheritance.
Collection fingerprints include the client module, fixture bodies,
test headers, decorators and conftest setup. Ordinary test bodies are
checked at the invocation site. This assumes isolated tests and normal
pytest and import behavior without external plugins or runtime patches.
A different setup, a parse failure, more than 64 files or a fixture
and member pair beyond the first 32 leaves the call unresolved.

The new edge goes from the test to the method at the explicit call.
Returning a module does not invoke a method. Disabling fixtures also
disables this proof. The independent module paths, scoring and report
contract stay intact. The archived package-method replay verifies the
original resolver bytes and restores the entry point's one redirected
import before checking its original digest.
[Both row traces and ranking results](../datasets/module-fixture-v1/README.md)

### Fresh instances returned by local fixtures

`fixture_instances.index_fixture_instances` recognizes a bare, zero-argument
method call as the first operation of a plain top-level test after its
optional docstring. The receiver must be a required parameter. A lexical
scan checks the whole function for rebinding and generator behavior.
The same module must have one earlier, unshadowed function-scoped
`pytest.fixture` whose only operation returns a direct construction of
an explicitly imported class. The decorator may be bare, empty or
specify just `scope="function"`.

The small structural proof accepts two flat modules with a passive
test setup and a plain class. The class uses inherited construction
or an initializer that stores a single local fixture argument in a
distinct public field. That provider must return a constant. The
larger setup uses the separately audited initialization and collection
fingerprints described above. These cover the provider's fixture body,
conftest, peer test headers and package initializers. A second test
parameter is allowed only as the leading request for the dependency
already required by that audited provider. Unknown registrations,
custom lookup or construction, method replacement and opaque setup
leave the call unresolved.

Each revision verifies the receiver and ordinary method independently.
The resolver skips snapshots with parse errors or over 64 files and
checks up to 32 distinct fixture and member pairs per index. Each test
must establish its own call site. The existing fresh-receiver path
adds a `call` edge there, retaining the fixture's constructor edge
and independent fallback paths. Direct edits take precedence. No fixture
request edge or provider call is inferred from this proof. The formula
counts distinct incoming test IDs across both revisions, including a
removed caller with before-only evidence. Both fixture and fresh-method
analysis must be enabled for this indexing rule.

This evidence assumes ordinary pytest delivery and successful setup.
It stops at method entry. The analysis makes no prediction about
mock delegation, return values, exceptions or assertions.
[Source audit](../datasets/ulid-mock-api-v1/README.md) ·
[ULID successor](../datasets/fixture-instances-v1/README.md)

### Inherited class-member reads

`inherited_members.inherited_reads` checks each revision independently.
The reader must be a plain top-level test containing one loop over
`inspect.getmembers(Child)`, a literal exclusion tuple or list with
`continue`, and `assert value is getattr(Parent, name)`. The proof checks
the original `inspect` import, builtin `getattr`, loop names and both
class bindings. It supports an empty direct subclass of a plain base,
including explicit package re-exports. Small layouts have passive
initialization and ordinary methods. The two larger audited Cacheout
contexts use AST hashes of all files outside the structurally checked
client. A custom metaclass, lookup hook, descriptor, override, competing
binding or unverified setup blocks the new path in that revision.
The bounds are 64 parsed files, eight candidate loops, sixteen literal
exclusions and 64 eligible ordinary members per reader.

Enumeration eagerly reads the functions before loop execution. Each
supported nonexcluded function gets a typed `module` edge to its own
definition, with the enumeration as the source location. The later
`getattr` site is included only when the guard skips class-specific
metadata that could stop the loop. Cacheout leaves `__annotations__`
unfiltered. Its two added helpers have after-only evidence at line 8.
The [source audit](../datasets/inherited-members-v1/README.md) describes
the version-dependent limit on line 17.

These test-specific reads enter the graph after ordinary traversal.
Only additions and removals can supply a new recommendation here. An
edit inside an existing method does not establish that the reader calls
it. Direct edits and resolved paths take precedence. Multiple eligible
targets use ascending stable ID. The existing data scoring formula,
revision evidence and schemas 2.0 and 2.1 are unchanged.

### Inherited reads during instance construction

`construction_members.construction_reads` follows the first unconditional
zero-argument construction on each side independently. It checks the
class binding and a single-inheritance chain, the inherited allocator,
setup dispatch on that fresh object, and the effective names in sorted
`dir` order. The small structural case allows at most two flat, passive
modules and a plain test with just the construction. The root allocator
must call `object.__new__(cls)`, invoke setup on the result and return it.
Setup gets the class from `type(self)` or `self.__class__` and reads each
name directly with builtin `getattr`. Overrides, unproved descriptors,
shadowing or possible early exits block this proof.

The larger [Traitlets trace](../datasets/construction-members-v1/README.md)
requires a complete audited syntax-tree fingerprint for the corresponding
revision. This bounds class creation, the variadic allocation protocol
and the effect of the earlier observer on the fresh notifier dictionaries.
The analyzer resolves the receiver and setup sites separately and stops
the ordered walk at an unknown effect. The bounds are 64 files, 64
candidate constructions, eight classes per chain and 64 inherited reads
per construction.

The graph records `call` edges for allocation and setup, and a `module`
edge at the actual attribute read. A test-specific data edge at the
construction cites the lookup site. Only the latter enters inherited-data
ranking after ordinary traversal, so a sibling cannot borrow another
receiver's lookup through a shared setup method. Eager class creation
alone contributes no instance evidence. Reading a function does not
imply executing its body. Direct test edits and existing resolved paths
keep precedence.

### Eager reads during test-local class creation

`local_class_members.local_class_reads` checks the first executable
statement after an optional docstring. It requires an undecorated
`pass` class, a unique named base with no local shadow, and a resolved
single-inheritance chain. The small layout accepts up to two flat modules
with passive initialization. The root's metaclass must directly subclass
`type`, delegate from its initializer and call a source-defined eager
collector on the new class. The collector appends each builtin
`dir`/`getattr` pair to a fresh list. Unproved dispatch, descriptors or
loop progress leave the existing paths alone.

For the two audited Traitlets syntax trees, the proof reuses the
construction analysis's binding and ordered member checks. It resolves
both declared metaclasses and checks which one wins. The eager helper
at 229 returns the entire list before subclass hooks can run. The
earlier observer returns itself on class access. The instance setup
walk at 1048 has different prerequisites. Bounds are 64 files, 64
candidate tests, eight classes per chain and 64 supported inherited
members per walk.

The graph records a `module` edge at the helper lookup and a separate
one at the initiating class header, each pointing to the inherited
function. Only additions or removals can use this test-specific
dependency for ranking. Shared import-time class creation supplies no
test witness. The [Traitlets replay](../datasets/local-class-members-v1/README.md)
checks both revisions and preserves existing call and fallback edges.

### Inherited property reads after unittest setup

`setup_properties.setup_property_reads` follows a single direct load
assigned to a local in a method of a direct `unittest.TestCase` subclass.
It checks each revision separately. Setup can delegate to the standard
base and must assign fresh instances of one class to distinct fields.
The entire setup must complete along the supported path. In the small
single-module layout the subclass is empty and the base defines a
builtin property returning a literal constant.

The [AnyTree source proof](../datasets/setup-properties-v1/README.md)
also supports two audited surrounding syntax trees. Hashes cover
imports, the allocator, special-method traps, parent descriptors,
attachment and initialization. The analysis masks the candidate class's
setup and direct load bodies, checks those statements separately, and
follows up to three explicit re-exports to the parent class. Each child
can only reference a previously constructed parent. Child attachment
preserves the root's unset parent. The guard must check that parent by
identity, directly or through a local. Only loads on proven roots reach
the empty return. The bounds are 64 files, eight candidate setups and
eight assignments per setup.

Each proof adds a test-specific `module` edge at the actual load. Its
target is the inherited getter and its text cites the reached return.
Reading a property invokes the getter, so a changed getter body can
supply evidence even when its definition exists on both sides. The edge
enters data ranking after ordinary traversal. Direct test changes and
resolved calls retain precedence. Existing fallback edges survive.
The unchanged scoring rule uses incoming dependencies of the selected
target. A getter with fewer readers than the shared module can lower
the displayed priority.

### Consumed generator methods

A generator call creates an iterator. Reaching its body requires a consumer.
For the audited range-expansion helper the analyzer checks a direct list
consumer on a literal nonempty input, the enclosing enumerate loop, the
ordinary receiver constructor, and the changed iteration guard. It derives a
test/helper/method path within each revision. The common helper edge can be
shared, but promotion requires a witness for the particular test. The graph
retains the original constructor and module edges and uses the existing call
evidence, source ranges and distance/fan-in score. [Supported inputs, initialization and revision boundaries](CONSUMED_GENERATOR.md)

A second bounded rule follows a wrapper that constructs a fresh local instance through an explicit package re-export, sets a Boolean flag with a source-defined method, and returns a generator method on that same instance. The initializer and setter must preserve method lookup. The small structural case requires a passive package and a literal first yield. For the larger sqlparse package the rule pins the surrounding initialization and stream body to audited syntax. It validates each wrapper, receiver, call site and list consumer in its own revision.

The graph edge at the return expression describes generator creation. Promotion to resolved execution evidence additionally requires that this test advances the iterator and reaches the edited yield. A close-only caller keeps its independent module evidence. An inner iterator created while the outer one runs requires its own proof. The original sqlparse benchmark uses an archived analyzer, and the successor pins the new graph, unchanged real budget picks, and separate authored ranking. [Source ranges, controls and replay commands](../datasets/outer-generator-v1/README.md)

For the reviewed sqlparse stream route, the analyzer extends an advancing caller’s path by one hop. It verifies the fresh splitter constructor binding, the method called on that receiver, the original lexer stream argument and the loop over the returned iterator. The bounded input supplies a first `SELECT` word. Its source-defined keyword classification and reset splitter state reach the edited decision before the first yield. The graph records the call at line 34 and identifies the advance at 37. The analyzer checks the input and consumption for each test independently of shared registration. Promotion requires the complete path in the same revision and an edit confined to adding or removing the keyword alternative. The first token reaches that alternative but skips the semicolon value comparison. The existing distance and fan-in formula scores the three-hop path. [Audited bindings and measurement](../datasets/inner-generator-v1/README.md)

### First advance through an ordered lexer table

The sqlparse proof takes either a directly consumed literal or a fresh stream whose advance was already established through the splitter. It checks the audited initialization, rule order and first input prefix in that revision. Only a proved attempt gets a test-specific `module` edge to the declaration module. The evidence locates the consumer and names the generator, scan site, rule location and match outcome. The edge summarizes use of initialized data. The graph still contains the ordinary calls and imports. The target range stays the full changed module as required by saved reports.

These dependencies are added after traversal so an unrelated caller cannot inherit the attempt. Only a longer fallback to the same module can be shortened, and only for the exact insertion or removal of the audited row. The module score uses the existing conservative formula, with the new consumers counted as incoming only for those paths. Direct edits and resolved splitter witnesses retain precedence. [Rule order, controls and replay](../datasets/lexer-rule-v1/README.md)

### Isolated registration in a changed pytest module

For the audited sqlparse collection environment, `split_registration.isolated_addition` checks both revisions before excluding a test-module seed. The old top-level statements must be an unchanged prefix. One appended definition must introduce a fresh name, use a direct unshadowed `pytest.mark.parametrize` with two distinct local parameters and bounded string/integer rows, and perform only the checked package call and local length assertion. The analyzer reuses the literal registration validator and resolved call binding. Defaults, eager annotations, extra fixtures, indirect marks and ambiguous lookups decline.

The context fingerprint covers the paths and parsed syntax of all 35 captured Python files. It excludes the checked new definition from the head and accepts the two previously audited production variants. A different conftest, import, hook, fixture or existing test requires a new audit. The scope assumes ordinary source-visible pytest setup. It cannot establish the effects of external plugins.

This changes which seed may explain an unchanged test in that same module. The graph and scoring formula stay intact. The alternate traversal can still find an independent production path. A conservative package path remains conservative even when the separate source review traces a specific operation. [Registration, source ranges and exact ranking trade-off](../datasets/split-registration-v1/README.md)

### Eager callers of the sqlparse stream

`eager_sql.eager_paths` reuses the audited generator declarations and import environment in each revision. For each caller it checks the first unconditional assignment, a direct literal or immediately preceding local literal, and a resolved call with default options. The builtin `tuple` in `parse` advances the generator returned by `parsestream`. The list comprehension in `split` advances the fresh stack's `run` before converting any statement to text. Its call site adds one shared edge. A test can use that edge as execution evidence only with its own same-revision proof.

The first word must be `SELECT` or `select`, followed by one space and an ASCII letter, star or quote in a string of 8–128 characters. The audited scanner reaches the word rule. Only the revision containing the new `GO` row attempts it and rejects the input. That read receives a caller-specific conservative module edge. The first DML token reaches the splitter decision in both revisions, without requiring a successful match or a later yield. The resolved splitter path takes precedence when that decision changes. Existing distance and fan-in rules rank the paths. Unknown input, missing file data or an unproved binding leaves the independent fallback available. [Exact traces and ranking changes](../datasets/eager-sql-v1/README.md)

The literal proof also accepts `''.join([a, b])` when the first two statements assign exact string constants to distinct locals in that order and the next assignment calls the verified eager consumer directly. The literal separator fixes the method binding and the fresh list has no user-defined iteration. After checking the combined length, the analyzer concatenates the two values as data and reuses the first-token proof in that revision. Reassignment, unknown elements, a nonliteral receiver or a missing consumer binding leave the fallback available. The frozen eager engine retains its earlier literal logic. Both engines receive the same source snapshots, with the original and expanded labels applied separately after ranking. [Joined input, label overlay and replay](../datasets/joined-sql-v1/README.md)

## Atlas v1 offline comparison

The [sealed study](../datasets/atlas-v1/README.md) is a separate consumer
of the existing research evidence. No experimental option enters a production
request. Existing IDs, schema versions, scores, deletion handling and
caller-to-dependency edges remain unchanged.

```mermaid
flowchart TD
    S[Paired source and supplemental inventory] --> B[Bounded base facts]
    S --> H[Bounded head facts]
    P[Authenticated Safe Runner graph] --> D[Candidate obligations]
    B --> D
    H --> D
    D --> T[Ordered transition sites]
    T --> V[Cold reconstruction and independent checks]
    P --> V
    V --> O[Orders and evidence categories]
    O --> M[Evaluation and protected budgets]
    J[Separate draft source judgments] --> M
    M --> X[Sealed comparison export]
    X --> R[Local review workspace]
```

### Identity and limits

`atlas_core.Revision` copies the file mapping into a read-only view.
Base and head never share an AST, even with equal content. Each request
can reuse parsed syntax and completed startup checks for the identical
tree. Each obligation pays for every unique syntax node it needs in both
modes. Retiring a tree evicts its startup entry. No persistent store holds
target syntax. Header checks catch invalid call or parameter lists and
special class state that successful parsing alone cannot exclude.

`atlas_engine.Parent` projects the preceding recommendation order, categories,
changes, edges, prior proofs, vetoes and witnesses. Inference receives
the list of test symbols. Review labels, repository names, scores against
other arms and prospective membership belong to evaluation. Only
modified targets with supported shapes activate a search. Work bounds
are defined in the [contract](../datasets/atlas-v1/CONTRACTS.md).
A miss in this narrower proof search cannot establish absence of a call.

### Delivery and proof

A transition names the phase, lexical symbol, exact UTF-8 AST range and a
short explanation. A new proof has two revision-specific sequences.
The verifier requires the test at the beginning, a matching terminal owner,
an actual syntax change and correctly attached intermediate sites.
It also reconstructs the proof and ordering in a fresh context. Additional
checks inspect control order, request arguments, driver activation and
original graph continuity. This shares low-level grammar with inference.
An independent human assessment is still needed for semantic adequacy.

A generator can be created without entering its body. A registration call
can execute without ever invoking the registered function. A fixture may
return a proxy which stores arguments before invoking an encoder. These
are distinct events under the [versioned driver contracts](../datasets/atlas-v1/PLUGIN.md).
No async body reach follows solely from a marker. The explicit plugin
scenario needs the approved driver, options, marker location and invocation.
The general source trace can still prove prior synchronous setup.

An exclusion additionally requires closed initialization and a complete
two-sided graph check. The original conservative path remains available
in the comparison. Ranked alternatives reorder the resulting membership
only. `atlas_metrics` deduplicates identical order/category vectors per
case, filters direct tests before cutting and preserves each resulting
pick list. The [reader contract](DASHBOARD_REVIEW.md#atlas-file-contract)
binds exported projections to a separate browser index. Source snippets
remain local. The index binds the file to a release projection and does
not by itself attest upstream source authenticity.

### What the second traversal misses

The verifier rechecks results against source and the prior graph.
An implicit assignment of a newly loaded submodule to its parent can
be absent from **both** binding models. The post-freeze
[package audit](../datasets/atlas-v1/REVIEW.md) demonstrates that
failure and rules out this particular collision for the nine recorded
withdrawals. It is an additional veto outside the locked comparison.
An unverified prior upgrade can abort projection if its original fallback
is unavailable. Never interpret an aborted projection as an empty queue.

## Horizon v1 decision and review boundaries

Horizon is a [separate offline projection](../datasets/horizon-v1/CONTRACTS.md).
The ordinary CLI, API and worker never import it. The frontend reads
precomputed comparisons. There is no new production scoring path.

```mermaid
flowchart TD
    A[Verified base and head] --> B[Two revision-local contexts]
    B --> C[Ordered imports and lexical binders]
    B --> D[Values, guards and allocation sites]
    B --> E[Optional authenticated runner scenario]
    F[Atlas ordered evidence] --> G[Safety check]
    C --> G
    C --> H[Delivery or bypass claim]
    D --> H
    E --> H
    G --> I[Protected orders]
    H --> I
    I --> J[Independent source and graph checks]
    A --> J
    J --> K[Exact membership, budget and ranking projections]
    L[Separate source drafts] --> M[Evaluation]
    K --> M
    M --> N[Bounded browser comparison]
```

The trace distinguishes importing, constructing, registering,
returning, invoking and entering a changed expression. A Python import
can create an implicit binding on its parent. The flat verifier lists
every child before accepting an exclusion. It resolves each named
provider separately. A collision or incomplete execution proof restores
the inherited recommendation. A withheld decision retains its original
witness and a separate list of reachable edges for each side. Both
the source rule and independent graph walk must close every route.

The engine can reuse syntax between tests in one revision. Verification
gets independent contexts and checks every proposed site. A separate
cold reconstruction catches missing records and diagnostics. Two
implementations can share a false premise. Mutation tests and external
review of the assumptions therefore remain important. See the
[driver contract](../datasets/horizon-v1/DRIVER.md) and
[study release rules](../datasets/horizon-v1/RELEASE.md).

The production [review utility](../scripts/review_report.py) reuses the
bounded worker to reconstruct a local report. It requires the original
snapshot pair when unchanged files are missing. The separate browser
[comparison contract](DASHBOARD_REVIEW.md#horizon-comparison-contract)
preserves original ranks while changing filters and cutoff membership.

### Independent release boundary

The [post-freeze probes](../datasets/horizon-v1/REVIEW.md) exercise the
source and graph verifiers together. A name that gets mangled in a class,
a transitive package publication and a helper that reads its own source
all defeat assumptions shared across passes. The release review therefore
vetoes these rules even if every recorded row and checksum replays.

Both the prospective harness and its independent audit distinguish
unavailable analysis from zero picks. Duplicate module identities have
no meaningful ranking in the shipped graph. Keep the original snapshot
and record both conflicting paths separately from all comparable orders.

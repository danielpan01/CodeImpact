# Relay · operation identity, delivery and transfer

**Offline technical report for milestones 105–110.** Development started at
`12f436e0dd5893917aaa4df17509599fe7fdd037`. [Study plan](PLAN.md) ·
[Operation review](REVIEW.md) · [Request paths and recovered IDs](DELIVERY.md) ·
[Object study](RECEIVER.md) · [Performance](PERFORMANCE.md) ·
[Prospective panel](../relay-fresh-v1/README.md)

## What the counts mean

The unit is a discovered head test definition. An unchanged test may
depend on changed helpers, fixtures, imports or production code. The
primary comparison filters out direct edits before applying each per-change
budget. Direct edits, whole head and unchanged each have their own tables.
A parameterized definition occupies one slot. Affected means the source
draft judges at least one invocation reaches an edit under the stated
conditions. No package was installed or run to observe a failure.

Precision is TP/(TP+FP), recall TP/(TP+FN), and F1 2TP/(2TP+FP+FN)
when precision and recall exist. Selection reduction is one minus the
fraction of eligible definitions selected. Uncertain and unclassified
selections use slots and stay outside these three classified rates.
Undefined cells remain null. Project means average defined values only
and include their contributing project count. Historical project groups
include projections and repeated changes. Treat them as development data.

### Initial inventory

The [Compass inventory](../compass-v1/inventory.jsonl) contains 878
development rows. Filtering to selected FP and unselected FN at 104 leaves
811 extras and 60 misses on history plus Vantage. The existing first
blocking reason is a ceiling on the number of errors in that bucket that
might benefit from a fix. Other obligations can still block every change.

| First issue | FP | FN | Next question |
|---|---:|---:|---|
| Edit scope or judgment | 105 | 0 | Is this the reviewed operation, and are there relevant companion edits? |
| Dynamic namespace | 88 | 12 | Which loads are genuinely dynamic? |
| Callback or escape, callbacks | 145 | 1 | Can effects be bounded by receiver and argument? |
| Avoidance held, shared state | 143 | 2 | Can all prior reasons be discharged across the collection? |
| Resource ceiling | 49 | 7 | Can the same search finish with less work? |
| Fixture or runner, plugins | 54 | 4 | Is configuration complete and delivery explicit? |
| Import or startup, startup, loaders, modules | 107 | 0 | Which modules and side effects are known? |
| Paths, exceptions, argument or guard | 62 | 2 | Can feasible branch predicates be resolved? |
| Refused, source disagreement | 36 | 1 | Does either revision lack reliable evidence? |
| Receiver | 22 | 1 | Can an access be bound to this allocation? |
| Terminal without arrival | 0 | 30 | Which missing delivery precedes the nominated site? |

Separately, the [twelve Compass projects](../compass-fresh-v1/FIRST_ERRORS.md)
have thirteen misses from synchronous requests and eighteen extra picks.
EMA accounts for eleven, SQLow three, Giticket two and Python LSP Ruff
two. Five *arrivals* need review. Those are evidence discrepancies, not
five more classification errors. Human adjudication is pending throughout.

## Why the decisions differ

1. The shipped analyzer uses resolved dependencies and conservative
   fallbacks. Its production scores, caller-to-dependency graph, stable
   identifiers, deleted-symbol handling and dashboard are unchanged.
2. [Milestone 100](../cross-file-state-v1/README.md) extends the earlier
   operation searches with metaclass flow, protection resolution and
   a sibling-file check. The latter can reinstate a formerly excluded test.
3. [Compass](../compass-v1/README.md) verifies the provenance of obligations,
   strengthens isolation checks and follows specific installed fixture and
   returned-factory deliveries. The existing six strict Horizon vetoes,
   Prism controls, generator protection in InsightNexus, unknown runner
   settings and tox restrictions remain in force. Relay reads the frozen
   primary order. It never activates the rejected priority experiment.
4. Relay supplies additional attribution, receiver diagnostics and a
   request-local runtime. Only a verified request in **both** revisions
   may append an eligible unchanged caller. Existing picks, protected
   decisions, earlier withdrawals and all other reasons survive. Additions
   have explicit assumptions and are sorted by stable ID after the old
   queue. No score is increased. An unsupported analysis cannot remove a
   recommendation.

### 105 · Which operation did the test reach?

The [producer](../../scripts/relay_identity.py) aligns edits and builds a
per-pair index of uniquely paired marks. Source coordinates are one-based
lines and zero-based UTF-8 byte columns with an exclusive end. Each side
records a source-map hash, file, owner, lexical scope, physical AST route,
kind, expression, syntax hash, phase and test or production role. A boundary
on one side of an insertion or deletion records the gap. It makes no claim
that an absent statement ran. Moved or repeated syntax must admit a unique
correspondence under both early and late alignment in the checker. Conflicts
leave the result ambiguous. A structurally identical expression elsewhere
has a different route and coordinates.

The [verifier](../../scripts/relay_identity_check.py) starts with the
original text and inherited operation record. It checks the old reach
proof, walks the addressed syntax, reconstructs ownership and phase, checks
both alignments and explores calls independently. Each reported call chain
must have a witness and every non-excepted script must support a listed
arrival. An assignment and its value can agree only for the precise
single-name binding convention. The verifier shares the parser and wire
vocabulary with the producer. The two implementations are fallible.

For a nominated pair, exact requires all arrivals to agree. A mixture or a
different operation in the same non-module owner is related. A disjoint
owner yields different. Each arrival also has its own relation. Missing
evidence, unsupported proof or absent nomination is insufficient for a
label claim. Historical cases without an independent target may have an
indexed trace with unassigned relation. Avoidance is separate, inherited
only from a checked original avoidance claim and an accepted veto. A failed
or unrelated arrival never counts as avoidance.

Of thirteen inherited Compass confirmations, eight match the refined
nominations. The two TorchCRF tests reach earlier assignments, including
device selection before the mask conversion. The three SQLow tests read
the edited schema in setup. This does not establish a nonempty query
result or execution of the conversion. See the [review worksheet](REVIEW.md)
for every caller, companion change and remaining question. No draft moved.

### 106–108 · Delivery, precision and work

* **Request delivery.** Pyramid Retry commits the policy on the configurator
  used to build the WSGI app. WebTest sends a request to that app. This
  supports entry at the changed protected region even when a view later
  raises. It cannot establish that the handler ran. In Django JWT Auth,
  a valid two-part header with the configured prefix can reach decoding
  even with an expired or invalid token. A malformed header may exit first.
  The [two contracts](DELIVERY.md) record settings, receiver bindings,
  endpoint and method checks, allowed middleware, explicit dependencies
  and every conditional assumption.
* **Property precision.** The attribute spelling alone includes all
  thirteen EMA tests. Walking back to the declaring class isolates the
  post-hoc path. Ordinary wrappers store their own fields. This diagnostic
  cannot rule out effects through dynamic callbacks, model copying,
  collection or sibling state. Relaxing just the ambiguous attribute
  spelling exposed five unresolved calls, four loader exposures and two
  unexplained type errors on the eleven controls. The [experiment](RECEIVER.md)
  retains every pick and explains why construction and field-sensitive
  traces have limited authority in a real multi-module project.
* **Runtime.** The [isolated adapter](../../scripts/relay_runtime.py)
  dispatches by AST class, memoizes a syntax-only runner predicate and
  records genuine first-traversal collection failures. Successful collections
  may depend on mutable objects, so the next test still builds its own
  interpreter state. A world belongs to one immutable input pair, settings
  and invocation. The cache also keys on module and search mode. It rejects
  scripts, stale state, prior progress, branch state and exhausted searches.
  It stores only the refusal and charged step count, with a 4,096-entry cap.
  Global hooks are restored in a finally block. This requires an isolated
  process and is unsuitable for a shared threaded service.

### 110 · Independent checks and defects

| Campaign | Development | Reserved | Result per phase |
|---|---:|---:|---|
| [Identity](identity-freeze.json) | 1,024 | 1,024 | 1,024 verified, 1,024 altered claims rejected |
| [Request dispatch](DELIVERY.md) | 1,404 | 1,404 | 108 conditional paths, 1,296 conservative refusals |
| [Receivers](receiver-freeze.json) | 3,240 | 3,240 | 3,240 verified, 3,240 altered reports rejected |

These are 11,336 generated pair instances across separate grammars and
8,528 record mutations in the identity and receiver campaigns. Holdouts
were reserved before tuning. Rechecks of opened sets are regression
evidence. The request grammar covers Pyramid. Django has dedicated source
mutations. Neither is a random sample of real software.

* Adversarial examples showed why a comprehension's first iterable
  belongs to the outer scope, module-level special names need class
  context, and shadowed decorators cannot identify fixture or property
  phases. The identity campaign was frozen after these corrections.
* Additional alias probes after opening the first request holdout found
  seven unsafe acceptances among eight probes. Both implementations now
  reject the unsupported mutation patterns. The original program can be
  reconstructed from the [reverse patch](delivery-pre-alias.patch).
  The second version's holdout results are regression evidence only.
* The receiver checker needed a common syntax depth bound and independent
  import alias resolution. Source hashes, location changes, state edits,
  wrong dispatch, omitted or reordered evidence and boolean type changes
  have focused controls.
* Premeasurement review caught conditional evidence credited by name
  overlap in control arms and a comparison that could miss protected
  ID swaps. Recount now rebuilds evidence unions and checks individual
  losses against shipped, 100 and 104 at every cut. Worker failure tests
  preserve the discovery denominator and disagreements even for an
  interrupted reservation. Recount precedes sealing.

## Development results

The 560 changes include Meridian. Vantage and the original Compass panel
are separate. The 4,117 unchanged historical definitions include 468
uncertain judgments. No unclassified definition was selected in these
populations. The [receipt](receipt.json) binds the full uncapped tables
to a canonical report hash.

| Population and method | Selected | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| History, shipped | 2,616 | 1,207 | 996 | 321 | 1,125 | 413 | 54.79% | 78.99% | 64.70% |
| History, 100 | 2,634 | 1,471 | 746 | 57 | 1,375 | 417 | 66.35% | 96.27% | 78.56% |
| History, 104 | 2,635 | 1,475 | 743 | 53 | 1,378 | 417 | 66.50% | 96.53% | 78.75% |
| History, Relay | 2,635 | 1,475 | 743 | 53 | 1,378 | 417 | 66.50% | 96.53% | 78.75% |
| Vantage, shipped | 144 | 73 | 71 | 23 | 83 | 0 | 50.69% | 76.04% | 60.83% |
| Vantage, 100 / 104 / Relay | 157 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Compass, shipped / 100 / 104 | 54 | 36 | 18 | 13 | 29 | 0 | 66.67% | 73.47% | 69.90% |
| Compass, Django only | 57 | 39 | 18 | 10 | 29 | 0 | 68.42% | 79.59% | 73.58% |
| Compass, Pyramid only | 64 | 46 | 18 | 3 | 29 | 0 | 71.88% | 93.88% | 81.42% |
| Compass, Relay | 67 | 49 | 18 | 0 | 29 | 0 | 73.13% | 100% | 84.48% |

No 104 recommendation leaves. Compared with running every unchanged
definition, selection falls by 36.00% in history, 37.20% on Vantage and
30.21% on Compass. The last reduction was 43.75% before adding the 13
conditional calls. The ten Pyramid gains and three Django gains each come
from a single project. Removing both adapters loses all 13 gains. Removing
either other evidence overlay or changing the implementation leaves
ordering unchanged.

| Per-change cutoff | Historical TP / FP | Vantage TP / FP | Compass TP / FP before | Compass TP / FP after |
|---|---:|---:|---:|---:|
| 1 | 241 / 63 | 16 / 7 | 9 / 2 | 10 / 2 |
| 3 | 466 / 158 | 38 / 23 | 21 / 4 | 25 / 4 |
| 5 | 633 / 235 | 59 / 35 | 26 / 7 | 34 / 7 |
| 10 | 893 / 364 | 83 / 58 | 33 / 16 | 46 / 16 |

Relative to **104** there are no affected, uncertain or unclassified
losses at any budget in any population. Relative to **shipped** the
inherited historical rankings do displace individual affected IDs at
small cutoffs. The unchanged cuts lose 6, 12, 15 and 15 previously
selected affected IDs at 1, 3, 5 and 10. Whole-head cuts lose 5, 10, 15
and 22. Those 100 overlapping loss records represent 43 distinct
case/test pairs across ten changes. None persists at the unlimited cut.
These records in `scores.history.protected_losses` are an additional
reason to withhold adoption. The prospective-only decision matrix
does not substitute for this development check.

History and Vantage gain no request recommendations. Of 993 and 34
inherited reach records respectively, 682 and four acquire independently
checked bilateral addresses. The other 311 and 30 remain ambiguous.
Without a separate historical nomination even a checked address gives
insufficient evidence for label agreement. The checker also confirms
27 and three inherited avoidance records. These are existing decisions.
The [ambiguity audit](AMBIGUITY.md) identifies 318 structural conflicts,
14 inherited metaclass claims refused by the ordinary checker, eight
exception-ending paths without retained witnesses and one nested callback
span disagreement. Both alignments agreed about each observed link.
Bilateral changed property candidates occur in only two historical
changes, one Vantage case and one Compass case. No property finding can
discharge all obligations on its own.

At 1,475 TP and 53 FN, exceeding 70% historical precision needs at least
111 fewer extras. Exceeding 80% F1 alone needs 59 fewer. Even perfectly
resolving all 22 receiver issues in the joint inventory would fall short.
The 145 callback or escape cases and 88 dynamic-namespace cases make a
stronger case for bounded callback-effect analysis. Separate actual
dynamic execution from attributes with the same spelling. Demand a
proof for every reachable alias and sibling path before using that
distinction to withdraw anything.

## Reproduction

Use the pinned project environment and the original authenticated
reports. See [Compass reproduction](../compass-v1/README.md) for the
predecessor chain. Keep those reports separate from the successor.
From the project root, with `.venv` available, run the following sequentially.

```sh
make verify-relay-compatibility test-relay check-relay-source
make evaluate-relay RELAY_WORKERS=2
make verify-relay recount-relay
make verify-relay-regressions
make verify-relay-runtime RELAY_WORKERS=4
make verify-relay-resources
make verify-relay-fresh recount-relay-fresh
make compare-relay
```

`make verify-relay-release` combines the checks, including the independent
prospective recount inside replay. Avoid concurrent release targets on a
busy machine. None of these commands starts a first study, opens a
network connection to an upstream repository or changes shipped selection.
`make benchmark-relay OUTPUT=reports/relay/local.jsonl` creates a separate
diagnostic journal exclusively. `make profile-relay` performs a separate
instrumented comparison.

The ignored `reports/relay/report.json` contains every development case,
its inherited record, all orders, arrival identities and conditional
paths. Use `scores.history.tables.unchanged.all`, `scores.vantage` and
`scores.compass` to inspect measurements. `prospective.json` records every
new group and both drafts. `comparison.json` is the read-only shadow
summary and release rationale. The [old compatibility contract](../compass-fresh-v1/replay-31216.json)
remains explicit. Any future method, dependency or panel change needs a
new experiment and new receipts.

## 109 · Generalization and interpretation

[Measurements by project, mechanism, cutoff and stratum](../relay-fresh-v1/MEASUREMENTS.md)
and the [source protocol](../relay-fresh-v1/screen/PROTOCOL.md) accompany
the sealed [first journal](../relay-fresh-v1/first). From 261 projects
and 7,433 reviewed revision pairs, the screen admitted 20 projects,
four below target. The fixture stratum exhausted its candidates at two.
All 20 first observations completed. The 240 definitions include six direct
edits. The two source-only agent drafts agree on 234 of 240. No human
review occurred.

On the 234 unchanged definitions, shipped produced 44 TP, 49 FP, 46 FN
and 92 TN. Milestone 100, Compass and Relay each produced **45 TP, 49 FP,
45 FN and 92 TN**, or 47.87% precision, 50.00% recall and 48.91% F1.
All three uncertain definitions remained unselected. The 94 picks include
78 conservative fallbacks and ten checked operation identities. Of those
ten, eight are related and two differ from the frozen nominations. No
exact target or new conditional request was confirmed. This finding also
reflects the strict choice to nominate the outer operation, even when an
edited subexpression has a stronger trace.

| Group | Projects | Definitions | Picks | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| General | 6 | 64 | 45 | 17 | 28 | 0 | 17 | 37.78% | 100% | 54.84% |
| Web | 6 | 68 | 22 | 10 | 12 | 30 | 15 | 45.45% | 25% | 32.26% |
| Object | 6 | 73 | 25 | 17 | 8 | 11 | 37 | 68.00% | 60.71% | 64.15% |
| Fixture / factory / callback | 2 | 29 | 2 | 1 | 1 | 4 | 23 | 50.00% | 20% | 28.57% |

The pooled project means were 51.37% precision (15 defined projects),
64.44% recall (20) and 58.97% F1 (15). The 95% descriptive project
bootstrap interval for pooled micro F1 spans 27.88–68.32%. Every paired
difference from 104 is zero on the primary measures. Against shipped,
the pooled F1 change is +0.82 percentage points, with an interval from
zero to +2.89 points. Removing PostHog entirely removes this difference.
A small, deliberately enriched panel cannot establish general population
accuracy. The much stronger historical figures are an unsafe basis for
skipping tests in a new project.

The [general](../relay-fresh-v1/GENERAL.md), [web](../relay-fresh-v1/WEB.md)
and [object and fixture](../relay-fresh-v1/OBJECTS.md) reviews trace all
49 extras to 43 conservative module or import paths and six resolved
helpers that return before the edit. Dropping fallback picks would also
lose 14 affected definitions in the general group alone. None of the
object and fixture projects changed a local getter or setter. That arm's
ability to distinguish real property edits remains unmeasured on new data.

### Post-observation correction to the file-role interpretation

Both implementations treat a file outside discovery as production by
default. A fixture-only conftest has no test definition, so four checked
records carry a misleading `production` role despite a correct
`fixture setup` phase. An independent scan of both revisions of every
verified arrival found these cases.

| Case | Test | Actual fixture |
|---|---|---|
| safe_urls | test/test_parser.py::test_parse | test/conftest.py::git_urls |
| safe_urls | test/test_parser.py::test_parse_raises_on_invalid_url | test/conftest.py::invalid_urls |
| relay_105 | tests/test_api.py::TestAPI.test_unhandled_server_error | tests/conftest.py::res_server_error |
| relay_105 | tests/test_handler.py::test_python_exceptions | tests/conftest.py::res_server_error |

Read these as fixture infrastructure only. No production-operation credit
follows. Both new-panel traces reach a changed fixture literal. Their
different-operation classifications stand. Preserve the first records
including the defect. A future version needs an independently verified
file-role inventory covering support modules, plus the metaclass-aware
checker and exception-path review described above. No changes to the
frozen measurement method were made after opening results.

## 110 · Decision

| Mechanism | Evidence | Recommendation |
|---|---|---|
| Identity | Five Compass discrepancies reconciled. Incomplete historical coverage and four misleading file-role hints. | Review aid only. Keep out of automatic selection. |
| Shared request rules | No additions without a verified adapter. | Retain as an offline contract. |
| Django | Three recoveries from one development project, none on new projects. | Disabled. Seek transfer beyond the specific URL and mixin grammar. |
| Pyramid | Ten recoveries from one development project, none on new projects. | Disabled. Policy dispatch does not establish arbitrary service delivery. |
| Both adapters | Thirteen conditional additions, zero new false positives, zero fresh gains. | Disabled pending transfer. |
| Receiver | Owner slice separates the EMA path but no complete cross-file proof permits a withdrawal. | Diagnostics only. Retain all eleven extra recommendations. |
| Runtime | Identical operation records. Lower aggregate CPU, slower cold elapsed time and a peak memory breach. The [555-process comparison](PERFORMANCE.md#supplementary-rotation-results) also fails against shipped. | Isolated experiments only. |
| Combined | No losses relative to 104. New panel misses half the draft affected definitions. | No production adoption or automated test skipping. |

The [machine-readable matrix](decision.json) is deliberately read-only.
A future proposal needs replicated project-level benefit, no protected
loss at any cutoff, human assessment of disputed evidence and a qualifying
resource trial against all existing references. The most consequential
generalization gap is synchronous handler and callback dispatch. Inspect
the shared delivery patterns behind the 30 web misses before expanding
the grammar. Check callback escape, configuration and request ownership
together. Retain a separate blinded transfer sample for that successor.

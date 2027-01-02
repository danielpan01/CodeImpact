# Milestone 112 · When does a request first ask for a service?

**Offline development result.** Nine additional unchanged tests in Pyramid
Services reach the edited call under an explicit delivery contract. No
withdrawals, extra draft false positives or displacements. The new rule has
one positive real project. It stays offline.

[Plan](PLAN.md) · [All panel decisions](PANEL.md) · [Comparison pin](receipt.json) ·
[Code freeze](freeze.json) · [Reserved result](reserved.json) ·
[Diagnostic samples](timing.json) · [Validation](../../docs/VALIDATION.md)

## Reproduce locally

From the repository root with CodeImpact's locked environment and the
historical report inputs available, run the following. Missing ignored
parents may take time to reconstruct. No target dependency is required.

```sh
make test-request-service
make evaluate-request-service
make verify-request-service
.venv/bin/python -m scripts.evaluate_request_service --case relay_061
make benchmark-request-service
```

The [evaluator](../../scripts/evaluate_request_service.py) authenticates the
[WSGI report](../wsgi-delivery-v1/receipt.json), Relay parents and original
prediction inputs. It compares the disabled identity path with the enabled
extension before attaching labels. Every enrollment is reconstructed from
the discovered, unchanged, previously unselected set minus parent picks,
withdrawals and vetoes. Each addition is checked again at evaluation.
Original counts must reconcile for each project and budget. An inherited
tag alone cannot upgrade a recommendation to a certified operation.

The materialized `reports/request-service-v1/report.json` contains ordered
IDs, direct edits, original and alternate labels where available, missing
IDs, additions, losses, protected exclusions, categories, parent digests,
refusals and bilateral proof sites under `cases`. Look up, for example,
`scores.panel.projects["mmerickel/pyramid_services"]["unchanged/5/enabled"]`.
Cut each case separately after filtering its queue to the requested pool.
The edited pool is separate. Uncertain and unclassified picks take slots
but do not enter precision. Undefined ratios are null. This research
format is separate from the public report.

## The first missing step

[Source pair and provenance](../relay-fresh-v1/screen/relay_061.json) ·
[Sealed original response](../relay-fresh-v1/first/relay_061.json) ·
[Upstream edit](https://github.com/mmerickel/pyramid_services/commit/177228e61414fa23f688f158c001337524ae376c)

Base `5e7d6a2aa9887bf34c37b9833c91c18895fdaf88`, head
`177228e61414fa23f688f158c001337524ae376c`. The four Python files include
packaging metadata, the provider, an empty test initializer and the tests.
The packaging dependency changed too. Framework compatibility on each side
is an assumption. No installation or upstream execution took place.

All nine reached the same initial stop. The prior operation search did
not resolve delivery. Relay requires an execution policy, absent here.
The 111 pass records `unverified startup binding` for every unchanged
definition. The module creates a private `object()` sentinel at line 7.
Even admitting this identity would leave a gap after app construction.
The prior proof stops at pre-dispatch request construction. These tests
need a particular registered callback to run and **read** the property.

### What the source proves on each side

In `tests/test_it.py`, `unittest.TestCase.setUp` creates and includes
one testing configuration (9–11 or 132–134). The same object's app
builder feeds WebTest (16–18 or 139–141). In
`src/pyramid_services/__init__.py`, `includeme` registers
`find_service` at 50 and `get_services` as the reified property
`services` at 51. The new registry at 58 is installed for
`IServiceRegistry` by the action at 61–77. The wrapper and service
declarations at 80–116 register a delayed factory. That step does
not invoke the getter.

The table gives the location of the missing callback transition for
**each** test. Prepend `tests/test_it.py::` to each ID. Locations
are identical in both revisions. Each GET is the first one only.

| Test ID | Start | Dispatch registration | GET | First lookup |
| --- | ---: | ---: | --- | ---: |
| `TestIntegration_register_service.test_context_sensitive` | 20 | 27 | 41 `/` | 461 |
| `TestIntegration_register_service.test_iface` | 68 | 75 | 86 `/leaf/foo` | 461 |
| `TestIntegration_register_service.test_name` | 48 | 55 | 63 `/leaf/foo` | 461 |
| `TestIntegration_register_service_factory.test_context_does_not_affect_cache` | 334 | 347 | 350 `/` | 342 |
| `TestIntegration_register_service_factory.test_context_sensitive` | 143 | 154 | 174 `/` | 461 |
| `TestIntegration_register_service_factory.test_iface` | 203 | 214 | 225 `/leaf/foo` | 461 |
| `TestIntegration_register_service_factory.test_iface_as_class` | 231 | 248 | 262 `/leaf/foo` | 461 |
| `TestIntegration_register_service_factory.test_name` | 183 | 190 | 198 `/leaf/foo` | 461 |
| `TestIntegration_register_service_factory.test_with_no_context` | 312 | 327 | 330 `/` | 323 |

* Seven calls pass through the stored arguments in `DummyView`
  (455–462). The root at 412–413 returns `Root`. For `/leaf/foo`,
  `Root.__getitem__` (417–418) returns a `Leaf` without further traversal.
  That leaves the named view `foo`. For `/`, the unnamed root view wins.
* The local view (341–345) first accesses the service at 342. The read
  at 343 could use a cached container. It contributes no second proof.
* The local root factory (321–325) makes its lookup before returning a
  resource. Its private flag write precedes that call. No view is needed.
* At 140–143 the optional default-context branch may read the request
  context. Either way the same request first reads `services` at 143.
  The getter reads the installed utility at 132 and creates the container
  at 133. The changed call is `container.set(request, IRequest)` at
  `[134,4,134,36]` versus `container.register_singleton(request, IRequest)`
  at `[134,4,134,51]` (one-based lines, zero-based exclusive end columns).
  This establishes arrival only. No evidence depends on later event
  notification, successful response, assertion outcome or factory result.

### Six unchanged controls and one separate edit

| Unselected ID in the same test file | Lines | First decisive distinction |
| --- | --- | --- |
| `TestIntegration_register_service.test_introspectable` | 92–128 | Inspects registration metadata. The introspector's get is not a WebTest submission. |
| `TestIntegration_register_service_factory.test_introspectable` | 268–310 | Same metadata path for factories. No request. |
| `TestIntegration_find_service_factory.test_find_service_factory` | 381–385 | Configurator factory lookup only. |
| `TestIntegration_find_service_factory.test_find_service_factory_fail` | 387–390 | Missing factory raises during that lookup. |
| `TestIntegration_find_service_factory.test_find_service_factory_service` | 392–397 | Reads the wrapper's service directly. |
| `TestIntegration_find_service_factory.test_external_factory` | 399–409 | Supplies its own registry and queries the factory on the configurator. |

The last four use the distinct helper at 119–128, which calls
`registry.find_factory`. None sends a request. The engine declines
to add them. It makes no exclusion claim. The event subscriber in
`TestIntegration_register_service_factory.test_new_container_event`
changes separately at 360 and retains its direct rank.

## Contract and verification boundary

1. [Index and timeline](../../scripts/request_service_syntax.py).
   Screen the pair before parsing. Require both complete captured Python
   inventories, Git blob sizes, hashes, file modes, stable supported runner
   settings and unambiguous names. Use a direct test, ordinary TestCase
   setup with a simple app helper, or a unique zero-argument function
   fixture in the file or a visible conftest. Assign allocation identities
   by source site, scope and revision. Support direct imports, aliases and
   single assignments only. Decline on competing providers and startup
   effects outside the grammar.
2. [Registration](../../scripts/request_service_config.py).
   Follow a literal include into a single source function. Inspect
   configuration aliases, explicit names, reification, utility ownership,
   optional registered actions, factory wrapping and introspection effects.
   Reuse registration and directive syntax facts by exact module or
   declaration within one index. Rebuild client and request identity for
   each test. No shared proof, final verdict or persistent source cache.
3. [Dispatch](../../scripts/request_service_route.py).
   Bind one first local GET to the built app. Require direct synchronous
   invocation of a root or one matching view. Context identity includes
   the defining file. Bind forwarded arguments, skip only proven local
   effects, and stop at the first supported read. A bare method reference
   does not invoke anything. A property read itself can trigger its getter.
4. [Forward search](../../scripts/request_service.py) and
   [independent checker](../../scripts/request_service_check.py).
   The checker starts with fresh trees and traces reaching definitions
   backwards from the GET. It checks installation from the utility write
   back to allocation, selects the callback again, resolves registrations
   by name and rebuilds the first use through both concrete calls. It
   compares provider ASTs after normalizing only the edited member on a
   private copy. Every source digest, span, identity, assumption and path
   must match. Shared syntax, lowering and primitive effect rules remain
   a common source of possible error. This is independent reconstruction
   within one contract, not an independent runtime oracle.

The contract assumes compatible installed packages, ordinary isolated
collection and setup, Pyramid testing defaults with a fresh registry and
immediate actions, successful startup, standard synchronous WebTest GET,
ordinary root-before-view traversal and an unmodified request with no
externally seeded properties, competing native attributes or interception.
First successful evaluation caches only on that instance. See Pyramid's
[testing setup](https://docs.pylonsproject.org/projects/pyramid/en/latest/api/testing.html),
[request methods](https://docs.pylonsproject.org/projects/pyramid/en/1.10-branch/api/config.html#pyramid.config.Configurator.add_request_method)
and [traversal](https://docs.pylonsproject.org/projects/pyramid/en/latest/narr/traversal.html).
These assumptions do not establish the target's installed runtime.

The screen caps each side at 128 files and both sides together at
1,500,000 source characters. The inherited runner check limits tree rows
to 4,096. Each pass permits 100,000 AST nodes per revision, ten binding
hops, 24 include statements, 72 lifecycle steps, three path segments,
160 proof events per side and 256 callers per pair. Unsupported effects,
cache mutation, dynamic names, route predicates, multiple configurations,
escaping callbacks, unresolved fixtures, asynchronous delivery, competing
roots or views, incomplete data and a one-sided path all withhold new
evidence. Independent recommendations always stay in order.

## Measurement

All projects have already been examined. These are source drafts, with no
new independent human review or runtime labels. The [panel tables](PANEL.md)
list exact orders, misses, differing judgments, fixed budgets and the
596-change totals. The table below covers 234 unchanged definitions in
20 projects. Of these 90 are affected, 141 unaffected and three uncertain.
The uncertain definitions remain unselected under this draft.

| Arm | Picks | TP | FP | FN | TN | Precision | Recall | F1 | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped | 93 | 44 | 49 | 46 | 92 | 47.31% | 48.89% | 48.09% | 60.26% |
| Compass 104 | 94 | 45 | 49 | 45 | 92 | 47.87% | 50.00% | 48.91% | 59.83% |
| Relay 110 | 94 | 45 | 49 | 45 | 92 | 47.87% | 50.00% | 48.91% | 59.83% |
| WSGI 111 | 104 | 55 | 49 | 35 | 92 | 52.88% | 61.11% | 56.70% | 55.56% |
| 112 off | 104 | 55 | 49 | 35 | 92 | 52.88% | 61.11% | 56.70% | 55.56% |
| 112 on | 113 | 64 | 49 | 26 | 92 | 56.64% | 71.11% | 63.05% | 51.71% |

The precision increase comes entirely from adding affected picks. Review
volume rises by nine and reduction falls by 3.85 percentage points. There
are 10 confirmed operations, 19 conditional operations, six resolved
dependencies and 78 conservative fallbacks. This includes all ten
[Spewe recoveries](../wsgi-delivery-v1/README.md). The six directly
edited definitions stay selected separately, giving 119 whole-head picks
including 70 affected. No original position moved. No new false positive
or affected, uncertain or unclassified loss occurred on either panel draft.
Under the alternate draft, 53 TP / 50 FP / 37 FN / 92 TN becomes
62 / 50 / 28 / 92, with one uncertain selection in both arms.
Precision, recall and F1 become 55.36%, 68.89% and 61.39%.

| Draft affected selected | 1 | 3 | 5 | 10 | All |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unchanged 111 | 8 | 20 | 27 | 51 | 55 |
| Unchanged 112 | 9 | 23 | 32 | 60 | 64 |
| Whole 111 | 12 | 26 | 32 | 56 | 61 |
| Whole 112 | 12 | 28 | 36 | 65 | 70 |

The first whole-head slot in this project already contains the direct
edit. The web stratum improves from 20 to 29 of 40 affected tests with
12 extra picks. All 26 remaining panel misses are in other projects.
Nine need Django view or middleware delivery, seven concern a flake8
extension, four each concern Sentry and login middleware, and one each
concerns Falcon and Sanic. The 596 older queues remain identical to 111,
including 157 protected entries. On 4,463 unchanged definitions these
orders give 1,613 TP / 829 FP / 60 FN / 1,493 TN, 417 uncertain picks,
66.05% precision, 96.41% recall and 78.40% F1. No old observations changed.

## Controls and transfer

[Focused tests](../../tests/test_request_service.py) exercise setup,
aliases, traversal, providers, registration order, shadowing, interference,
unknown inputs, divergent revisions, prior evidence and forged certificates.
A mutation loop removes each step and alters its ownership, location,
digest and phase on either side. The checker also works with the producer
disabled. Development tests exposed same-name resource collisions across
modules, cross-scope lookup arguments, unknown introspection effects,
TestCase delivery overrides, local builtin shadowing and shared mutable
input lists. All have regression controls.

The [authored generator](../../scripts/request_service_campaign.py) crosses
four client layouts with root/view, method/property and alias variations.
The development product includes missing GET, dynamic naming, conditional
registration and shadowing. The reserved product uses another namespace,
nested folders, keyword property name, earlier utility installation,
inline app creation, changed import spellings and distinct faults including
suspension and a disconnected app. Each contains 384 unique pairs, with 32
expected paths and 352 expected refusals. Development and the exclusive
[first reserved result](reserved.json) both had zero mismatches.
The 662-file [freeze](freeze.json) includes both the generator and the
measurement code. These are related authored families. Neither gives a
repository transfer estimate.

The [predeclared](PLAN.md) bilateral source screen on all 616 changes
found only Pyramid Services. WebTest, reification, a request method,
a WSGI builder and container creation must all be visible on each side.
Only this pair passed, with the operation verified in the next stage.
The two bounded public GitHub code searches on Python sources for
`add_request_method` with `register_singleton` or `create_container`
returned zero matches. Index coverage and wording limit discovery.
No independent application was evaluated. No claim of a fresh gain.

## Performance method

Of 130 panel omissions after 111, only the 15 in Pyramid Services warrant
new source indexing. Nine proposals passed, six lack a local GET and
the other 115 omissions never need that proof. This is a bounded
necessary-condition screen, not an inference of safety.

A development profile of all 16 captured definitions counted 106,942
calls including generator resumes in `ast.walk` and 88 total calls in
the directive proof before reuse. Per-index registration facts and
per-declaration directive checks, together with one structural comparison
per exact operation pair per audit, brought the walk count to 71,902.
The profile covered the checker too. The nine-certificate digest stayed
`97f22aa72e825b1001a3a54bca7b3506beb01d3569fad633b29c59ee597fa5dd`.
This is a work count, separate from the timed trial.

The [benchmark](../../scripts/benchmark_request_service.py) measures fresh
processes with seed 11. Each arm runs Relay decisions, WSGI extension
and the disabled or enabled 112 stage including independent verification.
Payload loading, interpreter startup, prior engines, result digest and
serialization are outside the clock. Maximum RSS includes inputs and startup.
Every result must reproduce its parent and successor decision signatures.
The first pair validates both arms, followed by six samples per arm with
alternating order, separately for the complete panel and the active case.

### First diagnostic and release decision

[All 28 observations](timing.json) include one validating warm-up per
arm and workload. Values below exclude warm-ups. Time is in milliseconds
and RSS in MiB, measured on macOS arm64 with CPython 3.12.0.

| Workload | Wall off | Wall on | Difference | CPU off | CPU on | Peak off | Peak on | Extra peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 projects | 773.908 | 895.360 | +121.452 (+15.69%) | 758.535 | 875.120 | 115.609 | 119.281 | 3.672 |
| Pyramid Services | 7.915 | 92.916 | +85.001 (+1073.91%) | 7.838 | 92.446 | 87.688 | 93.953 | 6.266 |

The median interval *inside* the extension rose from 0.030 to 97.833 ms
across the panel and from 0.002 to 85.860 ms on the active project.
The latter has a very small disabled baseline. Full-stage median differences
also include variation in the prior work. Across the six timed processes,
disabled panel times ranged from 668 to 951 ms and enabled times from
755 to 1,078 ms. Later rounds were faster in both arms. These differences
cannot all be attributed to screening. The [111 trial](../wsgi-delivery-v1/README.md)
measured a different increment of 123.257 ms on its own run.

Local tests and replays ended first. One-minute load had fallen to 9.36
at the start and was 7.67 at the end on 15 logical CPUs. Background work
was uncontrolled. The active proof is still costly. These decision-stage
measurements cannot qualify the original release workloads. The
[previous resource decision](../relay-v1/PERFORMANCE.md) and ceilings of
+25% for python-aioretry, +20% for Riprova, +10% for Traitlets and
+12 MiB maximum extra peak remain in force.

**Keep offline.** Require replication on another application, independent
source review, prospective gain and full release gates. For milestone 113,
the largest remaining cluster is the nine [offline-website-logger
misses](../relay-fresh-v1/WEB.md). Prove session access through URL
selection and serializer entry on nonempty submissions separately from
HTML middleware delivery. Preserve the two controls and distinguish
JSON responses before considering a recommendation.

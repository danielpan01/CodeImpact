# Object and callback results

The [primary draft](screen/annotations.json) yields **15 misses and nine
extra picks** among 102 unchanged definitions. The shipped, milestone 100,
Compass, receiver and combined orders are identical in all eight projects.
Both [drafts](second.json) agree on all 24 errors. These are source
judgments under the [recorded assumptions](SOURCE.md), pending human
review. No upstream code ran.

| Panel and source pair | Project | TP | FP | FN | TN |
|---|---|---:|---:|---:|---:|
| Object [177](screen/relay_177.json) | flake8-class-attributes-order | 0 | 0 | 7 | 5 |
| Object [178](screen/relay_178.json) | drf_model_pusher | 3 | 1 | 0 | 14 |
| Object [184](screen/relay_184.json) | django-include | 4 | 6 | 0 | 0 |
| Object [186](screen/relay_186.json) | structlog-sentry | 0 | 0 | 4 | 14 |
| Object [205](screen/relay_205.json) | torchfields | 2 | 1 | 0 | 1 |
| Object [221](screen/relay_221.json) | lmdbdict | 8 | 0 | 0 | 3 |
| Callback [256](screen/relay_256.json) | GorMW | 1 | 0 | 0 | 15 |
| Callback [258](screen/relay_258.json) | django-login-required-middleware | 0 | 1 | 4 | 8 |

The only direct edit, 184's new `test_reverse_gfk`, is excluded. Both
projects in the fixture stratum qualified through callbacks. The object
stratum also admits ordinary instance dispatch. **No local property
getter or setter changed.** All ten explicit `@property` getters and two
setters in the eight source pairs have identical ASTs across revisions.
Six getters are validator input examples in 177. The remaining getters
are the provider's `client` in 178, tensor coordinates in 205 and a test
counter in 256. The setters are the two tensor coordinates.

The [receiver diagnostic](../../scripts/relay_receiver.py) requires a
changed getter or setter on the same local class in both revisions.
All eight [first responses](first/) report `unsupported` with no targets
or test findings. An edit to a use of an external attribute, as in 186,
does not supply a local getter body. This panel cannot measure transfer
of the [property experiment](../relay-v1/RECEIVER.md). The diagnostic
has no authority to add or withdraw tests.

## Missed paths

* **177, seven.** The saved dependency graph gives these tests only
  their module edge. They import a helper from `conftest`.
  `tests/conftest.py` 16–29 parses the input file and consumes
  `checker.run()`. Descending adjacent weights in `checker.py` 280–293
  call the edited classmethod at 180. For example, `test_save_delete`
  supplies `foo` before `__new__`. The operation search reports
  `branch limit` for the parent-weight fallback test and `finished`
  without an arrival for six others. The five ordered controls also
  finish without a proof.
* **186, four.** The graph records construction of `SentryProcessor`
  but lacks the call through its instance. The fixture installs a local
  capture client. At `test/test_sentry_processor.py` 151, 188, 294 and
  309, a qualifying log level and `exc_info=True` in an active handler
  pass the event and exception guards. The edit at
  `structlog_sentry/__init__.py` 122 replaces `.client` with
  `.get_client()`. All four searches finish without arrival. The
  logging adapter reports unsupported syntax.
* **258, four.** The graph has no path from the client requests into
  `process_request`. Under `tests/settings.py` 19–26 Django delivers
  three anonymous requests to the ordinary redirect at
  `login_required/middleware.py` 47 and the unresolved URL to the
  companion redirect at 33. All four searches finish without arrival.
  The [Django adapter](../../scripts/relay_delivery.py) requires
  `HTTP_AUTHORIZATION` and a settings-module marker in the Python
  sources. Neither is present. The settings name in `tox.ini` does
  not satisfy that screen.

## Why the nine extras stayed

All nine have conservative module or import evidence. The saved paths
explain selection. Separate open obligations prevent inferring avoidance.

* **178, one.** `test_trigger_calls_pusher_trigger` imports the changed
  provider module. Default settings skip the edited block at
  `providers.py` 42. Three selected tests explicitly enable it.
  Django lookup and callback state remain open.
* **184, six.** All five `TestManyToOne` tests and
  `TestQuerySet.test_empty` point to their own edited test module.
  Forward relations return at `include/query.py` 63 before the reverse
  cache edit. Empty inclusion requests no relation. Neither related
  model has ordering that triggers the companion SQL edit. Four searches
  lack a fixture definition and two retain loader and callback concerns.
* **205, one.** `test_priority_vote` reaches the changed module through
  imports. Its separate priority routines at `voting.py` 388 and 459
  bypass all three changed normalizations. The search retains a loader
  concern involving `field_`. The two affected tests exercise distance
  and variance normalization separately.
* **258, one.** `test_user_required` imports the middleware and deletes
  `request.user` before calling it. The access at line 23 fails before
  either redirect. The search records `deleted attribute` for both
  path and reach checks.

## Attribution

Of 27 selections, 22 are fallbacks. In **256** the one correct pick
has an import path to `asyncio_impl.py`. The source supports delivery
because `run` schedules `_run` and drives the loop before the reader
task creation at 48. Event-loop callbacks remain open in the analysis.

Only **221** has verified identities. Each of five tests has two
[related arrivals](first/relay_221.json) in `lmdbdict.__init__`.
One names the right side of line 35, inside the [nominated assignment](screen/blind.json).
The other pairs a base boundary at 39:8 with the head compatibility
branch at 40–41. Neither exactly matches the nominated statement.
The independent draft marks the selected lambda test uncertain because
its skip condition depends on optional cloudpickle availability.

For reproduction, compare each first response's `answer.relay.orders`
with the draft labels after excluding direct IDs. Inspect
`answer.parent.baseline.trail` for the operation outcomes and the
Meridian reference chain's stored edges and witnesses. The
[receipt](receipt.json) pins the observations and the scored report,
including its separate post-inference `attribution` map.

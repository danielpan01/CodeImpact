# Web stratum after the first measurement

All six orders matched milestone 100, Compass and every Relay variant.
The [first draft](screen/annotations.json) counts 30 misses and 12 extra
selections against the nominated operations. The [sealed observations](receipt.json)
contain **zero request proofs**. The only additional pick over shipped
was inherited from operation reach.

Unchanged definitions, uncapped. Each row links to the captured source
and the first response. U counts uncertain definitions, all unselected.

| Project | First | Eligible | Picks | TP | FP | FN | TN | U |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [pyramid_services](screen/relay_061.json) | [061](first/relay_061.json) | 15 | 0 | 0 | 0 | 9 | 6 | 0 |
| [spewe](screen/relay_063.json) | [063](first/relay_063.json) | 15 | 4 | 0 | 4 | 10 | 0 | 1 |
| [falcon-ratelimit](screen/relay_067.json) | [067](first/relay_067.json) | 2 | 0 | 0 | 0 | 1 | 1 | 0 |
| [offline-website-logger](screen/relay_101.json) | [101](first/relay_101.json) | 11 | 0 | 0 | 0 | 9 | 2 | 0 |
| [drf-exceptions-hog](screen/relay_105.json) | [105](first/relay_105.json) | 14 | 8 | 2 | 6 | 0 | 6 | 0 |
| [sanic-limiter](screen/relay_110.json) | [110](first/relay_110.json) | 11 | 10 | 8 | 2 | 1 | 0 | 0 |
| **Total** | | **68** | **22** | **10** | **12** | **30** | **15** | **1** |

Two edited definitions were separately selected in 061 and 105. All
line numbers below refer to the captured head. These are source judgments
under the recorded assumptions, pending human review.

## Why the adapters added nothing

The [Pyramid contract](../relay-v1/DELIVERY.md#pyramid) requires an execution
policy. No pair contains `set_execution_policy`. Only 105 has all three
[Django markers](../../scripts/relay_delivery.py) on both sides. Its six
eligible API tests all recorded `delivery chain incomplete`. They concern
REST framework errors with scalar or dictionary codes. The [Django adapter](../relay-v1/DELIVERY.md#django)
models a particular authentication mixin and token callback. The other
five cases never activated either adapter.

* **061 · Nine misses.** The two service registration classes in
  `tests/test_it.py` share context, name and interface tests. Those six
  plus the interface-as-class test use `DummyView` at line 461. The cache
  test uses a local view and the no-context test uses a root factory at
  323. All read `request.services` through `find_service`. In
  `src/pyramid_services/__init__.py` lines 49–51 and 140–143, Pyramid
  registers a getter that runs on first access. Line 134 changes the container
  registration from `set` to `register_singleton`.
* **063 · Ten misses, four extras.** The fixture wraps a custom WSGI app
  in WebTest. `spewe/__init__.py` lines 40–44 construct a request before
  routing. Nine tests start with GET, including the 404, and one posts
  a populated login form. Each reaches the new `Headers` wrapper at
  `spewe/http.py` lines 88–89. The four conservative paths end at the
  module. The redirect test constructs responses only. The three template
  tests reach the module through an import in `spewe/exceptions.py`.
* **067 · One miss.** `test_limit_ok` posts to `/noredis` at
  `tests/test_ratelimit.py` line 47. Falcon runs the before-hook at 19.
  With no Redis URL, `falconratelimit/ratelimit.py` lines 97–107 call
  `_rate_db` and the changed window calculation at 76. GET uses Redis.
* **101 · Nine misses.** Eight tests post nonempty event lists through
  `tests/test_owl.py` lines 20–27. URL inclusion dispatches to the bulk
  create view and `owl/serializers.py` line 20 requests the session.
  The HTML GET at line 89 instead reaches `owl/middleware.py` lines 5–8.
  Both paths encounter the new session guard at `owl/models.py` lines
  54–57. JSON responses bypass HTML logging.
* **110 · One miss, two extras.** The demo GET at `test/test_demo.py` line
  57 uses the default address callback via request middleware in
  `sanic_limiter/extension.py` lines 147 and 220. Both extras have
  conservative module paths. In `test/test_extension.py`, the configuration
  test sends no request and the stacked decorators at 106–107 specify
  two local callbacks.

## What the extra pick over shipped proves

**105** added `TestAPI.test_unhandled_server_error` at unchanged rank 8.
Its POST to `/exception` and the already-selected `test_python_exceptions`
plausibly reach the generic return in `exceptions_hog/handler.py` line 95.
Both confirmed paths actually end at the expected response fixture
`res_server_error` in `tests/conftest.py` line 86, where the code changes
from `server_error` to `error`. Both attributions are `different`. The
[role heuristic](../../scripts/relay_identity.py) calls this file
`production` because it contains no discovered test definition. Treat
these two arrivals as fixture setup. The six extras have resolved calls
to the changed helper via line 145. Their exception codes return earlier
at line 81, before the nominated fallback.

The [second draft](second.json) preserves the pooled counts but swaps
two misses. It assumes the empty POST in 063 survives legacy CGI form
parsing and marks it affected. It marks the demo in 110 uncertain because
the module-level `app.run` at line 49 can block collection. Neither
disagreement changes selection.

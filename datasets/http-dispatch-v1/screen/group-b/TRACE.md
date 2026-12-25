# Stage B source review

These are draft judgments made before measurement. Ranges are one-based
and inclusive. The operation judgments cover one reaching definition and
one bypass per case. A dependency label can also reflect a different edit,
including test registration and fixture setup. Assume the intended Python
and dependency versions, ordinary isolated test registration, enabled
assertions and mocks or loopback responses as specified. The review used
bare Git objects as data. No upstream builds, imports or tests were run.

## B02 · [Google Maps Python client](https://github.com/googlemaps/google-maps-services-python/commit/3bcb05f56ec0745d9ecaac677c31963cac8ece18)

In `tests/test_client.py:49–72` the mocked query test constructs a
client with a valid key and a three-per-second quota. In
`googlemaps/client.py` it passes 129–141 → 136–148, reaching
173–175 → 180–198. The local HTTP limiter now sets its request history
capacity to the smaller of three and the default minute quota divided by
60. It still stores three timestamps. The six mocked requests exercise
the client that uses this history at head 329. No sleep duration is
assumed. At `test_client.py:39–42` the invalid key fails the prefix
check before assignment on both sides.

Valid service test setup also constructs a client. The three rejected
constructions bind changed defaults but do not use the new quota, so
their dependency labels remain uncertain. Conversion and signing helpers
do not use the quota or the added address-validation method. This case
covers client-owned dispatch setup, with no claim of a second attempt.

## B05 · [Scrape.do SDK](https://github.com/svdC1/scrape-do-python/commit/3a274204adeb24b41c196a4204a71c63686a1234)

The sequence in `tests/unit/test_client.py:320–345` uses the GET from
`tests/conftest.py:9–21` and the dummy-token fixture at
`tests/unit/conftest.py:132–138`. The mocked responses are 429, 502 and
200. The first has an empty body and no initial-status header. The proxy
check in `src/scrape_do/models/response.py:376–405` and status check in
`src/scrape_do/client.py:309–313 → 400–404` permit retry. Attempt
zero is below three. The block at 314–318 → 405–420 now checks for a
retry hook before delaying. The default hook mapping is empty. The
witness reaches the check only. The SDK owns this loop around HTTPX.

The explicit 200 at `tests/unit/test_client.py:296–318` skips that
block but uses the changed constructor. Live integration tests have a
credential guard and a changed logging fixture. Their reach is uncertain,
as is the effect of a changed default on the missing-token rejection.

## B09 · [DAGFlow](https://github.com/Akshay-Sonare/dagflow/commit/944019d7cf753e309e3903e1b9c620d2c76ddad8)

The four attempts in `tests/test_workflow.py:158–164` call the local
policy with backoff 0.5 and a cap of 5. The formula in
`src/dagflow/task.py:44 → 50–51` now draws randomness even with zero
jitter. The unchanged filter test at 167–171 → 190–194 invokes only
`should_retry` after construction. It reaches new jitter validation
at head 45–46 but bypasses the formula.

Task setup passes jitter at head 155–159. The cache module applies
`@task` at import on line 9. CLI loads use the explicit pipeline literal
in `tests/test_cli.py:9–35` or the named sales-report example. These
register tasks even when only a plan is requested. Graph-only calls,
argument helpers and the missing-file error omit that setup.

## B12 · [db-retry](https://github.com/modern-python/db-retry/commit/782f37b2519ba814c144322661fbe0221c113ca7)

The awaited function at `tests/test_retry.py:222–236` has three
attempts and raises on its first call. Lines 14–17 supply a DBAPIError
with an original exception caused by PostgresConnectionError. Lines
20–28 replace sleep with a recorder. In `db_retry/retry.py:55 → 51–55`
the local wrapper now obtains a reason and separately checks exhaustion.
The mapping and cause traversal in `db_retry/retriable.py:5–34` return
a reason. One is below three. The comparison at
`tests/test_retriable.py:16–19` reads only the supported class tuple.
Its construction changed, but it makes no decorated call.

Classifier and mock failure tests exercise changed logic. Database setup,
transaction failures or an environment-dependent failover guard leave six
judgments uncertain. Independent connection and transaction APIs do not
call the decorator merely by importing the package.

## B14 · [ToolOps](https://github.com/hedimanai-pro/toolops/commit/5e0e8dbee564f97a1ee8d5d234b852ed7a31f82b)

In `tests/test_middlewares.py:59–91` a single RetryMiddleware wraps a
coroutine that raises ValueError twice. The executor at
`toolops/middlewares.py:398–415 → 470–479` reaches it before any
retry. On the first error, attempt zero is below the configured two.
The original conditional sleep at 293–294 becomes an exhaustion guard
at 309–310 before logging and sleeping at 312–320. The trace-only
pipeline in `tests/test_middlewares.py:25–56` has no retry middleware
and succeeds. Both use the changed local executor. Neither witness
establishes re-entry through a second downstream middleware.

This broad change also affects backend operations, tool decoration,
coalescing, CLI and metrics. The autouse reset uses unchanged state
management. The standalone logger, LangGraph mapping and circuit tests
do not run the changed pipeline. The MCP sample tool does run changed
decoration at module registration.

## B16 · [PoliteClient](https://github.com/ferinazumaDEV/politeclient/commit/defe821dfeb529542610737b05366b7c962ce558)

The loopback GET at `tests/test_client.py:54–69` specifies two 429
responses with Retry-After equal to 2 and then success. In
`src/politeclient/client.py:115,298–302` the default policy permits a
GET retry and forwards the header. The local policy in
`src/politeclient/retry.py:87–91 → 103–107` enters the parser, whose
decimal conversion at 104–105 → 122–124 now checks for ASCII digits.
The separate 500 case at `tests/test_client.py:72–87` sends no header.
The parser is bypassed in favor of the modified backoff.

Constructing a policy alone reaches new field validation. Two logging
tests and one cache test use a client, as does the logging environment
test. Direct date or garbage parsing exercises the new guard. Rate-limit
and bucket checks also change. Other cache, logging, pagination and
package helpers omit these edits.

## Mechanical exclusion and review boundary

Review ended at B16 after six accepted projects. The later mechanical
scan of B29 (DataQuery SDK) encountered duplicate definitions of
`TestDataQueryWorkflowMethods.test_run_group_download_async`. The
original discovery routine raises before checking review size. For the
affected snapshots a separate count proves at least 701 distinct
ordinary test IDs, beyond the predeclared maximum of 100 even without
mixed-case methods. Heads `c5fca97` and `7b3c419` therefore record
review-size exclusions. At `729c12e` a base parse failure takes
precedence. This recovery is confined to excluded, post-capacity rows.
No ambiguous definition was accepted and the candidate, review bounds
and offline input verifier stayed frozen.

The selected operations are separately implemented. Transport libraries
supply ordinary requests and database libraries supply exception types.
None supplies the same edited decision to two cases. Exact provider
syntax and bounded ancestry checks supplement this static review. Draft
labels await independent review.

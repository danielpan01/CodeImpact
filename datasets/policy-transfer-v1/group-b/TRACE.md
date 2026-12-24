# Group B source review

Opened after successor freeze
`f8db9c0f6d6b0f0757e30e2e6d28c8769147c960fabdc8103d1dc60315bfd2ff`.
The first eligible change in the declared order was
[HTTPX Retries](https://github.com/will-ockmore/httpx-retries/commit/de2151d73bf0809ca9b558761e775418280995a0)
against [its parent](https://github.com/will-ockmore/httpx-retries/commit/f11c96c997e398193928d61d88a6fc2f6f1858e1).
Ranges are base → head, or both if identical. This is a static trace
under ordinary pytest and Python 3.10 behavior. No upstream code ran.

## Reached after a failed attempt

1. In `tests/test_transport.py:177–187 → 250–260`,
   `test_async_failed_request` registers the /fail URL and a sequence
   yielding (429, None) repeatedly at 19–27. It awaits a GET at 184 → 257.
   The fixture at 61–76 patches the inner AsyncHTTPTransport. Its side
   effect finds the sequence, drives its first element and uses 30–33 to
   construct a Response with status 429 and no Retry-After header.
2. Both `uv.lock:257–258` entries (blob
   `2692ce0b356b0e0b6859188e9d1c5a5aa9e2da6b`) specify HTTPX 0.28.1,
   also pinned in this project's requirements-dev.lock. The matching
   [client](https://github.com/encode/httpx/blob/0.28.1/httpx/_client.py#L1730)
   uses the supplied transport. The
   [URL hash and equality methods](https://github.com/encode/httpx/blob/0.28.1/httpx/_urls.py#L368-L372)
   match that exact string key. This test does not need a live HTTP response.
3. `httpx_retries/__init__.py:1–4` exposes RetryTransport. In
   `httpx_retries/transport.py:47–59` it creates Retry() and the wrapped
   transports. Lines 93–95 accept GET, bind the inner method with partial
   and drive the async retry loop. In `httpx_retries/retry.py:17–28` the
   fallback string enum includes GET. Lines 57–67 → 59–69 include GET
   and status 429. Attempts start at zero, total ten (69–79 → 76–87).
4. The first await at transport.py:130 → 139 returns the 429. The exhaustion
   and status checks at 131 → 147 allow another iteration. On re-entry
   lines 126–128 → 134–136 call Retry.asleep. At **retry.py:208 → 223**
   the base passes response.headers to the delay policy. The head tests
   isinstance(response, httpx.Response) and selects the headers branch.
   The missing header and zero previous attempts yield delay 0 at 200 → 215.
   The fixture at tests/conftest.py:13–17 replaces asyncio.sleep. It leaves
   the policy call and argument evaluation intact. Increment at 210–221 →
   225–237 now also forwards the new retryable exceptions. The test expects
   ten sleeps. This caller exercises the changed delay input after a failed
   response. It never enters the newly added HTTPError handler.

## Separate bypass and competing evidence

`test_async_successful_request` at tests/test_transport.py:165–174 → 238–247
registers no failure sequence. The fixture returns 200 on line 72. On
transport.py:131–132 → 147–148 the status is outside the retry set. The
first response returns immediately and no delay or increment is reached.
This is a bypass of the later operation. Both tests independently construct
Retry via transport.py:52. The constructor ends at retry.py:104 in the base
and writes retryable_exceptions at 113–115 in the head.

Every valid explicit Retry construction and default RetryTransport creation
reaches this setup edit. Six new tests count as direct edits. Seven unchanged
validation tests use keywords and raise at retry.py:81–90 → 89–98 before the
new assignment. The inserted optional parameter does not rebind any supplied
keyword and the tests neither inspect the class nor consume the new default.
The class constants reference standard HTTPX exception classes available in
the pinned version. Those seven tests are draft unaffected under these
assumptions. Reaching the changed setup is distinct from any claim that
assertions fail. All labels are single-pass judgments pending independent
review.

## Search boundaries

The provider owns its loop, backoff and increment logic. The bounded
first-parent histories share no commits with A01 or A02. A01 uses aiohttp
request contexts and A02 uses separate executors and a should_retry policy.
This implementation delegates sending to HTTPX and owns its own retry decision.
The frozen retry-policy layout would stop at package binding. This package
exports Retry and RetryTransport, has a separate transport.py, and contains
no perform coroutine or retry decorator. Eligibility rests on the reached
operation in source.

The second and third B01 mechanical leads were skipped once the first
qualified. B06, B08 and B09 change packaging checks or benchmark scripts.
B07 changes the consumer used on worker startup. The exception test handles
a batch failure with NACK. No test establishes a reconnection after a failed
AMQP attempt. B10 has only a root commit. See [the ledger](search.json)
for all first-parent decisions including projects with no mechanical lead.

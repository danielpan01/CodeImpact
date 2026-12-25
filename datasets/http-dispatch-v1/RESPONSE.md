# First-response dispatch

This is an offline, source-only test of operation evidence. The two former
holdout repositories are development material. A reached expression can
depend on the change even when the resulting number is the same. No
assertion result, real network response or complete retry count is inferred.

## External contract v1

The driver is conditional on ordinary CPython 3.10 semantics with assertions
enabled, pytest 8.3.4, pytest-asyncio 0.25.2 and HTTPX 0.28.1. The [lock
file](driver/uv.lock.txt) is Git blob
`2692ce0b356b0e0b6859188e9d1c5a5aa9e2da6b` in both trees of the [original
capture](../policy-transfer-v1/group-b/httpx_retry_sleep.json). See the
[upstream lock](https://github.com/will-ockmore/httpx-retries/blob/de2151d73bf0809ca9b558761e775418280995a0/uv.lock)
and the MIT license in that capture. Authored inputs declare the same
three packages in small lock fragments. The plugin drives a marked
coroutine test. Requesting a plain synchronous fixture first delivers its
dependencies. A yield inside a patch keeps the patch active until teardown.
Assume normal collection, isolated tests, successful imports, local client
initialization and the declared environment, without outside plugins or
runtime mutations.

The following narrow HTTPX operations were checked against local 0.28.1
source. They introduce no dependency on importing HTTPX during inference.

* A fresh [Client](https://github.com/encode/httpx/blob/0.28.1/httpx/_client.py#L685-L708)
  or [AsyncClient](https://github.com/encode/httpx/blob/0.28.1/httpx/_client.py#L1398-L1423)
  with only an explicit transport makes no environment proxy mounts.
  Its [context entry](https://github.com/encode/httpx/blob/0.28.1/httpx/_client.py#L1990-L2007)
  enters the supplied transport and returns the client. The [base
  transport protocols](https://github.com/encode/httpx/blob/0.28.1/httpx/_transports/base.py)
  enter without replacing the object. A simple verb call supplies that
  request to the transport's [synchronous](https://github.com/encode/httpx/blob/0.28.1/httpx/_client.py#L1004-L1015)
  or [asynchronous](https://github.com/encode/httpx/blob/0.28.1/httpx/_client.py#L1720-L1731)
  handler.
* [URL comparison and hashing](https://github.com/encode/httpx/blob/0.28.1/httpx/_urls.py#L368-L375)
  permit an exact canonical ASCII URL string key in the mock map. No URL
  is classified as successful or retryable. The handler supplies a
  concrete response or the trace stops.
* [Response construction](https://github.com/encode/httpx/blob/0.28.1/httpx/_models.py#L515-L554)
  stores the status, constructs [case-insensitive headers](https://github.com/encode/httpx/blob/0.28.1/httpx/_models.py#L139-L165)
  and, for the supported [empty body](https://github.com/encode/httpx/blob/0.28.1/httpx/_content.py#L221-L240),
  adds no content headers. The contract covers only bounded ASCII
  mappings without duplicate keys under case folding.
* A [patch](https://docs.python.org/3.10/library/unittest.mock.html#unittest.mock.patch)
  creates an async mock for a coroutine function and a magic mock for a
  synchronous function. [Explicit side effects](https://docs.python.org/3.10/library/unittest.mock.html#unittest.mock.Mock.side_effect)
  take precedence over supplied returns. Exhaustion raises. A fresh,
  unconfigured sleep mock accepts the call. An awaited async mock drives
  a coroutine side effect. Source-defined callbacks still need their
  own binding and completion proofs.

## Two-revision audit

The table uses one-based inclusive lines in [base](https://github.com/will-ockmore/httpx-retries/tree/f11c96c997e398193928d61d88a6fc2f6f1858e1)
and [head](https://github.com/will-ockmore/httpx-retries/tree/de2151d73bf0809ca9b558761e775418280995a0).
Production files are under `httpx_retries/`. The fixture and generator
bodies are common to both revisions.

| Operation | File | Base | Head |
| --- | --- | --- | --- |
| Explicit import and re-export | tests/test_transport.py and __init__.py | 9 and 1–4 | 9 and 1–4 |
| Sleep replacement | tests/conftest.py | 13–17 | 13–17 |
| Fixture creates fresh map and patches async handler | tests/test_transport.py | 61–76 | 61–76 |
| Caller registers a sequence, constructs transport and enters client | tests/test_transport.py | 177–184 | 250–257 |
| Default policy and wrapped transports | transport.py | 47–59 | 47–59 |
| Method values and status codes | retry.py | 17–28 and 57–67 | 17–28 and 59–69 |
| Initialization through final field write | retry.py | 69–104 | 76–115 |
| GET guard, bound partial and awaited helper | transport.py | 93–95 | 93–95 |
| First awaited send | transport.py | 130 | 139 |
| Advance one element, create response with no header | tests/test_transport.py | 67–71, 19–24, 30–33 | 67–71, 19–24, 30–33 |
| Attempts 0 below total 10, status 429 in set | transport.py | 131 | 147 |
| Second loop entry, delay call | transport.py | 125–127 | 133–135 |
| Changed input to sleep calculation | retry.py | 208 | 223 |
| Header missing, no prior attempt, return 0 | retry.py | 191–200 | 206–215 |
| Increment and forward constructor arguments | transport.py and retry.py | 128 and 210–221 | 136 and 225–237 |

The base passes `response.headers` directly. The head tests the response
type and chooses the same mapping. Neither path enters an HTTP error
handler. The new constructor field assignment at 113–115 is independent
of the delay input.

The successful request at `tests/test_transport.py:165–174 → 238–247`
sets no sequence. Its fallback at line 72 supplies 200. With attempts
remaining, status membership fails. The return at
`transport.py:131–132 → 147–148` skips both delay and increment. The
caller still reaches the initialization edit on construction. The same
fixture structure drives synchronous requests through lines 43–58, the
ordinary handler at `transport.py:74–76`, and delay at
`retry.py:204 → 219` for a retryable first response.

## What the query accepts

[Scope](../../scripts/http_response_scope.py) reads explicit imports
and re-exports, source class declarations, simple field collections and
the version-selected string enum. It rejects wildcard imports, unknown
class machinery, competing registrations, shadowed external modules,
unverified eager annotations and unsupported top-level effects.
[Dispatch](../../scripts/http_response_flow.py) extends the analyzer's
argument query with one exact frame per call, strict argument binding,
checked defaults, instance fields and bound methods. It reuses the
shared [finite value rules](../../scripts/http_flow.py) for comparisons
and limits. [External calls](../../scripts/http_response_contracts.py)
are confined to the reviewed driver and small literal operations.
Ordinary local calls require an ordinary target. A coroutine body
requires a proven driver. A bounded partial captures its receiver and
arguments at creation and applies keyword replacement at invocation.

The first send must originate from a known mock in a loop. Its result
must be a response supplied by a verified return value, finite sequence
or checked callback. The status read and evaluated return guard belong
to this request. Changed delay evidence additionally needs a read of
this response's headers inside the evaluated delay argument. A counter
update requires the exact value inspected by an instance exhaustion
comparison and reassignment of an instance carrying the incremented
field. An unrelated addition cannot supply that evidence.

[Proof pairing](../../scripts/http_response.py) checks both snapshots
and requires a common path to a changed definition. The compared
expressions and their evaluated syntax must both differ. Editing only
a short-circuited operand or an untaken branch does not suffice. The
changed final constructor write is recorded independently. When that
write is newly appended, the base range denotes the predecessor's
completed last write. A bypass can supply setup evidence only with
that separate dependency. A bypass by itself removes nothing.

The paths include the contract-mediated dispatch from a client verb to
the supplied transport's handler. The receipt records exact source
sites for the request and handler, the fixture, mock configuration,
advance, partial, first send, response, exhaustion comparison, status,
guard, loop re-entry, header input and increment, as available.
[Validation](../../scripts/http_response_validation.py) looks up call
sites and lexical definitions again, checks endpoint direction and
operation ranges, and accompanies a full independent source replay.

## Bounds and remaining uncertainty

* Each side admits at most 32 Python files, 150,000 characters,
  20,000 AST nodes, 64 candidate tests and one lock of at most
  200,000 characters and 256 package entries. The six-file HTTPX pair
  has 57 unchanged tests. Its lock is 150,597 bytes.
* A caller has one exact receiver at each step, no joined alternatives,
  at most eight active source frames, 64 contexts, four fixture links,
  32 arguments or elements, 160 statements and 3,072 work units.
  A unit covers a bounded expression or dispatch step. The query stops
  on recursion or an uncertain branch. It considers at most two entries
  of a loop and the first yield of a supported response generator.
* Across the seven witnessed HTTPX callers the largest observed trace
  used 18 contexts, 93 statements and 865 work units. The bounds leave
  room for simple helper variations. A patched sleep can be followed
  through the increment. An unpatched sleep proof ends at invocation.
  The query stops before a later transport result. It does not establish
  a real sleep, a second network response, eventual success, retry counts
  beyond the first update, a post-response stream result, redirects or
  the behavior of the newly added HTTP exception handlers.
* A known raise, empty mock sequence, unknown response, unsupported
  header or unverified transport yields no changed delay proof. No
  callback from another caller may supply the missing evidence. The
  fallback remains available. Successful guard exits have independent
  diagnostic traces where provable.

## Development controls

Seven unchanged HTTPX callers gain operation evidence. Four reach
changed delay input, namely the sync and async failure callers, the
first request in the two-request reset test and the explicit
Retry-After test. The remaining three reach changed setup and return
before delay, comprising both successful callers and the 403 caller.
Mocked seconds are five for the explicit header and zero for the first
failed request with no header. The reset test's second request remains
outside the proof. No new affected HTTPX test enters the uncapped set
through response dispatch.

The [24 authored controls](../../scripts/http_response_controls.py)
are counted separately. The original analyzer selects all 24 with
11 affected, nine unaffected and two uncertain conservative paths
plus two affected resolved paths. All 13 affected controls now have
specific operation evidence. Ten exercise changed delay arguments,
one changes eligibility from a return to a retry, and two change
construction only. The explicit-header caller evaluates the changed
default argument even when its supplied value wins. The two uncertain
cases have an unknown supplier and an unsupported client version.
Unaffected controls cover immediate success, exhausted attempts, a
nonretryable response, invalid initialization, an empty sequence, an
exception before a response, a callback returning success, creation
without awaiting and replacement of the mock. The authored cases
supply no independent transfer evidence.

Run `.venv/bin/pytest tests/test_http_response.py --no-cov` from the
repository root. The tests include generated status and limit pairs,
relocated providers and renamed methods, unknown registration effects,
fixture and method replacement, hidden early exits, malformed driver
pins, input order, unsupported values and corrupted source witnesses.

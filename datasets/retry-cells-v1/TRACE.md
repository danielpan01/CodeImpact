# Which call can observe the limit?

The [Backoff pair](../retry-wrappers-v1/backoff_limits.json) is regression
data. It compares [ed15e03](https://github.com/litl/backoff/commit/ed15e03d68e3e6b9c035caf4e52e284dfbba39f6)
with [a2d0b62](https://github.com/litl/backoff/commit/a2d0b627b99f3564933839137752a68cbd9f573a).
All spans below are inclusive. Unpaired spans apply to both revisions.
The trace uses Python 3 semantics and raw source only.

**The first invocation reaches the edited assignments. A second invocation
of that same ordinary wrapper can see the stored value.** With a callable
returning 2 then 3, the base tries twice then three times. Head tries twice
on each invocation. A single three-attempt run provides no evidence of
a second wrapper call.

## From export to dispatch

The unchanged imports in `tests/test_backoff.py:13` (S) and
`tests/python35/test_backoff_async.py:4` (A) bind the package.
`backoff/__init__.py:18,20` explicitly supplies the factories and wait
generators. The version edit and deletion of a Python 2 warning do not
determine wrapper identity. Files in this table are under `backoff/`.

| Operation | Base | Head |
| --- | --- | --- |
| Create the exception decorator | `_decorator.py:105–190` | `_decorator.py:98–177` |
| Apply it and prepare logger and handlers | 161–171 | 154–164 |
| Select the builder | 173–182, lazy async import at 178, sync import at 15 | 166–169, both imports at 13 |
| Pass target, both limits and options to the builder | 184–187 | 171–174 |
| Ordinary builder and returned retry definition including its decorator | `_sync.py:73–117`, 78–116 | `_sync.py:72–115`, 77–114 |
| Resolve a callable or return a fixed argument | `_common.py:24–25` | `_common.py:17–18` |
| Evaluate tries and time, once each before the loop | `_sync.py:82–83`, locals with trailing underscores | `_sync.py:79–81`, nonlocal declaration and two writes |
| Start loop, invoke target, compare limits, re-raise | 88, 94, 96–98, 102 | 86, 92, 94–96, 100 |
| Coroutine builder, returned definition and evaluations | `_async.py:105–166`, 118–165, 121–122 | Same |
| Async loop, await target, compare limits, re-raise | 127, 133, 136–138, 142 | Same |

Each application calls a builder with fresh parameter bindings.
The head decorator itself uses nonlocals for configuration at 155.
Those belong to the decorator factory. The two limit cells belong to
the **builder invocation**. Each time the returned ordinary function
runs it evaluates the current contents of those cells. Base keeps the
supplier available for later calls. In head, if the supplier returns an
integer, the next evaluation receives an integer. The supplier's side
effects can differ even if it always returns the same integer. If the
result is itself callable, further evaluation is uncertain and this
proof declines. Each call resets the counter, start time and wait
iterator. Retries within that call never repeat the two assignments.

### Four actual invocations

* S117–132 sets a no-op sleep and supplies `expo`, `KeyError`, no jitter
  and literal 3 at 120. The target at 121–126 first sees an empty log.
  On the one call at 130 the pre-append lengths 0, 1 and 2 never equal
  10. The third error satisfies the limit. Both sides re-raise and the
  test checks length three. The stored integer stays three.
* S525–543 defines the zero-argument supplier at 528–529. Lines 533–535
  pass it to `on_exception` with `constant` and `ValueError`. The target
  at 536–538 appends and raises unconditionally. The only call is 541.
  Both sides evaluate the supplier once, fail three times and re-raise.
  The base cell still holds the function, the head cell holds 3. Line
  543 observes the length, with no subsequent call to see the difference.
* A86–102 marks a coroutine test. Lines 90–96 decorate the coroutine
  equivalent of the literal case. The await at 100 runs it once.
  A547–566 supplies the ordinary function at 551–552, decorates the
  coroutine at 556–561 and awaits it at 564. Both await paths use the
  stub sleep and both run three attempts. Base selects the async builder
  through the version check and local import, head through the eager
  import. The only async module diff removes a comment on line 4.
  The two local evaluations leave both captured inputs intact. A second
  await of a **new call** could evaluate the supplier again on both sides.
  Neither async test reaches the synchronous writes. Both retain the
  independent changed setup dependency and score-35 package fallback.
* File placement alone cannot decide dispatch. A626–633 and A650–659
  decorate ordinary functions with the current loop set to None.
  Both use the synchronous builder. S47–77 is a separate predicate
  example. The stub clock yields elapsed 1, 9 and 10.000005 seconds,
  reaching the time limit at the third attempt of the single call at
  75. The predicate assignments move from `_sync.py:32–33` to 30–32,
  with comparisons at 45–47 and 44–46 respectively. Its coroutine
  counterpart still evaluates locals at `_async.py:55–56`. The candidate
  leaves predicate evidence alone.

The [prior labels](../retry-wrappers-v1/labels.json) cover 29 ordinary
paths, 21 coroutine setup paths and nine standalone bypasses. Inspection
of the decorated names found no demonstrated second invocation on one
instance. Additional references in handler expectations read `_target`.
S741–773 builds new wrappers for the parameter rows at 776–792.
S797 constructs the function for that row and S803 calls it once.
Loops over captured records run later. No upstream tests were run.

## Reuse controls

The [authored clients](../../scripts/cell_controls.py) rename the package
to `attempts`. Both snapshots are parsed separately. Calls at 15 and 17
in `cell-twice` share one binding. Each reaches the exception branch.
The supplier pops from a private list shared by the two invocations.

| Control | Base attempts by invocation | Head attempts by invocation | Supplier calls in base / head |
| --- | --- | --- | --- |
| Literal 3 | 3, 3 | 3, 3 | 0 / 0 |
| Function returning 3 | 3, 3 | 3, 3 | 2 / 1 |
| Queue [2, 3], one call | 2 | 2 | 1 / 1 |
| Same ordinary wrapper, including isolated sync edit | 2, 3 | 2, 2 | 2 / 1 |
| Two applications sharing a supplier | 2, 3 | 2, 3 | 2 / 2 |
| Time bound with consecutive one-second ticks | 2, 3 | 2, 2 | 2 / 1 |
| Two awaited calls, including isolated sync edit | 2, 3 | 2, 3 | 2 / 2 |

The time fixture consumes a start tick per invocation then one tick
per attempt. The fake sleep advances nothing. Real time, a depleted
supplier, unknown return, escaped list, changed binding, opaque callback,
conditional order, incomplete import or call evidence on either side
and out-of-range values keep the existing witness. `cell-setup_only`
has no invocation. `cell-independent` keeps the direct path to
`test_calls.py::marker`. The isolated coroutine control is a known
false positive retained by the conservative fallback.

## What moved at each budget

The two S tests used to point through their test module to
`backoff/__init__.py::<module>` at 35. Each now points from the test
directly to `backoff/_sync.py::retry_exception.retry` at its own
invocation, with the reached assignment in the evidence text. Two
distinct incoming callers yield 90 − 10 + 2 = 82. Stable ID order puts
the callable case first. The receipt preserves both old paths, the
verified bindings and the per-revision invocation records.

Both references have identical ranks on this pair. Both populations
coincide. S and A denote the exact files defined above. Every entry
removes a prior miss. Every exit is a new miss at that K only.

| K | Entering S tests | Exiting A tests | Affected slots | Affected misses |
| ---: | --- | --- | ---: | ---: |
| 1 | `test_on_exception_callable_max_tries` | `test_on_exception` | 1 | 49 |
| 3 | Same plus `test_on_exception_max_tries` | `test_on_exception_callable_gen_kwargs`, `test_on_exception_callable_max_tries` | 3 | 47 |
| 5 | Both | `test_on_exception_constant_iterable`, `test_on_exception_coro_cancelling` | 5 | 45 |
| 10 | Both | `test_on_exception_max_tries`, `test_on_exception_on_regular_function_without_event_loop` | 10 | 40 |

See [all IDs and budget differences](PICKS.md) and the
[per-budget miss lists](first-result.json). All 59 selections survive.

## Fresh timeout application

The [Riprova pair](riprova_timeout.json) compares
[a3978a8](https://github.com/h2non/riprova/commit/a3978a8fd90913484b04fb2cabe523b3cdcc9934)
with [b719c59](https://github.com/h2non/riprova/commit/b719c59462d3f9cc7b064e899c2eb1a9205ae890).
This is a change to the call applying a timeout, with no change to the
timeout value. The source interpretation is conditional on Python 3.10,
a usable test event loop and normal fixture setup. This version supports
the [legacy coroutine marker](https://github.com/python/cpython/blob/v3.10.0/Lib/asyncio/coroutines.py#L114-L167)
and has removed the [loop argument to wait_for](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait_for).
The [legacy decorator](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.coroutine)
is absent in 3.11. No claim here depends on running the tests with the
analyzer's interpreter.

1. In both revisions `tests/retry_test.py:54–80` uses the public
   `riprova/__init__.py:2` export. Lines 62–69 define a marked coroutine.
   Lines 72–75 supply a constant strategy with ten retries and interval
   0.2, then mark the partial with 4 bound as its first argument.
   `riprova/retry.py:23,106–117` selects `AsyncRetrier` and keeps the
   default timeout 0. Line 76 calls the wrapper once with 2 and drives
   its result. The wrapper at 119–132 creates a retrier and returns
   `retrier.run`. The value becomes None at `async_retrier.py:127 → 129`.
2. In `AsyncRetrier.run` both sides validate the coroutine and reset
   state. Base 269–273 passes the operation, timeout and `loop=` to
   `asyncio.wait_for`. Python 3.10 rejects that keyword at the call.
   Head imports the new flag from `constants.py:7`. Lines 271–275
   apply the timeout without the invalid keyword, allowing the operation
   to start. Lines 276–281 retain the earlier call on older versions.
   This is reached even with no deadline. The distinction occurs before
   any assumption about the number of completed retries.
3. The unchanged `test_retry_decorator` at 41–51 selects the ordinary
   retrier. `test_retry` constructs separate ordinary wrappers at 23,
   29 and 35. Both bypass the async call. The new flag and docstring
   are unobserved. The 38 Python files per side include the helper at
   `tests/async_retrier_context.py:14`, outside discovery but called
   via `tests/async_retrier_test.py:211`. Seven more direct runs at
   83, 95, 114, 137, 158, 175 and 192 also reach the edited timeout
   application. The last supplies an actual 0.25-second limit.

All three reports put `tests/retry_test.py::test_retry_async` at 15
via `riprova/retry.py::<module>` to `riprova/constants.py::<module>`
at 38. The ordinary decorator bypass ranks 16 via its test module to
the same endpoint. In `tests/async_retrier_test.py` the first pick,
`test_async_retrier_assestion_error` (upstream spelling), only tests
invalid construction. The other two affected misses at ten are
`test_async_retrier_run_success` and `test_async_retrier_run_valid_retries`
at 11 and 12. No rank or selection changes. This fresh pair has
an observable timeout application and a bypass, with no closure write.

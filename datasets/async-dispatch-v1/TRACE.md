# Reaching the timeout boundary

The [Riprova source pair](../retry-cells-v1/riprova_timeout.json)
is regression data from [a3978a8](https://github.com/h2non/riprova/commit/a3978a8fd90913484b04fb2cabe523b3cdcc9934)
to [b719c59](https://github.com/h2non/riprova/commit/b719c59462d3f9cc7b064e899c2eb1a9205ae890).
All line ranges are inclusive. A single range applies to both sides.
The proof models Python 3.10 with normal imports, ordinary pytest
fixtures, assertions enabled and a usable event loop. Python 3.9 is a
separate control. The analyzer host version never chooses a branch.
All source was read as data.

## One driven decorator

1. `tests/retry_test.py:4–5` imports the version flag and public
   bindings. `riprova/__init__.py:2,6–7` supplies `retry`, the strategy
   exports and the async class. `strategies/__init__.py:2,7–11` imports
   `ConstantBackoff` and enumerates the wildcard exports.
   `constants.py:5–6` sets the 3.4 and 3.5 minimum flags. Both are true
   in both scenarios. The skip at test line 54 therefore does not apply.
2. `test_retry_async` gets the loop at 56–57 and marks the local
   function at 62–69. The fixture at `tests/conftest.py:4–10` supplies
   the mock constructor. Lines 71–73 provide a retry notifier and a
   constant strategy with interval 0.2 and ten retries. The timeout
   defaults to 0 at `riprova/retry.py:23`. The factory checks whether
   that argument is callable at 13–20 and 135 and returns the decorator.
3. Test line 75 binds 4 to the first parameter with
   `functools.partial(coro, 4)`, explicitly marks the partial with
   `asyncio.coroutine` and passes it to the decorator. The outer marker
   matters for [coroutine recognition in CPython 3.10](https://github.com/python/cpython/blob/v3.10.0/Lib/asyncio/coroutines.py#L114-L167).
   `retry.py:6–8,106–117` binds the async class, accepts the callable,
   chooses `AsyncRetrier` and keeps timeout 0. Lines 119–132 return
   the ordinary forwarding function.
4. Test line 76 invokes that function with 2 and hands its result to
   `loop.run_until_complete`. Lines 122–126 construct a new retrier
   with the selected strategy, timeout 0, both evaluators None,
   the notifier and no extra options. At 129 the call is equivalent
   to `retrier.run(marked_partial, 2)`. This creates an awaitable. The
   surrounding driver is what enters the body. A bare call would not
   suffice. If the original function eventually runs, its inputs are
   `times=4` and `x=2`. The proof stops earlier.
5. In `riprova/async_retrier.py`, base 106–143 and head 108–145
   validate the timeout, obtain the event loop at 121 → 123 and
   store `timeout or None` at 127 → 129. Thus 0 becomes None. The
   notifier is adapted at 135 → 137 and the strategy bound at
   137 → 139. `AsyncRetrier.run` spans 240–273 → 242–281. Its
   coroutine check at 258 → 260 passes. The strategy reset at
   262 → 264 restores pending retries from the configured count
   (`strategies/constant.py:35–49`). Lines 265–266 → 267–268 clear
   error and attempts.

## Exact timeout arguments

Let `inner` stand for the coroutine object made by
`self._run(coro, *args, **kw)`. For this caller the expanded expression
is `self._run(marked_partial, 2)`. The bound partial retains 4.
Constructing that object does not execute its body. The head imports
`PY_310` at line 9 from `riprova/constants.py:7`, where it is exactly
`sys.version_info >= (3, 10)`. Head line 271 tests it. Base has no
such guard.

| Scenario | Base 269–273 | Head | What is established |
| --- | --- | --- | --- |
| Python 3.10 | `await asyncio.wait_for(inner, None, loop=self.loop)` | 272–275, `await asyncio.wait_for(inner, None)` | Both call sites are reached. Base raises TypeError at argument binding. Head accepts the arguments. |
| Python 3.9 | Same three arguments | 277–281, `await asyncio.wait_for(inner, None, loop=self.loop)` | The new guard selects the original effective call. No evidence upgrade. |
| Unknown or unsupported | No branch assumption | No branch assumption | Keep the previous report. |

[Python 3.9](https://docs.python.org/3.9/library/asyncio-task.html#asyncio.wait_for)
accepts the keyword. [Python 3.10](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.wait_for)
removed it. In base on 3.10, argument evaluation has created the inner
coroutine but the rejection prevents this call from starting it.
In head the proof leaves `inner_started` unknown. It makes no claim
about scheduling, cancellation, the first task attempt, notifier counts,
deadline expiry or assertions after the driver. The [legacy marker](https://docs.python.org/3.10/library/asyncio-task.html#asyncio.coroutine)
also limits the scenario to before Python 3.11.

## Direct calls and the context helper

In `tests/async_retrier_test.py`, lines 4–11 import the API and the
receiver class. The checked 3.5 guard selects the fixture at 14–29,
which returns a setup function that returns the native async task.
The driver at 31–33 calls `run_until_complete`. Each receiver is
constructed locally. Calls below pass the shown operands through to
`_run` with the same two timeout-call shapes as above, substituting the
actual second argument. All lines here are identical in both revisions.

| Test suffix after `test_async_retrier_` | Construction | Drive | Inner operands | Timeout |
| --- | ---: | ---: | --- | --- |
| `run_success` | 80 | 83 | task from coro(0), 2, 4, foo=6 | None |
| `run_valid_retries` | 94 | 95 | task from coro(4), 2, 4, foo=6 | None |
| `evaluator` | 111–112 | 114 | task from coro(4), 2, 4, foo=6 | None |
| `evaluator_error_default` | 133–134 | 137 | task from coro(4), 2, 4, foo=6 | None |
| `cancelled_error` | 154–155 | 158 | local async coro at 149–152, 4 | None |
| `run_max_retries_error` | 171–172 | 175 | task from coro(10), 2, 4, foo=6 | None |
| `run_max_timeout` | 188–189 | 192 | task from coro(10), 2, 4, foo=6 | 0.25 |
| `context_manager` | helper 7–8 | helper 20 then 14 | coro(10), 2, 4, foo='bar' | 0.25 |

The context test at 209–211 imports and calls the function of the same
name in `tests/async_retrier_context.py`. This helper is outside test
discovery. It receives both fixtures and the driver. Line 20 drives
`run_context()`. Line 11 checks the identity returned by `__aenter__`
(base 275–276, head 283–284), then 14 awaits the instance method.
The graph retains the original two calls through the helper and its
nested function. The new edge originates at the actual await on line 14.

### Bypasses

* The old first pick is `test_async_retrier_assestion_error` (upstream
  spelling) at 71–75. It passes a string then −1 in two separate
  assertion contexts. The type check at 117 → 119 rejects the first.
  The sign check at 118 → 120 rejects the second. Neither constructs
  a usable instance or calls `run`. The defaults and custom tests
  inspect construction, and `istimeout` queries a different method.
* `tests/retry_test.py:21–38` constructs three ordinary wrappers
  around functions returned by `task`. Lines 24, 30 and 36 call them
  independently. Lines 41–51 use bare `@retry` on a regular function.
  The overloaded first argument takes the direct-decoration branch
  at `retry.py:135`. Both forms choose the synchronous `Retrier` at
  112–114. Neither drives the edited async method.
* All these tests retain conservative recommendations. The change
  upgrades resolved calls only. Constructor validation still occupies
  slot ten via the test module and changed constants module.

## Rank and coverage

The prior decorated path went through `riprova/retry.py::<module>` to
`riprova/constants.py::<module>` at 38. The direct callers had the
same score via the async test module. The new one-hop paths terminate
at `riprova/async_retrier.py::AsyncRetrier.run`. Nine distinct incoming
callers give 90 − 10 + 9 = 89. The three-hop context path scores 69.
Stable IDs order equal scores. There are no direct test edits here.

| K | Newly selected | Displaced | Draft affected before → after | Misses before → after |
| ---: | --- | --- | ---: | ---: |
| 1 | cancelled_error | assestion_error | 0 → 1 | 9 → 8 |
| 3 | evaluator, evaluator_error_default | assestion_error, context_manager | 2 → 3 | 7 → 6 |
| 5 | evaluator, evaluator_error_default, run_max_retries_error, run_max_timeout | assestion_error, context_manager, custom, defaults | 2 → 5 | 7 → 4 |
| 10 | run_success, run_valid_retries, `tests/retry_test.py::test_retry_async` | custom, defaults, istimeout | 6 → 9 | 3 → 0 |

Short names above use the direct-call table's prefix and file.
The context test becomes a miss at 3 and 5 and ranks ninth. All nine
affected tests remain selected without a cap. [Full IDs and changes in
miss sets](PICKS.md) include the inherited differences too.

## Fresh retry policy dispatch

The [python-aioretry pair](aioretry_policy.json) compares
[577d6ee](https://github.com/kaelzhang/python-aioretry/commit/577d6ee65ea5d4665275f52e6836499731d08cbb)
and [c48f920](https://github.com/kaelzhang/python-aioretry/commit/c48f920842aa092133b3430242b000139e2dfbd6).
The unchanged public import in `test/test_aioretry.py:4–6` uses
`aioretry/__init__.py:3–9`. In `aioretry/retry.py` the factory at
158–193 → 166–201 returns a decorator. The inner wrapper at 178–189
→ 186–197 awaits `perform` with the resolved policy.

* `test_abandon` spans 190–203 → 229–242. It awaits its decorated
  target at 203 → 242. The captured flag is true and the target
  raises. Inside `perform`, the await at 112 → 114 enters the handler.
  Base 120 calls the policy and immediately unpacks a tuple. Head 122
  calls it, then 124–128 checks awaitability and unpacks the synchronously
  returned pair. For the first failure that pair is False and 0.1.
  This unchanged caller reaches the changed dispatch on both sides.
* `test_success` at 25–32 → 64–71 awaits the target with 1. The
  assertion holds, the target returns 1, and `perform` exits before the
  policy call. The two successful instance tests bypass the handler too.
  The invalid string-policy test raises during lookup before `perform`.
* `test_simple` is the only directly edited test. Its added failing
  instances exercise ordinary, coroutine and custom awaitable policies.
  The incorrect-arity control `test_retry_policy_raises` reaches the
  edited invocation and fails before the awaitability check. The
  [draft rationales](labels.json) distinguish these observations.

All arms rank the edited test first at 90 and give the other eleven
tests the same changed-test-module fallback at 50. The affected caller
ranks second and the successful bypass tenth. Excluding the edited
definition moves them to first and ninth. At K=5 in this unchanged
pool, `test_error_usage` takes a slot while three positives remain
outside the budget. The new candidate requires an instance timeout
call and finds no such change. The first result shows no transfer.

# Where retry policy evaluation stops

The [pinned python-aioretry snapshots](../async-dispatch-v1/aioretry_policy.json)
compare [577d6ee](https://github.com/kaelzhang/python-aioretry/commit/577d6ee65ea5d4665275f52e6836499731d08cbb)
with [c48f920](https://github.com/kaelzhang/python-aioretry/commit/c48f920842aa092133b3430242b000139e2dfbd6).
All spans are inclusive, base → head. Test lines refer to
`test/test_aioretry.py` and library lines to `aioretry/retry.py` unless
specified. The analysis assumes Python 3.10, normal import and pytest
setup, enabled assertions and a working asyncio driver without cancellation.
No upstream code ran. The [twelve original labels](../async-dispatch-v1/labels.json)
remain drafts.

## The first failure of test_abandon

1. The import at test 4–6 resolves via `aioretry/__init__.py:3–9`.
   The package exports the factory at 158–193 → 166–201.
   The local policy at test 192–193 → 231–232 shadows the module
   function at 9–10. This distinction changes the first delay.
2. At test 195 → 234 the captured flag is true. The decorator at
   197 → 236 receives the local function with no hook. Its inner
   function at library 177–191 → 185–199 captures the original target
   and returns `wrapped` at 191 → 199. The later `await run()` at test
   203 → 242 drives that wrapper with no arguments.
3. The lookup at library 181 → 189 returns the callable unchanged at
   145–146 → 153–154. The conditional hook lookup is skipped. The
   wrapper awaits `perform` at 179–189 → 187–197. The first target
   await at 112 → 114 reaches test 199–200 → 238–239 and raises
   `RuntimeError('boom')`. The exception handler creates
   `RetryInfo(1, fne, time.monotonic())` at 115 → 117. Its constructor
   at 40–48 stores the failure count, exception and clock reading.
   No clock value is needed for this decision.
4. Library 120 → 122 invokes the captured function with that object.
   Test 193 → 232 compares 1 with 3 and multiplies 1 by 0.1.
   The returned pair is **(False, 0.1)**. The module function would
   instead compute (False, 0.0).

| Operation | Base | Head |
| --- | --- | --- |
| Invoke the policy | 120, returns a pair | 122, binds the returned pair |
| Inspect the return value | Absent | 126, `inspect.isawaitable` returns false |
| Await the policy result | Absent | 125 skipped, line 127 supplies the pair |
| Unpack | 120, succeeds | 124–128, succeeds |

The conditional at 126 runs before choosing the expression on line
125 or 127. The changed awaitability check is reached even though
the first decision is identical. This proof ends at unpacking. Later
sleep, elapsed time, retries and eventual abandonment are outside it.

## No return value in test_retry_policy_raises

Test 241–242 → 280–281 defines a local policy with zero parameters.
The decorator at 244 → 283 binds it. The await at 250 → 289 drives
the same factory path. The target raises at 246 → 285 and the first
failure again supplies one argument to library 120 → 122.
[Python argument binding](https://docs.python.org/3.10/reference/expressions.html#calls)
raises TypeError before the body can return its literal tuple.
The exception handler at 121–123 → 129–131 warns and re-raises.
**Only the invocation is reached.** No result is inspected, awaited
or unpacked on either side. The separate authored `raises` case
accepts the argument and raises in the body. It also ends at invocation.

## Bypasses and direct evidence

* In `test_success` (25–32 → 64–71), the target receives 1, the
  assertion succeeds and the return at 30 → 69 completes the
  await at 112 → 114. Neither handler runs. The successful instance
  tests at 35–45 → 74–84 and 68–81 → 107–120 also return 1, with
  a callable and a method name respectively.
* In `test_error_usage` (159–169 → 198–208), the decorator holds
  the string `'_retry_policy'`. The await at 169 → 208 supplies no
  receiver. While evaluating the arguments for `perform`,
  `get_method` at 140–155 → 148–163 raises at 149–151 → 157–159.
  Neither `perform` nor the target is entered. The proof records this
  earlier exit separately from first-try success.
* `test_simple` (13–22 → 30–61) remains a direct test edit. Its
  original successful target and the extra successful calls at head
  38, 41 and 44 never invoke a policy. Head 46–57 then defines
  `FailOnce`. Lines 59–61 construct three independent instances.
  Each first attempt sets its flag and raises. The string lookup
  returns the function stored on that instance. At 59 the policy
  at 9–10 immediately returns (False, 0.0). At 60 the async function
  at 13–14 returns a coroutine whose body delegates to 9–10 when
  awaited. At 61 the function at 26–27 constructs the object at
  17–23. Its `__await__` yields once and delegates after resumption.
  Both awaitable results take 126 → 125 before unpacking. Those
  head-only calls are manual source observations. The graph keeps
  the existing zero-hop path at score 90.

The [Python awaitable protocol](https://docs.python.org/3.10/reference/datamodel.html#awaitable-objects)
and [isawaitable](https://docs.python.org/3.10/library/inspect.html#inspect.isawaitable)
distinguish calling a function from driving the returned object.
The two authored awaitable cases exercise this distinction bilaterally.
In base the native coroutine and the class with only `__await__` both
fail at attempted iterable unpack. Neither body runs. Head inspects,
awaits and unpacks (True, 0.5). The receipt records the assignment
span even for a failed unpack, with `unpacked=false` and `pair=null`.

## Other retained evidence

Five more unchanged affected tests keep their module paths. The small
proof excludes hooks, delegation to a test helper and instance dispatch.

| Test suffix | First relevant observation, base → head |
| --- | --- |
| `before_retry_fails` | 187 → 226 drives the failure at 183 → 222. The global policy returns before the hook raises at 178 → 217. |
| `error_normal_before_retry` | 151 → 190 drives the helper with false. The empty errors list makes 112 → 151 raise before the hook. |
| `error_async_before_retry` | 156 → 195 drives the same helper with true. The callback difference follows the policy decision. |
| `recursive` | 65 → 104 drives a fresh instance. Incrementing zero to one reaches 61 → 100. The bound policy returns (False, 0) at 54 → 93. |
| `retry_policy_on_exceptions` | 233 → 272 first reaches ValueError at 227 → 266. The local policy selects (False, 0.1). A later call at 236 → 275 reaches KeyError and selects (True, 0). |

## What changed in the ranking

The two new edges run from the actual test await to
`aioretry/retry.py::retry.wrapper.wrapped`. The original call edge from
that wrapper to `aioretry/retry.py::perform` completes each path.
One caller of `perform` gives 90 − 2 × 10 + 1 = 71. Both tests
previously had the 50-point changed-test-module fallback. All other
evidence stays unchanged.

In the unchanged pool `test_retry_policy_raises` rises from eighth
to second. It enters the five picks, displacing `test_error_usage`.
The former fourth pick `test_error_normal_before_retry` moves to fifth
on its original fallback. The additional proved test occupies slot
two. At K=3 it displaces `test_error_async_before_retry`. In the
whole head it displaces `test_before_retry_fails` at K=3 and
`test_error_normal_before_retry` at K=5. These three exchanges
replace one affected test with another. Neither pool changes
membership at K=1 or K=10. [Every pick and missed ID](PICKS.md)
and [all draft metrics](BUDGETS.md) are recorded separately.

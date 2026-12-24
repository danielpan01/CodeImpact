# Instance and delegated policy calls

This is a regression trace of [python-aioretry](../retry-policy-v1/TRACE.md).
All line pairs below are **base → head**, one-based and inclusive. The
source was parsed as data. The labels identify dependencies, without
predicting test failures.

## Common source path

In `test/test_aioretry.py` the import at 4–6 goes through
`aioretry/__init__.py` 3–9 to `aioretry/retry.py`. The factory at
158–193 → 166–201 returns a decorator whose result is the coroutine
function `retry.wrapper.wrapped` at 178–189 → 186–197. An await drives
the call into 179–189 → 187–197. The policy lookup at 181 → 189 uses
`get_method` at 140–155 → 148–163. A callable passes through. For a string,
`args[0]` must exist and ordinary attribute lookup must resolve uniquely.
The conditional hook lookup at 183 → 191 runs only when configured.

`perform` at 101–137 → 103–145 awaits the attempt at 112 → 114. The first
failure constructs info with fails equal to one at 115 → 117. The base
invokes the policy and tries to unpack its result at 120. The head invokes
at 122, inspects a returned object at 126, optionally awaits at 125 and
attempts unpacking at 124–128. Successful synchronous pairs bypass 125.
A hook call at 130 → 138 requires a successfully unpacked non-abandon
decision and a configured hook. The evidence stops at that call.

## A. Instance identity

- `test_recursive` awaits a fresh A at 65 → 104. The decorator at 56 → 95
  names the bound method at 53–54 → 92–93. Incrementing zero at 58 → 97
  makes the comparison at 60 → 99 true. The exception at 61 → 100 reaches
  the policy returning (False, 0). No inference about a thousand attempts
  is necessary.
- `test_retry_policy_on_exceptions` sets the failure flag false at
  216 → 255 during construction at 231 → 270. The keyword at 218–220 →
  257–259 binds the local policy at 208–212 → 247–251. The first await
  at 233 → 272 passes True. The method sets the flag at 226 → 265 and
  raises ValueError at 227 → 266. The KeyError check fails at 209 → 248,
  giving (False, 0.1) at 212 → 251. The later call at 236 → 275 would
  select the KeyError branch if reached. There is no second call edge for
  it because this proof does not follow the sleep and retry.
- `test_success_instance_normal_rp` at 45 → 84 and
  `test_success_instance_str_rp` at 81 → 120 each construct A with n equal
  to one. The former supplies a callable, the latter resolves a bound
  method. Returns at 43 → 82 and 79 → 118 bypass the decision. Their
  original recommendations survive the full pair with other edits.

The instance proof allows a local class with ordinary lookup, a single
decorated entry and at most two fresh constructions. A constructor can
store one supplied callback directly. Each construction retains its own
binding. The driven receiver chooses which policy is used. One simple
alias or an unambiguous module partial with one unused, positional constant
is supported. The latter uses the analyzer's partial resolver followed by
an explicit two-argument signature check. Inheritance, custom lookup,
rebinding, competing writes, uncertain arguments and a third construction
decline. These controls use a relocated provider and authored callers.

## B. Helper and hook order

- `test_error_async_before_retry` at 156 → 195 and
  `test_error_normal_before_retry` at 151 → 190 await the same
  `run_retry` at 84–146 → 123–185. True selects the coroutine hook at
  88–94 → 127–133, False the ordinary hook at 97–103 → 136–142. Each
  helper starts with an empty list at 85 → 124. At 116 → 155 the awaited
  wrapper from 105 → 144 drives the length read at 107 → 146. Zero
  bypasses the return for four and reaches the raise at 112 → 151.
  The module policy at 9–10 in both revisions returns (False, 0.0)
  because the failure count is one. No hook has appended to the list yet.
- `test_before_retry_fails` sets its flag at 174 → 213. The wrapper
  from 180 → 219 runs at 187 → 226. Its failure at 183 → 222 reaches
  the same policy. The hook at 176–178 → 215–217 can raise only after the
  tuple decision. The proof does not claim successful completion.

A plain await of one undecorated helper is supported. The two helper
tests retain separate test → helper edges. Their shared helper → wrapper
edge has one call site in each revision. Direct instance and hook calls
instead add test → wrapper edges. Every path ends with the original
wrapper → perform edge. The import, decorator, construction or lexical
call, lookup and dispatch sites are checked on each side. An existing
frozen witness in the same analysis can supply the verified provider
range. Index validation recomputes the full contract independently.

The offline target is Python 3.10 with normal pytest execution and
assertions enabled. A verified `sys.version_info >= (3, 10)` can select an
await instead of an early return. Other target versions, unknown guards,
undriven coroutine objects and deeper delegation stay conservative.
A malformed short tuple reaches unpacking but yields no decision. A
coroutine result or a custom awaitable with a bare yield and a constant
pair fails legacy unpacking. Only the head drives the result. An arity
failure reaches invocation without a policy body. A synchronous policy
raise has a body site and no returned value.

## Observed effect

The frozen entry failed 14 positive assertions covering the two slices
and the historical pair, plus three assertions for hook order and bypass
recording. The successor passed all 32 tests in
`tests/test_transfer_dispatch.py`. Among the 36 authored dispatch cases,
A resolves five and B seven. One helper with an aliased callback needs
both. The remaining cases preserve the previous path.

On python-aioretry, A strengthens two recommendations and B strengthens
three. These five improvements add four call edges. The direct paths
score 71 and the delegated paths 61 under the original formula. The
combined unchanged top five become `test_abandon`, `test_before_retry_fails`,
`test_recursive`, `test_retry_policy_on_exceptions` and
`test_retry_policy_raises`. Both helper tests move below that cutoff.
All five picks are draft affected in both the frozen and combined results.
No measured budget adds an affected slot over frozen on this case. The
original direct edit of `test_simple` remains the whole-head first pick.

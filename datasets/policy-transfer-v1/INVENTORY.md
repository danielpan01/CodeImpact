# Which tests miss a budget?

Run `.venv/bin/python -m scripts.transfer_inventory` from the repository
root to verify [the exact ID ledger](inventory.json). It reads the
[281-case policy result](../retry-policy-v1/first-result.json) and the
[three fixed-budget cases](../fixed-budget-v1/first-result.json) under
their separate archived engines. Hashes are embedded. It reconstructs
descending score and ascending stable ID order, spends each K separately
per case, and checks against the receipts. The archived budget gate scored
only unchanged tests. Its whole-head view here restores direct edits from
the same receipt. Cases with identical inventory rows share `both`.

Every K lists missed affected IDs and their evidence gap, plus unaffected
and uncertain IDs consuming slots. Where affected IDs changed, `shipped`
and `async` list the affected entrants and those displaced by frozen policy.
For the separate budget archive, `resolved` compares against dropping
fallbacks, retaining direct edits in whole-head. A zero slot change with
affected entrants means those entrants replace other affected picks.
An unaffected pick alone does not establish displacement. The original
receipts retain the paths, source spans and exact full order.

| Frozen policy pool | K | Misses | Receiver unresolved | Operation unproved | Later bypass, setup unproved | Rank only | Unaffected picks | Uncertain picks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole head | 1 | 194 | 2 | 133 | 33 | 26 | 25 | 177 |
| | 3 | 166 | 2 | 121 | 32 | 11 | 51 | 309 |
| | 5 | 149 | 2 | 110 | 30 | 7 | 70 | 310 |
| | 10 | 112 | 0 | 87 | 25 | 0 | 113 | 313 |
| Unchanged | 1 | 190 | 2 | 133 | 33 | 22 | 25 | 177 |
| | 3 | 163 | 2 | 120 | 32 | 9 | 52 | 309 |
| | 5 | 145 | 2 | 108 | 30 | 5 | 70 | 310 |
| | 10 | 110 | 0 | 85 | 25 | 0 | 114 | 312 |

The denominators are 266 and 258 draft affected respectively, counting
authored cases and projections as well as real changes. All are selected
uncapped. These counts diagnose the suite, including repeated cases and
uncertainty controls. The categories describe the winning evidence.
`rank_only` has a direct or resolved path below K. `unresolved_receiver`
identifies the two source-audited python-aioretry class cases below.
Backoff's prior `setup_only` drafts with a fallback identify a separate
gap. The setup runs but the later decision or write does not. The remaining
fallbacks have no operation proof in the witness. That last category can
include additional binding problems. No root cause is inferred solely from
the existence of a module edge.

In the separate fixed-budget archive the unchanged misses at K=1/3/5/10
are **36/32/28/19 of 38**. Of the 19, seven resolved calls rank below ten,
four lack an operation path and eight have **no recommendation**.
All eight unselected tests are in pyproject-hooks' `test_hook_fallbacks.py`.
For example the wheel lookup reaches the default runner but the resource
handed to the child process cannot be tied to that revision's script.
By contrast seed-isort-config's first pick `test_exclude` has a valid
score-90 call to main. Its empty directory bypasses the settings read.
See the [subprocess and settings audit](../../docs/FIXED_BUDGET_RANKING.md).

## Order of work

1. **Identify the policy.** In [python-aioretry](../async-dispatch-v1/aioretry_policy.json),
   `test/test_aioretry.py` has unchanged ranks 7 and 8 at 50 via its own
   changed module. In `test_recursive`, the string at 56 → 95 binds
   the method at 53–54 → 92–93 on the instance at 65 → 104. The counter
   starts at zero and the first increment and comparison at 58–61 → 97–100
   raise before 1,000. The first pair is (False, 0). In
   `test_retry_policy_on_exceptions`, the decorator at 218–220 → 257–259
   captures the local callable at 208–212 → 247–251. Construction at
   231 → 270 sets a false flag. At 233 → 272 the true argument takes
   the first ValueError, giving (False, 0.1). The later KeyError call
   at 236 → 275 needs the earlier await to complete. A first failure
   suffices for policy reachability.
2. **Follow the driver and stop at the reached operation.** The two
   `test_error_*_before_retry` awaits at 151/156 → 190/195 supply opposite
   flags to `run_retry`. Both start with an empty error list. The decorator
   at 105 → 144 and await at 116 → 155 lead to length zero and the raise
   at 112 → 151. The callback choice affects later behavior. Likewise
   in `test_before_retry_fails` the target raises at 183 → 222 and
   policy dispatch precedes the failing hook at 178 → 217. In
   `aioretry/retry.py`, the target await at 112 → 114 precedes policy
   invocation at 120 → 122. Only head inspects the returned object at
   126. [The two frozen resolved callers](../retry-policy-v1/TRACE.md)
   score 71. The zero-parameter policy in `test_retry_policy_raises`
   stops at argument binding. At unchanged K=5 it displaces
   `test_error_usage`, gaining a slot. At unchanged K=3 it instead
   displaces the affected async hook case. Whole-head K=3 and K=5
   trade out `test_before_retry_fails` and the normal hook case
   respectively. The direct `test_simple` stays first. This is why
   precise evidence and coverage need separate counts.
3. **Audit exits only after checking competing evidence.**
   `test_success` returns 1 at 30 → 69. `test_error_usage` supplies
   no receiver at 169 → 208 and fails in `get_method` at 149–151 →
   157–159 before entering `perform`. Neither exit invalidates the
   separate changed test module registration or proves equivalent
   package initialization. Withholding needs a stricter edit boundary.

## Other regression controls

Single ranges apply to both revisions. All source observations are static.

* [Riprova](../async-dispatch-v1/TRACE.md) illustrates ranking after
  resolution. `tests/retry_test.py:75–76` drives a marked partial.
  `AsyncRetrier.run` reaches `wait_for` at 269–273 → 272–275 on 3.10.
  Dropping the loop keyword changes argument binding. Starting the inner
  coroutine remains unproved. Equal score 89 puts this test eighth.
  The constructor-only test at `tests/async_retrier_test.py:71–75`
  fails validation at 117–118 → 119–120. Its constants fallback scores
  38 and takes slot ten after all nine affected tests.
* [Backoff give-up](../retry-wrappers-v1/TRACE.md) reaches the third
  KeyError via the ordinary call at 130 and async await at 100. Even
  `test_on_exception`, which succeeds on attempt four, exercises the
  changed builder at `_decorator.py:203–215 → 206–219`.
  [Backoff limits](../retry-cells-v1/TRACE.md) changes locals to
  captured writes at `_sync.py:82–83 → 79–81`. The two async controls
  at 100 and 564 keep locals at `_async.py:121–122` yet depend on
  edited dispatch. Both Backoff changes fill 1/3/5/10 affected slots
  in both pools. E.g. the ordinary literal and supplier call paths in
  the limits case replace the affected async iterable and cancellation
  tests at five. No additional slot is gained.
* [Cachetools](../returned-wrappers-v1/TRACE.md) resolves two locked
  misses at `decorators.py:39 → 40`. At K=5 the typed and unbound
  mixin tests displaced from `tests/test_func.py` still exercise
  `func.py:69 → 70`. At K=10, `test_locked_nospace` is displaced
  despite a miss at `tests/test_method.py:164` reaching a distinct
  `cachedmethod` insertion at `decorators.py:83 → 84`. The other
  displaced test uses no cache. Net affected gain at ten is one.
* [Humanize](../formatter-exports-v1/TRACE.md) has 1/2/2/3 affected
  picks of 12. The short interval in the third pick `test_i18n`
  returns at `time.py:170–171`, before the grouping call at 220 used
  by the 1,234-year test. `activate` still supports a score-40 module
  path. The two resolved tests reach `number.py:169 → 171`. Ten other
  affected tests still have only conservative witnesses.

# Decorator setup and retry decisions

## Backoff give-up regression

The [original pair](../returned-wrappers-v1/backoff_giveup.json)
compares `4a4b5658abc1c168c75731c842379f1e06ac662a` with
`bc33cbbf41f1d6d78bbf6145e8bdf93ed7d16b6b`. The
[original drafts](../returned-wrappers-v1/labels.json) cover all 59
definitions. In this section S means `tests/test_backoff.py` and A
means `tests/test_backoff_async.py`. A single location applies to both
revisions. Arrows give base → head. All paths below come from source
inspection under ordinary Python and pytest behavior.

### Two callers and the returned functions

* **S, test_on_exception_max_tries, 117–132.** The package import at
  13 binds backoff. Line 118 replaces time.sleep with a no-op. At 120
  the test supplies expo, KeyError, jitter=None and max_tries=3.
  Decoration applies the returned function to the ordinary target
  at 121–126. Line 128 makes a fresh empty log. The call at **130**
  supplies the log, ten and an unused foo keyword in a KeyError context.
* **A, test_on_exception_max_tries, 86–102.** Import at 4, asyncio
  marker at 86, and the patch at 88 to the coroutine at 11–12 allow
  the same argument path. The call at 90 decorates the coroutine at
  91–96. The list at 98 starts empty. The await at **100** drives the
  returned coroutine with the same arguments. A plain construction
  of the coroutine would supply no such evidence.

`backoff/__init__.py:15` explicitly imports on_exception from
_decorator and 21 lists the name. Line 17 supplies expo and constant.
The factory at `backoff/_decorator.py:123–218 → 123–222` introduces
the true default at head 133. It returns decorate at 218 → 222.
Applying decorate (180–215 → 183–219) prepares the logger, configures
handlers and uses asyncio.iscoroutinefunction at 198–201 → 201–204.
The ordinary target selects _sync.retry_exception and the coroutine
selects _async.retry_exception. The builder call at **203–215 →
206–219** passes the new option at head 217. The decorator returns
the built retry function. The decorated local name now calls this
wrapper, which captures the original target.

| Operation | backoff/_sync.py | backoff/_async.py |
| --- | --- | --- |
| Builder | 81–133 → 81–135 | 116–186 → 116–188 |
| Wrapped definition including functools.wraps | 87–132 → 87–134 | 130–185 → 130–187 |
| Return the wrapper | 133 → 135 | 186 → 188 |
| Evaluate limits and initialize wait | 91–97 | 134–140 |
| Increment before calling target | 99 | 142 |
| Call or await target | 110 | 153 |
| Limit test and give-up handlers | 112–117 | 155–161 |
| Old raise → new choice | 118 → 118–120 | 162 → 162–164 |
| Actual default path in head | 118 then 119 | 162 then 163 |
| Explicit false in head | 118 then 120 | 162 then 164 |
| Separate iterator exhaustion | 122–124 → 124–126 | 166–168 → 168–170 |
| Sleep or await sleep | 128 → 130 | 181 → 183 |

The helper at `backoff/_common.py:17–18` leaves the integer limit
and absent time limit intact. The default giveup predicate returns
false. The async builder converts synchronous predicates and handlers
to awaitable calls at 10–21 and 121–124. The default logger and
handler lists come from _common at 51–83. On exceptions, 87–112
formats and logs backoff or give-up events. No user callback intervenes
here. The handler loops are at _sync 10–20 and _async 24–37. Sleep
is stubbed, and elapsed time is immaterial with max_time=None.

| Attempt | Length entering target | Target effect | Wrapper result |
| ---: | ---: | --- | --- |
| 1 | 0 | Append one KeyError and raise it | Limit false. Wait 1 and retry. |
| 2 | 1 | Append another KeyError and raise it | Limit false. Wait 2 and retry. |
| 3 | 2 | Append a third KeyError and raise it | Limit true. Notify give-up handlers and re-raise. |

The success check needs length ten **before** appending. It cannot
succeed on these three calls. The generator at _wait_gen 7–29 yields
1 then 2 via _common 21–48. There is no jitter or exhaustion. Both
tests expect KeyError and assert length three at S132 and A102.
The third failure reaches the changed decision in both wrappers.
The default retains the observed exception.

### Explicit false, earlier success and exhaustion

The directly changed test_on_exception_giveup definitions at S263–292
→ 263–297 and A237–267 → 237–272 use constant zero intervals,
max_tries=3 and targets that always raise ValueError. The inner
_save_target helper in tests/common.py returns the same function.
The base calls at S279 and A254 expect ValueError. In head, the
two parameterizations pass the flag at S274 and A247. With true,
the calls at S282 and A257 reach the re-raise. With false, the
calls at S284 and A259 reach return None. The tests require a normal return there
and do not compare the returned value to None. The existing direct
test witnesses remain first and second. The authored retry-false
control isolates the later edit by keeping a flag-accepting builder
on both sides.

For test_on_exception, S83 and A51 omit the retry limit. At S92
and A60 the threshold is three. Three errors precede success on the
fourth invocation. Expo supplies 1, 2 and 4 before full jitter, and
patched sleeps impose no timing condition. The success return at
_sync 132 → 134 or _async 185 → 187 skips the edited decision.

For test_on_exception_constant_iterable, S142–150 and A113–121
supply constant with (1, 2, 3), fresh list append handlers and an
always-raising target. The call at S154 or await at A125 fails four
times. The iterator in _wait_gen 50–64 has only three values.
On failure four, next at _common 27 raises StopIteration. The
separate handler calls on_giveup once and raises the original error
even though the new flag check was never reached. A give-up event
alone therefore cannot prove that the decision ran.

### Which tests still depend on setup?

These are **all 16** setup-only drafts on the original full change.
Each applies the edited exception builder. The first two rows gain
precise setup evidence. All other rows keep their independent
changed-test-module evidence.

| Name | S span | A span | Why the later choice is bypassed |
| --- | --- | --- | --- |
| test_on_exception | 80–93 | 47–61 | Fourth attempt succeeds |
| test_on_exception_constant_iterable | 135–158 | 105–129 | Wait exhaustion |
| test_on_exception_tuple | 96–114 | 64–83 | KeyError and ValueError precede success |
| test_on_exception_success | 221–260 | 194–234 | Success after two backoffs |
| test_on_exception_success_random_jitter | 161–188 | 132–160 | Same success with random jitter |
| test_on_exception_success_full_jitter | 191–218 | 163–191 | Same success with full jitter |
| test_on_exception_success_0_arg_jitter | 430–473 → 435–478 | 451–495 → 456–500 | Same success with nullary jitter |
| test_on_exception_in_thread | 630–659 → 635–664 | — | Worker reaches success |
| test_on_exception_on_regular_function_without_event_loop | — | 642–664 → 647–669 | Ordinary target succeeds via the sync wrapper |

The other 16 positives include the two max-tries and two directly
edited give-up tests, callable limit and generator options, custom
predicates, coroutine give-up, logger cases and exception rows of
test_event_log_levels. The latter also has predicate rows. The
[original rationales and spans](../returned-wrappers-v1/labels.json)
remain authoritative. Unsupported callbacks or dispatch keep fallback
evidence even when manual review can establish the operation.

S17–29 and A15–28 use on_predicate at S20 and A19. Their calls at
S27 and A26 reach the separate predicate factory (_decorator 27–120)
and retry_predicate (_sync 23–78 and _async 40–113). Neither
exception edit runs. Even test_on_exception_coro_cancelling uses
on_predicate at A598 → 603. All 18 selected bypasses retain their
prior evidence. Nine jitter and wait tests remain unselected.

## Ranking audit

The two directly edited tests retain score 90. Both references give
the six callers below score 50 through their own changed test module.
The successor adds four direct factory calls at the decorator
expressions and two calls to the indexed returned wrappers at the
later call or await. In each revision the edge names the actual
target definition and source operation. The proof separately records
the exact branch taken. The pre-existing local call edges and module
edges survive. The ordinary one-hop formula gives 80 plus four
distinct callers for the shared factory and 80 plus one for each
wrapper. Setup consequently ranks above the two decision callers.

| Definition | Old rank | New rank | New endpoint |
| --- | ---: | ---: | --- |
| S.test_on_exception | 4 | 3 | on_exception at S83 |
| S.test_on_exception_constant_iterable | 7 | 4 | on_exception at S142 |
| A.test_on_exception | 29 | 5 | on_exception at A51 |
| A.test_on_exception_constant_iterable | 32 | 6 | on_exception at A113 |
| S.test_on_exception_max_tries | 14 | 7 | _sync.retry_exception.retry at S130 |
| A.test_on_exception_max_tries | 36 | 8 | _async.retry_exception.retry at A100 |

Excluding direct edits subtracts two from these ranks. Every entrant
and displaced test in both populations is draft affected. For example,
at ten on the whole head, the last four rows enter. They displace
S.test_on_exception_callable_max_tries, S.test_on_exception_giveup_predicate,
S.test_on_exception_in_thread and S.test_on_exception_logger_default.
All four remain selected. [Exact picks and exits](PICKS.md) cover
both comparisons and both populations. The improvement is in evidence
and order. Affected counts remain 1, 3, 5 and 10.

## Fresh limit assignments

The first eligible [unmeasured pair](backoff_limits.json) compares
`ed15e03d68e3e6b9c035caf4e52e284dfbba39f6` with
`a2d0b627b99f3564933839137752a68cbd9f573a`. It comes from the same
project and has closely related callers. This limits what it can
establish about transfer. All 59 tests are unchanged.

* At backoff/__init__.py:18 the explicit decorator import survives.
  The exception factory at _decorator 105–190 → 98–177 changes
  configuration and dispatch at 161–187 → 154–174. The predicate
  factory at 18–102 → 16–95 changes similarly. The logger helper
  drops the Python 2 string compatibility alias. The initializer
  changes its version string and drops a Python 2 warning.
* The synchronous max-tries caller at tests/test_backoff.py:120,
  130 again decorates an ordinary function and drives three failures.
  In _sync 79–116 → 78–114 the old local limit assignments at
  82–83 become nonlocal writes at 79–81. The comparison at 96 → 94
  reads the respective bound limit. Both yield three on this call.
  A callable limit can be replaced by its value in the captured
  cell. No second invocation is assumed. The predicate wrapper at
  29–68 → 29–67 has the analogous change.
* The coroutine at tests/python35/test_backoff_async.py:90,100
  uses changed decorator setup, then bypasses the sync writes.
  Its async retry body at _async 119–165 survives. The comment on
  the asyncio import changes. Two regular-function tests in this file
  select the synchronous path at 626 and 650 even without a loop.
  The standalone jitter and wait tests exercise neither decorator.
* The [59 drafts](labels.json) distinguish 29 synchronous limit users,
  21 setup-only coroutine tests and nine bypasses. There is no edited
  raise_on_giveup decision or corresponding forwarding change here.
  The frozen proof declines. Both max-tries tests retain their
  test-module to package fallback. All three engines select 59 tests,
  including all 50 positives. There are no displacements or fresh
  affected gains.

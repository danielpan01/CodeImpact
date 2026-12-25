# Stage A source review

Ranges are one-based and inclusive. Every case file embeds both complete
supported Python trees, a recursive Git receipt, license text, discovery,
configuration and the two operation witnesses. The operation layer covers
those witnesses only. Dependency labels cover every head definition.
Assume normal test registration and isolated execution in the projects'
intended environments, successful fixture setup, and local mock or loopback
behavior as specified in the source. Nothing upstream was executed.

## A01 · [Tornado retry client](https://github.com/wpjunior/tornado-retry-client/commit/e485f50e147d3aad28971cd7067eb9609691d27f)

The function test at `tests/test_retry_client_function.py:32–39` yields
`http_retry` with `raise_error=False` and five default attempts. The
loopback app binds the error route at `tests/app.py:44 → 49` to a handler
setting 500 at 12–14. Assume the targeted Tornado version delivers a
response with an error via the future when raise_error is false. In
`tornado_retry_client/__init__.py`, base 98 → 59–61 → 63–69 → 71–81
and head 109 → 67–69 → 71–77 → 82–92 dispatch the callback. Attempt
1 is below 5. The old range check at 77–79 becomes a call at 83 to
79–80, where the first disjunct already succeeds. No custom 408 is
needed to reach this edit.

The default-client comparison at `tests/test_retry_client.py:28–32 → 29–33`
never fetches. It still runs the edited setUp that supplies (408,) and
reaches the assignment at head 35. Every function test enters the changed
status normalization. The new 408 test and an edited 422 test remain
direct edits. The package owns its callback, range check and rescheduling.

## A04 · [Resilient HTTP](https://github.com/pgnikolov/resilient-http/commit/8beb931c4c248d1b8dcfa34e3bdc5c142015a70b)

This is a synchronous 503/400 pair with local transports. In
`tests/test_retry.py:5–26` the fake request returns 503 unconditionally.
The session at `resilient_http/session.py:27–29,73–74,31–59` sees an
initially closed circuit, calls that session, then tests GET and attempt
0 of 3. In `retry_policy.py:38–50 → 53–69` the status is retryable. The
delay call at `session.py:89–91` reaches `retry_policy.py:55 → 74–75`,
where the head now checks the backoff callable before invoking it.
The policy installs the jitter wrapper at 24–28 → 32–36. No random
value or completed sleep is assumed. In `tests/test_http_errors.py:5–18`
the fake supplies 400, hitting the give-up branch at 47–49 → 66–68.
This bypass still reaches changed policy setup and validation. The
separate circuit test reaches changed state guards. Assume assertions
enabled. Both the retry loop and the delay policy are local.

## A06 · [rtry](https://github.com/tsv1/rtry/commit/45ccd9cd4d0fdaa1f19f2e502942c6c128d545ac)

`tests/test_retry.py:323–326 → 324–327` applies a 0.01 s timeout. The
partials in `rtry/__init__.py` bind a scheduler to Timeout, then the
timeout factory to Retry. In `_retry.py:68 → 74`, the non-None timeout
wraps the retry function. Calling it enters `_timeout.py:41 → 67`, then
24–27 → 50–53. On a main thread supporting SIGALRM, scheduling a new
event calls `_scheduler.py:42` with a nonempty queue. Lines 26–27
become 28, delegating to 24–25. This occurs before the test callback
or any alarm outcome. The attempts-only call at `test_retry.py:32–35`
takes the plain wrapper. This implementation owns both the retry wrapper
and the timeout schedule.

The scope treats import reordering and type-only changes with identical
bindings as neutral. Test modules register plain unittest classes. The
new TimeoutProxy export is exercised by direct edits and by context entry,
including zero-second timeouts. Inspecting wrapper metadata without calling
the wrapper bypasses the changed body. Untimed retry invocations and
rejected arguments also bypass the scheduler. The setup dependency here
is independent of whether a second attempt occurs.

## A07 · [Reqstorm](https://github.com/melihcolpan/reqstorm/commit/1d623f484752efb0dc7969ea8c5a2994cfaae778)

`tests/test_fetch_all.py:48–50` awaits fetch_all with retries=3 and
backoff=0.01. Its non-legacy arguments reach `reqt/_client.py:347–362`
in the base and 521–540 in the head. The latter now iterates _execute
with zero additional retry rounds. Lines 392–400 consume the first
stream. The unchanged fixture handler at `tests/conftest.py:39–46`
specifies two 503 responses followed by success for this key. Immediate
attempts at 154–184 → 254–289 remain distinct from the newly supported
outer rounds. Only dispatch is the operation witness. It precedes any
response or network assumption.

The direct stream comprehension at `tests/test_stream.py:6–9` skips
fetch_all on both sides but reaches revised options construction.
Legacy tests use the server or TLS fixture with changed AppRunner
configuration. Added tests are direct edits. The local loop, worker pool
and retry rounds are distinct from Tornado callbacks and from the
synchronous Resilient HTTP implementation.

## Scope and exclusions

A02's consumer delegates retries to previously measured Backoff. Its new
counter drives logging and the caller discards the new return. The separate
OAuth delay edit lacks an unchanged 429 caller. A04's newer leads lack a
separate bypass. A07's earlier documentation and shutdown edits do not
change retry dispatch. The ledger records the decisions, including unused
mechanical leads after four eligible projects. No selected project shares
the same retry provider. These draft source judgments await independent
review.

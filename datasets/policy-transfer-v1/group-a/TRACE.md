# Group A source review

[Method comparison](https://github.com/inyutin/aiohttp_retry/commit/39b2391)
is a retry decision on an unsuccessful HTTP response. All ranges below apply
to both revisions unless marked. The trace assumes normal pytest fixture and
local HTTP behavior. No upstream code ran.

- `tests/test_client.py:79–86` calls the helper at 28–38. It uses the App fixture,
  sets five attempts and enters a GET context for /internal_error. The route at
  `tests/app.py:10` raises HTTPInternalServerError at 30–32. The test expects
  status 500 and a counter of five.
- In `aiohttp_retry/client.py`, GET at 245–258 delegates to 354–378 and
  380–396. The context stores the supplied options at 80–84. Entering at
  157–158 drives the request at 106–131. On the first response 1 differs
  from 5 so the return at 89–90 cannot fire. At 92 the base compares
  response.method against the configured methods and the head first calls
  upper(). Default GET is a member. Server errors trigger retry at 95–96.
  The final response skips the comparison. A normal ping also reaches 92
  before the success decision, so it would be a poor bypass.
- The unchanged bypass `tests/test_client.py:219–226` passes a set and an empty
  list. The call at 223 reaches client.py:362 and raises at 178–180 or 182–184
  before context entry. It still calls the helper first. At client.py:210 the
  default ExponentialRetry enters `aiohttp_retry/retry_options.py:58–65` and
  24–38. At 35 the base stores the methods iterable and the head makes an
  uppercase set. This separate binding edit affects setup in **every** test,
  including the five option-only tests via super at 58, 99, 132, 163 and
  205 then 58 respectively. Even when values compare equal, source reaches a
  changed operation. No claim of a failing test follows. One client test is
  also directly edited at head 349–370.
- The implementation owns its HTTP response decision. It has no external
  retry delegate or shared provider with a second accepted A case. The frozen
  retry rule's first structural obstacle is the provider layout. The package
  uses wildcard exports in `aiohttp_retry/__init__.py:1–2` and the request
  context in client.py, outside the two-file retry.py and explicit factory
  contract. No tuple-returning policy is required for source eligibility.

The exclusion ledger records mechanical hits up to the four-lead bound per
project. A01 leads three and four were skipped after the second qualified.
The other projects yielded no further qualifying pair. Labels are draft,
single-reviewer source judgments. No independent review is recorded.

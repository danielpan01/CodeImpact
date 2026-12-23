# Dispatch to a driven retry coroutine

Declared on merged main `2e017a49ad2ea8400378ad9af2d04424a65e0ee0`,
after reproducing the 242-case gate. Repository names and default
branch checks are allowed before the scan. No slug below appeared
in the starting datasets, corpus, benchmarks, scripts or docs.
All prior measurements, including Riprova, are regression evidence.

## Source search

Take the first available default tip per project and record its branch,
SHA and first-parent chain in the ledger. In this order, inspect up to
120 adjacent first-parent pairs from each tip. Log unavailable sources.
Use raw objects only. No checkout, execution or import of upstream code.

1. kaelzhang/python-aioretry
2. hellysmile/async_retrying
3. lxl0928/retrying-async
4. coady/waiter
5. remort/aioretry
6. daojiAnime/aio_retrying
7. MTrab/async_retrying_ng
8. potatochip/async-retry
9. JackXxj/asyncio-retry
10. laur89/async-retry-deco
11. monk-after-90s/SyncAsyncRetry
12. TjTheDj2011/aiobreakers

Screen changed shared Python sources outside test filenames. Require a
surviving function with a changed executable body containing an await
and retry, backoff, attempt, sleep or timeout vocabulary in either
revision. Nested wrappers count. Require supported parseable Python
snapshots with 2–100 discovered tests per side and at least two
unchanged test definitions. Companion edits are allowed.

Freeze the implementation and screen before inspecting leads. Review
at most 16 leads, in project and history order. Select the first
complete MIT, BSD-3-Clause or Apache-2.0 pair in which an unchanged
test drives an async retry via an instance or a returned decorator
and reaches a changed dispatch, wait or retry decision on both sides.
Require a different unchanged test that bypasses the operation.
Record the precise call and bypass before scoring. Do not use
recommendations to select cases or to extend the search. Retain
every screening and review decision, including a zero yield. Freeze
source, raw provenance and draft labels before first measurement.

## Evaluation

Model Python 3.10 explicitly for the scenario, independent of the host.
Check 3.9 and unknown versions separately as controls. Require a new
affected selection or higher affected count in the same fresh case,
pool and budget against both shipped and the retry-cell candidate.
Preserve all affected and uncertain selections and all affected slot
counts in both populations at 1, 3, 5 and 10. Keep the result offline
if any gate fails. Evidence improvements alone cannot justify release.

With seed 11 use one warm-up per engine then six measured fresh
processes per engine in the six possible orders. Cap median analysis
overhead against each reference at 25% on Riprova, 20% on Backoff
limits and 10% on large unrelated Traitlets. Cap additional maximum
RSS against each at 12 MiB. Retain the first trials and first replay.

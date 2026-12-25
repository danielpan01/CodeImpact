# Every new exclusion relative to HTTP

Each row was a bilateral conservative fallback. All 18 are draft
unaffected. The first two groups are real changes. The last two are
authored controls. Ranks use the **unchanged** HTTP order before any
cutoff. The edge count covers the reachable graph in each revision.
All reached changes were covered modules. No reached edit to a
definition, one-sided edge or incomplete traversal was accepted.

For the old explanation, changed declarations, independent paths and
precise ranges, run `make explain-scope CASE=… TEST=… FORMAT=json`.
[How to read the fields](GUIDE.md) · [Production proof](PROOF.md) ·
[Companion proof](COMPANION.md) · [Nearby retained cases](DEVELOPMENT.md)

## `backoff_giveup` · 13

Only the sibling exception test gains literal rows. The async ranges include the existing asyncio mark. Each possible predicate dependency avoids the three edited exception declarations in both revisions.

| Rank | Stable ID | Test lines, base → head | Sibling rows or branch | Edges per side |
| ---: | --- | --- | --- | ---: |
| 21 | `tests/test_backoff.py::test_on_predicate` | 17–29 → 17–29 | 263–292 → 263–297 | 16 |
| 22 | `tests/test_backoff.py::test_on_predicate_constant_iterable` | 601–627 → 606–632 | 263–292 → 263–297 | 16 |
| 23 | `tests/test_backoff.py::test_on_predicate_giveup` | 358–386 → 363–391 | 263–292 → 263–297 | 16 |
| 24 | `tests/test_backoff.py::test_on_predicate_in_thread` | 570–598 → 575–603 | 263–292 → 263–297 | 14 |
| 27 | `tests/test_backoff.py::test_on_predicate_max_tries` | 32–44 → 32–44 | 263–292 → 263–297 | 16 |
| 28 | `tests/test_backoff.py::test_on_predicate_success` | 315–355 → 320–360 | 263–292 → 263–297 | 16 |
| 41 | `tests/test_backoff_async.py::test_on_predicate` | 15–28 → 15–28 | 237–267 → 237–272 | 16 |
| 42 | `tests/test_backoff_async.py::test_on_predicate_constant_iterable` | 419–446 → 424–451 | 237–267 → 237–272 | 16 |
| 43 | `tests/test_backoff_async.py::test_on_predicate_giveup` | 355–384 → 360–389 | 237–267 → 237–272 | 18 |
| 44 | `tests/test_backoff_async.py::test_on_predicate_iterable_handlers` | 387–416 → 392–421 | 237–267 → 237–272 | 18 |
| 45 | `tests/test_backoff_async.py::test_on_predicate_max_tries` | 31–44 → 31–44 | 237–267 → 237–272 | 16 |
| 46 | `tests/test_backoff_async.py::test_on_predicate_on_regular_function_without_event_loop` | 618–639 → 623–644 | 237–267 → 237–272 | 14 |
| 47 | `tests/test_backoff_async.py::test_on_predicate_success` | 312–352 → 317–357 | 237–267 → 237–272 | 18 |

## `cachetools_locked` · 3

The two unlocked wrappers select lines 16–27 in `cachetools/decorators.py`. A disabled cache selects 13–14. Neither enters the locked write at 39 → 40. The sibling method factory and `func.py` have separate edits.

| Rank | Stable ID | Test lines, base → head | Sibling rows or branch | Edges per side |
| ---: | --- | --- | --- | ---: |
| 19 | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator` | 108–116 → 108–116 | lock is None | 16 |
| 20 | `tests/test_wrapper.py::DecoratorTestMixin.test_decorator` | 19–45 → 19–45 | lock is None | 16 |
| 22 | `tests/test_wrapper.py::NoneWrapperTest.test_decorator` | 151–157 → 151–157 | cache is None | 16 |

## `wrapper-disabled` · 1

The disabled return at `memo/tools.py:9–10` bypasses the locked write at line 28.

| Rank | Stable ID | Test lines, base → head | Sibling rows or branch | Edges per side |
| ---: | --- | --- | --- | ---: |
| 1 | `test_memo.py::test_call` | 6–15 → 6–15 | cache is None | 5 |

## `wrapper-unlocked` · 1

The unlocked return at `memo/tools.py:12–16` bypasses the locked write at line 28.

| Rank | Stable ID | Test lines, base → head | Sibling rows or branch | Edges per side |
| ---: | --- | --- | --- | ---: |
| 1 | `test_memo.py::test_call` | 6–15 → 6–15 | lock is None | 3 |

## Prior exclusions

The frozen HTTP order was already missing 22 IDs present in shipped.
Of these, four guard controls and seven HTTPX tests had precise shipped
witnesses. The other 11 had conservative evidence. These earlier
changes receive no credit here. The `prior_exclusions` field records
32 earlier precise-witness observations across the older reference arms.
Use `REFERENCE=shipped FILTER=removed` and the `inherited` action
to separate them from new proposals. The HTTP order also introduced
33 previous selections relative to shipped.

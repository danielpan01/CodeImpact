# What the first Humanize test observes

The [source capture](../test-package-alias-v1/humanize_private.json)
and [original draft judgments](../test-package-alias-v1/labels.json)
remain unchanged. The [upstream edit](https://github.com/python-humanize/humanize/commit/13f71a36deb0d0f46e7c53fdbf48ef2f5f603913)
compares `c6455cfee2eef8c4ee2ed2f3b91613251046df7a` to
`13f71a36deb0d0f46e7c53fdbf48ef2f5f603913`. Each snapshot has 12
Python files. All observations below come from source and analyzer
evidence. No upstream code ran.

## The two calls

In each revision `tests/test_time.py` imports datetime as `dt` at 5,
typing at 6, Humanize at 11 and the initialized child `time` from
Humanize at 12. The test's own typing binding is independent. The
module-level freeze at 28–34 produces constants for other tests.
`test_date_and_delta` at 61–73 has no decorator, parameter or fixture.

* Lines 62–67 obtain the reference instant and build five integer samples
  (3, 29, 86399, 86400 and 86401 × 30), their date and duration counterparts,
  and expected pairs. The loops at 68–69 make 15 ordinary invocations at
  **70**. Lines 71–72 call the unchanged comparison helpers at 49–50
  and 53–55. They check the seconds component of the date difference
  and the days and seconds of the duration.
* Line **73** passes `"NaN"` and compares the returned pair directly
  with `(None, "NaN")`. Integer conversion fails and takes 85–86.

In `src/humanize/time.py` the undecorated definition moves from 65–87
to 67–87. The same positional-or-keyword `value` is required. The
keyword-only `now: dt.datetime | None = None` retains its literal default.
Neither call supplies it. Lines 68–87, including the docstring, are
identical. Line 73 calls `_now` (46–47 → 48–49), which uses
`dt.datetime.now()`. Lines 74–84 handle datetime subtraction, duration
subtraction or integer conversion and duration construction. Successful
results at 87 use `_abs_timedelta` (50–62 → 52–64). Its negative
case can call `_now` again. Neither helper reads metadata, reaches a
formatter or depends on a moved name. Ordinary clock sensitivity remains
the same on both sides.

## Binding and initialization audit

| Source | Base | Head |
| --- | --- | --- |
| Postponement | Future annotations at 6 | Same at 6 |
| Runtime imports in the child | collections.abc 8, datetime as dt 9, math 10, typing 11, Enum 12, total_ordering 13, typing.Any as Any 14 | datetime as dt 8, math 9, Enum 10, total_ordering 11 |
| Local imports | i18n functions 16–17 and number.intcomma 18 | Same targets at 13–15 |
| Type-only names | Both `typing.Any` and bare `Any` resolve | Unique `TYPE_CHECKING = False` at 17 before the test at 18. Imports of Iterable at 19 and Any at 20 do not execute |
| Focal header | `value: typing.Any` and `tuple[typing.Any, typing.Any]` | `value: Any` and `tuple[Any, Any]` |
| Other annotations | Unit comparison at 40 uses typing.Any twice. The return at 272 already uses Any. At 330 the iterable is from collections.abc and at 371, 404, 433 and 452 it is from typing | Comparison at 42 and return at 272 use Any. All five iterable hints use Iterable |

Neither snapshot shadows the standard imports. The unchanged
`__all__` exposes public formatters. The comparison method belongs
to an integer-valued Enum with the same total_ordering decorator,
bases and executable method. It does not evaluate the postponed hints.
The move changes module attributes and annotation strings. An
annotation or signature reader can see the new spelling. Resolving
the hints against the head module's globals can raise `NameError`
because `Any` has no runtime binding. None of these observations
occurs in either call. No other captured source exposes or inspects
the private helper. Its two internal callers at 254 and 521 consume
the pair.

The unchanged package initializer loads filesize at 5, i18n at 6,
lists at 7, number at 8–17 and time at 18–24. This establishes the
child attribute, though neither export list includes the private
function. The version import at 26 uses the generated file described
by the captured build configuration at `pyproject.toml:56`. The review
assumes an ordinary built package with inert version metadata. It
makes no claim about a bare checkout, custom import hooks or a
third-party plugin. The test initializer is empty.

The full edit has other runtime effects.

* In i18n the guard changes from an imported false value at 7 to a
  literal false at 8. Its 9 branch stays inactive. Translation and
  thread-local setup are unchanged. In lists the live Any import at 5
  moves behind 5–7. Its consumer is a postponed function hint.
* In number, lines 6–8 formerly imported re, sys and TYPE_CHECKING.
  The literal false guard at 12–13 now covers sys, the version branch
  and the type alias at 23. The old string assignment at 23 ran at
  module scope. Removing the runtime alias is observable through
  the namespace. Neither focal call reads it.
* The re import moves into `intcomma` at 168 and `scientific` at 434,
  before substitutions at 169 → 171 and 432 → 436. The twelve draft
  positives below reach those operations. The label rubric counts
  reaching a changed operation even if its returned text is equal.

## Independent evidence

The first call edge in both graphs is
`34cfc5544bd26b63b5c5b539a70358f8959956c86841fe87ab73a6deb53ba2eb`.
Its before sites are 70 and 73 → 65–87 and its after sites are
70 and 73 → 67–87. The test, naturaltime and precisedelta supply
three distinct incoming sources. The original distance-one resolved
score is 90 − 10 + 3 = **83**. The changed fingerprint includes the
header.

The candidate keeps that real call hop. It stops treating the header
as the endpoint for this caller. The independent path continues to
`src/humanize/time.py::<module>` via
`dd0c577a4ee2b2dcd89da6bde10df60664b171caae67abbc63b80b9d7b77eb82`,
from the respective helper ranges to 1–615. Module imports changed.
There are 17 incoming sources, giving the capped conservative
distance-two score 50 − 20 + 10 = **40**. The test also reaches this
module through its own module and line 12. The test module reaches
the package at 11 and 12. The companion projection independently
selects the path through the helper. No extra analysis is required
to construct it in the candidate.

The child has import edges to changed i18n and number, pinned with
both site lists under `proof` and `evidence_edges` in the
[first result](first-result.json). They establish a conservative
initialization dependency. They do not establish execution of the
regex operations by the lead test. The original draft false positive
therefore **survives at rank 18**. The other 42 witnesses are identical.

## Reached operations and protected positions

All IDs in this table have the prefix `tests/`. The unchanged and
whole-head pools coincide. Each recommendation keeps its evidence.
The source routes below explain the labels independently of the
analyzer's conservative paths.

| ID after the prefix | Source observation | Rank before → after |
| --- | --- | ---: |
| `test_i18n.py::test_intcomma` | 43–45, large integer | 5 → 4 |
| `test_i18n.py::test_naturaldelta` | 71–73, years via time 220 | 8 → 7 |
| `test_number.py::test_intcomma` | 45, finite input | 13 → 12 |
| `test_number.py::test_metric` | 258–259, extreme exponents via number 558 → 562 to scientific | 16 → 15 |
| `test_number.py::test_scientific` | 188, finite input | 18 → 17 |
| `test_time.py::test_naturaldelta` | 106, years via 220 | 21 → 21 |
| `test_time.py::test_naturaltime` | 151 via 262 and 220 | 25 → 25 |
| `test_time.py::test_naturaltime_nomonths` | 192 via 262 and 220 | 28 → 28 |
| `test_time.py::test_naturaltime_timezone` | 432 via 262 and 220 | 29 → 29 |
| `test_time.py::test_naturaltime_timezone_when` | 466 via 262 and 220 | 30 → 30 |
| `test_time.py::test_precisedelta_multiple_units` | 543–555, integral year via 601 | 33 → 33 |
| `test_time.py::test_precisedelta_one_unit_enough` | 503–505 via 601 | 34 → 34 |

## Binding-preserving split

[The projection](../../scripts/guarded_views.py) changes only the three
qualified Any references on base lines 65–67. The live import at 14
already supplies the new spelling. The first comparison goes from base
to this intermediate tree. The second goes from that same tree to the
real head. This avoids transplanting an obsolete `typing` reference
into a module that no longer binds it. The executable AST is identical
in all three versions. The intermediate and final function ASTs match
including annotations. All 43 test definitions are unchanged.

The annotation comparison reproduces the lead resolved witness and
selects 14 other fallbacks. It moves no import, so the guard rule
does nothing. Its draft labels are all unaffected. The companion
comparison selects all 43, including the same 12 positives. Its
first-pick fallback for this ID is identical to the full candidate's.
The comparisons are diagnostics derived from regression data.

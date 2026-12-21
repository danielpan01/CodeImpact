# From public name to reached operation

This is a source audit of the [complete Humanize pair](../test-package-alias-v1/humanize_private.json).
Base `c6455cfee2eef8c4ee2ed2f3b91613251046df7a` precedes head
`13f71a36deb0d0f46e7c53fdbf48ef2f5f603913`. Production paths below
start at `src/humanize/`. All spans are inclusive. A single span applies
to **both revisions**. Arrows between spans mean base → head. The
[43 draft labels](../test-package-alias-v1/labels.json) are unchanged.
No source was executed or imported.

## What the old paths can tell us

`tests/__init__.py` is empty. At `tests/test_i18n.py:11` the test module
imports the package. Its initializer binds five groups of exports in
order at 5, 6, 7, 8–17 and 18–24. The import at 26 refers to a generated
file absent from the Python capture. Both pinned `pyproject.toml:55–56`
records declare that exact version file under the Hatch VCS build hook.
The offline study assumes ordinary generated metadata in a built package,
standard libraries, isolated tests and normal pytest and freezegun behavior.
It declines this package without the corresponding build record on either side.

In the previous graph these three tests have calls to
`i18n.activate` (57–92) and `deactivate` (95–97), plus a conservative
edge to their test module. The public formatter calls are missing.
The first two hops through activate and then `i18n.py::<module>`
(1–205) beat the longer package route. They score 50 − 20 + 10 = 40,
with 28 distinct incoming sources at the module and the usual cap of ten.
The import of TYPE_CHECKING at 7 becomes a false assignment at 8.
Neither side enters the os and pathlib import block at 9–11. Activation
and translation remain real dependencies. They establish no grouping call.

| Test in tests/test_i18n.py | Existing activate sites | Reset | Old first edge | Winner after refinement |
| --- | --- | --- | --- | --- |
| `test_intcomma` 42–67 | 48, 56, 59 | 66 | `b3d1919f` | resolved `a1eb2261` |
| `test_naturaldelta` 70–86 | 76, 78 | 85 | `a2b68b83` | resolved `18cbb634`, `c34f08a2` |
| `test_i18n` 17–39 | 27 | 36 | `bb6cd5a8` | conservative `bb6cd5a8`, `ba8d1632` |

Each old second edge is `ba8d1632`. The typed IDs above are prefixes.
[Full IDs, both locations and evidence text](first-result.json) are in
`cases.humanize_private.evidence_edges`. The old witnesses remain under
`vs_previous.replacements`. The two added call edges record only the
first unconditional assertions. The trace below includes later assertions
to explain the tests, without assigning an unconditional call to a
catalog-dependent branch.

## Grouped integer

* `tests/test_i18n.py:43` assigns 10,000,000. The assertion at 45
  calls the package member before the try block at 47. The explicit
  import at `__init__.py:8–17`, member 12, binds
  `number.py::intcomma` at **111–172 → 111–174**. The second parameter
  defaults to None. The name comes directly from the child function.
* The sibling import at `number.py:11 → 8` binds the separator readers
  called at 145–146. In `i18n.py:182–192,195–205` they consult the
  locale in the thread-local object from 18 and the tables at 22–36.
  An absent locale or entry gives comma and period. The first assertion
  expects the default grouping.
* The built-in integer takes the non-string branch at 148,157–159.
  Float conversion succeeds, the number is finite and neither the
  early return nor the exception handler at 160–161 runs. With no
  rounding, 163–167 convert to text and replace the decimal point.
  The base imports re at module line **6**. The head executes the
  relocated import at **168**. The loop starts at **168 → 170** and
  the first `re.sub` is **169 → 171**. Its pattern and replacement
  are unchanged. The loop at **168–172 → 170–174** groups one trailing
  triplet per iteration until stable. Reaching the import and its use
  explains the dependency even though both sides can return the same text.
* The remaining assertions at 49–54, 57 and 60 exercise German, French
  and Brazilian Portuguese formatting, including floats and parsed text.
  A missing catalog can skip at 62–63. The finally block at 65–67
  restores and checks default formatting. The initial call needs none
  of those later assumptions.

## Years

* The product at 71 is **38,915,424,000 seconds**. The assertion at 73
  precedes any catalog operation. The named export at
  `__init__.py:18–24`, member 21, binds `time.py::naturaldelta` at
  **90–220**. Defaults at 92–93 enable months and use seconds.
  Unit lookup and validation at 126–130 succeed. The integer takes
  132–140 through conversion to an exactly representable float and
  `dt.timedelta`. Lines 142–147 yield 450,410 days, 1,234 years,
  zero residual days and zero months.
* The tests at 149, 187 and 202 all fail. At 220 the plural call
  (import at 17 → 14, definition `i18n.py:128–140`) uses
  `get_translation` at 50–54 and the default NullTranslations
  instance from 15–17. The format placeholder becomes a string slot.
  The right operand calls `intcomma(1234)` through the explicit sibling
  import at **18 → 15**. Existing call edge `c34f08a2` has a site at
  **220** and a target at **111–172 → 111–174**. It leads to precisely
  the same moved import and first substitution as above.
* French and Spanish assertions at 77 and 79 exercise the translated
  form. The skip at 81–82 and reset and assertion at 84–86 follow the
  first grouping call.

The two public call edges end at the actual definitions. The changed
endpoint on both paths is `number.py::intcomma`. Distinct incoming
callers are the new direct test, `naturaldelta` at 220 and
`precisedelta` at 601. With fan-in three, distances one and two give
**83** and **73**. The import chain is checked separately. It does
not add artificial call hops or a new kind of graph node.

## Why the former first pick stays conservative

The frozen clock at 13–14 and decorator at 17 both use 2020-02-02.
Lines 19–20 build an aware instant three seconds earlier and a timedelta
of 67,000 milliseconds. Lines 22–24 check English, 27–30 switch to Russian
and repeat, 32–33 can skip on a missing catalog, and 35–39 reset and
repeat even on the skip path. Three distinct exports are involved.

| Sites | Export and target in both revisions | Operation reached |
| --- | --- | --- |
| 22, 28, 37 | `__init__.py:22` → `time.py:223–267` | Tense and three translated seconds |
| 23, 29, 38 | `__init__.py:15` → `number.py:37–108` | Ordinal suffix for 5 |
| 24, 30, 39 | `__init__.py:23` → `time.py:449–615` | One minute and seven seconds |

1. `naturaltime` normalizes the aware datetime and optional reference
   at 249–252 via 270–276 and `_now` at 46–47 → 48–49. At 254 it
   enters `_date_and_delta` (65–87 → 67–87). Its executable body at
   72–87 is unchanged, including the datetime subtraction at 74–76
   and absolute interval via 50–62 → 52–64. Tense at 258–261 is
   past. The call at 262 passes a timedelta. In `naturaldelta`,
   132–133 and 144–149 give zero years and days. Seconds are neither
   zero nor one, so 170–171 returns before 220. Lines 264–267 render
   the tense.
2. `ordinal` converts the finite integer at 74–79. Default male
   gender selects the suffix table at 80–92 via contextual translation
   in `i18n.py:112–125`. Five misses the teen exception at 106 and
   uses index five at 108. No grouping or scientific formatting occurs.
3. `precisedelta` calls the same helper at 521, taking its timedelta
   branch at 77–79. The seconds minimum and empty suppression tuple
   at 451–452 go through 525–535, 404–430 and 433–446. With zero days,
   538–558 and 325–362 yield zero years. Lines 559–578 and the carry
   helper at 365–401 give one minute and seven seconds. At 580–594
   the zero years row is neither positive nor the minimum unit. It
   bypasses 599–602, including the second static call to intcomma at
   601. Lines 604–615 render and join the two remaining units.

These are source-based bypass controls. The candidate does not model
arbitrary decorated tests, clocks or every call in a try block. It
retains the old activation path at 40 and the test moves from first to
third relative to initialization. No evidence is claimed through the
other moved import in scientific (number 6 → 434, substitution 432 → 436).

## Membership, evidence and displaced tests

For the following tables I, N and T expand to `tests/test_i18n.py::`,
`tests/test_number.py::` and `tests/test_time.py::` respectively.
All 12 affected definitions stay selected. Only the first two have new
witnesses relative to the initialization successor.

| Affected test | Shipped rank | Previous | Candidate |
| --- | ---: | ---: | ---: |
| I test_intcomma | 5 | 2 | 1 |
| I test_naturaldelta | 8 | 5 | 2 |
| N test_intcomma | 13 | 10 | 10 |
| N test_metric | 16 | 13 | 13 |
| N test_scientific | 18 | 15 | 15 |
| T test_naturaldelta | 21 | 19 | 19 |
| T test_naturaltime | 25 | 23 | 23 |
| T test_naturaltime_nomonths | 28 | 26 | 26 |
| T test_naturaltime_timezone | 29 | 27 | 27 |
| T test_naturaltime_timezone_when | 30 | 28 | 28 |
| T test_precisedelta_multiple_units | 33 | 31 | 31 |
| T test_precisedelta_one_unit_enough | 34 | 32 | 32 |

EN and None below mean I `TestActivate.test_en_locale` and
I `TestActivate.test_none_locale`. The [initialization trace](../initialization-impact-v1/TRACE.md)
explains their setup and the other displaced operations. The
[guarded typing trace](../guarded-typing-v1/TRACE.md) explains the
unchanged executable helper reached by T test_date_and_delta.

| K | Exits vs shipped | Entries vs shipped | Exits vs previous | Entries vs previous |
| ---: | --- | --- | --- | --- |
| 1 | T test_date_and_delta | I test_intcomma | I test_i18n | I test_intcomma |
| 3 | T test_date_and_delta, EN, None | I test_intcomma, I test_naturaldelta, I test_i18n | I test_intword_plurals | I test_naturaldelta |
| 5 | T test_date_and_delta, EN, None | I test_naturaldelta, I test_intword_plurals, I test_langauge_codes | — | — |
| 10 | T test_date_and_delta, EN, None | N test_clamp, N test_fractional, N test_intcomma | — | — |

All exits here are draft-unaffected. At three slots the incremental
exit checks plural word labels at 89–108. The misspelling
`test_langauge_codes` comes from the source. Relative to the prior
rule the first five have a new order and identical membership.
The [ordered lists](PICKS.md) include both populations for all cases.

### Companion views

* In `humanize_companions` the two new calls replace i18n fallbacks.
  Against either reference, I test_intcomma displaces EN at one.
  Both callers replace None and I test_i18n at three. I test_naturaldelta
  displaces I test_intword_plurals at five. Ten retains the same members.
* In `init_companions` the previous endpoint for both tests is
  `lists.py::<module>`. Both move into the top two. Against previous,
  I test_intcomma displaces N test_apnumber at one. At three, five
  and ten the two entrants displace N test_clamp and N test_fractional,
  N test_intcomma and N test_intword, then N test_scientific and
  T test_date_and_delta. Against shipped, T test_date_and_delta exits
  at every budget, joined at three, five and ten by N test_clamp,
  N test_intcomma and N test_scientific respectively. An affected ID
  exits at five and ten, while **two** affected IDs enter. Neither
  loses its uncapped recommendation.
* Neither the annotation nor guard isolation view changes incrementally.
  The interval control moves the years test above the short test
  without changing fixed-budget membership. All other incremental
  replacements are on authored inputs with no rank change. The
  [first result](first-result.json) retains each reference path,
  every changed ID and the exact affected counts per pool.

## Fresh control with returned wrappers

The first lead in the [declared search](PROTOCOL.md) was
[Cachetools](cachetools_locked.json), base
`36a57bf33521a276b35ecfe92fca15ce1a12e750` and head
`33cc5a1da2cb94ca5985523dcec7a91d0b08cffd`.
Only `cachetools/decorators.py` and `cachetools/func.py` change.
The package imports `cached` and `cachedmethod` explicitly at
`cachetools/__init__.py:4` and lists both at 18–19. A locked miss
computes a value while outside the lock. On reacquisition the old code
writes it unconditionally. The new code uses setdefault and returns
an already present value if another writer won the race. No concurrent
execution or changed assertion outcome is inferred.

* **Two public wrapper callers.** `tests/test_wrapper.py:3–4`
  imports the package and its keys. In `DecoratorTestMixin.test_decorator_lock`
  (79–100), 90–91 supply a size-two cache and lock, apply the returned
  decorator to self.func and retain the wrapper. Cache and dict providers
  at 103–106 and 140–143 start empty. The calls at 95 and 97 miss,
  compute and enter the lock twice each. The hit at 99 enters once.
  They use `decorators.py:6–44`, specifically 29–36 then **39 → 40**.
  At `CacheWrapperTest.test_zero_size_cache_decorator_lock` (118–137),
  lines 129–130 supply capacity zero and a lock. The call at 135
  reaches the same write. In `cache.py:97–102`, setdefault on a miss
  calls item assignment, which raises ValueError at 48–52 for the
  oversized result. The handler at 40–42 → 41–42 returns the value.
  Assertions check size zero and two lock entries.
* **Four bypasses of that same export.** The mixin's ordinary and
  typed tests call cached at 21 and 50 and the first wrapped call at
  26 and 55. The zero-capacity unlocked test uses 110 and 115.
  All omit the lock and use the unchanged block at 15–27, including
  assignment at 24. NoneWrapperTest at 151–157 passes None at 152
  and uses 12–14. Distinct class-qualified IDs disambiguate the two
  methods called test_decorator in the source screen.
* **Two affected method callers.** `tests/test_method.py:4,36`
  imports and applies cachedmethod. The two tests at 143–150 and
  161–168 supply a dict and a zero-capacity LRU. Calls at 146 and 164
  miss and reach the locked write in `decorators.py:83 → 84`.
  The None case at 152–159 exits at 72–73. The seven remaining
  method tests use unlocked decorators at 13 or 19, taking 53–68.
* **Six affected function tests.** In `tests/test_func.py:6–89`,
  the concrete providers at 92–114 all use `func.py:96–161` and
  `_cache` at 49–93. Each mixin test reaches at least one first miss
  at 17, 30, 43, 56, 69 or 84. The insertion at **69 → 70** changes.
  Even capacity zero attempts it. The [draft records](labels.json)
  detail each case. The 17 other definitions exercise unchanged
  cache classes and key operations. The discovery inventory separately
  lists 12 definitions outside discovery in `tests/__init__.py`.

All three arms choose the same **22/39**, including ten affected, twelve
unaffected and zero uncertain. The six func mixin tests lead at 40 via
the test module and `func.py::<module>`. The sixteen remaining tests
tie at 25 via their test module, package and decorators module. The two
affected method callers rank 8 and 10. The two public locked wrapper
callers rank **18 and 20**, behind bypasses at **17 and 19**. There is
no fresh gain. This 23-file pair exceeds the 16-file scope. Even with
a higher limit, class and mixin dispatch, applying a returned decorator
and proving a subsequent locked miss are outside the direct numeric
call proof. All three complete report digests agree.

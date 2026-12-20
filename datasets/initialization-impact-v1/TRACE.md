# Humanize initialization and displaced picks

The [pinned capture](../test-package-alias-v1/humanize_private.json)
pairs `c6455cfee2eef8c4ee2ed2f3b91613251046df7a` with
[`13f71a36deb0d0f46e7c53fdbf48ef2f5f603913`](https://github.com/python-humanize/humanize/commit/13f71a36deb0d0f46e7c53fdbf48ef2f5f603913).
Both contain 12 Python files. The [43 original draft labels](../test-package-alias-v1/labels.json)
and [preceding trace](../guarded-typing-v1/TRACE.md) stand.
This is a source audit. No Humanize installation, test collection,
translation generation or upstream execution was performed.

## Why these four paths tie

All four IDs below start with `tests/test_i18n.py::`. In each revision
the caller invokes `humanize.i18n.activate` directly. The graph connects
that unchanged definition at `src/humanize/i18n.py:57–92` to its module
at 1–205. The module fingerprint changes. The two-hop path wins over
the longer package import. Deactivate is also called, but activate comes
first in the deterministic tie. Each of 28 distinct incoming sources
counts at most once, with the sum capped at ten. Thus every path scores
50 − 2 × 10 + 10 = **40**. The score describes a fallback. It cannot
tell which module state a caller reads.

| Test | Activation sites, both revisions | First edge ID prefix | Deactivation | Rank shipped → guarded → successor |
| --- | --- | --- | --- | --- |
| `TestActivate.test_en_locale` | 207, 210 | `968a444b` | 213 | 2 → 1 → 38 |
| `TestActivate.test_none_locale` | 220, 223 | `b8841433` | 230 | 3 → 2 → 39 |
| `test_intcomma` | 48, 56, 59 | `b3d1919f` | 66 | 5 → 4 → 2 |
| `test_naturaldelta` | 76, 78 | `a2b68b83` | 85 | 8 → 7 → 5 |

All four share the last edge `ba8d1632`. The [receipt](first-result.json)
contains full IDs, site text and both revision ranges under
`cases.humanize_private.evidence_edges`. The two reference arms
differ because the previous candidate moved the unrelated private
helper test from 1 to 18.

## Setup and actual state reads

The test package initializer is empty. The unchanged test module
imports datetime at 5, importlib at 6, pytest at 8, freeze_time at 9
and Humanize at 11. Lines 13–14 capture an aware UTC reference under
a frozen 2020-02-02 clock. The two methods at 202–213 and 215–232
freeze that same instant. The undecorated class at 176 has only a
constant error message and test methods. There is no shared setup
method or fixture on either method. The adjacent monkeypatch tests
alter file or spec attributes in their own scopes.

The production initializer imports filesize at 5, i18n at 6, lists
at 7, number at 8–17 and time at 18–24. The child attribute `i18n`
is established during import. Public formatter names come from explicit
re-exports. The generated version import at 26 is backed by the
captured Hatch configuration at `pyproject.toml:56`. As in the earlier
review, assume ordinary generated version metadata, standard Python
libraries, normal pytest isolation and the documented clock behavior.
This does not prove arbitrary plugin, import hook or build effects.

In i18n, both revisions postpone annotations at 3 and bind gettext
and threading.local at 5–6. The base imports the standard
`typing.TYPE_CHECKING` at 7. The head assigns the same name literal
False at 8. Neither side shadows or rebinds it. The sole flag read
at 9 skips the os and pathlib imports at 10–11 on both sides.
The uses of pathlib at 39 and os at 58 are postponed. The export
list at 13 and the remaining AST are unchanged. A process inspecting
the import cache could observe a missing typing import, so the proof
does not exempt such an observer.

Initialization constructs a cache with the default NullTranslations
instance at 15–17, thread-local state at 18 and separator tables at
22–36. These objects matter to callers. The change does not modify
their construction or how they are used. At 50–54, `get_translation`
looks up the thread-local locale and falls back to the default on a
missing attribute or key. Singular and plural translation calls pass
through 109 and 140. At 95–97 deactivation resets the thread-local
locale without discarding cached translations.

* **English locales.** At 204–205 the method records the format of
  three seconds ago. English prefixes at 207 and 210 take 75–77,
  set the locale to None and return the default translation without
  looking up a catalog. Lines 208 and 211 compare the new strings to
  the first string. Line 213 deactivates.
* **French then None.** At 220, `"fr"` takes the non-English path.
  The missing path triggers 79–80 and 39–47, using the module spec
  and package resources. On a cache miss 88–90 loads and stores a
  catalog. Lines 91–92 set the active locale and return the cache
  entry. Line 221 checks the French text. Passing None at 223 takes
  the short default branch. Lines 224–225 check English. A missing
  catalog skips via 226–227. The finally block at 229–230 still
  resets the locale. On success 232 checks the post-reset value.

Both methods call `naturaltime` on the same short interval.
`time.py:249–254` normalizes the aware value, obtains the reference
instant and calls the helper audited in the [preceding experiment](../guarded-typing-v1/TRACE.md).
Line 261 translates the tense and 262 calls `naturaldelta`. For three
seconds, 144–149 and 170–171 return a translated seconds count.
The year formatter at 220 is unreachable for these inputs. Neither
method reads annotations, inspects the module namespace, observes
typing import state or uses the relocated regex operations.

### What the replacement proves

For these two methods only, the successor uses existing conservative
edges on **both** sides.

1. Method → `tests/test_i18n.py::<module>` at 202–213 or 215–232
   (edges `9de40329` and `1234664d`).
2. Test module → `src/humanize/__init__.py::<module>` at 11
   (`700c7510`).
3. Package → `src/humanize/time.py::<module>` at 18–24
   (`d4c4ca3d`).

The test calls the same exported function at 205/208/211 or 221/224/232.
The export still points to 223–267. Its direct call at 254 to the
helper with the edited postponed header has bilateral evidence
`7c6f039f`. The child also has its own top-level import changes.
The path is a genuine dependency on that child's initialization.
It does not establish a changed result. With 17 incoming sources
and distance three it scores **30**. Both recommendations remain
draft false positives. No call edge is inferred through the public
re-export.

## Two independent formatting operations

* **Grouped integers.** Lines 43–45 pass 10,000,000 before any locale
  activation or possible catalog skip. The explicit export at
  `__init__.py:8–17` is `number.intcomma`. Lines 145–146 read the
  thousands and decimal separators from i18n at 182–205, using the
  current locale or defaults. The finite input passes 147–161.
  Lines 163–167 form the text. The module import of re at base 6
  moves into the head function at 168. The grouping substitution
  moves from 169 to 171. German, French and Brazilian Portuguese
  rows exercise separators at 48–60. Lines 65–67 restore the default
  and check it again.
* **Years.** Lines 71–73 compute 1,234 × 365 days in seconds. Through
  `__init__.py:18–24`, `time.naturaldelta` converts that value at
  132–140. Line 145 gives 1,234 years. It bypasses the zero- and
  one-year branches and calls intcomma at 220. This internal call
  edge exists in both graphs. Its import is at time 18 → 15.
  Grouping reaches the same moved re import and substitution before
  any possible skip. French and Spanish rows at 76–79 and the reset
  at 85–86 exercise translated labels and separators.

The graph lacks the initial public re-export call edges from these
tests to the formatters. A call to activate does not certify either
formatting operation. The successor keeps both original conservative
witnesses. An edited public implementation in the first case and a
directly reached body edit in the second rule out the locale refinement.
There is no replacement ending at an arbitrary package import.
The separate scientific path moves re from number 6 to 434 before
the substitution at 432 → 436. Metric calls scientific at 558 → 562.

## All twelve protected Humanize definitions

IDs below start with `tests/`. All retain their witnesses. Multi-year
naturaltime paths pass through time 262 then 220. The two precisedelta
paths reach integral year formatting at 601. The [earlier trace](../guarded-typing-v1/TRACE.md)
records the specific inputs.

| ID after the prefix | Shipped | Guarded | Successor |
| --- | ---: | ---: | ---: |
| `test_i18n.py::test_intcomma` | 5 | 4 | 2 |
| `test_i18n.py::test_naturaldelta` | 8 | 7 | 5 |
| `test_number.py::test_intcomma` | 13 | 12 | 10 |
| `test_number.py::test_metric` | 16 | 15 | 13 |
| `test_number.py::test_scientific` | 18 | 17 | 15 |
| `test_time.py::test_naturaldelta` | 21 | 21 | 19 |
| `test_time.py::test_naturaltime` | 25 | 25 | 23 |
| `test_time.py::test_naturaltime_nomonths` | 28 | 28 | 26 |
| `test_time.py::test_naturaltime_timezone` | 29 | 29 | 27 |
| `test_time.py::test_naturaltime_timezone_when` | 30 | 30 | 28 |
| `test_time.py::test_precisedelta_multiple_units` | 33 | 33 | 31 |
| `test_time.py::test_precisedelta_one_unit_enough` | 34 | 34 | 32 |

## Fixed-budget displacement audit

The full change has no test edits. Results apply to both pools.
Use `I` for `tests/test_i18n.py::`, `N` for
`tests/test_number.py::` and `T` for `tests/test_time.py::`.
EN and None refer to the two TestActivate methods above. Each cell
lists only membership changes, in rank order. The two reference
columns separate gains due to the earlier private-call rule.

| K | Exited vs shipped | Entered vs shipped | Exited vs guarded | Entered vs guarded |
| ---: | --- | --- | --- | --- |
| 1 | T test_date_and_delta | I test_i18n | EN | I test_i18n |
| 3 | T test_date_and_delta, EN, None | I test_i18n, I test_intcomma, I test_intword_plurals | EN, None | I test_intcomma, I test_intword_plurals |
| 5 | T test_date_and_delta, EN, None | I test_intword_plurals, I test_langauge_codes, I test_naturaldelta | EN, None | I test_langauge_codes, I test_naturaldelta |
| 10 | T test_date_and_delta, EN, None | N test_clamp, N test_fractional, N test_intcomma | EN, None | N test_fractional, N test_intcomma |

* All exits are draft-unaffected. T test_date_and_delta at 61–73
  observes pairs from an unchanged executable body. Its score fell
  from 83 to 40 in the earlier experiment. It now ranks 16th.
* I test_i18n at 17–39 compares English and Russian time and ordinal
  strings, then resets translation state. Three seconds and 67 seconds
  bypass both year formatters. This new first pick remains a draft
  false positive. The rule declines multiple distinct public functions.
* I test_intword_plurals at 89–108 reads translated power labels.
  I test_langauge_codes at 111–131 checks ordinal output. Both use
  parameterized locales and unchanged operations. The misspelling in
  the latter ID comes from the source.
* N test_clamp at 216–233 compares bounds and formatting. N
  test_fractional at 159–182 compares fractional rendering. Neither
  reaches a relocated import. N test_intcomma at 41–83 includes a
  finite value at 45 that does. Along with the two I formatters above
  it accounts for the three affected picks in the top ten.

### Projections and controls

Both [projections](../../scripts/initialization_controls.py) use the
same base. One head replaces only i18n with its complete upstream
head file. The other replaces only i18n in the real head with its
complete base file. Each defines the flag before its use. The
guard-normalized ASTs agree. Neither projection moves definitions
between modules or edits tests.

* **Guard alone.** All 43 draft labels are unaffected. The four
  focal IDs drop. At K=1 EN gives way to I test_i18n. At 3 EN and
  None give way to I test_intword_plurals and I test_langauge_codes.
  At 5 EN, None and I test_intcomma give way to I test_langauge_codes,
  I test_ordinal_genders (134–156, ordinal suffixes) and
  `tests/test_filesize.py::test_naturalsize` (78–87, size formatting).
  At 10 all four focal IDs exit. The four entering default-path tests
  cover deleted spec (192–200), defined spec (159–161), null spec
  (164–167) and deleted file (170–173). They check resource lookup
  and activation failure with unchanged code. There is no changed
  regex operation in this view.
* **Companions alone.** No incremental changes. Against shipped only,
  T test_date_and_delta gives way at 1 to N test_apnumber (136–156,
  numeric word selection), at 3 to N test_fractional and at 5 to N
  test_intword (91–133, powers and plurals). Membership at 10 is
  unchanged. These entrants are unaffected. Both locale tests keep
  the longer package fallback to lists in this view. It is a useful
  negative control for choosing a module by graph order alone.
* **Authored inputs.** The new removals are ordinary message reads
  with an equivalent guard. In the observer controls an uncertain
  namespace or import-cache check enters at 1. It remains selected
  at larger budgets. The earlier private-call controls remove an
  ordinary return-value check only relative to shipped. Their
  reader case admits the binding observer at 3 and signature
  reader at 5. Empty slots after removal are not replacements.
  No other case changes membership at the four budgets.

The [per-case table](BUDGETS.md) reports exact fractions. The
[receipt](first-result.json) records every entered and exited ID
under `vs_shipped` and `vs_previous` in each pool.

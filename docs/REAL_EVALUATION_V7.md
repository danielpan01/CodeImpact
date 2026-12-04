# Fresh real-repository evaluation v7

V7 measures merged CodeImpact `302fbbb57c14ed4c75269dd9cb3c832678badc9e`
on six unseen changes. V6 serves as development and regression data. Before
the first v7 run, the v6 dotenv-values replay matched its frozen result of
150/399 selections, 119 draft false positives and zero false negatives.
[V6 regression result](REAL_EVALUATION_V6.md#dotenv-explicit-file-and-stream-audit)

V7 selects **417/519** definitions with **22 draft true positives, 381 false
positives, zero false negatives, and 102 true negatives**. All 14 uncertain
definitions were selected. On classified definitions in this sample,
precision is 22/403 (5.5%) and recall is 22/22 (100%). Evidence is dominated
by 403 conservative paths and 14 directly changed tests. No selected
recommendation has a resolved-call reason. These counts describe this
purposive sample and its draft labels. Independent review is pending.

## Source and label freeze

The ranked GitHub default-branch history ends at `2025-10-01T00:00:00Z`.
The protocol records the initial queue and reserves, the 60-commit cap,
and the first-two-eligible rule. The selection ledger records 362 ranked
decisions across eight repository prefixes. The three accepted pairs are
MIT licensed in their pinned revisions. Both complete supported Python
trees, Git blob and tree IDs, source SHA-256 hashes, and license texts are
kept with each case. The engine inventory pins 95 reference files and
the exact analysis settings, including `test-files-v3` discovery and the
merged fallback, call, fixture, equality and runtime-import options.
[Protocol](../datasets/real-v7/PROTOCOL.md) · [Candidate decisions](../datasets/real-v7/CANDIDATES.md)
· [Exact source pins](../datasets/real-v7/selection.json) · [Analyzer inventory](../datasets/real-v7/analyzer.json)

All 519 discovered head definitions were labeled from source before
measurement. The before/head discovery counts are 513/519 and no
test-shaped definition in the selected snapshots fell outside the
reference policy. The review pack contains test spans, draft rationales,
and complete Python diffs. It is suitable for a reviewer to read before
seeing the recommendations. Review metadata is draft with both reviewer
and review reference empty. The analyzer reads captured files as data.
[Source-only review](../datasets/real-v7/REVIEW.md) · [Frozen inputs](../datasets/real-v7/frozen-inputs.json)

## First measured result

Conservative counts include mixed paths whose last dependency is an
aggregated module. Direct counts are recommendations whose test itself
changed. Uncertain definitions are excluded from TP, FP, FN and TN.

| Case | Selected | TP | FP | FN | TN | Uncertain selected / total | Conservative | Resolved | Direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| parse fractional seconds | 95/95 | 3 | 92 | 0 | 0 | 0/0 | 94 | 0 | 1 |
| parse hyphenated fields | 97/97 | 2 | 95 | 0 | 0 | 0/0 | 95 | 0 | 2 |
| schema named subschema titles | 53/104 | 8 | 45 | 0 | 51 | 0/0 | 47 | 0 | 6 |
| schema null type | 52/103 | 2 | 50 | 0 | 51 | 0/0 | 50 | 0 | 2 |
| zipp in-memory path string | 60/60 | 3 | 50 | 0 | 0 | 7/7 | 59 | 0 | 1 |
| zipp internal path string | 60/60 | 4 | 49 | 0 | 0 | 7/7 | 58 | 0 | 2 |
| **Overall** | **417/519** | **22** | **381** | **0** | **102** | **14/14** | **403** | **0** | **14** |

| Repository | Selected | TP | FP | FN | TN | Uncertain selected / total | Conservative | Resolved | Direct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `r1chardj0n3s/parse` | 192/192 | 5 | 187 | 0 | 0 | 0/0 | 189 | 0 | 3 |
| `keleshev/schema` | 105/207 | 10 | 95 | 0 | 102 | 0/0 | 97 | 0 | 8 |
| `jaraco/zipp` | 120/120 | 7 | 99 | 0 | 0 | 14/14 | 117 | 0 | 3 |

`make evaluate-real-v7` replays the complete frozen inputs offline and
validates every recommendation's direction, edge IDs, and revision evidence.
CI runs the same gate with the recorded engine identity and settings. A
versioned source transition verifies the exact successor hashes and keeps
the fractional-seconds refinement disabled for this replay.
The first receipt keeps all selected IDs, scores,
reasons, exact paths, metrics, initial discrepancies, and report hashes.
The separate baseline pins the observed false positives, false negatives,
and selected uncertainties. The replay writes the detailed report to
`reports/real-v7-evaluation.json`. [First-run receipt](../datasets/real-v7/first-run.json)
· [Discrepancy baseline](../datasets/real-v7/baseline.json)

## What the first result exposes

- **parse** selects every definition in both cases. In the fractional
  seconds case, even `test_tz_compare_to_None` is selected via
  `FixedTzOffset → parse.py::<module>`. The comparison stays in timezone
  equality. `test_flexible_time_ms` reads the edited `%f` pattern through
  its literal format, and `test_strftime_strptime_roundtrip` reads it
  through the captured table's generated directive list. Both are real
  dependencies and currently receive conservative evidence. The hyphen
  case also selects all ordinary formats whose field names lack hyphens.
  [Fractional-seconds edit](https://github.com/r1chardj0n3s/parse/commit/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61)
  · [Hyphenated-field edit](https://github.com/r1chardj0n3s/parse/commit/9c9ec7fe886c195a369446ec5f2a57930b627f8a)
- **schema** separates many validation-only tests, with 51 true negatives
  in each case. The remaining conservative paths group callers of
  `json_schema`, including `test_json_schema_array`, whose unnamed list
  reaches neither the named-title assignment nor a literal `None` type.
  [Nested title edit](https://github.com/keleshev/schema/commit/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d)
  · [Null type edit](https://github.com/keleshev/schema/commit/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d)
- **zipp** selects all file-reading and traversal tests. `TestPath.test_read`
  follows import fallback through the overlay in the in-memory case. Its
  evidence ends at the changed test module in the internal-string case.
  The captured overlay assigns `zipfile.Path = zipp.Path`. Explicit `str`
  and `relative_to` dependencies can be audited separately from file reads.
  The measurement and warning tests remain uncertain because their external
  helpers or runtime filters are outside the captured effect proof.
  [In-memory string edit](https://github.com/jaraco/zipp/commit/f7bdf7cc2227b18567378cd859709d44f8179c47)
  · [Internal string edit](https://github.com/jaraco/zipp/commit/c5320cca2c08055e7df17eaf84e025d4aca1c9f2)

## Fractional-seconds directive successor

`make evaluate-real-v7-format-directives` replays the enabled refinement.
The only production change in the target snapshots is the `%f` dictionary
value at `parse.py:310`, from `[0-9]{6}` to `[0-9]{1,6}`. The literal
assignment performs no calls or callbacks. The separate initializer at
`parse.py:319` compiles `"|".join(dt_format_to_regex)`. Direct iteration
over that exact builtin dictionary yields the same ordered keys in both
revisions, so the input to the standard `re.compile` is identical.
[Pinned production diff](https://github.com/r1chardj0n3s/parse/commit/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61)

The two removals were previously conservative paths with both-revision
evidence and score 40.

| Removed definition | Original path after the test | Source proof in both revisions |
| --- | --- | --- |
| `tests/test_bugs.py::test_tz_compare_to_None` | `FixedTzOffset → parse.py::<module>` | The exact `tzinfo` subclass constructor stores the builtin timedelta and name. The `is not None` check uses identity. The string comparison reaches the unchanged `__eq__` type guard, then the builtin string comparison fallback. Neither route reads a directive. |
| `tests/test_parse.py::test_flexible_datetime_with_colon` | `parse → parse.py::<module>` | The public `parse` constructs `Parser` with default options. `_generate_expression` splits one named field and `_handle_field` uses `extract_format` and a key-only membership check. The replacement callback reads exactly `%Y`, `%m`, `%d`, `%H`, `%M`, and `%S`. The unchanged conversion calls builtin `datetime.strptime` with that same format. |

The proof also checks test registration. The additional unmarked,
fixture-free fractional test registers its own fresh name. Its body
runs under its own test definition. A changed decorator or other
independent source path can still explain an existing test.

`test_flexible_time_ms` retains the explicit `%f` route.
`test_strftime_strptime_roundtrip` retains the route that reads the
value after generating a format from the table keys.
`test_datetime_with_various_subsecond_precision` retains its direct
head-only evidence. No recommendations were added or rerouted. Every
retained recommendation, including its reason, score, and revision
evidence, is identical. The other five v7 case analyses are unchanged.

| Scope | Selected | Draft TP | Draft FP | Draft FN | Draft TN | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fractional seconds, before | 95/95 | 3 | 92 | 0 | 0 | 0/0 |
| Fractional seconds, after | 93/95 | 3 | 90 | 0 | 2 | 0/0 |
| V7, after | **415/519** | **22** | **379** | **0** | **104** | **14/14** |

The successor retains 401 conservative paths and 14 direct changed-test
paths. It uses an audited production AST with only the fractional value
masked. Any other production edit, changed setup, opaque initialization,
table rebinding or escape, or unknown input keeps fallback. Other format
grammars, timezones, multiple fields, and generated formats are outside
the proof. A next slice can extend the literal directive scanner to
fixed date-only and time-only forms while keeping the `%f` readers as
controls. Draft labels and independent review status are unchanged.
[Successor receipt](../datasets/real-v7-successors/format-directives-v1.json)
· [Source transition](../benchmarks/format-directives-v1-preservation.json)

## Literal date and time successor

`make evaluate-real-v7-format-date-time` extends the same isolated `%f`
proof to four tests. The previous replay still selects 93/95 definitions
in this case and 415/519 overall. The new replay checks every parse call
in each candidate in both revisions, including both ordinal-date inputs.
The initializer still compiles only the unchanged table keys. The
replacement callback reads only the supported directives in each format.
The explicit-year inputs bypass the converter's year substitution. The
clock inputs use the converter's current-year substitution and then
return only the time component. That substitution cannot read the table.

| Removed test in `tests/test_parse.py` | Format and assertion checked in both revisions |
| --- | --- |
| `test_flexible_dates_single_digit` | `%Y/%m/%d` with `2023/1/1` yields a date with year, month, and day from the literal. |
| `test_flexible_dates_j` | `%Y/%j` with `2023/9` and `2023/009` resolves both ordinal days to January 9 in the explicit year. |
| `test_flexible_time` | `%H:%M:%S` reads hour, minute, and second between the same literal affixes. |
| `test_flexible_time_no_hour` | `%M:%S` reads minute and second, with the standard parser's default hour of zero. |

Each removed recommendation previously had score 40 and used the
both-revision path `test → parse → parse.py::<module>`. There were no
additions or reroutes.
Every retained recommendation, including score and evidence, matches
the predecessor. The directly added fractional test and both existing
`%f` readers stay selected.

| Scope | Selected | Draft TP | Draft FP | Draft FN | Draft TN | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fractional seconds | 89/95 | 3 | 86 | 0 | 6 | 0/0 |
| V7 overall | **411/519** | **22** | **375** | **0** | **108** | **14/14** |

The proof accepts a single named numeric field, small literal affixes,
and a literal result assertion with the matching `date` or `time`
binding. If one of the calls uses `%f`, an unknown value, or an unsupported
shape, the test keeps its recommendation. The runtime-derived year,
timezone assertions, and the test with month names and multiple fields
remain outside this slice. The other five cases and the frozen draft
labels are unchanged. Independent review is pending.
[Successor receipt](../datasets/real-v7-successors/format-date-time-v1.json)
· [Source transition](../benchmarks/format-date-time-v1-preservation.json)

## Literal UTC datetime successor

`make evaluate-real-v7-format-timezone` extends the isolated `%f` proof
to two unchanged tests in `tests/test_parse.py`. The predecessor
reproduces 89/95 selected in the case and 411/519 across v7.

| Removed test | Literal input | Base and head definition lines |
| --- | --- | --- |
| `test_flexible_datetime_with_timezone` | `2023-11-21 13:23:27 +0000` | 381 and 398 |
| `test_flexible_datetime_with_timezone_that_has_colons` | `2023-11-21 13:23:27 +00:00:00` | 391 and 408 |

In both revisions, the same literal named field passes `%Y-%m-%d
%H:%M:%S %z` to `_handle_field`. The membership checks in
`extract_format` and `_handle_field` iterate table keys.
`get_regex_for_datetime_format` substitutes the seven corresponding
values without reading `%f`. The `%z` value at `parse.py:311` and
the 19 ordered keys are identical. The initializer at `parse.py:319`
therefore passes the same joined keys to `re.compile` in both revisions.
The masked source audit also pins the path to
`datetime.strptime(x, type)` and the explicit year avoids the
runtime-year substitution.

Both tests use the exact `pytest.mark.skipif(sys.version_info[0] < 3, ...)`
guard and import `timezone` directly from `datetime` inside the test.
Their named result assertions use the bound standard-library
`datetime` constructor and `tzinfo=timezone.utc`. Standard-library
spot checks on CPython 3.12.0 and 3.14.7 confirmed that the guard allows
both tests and both values equal their UTC assertions. The malformed
inputs `+000` and `+00:0000` were rejected on those interpreters.

Each removed recommendation had score 40 and the both-revision path
`test → parse → parse.py::<module>`. There were no additions or
reroutes. Retained recommendations, graph edges, and the other five
case analyses match the predecessor. All three draft-affected tests
retain their evidence.

| Scope | Selected | Draft TP | Draft FP | Draft FN | Draft TN | Uncertain selected / total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fractional seconds | 87/95 | 3 | 84 | 0 | 8 | 0/0 |
| V7 overall | **409/519** | **22** | **373** | **0** | **110** | **14/14** |

The proof is limited to those two offset spellings, a valid literal
clock value, an unambiguous import and guard, and the complete
single-call assertion. Nonzero and malformed offsets, computed values,
`%f` formats, shadowed bindings, changed initialization, and additional
calls retain recommendations. An independent test-module path still
supports selection where present. Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-timezone-v1.json)
· [Source transition](../benchmarks/format-timezone-v1-preservation.json)

## Literal date capture successor

`make evaluate-real-v7-format-multi-date` checks all six unchanged calls
in `tests/test_parse.py::test_flexible_datetimes`, lines 349–370 in both
snapshots. Each input has the literal affixes `a ` and ` b`. The table
lists the contents between them.

| Format fields | Input between affixes | Directive values read | Result assertions |
| --- | --- | --- | --- |
| `{:%Y-%m-%d}` | `1997-07-16` | `%Y`, `%m`, `%d` | One fixed capture, July 16 at index 0 |
| `{:%Y-%b-%d}` | `1997-Feb-16` | `%Y`, `%b`, `%d` | One fixed capture, February 16 at index 0 |
| `{:%Y-%b-%d} {:d}` | `1997-Feb-16 8` | `%Y`, `%b`, `%d` | Two fixed captures with February 16 at index 0. The decimal converter produces 8 in slot 1. |
| `{my_date:%Y-%b-%d} {num:d}` | `1997-Feb-16 8` | `%Y`, `%b`, `%d` | Named captures `my_date` with February 16 and `num` with 8 |
| `{:%Y-%B-%d}` | `1997-February-16` | `%Y`, `%B`, `%d` | February 16 at index 0 |
| `{:%Y%m%d}` | `19970716` | `%Y`, `%m`, `%d` | July 16 at index 0 |

The key-only initializer and the table's 19 ordered keys are unchanged.
`_handle_field` sends each date field to the regex substitution and
registers `strf_date_convert`. The explicit year avoids the current-year
substitution. The converter uses the identical `datetime.strptime` call
and returns the date part. The unchanged `:d` branch registers
`int_convert` before the table lookup branch. It handles these ASCII
digits as decimal. The unchanged date patterns add no inner captures.
`evaluate_result` constructs the fixed tuple and named dictionary, and
`Result.__getitem__` reads the original positional slots.

The English month spellings match the same frozen regexes in both
revisions. Their conversion depends on the test's `LC_TIME`. Given the
same locale, both revisions reach the same standard-library conversion
with identical inputs and have the same result or failure. The proof
checks the English date assertions without reading or changing the
analyzer's locale. Standard-library spot checks on CPython 3.12.0 and
3.14.7 matched all six dates under `C`. Under `fr_FR.UTF-8`, both
numeric dates still matched and all four English month-name conversions
were rejected in both snapshots. The upstream parser and tests were
inspected as data.

Exactly one recommendation drops. Its score was 40 and its
both-revision path was `test → parse → parse.py::<module>`. There are
zero additions or reroutes. The target case falls from 87/95 to
**86/95 selected**, with 3 draft true positives, 83 false positives,
zero false negatives, and 9 true negatives. Overall v7 selects
**408/519**, with 22 draft true positives, 372 false positives, zero
false negatives, and 111 true negatives. All 14 uncertain definitions
remain selected. All three draft-affected tests, graph edges, retained
recommendations, and the other five analyses match the predecessor.

The proof requires each call and its date assertion to qualify. Unknown
or fractional formats, malformed literals, other month spellings,
capture or integer mismatches, changed initialization or locale setup,
and shadowed assertion bindings keep fallback. An independent test-module
path continues to support selection. Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-multi-date-v1.json)
· [Source transition](../benchmarks/format-multi-date-v1-preservation.json)

## Legacy datetime successor

`make evaluate-real-v7-format-legacy-datetime` checks the seven calls in
`tests/test_parse.py::test_datetime_group_count` at lines 591–606 in the
base and 608–623 in the head. Each uses `{:alias} {}` and expects
`r.fixed[1] == "spam"`. The parser normalizes the default
`extra_types=None` to an empty mapping, so field dispatch reaches the
built-in alias. These aliases contain none of the
19 directive keys. The membership check at `parse.py:742` therefore
reads only keys and skips `get_regex_for_datetime_format`. Regex
initialization at `parse.py:319` still joins the identical keys in both
revisions.

| Alias | Literal input before ` spam` | `date_convert` inputs used | Inner regex groups | Regex group for `spam` |
| --- | --- | --- | ---: | ---: |
| `ti` | `1972-01-01` | Year, month, day. Optional clock and zone absent. | 7 | 9 |
| `tg` | `1-1-1972` | Day, month, year. Optional clock, AM/PM, and zone absent. | 9 | 11 |
| `ta` | `1-1-1972` | Month, day, year. Optional clock, AM/PM, and zone absent. | 9 | 11 |
| `th` | `21/Nov/2011:10:21:36 +1000` | Day, month, year, clock, and +600-minute fixed offset. | 6 | 8 |
| `te` | `21 Nov 2011 10:21:36 +1000` | Day, month, year, clock, and +600-minute fixed offset. | 8 | 10 |
| `tc` | `Mon Nov 21 10:21:36 2011` | Separate day, month, and year captures and a clock. | 8 | 10 |
| `tt` | `10:21` | Clock only. Seconds default to zero, AM/PM and zone absent. | 5 | 7 |

The unchanged dispatch arms at `parse.py:745–789` bind `partial(date_convert, ...)` with
the same capture indices in both revisions. The legacy converter
uses `MONTHS_MAP` for `Nov` and numeric splitting for the other date
parts. Its timezone path parses `+1000` and calls the unchanged
`FixedTzOffset` constructor. The time-only path produces a `time`.
These inputs take no locale lookup or current-year branch.

The first field adds one outer capture in addition to its inner groups.
`_group_index` skips those inner groups, so the empty second field
registers the trailing capture as the second fixed field.
`evaluate_result` converts the first field and assembles the two fixed
results in order. Standard-library checks on CPython 3.12.0 and 3.14.7
confirmed all seven match layouts and converter inputs in both snapshots.
The captured parser and tests were inspected as data.

Exactly one recommendation drops. Its score was 40 and its
both-revision path was `test → parse → parse.py::<module>`. There are
zero additions or reroutes. The case drops from 86/95 to **85/95
selected**, with three draft true positives, 82 false positives, zero
false negatives, and ten true negatives. Overall v7 is **407/519
selected**, with 371 draft false positives and zero false negatives.
All three draft-affected tests, the 14 uncertain selections, graph
edges, retained evidence, and the other five analyses match the
predecessor.

Any unsupported alias, fractional or unknown format, malformed input,
custom converter, changed initializer, or mismatched assertion keeps
fallback. Independent test-module evidence also survives. Frozen
labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-legacy-datetime-v1.json)
· [Source transition](../benchmarks/format-legacy-datetime-v1-preservation.json)

## Plain capture successor

`make evaluate-real-v7-format-plain-captures` checks the direct literal
calls in three unchanged tests in `tests/test_parse.py`. Each call uses
the default arguments to the bound `parse.py::parse` entry point. The
default `evaluate_result=True` goes through the fresh parser and its
anchored regex to `evaluate_result`. The other source change adds a
separate unmarked fractional-precision test. Its registration is
checked independently from the production route.

| Test and start line in both revisions | Format | Input | Exact captured assertion values |
| --- | --- | --- | --- |
| `test_fixed` at 66 | `hello {}` | `hello world` | `r.fixed == ("world",)` |
| `test_named` at 142 | `hello {name}` | `hello world` | `r.named == {"name": "world"}` |
| `test_mixed` at 178 | `hello {} {name} {} {spam}` | `hello world and other beings` | `r.fixed == ("world", "other")` and `r.named == {"name": "and", "spam": "beings"}` |

In both revisions, `_generate_expression` splits at `PARSE_RE` and
passes the fields to `_handle_field` while preserving the literal
`hello ` prefix and spaces. The branch at `parse.py:680` increments the
group index once and returns `(.+?)` or its named-group equivalent for
each untyped field. It returns before `extract_format` and the
directive lookup at line 742. The module initializer at line 319 still
compiles a regex from the identical table keys. The full production AST
matches across revisions after masking only the `%f` value.

The mixed case registers zero-based fixed positions 0 and 2. Its two
named groups occupy the intervening and trailing positions. The input
contains one nonempty word for each field and only the literal separator
spaces. No conversion is registered, so `evaluate_result` reads those
same groups in order and stores the tuple and flat dictionary on
`Result`. Standard-library checks on CPython 3.12.0 and 3.14.7 confirmed
all three anchored group layouts and assertion values in both
snapshots. The captured parser and tests were read as data.

The successor removes exactly `tests/test_parse.py::test_fixed`,
`tests/test_parse.py::test_named`, and `tests/test_parse.py::test_mixed`.
Each formerly had score 40 and the both-revision path
`test → parse.py::parse → parse.py::<module>`. There are zero additions
or reroutes. The same three IDs leave the impact list. The case drops
from 85/95 to **82/95 selected**, with three draft true positives, 79
false positives, zero false negatives, and 13 true negatives. Overall
v7 drops from 407/519 to **404/519**, with 22 draft true positives, 368
false positives, zero false negatives, 115 true negatives, and all 14
uncertain selections. All three draft-affected tests retain their exact
evidence. The graph and the other five case analyses match the
predecessor.

The proof requires one to four single-space-separated untyped fields
after a plain prefix and exact tuple or dictionary assertions. Computed
formats, custom options, duplicate names, malformed inputs, changed
initialization, unsupported result uses, and independent paths retain
recommendations. For example, repeated-name backreferences, newline
separators, and indexed result assertions remain outside this slice.
Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-plain-captures-v1.json)
· [Source transition](../benchmarks/format-plain-captures-v1-preservation.json)

## Repeated named capture successor

`make evaluate-real-v7-format-repeated-captures` checks four unchanged
tests that call the bound `parse.py::parse` entry point with default
options. The fresh parser starts with an empty custom converter map
and applies the same anchored, case-insensitive regex in both revisions.
The separate addition of the unmarked fractional-precision test remains
subject to the registration check.

| Test in `tests/test_parse.py` and start line in both revisions | Format | Input | Asserted result |
| --- | --- | --- | --- |
| `test_named_repeated` at 148 | `{n} {n}` | `x x` | `r.named == {"n": "x"}` |
| `test_named_repeated_fail_value` at 160 | `{n} {n}` | `x y` | `r is None` |
| `test_named_repeated_type` at 154 | `{n:d} {n:d}` | `1 1` | `r.named == {"n": 1}` |
| `test_named_repeated_type_fail_value` at 166 | `{n:d} {n:d}` | `1 2` | `r is None` |

The first `n` field records its format and registers the single
named group at `parse.py:657–673`. The untyped first field returns
`(?P<n>.+?)` at lines 680–682. For a decimal first field,
`extract_format` accepts `d` from `ALLOWED_TYPES` at lines 388–396,
short-circuiting its directive-key check. The `d` branch at lines
732–741 then builds the numeric group and registers `int_convert()`
before the datetime directive lookup at line 742. The default-base
converter uses base ten for the admitted digit strings.

The second `n` field verifies the same format and returns
`(?P=n)` at lines 658–667 before registering a group or selecting a
converter. On success, `evaluate_result` reads the first capture
and calls its converter once if registered. On a failed backreference,
`Parser.parse` returns `None` at lines 494–496 before evaluating any
group. The plain match keeps the first spelling under case-insensitive
matching. The decimal backreference compares raw text, so `01 1`
fails before either value can be converted.

The key-only regex initializer at line 319 remains identical. The full
production AST matches in both revisions after masking only the edited
`%f` value. Standard-library checks on CPython 3.12.0 and 3.14.7
confirmed the single-group layouts, successful capture values, and
mismatch outcomes from the captured patterns. Upstream code was read as
data.

The four IDs in the table leave both the recommendation and impact
lists. Their former score was 40 and their both-revision path ran
through `parse.py::parse` to `parse.py::<module>`. There are zero
additions or reroutes. The case drops from 82/95 to **78/95 selected**,
with three draft true positives, 75 false positives, zero false
negatives, and 17 true negatives. Overall v7 drops from 404/519 to
**400/519**, with 22 draft true positives, 364 false positives, zero
false negatives, 119 true negatives, and all 14 uncertain selections.
All affected and uncertain recommendations retain their full evidence.
The graph and the other five case analyses match the predecessor.

The proof accepts two identical fields with bounded ASCII alphanumeric
text or up to three ASCII decimal digits per field and requires the exact
named dictionary or `None` assertion. Computed formats, mixed types,
`%f`, custom converters, unproved initialization, and independent
paths keep their recommendations. In particular,
`test_named_repeated_type_mismatch` retains its score-40 path through
`parse.py::compile`. Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-repeated-captures-v1.json)
· [Source transition](../benchmarks/format-repeated-captures-v1-preservation.json)

## Literal decimal and word capture successor

`make evaluate-real-v7-format-typed-captures` checks all six direct
calls in four unchanged tests in `tests/test_parse.py` in both pinned
revisions. Each binds to `parse.py::parse` with default options and
starts with a fresh parser, an empty custom converter map, and an
anchored match expression.

| Test and call line in both revisions | Literal format | Input | Exact asserted result |
| --- | --- | --- | --- |
| `test_typed` at 92 | `hello {:d} {:w}` | `hello 12 people` | `r.fixed == (12, "people")` |
| `test_typed` at 94 | `hello {:w} {:w}` | `hello 12 people` | `r.fixed == ("12", "people")` |
| `test_named_typed` at 187 | `hello {number:d} {things}` | `hello 12 people` | `r.named == {"number": 12, "things": "people"}` |
| `test_named_typed` at 189 | `hello {number:w} {things}` | `hello 12 people` | `r.named == {"number": "12", "things": "people"}` |
| `test_typed_fail` at 139 | `hello {:d} {:w}` | `hello people 12` | The direct call `is None` |
| `test_hexadecimal` at 62 | `{:d}` | `abcdef` | The assigned result `is None` |

`_handle_field` registers each fixed position or named group in source
order. It handles the untyped `things` field before type dispatch at
`parse.py:680–682`. For typed fields, the unchanged `ALLOWED_TYPES`
contains `d` and `w`, so `extract_format` skips its directive-key
condition at lines 388–396. The `d` branch at lines 732–741 registers
`int_convert()` before the datetime directive check. The converter
uses base ten for the supported digit string `12`.

For `w`, dispatch reaches the key-only check at line 742. All table keys
start with `%`, so none can occur in `w`. Field handling reaches the
generic typed branch at lines 797–798, producing `\w+` without
registering a converter. The word capture therefore retains `"12"`
as a string. Module initialization at line 319 also uses only the
stable keys. The masked AST comparison requires the full production
module to match outside the edited `%f` value.

The decimal regex rejects `people` and `abcdef` at the start of the
decimal field. The alternate binary, octal, and hexadecimal forms
require prefixes, which both inputs lack. `Parser.parse` returns
`None` at lines 494–496 before calling `evaluate_result`. On success,
`evaluate_result` uses the recorded group positions and converts only
the decimal group. Standard-library checks on CPython 3.12.0 and 3.14.7
confirmed all six results in both snapshots. Upstream code was read as
data.

The four IDs in the table leave the recommendation and impact lists.
Each formerly had score 40 and the both-revision path
`test → parse.py::parse → parse.py::<module>`. There are zero additions
or reroutes. The case drops from 78/95 to **74/95 selected**, with three
draft true positives, 71 false positives, zero false negatives, and 21
true negatives. Overall v7 drops from 400/519 to **396/519**, with 22
draft true positives, 360 false positives, zero false negatives, 123 true
negatives, and all 14 uncertain selections. The graph, retained evidence,
and the other five case analyses match the predecessor.

The proof checks the supported simple format and literal arguments on
every call. Signed, prefixed, or longer inputs to decimal fields,
computed formats, `%f`, custom converters, duplicate names, altered
initialization, and independent paths retain recommendations.
`test_named_repeated_type_mismatch` keeps its score-40 path through
`parse.py::compile`. Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-typed-captures-v1.json)
· [Source transition](../benchmarks/format-typed-captures-v1-preservation.json)

## Literal aligned capture successor

`make evaluate-real-v7-format-aligned-captures` checks six literal
calls in four unchanged tests in `tests/test_parse.py` in both pinned
revisions. Each uses the bound `parse.py::parse` entry point and its
default options. In the inputs below, each `·` is one ASCII space, and
capture spans are zero-based and half-open.

| Test and call line in both revisions | Format | Input | Raw capture spans and values |
| --- | --- | --- | --- |
| `test_left` at 74 | `{:<} world` | `hello·······world` | `[0, 5)` captures `"hello"` |
| `test_right` at 80 | `hello {:>}` | `hello·······world` | `[12, 17)` captures `"world"` |
| `test_center` at 86 | `hello {:^} world` | `hello··there·····world` | `[7, 12)` captures `"there"` |
| `test_named_aligned_typed` at 195 | `hello {number:<d} {things}` | `hello·12······people` | `[6, 8)` captures `"12"` and `[14, 20)` captures `"people"` |
| `test_named_aligned_typed` at 197 | `hello {number:>d} {things}` | `hello······12·people` | `[11, 13)` captures `"12"` and `[14, 20)` captures `"people"` |
| `test_named_aligned_typed` at 199 | `hello {number:^d} {things}` | `hello······12······people` | `[11, 13)` captures `"12"` and `[19, 25)` captures `"people"` |

`extract_format` at `parse.py:351–398` consumes the single alignment
character and leaves the fill unset and the width empty. The aligned
untyped fields have an empty type after this step. The key-only check
at line 742 cannot find any directive in the empty string, so the
parser uses the lazy `.+?` capture at line 807. The untyped `things`
field has no format specifier and returns the lazy group earlier at
lines 680–682.

For the decimal fields, `ALLOWED_TYPES` accepts `d` in
`extract_format` and the unchanged decimal branch at lines 732–741
registers `int_convert()` before the key-only check. The numeric
pattern has an optional sign position including one space. The parser
defaults the fill to a space at line 825 and places greedy space
padding after the group for `<`, before it for `>`, and on both
sides for `^` at lines 845–851. Literal spaces in the format remain
outside those captures, and `_match_re` anchors the complete expression
at lines 457–462.

The three fixed assertions expect exactly `("hello",)`, `("world",)`,
and `("there",)`, respectively. The decimal branch uses base ten and
all three named assertions expect `{"number": 12, "things": "people"}`.
In the pinned inputs, none of the decimal groups includes a leading
space. With one extra space before the left-aligned number, the group
captures `" 12"`. The converter at lines 70–98 sees neither an explicit
plus nor minus, uses the positive sign and base ten, and removes the
space before converting. Standard-library checks on CPython 3.12.0
and 3.14.7 confirmed the captures, spans, and leading-space case in
both revisions. Upstream source was inspected as data.

The initializer at line 319 reads only the stable table keys. The masked
production AST matches outside the edited `%f` value. The registration
check independently verifies the added test. Each admitted route
bypasses the changed value.

The four IDs in the table leave the recommendation and impact lists.
Each formerly had score 40 and the both-revision path
`test → parse.py::parse → parse.py::<module>`. There are zero additions
or reroutes. The case drops from 74/95 to **70/95 selected**, with three
draft true positives, 67 false positives, zero false negatives, and 25
true negatives. Overall v7 drops from 396/519 to **392/519**, with 22
draft true positives, 356 false positives, zero false negatives, 127 true
negatives, and all 14 uncertain selections. Graph edges, retained
evidence, and the other five case analyses match the predecessor.

The proof accepts at most three calls per test, default space padding,
single ASCII alphanumeric captures, and decimal captures of up to
three digits with an optional captured space. Custom fills, widths,
signs or base prefixes, computed inputs, `%f`, mismatched assertions,
altered initialization, and independent paths retain recommendations.
Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-aligned-captures-v1.json)
· [Source transition](../benchmarks/format-aligned-captures-v1-preservation.json)

## Literal fixed-point successor

`make evaluate-real-v7-format-fixed-point` checks eight direct calls
in two unchanged tests in `tests/test_parse.py` in both pinned revisions.
All bind to `parse.py::parse` with default options and an empty custom
converter map. Each `·` in the table denotes one ASCII space. Capture
spans are zero-based and half-open.

| Test and call line in both revisions | Literal format | Input | Capture and exact fixed tuple |
| --- | --- | --- | --- |
| `test_sign` at 100 | `Pi = {:.7f}` | `Pi·=·3.1415926` | `[5, 14)` captures `"3.1415926"` → `(3.1415926,)` |
| `test_sign` at 102 | `Pi = {:+.7f}` | `Pi·=·3.1415926` | `[5, 14)` captures `"3.1415926"` → `(3.1415926,)` |
| `test_sign` at 104 | `Pi = {:-.7f}` | `Pi·=·3.1415926` | `[5, 14)` captures `"3.1415926"` → `(3.1415926,)` |
| `test_sign` at 106 | `Pi = {: .7f}` | `Pi·=·3.1415926` | `[5, 14)` captures `"3.1415926"` → `(3.1415926,)` |
| `test_precision` at 112 | `Pi = {:.7f}` | `Pi·=·3.1415926` | `[5, 14)` captures `"3.1415926"` → `(3.1415926,)` |
| `test_precision` at 114 | `Pi/10 = {:8.5f}` | `Pi/10·=··0.31415` | `[9, 16)` captures `"0.31415"` → `(0.31415,)` |
| `test_precision` at 117 | `Pi/10 = {:8.5f}` | `Pi/10·=··.31415` | `[9, 15)` captures `".31415"` → `(0.31415,)` |
| `test_precision` at 119 | `Pi/10 = {:8.5f}` | `Pi/10·=·-.31415` | `[8, 15)` captures `"-.31415"` → `(-0.31415,)` |

`extract_format` at `parse.py:351–398` consumes the optional format
sign, width digits, and precision digits. The remaining type is `f`,
which is in `ALLOWED_TYPES`. The built-in branch at lines 719–721
registers `convert_first(float)` before the datetime directive lookup
at line 742. The same fixed-point pattern applies to all eight fields,
regardless of the declared sign or precision. The numeric wrapper
at line 823 allows a sign in the input, including a leading space.

A width selects default right alignment at lines 834–840. The space
fill adds greedy padding before the capture at lines 825–849. In the
two padded inputs, the extra space is consumed before the group. The
negative input has no extra padding and preserves the minus inside the
group. The regex is anchored at lines 457–462. `evaluate_result` invokes
the registered converter on the captured string and assembles the fixed
tuple at lines 568–575. Standard-library checks on CPython 3.12.0 and
3.14.7 confirmed the eight captures, spans, and conversions in both
revisions. Upstream source was inspected as data.

The masked production AST matches outside the edited `%f` value,
and the initializer at line 319 reads only stable directive keys. The
registration check independently verifies the added test. Both admitted
routes bypass the edited value.

Only `tests/test_parse.py::test_sign` and
`tests/test_parse.py::test_precision` leave the recommendation and
impact lists. Each had score 40 and the both-revision path
`test → parse.py::parse → parse.py::<module>`. There are zero additions
or reroutes. The case drops from 70/95 to **68/95 selected**, with three
draft true positives, 65 false positives, zero false negatives, and 27
true negatives. Overall v7 drops from 392/519 to **390/519**, with 22
draft true positives, 354 false positives, zero false negatives, 129
true negatives, and all 14 uncertain selections. Graph edges, retained
evidence, and the other five case analyses match the predecessor.

The proof admits up to four direct calls with one anonymous fixed-point
field, an optional sign flag, width eight or no width, and one precision
digit from 1 to 9. It accepts bounded ASCII signed decimals with up
to eight digits on either side of the decimal point and at least one
digit after it. It requires the exact asserted float tuple. Datetime
`%f`, computed arguments, custom converters, unsupported numeric
forms, mismatched assertions, changed initialization, and independent
paths retain their recommendations. Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-fixed-point-v1.json)
· [Source transition](../benchmarks/format-fixed-point-v1-preservation.json)

## Deferred Parse Match successor

`make evaluate-real-v7-format-deferred-match` checks the two
unchanged tests below in both pinned revisions. Each starts with a
bound direct call, stores its fresh Match locally, and immediately
calls `match.evaluate_result()` before asserting the exact tuple.
Spans are zero-based and half-open in the original input.

| Test and call line in both revisions | Literal format and input | Match span | Capture span and value | Exact fixed tuple |
| --- | --- | --- | --- | --- |
| `tests/test_parse.py::test_no_evaluate_result` at 26 | `"hello {}"` with `"hello world"` | `[0, 11)` | `[6, 11)` captures `"world"` | `("world",)` |
| `tests/test_search.py::test_no_evaluate_result` at 20 | `"age: {:d}\n"` with `"name: Rufus\nage: 42\ncolor: red\n"` | `[12, 20)` | `[17, 19)` captures `"42"` | `(42,)` |

Both public routes instantiate a fresh `Parser` with default case
handling and an empty custom converter map. `parse` forwards to
`Parser.parse` at `parse.py:957–958`. The parser anchors its expression
with `\A` and `\Z` at lines 457–462 and matches the entire input at
line 494. The anonymous untyped field returns the lazy capture at
lines 680–682 before type extraction or the datetime directive lookup.

`search` forwards to `Parser.search` at lines 998–999. With the default
`pos=0` and no `endpos`, lines 515–517 search the complete 31-character
input. The expression has no outer anchors and the format's literal
newline ends the match. The built-in `:d` branch at lines 732–741
registers `int_convert()` before the datetime directive lookup.
The proof searches with the full signed decimal and prefixed base
alternatives, then checks the **first** match. If a signed or prefixed
value matches first, the proof retains the recommendation even if
a supported unsigned decimal follows it.

On a successful match with `evaluate_result=False`, lines 498–501 and
521–524 return `Match(self, m)`. Lines 891–897 store that parser and
regex match, then forward the same match to the parser during
evaluation. Lines 568–575 assemble the fixed tuple, converting only
the search capture with the default decimal converter. Lines 591–596
preserve the original group span in the result. Standard-library checks
on CPython 3.12.0 and 3.14.7 confirmed both whole-match spans, capture
spans, and tuples in both snapshots. Upstream source was inspected as
data. The masked production AST matches outside the changed `%f`
value, and the module initializer uses the same directive keys.

Only the two IDs in the table leave the recommendation and impact
lists. Each had score 40 and a both-revision path through its own entry
point to `parse.py::<module>`. There are zero additions or reroutes.
The case drops from 68/95 to **66/95 selected**, with three draft true
positives, 63 false positives, zero false negatives, and 29 true
negatives. Overall v7 drops from 390/519 to **388/519**, with 22 draft
true positives, 352 false positives, zero false negatives, 131 true
negatives, and all 14 uncertain selections. Graph edges, retained
evidence, and the five other case analyses match the predecessor.

The proof admits bounded ASCII literal input, the one supported field
in each format, a direct call with only `evaluate_result=False`, and
immediate evaluation with the exact tuple assertion. Computed inputs,
custom converters, explicit bounds, missing matches, intervening
operations, changed initialization, and independent test-module paths
retain their recommendations. The deferred `findall` test keeps its
prior evidence. Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-deferred-match-v1.json)
· [Source transition](../benchmarks/format-deferred-match-v1-preservation.json)

## Literal Parse findall successor

`make evaluate-real-v7-format-findall` replays the predecessor and checks
the three unchanged tests in `tests/test_findall.py` independently in
both pinned fractional-seconds revisions. The spans below are zero-based
and half-open. The HTML calls use `">{}<"` and
`"<p>some <b>bold</b> text</p>"`. The case checks use `"x({})x"` and
`"X(hi)X"`.

| Test and call line in both revisions | Options | Whole-match spans | Capture spans and values | Position at exhaustion | Asserted output |
| --- | --- | --- | --- | --- | --- |
| `test_findall` at 6 | Defaults | `[2, 9)`, `[10, 16)`, `[18, 25)` | `[3, 8)` → `"some "`, `[11, 15)` → `"bold"`, `[19, 24)` → `" text"` | 25 | `"some bold text"` |
| `test_no_evaluate_result` at 14 | `evaluate_result=False` | `[2, 9)`, `[10, 16)`, `[18, 25)` | `[3, 8)` → `"some "`, `[11, 15)` → `"bold"`, `[19, 24)` → `" text"` | 25 | `"some bold text"` |
| `test_case_sensitivity` at 22 | Defaults | `[0, 6)` | `[2, 4)` → `"hi"` | 6 | `["hi"]` |
| `test_case_sensitivity` at 25 | `case_sensitive=True` | None | None | 0 | `[]` |

The public `findall` at `parse.py:1002–1037` creates a fresh parser with
the default empty converter map. The anonymous untyped field returns a
nonempty lazy capture at lines 680–682 before the datetime directive
lookup. `Parser.findall` at lines 526–542 sets the default start and end
to zero and the input length. The unanchored search expression at lines
443–455 uses `DOTALL`, with `IGNORECASE` enabled by default.
`ResultIterator.__next__` at lines 900–928 searches from the stored position
and raises `StopIteration` when the search fails. After each match it sets
the position to the match end. Each supported pattern consumes its capture
and surrounding delimiters, so the HTML call advances to 9, 16, and 25, and
the default case-sensitivity call advances to 6.

The eager path evaluates the regex match immediately. The deferred path
returns a fresh `Match` whose `evaluate_result()` forwards the same regex
match to the same parser at lines 884–897. Both yield the original text
from `fixed[0]` without a converter. Standard-library checks on CPython
3.12.0 and 3.14.7 reproduced all match spans, capture spans, stopping
positions, and outputs in both snapshots. Captured source was read as
data. The production fingerprint continues to require an unchanged AST
outside the isolated `%f` value, including the initializer derived from
the directive keys.

Only the three IDs in the table leave the recommendation and impact
lists. Each had score 40 with a both-revision path through
`parse.py::findall` to `parse.py::<module>`. There are zero additions or
reroutes. The case drops from 66/95 to **63/95 selected**, with three
draft true positives, 60 false positives, zero false negatives, and 32
true negatives. Overall v7 drops from 388/519 to **385/519**, with 22
draft true positives, 349 false positives, zero false negatives, 134
true negatives, and all 14 uncertain selections. Graph edges, retained
evidence, and the five other case analyses match the predecessor.

The proof accepts up to 256 ASCII characters with the two literal
formats and default search bounds. It verifies the exact join or list
comprehension and its asserted output. The deferred join requires the
literal `evaluate_result=False` and immediate evaluation of each
yielded Match. The list form supports default and explicit case-sensitive
search. Dynamic inputs, custom converters, additional options, explicit
bounds, unproved progress, mismatched assertions, altered initialization,
and independent test-module paths retain evidence. Frozen labels remain
draft. [Successor receipt](../datasets/real-v7-successors/format-findall-v1.json)
· [Source transition](../benchmarks/format-findall-v1-preservation.json)

## Literal eager Parse search successor

`make evaluate-real-v7-format-eager-search` checks three unchanged
tests in `tests/test_search.py` independently in both pinned revisions
of the fractional-seconds case. All spans are zero-based and half-open.

| Test and call line in both revisions | Literal format and input | Search bounds | First match and capture | Exact assertion |
| --- | --- | --- | --- | --- |
| `test_basic` at 5 | `"a {} c"` with `" a b c "` | `[0, 7)` | Match `[1, 6)`, capture `[3, 4)` → `"b"` | `r.fixed == ("b",)` |
| `test_multiline` at 10 | `"age: {:d}\n"` with `"name: Rufus\nage: 42\ncolor: red\n"` | `[0, 31)` | Match `[12, 20)`, capture `[17, 19)` → `"42"` | `r.fixed == (42,)` |
| `test_pos` at 15 | `"a {} c"` with `" a b c "` and positional `2` | `[2, 7)` | The only default match begins at 1. The search from 2 finds no match. | `r is None` |

Public `search` at `parse.py:961–999` creates a fresh parser with the
default empty converter map and forwards `pos`, `endpos`, and
`evaluate_result`. `Parser._search_re` at lines 443–455 compiles the
unanchored expression with default `IGNORECASE | DOTALL`. Lines
515–519 supply `len(string)` as the default end and return `None`
if the first search produces no match. A successful eager search
passes that first match directly to `evaluate_result` at lines 521–522.

The anonymous untyped field returns a lazy nonempty group at lines
679–682 before typed dispatch. The decimal field uses the builtin
`d` branch at lines 732–741 and optional sign handling at lines 812–831.
The proof searches the full decimal pattern, including signed and
base-prefixed alternatives. It checks the first capture for one to
three ASCII digits before converting. An earlier unsupported capture
keeps the recommendation even if a later match would give the asserted
value. `evaluate_result` at lines 568–596 assembles the fixed tuple and
records the group's original span. The untyped group keeps its text,
and the default decimal converter returns the integer `42`.

Standard-library checks on CPython 3.12.0 and 3.14.7 reproduced each
search bound, match span, capture span, and asserted result in both
snapshots. These checks also exercised earlier signed, hexadecimal,
binary, octal, and overlong decimal captures. Captured Python source
was inspected as data. The library ASTs match after masking the
isolated `%f` value, and the initializer builds its regex from the
unchanged directive keys.

Only the three IDs in the table leave the recommendation and impact
lists. Each had score 40 with the both-revision path through
`parse.py::search` to `parse.py::<module>`. There are zero additions
or reroutes. The case drops from 63/95 to **60/95 selected**, with
three draft true positives, 57 false positives, zero false negatives,
and 35 true negatives. Overall v7 drops from 385/519 to **382/519**,
with 22 draft true positives, 346 false positives, zero false negatives,
137 true negatives, and all 14 uncertain selections. Graph edges,
retained evidence, and the five other case analyses match the predecessor.

The proof accepts up to 256 ASCII characters and verifies a direct call
and its exact assertion. It supports the audited untyped format and a
literal label followed by `{:d}` and a newline. The offset route admits
only the audited positional value `2` for the untyped format, with a
default match and no match from that offset. Computed arguments, custom
converters, explicit end bounds, unsupported captures, altered
initialization, and independent test-module paths retain evidence.
Frozen labels remain draft. [Successor receipt](../datasets/real-v7-successors/format-eager-search-v1.json)
· [Source transition](../benchmarks/format-eager-search-v1-preservation.json)

## Literal Parse escaping successor

`make evaluate-real-v7-format-literal-escaping` checks four unchanged
tests in `tests/test_parse.py` independently in both pinned revisions
of the fractional-seconds case. Spans are zero-based and half-open.

| Test and call line in both revisions | Whole match | Capture span and value | Asserted result |
| --- | --- | --- | --- |
| `test_no_match` at 14 | None | None | The direct call returns `None` |
| `test_nothing` at 19 | `[0, 7)` | No capture groups | `r.fixed == ()` and `r.named == {}` |
| `test_question_mark` at 44 | `[0, 10)` | `[1, 8)` → `"teststr"` | `r[0] == "teststr"` |
| `test_pipe` at 50 | `[0, 9)` | `[2, 9)` → `"teststr"` | `r[0] == "teststr"` |

The `PARSE_RE` split at `parse.py:401` separates doubled braces and
fields. `_generate_expression` at lines 601–617 maps `{{` and `}}`
to `\{` and `\}`. The literal text between them yields `\{hello\}`
with zero groups. The default whole-string match rejects `"hello"`
and accepts `"{hello}"`.

The format `'"{}"?'` against `'"teststr"?'` yields the expression
`"(.+?)"\?`. The format `"| {}"` against `"| teststr"` yields
`\| (.+?)`. In both forms, `REGEX_SAFETY` at line 345 matches the
punctuation in the surrounding literal text, and `_regex_replace`
at lines 598–599 prefixes a backslash. `_handle_field` at lines
674–682 creates one anonymous group and returns its lazy nonempty
pattern before typed dispatch.

Public `parse` at lines 931–958 forwards to a fresh parser with its
default flags and empty converter map. `_match_re` at lines 457–462
wraps each expression with `\A` and `\Z`. The anchored match returns
`None` on a miss or eagerly assembles the `Result` at lines 489–501.
`evaluate_result` at lines 568–596 leaves the untyped groups unchanged,
records their spans, and builds the fixed and named collections.
`Result.__getitem__` at lines 872–875 reads the fixed tuple for the
literal integer index `0`. The literal-only match has empty fixed,
named, and capture-span collections.

Independent standard-library checks on CPython 3.12.0 and 3.14.7
reproduced the exact match spans, capture spans, and collections in
both snapshots. Captured source was inspected as data. The parser
ASTs match after masking the isolated `%f` value, and the initializer
derives its regex from the unchanged directive keys.

The four IDs in the table leave the recommendation and impact lists.
Each had score 40 with a both-revision path through `parse.py::parse`
to `parse.py::<module>`. There are zero additions or reroutes. The case
drops from 60/95 to **56/95 selected**, with three draft true positives,
53 false positives, zero false negatives, and 39 true negatives. Overall
v7 drops from 382/519 to **378/519**, with 22 draft true positives,
342 false positives, zero false negatives, 141 true negatives, and all
14 uncertain selections. Graph edges, retained recommendations, and
the five other case analyses match the predecessor.

The proof admits these three literal formats, up to 256 ASCII input
characters, and default options. It checks the exact result access
and assertions. Malformed or unmatched braces, typed fields, computed
input, custom converters, unsupported result access, altered
initialization, and independent test-module paths retain evidence.
Frozen labels remain draft. [Successor receipt](../datasets/real-v7-successors/format-literal-escaping-v1.json)
· [Source transition](../benchmarks/format-literal-escaping-v1-preservation.json)

## Untyped Parse capture and flag successor

`make evaluate-real-v7-format-untyped-flags` checks five calls in four
unchanged tests independently in both pinned revisions of the
fractional-seconds case. Spans are zero-based, half-open character
indices. The euro sign occupies one character in these indices.

| Test and call line in both revisions | Format and input | Flags | Whole match and capture | Exact assertion |
| --- | --- | --- | --- | --- |
| `tests/test_parse.py::test_multiline` at 204 | `"hello\n{}\nworld"` and `"hello\nthere\nworld"` | Default | `[0, 17)`, group `[6, 11)` → `"there"` | `r.fixed[0] == "there"` |
| `tests/test_parse.py::test_unicode` at 56 | `"{}"` and `"t€ststr"` | Default | `[0, 7)`, group `[0, 7)` → `"t€ststr"` | `r[0] == "t€ststr"` |
| `tests/test_bugs.py::test_match_trailing_newline` at 102 | `"{}"` and `"test\n"` | Default | `[0, 5)`, group `[0, 5)` → `"test\n"` | `r[0] == "test\n"` |
| `tests/test_parsetype.py::test_case_sensitivity` at 165 | `"SPAM {} SPAM"` and `"spam spam spam"` | Default | `[0, 14)`, group `[5, 9)` → `"spam"` | `r[0] == "spam"` |
| `tests/test_parsetype.py::test_case_sensitivity` at 167 | Same format and input | `case_sensitive=True` | No match | The direct call returns `None` |

Public `parse` at `parse.py:931–958` forwards the case flag to a fresh
parser with an empty default converter map. Lines 424–427 select
`DOTALL` and add `IGNORECASE` by default. `_generate_expression` at
lines 601–617 preserves the literal newlines and spaces around the
field. `_handle_field` at lines 674–682 records one fixed group and
returns the nonempty lazy `(.+?)` expression before typed dispatch.
`_match_re` at lines 457–462 wraps the expression with `\A` and `\Z`.
The bare capture therefore consumes the entire input, including the
trailing newline under `DOTALL`. The affixed multiline expression
consumes the two literal separators and captures `"there"` between them.

`parse` at lines 489–501 returns `None` if the anchored match fails.
On success, `evaluate_result` at lines 568–596 preserves each untyped
group in the fixed tuple and records its span. `Result.__getitem__`
at lines 872–875 reads that tuple for integer index `0`. The default
case flag permits the lowercase affixes and leaves the captured
`"spam"` unchanged. The second call requires the literal Boolean
`True`, the same format and text, and a miss with `DOTALL` alone.
Either unproved call preserves the recommendation.

Independent standard-library checks on CPython 3.12.0 and 3.14.7
reproduced every span, capture, and result assertion in both revisions.
Captured source was inspected as data. The parser ASTs match after
masking the isolated `%f` value, and the initializer derives its
regex from the unchanged directive keys.

The four tests in the table leave the recommendation and impact lists.
Each had score 40 with a both-revision path through `parse.py::parse`
to `parse.py::<module>`. There are zero additions or reroutes. The case
drops from 56/95 to **52/95 selected**, with three draft true positives,
49 false positives, zero false negatives, and 43 true negatives. Overall
v7 drops from 378/519 to **374/519**, with 22 draft true positives,
338 false positives, zero false negatives, 145 true negatives, and all
14 uncertain selections. Graph edges, retained recommendations, and
the five other case analyses match the predecessor.

The proof admits the three literal formats in the table and up to 256
input characters. The bare capture supports Unicode. The two formats
with literal prefixes and suffixes require ASCII input to bound case
matching. The proof checks the exact index-zero assertion and the
case-sensitive `None` assertion where applicable. Computed inputs or
flags, typed fields, custom converters, unsupported result access,
altered initialization, and independent test-module paths retain
evidence. Frozen labels remain draft. [Successor receipt](../datasets/real-v7-successors/format-untyped-flags-v1.json)
· [Source transition](../benchmarks/format-untyped-flags-v1-preservation.json)

## Parse hyphenated-field successor

`make evaluate-real-v7-format-hyphenated-fields` verifies nine unchanged
tests in `parse_hyphenated_fields`. In `parse.py`, the format tokenizer
at line 401 adds hyphens to the character classes for named fields and
dotted components. `Parser._to_group_name` adds hyphen-to-underscore
normalization and a collision retry for a raw name containing a hyphen.
Both complete library ASTs are pinned, including imports, regex
initialization, anchored matching, and result construction. Identical
token splits preserve the field and literal segments. The admitted
named fields are distinct ASCII identifiers. Neither normalization
changes those identifiers, and they never reach the collision retry.

All rows below are in `tests/test_parse.py`. Line numbers and results
agree in both revisions. Spans are zero-based, half-open character
indices. The tokenizer column omits empty segments.

| Removed test and call line | Format tokens | Whole-match and group spans | Checked result |
| --- | --- | --- | --- |
| `test_fixed`, 68 | `"hello "`, `"{}"` | `[0, 11)`, group 1 `[6, 11)` | `r.fixed == ("world",)` |
| `test_named`, 144 | `"hello "`, `"{name}"` | `[0, 11)`, group 1 `[6, 11)` | `r.named == {"name": "world"}` |
| `test_mixed`, 180 | `"hello "`, `"{}"`, `" "`, `"{name}"`, `" "`, `"{}"`, `" "`, `"{spam}"` | `[0, 28)`, groups 1–4 `[6, 11)`, `[12, 15)`, `[16, 21)`, `[22, 28)` | `r.fixed == ("world", "other")` and `r.named == {"name": "and", "spam": "beings"}` |
| `test_multiline`, 204 | `"hello\n"`, `"{}"`, `"\nworld"` | `[0, 17)`, group 1 `[6, 11)` | `r.fixed[0] == "there"` |
| `test_unicode`, 56 | `"{}"` | `[0, 7)`, group 1 `[0, 7)` | `r[0] == "t€ststr"` |
| `test_no_match`, 14 | `"{{"`, `"hello"`, `"}}"` | No match | `None` for `"hello"` |
| `test_nothing`, 19 | `"{{"`, `"hello"`, `"}}"` | `[0, 7)`, zero groups | `r.fixed == ()` and `r.named == {}` for `"{hello}"` |
| `test_pipe`, 50 | `"\| "`, `"{}"` | `[0, 9)`, group 1 `[2, 9)` | `r[0] == "teststr"` |
| `test_question_mark`, 44 | `'"'`, `"{}"`, `'"?'` | `[0, 10)`, group 1 `[1, 8)` | `r[0] == "teststr"` |

Independent standard-library checks on CPython 3.12.0 and 3.14.7
reproduced the segments, spans, and asserted results for each revision.
Collection inspection verified that the test module adds only two
fresh, undecorated, fixture-free test definitions. Its existing imports,
bindings, and test definitions stay unchanged. Both added tests keep
their score-90, after-revision, single-node evidence.

Each removed test had score 40 and a both-revision fallback through
`parse.py::parse` to `parse.py::<module>`. There are **nine removals,
zero additions, and zero reroutes**. The case moves from 97/97 to
**88/97 selected**, with two draft true positives, 86 false positives,
zero false negatives, and nine true negatives. Overall v7 moves from
374/519 to **365/519 selected**, with 22 draft true positives, 329
false positives, zero false negatives, 154 true negatives, and all
14 uncertain selections. The retained recommendations, graph edges,
and the five other case analyses match the predecessor.

The proof accepts the existing bounded literal shapes with default
options and their exact assertions. Dynamic or typed formats, custom
converters, repeated or normalized-name collisions, altered
initialization, unproved collection, and independent paths retain
evidence. Frozen labels remain draft.
[Successor receipt](../datasets/real-v7-successors/format-hyphenated-fields-v1.json) ·
[Source transition](../benchmarks/format-hyphenated-fields-v1-preservation.json)

## Parse typed captures across the hyphenated-field edit

`make evaluate-real-v7-format-hyphenated-typed-captures` checks ten calls
in eight unchanged tests in `parse_hyphenated_fields`. Each call binds
to the public `parse` function with literal format and input and the
default converter map. The two pinned library ASTs preserve the field
handler, integer converter, eager match and result assembly. The
test module still adds only two plain, fixture-free test definitions.

Both tokenizers produce the splits below. Empty split segments are omitted.
Call lines in `tests/test_parse.py` and spans agree in both revisions.
Spans are zero-based, half-open character indices.

| Removed test and call line | Format tokens | Input | Match and asserted result |
| --- | --- | --- | --- |
| `test_hexadecimal`, 62 | `"{:d}"` | `"abcdef"` | No match. The decimal group requires digits or a supported base prefix. Asserts `r is None`. |
| `test_named_typed`, 187 | `"hello "`, `"{number:d}"`, `" "`, `"{things}"` | `"hello 12 people"` | Whole `[0, 15)` and groups `[6, 8)`, `[9, 15)`. Asserts `r.named == {"number": 12, "things": "people"}`. |
| `test_named_typed`, 189 | `"hello "`, `"{number:w}"`, `" "`, `"{things}"` | `"hello 12 people"` | Same spans. Asserts `r.named == {"number": "12", "things": "people"}`. |
| `test_typed`, 92 | `"hello "`, `"{:d}"`, `" "`, `"{:w}"` | `"hello 12 people"` | Whole `[0, 15)` and groups `[6, 8)`, `[9, 15)`. Asserts `r.fixed == (12, "people")`. |
| `test_typed`, 94 | `"hello "`, `"{:w}"`, `" "`, `"{:w}"` | `"hello 12 people"` | Same spans. Asserts `r.fixed == ("12", "people")`. |
| `test_typed_fail`, 139 | `"hello "`, `"{:d}"`, `" "`, `"{:w}"` | `"hello people 12"` | No match because `"people"` fails the first group. Asserts the direct call is `None`. |
| `test_named_repeated`, 150 | `"{n}"`, `" "`, `"{n}"` | `"x x"` | Whole `[0, 3)` and group `n` at `[0, 1)`. Asserts `r.named == {"n": "x"}`. |
| `test_named_repeated_fail_value`, 162 | `"{n}"`, `" "`, `"{n}"` | `"x y"` | The `n` backreference fails. Asserts `r is None`. |
| `test_named_repeated_type`, 156 | `"{n:d}"`, `" "`, `"{n:d}"` | `"1 1"` | Whole `[0, 3)` and group `n` at `[0, 1)`. Asserts `r.named == {"n": 1}`. |
| `test_named_repeated_type_fail_value`, 168 | `"{n:d}"`, `" "`, `"{n:d}"` | `"1 2"` | The `n` backreference fails before conversion. Asserts `r is None`. |

The admitted names `number`, `things`, and `n` keep their original
group names under both normalizations. A repeated same-type `n`
resolves from the existing name map to `(?P=n)` before the new-name
branch. The anchored match must finish before result assembly, so
failed matches perform no integer conversion. A successful `:d`
capture calls the unchanged converter once for its registered group.
The audited `"12"` and `"1"` values have no sign or base prefix,
so conversion uses base ten. Word and untyped groups preserve their
matched strings. Standard-library checks on CPython 3.12.0 and 3.14.7
reproduced the token splits, matches, capture spans, and asserted results
in both snapshots using captured source as data.

Each test in the table drops its score-40, both-revision fallback through
`parse.py::parse` to `parse.py::<module>`. There are eight removals,
zero additions, and zero reroutes. Both added tests retain direct
after-revision evidence. `test_named_repeated_type_mismatch` retains
its previous evidence. The graph, retained recommendations, and the
five other cases match the predecessor.

| Scope and profile | Selected | Draft TP / FP / FN / TN | Uncertain selected | Precision | Recall |
| --- | ---: | --- | ---: | ---: | ---: |
| Hyphenated fields, predecessor | 88/97 | 2 / 86 / 0 / 9 | 0 | 2/88 (2.27%) | 2/2 (100%) |
| Hyphenated fields, successor | 80/97 | 2 / 78 / 0 / 17 | 0 | 2/80 (2.50%) | 2/2 (100%) |
| V7, predecessor | 365/519 | 22 / 329 / 0 / 154 | 14 | 22/351 (6.27%) | 22/22 (100%) |
| V7, successor | 357/519 | 22 / 321 / 0 / 162 | 14 | 22/343 (6.41%) | 22/22 (100%) |

Precision and recall use the same frozen draft labels and exclude
uncertain definitions. The proof retains fallback for unsupported
converters or numeric forms, mismatched repeat types, normalized-name
collisions, unproved collection, computed arguments, different asserted
outcomes, and independent paths.
[Successor receipt](../datasets/real-v7-successors/format-hyphenated-typed-captures-v1.json) ·
[Source transition](../benchmarks/format-hyphenated-typed-captures-v1-preservation.json)

## Parse alignment and fixed-point captures across the hyphenated-field edit

`make evaluate-real-v7-format-hyphenated-alignment` removes six
recommendations in `parse_hyphenated_fields`. Each had score 40 and
the path from the test through `parse.py::parse` to `parse.py::<module>`
in both revisions. All 14 direct calls bind two literal arguments and
use the default options. The field tokenizers split every format
identically. Anonymous fields use numbered groups. The two named
groups retain the distinct original names `number` and `things`.

| Removed test in `tests/test_parse.py` | Call lines in both snapshots | Captures and exact assertions |
| --- | --- | --- |
| `test_left` | 74 | `{:<}` captures `hello` at `[0,5)` before the padding and literal suffix. Fixed tuple `("hello",)`. |
| `test_right` | 80 | `{:>}` captures `world` at `[12,17)` after the prefix and padding. Fixed tuple `("world",)`. |
| `test_center` | 86 | `{:^}` captures `there` at `[7,12)` between the two runs of spaces. Fixed tuple `("there",)`. |
| `test_named_aligned_typed` | 195, 197, 199 | Left, right and center alignment capture `12` and `people` at `[6,8), [14,20)`, then `[11,13), [14,20)`, then `[11,13), [19,25)`. Each named result is `{"number": 12, "things": "people"}`. |
| `test_sign` | 100, 102, 104, 106 | The absent, plus, minus and space sign specifications all capture `3.1415926` at `[5,14)`. All four fixed tuples are `(3.1415926,)`. |
| `test_precision` | 112, 114, 117, 119 | Captures are `3.1415926` at `[5,14)`, `0.31415` at `[9,16)`, `.31415` at `[9,15)`, and `-.31415` at `[8,15)`. The four fixed tuples are `(3.1415926,)`, `(0.31415,)`, `(0.31415,)`, and `(-0.31415,)`. |

Spans are half-open character offsets into the complete input. Both
captured parsers wrap the group before adding the space padding.
The decimal converter uses base ten for the captured digits and
discards a space if it is captured in the optional sign position.
The fixed-point branch binds the builtin `float`. Width permits
padding before the group. Precision consumes format digits without
rounding the captured value. Independent standard-library checks on
CPython 3.12.0 and 3.14.7 reproduced the splits, spans and asserted
results from both snapshots.

| Scope | Selected | Draft TP / FP / FN / TN | Uncertain selected | Precision | Recall |
| --- | ---: | --- | ---: | ---: | ---: |
| Hyphenated fields, predecessor | 80/97 | 2 / 78 / 0 / 17 | 0 | 2/80 (2.50%) | 2/2 (100%) |
| Hyphenated fields, successor | 74/97 | 2 / 72 / 0 / 23 | 0 | 2/74 (2.70%) | 2/2 (100%) |
| V7, predecessor | 357/519 | 22 / 321 / 0 / 162 | 14 | 22/343 (6.41%) | 22/22 (100%) |
| V7, successor | 351/519 | 22 / 315 / 0 / 168 | 14 | 22/337 (6.53%) | 22/22 (100%) |

The six removals account for the entire delta. There are zero additions
or reroutes. The two added hyphenated-field tests keep direct
after-revision evidence, and `test_named_repeated_type_mismatch`
keeps its module path. All retained scores, evidence, graph edges and
the five other case analyses match the predecessor. Precision and recall
exclude uncertain definitions and use the same frozen draft labels.

The exclusion requires the pinned library initialization, isolated
registration of the added tests, and agreement on every call and
assertion in both revisions. Computed arguments, custom fill or
converters, ambiguous names, unsupported numeric forms, altered
collection, and independent paths continue to receive recommendations.
[Successor receipt](../datasets/real-v7-successors/format-hyphenated-alignment-v1.json) ·
[Source transition](../benchmarks/format-hyphenated-alignment-v1-preservation.json)

## Batched offline replay

Run `make evaluate-real-v7-suite` to verify the reference and all 18
successors. The suite checks that its profile sequence matches the receipt
inventory, then runs the reference validator and each successor's existing
receipt and measurement checks. Those measurements validate provenance,
evidence, and discrepancies for each profile. Each profile runs once and
supplies its verified report to the next profile's predecessor check.
The reports exposed to the writer are copies, so modifying one cannot
change the next predecessor.

The suite prints each profile's metrics and writes all 20 report
filenames in `reports/`. A failed check exits nonzero and stops before
any dependent profile runs. Reports already verified in that invocation
remain available. The original Make targets still support individual
replays. To write a suite run to a separate directory, use
`.venv/bin/python -m codeimpact.v7_suite --output-dir reports/v7-repeat`.

The original batching measurement produced the same 16 reports as
the standalone run. The three hyphenated-field successors bring the
suite to 19 profiles. Guarded writes adds the twentieth, selecting **349/519**
with 313 draft false positives, zero false negatives and 14 uncertain selections.
[Timing and verification](VALIDATION.md#batched-v7-offline-gate)

## Schema guarded dictionary writes

The two Schema cases lost one recommendation each. Both losses were the
unchanged `test_schema.py::test_json_schema_array`. No test gained a
recommendation or received replacement evidence. The other four v7 cases
retained their complete stable reports. Metrics below use the same frozen
draft labels, with uncertain selections excluded from precision and recall.

| Case | Selected, before → after | TP | FP | FN | TN | Classified precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Named subschema titles | 53 → 52 of 104 | 8 | 45 → 44 | 0 | 51 → 52 | 8/53 (15.09%) → 8/52 (15.38%) | 8/8 both |
| Null type | 52 → 51 of 103 | 2 | 50 → 49 | 0 | 51 → 52 | 2/52 (3.85%) → 2/51 (3.92%) | 2/2 both |
| All v7 | 351 → 349 of 519 | 22 | 315 → 313 | 0 | 168 → 170 | 22/337 (6.53%) → 22/335 (6.57%) | 22/22 both |

All 14 uncertain tests remained selected. The successor has 335 conservative
module/import explanations and 14 directly changed tests. The pinned receipt
contains the test IDs for each case and its remaining discrepancies.
[Successor](../datasets/real-v7-successors/guarded-writes-v1.json) ·
[Engine and evaluator transition](../benchmarks/guarded-writes-v1-preservation.json)

### What the three rows establish

All 45 named-title and 50 null-type draft false positives initially used
the same score-40, both-revision path from the test to
`test_schema.py::<module>`, then to `schema/__init__.py::<module>`.
The import identifies the producer. The call graph does not carry the
constructor's row values into the nested recursive `_json_schema` renderer.
A missing resolved call gives no basis for removing that import path.

In each of the four snapshots, the imported `Schema` binds to the source
class. The direct pytest table supplies the only constructor argument. Its
defaults leave the name and description absent, references disabled, and
extra keys enabled only by explicit choice. The direct call passes
`"my-id"` to `json_schema`. It allocates fresh result, reference and
definition dictionaries. Each resulting root contains `"type": "array"`,
that literal ID and the draft-07 schema URI. The following entries complete
the assertion in both revisions.

| Input | Branch taken | Exact root `items` |
| --- | --- | --- |
| `[1, 2, 3]` | Multiple elements construct an unnamed `Schema(Or(*s))`. All three alternatives are comparable and the length exceeds one. | `{"enum": [1, 2, 3]}` |
| `[1]` | The single-element path wraps the integer in an unnamed schema. The comparable value is non-null and its JSON value is the same integer. | `{"const": 1}` |
| `[str]` | The single element is the unshadowed builtin type. The type-name lookup returns `"string"`. | `{"type": "string"}` |

The named-title edit inserts one result write guarded by `schema.name and
not title`. Every visited schema here is unnamed. The null-type edit changes
the value of two writes guarded by an identity test against `None`, for a
comparable schema or a singleton comparable alternative. Each row bypasses
both writes. Neither edit changes the returned local array data, initialization
or dependency edges. The analysis reads the captured Python as data.
[Named-title source and provenance](../datasets/real-v7/provenance/schema_named_subschema_titles.json) ·
[Null-type source and provenance](../datasets/real-v7/provenance/schema_null_type.json)

The rule compares the residual production modules after eliminating only
writes whose conditions are false for every row. The compact form derives
field facts from ordinary constructor assignments and a fresh dictionary
returned by the method. A differently named `Envelope.render` fixture
exercises both an inserted write and a changed write value. The recursive
form pins the rest of the audited module AST. An unrelated production edit,
unresolved binding, callback, collection hook or unproved row keeps fallback.

Collection is a separate obligation. In these snapshots the test module
imports the same package exports, binds pytest's marker and `raises`,
builds its exception context, and evaluates unchanged decorators, including
constructors in neighboring tables. None calls the renderer at collection.
The named-title change updates literal expected dictionaries in five test
bodies and adds an undecorated, fixture-free test for two named alternatives.
The null-type change updates one expectation and renames an unreferenced
test without changing its body. The distribution setup has no pytest plugin
entry point and the captured tree has no conftest. The proof assumes ordinary
pytest collection in this source context. Reflective access to shared state in
another test body retains fallback. Dynamic installation or an uncaptured
plugin is outside the model.

### Why other Schema tests stayed selected

In the named-title and null-type cases respectively, 42 and 47 of the
remaining draft false positives have no literal parameter table. This rule
does not establish all their constructor options, callbacks, key types or
recursive inputs. The same two additional parameterized tests stay selected
in both cases. `test_json_schema_root_not_dict` includes eager `Or` and
`And` objects and mixed root types. `test_json_schema_additional_properties`
constructs dictionary schemas with `Optional(str)` and passes a second
constructor option. Both exceed the array proof. These 44 and 49
recommendations retain their original scores and exact evidence. The full
per-test inventory is in each case's `remaining.false_positives` in the
successor receipt. The direct edits and the other draft-affected tests
also retain their original evidence.

### Fresh validation on Pathvalidate

The selection protocol, both supported source snapshots, MIT license and
tree receipts, and nine draft source labels were frozen before candidate
measurement. The initial Voluptuous candidate's relevant file falls outside
test discovery. The predeclared reserve yielded the first eligible filename
validator edit in Pathvalidate. The change builds error-formatting data in
the Windows validation branch and edits an exception assertion. The actual
first parent is `b93fce774101fd78954ab17fd0f9f084ca8c3cad` and the head
is `2f5b3a115a1ac75a25a40b92239771cfd06f5011`.
[Protocol and exclusions](../datasets/schema-validation/PROTOCOL.md) ·
[Label rationales and spans](../datasets/schema-validation/labels.json) ·
[Upstream change](https://github.com/thombashi/pathvalidate/commit/2f5b3a115a1ac75a25a40b92239771cfd06f5011)

| Method | Selected | TP / FP / FN / TN | Uncertain selected / unselected | Classified precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: |
| Merged analyzer at `9064e24` | 9/9 | 2 / 6 / 0 / 0 | 1 / 0 | 25% | 2/2 |
| Guarded writes | 9/9 | 2 / 6 / 0 / 0 | 1 / 0 | 25% | 2/2 |
| One-hop changed modules | 9/9 | 2 / 6 / 0 / 0 | 1 / 0 | 25% | 2/2 |

All nine live in the edited test file. The validator uses inheritance,
platform checks and exception construction outside the supported record
builder. The candidate and merged full report digests agree. No test was
newly missed. `Test_validate_filename.test_normal_multibyte` stays uncertain
because reaching the affected Windows path depends on the host encoding.
Independent review is pending. The fresh slice showed no precision gain,
and its two affected definitions give limited evidence about recall.
The next accuracy measurement should expand the predeclared fresh sample
before using any of these nine labels for development.
[First result with exact IDs](../datasets/schema-validation/first-result.json)

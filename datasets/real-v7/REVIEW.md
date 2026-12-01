# Real-repository label review pack

Generated from pinned source and frozen labels; this command does not run the analyzer.
Labels were initially agent drafted; per-case review status is recorded below.
This pack alone does not establish independent review or upstream test execution.

Read [the protocol](PROTOCOL.md) first. Review source and uncertain labels before results.
Record your name, date and review reference only after checking every label in a case.
Discuss disagreements explicitly; do not relabel tests just to match recommendations.

Counts are static definition IDs, not parametrized cases or inherited test executions.
Affected means dependency on a changed callable/default, not expected assertion failure.
An import or class construction alone does not exercise all methods.
Uncertain cases remain in the denominator inventory.

## parse_fractional_seconds

[r1chardj0n3s/parse](https://github.com/r1chardj0n3s/parse/commit/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61) — Accept one through six digits when compiling a strptime-style %f field.

Before: `8ae5d3090f9b4ebf5470d65919820f8ee0d92a2a`; after: `b1d2121902a0d3a2e3a58758d24dad1ead9a3c61`.

Label status: **draft**; author: CodeImpact source audit; reviewer: none.
Frozen label SHA-256: `50df6887591e81a50162323e7a78d3a3b33e0d95726f05e504e1fee349e6ffd5`.

### Complete Python change

````diff
--- base/parse.py
+++ head/parse.py
@@ -307,7 +307,7 @@
     "%p": "(?:AM|PM)",
     "%M": "[0-9]{2}",
     "%S": "[0-9]{2}",
-    "%f": "[0-9]{6}",
+    "%f": "[0-9]{1,6}",
     "%z": "[+|-][0-9]{2}(:?[0-9]{2})?(:?[0-9]{2})?",
     # "%Z": punt
     "%j": "[0-9]{1,3}",
--- base/tests/test_parse.py
+++ head/tests/test_parse.py
@@ -373,6 +373,23 @@
 def test_flexible_datetime_with_colon():
     r = parse.parse("{dt:%Y-%m-%d %H:%M:%S}", "2023-11-21 13:23:27")
     assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27)
+
+
+def test_datetime_with_various_subsecond_precision():
+    r = parse.parse("{dt:%Y-%m-%d %H:%M:%S.%f}", "2023-11-21 13:23:27.123456")
+    assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27, 123456)
+
+    r = parse.parse("{dt:%Y-%m-%d %H:%M:%S.%f}", "2023-11-21 13:23:27.12345")
+    assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27, 123450)
+
+    r = parse.parse("{dt:%Y-%m-%d %H:%M:%S.%f}", "2023-11-21 13:23:27.1234")
+    assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27, 123400)
+
+    r = parse.parse("{dt:%Y-%m-%d %H:%M:%S.%f}", "2023-11-21 13:23:27.123")
+    assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27, 123000)
+
+    r = parse.parse("{dt:%Y-%m-%d %H:%M:%S.%f}", "2023-11-21 13:23:27.0")
+    assert r.named["dt"] == datetime(2023, 11, 21, 13, 23, 27, 0)
 
 
 @pytest.mark.skipif(
````

### Draft labels and source

#### expected_affected (3)

- [ ] [`tests/test_parse.py::test_datetime_with_various_subsecond_precision`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L378-L392) — The added datetime rows directly use %f with one through six fractional digits and assert the resulting microseconds.
- [ ] [`tests/test_parse.py::test_flexible_time_ms`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L425-L427) — Its explicit %M:%S:%f format reads the edited %f regex entry even with an existing six-digit value.
- [ ] [`tests/test_parse.py::test_strftime_strptime_roundtrip`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L753-L758) — The format is built from dt_format_to_regex keys other than %z, so it includes %f and reaches the edited entry in both revisions.

#### expected_unaffected (92)

- [ ] [`tests/test_bugs.py::test_dotted_type_conversion_pull_8`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L27-L34) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_match_trailing_newline`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L101-L103) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_named_date_issue7`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L13-L24) — The formats and result checks around `datetime`, `parse.FixedTzOffset` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_pickling_bug_110`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L76-L79) — The formats and result checks around `parse.compile`, `pickle.dumps` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_pm_handling_issue57`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L42-L46) — The formats and result checks around `datetime`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_pm_overflow_issue16`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L37-L39) — The formats and result checks around `datetime`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_tz_compare_to_None`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L7-L10) — Timezone equality bypasses datetime pattern construction.
- [ ] [`tests/test_bugs.py::test_unmatched_brace_doesnt_match`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L71-L73) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_unused_centered_alignment_bug`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L82-L91) — The formats and result checks around `parse.parse`, `parse.search` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_unused_left_alignment_bug`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L94-L98) — The formats and result checks around `parse.parse`, `parse.search` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_bugs.py::test_user_type_with_group_count_issue60`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_bugs.py#L49-L68) — The formats and result checks around `int`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_findall.py::test_case_sensitivity`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_findall.py#L21-L26) — The formats and result checks around `parse.findall` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_findall.py::test_findall`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_findall.py#L4-L8) — The formats and result checks around `''.join`, `parse.findall` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_findall.py::test_no_evaluate_result`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_findall.py#L11-L18) — The formats and result checks around `''.join`, `m.evaluate_result` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_center`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L84-L87) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_custom_type`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L123-L134) — The formats and result checks around `''.join`, `int` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_datetime_group_count`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L608-L623) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_datetimes`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L448-L605) — The formats and result checks around `datetime`, `datetime.today` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_fixed`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L66-L69) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_dates_j`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L435-L440) — The formats and result checks around `date`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_dates_single_digit`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L430-L432) — The formats and result checks around `date`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_dates_year_current_year_inferred`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L443-L445) — The formats and result checks around `date`, `datetime.today` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_datetime_with_colon`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L373-L375) — The formats and result checks around `datetime`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_datetime_with_timezone`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L398-L402) — The formats and result checks around `datetime`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_datetime_with_timezone_that_has_colons`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L408-L412) — The formats and result checks around `datetime`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_datetimes`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L349-L370) — The formats and result checks around `date`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_time`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L415-L417) — The formats and result checks around `parse.parse`, `time` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_flexible_time_no_hour`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L420-L422) — The formats and result checks around `parse.parse`, `time` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_hexadecimal`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L60-L63) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_left`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L72-L75) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_letters`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L742-L750) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_mixed`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L178-L182) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_mixed_type_variant`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L680-L730) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_mixed_types`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L626-L677) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_multiline`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L203-L205) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L142-L145) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named_aligned_typed`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L193-L200) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named_repeated`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L148-L151) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named_repeated_fail_value`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L160-L163) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named_repeated_type`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L154-L157) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named_repeated_type_fail_value`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L166-L169) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named_repeated_type_mismatch`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L172-L175) — The formats and result checks around `parse.compile` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_named_typed`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L185-L190) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_no_evaluate_result`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L24-L28) — The formats and result checks around `match.evaluate_result`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_no_match`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L12-L14) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_nothing`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L17-L21) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_numbers`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L233-L339) — The formats and result checks around `float`, `int` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_parser_format`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L761-L765) — The formats and result checks around `parse.compile`, `parser.format.format` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_pipe`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L48-L51) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_precision`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L110-L120) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_question_mark`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L42-L45) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_regular_expression`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L31-L39) — The formats and result checks around `parse.parse`, `s.replace` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_right`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L78-L81) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_sign`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L98-L107) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_spans`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L208-L230) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_too_many_fields`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L734-L739) — The formats and result checks around `p.parse`, `parse.compile` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_two_datetimes`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L342-L346) — The formats and result checks around `datetime`, `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_typed`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L90-L95) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_typed_fail`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L137-L139) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parse.py::test_unicode`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parse.py#L54-L57) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_case_sensitivity`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L164-L167) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_decimal_value`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L170-L174) — The formats and result checks around `'test {}'.format`, `Decimal` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_int_convert_stateless_base`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L213-L216) — The formats and result checks around `parse.Parser`, `parser.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_pattern_should_be_used`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L28-L42) — The formats and result checks around `assert_match`, `assert_mismatch` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_pattern_should_be_used2`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L45-L71) — The formats and result checks around `'|'.join`, `assert_match` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_width_constraints`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L186-L194) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_width_empty_input`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L204-L210) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_width_multi_int`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L197-L201) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_width_str`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L177-L183) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_with_pattern`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L74-L84) — The formats and result checks around `assert_match`, `assert_mismatch` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_with_pattern_and_regex_group_count`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L87-L113) — The formats and result checks around `assert_fixed_match`, `assert_fixed_mismatch` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_with_pattern_and_regex_group_count_is_none`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L141-L161) — The formats and result checks around `assert_fixed_match`, `assert_fixed_mismatch` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_parsetype.py::test_with_pattern_and_wrong_regex_group_count_raises_error`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_parsetype.py#L116-L138) — The formats and result checks around `int`, `parse.Parser` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_bird`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L39-L41) — The formats and result checks around `_test_expression` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_braces`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L10-L12) — The formats and result checks around `_test_expression` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_dict_style_fields`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L78-L82) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_dot_separated_fields`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L70-L75) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_dot_separated_fields_name_collisions`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L85-L91) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_fixed`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L15-L18) — The formats and result checks around `_test_expression` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_format_variety`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L44-L67) — The formats and result checks around `_`, `d.get` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_invalid_groupnames_are_handled_gracefully`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L94-L96) — The formats and result checks around `parse.parse` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_named`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L21-L24) — The formats and result checks around `_test_expression` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_named_typed`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L27-L30) — The formats and result checks around `_test_expression` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_pattern.py::test_numbered`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_pattern.py#L33-L36) — The formats and result checks around `_test_expression` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_result.py::test_contains`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_result.py#L34-L38) — The formats and result checks around `parse.Result` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_result.py::test_fixed_access`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_result.py#L6-L13) — The formats and result checks around `parse.Result` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_result.py::test_named_access`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_result.py#L25-L31) — The formats and result checks around `parse.Result` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_result.py::test_slice_access`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_result.py#L16-L22) — The formats and result checks around `parse.Result` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_search.py::test_basic`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_search.py#L4-L6) — The formats and result checks around `parse.search` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_search.py::test_multiline`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_search.py#L9-L11) — The formats and result checks around `parse.search` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_search.py::test_no_evaluate_result`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_search.py#L19-L24) — The formats and result checks around `match.evaluate_result`, `parse.search` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.
- [ ] [`tests/test_search.py::test_pos`](https://github.com/r1chardj0n3s/parse/blob/b1d2121902a0d3a2e3a58758d24dad1ead9a3c61/tests/test_search.py#L14-L16) — The formats and result checks around `parse.search` omit the strptime %f directive. Other numeric or datetime formats bypass its table entry.

#### unclassified (0)


### Outside discovery (0)


## parse_hyphenated_fields

[r1chardj0n3s/parse](https://github.com/r1chardj0n3s/parse/commit/9c9ec7fe886c195a369446ec5f2a57930b627f8a) — Accept hyphens in field names and normalize their capture-group names without collisions.

Before: `e0c19dcf7b8192630fcf4692c771860585b669e8`; after: `9c9ec7fe886c195a369446ec5f2a57930b627f8a`.

Label status: **draft**; author: CodeImpact source audit; reviewer: none.
Frozen label SHA-256: `37e3354c4e115d0a0a09f3b296f64dcb227dc4198851e184a812428b4bce93bf`.

### Complete Python change

````diff
--- base/parse.py
+++ head/parse.py
@@ -398,7 +398,7 @@
     return locals()
 
 
-PARSE_RE = re.compile(r"({{|}}|{\w*(?:\.\w+|\[[^]]+])*(?::[^}]+)?})")
+PARSE_RE = re.compile(r"({{|}}|{[\w-]*(?:\.[\w-]+|\[[^]]+])*(?::[^}]+)?})")
 
 
 class Parser(object):
@@ -619,7 +619,7 @@
     def _to_group_name(self, field):
         # return a version of field which can be used as capture group, even
         # though it might contain '.'
-        group = field.replace(".", "_").replace("[", "_").replace("]", "_")
+        group = field.replace(".", "_").replace("[", "_").replace("]", "_").replace("-", "_")
 
         # make sure we don't collide ("a.b" colliding with "a_b")
         n = 1
@@ -629,6 +629,8 @@
                 group = field.replace(".", "_" * n)
             elif "_" in field:
                 group = field.replace("_", "_" * n)
+            elif "-" in field:
+                group = field.replace("-", "_" * n)
             else:
                 raise KeyError("duplicated group name %r" % (field,))
 
--- base/tests/test_parse.py
+++ head/tests/test_parse.py
@@ -763,3 +763,23 @@
     assert parser.format.format("world") == "hello world"
     with pytest.raises(AttributeError):
         parser.format = "hi {}"
+
+
+def test_hyphen_inside_field_name():
+    # https://github.com/r1chardj0n3s/parse/issues/86
+    # https://github.com/python-openapi/openapi-core/issues/672
+    template = "/local/sub/{user-id}/duration"
+    assert parse.Parser(template).named_fields == ["user_id"]
+    string = "https://dummy_server.com/local/sub/1647222638/duration"
+    result = parse.search(template, string)
+    assert result["user-id"] == "1647222638"
+
+
+def test_hyphen_inside_field_name_collision_handling():
+    template = "/foo/{user-id}/{user_id}/{user.id}/bar/"
+    assert parse.Parser(template).named_fields == ["user_id", "user__id", "user___id"]
+    string = "/foo/1/2/3/bar/"
+    result = parse.search(template, string)
+    assert result["user-id"] == "1"
+    assert result["user_id"] == "2"
+    assert result["user.id"] == "3"
````

### Draft labels and source

#### expected_affected (2)

- [ ] [`tests/test_parse.py::test_hyphen_inside_field_name`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L768-L775) — The new user-id field uses the widened field-name pattern and the dash-to-underscore capture name.
- [ ] [`tests/test_parse.py::test_hyphen_inside_field_name_collision_handling`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L778-L785) — The new user-id, user_id, and user.id fields exercise the changed capture-name collision sequence.

#### expected_unaffected (95)

- [ ] [`tests/test_bugs.py::test_dotted_type_conversion_pull_8`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L27-L34) — The dotted or underscored field names use the existing escape and collision routes. The new hyphen branch cannot apply.
- [ ] [`tests/test_bugs.py::test_match_trailing_newline`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L101-L103) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_named_date_issue7`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L13-L24) — The visible format inputs or result checks around `datetime`, `parse.FixedTzOffset` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_pickling_bug_110`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L76-L79) — The visible format inputs or result checks around `parse.compile`, `pickle.dumps` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_pm_handling_issue57`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L42-L46) — The visible format inputs or result checks around `datetime`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_pm_overflow_issue16`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L37-L39) — The visible format inputs or result checks around `datetime`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_tz_compare_to_None`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L7-L10) — The FixedTzOffset-to-None comparison exercises timezone equality without compiling a field.
- [ ] [`tests/test_bugs.py::test_unmatched_brace_doesnt_match`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L71-L73) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_unused_centered_alignment_bug`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L82-L91) — The visible format inputs or result checks around `parse.parse`, `parse.search` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_unused_left_alignment_bug`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L94-L98) — The visible format inputs or result checks around `parse.parse`, `parse.search` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_bugs.py::test_user_type_with_group_count_issue60`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_bugs.py#L49-L68) — The visible format inputs or result checks around `int`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_findall.py::test_case_sensitivity`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_findall.py#L21-L26) — The visible format inputs or result checks around `parse.findall` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_findall.py::test_findall`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_findall.py#L4-L8) — The visible format inputs or result checks around `''.join`, `parse.findall` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_findall.py::test_no_evaluate_result`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_findall.py#L11-L18) — The visible format inputs or result checks around `''.join`, `m.evaluate_result` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_center`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L84-L87) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_custom_type`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L123-L134) — The visible format inputs or result checks around `''.join`, `int` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_datetime_group_count`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L608-L623) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_datetime_with_various_subsecond_precision`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L378-L392) — The visible format inputs or result checks around `datetime`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_datetimes`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L448-L605) — The visible format inputs or result checks around `datetime`, `datetime.today` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_fixed`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L66-L69) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_dates_j`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L435-L440) — The visible format inputs or result checks around `date`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_dates_single_digit`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L430-L432) — The visible format inputs or result checks around `date`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_dates_year_current_year_inferred`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L443-L445) — The visible format inputs or result checks around `date`, `datetime.today` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_datetime_with_colon`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L373-L375) — The visible format inputs or result checks around `datetime`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_datetime_with_timezone`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L398-L402) — The visible format inputs or result checks around `datetime`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_datetime_with_timezone_that_has_colons`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L408-L412) — The visible format inputs or result checks around `datetime`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_datetimes`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L349-L370) — The visible format inputs or result checks around `date`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_time`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L415-L417) — The visible format inputs or result checks around `parse.parse`, `time` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_time_ms`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L425-L427) — The visible format inputs or result checks around `parse.parse`, `time` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_flexible_time_no_hour`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L420-L422) — The visible format inputs or result checks around `parse.parse`, `time` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_hexadecimal`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L60-L63) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_left`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L72-L75) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_letters`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L742-L750) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_mixed`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L178-L182) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_mixed_type_variant`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L680-L730) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_mixed_types`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L626-L677) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_multiline`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L203-L205) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L142-L145) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named_aligned_typed`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L193-L200) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named_repeated`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L148-L151) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named_repeated_fail_value`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L160-L163) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named_repeated_type`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L154-L157) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named_repeated_type_fail_value`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L166-L169) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named_repeated_type_mismatch`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L172-L175) — The visible format inputs or result checks around `parse.compile` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_named_typed`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L185-L190) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_no_evaluate_result`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L24-L28) — The visible format inputs or result checks around `match.evaluate_result`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_no_match`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L12-L14) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_nothing`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L17-L21) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_numbers`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L233-L339) — The visible format inputs or result checks around `float`, `int` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_parser_format`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L761-L765) — The visible format inputs or result checks around `parse.compile`, `parser.format.format` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_pipe`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L48-L51) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_precision`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L110-L120) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_question_mark`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L42-L45) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_regular_expression`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L31-L39) — The visible format inputs or result checks around `parse.parse`, `s.replace` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_right`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L78-L81) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_sign`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L98-L107) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_spans`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L208-L230) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_strftime_strptime_roundtrip`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L753-L758) — The generated format has an anonymous field whose format specifier is built from the captured datetime codes; the changed name grammar is unused.
- [ ] [`tests/test_parse.py::test_too_many_fields`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L734-L739) — The visible format inputs or result checks around `p.parse`, `parse.compile` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_two_datetimes`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L342-L346) — The visible format inputs or result checks around `datetime`, `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_typed`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L90-L95) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_typed_fail`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L137-L139) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parse.py::test_unicode`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parse.py#L54-L57) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_case_sensitivity`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L164-L167) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_decimal_value`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L170-L174) — The visible format inputs or result checks around `'test {}'.format`, `Decimal` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_int_convert_stateless_base`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L213-L216) — The visible format inputs or result checks around `parse.Parser`, `parser.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_pattern_should_be_used`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L28-L42) — The visible format inputs or result checks around `assert_match`, `assert_mismatch` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_pattern_should_be_used2`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L45-L71) — The visible format inputs or result checks around `'|'.join`, `assert_match` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_width_constraints`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L186-L194) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_width_empty_input`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L204-L210) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_width_multi_int`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L197-L201) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_width_str`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L177-L183) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_with_pattern`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L74-L84) — The visible format inputs or result checks around `assert_match`, `assert_mismatch` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_with_pattern_and_regex_group_count`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L87-L113) — The visible format inputs or result checks around `assert_fixed_match`, `assert_fixed_mismatch` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_with_pattern_and_regex_group_count_is_none`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L141-L161) — The visible format inputs or result checks around `assert_fixed_match`, `assert_fixed_mismatch` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_parsetype.py::test_with_pattern_and_wrong_regex_group_count_raises_error`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_parsetype.py#L116-L138) — The visible format inputs or result checks around `int`, `parse.Parser` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_bird`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L39-L41) — The visible format inputs or result checks around `_test_expression` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_braces`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L10-L12) — The visible format inputs or result checks around `_test_expression` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_dict_style_fields`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L78-L82) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_dot_separated_fields`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L70-L75) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_dot_separated_fields_name_collisions`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L85-L91) — The dotted or underscored field names use the existing escape and collision routes. The new hyphen branch cannot apply.
- [ ] [`tests/test_pattern.py::test_fixed`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L15-L18) — The visible format inputs or result checks around `_test_expression` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_format_variety`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L44-L67) — The visible format inputs or result checks around `_`, `d.get` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_invalid_groupnames_are_handled_gracefully`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L94-L96) — The visible format inputs or result checks around `parse.parse` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_named`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L21-L24) — The visible format inputs or result checks around `_test_expression` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_named_typed`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L27-L30) — The visible format inputs or result checks around `_test_expression` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_pattern.py::test_numbered`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_pattern.py#L33-L36) — The visible format inputs or result checks around `_test_expression` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_result.py::test_contains`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_result.py#L34-L38) — Result access reads the existing fixed or named result after parsing a format whose fields contain no hyphen.
- [ ] [`tests/test_result.py::test_fixed_access`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_result.py#L6-L13) — Result access reads the existing fixed or named result after parsing a format whose fields contain no hyphen.
- [ ] [`tests/test_result.py::test_named_access`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_result.py#L25-L31) — Result access reads the existing fixed or named result after parsing a format whose fields contain no hyphen.
- [ ] [`tests/test_result.py::test_slice_access`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_result.py#L16-L22) — Result access reads the existing fixed or named result after parsing a format whose fields contain no hyphen.
- [ ] [`tests/test_search.py::test_basic`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_search.py#L4-L6) — The visible format inputs or result checks around `parse.search` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_search.py::test_multiline`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_search.py#L9-L11) — The visible format inputs or result checks around `parse.search` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_search.py::test_no_evaluate_result`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_search.py#L19-L24) — The visible format inputs or result checks around `match.evaluate_result`, `parse.search` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.
- [ ] [`tests/test_search.py::test_pos`](https://github.com/r1chardj0n3s/parse/blob/9c9ec7fe886c195a369446ec5f2a57930b627f8a/tests/test_search.py#L14-L16) — The visible format inputs or result checks around `parse.search` use anonymous fields or field names without hyphens; the widened field-name and normalization branches do not alter them.

#### unclassified (0)


### Outside discovery (0)


## schema_named_subschema_titles

[keleshev/schema](https://github.com/keleshev/schema/commit/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d) — Emit titles for named nested schemas and named reference definitions.

Before: `c3aea90689f7adbc14f6eec8a39bc653d3f7ae41`; after: `481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d`.

Label status: **draft**; author: CodeImpact source audit; reviewer: none.
Frozen label SHA-256: `f3c725f93db9f230a143e4d9858d208633d7b93c7e1ac3b084eb2fc466da3088`.

### Complete Python change

````diff
--- base/schema/__init__.py
+++ head/schema/__init__.py
@@ -671,6 +671,9 @@
 
                 return_schema["$ref"] = "#/definitions/" + cast(str, schema.name)
             else:
+                if schema.name and not title:
+                    return_schema["title"] = schema.name
+
                 if flavor == TYPE:
                     # Handle type
                     return_schema["type"] = _get_type_name(s)
--- base/test_schema.py
+++ head/test_schema.py
@@ -1443,6 +1443,46 @@
     }
 
 
+def test_json_schema_title_in_or():
+    s = Schema(
+        {
+            "test": Or(
+                Schema(
+                    "option1", name="Option 1", description="This is the first option"
+                ),
+                Schema(
+                    "option2",
+                    name="Option 2",
+                    description="This is the second option",
+                ),
+            )
+        }
+    )
+    assert s.json_schema("my-id") == {
+        "$schema": "http://json-schema.org/draft-07/schema#",
+        "$id": "my-id",
+        "properties": {
+            "test": {
+                "anyOf": [
+                    {
+                        "const": "option1",
+                        "title": "Option 1",
+                        "description": "This is the first option",
+                    },
+                    {
+                        "const": "option2",
+                        "title": "Option 2",
+                        "description": "This is the second option",
+                    },
+                ]
+            }
+        },
+        "required": ["test"],
+        "additionalProperties": False,
+        "type": "object",
+    }
+
+
 def test_json_schema_description_nested():
     s = Schema(
         {
@@ -1588,8 +1628,16 @@
 
     assert generated_json_schema == {
         "definitions": {
-            "Inner test": {"items": {"type": "string"}, "type": "array"},
-            "Inner test2": {"items": {"type": "string"}, "type": "array"},
+            "Inner test": {
+                "items": {"type": "string"},
+                "type": "array",
+                "title": "Inner test",
+            },
+            "Inner test2": {
+                "items": {"type": "string"},
+                "type": "array",
+                "title": "Inner test2",
+            },
         },
         "anyOf": [
             {"$ref": "#/definitions/Inner test"},
@@ -1775,6 +1823,7 @@
         "definitions": {
             "sub_schema": {
                 "type": "object",
+                "title": "sub_schema",
                 "properties": {"sub_key1": {"type": "integer"}},
                 "required": ["sub_key1"],
                 "additionalProperties": False,
@@ -1824,6 +1873,7 @@
                     "sub_key1": {"description": "Sub key 1", "type": "integer"}
                 },
                 "required": ["sub_key1"],
+                "title": "sub_schema",
                 "additionalProperties": False,
             }
         },
@@ -1855,6 +1905,7 @@
         "definitions": {
             "sub_schema": {
                 "type": "object",
+                "title": "sub_schema",
                 "properties": {
                     "sub_key1": {"type": "integer"},
                     "sub_key2": {"$ref": "#/definitions/sub_sub_schema"},
@@ -1864,6 +1915,7 @@
             },
             "sub_sub_schema": {
                 "type": "object",
+                "title": "sub_sub_schema",
                 "properties": {"sub_sub_key1": {"type": "integer"}},
                 "required": ["sub_sub_key1"],
                 "additionalProperties": False,
@@ -1894,6 +1946,7 @@
         "definitions": {
             "person": {
                 "type": "object",
+                "title": "person",
                 "properties": {
                     "name": {"type": "string"},
                     "children": {
````

### Draft labels and source

#### expected_affected (8)

- [ ] [`test_schema.py::test_json_schema_definitions`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1808-L1832) — The generated definition for sub_schema now includes its name as a title.
- [ ] [`test_schema.py::test_json_schema_definitions_and_literals`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1835-L1880) — The named reference definition adds the title alongside its existing Literal key metadata.
- [ ] [`test_schema.py::test_json_schema_definitions_nested`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1883-L1924) — Both the outer and nested named reference definitions reach the new title assignment.
- [ ] [`test_schema.py::test_json_schema_definitions_recursive`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1927-L1961) — The recursive person definition enters the named title branch on the definition pass.
- [ ] [`test_schema.py::test_json_schema_ref_in_list`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1620-L1648) — The two named list alternatives populate definitions through the changed named-title branch.
- [ ] [`test_schema.py::test_json_schema_title_and_description`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1416-L1443) — The named Product root reaches the added assignment. The existing Literal key title is supplied separately.
- [ ] [`test_schema.py::test_json_schema_title_in_or`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1446-L1483) — The new literal Or alternatives each wrap a named Schema and assert the generated nested titles.
- [ ] [`test_schema.py::test_json_schema_with_title`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L893-L903) — The named root reaches the added title assignment; the final root metadata already writes the same title.

#### expected_unaffected (96)

- [ ] [`test_schema.py::test_and`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L111-L117) — The visible calls around `And`, `And(Use(int), lambda n: 0 < n < 5).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_and_error_handling`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L533-L553) — The visible calls around `And`, `And(str, se).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_callable_error`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L2054-L2061) — The visible calls around `Schema`, `Schema(lambda d: False, error='{}').validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_complex`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L449-L461) — The visible calls around `And`, `Optional` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_copy`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L742-L746) — The visible calls around `SchemaError`, `copy.deepcopy` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_description`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1606-L1610) — The visible calls around `Literal`, `Optional` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_description_with_default`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1613-L1617) — The visible calls around `Literal`, `Optional` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L250-L316) — The visible calls around `Schema`, `Schema({'key': 5, 'key2': 5}).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_forbidden_keys`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L359-L368) — The visible calls around `Forbidden`, `Optional` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_hook`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L371-L386) — The visible calls around `Hook`, `Mock` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_key_error`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L431-L446) — The visible calls around `Schema`, `Schema({'k': int}).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_keys`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L319-L326) — The visible calls around `Schema`, `Schema({Use(str): Use(int)}).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_literal_error_string`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L2049-L2051) — The visible calls around `Or`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_optional_defaults`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L406-L419) — The visible calls around `And`, `Optional` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_optional_keys`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L389-L403) — The visible calls around `Optional`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_subtypes`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L422-L426) — The visible calls around `Schema`, `Schema({'key': 1}).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_error_reporting`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L600-L626) — The visible calls around `And`, `Or` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_exception_handling_with_bad_validators`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L688-L696) — The visible calls around `BadValidator`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_ignore_extra_keys`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L329-L341) — The visible calls around `Schema`, `Schema([{'key': 'v'}], ignore_extra_keys=True).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_ignore_extra_keys_validation_and_return_keys`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L344-L356) — The visible calls around `Schema`, `Schema({'key': 5, 'dk': {'a': 'a', object: object}}, ignore_extra_keys=True).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L749-L762) — The visible calls around `MySchema`, `MySchema(s).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance_optional`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L841-L870) — The visible calls around `MyOptional`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance_validate_kwargs`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L765-L782) — The visible calls around `MySchema`, `MySchema(s).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance_validate_kwargs_passed_to_nested_schema`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L785-L804) — The visible calls around `MySchema`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_56_cant_rely_on_callables_to_have_name`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L677-L685) — The visible calls around `Schema`, `mark.skipif` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_83_iterable_validation_return_type`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L699-L703) — The visible calls around `Schema`, `TestSetType` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_9_prioritized_key_comparison`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L643-L645) — The visible calls around `Schema`, `validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_9_prioritized_key_comparison_in_dicts`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L648-L660) — The visible calls around `Optional`, `Or` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_json_schema`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L881-L890) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_additional_properties`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1326-L1337) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_additional_properties_multiple`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1340-L1349) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_and_list`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1285-L1301) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_and_simple`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1273-L1282) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_and_types`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1119-L1129) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_array`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1381-L1389) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_const_is_callable`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1156-L1168) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_const_is_custom_type`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1171-L1184) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_const_is_none`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1144-L1153) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_default_is_callable`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1203-L1215) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_default_is_callable_with_args_passed_from_json_schema`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1218-L1230) — The name keyword goes to the default callable. The generated Schema objects have no name for the new title branch.
- [ ] [`test_schema.py::test_json_schema_default_is_custom_type`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1187-L1200) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_default_is_literal`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L2017-L2026) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_default_is_none`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1993-L2002) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_default_is_tuple`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L2005-L2014) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_default_value`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1969-L1978) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_default_value_with_literal`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1981-L1990) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_definitions_invalid`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1964-L1966) — The visible calls around `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_json_schema_description_and_nested`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1570-L1603) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_description_nested`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1486-L1510) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_description_or_nested`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1513-L1546) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_dict_type`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1403-L1413) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_ecma_compliant_regex`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1081-L1092) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_forbidden_key_ignored`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1304-L1313) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_literal_with_enum`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1549-L1567) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_nested`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L943-L959) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_nested_schema`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L962-L978) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_object_or_array_of_object`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1233-L1270) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_optional_key`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L981-L990) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_optional_key_nested`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L993-L1009) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_or_key`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1012-L1021) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_or_one_value`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1132-L1141) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_or_only_one`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1107-L1116) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_or_types`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1095-L1104) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_or_values`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1024-L1033) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_or_values_nested`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1036-L1052) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_or_values_with_optional`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1055-L1064) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_other_types`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L930-L940) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_refs`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1651-L1675) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_refs_is_smaller`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1678-L1728) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_refs_no_missing`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1731-L1805) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_regex`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1067-L1078) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_regex_root`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1392-L1400) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_root_not_dict`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L1366-L1374) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_json_schema_types`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L906-L927) — The visible generation uses unnamed Schema nodes or literal key metadata, so the named Schema title assignment contributes no field.
- [ ] [`test_schema.py::test_list_tuple_set_frozenset`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L230-L241) — The visible calls around `Schema`, `Schema([int]).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_literal_repr`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L873-L878) — The visible calls around `Literal`, `repr` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_missing_keys_exception_with_non_str_dict_keys`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L663-L672) — The visible calls around `And`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_nice_errors`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L464-L478) — The visible calls around `Optional`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_optional_callable_default_get_inherited_schema_validate_kwargs`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L807-L824) — The visible calls around `Optional`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_optional_callable_default_ignore_inherited_schema_validate_kwargs`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L827-L838) — The visible calls around `Optional`, `Schema` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_optional_key_convert_failed_randomly_while_with_another_optional_object`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L706-L738) — The visible calls around `Optional`, `Or` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_or`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L120-L127) — The visible calls around `Or`, `Or().validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_or_error_handling`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L504-L530) — The visible calls around `Or`, `Or('o').validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_or_only_one`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L130-L151) — The visible calls around `Optional`, `Or` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_prepend_schema_name`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L2029-L2046) — The visible calls around `Schema`, `Schema(int, name='custom_schemaname').validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_regex`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L170-L215) — The visible calls around `Regex`, `Regex('^[a-z]+$').validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_schema`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L68-L96) — The visible calls around `Schema`, `Schema(1).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_schema_error_handling`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L556-L576) — The visible calls around `Schema`, `Schema(Use(se)).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_schema_repr`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L629-L633) — The visible calls around `And`, `Or` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_strictly`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L244-L247) — The visible calls around `Schema`, `Schema(int).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_test`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L154-L167) — The visible calls around `And`, `Const` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_use_error_handling`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L481-L501) — The visible calls around `Use`, `Use(se).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_use_json`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L579-L597) — The visible calls around `And`, `Optional` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_validate_file`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L99-L108) — The visible calls around `Schema`, `Schema(Use(open)).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_validate_list`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L218-L227) — The visible calls around `And`, `And([1, 0], lambda lst: len(lst) > 2).validate` stay outside JSON Schema generation.
- [ ] [`test_schema.py::test_validate_object`](https://github.com/keleshev/schema/blob/481f2ee0b1e3ec394c97a9800a1e6aa48b6d302d/test_schema.py#L636-L640) — The visible calls around `Schema`, `schema.validate` stay outside JSON Schema generation.

#### unclassified (0)


### Outside discovery (0)


## schema_null_type

[keleshev/schema](https://github.com/keleshev/schema/commit/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d) — Emit the JSON Schema type string "null" for a literal None or a single None alternative.

Before: `abe66fd818fd1c3494ec334e60863fdf6513b895`; after: `acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d`.

Label status: **draft**; author: CodeImpact source audit; reviewer: none.
Frozen label SHA-256: `3ee732b91597272fa9bed08be6fb0db14ba1ca27d48e50f7625f9c892865c6cd`.

### Complete Python change

````diff
--- base/schema/__init__.py
+++ head/schema/__init__.py
@@ -701,7 +701,7 @@
                         if len(or_values) == 1:
                             or_value = or_values[0]
                             if or_value is None:
-                                return_schema["type"] = None
+                                return_schema["type"] = "null"
                             else:
                                 return_schema["const"] = _to_json_type(or_value)
                             return return_schema
@@ -736,7 +736,7 @@
                         return_schema["allOf"] = all_of_values
                 elif flavor == COMPARABLE:
                     if s is None:
-                        return_schema["type"] = None
+                        return_schema["type"] = "null"
                     else:
                         return_schema["const"] = _to_json_type(s)
                 elif flavor == VALIDATOR and type(s) == Regex:
--- base/test_schema.py
+++ head/test_schema.py
@@ -1146,7 +1146,7 @@
     assert s.json_schema("my-id") == {
         "$schema": "http://json-schema.org/draft-07/schema#",
         "$id": "my-id",
-        "properties": {"test": {"type": None}},
+        "properties": {"test": {"type": "null"}},
         "required": ["test"],
         "additionalProperties": False,
         "type": "object",
@@ -1413,7 +1413,7 @@
     }
 
 
-def test_regex_json_schema():
+def test_json_schema_title_and_description():
     s = Schema(
         {
             Literal(
````

### Draft labels and source

#### expected_affected (2)

- [ ] [`test_schema.py::test_json_schema_const_is_none`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1144-L1153) — The literal None schema reaches the changed COMPARABLE result and asserts the JSON string null.
- [ ] [`test_schema.py::test_json_schema_title_and_description`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1416-L1443) — This definition is renamed in the head. Its existing named root and title metadata are separate from the null type branch.

#### expected_unaffected (101)

- [ ] [`test_schema.py::test_and`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L111-L117) — The visible calls around `And`, `And(Use(int), lambda n: 0 < n < 5).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_and_error_handling`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L533-L553) — The visible calls around `And`, `And(str, se).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_callable_error`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L2001-L2008) — The visible calls around `Schema`, `Schema(lambda d: False, error='{}').validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_complex`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L449-L461) — The visible calls around `And`, `Optional` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_copy`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L742-L746) — The visible calls around `SchemaError`, `copy.deepcopy` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_description`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1566-L1570) — The visible calls around `Literal`, `Optional` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_description_with_default`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1573-L1577) — The visible calls around `Literal`, `Optional` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L250-L316) — The visible calls around `Schema`, `Schema({'key': 5, 'key2': 5}).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_forbidden_keys`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L359-L368) — The visible calls around `Forbidden`, `Optional` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_hook`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L371-L386) — The visible calls around `Hook`, `Mock` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_key_error`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L431-L446) — The visible calls around `Schema`, `Schema({'k': int}).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_keys`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L319-L326) — The visible calls around `Schema`, `Schema({Use(str): Use(int)}).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_literal_error_string`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1996-L1998) — The visible calls around `Or`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_optional_defaults`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L406-L419) — The visible calls around `And`, `Optional` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_optional_keys`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L389-L403) — The visible calls around `Optional`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_dict_subtypes`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L422-L426) — The visible calls around `Schema`, `Schema({'key': 1}).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_error_reporting`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L600-L626) — The visible calls around `And`, `Or` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_exception_handling_with_bad_validators`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L688-L696) — The visible calls around `BadValidator`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_ignore_extra_keys`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L329-L341) — The visible calls around `Schema`, `Schema([{'key': 'v'}], ignore_extra_keys=True).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_ignore_extra_keys_validation_and_return_keys`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L344-L356) — The visible calls around `Schema`, `Schema({'key': 5, 'dk': {'a': 'a', object: object}}, ignore_extra_keys=True).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L749-L762) — The visible calls around `MySchema`, `MySchema(s).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance_optional`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L841-L870) — The visible calls around `MyOptional`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance_validate_kwargs`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L765-L782) — The visible calls around `MySchema`, `MySchema(s).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_inheritance_validate_kwargs_passed_to_nested_schema`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L785-L804) — The visible calls around `MySchema`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_56_cant_rely_on_callables_to_have_name`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L677-L685) — The visible calls around `Schema`, `mark.skipif` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_83_iterable_validation_return_type`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L699-L703) — The visible calls around `Schema`, `TestSetType` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_9_prioritized_key_comparison`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L643-L645) — The visible calls around `Schema`, `validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_issue_9_prioritized_key_comparison_in_dicts`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L648-L660) — The visible calls around `Optional`, `Or` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_json_schema`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L881-L890) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_additional_properties`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1326-L1337) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_additional_properties_multiple`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1340-L1349) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_and_list`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1285-L1301) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_and_simple`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1273-L1282) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_and_types`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1119-L1129) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_array`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1381-L1389) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_const_is_callable`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1156-L1168) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_const_is_custom_type`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1171-L1184) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_default_is_callable`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1203-L1215) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_default_is_callable_with_args_passed_from_json_schema`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1218-L1230) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_default_is_custom_type`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1187-L1200) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_default_is_literal`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1964-L1973) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_default_is_none`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1940-L1949) — None is the optional key's default value. Its schema type is str, whose generator branch is unchanged.
- [ ] [`test_schema.py::test_json_schema_default_is_tuple`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1952-L1961) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_default_value`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1916-L1925) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_default_value_with_literal`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1928-L1937) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_definitions`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1760-L1783) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_definitions_and_literals`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1786-L1830) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_definitions_invalid`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1911-L1913) — The visible calls around `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_json_schema_definitions_nested`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1833-L1872) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_definitions_recursive`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1875-L1908) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_description_and_nested`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1530-L1563) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_description_nested`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1446-L1470) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_description_or_nested`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1473-L1506) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_dict_type`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1403-L1413) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_ecma_compliant_regex`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1081-L1092) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_forbidden_key_ignored`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1304-L1313) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_literal_with_enum`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1509-L1527) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_nested`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L943-L959) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_nested_schema`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L962-L978) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_object_or_array_of_object`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1233-L1270) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_optional_key`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L981-L990) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_optional_key_nested`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L993-L1009) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_or_key`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1012-L1021) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_or_one_value`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1132-L1141) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_or_only_one`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1107-L1116) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_or_types`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1095-L1104) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_or_values`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1024-L1033) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_or_values_nested`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1036-L1052) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_or_values_with_optional`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1055-L1064) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_other_types`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L930-L940) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_ref_in_list`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1580-L1600) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_refs`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1603-L1627) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_refs_is_smaller`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1630-L1680) — None occurs among many comparable alternatives and remains an enum entry. The single-None alternative branch is unused.
- [ ] [`test_schema.py::test_json_schema_refs_no_missing`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1683-L1757) — None occurs among many comparable alternatives and remains an enum entry. The single-None alternative branch is unused.
- [ ] [`test_schema.py::test_json_schema_regex`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1067-L1078) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_regex_root`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1392-L1400) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_root_not_dict`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1366-L1374) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_types`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L906-L927) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_json_schema_with_title`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L893-L903) — The input schema emits types, constants, combinations, or references without generating a type from a literal None or Or(None).
- [ ] [`test_schema.py::test_list_tuple_set_frozenset`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L230-L241) — The visible calls around `Schema`, `Schema([int]).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_literal_repr`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L873-L878) — The visible calls around `Literal`, `repr` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_missing_keys_exception_with_non_str_dict_keys`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L663-L672) — The visible calls around `And`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_nice_errors`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L464-L478) — The visible calls around `Optional`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_optional_callable_default_get_inherited_schema_validate_kwargs`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L807-L824) — The visible calls around `Optional`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_optional_callable_default_ignore_inherited_schema_validate_kwargs`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L827-L838) — The visible calls around `Optional`, `Schema` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_optional_key_convert_failed_randomly_while_with_another_optional_object`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L706-L738) — The visible calls around `Optional`, `Or` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_or`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L120-L127) — The visible calls around `Or`, `Or().validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_or_error_handling`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L504-L530) — The visible calls around `Or`, `Or('o').validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_or_only_one`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L130-L151) — The visible calls around `Optional`, `Or` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_prepend_schema_name`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L1976-L1993) — The visible calls around `Schema`, `Schema(int, name='custom_schemaname').validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_regex`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L170-L215) — The visible calls around `Regex`, `Regex('^[a-z]+$').validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_schema`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L68-L96) — The visible calls around `Schema`, `Schema(1).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_schema_error_handling`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L556-L576) — The visible calls around `Schema`, `Schema(Use(se)).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_schema_repr`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L629-L633) — The visible calls around `And`, `Or` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_strictly`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L244-L247) — The visible calls around `Schema`, `Schema(int).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_test`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L154-L167) — The visible calls around `And`, `Const` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_use_error_handling`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L481-L501) — The visible calls around `Use`, `Use(se).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_use_json`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L579-L597) — The visible calls around `And`, `Optional` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_validate_file`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L99-L108) — The visible calls around `Schema`, `Schema(Use(open)).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_validate_list`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L218-L227) — The visible calls around `And`, `And([1, 0], lambda lst: len(lst) > 2).validate` stay in validation or supporting operations outside JSON Schema generation.
- [ ] [`test_schema.py::test_validate_object`](https://github.com/keleshev/schema/blob/acbb13fe5fad5e7bfa10c37fee01b55d7c4cbc8d/test_schema.py#L636-L640) — The visible calls around `Schema`, `schema.validate` stay in validation or supporting operations outside JSON Schema generation.

#### unclassified (0)


### Outside discovery (0)


## zipp_in_memory_path_string

[jaraco/zipp](https://github.com/jaraco/zipp/commit/f7bdf7cc2227b18567378cd859709d44f8179c47) — Use an archive filename or the unnamed-archive sentinel when converting a ZIP path to text.

Before: `a82f7b923258b28d045a9028b89cc3157bc7afd6`; after: `f7bdf7cc2227b18567378cd859709d44f8179c47`.

Label status: **draft**; author: CodeImpact source audit; reviewer: none.
Frozen label SHA-256: `bcf5300274c5175453effbe53dacf94eb413861750a447e231eefdf7cfd3dbc5`.

### Complete Python change

````diff
--- base/tests/test_path.py
+++ head/tests/test_path.py
@@ -352,9 +352,12 @@
         assert (root / 'foo' / 'bar').at == 'foo/bar'
 
     def test_str(self):
+        """
+        An unnamed zip file is indicated by ":zipfile:"
+        """
         root = zipfile.Path(zipfile.ZipFile(io.BytesIO(), 'w'))
-        assert str(root) == ''
-        assert str(root / 'foo' / 'bar') == 'foo/bar'
+        assert str(root) == ':zipfile:'
+        assert str(root / 'foo' / 'bar') == ':zipfile:/foo/bar'
 
     @pass_alpharep
     def test_filename(self, alpharep):
--- base/zipp/__init__.py
+++ head/zipp/__init__.py
@@ -204,6 +204,10 @@
     return text_encoding(encoding, stack_level), args, kwargs
 
 
+def none_as(value, replacement=None):
+    return replacement if value is None else value
+
+
 class Path:
     """
     A :class:`importlib.resources.abc.Traversable` interface for zip files.
@@ -268,12 +272,15 @@
 
     Coercion to string:
 
-    >>> str(c)
-    'b/c.txt'
+    >>> import os
+    >>> str(c).replace(os.sep, posixpath.sep)
+    'mem/abcde.zip/b/c.txt'
 
     At the root, ``name``, ``filename``, and ``parent``
     resolve to the zipfile.
 
+    >>> str(path)
+    'mem/abcde.zip'
     >>> path.name
     'abcde.zip'
     >>> path.filename == pathlib.Path('mem/abcde.zip')
@@ -431,7 +438,8 @@
         return posixpath.relpath(str(self), str(other.joinpath(*extra)))
 
     def __str__(self):
-        return self.at
+        root = none_as(self.root.filename, ':zipfile:')
+        return posixpath.join(root, self.at) if self.at else root
 
     def __repr__(self):
         return self.__repr.format(self=self)
````

### Draft labels and source

#### expected_affected (3)

- [ ] [`tests/test_path.py::TestPath.test_malformed_paths`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L601-L617) — The map(str, root.iterdir()) assertion converts the emitted ZIP paths through the source-bound Path.__str__.
- [ ] [`tests/test_path.py::TestPath.test_relative_to`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L551-L557) — The unchanged relative_to method calls str() on both zipp.Path operands before invoking posixpath.relpath. The paired fixture supplies paths in the same archive.
- [ ] [`tests/test_path.py::TestPath.test_str`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L354-L360) — The changed test coerces the captured Path overlay for an in-memory unnamed ZipFile, checking the sentinel at the root and on a child.

#### expected_unaffected (50)

- [ ] [`tests/test_path.py::TestPath.test_at`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L349-L352) — The visible ZIP calls around `io.BytesIO`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_backslash_not_separator`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L638-L649) — The visible ZIP calls around `DirtyZipInfo.for_name`, `first.is_dir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_dir_parent`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L287-L290) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_eq_hash`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L534-L542) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_extract_orig_with_implied_dirs`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L582-L590) — The visible ZIP calls around `self.zipfile_ondisk`, `zf.extractall` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_filename`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L363-L365) — The visible ZIP calls around `pathlib.Path`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_getinfo_missing`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L593-L599) — The visible ZIP calls around `alpharep.getinfo`, `self.assertRaises` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_chars`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L520-L526) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_dirs`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L487-L490) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_does_not_overmatch_dot`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L506-L509) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_empty`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L528-L531) — The visible ZIP calls around `io.BytesIO`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_recursive`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L479-L484) — The visible ZIP calls around `all`, `each.match` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_single_char`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L512-L517) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_subdir`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L493-L496) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_subdirs`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L499-L503) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_inheritance`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L560-L563) — The visible ZIP calls around `cls`, `cls(alpharep).joinpath` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_interface`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L652-L656) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_is_file_missing`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L112-L114) — The visible ZIP calls around `root.joinpath`, `root.joinpath('missing.txt').is_file` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_is_symlink`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L545-L548) — The visible ZIP calls around `root.joinpath`, `root.joinpath('a.txt').is_symlink` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_iterdir_and_types`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L96-L109) — The visible ZIP calls around `a.is_file`, `b.is_dir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_iterdir_on_file`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L117-L121) — The visible ZIP calls around `a.iterdir`, `root.iterdir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_joinpath`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L245-L250) — The visible ZIP calls around `a.is_file`, `e.read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_joinpath_multiple`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L253-L256) — The visible ZIP calls around `e.read_text`, `root.joinpath` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_match_and_glob`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L468-L476) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_missing_dir_parent`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L293-L295) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_mutability`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L298-L310) — The visible ZIP calls around `(root / 'bar').iterdir`, `(root / 'foo.txt').read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L132-L140) — The visible ZIP calls around `a.open`, `root.iterdir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open_binary_invalid_args`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L219-L224) — The supported route checks an exception type during open. Its assertion does not render the exception argument or convert a ZIP Path to text.
- [ ] [`tests/test_path.py::TestPath.test_open_encoding_errors`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L157-L180) — The visible ZIP calls around `f.read`, `io.BytesIO` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open_encoding_utf16`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L142-L155) — The visible ZIP calls around `'This was utf-16'.encode`, `io.BytesIO` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open_extant_directory`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L210-L216) — The supported route checks an exception type during open. Its assertion does not render the exception argument or convert a ZIP Path to text.
- [ ] [`tests/test_path.py::TestPath.test_open_missing_directory`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L227-L233) — The supported route checks an exception type during open. Its assertion does not render the exception argument or convert a ZIP Path to text.
- [ ] [`tests/test_path.py::TestPath.test_open_write`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L198-L207) — The visible ZIP calls around `io.BytesIO`, `strm.write` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_parent`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L281-L284) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_pathlike_construction`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L267-L273) — The str conversion is of a pathlib path returned by zipfile_ondisk, and the zipp Path is constructed or serialized on the unchanged route.
- [ ] [`tests/test_path.py::TestPath.test_pickle`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L573-L579) — The str conversion is of a pathlib path returned by zipfile_ondisk, and the zipp Path is constructed or serialized on the unchanged route.
- [ ] [`tests/test_path.py::TestPath.test_read`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L236-L242) — The visible ZIP calls around `a.read_bytes`, `a.read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_read_does_not_close`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L335-L339) — The visible ZIP calls around `range`, `self.zipfile_ondisk` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_root_name`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L368-L373) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_root_parent`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L443-L447) — The visible ZIP calls around `pathlib.Path`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_root_unnamed`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L450-L465) — The visible ZIP calls around `self.assertRaises`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_stem`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L424-L440) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_subclass`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L342-L347) — The visible ZIP calls around `Subclass` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_subdir_is_dir`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L124-L129) — The visible ZIP calls around `(root / 'b').is_dir`, `(root / 'b/').is_dir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_suffix`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L376-L392) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_suffix_no_filename`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L417-L421) — The visible ZIP calls around `root.joinpath`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_suffixes`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L395-L414) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_traverse_pathlike`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L276-L278) — The visible ZIP calls around `FakePath`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_traverse_truediv`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L259-L264) — The visible ZIP calls around `a.is_file`, `e.read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_unsupported_names`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L619-L636) — The visible ZIP calls around `io.BytesIO`, `next` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.

#### unclassified (7)

- [ ] [`tests/test_complexity.py::TestComplexity.test_baseline_regex_complexity`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_complexity.py#L70-L77) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_glob_depth`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_complexity.py#L80-L87) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_glob_width`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_complexity.py#L90-L97) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_glob_width_and_depth`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_complexity.py#L100-L107) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_implied_dirs_performance`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_complexity.py#L21-L30) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_path.py::TestPath.test_encoding_warnings`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L187-L196) — The warning assertion runs under runtime encoding-warning and filter state; the capture does not fully pin its formatting and setup effects.
- [ ] [`tests/test_path.py::TestPath.test_joinpath_constant_time`](https://github.com/jaraco/zipp/blob/f7bdf7cc2227b18567378cd859709d44f8179c47/tests/test_path.py#L323-L332) — The iteration is wrapped by jaraco.itertools.Counter and observes an operation count. That external wrapper is outside the captured effect proof.

### Outside discovery (0)


## zipp_internal_path_string

[jaraco/zipp](https://github.com/jaraco/zipp/commit/c5320cca2c08055e7df17eaf84e025d4aca1c9f2) — Use only the internal archive path for string conversion and cover root and nested strings.

Before: `7080fead601be75b235ce2f90deaefc72a8de3d6`; after: `c5320cca2c08055e7df17eaf84e025d4aca1c9f2`.

Label status: **draft**; author: CodeImpact source audit; reviewer: none.
Frozen label SHA-256: `87868b7aa751d151239b406105bbc623e5edf97bc3ffced552132066154d6bb8`.

### Complete Python change

````diff
--- base/tests/test_path.py
+++ head/tests/test_path.py
@@ -347,9 +347,22 @@
         assert isinstance(root / 'b', Subclass)
 
     @pass_alpharep
+    def test_at(self, alpharep):
+        root = zipfile.Path(alpharep)
+        assert root.at == ''
+        assert (root / 'foo' / 'bar').at == 'foo/bar'
+
+    @pass_alpharep
+    def test_str(self, alpharep):
+        root = zipfile.Path(alpharep)
+        assert str(root) == ''
+        assert str(root / 'foo' / 'bar') == 'foo/bar'
+
+    @pass_alpharep
     def test_filename(self, alpharep):
         root = zipfile.Path(alpharep)
         assert root.filename == pathlib.Path('alpharep.zip')
+
 
     @pass_alpharep
     def test_root_name(self, alpharep):
--- base/zipp/__init__.py
+++ head/zipp/__init__.py
@@ -270,13 +270,11 @@
 
     >>> import os
     >>> str(c).replace(os.sep, posixpath.sep)
-    'mem/abcde.zip/b/c.txt'
+    'b/c.txt'
 
     At the root, ``name``, ``filename``, and ``parent``
     resolve to the zipfile.
 
-    >>> str(path)
-    'mem/abcde.zip/'
     >>> path.name
     'abcde.zip'
     >>> path.filename == pathlib.Path('mem/abcde.zip')
@@ -434,7 +432,7 @@
         return posixpath.relpath(str(self), str(other.joinpath(*extra)))
 
     def __str__(self):
-        return posixpath.join(self.root.filename, self.at)
+        return self.at
 
     def __repr__(self):
         return self.__repr.format(self=self)
````

### Draft labels and source

#### expected_affected (4)

- [ ] [`tests/test_path.py::TestPath.test_at`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L350-L353) — The added definition pins the internal at value at the root and at a nested path; its direct addition is separate from string conversion.
- [ ] [`tests/test_path.py::TestPath.test_malformed_paths`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L601-L617) — The map(str, root.iterdir()) assertion converts the emitted ZIP paths through the source-bound Path.__str__.
- [ ] [`tests/test_path.py::TestPath.test_relative_to`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L551-L557) — The unchanged relative_to method calls str() on both zipp.Path operands before invoking posixpath.relpath. The paired fixture supplies paths in the same archive.
- [ ] [`tests/test_path.py::TestPath.test_str`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L356-L359) — The added test checks str() on the root and a descendant. The captured overlay binds zipfile.Path to zipp.Path.

#### expected_unaffected (49)

- [ ] [`tests/test_path.py::TestPath.test_backslash_not_separator`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L638-L649) — The visible ZIP calls around `DirtyZipInfo.for_name`, `first.is_dir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_dir_parent`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L287-L290) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_eq_hash`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L534-L542) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_extract_orig_with_implied_dirs`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L582-L590) — The visible ZIP calls around `self.zipfile_ondisk`, `zf.extractall` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_filename`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L362-L364) — The visible ZIP calls around `pathlib.Path`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_getinfo_missing`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L593-L599) — The visible ZIP calls around `alpharep.getinfo`, `self.assertRaises` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_chars`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L520-L526) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_dirs`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L487-L490) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_does_not_overmatch_dot`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L506-L509) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_empty`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L528-L531) — The visible ZIP calls around `io.BytesIO`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_recursive`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L479-L484) — The visible ZIP calls around `all`, `each.match` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_single_char`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L512-L517) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_subdir`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L493-L496) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_glob_subdirs`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L499-L503) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_inheritance`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L560-L563) — The visible ZIP calls around `cls`, `cls(alpharep).joinpath` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_interface`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L652-L656) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_is_file_missing`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L112-L114) — The visible ZIP calls around `root.joinpath`, `root.joinpath('missing.txt').is_file` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_is_symlink`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L545-L548) — The visible ZIP calls around `root.joinpath`, `root.joinpath('a.txt').is_symlink` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_iterdir_and_types`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L96-L109) — The visible ZIP calls around `a.is_file`, `b.is_dir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_iterdir_on_file`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L117-L121) — The visible ZIP calls around `a.iterdir`, `root.iterdir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_joinpath`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L245-L250) — The visible ZIP calls around `a.is_file`, `e.read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_joinpath_multiple`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L253-L256) — The visible ZIP calls around `e.read_text`, `root.joinpath` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_match_and_glob`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L468-L476) — The visible ZIP calls around `list`, `root.glob` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_missing_dir_parent`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L293-L295) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_mutability`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L298-L310) — The visible ZIP calls around `(root / 'bar').iterdir`, `(root / 'foo.txt').read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L132-L140) — The visible ZIP calls around `a.open`, `root.iterdir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open_binary_invalid_args`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L219-L224) — The supported route checks an exception type during open. Its assertion does not render the exception argument or convert a ZIP Path to text.
- [ ] [`tests/test_path.py::TestPath.test_open_encoding_errors`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L157-L180) — The visible ZIP calls around `f.read`, `io.BytesIO` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open_encoding_utf16`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L142-L155) — The visible ZIP calls around `'This was utf-16'.encode`, `io.BytesIO` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_open_extant_directory`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L210-L216) — The supported route checks an exception type during open. Its assertion does not render the exception argument or convert a ZIP Path to text.
- [ ] [`tests/test_path.py::TestPath.test_open_missing_directory`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L227-L233) — The supported route checks an exception type during open. Its assertion does not render the exception argument or convert a ZIP Path to text.
- [ ] [`tests/test_path.py::TestPath.test_open_write`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L198-L207) — The visible ZIP calls around `io.BytesIO`, `strm.write` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_parent`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L281-L284) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_pathlike_construction`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L267-L273) — The str conversion is of a pathlib path returned by zipfile_ondisk, and the zipp Path is constructed or serialized on the unchanged route.
- [ ] [`tests/test_path.py::TestPath.test_pickle`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L573-L579) — The str conversion is of a pathlib path returned by zipfile_ondisk, and the zipp Path is constructed or serialized on the unchanged route.
- [ ] [`tests/test_path.py::TestPath.test_read`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L236-L242) — The visible ZIP calls around `a.read_bytes`, `a.read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_read_does_not_close`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L335-L339) — The visible ZIP calls around `range`, `self.zipfile_ondisk` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_root_name`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L368-L373) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_root_parent`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L443-L447) — The visible ZIP calls around `pathlib.Path`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_root_unnamed`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L450-L465) — The visible ZIP calls around `self.assertRaises`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_stem`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L424-L440) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_subclass`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L342-L347) — The visible ZIP calls around `Subclass` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_subdir_is_dir`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L124-L129) — The visible ZIP calls around `(root / 'b').is_dir`, `(root / 'b/').is_dir` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_suffix`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L376-L392) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_suffix_no_filename`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L417-L421) — The visible ZIP calls around `root.joinpath`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_suffixes`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L395-L414) — The visible ZIP calls around `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_traverse_pathlike`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L276-L278) — The visible ZIP calls around `FakePath`, `zipfile.Path` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_traverse_truediv`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L259-L264) — The visible ZIP calls around `a.is_file`, `e.read_text` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.
- [ ] [`tests/test_path.py::TestPath.test_unsupported_names`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L619-L636) — The visible ZIP calls around `io.BytesIO`, `next` use member lookup, metadata, traversal, or file IO and bypass Path.__str__ on the asserted route.

#### unclassified (7)

- [ ] [`tests/test_complexity.py::TestComplexity.test_baseline_regex_complexity`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_complexity.py#L70-L77) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_glob_depth`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_complexity.py#L80-L87) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_glob_width`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_complexity.py#L90-L97) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_glob_width_and_depth`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_complexity.py#L100-L107) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_complexity.py::TestComplexity.test_implied_dirs_performance`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_complexity.py#L21-L30) — The test measures growth using the external big_o runner or its helpers; the captured source does not fully pin the executable callback and measurement effects.
- [ ] [`tests/test_path.py::TestPath.test_encoding_warnings`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L187-L196) — The warning assertion runs under runtime encoding-warning and filter state; the capture does not fully pin its formatting and setup effects.
- [ ] [`tests/test_path.py::TestPath.test_joinpath_constant_time`](https://github.com/jaraco/zipp/blob/c5320cca2c08055e7df17eaf84e025d4aca1c9f2/tests/test_path.py#L323-L332) — The iteration is wrapped by jaraco.itertools.Counter and observes an operation count. That external wrapper is outside the captured effect proof.

### Outside discovery (0)


## Selection exclusions

First two eligible, single-parent changes in the ranked default-branch prefixes described in PROTOCOL.md. Draft labels precede analysis.

- [asottile/astpretty@a73a7c8e4f0d](https://github.com/asottile/astpretty/commit/a73a7c8e4f0d4763d2d6a8a53ce768c507b8cd73): Multiple parents; merge excluded.
- [asottile/astpretty@b7e43e2ce07c](https://github.com/asottile/astpretty/commit/b7e43e2ce07c56727ac51727c334fb0c87395bc3): Automated pre-commit dependency maintenance.
- [asottile/astpretty@83e161e9080a](https://github.com/asottile/astpretty/commit/83e161e9080a35b7d60453bad9db7cd5ccdd5fca): Multiple parents; merge excluded.
- [asottile/astpretty@1be419d47c95](https://github.com/asottile/astpretty/commit/1be419d47c953b0da6d379519aba2de9822656d0): Automated pre-commit dependency maintenance.
- [asottile/astpretty@4abf175d28e6](https://github.com/asottile/astpretty/commit/4abf175d28e665df8c87fe40c1577205af99f3c6): Multiple parents; merge excluded.
- [asottile/astpretty@cc9a3f3225d2](https://github.com/asottile/astpretty/commit/cc9a3f3225d2fe6824e3f1650f887ea16434e9db): Automated pre-commit dependency maintenance.
- [asottile/astpretty@e91900a2e82e](https://github.com/asottile/astpretty/commit/e91900a2e82e7eb8b459f03b959b4ad90b3abf93): Multiple parents; merge excluded.
- [asottile/astpretty@a38faba58c30](https://github.com/asottile/astpretty/commit/a38faba58c30001bf0a22bd5c0dfa5aaf9d21a9c): Automated pre-commit dependency maintenance.
- [asottile/astpretty@b304ad784d7a](https://github.com/asottile/astpretty/commit/b304ad784d7acd8ea3667c5b47c72484b2f11d06): Multiple parents; merge excluded.
- [asottile/astpretty@fd927ff44567](https://github.com/asottile/astpretty/commit/fd927ff44567aa5900691f38b439805e93485a90): Automated pre-commit dependency maintenance.
- [asottile/astpretty@33c383c70c05](https://github.com/asottile/astpretty/commit/33c383c70c053f3ec84b163d70f2085ba81df77d): Multiple parents; merge excluded.
- [asottile/astpretty@91c54696253c](https://github.com/asottile/astpretty/commit/91c54696253c2b94e5d166c95c8da7bd0c0a3b52): Automated pre-commit dependency maintenance.
- [asottile/astpretty@00685c346564](https://github.com/asottile/astpretty/commit/00685c346564f72896240549290332a7cc6bc32f): Multiple parents; merge excluded.
- [asottile/astpretty@f938d5feb13d](https://github.com/asottile/astpretty/commit/f938d5feb13d65402c29fa71b0367ba15ccaeb07): Automated pre-commit dependency maintenance.
- [asottile/astpretty@41c21e7d4528](https://github.com/asottile/astpretty/commit/41c21e7d45283ed6a1477768dcd844f16d016b24): Multiple parents; merge excluded.
- [asottile/astpretty@d72751440452](https://github.com/asottile/astpretty/commit/d72751440452ebd7fcad0c972faee6e356db078b): Automated pre-commit dependency maintenance.
- [asottile/astpretty@59dc851c8d71](https://github.com/asottile/astpretty/commit/59dc851c8d717c5d79cc399ed9b592a853f33039): Multiple parents; merge excluded.
- [asottile/astpretty@122c83dd61c8](https://github.com/asottile/astpretty/commit/122c83dd61c8816bc490e7b974261bbf27fcdfb9): A hook fixes setup.cfg only.
- [asottile/astpretty@932228659060](https://github.com/asottile/astpretty/commit/9322286590609982be051c821eb0a63eca79493e): Automated pre-commit dependency maintenance.
- [asottile/astpretty@bb0c64941ceb](https://github.com/asottile/astpretty/commit/bb0c64941ceb350e52642acaeca6039bcb158abe): Multiple parents; merge excluded.
- [asottile/astpretty@ab89f12a38a4](https://github.com/asottile/astpretty/commit/ab89f12a38a47517ba9cf56e70354008eb61c895): Automated pre-commit dependency maintenance.
- [asottile/astpretty@1354e24b4106](https://github.com/asottile/astpretty/commit/1354e24b410617866fac1710f6660723f723f0ac): Multiple parents; merge excluded.
- [asottile/astpretty@7e485f408828](https://github.com/asottile/astpretty/commit/7e485f4088281d57ee2308e1d12fa274a6bbc579): Automated pre-commit dependency maintenance.
- [asottile/astpretty@83d5126f0a8e](https://github.com/asottile/astpretty/commit/83d5126f0a8eb2143ff5d775ee1780ee087c12d7): Multiple parents; merge excluded.
- [asottile/astpretty@5316294c6965](https://github.com/asottile/astpretty/commit/5316294c696509c80914c1d0e1fc63e35de92ee2): Workflow maintenance only.
- [asottile/astpretty@bbb80879bc3f](https://github.com/asottile/astpretty/commit/bbb80879bc3fe83368f833d008e57bdfc6482edf): Multiple parents; merge excluded.
- [asottile/astpretty@d915d508477c](https://github.com/asottile/astpretty/commit/d915d508477cd039864bcae3901aae2b0be97cd8): Automated pre-commit dependency maintenance.
- [asottile/astpretty@6f1927653706](https://github.com/asottile/astpretty/commit/6f19276537060e4d51fde5c0c12939282c89b07c): Multiple parents; merge excluded.
- [asottile/astpretty@57c35a459dfa](https://github.com/asottile/astpretty/commit/57c35a459dfafcfe66336157c609f10928b46454): Automated pre-commit dependency maintenance.
- [asottile/astpretty@666cbd323ab6](https://github.com/asottile/astpretty/commit/666cbd323ab6bdb12f23996d8faeabc7a6440fa9): Multiple parents; merge excluded.
- [asottile/astpretty@452c7d987b32](https://github.com/asottile/astpretty/commit/452c7d987b324ae605c36ad19d0ddd6e04df8267): Automated pre-commit dependency maintenance.
- [asottile/astpretty@c2974ebde373](https://github.com/asottile/astpretty/commit/c2974ebde373d5ae61b68ceb2a4e0506c8817979): Multiple parents; merge excluded.
- [asottile/astpretty@496f5c6f9e4e](https://github.com/asottile/astpretty/commit/496f5c6f9e4e4d78b0dea947a736a4c2014e151e): Automated pre-commit dependency maintenance.
- [asottile/astpretty@8417fbda4469](https://github.com/asottile/astpretty/commit/8417fbda44692a59a1f36c1ca2f581c88fa6fd35): Multiple parents; merge excluded.
- [asottile/astpretty@6c2d633f38d9](https://github.com/asottile/astpretty/commit/6c2d633f38d9363305ff67475eab7cb668ab534e): Automated pre-commit dependency maintenance.
- [asottile/astpretty@1b0a0a57d80a](https://github.com/asottile/astpretty/commit/1b0a0a57d80a3b908eaac88350c0dcc4250ee2d5): Multiple parents; merge excluded.
- [asottile/astpretty@f95f2d198a23](https://github.com/asottile/astpretty/commit/f95f2d198a23f0e3a23331ece68c7634bd80c296): Interpreter-floor and annotation updates without a focal AST rendering change.
- [asottile/astpretty@3c9b40d6163b](https://github.com/asottile/astpretty/commit/3c9b40d6163b2480f99a7c564cd87f1c782eec59): Multiple parents; merge excluded.
- [asottile/astpretty@f418e581f4ce](https://github.com/asottile/astpretty/commit/f418e581f4ce1a3920e518c82383bc1df74d8b10): Automated pre-commit dependency maintenance.
- [asottile/astpretty@7513949b9fd8](https://github.com/asottile/astpretty/commit/7513949b9fd878eca786dbc8a0e910415de48a06): Multiple parents; merge excluded.
- [asottile/astpretty@63daeafc49f6](https://github.com/asottile/astpretty/commit/63daeafc49f65fe9542b4d970b8ce652abe5da53): Automated pre-commit dependency maintenance.
- [asottile/astpretty@5299d867fe57](https://github.com/asottile/astpretty/commit/5299d867fe571612d923b6504dd99988022a3f8e): Multiple parents; merge excluded.
- [asottile/astpretty@2e5b29b7bbec](https://github.com/asottile/astpretty/commit/2e5b29b7bbec8ce9fd9881149189f935693b7fc5): Automated pre-commit dependency maintenance.
- [asottile/astpretty@2b0c031b66f6](https://github.com/asottile/astpretty/commit/2b0c031b66f6755c19a6b53840a06cd33920d2f6): Multiple parents; merge excluded.
- [asottile/astpretty@b2ce0f6b95bd](https://github.com/asottile/astpretty/commit/b2ce0f6b95bd56b65416686415bc83cb3f6f45a3): Automated pre-commit dependency maintenance.
- [asottile/astpretty@e848d7568e92](https://github.com/asottile/astpretty/commit/e848d7568e921bd6bb0fb27463f384b60580f23b): Automated pre-commit dependency maintenance.
- [asottile/astpretty@86e4368d04da](https://github.com/asottile/astpretty/commit/86e4368d04daa3aa461c8a4c14fe80554f5cb2de): Multiple parents; merge excluded.
- [asottile/astpretty@09116eea9d6e](https://github.com/asottile/astpretty/commit/09116eea9d6eef57f6d35cada68d0d3d69ab1257): Automated pre-commit dependency maintenance.
- [asottile/astpretty@3b31366c4c3b](https://github.com/asottile/astpretty/commit/3b31366c4c3b22210a33c6d9ac693626df42ccf9): Multiple parents; merge excluded.
- [asottile/astpretty@e61ec83cae58](https://github.com/asottile/astpretty/commit/e61ec83cae584515779c5fffdac83d90f78b56ca): Automated pre-commit dependency maintenance.
- [asottile/astpretty@1168fc8529e9](https://github.com/asottile/astpretty/commit/1168fc8529e96cfbad18e9f31e9bf44cd1bdeae5): Multiple parents; merge excluded.
- [asottile/astpretty@9929797ab979](https://github.com/asottile/astpretty/commit/9929797ab979b6e1e6f2f4f2052f80334422721c): Automated pre-commit dependency maintenance.
- [asottile/astpretty@af35069111cc](https://github.com/asottile/astpretty/commit/af35069111cc16041137cd99281206d647f8aa0c): Multiple parents; merge excluded.
- [asottile/astpretty@abadc7eaebe4](https://github.com/asottile/astpretty/commit/abadc7eaebe4de03a16b1f56777774f22126b52d): Automated pre-commit dependency maintenance.
- [asottile/astpretty@00580bf3a7fa](https://github.com/asottile/astpretty/commit/00580bf3a7fa7fe53c2ed1af7fd36fdb7034ae04): Multiple parents; merge excluded.
- [asottile/astpretty@143d219efe30](https://github.com/asottile/astpretty/commit/143d219efe3060f4b1c7f6546d579e5f514f6e80): Automated pre-commit dependency maintenance.
- [asottile/astpretty@8a765b1249b1](https://github.com/asottile/astpretty/commit/8a765b1249b10d10bd371b27825d552a1f81b692): Multiple parents; merge excluded.
- [asottile/astpretty@629e4300dec4](https://github.com/asottile/astpretty/commit/629e4300dec46ac58ae05e74b26df12276682984): Automated pre-commit dependency maintenance.
- [asottile/astpretty@23d74d56e877](https://github.com/asottile/astpretty/commit/23d74d56e877f721816b39f9c8c6851d0ecab8ba): Multiple parents; merge excluded.
- [asottile/astpretty@c1f0f64d1a2e](https://github.com/asottile/astpretty/commit/c1f0f64d1a2e4b58450186cd14331c89392c325d): Automated pre-commit dependency maintenance.
- [stefankoegl/python-json-pointer@908732160174](https://github.com/stefankoegl/python-json-pointer/commit/90873216017473fb3679ff56fe75535311d2460f): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@4f12e7c42b09](https://github.com/stefankoegl/python-json-pointer/commit/4f12e7c42b0996750ded1235da2ca45e04b240ff): Coverage configuration only.
- [stefankoegl/python-json-pointer@a86f1860e9b5](https://github.com/stefankoegl/python-json-pointer/commit/a86f1860e9b51bd18979ed8adbd8770719493e0e): Test and interpreter-compatibility cleanup.
- [stefankoegl/python-json-pointer@2f31bece9db8](https://github.com/stefankoegl/python-json-pointer/commit/2f31bece9db847427f913614a790dac855ac1b0b): Planning commit without a production edit.
- [stefankoegl/python-json-pointer@f3643addecf9](https://github.com/stefankoegl/python-json-pointer/commit/f3643addecf9dc66cb7bd120532a8373f19b1e23): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@cce7ed2513e4](https://github.com/stefankoegl/python-json-pointer/commit/cce7ed2513e4b4383f76ea300422a5a2287daf4e): The captured suite lives in tests.py, outside the frozen discovery filenames.
- [stefankoegl/python-json-pointer@c06953431785](https://github.com/stefankoegl/python-json-pointer/commit/c06953431785ca9c7b951869b9792ea3cdd4a73c): CI or packaging only.
- [stefankoegl/python-json-pointer@0bc72c83915c](https://github.com/stefankoegl/python-json-pointer/commit/0bc72c83915c75718b05daac9f128a4db3161fde): CI or packaging only.
- [stefankoegl/python-json-pointer@a9ae88093ec1](https://github.com/stefankoegl/python-json-pointer/commit/a9ae88093ec183bfd53becf847b1e31742898da5): CI or packaging only.
- [stefankoegl/python-json-pointer@386646d76521](https://github.com/stefankoegl/python-json-pointer/commit/386646d765211430fcf4ffcf269f3b87ee25918c): Linter installation in CI only.
- [stefankoegl/python-json-pointer@abad7950685c](https://github.com/stefankoegl/python-json-pointer/commit/abad7950685c81bd03c1758fc321ec58b7010c8e): Git ignore rules only.
- [stefankoegl/python-json-pointer@460184501659](https://github.com/stefankoegl/python-json-pointer/commit/4601845016595bbf6f71ca962d9cf27412db4be4): CI workflow fix only.
- [stefankoegl/python-json-pointer@6b2c95dad771](https://github.com/stefankoegl/python-json-pointer/commit/6b2c95dad7710156d8b3522b316103911a83694b): Broad compatibility removal across production, CLI, packaging and tests.
- [stefankoegl/python-json-pointer@4c47628bbe17](https://github.com/stefankoegl/python-json-pointer/commit/4c47628bbe1709cd2d759decc3ee21babedd5619): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@e12de809642c](https://github.com/stefankoegl/python-json-pointer/commit/e12de809642cacbec44f80e36cccca02b8bf6e5a): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@c3509e4f6dcb](https://github.com/stefankoegl/python-json-pointer/commit/c3509e4f6dcbb303e5c8465e2c8b2e524be4e1af): Test invocation config only.
- [stefankoegl/python-json-pointer@ed92974ad1f5](https://github.com/stefankoegl/python-json-pointer/commit/ed92974ad1f5ecf2000c4d9a7bb1494d67772161): Python support metadata and CI only.
- [stefankoegl/python-json-pointer@1c70f56b2c50](https://github.com/stefankoegl/python-json-pointer/commit/1c70f56b2c5083050bfaec7316724b6505e92b19): README badge only.
- [stefankoegl/python-json-pointer@880029ba1067](https://github.com/stefankoegl/python-json-pointer/commit/880029ba106735296cb37e01e0d7de9142e3ffdb): Documentation build configuration only.
- [stefankoegl/python-json-pointer@87630ab0ed59](https://github.com/stefankoegl/python-json-pointer/commit/87630ab0ed59efb1b4e7fbd0f87fbfbb4ce43f41): Documentation build configuration only.
- [stefankoegl/python-json-pointer@3c62d8a8b166](https://github.com/stefankoegl/python-json-pointer/commit/3c62d8a8b1669dedd3e6e99236e615b0289ef4eb): Release version only.
- [stefankoegl/python-json-pointer@8a08c4b82242](https://github.com/stefankoegl/python-json-pointer/commit/8a08c4b82242be480bfacf206d66a56e4615f878): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@eae86dbe363e](https://github.com/stefankoegl/python-json-pointer/commit/eae86dbe363ed596d7e8981ca8ed983eb29637a0): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@dc3627cc0e28](https://github.com/stefankoegl/python-json-pointer/commit/dc3627cc0e28ad1d09078df07b6303593a06ae72): CI migration and interpreter matrix maintenance.
- [stefankoegl/python-json-pointer@04a864f33848](https://github.com/stefankoegl/python-json-pointer/commit/04a864f33848da6af1dea906ba4922770022ef66): Test runner cleanup only.
- [stefankoegl/python-json-pointer@a95c26fba8ef](https://github.com/stefankoegl/python-json-pointer/commit/a95c26fba8ef44af6d16ad6c5b70d7f9c69ae36c): Release version only.
- [stefankoegl/python-json-pointer@d9ec0f5f7497](https://github.com/stefankoegl/python-json-pointer/commit/d9ec0f5f74975dfb4ebcc18efeb4cee69aa8e788): Edits an escaped literal in tests.py only.
- [stefankoegl/python-json-pointer@f8c80b7c0631](https://github.com/stefankoegl/python-json-pointer/commit/f8c80b7c0631332c979985f13cc1a803f251c6b7): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@d811454192ad](https://github.com/stefankoegl/python-json-pointer/commit/d811454192adb18fc3a9aa333fc27e4e48ddd723): The new join/operator tests live in tests.py, outside the supported test filenames.
- [stefankoegl/python-json-pointer@04e4ac28b935](https://github.com/stefankoegl/python-json-pointer/commit/04e4ac28b935f7538fa54d8ffd385549015040b5): The string/repr tests live in tests.py, outside the supported test filenames.
- [stefankoegl/python-json-pointer@66ec8f71ac52](https://github.com/stefankoegl/python-json-pointer/commit/66ec8f71ac52384cc61d1db88672a86903671de4): The append tests live in tests.py, outside the supported test filenames.
- [stefankoegl/python-json-pointer@896102d60560](https://github.com/stefankoegl/python-json-pointer/commit/896102d605605ec0f48e26bafb54fb591be66ede): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@a5e9f91e59e5](https://github.com/stefankoegl/python-json-pointer/commit/a5e9f91e59e54bf1889a7eb2bfb24539a281e181): Adds a test in tests.py only.
- [stefankoegl/python-json-pointer@73cb9ef10ac7](https://github.com/stefankoegl/python-json-pointer/commit/73cb9ef10ac748141f066ada2f29f0f6daf3eb01): The captured head lacks a supported test filename for the new method.
- [stefankoegl/python-json-pointer@7d146bd7caf1](https://github.com/stefankoegl/python-json-pointer/commit/7d146bd7caf196bd04b44bdb6d395e91256fa88c): Release version only.
- [stefankoegl/python-json-pointer@17f004d5682b](https://github.com/stefankoegl/python-json-pointer/commit/17f004d5682becb2734d1f3e5473a99090989015): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@3b84fd3fc942](https://github.com/stefankoegl/python-json-pointer/commit/3b84fd3fc9424902e98a4a4990ea766e4f0f5380): Interpreter CI matrix only.
- [stefankoegl/python-json-pointer@99f28acb4e03](https://github.com/stefankoegl/python-json-pointer/commit/99f28acb4e0364e68491f26489fd71e284e483a2): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@2ecc44f7f21f](https://github.com/stefankoegl/python-json-pointer/commit/2ecc44f7f21f3551b43c44b7dd0bd9d14904b4a7): Documentation example only.
- [stefankoegl/python-json-pointer@1855741f3dba](https://github.com/stefankoegl/python-json-pointer/commit/1855741f3dba6c603c5e806420973214e550a756): CI test targets only.
- [stefankoegl/python-json-pointer@2fd0f4b512b9](https://github.com/stefankoegl/python-json-pointer/commit/2fd0f4b512b9b9814210404e78bd84576dbfd5b9): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@462cf393125e](https://github.com/stefankoegl/python-json-pointer/commit/462cf393125ec7d31efeb6b7c8c0ee0f533a2d56): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@fa6f0cca141f](https://github.com/stefankoegl/python-json-pointer/commit/fa6f0cca141f74512e2b177f2320774165f0346e): Interpreter support metadata and CI.
- [stefankoegl/python-json-pointer@318be98cc9d0](https://github.com/stefankoegl/python-json-pointer/commit/318be98cc9d04b7fdc08cd00fdc66c9cbb118c1e): Interpreter support and compatibility changes without a focal behavior.
- [stefankoegl/python-json-pointer@277e106016db](https://github.com/stefankoegl/python-json-pointer/commit/277e106016db0e81c64c561052be5360b9870974): Packaging text conversion only.
- [stefankoegl/python-json-pointer@f48c0878f8ec](https://github.com/stefankoegl/python-json-pointer/commit/f48c0878f8ecfa5209fc861855265bc4c8601006): Release version only.
- [stefankoegl/python-json-pointer@ae613eb6d298](https://github.com/stefankoegl/python-json-pointer/commit/ae613eb6d298bca0615aa822c6d278f430b24b8f): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@63b2682663fb](https://github.com/stefankoegl/python-json-pointer/commit/63b2682663fb14e4af42edffea1eea106019eabe): Minor message spelling edit; tests.py is outside discovery.
- [stefankoegl/python-json-pointer@05232a753b4b](https://github.com/stefankoegl/python-json-pointer/commit/05232a753b4b03ca248cc947a54be60eb6b68173): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@d348a5ecf28f](https://github.com/stefankoegl/python-json-pointer/commit/d348a5ecf28fa9152117632112b2fc05a6f42868): README badges only.
- [stefankoegl/python-json-pointer@ae997af449ee](https://github.com/stefankoegl/python-json-pointer/commit/ae997af449ee1bb9e78c62f061a918a363d44f6c): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@ebb99789d72f](https://github.com/stefankoegl/python-json-pointer/commit/ebb99789d72f6c7f98f20d20623029ae66db7da8): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@1345d715c40f](https://github.com/stefankoegl/python-json-pointer/commit/1345d715c40fc9c4c979bbef576b1eda4aff387e): Multiple parents; merge excluded.
- [stefankoegl/python-json-pointer@df3395ab1db3](https://github.com/stefankoegl/python-json-pointer/commit/df3395ab1db3957e71c5a9701f0d3bb622faf16f): Interpreter compatibility cleanup without a discovered test.
- [stefankoegl/python-json-pointer@76bf9a029fe8](https://github.com/stefankoegl/python-json-pointer/commit/76bf9a029fe8c64541a661909e617a7abf31998b): README badges only.
- [stefankoegl/python-json-pointer@0fb516fa310d](https://github.com/stefankoegl/python-json-pointer/commit/0fb516fa310db0eb4900a7b529c64bde290390bb): CLI file without a .py suffix lies outside the supported tree.
- [stefankoegl/python-json-pointer@bae64f61ec5f](https://github.com/stefankoegl/python-json-pointer/commit/bae64f61ec5f1057342faf19b89d5bd571b038da): Release version only.
- [stefankoegl/python-json-pointer@0d30f12f3f64](https://github.com/stefankoegl/python-json-pointer/commit/0d30f12f3f64dbe58bd816597856fb34d9e31fcd): Validation tests live in tests.py, outside discovery.
- [stefankoegl/python-json-pointer@ba2af26490f1](https://github.com/stefankoegl/python-json-pointer/commit/ba2af26490f16d1e4f7bf57791af2ade8e90fcb7): Deployment dependency only.
- [stefankoegl/python-json-pointer@50d50051c300](https://github.com/stefankoegl/python-json-pointer/commit/50d50051c30004b2e7b69e34e610e86fbf9114f5): Release version only.
- [asottile/re-assert@29be1f5be6c5](https://github.com/asottile/re-assert/commit/29be1f5be6c5de4e6508c51acee11bdc5109a448): Multiple parents; merge excluded.
- [asottile/re-assert@5e08bb669acb](https://github.com/asottile/re-assert/commit/5e08bb669acbd4d3b6900e43d9b9d851447d8da9): Automated pre-commit dependency maintenance.
- [asottile/re-assert@48c0b555f5ca](https://github.com/asottile/re-assert/commit/48c0b555f5ca3ea42093813b2b46f9296fdc43c6): Multiple parents; merge excluded.
- [asottile/re-assert@003dc61d7bbd](https://github.com/asottile/re-assert/commit/003dc61d7bbd10dab1aa3c51c2ebd515676cc773): Automated pre-commit dependency maintenance.
- [asottile/re-assert@1bb47d5514be](https://github.com/asottile/re-assert/commit/1bb47d5514be64a21c8a69c019057ab757645af2): Multiple parents; merge excluded.
- [asottile/re-assert@cd6e8776530e](https://github.com/asottile/re-assert/commit/cd6e8776530eeb44e91385eb829f2b036c18fb78): Automated pre-commit dependency maintenance.
- [asottile/re-assert@e4f9ba21bc52](https://github.com/asottile/re-assert/commit/e4f9ba21bc5242feb2d76f7da291936ecb500dc0): Multiple parents; merge excluded.
- [asottile/re-assert@919a8d34303e](https://github.com/asottile/re-assert/commit/919a8d34303e4d53008c68e81791ed4d34a27ab0): Automated pre-commit dependency maintenance.
- [asottile/re-assert@d0f240176a3b](https://github.com/asottile/re-assert/commit/d0f240176a3b1f2c86ad78fe18b4b21f52427cc3): Multiple parents; merge excluded.
- [asottile/re-assert@279b3f4e5f5c](https://github.com/asottile/re-assert/commit/279b3f4e5f5ca2a0dbb6baf28256b158d4d682ae): Automated pre-commit dependency maintenance.
- [asottile/re-assert@58acd1603899](https://github.com/asottile/re-assert/commit/58acd1603899fafdb70e33f62568e945a9f58285): Multiple parents; merge excluded.
- [asottile/re-assert@b69cc8acb597](https://github.com/asottile/re-assert/commit/b69cc8acb597b12595d617b1835808876c9b3d44): Automated pre-commit dependency maintenance.
- [asottile/re-assert@850d8d4afb4d](https://github.com/asottile/re-assert/commit/850d8d4afb4d2bf75172b48f34b57ee3503891b1): Multiple parents; merge excluded.
- [asottile/re-assert@7f300baa1f7b](https://github.com/asottile/re-assert/commit/7f300baa1f7b915b3592448e114e6cd11e7eb739): Automated pre-commit dependency maintenance.
- [asottile/re-assert@944d2a075b28](https://github.com/asottile/re-assert/commit/944d2a075b286917774b433d64c116e5571e0957): Multiple parents; merge excluded.
- [asottile/re-assert@290160442ce3](https://github.com/asottile/re-assert/commit/290160442ce33c973ad0f718b388da53f50e47cd): Automated pre-commit dependency maintenance.
- [asottile/re-assert@678ad258d275](https://github.com/asottile/re-assert/commit/678ad258d275c76e843f2de73e52caf4fbf7550a): Multiple parents; merge excluded.
- [asottile/re-assert@ddd301c4b3fd](https://github.com/asottile/re-assert/commit/ddd301c4b3fdb82764c098c0c914a0c0664642f2): A hook fixes setup.cfg only.
- [asottile/re-assert@8123c450ed54](https://github.com/asottile/re-assert/commit/8123c450ed54d1959c46374f4a55cc03282abdf0): Automated pre-commit dependency maintenance.
- [asottile/re-assert@728fcd1c0d3e](https://github.com/asottile/re-assert/commit/728fcd1c0d3e55ad7a48075e2c1e1c369617660d): Multiple parents; merge excluded.
- [asottile/re-assert@b38a0286a9bb](https://github.com/asottile/re-assert/commit/b38a0286a9bb106660dc83c1d1c08baecfa069d7): Automated pre-commit dependency maintenance.
- [asottile/re-assert@427ce904e99a](https://github.com/asottile/re-assert/commit/427ce904e99ae3890cd63b9cce865469da037169): Multiple parents; merge excluded.
- [asottile/re-assert@d9e7d65249a7](https://github.com/asottile/re-assert/commit/d9e7d65249a7507741bccaaf15ceb6b123eec5c8): Automated pre-commit dependency maintenance.
- [asottile/re-assert@7203f8d460fb](https://github.com/asottile/re-assert/commit/7203f8d460fb3650deec3a12ce968f81d136df39): Multiple parents; merge excluded.
- [asottile/re-assert@75dfa5ad5b3e](https://github.com/asottile/re-assert/commit/75dfa5ad5b3e2b1e29915e3d24d3efd3a33e43d7): Workflow maintenance only.
- [asottile/re-assert@bff71b43876c](https://github.com/asottile/re-assert/commit/bff71b43876ce252c68185b8f0a9ac4dc59f1092): Multiple parents; merge excluded.
- [asottile/re-assert@8b89f51b3e8d](https://github.com/asottile/re-assert/commit/8b89f51b3e8d4a3454e97fce4f5761a44aad0d06): Automated pre-commit dependency maintenance.
- [asottile/re-assert@6d7bd9bc3b2d](https://github.com/asottile/re-assert/commit/6d7bd9bc3b2da1a65f2b3e58fc39f1c17bea7f1e): Multiple parents; merge excluded.
- [asottile/re-assert@bbc61980d8cb](https://github.com/asottile/re-assert/commit/bbc61980d8cb3de5374122b85b0887295bb6f6cb): Automated pre-commit dependency maintenance.
- [asottile/re-assert@d6258bd24012](https://github.com/asottile/re-assert/commit/d6258bd24012e20d17785b9a2290cf08b7294a2d): Multiple parents; merge excluded.
- [asottile/re-assert@c0f0e59172e2](https://github.com/asottile/re-assert/commit/c0f0e59172e2eacc8bfb6b80c7a8a6f4ebc4fac0): Automated pre-commit dependency maintenance.
- [asottile/re-assert@a4d4d2648a42](https://github.com/asottile/re-assert/commit/a4d4d2648a42612fcfbe0bf2d492296ac843a8cc): Multiple parents; merge excluded.
- [asottile/re-assert@bb657c96110c](https://github.com/asottile/re-assert/commit/bb657c96110cd8ea0fc7929a4b6b7c76f3c16d45): Automated pre-commit dependency maintenance.
- [asottile/re-assert@eddd906d60e1](https://github.com/asottile/re-assert/commit/eddd906d60e19100929262de96969c34226c0d91): Multiple parents; merge excluded.
- [asottile/re-assert@aaaf44ce55d7](https://github.com/asottile/re-assert/commit/aaaf44ce55d7d9f9a4c89943bb1ca08ab1924636): Automated pre-commit dependency maintenance.
- [asottile/re-assert@807e0b99f5f8](https://github.com/asottile/re-assert/commit/807e0b99f5f823b6504ebea003f201c63d53e10c): Multiple parents; merge excluded.
- [asottile/re-assert@ba29080d3ade](https://github.com/asottile/re-assert/commit/ba29080d3ade5c0e7a8784136ae4e93cfea260e0): Modern annotation and Python support update; no changed matching behavior.
- [asottile/re-assert@e70b04991a11](https://github.com/asottile/re-assert/commit/e70b04991a115be55e0b4951d0e7eba2c15ebe75): Multiple parents; merge excluded.
- [asottile/re-assert@d859e1eab1d4](https://github.com/asottile/re-assert/commit/d859e1eab1d4424a78e92ef338d650091998442d): Automated pre-commit dependency maintenance.
- [asottile/re-assert@d9c52ceeb2d6](https://github.com/asottile/re-assert/commit/d9c52ceeb2d60e7079a4a75356a2fb69e9274e6b): Multiple parents; merge excluded.
- [asottile/re-assert@8da3788ad3b0](https://github.com/asottile/re-assert/commit/8da3788ad3b0aea20cb523b9629a3a9c6128d974): Automated pre-commit dependency maintenance.
- [asottile/re-assert@ddbad1118842](https://github.com/asottile/re-assert/commit/ddbad111884248e2029c1602a4547e6f93f1821e): Multiple parents; merge excluded.
- [asottile/re-assert@6af3f691b149](https://github.com/asottile/re-assert/commit/6af3f691b14988485067071de1f146ffc8fd278e): Automated pre-commit dependency maintenance.
- [asottile/re-assert@b68614fb73e9](https://github.com/asottile/re-assert/commit/b68614fb73e932b42bb6d93e7c69ab9b5046b7d2): Multiple parents; merge excluded.
- [asottile/re-assert@8245c8a1707a](https://github.com/asottile/re-assert/commit/8245c8a1707ab04c3c0c59f8ec5e1b389183a9f3): Automated pre-commit dependency maintenance.
- [asottile/re-assert@e7bf7df1fb85](https://github.com/asottile/re-assert/commit/e7bf7df1fb850d6dfb184061ea00198226c14b10): Multiple parents; merge excluded.
- [asottile/re-assert@fb5b624e0970](https://github.com/asottile/re-assert/commit/fb5b624e0970def2514530db211dbe567b1ebe8d): Automated pre-commit dependency maintenance.
- [asottile/re-assert@fc5bbf64cc22](https://github.com/asottile/re-assert/commit/fc5bbf64cc22b98fa2fd9414b0bf835baade6b99): Multiple parents; merge excluded.
- [asottile/re-assert@0b20e72864d0](https://github.com/asottile/re-assert/commit/0b20e72864d01cfa53db09c1d47376b19458ac23): Automated pre-commit dependency maintenance.
- [asottile/re-assert@75f7274339d4](https://github.com/asottile/re-assert/commit/75f7274339d4d6f1a2d87f1bfe2594b8a598513b): Multiple parents; merge excluded.
- [asottile/re-assert@be6ad8f62d8b](https://github.com/asottile/re-assert/commit/be6ad8f62d8bd27b89db55d150a8bfd1352653cd): Automated pre-commit dependency maintenance.
- [asottile/re-assert@4f16bae61816](https://github.com/asottile/re-assert/commit/4f16bae618163491fcfb251361ed483489e42528): Multiple parents; merge excluded.
- [asottile/re-assert@b09f649c5212](https://github.com/asottile/re-assert/commit/b09f649c5212c83c49447059662cc9406e1e72a4): Automated pre-commit dependency maintenance.
- [asottile/re-assert@64eb28c4baae](https://github.com/asottile/re-assert/commit/64eb28c4baae46205583cd2b4825ee54563f635a): Multiple parents; merge excluded.
- [asottile/re-assert@7172a2502e28](https://github.com/asottile/re-assert/commit/7172a2502e28ed38979849f86a7f6033bb682f68): Automated pre-commit dependency maintenance.
- [asottile/re-assert@20419ed6557e](https://github.com/asottile/re-assert/commit/20419ed6557eb0b939f8b88d9623c2dfe43e232a): Multiple parents; merge excluded.
- [asottile/re-assert@3da5a93f08a3](https://github.com/asottile/re-assert/commit/3da5a93f08a351cfc06477dcde3d5733be6274e2): Automated pre-commit dependency maintenance.
- [asottile/re-assert@4ad88e2c3745](https://github.com/asottile/re-assert/commit/4ad88e2c3745af050adf87f3eeeb4e0478a5ab02): Multiple parents; merge excluded.
- [asottile/re-assert@e1382923b474](https://github.com/asottile/re-assert/commit/e1382923b474875a835aee483eb8b7af9d1c98e6): Automated pre-commit dependency maintenance.
- [asottile/re-assert@9ddb103ca28e](https://github.com/asottile/re-assert/commit/9ddb103ca28ea48bcf82e9a590c01391d75daf5a): Multiple parents; merge excluded.
- [r1chardj0n3s/parse@5bfb45d9f308](https://github.com/r1chardj0n3s/parse/commit/5bfb45d9f30890e85a5c440e14fc25a930a3faaf): README text only.
- [r1chardj0n3s/parse@a497a407397f](https://github.com/r1chardj0n3s/parse/commit/a497a407397f23ef527879a136e7fef2344180db): Multiple parents; merge excluded.
- [r1chardj0n3s/parse@8856b6d893ea](https://github.com/r1chardj0n3s/parse/commit/8856b6d893ead77ec055962752b60e0b19da83d2): README explanation of the decimal format only.
- [r1chardj0n3s/parse@30da9e4f37fd](https://github.com/r1chardj0n3s/parse/commit/30da9e4f37fdd979487c9fe2673df35b6b204c72): Multiple parents; merge excluded.
- [r1chardj0n3s/parse@69732963c060](https://github.com/r1chardj0n3s/parse/commit/69732963c060a1056d5d484481735ab9b23f6412): Raises in the unsupported classification branch of strf_date_convert. The captured formats that reach the converter have date or time directives; no discovered test reaches this else branch.
- [r1chardj0n3s/parse@9e5d5205b927](https://github.com/r1chardj0n3s/parse/commit/9e5d5205b9270b1b5f67b77f7dd9466c2d236f99): Multiple parents; merge excluded.
- [r1chardj0n3s/parse@1f81a49c2d24](https://github.com/r1chardj0n3s/parse/commit/1f81a49c2d24a3e6ee3573e37229fb325a7fa1c8): Updates the test workflow only.
- [r1chardj0n3s/parse@334db144c281](https://github.com/r1chardj0n3s/parse/commit/334db144c2813e9029cb890bbd49edd30f67ab9b): Multiple parents; merge excluded.
- [r1chardj0n3s/parse@3698ea8b7d83](https://github.com/r1chardj0n3s/parse/commit/3698ea8b7d834543e82e02534cb279b2833bf8e1): Replaces copying existing field lists with equivalent slices for old Python compatibility.
- [r1chardj0n3s/parse@82a42e9ee2dc](https://github.com/r1chardj0n3s/parse/commit/82a42e9ee2dc2e68cdf4ff59e98c24b6547b1400): Changelog and version bookkeeping only.
- [r1chardj0n3s/parse@e0c19dcf7b81](https://github.com/r1chardj0n3s/parse/commit/e0c19dcf7b8192630fcf4692c771860585b669e8): Multiple parents; merge excluded.
- [r1chardj0n3s/parse@4ddc7960ee78](https://github.com/r1chardj0n3s/parse/commit/4ddc7960ee78fe899c01e90c5013f33c292f2462): Release note only.
- [r1chardj0n3s/parse@79f516d7d841](https://github.com/r1chardj0n3s/parse/commit/79f516d7d8415127378bb89a04999221464926a2): Multiple parents; merge excluded.
- [asottile/yesqa@ebe719cf33b9](https://github.com/asottile/yesqa/commit/ebe719cf33b972245b77167f113e8658878366f7): Multiple parents; merge excluded.
- [asottile/yesqa@966de954ee98](https://github.com/asottile/yesqa/commit/966de954ee981985e75198449aef2cff5d399089): Automated pre-commit dependency maintenance.
- [asottile/yesqa@551ffa612747](https://github.com/asottile/yesqa/commit/551ffa612747336388f9eb26366e22974ece3770): Multiple parents; merge excluded.
- [asottile/yesqa@8ed3dc9bccf1](https://github.com/asottile/yesqa/commit/8ed3dc9bccf12ffff0d2a9a7964d39e8266e2f81): Automated pre-commit dependency maintenance.
- [asottile/yesqa@4879b0398472](https://github.com/asottile/yesqa/commit/4879b039847228ab8208eb0e570c635e20af4ac4): Multiple parents; merge excluded.
- [asottile/yesqa@de6768fc71b7](https://github.com/asottile/yesqa/commit/de6768fc71b76a182e1e591a5635230016e34016): Automated pre-commit dependency maintenance.
- [asottile/yesqa@949f1046a560](https://github.com/asottile/yesqa/commit/949f1046a5601b80240978aeb95b5188937acc7d): Multiple parents; merge excluded.
- [asottile/yesqa@be46c5d2e030](https://github.com/asottile/yesqa/commit/be46c5d2e0303e6a67add75f966f4c0f5744f894): Automated pre-commit dependency maintenance.
- [asottile/yesqa@c3745ca031bb](https://github.com/asottile/yesqa/commit/c3745ca031bb0482f39356b08dc15d13e76645a1): Multiple parents; merge excluded.
- [asottile/yesqa@9cec8f2f960f](https://github.com/asottile/yesqa/commit/9cec8f2f960f1f37886ae289628665a83f33408d): Automated pre-commit dependency maintenance.
- [asottile/yesqa@6c063f700290](https://github.com/asottile/yesqa/commit/6c063f7002908f3d6f5bd55aa1970b4153a8accd): Multiple parents; merge excluded.
- [asottile/yesqa@9324066e9079](https://github.com/asottile/yesqa/commit/9324066e90791f6935c4301b8385ea3a5d511592): Automated pre-commit dependency maintenance.
- [asottile/yesqa@8e2205be915c](https://github.com/asottile/yesqa/commit/8e2205be915c5c2235e993cee3470eb57755ee25): Multiple parents; merge excluded.
- [asottile/yesqa@c041af128e9c](https://github.com/asottile/yesqa/commit/c041af128e9c49f718c3130ec318fdf3e5204343): Automated pre-commit dependency maintenance.
- [asottile/yesqa@d961d3463732](https://github.com/asottile/yesqa/commit/d961d3463732b7d8411c493eed65cf93e2919e57): Multiple parents; merge excluded.
- [asottile/yesqa@3e961db6854d](https://github.com/asottile/yesqa/commit/3e961db6854d52349348706201e21970cf70ebdf): Automated pre-commit dependency maintenance.
- [asottile/yesqa@0a7c35913010](https://github.com/asottile/yesqa/commit/0a7c35913010f7448f0da0e83996ddbb2fd55221): Multiple parents; merge excluded.
- [asottile/yesqa@c5015adb612d](https://github.com/asottile/yesqa/commit/c5015adb612d43439c7481dbdcd67e5fcc68edd2): A hook fixes setup.cfg only.
- [asottile/yesqa@c6c862fdf28e](https://github.com/asottile/yesqa/commit/c6c862fdf28e6627a72a3a1e1498c8504d1fc448): Automated pre-commit dependency maintenance.
- [asottile/yesqa@c719cb687ab3](https://github.com/asottile/yesqa/commit/c719cb687ab3460a95d482472e65e3a336ad3c97): Multiple parents; merge excluded.
- [asottile/yesqa@1d52e4f1fcee](https://github.com/asottile/yesqa/commit/1d52e4f1fcee6f01a86c0c789c65691f62c663a6): Automated pre-commit dependency maintenance.
- [asottile/yesqa@f2f0bc2980a1](https://github.com/asottile/yesqa/commit/f2f0bc2980a166f30255709c90f7ede64bab2245): Multiple parents; merge excluded.
- [asottile/yesqa@70357e20611b](https://github.com/asottile/yesqa/commit/70357e20611b0b975171e80d0d61b715b6abcf59): Automated pre-commit dependency maintenance.
- [asottile/yesqa@f9294541cbcf](https://github.com/asottile/yesqa/commit/f9294541cbcf190cc33320f51717bc4e196b1360): Multiple parents; merge excluded.
- [asottile/yesqa@b207a35c4be1](https://github.com/asottile/yesqa/commit/b207a35c4be1d871a1fa824e5a5afc6a9c0bcf01): Workflow maintenance only.
- [asottile/yesqa@a251453a4754](https://github.com/asottile/yesqa/commit/a251453a4754dcc807aa53ef01ec7d149f5f4517): Multiple parents; merge excluded.
- [asottile/yesqa@827d2ccd9600](https://github.com/asottile/yesqa/commit/827d2ccd9600bca18217d13cbb51f2ad1a62645b): Automated pre-commit dependency maintenance.
- [asottile/yesqa@a00411028780](https://github.com/asottile/yesqa/commit/a00411028780cc3e891d8cf66652feadb0ce0b03): Multiple parents; merge excluded.
- [asottile/yesqa@ab4cc832f016](https://github.com/asottile/yesqa/commit/ab4cc832f016ec6c342d89d3b4ba437875032c13): Automated pre-commit dependency maintenance.
- [asottile/yesqa@a70bb589fb3d](https://github.com/asottile/yesqa/commit/a70bb589fb3d25084c45e727b79428cd74d87f3c): Multiple parents; merge excluded.
- [asottile/yesqa@22622dd25101](https://github.com/asottile/yesqa/commit/22622dd2510114bcbbd8168ad39d9bd576ea90a6): Automated pre-commit dependency maintenance.
- [asottile/yesqa@5a5572ac0f71](https://github.com/asottile/yesqa/commit/5a5572ac0f7156efa85439e9faf377d57652f91e): Multiple parents; merge excluded.
- [asottile/yesqa@09ccd634abcf](https://github.com/asottile/yesqa/commit/09ccd634abcf9f9624de480970ab3172b9373a27): Automated pre-commit dependency maintenance.
- [asottile/yesqa@3d0c660ee0f1](https://github.com/asottile/yesqa/commit/3d0c660ee0f1053f13f28e49cf16a83d1dc48ebc): Multiple parents; merge excluded.
- [asottile/yesqa@84ae89c78d9c](https://github.com/asottile/yesqa/commit/84ae89c78d9c0e6edb98825c94a22e42ab509643): Automated pre-commit dependency maintenance.
- [asottile/yesqa@3b015cdc3fe2](https://github.com/asottile/yesqa/commit/3b015cdc3fe238595289cc2ee09641e7431f1fe4): Multiple parents; merge excluded.
- [asottile/yesqa@31ff76589942](https://github.com/asottile/yesqa/commit/31ff765899426a3da8f31baa59a2a5cc543476d9): Interpreter-floor, annotation, and tooling updates without a focal lint-suppression change.
- [asottile/yesqa@9179a2a9db77](https://github.com/asottile/yesqa/commit/9179a2a9db77ec5144e6c99fb7be71c658de3817): Multiple parents; merge excluded.
- [asottile/yesqa@b9f1366b6b8e](https://github.com/asottile/yesqa/commit/b9f1366b6b8eb99af0622a80a0140d5f4b2ae2a3): Automated pre-commit dependency maintenance.
- [asottile/yesqa@904a50eb292c](https://github.com/asottile/yesqa/commit/904a50eb292c09dcdfef07c2b7132623a0edbc51): Multiple parents; merge excluded.
- [asottile/yesqa@144e25969226](https://github.com/asottile/yesqa/commit/144e25969226bac6326c08987f18c93451eda129): Automated pre-commit dependency maintenance.
- [asottile/yesqa@e59db7cfe143](https://github.com/asottile/yesqa/commit/e59db7cfe143a549b1a9e4a317df251eeff5435e): Multiple parents; merge excluded.
- [asottile/yesqa@e5f536fafaa0](https://github.com/asottile/yesqa/commit/e5f536fafaa08ded3611f40c9d617c4d522d70b7): Automated pre-commit dependency maintenance.
- [asottile/yesqa@23cdc7689338](https://github.com/asottile/yesqa/commit/23cdc7689338f8e334118a05694989130448ffaf): Multiple parents; merge excluded.
- [asottile/yesqa@eafcd1e43d87](https://github.com/asottile/yesqa/commit/eafcd1e43d879f7169c68ff916cd0451a2de7c61): Automated pre-commit dependency maintenance.
- [asottile/yesqa@33dbe96c8db2](https://github.com/asottile/yesqa/commit/33dbe96c8db224c7828103a12fbb350de4b94ddb): Multiple parents; merge excluded.
- [asottile/yesqa@aef9addf1f5f](https://github.com/asottile/yesqa/commit/aef9addf1f5fbdf65bfc5b772de5324845a8985d): Automated pre-commit dependency maintenance.
- [asottile/yesqa@554b0e581c29](https://github.com/asottile/yesqa/commit/554b0e581c298b2e651afcf9952cd034773434b1): Multiple parents; merge excluded.
- [asottile/yesqa@63516f4903ec](https://github.com/asottile/yesqa/commit/63516f4903ec3709fe442cd85673d3e25b9dd9e1): Automated pre-commit dependency maintenance.
- [asottile/yesqa@5755b9f146e2](https://github.com/asottile/yesqa/commit/5755b9f146e26f8d9d8d7f511f3617b771875b5b): Multiple parents; merge excluded.
- [asottile/yesqa@27dfc918ef17](https://github.com/asottile/yesqa/commit/27dfc918ef1711b1f73c4e0f3e0aa204e920c815): Automated pre-commit dependency maintenance.
- [asottile/yesqa@9b4c8a1ca643](https://github.com/asottile/yesqa/commit/9b4c8a1ca643e730a387b6cb9b833d1a802c2a5d): Multiple parents; merge excluded.
- [asottile/yesqa@b1cfb2353d0f](https://github.com/asottile/yesqa/commit/b1cfb2353d0fe58c3a60b0d43179e28ee9672146): Automated pre-commit dependency maintenance.
- [asottile/yesqa@88b247bdff47](https://github.com/asottile/yesqa/commit/88b247bdff473f69eabb5b0f2a3274609ab1e587): Multiple parents; merge excluded.
- [asottile/yesqa@d92052a089c4](https://github.com/asottile/yesqa/commit/d92052a089c4d0830c67cfd1d8ccf47a18b88411): Automated pre-commit dependency maintenance.
- [asottile/yesqa@c83b6fbb7c1a](https://github.com/asottile/yesqa/commit/c83b6fbb7c1a54ca33319fd878d431855a9e1397): Multiple parents; merge excluded.
- [asottile/yesqa@a0c765768279](https://github.com/asottile/yesqa/commit/a0c7657682793d4c9416750b1350ad273ce0496d): Automated pre-commit dependency maintenance.
- [asottile/yesqa@225c2fd816c8](https://github.com/asottile/yesqa/commit/225c2fd816c889f811caef53377e545d99ccc7f5): Multiple parents; merge excluded.
- [asottile/yesqa@08e6f3f78cba](https://github.com/asottile/yesqa/commit/08e6f3f78cbaf7a26a5cf4b8e83b317c5a10f489): Automated pre-commit dependency maintenance.
- [asottile/yesqa@d1567ea7bf73](https://github.com/asottile/yesqa/commit/d1567ea7bf7347899e2cbb55c87f8757bc2f551a): Multiple parents; merge excluded.
- [asottile/pyupgrade@70fcfb47b4aa](https://github.com/asottile/pyupgrade/commit/70fcfb47b4aa54a5aeb16c6430ba51a92718df10): Multiple parents; merge excluded.
- [asottile/pyupgrade@5b443e0e90f2](https://github.com/asottile/pyupgrade/commit/5b443e0e90f2a4236eb2b5b6cb5af1eab5b4ac09): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@c02489c60a84](https://github.com/asottile/pyupgrade/commit/c02489c60a844045bee8dbadd44a0f330f36f7cc): Multiple parents; merge excluded.
- [asottile/pyupgrade@fe2ab3208b4b](https://github.com/asottile/pyupgrade/commit/fe2ab3208b4b03c92e3cfb0e3c75deb995dea9fe): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@1b2ebe8c2f42](https://github.com/asottile/pyupgrade/commit/1b2ebe8c2f425c9d20c5781dd7e5f45e596fa3c2): Multiple parents; merge excluded.
- [asottile/pyupgrade@97f5982c09b2](https://github.com/asottile/pyupgrade/commit/97f5982c09b2fc8c8e6dd974f1e88e145fff42b1): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@7da659f76e1e](https://github.com/asottile/pyupgrade/commit/7da659f76e1ee206985e666fe3f7ca7cb7096f43): Multiple parents; merge excluded.
- [asottile/pyupgrade@d398c00d7c7f](https://github.com/asottile/pyupgrade/commit/d398c00d7c7f12c652c8f7e64ebf1a20b3353a6b): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@87df249e00af](https://github.com/asottile/pyupgrade/commit/87df249e00afe3b22d7d23ad4e00c204f81a15ae): Multiple parents; merge excluded.
- [asottile/pyupgrade@065b0077024e](https://github.com/asottile/pyupgrade/commit/065b0077024eb218efdcfd3c07b472bb4ae2dbb0): Carries an already-validated string instead of its AST wrapper without a focal output change.
- [asottile/pyupgrade@2cc9b86ecac8](https://github.com/asottile/pyupgrade/commit/2cc9b86ecac8740483a5ebf9caa826d04b672e77): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@df14c9ad299d](https://github.com/asottile/pyupgrade/commit/df14c9ad299d0e0a2d33b56bed9e82b038a4a37e): Multiple parents; merge excluded.
- [asottile/pyupgrade@10e219c8ad00](https://github.com/asottile/pyupgrade/commit/10e219c8ad00d740fe679ca0b556960c36ec910a): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@b094c9d556eb](https://github.com/asottile/pyupgrade/commit/b094c9d556eb578993fd0eb1c732f7544d1a4ca6): Multiple parents; merge excluded.
- [asottile/pyupgrade@3125c3b93fe0](https://github.com/asottile/pyupgrade/commit/3125c3b93fe0a55be9d17a7376c07cf348634857): The head has 148 discovered test definitions, exceeding the cap of 120.
- [asottile/pyupgrade@1a0b8a199641](https://github.com/asottile/pyupgrade/commit/1a0b8a1996416e51e374431887b12aae3f8d3e80): Multiple parents; merge excluded.
- [asottile/pyupgrade@009f0e5fa4d3](https://github.com/asottile/pyupgrade/commit/009f0e5fa4d3c7ec9306cb018dfe933980d3054a): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@0eb51c055d4d](https://github.com/asottile/pyupgrade/commit/0eb51c055d4d4d8c9e239d0afd6693204a5c1ed2): Multiple parents; merge excluded.
- [asottile/pyupgrade@4d90391e6a43](https://github.com/asottile/pyupgrade/commit/4d90391e6a43386fd950ab0932cb9a6635fe0680): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@37bfa06d791f](https://github.com/asottile/pyupgrade/commit/37bfa06d791fd38fb4e54910b36a2ff57641b074): Release bookkeeping only.
- [asottile/pyupgrade@40ed0a94d9d0](https://github.com/asottile/pyupgrade/commit/40ed0a94d9d0193ef1b0309750dfd927be8b2ab0): Multiple parents; merge excluded.
- [asottile/pyupgrade@6f8432d92ae0](https://github.com/asottile/pyupgrade/commit/6f8432d92ae0394272c763b64fbfb83a894567a8): At least 148 head definitions from verified source blobs exceed the cap.
- [asottile/pyupgrade@99080c369d8e](https://github.com/asottile/pyupgrade/commit/99080c369d8ed9aa4231b2b3c5cccc317c8bb011): Multiple parents; merge excluded.
- [asottile/pyupgrade@ca2eb6bb3677](https://github.com/asottile/pyupgrade/commit/ca2eb6bb36778a2d4370cb1f65e8657a7f26e8dc): A hook fixes setup.cfg only.
- [asottile/pyupgrade@f0aa7a82b2c6](https://github.com/asottile/pyupgrade/commit/f0aa7a82b2c63a067e3ee11e87dc8bc52a8caa22): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@5955327bab81](https://github.com/asottile/pyupgrade/commit/5955327bab81c80b779fa70fcae4a95b5e08aecb): Multiple parents; merge excluded.
- [asottile/pyupgrade@780f3929685d](https://github.com/asottile/pyupgrade/commit/780f3929685d0f6707bcce7f9365c77d08267a2d): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@dbe967d90ebb](https://github.com/asottile/pyupgrade/commit/dbe967d90ebb0c2fffca125428a8dbd041753801): Multiple parents; merge excluded.
- [asottile/pyupgrade@b1825218cce9](https://github.com/asottile/pyupgrade/commit/b1825218cce91573cd7919fc50e9866362c20f04): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@05b2d13e7f93](https://github.com/asottile/pyupgrade/commit/05b2d13e7f938f10de6f34c67db47ff12b1c741d): Multiple parents; merge excluded.
- [asottile/pyupgrade@125f1e8897dd](https://github.com/asottile/pyupgrade/commit/125f1e8897dd8ee7bf5137837b806cfea79ec3da): Workflow maintenance only.
- [asottile/pyupgrade@b30839219253](https://github.com/asottile/pyupgrade/commit/b308392192533858554153994b8e8e281b474b41): Multiple parents; merge excluded.
- [asottile/pyupgrade@ce164d534fc9](https://github.com/asottile/pyupgrade/commit/ce164d534fc903786a5a2e336600ac8fb651750b): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@1a2a5ae24ee0](https://github.com/asottile/pyupgrade/commit/1a2a5ae24ee03ab4daac1a9e05644db7ab5968aa): Multiple parents; merge excluded.
- [asottile/pyupgrade@91afbe0203b7](https://github.com/asottile/pyupgrade/commit/91afbe0203b7ea02a7c1600e01757038bb8b8645): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@277fe631dac1](https://github.com/asottile/pyupgrade/commit/277fe631dac10264523580ef29f8f367fafce20a): Multiple parents; merge excluded.
- [asottile/pyupgrade@848022030f5d](https://github.com/asottile/pyupgrade/commit/848022030f5d95ee6ebc66ba76dd2b3aaa72ead9): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@ce40a160603a](https://github.com/asottile/pyupgrade/commit/ce40a160603ab0e7d9c627ae33d7ef3906e2d2b2): Release bookkeeping only.
- [asottile/pyupgrade@2f55fdee346d](https://github.com/asottile/pyupgrade/commit/2f55fdee346d7de38d1e4646f0b6c490ec7b777e): Multiple parents; merge excluded.
- [asottile/pyupgrade@832a3a042531](https://github.com/asottile/pyupgrade/commit/832a3a0425317b06ff2afc88cbb385fa08aab26b): At least 144 head definitions from verified source blobs exceed the cap.
- [asottile/pyupgrade@7dc1fb3d169d](https://github.com/asottile/pyupgrade/commit/7dc1fb3d169df9720b921f645db2dc036b7fa3ab): Multiple parents; merge excluded.
- [asottile/pyupgrade@3f8ae67fb4fe](https://github.com/asottile/pyupgrade/commit/3f8ae67fb4fea188a8f2f582ec6a87cb9c44f385): Workflow maintenance only.
- [asottile/pyupgrade@67705a48d847](https://github.com/asottile/pyupgrade/commit/67705a48d8474d800777356955e66ce2c712c2b2): Multiple parents; merge excluded.
- [asottile/pyupgrade@b36f0ad0faf1](https://github.com/asottile/pyupgrade/commit/b36f0ad0faf12c30e2599738689281bd22de0571): At least 142 head definitions from verified source blobs exceed the cap.
- [asottile/pyupgrade@ead7440b01d7](https://github.com/asottile/pyupgrade/commit/ead7440b01d7912d7385c9e71c631742da0710e7): Multiple parents; merge excluded.
- [asottile/pyupgrade@8f6385c0c907](https://github.com/asottile/pyupgrade/commit/8f6385c0c90756164c9f7bfe54aad6c0bbdd0ec0): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@dea830d879b3](https://github.com/asottile/pyupgrade/commit/dea830d879b3cf3fb083c9d2729712bd2a8d7883): Multiple parents; merge excluded.
- [asottile/pyupgrade@19364aa1b2ac](https://github.com/asottile/pyupgrade/commit/19364aa1b2ac289ce75e6bbe93994f7b4b9425f6): Release bookkeeping only.
- [asottile/pyupgrade@466dfb114509](https://github.com/asottile/pyupgrade/commit/466dfb1145097580f9ac8d78d9283f636b31c6ff): Multiple parents; merge excluded.
- [asottile/pyupgrade@aa12347a1997](https://github.com/asottile/pyupgrade/commit/aa12347a1997d2acdf7a1973af7b5dbce54b9bd0): At least 140 head definitions from verified source blobs exceed the cap.
- [asottile/pyupgrade@0ed6c1fede77](https://github.com/asottile/pyupgrade/commit/0ed6c1fede77a26cb352374c57b235bdc275ecca): Automated pre-commit dependency maintenance.
- [asottile/pyupgrade@c29b8d6e0b3d](https://github.com/asottile/pyupgrade/commit/c29b8d6e0b3d34db33a4dcdc67ccb0365e150dbc): Multiple parents; merge excluded.
- [asottile/pyupgrade@b673db5ac0ec](https://github.com/asottile/pyupgrade/commit/b673db5ac0ecda899a305d1e8c1969115eede004): At least 121 head definitions from verified source blobs exceed the cap.
- [asottile/pyupgrade@4028fd1fd3b4](https://github.com/asottile/pyupgrade/commit/4028fd1fd3b4481e1258e958e81b3e28d765db10): Multiple parents; merge excluded.
- [asottile/pyupgrade@9827b4d8c9f1](https://github.com/asottile/pyupgrade/commit/9827b4d8c9f13dc3bd7c96211bd7c4fdc6e3d0e9): Broad interpreter-floor migration changes unrelated rewrite rules.
- [asottile/pyupgrade@28b9414e6448](https://github.com/asottile/pyupgrade/commit/28b9414e6448be4cb61f51220f8cb88c582981a8): Release bookkeeping only.
- [asottile/pyupgrade@67e2d2e28e82](https://github.com/asottile/pyupgrade/commit/67e2d2e28e8281ced1c50e3ce35114d8532bd605): Multiple parents; merge excluded.
- [asottile/pyupgrade@226decb89f4c](https://github.com/asottile/pyupgrade/commit/226decb89f4cb5870efb17090fb1536fbda17441): The head has 147 discovered definitions, exceeding the cap of 120.
- [asottile/pyupgrade@99f0d7ad2810](https://github.com/asottile/pyupgrade/commit/99f0d7ad2810ac8ca2e6f64f741552af70dca9cd): Multiple parents; merge excluded.
- [asottile/pyupgrade@7cc1c3347cbe](https://github.com/asottile/pyupgrade/commit/7cc1c3347cbe0dd614cd8e3c98a9cd55764e04be): Automated pre-commit dependency maintenance.
- [keleshev/schema@3e06d3799444](https://github.com/keleshev/schema/commit/3e06d37994442ef3ae5b9a1f8564d5ad598c9a68): Multiple parents; merge excluded.
- [keleshev/schema@c3aea90689f7](https://github.com/keleshev/schema/commit/c3aea90689f7adbc14f6eec8a39bc653d3f7ae41): Multiple parents; merge excluded.
- [jaraco/zipp@687562bc61e5](https://github.com/jaraco/zipp/commit/687562bc61e551fbb5b0bdafa6d76f757c0d613b): Multiple parents; merge excluded.
- [jaraco/zipp@157860e9d6a7](https://github.com/jaraco/zipp/commit/157860e9d6a793787d22a3ba5ac238799065b9b7): Release finalization only.
- [jaraco/zipp@0c7638af5f0e](https://github.com/jaraco/zipp/commit/0c7638af5f0efd1a21bd15395726a1fb3926db2c): Multiple parents; merge excluded.
- [jaraco/zipp@6d1e280b3155](https://github.com/jaraco/zipp/commit/6d1e280b31551cdf62645a441b44cec4f9f34c45): News fragment only.
- [jaraco/zipp@0b072355dd6f](https://github.com/jaraco/zipp/commit/0b072355dd6fcca620cd784b0ad22badf4e273ff): Multiple parents; merge excluded.
- [jaraco/zipp@c5f40d3757c7](https://github.com/jaraco/zipp/commit/c5f40d3757c797352970884e6156ccf311bc921b): Moves none_as unchanged into _functools and adds examples; no functional edit.
- [jaraco/zipp@3a2f136348a8](https://github.com/jaraco/zipp/commit/3a2f136348a8b646dcdd8e9726304b86a304f875): Version-specific test adjustment only.
- [jaraco/zipp@604a61447110](https://github.com/jaraco/zipp/commit/604a6144711058d2d26df11175f03b79f30262d6): The PyPy adjustment has no ordinary root license blob in either tree.
- [jaraco/zipp@8c5810ed39f4](https://github.com/jaraco/zipp/commit/8c5810ed39f431598f8498499e7e8fa38a8ed455): Mypy test configuration only.
- [jaraco/zipp@04ff5549ee93](https://github.com/jaraco/zipp/commit/04ff5549ee93f907bcebb1db570ad291ae55fd29): Linter configuration only.
- [jaraco/zipp@e7956b726b1a](https://github.com/jaraco/zipp/commit/e7956b726b1a19d7eae225a3c71de714af354530): Release metadata only.
- [jaraco/zipp@ccb41118d730](https://github.com/jaraco/zipp/commit/ccb41118d730036782d809b71773b719c48a680d): Release finalization only.
- [jaraco/zipp@5b5725d143f7](https://github.com/jaraco/zipp/commit/5b5725d143f7bbcddabd91cfed3a708f24a3ed66): Multiple parents; merge excluded.
- [jaraco/zipp@c1dca821330e](https://github.com/jaraco/zipp/commit/c1dca821330e29b11d55dde216464656480c6740): Removes an unused dependency from pyproject.toml.
- [jaraco/zipp@717d770655b0](https://github.com/jaraco/zipp/commit/717d770655b041c7b5e94cb89393a62761058582): The regex compatibility edit has no ordinary root license blob in either pinned tree.
- [jaraco/zipp@d860de467a58](https://github.com/jaraco/zipp/commit/d860de467a5887a6f09e5b66e4ef51f2e9c516fa): The regex-anchor edit has no ordinary root license blob in either pinned tree.
- [jaraco/zipp@30fe7ce5b421](https://github.com/jaraco/zipp/commit/30fe7ce5b42187b7fbc25eb7072ee193bbbdf8bb): Release finalization only.
- [jaraco/zipp@fe1690b368fb](https://github.com/jaraco/zipp/commit/fe1690b368fbd5cd4097ff8648866ee5e051b44a): Removes a changelog duplicate.
- [jaraco/zipp@91bb1b6e462d](https://github.com/jaraco/zipp/commit/91bb1b6e462dd130c90ee13e7e7cc1ac4793a8c5): Multiple parents; merge excluded.
- [jaraco/zipp@f49ec3074e94](https://github.com/jaraco/zipp/commit/f49ec3074e947bd89659f765f5ec8564c9f9fe8d): News fragment only.
- [jaraco/zipp@309ecd394b10](https://github.com/jaraco/zipp/commit/309ecd394b10c1b480ddbbf483d5c819853c1e51): The filename expression edit has no ordinary root license blob in either pinned tree.
- [jaraco/zipp@60bb91de0eda](https://github.com/jaraco/zipp/commit/60bb91de0eda4f3121f23d5ade7e3830782daa22): The expression simplification has no ordinary root license blob in either pinned tree.
- [jaraco/zipp@6470c39e4b82](https://github.com/jaraco/zipp/commit/6470c39e4b82dbd1d7a69bf43ccb02500a877ad0): Extracts a test only.
- [jaraco/zipp@3503c8b2e47f](https://github.com/jaraco/zipp/commit/3503c8b2e47f28eb49aad9ddb4f5c002146404ad): The Windows-path fix has no ordinary root license blob in either pinned tree.
- [jaraco/zipp@a706776b10b0](https://github.com/jaraco/zipp/commit/a706776b10b086d19a63b49a88989b3b69df5d33): The PyPy warning-stack adjustment has no ordinary root license blob in either pinned tree.
- [jaraco/zipp@73cdd55631a6](https://github.com/jaraco/zipp/commit/73cdd55631a6afe6a67ca6e611753283a1d13474): Multiple parents; merge excluded.
- [jaraco/zipp@2c3c6b5c0db5](https://github.com/jaraco/zipp/commit/2c3c6b5c0db5301c768d9142070245aa59a00a61): News fragment only.
- [jaraco/zipp@5924138011dd](https://github.com/jaraco/zipp/commit/5924138011dd8f42bbcdab528f3cc45f255c4fa0): Changes test compatibility helpers only.
- [jaraco/zipp@e8ada34a13ea](https://github.com/jaraco/zipp/commit/e8ada34a13ea20a610d804556f97f4fbe767c547): Removes an unused test import.
- [jaraco/zipp@511a7a32ca52](https://github.com/jaraco/zipp/commit/511a7a32ca525b6fd9a67a1a7679e0722b3fa4b6): Changes tests only.
- [jaraco/zipp@c33aedcb15ba](https://github.com/jaraco/zipp/commit/c33aedcb15ba9c585c7c068e59f1909c3f0c99b3): Multiple parents; merge excluded.
- [jaraco/zipp@5a6c1532c206](https://github.com/jaraco/zipp/commit/5a6c1532c206871bc2913349d97dda06e01b9963): Build-system dependency only.
- [jaraco/zipp@1ed3d727bad5](https://github.com/jaraco/zipp/commit/1ed3d727bad51504ebd976637bd1f7c5a8dcbfb3): Multiple parents; merge excluded.
- [jaraco/zipp@b535e75e9538](https://github.com/jaraco/zipp/commit/b535e75e95389eb8a16e34b238e2483f498593c8): Build or documentation tooling only.
- [jaraco/zipp@d2b8d7750f78](https://github.com/jaraco/zipp/commit/d2b8d7750f78e870def98c4e04053af4acc86e29): Configures license injection at package build time; no functional production edit.
- [jaraco/zipp@6d49d395afa2](https://github.com/jaraco/zipp/commit/6d49d395afa2bcefd0d3346c29655efc06ec3fb7): Formatting and lint cleanup without a focal behavior.
- [jaraco/zipp@867396152fcb](https://github.com/jaraco/zipp/commit/867396152fcb99055795120750dfda53f85bb414): Tooling defaults only.
- [jaraco/zipp@4b4f18c479b8](https://github.com/jaraco/zipp/commit/4b4f18c479b8db809f5e68a329e1c654dcfba636): Multiple parents; merge excluded.
- [jaraco/zipp@9a81db3c77bc](https://github.com/jaraco/zipp/commit/9a81db3c77bc106017dcd4b0853a5a94f43ae33c): Replaces root license text with packaging metadata; no functional production edit.
- [jaraco/zipp@a82f7b923258](https://github.com/jaraco/zipp/commit/a82f7b923258b28d045a9028b89cc3157bc7afd6): Adds or reorganizes tests only.
- [jaraco/zipp@a3ef453347ab](https://github.com/jaraco/zipp/commit/a3ef453347ab05860de7a5142d1cfa849e43242e): Edits a doctest in a docstring and whitespace only.

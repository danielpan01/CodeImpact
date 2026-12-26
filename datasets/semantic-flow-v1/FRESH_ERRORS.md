# Fresh errors after the first measurement

The combined arm missed **58 affected definitions**. One pytest plugin
accounts for 38 of them. Three other projects account for **71 of the 106
unaffected picks**. All 22 recorded orders agree within each of the 18 cases.
Changing the cutoff cannot recover a definition absent from the full order.

| Population | Affected picked | Affected missed | Unaffected picked | Uncertain picked |
| --- | ---: | ---: | ---: | ---: |
| General | 27 | 6 | 60 | 6 |
| Enriched | 67 | 52 | 46 | 0 |
| Whole head | 94 | 58 | 106 | 6 |

These are post-measurement agent diagnoses against the [first results](fresh-first.json)
and [frozen draft labels](screen/annotations.json). Independent human review
is pending. All three direct edits were picked. The misses and unaffected
picks are identical in the unchanged pool. Counts use one definition per
case and the [source review's assumptions](screen/TRACE.md). No target ran.

## Where the paths stop

The first gap below is the earliest link on the reviewed source route missing
from the saved graph. Of 58 missed definitions, 50 have only a module edge.
The other eight have calls to `tests_only` (5), `main` (2) or `HUtils` (1).
None has a fixture edge. The numbers beside IDs are head start lines,
including decorators. Each ID occurs once in the inventory.

### Nested pytest runs account for 38 enriched misses

In [sem_collection](screen/sem_collection.json), pytest loads the plugin via
`setup.py` lines 32–33. With `--json-report`, `pytest_jsonreport/plugin.py`
lines 393–402 choose and register `JSONReport` on the controller. The changed
initializer sets the deselection count at 123, before collection can fail.
Session finish passes summary data at head 232, formerly 217–218. A case
label can follow from construction alone. Worker processes take a separate
branch.

**Eight direct nested runs.** The graph lacks the link from a test directory's
`runpytest` call to plugin configuration. Five use `misc_testdir` from
`tests/conftest.py` lines 86–89. The others use `testdir` directly. Even
`--json-report-file=NONE` at 34 enables reporting.

```text
 23 tests/test_jsonreport.py::test_create_report
 28 tests/test_jsonreport.py::test_create_report_file_from_arg
 33 tests/test_jsonreport.py::test_create_no_report
 38 tests/test_jsonreport.py::test_terminal_summary
433 tests/test_jsonreport.py::test_process_report
446 tests/test_jsonreport.py::test_indent
593 tests/test_jsonreport.py::test_bug_41
599 tests/test_jsonreport.py::test_bug_69
```

**Twenty-five calls through a returned fixture function.** The first gap
is binding `make_json` to the closure returned at `tests/conftest.py` lines
113–122. Its default arguments enable reporting, and callers also pass
explicit options. The zero-worker row skips at 616–617 in `test_bug_75`.
The one- and four-worker rows reach the nested run.

```text
 62 tests/test_jsonreport.py::test_report_keys
 78 tests/test_jsonreport.py::test_report_collectors
103 tests/test_jsonreport.py::test_report_failed_collector
124 tests/test_jsonreport.py::test_report_failed_collector2
153 tests/test_jsonreport.py::test_report_summary
208 tests/test_jsonreport.py::test_report_traceback_styles
242 tests/test_jsonreport.py::test_no_traceback
248 tests/test_jsonreport.py::test_pytest_no_traceback
254 tests/test_jsonreport.py::test_no_streams
261 tests/test_jsonreport.py::test_summary_only
281 tests/test_jsonreport.py::test_record_property
305 tests/test_jsonreport.py::test_json_metadata
359 tests/test_jsonreport.py::test_environment_via_metadata_plugin
365 tests/test_jsonreport.py::test_modifyreport_hook
379 tests/test_jsonreport.py::test_runtest_stage_hook
394 tests/test_jsonreport.py::test_runtest_metadata_hook
411 tests/test_jsonreport.py::test_warnings
455 tests/test_jsonreport.py::test_logging
485 tests/test_jsonreport.py::test_no_logs
501 tests/test_jsonreport.py::test_no_keywords
509 tests/test_jsonreport.py::test_no_collectors
519 tests/test_jsonreport.py::test_no_warnings
546 tests/test_jsonreport.py::test_xdist
554 tests/test_jsonreport.py::test_bug_31
614 tests/test_jsonreport.py::test_bug_75
```

**Five indirect fixture consumers.** The missing request is for `tests`.
It receives `json_data`, which calls `make_json()` during setup at
`tests/conftest.py` lines 92–99. A call to `tests_only` merely filters
the resulting report.

```text
136 tests/test_jsonreport.py::test_report_item_keys
142 tests/test_jsonreport.py::test_report_outcomes
166 tests/test_jsonreport.py::test_report_longrepr
170 tests/test_jsonreport.py::test_report_crash_and_traceback
269 tests/test_jsonreport.py::test_report_streams
```

The three picks in this case are the directly edited test and two explicit
`JSONReport()` callers at 534 and 589. A blanket plugin dependency would
also catch three runs without reporting at 11, 19 and 354.

### Other enriched misses

**[sem_merchant](screen/sem_merchant.json) · 4 fixture constructions.**
The graph misses the local `robokassa` fixture request at lines 8–16.
`Robokassa` inherits the initializer in `robokassa/client.py` at 30–48
and 87. Lines 64–69 construct `OperationStateChecker`, reaching the
namespace assignment in `robokassa/merchant.py` at 18 before the test
uses a link generator or checks a signature.

```text
19 tests/test_robokassa.py::test_generate_open_payment_link
33 tests/test_robokassa.py::test_generate_subscription_link
40 tests/test_robokassa.py::test_is_redirect_valid
47 tests/test_robokassa.py::test_is_result_notification_valid
```

**[sem_parser](screen/sem_parser.json) · 4 relation queries.**
The fixture-to-receiver binding is missing. `tests/conftest.py` lines
132–133, 171–178 and 182–187 provide a joined query, a subclass delegating
through `super()`, or a custom selection. Nonempty predicates reach
`fastapi_sa_orm_filter/main.py` lines 90–95 and the edited inner loop in
`sa_expression_builder.py` at 28–41. For the failure case, the row at 42
enters that loop before the unknown relation is rejected. The malformed
row at 35 does not establish that path.

```text
 6 tests/test_join_filter.py::test_relation_search
19 tests/test_join_filter.py::test_pass_custom_select_into_init
31 tests/test_join_filter.py::test_fail_relation_filter
63 tests/test_join_filter.py::test_reverse_relation
```

**[sem_schema](screen/sem_schema.json) · 4 unittest setup calls.**
None of the methods has an edge to `TestOpenAPI.setUp` at 70–106.
Setup reads `tests/endpoint.md` and constructs `Specification`.
`pyopenapi/utility.py` lines 26–27 call `generate` on the fresh generator.
It supplies the schemas dictionary at `pyopenapi/generator.py` base 639,
head 659, before the output-specific checks.

```text
108 tests/test_openapi.py::TestOpenAPI.test_json
121 tests/test_openapi.py::TestOpenAPI.test_yaml
140 tests/test_openapi.py::TestOpenAPI.test_html
157 tests/test_openapi.py::TestOpenAPI.test_python
```

**[sem_cron](screen/sem_cron.json) · 2 file-driven calls.**
The graph reaches `main` and `check_file` but lacks the call to
`checker.check_line` at `checkcrontab/main.py` line 91. The checker import
has fallbacks at 18–33. Both patched argument lists select system mode at
196. The captured `examples/system_valid.txt` line 12 and
`examples/system_incorrect.txt` line 37 contain complete `root` rows.
`checkcrontab/checker.py` calls `check_user` at 362 before minute validation
at 373, even for the invalid minute 60.

```text
360 test_main.py::test_system_valid_file_returns_zero
389 test_main.py::test_system_incorrect_file_returns_non_zero
```

### General misses

**[sem_head](screen/sem_head.json) · 4 setup aliases.**
`setUp` saves the re-exported function `pampy.match_iterable` on `self.mi`
at 10–12. The graph misses setup and the later calls through that field.
All four patterns reach the `HEAD` identity guard at `pampy/pampy.py`
117 and the edited position comparison at 118. Only a misplaced sentinel
needs to raise.

```text
42 tests/test_iterable.py::IterableTests.test_match_iterable_basic_HEAD
46 tests/test_iterable.py::IterableTests.test_match_iterable_HEAD
59 tests/test_iterable.py::IterableTests.test_match_iterable_HEAD_TAIL
64 tests/test_iterable.py::IterableTests.test_match_iterable_HEAD_should_be_in_first_position
```

**[sem_keys](screen/sem_keys.json) · 1 inherited assertion.**
`tests/test_unittest.py::FuncTestCaseAPITests.test_assert_same` (31)
has a call to `HUtils` but lacks the inherited `self.assert_same` call.
Lines 11–15 supply `TestCaseMixin`. The keyword at 53 yields `_key`,
so converting `key` to an integer raises `ValueError` and reaches the
changed attribute lookup at `hutils/unittest.py` lines 272–279.

**[sem_expand](screen/sem_expand.json) · 1 interactive prompt.**
`tests/test_example_expand.py::test_with_expand` (26) lacks the link to
the generated `example_app` fixture at 8. `tests/helpers.py` lines 245–254
yield the spawned terminal. The example selects `expand` via
`PyInquirer/prompt.py` line 71. Under the reviewed event-delivery
assumption, the second write at 31 sends `h` to the eager help binding in
`PyInquirer/prompts/expand.py` lines 167–170.

## Three projects account for 67.0% of unaffected picks

All 71 witnesses are conservative. Seventy follow module and import edges
throughout. One starts with a call to `SafariBookmarks.load` and ends at
its module. These clusters account for 54/60 general and 17/46 enriched
false positives under the frozen judgments.

| Case | Unaffected / picked | Share of all 106 | What the evidence misses |
| --- | ---: | ---: | --- |
| [sem_head](screen/sem_head.json) | 32/33 | 30.2% | The package re-exports several matchers. The 16 basic, 8 dictionary and 7 elaborate picks labeled unaffected lack a reviewed `HEAD` pattern. One iterable pick merits review below. The affected `test_match_mylen` at rank 7 uses `[HEAD, TAIL]` at `tests/test_basic.py` line 61. |
| [sem_bookmarks](screen/sem_bookmarks.json) | 22/39 | 20.8% | Twelve scalar, property, hash or length checks, six CLI paths, three serialization or file-mode checks and one immovable-item rejection bypass wrapper equality. In `src/safaribookmarks/safaribookmarks.py`, hashing uses the node at 33–34 and append rejects at 150–151 before membership at 152. Membership compares wrappers at 43–50. Six uncertain CLI picks are separate. |
| [sem_binary](screen/sem_binary.json) | 17/20 | 16.0% | Ten API and seven feature tests allocate readers without an annotated bytes field. `bytechomp/reader.py` line 55 builds a descriptor, but `bytechomp/data_descriptor.py` lines 78–86 require the bytes type. The affected reader at rank 14 supplies `Annotated[bytes, 8]` at `tests/reader/test_reader_features.py` lines 139–144. |

**Label to review.** In both revisions,
`tests/test_iterable.py::IterableTests.test_match_iterable_with_tuples`
at 78–92 replaces `self.mi` with a tuple adapter, enumerates other
`test_` methods and invokes them through `getattr`. That list appears
to include the four missed `HEAD` callers. The frozen unaffected rationale
mentions only patterns lacking the sentinel. Treat this as an open question
for independent adjudication. The counts above preserve the recorded label.

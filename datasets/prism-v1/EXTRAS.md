# Prism v1 · Extra selections on the fresh panel

The [first observation](fresh-first.json) selected **38 unchanged definitions
judged unaffected** in 11 projects. Of those, 17 have resolved calls and 21
have conservative paths. Eleven conservative paths end in the test's
own changed module. The other ten end in a production module. Seven more
selected definitions have uncertain labels and consume budget outside the
classified counts.

| Group | Resolved extras | Conservative extras | Resolved uncertain | Conservative uncertain |
| --- | ---: | ---: | ---: | ---: |
| General | 7 | 9 | 1 | 0 |
| Mechanism-enriched | 10 | 12 | 2 | 4 |

An extra leads the unchanged queue in six projects. The first draft
affected selection ranks second in 068, 166 and 277, and fifth in 257.
In 310 and 320 every selection is an extra.

This is a post-observation diagnosis of the uncapped `combined` arm using
[draft A](screen/annotations.json). All 45 IDs were also in both Horizon
orders. The test text matches across the cited spans. For each ID the stored
`reference.reference.reference.witnesses` path follows the corresponding
`edges` from caller to dependency with evidence on both sides. **R** means a
resolved call to the stated function or class. **C** means a conservative
module or import path, even when an earlier hop is a call. Neither establishes
execution of an edited operation. Ranks are one-based **whole head / unchanged**
within the project. Test lines and operation lines use **base → head**, with a
single range for identical positions. Project links open the frozen source pair.

## Guards and defaults · 4 extras

| Case | Rank | ID | Test lines | Path | Source finding |
| --- | ---: | --- | --- | --- | --- |
| 008 | 12 / 11 | `tests/test_setctime.py::test_timestamp_exceeds_lower_bound` | 45–50 → 54–59 | R | Conversion gives zero. |
| 008 | 13 / 12 | `tests/test_setctime.py::test_timestamp_exceeds_upper_bound` | 61–66 → 70–75 | R | The float rounds to the excluded upper bound. |
| 071 | 8 / 7 | `test/test_pytest.py::TestBasicSearching.test_raise_error_on_short_search` | 88–90 | C | The title slice supplies only two characters. |
| 277 | 1 / 1 | `tests/test_jsoncli.py::test_set_value` | 39–53 | R | Four assignments omit the type argument. |

* [008 Delgan/win32-setctime](screen/prism_008.json) — Both calls resolve
  to `win32_setctime.py::setctime`. On supported Windows, the guard at 49–52 rejects
  both boundaries before the revised file-open flags at 58. Closing these
  paths requires the conversion semantics, platform initialization and the
  added directory test at head 22–27 to be accounted for together.
* [071 harrison-broadbent/libgen-api](screen/prism_071.json) — The test
  module imports `libgen_api/libgen_search.py`, which imports
  `libgen_api/search_request.py`. The shared receiver at test lines 2–7
  calls `search_title` at 9–11 in the first provider. The second provider's
  constructor raises at 34–39 before the URL changes at 49–55. The import
  chain alone cannot isolate that receiver or the separate test edit at 83.
* [277 amhsirak/jsonwiz](screen/prism_277.json) — In `jsoncli/__init__.py`,
  `set_value` passes the default `None` at 19 and 42–44 to
  `convert_to_data_type`. The guard at 88 skips the Boolean conversion
  at 89 → 89–96. Removing the path would require binding every call through
  the container updates. A typed sibling takes the same call path.

## Dispatch inside a changed class or function · 15 extras

| Case | Rank | ID | Test lines | Path | Source finding |
| --- | ---: | --- | --- | --- | --- |
| 166 | 1 / 1 | `tests/test_main.py::TestRpn.test_repr` | 12–15 | R | Constructs and renders without solving. |
| 166 | 3 / 3 | `tests/test_main.py::TestRpn.test_rpn_const_pi` | 44–46 | R | Single constant skips the operator loop. |
| 166 | 4 / 4 | `tests/test_main.py::TestRpn.test_rpn_func1` | 23–26 | R | Addition, multiplication and sine. |
| 166 | 7 / 7 | `tests/test_main.py::TestRpn.test_rpn_simple1` | 17–18 | R | Addition. |
| 166 | 8 / 8 | `tests/test_main.py::TestRpn.test_rpn_simple2` | 20–21 | R | Addition and multiplication. |
| 166 | 9 / 9 | `tests/test_main.py::TestRpn.test_rpn_solve_str` | 48–49 | C | Class method delegates a cosine expression. |
| 257 | 1 / 1 | `tests/test_ABC_Parameter.py::test_abc_parameter` | 17–40 → 16–39 | R | Explicit key protocol and direct calls on simple key parts. |
| 257 | 2 / 2 | `tests/test_binfootprint.py::test_atom` | 23–46 | R | Scalars, special values and byte strings. |
| 257 | 3 / 3 | `tests/test_binfootprint.py::test_complex` | 146–151 | R | Dedicated complex tag. |
| 257 | 4 / 4 | `tests/test_binfootprint.py::test_dict` | 154–160 | R | Scalar keys and values. |
| 257 | 6 / 6 | `tests/test_binfootprint.py::test_list` | 87–104 | R | Numbers, a tuple and a numeric array. |
| 257 | 7 / 7 | `tests/test_binfootprint.py::test_named_tuple` | 131–143 | R | Named fields with scalar values. |
| 257 | 8 / 8 | `tests/test_binfootprint.py::test_nparray` | 68–84 | R | Numeric arrays alone and inside a tuple. |
| 257 | 9 / 9 | `tests/test_binfootprint.py::test_tuple` | 49–65 | R | Nested tuples of simple values. |
| 257 | 11 / 11 | `tests/test_binfootprint.py::test_version_tag` | 14–20 | R | Integer encoding only. |

* [166 zhangt58/pyrpn](screen/prism_166.json) — Five witnesses end at
  `pyrpn/rpn.py::Rpn`. The sixth goes through `Rpn.solve_rpn` to that
  module. Construction at 32–39 stores bound methods, including division
  and square root (56–59 → 56–61 and 73–75 → 75–79). These examples
  invoke neither edited body. The changed exception tuple at 109 → 113
  is consulted only on a dispatch error. A safe exclusion would need to
  check the stack, every lookup and exceptional exit for those tokens.
* [257 richard-hartmann/binfootprint](screen/prism_257.json) — In
  `binfootprint/binfootprint.py` the first witness ends directly at
  `_dump`. The other eight go through `dump` at 490–494. The new partial
  and state checks at 444–449 and reordered decode tags at 480–483 follow
  the earlier returns at 418–443 and 452–479. The explicit key at
  `binfootprint/util.py` 52–65 also has an earlier branch. Each recursive
  value and decoded tag matters (167–245, 283–311, 352–382). An outer
  container type cannot rule out a changed nested value or a second call.

## Separate operations sharing a module · 14 extras

| Case | Rank | ID | Test lines | Path | Source finding |
| --- | ---: | --- | --- | --- | --- |
| 165 | 4 / 3 | `utlz/tests/test_utlz.py::test_flat_list` | 54–55 → 55–56 | C | Flattens lists. |
| 165 | 5 / 4 | `utlz/tests/test_utlz.py::test_flo` | 9–20 → 10–21 | C | Formats caller locals. |
| 165 | 6 / 5 | `utlz/tests/test_utlz.py::test_func_has_arg` | 72–86 → 73–87 | C | Inspects argument names. |
| 165 | 7 / 6 | `utlz/tests/test_utlz.py::test_load_json` | 23–27 → 24–28 | C | Reads JSON data. |
| 165 | 8 / 7 | `utlz/tests/test_utlz.py::test_text_with_newlines` | 58–69 → 59–70 | C | Wraps a string. |
| 165 | 9 / 8 | `utlz/tests/test_utlz.py::test_write_json` | 30–51 → 31–52 | C | Writes and reads a temporary file. |
| 306 | 4 / 3 | `tests/test_nvelope.py::test_asdict_fix` | 309–327 → 310–328 | C | Serializes nested objects. |
| 306 | 5 / 4 | `tests/test_nvelope.py::test_datetime_iso_conv` | 303–306 → 304–307 | C | Parses and formats a primitive timestamp. |
| 306 | 6 / 5 | `tests/test_nvelope.py::test_mapping_conv` | 330–346 → 331–347 | C | Serializes a mapping. |
| 306 | 9 / 8 | `tests/test_nvelope.py::test_obj_to_json` | 170–201 → 171–202 | C | Constructs an object and serializes it. |
| 310 | 1 / 1 | `tests/test_requirements.py::test_Req_markereval` | 61–76 | C | Evaluates parsed markers. |
| 310 | 2 / 2 | `tests/test_requirements.py::test_Req_parse` | 6–58 | C | Parses requirements. |
| 310 | 3 / 3 | `tests/test_requirements.py::test_parseVersion` | 79–101 | C | Normalizes versions. |
| 310 | 4 / 4 | `tests/test_requirements.py::test_parseVersionInvalid` | 104–107 | C | Checks rejection of invalid versions. |

* [165 theno/utlz](screen/prism_165.json) — All six paths stop at the
  changed test module. The helpers in `utlz/__init__.py` at 15–24 and
  411–449 bypass the lazy property cache key at 493, hook updates at
  468–484 and tuple cleanup at 535 → 535–536. The new test import at
  head 1, introspection and file access need separate checks before
  excluding effects beyond the property read.
* [306 monomonedula/nvelope](screen/prism_306.json) — All four paths stop
  at the changed test module. In `nvelope/nvelope.py`, the `from_json`
  loops at 109–120 and 174–188 switch from annotations to dataclass fields.
  Serialization uses 94–103 and 159–168. The datetime converter at 253–259
  has its own parser. Exclusion needs to distinguish those receivers and
  account for the added import at test line 20 and inheritance example
  at head 350–375.
* [310 nicfit/Parcyl](screen/prism_310.json) — The paths pass through
  `Requirement.parse` (319–338 → 318–337) or `parseVersion` (565–586 →
  564–585) to the `parcyl.py` module. Neither parser calls `Setup.__call__`,
  whose classifier guard and append changed at 186–197 → 186–196.
  The distinct launcher in `tests/conftest.py` 9–22, 37–56 needs a fixture
  request and process start. These four tests request no such fixture.
  Closing shared initialization and external parser effects would still
  be necessary. These four extras exhaust the selected queue.

## Registration and decorated calls · 5 extras

| Case | Rank | ID | Test lines | Path | Source finding |
| --- | ---: | --- | --- | --- | --- |
| 068 | 2 / 1 | `tests/test_metadata_parsing.py::test_meta_is_acceccable_before_parsing` | 150–153 → 180–183 | C | Reads the initial metadata before conversion. |
| 299 | 2 / 2 | `test/test_dryable.py::test_decorator_leaves_docstring_intact_issue_2` | 47–49 | C | Reads method metadata without calling it. |
| 299 | 4 / 4 | `test/test_dryable.py::test_nonDryRun` | 33–38 | C | Explicitly switches off dry mode. |
| 320 | 1 / 1 | `tests/test_warmer.py::TestWarmerFanOut.test_event_key_renaming` | 91–102 | C | The extra keyword leaves the actual flag unchanged. |
| 320 | 2 / 2 | `tests/test_warmer.py::TestWarmerFanOut.test_logging_current_state` | 104–120 | C | Two empty events exercise logging and metrics. |

* [068 sivakov512/python-markdown-full-yaml-metadata](screen/prism_068.json)
  — The path stops at the changed test module. In `full_yaml_metadata.py`,
  20–27 initializes metadata and registers a preprocessor. Its `run`
  at 41–46 would check trailing spaces at 52–53 and 57. The draft assumes
  ordinary Markdown activation. A cut also needs the framework's callback
  timing and the new parameter registration at head test line 150.
* [299 haarcuba/dryable](screen/prism_299.json) — Both paths follow the
  test module's import of `dryable/__init__.py`. The fixture returns a
  decorated receiver (test 4–11, 21–23). Only the dry branch at 24 retains
  the newly formatted message at 31–32. The normal branch calls the original
  method at 35. Closing the paths requires tracking shared mode writes
  at 14–19 and separating method inspection from wrapper invocation.
* [320 robhowley/lambda-warmer-py](screen/prism_320.json) — The first
  test imports `lambdawarmer/__init__.py` locally at 92. The second reaches
  it through the test module's import at 3. At provider lines 20–26,
  `warmer=` enters extra keywords and leaves `flag` at its default.
  Neither event supplies that key. Lines 32–51 thus bypass fan-out and the
  changed invocation at 108–112 → 110–114. Establishing isolation requires
  the decorator's captured arguments, shared state, setup and fake clients
  (test 8–45). These are the only two selections in this project.

## Seven selected uncertainties

| Case | Rank | ID | Test lines | Path | Unresolved step |
| --- | ---: | --- | --- | --- | --- |
| 008 | 8 / 7 | `tests/test_setctime.py::test_fix_file_tunneling` | 137–147 → 146–156 | R | The timestamp equality assertion precedes the call. |
| 270 | 2 / 2 | `tests/test_readability.py::test_flesch_kincaid_grade` | 30–34 | R | Grade calculation needs a file and successful sentence tokenization. |
| 270 | 3 / 3 | `tests/test_readability.py::test_flesch_reading_ease` | 23–27 | R | The same prerequisites apply to reading ease. |
| 278 | 5 / 2 | `tests/test_redis_cache.py::TestRedisCache.test_cache_hit.test_function` | 117–119 | C | Outer method calls the wrapper at 122. |
| 278 | 7 / 4 | `tests/test_redis_cache.py::TestRedisCache.test_cache_miss.test_function` | 27–29 | C | Outer call at 33. |
| 278 | 9 / 6 | `tests/test_redis_cache.py::TestRedisCache.test_cache_miss_expiration.test_function` | 90–92 | C | Outer call at 95. |
| 278 | 11 / 8 | `tests/test_redis_cache.py::TestRedisCache.test_cache_miss_kwargs.test_function` | 55–57 | C | Outer call at 64. |

* [008 Delgan/win32-setctime](screen/prism_008.json) — Deleting and
  recreating the file must preserve its creation time at 145 → 154 before
  the resolved `setctime` call can reach the flags at `win32_setctime.py` 58.
* [270 temmyzeus/text_explore](screen/prism_270.json) — Each path runs
  through its namesake in `text_explore/readability.py` (69–78 and 29–38)
  to `text_explore/counts.py::count_syllables`. The test fixture at 12–20
  enumerates external files. Sentence tokenization at `counts.py` 177
  precedes summation. Neither a successful tokenizer run nor a word long
  enough for the changed loop at 150–151 → 153–154 is established.
* [278 alexk307/cache_deco](screen/prism_278.json) — The four nested IDs
  have paths to the changed test module. In `redis_cache/redis_cache.py`,
  wrapper signature generation at 17 → 18–28 precedes lookup on both hits
  and misses. The outer test invokes that wrapper. Independent collection
  of each local definition remains unestablished.

## Interpretation and disagreements

The [withdrawal contract](CONTRACTS.md#observations-and-withdrawal) requires
verified runner inputs and closure of startup, collection, observations and
competing routes in both revisions. Among the 38 extras, `unsupported`
records a structural change for two in 008, a binding obstacle for one in
068 and an unsupported provider or companion edit shape for 27. The eight
in 306 and 310 lack a per-ID diagnostic. Silence gives no proof of safety.
No selection was removed or rerated in this review.

[Draft B](screen/second.json) and the [adjudication](screen/adjudication.json)
change only three **unselected** affected judgments to uncertain. In
[072](screen/prism_072.json), `tests/test.py::TestTool.test_return_type_required_exception`
(103–111) depends on native parsing at `python/llm_tool/tool.py` 60–61 → 62–63.
In [257](screen/prism_257.json), `tests/test_shelve_cache.py::test_shelve_cache`
(34–61) and `tests/test_shelve_cache.py::test_cache_integral` (78–95) depend
on opening a shelf at module lines 25–31 after directory creation at
`binfootprint/util.py` 146–154 → 148–156. The backend is unresolved.
The eighth primary uncertainty, [159](screen/prism_159.json)
`tests/test_benchmark.py::Testl3wtransformerBenchmark.test_benchmark` (9–26),
was also unselected. These are source judgments pending human review.
No upstream code ran and no test outcome was measured.

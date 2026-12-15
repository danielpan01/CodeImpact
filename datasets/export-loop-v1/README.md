# Guarded export membership in a test method

**The controlled reader moves from 55th to ninth.** At ten slots,
draft precision rises from 0/10 to 1/10 and recall from 0/1 to 1/1.
The named-import bypass still ranks first. All 17 leading tests tie
at score 50 and eight stable IDs sort ahead of the reader.

Run `make evaluate-export-loop` offline. The gate replays both original
engines, verifies their [first measurement](../trendspyg-membership-v1/first-result.json),
checks the [engine transition](../../benchmarks/export-loop-v1-preservation.json)
and compares the active report with [successor.json](successor.json).
Use `.venv/bin/python -m scripts.evaluate_export_loop --reverse` to
reverse the file order in both snapshots.

## Scope

The [controlled pair](../trendspyg-membership-v1/README.md) holds the
release's 37 supported files fixed except for four entries in the root
export list. The upstream release added the reader together with those
entries. The scored pair uses the head tests on both sides and now
serves as regression data. Unchanged and complete-head rankings coincide.
The [frozen source drafts](../trendspyg-membership-v1/labels.json)
cover all 359 definitions, one affected, 358 unaffected and zero uncertain.
Independent review is pending. No upstream code ran.

## Source trace in each revision

1. [The client](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/tests/test_monitor.py#L7-L20)
   binds the package once at line 12. The named imports below it bind
   distinct names. The [class at 215](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/tests/test_monitor.py#L215-L226)
   has no base, decorators or setup. Its line 223 method takes only
   `self`. Its entire body is the tuple loop. Neither the module nor
   the method rebinds the package or builtin `hasattr`. The three
   ordinary fixtures in `tests/conftest.py:9–39` are unrequested.
   The setup methods at `tests/test_monitor.py:104–105` and
   `tests/test_rss_mocked.py:394–396` belong to other classes.
2. [Package initialization](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/trendspyg/__init__.py#L19-L109)
   imports the four functions explicitly from `.monitor` before creating
   the final list. The monitor imports the RSS function and the
   `TrendChange` type at 33–34. These transitive imports precede the
   list assignment too. The regular expressions at `normalize.py:59`
   and `utils.py:19` and the cache at `utils.py:163` initialize separate
   objects. No initializer receives the root list. The CLI import at
   test lines 229–236 and the peer registrations leave it intact.
   The submodule declaration at `types.py:218` is a different list.
3. Line 224 supplies four exact strings. The ordinary binding of each
   reached attribute establishes line 225's guard. Line 226 then checks
   membership in an exact list of literal strings. A failed membership
   assertion ends the loop. The read that fails still counts.

| Loop input | Root binding | Function in `trendspyg/monitor.py` | Base expression | Head expression |
| --- | ---: | ---: | --- | --- |
| `watch_google_trends_rss` | 40 | 201–269 | False, stop | True |
| `diff_trends` | 37 | 59–138 | Unreached | True |
| `filter_changes` | 38 | 141–181 | Unreached | True |
| `post_webhook` | 39 | 184–198 | Unreached | True |

The three unreached names would also be absent if queried individually.
This trace assumes successful imports, enabled assertions, ordinary
pytest behavior and isolated tests without external patching. No runtime
failure or pass was measured.

The resolver checks passive packages and simple clients structurally,
including a renamed three-file example. For the larger package it
also checks two audited AST fingerprints. One covers the package
initialization context with the independently checked final assignment
removed. The other covers the class and collection context with the
independently checked reader replaced by a placeholder. They bound the
surrounding effects of transitive imports and peer code. Any unrecognized
effects leave the fallback intact. The analyzer cannot verify installed
third-party implementations.

## Evidence and rankings

The reader's previous score-40 path starts at the method, follows a
`module` edge to `tests/test_monitor.py::<module>` and then an `import` at
line 12 to `trendspyg/__init__.py::<module>`. Both edges remain. The
new one-hop `module` edge starts at line 226 in each revision and cites
the assignment at 73. The target covers lines 1–105 before and 1–109
after. Its text records one reached input before and four after. It is
a conservative data dependency. No call to an exported function is
inferred. The named-import control still has its score-50 `import` edge
at line 18 in both revisions.

All 1,071 prior edges survive and one edge is added. All other 159
recommendations retain the same typed paths and scores. The table gives
the exact rankings through ten picks. Each budget takes the first K rows
in its rank column.

| Before | After | Test ID |
| ---: | ---: | --- |
| 1 | 1 | `tests/test_async_mocked.py::TestAsyncImportError.test_async_function_exists` |
| 2 | 2 | `tests/test_async_mocked.py::TestAsyncImportError.test_batch_async_function_exists` |
| 3 | 3 | `tests/test_async_mocked.py::TestAsyncValidation.test_async_invalid_geo_raises_error` |
| 4 | 4 | `tests/test_async_mocked.py::TestAsyncValidation.test_async_invalid_output_format_raises_error` |
| 5 | 5 | `tests/test_async_mocked.py::TestBatchValidation.test_batch_async_function_signature` |
| 6 | 6 | `tests/test_async_mocked.py::TestBatchValidation.test_batch_function_signature` |
| 7 | 7 | `tests/test_explore.py::TestExploreApi.test_function_exported` |
| 8 | 8 | `tests/test_explore.py::TestInterestOverTimeApi.test_function_exported` |
| 55 | 9 | `tests/test_monitor.py::TestExports.test_package_level_exports` |
| 9 | 10 | `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_cache_bypass` |
| 10 | 11 | `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_rss_caching` |

| K | Precision before → after | Recall before → after | Affected misses before → after | Displaced |
| ---: | --- | --- | --- | --- |
| 1 | 0/1 → 0/1 | 0/1 → 0/1 | reader → reader | None |
| 3 | 0/3 → 0/3 | 0/1 → 0/1 | reader → reader | None |
| 5 | 0/5 → 0/5 | 0/1 → 0/1 | reader → reader | None |
| 10 | 0/10 → 1/10 | 0/1 → 1/1 | reader → none | `test_async_rss_caching` |

There are no uncertain picks or unused slots at any budget. Uncapped,
both select 160/359 with 1 TP, 159 FP, 0 FN and 199 TN. Draft precision
remains 1/160 (0.625%) and recall remains 1/1. The [original IDs](../trendspyg-membership-v1/first-result.json)
still identify every false positive. A direct data edge and an incidental
one-hop import receive the same conservative score here. The tie remains
a limitation at small budgets.

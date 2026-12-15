# Controlled Trendspyg export membership

**Both frozen engines ranked the only draft-affected test 55th.** The
first pick imports a function by name and bypasses the changed list.
Every pick through ten slots is a draft false positive. The engines
retain the reader through module fallback when there is no budget cap.

This is a controlled benchmark. In the [actual release](https://github.com/flack0x/trendspyg/commit/a02aef6c9c49448753c150deaf5401f6491f6d20)
the reader arrived with the exports. The [fresh history search](../export-reader-history-v1/README.md)
still has no measured case with a changed answer and a common reader.

## Replay

Run `make evaluate-trendspyg-membership` offline. The gate checks the
[premeasurement freeze](freeze.json), reconstructs the controlled pair,
runs both engines and compares the complete result with
[first-result.json](first-result.json) before writing
`reports/trendspyg-membership-v1.json`. To reverse both file orders use
`.venv/bin/python -m scripts.evaluate_trendspyg_membership --reverse`.
Neither route runs or imports upstream code.

## Source and projection

[Original captures](case.json) include both raw commit objects, recursive
tree inventories, supported Python files, per-file SHA-256 digests,
packaging metadata and license records for [flack0x/trendspyg](https://github.com/flack0x/trendspyg).
The replay verifies the first-parent relationship, Git object hashes,
complete file inventories, source bytes and [MIT license](LICENSE)
(copyright 2025 AM) in both revisions.

| Original revision | Supported files | UTF-8 bytes | Discovered tests |
| --- | ---: | ---: | ---: |
| [First parent](https://github.com/flack0x/trendspyg/tree/f28354769f3e15c13b896bb4d69847e9f0bebacf) `f28354769f3e15c13b896bb4d69847e9f0bebacf` | 34 | 286,861 | 308 |
| [Release](https://github.com/flack0x/trendspyg/tree/a02aef6c9c49448753c150deaf5401f6491f6d20) `a02aef6c9c49448753c150deaf5401f6491f6d20` | 37 | 324,839 | 359 |

The first parent has no `tests/test_monitor.py`. Both scored snapshots
use **all 37 release files**. The [projection](projection.json) stores
the controlled base initializer and both source hash maps. The gate
checks that deleting exactly [lines 85–88](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/trendspyg/__init__.py#L85-L88)
from the head yields the base byte for byte. These four lines include
their inline comments and newlines (289 bytes). The list at line 73
grows from 25 to 29 strings. Every import, implementation, test and
other supported file stays identical. The controlled comparison is
production-only and its unchanged-test and complete-head rankings coincide.

## Source review before measurement

The [protocol](PROTOCOL.md) and [drafts](labels.json) cover all 359
definitions in both controlled revisions under `test-files-v3`. One
is affected, 358 are unaffected, zero are uncertain and zero are
unreviewed. No test-shaped definition fell outside discovery and no
file failed parsing. Independent review is pending. Labels concern
dependency on the root list under the protocol's assumptions. External
services and optional dependencies can affect execution. No upstream
runtime outcome was measured.

The [reader](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/tests/test_monitor.py#L223-L226)
is `tests/test_monitor.py::TestExports.test_package_level_exports`.
Line 12 imports the package. Line 224 iterates a literal tuple. Line 225
asserts `hasattr(trendspyg, name)` before line 226 asserts
`name in trendspyg.__all__`. The [explicit monitor imports](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/trendspyg/__init__.py#L35-L41)
bind all four attributes on both sides. The following values assume a
successful package import and enabled assertions.

| Name in loop order | Import line | Definition in `trendspyg/monitor.py` | Attribute if reached, both | Membership assertion if reached, base → head | Reached in base |
| --- | ---: | ---: | --- | --- | --- |
| `watch_google_trends_rss` | 40 | 201–269 | True | False → True | Yes |
| `diff_trends` | 37 | 59–138 | True | False → True | No |
| `filter_changes` | 38 | 141–181 | True | False → True | No |
| `post_webhook` | 39 | 184–198 | True | False → True | No |

The predicate is the entire assertion expression. In the controlled
base the first false assertion would stop the loop. The last three
base answers describe individual queries only. The head would reach all
four. There is one affected test definition.

The [bypass](https://github.com/flack0x/trendspyg/blob/a02aef6c9c49448753c150deaf5401f6491f6d20/tests/test_async_mocked.py#L16-L20)
at rank 1 explicitly imports `download_google_trends_rss_async` on line
18. The root binds that function at line 45 from
`trendspyg/rss_downloader.py:558–752`. Line 20's callability check would
be true in both. A named import looks up the attribute without consulting
the list. The source audit found no wildcard imports or additional reads
of the root list through tests, setup or package code. The separate
declaration in `trendspyg/types.py` belongs to that submodule.

## Rankings and evidence

The predecessor `cfb6880c58ac5ee6c0dc432c5e7b07a97850570b` and membership
engine `7850aa50a00ae57cb748a199fbc2fa442feea5bc` ran with identical
settings. The freeze pins 55 and 56 source files respectively. The gate
validates each engine's typed paths against both revisions and shares the
stored result only after equality checks. The stable application report
hash, excluding only `stats.elapsed_ms`, is
`aff775b3fb29c85c4140428d8aa00d13f51a131c55449714e6febd4f4b3b132e`.

Each budget takes the first K rows below in both engines. All ten are
one-hop conservative `import` witnesses with score 50. Ties use ascending
stable test ID. The import line applies to both revisions.

| Rank | Exact test ID | Import line |
| ---: | --- | ---: |
| 1 | `tests/test_async_mocked.py::TestAsyncImportError.test_async_function_exists` | 18 |
| 2 | `tests/test_async_mocked.py::TestAsyncImportError.test_batch_async_function_exists` | 24 |
| 3 | `tests/test_async_mocked.py::TestAsyncValidation.test_async_invalid_geo_raises_error` | 35 |
| 4 | `tests/test_async_mocked.py::TestAsyncValidation.test_async_invalid_output_format_raises_error` | 44 |
| 5 | `tests/test_async_mocked.py::TestBatchValidation.test_batch_async_function_signature` | 79 |
| 6 | `tests/test_async_mocked.py::TestBatchValidation.test_batch_function_signature` | 67 |
| 7 | `tests/test_explore.py::TestExploreApi.test_function_exported` | 315 |
| 8 | `tests/test_explore.py::TestInterestOverTimeApi.test_function_exported` | 281 |
| 9 | `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_cache_bypass` | 727 |
| 10 | `tests/test_rss_downloader.py::TestAsyncRSSCacheFunctionality.test_async_rss_caching` | 689 |

| Slots | TP | FP | FN | TN | Precision | Recall | Uncertain picks | Entered / displaced |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 1 | 1 | 357 | 0/1 | 0/1 | 0 | 0 / 0 |
| 3 | 0 | 3 | 1 | 355 | 0/3 | 0/1 | 0 | 0 / 0 |
| 5 | 0 | 5 | 1 | 353 | 0/5 | 0/1 | 0 | 0 / 0 |
| 10 | 0 | 10 | 1 | 348 | 0/10 | 0/1 | 0 | 0 / 0 |
| Uncapped (160) | 1 | 159 | 0 | 199 | 1/160 (0.625%) | 1/1 | 0 | 0 / 0 |

Every capped ranking misses exactly the reader above. No slot is unused.
There are no uncertain unselected tests. The receipt lists all IDs,
scores and 164 distinct evidence edges with before and after sites.
All 160 recommendations are conservative in both revisions. Sixteen
score 50 and 144 score 40.

- The reader's `module` edge covers lines 223–226 and targets
  `tests/test_monitor.py::<module>` (1–276). Its `import` edge at line
  12 targets `trendspyg/__init__.py::<module>` (base 1–105, head 1–109).
  This two-hop fallback scores 40. Neither engine records the actual
  membership read at line 226 as a direct data dependency.
- The bypass has a single `import` edge at line 18 to that same initializer
  with the same before and after spans. This shorter fallback outranks
  the reader despite the named import being independent of the list.

The [membership rule](../../src/codeimpact/export_membership.py) looks
for a top-level test with a fixture parameter, a single assertion and a
tuple export. This reader is a method with a literal loop, an attribute
guard and a list export. The next accuracy experiment should establish
a direct module-data witness at line 226 when the binding, stable list,
literal inputs and prior attribute check can be proved per revision.
Preserve fallback on ambiguity and measure rank again under fixed scoring.

# Path closure v1 · remaining extras

Every unchanged panel test that stays selected in `cuts` without the draft label affected. The slot is
its position among the unchanged tests of the parent. The obligation is the first one without a proof,
or the condition that keeps a proved test. A reason explains a stop. It does not say that the test
reaches the change. [ROUTES.md](ROUTES.md) follows each of these tests in the source.

The tables are written by `python -m scripts.recount_path_closure --write`.

## Meridian panel

<!-- table remaining-panel -->

| Case | Slot | Stable test ID | Draft label | Outcome | Obligation | Reason | Kept by |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `meridian_038` | 6 | `tests/test_MosparoField.py::test_mosparo_field_verify_data_without_mosparo_tokens` | unaffected | unproved | paths | shared setup fails | paths + settings + protected |
| `meridian_046` | 2 | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 4 | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 5 | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 6 | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 7 | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 8 | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 9 | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 10 | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 11 | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` | unaffected | unproved | callbacks | untracked value call via forgotten value | callbacks + protected |
| `meridian_046` | 14 | `tests/test_basic.py::TestUtilities.test_date_format` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 15 | `tests/test_basic.py::TestUtilities.test_url_encoding` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_046` | 16 | `tests/test_new_features.py::TestNewFeatures.test_auto_resume` | unaffected | unproved | callbacks | untracked value call via forgotten value | callbacks + protected |
| `meridian_046` | 17 | `tests/test_new_features.py::TestNewFeatures.test_download_media_success` | unaffected | rejected | checker | undecided: base: mock that outside code may have changed | checker + protected |
| `meridian_046` | 18 | `tests/test_new_features.py::TestNewFeatures.test_scrape_with_media_download` | unaffected | unproved | callbacks | untracked value call via forgotten value | callbacks + protected |
| `meridian_159` | 6 | `tests/test_smoke.py::test_generate_api_wraps_config_load_error` | unaffected | unproved | paths | reached src/funapi/generate/core.py::_process_config#1 | paths |
| `meridian_246` | 1 | `tests/test_recognizer.py::test_check_string_group` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_246` | 2 | `tests/test_recognizer.py::test_match_patterns` | unaffected | unproved | paths | test_recognize_single_codes can change a cached result for this test | paths + protected |
| `meridian_246` | 4 | `tests/test_recognizer.py::test_retrieve_unmatched` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_246` | 5 | `tests/test_recognizer.py::test_split_format_components` | unaffected | protected | protected | an earlier method decided to keep the test | protected |
| `meridian_273` | 1 | `tests/test_mockend.py::TestPathValidator.test_interactive_mode_path_validation` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_273` | 2 | `tests/test_mockend.py::TestPathValidator.test_nested_path_validation` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_273` | 3 | `tests/test_mockend.py::TestPathValidator.test_simple_path_validation` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_273` | 4 | `tests/test_mockend.py::TestEndPoints.test_abortion` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_273` | 5 | `tests/test_mockend.py::TestEndPoints.test_delay_endpoint` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_273` | 6 | `tests/test_mockend.py::TestEndPoints.test_dummy_mode` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_273` | 7 | `tests/test_mockend.py::TestEndPoints.test_invalid_method` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_273` | 9 | `tests/test_mockend.py::TestEndPoints.test_simple_endpoint` | unaffected | unproved | loaders | loader project path via subprocess.Popen | loaders |
| `meridian_276` | 3 | `test/test_smoke.py::SmokeTest.test_sample_tests` | unaffected | unproved | callbacks | dynamic getattr in ThreadSafeOutputStream via stored as default_output_stream | callbacks + settings |
| `meridian_352` | 1 | `tests/memori_test.py::test_append_suffix` | unaffected | exhausted | paths | call depth limit | paths + settings + protected |
| `meridian_352` | 2 | `tests/memori_test.py::test_create_output_path` | unaffected | unproved | paths | dynamic namespace | paths + settings + protected |
| `meridian_352` | 3 | `tests/memori_test.py::test_create_symlink_to_folder` | unaffected | unproved | paths | end of an iterator raised under a context manager | paths + settings + protected |
| `meridian_352` | 4 | `tests/memori_test.py::test_create_symlink_to_path` | unaffected | exhausted | paths | script limit | paths + settings + protected |
| `meridian_352` | 5 | `tests/memori_test.py::test_create_symlinks_to_input_files` | unaffected | unproved | paths | dynamic namespace | paths + settings + protected |
| `meridian_352` | 6 | `tests/memori_test.py::test_get_path_and_prefix` | unaffected | exhausted | paths | call depth limit | paths + settings + protected |
| `meridian_352` | 7 | `tests/memori_test.py::test_get_prefix` | unaffected | exhausted | paths | call depth limit | paths + settings + protected |
| `meridian_352` | 8 | `tests/memori_test.py::test_get_wrapped_callable` | unaffected | unproved | paths | dynamic namespace | paths + settings + protected |
| `meridian_352` | 9 | `tests/memori_test.py::test_get_wrapped_callable.test_function_with_decorator` | uncertain | unproved | paths | unresolved test class | paths + settings + protected |
| `meridian_352` | 10 | `tests/memori_test.py::test_hashable` | uncertain | unproved | paths | dynamic import | paths + settings + protected |
| `meridian_352` | 12 | `tests/memori_test.py::test_redefine_result_key` | unaffected | rejected | checker | undecided: base: test_stage may change any state: memori/stage.py::get_methods, which uses __dict__ | checker + settings + protected |
| `meridian_352` | 13 | `tests/memori_test.py::test_repath` | unaffected | rejected | checker | undecided: base: call of an undecided value that may be captured code | checker + settings + protected |
| `meridian_352` | 14 | `tests/memori_test.py::test_replace_suffix` | unaffected | exhausted | paths | call depth limit | paths + settings + protected |
| `meridian_352` | 15 | `tests/memori_test.py::test_use_abspaths` | unaffected | rejected | checker | undecided: base: test_stage may change any state: memori/stage.py::get_methods, which uses __dict__ | checker + settings + protected |
| `meridian_352` | 16 | `tests/memori_test.py::test_use_output_path_working_directory` | unaffected | rejected | checker | undecided: base: test_stage may change any state: memori/stage.py::get_methods, which uses __dict__ | checker + settings + protected |
| `meridian_352` | 17 | `tests/memori_test.py::test_working_directory` | unaffected | rejected | checker | undecided: base: script limit | checker + settings + protected |

<!-- end remaining-panel -->

## Where the extras are

An extra is an unchanged test in the parent order with the draft label unaffected. `Withdrawn` counts
those that `cuts` removes, `Protected` those that an earlier decision keeps. The second column has the
most frequent set of blockers, [explained below](#everything-that-keeps-a-test).

### Meridian panel

Two projects hold 14 of the 47 extras each, 046 and 352. An earlier decision protects all 28. So the
largest concentration on this panel stays, whatever a proof shows.

<!-- table concentration-panel -->

| Project | Most often kept by | Changes | Extras | Share | Withdrawn | Protected |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| DhaniAAA/panen-tweet | protected (10) | 1 | 14 | 29.79% | 0 | 14 |
| vanandrew/memori | paths + settings + protected (9) | 1 | 14 | 29.79% | 0 | 14 |
| mghorbani2357/Mockend | loaders (8) | 1 | 8 | 17.02% | 0 | 0 |
| farfarfun/funapi | paths (1) | 1 | 5 | 10.64% | 4 | 0 |
| marataj/strf_hint | protected (3) | 1 | 4 | 8.51% | 0 | 4 |
| jessebrennan/cutest | callbacks + settings (1) | 1 | 1 | 2.13% | 0 | 0 |
| mosparo/django-integration | paths + settings + protected (1) | 1 | 1 | 2.13% | 0 | 1 |
| All 7 | protected (13) | 7 | 47 | 100.00% | 4 | 33 |

<!-- end concentration-panel -->

### All 560 changes

The largest group has 116 of 770 extras. It comes from four changes that earlier studies derived from
`python-humanize/humanize`. Together with the recorded change of that project it holds 147 (19.09%).
None of the five changes has captured runner settings, so no proof can withdraw a test there.

<!-- table concentration-history -->

| Project | Most often kept by | Changes | Extras | Share | Withdrawn | Protected |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| python-humanize/humanize (projection) | paths + settings + protected (43) | 4 | 116 | 15.06% | 0 | 61 |
| podio/valideer | paths + protected (52) | 1 | 52 | 6.75% | 0 | 52 |
| historical examples | settings (25) | 23 | 47 | 6.10% | 0 | 4 |
| svdC1/scrape-do-python | callbacks + settings + protected (40) | 1 | 46 | 5.97% | 0 | 42 |
| ferinazumaDEV/politeclient | paths + settings + protected (23) | 1 | 36 | 4.68% | 0 | 35 |
| tsv1/rtry | paths + settings + protected (33) | 1 | 33 | 4.29% | 0 | 33 |
| python-humanize/humanize | paths + settings + protected (26) | 1 | 31 | 4.03% | 0 | 30 |
| modern-python/db-retry | paths + settings (12) | 1 | 17 | 2.21% | 0 | 0 |
| Akshay-Sonare/dagflow | callbacks + settings + protected (7) | 1 | 16 | 2.08% | 0 | 16 |
| SuryaThiru/mlgauge | callbacks + settings + protected (9) | 1 | 15 | 1.95% | 0 | 15 |
| 76 others | paths + protected (52) | 87 | 361 | 46.88% | 20 | 247 |
| All 86 | paths + settings + protected (181) | 122 | 770 | 100.00% | 20 | 535 |

<!-- end concentration-history -->

## How far withdrawals can go on this panel

Earlier decisions keep 33 of the 47 extras: 29 behind configuration stops in 038, 046 and 352, and four in
246, where the lifecycle study could not match the edit. While they stand, the panel cannot pass 67/100
(67.00%), even if every missed test were found and every other extra withdrawn.
[ROUTES.md](ROUTES.md#which-general-checks-would-settle-them) stops at 67/101 (66.34%). It keeps one more
extra, the test in 276. That test runs the edited line in the usual test order, so no proof from source
can withdraw it. Both bounds are arithmetic on draft labels.

<!-- table bounds -->

| Unchanged panel tests, no budget | TP | FP | Precision |
| --- | ---: | ---: | ---: |
| Milestone 94 | 54 | 47 | 53.47% |
| Every missed test found, nothing withdrawn | 67 | 47 | 58.77% |
| Every missed test found, only protected extras left | 67 | 33 | 67.00% |
| `cuts` | 54 | 43 | 55.67% |
| `combined` | 65 | 43 | 60.19% |

<!-- end bounds -->

## First open obligation

Selected tests without a complete proof, by the first obligation that stayed open.

### Meridian panel

<!-- table open-panel -->

| First open obligation | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| paths | 34 | 20 | 12 | 2 | 0 |
| loaders | 10 | 2 | 8 | 0 | 0 |
| callbacks | 7 | 3 | 4 | 0 | 0 |
| modules | 5 | 5 | 0 | 0 | 0 |

<!-- end open-panel -->

### All 560 changes

<!-- table open-history -->

| First open obligation | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| paths | 939 | 334 | 395 | 210 | 0 |
| loaders | 154 | 69 | 82 | 3 | 0 |
| callbacks | 148 | 24 | 103 | 21 | 0 |
| plugins | 106 | 90 | 15 | 1 | 0 |
| startup | 48 | 17 | 24 | 7 | 0 |
| modules | 27 | 9 | 12 | 6 | 0 |
| reach | 3 | 0 | 0 | 3 | 0 |

<!-- end open-history -->

## Everything that keeps a test

A row names everything that is known to keep its tests, and all of it has to be solved before a test can
go. `checker` is a refused record, `settings` are runner settings that are missing, unsupported or
changed, and `protected` is a decision of an earlier study. The producer stops early and reads the head
only after the base is complete, so a solved obligation can reveal another one.

The second table of each pair counts extras only, by blocker. An extra with several blockers is in
several rows, so the rows do not add up to the number of extras. `Alone` counts the extras that nothing
else is known to keep. The columns after it count the extras that both blockers keep.

### Meridian panel

<!-- table blockers-panel -->

| Kept by | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| paths + settings + protected | 18 | 6 | 10 | 2 | 0 |
| protected | 13 | 0 | 13 | 0 | 0 |
| paths + protected | 12 | 11 | 1 | 0 | 0 |
| loaders | 10 | 2 | 8 | 0 | 0 |
| checker + settings + protected | 5 | 0 | 5 | 0 | 0 |
| callbacks + protected | 4 | 1 | 3 | 0 | 0 |
| modules + protected | 4 | 4 | 0 | 0 | 0 |
| none | 4 | 0 | 4 | 0 | 0 |
| callbacks + settings | 3 | 2 | 1 | 0 | 0 |
| paths | 3 | 2 | 1 | 0 | 0 |
| checker + protected | 1 | 0 | 1 | 0 | 0 |
| loaders + modules + protected | 1 | 1 | 0 | 0 | 0 |
| paths + settings | 1 | 1 | 0 | 0 | 0 |

<!-- end blockers-panel -->

<!-- table overlap-panel -->

| Kept by | Extras | Alone | callbacks | loaders | paths | checker | settings | protected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| callbacks | 4 | 0 | — | 0 | 0 | 0 | 1 | 3 |
| loaders | 8 | 8 | 0 | — | 0 | 0 | 0 | 0 |
| paths | 12 | 1 | 0 | 0 | — | 0 | 10 | 11 |
| checker | 6 | 0 | 0 | 0 | 0 | — | 5 | 6 |
| settings | 16 | 0 | 1 | 0 | 10 | 5 | — | 15 |
| protected | 33 | 13 | 3 | 0 | 11 | 6 | 15 | — |

47 extras: 4 withdrawn, 0 with a reach proof, 43 kept by at least one of these.

<!-- end overlap-panel -->

### All 560 changes

<!-- table blockers-history -->

| Kept by | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| paths + settings | 353 | 112 | 79 | 162 | 0 |
| paths + settings + protected | 298 | 86 | 181 | 31 | 0 |
| paths + protected | 215 | 95 | 104 | 16 | 0 |
| settings | 134 | 0 | 32 | 102 | 0 |
| callbacks + settings + protected | 80 | 3 | 72 | 5 | 0 |
| paths | 65 | 41 | 23 | 1 | 0 |
| plugins + settings + protected | 51 | 43 | 7 | 1 | 0 |
| loaders + settings + protected | 50 | 22 | 28 | 0 | 0 |
| loaders | 37 | 20 | 16 | 1 | 0 |
| loaders + plugins + settings | 37 | 37 | 0 | 0 | 0 |
| callbacks + loaders + protected | 31 | 24 | 7 | 0 | 0 |
| callbacks + protected | 29 | 8 | 15 | 6 | 0 |
| protected | 29 | 0 | 29 | 0 | 0 |
| settings + protected | 29 | 0 | 24 | 5 | 0 |
| loaders + settings | 25 | 1 | 24 | 0 | 0 |
| callbacks + settings | 21 | 10 | 6 | 5 | 0 |
| none | 20 | 0 | 20 | 0 | 0 |
| callbacks | 18 | 3 | 10 | 5 | 0 |
| checker + settings + protected | 17 | 0 | 17 | 0 | 0 |
| startup + settings | 17 | 7 | 3 | 7 | 0 |
| 26 others | 110 | 31 | 68 | 11 | 0 |

<!-- end blockers-history -->

<!-- table overlap-history -->

| Kept by | Extras | Alone | callbacks | loaders | modules | paths | plugins | startup | checker | settings | protected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| callbacks | 136 | 10 | — | 14 | 11 | 0 | 10 | 5 | 0 | 103 | 115 |
| loaders | 82 | 16 | 14 | — | 2 | 0 | 5 | 0 | 0 | 59 | 42 |
| modules | 38 | 0 | 11 | 2 | — | 8 | 2 | 16 | 0 | 35 | 33 |
| paths | 396 | 23 | 0 | 0 | 8 | — | 1 | 0 | 0 | 269 | 293 |
| plugins | 20 | 0 | 10 | 5 | 2 | 1 | — | 0 | 0 | 17 | 19 |
| startup | 24 | 0 | 5 | 0 | 16 | 0 | 0 | — | 0 | 24 | 11 |
| checker | 29 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | — | 21 | 23 |
| settings | 527 | 32 | 103 | 59 | 35 | 269 | 17 | 24 | 21 | — | 368 |
| protected | 535 | 29 | 115 | 42 | 33 | 293 | 19 | 11 | 23 | 368 | — |

770 extras: 20 withdrawn, 5 with a reach proof, 745 kept by at least one of these.

<!-- end overlap-history -->

## The most frequent reasons

The first reason of every open test over all 560 changes. The last row sums the rarer ones.

<!-- table reasons -->

| First open obligation and reason | All | Affected | Unaffected | Uncertain | Unclassified |
| --- | ---: | ---: | ---: | ---: | ---: |
| paths: dynamic namespace | 84 | 16 | 63 | 5 | 0 |
| paths: reached src/humanize/time.py::_date_and_delta#definition | 69 | 8 | 61 | 0 | 0 |
| paths: coroutine test without a runner | 62 | 39 | 17 | 6 | 0 |
| callbacks: untracked value call via forgotten value | 45 | 8 | 33 | 4 | 0 |
| callbacks: src/scrape_do/client.py::ScrapeDoClient.__init__#definition through ScrapeDoClient via stored as ScrapeDoClient | 42 | 0 | 42 | 0 | 0 |
| loaders: django finds project code by name | 41 | 29 | 12 | 0 | 0 |
| loaders: module name . via state behind a callback | 39 | 6 | 33 | 0 | 0 |
| plugins: pytest_jsonreport/plugin.py defines runner fixture json_metadata | 38 | 38 | 0 | 0 | 0 |
| paths: test_timeout_without_delay may register rtry/_scheduler.py::Scheduler._next_event#1 through _next_event via test_timeout_without_delay | 33 | 0 | 33 | 0 | 0 |
| plugins: src/pytest_deadfixtures/plugin.py defines pytest_addoption | 27 | 22 | 5 | 0 | 0 |
| paths: module loaded under two names | 26 | 23 | 3 | 0 | 0 |
| paths: shared setup fails | 26 | 23 | 3 | 0 | 0 |
| paths: test class is not collected | 22 | 12 | 6 | 4 | 0 |
| paths: fixture without a definition | 21 | 5 | 8 | 8 | 0 |
| paths: test_set_then_get_roundtrip may register src/politeclient/retry.py::parse_retry_after#1 through parse_retry_after via stored as parse_retry_after | 21 | 0 | 21 | 0 | 0 |
| paths: reached src/ink/reader.py::read#definition | 20 | 5 | 0 | 15 | 0 |
| paths: step limit | 20 | 2 | 17 | 1 | 0 |
| paths: dynamic attribute name | 19 | 16 | 3 | 0 | 0 |
| paths: reached tomli_w/_writer.py::Dict#name | 19 | 19 | 0 | 0 | 0 |
| paths: dynamic call arguments | 18 | 8 | 4 | 6 | 0 |
| 224 others | 733 | 264 | 267 | 202 | 0 |

<!-- end reasons -->

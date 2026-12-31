# Cross-file state v1 · all budgets, changes and test IDs

[Study](README.md) · [Contract](CONTRACT.md) · [Inventory](inventory.jsonl)

The recount fills every table on this page. All numbers come from development data with draft labels.

## Changed recommendations

Every test that returns or leaves against milestone 98. Place is the position before the withdrawals of milestones 96 to
98. The label is the first draft, and the second one where it differs.

<!-- table changed -->

| Change | Test | Effect | Place | Label | Reason |
| --- | --- | --- | --- | --- | --- |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` | leaves | 4 | unaffected | the other files of the run leave everything alone that the proof reads |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` | leaves | 5 | unaffected | the other files of the run leave everything alone that the proof reads |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` | leaves | 10 | unaffected | the other files of the run leave everything alone that the proof reads |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_date_format` | leaves | 14 | unaffected | the other files of the run leave everything alone that the proof reads |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_url_encoding` | leaves | 15 | unaffected | the other files of the run leave everything alone that the proof reads |
| `prism_257` | `tests/test_binfootprint.py::test_version_tag` | returns | 11 | unaffected | unknown in base tests/test_shelve_cache.py: its import is not followed: dynamic code in a received function |

<!-- end changed -->

Every test that enters or leaves the first K. A test can also move because another one takes or frees a place.

<!-- table recommendations -->

| Change | Tests | K | Effect | Cause | Label | Test |
| --- | --- | --- | --- | --- | --- | --- |
| `meridian_046` | unchanged | 5 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | unchanged | 5 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | unchanged | 5 | enters | place of another test | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` |
| `meridian_046` | unchanged | 5 | enters | place of another test | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` |
| `meridian_046` | unchanged | 10 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | unchanged | 10 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | unchanged | 10 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | unchanged | 10 | enters | place of another test | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | unchanged | 10 | enters | place of another test | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_failure` |
| `meridian_046` | unchanged | 10 | enters | place of another test | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_success` |
| `meridian_046` | unchanged | all | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | unchanged | all | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | unchanged | all | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | unchanged | all | leaves | own proof | unaffected | `tests/test_basic.py::TestUtilities.test_date_format` |
| `meridian_046` | unchanged | all | leaves | own proof | unaffected | `tests/test_basic.py::TestUtilities.test_url_encoding` |
| `meridian_046` | whole head | 5 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | whole head | 5 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | whole head | 5 | enters | place of another test | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` |
| `meridian_046` | whole head | 5 | enters | place of another test | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` |
| `meridian_046` | whole head | 10 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | whole head | 10 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | whole head | 10 | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | whole head | 10 | enters | place of another test | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | whole head | 10 | enters | place of another test | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_failure` |
| `meridian_046` | whole head | 10 | enters | place of another test | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_success` |
| `meridian_046` | whole head | all | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | whole head | all | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | whole head | all | leaves | own proof | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | whole head | all | leaves | own proof | unaffected | `tests/test_basic.py::TestUtilities.test_date_format` |
| `meridian_046` | whole head | all | leaves | own proof | unaffected | `tests/test_basic.py::TestUtilities.test_url_encoding` |
| `prism_257` | unchanged | all | enters | own proof | unaffected | `tests/test_binfootprint.py::test_version_tag` |
| `prism_257` | whole head | all | enters | own proof | unaffected | `tests/test_binfootprint.py::test_version_tag` |

<!-- end recommendations -->

## Changes with a second test module

### By change, unchanged tests

Milestone 98 and then this study, without a budget. One value means no difference.

<!-- table changes-unchanged -->

| Change | Repository | Returns | Leaves | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `arg_timezone` | uiri/toml | 0 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |
| `life_cascade` | enricostara/eventure | 0 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| `life_number` | syenchuk/smspdudecoder | 0 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| `meridian_046` | DhaniAAA/panen-tweet | 0 | 5 | 4 | 14 → 9 | 0 | 0 → 5 | 0 | 22.22% → 30.77% | 100.00% | 36.36% → 47.06% |
| `meridian_246` | marataj/strf_hint | 0 | 0 | 1 | 4 | 0 | 5 | 0 | 20.00% | 100.00% | 33.33% |
| `prism_257` | richard-hartmann/binfootprint | 1 | 0 | 2 | 8 → 9 | 3 | 1 → 0 | 0 | 20.00% → 18.18% | 40.00% | 26.67% → 25.00% |
| `prism_299` | haarcuba/dryable | 0 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |

<!-- end changes-unchanged -->

### By change, whole head

<!-- table changes-whole-head -->

| Change | Repository | Returns | Leaves | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `arg_timezone` | uiri/toml | 0 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |
| `life_cascade` | enricostara/eventure | 0 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| `life_number` | syenchuk/smspdudecoder | 0 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| `meridian_046` | DhaniAAA/panen-tweet | 0 | 5 | 4 | 14 → 9 | 0 | 0 → 5 | 0 | 22.22% → 30.77% | 100.00% | 36.36% → 47.06% |
| `meridian_246` | marataj/strf_hint | 0 | 0 | 2 | 4 | 0 | 5 | 0 | 33.33% | 100.00% | 50.00% |
| `prism_257` | richard-hartmann/binfootprint | 1 | 0 | 2 | 8 → 9 | 4 | 1 → 0 | 0 | 20.00% → 18.18% | 33.33% | 25.00% → 23.53% |
| `prism_299` | haarcuba/dryable | 0 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |

<!-- end changes-whole-head -->

### By repository, unchanged tests

<!-- table repositories-unchanged -->

| Repository | Changes | Returns | Leaves | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DhaniAAA/panen-tweet | 1 | 0 | 5 | 4 | 14 → 9 | 0 | 0 → 5 | 0 | 22.22% → 30.77% | 100.00% | 36.36% → 47.06% |
| enricostara/eventure | 1 | 0 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| haarcuba/dryable | 1 | 0 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |
| marataj/strf_hint | 1 | 0 | 0 | 1 | 4 | 0 | 5 | 0 | 20.00% | 100.00% | 33.33% |
| richard-hartmann/binfootprint | 1 | 1 | 0 | 2 | 8 → 9 | 3 | 1 → 0 | 0 | 20.00% → 18.18% | 40.00% | 26.67% → 25.00% |
| syenchuk/smspdudecoder | 1 | 0 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| uiri/toml | 1 | 0 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |

<!-- end repositories-unchanged -->

### By repository, whole head

<!-- table repositories-whole-head -->

| Repository | Changes | Returns | Leaves | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DhaniAAA/panen-tweet | 1 | 0 | 5 | 4 | 14 → 9 | 0 | 0 → 5 | 0 | 22.22% → 30.77% | 100.00% | 36.36% → 47.06% |
| enricostara/eventure | 1 | 0 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| haarcuba/dryable | 1 | 0 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |
| marataj/strf_hint | 1 | 0 | 0 | 2 | 4 | 0 | 5 | 0 | 33.33% | 100.00% | 50.00% |
| richard-hartmann/binfootprint | 1 | 1 | 0 | 2 | 8 → 9 | 4 | 1 → 0 | 0 | 20.00% → 18.18% | 33.33% | 25.00% → 23.53% |
| syenchuk/smspdudecoder | 1 | 0 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| uiri/toml | 1 | 0 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |

<!-- end repositories-whole-head -->

## Open obligations

What keeps a proof from being isolated, with the number of tests that wait for it. An empty file means that the reason
belongs to the whole run.

<!-- table open -->

| Change | Revision | File | Class | Reason | Tests |
| --- | --- | --- | --- | --- | ---: |
| `arg_timezone` | base | `tests/encoding_test.py` | E unknown | its import is not followed: call depth limit | 11 |
| `arg_timezone` | head | `tests/encoding_test.py` | E unknown | its import is not followed: call depth limit | 11 |
| `cachetools_locked` | both |  | E unknown | settings: missing | 2 |
| `control-alias` | both |  | E unknown | settings: missing | 3 |
| `control-alias_module` | both |  | E unknown | settings: missing | 3 |
| `control-annotation_string` | both |  | E unknown | settings: missing | 3 |
| `control-arbitrary_program` | both |  | E unknown | settings: missing | 3 |
| `control-binding_use` | both |  | E unknown | settings: missing | 3 |
| `control-changed_body` | both |  | E unknown | settings: missing | 2 |
| `control-changed_sibling` | both |  | E unknown | settings: missing | 2 |
| `control-class_alias` | both |  | E unknown | settings: missing | 3 |
| `control-different_type` | both |  | E unknown | settings: missing | 3 |
| `control-duplicate_source` | both |  | E unknown | settings: missing | 3 |
| `control-duplicate_write` | both |  | E unknown | settings: missing | 3 |
| `control-exception_hook` | both |  | E unknown | settings: missing | 3 |
| `control-external_reader` | both |  | E unknown | settings: missing | 3 |
| `control-extra_import` | both |  | E unknown | settings: missing | 3 |
| `control-import_star` | both |  | E unknown | settings: missing | 3 |
| `control-leak` | both |  | E unknown | settings: missing | 3 |
| `control-method_shadow` | both |  | E unknown | settings: missing | 2 |
| `control-mixed_helper` | both |  | E unknown | settings: missing | 3 |
| `control-module_mutation` | both |  | E unknown | settings: missing | 3 |
| `control-name_shadow` | both |  | E unknown | settings: missing | 3 |
| `control-new_rebind` | both |  | E unknown | settings: missing | 3 |
| `control-old_rebind` | both |  | E unknown | settings: missing | 3 |
| `control-opaque` | both |  | E unknown | settings: missing | 3 |
| `control-ordinary` | both |  | E unknown | settings: missing | 3 |
| `control-other_origin` | both |  | E unknown | settings: missing | 2 |
| `control-plugin` | both |  | E unknown | settings: missing | 3 |
| `control-readers` | both |  | E unknown | settings: missing | 3 |
| `control-reflect` | both |  | E unknown | settings: missing | 3 |
| `control-renamed` | both |  | E unknown | settings: missing | 3 |
| `control-shadow_package` | both |  | E unknown | settings: missing | 3 |
| `control-sibling_builder` | both |  | E unknown | settings: missing | 3 |
| `control-sibling_global` | both |  | E unknown | settings: missing | 3 |
| `control-star` | both |  | E unknown | settings: missing | 3 |
| `control-star_leaf` | both |  | E unknown | settings: missing | 3 |
| `control-target_shadow` | both |  | E unknown | settings: missing | 2 |
| `control-test_alias_exports` | both |  | E unknown | settings: missing | 3 |
| `control-undeclared` | both |  | E unknown | settings: missing | 3 |
| `control-wrong_target` | both |  | E unknown | settings: missing | 2 |
| `control-wrong_value` | both |  | E unknown | settings: missing | 2 |
| `dagflow_jitter` | both |  | E unknown | settings: missing | 4 |
| `dispatch-constructor` | both |  | E unknown | settings: missing | 1 |
| `export-intervals` | both |  | E unknown | settings: missing | 1 |
| `guard-base_shadow` | both |  | E unknown | settings: missing | 1 |
| `guard-escape` | both |  | E unknown | settings: missing | 1 |
| `guard-export` | both |  | E unknown | settings: missing | 1 |
| `guard-head_shadow` | both |  | E unknown | settings: missing | 1 |
| `guard-real_guard` | both |  | E unknown | settings: missing | 1 |
| `guard-rebound` | both |  | E unknown | settings: missing | 1 |
| `guard-string_hint` | both |  | E unknown | settings: missing | 1 |
| `guard-wildcard` | both |  | E unknown | settings: missing | 1 |
| `humanize_companions` | both |  | E unknown | settings: missing | 3 |
| `humanize_private` | both |  | E unknown | settings: missing | 3 |
| `init-conflict` | both |  | E unknown | settings: missing | 1 |
| `init-rebound` | both |  | E unknown | settings: missing | 1 |
| `init-true_guard` | both |  | E unknown | settings: missing | 1 |
| `init-wildcard` | both |  | E unknown | settings: missing | 1 |
| `init_companions` | both |  | E unknown | settings: missing | 3 |
| `init_guard` | both |  | E unknown | settings: missing | 5 |
| `meridian_046` | base |  | E unknown | tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_lang_query may change login and is not followed: path limit | 2 |
| `meridian_046` | base |  | E unknown | tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_lang_query may change quit and is not followed: path limit | 3 |
| `meridian_046` | head |  | E unknown | tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_lang_query may change login and is not followed: path limit | 2 |
| `meridian_046` | head |  | E unknown | tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_lang_query may change quit and is not followed: path limit | 3 |
| `polite_headers` | both |  | E unknown | settings: missing | 6 |
| `prism_257` | base | `tests/test_shelve_cache.py` | E unknown | its import is not followed: dynamic code in a received function | 1 |
| `prism_257` | head | `tests/test_shelve_cache.py` | E unknown | its import is not followed: dynamic code in a received function | 1 |
| `response-unawaited` | both |  | E unknown | settings: missing | 1 |
| `riprova_timeout` | both |  | E unknown | settings: missing | 1 |
| `tomli_mapping` | both |  | E unknown | settings: missing | 1 |
| `transfer-dispatch-outer_undriven` | both |  | E unknown | settings: missing | 1 |
| `transfer-exit-conftest` | both |  | E unknown | settings: missing | 1 |
| `transfer-exit-deleted` | both |  | E unknown | settings: missing | 1 |
| `transfer-exit-over_limit` | both |  | E unknown | settings: missing | 1 |
| `transfer-exit-version` | both |  | E unknown | settings: missing | 1 |
| `wrapper-created_only` | both |  | E unknown | settings: missing | 1 |
| `wrapper-prefilled` | both |  | E unknown | settings: missing | 1 |
| `wrapper-reassigned` | both |  | E unknown | settings: missing | 1 |
| `wrapper-skip` | both |  | E unknown | settings: missing | 1 |
| `wrapper-unrelated` | both |  | E unknown | settings: missing | 1 |

<!-- end open -->

## All budgets

K is the number of tests that a reader sees per change. The unchanged tests are filtered before the budget cuts.

### Vantage, unchanged tests

<!-- table vantage-unchanged -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 250 | 23 | 227 | 15 | 8 | 81 | 146 | 0 | 0 | 65.22% | 15.62% | 25.21% |
| Shipped analyzer | 3 | 250 | 62 | 188 | 37 | 25 | 59 | 129 | 0 | 0 | 59.68% | 38.54% | 46.84% |
| Shipped analyzer | 5 | 250 | 92 | 158 | 54 | 38 | 42 | 116 | 0 | 0 | 58.70% | 56.25% | 57.45% |
| Shipped analyzer | 10 | 250 | 133 | 117 | 72 | 61 | 24 | 93 | 0 | 0 | 54.14% | 75.00% | 62.88% |
| Shipped analyzer | all | 250 | 144 | 106 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| Milestones 95 to 97 | 1 | 250 | 23 | 227 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| Milestones 95 to 97 | 3 | 250 | 60 | 190 | 37 | 23 | 59 | 131 | 0 | 0 | 61.67% | 38.54% | 47.44% |
| Milestones 95 to 97 | 5 | 250 | 90 | 160 | 55 | 35 | 41 | 119 | 0 | 0 | 61.11% | 57.29% | 59.14% |
| Milestones 95 to 97 | 10 | 250 | 131 | 119 | 73 | 58 | 23 | 96 | 0 | 0 | 55.73% | 76.04% | 64.32% |
| Milestones 95 to 97 | all | 250 | 142 | 108 | 74 | 68 | 22 | 86 | 0 | 0 | 52.11% | 77.08% | 62.18% |
| Milestone 98 | 1 | 250 | 23 | 227 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| Milestone 98 | 3 | 250 | 61 | 189 | 38 | 23 | 58 | 131 | 0 | 0 | 62.30% | 39.58% | 48.41% |
| Milestone 98 | 5 | 250 | 94 | 156 | 59 | 35 | 37 | 119 | 0 | 0 | 62.77% | 61.46% | 62.11% |
| Milestone 98 | 10 | 250 | 141 | 109 | 83 | 58 | 13 | 96 | 0 | 0 | 58.87% | 86.46% | 70.04% |
| Milestone 98 | all | 250 | 157 | 93 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |
| Milestone 99 | 1 | 250 | 23 | 227 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| Milestone 99 | 3 | 250 | 61 | 189 | 38 | 23 | 58 | 131 | 0 | 0 | 62.30% | 39.58% | 48.41% |
| Milestone 99 | 5 | 250 | 94 | 156 | 59 | 35 | 37 | 119 | 0 | 0 | 62.77% | 61.46% | 62.11% |
| Milestone 99 | 10 | 250 | 141 | 109 | 83 | 58 | 13 | 96 | 0 | 0 | 58.87% | 86.46% | 70.04% |
| Milestone 99 | all | 250 | 157 | 93 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |
| Milestone 100, audit only | 1 | 250 | 23 | 227 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| Milestone 100, audit only | 3 | 250 | 61 | 189 | 38 | 23 | 58 | 131 | 0 | 0 | 62.30% | 39.58% | 48.41% |
| Milestone 100, audit only | 5 | 250 | 94 | 156 | 59 | 35 | 37 | 119 | 0 | 0 | 62.77% | 61.46% | 62.11% |
| Milestone 100, audit only | 10 | 250 | 141 | 109 | 83 | 58 | 13 | 96 | 0 | 0 | 58.87% | 86.46% | 70.04% |
| Milestone 100, audit only | all | 250 | 157 | 93 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |
| Milestone 100 | 1 | 250 | 23 | 227 | 16 | 7 | 80 | 147 | 0 | 0 | 69.57% | 16.67% | 26.89% |
| Milestone 100 | 3 | 250 | 61 | 189 | 38 | 23 | 58 | 131 | 0 | 0 | 62.30% | 39.58% | 48.41% |
| Milestone 100 | 5 | 250 | 94 | 156 | 59 | 35 | 37 | 119 | 0 | 0 | 62.77% | 61.46% | 62.11% |
| Milestone 100 | 10 | 250 | 141 | 109 | 83 | 58 | 13 | 96 | 0 | 0 | 58.87% | 86.46% | 70.04% |
| Milestone 100 | all | 250 | 157 | 93 | 89 | 68 | 7 | 86 | 0 | 0 | 56.69% | 92.71% | 70.36% |

<!-- end vantage-unchanged -->

<!-- table vantage-unchanged-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 50.69% |  | 76.04% |  | 60.83% |  |
| Shipped analyzer | mean over changes | 54.17% | 23 of 24 | 80.16% | 24 of 24 | 58.57% | 23 of 24 |
| Shipped analyzer | mean over repositories | 54.17% | 23 of 24 | 80.16% | 24 of 24 | 58.57% | 23 of 24 |
| Milestones 95 to 97 | all tests together | 52.11% |  | 77.08% |  | 62.18% |  |
| Milestones 95 to 97 | mean over changes | 58.16% | 23 of 24 | 82.24% | 24 of 24 | 62.34% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 58.16% | 23 of 24 | 82.24% | 24 of 24 | 62.34% | 23 of 24 |
| Milestone 98 | all tests together | 56.69% |  | 92.71% |  | 70.36% |  |
| Milestone 98 | mean over changes | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 98 | mean over repositories | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 99 | all tests together | 56.69% |  | 92.71% |  | 70.36% |  |
| Milestone 99 | mean over changes | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 99 | mean over repositories | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 100, audit only | all tests together | 56.69% |  | 92.71% |  | 70.36% |  |
| Milestone 100, audit only | mean over changes | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 100, audit only | mean over repositories | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 100 | all tests together | 56.69% |  | 92.71% |  | 70.36% |  |
| Milestone 100 | mean over changes | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |
| Milestone 100 | mean over repositories | 60.04% | 23 of 24 | 87.50% | 24 of 24 | 66.86% | 23 of 24 |

<!-- end vantage-unchanged-averages -->

### Vantage, whole head

<!-- table vantage-whole-head -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 274 | 23 | 251 | 20 | 3 | 100 | 151 | 0 | 0 | 86.96% | 16.67% | 27.97% |
| Shipped analyzer | 3 | 274 | 64 | 210 | 46 | 18 | 74 | 136 | 0 | 0 | 71.88% | 38.33% | 50.00% |
| Shipped analyzer | 5 | 274 | 95 | 179 | 66 | 29 | 54 | 125 | 0 | 0 | 69.47% | 55.00% | 61.40% |
| Shipped analyzer | 10 | 274 | 149 | 125 | 91 | 58 | 29 | 96 | 0 | 0 | 61.07% | 75.83% | 67.66% |
| Shipped analyzer | all | 274 | 168 | 106 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| Milestones 95 to 97 | 1 | 274 | 23 | 251 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| Milestones 95 to 97 | 3 | 274 | 62 | 212 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| Milestones 95 to 97 | 5 | 274 | 93 | 181 | 67 | 26 | 53 | 128 | 0 | 0 | 72.04% | 55.83% | 62.91% |
| Milestones 95 to 97 | 10 | 274 | 147 | 127 | 92 | 55 | 28 | 99 | 0 | 0 | 62.59% | 76.67% | 68.91% |
| Milestones 95 to 97 | all | 274 | 166 | 108 | 98 | 68 | 22 | 86 | 0 | 0 | 59.04% | 81.67% | 68.53% |
| Milestone 98 | 1 | 274 | 23 | 251 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| Milestone 98 | 3 | 274 | 62 | 212 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| Milestone 98 | 5 | 274 | 96 | 178 | 70 | 26 | 50 | 128 | 0 | 0 | 72.92% | 58.33% | 64.81% |
| Milestone 98 | 10 | 274 | 156 | 118 | 101 | 55 | 19 | 99 | 0 | 0 | 64.74% | 84.17% | 73.19% |
| Milestone 98 | all | 274 | 181 | 93 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |
| Milestone 99 | 1 | 274 | 23 | 251 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| Milestone 99 | 3 | 274 | 62 | 212 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| Milestone 99 | 5 | 274 | 96 | 178 | 70 | 26 | 50 | 128 | 0 | 0 | 72.92% | 58.33% | 64.81% |
| Milestone 99 | 10 | 274 | 156 | 118 | 101 | 55 | 19 | 99 | 0 | 0 | 64.74% | 84.17% | 73.19% |
| Milestone 99 | all | 274 | 181 | 93 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |
| Milestone 100, audit only | 1 | 274 | 23 | 251 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| Milestone 100, audit only | 3 | 274 | 62 | 212 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| Milestone 100, audit only | 5 | 274 | 96 | 178 | 70 | 26 | 50 | 128 | 0 | 0 | 72.92% | 58.33% | 64.81% |
| Milestone 100, audit only | 10 | 274 | 156 | 118 | 101 | 55 | 19 | 99 | 0 | 0 | 64.74% | 84.17% | 73.19% |
| Milestone 100, audit only | all | 274 | 181 | 93 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |
| Milestone 100 | 1 | 274 | 23 | 251 | 21 | 2 | 99 | 152 | 0 | 0 | 91.30% | 17.50% | 29.37% |
| Milestone 100 | 3 | 274 | 62 | 212 | 46 | 16 | 74 | 138 | 0 | 0 | 74.19% | 38.33% | 50.55% |
| Milestone 100 | 5 | 274 | 96 | 178 | 70 | 26 | 50 | 128 | 0 | 0 | 72.92% | 58.33% | 64.81% |
| Milestone 100 | 10 | 274 | 156 | 118 | 101 | 55 | 19 | 99 | 0 | 0 | 64.74% | 84.17% | 73.19% |
| Milestone 100 | all | 274 | 181 | 93 | 113 | 68 | 7 | 86 | 0 | 0 | 62.43% | 94.17% | 75.08% |

<!-- end vantage-whole-head -->

<!-- table vantage-whole-head-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 57.74% |  | 80.83% |  | 67.36% |  |
| Shipped analyzer | mean over changes | 61.21% | 23 of 24 | 83.19% | 24 of 24 | 65.58% | 23 of 24 |
| Shipped analyzer | mean over repositories | 61.21% | 23 of 24 | 83.19% | 24 of 24 | 65.58% | 23 of 24 |
| Milestones 95 to 97 | all tests together | 59.04% |  | 81.67% |  | 68.53% |  |
| Milestones 95 to 97 | mean over changes | 64.90% | 23 of 24 | 84.58% | 24 of 24 | 68.96% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 64.90% | 23 of 24 | 84.58% | 24 of 24 | 68.96% | 23 of 24 |
| Milestone 98 | all tests together | 62.43% |  | 94.17% |  | 75.08% |  |
| Milestone 98 | mean over changes | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 98 | mean over repositories | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 99 | all tests together | 62.43% |  | 94.17% |  | 75.08% |  |
| Milestone 99 | mean over changes | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 99 | mean over repositories | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 100, audit only | all tests together | 62.43% |  | 94.17% |  | 75.08% |  |
| Milestone 100, audit only | mean over changes | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 100, audit only | mean over repositories | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 100 | all tests together | 62.43% |  | 94.17% |  | 75.08% |  |
| Milestone 100 | mean over changes | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 100 | mean over repositories | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |

<!-- end vantage-whole-head-averages -->

### Vantage with the second label draft

<!-- table second-headline -->

| Population | Order | Selected | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | Milestone 98 | 157 | 95 | 62 | 7 | 86 | 0 | 60.51% | 93.14% | 73.36% |
| Vantage, 24 projects | Milestone 99 | 157 | 95 | 62 | 7 | 86 | 0 | 60.51% | 93.14% | 73.36% |
| Vantage, 24 projects | Milestone 100 | 157 | 95 | 62 | 7 | 86 | 0 | 60.51% | 93.14% | 73.36% |

<!-- end second-headline -->

Unchanged tests:

<!-- table second-unchanged -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 250 | 23 | 227 | 16 | 7 | 86 | 141 | 0 | 0 | 69.57% | 15.69% | 25.60% |
| Shipped analyzer | 3 | 250 | 62 | 188 | 41 | 21 | 61 | 127 | 0 | 0 | 66.13% | 40.20% | 50.00% |
| Shipped analyzer | 5 | 250 | 92 | 158 | 58 | 34 | 44 | 114 | 0 | 0 | 63.04% | 56.86% | 59.79% |
| Shipped analyzer | 10 | 250 | 133 | 117 | 78 | 55 | 24 | 93 | 0 | 0 | 58.65% | 76.47% | 66.38% |
| Shipped analyzer | all | 250 | 144 | 106 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| Milestones 95 to 97 | 1 | 250 | 23 | 227 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| Milestones 95 to 97 | 3 | 250 | 60 | 190 | 41 | 19 | 61 | 129 | 0 | 0 | 68.33% | 40.20% | 50.62% |
| Milestones 95 to 97 | 5 | 250 | 90 | 160 | 59 | 31 | 43 | 117 | 0 | 0 | 65.56% | 57.84% | 61.46% |
| Milestones 95 to 97 | 10 | 250 | 131 | 119 | 79 | 52 | 23 | 96 | 0 | 0 | 60.31% | 77.45% | 67.81% |
| Milestones 95 to 97 | all | 250 | 142 | 108 | 80 | 62 | 22 | 86 | 0 | 0 | 56.34% | 78.43% | 65.57% |
| Milestone 98 | 1 | 250 | 23 | 227 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| Milestone 98 | 3 | 250 | 61 | 189 | 42 | 19 | 60 | 129 | 0 | 0 | 68.85% | 41.18% | 51.53% |
| Milestone 98 | 5 | 250 | 94 | 156 | 63 | 31 | 39 | 117 | 0 | 0 | 67.02% | 61.76% | 64.29% |
| Milestone 98 | 10 | 250 | 141 | 109 | 89 | 52 | 13 | 96 | 0 | 0 | 63.12% | 87.25% | 73.25% |
| Milestone 98 | all | 250 | 157 | 93 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |
| Milestone 99 | 1 | 250 | 23 | 227 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| Milestone 99 | 3 | 250 | 61 | 189 | 42 | 19 | 60 | 129 | 0 | 0 | 68.85% | 41.18% | 51.53% |
| Milestone 99 | 5 | 250 | 94 | 156 | 63 | 31 | 39 | 117 | 0 | 0 | 67.02% | 61.76% | 64.29% |
| Milestone 99 | 10 | 250 | 141 | 109 | 89 | 52 | 13 | 96 | 0 | 0 | 63.12% | 87.25% | 73.25% |
| Milestone 99 | all | 250 | 157 | 93 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |
| Milestone 100, audit only | 1 | 250 | 23 | 227 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| Milestone 100, audit only | 3 | 250 | 61 | 189 | 42 | 19 | 60 | 129 | 0 | 0 | 68.85% | 41.18% | 51.53% |
| Milestone 100, audit only | 5 | 250 | 94 | 156 | 63 | 31 | 39 | 117 | 0 | 0 | 67.02% | 61.76% | 64.29% |
| Milestone 100, audit only | 10 | 250 | 141 | 109 | 89 | 52 | 13 | 96 | 0 | 0 | 63.12% | 87.25% | 73.25% |
| Milestone 100, audit only | all | 250 | 157 | 93 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |
| Milestone 100 | 1 | 250 | 23 | 227 | 17 | 6 | 85 | 142 | 0 | 0 | 73.91% | 16.67% | 27.20% |
| Milestone 100 | 3 | 250 | 61 | 189 | 42 | 19 | 60 | 129 | 0 | 0 | 68.85% | 41.18% | 51.53% |
| Milestone 100 | 5 | 250 | 94 | 156 | 63 | 31 | 39 | 117 | 0 | 0 | 67.02% | 61.76% | 64.29% |
| Milestone 100 | 10 | 250 | 141 | 109 | 89 | 52 | 13 | 96 | 0 | 0 | 63.12% | 87.25% | 73.25% |
| Milestone 100 | all | 250 | 157 | 93 | 95 | 62 | 7 | 86 | 0 | 0 | 60.51% | 93.14% | 73.36% |

<!-- end second-unchanged -->

<!-- table second-unchanged-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 54.86% |  | 77.45% |  | 64.23% |  |
| Shipped analyzer | mean over changes | 57.71% | 23 of 24 | 80.16% | 24 of 24 | 61.78% | 23 of 24 |
| Shipped analyzer | mean over repositories | 57.71% | 23 of 24 | 80.16% | 24 of 24 | 61.78% | 23 of 24 |
| Milestones 95 to 97 | all tests together | 56.34% |  | 78.43% |  | 65.57% |  |
| Milestones 95 to 97 | mean over changes | 61.70% | 23 of 24 | 82.24% | 24 of 24 | 65.55% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 61.70% | 23 of 24 | 82.24% | 24 of 24 | 65.55% | 23 of 24 |
| Milestone 98 | all tests together | 60.51% |  | 93.14% |  | 73.36% |  |
| Milestone 98 | mean over changes | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |
| Milestone 98 | mean over repositories | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |
| Milestone 99 | all tests together | 60.51% |  | 93.14% |  | 73.36% |  |
| Milestone 99 | mean over changes | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |
| Milestone 99 | mean over repositories | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |
| Milestone 100, audit only | all tests together | 60.51% |  | 93.14% |  | 73.36% |  |
| Milestone 100, audit only | mean over changes | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |
| Milestone 100, audit only | mean over repositories | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |
| Milestone 100 | all tests together | 60.51% |  | 93.14% |  | 73.36% |  |
| Milestone 100 | mean over changes | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |
| Milestone 100 | mean over repositories | 63.58% | 23 of 24 | 87.50% | 24 of 24 | 70.07% | 23 of 24 |

<!-- end second-unchanged-averages -->

Whole head:

<!-- table second-whole-head -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 274 | 23 | 251 | 21 | 2 | 105 | 146 | 0 | 0 | 91.30% | 16.67% | 28.19% |
| Shipped analyzer | 3 | 274 | 64 | 210 | 50 | 14 | 76 | 134 | 0 | 0 | 78.12% | 39.68% | 52.63% |
| Shipped analyzer | 5 | 274 | 95 | 179 | 70 | 25 | 56 | 123 | 0 | 0 | 73.68% | 55.56% | 63.35% |
| Shipped analyzer | 10 | 274 | 149 | 125 | 97 | 52 | 29 | 96 | 0 | 0 | 65.10% | 76.98% | 70.55% |
| Shipped analyzer | all | 274 | 168 | 106 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
| Milestones 95 to 97 | 1 | 274 | 23 | 251 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| Milestones 95 to 97 | 3 | 274 | 62 | 212 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| Milestones 95 to 97 | 5 | 274 | 93 | 181 | 71 | 22 | 55 | 126 | 0 | 0 | 76.34% | 56.35% | 64.84% |
| Milestones 95 to 97 | 10 | 274 | 147 | 127 | 98 | 49 | 28 | 99 | 0 | 0 | 66.67% | 77.78% | 71.79% |
| Milestones 95 to 97 | all | 274 | 166 | 108 | 104 | 62 | 22 | 86 | 0 | 0 | 62.65% | 82.54% | 71.23% |
| Milestone 98 | 1 | 274 | 23 | 251 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| Milestone 98 | 3 | 274 | 62 | 212 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| Milestone 98 | 5 | 274 | 96 | 178 | 74 | 22 | 52 | 126 | 0 | 0 | 77.08% | 58.73% | 66.67% |
| Milestone 98 | 10 | 274 | 156 | 118 | 107 | 49 | 19 | 99 | 0 | 0 | 68.59% | 84.92% | 75.89% |
| Milestone 98 | all | 274 | 181 | 93 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |
| Milestone 99 | 1 | 274 | 23 | 251 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| Milestone 99 | 3 | 274 | 62 | 212 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| Milestone 99 | 5 | 274 | 96 | 178 | 74 | 22 | 52 | 126 | 0 | 0 | 77.08% | 58.73% | 66.67% |
| Milestone 99 | 10 | 274 | 156 | 118 | 107 | 49 | 19 | 99 | 0 | 0 | 68.59% | 84.92% | 75.89% |
| Milestone 99 | all | 274 | 181 | 93 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |
| Milestone 100, audit only | 1 | 274 | 23 | 251 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| Milestone 100, audit only | 3 | 274 | 62 | 212 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| Milestone 100, audit only | 5 | 274 | 96 | 178 | 74 | 22 | 52 | 126 | 0 | 0 | 77.08% | 58.73% | 66.67% |
| Milestone 100, audit only | 10 | 274 | 156 | 118 | 107 | 49 | 19 | 99 | 0 | 0 | 68.59% | 84.92% | 75.89% |
| Milestone 100, audit only | all | 274 | 181 | 93 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |
| Milestone 100 | 1 | 274 | 23 | 251 | 22 | 1 | 104 | 147 | 0 | 0 | 95.65% | 17.46% | 29.53% |
| Milestone 100 | 3 | 274 | 62 | 212 | 50 | 12 | 76 | 136 | 0 | 0 | 80.65% | 39.68% | 53.19% |
| Milestone 100 | 5 | 274 | 96 | 178 | 74 | 22 | 52 | 126 | 0 | 0 | 77.08% | 58.73% | 66.67% |
| Milestone 100 | 10 | 274 | 156 | 118 | 107 | 49 | 19 | 99 | 0 | 0 | 68.59% | 84.92% | 75.89% |
| Milestone 100 | all | 274 | 181 | 93 | 119 | 62 | 7 | 86 | 0 | 0 | 65.75% | 94.44% | 77.52% |

<!-- end second-whole-head -->

<!-- table second-whole-head-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 61.31% |  | 81.75% |  | 70.07% |  |
| Shipped analyzer | mean over changes | 64.71% | 23 of 24 | 83.19% | 24 of 24 | 68.75% | 23 of 24 |
| Shipped analyzer | mean over repositories | 64.71% | 23 of 24 | 83.19% | 24 of 24 | 68.75% | 23 of 24 |
| Milestones 95 to 97 | all tests together | 62.65% |  | 82.54% |  | 71.23% |  |
| Milestones 95 to 97 | mean over changes | 68.40% | 23 of 24 | 84.58% | 24 of 24 | 72.14% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 68.40% | 23 of 24 | 84.58% | 24 of 24 | 72.14% | 23 of 24 |
| Milestone 98 | all tests together | 65.75% |  | 94.44% |  | 77.52% |  |
| Milestone 98 | mean over changes | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |
| Milestone 98 | mean over repositories | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |
| Milestone 99 | all tests together | 65.75% |  | 94.44% |  | 77.52% |  |
| Milestone 99 | mean over changes | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |
| Milestone 99 | mean over repositories | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |
| Milestone 100, audit only | all tests together | 65.75% |  | 94.44% |  | 77.52% |  |
| Milestone 100, audit only | mean over changes | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |
| Milestone 100, audit only | mean over repositories | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |
| Milestone 100 | all tests together | 65.75% |  | 94.44% |  | 77.52% |  |
| Milestone 100 | mean over changes | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |
| Milestone 100 | mean over repositories | 69.58% | 23 of 24 | 89.58% | 24 of 24 | 76.25% | 23 of 24 |

<!-- end second-whole-head-averages -->

### Meridian panel, unchanged tests

<!-- table panel-unchanged -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 241 | 15 | 226 | 12 | 3 | 55 | 156 | 0 | 15 | 80.00% | 17.91% | 29.27% |
| Shipped analyzer | 3 | 241 | 32 | 209 | 21 | 11 | 46 | 148 | 0 | 15 | 65.62% | 31.34% | 42.42% |
| Shipped analyzer | 5 | 241 | 45 | 196 | 24 | 21 | 43 | 138 | 0 | 15 | 53.33% | 35.82% | 42.86% |
| Shipped analyzer | 10 | 241 | 62 | 179 | 25 | 35 | 42 | 124 | 2 | 13 | 41.67% | 37.31% | 39.37% |
| Shipped analyzer | all | 241 | 77 | 164 | 28 | 47 | 39 | 112 | 2 | 13 | 37.33% | 41.79% | 39.44% |
| Milestones 95 to 97 | 1 | 241 | 23 | 218 | 20 | 3 | 47 | 156 | 0 | 15 | 86.96% | 29.85% | 44.44% |
| Milestones 95 to 97 | 3 | 241 | 54 | 187 | 43 | 11 | 24 | 148 | 0 | 15 | 79.63% | 64.18% | 71.07% |
| Milestones 95 to 97 | 5 | 241 | 74 | 167 | 55 | 19 | 12 | 140 | 0 | 15 | 74.32% | 82.09% | 78.01% |
| Milestones 95 to 97 | 10 | 241 | 95 | 146 | 62 | 31 | 5 | 128 | 2 | 13 | 66.67% | 92.54% | 77.50% |
| Milestones 95 to 97 | all | 241 | 110 | 131 | 65 | 43 | 2 | 116 | 2 | 13 | 60.19% | 97.01% | 74.29% |
| Milestone 98 | 1 | 241 | 23 | 218 | 20 | 3 | 47 | 156 | 0 | 15 | 86.96% | 29.85% | 44.44% |
| Milestone 98 | 3 | 241 | 54 | 187 | 43 | 11 | 24 | 148 | 0 | 15 | 79.63% | 64.18% | 71.07% |
| Milestone 98 | 5 | 241 | 74 | 167 | 55 | 19 | 12 | 140 | 0 | 15 | 74.32% | 82.09% | 78.01% |
| Milestone 98 | 10 | 241 | 95 | 146 | 62 | 31 | 5 | 128 | 2 | 13 | 66.67% | 92.54% | 77.50% |
| Milestone 98 | all | 241 | 110 | 131 | 65 | 43 | 2 | 116 | 2 | 13 | 60.19% | 97.01% | 74.29% |
| Milestone 99 | 1 | 241 | 23 | 218 | 20 | 3 | 47 | 156 | 0 | 15 | 86.96% | 29.85% | 44.44% |
| Milestone 99 | 3 | 241 | 54 | 187 | 43 | 11 | 24 | 148 | 0 | 15 | 79.63% | 64.18% | 71.07% |
| Milestone 99 | 5 | 241 | 74 | 167 | 55 | 19 | 12 | 140 | 0 | 15 | 74.32% | 82.09% | 78.01% |
| Milestone 99 | 10 | 241 | 95 | 146 | 62 | 31 | 5 | 128 | 2 | 13 | 66.67% | 92.54% | 77.50% |
| Milestone 99 | all | 241 | 110 | 131 | 65 | 43 | 2 | 116 | 2 | 13 | 60.19% | 97.01% | 74.29% |
| Milestone 100, audit only | 1 | 241 | 23 | 218 | 20 | 3 | 47 | 156 | 0 | 15 | 86.96% | 29.85% | 44.44% |
| Milestone 100, audit only | 3 | 241 | 54 | 187 | 43 | 11 | 24 | 148 | 0 | 15 | 79.63% | 64.18% | 71.07% |
| Milestone 100, audit only | 5 | 241 | 74 | 167 | 55 | 19 | 12 | 140 | 0 | 15 | 74.32% | 82.09% | 78.01% |
| Milestone 100, audit only | 10 | 241 | 95 | 146 | 62 | 31 | 5 | 128 | 2 | 13 | 66.67% | 92.54% | 77.50% |
| Milestone 100, audit only | all | 241 | 110 | 131 | 65 | 43 | 2 | 116 | 2 | 13 | 60.19% | 97.01% | 74.29% |
| Milestone 100 | 1 | 241 | 23 | 218 | 20 | 3 | 47 | 156 | 0 | 15 | 86.96% | 29.85% | 44.44% |
| Milestone 100 | 3 | 241 | 54 | 187 | 43 | 11 | 24 | 148 | 0 | 15 | 79.63% | 64.18% | 71.07% |
| Milestone 100 | 5 | 241 | 74 | 167 | 55 | 19 | 12 | 140 | 0 | 15 | 74.32% | 82.09% | 78.01% |
| Milestone 100 | 10 | 241 | 95 | 146 | 64 | 29 | 3 | 130 | 2 | 13 | 68.82% | 95.52% | 80.00% |
| Milestone 100 | all | 241 | 105 | 136 | 65 | 38 | 2 | 121 | 2 | 13 | 63.11% | 97.01% | 76.47% |

<!-- end panel-unchanged -->

<!-- table panel-unchanged-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 37.33% |  | 41.79% |  | 39.44% |  |
| Shipped analyzer | mean over changes | 69.24% | 15 of 24 | 61.11% | 24 of 24 | 73.17% | 15 of 24 |
| Shipped analyzer | mean over repositories | 69.24% | 15 of 24 | 61.11% | 24 of 24 | 73.17% | 15 of 24 |
| Milestones 95 to 97 | all tests together | 60.19% |  | 97.01% |  | 74.29% |  |
| Milestones 95 to 97 | mean over changes | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 98 | all tests together | 60.19% |  | 97.01% |  | 74.29% |  |
| Milestone 98 | mean over changes | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 98 | mean over repositories | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 99 | all tests together | 60.19% |  | 97.01% |  | 74.29% |  |
| Milestone 99 | mean over changes | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 99 | mean over repositories | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 100, audit only | all tests together | 60.19% |  | 97.01% |  | 74.29% |  |
| Milestone 100, audit only | mean over changes | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 100, audit only | mean over repositories | 81.59% | 23 of 24 | 95.83% | 24 of 24 | 84.92% | 23 of 24 |
| Milestone 100 | all tests together | 63.11% |  | 97.01% |  | 76.47% |  |
| Milestone 100 | mean over changes | 81.97% | 23 of 24 | 95.83% | 24 of 24 | 85.38% | 23 of 24 |
| Milestone 100 | mean over repositories | 81.97% | 23 of 24 | 95.83% | 24 of 24 | 85.38% | 23 of 24 |

<!-- end panel-unchanged-averages -->

### Meridian panel, whole head

<!-- table panel-whole-head -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 258 | 17 | 241 | 17 | 0 | 67 | 159 | 0 | 15 | 100.00% | 20.24% | 33.66% |
| Shipped analyzer | 3 | 258 | 39 | 219 | 32 | 7 | 52 | 152 | 0 | 15 | 82.05% | 38.10% | 52.03% |
| Shipped analyzer | 5 | 258 | 52 | 206 | 38 | 14 | 46 | 145 | 0 | 15 | 73.08% | 45.24% | 55.88% |
| Shipped analyzer | 10 | 258 | 72 | 186 | 41 | 30 | 43 | 129 | 1 | 14 | 57.75% | 48.81% | 52.90% |
| Shipped analyzer | all | 258 | 94 | 164 | 45 | 47 | 39 | 112 | 2 | 13 | 48.91% | 53.57% | 51.14% |
| Milestones 95 to 97 | 1 | 258 | 24 | 234 | 24 | 0 | 60 | 159 | 0 | 15 | 100.00% | 28.57% | 44.44% |
| Milestones 95 to 97 | 3 | 258 | 58 | 200 | 51 | 7 | 33 | 152 | 0 | 15 | 87.93% | 60.71% | 71.83% |
| Milestones 95 to 97 | 5 | 258 | 78 | 180 | 66 | 12 | 18 | 147 | 0 | 15 | 84.62% | 78.57% | 81.48% |
| Milestones 95 to 97 | 10 | 258 | 105 | 153 | 78 | 26 | 6 | 133 | 1 | 14 | 75.00% | 92.86% | 82.98% |
| Milestones 95 to 97 | all | 258 | 127 | 131 | 82 | 43 | 2 | 116 | 2 | 13 | 65.60% | 97.62% | 78.47% |
| Milestone 98 | 1 | 258 | 24 | 234 | 24 | 0 | 60 | 159 | 0 | 15 | 100.00% | 28.57% | 44.44% |
| Milestone 98 | 3 | 258 | 58 | 200 | 51 | 7 | 33 | 152 | 0 | 15 | 87.93% | 60.71% | 71.83% |
| Milestone 98 | 5 | 258 | 78 | 180 | 66 | 12 | 18 | 147 | 0 | 15 | 84.62% | 78.57% | 81.48% |
| Milestone 98 | 10 | 258 | 105 | 153 | 78 | 26 | 6 | 133 | 1 | 14 | 75.00% | 92.86% | 82.98% |
| Milestone 98 | all | 258 | 127 | 131 | 82 | 43 | 2 | 116 | 2 | 13 | 65.60% | 97.62% | 78.47% |
| Milestone 99 | 1 | 258 | 24 | 234 | 24 | 0 | 60 | 159 | 0 | 15 | 100.00% | 28.57% | 44.44% |
| Milestone 99 | 3 | 258 | 58 | 200 | 51 | 7 | 33 | 152 | 0 | 15 | 87.93% | 60.71% | 71.83% |
| Milestone 99 | 5 | 258 | 78 | 180 | 66 | 12 | 18 | 147 | 0 | 15 | 84.62% | 78.57% | 81.48% |
| Milestone 99 | 10 | 258 | 105 | 153 | 78 | 26 | 6 | 133 | 1 | 14 | 75.00% | 92.86% | 82.98% |
| Milestone 99 | all | 258 | 127 | 131 | 82 | 43 | 2 | 116 | 2 | 13 | 65.60% | 97.62% | 78.47% |
| Milestone 100, audit only | 1 | 258 | 24 | 234 | 24 | 0 | 60 | 159 | 0 | 15 | 100.00% | 28.57% | 44.44% |
| Milestone 100, audit only | 3 | 258 | 58 | 200 | 51 | 7 | 33 | 152 | 0 | 15 | 87.93% | 60.71% | 71.83% |
| Milestone 100, audit only | 5 | 258 | 78 | 180 | 66 | 12 | 18 | 147 | 0 | 15 | 84.62% | 78.57% | 81.48% |
| Milestone 100, audit only | 10 | 258 | 105 | 153 | 78 | 26 | 6 | 133 | 1 | 14 | 75.00% | 92.86% | 82.98% |
| Milestone 100, audit only | all | 258 | 127 | 131 | 82 | 43 | 2 | 116 | 2 | 13 | 65.60% | 97.62% | 78.47% |
| Milestone 100 | 1 | 258 | 24 | 234 | 24 | 0 | 60 | 159 | 0 | 15 | 100.00% | 28.57% | 44.44% |
| Milestone 100 | 3 | 258 | 58 | 200 | 51 | 7 | 33 | 152 | 0 | 15 | 87.93% | 60.71% | 71.83% |
| Milestone 100 | 5 | 258 | 78 | 180 | 66 | 12 | 18 | 147 | 0 | 15 | 84.62% | 78.57% | 81.48% |
| Milestone 100 | 10 | 258 | 105 | 153 | 80 | 24 | 4 | 135 | 1 | 14 | 76.92% | 95.24% | 85.11% |
| Milestone 100 | all | 258 | 122 | 136 | 82 | 38 | 2 | 121 | 2 | 13 | 68.33% | 97.62% | 80.39% |

<!-- end panel-whole-head -->

<!-- table panel-whole-head-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 48.91% |  | 53.57% |  | 51.14% |  |
| Shipped analyzer | mean over changes | 76.41% | 17 of 24 | 64.76% | 24 of 24 | 76.07% | 17 of 24 |
| Shipped analyzer | mean over repositories | 76.41% | 17 of 24 | 64.76% | 24 of 24 | 76.07% | 17 of 24 |
| Milestones 95 to 97 | all tests together | 65.60% |  | 97.62% |  | 78.47% |  |
| Milestones 95 to 97 | mean over changes | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestones 95 to 97 | mean over repositories | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 98 | all tests together | 65.60% |  | 97.62% |  | 78.47% |  |
| Milestone 98 | mean over changes | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 98 | mean over repositories | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 99 | all tests together | 65.60% |  | 97.62% |  | 78.47% |  |
| Milestone 99 | mean over changes | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 99 | mean over repositories | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 100, audit only | all tests together | 65.60% |  | 97.62% |  | 78.47% |  |
| Milestone 100, audit only | mean over changes | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 100, audit only | mean over repositories | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 100 | all tests together | 68.33% |  | 97.62% |  | 80.39% |  |
| Milestone 100 | mean over changes | 85.24% | 24 of 24 | 97.92% | 24 of 24 | 87.71% | 24 of 24 |
| Milestone 100 | mean over repositories | 85.24% | 24 of 24 | 97.92% | 24 of 24 | 87.71% | 24 of 24 |

<!-- end panel-whole-head-averages -->

### Full history, unchanged tests

<!-- table history-unchanged -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 4,117 | 501 | 3,616 | 195 | 90 | 1,333 | 2,031 | 216 | 252 | 68.42% | 12.76% | 21.51% |
| Shipped analyzer | 3 | 4,117 | 921 | 3,196 | 354 | 209 | 1,174 | 1,912 | 358 | 110 | 62.88% | 23.17% | 33.86% |
| Shipped analyzer | 5 | 4,117 | 1,145 | 2,972 | 468 | 308 | 1,060 | 1,813 | 369 | 99 | 60.31% | 30.63% | 40.62% |
| Shipped analyzer | 10 | 4,117 | 1,539 | 2,578 | 676 | 478 | 852 | 1,643 | 385 | 83 | 58.58% | 44.24% | 50.41% |
| Shipped analyzer | all | 4,117 | 2,616 | 1,501 | 1,207 | 996 | 321 | 1,125 | 413 | 55 | 54.79% | 78.99% | 64.70% |
| Milestones 95 to 97 | 1 | 4,117 | 526 | 3,591 | 241 | 63 | 1,287 | 2,058 | 222 | 246 | 79.28% | 15.77% | 26.31% |
| Milestones 95 to 97 | 3 | 4,117 | 987 | 3,130 | 465 | 159 | 1,063 | 1,962 | 363 | 105 | 74.52% | 30.43% | 43.22% |
| Milestones 95 to 97 | 5 | 4,117 | 1,243 | 2,874 | 630 | 238 | 898 | 1,883 | 375 | 93 | 72.58% | 41.23% | 52.59% |
| Milestones 95 to 97 | 10 | 4,117 | 1,647 | 2,470 | 887 | 369 | 641 | 1,752 | 391 | 77 | 70.62% | 58.05% | 63.72% |
| Milestones 95 to 97 | all | 4,117 | 2,638 | 1,479 | 1,471 | 750 | 57 | 1,371 | 417 | 51 | 66.23% | 96.27% | 78.47% |
| Milestone 98 | 1 | 4,117 | 526 | 3,591 | 241 | 63 | 1,287 | 2,058 | 222 | 246 | 79.28% | 15.77% | 26.31% |
| Milestone 98 | 3 | 4,117 | 987 | 3,130 | 465 | 159 | 1,063 | 1,962 | 363 | 105 | 74.52% | 30.43% | 43.22% |
| Milestone 98 | 5 | 4,117 | 1,243 | 2,874 | 630 | 238 | 898 | 1,883 | 375 | 93 | 72.58% | 41.23% | 52.59% |
| Milestone 98 | 10 | 4,117 | 1,647 | 2,470 | 887 | 369 | 641 | 1,752 | 391 | 77 | 70.62% | 58.05% | 63.72% |
| Milestone 98 | all | 4,117 | 2,638 | 1,479 | 1,471 | 750 | 57 | 1,371 | 417 | 51 | 66.23% | 96.27% | 78.47% |
| Milestone 99 | 1 | 4,117 | 526 | 3,591 | 241 | 63 | 1,287 | 2,058 | 222 | 246 | 79.28% | 15.77% | 26.31% |
| Milestone 99 | 3 | 4,117 | 987 | 3,130 | 465 | 159 | 1,063 | 1,962 | 363 | 105 | 74.52% | 30.43% | 43.22% |
| Milestone 99 | 5 | 4,117 | 1,243 | 2,874 | 630 | 238 | 898 | 1,883 | 375 | 93 | 72.58% | 41.23% | 52.59% |
| Milestone 99 | 10 | 4,117 | 1,647 | 2,470 | 887 | 369 | 641 | 1,752 | 391 | 77 | 70.62% | 58.05% | 63.72% |
| Milestone 99 | all | 4,117 | 2,638 | 1,479 | 1,471 | 750 | 57 | 1,371 | 417 | 51 | 66.23% | 96.27% | 78.47% |
| Milestone 100, audit only | 1 | 4,117 | 526 | 3,591 | 241 | 63 | 1,287 | 2,058 | 222 | 246 | 79.28% | 15.77% | 26.31% |
| Milestone 100, audit only | 3 | 4,117 | 987 | 3,130 | 465 | 159 | 1,063 | 1,962 | 363 | 105 | 74.52% | 30.43% | 43.22% |
| Milestone 100, audit only | 5 | 4,117 | 1,243 | 2,874 | 630 | 238 | 898 | 1,883 | 375 | 93 | 72.58% | 41.23% | 52.59% |
| Milestone 100, audit only | 10 | 4,117 | 1,647 | 2,470 | 887 | 369 | 641 | 1,752 | 391 | 77 | 70.62% | 58.05% | 63.72% |
| Milestone 100, audit only | all | 4,117 | 2,639 | 1,478 | 1,471 | 751 | 57 | 1,370 | 417 | 51 | 66.20% | 96.27% | 78.45% |
| Milestone 100 | 1 | 4,117 | 526 | 3,591 | 241 | 63 | 1,287 | 2,058 | 222 | 246 | 79.28% | 15.77% | 26.31% |
| Milestone 100 | 3 | 4,117 | 987 | 3,130 | 465 | 159 | 1,063 | 1,962 | 363 | 105 | 74.52% | 30.43% | 43.22% |
| Milestone 100 | 5 | 4,117 | 1,243 | 2,874 | 630 | 238 | 898 | 1,883 | 375 | 93 | 72.58% | 41.23% | 52.59% |
| Milestone 100 | 10 | 4,117 | 1,647 | 2,470 | 889 | 367 | 639 | 1,754 | 391 | 77 | 70.78% | 58.18% | 63.86% |
| Milestone 100 | all | 4,117 | 2,634 | 1,483 | 1,471 | 746 | 57 | 1,375 | 417 | 51 | 66.35% | 96.27% | 78.56% |

<!-- end history-unchanged -->

<!-- table history-unchanged-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 54.79% |  | 78.99% |  | 64.70% |  |
| Shipped analyzer | mean over changes | 64.80% | 292 of 560 | 80.59% | 291 of 560 | 80.19% | 246 of 560 |
| Shipped analyzer | mean over repositories | 64.03% | 154 of 197 | 72.17% | 196 of 197 | 69.38% | 153 of 197 |
| Milestones 95 to 97 | all tests together | 66.23% |  | 96.27% |  | 78.47% |  |
| Milestones 95 to 97 | mean over changes | 75.08% | 311 of 560 | 94.34% | 291 of 560 | 86.90% | 279 of 560 |
| Milestones 95 to 97 | mean over repositories | 76.68% | 184 of 197 | 91.60% | 196 of 197 | 81.23% | 184 of 197 |
| Milestone 98 | all tests together | 66.23% |  | 96.27% |  | 78.47% |  |
| Milestone 98 | mean over changes | 75.08% | 311 of 560 | 94.34% | 291 of 560 | 86.90% | 279 of 560 |
| Milestone 98 | mean over repositories | 76.68% | 184 of 197 | 91.60% | 196 of 197 | 81.23% | 184 of 197 |
| Milestone 99 | all tests together | 66.23% |  | 96.27% |  | 78.47% |  |
| Milestone 99 | mean over changes | 75.08% | 311 of 560 | 94.34% | 291 of 560 | 86.90% | 279 of 560 |
| Milestone 99 | mean over repositories | 76.68% | 184 of 197 | 91.60% | 196 of 197 | 81.23% | 184 of 197 |
| Milestone 100, audit only | all tests together | 66.20% |  | 96.27% |  | 78.45% |  |
| Milestone 100, audit only | mean over changes | 75.08% | 311 of 560 | 94.34% | 291 of 560 | 86.89% | 279 of 560 |
| Milestone 100, audit only | mean over repositories | 76.67% | 184 of 197 | 91.60% | 196 of 197 | 81.23% | 184 of 197 |
| Milestone 100 | all tests together | 66.35% |  | 96.27% |  | 78.56% |  |
| Milestone 100 | mean over changes | 75.11% | 311 of 560 | 94.34% | 291 of 560 | 86.93% | 279 of 560 |
| Milestone 100 | mean over repositories | 76.71% | 184 of 197 | 91.60% | 196 of 197 | 81.28% | 184 of 197 |

<!-- end history-unchanged-averages -->

### Full history, whole head

<!-- table history-whole-head -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 4,365 | 518 | 3,847 | 228 | 75 | 1,547 | 2,046 | 215 | 254 | 75.25% | 12.85% | 21.94% |
| Shipped analyzer | 3 | 4,365 | 957 | 3,408 | 420 | 182 | 1,355 | 1,939 | 355 | 114 | 69.77% | 23.66% | 35.34% |
| Shipped analyzer | 5 | 4,365 | 1,187 | 3,178 | 544 | 277 | 1,231 | 1,844 | 366 | 103 | 66.26% | 30.65% | 41.91% |
| Shipped analyzer | 10 | 4,365 | 1,608 | 2,757 | 781 | 445 | 994 | 1,676 | 382 | 87 | 63.70% | 44.00% | 52.05% |
| Shipped analyzer | all | 4,365 | 2,861 | 1,504 | 1,451 | 996 | 324 | 1,125 | 414 | 55 | 59.30% | 81.75% | 68.74% |
| Milestones 95 to 97 | 1 | 4,365 | 537 | 3,828 | 265 | 51 | 1,510 | 2,070 | 221 | 248 | 83.86% | 14.93% | 25.35% |
| Milestones 95 to 97 | 3 | 4,365 | 1,015 | 3,350 | 521 | 135 | 1,254 | 1,986 | 359 | 110 | 79.42% | 29.35% | 42.86% |
| Milestones 95 to 97 | 5 | 4,365 | 1,277 | 3,088 | 695 | 211 | 1,080 | 1,910 | 371 | 98 | 76.71% | 39.15% | 51.85% |
| Milestones 95 to 97 | 10 | 4,365 | 1,716 | 2,649 | 990 | 338 | 785 | 1,783 | 388 | 81 | 74.55% | 55.77% | 63.81% |
| Milestones 95 to 97 | all | 4,365 | 2,883 | 1,482 | 1,715 | 750 | 60 | 1,371 | 418 | 51 | 69.57% | 96.62% | 80.90% |
| Milestone 98 | 1 | 4,365 | 537 | 3,828 | 265 | 51 | 1,510 | 2,070 | 221 | 248 | 83.86% | 14.93% | 25.35% |
| Milestone 98 | 3 | 4,365 | 1,015 | 3,350 | 521 | 135 | 1,254 | 1,986 | 359 | 110 | 79.42% | 29.35% | 42.86% |
| Milestone 98 | 5 | 4,365 | 1,277 | 3,088 | 695 | 211 | 1,080 | 1,910 | 371 | 98 | 76.71% | 39.15% | 51.85% |
| Milestone 98 | 10 | 4,365 | 1,716 | 2,649 | 990 | 338 | 785 | 1,783 | 388 | 81 | 74.55% | 55.77% | 63.81% |
| Milestone 98 | all | 4,365 | 2,883 | 1,482 | 1,715 | 750 | 60 | 1,371 | 418 | 51 | 69.57% | 96.62% | 80.90% |
| Milestone 99 | 1 | 4,365 | 537 | 3,828 | 265 | 51 | 1,510 | 2,070 | 221 | 248 | 83.86% | 14.93% | 25.35% |
| Milestone 99 | 3 | 4,365 | 1,015 | 3,350 | 521 | 135 | 1,254 | 1,986 | 359 | 110 | 79.42% | 29.35% | 42.86% |
| Milestone 99 | 5 | 4,365 | 1,277 | 3,088 | 695 | 211 | 1,080 | 1,910 | 371 | 98 | 76.71% | 39.15% | 51.85% |
| Milestone 99 | 10 | 4,365 | 1,716 | 2,649 | 990 | 338 | 785 | 1,783 | 388 | 81 | 74.55% | 55.77% | 63.81% |
| Milestone 99 | all | 4,365 | 2,883 | 1,482 | 1,715 | 750 | 60 | 1,371 | 418 | 51 | 69.57% | 96.62% | 80.90% |
| Milestone 100, audit only | 1 | 4,365 | 537 | 3,828 | 265 | 51 | 1,510 | 2,070 | 221 | 248 | 83.86% | 14.93% | 25.35% |
| Milestone 100, audit only | 3 | 4,365 | 1,015 | 3,350 | 521 | 135 | 1,254 | 1,986 | 359 | 110 | 79.42% | 29.35% | 42.86% |
| Milestone 100, audit only | 5 | 4,365 | 1,277 | 3,088 | 695 | 211 | 1,080 | 1,910 | 371 | 98 | 76.71% | 39.15% | 51.85% |
| Milestone 100, audit only | 10 | 4,365 | 1,716 | 2,649 | 990 | 338 | 785 | 1,783 | 388 | 81 | 74.55% | 55.77% | 63.81% |
| Milestone 100, audit only | all | 4,365 | 2,884 | 1,481 | 1,715 | 751 | 60 | 1,370 | 418 | 51 | 69.55% | 96.62% | 80.88% |
| Milestone 100 | 1 | 4,365 | 537 | 3,828 | 265 | 51 | 1,510 | 2,070 | 221 | 248 | 83.86% | 14.93% | 25.35% |
| Milestone 100 | 3 | 4,365 | 1,015 | 3,350 | 521 | 135 | 1,254 | 1,986 | 359 | 110 | 79.42% | 29.35% | 42.86% |
| Milestone 100 | 5 | 4,365 | 1,277 | 3,088 | 695 | 211 | 1,080 | 1,910 | 371 | 98 | 76.71% | 39.15% | 51.85% |
| Milestone 100 | 10 | 4,365 | 1,716 | 2,649 | 992 | 336 | 783 | 1,785 | 388 | 81 | 74.70% | 55.89% | 63.94% |
| Milestone 100 | all | 4,365 | 2,879 | 1,486 | 1,715 | 746 | 60 | 1,375 | 418 | 51 | 69.69% | 96.62% | 80.97% |

<!-- end history-whole-head -->

<!-- table history-whole-head-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 59.30% |  | 81.75% |  | 68.74% |  |
| Shipped analyzer | mean over changes | 67.85% | 308 of 560 | 82.19% | 299 of 560 | 81.30% | 262 of 560 |
| Shipped analyzer | mean over repositories | 68.13% | 162 of 197 | 73.83% | 196 of 197 | 70.74% | 161 of 197 |
| Milestones 95 to 97 | all tests together | 69.57% |  | 96.62% |  | 80.90% |  |
| Milestones 95 to 97 | mean over changes | 76.85% | 321 of 560 | 94.78% | 299 of 560 | 88.23% | 289 of 560 |
| Milestones 95 to 97 | mean over repositories | 78.64% | 186 of 197 | 92.04% | 196 of 197 | 82.82% | 186 of 197 |
| Milestone 98 | all tests together | 69.57% |  | 96.62% |  | 80.90% |  |
| Milestone 98 | mean over changes | 76.85% | 321 of 560 | 94.78% | 299 of 560 | 88.23% | 289 of 560 |
| Milestone 98 | mean over repositories | 78.64% | 186 of 197 | 92.04% | 196 of 197 | 82.82% | 186 of 197 |
| Milestone 99 | all tests together | 69.57% |  | 96.62% |  | 80.90% |  |
| Milestone 99 | mean over changes | 76.85% | 321 of 560 | 94.78% | 299 of 560 | 88.23% | 289 of 560 |
| Milestone 99 | mean over repositories | 78.64% | 186 of 197 | 92.04% | 196 of 197 | 82.82% | 186 of 197 |
| Milestone 100, audit only | all tests together | 69.55% |  | 96.62% |  | 80.88% |  |
| Milestone 100, audit only | mean over changes | 76.84% | 321 of 560 | 94.78% | 299 of 560 | 88.23% | 289 of 560 |
| Milestone 100, audit only | mean over repositories | 78.63% | 186 of 197 | 92.04% | 196 of 197 | 82.81% | 186 of 197 |
| Milestone 100 | all tests together | 69.69% |  | 96.62% |  | 80.97% |  |
| Milestone 100 | mean over changes | 76.87% | 321 of 560 | 94.78% | 299 of 560 | 88.27% | 289 of 560 |
| Milestone 100 | mean over repositories | 78.68% | 186 of 197 | 92.04% | 196 of 197 | 82.87% | 186 of 197 |

<!-- end history-whole-head-averages -->

An average leaves out a change or a repository without a defined value. The column Defined says how many are left.

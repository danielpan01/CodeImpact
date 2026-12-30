# Protection resolution v1 · all budgets, changes and test IDs

Generated tables of [the study](README.md). All populations are development data with draft source labels. No human
has reviewed them. The [recount](../../scripts/recount_protection_resolution.py) fills and checks this page.

An arrow shows milestone 98 and then this study. One value means no difference.

## Changed recommendations

Every test that leaves or enters the first K of a change under the rule. K is `all` without a budget. A test that enters
moved up because another one was withdrawn. The study adds no test.

<!-- table recommendations -->

None.

<!-- end recommendations -->

Repositories with a withdrawn test:

<!-- table gains -->

None.

<!-- end gains -->

All totals, and the same without the repository that loses the most unaffected picks:

<!-- table largest -->

| Population | Repositories | Withdrawn | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | all | 0 | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Meridian panel, 24 projects | all | 0 | 65 | 43 | 2 | 116 | 2 | 60.19% | 97.01% | 74.29% |
| Full history, 560 changes | all | 0 | 1471 | 750 | 57 | 1371 | 417 | 66.23% | 96.27% | 78.47% |

<!-- end largest -->

## Diagnosis, if other test files changed nothing

No order adopts these changes. They show what would leave if other test files left the captured modules as they found
them. An arrow shows milestone 98 and then the diagnosis.

<!-- table diagnosis-budgets -->

| Population | Tests | K | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Vantage, 24 projects | unchanged | 1 | 16 | 7 | 80 | 147 | 0 | 69.57% | 16.67% | 26.89% |
| Vantage, 24 projects | unchanged | 3 | 38 | 23 | 58 | 131 | 0 | 62.30% | 39.58% | 48.41% |
| Vantage, 24 projects | unchanged | 5 | 59 | 35 | 37 | 119 | 0 | 62.77% | 61.46% | 62.11% |
| Vantage, 24 projects | unchanged | 10 | 83 | 58 | 13 | 96 | 0 | 58.87% | 86.46% | 70.04% |
| Vantage, 24 projects | unchanged | all | 89 | 68 | 7 | 86 | 0 | 56.69% | 92.71% | 70.36% |
| Vantage, 24 projects | whole head | 1 | 21 | 2 | 99 | 152 | 0 | 91.30% | 17.50% | 29.37% |
| Vantage, 24 projects | whole head | 3 | 46 | 16 | 74 | 138 | 0 | 74.19% | 38.33% | 50.55% |
| Vantage, 24 projects | whole head | 5 | 70 | 26 | 50 | 128 | 0 | 72.92% | 58.33% | 64.81% |
| Vantage, 24 projects | whole head | 10 | 101 | 55 | 19 | 99 | 0 | 64.74% | 84.17% | 73.19% |
| Vantage, 24 projects | whole head | all | 113 | 68 | 7 | 86 | 0 | 62.43% | 94.17% | 75.08% |
| Meridian panel, 24 projects | unchanged | 1 | 20 | 3 | 47 | 156 | 0 | 86.96% | 29.85% | 44.44% |
| Meridian panel, 24 projects | unchanged | 3 | 43 | 11 | 24 | 148 | 0 | 79.63% | 64.18% | 71.07% |
| Meridian panel, 24 projects | unchanged | 5 | 55 → 57 | 19 → 17 | 12 → 10 | 140 → 142 | 0 | 74.32% → 77.03% | 82.09% → 85.07% | 78.01% → 80.85% |
| Meridian panel, 24 projects | unchanged | 10 | 62 → 64 | 31 → 27 | 5 → 3 | 128 → 132 | 2 | 66.67% → 70.33% | 92.54% → 95.52% | 77.50% → 81.01% |
| Meridian panel, 24 projects | unchanged | all | 65 | 43 → 33 | 2 | 116 → 126 | 2 | 60.19% → 66.33% | 97.01% | 74.29% → 78.79% |
| Meridian panel, 24 projects | whole head | 1 | 24 | 0 | 60 | 159 | 0 | 100.00% | 28.57% | 44.44% |
| Meridian panel, 24 projects | whole head | 3 | 51 | 7 | 33 | 152 | 0 | 87.93% | 60.71% | 71.83% |
| Meridian panel, 24 projects | whole head | 5 | 66 → 68 | 12 → 10 | 18 → 16 | 147 → 149 | 0 | 84.62% → 87.18% | 78.57% → 80.95% | 81.48% → 83.95% |
| Meridian panel, 24 projects | whole head | 10 | 78 → 80 | 26 → 22 | 6 → 4 | 133 → 137 | 1 | 75.00% → 78.43% | 92.86% → 95.24% | 82.98% → 86.02% |
| Meridian panel, 24 projects | whole head | all | 82 | 43 → 33 | 2 | 116 → 126 | 2 | 65.60% → 71.30% | 97.62% | 78.47% → 82.41% |
| Full history, 560 changes | unchanged | 1 | 241 | 63 | 1287 | 2058 | 222 | 79.28% | 15.77% | 26.31% |
| Full history, 560 changes | unchanged | 3 | 465 | 159 | 1063 | 1962 | 363 | 74.52% | 30.43% | 43.22% |
| Full history, 560 changes | unchanged | 5 | 630 → 632 | 238 → 236 | 898 → 896 | 1883 → 1885 | 375 | 72.58% → 72.81% | 41.23% → 41.36% | 52.59% → 52.75% |
| Full history, 560 changes | unchanged | 10 | 887 → 889 | 369 → 365 | 641 → 639 | 1752 → 1756 | 391 | 70.62% → 70.89% | 58.05% → 58.18% | 63.72% → 63.91% |
| Full history, 560 changes | unchanged | all | 1471 | 750 → 740 | 57 | 1371 → 1381 | 417 | 66.23% → 66.53% | 96.27% | 78.47% → 78.68% |
| Full history, 560 changes | whole head | 1 | 265 | 51 | 1510 | 2070 | 221 | 83.86% | 14.93% | 25.35% |
| Full history, 560 changes | whole head | 3 | 521 | 135 | 1254 | 1986 | 359 | 79.42% | 29.35% | 42.86% |
| Full history, 560 changes | whole head | 5 | 695 → 697 | 211 → 209 | 1080 → 1078 | 1910 → 1912 | 371 | 76.71% → 76.93% | 39.15% → 39.27% | 51.85% → 52.00% |
| Full history, 560 changes | whole head | 10 | 990 → 992 | 338 → 334 | 785 → 783 | 1783 → 1787 | 388 | 74.55% → 74.81% | 55.77% → 55.89% | 63.81% → 63.98% |
| Full history, 560 changes | whole head | all | 1715 | 750 → 740 | 60 | 1371 → 1381 | 418 | 69.57% → 69.86% | 96.62% | 80.90% → 81.09% |

<!-- end diagnosis-budgets -->

Every test that would leave or enter the first K:

<!-- table diagnosis-recommendations -->

| Change | Tests | K | Effect | Label | Test |
| --- | --- | --- | --- | --- | --- |
| `meridian_046` | unchanged | 3 | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | unchanged | 3 | enters | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | unchanged | 5 | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | unchanged | 5 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | unchanged | 5 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | unchanged | 5 | enters | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | unchanged | 5 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_failure` |
| `meridian_046` | unchanged | 5 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_success` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` |
| `meridian_046` | unchanged | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | unchanged | 10 | enters | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | unchanged | 10 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_failure` |
| `meridian_046` | unchanged | 10 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_success` |
| `meridian_046` | unchanged | 10 | enters | unaffected | `tests/test_new_features.py::TestNewFeatures.test_auto_resume` |
| `meridian_046` | unchanged | 10 | enters | unaffected | `tests/test_new_features.py::TestNewFeatures.test_download_media_success` |
| `meridian_046` | unchanged | 10 | enters | unaffected | `tests/test_new_features.py::TestNewFeatures.test_scrape_with_media_download` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestUtilities.test_date_format` |
| `meridian_046` | unchanged | all | leaves | unaffected | `tests/test_basic.py::TestUtilities.test_url_encoding` |
| `meridian_046` | whole head | 3 | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | whole head | 3 | enters | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | whole head | 5 | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | whole head | 5 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | whole head | 5 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | whole head | 5 | enters | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | whole head | 5 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_failure` |
| `meridian_046` | whole head | 5 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_success` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` |
| `meridian_046` | whole head | 10 | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | whole head | 10 | enters | unaffected | `tests/test_basic.py::TestTwitterScraper.test_scrape_tweets_returns_list` |
| `meridian_046` | whole head | 10 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_failure` |
| `meridian_046` | whole head | 10 | enters | affected | `tests/test_basic.py::TestTwitterScraper.test_setup_driver_success` |
| `meridian_046` | whole head | 10 | enters | unaffected | `tests/test_new_features.py::TestNewFeatures.test_auto_resume` |
| `meridian_046` | whole head | 10 | enters | unaffected | `tests/test_new_features.py::TestNewFeatures.test_download_media_success` |
| `meridian_046` | whole head | 10 | enters | unaffected | `tests/test_new_features.py::TestNewFeatures.test_scrape_with_media_download` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestUtilities.test_date_format` |
| `meridian_046` | whole head | all | leaves | unaffected | `tests/test_basic.py::TestUtilities.test_url_encoding` |

<!-- end diagnosis-recommendations -->

## Tests with a proof that stay

Protected tests with an accepted avoidance proof of at least one method. The columns of the two milestones show what
each method says. `not asked` means that something else already keeps the test. The last column lists every open
obligation.

<!-- table kept -->

| Change | Test | Label | Milestone 96 | Milestone 98 | Reason | Open |
| --- | --- | --- | --- | --- | --- | --- |
| `vantage_339` | `tests/test_analytics.py::AnalyticsTests.test_empty` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test__dict` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_array_sep` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_bug_144` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_commutativity` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_decimal` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_dict_decoder` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_dump` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_exceptions` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_inline_dict` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_ordered` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `arg_timezone` | `tests/test_api.py::test_tuple` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/decoding_test.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `cachetools_locked` | `tests/test_method.py::CachedMethodTest.test_locked_nocache` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `cachetools_locked` | `tests/test_method.py::CachedMethodTest.test_nocache` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `control-plugin` | `spec/test_reads.py::TestReading.test_module_name` | uncertain | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `control-plugin` | `spec/test_reads.py::TestReading.test_parse` | uncertain | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `control-plugin` | `spec/test_reads.py::TestReading.test_read` | uncertain | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `dagflow_jitter` | `tests/test_graph.py::test_edge_to_unknown_node_is_rejected` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `dagflow_jitter` | `tests/test_graph.py::test_roots_leaves_and_neighbours` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `dagflow_jitter` | `tests/test_graph.py::test_subgraph_keeps_only_required_nodes` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `dagflow_jitter` | `tests/test_graph.py::test_subgraph_rejects_unknown_target` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `dispatch-constructor` | `tests/test_client.py::test_use` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `humanize_companions` | `tests/test_number.py::test_fractional` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `humanize_companions` | `tests/test_number.py::test_intword_powers` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `humanize_companions` | `tests/test_lists.py::test_natural_list` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `humanize_private` | `tests/test_number.py::test_fractional` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `humanize_private` | `tests/test_number.py::test_intword_powers` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `humanize_private` | `tests/test_lists.py::test_natural_list` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `init_companions` | `tests/test_number.py::test_fractional` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `init_companions` | `tests/test_number.py::test_intword_powers` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `init_companions` | `tests/test_lists.py::test_natural_list` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `life_cascade` | `tests/test_event_query.py::test_print_event_cascade_empty_log` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; other test modules: tests/test_event.py in base and head and 2 more; provenance: no study saved the place of the doubt |
| `life_number` | `tests/test_elements.py::TypeOfAddressTestCase.test_decode_invalid_extension` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/test_codecs.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `life_number` | `tests/test_elements.py::TypeOfAddressTestCase.test_decode_invalid_npi` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/test_codecs.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `life_number` | `tests/test_elements.py::TypeOfAddressTestCase.test_unknown` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; start options: base tox.ini: tox; head tox.ini: tox; other test modules: tests/test_codecs.py in base and head and 1 more; provenance: no study saved the place of the doubt |
| `meridian_046` | `tests/test_basic.py::TestScrapeWithDateRange.test_scrape_with_date_range_no_driver` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_custom_values` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_init_default_values` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_login_with_token` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_login_without_token` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_quit_with_driver` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_quit_with_no_driver` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestTwitterScraper.test_save_to_csv` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_date_format` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_046` | `tests/test_basic.py::TestUtilities.test_url_encoding` | unaffected | avoid | avoid | other test modules: tests/test_new_features.py in base and head | other test modules: tests/test_new_features.py in base and head |
| `meridian_246` | `tests/test_recognizer.py::test_check_string_group` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; other test modules: tests/test_strf_codes.py in base and head; provenance: no study saved the place of the doubt |
| `meridian_246` | `tests/test_recognizer.py::test_retrieve_unmatched` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; other test modules: tests/test_strf_codes.py in base and head; provenance: no study saved the place of the doubt |
| `meridian_246` | `tests/test_recognizer.py::test_split_format_components` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; other test modules: tests/test_strf_codes.py in base and head; provenance: no study saved the place of the doubt |
| `polite_headers` | `tests/test_package.py::test_version_matches_the_installed_metadata` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `polite_headers` | `tests/test_pagination.py::test_items_key_none_uses_payload_as_list` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `polite_headers` | `tests/test_pagination.py::test_max_pages_safety_valve` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `polite_headers` | `tests/test_pagination.py::test_paginate_cursor_follows_next_until_gone` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `polite_headers` | `tests/test_pagination.py::test_paginate_offset_stops_on_empty_page_at_exact_multiple` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `polite_headers` | `tests/test_pagination.py::test_paginate_offset_stops_on_short_page` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `prism_299` | `test/test_dryable.py::test_decorator_leaves_docstring_intact_issue_2` | unaffected | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; other test modules: test/test_multiple_projects_separated_by_labels.py in base and head; provenance: no study saved the place of the doubt |
| `riprova_timeout` | `tests/async_retrier_test.py::test_async_retrier_assestion_error` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion, unmatched change | protection reasons: also kept for: resource exhaustion, unmatched change; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `tomli_mapping` | `tests/test_style.py::test_empty_doc` | unaffected | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `transfer-exit-conftest` | `tests/test_client.py::test_attempt` | uncertain | avoid | not asked | protection reasons: also kept for: unmatched change | protection reasons: also kept for: unmatched change; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |
| `transfer-exit-over_limit` | `tests/test_client.py::test_attempt` | uncertain | avoid | not asked | protection reasons: also kept for: resource exhaustion | protection reasons: also kept for: resource exhaustion; settings: missing: no captured configuration in base and head; provenance: no study saved the place of the doubt; stop: no captured configuration: base: no rule settles it; stop: no captured configuration: head: no rule settles it |

<!-- end kept -->

## Changes with a protected test

Protected counts the unchanged tests that milestone 98 selects and an older study protects. The other amounts belong
to all tests of the change.

### By change, unchanged tests

<!-- table changes-unchanged -->

| Change | Repository | Protected | Withdrawn | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vantage_060` | arscera/parazun-cli | 4 | 0 | 2 | 6 | 0 | 3 | 0 | 25.00% | 100.00% | 40.00% |
| `vantage_061` | modulus-sa/abcmd | 15 | 0 | 14 | 1 | 0 | 2 | 0 | 93.33% | 100.00% | 96.55% |
| `vantage_109` | ntamas/aio-usb-hotplug | 6 | 0 | 6 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `vantage_110` | octoenergy/s3migrate | 3 | 0 | 2 | 2 | 0 | 1 | 0 | 50.00% | 100.00% | 66.67% |
| `vantage_150` | reamerlabs/reamer-research-mcp | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 50.00% | 100.00% | 66.67% |
| `vantage_308` | clayman083/config | 6 | 0 | 6 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| `vantage_339` | brajesh31-dev/InsightNexus | 1 | 0 | 4 | 1 | 0 | 4 | 0 | 80.00% | 100.00% | 88.89% |
| `vantage_341` | scolby33/easy_config | 9 | 0 | 8 | 1 | 0 | 6 | 0 | 88.89% | 100.00% | 94.12% |
| `vantage_344` | BleedingCodes/lumen-lang | 11 | 0 | 9 | 2 | 0 | 1 | 0 | 81.82% | 100.00% | 90.00% |
| `vantage_349` | crowdcomms/grip-python | 1 | 0 | 0 | 1 | 1 | 10 | 0 | 0.00% | 0.00% | 0.00% |
| `arg_bencode` | idlesign/torrentool | 7 | 0 | 1 | 1 | 0 | 13 | 6 | 50.00% | 100.00% | 66.67% |
| `arg_config` | florianmahner/tomlparse | 6 | 0 | 6 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `arg_timezone` | uiri/toml | 21 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |
| `arg_tokens` | microsoft/localizationkit | 1 | 0 | 1 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_adapter` | simon-weber/gpsoauth | 4 | 0 | 1 | 2 | 0 | 2 | 2 | 33.33% | 100.00% | 50.00% |
| `atlas_admin` | inueni/django-subadmin | 12 | 0 | 5 | 7 | 0 | 0 | 0 | 41.67% | 100.00% | 58.82% |
| `atlas_endpoint` | DreamLab/AsyncOpenStackClient | 1 | 0 | 1 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_freezer` | pytest-dev/pytest-freezer | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_inject` | xlevus/python-diana | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_join` | Tadaboody/good_smell | 4 | 0 | 2 | 2 | 0 | 1 | 0 | 50.00% | 100.00% | 66.67% |
| `atlas_learn` | jacobkrantz/Simple-HOHMM | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_limits` | dolong2110/long-banking-system | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_loaders` | wojole/pytest-testconfig | 3 | 0 | 3 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_matrix` | GeoStat-Framework/pentapy | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_padding` | thrift-labs/thrift-fmt | 10 | 0 | 4 | 6 | 0 | 2 | 0 | 40.00% | 100.00% | 57.14% |
| `atlas_processor` | miguelteixeiraa/crinkle | 5 | 0 | 5 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_profiler` | duboviy/pybenchmark | 10 | 0 | 1 | 9 | 0 | 0 | 0 | 10.00% | 100.00% | 18.18% |
| `atlas_send` | frankV/flask-sendgrid | 11 | 0 | 5 | 6 | 0 | 0 | 0 | 45.45% | 100.00% | 62.50% |
| `atlas_template` | 12rambau/pytest-copie | 9 | 0 | 9 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_wrapped` | paulroujansky/pydeco | 9 | 0 | 1 | 5 | 0 | 0 | 3 | 16.67% | 100.00% | 28.57% |
| `backoff_giveup` | litl/backoff | 29 | 0 | 30 | 5 | 0 | 22 | 0 | 85.71% | 100.00% | 92.31% |
| `backoff_limits` | litl/backoff | 57 | 0 | 50 | 9 | 0 | 0 | 0 | 84.75% | 100.00% | 91.74% |
| `batch_factory` | podio/valideer | 62 | 0 | 10 | 52 | 0 | 0 | 0 | 16.13% | 100.00% | 27.78% |
| `cachetools_locked` | tkem/cachetools | 17 | 0 | 10 | 9 | 0 | 20 | 0 | 52.63% | 100.00% | 68.97% |
| `cell-async` | historical examples | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| `cell-clock` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-clock_unknown` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-depleted` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-escape` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-hook` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-invalid_0` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-invalid_1` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-limit_rebound` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-opaque` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-order` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-rebound` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-setup_only` | historical examples | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| `cell-too_many` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `control-plugin` | historical examples | 3 | 0 | 0 | 0 | 0 | 0 | 3 | undefined | undefined | undefined |
| `control-test_hook` | historical examples | 3 | 0 | 0 | 0 | 0 | 0 | 3 | undefined | undefined | undefined |
| `dagflow_jitter` | Akshay-Sonare/dagflow | 62 | 0 | 46 | 16 | 0 | 0 | 0 | 74.19% | 100.00% | 85.19% |
| `dispatch-alias` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-conditional` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-constructor` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `dispatch-created` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `dispatch-driver` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-flag` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-import` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-missing_0` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-missing_1` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-opaque` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-ordinary` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `dispatch-partial` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-receiver` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-timeout` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-undriven` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `helper_lexer` | nginxinc/crossplane | 24 | 0 | 34 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `helper_poyo` | hackebrot/poyo | 2 | 0 | 2 | 0 | 0 | 22 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_034` | mityax/rustimport | 4 | 0 | 4 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_037` | vdmit11/sentinel-value | 5 | 0 | 4 | 1 | 0 | 7 | 0 | 80.00% | 100.00% | 88.89% |
| `horizon_048` | FriendlyCaptcha/friendly-captcha-python | 9 | 0 | 7 | 1 | 0 | 1 | 1 | 87.50% | 100.00% | 93.33% |
| `horizon_096` | abilian/flask-vite | 2 | 0 | 2 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_129` | xga0/contraction_fix | 11 | 0 | 10 | 1 | 0 | 1 | 0 | 90.91% | 100.00% | 95.24% |
| `horizon_130` | sphinx-extensions2/sphinx-autodoc2 | 7 | 0 | 2 | 5 | 0 | 0 | 0 | 28.57% | 100.00% | 44.44% |
| `horizon_137` | JSS95/curvesimilarities | 2 | 0 | 2 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_174` | softwareTestingResearch/pytest-ranking | 16 | 0 | 13 | 2 | 0 | 0 | 1 | 86.67% | 100.00% | 92.86% |
| `horizon_189` | novakmi/pytest-pexpect | 2 | 0 | 2 | 0 | 4 | 1 | 0 | 100.00% | 33.33% | 50.00% |
| `horizon_234` | plasma-umass/pytest-cleanslate | 1 | 0 | 1 | 4 | 1 | 9 | 0 | 20.00% | 50.00% | 28.57% |
| `horizon_295` | dsal3389/cdi | 12 | 0 | 1 | 11 | 0 | 4 | 0 | 8.33% | 100.00% | 15.38% |
| `horizon_297` | maciej-gol/pytest-bisect-tests | 2 | 0 | 2 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_339` | alpsakaci/dino | 9 | 0 | 4 | 5 | 0 | 4 | 0 | 44.44% | 100.00% | 61.54% |
| `httpx_retry_sleep` | will-ockmore/httpx-retries | 4 | 0 | 50 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| `humanize_companions` | python-humanize/humanize (projection) | 41 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| `humanize_private` | python-humanize/humanize | 40 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| `init_companions` | python-humanize/humanize (projection) | 40 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| `life_cascade` | enricostara/eventure | 3 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| `life_collector` | ByteInternet/elasticmetrics | 7 | 0 | 7 | 0 | 0 | 13 | 0 | 100.00% | 100.00% | 100.00% |
| `life_connector` | night-crawler/async-fetcher | 11 | 0 | 7 | 0 | 0 | 11 | 4 | 100.00% | 100.00% | 100.00% |
| `life_datasets` | SuryaThiru/mlgauge | 18 | 0 | 3 | 15 | 0 | 4 | 0 | 16.67% | 100.00% | 28.57% |
| `life_device` | SeraphicCorp/py-switchbot-api | 6 | 0 | 1 | 5 | 0 | 0 | 0 | 16.67% | 100.00% | 28.57% |
| `life_epoch` | OctaveLauby/olutils | 1 | 0 | 1 | 1 | 0 | 30 | 0 | 50.00% | 100.00% | 66.67% |
| `life_feed` | lukasschwab/arxiv.py | 22 | 0 | 22 | 1 | 0 | 2 | 0 | 95.65% | 100.00% | 97.78% |
| `life_fields` | shosca/django-rest-dataclasses | 17 | 0 | 17 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| `life_hashing` | rayanht/paprika | 13 | 0 | 1 | 12 | 0 | 9 | 0 | 7.69% | 100.00% | 14.29% |
| `life_hub` | anka-afk/astrbot_sowing_discord | 3 | 0 | 1 | 4 | 0 | 17 | 0 | 20.00% | 100.00% | 33.33% |
| `life_number` | syenchuk/smspdudecoder | 3 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| `life_orders` | danpaquin/coinbasepro-python | 11 | 0 | 2 | 3 | 0 | 8 | 6 | 40.00% | 100.00% | 57.14% |
| `life_registry` | orsinium-labs/astypes | 4 | 0 | 3 | 0 | 1 | 4 | 1 | 100.00% | 75.00% | 85.71% |
| `life_representation` | chrisbouchard/easyrepr | 9 | 0 | 8 | 1 | 0 | 0 | 0 | 88.89% | 100.00% | 94.12% |
| `life_results` | devolo/adaptavist | 6 | 0 | 1 | 5 | 0 | 30 | 0 | 16.67% | 100.00% | 28.57% |
| `life_timers` | paquiteau/hydra-callbacks | 1 | 0 | 1 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `life_tokens` | Poio-NLP/pressagio | 4 | 0 | 2 | 2 | 1 | 27 | 0 | 50.00% | 66.67% | 57.14% |
| `life_weights` | Hackathonners/vania | 4 | 0 | 3 | 1 | 0 | 2 | 0 | 75.00% | 100.00% | 85.71% |
| `life_workers` | lambdapioneer/busybee | 2 | 0 | 2 | 0 | 0 | 28 | 0 | 100.00% | 100.00% | 100.00% |
| `maps_quota` | googlemaps/google-maps-services-python | 98 | 0 | 82 | 13 | 0 | 0 | 3 | 86.32% | 100.00% | 92.66% |
| `meridian_025` | anarkiwi/vesselasid | 3 | 0 | 4 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_026` | datakortet/dkjason | 1 | 0 | 3 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_038` | mosparo/django-integration | 6 | 0 | 5 | 1 | 0 | 7 | 0 | 83.33% | 100.00% | 90.91% |
| `meridian_046` | DhaniAAA/panen-tweet | 18 | 0 | 4 | 14 | 0 | 0 | 0 | 22.22% | 100.00% | 36.36% |
| `meridian_051` | ozan2003/dfa | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_132` | python-formate/astatine | 1 | 0 | 1 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_162` | ahojukka5/Dijkstra | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_232` | MeGaNeKoS/logveil | 4 | 0 | 4 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_246` | marataj/strf_hint | 5 | 0 | 1 | 4 | 0 | 5 | 0 | 20.00% | 100.00% | 33.33% |
| `meridian_271` | egormkn/run-in-subdirectory | 7 | 0 | 7 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_300` | pykit3/k3ut | 5 | 0 | 5 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_351` | lifeomic/logging-py | 5 | 0 | 5 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_352` | vanandrew/memori | 17 | 0 | 1 | 14 | 0 | 0 | 2 | 6.67% | 100.00% | 12.50% |
| `meridian_356` | szikszail/yamltopy | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `pkg_normality` | pudo/normality | 5 | 0 | 6 | 3 | 0 | 17 | 0 | 66.67% | 100.00% | 80.00% |
| `pkg_references` | davisd/python-scriptures | 7 | 0 | 7 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| `polite_headers` | ferinazumaDEV/politeclient | 84 | 0 | 49 | 36 | 0 | 0 | 0 | 57.65% | 100.00% | 73.13% |
| `prism_027` | zxibizz/django-raw-sugar | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_054` | marius92mc/github-stargazers | 8 | 0 | 8 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_072` | HeyFireHQ/llm-tool | 7 | 0 | 7 | 0 | 1 | 3 | 0 | 100.00% | 87.50% | 93.33% |
| `prism_145` | dgzlopes/tcp-latency | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_159` | GeorgesAlkhouri/l3wtransformer | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_165` | theno/utlz | 6 | 0 | 2 | 6 | 0 | 0 | 0 | 25.00% | 100.00% | 40.00% |
| `prism_239` | Yelp/named_decorator | 4 | 0 | 4 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_242` | jon-edward/py-telegram-notifier | 5 | 0 | 6 | 0 | 2 | 4 | 0 | 100.00% | 75.00% | 85.71% |
| `prism_278` | alexk307/cache_deco | 8 | 0 | 4 | 0 | 0 | 5 | 4 | 100.00% | 100.00% | 100.00% |
| `prism_299` | haarcuba/dryable | 4 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |
| `prism_306` | monomonedula/nvelope | 10 | 0 | 6 | 4 | 0 | 0 | 0 | 60.00% | 100.00% | 75.00% |
| `prism_310` | nicfit/Parcyl | 4 | 0 | 0 | 4 | 8 | 1 | 0 | 0.00% | 0.00% | 0.00% |
| `prism_320` | robhowley/lambda-warmer-py | 3 | 0 | 1 | 2 | 0 | 2 | 0 | 33.33% | 100.00% | 50.00% |
| `recv_document` | chireiden/python-ass | 1 | 0 | 1 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `recv_nested` | remigermain/nested-multipart-parser | 16 | 0 | 16 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| `recv_number` | tusharsadhwani/json5kit | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `retry-broken_new` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-broken_old` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-choice` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-decorated` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-dispatch_new` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-dispatch_old` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-hook` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-not_awaited` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-opaque` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-rebound` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-shadow` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-timeout` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-unbounded` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-unknown` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-wrong_sleep` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `riprova_timeout` | h2non/riprova | 6 | 0 | 9 | 6 | 0 | 41 | 0 | 60.00% | 100.00% | 75.00% |
| `rtry_context` | tsv1/rtry | 83 | 0 | 50 | 33 | 0 | 0 | 0 | 60.24% | 100.00% | 75.19% |
| `safe_encode` | pohmelie/pytest-automock | 14 | 0 | 14 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `safe_register` | strongbugman/apiman | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| `safe_urls` | coala/git-url-parse | 2 | 0 | 2 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `safe_user` | walison17/django-rest-firebase-auth | 7 | 0 | 1 | 6 | 0 | 6 | 0 | 14.29% | 100.00% | 25.00% |
| `safe_wait` | mpyatishev/aioevents | 1 | 0 | 1 | 0 | 0 | 5 | 0 | 100.00% | 100.00% | 100.00% |
| `scope_color` | borntyping/python-colorlog | 14 | 0 | 1 | 13 | 0 | 17 | 0 | 7.14% | 100.00% | 13.33% |
| `scrapedo_hooks` | svdC1/scrape-do-python | 42 | 0 | 20 | 46 | 0 | 0 | 9 | 30.30% | 100.00% | 46.51% |
| `sem_binary` | AndrewSpittlemeister/bytechomp | 3 | 0 | 3 | 0 | 0 | 45 | 0 | 100.00% | 100.00% | 100.00% |
| `sem_bookmarks` | evilmarty/safari-bookmarks-cli | 22 | 0 | 11 | 9 | 0 | 18 | 6 | 55.00% | 100.00% | 70.97% |
| `sem_fixtures` | jllorencetti/pytest-deadfixtures | 27 | 0 | 22 | 5 | 0 | 0 | 0 | 81.48% | 100.00% | 89.80% |
| `sem_graphql` | flavors/django-graphql-extensions | 5 | 0 | 5 | 0 | 0 | 17 | 0 | 100.00% | 100.00% | 100.00% |
| `sem_head` | santinic/pampy | 2 | 0 | 5 | 1 | 0 | 38 | 0 | 83.33% | 100.00% | 90.91% |
| `sem_parser` | OleksandrZhydyk/FastAPI-SQLAlchemy-Filters | 22 | 0 | 19 | 3 | 4 | 0 | 0 | 86.36% | 82.61% | 84.44% |
| `sem_task` | cjrh/aiorun | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `tomli_mapping` | hukkin/tomli-w | 22 | 0 | 21 | 1 | 0 | 0 | 0 | 95.45% | 100.00% | 97.67% |
| `tornado_status` | wpjunior/tornado-retry-client | 4 | 0 | 11 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| `transfer-exit-conftest` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-exit-over_limit` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-setup-hidden` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-setup-mixed` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-setup-overwrite` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |

<!-- end changes-unchanged -->

### By change, whole head

<!-- table changes-whole-head -->

| Change | Repository | Protected | Withdrawn | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vantage_060` | arscera/parazun-cli | 4 | 0 | 4 | 6 | 0 | 3 | 0 | 40.00% | 100.00% | 57.14% |
| `vantage_061` | modulus-sa/abcmd | 15 | 0 | 15 | 1 | 0 | 2 | 0 | 93.75% | 100.00% | 96.77% |
| `vantage_109` | ntamas/aio-usb-hotplug | 6 | 0 | 8 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `vantage_110` | octoenergy/s3migrate | 3 | 0 | 3 | 2 | 0 | 1 | 0 | 60.00% | 100.00% | 75.00% |
| `vantage_150` | reamerlabs/reamer-research-mcp | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 50.00% | 100.00% | 66.67% |
| `vantage_308` | clayman083/config | 6 | 0 | 6 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| `vantage_339` | brajesh31-dev/InsightNexus | 1 | 0 | 4 | 1 | 0 | 4 | 0 | 80.00% | 100.00% | 88.89% |
| `vantage_341` | scolby33/easy_config | 9 | 0 | 8 | 1 | 0 | 6 | 0 | 88.89% | 100.00% | 94.12% |
| `vantage_344` | BleedingCodes/lumen-lang | 11 | 0 | 9 | 2 | 0 | 1 | 0 | 81.82% | 100.00% | 90.00% |
| `vantage_349` | crowdcomms/grip-python | 1 | 0 | 1 | 1 | 1 | 10 | 0 | 50.00% | 50.00% | 50.00% |
| `arg_bencode` | idlesign/torrentool | 7 | 0 | 2 | 1 | 0 | 13 | 6 | 66.67% | 100.00% | 80.00% |
| `arg_config` | florianmahner/tomlparse | 6 | 0 | 6 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `arg_timezone` | uiri/toml | 21 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |
| `arg_tokens` | microsoft/localizationkit | 1 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_adapter` | simon-weber/gpsoauth | 4 | 0 | 3 | 2 | 0 | 2 | 2 | 60.00% | 100.00% | 75.00% |
| `atlas_admin` | inueni/django-subadmin | 12 | 0 | 6 | 7 | 0 | 0 | 0 | 46.15% | 100.00% | 63.16% |
| `atlas_endpoint` | DreamLab/AsyncOpenStackClient | 1 | 0 | 4 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_freezer` | pytest-dev/pytest-freezer | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_inject` | xlevus/python-diana | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_join` | Tadaboody/good_smell | 4 | 0 | 2 | 2 | 0 | 1 | 0 | 50.00% | 100.00% | 66.67% |
| `atlas_learn` | jacobkrantz/Simple-HOHMM | 1 | 0 | 2 | 0 | 1 | 3 | 0 | 100.00% | 66.67% | 80.00% |
| `atlas_limits` | dolong2110/long-banking-system | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_loaders` | wojole/pytest-testconfig | 3 | 0 | 3 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_matrix` | GeoStat-Framework/pentapy | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_padding` | thrift-labs/thrift-fmt | 10 | 0 | 4 | 6 | 0 | 2 | 0 | 40.00% | 100.00% | 57.14% |
| `atlas_processor` | miguelteixeiraa/crinkle | 5 | 0 | 5 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_profiler` | duboviy/pybenchmark | 10 | 0 | 3 | 9 | 0 | 0 | 0 | 25.00% | 100.00% | 40.00% |
| `atlas_send` | frankV/flask-sendgrid | 11 | 0 | 5 | 6 | 0 | 0 | 0 | 45.45% | 100.00% | 62.50% |
| `atlas_template` | 12rambau/pytest-copie | 9 | 0 | 9 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `atlas_wrapped` | paulroujansky/pydeco | 9 | 0 | 1 | 5 | 0 | 0 | 3 | 16.67% | 100.00% | 28.57% |
| `backoff_giveup` | litl/backoff | 29 | 0 | 32 | 5 | 0 | 22 | 0 | 86.49% | 100.00% | 92.75% |
| `backoff_limits` | litl/backoff | 57 | 0 | 50 | 9 | 0 | 0 | 0 | 84.75% | 100.00% | 91.74% |
| `batch_factory` | podio/valideer | 62 | 0 | 11 | 52 | 0 | 0 | 0 | 17.46% | 100.00% | 29.73% |
| `cachetools_locked` | tkem/cachetools | 17 | 0 | 10 | 9 | 0 | 20 | 0 | 52.63% | 100.00% | 68.97% |
| `cell-async` | historical examples | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| `cell-clock` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-clock_unknown` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-depleted` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-escape` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-hook` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-invalid_0` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-invalid_1` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-limit_rebound` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-opaque` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-order` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-rebound` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `cell-setup_only` | historical examples | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| `cell-too_many` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `control-plugin` | historical examples | 3 | 0 | 0 | 0 | 0 | 0 | 3 | undefined | undefined | undefined |
| `control-test_hook` | historical examples | 3 | 0 | 0 | 0 | 0 | 0 | 3 | undefined | undefined | undefined |
| `dagflow_jitter` | Akshay-Sonare/dagflow | 62 | 0 | 50 | 16 | 0 | 0 | 0 | 75.76% | 100.00% | 86.21% |
| `dispatch-alias` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-conditional` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-constructor` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `dispatch-created` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `dispatch-driver` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-flag` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-import` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-missing_0` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-missing_1` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-opaque` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-ordinary` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `dispatch-partial` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-receiver` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-timeout` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `dispatch-undriven` | historical examples | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0.00% | undefined | undefined |
| `helper_lexer` | nginxinc/crossplane | 24 | 0 | 35 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `helper_poyo` | hackebrot/poyo | 2 | 0 | 2 | 0 | 0 | 22 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_034` | mityax/rustimport | 4 | 0 | 4 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_037` | vdmit11/sentinel-value | 5 | 0 | 4 | 1 | 0 | 7 | 0 | 80.00% | 100.00% | 88.89% |
| `horizon_048` | FriendlyCaptcha/friendly-captcha-python | 9 | 0 | 7 | 1 | 0 | 1 | 1 | 87.50% | 100.00% | 93.33% |
| `horizon_096` | abilian/flask-vite | 2 | 0 | 2 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_129` | xga0/contraction_fix | 11 | 0 | 10 | 1 | 0 | 1 | 0 | 90.91% | 100.00% | 95.24% |
| `horizon_130` | sphinx-extensions2/sphinx-autodoc2 | 7 | 0 | 2 | 5 | 0 | 0 | 0 | 28.57% | 100.00% | 44.44% |
| `horizon_137` | JSS95/curvesimilarities | 2 | 0 | 2 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_174` | softwareTestingResearch/pytest-ranking | 16 | 0 | 14 | 2 | 0 | 0 | 1 | 87.50% | 100.00% | 93.33% |
| `horizon_189` | novakmi/pytest-pexpect | 2 | 0 | 2 | 0 | 4 | 1 | 0 | 100.00% | 33.33% | 50.00% |
| `horizon_234` | plasma-umass/pytest-cleanslate | 1 | 0 | 2 | 4 | 1 | 9 | 0 | 33.33% | 66.67% | 44.44% |
| `horizon_295` | dsal3389/cdi | 12 | 0 | 1 | 11 | 0 | 4 | 0 | 8.33% | 100.00% | 15.38% |
| `horizon_297` | maciej-gol/pytest-bisect-tests | 2 | 0 | 2 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `horizon_339` | alpsakaci/dino | 9 | 0 | 4 | 5 | 0 | 4 | 0 | 44.44% | 100.00% | 61.54% |
| `httpx_retry_sleep` | will-ockmore/httpx-retries | 4 | 0 | 56 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| `humanize_companions` | python-humanize/humanize (projection) | 41 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| `humanize_private` | python-humanize/humanize | 40 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| `init_companions` | python-humanize/humanize (projection) | 40 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| `life_cascade` | enricostara/eventure | 3 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| `life_collector` | ByteInternet/elasticmetrics | 7 | 0 | 7 | 0 | 0 | 13 | 0 | 100.00% | 100.00% | 100.00% |
| `life_connector` | night-crawler/async-fetcher | 11 | 0 | 7 | 0 | 0 | 11 | 4 | 100.00% | 100.00% | 100.00% |
| `life_datasets` | SuryaThiru/mlgauge | 18 | 0 | 5 | 15 | 0 | 4 | 0 | 25.00% | 100.00% | 40.00% |
| `life_device` | SeraphicCorp/py-switchbot-api | 6 | 0 | 1 | 5 | 0 | 0 | 0 | 16.67% | 100.00% | 28.57% |
| `life_epoch` | OctaveLauby/olutils | 1 | 0 | 1 | 1 | 0 | 30 | 0 | 50.00% | 100.00% | 66.67% |
| `life_feed` | lukasschwab/arxiv.py | 22 | 0 | 22 | 1 | 0 | 2 | 0 | 95.65% | 100.00% | 97.78% |
| `life_fields` | shosca/django-rest-dataclasses | 17 | 0 | 17 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| `life_hashing` | rayanht/paprika | 13 | 0 | 1 | 12 | 0 | 9 | 0 | 7.69% | 100.00% | 14.29% |
| `life_hub` | anka-afk/astrbot_sowing_discord | 3 | 0 | 1 | 4 | 0 | 17 | 0 | 20.00% | 100.00% | 33.33% |
| `life_number` | syenchuk/smspdudecoder | 3 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| `life_orders` | danpaquin/coinbasepro-python | 11 | 0 | 2 | 3 | 0 | 8 | 6 | 40.00% | 100.00% | 57.14% |
| `life_registry` | orsinium-labs/astypes | 4 | 0 | 4 | 0 | 1 | 4 | 1 | 100.00% | 80.00% | 88.89% |
| `life_representation` | chrisbouchard/easyrepr | 9 | 0 | 9 | 1 | 0 | 0 | 0 | 90.00% | 100.00% | 94.74% |
| `life_results` | devolo/adaptavist | 6 | 0 | 1 | 5 | 0 | 30 | 0 | 16.67% | 100.00% | 28.57% |
| `life_timers` | paquiteau/hydra-callbacks | 1 | 0 | 1 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `life_tokens` | Poio-NLP/pressagio | 4 | 0 | 3 | 2 | 2 | 27 | 0 | 60.00% | 60.00% | 60.00% |
| `life_weights` | Hackathonners/vania | 4 | 0 | 3 | 1 | 0 | 2 | 0 | 75.00% | 100.00% | 85.71% |
| `life_workers` | lambdapioneer/busybee | 2 | 0 | 3 | 0 | 0 | 28 | 0 | 100.00% | 100.00% | 100.00% |
| `maps_quota` | googlemaps/google-maps-services-python | 98 | 0 | 83 | 13 | 0 | 0 | 3 | 86.46% | 100.00% | 92.74% |
| `meridian_025` | anarkiwi/vesselasid | 3 | 0 | 4 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_026` | datakortet/dkjason | 1 | 0 | 3 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_038` | mosparo/django-integration | 6 | 0 | 6 | 1 | 0 | 7 | 0 | 85.71% | 100.00% | 92.31% |
| `meridian_046` | DhaniAAA/panen-tweet | 18 | 0 | 4 | 14 | 0 | 0 | 0 | 22.22% | 100.00% | 36.36% |
| `meridian_051` | ozan2003/dfa | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_132` | python-formate/astatine | 1 | 0 | 1 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_162` | ahojukka5/Dijkstra | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_232` | MeGaNeKoS/logveil | 4 | 0 | 4 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_246` | marataj/strf_hint | 5 | 0 | 2 | 4 | 0 | 5 | 0 | 33.33% | 100.00% | 50.00% |
| `meridian_271` | egormkn/run-in-subdirectory | 7 | 0 | 7 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_300` | pykit3/k3ut | 5 | 0 | 5 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_351` | lifeomic/logging-py | 5 | 0 | 8 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `meridian_352` | vanandrew/memori | 17 | 0 | 2 | 14 | 0 | 0 | 2 | 12.50% | 100.00% | 22.22% |
| `meridian_356` | szikszail/yamltopy | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `pkg_normality` | pudo/normality | 5 | 0 | 6 | 3 | 0 | 17 | 0 | 66.67% | 100.00% | 80.00% |
| `pkg_references` | davisd/python-scriptures | 7 | 0 | 7 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| `polite_headers` | ferinazumaDEV/politeclient | 84 | 0 | 64 | 36 | 0 | 0 | 0 | 64.00% | 100.00% | 78.05% |
| `prism_027` | zxibizz/django-raw-sugar | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_054` | marius92mc/github-stargazers | 8 | 0 | 8 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_072` | HeyFireHQ/llm-tool | 7 | 0 | 10 | 0 | 1 | 3 | 0 | 100.00% | 90.91% | 95.24% |
| `prism_145` | dgzlopes/tcp-latency | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_159` | GeorgesAlkhouri/l3wtransformer | 1 | 0 | 3 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_165` | theno/utlz | 6 | 0 | 3 | 6 | 0 | 0 | 0 | 33.33% | 100.00% | 50.00% |
| `prism_239` | Yelp/named_decorator | 4 | 0 | 4 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `prism_242` | jon-edward/py-telegram-notifier | 5 | 0 | 6 | 0 | 2 | 4 | 0 | 100.00% | 75.00% | 85.71% |
| `prism_278` | alexk307/cache_deco | 8 | 0 | 7 | 0 | 0 | 5 | 4 | 100.00% | 100.00% | 100.00% |
| `prism_299` | haarcuba/dryable | 4 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |
| `prism_306` | monomonedula/nvelope | 10 | 0 | 7 | 4 | 0 | 0 | 0 | 63.64% | 100.00% | 77.78% |
| `prism_310` | nicfit/Parcyl | 4 | 0 | 0 | 4 | 8 | 1 | 0 | 0.00% | 0.00% | 0.00% |
| `prism_320` | robhowley/lambda-warmer-py | 3 | 0 | 1 | 2 | 0 | 2 | 0 | 33.33% | 100.00% | 50.00% |
| `recv_document` | chireiden/python-ass | 1 | 0 | 2 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| `recv_nested` | remigermain/nested-multipart-parser | 16 | 0 | 18 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| `recv_number` | tusharsadhwani/json5kit | 1 | 0 | 2 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `retry-broken_new` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-broken_old` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-choice` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-decorated` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-dispatch_new` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-dispatch_old` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-hook` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-not_awaited` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-opaque` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-rebound` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-shadow` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-timeout` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-unbounded` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-unknown` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `retry-wrong_sleep` | historical examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `riprova_timeout` | h2non/riprova | 6 | 0 | 9 | 6 | 0 | 41 | 0 | 60.00% | 100.00% | 75.00% |
| `rtry_context` | tsv1/rtry | 83 | 0 | 65 | 33 | 0 | 0 | 0 | 66.33% | 100.00% | 79.75% |
| `safe_encode` | pohmelie/pytest-automock | 14 | 0 | 14 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| `safe_register` | strongbugman/apiman | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| `safe_urls` | coala/git-url-parse | 2 | 0 | 2 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| `safe_user` | walison17/django-rest-firebase-auth | 7 | 0 | 1 | 6 | 0 | 6 | 0 | 14.29% | 100.00% | 25.00% |
| `safe_wait` | mpyatishev/aioevents | 1 | 0 | 1 | 0 | 0 | 5 | 0 | 100.00% | 100.00% | 100.00% |
| `scope_color` | borntyping/python-colorlog | 14 | 0 | 3 | 13 | 0 | 17 | 0 | 18.75% | 100.00% | 31.58% |
| `scrapedo_hooks` | svdC1/scrape-do-python | 42 | 0 | 31 | 46 | 0 | 0 | 9 | 40.26% | 100.00% | 57.41% |
| `sem_binary` | AndrewSpittlemeister/bytechomp | 3 | 0 | 3 | 0 | 0 | 45 | 0 | 100.00% | 100.00% | 100.00% |
| `sem_bookmarks` | evilmarty/safari-bookmarks-cli | 22 | 0 | 11 | 9 | 0 | 18 | 6 | 55.00% | 100.00% | 70.97% |
| `sem_fixtures` | jllorencetti/pytest-deadfixtures | 27 | 0 | 23 | 5 | 0 | 0 | 0 | 82.14% | 100.00% | 90.20% |
| `sem_graphql` | flavors/django-graphql-extensions | 5 | 0 | 5 | 0 | 0 | 17 | 0 | 100.00% | 100.00% | 100.00% |
| `sem_head` | santinic/pampy | 2 | 0 | 5 | 1 | 0 | 38 | 0 | 83.33% | 100.00% | 90.91% |
| `sem_parser` | OleksandrZhydyk/FastAPI-SQLAlchemy-Filters | 22 | 0 | 20 | 3 | 4 | 0 | 0 | 86.96% | 83.33% | 85.11% |
| `sem_task` | cjrh/aiorun | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| `tomli_mapping` | hukkin/tomli-w | 22 | 0 | 21 | 1 | 0 | 0 | 0 | 95.45% | 100.00% | 97.67% |
| `tornado_status` | wpjunior/tornado-retry-client | 4 | 0 | 13 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| `transfer-exit-conftest` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-exit-over_limit` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-setup-hidden` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-setup-mixed` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |
| `transfer-setup-overwrite` | new examples | 1 | 0 | 0 | 0 | 0 | 0 | 1 | undefined | undefined | undefined |

<!-- end changes-whole-head -->

### By repository, unchanged tests

Only the changes above count. All authored examples of one kind share one repository name.

<!-- table repositories-unchanged -->

| Repository | Changes | Protected | Withdrawn | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12rambau/pytest-copie | 1 | 9 | 0 | 9 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| Akshay-Sonare/dagflow | 1 | 62 | 0 | 46 | 16 | 0 | 0 | 0 | 74.19% | 100.00% | 85.19% |
| AndrewSpittlemeister/bytechomp | 1 | 3 | 0 | 3 | 0 | 0 | 45 | 0 | 100.00% | 100.00% | 100.00% |
| BleedingCodes/lumen-lang | 1 | 11 | 0 | 9 | 2 | 0 | 1 | 0 | 81.82% | 100.00% | 90.00% |
| ByteInternet/elasticmetrics | 1 | 7 | 0 | 7 | 0 | 0 | 13 | 0 | 100.00% | 100.00% | 100.00% |
| DhaniAAA/panen-tweet | 1 | 18 | 0 | 4 | 14 | 0 | 0 | 0 | 22.22% | 100.00% | 36.36% |
| DreamLab/AsyncOpenStackClient | 1 | 1 | 0 | 1 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| FriendlyCaptcha/friendly-captcha-python | 1 | 9 | 0 | 7 | 1 | 0 | 1 | 1 | 87.50% | 100.00% | 93.33% |
| GeoStat-Framework/pentapy | 1 | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| GeorgesAlkhouri/l3wtransformer | 1 | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| Hackathonners/vania | 1 | 4 | 0 | 3 | 1 | 0 | 2 | 0 | 75.00% | 100.00% | 85.71% |
| HeyFireHQ/llm-tool | 1 | 7 | 0 | 7 | 0 | 1 | 3 | 0 | 100.00% | 87.50% | 93.33% |
| JSS95/curvesimilarities | 1 | 2 | 0 | 2 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| MeGaNeKoS/logveil | 1 | 4 | 0 | 4 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| OctaveLauby/olutils | 1 | 1 | 0 | 1 | 1 | 0 | 30 | 0 | 50.00% | 100.00% | 66.67% |
| OleksandrZhydyk/FastAPI-SQLAlchemy-Filters | 1 | 22 | 0 | 19 | 3 | 4 | 0 | 0 | 86.36% | 82.61% | 84.44% |
| Poio-NLP/pressagio | 1 | 4 | 0 | 2 | 2 | 1 | 27 | 0 | 50.00% | 66.67% | 57.14% |
| SeraphicCorp/py-switchbot-api | 1 | 6 | 0 | 1 | 5 | 0 | 0 | 0 | 16.67% | 100.00% | 28.57% |
| SuryaThiru/mlgauge | 1 | 18 | 0 | 3 | 15 | 0 | 4 | 0 | 16.67% | 100.00% | 28.57% |
| Tadaboody/good_smell | 1 | 4 | 0 | 2 | 2 | 0 | 1 | 0 | 50.00% | 100.00% | 66.67% |
| Yelp/named_decorator | 1 | 4 | 0 | 4 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| abilian/flask-vite | 1 | 2 | 0 | 2 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| ahojukka5/Dijkstra | 1 | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| alexk307/cache_deco | 1 | 8 | 0 | 4 | 0 | 0 | 5 | 4 | 100.00% | 100.00% | 100.00% |
| alpsakaci/dino | 1 | 9 | 0 | 4 | 5 | 0 | 4 | 0 | 44.44% | 100.00% | 61.54% |
| anarkiwi/vesselasid | 1 | 3 | 0 | 4 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| anka-afk/astrbot_sowing_discord | 1 | 3 | 0 | 1 | 4 | 0 | 17 | 0 | 20.00% | 100.00% | 33.33% |
| arscera/parazun-cli | 1 | 4 | 0 | 2 | 6 | 0 | 3 | 0 | 25.00% | 100.00% | 40.00% |
| borntyping/python-colorlog | 1 | 14 | 0 | 1 | 13 | 0 | 17 | 0 | 7.14% | 100.00% | 13.33% |
| brajesh31-dev/InsightNexus | 1 | 1 | 0 | 4 | 1 | 0 | 4 | 0 | 80.00% | 100.00% | 88.89% |
| chireiden/python-ass | 1 | 1 | 0 | 1 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| chrisbouchard/easyrepr | 1 | 9 | 0 | 8 | 1 | 0 | 0 | 0 | 88.89% | 100.00% | 94.12% |
| cjrh/aiorun | 1 | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| clayman083/config | 1 | 6 | 0 | 6 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| coala/git-url-parse | 1 | 2 | 0 | 2 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| crowdcomms/grip-python | 1 | 1 | 0 | 0 | 1 | 1 | 10 | 0 | 0.00% | 0.00% | 0.00% |
| danpaquin/coinbasepro-python | 1 | 11 | 0 | 2 | 3 | 0 | 8 | 6 | 40.00% | 100.00% | 57.14% |
| datakortet/dkjason | 1 | 1 | 0 | 3 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| davisd/python-scriptures | 1 | 7 | 0 | 7 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| devolo/adaptavist | 1 | 6 | 0 | 1 | 5 | 0 | 30 | 0 | 16.67% | 100.00% | 28.57% |
| dgzlopes/tcp-latency | 1 | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| dolong2110/long-banking-system | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| dsal3389/cdi | 1 | 12 | 0 | 1 | 11 | 0 | 4 | 0 | 8.33% | 100.00% | 15.38% |
| duboviy/pybenchmark | 1 | 10 | 0 | 1 | 9 | 0 | 0 | 0 | 10.00% | 100.00% | 18.18% |
| egormkn/run-in-subdirectory | 1 | 7 | 0 | 7 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| enricostara/eventure | 1 | 3 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| evilmarty/safari-bookmarks-cli | 1 | 22 | 0 | 11 | 9 | 0 | 18 | 6 | 55.00% | 100.00% | 70.97% |
| ferinazumaDEV/politeclient | 1 | 84 | 0 | 49 | 36 | 0 | 0 | 0 | 57.65% | 100.00% | 73.13% |
| flavors/django-graphql-extensions | 1 | 5 | 0 | 5 | 0 | 0 | 17 | 0 | 100.00% | 100.00% | 100.00% |
| florianmahner/tomlparse | 1 | 6 | 0 | 6 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| frankV/flask-sendgrid | 1 | 11 | 0 | 5 | 6 | 0 | 0 | 0 | 45.45% | 100.00% | 62.50% |
| googlemaps/google-maps-services-python | 1 | 98 | 0 | 82 | 13 | 0 | 0 | 3 | 86.32% | 100.00% | 92.66% |
| h2non/riprova | 1 | 6 | 0 | 9 | 6 | 0 | 41 | 0 | 60.00% | 100.00% | 75.00% |
| haarcuba/dryable | 1 | 4 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |
| hackebrot/poyo | 1 | 2 | 0 | 2 | 0 | 0 | 22 | 0 | 100.00% | 100.00% | 100.00% |
| historical examples | 46 | 50 | 0 | 2 | 4 | 0 | 0 | 44 | 33.33% | 100.00% | 50.00% |
| hukkin/tomli-w | 1 | 22 | 0 | 21 | 1 | 0 | 0 | 0 | 95.45% | 100.00% | 97.67% |
| idlesign/torrentool | 1 | 7 | 0 | 1 | 1 | 0 | 13 | 6 | 50.00% | 100.00% | 66.67% |
| inueni/django-subadmin | 1 | 12 | 0 | 5 | 7 | 0 | 0 | 0 | 41.67% | 100.00% | 58.82% |
| jacobkrantz/Simple-HOHMM | 1 | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| jllorencetti/pytest-deadfixtures | 1 | 27 | 0 | 22 | 5 | 0 | 0 | 0 | 81.48% | 100.00% | 89.80% |
| jon-edward/py-telegram-notifier | 1 | 5 | 0 | 6 | 0 | 2 | 4 | 0 | 100.00% | 75.00% | 85.71% |
| lambdapioneer/busybee | 1 | 2 | 0 | 2 | 0 | 0 | 28 | 0 | 100.00% | 100.00% | 100.00% |
| lifeomic/logging-py | 1 | 5 | 0 | 5 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| litl/backoff | 2 | 86 | 0 | 80 | 14 | 0 | 22 | 0 | 85.11% | 100.00% | 91.95% |
| lukasschwab/arxiv.py | 1 | 22 | 0 | 22 | 1 | 0 | 2 | 0 | 95.65% | 100.00% | 97.78% |
| maciej-gol/pytest-bisect-tests | 1 | 2 | 0 | 2 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| marataj/strf_hint | 1 | 5 | 0 | 1 | 4 | 0 | 5 | 0 | 20.00% | 100.00% | 33.33% |
| marius92mc/github-stargazers | 1 | 8 | 0 | 8 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| microsoft/localizationkit | 1 | 1 | 0 | 1 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| miguelteixeiraa/crinkle | 1 | 5 | 0 | 5 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| mityax/rustimport | 1 | 4 | 0 | 4 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| modulus-sa/abcmd | 1 | 15 | 0 | 14 | 1 | 0 | 2 | 0 | 93.33% | 100.00% | 96.55% |
| monomonedula/nvelope | 1 | 10 | 0 | 6 | 4 | 0 | 0 | 0 | 60.00% | 100.00% | 75.00% |
| mosparo/django-integration | 1 | 6 | 0 | 5 | 1 | 0 | 7 | 0 | 83.33% | 100.00% | 90.91% |
| mpyatishev/aioevents | 1 | 1 | 0 | 1 | 0 | 0 | 5 | 0 | 100.00% | 100.00% | 100.00% |
| new examples | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 5 | undefined | undefined | undefined |
| nginxinc/crossplane | 1 | 24 | 0 | 34 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| nicfit/Parcyl | 1 | 4 | 0 | 0 | 4 | 8 | 1 | 0 | 0.00% | 0.00% | 0.00% |
| night-crawler/async-fetcher | 1 | 11 | 0 | 7 | 0 | 0 | 11 | 4 | 100.00% | 100.00% | 100.00% |
| novakmi/pytest-pexpect | 1 | 2 | 0 | 2 | 0 | 4 | 1 | 0 | 100.00% | 33.33% | 50.00% |
| ntamas/aio-usb-hotplug | 1 | 6 | 0 | 6 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| octoenergy/s3migrate | 1 | 3 | 0 | 2 | 2 | 0 | 1 | 0 | 50.00% | 100.00% | 66.67% |
| orsinium-labs/astypes | 1 | 4 | 0 | 3 | 0 | 1 | 4 | 1 | 100.00% | 75.00% | 85.71% |
| ozan2003/dfa | 1 | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| paquiteau/hydra-callbacks | 1 | 1 | 0 | 1 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| paulroujansky/pydeco | 1 | 9 | 0 | 1 | 5 | 0 | 0 | 3 | 16.67% | 100.00% | 28.57% |
| plasma-umass/pytest-cleanslate | 1 | 1 | 0 | 1 | 4 | 1 | 9 | 0 | 20.00% | 50.00% | 28.57% |
| podio/valideer | 1 | 62 | 0 | 10 | 52 | 0 | 0 | 0 | 16.13% | 100.00% | 27.78% |
| pohmelie/pytest-automock | 1 | 14 | 0 | 14 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| pudo/normality | 1 | 5 | 0 | 6 | 3 | 0 | 17 | 0 | 66.67% | 100.00% | 80.00% |
| pykit3/k3ut | 1 | 5 | 0 | 5 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| pytest-dev/pytest-freezer | 1 | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| python-formate/astatine | 1 | 1 | 0 | 1 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| python-humanize/humanize | 1 | 40 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| python-humanize/humanize (projection) | 2 | 81 | 0 | 24 | 62 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| rayanht/paprika | 1 | 13 | 0 | 1 | 12 | 0 | 9 | 0 | 7.69% | 100.00% | 14.29% |
| reamerlabs/reamer-research-mcp | 1 | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 50.00% | 100.00% | 66.67% |
| remigermain/nested-multipart-parser | 1 | 16 | 0 | 16 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| robhowley/lambda-warmer-py | 1 | 3 | 0 | 1 | 2 | 0 | 2 | 0 | 33.33% | 100.00% | 50.00% |
| santinic/pampy | 1 | 2 | 0 | 5 | 1 | 0 | 38 | 0 | 83.33% | 100.00% | 90.91% |
| scolby33/easy_config | 1 | 9 | 0 | 8 | 1 | 0 | 6 | 0 | 88.89% | 100.00% | 94.12% |
| shosca/django-rest-dataclasses | 1 | 17 | 0 | 17 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| simon-weber/gpsoauth | 1 | 4 | 0 | 1 | 2 | 0 | 2 | 2 | 33.33% | 100.00% | 50.00% |
| softwareTestingResearch/pytest-ranking | 1 | 16 | 0 | 13 | 2 | 0 | 0 | 1 | 86.67% | 100.00% | 92.86% |
| sphinx-extensions2/sphinx-autodoc2 | 1 | 7 | 0 | 2 | 5 | 0 | 0 | 0 | 28.57% | 100.00% | 44.44% |
| strongbugman/apiman | 1 | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| svdC1/scrape-do-python | 1 | 42 | 0 | 20 | 46 | 0 | 0 | 9 | 30.30% | 100.00% | 46.51% |
| syenchuk/smspdudecoder | 1 | 3 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| szikszail/yamltopy | 1 | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| theno/utlz | 1 | 6 | 0 | 2 | 6 | 0 | 0 | 0 | 25.00% | 100.00% | 40.00% |
| thrift-labs/thrift-fmt | 1 | 10 | 0 | 4 | 6 | 0 | 2 | 0 | 40.00% | 100.00% | 57.14% |
| tkem/cachetools | 1 | 17 | 0 | 10 | 9 | 0 | 20 | 0 | 52.63% | 100.00% | 68.97% |
| tsv1/rtry | 1 | 83 | 0 | 50 | 33 | 0 | 0 | 0 | 60.24% | 100.00% | 75.19% |
| tusharsadhwani/json5kit | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| uiri/toml | 1 | 21 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |
| vanandrew/memori | 1 | 17 | 0 | 1 | 14 | 0 | 0 | 2 | 6.67% | 100.00% | 12.50% |
| vdmit11/sentinel-value | 1 | 5 | 0 | 4 | 1 | 0 | 7 | 0 | 80.00% | 100.00% | 88.89% |
| walison17/django-rest-firebase-auth | 1 | 7 | 0 | 1 | 6 | 0 | 6 | 0 | 14.29% | 100.00% | 25.00% |
| will-ockmore/httpx-retries | 1 | 4 | 0 | 50 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| wojole/pytest-testconfig | 1 | 3 | 0 | 3 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| wpjunior/tornado-retry-client | 1 | 4 | 0 | 11 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| xga0/contraction_fix | 1 | 11 | 0 | 10 | 1 | 0 | 1 | 0 | 90.91% | 100.00% | 95.24% |
| xlevus/python-diana | 1 | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| zxibizz/django-raw-sugar | 1 | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |

<!-- end repositories-unchanged -->

### By repository, whole head

<!-- table repositories-whole-head -->

| Repository | Changes | Protected | Withdrawn | TP | FP | FN | TN | Uncertain selected | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12rambau/pytest-copie | 1 | 9 | 0 | 9 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| Akshay-Sonare/dagflow | 1 | 62 | 0 | 50 | 16 | 0 | 0 | 0 | 75.76% | 100.00% | 86.21% |
| AndrewSpittlemeister/bytechomp | 1 | 3 | 0 | 3 | 0 | 0 | 45 | 0 | 100.00% | 100.00% | 100.00% |
| BleedingCodes/lumen-lang | 1 | 11 | 0 | 9 | 2 | 0 | 1 | 0 | 81.82% | 100.00% | 90.00% |
| ByteInternet/elasticmetrics | 1 | 7 | 0 | 7 | 0 | 0 | 13 | 0 | 100.00% | 100.00% | 100.00% |
| DhaniAAA/panen-tweet | 1 | 18 | 0 | 4 | 14 | 0 | 0 | 0 | 22.22% | 100.00% | 36.36% |
| DreamLab/AsyncOpenStackClient | 1 | 1 | 0 | 4 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| FriendlyCaptcha/friendly-captcha-python | 1 | 9 | 0 | 7 | 1 | 0 | 1 | 1 | 87.50% | 100.00% | 93.33% |
| GeoStat-Framework/pentapy | 1 | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| GeorgesAlkhouri/l3wtransformer | 1 | 1 | 0 | 3 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| Hackathonners/vania | 1 | 4 | 0 | 3 | 1 | 0 | 2 | 0 | 75.00% | 100.00% | 85.71% |
| HeyFireHQ/llm-tool | 1 | 7 | 0 | 10 | 0 | 1 | 3 | 0 | 100.00% | 90.91% | 95.24% |
| JSS95/curvesimilarities | 1 | 2 | 0 | 2 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| MeGaNeKoS/logveil | 1 | 4 | 0 | 4 | 0 | 0 | 11 | 0 | 100.00% | 100.00% | 100.00% |
| OctaveLauby/olutils | 1 | 1 | 0 | 1 | 1 | 0 | 30 | 0 | 50.00% | 100.00% | 66.67% |
| OleksandrZhydyk/FastAPI-SQLAlchemy-Filters | 1 | 22 | 0 | 20 | 3 | 4 | 0 | 0 | 86.96% | 83.33% | 85.11% |
| Poio-NLP/pressagio | 1 | 4 | 0 | 3 | 2 | 2 | 27 | 0 | 60.00% | 60.00% | 60.00% |
| SeraphicCorp/py-switchbot-api | 1 | 6 | 0 | 1 | 5 | 0 | 0 | 0 | 16.67% | 100.00% | 28.57% |
| SuryaThiru/mlgauge | 1 | 18 | 0 | 5 | 15 | 0 | 4 | 0 | 25.00% | 100.00% | 40.00% |
| Tadaboody/good_smell | 1 | 4 | 0 | 2 | 2 | 0 | 1 | 0 | 50.00% | 100.00% | 66.67% |
| Yelp/named_decorator | 1 | 4 | 0 | 4 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| abilian/flask-vite | 1 | 2 | 0 | 2 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| ahojukka5/Dijkstra | 1 | 1 | 0 | 1 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| alexk307/cache_deco | 1 | 8 | 0 | 7 | 0 | 0 | 5 | 4 | 100.00% | 100.00% | 100.00% |
| alpsakaci/dino | 1 | 9 | 0 | 4 | 5 | 0 | 4 | 0 | 44.44% | 100.00% | 61.54% |
| anarkiwi/vesselasid | 1 | 3 | 0 | 4 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| anka-afk/astrbot_sowing_discord | 1 | 3 | 0 | 1 | 4 | 0 | 17 | 0 | 20.00% | 100.00% | 33.33% |
| arscera/parazun-cli | 1 | 4 | 0 | 4 | 6 | 0 | 3 | 0 | 40.00% | 100.00% | 57.14% |
| borntyping/python-colorlog | 1 | 14 | 0 | 3 | 13 | 0 | 17 | 0 | 18.75% | 100.00% | 31.58% |
| brajesh31-dev/InsightNexus | 1 | 1 | 0 | 4 | 1 | 0 | 4 | 0 | 80.00% | 100.00% | 88.89% |
| chireiden/python-ass | 1 | 1 | 0 | 2 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| chrisbouchard/easyrepr | 1 | 9 | 0 | 9 | 1 | 0 | 0 | 0 | 90.00% | 100.00% | 94.74% |
| cjrh/aiorun | 1 | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| clayman083/config | 1 | 6 | 0 | 6 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| coala/git-url-parse | 1 | 2 | 0 | 2 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| crowdcomms/grip-python | 1 | 1 | 0 | 1 | 1 | 1 | 10 | 0 | 50.00% | 50.00% | 50.00% |
| danpaquin/coinbasepro-python | 1 | 11 | 0 | 2 | 3 | 0 | 8 | 6 | 40.00% | 100.00% | 57.14% |
| datakortet/dkjason | 1 | 1 | 0 | 3 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| davisd/python-scriptures | 1 | 7 | 0 | 7 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| devolo/adaptavist | 1 | 6 | 0 | 1 | 5 | 0 | 30 | 0 | 16.67% | 100.00% | 28.57% |
| dgzlopes/tcp-latency | 1 | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| dolong2110/long-banking-system | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| dsal3389/cdi | 1 | 12 | 0 | 1 | 11 | 0 | 4 | 0 | 8.33% | 100.00% | 15.38% |
| duboviy/pybenchmark | 1 | 10 | 0 | 3 | 9 | 0 | 0 | 0 | 25.00% | 100.00% | 40.00% |
| egormkn/run-in-subdirectory | 1 | 7 | 0 | 7 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| enricostara/eventure | 1 | 3 | 0 | 2 | 1 | 0 | 23 | 0 | 66.67% | 100.00% | 80.00% |
| evilmarty/safari-bookmarks-cli | 1 | 22 | 0 | 11 | 9 | 0 | 18 | 6 | 55.00% | 100.00% | 70.97% |
| ferinazumaDEV/politeclient | 1 | 84 | 0 | 64 | 36 | 0 | 0 | 0 | 64.00% | 100.00% | 78.05% |
| flavors/django-graphql-extensions | 1 | 5 | 0 | 5 | 0 | 0 | 17 | 0 | 100.00% | 100.00% | 100.00% |
| florianmahner/tomlparse | 1 | 6 | 0 | 6 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| frankV/flask-sendgrid | 1 | 11 | 0 | 5 | 6 | 0 | 0 | 0 | 45.45% | 100.00% | 62.50% |
| googlemaps/google-maps-services-python | 1 | 98 | 0 | 83 | 13 | 0 | 0 | 3 | 86.46% | 100.00% | 92.74% |
| h2non/riprova | 1 | 6 | 0 | 9 | 6 | 0 | 41 | 0 | 60.00% | 100.00% | 75.00% |
| haarcuba/dryable | 1 | 4 | 0 | 4 | 2 | 0 | 0 | 0 | 66.67% | 100.00% | 80.00% |
| hackebrot/poyo | 1 | 2 | 0 | 2 | 0 | 0 | 22 | 0 | 100.00% | 100.00% | 100.00% |
| historical examples | 46 | 50 | 0 | 2 | 4 | 0 | 0 | 44 | 33.33% | 100.00% | 50.00% |
| hukkin/tomli-w | 1 | 22 | 0 | 21 | 1 | 0 | 0 | 0 | 95.45% | 100.00% | 97.67% |
| idlesign/torrentool | 1 | 7 | 0 | 2 | 1 | 0 | 13 | 6 | 66.67% | 100.00% | 80.00% |
| inueni/django-subadmin | 1 | 12 | 0 | 6 | 7 | 0 | 0 | 0 | 46.15% | 100.00% | 63.16% |
| jacobkrantz/Simple-HOHMM | 1 | 1 | 0 | 2 | 0 | 1 | 3 | 0 | 100.00% | 66.67% | 80.00% |
| jllorencetti/pytest-deadfixtures | 1 | 27 | 0 | 23 | 5 | 0 | 0 | 0 | 82.14% | 100.00% | 90.20% |
| jon-edward/py-telegram-notifier | 1 | 5 | 0 | 6 | 0 | 2 | 4 | 0 | 100.00% | 75.00% | 85.71% |
| lambdapioneer/busybee | 1 | 2 | 0 | 3 | 0 | 0 | 28 | 0 | 100.00% | 100.00% | 100.00% |
| lifeomic/logging-py | 1 | 5 | 0 | 8 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| litl/backoff | 2 | 86 | 0 | 82 | 14 | 0 | 22 | 0 | 85.42% | 100.00% | 92.13% |
| lukasschwab/arxiv.py | 1 | 22 | 0 | 22 | 1 | 0 | 2 | 0 | 95.65% | 100.00% | 97.78% |
| maciej-gol/pytest-bisect-tests | 1 | 2 | 0 | 2 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| marataj/strf_hint | 1 | 5 | 0 | 2 | 4 | 0 | 5 | 0 | 33.33% | 100.00% | 50.00% |
| marius92mc/github-stargazers | 1 | 8 | 0 | 8 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| microsoft/localizationkit | 1 | 1 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| miguelteixeiraa/crinkle | 1 | 5 | 0 | 5 | 0 | 0 | 9 | 0 | 100.00% | 100.00% | 100.00% |
| mityax/rustimport | 1 | 4 | 0 | 4 | 0 | 0 | 6 | 0 | 100.00% | 100.00% | 100.00% |
| modulus-sa/abcmd | 1 | 15 | 0 | 15 | 1 | 0 | 2 | 0 | 93.75% | 100.00% | 96.77% |
| monomonedula/nvelope | 1 | 10 | 0 | 7 | 4 | 0 | 0 | 0 | 63.64% | 100.00% | 77.78% |
| mosparo/django-integration | 1 | 6 | 0 | 6 | 1 | 0 | 7 | 0 | 85.71% | 100.00% | 92.31% |
| mpyatishev/aioevents | 1 | 1 | 0 | 1 | 0 | 0 | 5 | 0 | 100.00% | 100.00% | 100.00% |
| new examples | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 5 | undefined | undefined | undefined |
| nginxinc/crossplane | 1 | 24 | 0 | 35 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| nicfit/Parcyl | 1 | 4 | 0 | 0 | 4 | 8 | 1 | 0 | 0.00% | 0.00% | 0.00% |
| night-crawler/async-fetcher | 1 | 11 | 0 | 7 | 0 | 0 | 11 | 4 | 100.00% | 100.00% | 100.00% |
| novakmi/pytest-pexpect | 1 | 2 | 0 | 2 | 0 | 4 | 1 | 0 | 100.00% | 33.33% | 50.00% |
| ntamas/aio-usb-hotplug | 1 | 6 | 0 | 8 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| octoenergy/s3migrate | 1 | 3 | 0 | 3 | 2 | 0 | 1 | 0 | 60.00% | 100.00% | 75.00% |
| orsinium-labs/astypes | 1 | 4 | 0 | 4 | 0 | 1 | 4 | 1 | 100.00% | 80.00% | 88.89% |
| ozan2003/dfa | 1 | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |
| paquiteau/hydra-callbacks | 1 | 1 | 0 | 1 | 0 | 0 | 10 | 0 | 100.00% | 100.00% | 100.00% |
| paulroujansky/pydeco | 1 | 9 | 0 | 1 | 5 | 0 | 0 | 3 | 16.67% | 100.00% | 28.57% |
| plasma-umass/pytest-cleanslate | 1 | 1 | 0 | 2 | 4 | 1 | 9 | 0 | 33.33% | 66.67% | 44.44% |
| podio/valideer | 1 | 62 | 0 | 11 | 52 | 0 | 0 | 0 | 17.46% | 100.00% | 29.73% |
| pohmelie/pytest-automock | 1 | 14 | 0 | 14 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| pudo/normality | 1 | 5 | 0 | 6 | 3 | 0 | 17 | 0 | 66.67% | 100.00% | 80.00% |
| pykit3/k3ut | 1 | 5 | 0 | 5 | 0 | 0 | 3 | 0 | 100.00% | 100.00% | 100.00% |
| pytest-dev/pytest-freezer | 1 | 4 | 0 | 4 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| python-formate/astatine | 1 | 1 | 0 | 1 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| python-humanize/humanize | 1 | 40 | 0 | 12 | 31 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| python-humanize/humanize (projection) | 2 | 81 | 0 | 24 | 62 | 0 | 0 | 0 | 27.91% | 100.00% | 43.64% |
| rayanht/paprika | 1 | 13 | 0 | 1 | 12 | 0 | 9 | 0 | 7.69% | 100.00% | 14.29% |
| reamerlabs/reamer-research-mcp | 1 | 2 | 0 | 1 | 1 | 0 | 0 | 0 | 50.00% | 100.00% | 66.67% |
| remigermain/nested-multipart-parser | 1 | 16 | 0 | 18 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| robhowley/lambda-warmer-py | 1 | 3 | 0 | 1 | 2 | 0 | 2 | 0 | 33.33% | 100.00% | 50.00% |
| santinic/pampy | 1 | 2 | 0 | 5 | 1 | 0 | 38 | 0 | 83.33% | 100.00% | 90.91% |
| scolby33/easy_config | 1 | 9 | 0 | 8 | 1 | 0 | 6 | 0 | 88.89% | 100.00% | 94.12% |
| shosca/django-rest-dataclasses | 1 | 17 | 0 | 17 | 0 | 0 | 8 | 0 | 100.00% | 100.00% | 100.00% |
| simon-weber/gpsoauth | 1 | 4 | 0 | 3 | 2 | 0 | 2 | 2 | 60.00% | 100.00% | 75.00% |
| softwareTestingResearch/pytest-ranking | 1 | 16 | 0 | 14 | 2 | 0 | 0 | 1 | 87.50% | 100.00% | 93.33% |
| sphinx-extensions2/sphinx-autodoc2 | 1 | 7 | 0 | 2 | 5 | 0 | 0 | 0 | 28.57% | 100.00% | 44.44% |
| strongbugman/apiman | 1 | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| svdC1/scrape-do-python | 1 | 42 | 0 | 31 | 46 | 0 | 0 | 9 | 40.26% | 100.00% | 57.41% |
| syenchuk/smspdudecoder | 1 | 3 | 0 | 1 | 3 | 0 | 11 | 0 | 25.00% | 100.00% | 40.00% |
| szikszail/yamltopy | 1 | 3 | 0 | 3 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| theno/utlz | 1 | 6 | 0 | 3 | 6 | 0 | 0 | 0 | 33.33% | 100.00% | 50.00% |
| thrift-labs/thrift-fmt | 1 | 10 | 0 | 4 | 6 | 0 | 2 | 0 | 40.00% | 100.00% | 57.14% |
| tkem/cachetools | 1 | 17 | 0 | 10 | 9 | 0 | 20 | 0 | 52.63% | 100.00% | 68.97% |
| tsv1/rtry | 1 | 83 | 0 | 65 | 33 | 0 | 0 | 0 | 66.33% | 100.00% | 79.75% |
| tusharsadhwani/json5kit | 1 | 1 | 0 | 2 | 0 | 0 | 1 | 0 | 100.00% | 100.00% | 100.00% |
| uiri/toml | 1 | 21 | 0 | 3 | 15 | 0 | 3 | 3 | 16.67% | 100.00% | 28.57% |
| vanandrew/memori | 1 | 17 | 0 | 2 | 14 | 0 | 0 | 2 | 12.50% | 100.00% | 22.22% |
| vdmit11/sentinel-value | 1 | 5 | 0 | 4 | 1 | 0 | 7 | 0 | 80.00% | 100.00% | 88.89% |
| walison17/django-rest-firebase-auth | 1 | 7 | 0 | 1 | 6 | 0 | 6 | 0 | 14.29% | 100.00% | 25.00% |
| will-ockmore/httpx-retries | 1 | 4 | 0 | 56 | 0 | 0 | 7 | 0 | 100.00% | 100.00% | 100.00% |
| wojole/pytest-testconfig | 1 | 3 | 0 | 3 | 0 | 0 | 4 | 0 | 100.00% | 100.00% | 100.00% |
| wpjunior/tornado-retry-client | 1 | 4 | 0 | 13 | 0 | 0 | 0 | 0 | 100.00% | 100.00% | 100.00% |
| xga0/contraction_fix | 1 | 11 | 0 | 10 | 1 | 0 | 1 | 0 | 90.91% | 100.00% | 95.24% |
| xlevus/python-diana | 1 | 6 | 0 | 6 | 0 | 0 | 2 | 0 | 100.00% | 100.00% | 100.00% |
| zxibizz/django-raw-sugar | 1 | 2 | 0 | 2 | 0 | 0 | 12 | 0 | 100.00% | 100.00% | 100.00% |

<!-- end repositories-whole-head -->

## All budgets

### Vantage, unchanged tests

<!-- table vantage-unchanged-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 250 | 23 | 227 | 15 | 8 | 81 | 146 | 0 | 0 | 65.22% | 15.62% | 25.21% |
| Shipped analyzer | 3 | 250 | 62 | 188 | 37 | 25 | 59 | 129 | 0 | 0 | 59.68% | 38.54% | 46.84% |
| Shipped analyzer | 5 | 250 | 92 | 158 | 54 | 38 | 42 | 116 | 0 | 0 | 58.70% | 56.25% | 57.45% |
| Shipped analyzer | 10 | 250 | 133 | 117 | 72 | 61 | 24 | 93 | 0 | 0 | 54.14% | 75.00% | 62.88% |
| Shipped analyzer | all | 250 | 144 | 106 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
| Milestone 94 | 1 | 250 | 23 | 227 | 15 | 8 | 81 | 146 | 0 | 0 | 65.22% | 15.62% | 25.21% |
| Milestone 94 | 3 | 250 | 62 | 188 | 37 | 25 | 59 | 129 | 0 | 0 | 59.68% | 38.54% | 46.84% |
| Milestone 94 | 5 | 250 | 92 | 158 | 54 | 38 | 42 | 116 | 0 | 0 | 58.70% | 56.25% | 57.45% |
| Milestone 94 | 10 | 250 | 133 | 117 | 72 | 61 | 24 | 93 | 0 | 0 | 54.14% | 75.00% | 62.88% |
| Milestone 94 | all | 250 | 144 | 106 | 73 | 71 | 23 | 83 | 0 | 0 | 50.69% | 76.04% | 60.83% |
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

<!-- end vantage-unchanged-full -->

### Vantage, whole head

<!-- table vantage-whole-head-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 274 | 23 | 251 | 20 | 3 | 100 | 151 | 0 | 0 | 86.96% | 16.67% | 27.97% |
| Shipped analyzer | 3 | 274 | 64 | 210 | 46 | 18 | 74 | 136 | 0 | 0 | 71.88% | 38.33% | 50.00% |
| Shipped analyzer | 5 | 274 | 95 | 179 | 66 | 29 | 54 | 125 | 0 | 0 | 69.47% | 55.00% | 61.40% |
| Shipped analyzer | 10 | 274 | 149 | 125 | 91 | 58 | 29 | 96 | 0 | 0 | 61.07% | 75.83% | 67.66% |
| Shipped analyzer | all | 274 | 168 | 106 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
| Milestone 94 | 1 | 274 | 23 | 251 | 20 | 3 | 100 | 151 | 0 | 0 | 86.96% | 16.67% | 27.97% |
| Milestone 94 | 3 | 274 | 64 | 210 | 46 | 18 | 74 | 136 | 0 | 0 | 71.88% | 38.33% | 50.00% |
| Milestone 94 | 5 | 274 | 95 | 179 | 66 | 29 | 54 | 125 | 0 | 0 | 69.47% | 55.00% | 61.40% |
| Milestone 94 | 10 | 274 | 149 | 125 | 91 | 58 | 29 | 96 | 0 | 0 | 61.07% | 75.83% | 67.66% |
| Milestone 94 | all | 274 | 168 | 106 | 97 | 71 | 23 | 83 | 0 | 0 | 57.74% | 80.83% | 67.36% |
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

<!-- end vantage-whole-head-full -->

### Vantage with the second label draft, unchanged tests

<!-- table second-unchanged-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 250 | 23 | 227 | 16 | 7 | 86 | 141 | 0 | 0 | 69.57% | 15.69% | 25.60% |
| Shipped analyzer | 3 | 250 | 62 | 188 | 41 | 21 | 61 | 127 | 0 | 0 | 66.13% | 40.20% | 50.00% |
| Shipped analyzer | 5 | 250 | 92 | 158 | 58 | 34 | 44 | 114 | 0 | 0 | 63.04% | 56.86% | 59.79% |
| Shipped analyzer | 10 | 250 | 133 | 117 | 78 | 55 | 24 | 93 | 0 | 0 | 58.65% | 76.47% | 66.38% |
| Shipped analyzer | all | 250 | 144 | 106 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
| Milestone 94 | 1 | 250 | 23 | 227 | 16 | 7 | 86 | 141 | 0 | 0 | 69.57% | 15.69% | 25.60% |
| Milestone 94 | 3 | 250 | 62 | 188 | 41 | 21 | 61 | 127 | 0 | 0 | 66.13% | 40.20% | 50.00% |
| Milestone 94 | 5 | 250 | 92 | 158 | 58 | 34 | 44 | 114 | 0 | 0 | 63.04% | 56.86% | 59.79% |
| Milestone 94 | 10 | 250 | 133 | 117 | 78 | 55 | 24 | 93 | 0 | 0 | 58.65% | 76.47% | 66.38% |
| Milestone 94 | all | 250 | 144 | 106 | 79 | 65 | 23 | 83 | 0 | 0 | 54.86% | 77.45% | 64.23% |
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

<!-- end second-unchanged-full -->

### Vantage with the second label draft, whole head

<!-- table second-whole-head-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 274 | 23 | 251 | 21 | 2 | 105 | 146 | 0 | 0 | 91.30% | 16.67% | 28.19% |
| Shipped analyzer | 3 | 274 | 64 | 210 | 50 | 14 | 76 | 134 | 0 | 0 | 78.12% | 39.68% | 52.63% |
| Shipped analyzer | 5 | 274 | 95 | 179 | 70 | 25 | 56 | 123 | 0 | 0 | 73.68% | 55.56% | 63.35% |
| Shipped analyzer | 10 | 274 | 149 | 125 | 97 | 52 | 29 | 96 | 0 | 0 | 65.10% | 76.98% | 70.55% |
| Shipped analyzer | all | 274 | 168 | 106 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
| Milestone 94 | 1 | 274 | 23 | 251 | 21 | 2 | 105 | 146 | 0 | 0 | 91.30% | 16.67% | 28.19% |
| Milestone 94 | 3 | 274 | 64 | 210 | 50 | 14 | 76 | 134 | 0 | 0 | 78.12% | 39.68% | 52.63% |
| Milestone 94 | 5 | 274 | 95 | 179 | 70 | 25 | 56 | 123 | 0 | 0 | 73.68% | 55.56% | 63.35% |
| Milestone 94 | 10 | 274 | 149 | 125 | 97 | 52 | 29 | 96 | 0 | 0 | 65.10% | 76.98% | 70.55% |
| Milestone 94 | all | 274 | 168 | 106 | 103 | 65 | 23 | 83 | 0 | 0 | 61.31% | 81.75% | 70.07% |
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

<!-- end second-whole-head-full -->

### Meridian panel, unchanged tests

<!-- table panel-unchanged-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 241 | 15 | 226 | 12 | 3 | 55 | 156 | 0 | 15 | 80.00% | 17.91% | 29.27% |
| Shipped analyzer | 3 | 241 | 32 | 209 | 21 | 11 | 46 | 148 | 0 | 15 | 65.62% | 31.34% | 42.42% |
| Shipped analyzer | 5 | 241 | 45 | 196 | 24 | 21 | 43 | 138 | 0 | 15 | 53.33% | 35.82% | 42.86% |
| Shipped analyzer | 10 | 241 | 62 | 179 | 25 | 35 | 42 | 124 | 2 | 13 | 41.67% | 37.31% | 39.37% |
| Shipped analyzer | all | 241 | 77 | 164 | 28 | 47 | 39 | 112 | 2 | 13 | 37.33% | 41.79% | 39.44% |
| Milestone 94 | 1 | 241 | 19 | 222 | 16 | 3 | 51 | 156 | 0 | 15 | 84.21% | 23.88% | 37.21% |
| Milestone 94 | 3 | 241 | 44 | 197 | 33 | 11 | 34 | 148 | 0 | 15 | 75.00% | 49.25% | 59.46% |
| Milestone 94 | 5 | 241 | 65 | 176 | 44 | 21 | 23 | 138 | 0 | 15 | 67.69% | 65.67% | 66.67% |
| Milestone 94 | 10 | 241 | 88 | 153 | 51 | 35 | 16 | 124 | 2 | 13 | 59.30% | 76.12% | 66.67% |
| Milestone 94 | all | 241 | 103 | 138 | 54 | 47 | 13 | 112 | 2 | 13 | 53.47% | 80.60% | 64.29% |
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

<!-- end panel-unchanged-full -->

### Meridian panel, whole head

<!-- table panel-whole-head-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 258 | 17 | 241 | 17 | 0 | 67 | 159 | 0 | 15 | 100.00% | 20.24% | 33.66% |
| Shipped analyzer | 3 | 258 | 39 | 219 | 32 | 7 | 52 | 152 | 0 | 15 | 82.05% | 38.10% | 52.03% |
| Shipped analyzer | 5 | 258 | 52 | 206 | 38 | 14 | 46 | 145 | 0 | 15 | 73.08% | 45.24% | 55.88% |
| Shipped analyzer | 10 | 258 | 72 | 186 | 41 | 30 | 43 | 129 | 1 | 14 | 57.75% | 48.81% | 52.90% |
| Shipped analyzer | all | 258 | 94 | 164 | 45 | 47 | 39 | 112 | 2 | 13 | 48.91% | 53.57% | 51.14% |
| Milestone 94 | 1 | 258 | 20 | 238 | 20 | 0 | 64 | 159 | 0 | 15 | 100.00% | 23.81% | 38.46% |
| Milestone 94 | 3 | 258 | 48 | 210 | 41 | 7 | 43 | 152 | 0 | 15 | 85.42% | 48.81% | 62.12% |
| Milestone 94 | 5 | 258 | 69 | 189 | 55 | 14 | 29 | 145 | 0 | 15 | 79.71% | 65.48% | 71.90% |
| Milestone 94 | 10 | 258 | 98 | 160 | 67 | 30 | 17 | 129 | 1 | 14 | 69.07% | 79.76% | 74.03% |
| Milestone 94 | all | 258 | 120 | 138 | 71 | 47 | 13 | 112 | 2 | 13 | 60.17% | 84.52% | 70.30% |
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

<!-- end panel-whole-head-full -->

### Full history, unchanged tests

<!-- table history-unchanged-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 4,117 | 501 | 3,616 | 195 | 90 | 1,333 | 2,031 | 216 | 252 | 68.42% | 12.76% | 21.51% |
| Shipped analyzer | 3 | 4,117 | 921 | 3,196 | 354 | 209 | 1,174 | 1,912 | 358 | 110 | 62.88% | 23.17% | 33.86% |
| Shipped analyzer | 5 | 4,117 | 1,145 | 2,972 | 468 | 308 | 1,060 | 1,813 | 369 | 99 | 60.31% | 30.63% | 40.62% |
| Shipped analyzer | 10 | 4,117 | 1,539 | 2,578 | 676 | 478 | 852 | 1,643 | 385 | 83 | 58.58% | 44.24% | 50.41% |
| Shipped analyzer | all | 4,117 | 2,616 | 1,501 | 1,207 | 996 | 321 | 1,125 | 413 | 55 | 54.79% | 78.99% | 64.70% |
| Milestone 94 | 1 | 4,117 | 516 | 3,601 | 234 | 64 | 1,294 | 2,057 | 218 | 250 | 78.52% | 15.31% | 25.63% |
| Milestone 94 | 3 | 4,117 | 967 | 3,150 | 447 | 161 | 1,081 | 1,960 | 359 | 109 | 73.52% | 29.25% | 41.85% |
| Milestone 94 | 5 | 4,117 | 1,222 | 2,895 | 607 | 244 | 921 | 1,877 | 371 | 97 | 71.33% | 39.73% | 51.03% |
| Milestone 94 | 10 | 4,117 | 1,630 | 2,487 | 860 | 383 | 668 | 1,738 | 387 | 81 | 69.19% | 56.28% | 62.07% |
| Milestone 94 | all | 4,117 | 2,630 | 1,487 | 1,447 | 770 | 81 | 1,351 | 413 | 55 | 65.27% | 94.70% | 77.28% |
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

<!-- end history-unchanged-full -->

### Full history, whole head

<!-- table history-whole-head-full -->

| Order | K | Discovered | Selected | Not selected | TP | FP | FN | TN | Uncertain selected | Uncertain not selected | Precision | Recall | F1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | 1 | 4,365 | 518 | 3,847 | 228 | 75 | 1,547 | 2,046 | 215 | 254 | 75.25% | 12.85% | 21.94% |
| Shipped analyzer | 3 | 4,365 | 957 | 3,408 | 420 | 182 | 1,355 | 1,939 | 355 | 114 | 69.77% | 23.66% | 35.34% |
| Shipped analyzer | 5 | 4,365 | 1,187 | 3,178 | 544 | 277 | 1,231 | 1,844 | 366 | 103 | 66.26% | 30.65% | 41.91% |
| Shipped analyzer | 10 | 4,365 | 1,608 | 2,757 | 781 | 445 | 994 | 1,676 | 382 | 87 | 63.70% | 44.00% | 52.05% |
| Shipped analyzer | all | 4,365 | 2,861 | 1,504 | 1,451 | 996 | 324 | 1,125 | 414 | 55 | 59.30% | 81.75% | 68.74% |
| Milestone 94 | 1 | 4,365 | 529 | 3,836 | 260 | 52 | 1,515 | 2,069 | 217 | 252 | 83.33% | 14.65% | 24.92% |
| Milestone 94 | 3 | 4,365 | 995 | 3,370 | 503 | 137 | 1,272 | 1,984 | 355 | 114 | 78.59% | 28.34% | 41.66% |
| Milestone 94 | 5 | 4,365 | 1,257 | 3,108 | 673 | 217 | 1,102 | 1,904 | 367 | 102 | 75.62% | 37.92% | 50.51% |
| Milestone 94 | 10 | 4,365 | 1,699 | 2,666 | 963 | 352 | 812 | 1,769 | 384 | 85 | 73.23% | 54.25% | 62.33% |
| Milestone 94 | all | 4,365 | 2,875 | 1,490 | 1,691 | 770 | 84 | 1,351 | 414 | 55 | 68.71% | 95.27% | 79.84% |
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

<!-- end history-whole-head-full -->

## Averages over the whole head

The rules are the same as in [the study](README.md#micro-and-macro-averages).

### Vantage

<!-- table vantage-whole-head-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 57.74% |  | 80.83% |  | 67.36% |  |
| Shipped analyzer | mean over changes | 61.21% | 23 of 24 | 83.19% | 24 of 24 | 65.58% | 23 of 24 |
| Shipped analyzer | mean over repositories | 61.21% | 23 of 24 | 83.19% | 24 of 24 | 65.58% | 23 of 24 |
| Milestone 94 | all tests together | 57.74% |  | 80.83% |  | 67.36% |  |
| Milestone 94 | mean over changes | 61.21% | 23 of 24 | 83.19% | 24 of 24 | 65.58% | 23 of 24 |
| Milestone 94 | mean over repositories | 61.21% | 23 of 24 | 83.19% | 24 of 24 | 65.58% | 23 of 24 |
| Milestones 95 to 97 | all tests together | 59.04% |  | 81.67% |  | 68.53% |  |
| Milestones 95 to 97 | mean over changes | 64.90% | 23 of 24 | 84.58% | 24 of 24 | 68.96% | 23 of 24 |
| Milestones 95 to 97 | mean over repositories | 64.90% | 23 of 24 | 84.58% | 24 of 24 | 68.96% | 23 of 24 |
| Milestone 98 | all tests together | 62.43% |  | 94.17% |  | 75.08% |  |
| Milestone 98 | mean over changes | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 98 | mean over repositories | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 99 | all tests together | 62.43% |  | 94.17% |  | 75.08% |  |
| Milestone 99 | mean over changes | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |
| Milestone 99 | mean over repositories | 66.08% | 23 of 24 | 89.58% | 24 of 24 | 73.07% | 23 of 24 |

<!-- end vantage-whole-head-averages -->

### Meridian panel

<!-- table panel-whole-head-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 48.91% |  | 53.57% |  | 51.14% |  |
| Shipped analyzer | mean over changes | 76.41% | 17 of 24 | 64.76% | 24 of 24 | 76.07% | 17 of 24 |
| Shipped analyzer | mean over repositories | 76.41% | 17 of 24 | 64.76% | 24 of 24 | 76.07% | 17 of 24 |
| Milestone 94 | all tests together | 60.17% |  | 84.52% |  | 70.30% |  |
| Milestone 94 | mean over changes | 79.95% | 20 of 24 | 79.86% | 24 of 24 | 81.93% | 20 of 24 |
| Milestone 94 | mean over repositories | 79.95% | 20 of 24 | 79.86% | 24 of 24 | 81.93% | 20 of 24 |
| Milestones 95 to 97 | all tests together | 65.60% |  | 97.62% |  | 78.47% |  |
| Milestones 95 to 97 | mean over changes | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestones 95 to 97 | mean over repositories | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 98 | all tests together | 65.60% |  | 97.62% |  | 78.47% |  |
| Milestone 98 | mean over changes | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 98 | mean over repositories | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 99 | all tests together | 65.60% |  | 97.62% |  | 78.47% |  |
| Milestone 99 | mean over changes | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |
| Milestone 99 | mean over repositories | 84.88% | 24 of 24 | 97.92% | 24 of 24 | 87.26% | 24 of 24 |

<!-- end panel-whole-head-averages -->

### Full history

<!-- table history-whole-head-averages -->

| Order | Average | Precision | Defined | Recall | Defined | F1 | Defined |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped analyzer | all tests together | 59.30% |  | 81.75% |  | 68.74% |  |
| Shipped analyzer | mean over changes | 67.85% | 308 of 560 | 82.19% | 299 of 560 | 81.30% | 262 of 560 |
| Shipped analyzer | mean over repositories | 68.13% | 162 of 197 | 73.83% | 196 of 197 | 70.74% | 161 of 197 |
| Milestone 94 | all tests together | 68.71% |  | 95.27% |  | 79.84% |  |
| Milestone 94 | mean over changes | 75.96% | 317 of 560 | 92.20% | 299 of 560 | 86.83% | 285 of 560 |
| Milestone 94 | mean over repositories | 77.14% | 182 of 197 | 88.10% | 196 of 197 | 80.50% | 182 of 197 |
| Milestones 95 to 97 | all tests together | 69.57% |  | 96.62% |  | 80.90% |  |
| Milestones 95 to 97 | mean over changes | 76.85% | 321 of 560 | 94.78% | 299 of 560 | 88.23% | 289 of 560 |
| Milestones 95 to 97 | mean over repositories | 78.64% | 186 of 197 | 92.04% | 196 of 197 | 82.82% | 186 of 197 |
| Milestone 98 | all tests together | 69.57% |  | 96.62% |  | 80.90% |  |
| Milestone 98 | mean over changes | 76.85% | 321 of 560 | 94.78% | 299 of 560 | 88.23% | 289 of 560 |
| Milestone 98 | mean over repositories | 78.64% | 186 of 197 | 92.04% | 196 of 197 | 82.82% | 186 of 197 |
| Milestone 99 | all tests together | 69.57% |  | 96.62% |  | 80.90% |  |
| Milestone 99 | mean over changes | 76.85% | 321 of 560 | 94.78% | 299 of 560 | 88.23% | 289 of 560 |
| Milestone 99 | mean over repositories | 78.64% | 186 of 197 | 92.04% | 196 of 197 | 82.82% | 186 of 197 |

<!-- end history-whole-head-averages -->

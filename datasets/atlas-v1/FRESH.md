# Prospective observations

The [screen](screen/TRACE.md) documents the 23 paired projects and their draft labels. The [interrupted reference join](attempt-1/README.md) preceded the [first complete observation](fresh-first.json). No project was replaced after measurement. Counts below use all unchanged definitions. See [all budgets](BUDGETS.md) for both pools.

The complete order and evidence categories agreed across every arm
on every project. No new Atlas decision was recorded here. Fifteen
projects had full unchanged recall. Eight received no unchanged
recommendations and account for all 31 misses. Precision is undefined
in these eight cases. The [source analysis](TRANSFER.md) groups
the misses, false positives and one direct textual omission.

## Project outcomes

| Case | Cohort | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction | Δ TP | Δ FP | Assumed Δ TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [`atlas_adapter`](screen/atlas_adapter.json) | general | 1 | 2 | 0 | 2 | 33.33% | 100.00% | 50.00% | 60.00% | 2 | 0 | 5 | 28.57% | 0 | 0 | 0 |
| [`atlas_admin`](screen/atlas_admin.json) | general | 5 | 7 | 0 | 0 | 41.67% | 100.00% | 58.82% | 41.67% | 0 | 0 | 12 | 0.00% | 0 | 0 | 0 |
| [`atlas_document`](screen/atlas_document.json) | general | 1 | 5 | 0 | 0 | 16.67% | 100.00% | 28.57% | 16.67% | 0 | 0 | 6 | 0.00% | 0 | 0 | 0 |
| [`atlas_endpoint`](screen/atlas_endpoint.json) | enriched | 1 | 0 | 0 | 9 | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 1 | 90.00% | 0 | 0 | 0 |
| [`atlas_extract`](screen/atlas_extract.json) | general | 7 | 0 | 0 | 3 | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 7 | 30.00% | 0 | 0 | 0 |
| [`atlas_forbidden`](screen/atlas_forbidden.json) | enriched | 0 | 0 | 1 | 4 | — | 0.00% | — | 80.00% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_format`](screen/atlas_format.json) | enriched | 6 | 0 | 0 | 1 | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 6 | 14.29% | 0 | 0 | 0 |
| [`atlas_freezer`](screen/atlas_freezer.json) | enriched | 0 | 0 | 4 | 1 | — | 0.00% | — | 20.00% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_inject`](screen/atlas_inject.json) | enriched | 0 | 0 | 6 | 2 | — | 0.00% | — | 25.00% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_join`](screen/atlas_join.json) | general | 2 | 2 | 0 | 1 | 50.00% | 100.00% | 66.67% | 60.00% | 0 | 0 | 4 | 20.00% | 0 | 0 | 0 |
| [`atlas_keys`](screen/atlas_keys.json) | enriched | 1 | 2 | 0 | 2 | 33.33% | 100.00% | 50.00% | 60.00% | 0 | 0 | 3 | 40.00% | 0 | 0 | 0 |
| [`atlas_learn`](screen/atlas_learn.json) | general | 1 | 0 | 0 | 3 | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 1 | 75.00% | 0 | 0 | 0 |
| [`atlas_limits`](screen/atlas_limits.json) | enriched | 0 | 0 | 1 | 1 | — | 0.00% | — | 50.00% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_loaders`](screen/atlas_loaders.json) | enriched | 0 | 0 | 3 | 4 | — | 0.00% | — | 57.14% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_matrix`](screen/atlas_matrix.json) | general | 3 | 0 | 0 | 1 | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 3 | 25.00% | 0 | 0 | 0 |
| [`atlas_padding`](screen/atlas_padding.json) | enriched | 4 | 6 | 0 | 2 | 40.00% | 100.00% | 57.14% | 50.00% | 0 | 0 | 10 | 16.67% | 0 | 0 | 0 |
| [`atlas_preprocess`](screen/atlas_preprocess.json) | general | 0 | 0 | 2 | 5 | — | 0.00% | — | 71.43% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_processor`](screen/atlas_processor.json) | general | 0 | 0 | 5 | 9 | — | 0.00% | — | 64.29% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_profiler`](screen/atlas_profiler.json) | enriched | 1 | 9 | 0 | 0 | 10.00% | 100.00% | 18.18% | 10.00% | 0 | 0 | 10 | 0.00% | 0 | 0 | 0 |
| [`atlas_send`](screen/atlas_send.json) | general | 5 | 6 | 0 | 0 | 45.45% | 100.00% | 62.50% | 45.45% | 0 | 0 | 11 | 0.00% | 0 | 0 | 0 |
| [`atlas_template`](screen/atlas_template.json) | enriched | 0 | 0 | 9 | 4 | — | 0.00% | — | 30.77% | 0 | 0 | 0 | 100.00% | 0 | 0 | 0 |
| [`atlas_variance`](screen/atlas_variance.json) | general | 4 | 3 | 0 | 5 | 57.14% | 100.00% | 72.73% | 75.00% | 0 | 0 | 7 | 41.67% | 0 | 0 | 0 |
| [`atlas_wrapped`](screen/atlas_wrapped.json) | enriched | 1 | 5 | 0 | 0 | 16.67% | 100.00% | 28.57% | 16.67% | 3 | 0 | 9 | 0.00% | 0 | 0 | 0 |

Deltas compare primary with Safe Runner. The last column compares conditional with primary.

## Overlapping source mechanisms

A project can have several tags. These rows cannot be summed. The enriched quota has no primary generator case. A secondary tag does not establish that a rule fired.

| Tag | Cases | TP | FP | FN | TN | Precision | Recall | F1 | Accuracy | Uncertain | Unclassified | Selected | Reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `argument` | 15 | 27 | 36 | 16 | 38 | 42.86% | 62.79% | 50.94% | 55.56% | 3 | 0 | 66 | 45.00% |
| `async` | 1 | 1 | 0 | 0 | 9 | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 1 | 90.00% |
| `callback` | 3 | 7 | 9 | 4 | 2 | 43.75% | 63.64% | 51.85% | 40.91% | 0 | 0 | 16 | 27.27% |
| `closure` | 4 | 5 | 11 | 11 | 13 | 31.25% | 31.25% | 31.25% | 45.00% | 3 | 0 | 19 | 55.81% |
| `companion` | 7 | 13 | 21 | 1 | 23 | 38.24% | 92.86% | 54.17% | 62.07% | 2 | 0 | 36 | 40.00% |
| `descriptor` | 1 | 1 | 0 | 0 | 9 | 100.00% | 100.00% | 100.00% | 100.00% | 0 | 0 | 1 | 90.00% |
| `exception` | 2 | 1 | 2 | 1 | 3 | 33.33% | 50.00% | 40.00% | 57.14% | 0 | 0 | 3 | 57.14% |
| `fixture` | 7 | 7 | 2 | 24 | 19 | 77.78% | 22.58% | 35.00% | 50.00% | 2 | 0 | 11 | 79.63% |
| `framework` | 15 | 22 | 31 | 25 | 37 | 41.51% | 46.81% | 44.00% | 51.30% | 2 | 0 | 55 | 52.99% |
| `generator` | 2 | 2 | 2 | 9 | 5 | 50.00% | 18.18% | 26.67% | 38.89% | 0 | 0 | 4 | 77.78% |
| `inherited` | 1 | 1 | 2 | 0 | 2 | 33.33% | 100.00% | 50.00% | 60.00% | 2 | 0 | 5 | 28.57% |
| `parser` | 5 | 13 | 8 | 5 | 15 | 61.90% | 72.22% | 66.67% | 68.29% | 0 | 0 | 21 | 48.78% |
| `plugin` | 3 | 0 | 0 | 16 | 9 | — | 0.00% | — | 36.00% | 0 | 0 | 0 | 100.00% |
| `proxy` | 2 | 0 | 0 | 15 | 6 | — | 0.00% | — | 28.57% | 0 | 0 | 0 | 100.00% |
| `receiver` | 5 | 2 | 5 | 12 | 18 | 28.57% | 14.29% | 19.05% | 54.05% | 3 | 0 | 10 | 75.00% |
| `registration` | 8 | 8 | 26 | 15 | 19 | 23.53% | 34.78% | 28.07% | 39.71% | 3 | 0 | 37 | 47.89% |
| `setup` | 8 | 17 | 24 | 1 | 19 | 41.46% | 94.44% | 57.63% | 59.02% | 0 | 0 | 41 | 32.79% |
| `stored` | 1 | 1 | 9 | 0 | 0 | 10.00% | 100.00% | 18.18% | 10.00% | 0 | 0 | 10 | 0.00% |

## Repository-clustered paired differences

Entries compare the second arm with the first in percentage points. Limits are paired 2.5th and 97.5th percentiles of 2,000 seeded repository resamples. Parentheses give the number of defined comparisons. Constant differences describe these comparisons only. This purposive sample supports no population estimate.

| Panel | Pair | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| atlas-enriched | `safe_runner/combined` | +0.00 to +0.00 (1999) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (1999) |
| atlas-enriched | `safe_runner/conditional` | +0.00 to +0.00 (1999) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (1999) |
| atlas-enriched | `safe_runner/ranking` | +0.00 to +0.00 (1999) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (1999) |
| atlas-enriched | `shipped/combined` | +0.00 to +0.00 (1999) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (1999) |
| atlas-general | `safe_runner/combined` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |
| atlas-general | `safe_runner/conditional` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |
| atlas-general | `safe_runner/ranking` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |
| atlas-general | `shipped/combined` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |
| fresh | `safe_runner/combined` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |
| fresh | `safe_runner/conditional` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |
| fresh | `safe_runner/ranking` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |
| fresh | `shipped/combined` | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) | +0.00 to +0.00 (2000) |

## Exact remaining false positives and unknowns

### atlas_adapter

- `tests/test_builders.py::test_build_auth_headers` · unaffected, selected
- `tests/test_builders.py::test_build_data` · unaffected, selected
- `tests/test_builders.py::test_ssl_context_checks_hostname` · uncertain, selected
- `tests/test_builders.py::test_wrapper_checks_hostname` · uncertain, selected

### atlas_admin

- `tests/test_admin.py::NestedAdminTests.test_bulk_delete_confirmation_has_parent_context` · unaffected, selected
- `tests/test_admin.py::NestedAdminTests.test_child_change_form_action` · unaffected, selected
- `tests/test_admin.py::NestedAdminTests.test_child_changelist_is_scoped_to_parent` · unaffected, selected
- `tests/test_admin.py::NestedAdminTests.test_child_delete_responses` · unaffected, selected
- `tests/test_admin.py::NestedAdminTests.test_custom_subadmin_label_follows_collection_navigation` · unaffected, selected
- `tests/test_admin.py::NestedAdminTests.test_nested_views_and_templates_render` · unaffected, selected
- `tests/test_admin.py::NestedAdminTests.test_nested_views_require_ancestor_permissions` · unaffected, selected

### atlas_document

- `tests/test_flask_weasyprint.py::test_dispatcher` · unaffected, selected
- `tests/test_flask_weasyprint.py::test_funky_urls` · unaffected, selected
- `tests/test_flask_weasyprint.py::test_redirects` · unaffected, selected
- `tests/test_flask_weasyprint.py::test_url_fetcher` · unaffected, selected
- `tests/test_flask_weasyprint.py::test_wrappers` · unaffected, selected

### atlas_join

- `tests/test_enumerate_fix.py::test_range_len_fix` · unaffected, selected
- `tests/test_no_transform.py::test_no_transform` · unaffected, selected

### atlas_keys

- `tests/test_convert_keys.py::ConvertKeysTest.test_convert_dict_keys_to_camel_case` · unaffected, selected
- `tests/test_convert_keys.py::ConvertKeysTest.test_invalid_option_parse_keys` · unaffected, selected

### atlas_padding

- `tests/fmt_test.py::test_AnnotationTest` · unaffected, selected
- `tests/fmt_test.py::test_all` · unaffected, selected
- `tests/fmt_test.py::test_complex` · unaffected, selected
- `tests/fmt_test.py::test_from_string` · unaffected, selected
- `tests/fmt_test.py::test_simple` · unaffected, selected
- `tests/fmt_test.py::test_thrift_test` · unaffected, selected

### atlas_profiler

- `tests/test_unit.py::test_check_memory` · unaffected, selected
- `tests/test_unit.py::test_cpu_info_detailed` · unaffected, selected
- `tests/test_unit.py::test_cpu_info_smoke` · unaffected, selected
- `tests/test_unit.py::test_dict_keys` · unaffected, selected
- `tests/test_unit.py::test_dict_values` · unaffected, selected
- `tests/test_unit.py::test_mem_info_detailed` · unaffected, selected
- `tests/test_unit.py::test_mem_info_smoke` · unaffected, selected
- `tests/test_unit.py::test_negative` · unaffected, selected
- `tests/test_unit.py::test_node_smoke` · unaffected, selected

### atlas_send

- `tests/test_extension.py::SendGridTest.test_fails_no_content` · unaffected, selected
- `tests/test_extension.py::SendGridTest.test_fails_no_key` · unaffected, selected
- `tests/test_extension.py::SendGridTest.test_fails_no_sender` · unaffected, selected
- `tests/test_extension.py::SendGridTest.test_get_api_key` · unaffected, selected
- `tests/test_extension.py::SendGridTest.test_hello_email` · unaffected, selected
- `tests/test_extension.py::SendGridTest.test_kitchenSink` · unaffected, selected

### atlas_variance

- `tests/test_sklearn_equality.py::test_micro_precision` · unaffected, selected
- `tests/test_sklearn_equality.py::test_run_metrics` · unaffected, selected
- `tests/test_sklearn_equality.py::test_run_metrics_bootstrap` · unaffected, selected

### atlas_wrapped

- `tests/test_class_decoration.py::test_deepcopying` · uncertain, selected
- `tests/test_class_decoration.py::test_parallelizing` · uncertain, selected
- `tests/test_class_decoration.py::test_pickling` · uncertain, selected
- `tests/test_decorator.py::test_decoration` · unaffected, selected
- `tests/test_utils.py::test_class_registration` · unaffected, selected
- `tests/test_utils.py::test_is_wrapped` · unaffected, selected
- `tests/test_utils.py::test_python_version` · unaffected, selected
- `tests/test_utils.py::test_wrapped_class` · unaffected, selected

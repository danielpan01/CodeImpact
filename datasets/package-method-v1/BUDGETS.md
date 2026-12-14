# ULID regression ranking at fixed budgets

Read each budget row using the ranks in its section. For example, 1–3 picks the first three tests in order. The tables include every affected miss, even beyond rank ten. Uncertain picks consume capacity and are excluded from precision. Every discovered definition has a draft. All slots are used.

The unchanged competition is identical across the two inputs. It uses the 192 shared, unchanged definitions. The other two tables include each complete head. The [original tables](../real-bound-alias-v1/BUDGETS.md) give the preceding picks. The [successor receipt](successor.json) records the full ID lists, before and after, with displacements and revision evidence.

## Unchanged tests in both projections

| K | Picks | Affected | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 1 | — | — | 2, 55, 65, 151 | 1/1 | 1/5 |
| 3 | 1–3 | 1, 2 | — | 3 | 55, 65, 151 | 2/2 | 2/5 |
| 5 | 1–5 | 1, 2 | 4, 5 | 3 | 55, 65, 151 | 2/4 | 2/5 |
| 10 | 1–10 | 1, 2 | 4, 5, 6, 9, 10 | 3, 7, 8 | 55, 65, 151 | 2/7 | 2/5 |

| Rank | Prior | Test ID | Draft | Score | Evidence |
| ---: | ---: | --- | --- | ---: | --- |
| 1 | 107 | `tests/test_bugs.py::test_github_issue_452` | affected | 82 | Call to Api.new · both |
| 2 | 108 | `tests/test_bugs.py::test_github_issue_463` | affected | 82 | Call to Api.new · both |
| 3 | 1 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | Module/import fallback · both |
| 4 | 2 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | Module/import fallback · both |
| 5 | 3 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | Module/import fallback · both |
| 6 | 4 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | Module/import fallback · both |
| 7 | 5 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | Module/import fallback · both |
| 8 | 6 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | 40 | Module/import fallback · both |
| 9 | 7 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_randomness_type` | unaffected | 40 | Module/import fallback · both |
| 10 | 8 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_timestamp_type` | unaffected | 40 | Module/import fallback · both |
| 11 | 9 | `tests/test_api_package.py::test_create_randomness_bytes_returns_ulid_instance` | unaffected | 40 | Module/import fallback · both |
| 12 | 10 | `tests/test_api_package.py::test_create_randomness_float_returns_ulid_instance` | unaffected | 40 | Module/import fallback · both |
| 55 | 53 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 40 | Module/import fallback · both |
| 65 | 63 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 40 | Module/import fallback · both |
| 109 | 109 | `tests/test_bugs.py::test_github_issue_58` | unaffected | 40 | Module/import fallback · both |
| 151 | 151 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 40 | Module/import fallback · both |

## Full pair including changed tests

| K | Picks | Affected | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 1 | — | — | 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 74, 84, 170 | 1/1 | 1/18 |
| 3 | 1–3 | 1, 3 | 2 | — | 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 74, 84, 170 | 2/3 | 2/18 |
| 5 | 1–5 | 1, 3, 4, 5 | 2 | — | 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 74, 84, 170 | 4/5 | 4/18 |
| 10 | 1–10 | 1, 3, 4, 5, 7, 8, 9, 10 | 2, 6 | — | 11, 12, 13, 14, 15, 20, 21, 74, 84, 170 | 8/10 | 8/18 |

| Rank | Prior | Test ID | Draft | Score | Evidence |
| ---: | ---: | --- | --- | ---: | --- |
| 1 | 1 | `tests/test_api_api.py::test_api_new_calls_provider_new` | affected | 90 | Direct edit · after |
| 2 | 2 | `tests/test_api_default.py::test_module_api_uses_correct_provider` | unaffected | 90 | Direct edit · after |
| 3 | 3 | `tests/test_api_microsecond.py::test_module_api_uses_correct_provider` | affected | 90 | Direct edit · after |
| 4 | 4 | `tests/test_api_microsecond.py::test_module_exposes_expected_interface` | affected | 90 | Direct edit · after |
| 5 | 5 | `tests/test_api_microsecond.py::test_module_has_dunder_all` | affected | 90 | Direct edit · after |
| 6 | 6 | `tests/test_api_monotonic.py::test_module_api_uses_correct_provider` | unaffected | 90 | Direct edit · after |
| 7 | 7 | `tests/test_providers_default.py::test_provider_new_returns_bytes_pair` | affected | 90 | Direct edit · after |
| 8 | 8 | `tests/test_providers_microsecond.py::test_provider_derives_from_base` | affected | 90 | Direct edit · after |
| 9 | 9 | `tests/test_providers_microsecond.py::test_provider_new_returns_bytes_pair` | affected | 90 | Direct edit · after |
| 10 | 10 | `tests/test_providers_microsecond.py::test_provider_new_returns_randomness_with_microseconds` | affected | 90 | Direct edit · after |
| 11 | 11 | `tests/test_providers_microsecond.py::test_provider_randomness_returns_bytes` | affected | 90 | Direct edit · after |
| 12 | 12 | `tests/test_providers_microsecond.py::test_provider_timestamp_returns_bytes` | affected | 90 | Direct edit · after |
| 13 | 13 | `tests/test_providers_microsecond.py::test_provider_timestamp_uses_time_epoch` | affected | 90 | Direct edit · after |
| 14 | 14 | `tests/test_providers_monotonic.py::test_provider_new_returns_bytes_pair` | affected | 90 | Direct edit · after |
| 15 | 15 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | 90 | Direct edit · both |
| 20 | 126 | `tests/test_bugs.py::test_github_issue_452` | affected | 82 | Call to Api.new · both |
| 21 | 127 | `tests/test_bugs.py::test_github_issue_463` | affected | 82 | Call to Api.new · both |
| 74 | 72 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 40 | Module/import fallback · both |
| 84 | 82 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 40 | Module/import fallback · both |
| 128 | 128 | `tests/test_bugs.py::test_github_issue_58` | unaffected | 40 | Module/import fallback · both |
| 170 | 170 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 40 | Module/import fallback · both |

## Production-only projection with all base tests

| K | Picks | Affected | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 1 | — | — | 2, 9, 10, 57, 67, 152, 154 | 1/1 | 1/8 |
| 3 | 1–3 | 1, 2 | — | 3 | 9, 10, 57, 67, 152, 154 | 2/2 | 2/8 |
| 5 | 1–5 | 1, 2 | 4, 5 | 3 | 9, 10, 57, 67, 152, 154 | 2/4 | 2/8 |
| 10 | 1–10 | 1, 2, 9, 10 | 4, 5, 6 | 3, 7, 8 | 57, 67, 152, 154 | 4/7 | 4/8 |

| Rank | Prior | Test ID | Draft | Score | Evidence |
| ---: | ---: | --- | --- | ---: | --- |
| 1 | 109 | `tests/test_bugs.py::test_github_issue_452` | affected | 82 | Call to Api.new · both |
| 2 | 110 | `tests/test_bugs.py::test_github_issue_463` | affected | 82 | Call to Api.new · both |
| 3 | 1 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | Module/import fallback · both |
| 4 | 2 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | Module/import fallback · both |
| 5 | 3 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | Module/import fallback · both |
| 6 | 4 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | Module/import fallback · both |
| 7 | 5 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | Module/import fallback · both |
| 8 | 6 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | 40 | Module/import fallback · both |
| 9 | 7 | `tests/test_api_api.py::test_api_new_calls_provider_randomness` | affected | 40 | Module/import fallback · both |
| 10 | 8 | `tests/test_api_api.py::test_api_new_calls_provider_timestamp` | affected | 40 | Module/import fallback · both |
| 11 | 9 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_randomness_type` | unaffected | 40 | Module/import fallback · both |
| 12 | 10 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_timestamp_type` | unaffected | 40 | Module/import fallback · both |
| 57 | 55 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 40 | Module/import fallback · both |
| 67 | 65 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 40 | Module/import fallback · both |
| 111 | 111 | `tests/test_bugs.py::test_github_issue_58` | unaffected | 40 | Module/import fallback · both |
| 152 | 152 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | 40 | Module/import fallback · both |
| 154 | 154 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 40 | Module/import fallback · both |

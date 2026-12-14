# ULID regression ranking at fixed budgets

Read each budget row using the ranks in its section. For example, 1–3 picks the first three tests in order. The tables include every affected miss, even beyond rank ten. Uncertain picks consume capacity and are excluded from precision. Every discovered definition has a draft. All slots are used.

The unchanged competition is identical across the two inputs. It uses the 192 shared, unchanged definitions. The other two tables include each complete head. The [module-fixture tables](../module-fixture-v1/BUDGETS.md) give the preceding picks. The [successor receipt](successor.json) records the full ID lists, before and after, with displacements and revision evidence.

## Unchanged tests in both projections

| K | Picks | Affected | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 1 | — | — | 2, 3, 4, 5 | 1/1 | 1/5 |
| 3 | 1–3 | 1, 2, 3 | — | — | 4, 5 | 3/3 | 3/5 |
| 5 | 1–5 | 1, 2, 3, 4, 5 | — | — | — | 5/5 | 5/5 |
| 10 | 1–10 | 1, 2, 3, 4, 5 | 7, 8, 9 | 6, 10 | — | 5/8 | 5/5 |

| Rank | Prior | Test ID | Draft | Score | Evidence |
| ---: | ---: | --- | --- | ---: | --- |
| 1 | 1 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 84 | Call to Api.new · both |
| 2 | 2 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 84 | Call to Api.new · both |
| 3 | 3 | `tests/test_bugs.py::test_github_issue_452` | affected | 84 | Call to Api.new · both |
| 4 | 4 | `tests/test_bugs.py::test_github_issue_463` | affected | 84 | Call to Api.new · both |
| 5 | 151 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 50 | Export-list read (module) · both |
| 6 | 5 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | Module/import fallback · both |
| 7 | 6 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | Module/import fallback · both |
| 8 | 7 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | Module/import fallback · both |
| 9 | 8 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | Module/import fallback · both |
| 10 | 9 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | Module/import fallback · both |
| 11 | 10 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | 40 | Module/import fallback · both |
| 59 | 58 | `tests/test_api_package.py::test_package_has_dunder_all` | unaffected | 40 | Module/import fallback · both |
| 151 | 150 | `tests/test_providers_package.py::test_package_has_default_provider` | unaffected | 40 | Module/import fallback · both |
| 152 | 152 | `tests/test_providers_package.py::test_package_has_monotonic_provider` | unaffected | 40 | Module/import fallback · both |

## Full pair including changed tests

| K | Picks | Affected | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 1 | — | — | 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 23, 24 | 1/1 | 1/18 |
| 3 | 1–3 | 1, 3 | 2 | — | 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 23, 24 | 2/3 | 2/18 |
| 5 | 1–5 | 1, 3, 4, 5 | 2 | — | 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 23, 24 | 4/5 | 4/18 |
| 10 | 1–10 | 1, 3, 4, 5, 7, 8, 9, 10 | 2, 6 | — | 11, 12, 13, 14, 15, 20, 21, 22, 23, 24 | 8/10 | 8/18 |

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
| 20 | 20 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 84 | Call to Api.new · both |
| 21 | 21 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 84 | Call to Api.new · both |
| 22 | 22 | `tests/test_bugs.py::test_github_issue_452` | affected | 84 | Call to Api.new · both |
| 23 | 23 | `tests/test_bugs.py::test_github_issue_463` | affected | 84 | Call to Api.new · both |
| 24 | 170 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 50 | Export-list read (module) · both |
| 78 | 77 | `tests/test_api_package.py::test_package_has_dunder_all` | unaffected | 40 | Module/import fallback · both |
| 170 | 169 | `tests/test_providers_package.py::test_package_has_default_provider` | unaffected | 40 | Module/import fallback · both |
| 171 | 171 | `tests/test_providers_package.py::test_package_has_monotonic_provider` | unaffected | 40 | Module/import fallback · both |

## Production-only projection with all base tests

| K | Picks | Affected | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 1 | — | — | 2, 3, 4, 5, 12, 13, 153 | 1/1 | 1/8 |
| 3 | 1–3 | 1, 2, 3 | — | — | 4, 5, 12, 13, 153 | 3/3 | 3/8 |
| 5 | 1–5 | 1, 2, 3, 4, 5 | — | — | 12, 13, 153 | 5/5 | 5/8 |
| 10 | 1–10 | 1, 2, 3, 4, 5 | 7, 8, 9 | 6, 10 | 12, 13, 153 | 5/8 | 5/8 |

| Rank | Prior | Test ID | Draft | Score | Evidence |
| ---: | ---: | --- | --- | ---: | --- |
| 1 | 1 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 84 | Call to Api.new · both |
| 2 | 2 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 84 | Call to Api.new · both |
| 3 | 3 | `tests/test_bugs.py::test_github_issue_452` | affected | 84 | Call to Api.new · both |
| 4 | 4 | `tests/test_bugs.py::test_github_issue_463` | affected | 84 | Call to Api.new · both |
| 5 | 154 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 50 | Export-list read (module) · both |
| 6 | 5 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | Module/import fallback · both |
| 7 | 6 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | Module/import fallback · both |
| 8 | 7 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | Module/import fallback · both |
| 9 | 8 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | Module/import fallback · both |
| 10 | 9 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | Module/import fallback · both |
| 11 | 10 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | 40 | Module/import fallback · both |
| 12 | 11 | `tests/test_api_api.py::test_api_new_calls_provider_randomness` | affected | 40 | Module/import fallback · both |
| 13 | 12 | `tests/test_api_api.py::test_api_new_calls_provider_timestamp` | affected | 40 | Module/import fallback · both |
| 61 | 60 | `tests/test_api_package.py::test_package_has_dunder_all` | unaffected | 40 | Module/import fallback · both |
| 153 | 152 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | 40 | Module/import fallback · both |
| 154 | 153 | `tests/test_providers_package.py::test_package_has_default_provider` | unaffected | 40 | Module/import fallback · both |
| 155 | 155 | `tests/test_providers_package.py::test_package_has_monotonic_provider` | unaffected | 40 | Module/import fallback · both |

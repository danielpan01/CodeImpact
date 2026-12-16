# ULID fixture instance picks and misses

[Source trace and limits](README.md) · [Exact witnesses and edge IDs](successor.json)

Each table includes every draft-affected test, every uncertain test and every pick at the four budgets. Rows are ordered by the new rank. Read **P** in rank order for the exact picks. **M** marks an affected miss and · indicates another test outside the cutoff. A change from P to · or M is a displacement. Arrows compare the archived analyzer to the successor. All slots fill.

## Production-only projection, 199 base tests

| Rank | Score | Test ID | Draft | K = 1 | K = 3 | K = 5 | K = 10 |
| ---: | ---: | --- | --- | :---: | :---: | :---: | :---: |
| 13 → 1 | 40 → 86 | `tests/test_api_api.py::test_api_new_calls_provider_randomness` | affected | M → P | M → P | M → P | M → P |
| 14 → 2 | 40 → 86 | `tests/test_api_api.py::test_api_new_calls_provider_timestamp` | affected | M | M → P | M → P | M → P |
| 1 → 3 | 84 → 86 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | P → M | P | P | P |
| 2 → 4 | 84 → 86 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | M | P → M | P | P |
| 3 → 5 | 84 → 86 | `tests/test_bugs.py::test_github_issue_452` | affected | M | P → M | P | P |
| 4 → 6 | 84 → 86 | `tests/test_bugs.py::test_github_issue_463` | affected | M | M | P → M | P |
| 5 → 7 | 50 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | M | M | P → M | P |
| 6 → 8 | 50 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | M | M | M | P |
| 7 → 9 | 40 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | · | · | · | P |
| 8 → 10 | 40 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | · | · | · | P |
| 9 → 11 | 40 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | · | · | · | P → · |
| 10 → 12 | 40 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | · | · | · | P → · |
| 11 → 13 | 40 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | · | · | · | · |
| 12 → 14 | 40 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | · | · | · | · |

## Full pair, 211 head tests

| Rank | Score | Test ID | Draft | K = 1 | K = 3 | K = 5 | K = 10 |
| ---: | ---: | --- | --- | :---: | :---: | :---: | :---: |
| 1 | 90 | `tests/test_api_api.py::test_api_new_calls_provider_new` | affected | P | P | P | P |
| 2 | 90 | `tests/test_api_default.py::test_module_api_uses_correct_provider` | unaffected | · | P | P | P |
| 3 | 90 | `tests/test_api_microsecond.py::test_module_api_uses_correct_provider` | affected | M | P | P | P |
| 4 | 90 | `tests/test_api_microsecond.py::test_module_exposes_expected_interface` | affected | M | M | P | P |
| 5 | 90 | `tests/test_api_microsecond.py::test_module_has_dunder_all` | affected | M | M | P | P |
| 6 | 90 | `tests/test_api_monotonic.py::test_module_api_uses_correct_provider` | unaffected | · | · | · | P |
| 7 | 90 | `tests/test_providers_default.py::test_provider_new_returns_bytes_pair` | affected | M | M | M | P |
| 8 | 90 | `tests/test_providers_microsecond.py::test_provider_derives_from_base` | affected | M | M | M | P |
| 9 | 90 | `tests/test_providers_microsecond.py::test_provider_new_returns_bytes_pair` | affected | M | M | M | P |
| 10 | 90 | `tests/test_providers_microsecond.py::test_provider_new_returns_randomness_with_microseconds` | affected | M | M | M | P |
| 11 | 90 | `tests/test_providers_microsecond.py::test_provider_randomness_returns_bytes` | affected | M | M | M | M |
| 12 | 90 | `tests/test_providers_microsecond.py::test_provider_timestamp_returns_bytes` | affected | M | M | M | M |
| 13 | 90 | `tests/test_providers_microsecond.py::test_provider_timestamp_uses_time_epoch` | affected | M | M | M | M |
| 14 | 90 | `tests/test_providers_monotonic.py::test_provider_new_returns_bytes_pair` | affected | M | M | M | M |
| 15 | 90 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | M | M | M | M |
| 20 | 84 → 87 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | M | M | M | M |
| 21 | 84 → 87 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | M | M | M | M |
| 22 | 84 → 87 | `tests/test_bugs.py::test_github_issue_452` | affected | M | M | M | M |
| 23 | 84 → 87 | `tests/test_bugs.py::test_github_issue_463` | affected | M | M | M | M |
| 24 | 50 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | M | M | M | M |
| 25 | 40 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | · | · | · | · |
| 26 | 40 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | · | · | · | · |
| 27 | 40 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | · | · | · | · |
| 28 | 40 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | · | · | · | · |
| 29 | 40 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | · | · | · | · |
| 30 | 40 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | · | · | · | · |

## Common unchanged tests, 192 definitions in both projections

Both projections have the same ranks and picks. The score column uses the production-only projection. The four callers that rise to 86 here rise to 87 in the full graph. All other scores agree.

| Rank | Score | Test ID | Draft | K = 1 | K = 3 | K = 5 | K = 10 |
| ---: | ---: | --- | --- | :---: | :---: | :---: | :---: |
| 1 | 84 → 86 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | P | P | P | P |
| 2 | 84 → 86 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | M | P | P | P |
| 3 | 84 → 86 | `tests/test_bugs.py::test_github_issue_452` | affected | M | P | P | P |
| 4 | 84 → 86 | `tests/test_bugs.py::test_github_issue_463` | affected | M | M | P | P |
| 5 | 50 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | M | M | P | P |
| 6 | 40 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | · | · | · | P |
| 7 | 40 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | · | · | · | P |
| 8 | 40 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | · | · | · | P |
| 9 | 40 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | · | · | · | P |
| 10 | 40 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | · | · | · | P |
| 11 | 40 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | · | · | · | · |

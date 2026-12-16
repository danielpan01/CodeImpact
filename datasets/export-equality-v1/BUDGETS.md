# ULID picks and misses at fixed budgets

[Source trace and metrics](README.md) · [Exact before and after lists and witnesses](successor.json)

Each table covers every affected draft and every test picked by either
engine at K = 1, 3, 5 or 10. **P** means picked, **M** means missed
affected draft, and a dot means outside the budget for another label.
An arrow shows a change from the archived engine to the successor.
Read the picks in the corresponding rank order. No slots are unused.
The rank is among the stated population only.

## Production-only change with all 199 base tests

| Rank | Test ID | Draft | K = 1 | K = 3 | K = 5 | K = 10 |
| ---: | --- | --- | :---: | :---: | :---: | :---: |
| 1 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | P | P | P | P |
| 2 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | M | P | P | P |
| 3 | `tests/test_bugs.py::test_github_issue_452` | affected | M | P | P | P |
| 4 | `tests/test_bugs.py::test_github_issue_463` | affected | M | M | P | P |
| 153 → 5 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | M | M | M → P | M → P |
| 5 → 6 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | M | M | P → M | P |
| 6 → 7 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | · | · | · | P |
| 7 → 8 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | · | · | · | P |
| 8 → 9 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | · | · | · | P |
| 9 → 10 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | · | · | · | P |
| 10 → 11 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | · | · | · | P → · |
| 12 → 13 | `tests/test_api_api.py::test_api_new_calls_provider_randomness` | affected | M | M | M | M |
| 13 → 14 | `tests/test_api_api.py::test_api_new_calls_provider_timestamp` | affected | M | M | M | M |

## Full upstream pair with all 211 head tests

| Rank | Test ID | Draft | K = 1 | K = 3 | K = 5 | K = 10 |
| ---: | --- | --- | :---: | :---: | :---: | :---: |
| 1 | `tests/test_api_api.py::test_api_new_calls_provider_new` | affected | P | P | P | P |
| 2 | `tests/test_api_default.py::test_module_api_uses_correct_provider` | unaffected | · | P | P | P |
| 3 | `tests/test_api_microsecond.py::test_module_api_uses_correct_provider` | affected | M | P | P | P |
| 4 | `tests/test_api_microsecond.py::test_module_exposes_expected_interface` | affected | M | M | P | P |
| 5 | `tests/test_api_microsecond.py::test_module_has_dunder_all` | affected | M | M | P | P |
| 6 | `tests/test_api_monotonic.py::test_module_api_uses_correct_provider` | unaffected | · | · | · | P |
| 7 | `tests/test_providers_default.py::test_provider_new_returns_bytes_pair` | affected | M | M | M | P |
| 8 | `tests/test_providers_microsecond.py::test_provider_derives_from_base` | affected | M | M | M | P |
| 9 | `tests/test_providers_microsecond.py::test_provider_new_returns_bytes_pair` | affected | M | M | M | P |
| 10 | `tests/test_providers_microsecond.py::test_provider_new_returns_randomness_with_microseconds` | affected | M | M | M | P |
| 11 | `tests/test_providers_microsecond.py::test_provider_randomness_returns_bytes` | affected | M | M | M | M |
| 12 | `tests/test_providers_microsecond.py::test_provider_timestamp_returns_bytes` | affected | M | M | M | M |
| 13 | `tests/test_providers_microsecond.py::test_provider_timestamp_uses_time_epoch` | affected | M | M | M | M |
| 14 | `tests/test_providers_monotonic.py::test_provider_new_returns_bytes_pair` | affected | M | M | M | M |
| 15 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | M | M | M | M |
| 20 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | M | M | M | M |
| 21 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | M | M | M | M |
| 22 | `tests/test_bugs.py::test_github_issue_452` | affected | M | M | M | M |
| 23 | `tests/test_bugs.py::test_github_issue_463` | affected | M | M | M | M |
| 24 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | M | M | M | M |

## Common 192 unchanged tests on either projection

| Rank | Test ID | Draft | K = 1 | K = 3 | K = 5 | K = 10 |
| ---: | --- | --- | :---: | :---: | :---: | :---: |
| 1 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | P | P | P | P |
| 2 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | M | P | P | P |
| 3 | `tests/test_bugs.py::test_github_issue_452` | affected | M | P | P | P |
| 4 | `tests/test_bugs.py::test_github_issue_463` | affected | M | M | P | P |
| 5 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | M | M | P | P |
| 6 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | · | · | · | P |
| 7 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | · | · | · | P |
| 8 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | · | · | · | P |
| 9 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | · | · | · | P |
| 10 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | · | · | · | P |

# ULID picks and misses

These are the multi-file results for both frozen engines. The two engines
agree on every stable report byte for each projection. The first table
in each section gives **rank numbers** for picks and misses. The second
table maps those ranks to complete stable IDs and gives the evidence for
every top-ten pick and every affected miss. A range such as 1–5 includes
every intervening rank in order. The same test may rank differently in
another section. Each section uses all its affected drafts as the recall
denominator. Only classified picks enter precision. There are no unused
slots or unreviewed picks.

A conservative row lists its edge kinds in order, followed by its terminal
symbol. The exact path starts at the listed test, passes through its own
file's module node and ends at that symbol for the two-hop module/import
paths. A direct edit has no hops. Before and after give the source lines
of each successive edge, or the test span for a direct edit. A dash
indicates absence at base. See the [pinned JSON](first-result.json) for
complete target ranges, all 19 direct tests and every other selected ID.

## Full pair · unchanged intersection

| K | Picks | Affected picks | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | None | None | 1 | 53, 63, 107, 108, 151 | Undefined | 0/5 |
| 3 | 1–3 | None | 2, 3 | 1 | 53, 63, 107, 108, 151 | 0/2 | 0/5 |
| 5 | 1–5 | None | 2, 3, 4 | 1, 5 | 53, 63, 107, 108, 151 | 0/3 | 0/5 |
| 10 | 1–10 | None | 2, 3, 4, 7, 8, 9, 10 | 1, 5, 6 | 53, 63, 107, 108, 151 | 0/7 | 0/5 |

| Rank | Test ID | Draft | Score | Witness | Before | After |
| ---: | --- | --- | ---: | --- | --- | --- |
| 1 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 12–16 → 9 | 12–16 → 9 |
| 2 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 19–23 → 9 | 19–23 → 9 |
| 3 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 26–30 → 9 | 26–30 → 9 |
| 4 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 32–55 → 9 | 33–56 → 9 |
| 5 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 86–93 → 9 | 79–86 → 9 |
| 6 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 76–83 → 9 | 69–76 → 9 |
| 7 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_randomness_type` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 471–478 → 13 | 471–478 → 13 |
| 8 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_timestamp_type` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 394–401 → 13 | 394–401 → 13 |
| 9 | `tests/test_api_package.py::test_create_randomness_bytes_returns_ulid_instance` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 438–446 → 13 | 438–446 → 13 |
| 10 | `tests/test_api_package.py::test_create_randomness_float_returns_ulid_instance` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 415–423 → 13 | 415–423 → 13 |
| 53 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 127–131 → 13 | 127–131 → 13 |
| 63 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 134–142 → 13 | 134–142 → 13 |
| 107 | `tests/test_bugs.py::test_github_issue_452` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 43–50 → 12 | 43–50 → 12 |
| 108 | `tests/test_bugs.py::test_github_issue_463` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 53–61 → 12 | 53–61 → 12 |
| 151 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 11–16 → 7 | 11–16 → 7 |

## Full pair · whole head

| K | Picks | Affected picks | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | 1 | None | None | 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 72, 82, 126, 127, 170 | 1/1 | 1/18 |
| 3 | 1–3 | 1, 3 | 2 | None | 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 72, 82, 126, 127, 170 | 2/3 | 2/18 |
| 5 | 1–5 | 1, 3, 4, 5 | 2 | None | 7, 8, 9, 10, 11, 12, 13, 14, 15, 72, 82, 126, 127, 170 | 4/5 | 4/18 |
| 10 | 1–10 | 1, 3, 4, 5, 7, 8, 9, 10 | 2, 6 | None | 11, 12, 13, 14, 15, 72, 82, 126, 127, 170 | 8/10 | 8/18 |

| Rank | Test ID | Draft | Score | Witness | Before | After |
| ---: | --- | --- | ---: | --- | --- | --- |
| 1 | `tests/test_api_api.py::test_api_new_calls_provider_new` | affected | 90 | Direct edit | — | 59–66 |
| 2 | `tests/test_api_default.py::test_module_api_uses_correct_provider` | unaffected | 90 | Direct edit | — | 26–30 |
| 3 | `tests/test_api_microsecond.py::test_module_api_uses_correct_provider` | affected | 90 | Direct edit | — | 26–30 |
| 4 | `tests/test_api_microsecond.py::test_module_exposes_expected_interface` | affected | 90 | Direct edit | — | 19–23 |
| 5 | `tests/test_api_microsecond.py::test_module_has_dunder_all` | affected | 90 | Direct edit | — | 11–16 |
| 6 | `tests/test_api_monotonic.py::test_module_api_uses_correct_provider` | unaffected | 90 | Direct edit | — | 26–30 |
| 7 | `tests/test_providers_default.py::test_provider_new_returns_bytes_pair` | affected | 90 | Direct edit | — | 29–38 |
| 8 | `tests/test_providers_microsecond.py::test_provider_derives_from_base` | affected | 90 | Direct edit | — | 57–61 |
| 9 | `tests/test_providers_microsecond.py::test_provider_new_returns_bytes_pair` | affected | 90 | Direct edit | — | 64–73 |
| 10 | `tests/test_providers_microsecond.py::test_provider_new_returns_randomness_with_microseconds` | affected | 90 | Direct edit | — | 76–91 |
| 11 | `tests/test_providers_microsecond.py::test_provider_randomness_returns_bytes` | affected | 90 | Direct edit | — | 113–119 |
| 12 | `tests/test_providers_microsecond.py::test_provider_timestamp_returns_bytes` | affected | 90 | Direct edit | — | 94–100 |
| 13 | `tests/test_providers_microsecond.py::test_provider_timestamp_uses_time_epoch` | affected | 90 | Direct edit | — | 103–110 |
| 14 | `tests/test_providers_monotonic.py::test_provider_new_returns_bytes_pair` | affected | 90 | Direct edit | — | 31–40 |
| 15 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | 90 | Direct edit | 19–23 | 19–23 |
| 72 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 127–131 → 13 | 127–131 → 13 |
| 82 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 134–142 → 13 | 134–142 → 13 |
| 126 | `tests/test_bugs.py::test_github_issue_452` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 43–50 → 12 | 43–50 → 12 |
| 127 | `tests/test_bugs.py::test_github_issue_463` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 53–61 → 12 | 53–61 → 12 |
| 170 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 11–16 → 7 | 11–16 → 7 |

## Production-only projection · unchanged intersection

| K | Picks | Affected picks | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | None | None | 1 | 53, 63, 107, 108, 151 | Undefined | 0/5 |
| 3 | 1–3 | None | 2, 3 | 1 | 53, 63, 107, 108, 151 | 0/2 | 0/5 |
| 5 | 1–5 | None | 2, 3, 4 | 1, 5 | 53, 63, 107, 108, 151 | 0/3 | 0/5 |
| 10 | 1–10 | None | 2, 3, 4, 7, 8, 9, 10 | 1, 5, 6 | 53, 63, 107, 108, 151 | 0/7 | 0/5 |

| Rank | Test ID | Draft | Score | Witness | Before | After |
| ---: | --- | --- | ---: | --- | --- | --- |
| 1 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 12–16 → 9 | 12–16 → 9 |
| 2 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 19–23 → 9 | 19–23 → 9 |
| 3 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 26–30 → 9 | 26–30 → 9 |
| 4 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 32–55 → 9 | 32–55 → 9 |
| 5 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 86–93 → 9 | 86–93 → 9 |
| 6 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 76–83 → 9 | 76–83 → 9 |
| 7 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_randomness_type` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 471–478 → 13 | 471–478 → 13 |
| 8 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_timestamp_type` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 394–401 → 13 | 394–401 → 13 |
| 9 | `tests/test_api_package.py::test_create_randomness_bytes_returns_ulid_instance` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 438–446 → 13 | 438–446 → 13 |
| 10 | `tests/test_api_package.py::test_create_randomness_float_returns_ulid_instance` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 415–423 → 13 | 415–423 → 13 |
| 53 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 127–131 → 13 | 127–131 → 13 |
| 63 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 134–142 → 13 | 134–142 → 13 |
| 107 | `tests/test_bugs.py::test_github_issue_452` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 43–50 → 12 | 43–50 → 12 |
| 108 | `tests/test_bugs.py::test_github_issue_463` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 53–61 → 12 | 53–61 → 12 |
| 151 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 11–16 → 7 | 11–16 → 7 |

## Production-only projection · whole head

| K | Picks | Affected picks | Unnecessary | Uncertain | Missed affected | Precision | Recall |
| ---: | --- | --- | --- | --- | --- | ---: | ---: |
| 1 | 1 | None | None | 1 | 7, 8, 55, 65, 109, 110, 152, 154 | Undefined | 0/8 |
| 3 | 1–3 | None | 2, 3 | 1 | 7, 8, 55, 65, 109, 110, 152, 154 | 0/2 | 0/8 |
| 5 | 1–5 | None | 2, 3, 4 | 1, 5 | 7, 8, 55, 65, 109, 110, 152, 154 | 0/3 | 0/8 |
| 10 | 1–10 | 7, 8 | 2, 3, 4, 9, 10 | 1, 5, 6 | 55, 65, 109, 110, 152, 154 | 2/7 | 2/8 |

| Rank | Test ID | Draft | Score | Witness | Before | After |
| ---: | --- | --- | ---: | --- | --- | --- |
| 1 | `tests/benchmarks/test_creation.py::test_ulid_new` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 12–16 → 9 | 12–16 → 9 |
| 2 | `tests/benchmarks/test_creation.py::test_uuid_v1_new` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 19–23 → 9 | 19–23 → 9 |
| 3 | `tests/benchmarks/test_creation.py::test_uuid_v4_new` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 26–30 → 9 | 26–30 → 9 |
| 4 | `tests/test_api_api.py::test_all_defined_expected_methods` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 32–55 → 9 | 32–55 → 9 |
| 5 | `tests/test_api_api.py::test_api_from_randomness_calls_provider_timestamp` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 86–93 → 9 | 86–93 → 9 |
| 6 | `tests/test_api_api.py::test_api_from_timestamp_calls_provider_randomness` | uncertain | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 76–83 → 9 | 76–83 → 9 |
| 7 | `tests/test_api_api.py::test_api_new_calls_provider_randomness` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 67–73 → 9 | 67–73 → 9 |
| 8 | `tests/test_api_api.py::test_api_new_calls_provider_timestamp` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 58–64 → 9 | 58–64 → 9 |
| 9 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_randomness_type` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 471–478 → 13 | 471–478 → 13 |
| 10 | `tests/test_api_package.py::test_create_raises_when_given_unsupported_timestamp_type` | unaffected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 394–401 → 13 | 394–401 → 13 |
| 55 | `tests/test_api_package.py::test_new_returns_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 127–131 → 13 | 127–131 → 13 |
| 65 | `tests/test_api_package.py::test_parse_returns_given_ulid_instance` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 134–142 → 13 | 134–142 → 13 |
| 109 | `tests/test_bugs.py::test_github_issue_452` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 43–50 → 12 | 43–50 → 12 |
| 110 | `tests/test_bugs.py::test_github_issue_463` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 53–61 → 12 | 53–61 → 12 |
| 152 | `tests/test_providers_package.py::test_package_exposes_expected_interface` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 19–23 → 7 | 19–23 → 7 |
| 154 | `tests/test_providers_package.py::test_package_has_dunder_all` | affected | 40 | conservative · module → import to `ulid/__init__.py::<module>` | 11–16 → 7 | 11–16 → 7 |

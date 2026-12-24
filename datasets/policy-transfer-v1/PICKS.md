# Caller changes against frozen policy

The following lists use stable IDs in exact pick order. Each budget
takes the prefix of that length or all available picks when the list
is shorter. Misses are the affected definitions outside that prefix.
The [receipt](first-result.json) records complete views, all three
reference comparisons and authored controls. Empty displacement
lists can still have a changed order.

## aioretry_policy

### Unchanged

Frozen through ten, in order

`test/test_aioretry.py::test_abandon`, `test/test_aioretry.py::test_retry_policy_raises`, `test/test_aioretry.py::test_before_retry_fails`, `test/test_aioretry.py::test_error_async_before_retry`, `test/test_aioretry.py::test_error_normal_before_retry`, `test/test_aioretry.py::test_error_usage`, `test/test_aioretry.py::test_recursive`, `test/test_aioretry.py::test_retry_policy_on_exceptions`, `test/test_aioretry.py::test_success`, `test/test_aioretry.py::test_success_instance_normal_rp`

Successor through ten, in order

1. `test/test_aioretry.py::test_abandon`
2. `test/test_aioretry.py::test_before_retry_fails`
3. `test/test_aioretry.py::test_recursive`
4. `test/test_aioretry.py::test_retry_policy_on_exceptions`
5. `test/test_aioretry.py::test_retry_policy_raises`
6. `test/test_aioretry.py::test_error_async_before_retry`
7. `test/test_aioretry.py::test_error_normal_before_retry`
8. `test/test_aioretry.py::test_error_usage`
9. `test/test_aioretry.py::test_success`
10. `test/test_aioretry.py::test_success_instance_normal_rp`

| K | Enter | Exit | Affected count before → after |
| --- | --- | --- | --- |
| 1 | — | — | 1 → 1 |
| 3 | `test/test_aioretry.py::test_recursive` | `test/test_aioretry.py::test_retry_policy_raises` | 3 → 3 |
| 5 | `test/test_aioretry.py::test_recursive`, `test/test_aioretry.py::test_retry_policy_on_exceptions` | `test/test_aioretry.py::test_error_async_before_retry`, `test/test_aioretry.py::test_error_normal_before_retry` | 5 → 5 |
| 10 | — | — | 7 → 7 |
| all | — | — | 7 → 7 |

Affected misses at ten · 0


Uncapped misses · 0

Uncapped unaffected picks · `test/test_aioretry.py::test_error_usage`, `test/test_aioretry.py::test_success`, `test/test_aioretry.py::test_success_instance_normal_rp`, `test/test_aioretry.py::test_success_instance_str_rp`

### Whole head

Frozen through ten, in order

`test/test_aioretry.py::test_simple`, `test/test_aioretry.py::test_abandon`, `test/test_aioretry.py::test_retry_policy_raises`, `test/test_aioretry.py::test_before_retry_fails`, `test/test_aioretry.py::test_error_async_before_retry`, `test/test_aioretry.py::test_error_normal_before_retry`, `test/test_aioretry.py::test_error_usage`, `test/test_aioretry.py::test_recursive`, `test/test_aioretry.py::test_retry_policy_on_exceptions`, `test/test_aioretry.py::test_success`

Successor through ten, in order

1. `test/test_aioretry.py::test_simple`
2. `test/test_aioretry.py::test_abandon`
3. `test/test_aioretry.py::test_before_retry_fails`
4. `test/test_aioretry.py::test_recursive`
5. `test/test_aioretry.py::test_retry_policy_on_exceptions`
6. `test/test_aioretry.py::test_retry_policy_raises`
7. `test/test_aioretry.py::test_error_async_before_retry`
8. `test/test_aioretry.py::test_error_normal_before_retry`
9. `test/test_aioretry.py::test_error_usage`
10. `test/test_aioretry.py::test_success`

| K | Enter | Exit | Affected count before → after |
| --- | --- | --- | --- |
| 1 | — | — | 1 → 1 |
| 3 | `test/test_aioretry.py::test_before_retry_fails` | `test/test_aioretry.py::test_retry_policy_raises` | 3 → 3 |
| 5 | `test/test_aioretry.py::test_recursive`, `test/test_aioretry.py::test_retry_policy_on_exceptions` | `test/test_aioretry.py::test_retry_policy_raises`, `test/test_aioretry.py::test_error_async_before_retry` | 5 → 5 |
| 10 | — | — | 8 → 8 |
| all | — | — | 8 → 8 |

Affected misses at ten · 0


Uncapped misses · 0

Uncapped unaffected picks · `test/test_aioretry.py::test_error_usage`, `test/test_aioretry.py::test_success`, `test/test_aioretry.py::test_success_instance_normal_rp`, `test/test_aioretry.py::test_success_instance_str_rp`

## aiohttp_methods

### Unchanged

Frozen through ten, in order

—

Successor through ten, in order

1. `tests/test_client.py::test_change_client_retry_options`
2. `tests/test_client.py::test_change_headers`
3. `tests/test_client.py::test_multiply_methods_by_requests`
4. `tests/test_client.py::test_not_retry_server_errors`
5. `tests/test_retry_options.py::test_exponential_retry`
6. `tests/test_retry_options.py::test_fibonacci_retry`

| K | Enter | Exit | Affected count before → after |
| --- | --- | --- | --- |
| 1 | `tests/test_client.py::test_change_client_retry_options` | — | 0 → 1 |
| 3 | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers`, `tests/test_client.py::test_multiply_methods_by_requests` | — | 0 → 3 |
| 5 | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers`, `tests/test_client.py::test_multiply_methods_by_requests`, `tests/test_client.py::test_not_retry_server_errors`, `tests/test_retry_options.py::test_exponential_retry` | — | 0 → 5 |
| 10 | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers`, `tests/test_client.py::test_multiply_methods_by_requests`, `tests/test_client.py::test_not_retry_server_errors`, `tests/test_retry_options.py::test_exponential_retry`, `tests/test_retry_options.py::test_fibonacci_retry` | — | 0 → 6 |
| all | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers`, `tests/test_client.py::test_multiply_methods_by_requests`, `tests/test_client.py::test_not_retry_server_errors`, `tests/test_retry_options.py::test_exponential_retry`, `tests/test_retry_options.py::test_fibonacci_retry` | — | 0 → 6 |

Affected misses at ten · 27

- `tests/test_client.py::test_add_trace_request_ctx`
- `tests/test_client.py::test_additional_params`
- `tests/test_client.py::test_change_urls_as_tuple_in_request`
- `tests/test_client.py::test_change_urls_in_request`
- `tests/test_client.py::test_evaluate_response_callback`
- `tests/test_client.py::test_hello`
- `tests/test_client.py::test_hello_awaitable`
- `tests/test_client.py::test_hello_by_request`
- `tests/test_client.py::test_hello_with_context`
- `tests/test_client.py::test_implicit_client`
- `tests/test_client.py::test_internal_error`
- `tests/test_client.py::test_list_retry_all_failed`
- `tests/test_client.py::test_list_retry_works_for_multiple_attempts`
- `tests/test_client.py::test_methods`
- `tests/test_client.py::test_multiply_urls_by_requests`
- `tests/test_client.py::test_not_found_error`
- `tests/test_client.py::test_not_found_error_with_retry_client_raise_for_status`
- `tests/test_client.py::test_override_options`
- `tests/test_client.py::test_pass_bad_urls`
- `tests/test_client.py::test_request`
- `tests/test_client.py::test_request_headers`
- `tests/test_client.py::test_sometimes_error`
- `tests/test_client.py::test_sometimes_error_with_raise_for_status`
- `tests/test_client.py::test_url_as_yarl`
- `tests/test_retry_options.py::test_jitter_retry`
- `tests/test_retry_options.py::test_list_retry`
- `tests/test_retry_options.py::test_random_retry`

Uncapped misses · 27

Uncapped unaffected picks · —

### Whole head

Frozen through ten, in order

`tests/test_client.py::test_dont_retry_if_not_in_retry_methods`

Successor through ten, in order

1. `tests/test_client.py::test_dont_retry_if_not_in_retry_methods`
2. `tests/test_client.py::test_change_client_retry_options`
3. `tests/test_client.py::test_change_headers`
4. `tests/test_client.py::test_multiply_methods_by_requests`
5. `tests/test_client.py::test_not_retry_server_errors`
6. `tests/test_retry_options.py::test_exponential_retry`
7. `tests/test_retry_options.py::test_fibonacci_retry`

| K | Enter | Exit | Affected count before → after |
| --- | --- | --- | --- |
| 1 | — | — | 1 → 1 |
| 3 | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers` | — | 1 → 3 |
| 5 | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers`, `tests/test_client.py::test_multiply_methods_by_requests`, `tests/test_client.py::test_not_retry_server_errors` | — | 1 → 5 |
| 10 | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers`, `tests/test_client.py::test_multiply_methods_by_requests`, `tests/test_client.py::test_not_retry_server_errors`, `tests/test_retry_options.py::test_exponential_retry`, `tests/test_retry_options.py::test_fibonacci_retry` | — | 1 → 7 |
| all | `tests/test_client.py::test_change_client_retry_options`, `tests/test_client.py::test_change_headers`, `tests/test_client.py::test_multiply_methods_by_requests`, `tests/test_client.py::test_not_retry_server_errors`, `tests/test_retry_options.py::test_exponential_retry`, `tests/test_retry_options.py::test_fibonacci_retry` | — | 1 → 7 |

Affected misses at ten · 27

- `tests/test_client.py::test_add_trace_request_ctx`
- `tests/test_client.py::test_additional_params`
- `tests/test_client.py::test_change_urls_as_tuple_in_request`
- `tests/test_client.py::test_change_urls_in_request`
- `tests/test_client.py::test_evaluate_response_callback`
- `tests/test_client.py::test_hello`
- `tests/test_client.py::test_hello_awaitable`
- `tests/test_client.py::test_hello_by_request`
- `tests/test_client.py::test_hello_with_context`
- `tests/test_client.py::test_implicit_client`
- `tests/test_client.py::test_internal_error`
- `tests/test_client.py::test_list_retry_all_failed`
- `tests/test_client.py::test_list_retry_works_for_multiple_attempts`
- `tests/test_client.py::test_methods`
- `tests/test_client.py::test_multiply_urls_by_requests`
- `tests/test_client.py::test_not_found_error`
- `tests/test_client.py::test_not_found_error_with_retry_client_raise_for_status`
- `tests/test_client.py::test_override_options`
- `tests/test_client.py::test_pass_bad_urls`
- `tests/test_client.py::test_request`
- `tests/test_client.py::test_request_headers`
- `tests/test_client.py::test_sometimes_error`
- `tests/test_client.py::test_sometimes_error_with_raise_for_status`
- `tests/test_client.py::test_url_as_yarl`
- `tests/test_retry_options.py::test_jitter_retry`
- `tests/test_retry_options.py::test_list_retry`
- `tests/test_retry_options.py::test_random_retry`

Uncapped misses · 27

Uncapped unaffected picks · —

## httpx_retry_sleep

### Unchanged

All engines agree on the order, picks and evidence.

Successor through ten, in order

1. `tests/test_retry.py::test_asleep_respects_retry_after_header`
2. `tests/test_retry.py::test_backoff_with_no_jitter`
3. `tests/test_retry.py::test_backoff_with_partial_jitter`
4. `tests/test_retry.py::test_calculate_sleep_first_attempt`
5. `tests/test_retry.py::test_calculate_sleep_max_backoff`
6. `tests/test_retry.py::test_calculate_sleep_respect_retry_after_false`
7. `tests/test_retry.py::test_calculate_sleep_returns_immediately_by_default`
8. `tests/test_retry.py::test_calculate_sleep_returns_immediately_on_first_attempt`
9. `tests/test_retry.py::test_calculate_sleep_with_backoff`
10. `tests/test_retry.py::test_calculate_sleep_with_invalid_retry_after`

| K | Enter | Exit | Affected count before → after |
| --- | --- | --- | --- |
| 1 | — | — | 1 → 1 |
| 3 | — | — | 3 → 3 |
| 5 | — | — | 5 → 5 |
| 10 | — | — | 10 → 10 |
| all | — | — | 50 → 50 |

Affected misses at ten · 40

- `tests/test_retry.py::test_calculate_sleep_with_retry_after`
- `tests/test_retry.py::test_calculate_sleep_with_retry_after_over_max`
- `tests/test_retry.py::test_calculate_sleep_without_retry_after`
- `tests/test_retry.py::test_custom_retry_status_codes`
- `tests/test_retry.py::test_custom_retry_status_codes_enum`
- `tests/test_retry.py::test_custom_retryable_methods_enum`
- `tests/test_retry.py::test_custom_retryable_methods_str`
- `tests/test_retry.py::test_default_values`
- `tests/test_retry.py::test_increment`
- `tests/test_retry.py::test_increment_preserves_jitter`
- `tests/test_retry.py::test_is_exhausted`
- `tests/test_retry.py::test_is_retry`
- `tests/test_retry.py::test_is_retry_custom_configuration`
- `tests/test_retry.py::test_is_retryable_method`
- `tests/test_retry.py::test_is_retryable_status_code`
- `tests/test_retry.py::test_method_case_insensitive`
- `tests/test_retry.py::test_parse_retry_after_http_date`
- `tests/test_retry.py::test_parse_retry_after_http_date_no_tz`
- `tests/test_retry.py::test_parse_retry_after_http_date_past`
- `tests/test_retry.py::test_parse_retry_after_invalid`
- `tests/test_retry.py::test_parse_retry_after_seconds`
- `tests/test_retry.py::test_retry_after_header_invalid_format`
- `tests/test_retry.py::test_retry_after_header_logging`
- `tests/test_retry.py::test_retry_after_header_precedence`
- `tests/test_retry.py::test_retry_after_respects_max_wait`
- `tests/test_retry.py::test_retry_custom_initialization`
- `tests/test_retry.py::test_retry_initialization`
- `tests/test_retry.py::test_sleep_respects_retry_after_header`
- `tests/test_retry.py::test_zero_backoff_factor`
- `tests/test_transport.py::test_async_failed_request`
- `tests/test_transport.py::test_async_only_transport`
- `tests/test_transport.py::test_async_successful_request`
- `tests/test_transport.py::test_async_unretryable_method`
- `tests/test_transport.py::test_failed_request`
- `tests/test_transport.py::test_retries_reset_for_new_request`
- `tests/test_transport.py::test_retry_respects_retry_after_header`
- `tests/test_transport.py::test_successful_request`
- `tests/test_transport.py::test_sync_only_transport`
- `tests/test_transport.py::test_unretryable_method`
- `tests/test_transport.py::test_unretryable_status_code`

Uncapped misses · 0

Uncapped unaffected picks · `tests/test_retry.py::test_retry_validation_invalid_jitter`, `tests/test_retry.py::test_retry_validation_negative_attempts`, `tests/test_retry.py::test_retry_validation_negative_backoff_factor`, `tests/test_retry.py::test_retry_validation_negative_jitter`, `tests/test_retry.py::test_retry_validation_negative_max_backoff_wait`, `tests/test_retry.py::test_retry_validation_negative_total`, `tests/test_retry.py::test_retry_validation_zero_max_backoff_wait`

### Whole head

All engines agree on the order, picks and evidence.

Successor through ten, in order

1. `tests/test_retry.py::test_asleep_respects_retry_after_header`
2. `tests/test_retry.py::test_backoff_with_no_jitter`
3. `tests/test_retry.py::test_backoff_with_partial_jitter`
4. `tests/test_retry.py::test_calculate_sleep_first_attempt`
5. `tests/test_retry.py::test_calculate_sleep_max_backoff`
6. `tests/test_retry.py::test_calculate_sleep_respect_retry_after_false`
7. `tests/test_retry.py::test_calculate_sleep_returns_immediately_by_default`
8. `tests/test_retry.py::test_calculate_sleep_returns_immediately_on_first_attempt`
9. `tests/test_retry.py::test_calculate_sleep_with_backoff`
10. `tests/test_retry.py::test_calculate_sleep_with_invalid_retry_after`

| K | Enter | Exit | Affected count before → after |
| --- | --- | --- | --- |
| 1 | — | — | 1 → 1 |
| 3 | — | — | 3 → 3 |
| 5 | — | — | 5 → 5 |
| 10 | — | — | 10 → 10 |
| all | — | — | 56 → 56 |

Affected misses at ten · 46

- `tests/test_retry.py::test_calculate_sleep_with_retry_after`
- `tests/test_retry.py::test_calculate_sleep_with_retry_after_over_max`
- `tests/test_retry.py::test_calculate_sleep_without_retry_after`
- `tests/test_retry.py::test_custom_retry_status_codes`
- `tests/test_retry.py::test_custom_retry_status_codes_enum`
- `tests/test_retry.py::test_custom_retryable_methods_enum`
- `tests/test_retry.py::test_custom_retryable_methods_str`
- `tests/test_retry.py::test_default_values`
- `tests/test_retry.py::test_increment`
- `tests/test_retry.py::test_increment_preserves_jitter`
- `tests/test_retry.py::test_is_exhausted`
- `tests/test_retry.py::test_is_retry`
- `tests/test_retry.py::test_is_retry_custom_configuration`
- `tests/test_retry.py::test_is_retryable_exception`
- `tests/test_retry.py::test_is_retryable_method`
- `tests/test_retry.py::test_is_retryable_status_code`
- `tests/test_retry.py::test_method_case_insensitive`
- `tests/test_retry.py::test_parse_retry_after_http_date`
- `tests/test_retry.py::test_parse_retry_after_http_date_no_tz`
- `tests/test_retry.py::test_parse_retry_after_http_date_past`
- `tests/test_retry.py::test_parse_retry_after_invalid`
- `tests/test_retry.py::test_parse_retry_after_seconds`
- `tests/test_retry.py::test_retry_after_header_invalid_format`
- `tests/test_retry.py::test_retry_after_header_logging`
- `tests/test_retry.py::test_retry_after_header_precedence`
- `tests/test_retry.py::test_retry_after_respects_max_wait`
- `tests/test_retry.py::test_retry_custom_initialization`
- `tests/test_retry.py::test_retry_initialization`
- `tests/test_retry.py::test_sleep_respects_retry_after_header`
- `tests/test_retry.py::test_zero_backoff_factor`
- `tests/test_transport.py::test_async_failed_request`
- `tests/test_transport.py::test_async_only_transport`
- `tests/test_transport.py::test_async_retryable_exception`
- `tests/test_transport.py::test_async_successful_request`
- `tests/test_transport.py::test_async_unretryable_exception`
- `tests/test_transport.py::test_async_unretryable_method`
- `tests/test_transport.py::test_custom_retryable_exception`
- `tests/test_transport.py::test_failed_request`
- `tests/test_transport.py::test_retries_reset_for_new_request`
- `tests/test_transport.py::test_retry_respects_retry_after_header`
- `tests/test_transport.py::test_retryable_exception`
- `tests/test_transport.py::test_successful_request`
- `tests/test_transport.py::test_sync_only_transport`
- `tests/test_transport.py::test_unretryable_exception`
- `tests/test_transport.py::test_unretryable_method`
- `tests/test_transport.py::test_unretryable_status_code`

Uncapped misses · 0

Uncapped unaffected picks · `tests/test_retry.py::test_retry_validation_invalid_jitter`, `tests/test_retry.py::test_retry_validation_negative_attempts`, `tests/test_retry.py::test_retry_validation_negative_backoff_factor`, `tests/test_retry.py::test_retry_validation_negative_jitter`, `tests/test_retry.py::test_retry_validation_negative_max_backoff_wait`, `tests/test_retry.py::test_retry_validation_negative_total`, `tests/test_retry.py::test_retry_validation_zero_max_backoff_wait`

# Ordered picks and missed tests

## python-aioretry

All IDs in this table have the prefix `test/test_aioretry.py::`.
The shipped and async-dispatch reports coincide. The unchanged
pool omits `test_simple`. A dash means no misses.

| Pool | Engine | K | Ordered picks | Missed affected |
| --- | --- | --- | --- | --- |
| whole head | shipped, previous | 1 | `test_simple` | `test_abandon`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| whole head | shipped, previous | 3 | `test_simple`, `test_abandon`, `test_before_retry_fails` | `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| whole head | shipped, previous | 5 | `test_simple`, `test_abandon`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry` | `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| whole head | shipped, previous | 10 | `test_simple`, `test_abandon`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_error_usage`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises`, `test_success` | — |
| whole head | candidate | 1 | `test_simple` | `test_abandon`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| whole head | candidate | 3 | `test_simple`, `test_abandon`, `test_retry_policy_raises` | `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions` |
| whole head | candidate | 5 | `test_simple`, `test_abandon`, `test_retry_policy_raises`, `test_before_retry_fails`, `test_error_async_before_retry` | `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions` |
| whole head | candidate | 10 | `test_simple`, `test_abandon`, `test_retry_policy_raises`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_error_usage`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_success` | — |
| unchanged | shipped, previous | 1 | `test_abandon` | `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| unchanged | shipped, previous | 3 | `test_abandon`, `test_before_retry_fails`, `test_error_async_before_retry` | `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| unchanged | shipped, previous | 5 | `test_abandon`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_error_usage` | `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| unchanged | shipped, previous | 10 | `test_abandon`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_error_usage`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises`, `test_success`, `test_success_instance_normal_rp` | — |
| unchanged | candidate | 1 | `test_abandon` | `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_retry_policy_raises` |
| unchanged | candidate | 3 | `test_abandon`, `test_retry_policy_raises`, `test_before_retry_fails` | `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_recursive`, `test_retry_policy_on_exceptions` |
| unchanged | candidate | 5 | `test_abandon`, `test_retry_policy_raises`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry` | `test_recursive`, `test_retry_policy_on_exceptions` |
| unchanged | candidate | 10 | `test_abandon`, `test_retry_policy_raises`, `test_before_retry_fails`, `test_error_async_before_retry`, `test_error_normal_before_retry`, `test_error_usage`, `test_recursive`, `test_retry_policy_on_exceptions`, `test_success`, `test_success_instance_normal_rp` | — |

## Changes at each budget

The following table lists every nonempty change in membership.
“Previous” refers to async dispatch. Each new miss is an affected
test that left that budget. Each recovery is an affected test that
entered. Unlisted comparisons have no entries or exits.

| Case | Reference | Pool | K | Entered | Exited | New misses | Recovered |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `aioretry_policy` | shipped | whole head | 3 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_before_retry_fails` | `test/test_aioretry.py::test_before_retry_fails` | `test/test_aioretry.py::test_retry_policy_raises` |
| `aioretry_policy` | shipped | whole head | 5 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_error_normal_before_retry` | `test/test_aioretry.py::test_error_normal_before_retry` | `test/test_aioretry.py::test_retry_policy_raises` |
| `aioretry_policy` | shipped | unchanged | 3 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_error_async_before_retry` | `test/test_aioretry.py::test_error_async_before_retry` | `test/test_aioretry.py::test_retry_policy_raises` |
| `aioretry_policy` | shipped | unchanged | 5 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_error_usage` | — | `test/test_aioretry.py::test_retry_policy_raises` |
| `aioretry_policy` | previous | whole head | 3 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_before_retry_fails` | `test/test_aioretry.py::test_before_retry_fails` | `test/test_aioretry.py::test_retry_policy_raises` |
| `aioretry_policy` | previous | whole head | 5 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_error_normal_before_retry` | `test/test_aioretry.py::test_error_normal_before_retry` | `test/test_aioretry.py::test_retry_policy_raises` |
| `aioretry_policy` | previous | unchanged | 3 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_error_async_before_retry` | `test/test_aioretry.py::test_error_async_before_retry` | `test/test_aioretry.py::test_retry_policy_raises` |
| `aioretry_policy` | previous | unchanged | 5 | `test/test_aioretry.py::test_retry_policy_raises` | `test/test_aioretry.py::test_error_usage` | — | `test/test_aioretry.py::test_retry_policy_raises` |
| `backoff_giveup` | shipped | whole head | 3 | `tests/test_backoff.py::test_on_exception` | `tests/test_backoff.py::test_event_log_levels` | `tests/test_backoff.py::test_event_log_levels` | `tests/test_backoff.py::test_on_exception` |
| `backoff_giveup` | shipped | whole head | 5 | `tests/test_backoff.py::test_on_exception_constant_iterable`<br>`tests/test_backoff_async.py::test_on_exception` | `tests/test_backoff.py::test_event_log_levels`<br>`tests/test_backoff.py::test_on_exception_callable_gen_kwargs` | `tests/test_backoff.py::test_event_log_levels`<br>`tests/test_backoff.py::test_on_exception_callable_gen_kwargs` | `tests/test_backoff.py::test_on_exception_constant_iterable`<br>`tests/test_backoff_async.py::test_on_exception` |
| `backoff_giveup` | shipped | whole head | 10 | `tests/test_backoff_async.py::test_on_exception`<br>`tests/test_backoff_async.py::test_on_exception_constant_iterable`<br>`tests/test_backoff.py::test_on_exception_max_tries`<br>`tests/test_backoff_async.py::test_on_exception_max_tries` | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_giveup_predicate`<br>`tests/test_backoff.py::test_on_exception_in_thread`<br>`tests/test_backoff.py::test_on_exception_logger_default` | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_giveup_predicate`<br>`tests/test_backoff.py::test_on_exception_in_thread`<br>`tests/test_backoff.py::test_on_exception_logger_default` | `tests/test_backoff.py::test_on_exception_max_tries`<br>`tests/test_backoff_async.py::test_on_exception`<br>`tests/test_backoff_async.py::test_on_exception_constant_iterable`<br>`tests/test_backoff_async.py::test_on_exception_max_tries` |
| `backoff_giveup` | shipped | unchanged | 1 | `tests/test_backoff.py::test_on_exception` | `tests/test_backoff.py::test_event_log_levels` | `tests/test_backoff.py::test_event_log_levels` | `tests/test_backoff.py::test_on_exception` |
| `backoff_giveup` | shipped | unchanged | 3 | `tests/test_backoff.py::test_on_exception_constant_iterable`<br>`tests/test_backoff_async.py::test_on_exception` | `tests/test_backoff.py::test_event_log_levels`<br>`tests/test_backoff.py::test_on_exception_callable_gen_kwargs` | `tests/test_backoff.py::test_event_log_levels`<br>`tests/test_backoff.py::test_on_exception_callable_gen_kwargs` | `tests/test_backoff.py::test_on_exception_constant_iterable`<br>`tests/test_backoff_async.py::test_on_exception` |
| `backoff_giveup` | shipped | unchanged | 5 | `tests/test_backoff_async.py::test_on_exception`<br>`tests/test_backoff_async.py::test_on_exception_constant_iterable`<br>`tests/test_backoff.py::test_on_exception_max_tries` | `tests/test_backoff.py::test_event_log_levels`<br>`tests/test_backoff.py::test_on_exception_callable_gen_kwargs`<br>`tests/test_backoff.py::test_on_exception_callable_max_tries` | `tests/test_backoff.py::test_event_log_levels`<br>`tests/test_backoff.py::test_on_exception_callable_gen_kwargs`<br>`tests/test_backoff.py::test_on_exception_callable_max_tries` | `tests/test_backoff.py::test_on_exception_max_tries`<br>`tests/test_backoff_async.py::test_on_exception`<br>`tests/test_backoff_async.py::test_on_exception_constant_iterable` |
| `backoff_giveup` | shipped | unchanged | 10 | `tests/test_backoff_async.py::test_on_exception`<br>`tests/test_backoff_async.py::test_on_exception_constant_iterable`<br>`tests/test_backoff.py::test_on_exception_max_tries`<br>`tests/test_backoff_async.py::test_on_exception_max_tries` | `tests/test_backoff.py::test_on_exception_in_thread`<br>`tests/test_backoff.py::test_on_exception_logger_default`<br>`tests/test_backoff.py::test_on_exception_logger_none`<br>`tests/test_backoff.py::test_on_exception_logger_user` | `tests/test_backoff.py::test_on_exception_in_thread`<br>`tests/test_backoff.py::test_on_exception_logger_default`<br>`tests/test_backoff.py::test_on_exception_logger_none`<br>`tests/test_backoff.py::test_on_exception_logger_user` | `tests/test_backoff.py::test_on_exception_max_tries`<br>`tests/test_backoff_async.py::test_on_exception`<br>`tests/test_backoff_async.py::test_on_exception_constant_iterable`<br>`tests/test_backoff_async.py::test_on_exception_max_tries` |
| `backoff_limits` | shipped | both | 1 | `tests/test_backoff.py::test_on_exception_callable_max_tries` | `tests/python35/test_backoff_async.py::test_on_exception` | `tests/python35/test_backoff_async.py::test_on_exception` | `tests/test_backoff.py::test_on_exception_callable_max_tries` |
| `backoff_limits` | shipped | both | 3 | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_max_tries` | `tests/python35/test_backoff_async.py::test_on_exception_callable_gen_kwargs`<br>`tests/python35/test_backoff_async.py::test_on_exception_callable_max_tries` | `tests/python35/test_backoff_async.py::test_on_exception_callable_gen_kwargs`<br>`tests/python35/test_backoff_async.py::test_on_exception_callable_max_tries` | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_max_tries` |
| `backoff_limits` | shipped | both | 5 | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_max_tries` | `tests/python35/test_backoff_async.py::test_on_exception_constant_iterable`<br>`tests/python35/test_backoff_async.py::test_on_exception_coro_cancelling` | `tests/python35/test_backoff_async.py::test_on_exception_constant_iterable`<br>`tests/python35/test_backoff_async.py::test_on_exception_coro_cancelling` | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_max_tries` |
| `backoff_limits` | shipped | both | 10 | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_max_tries` | `tests/python35/test_backoff_async.py::test_on_exception_max_tries`<br>`tests/python35/test_backoff_async.py::test_on_exception_on_regular_function_without_event_loop` | `tests/python35/test_backoff_async.py::test_on_exception_max_tries`<br>`tests/python35/test_backoff_async.py::test_on_exception_on_regular_function_without_event_loop` | `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>`tests/test_backoff.py::test_on_exception_max_tries` |
| `cachetools_locked` | shipped | both | 1 | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock` | `tests/test_func.py::DecoratorTestMixin.test_decorator` | `tests/test_func.py::DecoratorTestMixin.test_decorator` | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock` |
| `cachetools_locked` | shipped | both | 3 | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock`<br>`tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock` | `tests/test_func.py::DecoratorTestMixin.test_decorator_clear`<br>`tests/test_func.py::DecoratorTestMixin.test_decorator_nocache` | `tests/test_func.py::DecoratorTestMixin.test_decorator_clear`<br>`tests/test_func.py::DecoratorTestMixin.test_decorator_nocache` | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock`<br>`tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock` |
| `cachetools_locked` | shipped | both | 5 | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock`<br>`tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock` | `tests/test_func.py::DecoratorTestMixin.test_decorator_typed`<br>`tests/test_func.py::DecoratorTestMixin.test_decorator_unbound` | `tests/test_func.py::DecoratorTestMixin.test_decorator_typed`<br>`tests/test_func.py::DecoratorTestMixin.test_decorator_unbound` | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock`<br>`tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock` |
| `cachetools_locked` | shipped | both | 10 | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock`<br>`tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock` | `tests/test_method.py::CachedMethodTest.test_locked_nocache`<br>`tests/test_method.py::CachedMethodTest.test_locked_nospace` | `tests/test_method.py::CachedMethodTest.test_locked_nospace` | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock`<br>`tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock` |
| `guard-direct` | shipped | both | 1 | — | `test_clock.py::test_value` | — | — |
| `guard-direct` | shipped | both | 3 | — | `test_clock.py::test_value` | — | — |
| `guard-direct` | shipped | both | 5 | — | `test_clock.py::test_value` | — | — |
| `guard-direct` | shipped | both | 10 | — | `test_clock.py::test_value` | — | — |
| `guard-ordinary` | shipped | both | 1 | — | `test_clock.py::test_value` | — | — |
| `guard-ordinary` | shipped | both | 3 | — | `test_clock.py::test_value` | — | — |
| `guard-ordinary` | shipped | both | 5 | — | `test_clock.py::test_value` | — | — |
| `guard-ordinary` | shipped | both | 10 | — | `test_clock.py::test_value` | — | — |
| `guard-readers` | shipped | both | 3 | `test_clock.py::test_binding` | `test_clock.py::test_value` | — | `test_clock.py::test_binding` |
| `guard-readers` | shipped | both | 5 | `test_clock.py::test_signature` | `test_clock.py::test_value` | — | `test_clock.py::test_signature` |
| `guard-readers` | shipped | both | 10 | — | `test_clock.py::test_value` | — | — |
| `guard-standard` | shipped | both | 1 | — | `test_clock.py::test_value` | — | — |
| `guard-standard` | shipped | both | 3 | — | `test_clock.py::test_value` | — | — |
| `guard-standard` | shipped | both | 5 | — | `test_clock.py::test_value` | — | — |
| `guard-standard` | shipped | both | 10 | — | `test_clock.py::test_value` | — | — |
| `humanize_companions` | shipped | both | 1 | `tests/test_i18n.py::test_intcomma` | `tests/test_i18n.py::TestActivate.test_en_locale` | — | `tests/test_i18n.py::test_intcomma` |
| `humanize_companions` | shipped | both | 3 | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` | `tests/test_i18n.py::TestActivate.test_none_locale`<br>`tests/test_i18n.py::test_i18n` | — | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` |
| `humanize_companions` | shipped | both | 5 | `tests/test_i18n.py::test_naturaldelta` | `tests/test_i18n.py::test_intword_plurals` | — | `tests/test_i18n.py::test_naturaldelta` |
| `humanize_private` | shipped | both | 1 | `tests/test_i18n.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` | — | `tests/test_i18n.py::test_intcomma` |
| `humanize_private` | shipped | both | 3 | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta`<br>`tests/test_i18n.py::test_i18n` | `tests/test_time.py::test_date_and_delta`<br>`tests/test_i18n.py::TestActivate.test_en_locale`<br>`tests/test_i18n.py::TestActivate.test_none_locale` | — | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` |
| `humanize_private` | shipped | both | 5 | `tests/test_i18n.py::test_naturaldelta`<br>`tests/test_i18n.py::test_intword_plurals`<br>`tests/test_i18n.py::test_langauge_codes` | `tests/test_time.py::test_date_and_delta`<br>`tests/test_i18n.py::TestActivate.test_en_locale`<br>`tests/test_i18n.py::TestActivate.test_none_locale` | — | `tests/test_i18n.py::test_naturaldelta` |
| `humanize_private` | shipped | both | 10 | `tests/test_number.py::test_clamp`<br>`tests/test_number.py::test_fractional`<br>`tests/test_number.py::test_intcomma` | `tests/test_time.py::test_date_and_delta`<br>`tests/test_i18n.py::TestActivate.test_en_locale`<br>`tests/test_i18n.py::TestActivate.test_none_locale` | — | `tests/test_number.py::test_intcomma` |
| `init-import_cache` | shipped | both | 1 | `test_display.py::test_namespace` | `test_display.py::test_message` | — | — |
| `init-import_cache` | shipped | both | 3 | — | `test_display.py::test_message` | — | — |
| `init-import_cache` | shipped | both | 5 | — | `test_display.py::test_message` | — | — |
| `init-import_cache` | shipped | both | 10 | — | `test_display.py::test_message` | — | — |
| `init-inert` | shipped | both | 1 | — | `test_display.py::test_message` | — | — |
| `init-inert` | shipped | both | 3 | — | `test_display.py::test_message` | — | — |
| `init-inert` | shipped | both | 5 | — | `test_display.py::test_message` | — | — |
| `init-inert` | shipped | both | 10 | — | `test_display.py::test_message` | — | — |
| `init-namespace` | shipped | both | 1 | `test_display.py::test_namespace` | `test_display.py::test_message` | — | — |
| `init-namespace` | shipped | both | 3 | — | `test_display.py::test_message` | — | — |
| `init-namespace` | shipped | both | 5 | — | `test_display.py::test_message` | — | — |
| `init-namespace` | shipped | both | 10 | — | `test_display.py::test_message` | — | — |
| `init-reverse` | shipped | both | 1 | — | `test_display.py::test_message` | — | — |
| `init-reverse` | shipped | both | 3 | — | `test_display.py::test_message` | — | — |
| `init-reverse` | shipped | both | 5 | — | `test_display.py::test_message` | — | — |
| `init-reverse` | shipped | both | 10 | — | `test_display.py::test_message` | — | — |
| `init_companions` | shipped | both | 1 | `tests/test_i18n.py::test_intcomma` | `tests/test_time.py::test_date_and_delta` | — | `tests/test_i18n.py::test_intcomma` |
| `init_companions` | shipped | both | 3 | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` | `tests/test_time.py::test_date_and_delta`<br>`tests/test_number.py::test_clamp` | — | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` |
| `init_companions` | shipped | both | 5 | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` | `tests/test_time.py::test_date_and_delta`<br>`tests/test_number.py::test_intcomma` | `tests/test_number.py::test_intcomma` | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` |
| `init_companions` | shipped | both | 10 | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` | `tests/test_time.py::test_date_and_delta`<br>`tests/test_number.py::test_scientific` | `tests/test_number.py::test_scientific` | `tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` |
| `init_guard` | shipped | both | 1 | `tests/test_i18n.py::test_i18n` | `tests/test_i18n.py::TestActivate.test_en_locale` | — | — |
| `init_guard` | shipped | both | 3 | `tests/test_i18n.py::test_intword_plurals`<br>`tests/test_i18n.py::test_langauge_codes` | `tests/test_i18n.py::TestActivate.test_en_locale`<br>`tests/test_i18n.py::TestActivate.test_none_locale` | — | — |
| `init_guard` | shipped | both | 5 | `tests/test_i18n.py::test_langauge_codes`<br>`tests/test_i18n.py::test_ordinal_genders`<br>`tests/test_filesize.py::test_naturalsize` | `tests/test_i18n.py::TestActivate.test_en_locale`<br>`tests/test_i18n.py::TestActivate.test_none_locale`<br>`tests/test_i18n.py::test_intcomma` | — | — |
| `init_guard` | shipped | both | 10 | `tests/test_i18n.py::TestActivate.test_default_locale_path_undefined__spec__`<br>`tests/test_i18n.py::test_default_locale_path_defined__spec__`<br>`tests/test_i18n.py::test_default_locale_path_none__spec__`<br>`tests/test_i18n.py::test_default_locale_path_undefined__file__` | `tests/test_i18n.py::TestActivate.test_en_locale`<br>`tests/test_i18n.py::TestActivate.test_none_locale`<br>`tests/test_i18n.py::test_intcomma`<br>`tests/test_i18n.py::test_naturaldelta` | — | — |
| `retry-setup` | shipped | both | 1 | `test_attempt.py::test_attempt` | — | — | `test_attempt.py::test_attempt` |
| `retry-setup` | shipped | both | 3 | `test_attempt.py::test_attempt` | — | — | `test_attempt.py::test_attempt` |
| `retry-setup` | shipped | both | 5 | `test_attempt.py::test_attempt` | — | — | `test_attempt.py::test_attempt` |
| `retry-setup` | shipped | both | 10 | `test_attempt.py::test_attempt` | — | — | `test_attempt.py::test_attempt` |
| `riprova_timeout` | shipped | both | 1 | `tests/async_retrier_test.py::test_async_retrier_cancelled_error` | `tests/async_retrier_test.py::test_async_retrier_assestion_error` | — | `tests/async_retrier_test.py::test_async_retrier_cancelled_error` |
| `riprova_timeout` | shipped | both | 3 | `tests/async_retrier_test.py::test_async_retrier_evaluator`<br>`tests/async_retrier_test.py::test_async_retrier_evaluator_error_default` | `tests/async_retrier_test.py::test_async_retrier_assestion_error`<br>`tests/async_retrier_test.py::test_async_retrier_context_manager` | `tests/async_retrier_test.py::test_async_retrier_context_manager` | `tests/async_retrier_test.py::test_async_retrier_evaluator`<br>`tests/async_retrier_test.py::test_async_retrier_evaluator_error_default` |
| `riprova_timeout` | shipped | both | 5 | `tests/async_retrier_test.py::test_async_retrier_evaluator`<br>`tests/async_retrier_test.py::test_async_retrier_evaluator_error_default`<br>`tests/async_retrier_test.py::test_async_retrier_run_max_retries_error`<br>`tests/async_retrier_test.py::test_async_retrier_run_max_timeout` | `tests/async_retrier_test.py::test_async_retrier_assestion_error`<br>`tests/async_retrier_test.py::test_async_retrier_context_manager`<br>`tests/async_retrier_test.py::test_async_retrier_custom`<br>`tests/async_retrier_test.py::test_async_retrier_defaults` | `tests/async_retrier_test.py::test_async_retrier_context_manager` | `tests/async_retrier_test.py::test_async_retrier_evaluator`<br>`tests/async_retrier_test.py::test_async_retrier_evaluator_error_default`<br>`tests/async_retrier_test.py::test_async_retrier_run_max_retries_error`<br>`tests/async_retrier_test.py::test_async_retrier_run_max_timeout` |
| `riprova_timeout` | shipped | both | 10 | `tests/async_retrier_test.py::test_async_retrier_run_success`<br>`tests/async_retrier_test.py::test_async_retrier_run_valid_retries`<br>`tests/retry_test.py::test_retry_async` | `tests/async_retrier_test.py::test_async_retrier_custom`<br>`tests/async_retrier_test.py::test_async_retrier_defaults`<br>`tests/async_retrier_test.py::test_async_retrier_istimeout` | — | `tests/async_retrier_test.py::test_async_retrier_run_success`<br>`tests/async_retrier_test.py::test_async_retrier_run_valid_retries`<br>`tests/retry_test.py::test_retry_async` |

## Every case

Read the first 1, 3, 5 or 10 IDs. A short list leaves slots unused.
Identical top tens share a row. The [receipt](first-result.json)
contains each full ranking, evidence and `missed_affected` list under
`vs_previous` and `vs_shipped`. See also the [precision and recall
tables](BUDGETS.md).

| Case | Pool | Engine | Top ten in order |
| --- | --- | --- | --- |
| `aioretry_policy` | whole head | shipped, previous | 1. `test/test_aioretry.py::test_simple`<br>2. `test/test_aioretry.py::test_abandon`<br>3. `test/test_aioretry.py::test_before_retry_fails`<br>4. `test/test_aioretry.py::test_error_async_before_retry`<br>5. `test/test_aioretry.py::test_error_normal_before_retry`<br>6. `test/test_aioretry.py::test_error_usage`<br>7. `test/test_aioretry.py::test_recursive`<br>8. `test/test_aioretry.py::test_retry_policy_on_exceptions`<br>9. `test/test_aioretry.py::test_retry_policy_raises`<br>10. `test/test_aioretry.py::test_success` |
| `aioretry_policy` | whole head | candidate | 1. `test/test_aioretry.py::test_simple`<br>2. `test/test_aioretry.py::test_abandon`<br>3. `test/test_aioretry.py::test_retry_policy_raises`<br>4. `test/test_aioretry.py::test_before_retry_fails`<br>5. `test/test_aioretry.py::test_error_async_before_retry`<br>6. `test/test_aioretry.py::test_error_normal_before_retry`<br>7. `test/test_aioretry.py::test_error_usage`<br>8. `test/test_aioretry.py::test_recursive`<br>9. `test/test_aioretry.py::test_retry_policy_on_exceptions`<br>10. `test/test_aioretry.py::test_success` |
| `aioretry_policy` | unchanged | shipped, previous | 1. `test/test_aioretry.py::test_abandon`<br>2. `test/test_aioretry.py::test_before_retry_fails`<br>3. `test/test_aioretry.py::test_error_async_before_retry`<br>4. `test/test_aioretry.py::test_error_normal_before_retry`<br>5. `test/test_aioretry.py::test_error_usage`<br>6. `test/test_aioretry.py::test_recursive`<br>7. `test/test_aioretry.py::test_retry_policy_on_exceptions`<br>8. `test/test_aioretry.py::test_retry_policy_raises`<br>9. `test/test_aioretry.py::test_success`<br>10. `test/test_aioretry.py::test_success_instance_normal_rp` |
| `aioretry_policy` | unchanged | candidate | 1. `test/test_aioretry.py::test_abandon`<br>2. `test/test_aioretry.py::test_retry_policy_raises`<br>3. `test/test_aioretry.py::test_before_retry_fails`<br>4. `test/test_aioretry.py::test_error_async_before_retry`<br>5. `test/test_aioretry.py::test_error_normal_before_retry`<br>6. `test/test_aioretry.py::test_error_usage`<br>7. `test/test_aioretry.py::test_recursive`<br>8. `test/test_aioretry.py::test_retry_policy_on_exceptions`<br>9. `test/test_aioretry.py::test_success`<br>10. `test/test_aioretry.py::test_success_instance_normal_rp` |
| `backoff_giveup` | whole head | shipped | 1. `tests/test_backoff.py::test_on_exception_giveup`<br>2. `tests/test_backoff_async.py::test_on_exception_giveup`<br>3. `tests/test_backoff.py::test_event_log_levels`<br>4. `tests/test_backoff.py::test_on_exception`<br>5. `tests/test_backoff.py::test_on_exception_callable_gen_kwargs`<br>6. `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>7. `tests/test_backoff.py::test_on_exception_constant_iterable`<br>8. `tests/test_backoff.py::test_on_exception_giveup_predicate`<br>9. `tests/test_backoff.py::test_on_exception_in_thread`<br>10. `tests/test_backoff.py::test_on_exception_logger_default` |
| `backoff_giveup` | whole head | previous, candidate | 1. `tests/test_backoff.py::test_on_exception_giveup`<br>2. `tests/test_backoff_async.py::test_on_exception_giveup`<br>3. `tests/test_backoff.py::test_on_exception`<br>4. `tests/test_backoff.py::test_on_exception_constant_iterable`<br>5. `tests/test_backoff_async.py::test_on_exception`<br>6. `tests/test_backoff_async.py::test_on_exception_constant_iterable`<br>7. `tests/test_backoff.py::test_on_exception_max_tries`<br>8. `tests/test_backoff_async.py::test_on_exception_max_tries`<br>9. `tests/test_backoff.py::test_event_log_levels`<br>10. `tests/test_backoff.py::test_on_exception_callable_gen_kwargs` |
| `backoff_giveup` | unchanged | shipped | 1. `tests/test_backoff.py::test_event_log_levels`<br>2. `tests/test_backoff.py::test_on_exception`<br>3. `tests/test_backoff.py::test_on_exception_callable_gen_kwargs`<br>4. `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>5. `tests/test_backoff.py::test_on_exception_constant_iterable`<br>6. `tests/test_backoff.py::test_on_exception_giveup_predicate`<br>7. `tests/test_backoff.py::test_on_exception_in_thread`<br>8. `tests/test_backoff.py::test_on_exception_logger_default`<br>9. `tests/test_backoff.py::test_on_exception_logger_none`<br>10. `tests/test_backoff.py::test_on_exception_logger_user` |
| `backoff_giveup` | unchanged | previous, candidate | 1. `tests/test_backoff.py::test_on_exception`<br>2. `tests/test_backoff.py::test_on_exception_constant_iterable`<br>3. `tests/test_backoff_async.py::test_on_exception`<br>4. `tests/test_backoff_async.py::test_on_exception_constant_iterable`<br>5. `tests/test_backoff.py::test_on_exception_max_tries`<br>6. `tests/test_backoff_async.py::test_on_exception_max_tries`<br>7. `tests/test_backoff.py::test_event_log_levels`<br>8. `tests/test_backoff.py::test_on_exception_callable_gen_kwargs`<br>9. `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>10. `tests/test_backoff.py::test_on_exception_giveup_predicate` |
| `backoff_limits` | both | shipped | 1. `tests/python35/test_backoff_async.py::test_on_exception`<br>2. `tests/python35/test_backoff_async.py::test_on_exception_callable_gen_kwargs`<br>3. `tests/python35/test_backoff_async.py::test_on_exception_callable_max_tries`<br>4. `tests/python35/test_backoff_async.py::test_on_exception_constant_iterable`<br>5. `tests/python35/test_backoff_async.py::test_on_exception_coro_cancelling`<br>6. `tests/python35/test_backoff_async.py::test_on_exception_giveup`<br>7. `tests/python35/test_backoff_async.py::test_on_exception_giveup_coro`<br>8. `tests/python35/test_backoff_async.py::test_on_exception_giveup_predicate`<br>9. `tests/python35/test_backoff_async.py::test_on_exception_max_tries`<br>10. `tests/python35/test_backoff_async.py::test_on_exception_on_regular_function_without_event_loop` |
| `backoff_limits` | both | previous, candidate | 1. `tests/test_backoff.py::test_on_exception_callable_max_tries`<br>2. `tests/test_backoff.py::test_on_exception_max_tries`<br>3. `tests/python35/test_backoff_async.py::test_on_exception`<br>4. `tests/python35/test_backoff_async.py::test_on_exception_callable_gen_kwargs`<br>5. `tests/python35/test_backoff_async.py::test_on_exception_callable_max_tries`<br>6. `tests/python35/test_backoff_async.py::test_on_exception_constant_iterable`<br>7. `tests/python35/test_backoff_async.py::test_on_exception_coro_cancelling`<br>8. `tests/python35/test_backoff_async.py::test_on_exception_giveup`<br>9. `tests/python35/test_backoff_async.py::test_on_exception_giveup_coro`<br>10. `tests/python35/test_backoff_async.py::test_on_exception_giveup_predicate` |
| `cachetools_locked` | both | shipped | 1. `tests/test_func.py::DecoratorTestMixin.test_decorator`<br>2. `tests/test_func.py::DecoratorTestMixin.test_decorator_clear`<br>3. `tests/test_func.py::DecoratorTestMixin.test_decorator_nocache`<br>4. `tests/test_func.py::DecoratorTestMixin.test_decorator_typed`<br>5. `tests/test_func.py::DecoratorTestMixin.test_decorator_unbound`<br>6. `tests/test_func.py::DecoratorTestMixin.test_decorator_user_function`<br>7. `tests/test_method.py::CachedMethodTest.test_dict`<br>8. `tests/test_method.py::CachedMethodTest.test_locked_dict`<br>9. `tests/test_method.py::CachedMethodTest.test_locked_nocache`<br>10. `tests/test_method.py::CachedMethodTest.test_locked_nospace` |
| `cachetools_locked` | both | previous, candidate | 1. `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator_lock`<br>2. `tests/test_wrapper.py::DecoratorTestMixin.test_decorator_lock`<br>3. `tests/test_func.py::DecoratorTestMixin.test_decorator`<br>4. `tests/test_func.py::DecoratorTestMixin.test_decorator_clear`<br>5. `tests/test_func.py::DecoratorTestMixin.test_decorator_nocache`<br>6. `tests/test_func.py::DecoratorTestMixin.test_decorator_typed`<br>7. `tests/test_func.py::DecoratorTestMixin.test_decorator_unbound`<br>8. `tests/test_func.py::DecoratorTestMixin.test_decorator_user_function`<br>9. `tests/test_method.py::CachedMethodTest.test_dict`<br>10. `tests/test_method.py::CachedMethodTest.test_locked_dict` |
| `cell-async` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-async_isolated` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-clock` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-clock_unknown` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-depleted` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-escape` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-hook` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-independent` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-invalid_0` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-invalid_1` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-limit_rebound` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-literal` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-once` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-opaque` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-order` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-pure` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-rebound` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-separate` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-setup_only` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-sync_isolated` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-time` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-too_many` | both | all | 1. `test_calls.py::test_reuse` |
| `cell-twice` | both | all | 1. `test_calls.py::test_reuse` |
| `control-alias` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-alias_again` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-alias_dunder` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-alias_module` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-annotation_string` | both | all | 1. `spec/test_reads.py::TestReading.test_late`<br>2. `spec/test_reads.py::TestReading.test_module_name`<br>3. `spec/test_reads.py::TestReading.test_parse`<br>4. `spec/test_reads.py::TestReading.test_read` |
| `control-arbitrary_program` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-binding_use` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-bridge_reader` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-changed_assignment` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-changed_body` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-changed_sibling` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-class_alias` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-class_effect` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-cycle` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-decorated` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-different_type` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-duplicate_source` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-duplicate_write` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-dynamic_default` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-early_module` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-exception_hook` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-external_reader` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-extra_import` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-helper_touches` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-hook_shadow` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-import_star` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-indirect_init` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-leaf_init` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-leak` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-metaclass` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-method_shadow` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-missing_binding` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-missing_sibling` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-mixed_helper` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-mode` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-module_mutation` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-name_shadow` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-new_bridge` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-new_rebind` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-old_bridge` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-old_rebind` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-only_assignment` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-opaque` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-ordinary` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-other_origin` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-package_reader` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-plugin` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-readers` | both | all | 1. `spec/test_reads.py::TestReading.test_both`<br>2. `spec/test_reads.py::TestReading.test_escape`<br>3. `spec/test_reads.py::TestReading.test_hints`<br>4. `spec/test_reads.py::TestReading.test_mapping`<br>5. `spec/test_reads.py::TestReading.test_module_name`<br>6. `spec/test_reads.py::TestReading.test_parse`<br>7. `spec/test_reads.py::TestReading.test_read`<br>8. `spec/test_reads.py::TestReading.test_signature` |
| `control-rebind` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-reflect` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-renamed` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-shadow_base` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-shadow_package` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-shadow_typing` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-shadow_value_error` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-sibling_ancestor` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-sibling_builder` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-sibling_decorator` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-sibling_default` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-sibling_global` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-sibling_shadow` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-star` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-star_leaf` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-string_reader` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-syntax_error` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-target_shadow` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-test_alias_exports` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-test_hook` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-unbound_default` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-undeclared` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-wrong_relative` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-wrong_target` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `control-wrong_value` | both | all | 1. `spec/test_reads.py::TestReading.test_module_name`<br>2. `spec/test_reads.py::TestReading.test_parse`<br>3. `spec/test_reads.py::TestReading.test_read` |
| `dispatch-alias` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-conditional` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-constructor` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-created` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-direct` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-driver` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-flag` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-import` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-independent` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-marked` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-missing_0` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-missing_1` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-opaque` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-ordinary` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-partial` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-receiver` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-timeout` | both | all | 1. `tests/test_client.py::test_use` |
| `dispatch-undriven` | both | all | 1. `tests/test_client.py::test_use` |
| `export-ambiguous` | both | all | 1. `test_render.py::test_group` |
| `export-branch_change` | both | all | 1. `test_render.py::test_group`<br>2. `test_render.py::test_seconds`<br>3. `test_render.py::test_years` |
| `export-companion` | both | all | 1. `test_render.py::test_group`<br>2. `test_render.py::test_seconds`<br>3. `test_render.py::test_years` |
| `export-hook` | both | all | 1. `test_render.py::test_group` |
| `export-input` | both | all | 1. `test_render.py::test_group` |
| `export-intervals` | both | shipped | 1. `test_render.py::test_group`<br>2. `test_render.py::test_seconds`<br>3. `test_render.py::test_years` |
| `export-intervals` | both | previous, candidate | 1. `test_render.py::test_group`<br>2. `test_render.py::test_years`<br>3. `test_render.py::test_seconds` |
| `export-late_binding` | both | all | 1. `test_render.py::test_group` |
| `export-literal_return` | both | all | 1. `test_render.py::test_group` |
| `export-local` | both | all | 1. `test_render.py::test_group` |
| `export-missing_import` | both | all | 1. `test_render.py::test_group` |
| `export-mutation` | both | all | 1. `test_render.py::test_group` |
| `export-named_alias` | both | all | 1. `test_render.py::test_group` |
| `export-only_after` | both | all | 1. `test_render.py::test_group` |
| `export-only_before` | both | all | 1. `test_render.py::test_group` |
| `export-other_call` | both | all | 1. `test_render.py::test_group` |
| `export-package_alias` | both | all | 1. `test_render.py::test_group` |
| `export-public` | both | all | 1. `test_render.py::test_group` |
| `export-rebound` | both | all | 1. `test_render.py::test_group` |
| `export-shadow` | both | all | 1. `test_render.py::test_group` |
| `export-shadow_stdlib` | both | all | 1. `test_render.py::test_group` |
| `export-sibling_effect` | both | all | 1. `test_render.py::test_group` |
| `export-wildcard` | both | all | 1. `test_render.py::test_group` |
| `guard-alias_read` | both | all | 1. `test_clock.py::test_value` |
| `guard-base_eager` | both | all | 1. `test_clock.py::test_value` |
| `guard-base_shadow` | both | all | 1. `test_clock.py::test_value` |
| `guard-body` | both | all | 1. `test_clock.py::test_value` |
| `guard-decorator` | both | all | 1. `test_clock.py::test_value` |
| `guard-default` | both | all | 1. `test_clock.py::test_value` |
| `guard-direct` | both | shipped | 1. `test_clock.py::test_value` |
| `guard-direct` | both | previous, candidate | — |
| `guard-escape` | both | all | 1. `test_clock.py::test_value` |
| `guard-export` | both | all | 1. `test_clock.py::test_value` |
| `guard-head_eager` | both | all | 1. `test_clock.py::test_value` |
| `guard-head_shadow` | both | all | 1. `test_clock.py::test_value` |
| `guard-hint_at_import` | both | all | 1. `test_clock.py::test_value` |
| `guard-initializer` | both | all | 1. `test_clock.py::test_value` |
| `guard-local_typing` | both | all | 1. `test_clock.py::test_value` |
| `guard-mixed` | both | all | 1. `test_clock.py::test_value` |
| `guard-mutated` | both | all | 1. `test_clock.py::test_value` |
| `guard-ordinary` | both | shipped | 1. `test_clock.py::test_value` |
| `guard-ordinary` | both | previous, candidate | — |
| `guard-readers` | both | shipped | 1. `test_clock.py::test_both`<br>2. `test_clock.py::test_value`<br>3. `test_clock.py::test_annotations`<br>4. `test_clock.py::test_binding`<br>5. `test_clock.py::test_evaluated`<br>6. `test_clock.py::test_signature` |
| `guard-readers` | both | previous, candidate | 1. `test_clock.py::test_both`<br>2. `test_clock.py::test_annotations`<br>3. `test_clock.py::test_binding`<br>4. `test_clock.py::test_evaluated`<br>5. `test_clock.py::test_signature` |
| `guard-real_guard` | both | all | 1. `test_clock.py::test_value` |
| `guard-rebound` | both | all | 1. `test_clock.py::test_value` |
| `guard-runtime` | both | all | 1. `test_clock.py::test_value` |
| `guard-runtime_class` | both | all | 1. `test_clock.py::test_value` |
| `guard-shadowed` | both | all | 1. `test_clock.py::test_value` |
| `guard-standard` | both | shipped | 1. `test_clock.py::test_value` |
| `guard-standard` | both | previous, candidate | — |
| `guard-string_hint` | both | all | 1. `test_clock.py::test_value` |
| `guard-wildcard` | both | all | 1. `test_clock.py::test_value` |
| `humanize_annotation` | both | all | 1. `tests/test_time.py::test_date_and_delta`<br>2. `tests/test_time.py::test_naturaltime`<br>3. `tests/test_time.py::test_naturaltime_minimum_unit_default`<br>4. `tests/test_time.py::test_naturaltime_minimum_unit_explicit`<br>5. `tests/test_time.py::test_naturaltime_nomonths`<br>6. `tests/test_time.py::test_naturaltime_timezone`<br>7. `tests/test_time.py::test_naturaltime_timezone_when`<br>8. `tests/test_time.py::test_precisedelta_bogus_call`<br>9. `tests/test_time.py::test_precisedelta_custom_format`<br>10. `tests/test_time.py::test_precisedelta_multiple_units` |
| `humanize_companions` | both | shipped | 1. `tests/test_i18n.py::TestActivate.test_en_locale`<br>2. `tests/test_i18n.py::TestActivate.test_none_locale`<br>3. `tests/test_i18n.py::test_i18n`<br>4. `tests/test_i18n.py::test_intcomma`<br>5. `tests/test_i18n.py::test_intword_plurals`<br>6. `tests/test_i18n.py::test_langauge_codes`<br>7. `tests/test_i18n.py::test_naturaldelta`<br>8. `tests/test_i18n.py::test_ordinal_genders`<br>9. `tests/test_number.py::test_apnumber`<br>10. `tests/test_number.py::test_clamp` |
| `humanize_companions` | both | previous, candidate | 1. `tests/test_i18n.py::test_intcomma`<br>2. `tests/test_i18n.py::test_naturaldelta`<br>3. `tests/test_i18n.py::TestActivate.test_en_locale`<br>4. `tests/test_i18n.py::TestActivate.test_none_locale`<br>5. `tests/test_i18n.py::test_i18n`<br>6. `tests/test_i18n.py::test_intword_plurals`<br>7. `tests/test_i18n.py::test_langauge_codes`<br>8. `tests/test_i18n.py::test_ordinal_genders`<br>9. `tests/test_number.py::test_apnumber`<br>10. `tests/test_number.py::test_clamp` |
| `humanize_private` | both | shipped | 1. `tests/test_time.py::test_date_and_delta`<br>2. `tests/test_i18n.py::TestActivate.test_en_locale`<br>3. `tests/test_i18n.py::TestActivate.test_none_locale`<br>4. `tests/test_i18n.py::test_i18n`<br>5. `tests/test_i18n.py::test_intcomma`<br>6. `tests/test_i18n.py::test_intword_plurals`<br>7. `tests/test_i18n.py::test_langauge_codes`<br>8. `tests/test_i18n.py::test_naturaldelta`<br>9. `tests/test_i18n.py::test_ordinal_genders`<br>10. `tests/test_number.py::test_apnumber` |
| `humanize_private` | both | previous, candidate | 1. `tests/test_i18n.py::test_intcomma`<br>2. `tests/test_i18n.py::test_naturaldelta`<br>3. `tests/test_i18n.py::test_i18n`<br>4. `tests/test_i18n.py::test_intword_plurals`<br>5. `tests/test_i18n.py::test_langauge_codes`<br>6. `tests/test_i18n.py::test_ordinal_genders`<br>7. `tests/test_number.py::test_apnumber`<br>8. `tests/test_number.py::test_clamp`<br>9. `tests/test_number.py::test_fractional`<br>10. `tests/test_number.py::test_intcomma` |
| `init-alias_escape` | both | all | 1. `test_display.py::test_message` |
| `init-body` | both | all | 1. `test_display.py::test_message` |
| `init-conflict` | both | all | 1. `test_display.py::test_message` |
| `init-foreign_guard` | both | all | 1. `test_display.py::test_message` |
| `init-format` | both | all | 1. `test_display.py::test_message` |
| `init-hook` | both | all | 1. `test_display.py::test_message` |
| `init-import_cache` | both | shipped | 1. `test_display.py::test_message`<br>2. `test_display.py::test_namespace` |
| `init-import_cache` | both | previous, candidate | 1. `test_display.py::test_namespace` |
| `init-inert` | both | shipped | 1. `test_display.py::test_message` |
| `init-inert` | both | previous, candidate | — |
| `init-initializer` | both | all | 1. `test_display.py::test_message` |
| `init-mode` | both | all | 1. `test_display.py::test_message` |
| `init-mutation` | both | all | 1. `test_display.py::test_message` |
| `init-namespace` | both | shipped | 1. `test_display.py::test_message`<br>2. `test_display.py::test_namespace` |
| `init-namespace` | both | previous, candidate | 1. `test_display.py::test_namespace` |
| `init-new_client` | whole head | all | 1. `test_display.py::test_message` |
| `init-new_client` | unchanged | all | — |
| `init-new_effect` | both | all | 1. `test_display.py::test_message` |
| `init-observer_at_setup` | both | all | 1. `test_display.py::test_message` |
| `init-read_guard` | both | all | 1. `test_display.py::test_message` |
| `init-read_state` | both | all | 1. `test_display.py::test_message` |
| `init-rebound` | both | all | 1. `test_display.py::test_message` |
| `init-reverse` | both | shipped | 1. `test_display.py::test_message` |
| `init-reverse` | both | previous, candidate | — |
| `init-shadow` | both | all | 1. `test_display.py::test_message` |
| `init-state_only` | both | all | 1. `test_display.py::test_message` |
| `init-true_guard` | both | all | 1. `test_display.py::test_message` |
| `init-wildcard` | both | all | 1. `test_display.py::test_message` |
| `init-wrong_order` | both | all | 1. `test_display.py::test_message` |
| `init_companions` | both | shipped | 1. `tests/test_time.py::test_date_and_delta`<br>2. `tests/test_number.py::test_apnumber`<br>3. `tests/test_number.py::test_clamp`<br>4. `tests/test_number.py::test_fractional`<br>5. `tests/test_number.py::test_intcomma`<br>6. `tests/test_number.py::test_intword`<br>7. `tests/test_number.py::test_intword_powers`<br>8. `tests/test_number.py::test_metric`<br>9. `tests/test_number.py::test_ordinal`<br>10. `tests/test_number.py::test_scientific` |
| `init_companions` | both | previous, candidate | 1. `tests/test_i18n.py::test_intcomma`<br>2. `tests/test_i18n.py::test_naturaldelta`<br>3. `tests/test_number.py::test_apnumber`<br>4. `tests/test_number.py::test_clamp`<br>5. `tests/test_number.py::test_fractional`<br>6. `tests/test_number.py::test_intcomma`<br>7. `tests/test_number.py::test_intword`<br>8. `tests/test_number.py::test_intword_powers`<br>9. `tests/test_number.py::test_metric`<br>10. `tests/test_number.py::test_ordinal` |
| `init_guard` | both | shipped | 1. `tests/test_i18n.py::TestActivate.test_en_locale`<br>2. `tests/test_i18n.py::TestActivate.test_none_locale`<br>3. `tests/test_i18n.py::test_i18n`<br>4. `tests/test_i18n.py::test_intcomma`<br>5. `tests/test_i18n.py::test_intword_plurals`<br>6. `tests/test_i18n.py::test_langauge_codes`<br>7. `tests/test_i18n.py::test_naturaldelta`<br>8. `tests/test_i18n.py::test_ordinal_genders`<br>9. `tests/test_filesize.py::test_naturalsize`<br>10. `tests/test_i18n.py::TestActivate.test_default_locale_path_null__spec__` |
| `init_guard` | both | previous, candidate | 1. `tests/test_i18n.py::test_i18n`<br>2. `tests/test_i18n.py::test_intword_plurals`<br>3. `tests/test_i18n.py::test_langauge_codes`<br>4. `tests/test_i18n.py::test_ordinal_genders`<br>5. `tests/test_filesize.py::test_naturalsize`<br>6. `tests/test_i18n.py::TestActivate.test_default_locale_path_null__spec__`<br>7. `tests/test_i18n.py::TestActivate.test_default_locale_path_undefined__spec__`<br>8. `tests/test_i18n.py::test_default_locale_path_defined__spec__`<br>9. `tests/test_i18n.py::test_default_locale_path_none__spec__`<br>10. `tests/test_i18n.py::test_default_locale_path_undefined__file__` |
| `policy-ambiguous` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-ambiguous_await` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-arity` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-context` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-coroutine` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-custom` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-direct` | whole head | all | 1. `tests/test_client.py::test_attempt` |
| `policy-direct` | unchanged | all | — |
| `policy-independent` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-inspect` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-lookup` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-missing_0` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-missing_1` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-opaque` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-raises` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-rebound` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-shadow` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-success` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-tuple` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-undriven` | both | all | 1. `tests/test_client.py::test_attempt` |
| `policy-unknown_failure` | both | all | 1. `tests/test_client.py::test_attempt` |
| `retry-async` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-bound` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-broken_new` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-broken_old` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-choice` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-decision_only` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-decorated` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-dispatch_new` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-dispatch_old` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-early` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-edited` | whole head | all | 1. `test_attempt.py::test_attempt` |
| `retry-edited` | unchanged | all | — |
| `retry-false` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-hook` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-independent` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-limit` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-not_awaited` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-opaque` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-rebound` | both | all | — |
| `retry-setup` | both | shipped | — |
| `retry-setup` | both | previous, candidate | 1. `test_attempt.py::test_attempt` |
| `retry-shadow` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-skip_decision` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-timeout` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-unbounded` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-unknown` | both | all | 1. `test_attempt.py::test_attempt` |
| `retry-wrong_sleep` | both | all | 1. `test_attempt.py::test_attempt` |
| `riprova_timeout` | both | shipped | 1. `tests/async_retrier_test.py::test_async_retrier_assestion_error`<br>2. `tests/async_retrier_test.py::test_async_retrier_cancelled_error`<br>3. `tests/async_retrier_test.py::test_async_retrier_context_manager`<br>4. `tests/async_retrier_test.py::test_async_retrier_custom`<br>5. `tests/async_retrier_test.py::test_async_retrier_defaults`<br>6. `tests/async_retrier_test.py::test_async_retrier_evaluator`<br>7. `tests/async_retrier_test.py::test_async_retrier_evaluator_error_default`<br>8. `tests/async_retrier_test.py::test_async_retrier_istimeout`<br>9. `tests/async_retrier_test.py::test_async_retrier_run_max_retries_error`<br>10. `tests/async_retrier_test.py::test_async_retrier_run_max_timeout` |
| `riprova_timeout` | both | previous, candidate | 1. `tests/async_retrier_test.py::test_async_retrier_cancelled_error`<br>2. `tests/async_retrier_test.py::test_async_retrier_evaluator`<br>3. `tests/async_retrier_test.py::test_async_retrier_evaluator_error_default`<br>4. `tests/async_retrier_test.py::test_async_retrier_run_max_retries_error`<br>5. `tests/async_retrier_test.py::test_async_retrier_run_max_timeout`<br>6. `tests/async_retrier_test.py::test_async_retrier_run_success`<br>7. `tests/async_retrier_test.py::test_async_retrier_run_valid_retries`<br>8. `tests/retry_test.py::test_retry_async`<br>9. `tests/async_retrier_test.py::test_async_retrier_context_manager`<br>10. `tests/async_retrier_test.py::test_async_retrier_assestion_error` |
| `termcolor_rgb` | whole head | all | 1. `tests/test_termcolor.py::test_color`<br>2. `tests/test_termcolor.py::test_on_color`<br>3. `tests/test_termcolor.py::test_attrs`<br>4. `tests/test_termcolor.py::test_basic`<br>5. `tests/test_termcolor.py::test_environment_variables`<br>6. `tests/test_termcolor.py::test_environment_variables_disable_color`<br>7. `tests/test_termcolor.py::test_environment_variables_force_color`<br>8. `tests/test_termcolor.py::test_environment_variables_force_color_empty_string`<br>9. `tests/test_termcolor.py::test_sanity`<br>10. `tests/test_termcolor.py::test_tty` |
| `termcolor_rgb` | unchanged | all | 1. `tests/test_termcolor.py::test_attrs`<br>2. `tests/test_termcolor.py::test_basic`<br>3. `tests/test_termcolor.py::test_environment_variables`<br>4. `tests/test_termcolor.py::test_environment_variables_disable_color`<br>5. `tests/test_termcolor.py::test_environment_variables_force_color`<br>6. `tests/test_termcolor.py::test_environment_variables_force_color_empty_string`<br>7. `tests/test_termcolor.py::test_sanity`<br>8. `tests/test_termcolor.py::test_tty` |
| `tomli_future` | both | all | 1. `tests/test_for_profiler.py::test_for_profiler`<br>2. `tests/test_invalid.py::test_invalid_time`<br>3. `tests/test_invalid.py::test_invalid_type_nested`<br>4. `tests/test_style.py::test_array_of_long_tables`<br>5. `tests/test_style.py::test_array_of_short_tables`<br>6. `tests/test_style.py::test_array_of_tables_containing_lists`<br>7. `tests/test_style.py::test_dont_write_redundant_tables`<br>8. `tests/test_style.py::test_empty_doc`<br>9. `tests/test_style.py::test_example_issue_12`<br>10. `tests/test_style.py::test_multiline` |
| `tomli_io` | both | all | 1. `tests/test_for_profiler.py::test_for_profiler`<br>2. `tests/test_invalid.py::test_invalid_time`<br>3. `tests/test_invalid.py::test_invalid_type_nested`<br>4. `tests/test_style.py::test_array_of_long_tables`<br>5. `tests/test_style.py::test_array_of_short_tables`<br>6. `tests/test_style.py::test_array_of_tables_containing_lists`<br>7. `tests/test_style.py::test_dont_write_redundant_tables`<br>8. `tests/test_style.py::test_empty_doc`<br>9. `tests/test_style.py::test_example_issue_12`<br>10. `tests/test_style.py::test_multiline` |
| `tomli_load` | both | all | 1. `tests/test_data.py::TestData.test_invalid`<br>2. `tests/test_data.py::TestData.test_valid`<br>3. `tests/test_error.py::TestError.test_invalid_char_quotes`<br>4. `tests/test_error.py::TestError.test_invalid_parse_float`<br>5. `tests/test_error.py::TestError.test_line_and_col`<br>6. `tests/test_error.py::TestError.test_missing_value`<br>7. `tests/test_error.py::TestError.test_module_name`<br>8. `tests/test_misc.py::TestMiscellaneous.test_deepcopy`<br>9. `tests/test_misc.py::TestMiscellaneous.test_incorrect_load`<br>10. `tests/test_misc.py::TestMiscellaneous.test_inline_array_recursion_limit` |
| `tomli_mapping` | both | all | 1. `tests/test_for_profiler.py::test_for_profiler`<br>2. `tests/test_invalid.py::test_invalid_time`<br>3. `tests/test_invalid.py::test_invalid_type_nested`<br>4. `tests/test_style.py::test_array_of_long_tables`<br>5. `tests/test_style.py::test_array_of_short_tables`<br>6. `tests/test_style.py::test_array_of_tables_containing_lists`<br>7. `tests/test_style.py::test_dont_write_redundant_tables`<br>8. `tests/test_style.py::test_empty_doc`<br>9. `tests/test_style.py::test_example_issue_12`<br>10. `tests/test_style.py::test_multiline` |
| `tomli_module` | both | all | 1. `tests/test_data.py::TestData.test_invalid`<br>2. `tests/test_data.py::TestData.test_valid`<br>3. `tests/test_error.py::TestError.test_invalid_char_quotes`<br>4. `tests/test_error.py::TestError.test_invalid_parse_float`<br>5. `tests/test_error.py::TestError.test_line_and_col`<br>6. `tests/test_error.py::TestError.test_missing_value`<br>7. `tests/test_error.py::TestError.test_module_name`<br>8. `tests/test_misc.py::TestMiscellaneous.test_deepcopy`<br>9. `tests/test_misc.py::TestMiscellaneous.test_incorrect_load`<br>10. `tests/test_misc.py::TestMiscellaneous.test_inline_array_recursion_limit` |
| `wrapper-base_only` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-callback` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-changed_contents` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-contents` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-created_only` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-disabled` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-escaped` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-factory_decorator` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-factory_rebound` | both | all | — |
| `wrapper-head_only` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-hit` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-independent` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-input` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-lock` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-miss` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-mutated_lock` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-named` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-no_invocation_head` | whole head | all | 1. `test_memo.py::test_call` |
| `wrapper-no_invocation_head` | unchanged | all | — |
| `wrapper-opaque` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-other_key` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-package_hook` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-prefilled` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-reassigned` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-second_key` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-setup` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-shadow` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-skip` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-stdlib_shadow` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-unlocked` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-unrelated` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-unsafe_lock` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-wildcard` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-wrong_cache` | both | all | 1. `test_memo.py::test_call` |
| `wrapper-wrong_return` | both | all | 1. `test_memo.py::test_call` |

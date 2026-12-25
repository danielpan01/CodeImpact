# Development path index

All 321 unchanged, draft-unaffected HTTP picks examined in the
[development review](DEVELOPMENT.md), including the 33 earlier Rtry
picks. Ranks are within each case's unchanged HTTP order. Routes
are grouped only when every hop after the first shares the same
edge IDs. Each test ID starts the row's first hop. Continue at
the shared target through the listed route.

For every hop, **caller lines → target lines** are inclusive. A slash
separates base from head. A single set applies to both revisions.
Commas separate call sites. The verdict is the new scope decision.
The surrounding source note explains what the graph leaves unresolved.
These are original HTTP witnesses, including the longer Humanize path.

The [CLI](GUIDE.md) supplies both complete reachable subgraphs,
alternative paths, changed ranges and the actual decision record.
Use `make explain-scope CASE=… TEST=… FORMAT=json`. Every graph
claim remains subject to the source assumptions in [the proof](PROOF.md).

## Cases

- [scrapedo_hooks](#scrapedo_hooks)
- [polite_headers](#polite_headers)
- [riprova_timeout](#riprova_timeout)
- [cachetools_locked](#cachetools_locked)
- [backoff_giveup](#backoff_giveup)
- [backoff_limits](#backoff_limits)
- [humanize_private](#humanize_private)
- [tomli_io](#tomli_io)
- [tomli_load](#tomli_load)
- [tomli_mapping](#tomli_mapping)
- [aioretry_policy](#aioretry_policy)
- [termcolor_rgb](#termcolor_rgb)
- [dagflow_jitter](#dagflow_jitter)
- [db_reason](#db_reason)
- [maps_quota](#maps_quota)
- [toolops_retry](#toolops_retry)
- [rtry_context](#rtry_context)

## scrapedo_hooks

The exported exception class changes its namespace and constructor signature. Unit conftests also initialize the client. An ordinary response-model call cannot exclude those routes.

The first edge is `call` to `src/scrape_do/exceptions.py::APIResponseError`.

- Hop 2 · module 131–179→1–248 / 131–179→1–238 `src/scrape_do/exceptions.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 30 | `tests/unit/test_exceptions.py::test_api_response_error_parsing` | 46–50→131–179 | retain |

The first edge is `module` to `tests/unit/test_exceptions.py::<module>`.

- Hop 2 · import 3–12→1–248 / 3–12→1–238 `src/scrape_do/exceptions.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 31 | `tests/unit/test_exceptions.py::test_raise_for_status_auth_throttle_trap` | 124–142→1–169 / 124–142→1–164 | retain |
| 32 | `tests/unit/test_exceptions.py::test_raise_for_status_routing` | 86–121→1–169 / 86–121→1–164 | retain |

The first edge is `call` to `src/scrape_do/exceptions.py::TargetError`.

- Hop 2 · module 51–103→1–248 / 51–103→1–238 `src/scrape_do/exceptions.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 33 | `tests/unit/test_exceptions.py::test_target_error_flags` | 74–79→51–103 | retain |

The first edge is `module` to `tests/unit/models/test_browser_actions.py::<module>`.

- Hop 2 · import 4–16→1–79 `src/scrape_do/models/__init__.py::<module>`
- Hop 3 · import 38–47→1–890 `src/scrape_do/models/response.py::<module>`
- Hop 4 · import 32–40→1–248 / 32–40→1–238 `src/scrape_do/exceptions.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 34 | `tests/unit/models/test_browser_actions.py::TestBrowserActionSerialization.test_serialize_play_with_browser` | 40–114→1–114 | retain |
| 35 | `tests/unit/models/test_browser_actions.py::TestBrowserActionValidation.test_screenshot_validation` | 22–35→1–114 | retain |

The first edge is `module` to `tests/unit/models/test_parameters.py::<module>`.

- Hop 2 · import 8–11→1–79 `src/scrape_do/models/__init__.py::<module>`
- Hop 3 · import 38–47→1–890 `src/scrape_do/models/response.py::<module>`
- Hop 4 · import 32–40→1–248 / 32–40→1–238 `src/scrape_do/exceptions.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 36 | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_header_and_cookies` | 493–518→1–580 | retain |
| 37 | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_location_parameters` | 553–580→1–580 | retain |
| 38 | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_minimal_request` | 426–435→1–580 | retain |
| 39 | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_network_and_output_parameters` | 520–551→1–580 | retain |
| 40 | `tests/unit/models/test_parameters.py::TestRequestParametersSerialization.test_serialize_render_params` | 437–491→1–580 | retain |
| 41 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_invalid_json_raises` | 409–421→1–580 | retain |
| 42 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_play_with_browser_parsing` | 389–407→1–580 | retain |
| 43 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_from_url_standard_parameters` | 346–387→1–580 | retain |
| 44 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_geo_code_super_proxy_validation` | 229–251→1–580 | retain |
| 45 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_invalid_country_codes` | 253–280→1–580 | retain |
| 46 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_invalid_postal_code_countries` | 282–299→1–580 | retain |
| 47 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_json_dependent_fields` | 51–75→1–580 | retain |
| 48 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_mutually_exclusive` | 101–205→1–580 | retain |
| 49 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_postal_code_dependencies` | 207–227→1–580 | retain |
| 50 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_render_dependent_fields` | 19–49→1–580 | retain |
| 51 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_screenshot_dependencies` | 77–99→1–580 | retain |
| 52 | `tests/unit/models/test_parameters.py::TestRequestParametersValidation.test_zipcode_regex_validation` | 301–344→1–580 | retain |

The first edge is `module` to `tests/unit/models/test_request.py::<module>`.

- Hop 2 · import 3–6→1–79 `src/scrape_do/models/__init__.py::<module>`
- Hop 3 · import 38–47→1–890 `src/scrape_do/models/response.py::<module>`
- Hop 4 · import 32–40→1–248 / 32–40→1–238 `src/scrape_do/exceptions.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 53 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestSerialization.test_serialize_header_to_httpx_kwargs` | 216–244→1–244 | retain |
| 54 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_get_body_warning` | 47–63→1–244 | retain |
| 55 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_invalid_extra_headers` | 107–127→1–244 | retain |
| 56 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_missing_headers_for_flag` | 81–105→1–244 | retain |
| 57 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_orphaned_headers` | 65–79→1–244 | retain |
| 58 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_payload_routing` | 147–168→1–244 | retain |
| 59 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_payload_type_mismatch` | 170–192→1–244 | retain |
| 60 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_render_method` | 13–45→1–244 | retain |
| 61 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_token_insertion` | 194–211→1–244 | retain |
| 62 | `tests/unit/models/test_request.py::TestPreparedScrapeDoRequestValidation.test_valid_extra_headers` | 129–145→1–244 | retain |

The first edge is `module` to `tests/unit/models/test_response.py::<module>`.

- Hop 2 · import 5–10→1–79 `src/scrape_do/models/__init__.py::<module>`
- Hop 3 · import 38–47→1–890 `src/scrape_do/models/response.py::<module>`
- Hop 4 · import 32–40→1–248 / 32–40→1–238 `src/scrape_do/exceptions.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 63 | `tests/unit/models/test_response.py::TestScrapeDoResponseSerialization.test_lazy_json_parsing_nested_models` | 321–372→1–397 | retain |
| 64 | `tests/unit/models/test_response.py::TestScrapeDoResponseSerialization.test_missing_optional_json_arrays_safe_fallback` | 374–397→1–397 | retain |
| 65 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_cookie_parsing_custom_string` | 140–160→1–397 | retain |
| 66 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_is_proxy_error_branches` | 197–234→1–397 | retain |
| 67 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_raise_for_status_success` | 278–288→1–397 | retain |
| 68 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_response_header_telemetry_extraction` | 91–138→1–397 | retain |
| 69 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_screenshot_to_bytes_validation` | 162–176→1–397 | retain |
| 70 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_screenshot_to_file` | 178–195→1–397 | retain |
| 71 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_status_code_passthrough` | 290–316→1–397 | retain |
| 72 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_extraction` | 258–276→1–397 | retain |
| 73 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_routing_json` | 67–89→1–397 | retain |
| 74 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_routing_transparent` | 17–65→1–397 | retain |
| 75 | `tests/unit/models/test_response.py::TestScrapeDoResponseValidation.test_target_status_code_suppression_on_proxy_error` | 236–256→1–397 | retain |

## polite_headers

Head adds a file and eager math imports, limiter and retry setup. Cache expiry can call the edited parser. Preserve the resolved path as well as the other module paths.

The first edge is `call` to `src/politeclient/cache.py::server_freshness`.

- Hop 2 · call 158→115–126 `src/politeclient/cache.py::_expires_in`
- Hop 3 · call 125→94–118 / 125→110–142 `src/politeclient/retry.py::parse_retry_after`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 1 | `tests/test_cache.py::test_server_freshness_reads_max_age_expires_and_age` | 226→129–159, 227→129–159, 229→129–159, 230→129–159, 232→129–159, 234→129–159, 237→129–159, 238→129–159, 240→129–159 | retain |

The first edge is `import` to `src/politeclient/__init__.py::<module>`.

- Hop 2 · import 27→1–131 / 27→1–147 `src/politeclient/ratelimit.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 3 | `tests/test_cache.py::test_cached_response_accessors` | 373→1–47 | retain |

The first edge is `import` to `src/politeclient/cache.py::<module>`.

- Hop 2 · import 37→1–118 / 37→1–142 `src/politeclient/retry.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 4 | `tests/test_cache.py::test_carries_credentials_is_case_insensitive` | 318→1–360 | retain |

The first edge is `module` to `tests/test_cache.py::<module>`.

- Hop 2 · import 10→1–47 `src/politeclient/__init__.py::<module>`
- Hop 3 · import 27→1–131 / 27→1–147 `src/politeclient/ratelimit.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 5 | `tests/test_cache.py::test_clear` | 53–59→1–384 | retain |
| 6 | `tests/test_cache.py::test_clear_leaves_unrelated_files_alone` | 62–73→1–384 | retain |
| 7 | `tests/test_cache.py::test_corrupt_entry_is_a_miss` | 76–80→1–384 | retain |
| 8 | `tests/test_cache.py::test_empty_vary_does_not_block_storage` | 194–198→1–384 | retain |
| 9 | `tests/test_cache.py::test_expires_caps_a_longer_local_ttl` | 252–258→1–384 | retain |
| 10 | `tests/test_cache.py::test_expiry_removes_entry` | 34–42→1–384 | retain |
| 11 | `tests/test_cache.py::test_frozen_clock_still_serves_a_response_the_server_called_fresh` | 304–312→1–384 | retain |
| 12 | `tests/test_cache.py::test_key_is_order_independent_for_params` | 26–31→1–384 | retain |
| 13 | `tests/test_cache.py::test_no_cache_misses_within_a_single_clock_tick` | 295–301→1–384 | retain |
| 14 | `tests/test_cache.py::test_no_store_is_matched_case_insensitively` | 168–172→1–384 | retain |
| 15 | `tests/test_cache.py::test_no_store_response_is_not_written` | 153–165→1–384 | retain |
| 16 | `tests/test_cache.py::test_only_allowlisted_headers_are_stored` | 119–147→1–384 | retain |
| 17 | `tests/test_cache.py::test_per_call_ttl_override` | 45–50→1–384 | retain |
| 18 | `tests/test_cache.py::test_response_with_vary_is_not_written` | 185–191→1–384 | retain |
| 19 | `tests/test_cache.py::test_server_max_age_bounds_an_unlimited_local_ttl` | 271–276→1–384 | retain |
| 20 | `tests/test_cache.py::test_server_max_age_caps_a_longer_local_ttl` | 243–249→1–384 | retain |
| 21 | `tests/test_cache.py::test_set_cookie_never_reaches_disk` | 94–116→1–384 | retain |
| 22 | `tests/test_cache.py::test_set_then_get_roundtrip` | 14–23→1–384 | retain |
| 23 | `tests/test_cache.py::test_shorter_local_ttl_still_wins` | 261–268→1–384 | retain |
| 24 | `tests/test_cache.py::test_storable_response_still_returns_true` | 175–179→1–384 | retain |
| 25 | `tests/test_cache.py::test_stored_entry_with_vary_is_never_served` | 201–219→1–384 | retain |
| 26 | `tests/test_cache.py::test_zero_ttl_misses_within_a_single_clock_tick` | 286–292→1–384 | retain |

The first edge is `module` to `tests/test_logging.py::<module>`.

- Hop 2 · import 12→1–47 `src/politeclient/__init__.py::<module>`
- Hop 3 · import 27→1–131 / 27→1–147 `src/politeclient/ratelimit.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 59 | `tests/test_logging.py::test_get_logger_creates_one_named_handler_and_reconfigures_only_it` | 57–67→1–181 | retain |
| 60 | `tests/test_logging.py::test_get_logger_leaves_a_user_installed_handler_alone` | 70–83→1–181 | retain |
| 61 | `tests/test_logging.py::test_get_logger_reformats_its_own_handler_but_not_a_later_user_handler` | 86–98→1–181 | retain |

The first edge is `module` to `tests/test_package.py::<module>`.

- Hop 2 · import 7→1–47 `src/politeclient/__init__.py::<module>`
- Hop 3 · import 27→1–131 / 27→1–147 `src/politeclient/ratelimit.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 65 | `tests/test_package.py::test_every_name_in_all_is_importable` | 14–16→1–16 | retain |
| 66 | `tests/test_package.py::test_version_matches_the_installed_metadata` | 10–11→1–16 | retain |

The first edge is `module` to `tests/test_pagination.py::<module>`.

- Hop 2 · import 7→1–47 `src/politeclient/__init__.py::<module>`
- Hop 3 · import 27→1–131 / 27→1–147 `src/politeclient/ratelimit.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 67 | `tests/test_pagination.py::test_dig_nested_and_indices` | 10–14→1–72 | retain |
| 68 | `tests/test_pagination.py::test_items_key_none_uses_payload_as_list` | 66–72→1–72 | retain |
| 69 | `tests/test_pagination.py::test_max_pages_safety_valve` | 57–63→1–72 | retain |
| 70 | `tests/test_pagination.py::test_paginate_cursor_follows_next_until_gone` | 43–54→1–72 | retain |
| 71 | `tests/test_pagination.py::test_paginate_offset_stops_on_empty_page_at_exact_multiple` | 29–40→1–72 | retain |
| 72 | `tests/test_pagination.py::test_paginate_offset_stops_on_short_page` | 17–26→1–72 | retain |

## riprova_timeout

The production file count exceeds 32. Version detection becomes executable during import and the package exports the async retrier. The session fixture is autouse.

The first edge is `module` to `tests/async_retrier_test.py::<module>`.

- Hop 2 · import 5→1–10 / 5→1–11 `riprova/constants.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 10 | `tests/async_retrier_test.py::test_async_retrier_assestion_error` | 71–75→1–211 | retain |
| 11 | `tests/async_retrier_test.py::test_async_retrier_custom` | 51–68→1–211 | retain |
| 12 | `tests/async_retrier_test.py::test_async_retrier_defaults` | 40–48→1–211 | retain |
| 13 | `tests/async_retrier_test.py::test_async_retrier_istimeout` | 202–206→1–211 | retain |

The first edge is `module` to `tests/constants_test.py::<module>`.

- Hop 2 · import 2→1–10 / 2→1–11 `riprova/constants.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 14 | `tests/constants_test.py::test_constants` | 5–10→1–10 | retain |

The first edge is `call` to `riprova/retry.py::<module>`.

- Hop 2 · import 3→1–10 / 3→1–11 `riprova/constants.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 15 | `tests/retry_test.py::test_retry` | 23→1–135, 29→1–135, 35→1–135 | retain |

The first edge is `module` to `tests/retry_test.py::<module>`.

- Hop 2 · import 4→1–10 / 4→1–11 `riprova/constants.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 16 | `tests/retry_test.py::test_retry_decorator` | 41–51→1–80 | retain |

The first edge is `module` to `tests/backoff_test.py::<module>`.

- Hop 2 · import 3→1–34 `riprova/__init__.py::<module>`
- Hop 3 · import 7→1–279 / 7→1–287 `riprova/async_retrier.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 17 | `tests/backoff_test.py::test_backoff` | 18–31→1–42 | retain |
| 18 | `tests/backoff_test.py::test_backoff_implementation_error` | 34–42→1–42 | retain |

The first edge is `module` to `tests/errors_test.py::<module>`.

- Hop 2 · import 3–4→1–34 `riprova/__init__.py::<module>`
- Hop 3 · import 7→1–279 / 7→1–287 `riprova/async_retrier.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 19 | `tests/errors_test.py::test_add_whitelist_error` | 109–115→1–123 | retain |
| 20 | `tests/errors_test.py::test_add_whitelist_error_invalid` | 118–123→1–123 | retain |
| 21 | `tests/errors_test.py::test_error_blacklist` | 70–87→1–123 | retain |
| 22 | `tests/errors_test.py::test_error_blacklist_isretry` | 90–106→1–123 | retain |
| 23 | `tests/errors_test.py::test_error_whitelist` | 7–24→1–123 | retain |
| 24 | `tests/errors_test.py::test_error_whitelist_invalid` | 27–40→1–123 | retain |
| 25 | `tests/errors_test.py::test_error_whitelist_isretry` | 51–67→1–123 | retain |

The first edge is `module` to `tests/exceptions_test.py::<module>`.

- Hop 2 · import 2–3→1–34 `riprova/__init__.py::<module>`
- Hop 3 · import 7→1–279 / 7→1–287 `riprova/async_retrier.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 26 | `tests/exceptions_test.py::test_max_retries_error` | 11–13→1–25 | retain |
| 27 | `tests/exceptions_test.py::test_not_retriable_error` | 21–25→1–25 | retain |
| 28 | `tests/exceptions_test.py::test_retry_error` | 6–8→1–25 | retain |
| 29 | `tests/exceptions_test.py::test_retry_timeout_error` | 16–18→1–25 | retain |

The first edge is `module` to `tests/retrier_test.py::<module>`.

- Hop 2 · import 4–5→1–34 `riprova/__init__.py::<module>`
- Hop 3 · import 7→1–279 / 7→1–287 `riprova/async_retrier.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 30 | `tests/retrier_test.py::test_retrier_assestion_error` | 38–42→1–230 | retain |
| 31 | `tests/retrier_test.py::test_retrier_context_manager` | 209–223→1–230 | retain |
| 32 | `tests/retrier_test.py::test_retrier_context_manager_forward_error_message` | 226–230→1–230 | retain |
| 33 | `tests/retrier_test.py::test_retrier_custom` | 19–35→1–230 | retain |
| 34 | `tests/retrier_test.py::test_retrier_defaults` | 8–16→1–230 | retain |
| 35 | `tests/retrier_test.py::test_retrier_error_evaluator_custom` | 132–165→1–230 | retain |
| 36 | `tests/retrier_test.py::test_retrier_error_evaluator_default` | 105–129→1–230 | retain |
| 37 | `tests/retrier_test.py::test_retrier_evaluator` | 78–102→1–230 | retain |
| 38 | `tests/retrier_test.py::test_retrier_istimeout` | 202–206→1–230 | retain |
| 39 | `tests/retrier_test.py::test_retrier_run_max_retries_error` | 168–182→1–230 | retain |
| 40 | `tests/retrier_test.py::test_retrier_run_max_timeout` | 185–199→1–230 | retain |
| 41 | `tests/retrier_test.py::test_retrier_run_success` | 45–56→1–230 | retain |
| 42 | `tests/retrier_test.py::test_retrier_run_valid_retries` | 59–75→1–230 | retain |

The first edge is `module` to `tests/strategies/constant_test.py::<module>`.

- Hop 2 · import 3→1–34 `riprova/__init__.py::<module>`
- Hop 3 · import 7→1–279 / 7→1–287 `riprova/async_retrier.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 43 | `tests/strategies/constant_test.py::test_constant_backoff` | 20–36→1–60 | retain |
| 44 | `tests/strategies/constant_test.py::test_constant_backoff_defaults` | 6–10→1–60 | retain |
| 45 | `tests/strategies/constant_test.py::test_constant_backoff_max_retries` | 39–49→1–60 | retain |
| 46 | `tests/strategies/constant_test.py::test_constant_backoff_params` | 13–17→1–60 | retain |
| 47 | `tests/strategies/constant_test.py::test_constant_backoff_validation` | 52–60→1–60 | retain |

The first edge is `module` to `tests/strategies/exponential_test.py::<module>`.

- Hop 2 · import 3→1–34 `riprova/__init__.py::<module>`
- Hop 3 · import 7→1–279 / 7→1–287 `riprova/async_retrier.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 48 | `tests/strategies/exponential_test.py::test_exponential_backoff` | 31–57→1–76 | retain |
| 49 | `tests/strategies/exponential_test.py::test_exponential_backoff_defaults` | 6–14→1–76 | retain |
| 50 | `tests/strategies/exponential_test.py::test_exponential_backoff_params` | 17–28→1–76 | retain |
| 51 | `tests/strategies/exponential_test.py::test_exponential_backoff_validation` | 60–76→1–76 | retain |

The first edge is `module` to `tests/strategies/fibonacci_test.py::<module>`.

- Hop 2 · import 3→1–34 `riprova/__init__.py::<module>`
- Hop 3 · import 7→1–279 / 7→1–287 `riprova/async_retrier.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 52 | `tests/strategies/fibonacci_test.py::test_fibonacci_backoff` | 26–45→1–74 | retain |
| 53 | `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_defaults` | 6–13→1–74 | retain |
| 54 | `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_max_retries` | 48–59→1–74 | retain |
| 55 | `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_params` | 16–23→1–74 | retain |
| 56 | `tests/strategies/fibonacci_test.py::test_fibonacci_backoff_validation` | 62–74→1–74 | retain |

## cachetools_locked

Class-body application of method decorators remains outside the closure selection proof. In the wrapper module, a typed key has a different key contract.

The first edge is `module` to `tests/test_method.py::<module>`.

- Hop 2 · import 4→1–22 `cachetools/__init__.py::<module>`
- Hop 3 · import 4→1–88 `cachetools/decorators.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 9 | `tests/test_method.py::CachedMethodTest.test_dict` | 49–59→1–168 | retain |
| 11 | `tests/test_method.py::CachedMethodTest.test_locked_nocache` | 152–159→1–168 | retain |
| 13 | `tests/test_method.py::CachedMethodTest.test_lru` | 72–82→1–168 | retain |
| 14 | `tests/test_method.py::CachedMethodTest.test_nocache` | 104–111→1–168 | retain |
| 15 | `tests/test_method.py::CachedMethodTest.test_nospace` | 95–102→1–168 | retain |
| 16 | `tests/test_method.py::CachedMethodTest.test_typed_dict` | 61–70→1–168 | retain |
| 17 | `tests/test_method.py::CachedMethodTest.test_typed_lru` | 84–93→1–168 | retain |
| 18 | `tests/test_method.py::CachedMethodTest.test_weakref` | 113–141→1–168 | retain |

The first edge is `module` to `tests/test_wrapper.py::<module>`.

- Hop 2 · import 3→1–22 `cachetools/__init__.py::<module>`
- Hop 3 · import 4→1–88 `cachetools/decorators.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 19 | `tests/test_wrapper.py::CacheWrapperTest.test_zero_size_cache_decorator` | 108–116→1–157 | remove |
| 20 | `tests/test_wrapper.py::DecoratorTestMixin.test_decorator` | 19–45→1–157 | remove |
| 21 | `tests/test_wrapper.py::DecoratorTestMixin.test_decorator_typed` | 47–77→1–157 | retain |
| 22 | `tests/test_wrapper.py::NoneWrapperTest.test_decorator` | 151–157→1–157 | remove |

## backoff_giveup

The sibling row change is isolated only when the independent predicate route closes on both sides. Local classes, other patch targets and the event-loop fixture block five callers.

The first edge is `module` to `tests/test_backoff.py::<module>`.

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 21 | `tests/test_backoff.py::test_on_predicate` | 17–29→1–817 / 17–29→1–822 | remove |
| 22 | `tests/test_backoff.py::test_on_predicate_constant_iterable` | 601–627→1–817 / 606–632→1–822 | remove |
| 23 | `tests/test_backoff.py::test_on_predicate_giveup` | 358–386→1–817 / 363–391→1–822 | remove |
| 24 | `tests/test_backoff.py::test_on_predicate_in_thread` | 570–598→1–817 / 575–603→1–822 | remove |
| 25 | `tests/test_backoff.py::test_on_predicate_iterable_handlers` | 389–425→1–817 / 394–430→1–822 | retain |
| 26 | `tests/test_backoff.py::test_on_predicate_max_time` | 47–77→1–817 / 47–77→1–822 | retain |
| 27 | `tests/test_backoff.py::test_on_predicate_max_tries` | 32–44→1–817 / 32–44→1–822 | remove |
| 28 | `tests/test_backoff.py::test_on_predicate_success` | 315–355→1–817 / 320–360→1–822 | remove |
| 29 | `tests/test_backoff.py::test_on_predicate_success_0_arg_jitter` | 478–522→1–817 / 483–527→1–822 | retain |

The first edge is `module` to `tests/test_backoff_async.py::<module>`.

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 32 | `tests/test_backoff_async.py::test_on_exception_coro_cancelling` | 594–615→1–664 / 599–620→1–669 | retain |
| 41 | `tests/test_backoff_async.py::test_on_predicate` | 15–28→1–664 / 15–28→1–669 | remove |
| 42 | `tests/test_backoff_async.py::test_on_predicate_constant_iterable` | 419–446→1–664 / 424–451→1–669 | remove |
| 43 | `tests/test_backoff_async.py::test_on_predicate_giveup` | 355–384→1–664 / 360–389→1–669 | remove |
| 44 | `tests/test_backoff_async.py::test_on_predicate_iterable_handlers` | 387–416→1–664 / 392–421→1–669 | remove |
| 45 | `tests/test_backoff_async.py::test_on_predicate_max_tries` | 31–44→1–664 / 31–44→1–669 | remove |
| 46 | `tests/test_backoff_async.py::test_on_predicate_on_regular_function_without_event_loop` | 618–639→1–664 / 623–644→1–669 | remove |
| 47 | `tests/test_backoff_async.py::test_on_predicate_success` | 312–352→1–664 / 317–357→1–669 | remove |
| 48 | `tests/test_backoff_async.py::test_on_predicate_success_0_arg_jitter` | 500–544→1–664 / 505–549→1–669 | retain |

## backoff_limits

More than two source modules change. Package version, warning logic and import order change eagerly.

The first edge is `module` to `tests/test_jitter.py::<module>`.

- Hop 2 · import 2→1–40 / 2→1–32 `backoff/__init__.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 51 | `tests/test_jitter.py::test_full_jitter` | 5–10→1–10 | retain |

The first edge is `module` to `tests/test_wait_gen.py::<module>`.

- Hop 2 · import 2→1–40 / 2→1–32 `backoff/__init__.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 52 | `tests/test_wait_gen.py::test_constant` | 50–53→1–53 | retain |
| 53 | `tests/test_wait_gen.py::test_expo` | 5–8→1–53 | retain |
| 54 | `tests/test_wait_gen.py::test_expo_base3` | 11–14→1–53 | retain |
| 55 | `tests/test_wait_gen.py::test_expo_base3_factor5` | 23–26→1–53 | retain |
| 56 | `tests/test_wait_gen.py::test_expo_factor3` | 17–20→1–53 | retain |
| 57 | `tests/test_wait_gen.py::test_expo_max_value` | 29–33→1–53 | retain |
| 58 | `tests/test_wait_gen.py::test_fibo` | 36–40→1–53 | retain |
| 59 | `tests/test_wait_gen.py::test_fibo_max_value` | 43–47→1–53 | retain |

## humanize_private

Runtime bindings change in four modules. The date helper has a resolved call in each revision. Keep that observation separate from annotation evaluation.

The first edge is `call` to `src/humanize/i18n.py::activate`.

- Hop 2 · module 57–92→1–205 `src/humanize/i18n.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 3 | `tests/test_i18n.py::test_i18n` | 27→57–92 | retain |
| 4 | `tests/test_i18n.py::test_intword_plurals` | 102→57–92 | retain |
| 5 | `tests/test_i18n.py::test_langauge_codes` | 125→57–92 | retain |
| 6 | `tests/test_i18n.py::test_ordinal_genders` | 150→57–92 | retain |

The first edge is `module` to `tests/test_number.py::<module>`.

- Hop 2 · import 11→1–573 / 11→1–577 `src/humanize/number.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 7 | `tests/test_number.py::test_apnumber` | 136–156→1–302 | retain |
| 8 | `tests/test_number.py::test_clamp` | 216–233→1–302 | retain |
| 9 | `tests/test_number.py::test_fractional` | 159–182→1–302 | retain |
| 11 | `tests/test_number.py::test_intword` | 91–133→1–302 | retain |
| 12 | `tests/test_number.py::test_intword_powers` | 86–88→1–302 | retain |
| 14 | `tests/test_number.py::test_ordinal` | 14–38→1–302 | retain |

The first edge is `call` to `src/humanize/time.py::_date_and_delta`.

- Hop 2 · module 65–87→1–615 / 67–87→1–615 `src/humanize/time.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 16 | `tests/test_time.py::test_date_and_delta` | 70→65–87, 73→65–87 / 70→67–87, 73→67–87 | repair |

The first edge is `module` to `tests/test_time.py::<module>`.

- Hop 2 · import 12→1–615 `src/humanize/time.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 17 | `tests/test_time.py::test_naturaldate` | 238–279→1–716 | retain |
| 18 | `tests/test_time.py::test_naturalday` | 218–235→1–716 | retain |
| 20 | `tests/test_time.py::test_naturaldelta_minimum_unit_default` | 282–301→1–716 | retain |
| 21 | `tests/test_time.py::test_naturaldelta_minimum_unit_explicit` | 304–347→1–716 | retain |
| 22 | `tests/test_time.py::test_naturaldelta_nomonths` | 79–89→1–716 | retain |
| 24 | `tests/test_time.py::test_naturaltime_minimum_unit_default` | 350–370→1–716 | retain |
| 25 | `tests/test_time.py::test_naturaltime_minimum_unit_explicit` | 373–416→1–716 | retain |
| 29 | `tests/test_time.py::test_precisedelta_bogus_call` | 700–707→1–716 | retain |
| 30 | `tests/test_time.py::test_precisedelta_custom_format` | 570–618→1–716 | retain |
| 33 | `tests/test_time.py::test_precisedelta_suppress_units` | 621–697→1–716 | retain |
| 34 | `tests/test_time.py::test_time_unit` | 710–716→1–716 | retain |

The first edge is `module` to `tests/test_filesize.py::<module>`.

- Hop 2 · import 8→1–49 `src/humanize/__init__.py::<module>`
- Hop 3 · import 6→1–205 `src/humanize/i18n.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 35 | `tests/test_filesize.py::test_naturalsize` | 11–87→1–87 | retain |

The first edge is `module` to `tests/test_i18n.py::<module>`.

- Hop 2 · import 11→1–49 `src/humanize/__init__.py::<module>`
- Hop 3 · import 6→1–205 `src/humanize/i18n.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 36 | `tests/test_i18n.py::TestActivate.test_default_locale_path_null__spec__` | 182–190→1–232 | retain |
| 37 | `tests/test_i18n.py::TestActivate.test_default_locale_path_undefined__spec__` | 192–200→1–232 | retain |
| 40 | `tests/test_i18n.py::test_default_locale_path_defined__spec__` | 159–161→1–232 | retain |
| 41 | `tests/test_i18n.py::test_default_locale_path_none__spec__` | 164–167→1–232 | retain |
| 42 | `tests/test_i18n.py::test_default_locale_path_undefined__file__` | 170–173→1–232 | retain |

The first edge is `module` to `tests/test_i18n.py::<module>`.

- Hop 2 · import 11→1–49 `src/humanize/__init__.py::<module>`
- Hop 3 · import 18–24→1–615 `src/humanize/time.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 38 | `tests/test_i18n.py::TestActivate.test_en_locale` | 202–213→1–232 | retain |
| 39 | `tests/test_i18n.py::TestActivate.test_none_locale` | 215–232→1–232 | retain |

The first edge is `module` to `tests/test_lists.py::<module>`.

- Hop 2 · import 5→1–49 `src/humanize/__init__.py::<module>`
- Hop 3 · import 6→1–205 `src/humanize/i18n.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 43 | `tests/test_lists.py::test_natural_list` | 8–23→1–23 | retain |

## tomli_io

Runtime typing import changes accompany the postponed annotation in the writer. Package import also exposes both entry points.

The first edge is `module` to `tests/test_for_profiler.py::<module>`.

- Hop 2 · import 14→1–4 `src/tomli_w/__init__.py::<module>`
- Hop 3 · import 4→1–199 `src/tomli_w/_writer.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 1 | `tests/test_for_profiler.py::test_for_profiler` | 21–28→1–28 | retain |

The first edge is `module` to `tests/test_invalid.py::<module>`.

- Hop 2 · import 5→1–4 `src/tomli_w/__init__.py::<module>`
- Hop 3 · import 4→1–199 `src/tomli_w/_writer.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 2 | `tests/test_invalid.py::test_invalid_time` | 13–16→1–16 | retain |
| 3 | `tests/test_invalid.py::test_invalid_type_nested` | 8–10→1–16 | retain |

The first edge is `module` to `tests/test_style.py::<module>`.

- Hop 2 · import 3→1–4 `src/tomli_w/__init__.py::<module>`
- Hop 3 · import 4→1–199 `src/tomli_w/_writer.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 4 | `tests/test_style.py::test_array_of_long_tables` | 125–143→1–274 | retain |
| 5 | `tests/test_style.py::test_array_of_short_tables` | 146–158→1–274 | retain |
| 6 | `tests/test_style.py::test_array_of_tables_containing_lists` | 96–122→1–274 | retain |
| 7 | `tests/test_style.py::test_dont_write_redundant_tables` | 28–31→1–274 | retain |
| 8 | `tests/test_style.py::test_empty_doc` | 24–25→1–274 | retain |
| 9 | `tests/test_style.py::test_example_issue_12` | 161–190→1–274 | retain |
| 10 | `tests/test_style.py::test_multiline` | 34–45→1–274 | retain |
| 11 | `tests/test_style.py::test_multiline_in_aot` | 256–274→1–274 | retain |
| 12 | `tests/test_style.py::test_nested_keys` | 76–93→1–274 | retain |
| 13 | `tests/test_style.py::test_newline_before_table` | 6–21→1–274 | retain |
| 14 | `tests/test_style.py::test_non_trivial_nesting` | 205–253→1–274 | retain |
| 15 | `tests/test_style.py::test_only_tables` | 48–55→1–274 | retain |
| 16 | `tests/test_style.py::test_table_with_empty_array` | 193–202→1–274 | retain |
| 17 | `tests/test_style.py::test_tricky_keys` | 58–73→1–274 | retain |

The first edge is `module` to `tests/test_types.py::<module>`.

- Hop 2 · import 3→1–4 `src/tomli_w/__init__.py::<module>`
- Hop 3 · import 4→1–199 `src/tomli_w/_writer.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 18 | `tests/test_types.py::test_decimal` | 6–23→1–40 | retain |
| 19 | `tests/test_types.py::test_tuple` | 26–40→1–40 | retain |

The first edge is `module` to `tests/test_valid.py::<module>`.

- Hop 2 · import 9→1–4 `src/tomli_w/__init__.py::<module>`
- Hop 3 · import 4→1–199 `src/tomli_w/_writer.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 20 | `tests/test_valid.py::test_obj_to_str_mapping` | 48–56→1–56 | retain |
| 21 | `tests/test_valid.py::test_valid` | 19–31→1–56 | retain |

The first edge is `module` to `tests/test_write_file.py::<module>`.

- Hop 2 · import 1→1–4 `src/tomli_w/__init__.py::<module>`
- Hop 3 · import 4→1–199 `src/tomli_w/_writer.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 22 | `tests/test_write_file.py::test_dump` | 4–9→1–9 | retain |

## tomli_load

The parser changes the imported typing binding. Error exports, loads and binary load use different paths through that package.

The first edge is `module` to `tests/test_data.py::<module>`.

- Hop 2 · import 9→1–9 `tests/__init__.py::<module>`
- Hop 3 · import 9→1–11 `src/tomli/__init__.py::<module>`
- Hop 4 · import 8→1–691 `src/tomli/_parser.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 1 | `tests/test_data.py::TestData.test_invalid` | 37–47→1–64 | retain |
| 2 | `tests/test_data.py::TestData.test_valid` | 49–64→1–64 | retain |

The first edge is `module` to `tests/test_error.py::<module>`.

- Hop 2 · import 7→1–9 `tests/__init__.py::<module>`
- Hop 3 · import 9→1–11 `src/tomli/__init__.py::<module>`
- Hop 4 · import 8→1–691 `src/tomli/_parser.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 3 | `tests/test_error.py::TestError.test_invalid_char_quotes` | 37–40→1–57 | retain |
| 4 | `tests/test_error.py::TestError.test_invalid_parse_float` | 45–57→1–57 | retain |
| 5 | `tests/test_error.py::TestError.test_line_and_col` | 11–30→1–57 | retain |
| 6 | `tests/test_error.py::TestError.test_missing_value` | 32–35→1–57 | retain |
| 7 | `tests/test_error.py::TestError.test_module_name` | 42–43→1–57 | retain |

The first edge is `module` to `tests/test_misc.py::<module>`.

- Hop 2 · import 12→1–9 `tests/__init__.py::<module>`
- Hop 3 · import 9→1–11 `src/tomli/__init__.py::<module>`
- Hop 4 · import 8→1–691 `src/tomli/_parser.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 8 | `tests/test_misc.py::TestMiscellaneous.test_deepcopy` | 65–91→1–101 | retain |
| 9 | `tests/test_misc.py::TestMiscellaneous.test_incorrect_load` | 27–35→1–101 | retain |
| 10 | `tests/test_misc.py::TestMiscellaneous.test_inline_array_recursion_limit` | 93–96→1–101 | retain |
| 11 | `tests/test_misc.py::TestMiscellaneous.test_inline_table_recursion_limit` | 98–101→1–101 | retain |
| 12 | `tests/test_misc.py::TestMiscellaneous.test_load` | 16–25→1–101 | retain |
| 13 | `tests/test_misc.py::TestMiscellaneous.test_parse_float` | 37–63→1–101 | retain |

## tomli_mapping

The empty input bypasses a branch inside the generator. Definition headers also change and the caller still enters a changed definition.

The first edge is `module` to `tests/test_style.py::<module>`.

- Hop 2 · import 3→1–4 `src/tomli_w/__init__.py::<module>`
- Hop 3 · import 4→1–199 / 4→1–201 `src/tomli_w/_writer.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 8 | `tests/test_style.py::test_empty_doc` | 24–25→1–274 | retain |

## aioretry_policy

An awaitable class and helper declarations accompany changes to the test and production typing aliases.

The first edge is `module` to `test/test_aioretry.py::<module>`.

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 8 | `test/test_aioretry.py::test_error_usage` | 159–169→1–250 / 198–208→1–289 | retain |
| 9 | `test/test_aioretry.py::test_success` | 25–32→1–250 / 64–71→1–289 | retain |
| 10 | `test/test_aioretry.py::test_success_instance_normal_rp` | 35–45→1–250 / 74–84→1–289 | retain |
| 11 | `test/test_aioretry.py::test_success_instance_str_rp` | 68–81→1–250 / 107–120→1–289 | retain |

## termcolor_rgb

Module setup changes environment variables and new RGB cases register. The registration proof encounters a runtime import or namespace mutation.

The first edge is `module` to `tests/test_termcolor.py::<module>`.

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 3 | `tests/test_termcolor.py::test_environment_variables` | 212–259→1–277 / 216–263→1–281 | retain |

## dagflow_jitter

A new random import and dataclass field affect setup. The workflow factory is registered eagerly and the test module also changes.

The first edge is `module` to `tests/test_graph.py::<module>`.

- Hop 2 · import 3→1–53 `src/dagflow/__init__.py::<module>`
- Hop 3 · import 21→1–151 / 21→1–166 `src/dagflow/task.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 41 | `tests/test_graph.py::test_ancestors_and_descendants` | 36–39→1–83 | retain |
| 42 | `tests/test_graph.py::test_cycle_is_reported_with_its_path` | 58–62→1–83 | retain |
| 43 | `tests/test_graph.py::test_edge_to_unknown_node_is_rejected` | 53–55→1–83 | retain |
| 44 | `tests/test_graph.py::test_empty_graph` | 71–74→1–83 | retain |
| 45 | `tests/test_graph.py::test_exports` | 77–83→1–83 | retain |
| 46 | `tests/test_graph.py::test_layers_group_parallel_nodes` | 20–21→1–83 | retain |
| 47 | `tests/test_graph.py::test_layers_use_longest_path` | 24–26→1–83 | retain |
| 48 | `tests/test_graph.py::test_roots_leaves_and_neighbours` | 29–33→1–83 | retain |
| 49 | `tests/test_graph.py::test_self_loop_is_a_cycle` | 65–68→1–83 | retain |
| 50 | `tests/test_graph.py::test_subgraph_keeps_only_required_nodes` | 42–45→1–83 | retain |
| 51 | `tests/test_graph.py::test_subgraph_rejects_unknown_target` | 48–50→1–83 | retain |
| 52 | `tests/test_graph.py::test_topological_order_is_deterministic` | 16–17→1–83 | retain |

The first edge is `call` to `src/dagflow/cli.py::main`.

- Hop 2 · module 200–207→1–211 `src/dagflow/cli.py::<module>`
- Hop 3 · import 14→1–53 `src/dagflow/__init__.py::<module>`
- Hop 4 · import 21→1–151 / 21→1–166 `src/dagflow/task.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 53 | `tests/test_cli.py::test_errors_exit_with_code_2` | 109→200–207 | retain |

The first edge is `call` to `src/dagflow/cli.py::parse_param`.

- Hop 2 · module 56–64→1–211 `src/dagflow/cli.py::<module>`
- Hop 3 · import 14→1–53 `src/dagflow/__init__.py::<module>`
- Hop 4 · import 21→1–151 / 21→1–166 `src/dagflow/task.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 57 | `tests/test_cli.py::test_parse_param` | 52→56–64 | retain |
| 58 | `tests/test_cli.py::test_parse_param_rejects_garbage` | 58→56–64 | retain |

The first edge is `call` to `src/dagflow/cli.py::split_spec`.

- Hop 2 · module 22–31→1–211 `src/dagflow/cli.py::<module>`
- Hop 3 · import 14→1–53 `src/dagflow/__init__.py::<module>`
- Hop 4 · import 21→1–151 / 21→1–166 `src/dagflow/task.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 62 | `tests/test_cli.py::test_split_spec` | 72→22–31 | retain |

## db_reason

A new metrics module, new imports and an eager default recorder change the initialized package before any retry.

The first edge is `module` to `tests/test_dsn.py::<module>`.

- Hop 2 · import 7→1–13 `db_retry/__init__.py::<module>`
- Hop 3 · import 3→1–64 / 3→1–68 `db_retry/retry.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 18 | `tests/test_dsn.py::test_build_db_dsn` | 11–21→1–76 | retain |
| 19 | `tests/test_dsn.py::test_is_dsn_multihost` | 66–71→1–76 | retain |
| 20 | `tests/test_dsn.py::test_is_dsn_multihost_agrees_with_connection_plan` | 51–63→1–76 | retain |
| 21 | `tests/test_dsn.py::test_is_dsn_multihost_rejects_what_the_connection_factory_rejects` | 74–76→1–76 | retain |
| 22 | `tests/test_dsn.py::test_use_replica_overrides_a_target_session_attrs_already_in_the_dsn` | 24–48→1–76 | retain |

The first edge is `module` to `tests/test_transaction.py::<module>`.

- Hop 2 · import 11→1–13 `db_retry/__init__.py::<module>`
- Hop 3 · import 3→1–64 / 3→1–68 `db_retry/retry.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 23 | `tests/test_transaction.py::test_a_recovered_transaction_keeps_its_isolation_level` | 87–95→1–158 | retain |
| 24 | `tests/test_transaction.py::test_entering_a_session_with_only_mapper_binds` | 108–112→1–158 | retain |
| 25 | `tests/test_transaction.py::test_entering_after_autobegin_keeps_the_isolation_level` | 98–105→1–158 | retain |
| 26 | `tests/test_transaction.py::test_entering_joins_a_live_transaction` | 80–84→1–158 | retain |
| 27 | `tests/test_transaction.py::test_entering_recovers_an_invalidated_second_bind` | 126–158→1–158 | retain |
| 28 | `tests/test_transaction.py::test_entering_rolls_back_a_transaction_whose_connection_was_lost` | 71–77→1–158 | retain |
| 29 | `tests/test_transaction.py::test_entering_rolls_back_a_transaction_whose_flush_lost_the_connection` | 115–123→1–158 | retain |
| 30 | `tests/test_transaction.py::test_transaction_serializable_with_commit` | 42–46→1–158 | retain |
| 31 | `tests/test_transaction.py::test_transaction_with_commit` | 35–39→1–158 | retain |
| 32 | `tests/test_transaction.py::test_transaction_with_exception` | 62–68→1–158 | retain |
| 33 | `tests/test_transaction.py::test_transaction_with_rollback` | 49–53→1–158 | retain |
| 34 | `tests/test_transaction.py::test_transaction_without_commit` | 56–59→1–158 | retain |

## maps_quota

A new endpoint and imports alter file inventory. Import registers an API method on the exported client.

The first edge is `call` to `googlemaps/client.py::sign_hmac`.

- Hop 2 · module 451–466→1–514 / 475–490→1–538 `googlemaps/client.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 8 | `tests/test_client.py::ClientTest.test_hmac` | 126→451–466 / 126→475–490 | retain |

The first edge is `call` to `googlemaps/client.py::urlencode_params`.

- Hop 2 · module 469–489→1–514 / 493–513→1–538 `googlemaps/client.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 26 | `tests/test_client.py::ClientTest.test_urlencode` | 46→469–489 / 46→493–513 | retain |

The first edge is `module` to `tests/test_convert.py::<module>`.

- Hop 2 · import 24→1–24 `googlemaps/__init__.py::<module>`
- Hop 3 · import 20→1–514 / 20→1–538 `googlemaps/client.py::<module>`

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 27 | `tests/test_convert.py::ConvertTest.test_as_list` | 69–79→1–181 | retain |
| 28 | `tests/test_convert.py::ConvertTest.test_bounds` | 106–113→1–181 | retain |
| 29 | `tests/test_convert.py::ConvertTest.test_components` | 87–104→1–181 | retain |
| 30 | `tests/test_convert.py::ConvertTest.test_join_list` | 60–67→1–181 | retain |
| 31 | `tests/test_convert.py::ConvertTest.test_latlng` | 28–42→1–181 | retain |
| 32 | `tests/test_convert.py::ConvertTest.test_location_list` | 44–58→1–181 | retain |
| 33 | `tests/test_convert.py::ConvertTest.test_polyline_decode` | 123–156→1–181 | retain |
| 34 | `tests/test_convert.py::ConvertTest.test_polyline_round_trip` | 158–166→1–181 | retain |
| 35 | `tests/test_convert.py::ConvertTest.test_size` | 115–121→1–181 | retain |
| 36 | `tests/test_convert.py::ConvertTest.test_time` | 81–85→1–181 | retain |
| 37 | `tests/test_convert.py::test_format_float` | 169–181→1–181 | retain |

## toolops_retry

Test imports and registration change. Autouse setup resets shared state and can reach other dependencies.

The first edge is `module` to `tests/test_backends.py::<module>`.

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 13 | `tests/test_backends.py::test_cache_entry_serialization` | 259–274→1–601 / 261–276→1–699 | retain |
| 21 | `tests/test_backends.py::test_semantic_cache_edge_cases` | 475–501→1–601 / 477–503→1–699 | retain |

## rtry_context

The package binds new names and constructs a proxy class. Changes to the test-package imports prevent a sibling-only registration proof.

The first edge is `module` to `tests/test_retry.py::<module>`.

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 2 | `tests/test_retry.py::TestRetry.test_custom_logger_without_errors` | 227–233→1–400 / 228–234→1–401 | retain |
| 3 | `tests/test_retry.py::TestRetry.test_default_delay` | 60–65→1–400 / 60–65→1–401 | retain |
| 4 | `tests/test_retry.py::TestRetry.test_delay_with_custom_backoff` | 107–120→1–400 / 107–120→1–401 | retain |
| 5 | `tests/test_retry.py::TestRetry.test_delay_with_error_after_start` | 74–80→1–400 / 74–80→1–401 | retain |
| 6 | `tests/test_retry.py::TestRetry.test_delay_with_error_before_end` | 82–92→1–400 / 82–92→1–401 | retain |
| 7 | `tests/test_retry.py::TestRetry.test_delay_with_errors` | 94–105→1–400 / 94–105→1–401 | retain |
| 9 | `tests/test_retry.py::TestRetry.test_forwards_args_and_result` | 20–24→1–400 / 20–24→1–401 | retain |
| 10 | `tests/test_retry.py::TestRetry.test_logger_with_error_after_start` | 235–242→1–400 / 236–243→1–401 | retain |
| 11 | `tests/test_retry.py::TestRetry.test_logger_with_error_before_end` | 244–256→1–400 / 245–257→1–401 | retain |
| 12 | `tests/test_retry.py::TestRetry.test_logger_with_errors` | 258–271→1–400 / 259–272→1–401 | retain |
| 13 | `tests/test_retry.py::TestRetry.test_logger_with_until_true` | 301–315→1–400 / 302–316→1–401 | retain |
| 14 | `tests/test_retry.py::TestRetry.test_logger_with_until_true_after_start` | 275–284→1–400 / 276–285→1–401 | retain |
| 15 | `tests/test_retry.py::TestRetry.test_logger_with_until_true_before_end` | 286–299→1–400 / 287–300→1–401 | retain |
| 16 | `tests/test_retry.py::TestRetry.test_multiple_attempts_with_error_after_start` | 42–45→1–400 / 42–45→1–401 | retain |
| 17 | `tests/test_retry.py::TestRetry.test_multiple_attempts_with_error_before_end` | 47–50→1–400 / 47–50→1–401 | retain |
| 18 | `tests/test_retry.py::TestRetry.test_multiple_attempts_with_errors` | 52–56→1–400 / 52–56→1–401 | retain |
| 19 | `tests/test_retry.py::TestRetry.test_multiple_attempts_without_errors` | 37–40→1–400 / 37–40→1–401 | retain |
| 20 | `tests/test_retry.py::TestRetry.test_negative_timeout` | 319–321→1–400 / 320–322→1–401 | retain |
| 21 | `tests/test_retry.py::TestRetry.test_no_args` | 10–12→1–400 / 10–12→1–401 | retain |
| 22 | `tests/test_retry.py::TestRetry.test_no_delay_without_errors` | 67–72→1–400 / 67–72→1–401 | retain |
| 23 | `tests/test_retry.py::TestRetry.test_single_attempt` | 32–35→1–400 / 32–35→1–401 | retain |
| 24 | `tests/test_retry.py::TestRetry.test_swallow_builtin_exception` | 130–133→1–400 / 130–133→1–401 | retain |
| 25 | `tests/test_retry.py::TestRetry.test_swallow_list_exceptions` | 162–165→1–400 / 163–166→1–401 | retain |
| 26 | `tests/test_retry.py::TestRetry.test_swallow_multiple_exceptions` | 152–160→1–400 / 153–161→1–401 | retain |
| 27 | `tests/test_retry.py::TestRetry.test_swallow_no_exceptions` | 124–128→1–400 / 124–128→1–401 | retain |
| 28 | `tests/test_retry.py::TestRetry.test_swallow_single_exception` | 142–150→1–400 / 143–151→1–401 | retain |
| 36 | `tests/test_retry.py::TestRetry.test_until_with_error_after_start` | 180–193→1–400 / 181–194→1–401 | retain |
| 37 | `tests/test_retry.py::TestRetry.test_until_with_error_before_end` | 195–209→1–400 / 196–210→1–401 | retain |
| 38 | `tests/test_retry.py::TestRetry.test_until_with_errors` | 211–223→1–400 / 212–224→1–401 | retain |
| 39 | `tests/test_retry.py::TestRetry.test_until_without_errors` | 169–178→1–400 / 170–179→1–401 | retain |
| 40 | `tests/test_retry.py::TestRetry.test_wraps` | 14–18→1–400 / 14–18→1–401 | retain |
| 41 | `tests/test_retry.py::TestRetry.test_zero_attempts` | 28–30→1–400 / 28–30→1–401 | retain |

The first edge is `module` to `tests/test_timeout.py::<module>`.

| Rank | Stable ID | First edge sites | Decision |
| ---: | --- | --- | --- |
| 61 | `tests/test_timeout.py::TestTimeout.test_wraps` | 11–16→1–253 / 11–16→1–302 | retain |

# Development panel · exact decisions

Primary draft on unchanged definitions. Orders are grouped only when every ID and rank agrees. All selections in this table are classified. U is the number of uncertain definitions left unselected. The four inherited orders differ on one project. The successor changes only Spewe. [Interpretation and conditions](README.md) · [Receipt](receipt.json)

## Per project, uncapped

| Case | Project | Unchanged | Relay TP / FP / FN / TN | 111 TP / FP / FN / TN | U | 111 precision | Recall | F1 | Reduction |
| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| [relay_008](../relay-fresh-v1/screen/relay_008.json) | pudo/typecast | 16 | 1 / 13 / 0 / 2 | 1 / 13 / 0 / 2 | 0 | 7.14% | 100.00% | 13.33% | 12.50% |
| [relay_011](../relay-fresh-v1/screen/relay_011.json) | iamseth/saltstack-vulcan | 7 | 1 / 0 / 0 / 6 | 1 / 0 / 0 / 6 | 0 | 100.00% | 100.00% | 100.00% | 85.71% |
| [relay_023](../relay-fresh-v1/screen/relay_023.json) | commoncrawl/cc-pyspark | 12 | 8 / 2 / 0 / 0 | 8 / 2 / 0 / 0 | 2 | 80.00% | 100.00% | 88.89% | 16.67% |
| [relay_040](../relay-fresh-v1/screen/relay_040.json) | pudo/prefixdate | 7 | 1 / 4 / 0 / 2 | 1 / 4 / 0 / 2 | 0 | 20.00% | 100.00% | 33.33% | 28.57% |
| [relay_050](../relay-fresh-v1/screen/relay_050.json) | hippiiee/osgint | 10 | 1 / 6 / 0 / 3 | 1 / 6 / 0 / 3 | 0 | 14.29% | 100.00% | 25.00% | 30.00% |
| [relay_054](../relay-fresh-v1/screen/relay_054.json) | CamDavidsonPilon/tdigest | 12 | 5 / 3 / 0 / 4 | 5 / 3 / 0 / 4 | 0 | 62.50% | 100.00% | 76.92% | 33.33% |
| [relay_061](../relay-fresh-v1/screen/relay_061.json) | mmerickel/pyramid_services | 15 | 0 / 0 / 9 / 6 | 0 / 0 / 9 / 6 | 0 | — | 0.00% | — | 100.00% |
| [relay_063](../relay-fresh-v1/screen/relay_063.json) | josuebrunel/spewe | 15 | 0 / 4 / 10 / 0 | 10 / 4 / 0 / 0 | 1 | 71.43% | 100.00% | 83.33% | 6.67% |
| [relay_067](../relay-fresh-v1/screen/relay_067.json) | piotrmaslanka/falcon-ratelimit | 2 | 0 / 0 / 1 / 1 | 0 / 0 / 1 / 1 | 0 | — | 0.00% | — | 100.00% |
| [relay_101](../relay-fresh-v1/screen/relay_101.json) | sheppard/offline-website-logger | 11 | 0 / 0 / 9 / 2 | 0 / 0 / 9 / 2 | 0 | — | 0.00% | — | 100.00% |
| [relay_105](../relay-fresh-v1/screen/relay_105.json) | PostHog/drf-exceptions-hog | 14 | 2 / 6 / 0 / 6 | 2 / 6 / 0 / 6 | 0 | 25.00% | 100.00% | 40.00% | 42.86% |
| [relay_110](../relay-fresh-v1/screen/relay_110.json) | bohea/sanic-limiter | 11 | 8 / 2 / 1 / 0 | 8 / 2 / 1 / 0 | 0 | 80.00% | 88.89% | 84.21% | 9.09% |
| [relay_177](../relay-fresh-v1/screen/relay_177.json) | best-doctor/flake8-class-attributes-order | 12 | 0 / 0 / 7 / 5 | 0 / 0 / 7 / 5 | 0 | — | 0.00% | — | 100.00% |
| [relay_178](../relay-fresh-v1/screen/relay_178.json) | aljp/drf_model_pusher | 18 | 3 / 1 / 0 / 14 | 3 / 1 / 0 / 14 | 0 | 75.00% | 100.00% | 85.71% | 77.78% |
| [relay_184](../relay-fresh-v1/screen/relay_184.json) | chrisseto/django-include | 10 | 4 / 6 / 0 / 0 | 4 / 6 / 0 / 0 | 0 | 40.00% | 100.00% | 57.14% | 0.00% |
| [relay_186](../relay-fresh-v1/screen/relay_186.json) | kiwicom/structlog-sentry | 18 | 0 / 0 / 4 / 14 | 0 / 0 / 4 / 14 | 0 | — | 0.00% | — | 100.00% |
| [relay_205](../relay-fresh-v1/screen/relay_205.json) | seung-lab/torchfields | 4 | 2 / 1 / 0 / 1 | 2 / 1 / 0 / 1 | 0 | 66.67% | 100.00% | 80.00% | 25.00% |
| [relay_221](../relay-fresh-v1/screen/relay_221.json) | ruotianluo/lmdbdict | 11 | 8 / 0 / 0 / 3 | 8 / 0 / 0 / 3 | 0 | 100.00% | 100.00% | 100.00% | 27.27% |
| [relay_256](../relay-fresh-v1/screen/relay_256.json) | amyangfei/GorMW | 16 | 1 / 0 / 0 / 15 | 1 / 0 / 0 / 15 | 0 | 100.00% | 100.00% | 100.00% | 93.75% |
| [relay_258](../relay-fresh-v1/screen/relay_258.json) | CleitonDeLima/django-login-required-middleware | 13 | 0 / 1 / 4 / 8 | 0 / 1 / 4 / 8 | 0 | 0.00% | 0.00% | 0.00% | 92.31% |

## Aggregate by per-change budget

Each cutoff applies independently to each change after population filtering. F1 and precision have no value when the relevant denominator is absent. Compass and disabled always agree with Relay on this panel. Zero uncertain and zero unclassified picks at every cutoff.

### Unchanged

| Budget | Engine | Selected | TP / FP / FN / TN | Precision | Recall | F1 | Reduction |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | shipped | 15 | 8 / 7 / 82 / 134 | 53.33% | 8.89% | 15.24% | 93.59% |
| 1 | relay | 15 | 8 / 7 / 82 / 134 | 53.33% | 8.89% | 15.24% | 93.59% |
| 1 | enabled | 15 | 8 / 7 / 82 / 134 | 53.33% | 8.89% | 15.24% | 93.59% |
| 3 | shipped | 39 | 20 / 19 / 70 / 122 | 51.28% | 22.22% | 31.01% | 83.33% |
| 3 | relay | 39 | 20 / 19 / 70 / 122 | 51.28% | 22.22% | 31.01% | 83.33% |
| 3 | enabled | 39 | 20 / 19 / 70 / 122 | 51.28% | 22.22% | 31.01% | 83.33% |
| 5 | shipped | 59 | 26 / 33 / 64 / 108 | 44.07% | 28.89% | 34.90% | 74.79% |
| 5 | relay | 59 | 26 / 33 / 64 / 108 | 44.07% | 28.89% | 34.90% | 74.79% |
| 5 | enabled | 60 | 27 / 33 / 63 / 108 | 45.00% | 30.00% | 36.00% | 74.36% |
| 10 | shipped | 89 | 44 / 45 / 46 / 96 | 49.44% | 48.89% | 49.16% | 61.97% |
| 10 | relay | 90 | 45 / 45 / 45 / 96 | 50.00% | 50.00% | 50.00% | 61.54% |
| 10 | enabled | 96 | 51 / 45 / 39 / 96 | 53.12% | 56.67% | 54.84% | 58.97% |
| all | shipped | 93 | 44 / 49 / 46 / 92 | 47.31% | 48.89% | 48.09% | 60.26% |
| all | relay | 94 | 45 / 49 / 45 / 92 | 47.87% | 50.00% | 48.91% | 59.83% |
| all | enabled | 104 | 55 / 49 / 35 / 92 | 52.88% | 61.11% | 56.70% | 55.56% |

### Whole

| Budget | Engine | Selected | TP / FP / FN / TN | Precision | Recall | F1 | Reduction |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | shipped | 16 | 12 / 4 / 84 / 137 | 75.00% | 12.50% | 21.43% | 93.33% |
| 1 | relay | 16 | 12 / 4 / 84 / 137 | 75.00% | 12.50% | 21.43% | 93.33% |
| 1 | enabled | 16 | 12 / 4 / 84 / 137 | 75.00% | 12.50% | 21.43% | 93.33% |
| 3 | shipped | 40 | 26 / 14 / 70 / 127 | 65.00% | 27.08% | 38.24% | 83.33% |
| 3 | relay | 40 | 26 / 14 / 70 / 127 | 65.00% | 27.08% | 38.24% | 83.33% |
| 3 | enabled | 40 | 26 / 14 / 70 / 127 | 65.00% | 27.08% | 38.24% | 83.33% |
| 5 | shipped | 60 | 31 / 29 / 65 / 112 | 51.67% | 32.29% | 39.74% | 75.00% |
| 5 | relay | 60 | 31 / 29 / 65 / 112 | 51.67% | 32.29% | 39.74% | 75.00% |
| 5 | enabled | 61 | 32 / 29 / 64 / 112 | 52.46% | 33.33% | 40.76% | 74.58% |
| 10 | shipped | 93 | 49 / 44 / 47 / 97 | 52.69% | 51.04% | 51.85% | 61.25% |
| 10 | relay | 94 | 50 / 44 / 46 / 97 | 53.19% | 52.08% | 52.63% | 60.83% |
| 10 | enabled | 100 | 56 / 44 / 40 / 97 | 56.00% | 58.33% | 57.14% | 58.33% |
| all | shipped | 99 | 50 / 49 / 46 / 92 | 50.51% | 52.08% | 51.28% | 58.75% |
| all | relay | 100 | 51 / 49 / 45 / 92 | 51.00% | 53.12% | 52.04% | 58.33% |
| all | enabled | 110 | 61 / 49 / 35 / 92 | 55.45% | 63.54% | 59.22% | 54.17% |

## Unchanged test IDs in review order

Take the first 1, 3, 5 or 10 IDs of each order for a capped view. Affected IDs below that cutoff join the listed uncapped misses. Each refusal gives the first obligation the new adapter could not establish. A missing WebTest import marker only explains why this adapter stopped. It says nothing about whether some other mechanism runs the change. For whole-head IDs, coordinates and source digests use the case lookup in the [reproduction guide](README.md#reproduction).

### relay_008 · pudo/typecast

**shipped / compass / relay / disabled / enabled**

1. `test/test_converters.py::ConvertersUnitTest.test_boolean` · unaffected
2. `test/test_converters.py::ConvertersUnitTest.test_cast_test` · affected
3. `test/test_converters.py::ConvertersUnitTest.test_date` · unaffected
4. `test/test_converters.py::ConvertersUnitTest.test_date_utils` · unaffected
5. `test/test_converters.py::ConvertersUnitTest.test_datetime` · unaffected
6. `test/test_converters.py::ConvertersUnitTest.test_decimal` · unaffected
7. `test/test_converters.py::ConvertersUnitTest.test_float` · unaffected
8. `test/test_converters.py::ConvertersUnitTest.test_formats_regex` · unaffected
9. `test/test_converters.py::ConvertersUnitTest.test_integer` · unaffected
10. `test/test_converters.py::ConvertersUnitTest.test_integer_null` · unaffected
11. `test/test_converters.py::ConvertersUnitTest.test_jts_spec` · unaffected
12. `test/test_converters.py::ConvertersUnitTest.test_none` · unaffected
13. `test/test_converters.py::ConvertersUnitTest.test_string` · unaffected
14. `test/test_converters.py::ConvertersUnitTest.test_utils` · unaffected

No affected misses.

Adapter refusals

- `test/test_converters.py::ConvertersUnitTest.test_configs` · unaffected · no WebTest import
- `test/test_converters.py::ConvertersUnitTest.test_converter` · unaffected · no WebTest import

### relay_011 · iamseth/saltstack-vulcan

**shipped / compass / relay / disabled / enabled**

1. `tests/test_config.py::TestConfig.test_newconfig` · affected

No affected misses.

Adapter refusals

- `tests/test_formula.py::TestFormula.test_create_from_dict` · unaffected · no WebTest import
- `tests/test_formula.py::TestFormula.test_is_icurrent_not_installed` · unaffected · no WebTest import
- `tests/test_formula.py::TestFormula.test_is_installed_not_installed` · unaffected · no WebTest import
- `tests/test_util.py::TestUtil.test_hashdir` · unaffected · no WebTest import
- `tests/test_util.py::TestUtil.test_hashdir_excludes` · unaffected · no WebTest import
- `tests/test_util.py::TestUtil.test_hashfile` · unaffected · no WebTest import

### relay_023 · commoncrawl/cc-pyspark

**shipped / compass / relay / disabled / enabled**

1. `test/test_sitemaps_from_robotstxt.py::test_50_sitemap_urls` · affected
2. `test/test_sitemaps_from_robotstxt.py::test_different_host_record` · affected
3. `test/test_sitemaps_from_robotstxt.py::test_robots_txt_invalid_punycode_url` · affected
4. `test/test_sitemaps_from_robotstxt.py::test_robots_txt_invalid_url_unparseable_netloc` · affected
5. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_encoding_latin1` · unaffected
6. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_encoding_mixed_bytes` · affected
7. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_malformed_url` · affected
8. `test/test_sitemaps_from_robotstxt.py::test_sitemap_url_invalid_malformed_url_multi` · affected
9. `test/test_sitemaps_from_robotstxt.py::test_well_formed_record` · affected
10. `test/test_sitemaps_from_robotstxt.py::test_wrong_encoding_utf16_record` · unaffected

No affected misses.

Adapter refusals

- `test/test_sitemaps_from_robotstxt.py::test_host_accumulation_multi` · uncertain · no WebTest import
- `test/test_sitemaps_from_robotstxt.py::test_host_accumulation_same_host` · uncertain · no WebTest import

### relay_040 · pudo/prefixdate

**shipped / compass / relay / disabled / enabled**

1. `tests/test_parse.py::test_normalize` · affected
2. `tests/test_parse.py::test_parse_parts` · unaffected
3. `tests/test_formats.py::test_parse_format` · unaffected
4. `tests/test_formats.py::test_parse_formats` · unaffected
5. `tests/test_formats.py::test_two_digit_year_base` · unaffected

No affected misses.

Adapter refusals

- `tests/test_formats.py::test_format_precision` · unaffected · no WebTest import
- `tests/test_formats.py::test_has_two_digit_year` · unaffected · no WebTest import

### relay_050 · hippiiee/osgint

**shipped / compass / relay / disabled / enabled**

1. `tests/test_osgint.py::OsgintTests.test_email_lookup_uses_encoded_query_parameters` · affected
2. `tests/test_osgint.py::OsgintTests.test_api_error_is_recorded_in_batch_output` · unaffected
3. `tests/test_osgint.py::OsgintTests.test_batch_profile_keeps_repository_count` · unaffected
4. `tests/test_osgint.py::OsgintTests.test_cli_inputs_are_mutually_exclusive` · unaffected
5. `tests/test_osgint.py::OsgintTests.test_full_scan_does_not_depend_on_global_args` · unaffected
6. `tests/test_osgint.py::OsgintTests.test_input_file_ignores_empty_lines_and_whitespace` · unaffected
7. `tests/test_osgint.py::OsgintTests.test_repository_lookup_uses_api_data` · unaffected

No affected misses.

Adapter refusals

- `tests/test_gpg.py::PublicKeyTests.test_key_id_ignores_packet_header_format_and_trailing_data` · unaffected · no WebTest import
- `tests/test_gpg.py::PublicKeyTests.test_malformed_armor_keeps_other_results` · unaffected · no WebTest import
- `tests/test_gpg.py::PublicKeyTests.test_rejects_truncated_and_unrecognized_packets` · unaffected · no WebTest import

### relay_054 · CamDavidsonPilon/tdigest

**shipped / compass / relay / disabled / enabled**

1. `tests/test_tdigest.py::TestStatisticalTests.test_ints` · affected
2. `tests/test_tdigest.py::TestStatisticalTests.test_uniform` · affected
3. `tests/test_tdigest.py::TestTDigest.test_add_centroid` · unaffected
4. `tests/test_tdigest.py::TestTDigest.test_add_centroid_if_key_already_present` · unaffected
5. `tests/test_tdigest.py::TestTDigest.test_adding_centroid_with_exisiting_key_does_not_break_synchronicity` · unaffected
6. `tests/test_tdigest.py::TestTDigest.test_compress` · affected
7. `tests/test_tdigest.py::TestTDigest.test_data_comes_in_sorted_does_not_blow_up` · affected
8. `tests/test_tdigest.py::TestTDigest.test_extreme_percentiles_return_min_and_max` · affected

No affected misses.

Adapter refusals

- `tests/test_tdigest.py::TestCentroid.test_update` · unaffected · no WebTest import
- `tests/test_tdigest.py::TestTDigest.test_compute_centroid_quantile` · unaffected · no WebTest import
- `tests/test_tdigest.py::TestTDigest.test_find_closest_centroids_works_with_positive_values` · unaffected · no WebTest import
- `tests/test_tdigest.py::TestTDigest.test_get_closest_centroids_works_with_negative_values` · unaffected · no WebTest import

### relay_061 · mmerickel/pyramid_services

**shipped / compass / relay / disabled / enabled**

No selections.

Missed affected definitions

- `tests/test_it.py::TestIntegration_register_service.test_context_sensitive`
- `tests/test_it.py::TestIntegration_register_service.test_iface`
- `tests/test_it.py::TestIntegration_register_service.test_name`
- `tests/test_it.py::TestIntegration_register_service_factory.test_context_does_not_affect_cache`
- `tests/test_it.py::TestIntegration_register_service_factory.test_context_sensitive`
- `tests/test_it.py::TestIntegration_register_service_factory.test_iface`
- `tests/test_it.py::TestIntegration_register_service_factory.test_iface_as_class`
- `tests/test_it.py::TestIntegration_register_service_factory.test_name`
- `tests/test_it.py::TestIntegration_register_service_factory.test_with_no_context`

Adapter refusals

- `tests/test_it.py::TestIntegration_find_service_factory.test_external_factory` · unaffected · unverified startup binding
- `tests/test_it.py::TestIntegration_find_service_factory.test_find_service_factory` · unaffected · unverified startup binding
- `tests/test_it.py::TestIntegration_find_service_factory.test_find_service_factory_fail` · unaffected · unverified startup binding
- `tests/test_it.py::TestIntegration_find_service_factory.test_find_service_factory_service` · unaffected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service.test_context_sensitive` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service.test_iface` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service.test_introspectable` · unaffected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service.test_name` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service_factory.test_context_does_not_affect_cache` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service_factory.test_context_sensitive` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service_factory.test_iface` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service_factory.test_iface_as_class` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service_factory.test_introspectable` · unaffected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service_factory.test_name` · affected · unverified startup binding
- `tests/test_it.py::TestIntegration_register_service_factory.test_with_no_context` · affected · unverified startup binding

### relay_063 · josuebrunel/spewe

**shipped / compass / relay / disabled**

1. `tests/test_app.py::test_response_redirect` · unaffected
2. `tests/test_template.py::test_condition` · unaffected
3. `tests/test_template.py::test_iteration` · unaffected
4. `tests/test_template.py::test_variables` · unaffected

Missed affected definitions

- `tests/test_app.py::test_404`
- `tests/test_app.py::test_app_absent_template`
- `tests/test_app.py::test_form_submission`
- `tests/test_app.py::test_form_submission_with_file`
- `tests/test_app.py::test_json_payload`
- `tests/test_app.py::test_none_response`
- `tests/test_app.py::test_response_as_str`
- `tests/test_app.py::test_response_default_headers`
- `tests/test_app.py::test_url_argument_parsing`
- `tests/test_app.py::test_url_qs_parsing`

**enabled**

1. `tests/test_app.py::test_response_redirect` · unaffected
2. `tests/test_template.py::test_condition` · unaffected
3. `tests/test_template.py::test_iteration` · unaffected
4. `tests/test_template.py::test_variables` · unaffected
5. `tests/test_app.py::test_404` · affected
6. `tests/test_app.py::test_app_absent_template` · affected
7. `tests/test_app.py::test_form_submission` · affected
8. `tests/test_app.py::test_form_submission_with_file` · affected
9. `tests/test_app.py::test_json_payload` · affected
10. `tests/test_app.py::test_none_response` · affected
11. `tests/test_app.py::test_response_as_str` · affected
12. `tests/test_app.py::test_response_default_headers` · affected
13. `tests/test_app.py::test_url_argument_parsing` · affected
14. `tests/test_app.py::test_url_qs_parsing` · affected

No affected misses.

Adapter refusals

- `tests/test_app.py::test_405_method_not_allowed` · uncertain · empty POST parsing unestablished

### relay_067 · piotrmaslanka/falcon-ratelimit

**shipped / compass / relay / disabled / enabled**

No selections.

Missed affected definitions

- `tests/test_ratelimit.py::TestRatelimit.test_limit_ok`

Adapter refusals

- `tests/test_ratelimit.py::TestRatelimit.test_get_rate_limit` · unaffected · no WebTest import
- `tests/test_ratelimit.py::TestRatelimit.test_limit_ok` · affected · no WebTest import

### relay_101 · sheppard/offline-website-logger

**shipped / compass / relay / disabled / enabled**

No selections.

Missed affected definitions

- `tests/test_owl.py::AnonymousTestCase.test_custom_action`
- `tests/test_owl.py::AnonymousTestCase.test_lag`
- `tests/test_owl.py::AnonymousTestCase.test_log_invalid_url`
- `tests/test_owl.py::AnonymousTestCase.test_log_model`
- `tests/test_owl.py::AnonymousTestCase.test_log_notexist`
- `tests/test_owl.py::AnonymousTestCase.test_referer`
- `tests/test_owl.py::AnonymousTestCase.test_server_view`
- `tests/test_owl.py::LoggedInTestCase.test_log`
- `tests/test_owl.py::LoggedInTestCase.test_session`

Adapter refusals

- `tests/test_owl.py::AnonymousTestCase.test_api_fetch` · unaffected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_custom_action` · affected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_lag` · affected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_log_invalid_url` · affected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_log_model` · affected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_log_notexist` · affected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_no_get` · unaffected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_referer` · affected · no WebTest import
- `tests/test_owl.py::AnonymousTestCase.test_server_view` · affected · no WebTest import
- `tests/test_owl.py::LoggedInTestCase.test_log` · affected · no WebTest import
- `tests/test_owl.py::LoggedInTestCase.test_session` · affected · no WebTest import

### relay_105 · PostHog/drf-exceptions-hog

**shipped**

1. `tests/test_handler.py::test_not_acceptable_exception` · unaffected
2. `tests/test_handler.py::test_not_found_exception` · unaffected
3. `tests/test_handler.py::test_permission_denied_exception` · unaffected
4. `tests/test_handler.py::test_protected_error` · unaffected
5. `tests/test_handler.py::test_python_exceptions` · affected
6. `tests/test_handler.py::test_throttled_exception` · unaffected
7. `tests/test_handler.py::test_unsupported_media_type_exception` · unaffected

Missed affected definitions

- `tests/test_api.py::TestAPI.test_unhandled_server_error`

**compass / relay / disabled / enabled**

1. `tests/test_handler.py::test_not_acceptable_exception` · unaffected
2. `tests/test_handler.py::test_not_found_exception` · unaffected
3. `tests/test_handler.py::test_permission_denied_exception` · unaffected
4. `tests/test_handler.py::test_protected_error` · unaffected
5. `tests/test_handler.py::test_python_exceptions` · affected
6. `tests/test_handler.py::test_throttled_exception` · unaffected
7. `tests/test_handler.py::test_unsupported_media_type_exception` · unaffected
8. `tests/test_api.py::TestAPI.test_unhandled_server_error` · affected

No affected misses.

Adapter refusals

- `tests/test_api.py::TestAPI.test_api_authentication_failed` · unaffected · no WebTest import
- `tests/test_api.py::TestAPI.test_api_method_not_allowed` · unaffected · no WebTest import
- `tests/test_api.py::TestAPI.test_api_multiple_validation_errors` · unaffected · no WebTest import
- `tests/test_api.py::TestAPI.test_api_not_found` · unaffected · no WebTest import
- `tests/test_api.py::TestAPI.test_api_permission_denied` · unaffected · no WebTest import
- `tests/test_api.py::TestAPI.test_api_validation_error` · unaffected · no WebTest import

### relay_110 · bohea/sanic-limiter

**shipped / compass / relay / disabled / enabled**

1. `test/test_extension.py::SanicLimiterTest.test_bp_combined_limit` · affected
2. `test/test_extension.py::SanicLimiterTest.test_bp_limit` · affected
3. `test/test_extension.py::SanicLimiterTest.test_combined_rate_limits` · affected
4. `test/test_extension.py::SanicLimiterTest.test_config_limiter` · unaffected
5. `test/test_extension.py::SanicLimiterTest.test_dynamic_route` · affected
6. `test/test_extension.py::SanicLimiterTest.test_exempt_routes` · affected
7. `test/test_extension.py::SanicLimiterTest.test_explicit_method_limits` · affected
8. `test/test_extension.py::SanicLimiterTest.test_limiter_response` · affected
9. `test/test_extension.py::SanicLimiterTest.test_limiter_response_init` · affected
10. `test/test_extension.py::SanicLimiterTest.test_multiple_decorators` · unaffected

Missed affected definitions

- `test/test_demo.py::DemoTest.test_demo`

Adapter refusals

- `test/test_demo.py::DemoTest.test_demo` · affected · no WebTest import

### relay_177 · best-doctor/flake8-class-attributes-order

**shipped / compass / relay / disabled / enabled**

No selections.

Missed affected definitions

- `tests/test_class_attributes_order.py::test_always_require_fixed_attributes`
- `tests/test_class_attributes_order.py::test_child_attributes_fallback_to_parent_if_not_configured`
- `tests/test_class_attributes_order.py::test_configurable_order_wrong_order`
- `tests/test_class_attributes_order.py::test_file_with_improper_default_order`
- `tests/test_class_attributes_order.py::test_ignore_base_attribute_and_subattributes_if_not_configured`
- `tests/test_class_attributes_order.py::test_save_delete`
- `tests/test_class_attributes_order.py::test_strict_mode_improper_order`

Adapter refusals

- `tests/test_class_attributes_order.py::test_always_require_fixed_attributes` · affected · no WebTest import
- `tests/test_class_attributes_order.py::test_async_def_not_breaks_validator` · unaffected · no WebTest import
- `tests/test_class_attributes_order.py::test_child_attributes_fallback_to_parent_if_not_configured` · affected · no WebTest import
- `tests/test_class_attributes_order.py::test_configurable_order_correct_order` · unaffected · no WebTest import
- `tests/test_class_attributes_order.py::test_configurable_order_wrong_order` · affected · no WebTest import
- `tests/test_class_attributes_order.py::test_file_with_improper_default_order` · affected · no WebTest import
- `tests/test_class_attributes_order.py::test_ignore_base_attribute_and_subattributes_if_not_configured` · affected · no WebTest import
- `tests/test_class_attributes_order.py::test_ok_cases_produces_no_errors` · unaffected · no WebTest import
- `tests/test_class_attributes_order.py::test_save_delete` · affected · no WebTest import
- `tests/test_class_attributes_order.py::test_strict_mode_improper_order` · affected · no WebTest import
- `tests/test_class_attributes_order.py::test_strict_mode_no_errors` · unaffected · no WebTest import
- `tests/test_class_attributes_order.py::test_warning_if_both_strict_mode_and_configurable_order_defined` · unaffected · no WebTest import

### relay_178 · aljp/drf_model_pusher

**shipped / compass / relay / disabled / enabled**

1. `tests/test_providers.py::TestPusherProvider.test_trigger_calls_pusher_trigger` · unaffected
2. `tests/test_providers.py::TestPusherProvider.test_trigger_calls_pusher_trigger_when_channel_occupied` · affected
3. `tests/test_providers.py::TestPusherProvider.test_trigger_does_not_call_pusher_trigger_when_channel_vacated` · affected
4. `tests/test_providers.py::TestPusherProvider.test_trigger_syncs_cache_if_channel_does_not_exist_in_cache` · affected

No affected misses.

Adapter refusals

- `tests/test_views.py::TestChannelExistenceWebhook.test_auth_is_successful` · unaffected · no WebTest import
- `tests/test_views.py::TestChannelExistenceWebhook.test_multiple_occupied_channels_stored_in_cache` · unaffected · no WebTest import
- `tests/test_views.py::TestChannelExistenceWebhook.test_occupied_channel_stored_in_cache` · unaffected · no WebTest import
- `tests/test_views.py::TestChannelExistenceWebhook.test_occupied_channel_vacated_in_cache` · unaffected · no WebTest import
- `tests/test_views.py::TestChannelExistenceWebhook.test_vacate_channel_when_not_in_cache` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPresenceChannels.test_creations_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPresenceChannels.test_deletions_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPresenceChannels.test_updates_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPrivateChannels.test_creations_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPrivateChannels.test_deletions_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPrivateChannels.test_updates_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPublicChannels.test_creations_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPublicChannels.test_deletions_are_pushed` · unaffected · no WebTest import
- `tests/test_views.py::TestModelPusherViewMixinPublicChannels.test_updates_are_pushed` · unaffected · no WebTest import

### relay_184 · chrisseto/django-include

**shipped / compass / relay / disabled / enabled**

1. `tests/test_include.py::TestManyToOne.test_many_to_one` · unaffected
2. `tests/test_include.py::TestManyToOne.test_mixed` · unaffected
3. `tests/test_include.py::TestManyToOne.test_multiple_nested` · unaffected
4. `tests/test_include.py::TestManyToOne.test_nullable` · unaffected
5. `tests/test_include.py::TestManyToOne.test_one_query` · unaffected
6. `tests/test_include.py::TestOneToMany.test_many_to_one` · affected
7. `tests/test_include.py::TestOneToMany.test_nested` · affected
8. `tests/test_include.py::TestOneToMany.test_nested_same` · affected
9. `tests/test_include.py::TestQuerySet.test_empty` · unaffected
10. `tests/issues/test_2.py::TestIssue2.test_related_filter_requeries` · affected

No affected misses.

### relay_186 · kiwicom/structlog-sentry

**shipped / compass / relay / disabled / enabled**

No selections.

Missed affected definitions

- `test/test_sentry_processor.py::test_sentry_json_respects_global_with_locals_option_no_locals`
- `test/test_sentry_processor.py::test_sentry_json_respects_global_with_locals_option_with_locals`
- `test/test_sentry_processor.py::test_sentry_log_failure_exc_info_true`
- `test/test_sentry_processor.py::test_sentry_log_leave_exc_info_untouched`

Adapter refusals

- `test/test_sentry_processor.py::test_breadcrumbs_with_additional_data` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_breadcrumbs_with_custom_exclusions` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_breadcrumbs_with_no_additional_data` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_add_logger_name` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_disabled` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_get_logger_name` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_ignore_logger` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_json_respects_global_with_locals_option_no_locals` · affected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_json_respects_global_with_locals_option_with_locals` · affected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_log` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_log_all_as_tags` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_log_failure` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_log_failure_exc_info_true` · affected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_log_leave_exc_info_untouched` · affected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_log_only_errors` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_log_specific_keys_as_tags` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_sent` · unaffected · no WebTest import
- `test/test_sentry_processor.py::test_sentry_skip` · unaffected · no WebTest import

### relay_205 · seung-lab/torchfields

**shipped / compass / relay / disabled / enabled**

1. `test/test_voting.py::test_priority_vote` · unaffected
2. `test/test_voting.py::test_vote_with_distances` · affected
3. `test/test_voting.py::test_vote_with_variances` · affected

No affected misses.

Adapter refusals

- `test/test_voting.py::test_gaussian_blur` · unaffected · no WebTest import

### relay_221 · ruotianluo/lmdbdict

**shipped / compass / relay / disabled / enabled**

1. `tests/test_lmdbdict.py::test_dumps_loads` · affected
2. `tests/test_lmdbdict.py::test_dumpsloads_from_nonempty_error` · affected
3. `tests/test_lmdbdict.py::test_error` · affected
4. `tests/test_lmdbdict.py::test_lambda_funcs_as_dumps_loads_input` · affected
5. `tests/test_lmdbdict.py::test_method` · affected
6. `tests/test_lmdbdict.py::test_method_dumps_loads_conflict` · affected
7. `tests/test_lmdbdict.py::test_basic_functions` · affected
8. `tests/test_lmdbdict.py::test_unsafe` · affected

No affected misses.

Adapter refusals

- `tests/test_picklable_wrapper.py::test_no_cloudpickle_when_receive` · unaffected · no WebTest import
- `tests/test_picklable_wrapper.py::test_picklable_wrapper` · unaffected · no WebTest import
- `tests/test_picklable_wrapper.py::test_picklablewrapper` · unaffected · no WebTest import

### relay_256 · amyangfei/GorMW

**shipped / compass / relay / disabled / enabled**

1. `tests/test_asyncio_gor.py::TestAsyncioGor.test_run` · affected

No affected misses.

Adapter refusals

- `tests/test_asyncio_gor.py::TestAsyncioGor.test_init` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_delete_http_cookie` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_delete_http_header` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_http_body` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_http_cookie` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_http_header` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_http_headers` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_http_method` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_http_path` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_http_path_param` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_parse_message` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_set_http_body` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_set_http_cookie` · unaffected · no WebTest import
- `tests/test_gor.py::TestCommon.test_set_http_header` · unaffected · no WebTest import
- `tests/test_multiprocess_gor.py::TestMultiProcessGor.test_run` · unaffected · no WebTest import

### relay_258 · CleitonDeLima/django-login-required-middleware

**shipped / compass / relay / disabled / enabled**

1. `tests/test_middleware.py::TestMiddleware.test_user_required` · unaffected

Missed affected definitions

- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_another_name_config`
- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_invalid_path_call_config`
- `tests/test_middleware.py::TestMiddleware.test_redirect_404`
- `tests/test_middleware.py::TestMiddleware.test_redirect_to_login`

Adapter refusals

- `tests/test_middleware.py::TestIgnorePaths.test_ignore_path_config` · unaffected · no WebTest import
- `tests/test_middleware.py::TestIgnorePaths.test_ignore_path_nonexistent` · unaffected · no WebTest import
- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_another_name_config` · affected · no WebTest import
- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_config` · unaffected · no WebTest import
- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_invalid_path_call_config` · affected · no WebTest import
- `tests/test_middleware.py::TestIgnoreViewByName.test_ignore_url_names_with_namespace_config` · unaffected · no WebTest import
- `tests/test_middleware.py::TestLoginRequiredAttr.test_login_view_with_attr_login_required` · unaffected · no WebTest import
- `tests/test_middleware.py::TestLoginRequiredAttr.test_with_decorator` · unaffected · no WebTest import
- `tests/test_middleware.py::TestLoginRequiredAttr.test_with_mixin` · unaffected · no WebTest import
- `tests/test_middleware.py::TestMiddleware.test_normal_redirect_authenticated` · unaffected · no WebTest import
- `tests/test_middleware.py::TestMiddleware.test_redirect_404` · affected · no WebTest import
- `tests/test_middleware.py::TestMiddleware.test_redirect_to_login` · affected · no WebTest import
